"""Pipeline result and metrics models for BRAHMO Rules Engine."""

from typing import List, Dict, Any
from dataclasses import dataclass, asdict

from .node import KnowledgeNode


@dataclass
class CandidateSet:
    """Result of the complete pipeline filtering."""
    user_id: str
    user_name: str
    user_role: str
    ceiling_level: int
    entry_point: str
    candidates: List[KnowledgeNode]
    
    # Pipeline stage counts (funnel)
    total_nodes: int
    after_bfs: int
    after_zone2: int
    after_check1: int
    after_check2: int
    after_check3: int
    after_check4: int
    after_check5: int
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            'user_id': self.user_id,
            'user_name': self.user_name,
            'user_role': self.user_role,
            'ceiling_level': self.ceiling_level,
            'entry_point': self.entry_point,
            'candidate_count': len(self.candidates),
            'candidates': [c.to_dict() for c in self.candidates],
            'funnel': {
                'total_nodes': self.total_nodes,
                'after_bfs': self.after_bfs,
                'after_zone2': self.after_zone2,
                'after_check1': self.after_check1,
                'after_check2': self.after_check2,
                'after_check3': self.after_check3,
                'after_check4': self.after_check4,
                'after_check5': self.after_check5,
            }
        }


@dataclass
class PipelineMetrics:
    """Timing and performance metrics for pipeline execution."""
    total_time_ms: float
    permission_compile_ms: float
    entry_point_resolution_ms: float
    bfs_traversal_ms: float
    zone2_injection_ms: float
    five_checks_ms: float
    candidate_assembly_ms: float
    
    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class PipelineResult:
    """Complete pipeline execution result with candidates and metrics."""
    candidate_set: CandidateSet
    metrics: PipelineMetrics
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        result = self.candidate_set.to_dict()
        result['pipeline_timing'] = self.metrics.to_dict()
        return result
