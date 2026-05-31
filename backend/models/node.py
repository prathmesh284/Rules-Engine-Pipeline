"""Knowledge node model for BRAHMO knowledge graph."""

from typing import List, Optional
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime


class NodeType(str, Enum):
    """Types of knowledge nodes."""
    CONSTRAINT = "CONSTRAINT"
    DECISION = "DECISION"
    ANTI_PATTERN = "ANTI_PATTERN"
    FACT = "FACT"


class NodeStatus(str, Enum):
    """Status of a knowledge node."""
    ACTIVE = "ACTIVE"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    SUPERSEDED = "SUPERSEDED"
    EXPIRED = "EXPIRED"
    LEGAL_HOLD = "LEGAL_HOLD"


class Zone(int, Enum):
    """Zone classification for nodes."""
    ADDRESSED = 1  # Department-specific (Zone 1)
    GLOBAL = 2     # Hospital-wide (Zone 2)
    FLOATING = 3   # Cross-cutting (Zone 3)


@dataclass
class KnowledgeNode:
    """A node in the BRAHMO knowledge graph."""
    id: str
    org_id: str
    hierarchy_level_id: str
    type: NodeType
    title: str
    content: str
    importance: float  # 0.0-1.0
    zone: Zone
    status: NodeStatus
    derivability_score: float  # 0.0-1.0
    compliance_tags: List[str]  # e.g., ["MNPI", "PHI"]
    valid_until: Optional[datetime] = None
    superseded_by: Optional[str] = None
    department: Optional[str] = None
    created_by: Optional[str] = None
    created_at: Optional[datetime] = None
    distance_from_entry: Optional[int] = None
    compression_hint: Optional[str] = None

    def to_dict(self, include_meta=True):
        """Convert to dictionary for JSON serialization."""
        d = {
            'id': self.id,
            'org_id': self.org_id,
            'hierarchy_level_id': self.hierarchy_level_id,
            'type': self.type.value if isinstance(self.type, NodeType) else self.type,
            'title': self.title,
            'content': self.content,
            'importance': self.importance,
            'zone': self.zone.value if isinstance(self.zone, Zone) else self.zone,
            'status': self.status.value if isinstance(self.status, NodeStatus) else self.status,
            'derivability_score': self.derivability_score,
            'compliance_tags': self.compliance_tags,
        }
        
        if include_meta:
            d.update({
                'distance_from_entry': self.distance_from_entry,
                'compression_hint': self.compression_hint,
                'department': self.department,
                'valid_until': self.valid_until.isoformat() if self.valid_until else None,
                'superseded_by': self.superseded_by,
            })
        
        return d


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
    
    # Timing breakdown (milliseconds)
    timing: dict

    def to_dict(self):
        """Convert to JSON-serializable dictionary."""
        return {
            'user': self.user_id,
            'user_name': self.user_name,
            'user_role': self.user_role,
            'ceiling_level': self.ceiling_level,
            'entry_point': self.entry_point,
            'funnel': {
                'total_nodes': self.total_nodes,
                'after_bfs': self.after_bfs,
                'after_zone2': self.after_zone2,
                'after_check1': self.after_check1,
                'after_check2': self.after_check2,
                'after_check3': self.after_check3,
                'after_check4': self.after_check4,
                'after_check5': self.after_check5,
            },
            'pipeline_timing': self.timing,
            'candidate_set': [node.to_dict(include_meta=True) for node in self.candidates],
        }
