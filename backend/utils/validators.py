"""Validators for BRAHMO Rules Engine."""

from models import User, UserRole, KnowledgeNode
from utils.errors import DataValidationError


def validate_user(user_data: dict) -> User:
    """Validate and convert user data to User model."""
    try:
        return User(
            id=user_data['id'],
            org_id=user_data['org_id'],
            name=user_data['name'],
            role=UserRole[user_data['role']],
            department=user_data['department'],
            ceiling_level=int(user_data['ceiling_level']),
            write_ceiling=user_data.get('write_ceiling'),
            compliance_clearance=user_data.get('compliance_clearance', []),
            status=user_data.get('status', 'ACTIVE'),
        )
    except (KeyError, ValueError) as e:
        raise DataValidationError(f"Invalid user data: {e}")


def validate_ceiling_level(level: int) -> bool:
    """Validate that ceiling level is in valid range (1-15)."""
    return 1 <= level <= 15


def validate_importance_score(score: float) -> bool:
    """Validate that importance score is between 0.0 and 1.0."""
    return 0.0 <= score <= 1.0
