"""User model and permission structures for BRAHMO Rules Engine."""

from typing import List, Optional
from dataclasses import dataclass, asdict
from enum import Enum


class UserRole(str, Enum):
    """User roles with permission hierarchy."""
    ADMIN = "ADMIN"
    HOD = "HOD"
    EDITOR = "EDITOR"
    VIEWER = "VIEWER"
    QUALITY = "QUALITY"
    AUDITOR = "AUDITOR"


@dataclass
class User:
    """User profile with role, department, and permission ceiling."""
    id: str
    org_id: str
    name: str
    role: UserRole
    department: str
    ceiling_level: int  # 1-15: permission ceiling
    write_ceiling: Optional[int] = None
    compliance_clearance: List[str] = None  # e.g., ["MNPI", "PHI"]
    status: str = "ACTIVE"

    def __post_init__(self):
        if self.compliance_clearance is None:
            self.compliance_clearance = []

    def to_dict(self):
        """Convert to dictionary, handling enum."""
        d = asdict(self)
        d['role'] = self.role.value
        return d


@dataclass
class PermissionCompiled:
    """Pre-compiled permission lookup: O(1) per-node access."""
    user_id: str
    user_role: UserRole
    user_ceiling_level: int
    permission_map: dict  # {level: {can_read: bool, can_write: bool}}
    compliance_clearance: List[str]
    can_read_mnpi: bool
    can_write: bool
    write_ceiling: Optional[int] = None

    def can_access_level(self, level: int) -> bool:
        """Check if user can read a node at given level."""
        return level >= self.user_ceiling_level

    def can_write_level(self, level: int) -> bool:
        """Check if user can write a node at given level."""
        if not self.can_write:
            return False
        return self.write_ceiling is not None and level >= self.write_ceiling

    def has_compliance_clearance(self, tag: str) -> bool:
        """Check if user has clearance for compliance tag."""
        return tag in self.compliance_clearance
