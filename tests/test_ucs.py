"""Simple tests for UCS. No pytest needed.

Run from the repo root:  python tests/test_ucs.py
"""
import itertools
import json
import sys
from pathlib import Path

import networkx as nx

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))

from src.algorithms.ucs import ucs  # noqa: E402


def test_cheaper_path_beats_fewer_hops():
    # A -> D directly costs 10 (1 hop).
    # A -> B -> C -> D costs 1 + 1 + 1 = 3 (3 hops). UCS must pick this one.
    G = nx.MultiDiGraph()
    G.add_edge("A", "D", length=10)
    G.add_edge("A", "B", length=1)
    G.add_edge("B", "C", length=1)
    G.add_edge("C", "D", length=1)
    r = ucs(G, "A", "D")
    assert r["found"]
    assert r["path"] == ["A", "B", "C", "D"], r["path"]
    assert r["distance"] == 3


def test_known_cheapest_path():
    # S -> A -> G = 2 + 5 = 7, S -> B -> G = 4 + 1 = 5  (cheapest), S -> G = 9
    G = nx.MultiDiGraph()
    G.add_edge("S", "A", length=2)
    G.add_edge("A", "G", length=5)
    G.add_edge("S", "B", length=4)
    G.add_edge("B", "G", length=1)
    G.add_edge("S", "G", length=9)
    r = ucs(G, "S", "G")
    assert r["path"] == ["S", "B", "G"], r["path"]
    assert r["distance"] == 5
    assert r["nodes_expanded"] > 0
    assert r["runtime"] >= 0


def test_parallel_edges_use_shortest():
    G = nx.MultiDiGraph()
    G.add_edge(1, 2, length=50)
    G.add_edge(1, 2, length=7)  # parallel edge, shorter
    G.add_edge(1, 2, length=20)
    r = ucs(G, 1, 2)
    assert r["distance"] == 7


def test_start_equals_goal():
    G = nx.MultiDiGraph()
    G.add_edge(1, 2, length=5)
    r = ucs(G, 1, 1)
    assert r["found"]
    assert r["path"] == [1]
    assert r["distance"] == 0


def test_no_path():
    G = nx.MultiDiGraph()
    G.add_edge(1, 2, length=5)
    G.add_node(3)  # disconnected
    r = ucs(G, 1, 3)
    assert not r["found"]
    assert r["path"] == []
    assert r["distance"] is None


def test_node_not_in_graph():
    G = nx.MultiDiGraph()
    G.add_edge(1, 2, length=5)
    r = ucs(G, 1, 999)
    assert not r["found"]
    assert r["path"] == []
    assert r["distance"] is None
    r = ucs(G, 999, 1)
    assert not r["found"]


def test_campus_matches_networkx():
    # Real check: UCS distance == networkx Dijkstra for every landmark pair.
    from src.graph import load_graph, snap_landmarks

    G = load_graph()
    landmarks = json.loads((ROOT / "data" / "landmarks.json").read_text())
    snapped = snap_landmarks(G, landmarks)

    for a, b in itertools.permutations(snapped, 2):
        s, g = snapped[a]["node"], snapped[b]["node"]
        r = ucs(G, s, g)
        expected = nx.shortest_path_length(G, s, g, weight="length")
        assert r["found"], f"{a} -> {b}: no path"
        assert abs(r["distance"] - expected) < 1e-6, f"{a} -> {b}: {r['distance']} vs {expected}"
        assert r["path"][0] == s and r["path"][-1] == g


if __name__ == "__main__":
    tests = [f for name, f in list(globals().items()) if name.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS  {t.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"FAIL  {t.__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
