from pathlib import Path

import osmnx as ox

GRAPH_PATH = Path(__file__).resolve().parent.parent / "data" / "western_walk.graphml"


def load_graph():
    return ox.load_graphml(GRAPH_PATH)

def snap_landmarks(G, landmarks):
    """Return {name: {"lat", "lon", "node", "snap_m"}} for each landmark."""
    snapped = {}
    for name, pt in landmarks.items():
        node = ox.distance.nearest_nodes(G, X=pt["lon"], Y=pt["lat"])  # X=lon, Y=lat
        snap_m = ox.distance.great_circle(
            pt["lat"], pt["lon"], G.nodes[node]["y"], G.nodes[node]["x"]
        )
        snapped[name] = {
            "lat": pt["lat"],
            "lon": pt["lon"],
            "node": node,
            "snap_m": round(snap_m, 1),
        }
    return snapped