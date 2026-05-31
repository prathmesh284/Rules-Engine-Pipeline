"""BFS traversal: walks upward through DAG from user's entry point."""

import time
from typing import Set, Dict, List, Any, Tuple
from collections import deque


async def bfs_traversal(
    entry_point_id: str,
    hierarchy_levels: Dict[str, Any],
    knowledge_nodes: Dict[str, Any]
) -> Tuple[Dict[str, int], float]:
    """
    Breadth-first search traversal upward through DAG.
    
    Starts at user's entry point (leaf node) and walks UP through
    parent edges to collect all reachable nodes. Uses visited set
    to handle multi-parent nodes (appear in multiple paths but
    process only once).
    
    Args:
        entry_point_id: Starting node ID (user's department/position)
        hierarchy_levels: All hierarchy level definitions
        knowledge_nodes: All knowledge nodes in system
        
    Returns:
        (distance_map, execution_time_ms)
        - distance_map: {node_id: distance_from_entry}
    """
    start_time = time.time()
    
    queue = deque([(entry_point_id, 0)])  # (node_id, distance)
    visited = {entry_point_id}
    distance_map = {entry_point_id: 0}
    reachable_ids = {entry_point_id}
    
    while queue:
        current_id, distance = queue.popleft()
        
        # Get current level
        if current_id not in hierarchy_levels:
            continue
        
        current_level = hierarchy_levels[current_id]
        parent_ids = current_level.get('parent_ids', [])
        
        # Walk to parent nodes
        for parent_id in parent_ids:
            if parent_id not in visited:
                visited.add(parent_id)
                new_distance = distance + 1
                distance_map[parent_id] = new_distance
                reachable_ids.add(parent_id)
                queue.append((parent_id, new_distance))
    
    # Now collect knowledge nodes reachable from hierarchy levels
    reachable_nodes = {}
    for hierarchy_id in reachable_ids:
        # Find all knowledge nodes at this hierarchy level
        for node_id, node_data in knowledge_nodes.items():
            if node_data.get('hierarchy_level_id') == hierarchy_id:
                reachable_nodes[node_id] = distance_map.get(hierarchy_id, 999)
    
    elapsed_ms = (time.time() - start_time) * 1000
    return reachable_nodes, elapsed_ms
