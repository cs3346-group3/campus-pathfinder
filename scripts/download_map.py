"""Download the Western campus walking graph and save it to data/western_walk.graphml.

Usage (from the repo root):  python scripts/download_map.py
"""
from pathlib import Path

import osmnx as ox

CENTER = (43.0096, -81.2737)  # (lat, lon), approximate campus centre
RADIUS_M = 1500

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

ox.settings.use_cache = True
ox.settings.cache_folder = str(DATA_DIR / "osmnx_cache")

G = ox.graph_from_point(CENTER, dist=RADIUS_M, network_type="walk")
G = ox.truncate.largest_component(G, strongly=False)

out = DATA_DIR / "western_walk.graphml"
ox.save_graphml(G, out)
print(f"Saved {G.number_of_nodes()} nodes, {G.number_of_edges()} edges to {out}")