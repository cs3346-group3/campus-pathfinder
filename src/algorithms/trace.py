"""Helpers for the Sweep screen.

trace_all() runs the project's own algorithms (bfs, dfs, ucs, astar) and adds
what the screen needs on top of their results: map coordinates for every
expanded node and the walk-time estimate. It contains no search code of its
own, so both screens always run exactly the same algorithms.

Each algorithm returns "explored": the nodes in the order they were expanded.
"""
import math

WALK_M_PER_MIN = 84  # same walking speed the route screen uses


def haversine_m(lat1, lon1, lat2, lon2):
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def nearest_node(G, lat, lon):
    """Closest graph node to a clicked point -> (node, distance in metres)."""
    cos_lat = math.cos(math.radians(lat))
    best, best_d = None, float("inf")
    for n, d in G.nodes(data=True):
        dy = float(d["y"]) - lat
        dx = (float(d["x"]) - lon) * cos_lat
        dd = dx * dx + dy * dy
        if dd < best_d:
            best, best_d = n, dd
    node = G.nodes[best]
    return best, haversine_m(lat, lon, float(node["y"]), float(node["x"]))


def _coords(G, nodes):
    return [[round(float(G.nodes[n]["y"]), 6), round(float(G.nodes[n]["x"]), 6)] for n in nodes]


def trace_all(G, start, goal, algorithms):
    """Run every algorithm in `algorithms` ({name: function}) from start to goal.

    Returns a list of dicts, in the same order as `algorithms`, with keys:
    name, explored, explored_coords, path, path_coords, distance, minutes,
    nodes_expanded, runtime_ms.  path / distance / minutes are None if no path.
    """
    traces = []
    for name, fn in algorithms.items():
        r = fn(G, start, goal)
        found = bool(r["path"]) and r["distance"] is not None
        traces.append({
            "name": name,
            "explored": r["explored"],
            "explored_coords": _coords(G, r["explored"]),
            "path": r["path"] if found else None,
            "path_coords": _coords(G, r["path"]) if found else None,
            "distance": r["distance"] if found else None,
            "minutes": r["distance"] / WALK_M_PER_MIN if found else None,
            "nodes_expanded": r["nodes_expanded"],
            "runtime_ms": r["runtime_ms"],
        })
    return traces
