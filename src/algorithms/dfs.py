import time
from .bfs import is_walkable

def dfs(G, start, goal):
    t0 = time.perf_counter()

    # Initialize your stack
    stack = [start]

    # Initialize your visited set
    visited = {start}
    # Initialize your parent dictionary
    parent = {start: None}
    # Initialize your distance dictionary
    g = {start: 0}
    # Initialize your search statistics
    nodes_expanded = 0
    max_frontier = len(stack)
    # Nodes in the order they are expanded (for the Sweep screen)
    explored = []

    # Adding the loop
    while stack:
        # Update maximum frontier size
        max_frontier = max(max_frontier, len(stack))
        # Remove and store the current node
        current = stack.pop()
        # Increment nodes_expanded
        nodes_expanded += 1
        explored.append(current)
        # Check whether current equals goal
        # If so, break out of the loop
        if current == goal:
            break

        for neighbor in G.neighbors(current):
            if neighbor not in visited:
                # Retrieve all connecting edges
                edges = G.get_edge_data(current, neighbor)

                # Filter out non-walkable edges
                walkable_edges = []

                for edgeData in edges.values():
                    if is_walkable(edgeData):
                        walkable_edges.append(edgeData)

                # Only explore if a walkable connection exists
                if walkable_edges:
                    # Find the shortest connecting edge
                    edge_len = min(
                        float(edgeData["length"])
                        for edgeData in walkable_edges
                    )

                    visited.add(neighbor)
                    parent[neighbor] = current

                    # Calculate accumulated distance
                    g[neighbor] = g[current] + edge_len

                    stack.append(neighbor)
    # Check if no path exists
    if goal not in parent:
        return {
            "path": [],
            "distance": None,
            "nodes_expanded": nodes_expanded,
            "max_frontier": max_frontier,
            "explored": explored,
            "runtime_ms": (time.perf_counter() - t0) * 1000
        }

    # Reconstruct the path
    path = []
    node = goal

    while node is not None:
        path.append(node)
        node = parent[node]

    path.reverse()

    # Return the final results
    return {
        "path": path,
        "distance": g[goal],
        "nodes_expanded": nodes_expanded,
        "max_frontier": max_frontier,
        "explored": explored,
        "runtime_ms": (time.perf_counter() - t0) * 1000
    }
