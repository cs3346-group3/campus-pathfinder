"""Tests for the Sweep screen helpers, run against the project's real algorithms."""
import networkx as nx
import pytest

from src.algorithms.astar import astar
from src.algorithms.bfs import bfs
from src.algorithms.dfs import dfs
from src.algorithms.trace import WALK_M_PER_MIN, nearest_node, trace_all
from src.algorithms.ucs import ucs

ALGORITHMS = {
    "BFS (Breadth First Search)": bfs,
    "DFS (Depth First Search)": dfs,
    "UCS": ucs,
    "A*": astar,
}

# Grid node ids: id = row * 4 + col  (3 rows x 4 columns)
#   0  1  2  3      <- top row: long 400 m edges
#   4  5  6  7
#   8  9 10 11      <- bottom row
# Lengths are at least the straight-line distance, so A*'s heuristic stays valid.
ACROSS = 82.0   # 0.001 degrees of longitude here is about 81.3 m
DOWN = 112.0    # 0.001 degrees of latitude is about 111.2 m
TOP_ROW = 400.0


def make_graph():
    """MultiDiGraph shaped like the OSMnx walk graph (edges carry length + highway)."""
    G = nx.MultiDiGraph()
    for r in range(3):
        for c in range(4):
            G.add_node(r * 4 + c, y=43.0 + r * 0.001, x=-81.27 + c * 0.001)

    def link(a, b, length):
        for u, v in ((a, b), (b, a)):
            G.add_edge(u, v, length=length, highway="footway")

    for r in range(3):
        for c in range(4):
            n = r * 4 + c
            if c < 3:
                link(n, n + 1, TOP_ROW if r == 0 else ACROSS)
            if r < 2:
                link(n, n + 4, DOWN)
    return G


def edge_sum(G, path):
    return sum(
        min(d["length"] for d in G[a][b].values()) for a, b in zip(path, path[1:])
    )


@pytest.fixture
def G():
    return make_graph()


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_algorithm_reports_expansion_order(G, name):
    r = ALGORITHMS[name](G, 0, 3)
    assert r["explored"][0] == 0
    assert r["explored"][-1] == 3
    assert len(r["explored"]) == r["nodes_expanded"]
    assert len(set(r["explored"])) == len(r["explored"])  # no node expanded twice
    assert r["path"][0] == 0 and r["path"][-1] == 3


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_reported_distance_matches_the_path(G, name):
    r = ALGORITHMS[name](G, 0, 3)
    assert r["distance"] == pytest.approx(edge_sum(G, r["path"]))


def test_ucs_and_astar_find_the_shortest_route(G):
    # down 112 + across 3 x 82 + up 112 beats the top row (3 x 400)
    assert ucs(G, 0, 3)["distance"] == pytest.approx(2 * DOWN + 3 * ACROSS)
    assert astar(G, 0, 3)["distance"] == pytest.approx(2 * DOWN + 3 * ACROSS)


def test_bfs_minimises_hops_not_distance(G):
    # the only 3-hop route is the long top row
    assert bfs(G, 0, 3)["distance"] == pytest.approx(3 * TOP_ROW)


def test_astar_expands_no_more_nodes_than_ucs(G):
    assert astar(G, 8, 11)["nodes_expanded"] <= ucs(G, 8, 11)["nodes_expanded"]


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_unreachable_goal_has_no_path_but_still_reports_exploration(G, name):
    G.add_node(99, y=43.5, x=-81.0)  # no edges
    r = ALGORITHMS[name](G, 0, 99)
    assert r["path"] == []
    assert r["distance"] is None
    assert len(r["explored"]) == r["nodes_expanded"] > 0


def test_trace_all_runs_every_algorithm_in_order(G):
    traces = trace_all(G, 0, 3, ALGORITHMS)
    assert [t["name"] for t in traces] == list(ALGORITHMS)
    for t in traces:
        assert len(t["explored_coords"]) == t["nodes_expanded"]
        assert t["path_coords"][0] == [round(G.nodes[0]["y"], 6), round(G.nodes[0]["x"], 6)]
        assert t["minutes"] == pytest.approx(t["distance"] / WALK_M_PER_MIN)


def test_trace_all_matches_what_the_algorithms_return(G):
    # the Sweep screen must show exactly what the route screen's algorithms do
    for t in trace_all(G, 0, 3, ALGORITHMS):
        direct = ALGORITHMS[t["name"]](G, 0, 3)
        assert t["explored"] == direct["explored"]
        assert t["path"] == direct["path"]
        assert t["distance"] == pytest.approx(direct["distance"])
        assert t["nodes_expanded"] == direct["nodes_expanded"]


def test_trace_all_reports_none_when_there_is_no_path(G):
    G.add_node(99, y=43.5, x=-81.0)
    for t in trace_all(G, 0, 99, ALGORITHMS):
        assert t["path"] is None
        assert t["path_coords"] is None
        assert t["distance"] is None
        assert t["minutes"] is None


def test_nearest_node_snaps_to_closest_and_reports_distance(G):
    node, d = nearest_node(G, 43.0011, -81.2689)
    assert node == 1 * 4 + 1
    assert 0 <= d < 30
