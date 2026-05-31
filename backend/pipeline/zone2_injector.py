"""Zone 2 injector: adds hospital-wide global nodes after BFS."""

import time
from typing import Dict, List, Tuple


async def inject_zone2(
    reachable_nodes: Dict[str, int],
    all_nodes: Dict[str, any]
) -> tuple[Dict[str, int], float]:
    """
    Inject Zone 2 (GLOBAL) nodes after BFS traversal.
    
    Zone 2 nodes are hospital-wide constraints (e.g., drug safety,
    hand hygiene) that apply regardless of traversal path. They're
    injected after BFS but BEFORE the 5 checks.
    
    Some Zone 2 nodes may still be excluded by checks (e.g., if
    MNPI-tagged and user not cleared, if expired, etc.).
    
    Args:
        reachable_nodes: Dict of BFS reachable nodes {node_id: distance}
        all_nodes: All nodes in database
        
    Returns:
        (combined_nodes, execution_time_ms)
    """
    start_time = time.time()
    
    # Start with BFS reachable
    combined = dict(reachable_nodes)
    
    # Find all Zone 2 nodes
    zone2_count = 0
    for node_id, node_data in all_nodes.items():
        zone = node_data.get('zone', 1)
        if zone == 2:  # Zone 2 = GLOBAL
            # Add with distance 0 (all globals treated as directly relevant)
            if node_id not in combined:
                combined[node_id] = 0
                zone2_count += 1
    
    elapsed_ms = (time.time() - start_time) * 1000
    return combined, elapsed_ms
