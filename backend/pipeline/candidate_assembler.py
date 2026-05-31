"""Candidate set assembler: annotates surviving nodes with metadata."""

import time
from typing import Dict, List, Tuple, Any
from models import KnowledgeNode, NodeType, NodeStatus, Zone, CandidateSet


def assemble_candidate_set(
    filtered_nodes: Dict[str, int],
    all_nodes: Dict[str, Any],
    user: Any,
    user_name: str,
    user_role: str,
    ceiling_level: int,
    entry_point: str,
    check_counts: Dict[str, int],
    pipeline_timings: Dict[str, float]
) -> Tuple[CandidateSet, float]:
    """
    Assemble final candidate set with metadata.
    
    Each node is annotated with:
    - type, importance, distance_from_entry
    - zone (ADDRESSED/GLOBAL)
    - compression_hint (FULL/COMPRESSED/CONSTRAINT_ONLY based on distance)
    
    Args:
        filtered_nodes: {node_id: distance} after all 5 checks
        all_nodes: All nodes for content lookup
        user: User profile
        check_counts: Funnel counts at each stage
        pipeline_timings: Timing breakdown
        
    Returns:
        (CandidateSet, execution_time_ms)
    """
    start_time = time.time()
    
    candidates = []
    
    for node_id, distance in filtered_nodes.items():
        if node_id not in all_nodes:
            continue
        
        node_data = all_nodes[node_id]
        
        # Determine compression hint based on distance
        if distance <= 1:
            compression_hint = 'FULL'
        elif distance == 2:
            compression_hint = 'COMPRESSED'
        else:
            compression_hint = 'CONSTRAINT_ONLY'
        
        # Parse types safely
        try:
            node_type = NodeType[node_data.get('type', 'FACT')]
        except:
            node_type = NodeType.FACT
        
        try:
            node_status = NodeStatus[node_data.get('status', 'ACTIVE')]
        except:
            node_status = NodeStatus.ACTIVE
        
        try:
            zone = Zone(node_data.get('zone', 1))
        except:
            zone = Zone.ADDRESSED
        
        node = KnowledgeNode(
            id=node_id,
            org_id=node_data.get('org_id'),
            hierarchy_level_id=node_data.get('hierarchy_level_id'),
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
        
        candidates.append(node)
    
    # Sort by importance (descending) then distance (ascending)
    candidates.sort(key=lambda n: (-n.importance, n.distance_from_entry))
    
    candidate_set = CandidateSet(
        user_id=user.get('id') if isinstance(user, dict) else user.id,
        user_name=user_name,
        user_role=user_role,
        ceiling_level=ceiling_level,
        entry_point=entry_point,
        candidates=candidates,
        total_nodes=check_counts.get('input', 0),
        after_bfs=check_counts.get('after_bfs', 0),
        after_zone2=check_counts.get('after_zone2', 0),
        after_check1=check_counts.get('check_1_isolation', 0),
        after_check2=check_counts.get('check_2_compliance', 0),
        after_check3=check_counts.get('check_3_permission', 0),
        after_check4=check_counts.get('check_4_temporal', 0),
        after_check5=check_counts.get('check_5_derivability', 0),
    )
    
    elapsed_ms = (time.time() - start_time) * 1000
    return candidate_set, elapsed_ms
