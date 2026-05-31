"""Permission compiler: builds O(1) permission lookup at session start."""

import time
from typing import Dict, Any, Tuple
from models import User, UserRole, PermissionCompiled


def compile_permissions(user: User) -> Tuple[PermissionCompiled, float]:
    """
    Build O(1) permission lookup from user profile.
    
    Input: User with role, ceiling_level, compliance_clearance
    Output: PermissionCompiled with pre-built lookup map
    
    This runs ONCE at session start, then all 500+ permission checks
    use dictionary lookup instead of database queries.
    
    Args:
        user: User profile
        
    Returns:
        (PermissionCompiled, execution_time_ms)
    """
    start_time = time.time()
    
    # Build permission map: {level: {can_read, can_write}}
    permission_map = {}
    
    # Determine role-based permissions
    if user.role == UserRole.ADMIN:
        # ADMIN: can read and write ALL levels
        can_read_all = True
        can_write = True
        write_ceiling = 1  # Can write at level 1 (root)
    elif user.role == UserRole.HOD:
        # HOD: can read all, write from ceiling down
        can_read_all = True
        can_write = True
        write_ceiling = user.ceiling_level
    elif user.role == UserRole.EDITOR:
        # EDITOR: can read/write from ceiling down
        can_read_all = False
        can_write = True
        write_ceiling = user.write_ceiling or user.ceiling_level
    else:  # VIEWER, QUALITY, AUDITOR
        # Read-only from ceiling down
        can_read_all = False
        can_write = False
        write_ceiling = None
    
    # Build per-level lookup
    for level in range(1, 16):  # 15 levels
        permission_map[level] = {
            'can_read': can_read_all or (level >= user.ceiling_level),
            'can_write': can_write and (write_ceiling is not None and level >= write_ceiling),
        }
    
    # Determine MNPI access
    can_read_mnpi = 'MNPI' in user.compliance_clearance
    
    compiled = PermissionCompiled(
        user_id=user.id,
        user_role=user.role,
        user_ceiling_level=user.ceiling_level,
        permission_map=permission_map,
        compliance_clearance=user.compliance_clearance,
        can_read_mnpi=can_read_mnpi,
        can_write=can_write,
        write_ceiling=write_ceiling,
    )
    
    elapsed_ms = (time.time() - start_time) * 1000
    return compiled, elapsed_ms
