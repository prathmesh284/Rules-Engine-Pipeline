"""
BRAHMO Rules Engine - Unified Pipeline Orchestrator

Coordinates all pipeline stages:
1. Permission Compilation
2. Entry Point Resolution
3. BFS Traversal
4. Zone 2 Injection
5. Five-Check Sequential Filter
6. Candidate Set Assembly
"""

import time
from typing import Dict, Any, Optional, Tuple
from datetime import datetime

from models import User, PermissionCompiled, CandidateSet, PipelineMetrics, PipelineResult
from pipeline.permission_compiler import compile_permissions
from pipeline.bfs_traversal import bfs_traversal
from pipeline.five_check_filter import apply_five_checks
from pipeline.candidate_assembler import assemble_candidate_set
from utils.errors import InvalidEntryPointError, PipelineExecutionError, DataValidationError
from .db import get_knowledge_nodes_by_hierarchy_levels


class PipelineOrchestrator:
    """Orchestrates the complete BRAHMO Rules Engine pipeline."""

    def __init__(
        self,
        hierarchy_levels: Dict[str, Any],
        org_config: Optional[Dict[str, Any]] = None
    ):
        """Initialize orchestrator with data sources."""
        self.hierarchy_levels = hierarchy_levels
        self.knowledge_nodes: Dict[str, Any] = {}
        self.org_config = org_config or {}
        self.derivability_threshold = self.org_config.get('derivability_threshold', 0.7)

    async def execute(self, user: User) -> PipelineResult:
        """
        Execute complete pipeline for a user.
        
        Args:
            user: User profile
            
        Returns:
            PipelineResult with candidates and metrics
            
        Raises:
            PipelineExecutionError: If any stage fails
        """
        start_time = time.time()
        metrics_dict = {}

        try:
            # ================================================================
            # Stage 1: Permission Compilation
            # ================================================================
            perm_start = time.time()
            permissions, perm_ms = compile_permissions(user)
            metrics_dict['permission_compile_ms'] = perm_ms

            # ================================================================
            # Stage 2: Entry Point Resolution
            # ================================================================
            entry_point_start = time.time()
            entry_point_id = self._resolve_entry_point(user)
            if not entry_point_id:
                raise InvalidEntryPointError(f"Could not resolve entry point for user {user.id} in department {user.department}")
            entry_point_ms = (time.time() - entry_point_start) * 1000
            metrics_dict['entry_point_resolution_ms'] = entry_point_ms

            # ================================================================
            # Stage 3: BFS Traversal
            # ================================================================
            bfs_start = time.time()
            reachable_levels, bfs_ms = await bfs_traversal(
                entry_point_id,
                self.hierarchy_levels
            )
            metrics_dict['bfs_traversal_ms'] = bfs_ms

            # Fetch only relevant knowledge nodes from the DB
            self.knowledge_nodes = await get_knowledge_nodes_by_hierarchy_levels(
                user.org_id,
                list(reachable_levels.keys()),
                include_zone2=True
            )

            reachable_nodes = self._load_reachable_nodes(reachable_levels)

            # ================================================================
            # Stage 4: Zone 2 Injection
            # ================================================================
            zone2_start = time.time()
            combined_nodes = self._inject_zone2(reachable_nodes)
            zone2_ms = (time.time() - zone2_start) * 1000
            metrics_dict['zone2_injection_ms'] = zone2_ms

            # ================================================================
            # Stage 5: Five-Check Sequential Filter
            # ================================================================
            check_start = time.time()
            filtered_nodes, check_counts, check_ms = await apply_five_checks(
                combined_nodes,
                self.knowledge_nodes,
                self.hierarchy_levels,
                user,
                permissions
            )
            metrics_dict['five_checks_ms'] = check_ms

            # ================================================================
            # Stage 6: Candidate Set Assembly
            # ================================================================
            assemble_start = time.time()
            candidate_set = self._assemble_candidate_set(
                filtered_nodes,
                user,
                entry_point_id,
                check_counts,
                len(self.knowledge_nodes),
                len(reachable_nodes),
                len(combined_nodes)
            )
            assemble_ms = (time.time() - assemble_start) * 1000
            metrics_dict['candidate_assembly_ms'] = assemble_ms

            # ================================================================
            # Finalize Metrics
            # ================================================================
            total_ms = (time.time() - start_time) * 1000
            metrics = PipelineMetrics(
                total_time_ms=total_ms,
                permission_compile_ms=metrics_dict['permission_compile_ms'],
                entry_point_resolution_ms=entry_point_ms,
                bfs_traversal_ms=bfs_ms,
                zone2_injection_ms=zone2_ms,
                five_checks_ms=check_ms,
                candidate_assembly_ms=assemble_ms
            )

            return PipelineResult(
                candidate_set=candidate_set,
                metrics=metrics
            )

        except (InvalidEntryPointError, DataValidationError):
            raise
        except Exception as e:
            raise PipelineExecutionError(f"Pipeline execution failed: {e}")

    def _resolve_entry_point(self, user: User) -> Optional[str]:
        """
        Resolve user's entry point in the DAG.
        
        Maps user's department to their deepest (most specific) hierarchy level.
        Returns the hierarchy level ID to start BFS traversal from.
        """
        candidates = []

        # Find all nodes in user's department at the deepest level
        for level_id, level_data in self.hierarchy_levels.items():
            if level_data.get('department') == user.department:
                level_num = level_data.get('level_number', 0)
                candidates.append((level_num, level_id))

        if candidates:
            # Return the deepest (highest level number)
            candidates.sort(reverse=True)
            return candidates[0][1]

        # Fallback: Try to match by level_name
        for level_id, level_data in self.hierarchy_levels.items():
            if level_data.get('level_name') == user.department:
                return level_id

        # Last resort: Return hospital root (level 1)
        for level_id, level_data in self.hierarchy_levels.items():
            if level_data.get('level_number') == 1:
                return level_id

        return None

    def _load_reachable_nodes(self, reachable_levels: Dict[str, int]) -> Dict[str, int]:
        """
        Map fetched knowledge nodes to BFS distances using hierarchy levels.
        """
        reachable_nodes = {}
        for node_id, node_data in self.knowledge_nodes.items():
            hierarchy_level_id = node_data.get('hierarchy_level_id')
            if hierarchy_level_id in reachable_levels:
                reachable_nodes[node_id] = reachable_levels[hierarchy_level_id]
        return reachable_nodes

    def _inject_zone2(self, reachable_nodes: Dict[str, int]) -> Dict[str, int]:
        """
        Inject Zone 2 (global) nodes.
        
        Zone 2 nodes are hospital-wide constraints that apply to all users.
        Injected after BFS but before the 5-check filter.
        """
        combined = dict(reachable_nodes)

        # Add zone 2 nodes with distance 0 if they were fetched from the DB.
        for node_id, node_data in self.knowledge_nodes.items():
            if node_data.get('zone', 1) == 2:
                combined.setdefault(node_id, 0)

        return combined

    def _assemble_candidate_set(
        self,
        filtered_nodes: Dict[str, int],
        user: User,
        entry_point_id: str,
        check_counts: Dict[str, int],
        total_nodes: int,
        after_bfs: int,
        after_zone2: int
    ) -> CandidateSet:
        """Assemble final candidate set with metadata."""
        candidates = []

        for node_id, distance in filtered_nodes.items():
            if node_id not in self.knowledge_nodes:
                continue

            # Parse node data with safe defaults
            node_data = self.knowledge_nodes[node_id]
            node = self._parse_knowledge_node(node_data, distance)
            candidates.append(node)

        # Sort by importance (descending) then distance (ascending)
        candidates.sort(key=lambda n: (-n.importance, n.distance_from_entry))

        return CandidateSet(
            user_id=user.id,
            user_name=user.name,
            user_role=user.role.value,
            ceiling_level=user.ceiling_level,
            entry_point=entry_point_id,
            candidates=candidates,
            total_nodes=total_nodes,
            after_bfs=after_bfs,
            after_zone2=after_zone2,
            after_check1=check_counts.get('check_1_isolation', 0),
            after_check2=check_counts.get('check_2_compliance', 0),
            after_check3=check_counts.get('check_3_permission', 0),
            after_check4=check_counts.get('check_4_temporal', 0),
            after_check5=check_counts.get('check_5_derivability', 0),
        )

    def _parse_knowledge_node(self, node_data: Dict[str, Any], distance: int):
        """Parse node data into KnowledgeNode with safe type conversions."""
        from models import KnowledgeNode, NodeType, NodeStatus, Zone

        # Determine compression hint based on distance
        if distance <= 1:
            compression_hint = 'FULL'
        elif distance == 2:
            compression_hint = 'COMPRESSED'
        else:
            compression_hint = 'CONSTRAINT_ONLY'

        # Parse enum types safely
        try:
            node_type = NodeType[node_data.get('type', 'FACT')]
        except (KeyError, ValueError):
            node_type = NodeType.FACT

        try:
            node_status = NodeStatus[node_data.get('status', 'ACTIVE')]
        except (KeyError, ValueError):
            node_status = NodeStatus.ACTIVE

        try:
            zone = Zone(node_data.get('zone', 1))
        except (ValueError, KeyError):
            zone = Zone.ADDRESSED

        return KnowledgeNode(
            id=node_data['id'],
            org_id=node_data['org_id'],
            hierarchy_level_id=node_data['hierarchy_level_id'],
            type=node_type,
            title=node_data.get('title', ''),
            content=node_data.get('content', ''),
            importance=float(node_data.get('importance', 0.5)),
            zone=zone,
            status=node_status,
            derivability_score=float(node_data.get('derivability_score', 0.0)),
            compliance_tags=node_data.get('compliance_tags', []),
            valid_until=node_data.get('valid_until'),
            superseded_by=node_data.get('superseded_by'),
            department=node_data.get('department'),
            distance_from_entry=distance,
            compression_hint=compression_hint,
        )
