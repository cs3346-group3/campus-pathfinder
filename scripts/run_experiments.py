"""Run every algorithm on every ordered pair of landmarks and print average metrics.
"""
import itertools
import json
import statistics
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.graph import load_graph, snap_landmarks
from src.algorithms.bfs import bfs
from src.algorithms.dfs import dfs
from src.algorithms.ucs import ucs
from src.algorithms.astar import astar

ALGORITHMS = {"BFS": bfs, "DFS": dfs, "UCS": ucs, "A*": astar}
LANDMARKS_PATH = Path(__file__).resolve().parent.parent / "data" / "landmarks.json"
WALK_SPEED_M_PER_MIN = 84 
REPEATS = 5


def main():
    G = load_graph()
    with open(LANDMARKS_PATH) as f:
        landmarks = json.load(f)
    snapped = snap_landmarks(G, landmarks)
    nodes = {name: info["node"] for name, info in snapped.items()}
    pairs = list(itertools.permutations(nodes, 2))

    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    print(f"{len(nodes)} landmarks -> {len(pairs)} ordered pairs, {REPEATS} runs each\n")

    stats = {name: {"distance": [], "nodes": [], "frontier": [], "runtime": [], "no_path": 0}
             for name in ALGORITHMS}

    for origin, dest in pairs:
        for name, search in ALGORITHMS.items():
            runtimes = []
            for _ in range(REPEATS):
                result = search(G, nodes[origin], nodes[dest])
                runtimes.append(result["runtime_ms"])
            if result["distance"] is None:
                stats[name]["no_path"] += 1
                continue
            stats[name]["distance"].append(result["distance"])
            stats[name]["nodes"].append(result["nodes_expanded"])
            stats[name]["frontier"].append(result["max_frontier"])
            stats[name]["runtime"].append(statistics.mean(runtimes))

    header = f"{'Algorithm':<10}{'Distance (m)':>14}{'Walk (min)':>12}{'Nodes exp.':>12}{'Max frontier':>14}{'Runtime (ms)':>14}{'No path':>9}"
    print(header)
    print("-" * len(header))
    for name, s in stats.items():
        if not s["distance"]:
            print(f"{name:<10}  no successful runs")
            continue
        d = statistics.mean(s["distance"])
        print(f"{name:<10}{d:>14.1f}{d / WALK_SPEED_M_PER_MIN:>12.1f}"
              f"{statistics.mean(s['nodes']):>12.1f}{statistics.mean(s['frontier']):>14.1f}"
              f"{statistics.mean(s['runtime']):>14.3f}{s['no_path']:>9}")


if __name__ == "__main__":
    main()