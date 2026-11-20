"""Uniform Cost Search on the campus walking graph.

Cost = edge "length" in meters. For parallel edges (MultiDiGraph) we use the shortest one.

Return format (same call style as astar(G, start, goal)):
    path            list of node IDs from start to goal ([] if not found)
    distance        total length in meters (None if not found)
    nodes_expanded  number of nodes popped and expanded
    runtime         seconds (time.perf_counter)
    found           True if a path was found
    runtime_ms      runtime in milliseconds (the frontend reads this)
    max_frontier    largest size the priority queue reached
"""
import heapq
import time


def edge_cost(G, u, v):
    # MultiDiGraph: G[u][v] is {key: data}. Plain graph: G[u][v] is data.
    data = G[u][v]
    if G.is_multigraph():
        return min(d["length"] for d in data.values())
    return data["length"]


def make_result(path, distance, nodes_expanded, max_frontier, t0):
    runtime = time.perf_counter() - t0
    return {
        "path": path,
        "distance": distance,
        "nodes_expanded": nodes_expanded,
        "runtime": runtime,
        "found": distance is not None,
        "runtime_ms": runtime * 1000,
        "max_frontier": max_frontier,
    }


def ucs(G, start, goal):
    t0 = time.perf_counter()

    # edge case: start or goal not in the graph
    if start not in G or goal not in G:
        return make_result([], None, 0, 0, t0)

    # edge case: already at the goal
    if start == goal:
        return make_result([start], 0, 0, 0, t0)

    counter = 0  # tiebreaker so heapq never compares nodes
    frontier = [(0, counter, start)]  # (cost so far, counter, node)
    best_cost = {start: 0}
    parent = {}
    expanded = set()
    nodes_expanded = 0
    max_frontier = 1

    while frontier:
        cost, _, node = heapq.heappop(frontier)

        if node in expanded:  # stale entry, already expanded with a lower cost
            continue
        expanded.add(node)
        nodes_expanded += 1

        if node == goal:
            path = [goal]
            while path[-1] != start:
                path.append(parent[path[-1]])
            path.reverse()
            return make_result(path, cost, nodes_expanded, max_frontier, t0)

        for nbr in G.neighbors(node):
            if nbr in expanded:
                continue
            new_cost = cost + edge_cost(G, node, nbr)
            if nbr not in best_cost or new_cost < best_cost[nbr]:
                best_cost[nbr] = new_cost
                parent[nbr] = node
                counter += 1
                heapq.heappush(frontier, (new_cost, counter, nbr))

        max_frontier = max(max_frontier, len(frontier))

    # edge case: no path
    return make_result([], None, nodes_expanded, max_frontier, t0)


if __name__ == "__main__":
    # Demo: python -m src.algorithms.ucs  (run from the repo root)
    import json
    from pathlib import Path

    from src.graph import load_graph, snap_landmarks

    G = load_graph()
    landmarks_path = Path(__file__).resolve().parents[2] / "data" / "landmarks.json"
    snapped = snap_landmarks(G, json.loads(landmarks_path.read_text()))

    a, b = "UCC", "Natural Science Building"
    r = ucs(G, snapped[a]["node"], snapped[b]["node"])
    print(f"{a} -> {b}")
    print(f"  found={r['found']}  distance={r['distance']:.1f} m  "
          f"nodes_expanded={r['nodes_expanded']}  runtime={r['runtime']:.4f} s  "
          f"path_len={len(r['path'])} nodes")
