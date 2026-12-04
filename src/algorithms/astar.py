import time

import osmnx as ox

def heuristic(G, node, goal):
    return ox.distance.great_circle(
        G.nodes[node]["y"], G.nodes[node]["x"],
        G.nodes[goal]["y"], G.nodes[goal]["x"],
    )

def astar(G, start, goal):
    t0 = time.perf_counter()
    nodes_expanded = 0
    max_frontier = 0
    explored = []  # nodes in the order they are expanded (for the Sweep screen)
    frontier = {start: heuristic(G, start, goal)}   # active frontier
    g = {start: 0} # g values for each node
    parent = {} #predecessor of each node

    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        node = min(frontier, key=frontier.get)   # find lowest f val in the active frontier
        del frontier[node] # pop from AF
        nodes_expanded += 1
        explored.append(node)

        if node == goal:
        # build the path list from goal - start, then reverse
            path = [goal]
            while path[-1] != start:
                path.append(parent[path[-1]])
            path.reverse()
            return {"path": path, "distance": g[goal], "nodes_expanded": nodes_expanded,
                    "max_frontier": max_frontier, "explored": explored,
                    "runtime_ms": (time.perf_counter() - t0) * 1000}

        for nbr in G.neighbors(node):
            edge_len = min(d["length"] for d in G[node][nbr].values())
            new_g = g[node] + edge_len
            if nbr not in g or new_g < g[nbr]:
                g[nbr] = new_g
                frontier[nbr] = new_g + heuristic(G, nbr, goal)
                parent[nbr] = node

    return {"path": [], "distance": None, "nodes_expanded": nodes_expanded,
            "max_frontier": max_frontier, "explored": explored,
            "runtime_ms": (time.perf_counter() - t0) * 1000}
