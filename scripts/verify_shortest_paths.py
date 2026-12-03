"""Check A* and UCS distances against NetworkX's shortest_path_length.

Run from the repo root:  python scripts/verify_shortest_paths.py
"""
import itertools
import json
import sys
from pathlib import Path

import networkx as nx

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.graph import load_graph, snap_landmarks
from src.algorithms.astar import astar
from src.algorithms.ucs import ucs

TOLERANCE_M = 0.01  # a match means the distances differ by less than this (metres)
ALGORITHMS = {"A*": astar, "UCS": ucs}
LANDMARKS_PATH = Path(__file__).resolve().parent.parent / "data" / "landmarks.json"


def main():
    G = load_graph()
    with open(LANDMARKS_PATH) as f:
        landmarks = json.load(f)
    snapped = snap_landmarks(G, landmarks)
    nodes = {name: info["node"] for name, info in snapped.items()}

    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    print(f"Landmarks: {len(nodes)} -> {len(nodes) * (len(nodes) - 1)} ordered pairs\n")

    total = 0
    failures = []
    print(f"{'Algorithm':<9} {'Origin':<24} {'Destination':<24} {'Got (m)':>10} {'Ref (m)':>10}  Result")

    for origin, dest in itertools.permutations(nodes, 2):
        try:
            ref = nx.shortest_path_length(G, nodes[origin], nodes[dest], weight="length")
        except nx.NetworkXNoPath:
            ref = None  # unreachable: algorithms should report no path
        for label, search in ALGORITHMS.items():
            result = search(G, nodes[origin], nodes[dest])
            got = result["distance"]
            if ref is None:
                ok = got is None
            else:
                ok = got is not None and abs(got - ref) <= TOLERANCE_M
            total += 1
            if not ok:
                failures.append((label, origin, dest, got, ref))
            got_str = "None" if got is None else f"{got:.2f}"
            ref_str = "None" if ref is None else f"{ref:.2f}"
            print(f"{label:<9} {origin:<24} {dest:<24} {got_str:>10} {ref_str:>10}  {'PASS' if ok else 'FAIL'}")

    # edge case: start equals goal
    print("\nEdge case: start == goal")
    any_node = next(iter(nodes.values()))
    for label, search in ALGORITHMS.items():
        d = search(G, any_node, any_node)["distance"]
        print(f"  {label}: distance = {d} ({'PASS' if d == 0 else 'FAIL'})")
        total += 1
        if d != 0:
            failures.append((label, "start==goal", "start==goal", d, 0))

    print(f"\n{total} checks, {total - len(failures)} passed, {len(failures)} failed")
    for f in failures:
        print("FAILED:", f)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()