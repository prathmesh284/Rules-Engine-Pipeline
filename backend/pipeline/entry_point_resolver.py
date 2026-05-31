"""Entry point resolver: maps user department to DAG leaf node."""

import time
from typing import Optional, Dict, List, Any
from models.user import User


async def resolve_entry_point(
    user: User, 
    hierarchy_levels: Dict[str, Any]
) -> tuple[Optional[str], float]:
    """
    Map user's department to their DAG entry point (leaf node).
    
    Entry point is typically the lowest level (highest number) node
    in the user's department that they can access.
    
    Examples:
    - Nurse Priya (Ortho Ward, L10) → HL-10-ORTHO-W
    - Dr. Vikram (Ortho Dept HOD, L4) → HL-05-ORTHO
    - Admin Suresh (Hospital, L1) → HL-01
    
    Args:
        user: User profile
        hierarchy_levels: Dict of all hierarchy levels {id: level_dict}
        
    Returns:
        (entry_point_id, execution_time_ms)
    """
    start_time = time.time()
    
    # Find all nodes in user's department at the deepest level
    # (highest level number = most specific)
    candidates = []
    
    for level_id, level_data in hierarchy_levels.items():
        if level_data.get('department') == user.department:
            level_num = level_data.get('level_number', 0)
            candidates.append((level_num, level_id))
    
    if not candidates:
        # Fallback: user's department might not have a specific node
        # Use the department parent or hospital root
        for level_id, level_data in hierarchy_levels.items():
            if level_data.get('level_name') == user.department:
                elapsed_ms = (time.time() - start_time) * 1000
                return level_id, elapsed_ms
        
        # Last resort: hospital root
        for level_id, level_data in hierarchy_levels.items():
            if level_data.get('level_number') == 1:
                elapsed_ms = (time.time() - start_time) * 1000
                return level_id, elapsed_ms
        
        elapsed_ms = (time.time() - start_time) * 1000
        return None, elapsed_ms
    
    # Sort by level number (descending) and return deepest
    candidates.sort(reverse=True)
    entry_point_id = candidates[0][1]
    
    elapsed_ms = (time.time() - start_time) * 1000
    return entry_point_id, elapsed_ms
