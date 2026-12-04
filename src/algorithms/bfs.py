import ast

#import folium
import networkx as nx

from collections import deque
#import json
import time

#global to show walkable areas
WALKABLE = {
    "footway",
    "path",
    "pedestrian",
    "steps",
    # The graph is already an OSMnx walk network, so these are walkable too.
    # Leaving them out made BFS/DFS disagree with UCS/A* (e.g. Western Rec Centre).
    "service",
    "residential",
    "unclassified",
    "tertiary",
    "secondary",
    "secondary_link",
    "track",
    "bus_stop",
}

# def getGraph():
#     G = nx.read_graphml("../../data/western_walk.graphml")
#     return G

def is_walkable(data):
    highway = data.get("highway", [])

    if isinstance(highway, str):
        if highway.startswith("["):
            highway = ast.literal_eval(highway)
        else:
            highway = [highway]

    return bool(highway) and all(h in WALKABLE for h in highway)

def bfs(G, start, goal):
    t0 = time.perf_counter()

    queue = deque([start])
    visited = {start}
    parent = {start: None}
    g = {start: 0}

    nodes_expanded = 0
    max_frontier = 0
    explored = []  # nodes in the order they are expanded (for the Sweep screen)

    while queue:
        max_frontier = max(max_frontier, len(queue))

        node = queue.popleft()
        nodes_expanded += 1
        explored.append(node)

        if node == goal:
            break

        for neighbor in G.neighbors(node):
            if neighbor not in visited:

                edges = G.get_edge_data(node, neighbor)

                walkable_edges = [
                    edgeData for edgeData in edges.values()
                    if is_walkable(edgeData)
                ]

                if walkable_edges:
                    edge_len = min(
                        float(edgeData["length"])
                        for edgeData in walkable_edges
                    )

                    visited.add(neighbor)
                    parent[neighbor] = node
                    g[neighbor] = g[node] + edge_len
                    queue.append(neighbor)

    if goal not in parent:
        return {
            "path": [],
            "distance": None,
            "nodes_expanded": nodes_expanded,
            "max_frontier": max_frontier,
            "explored": explored,
            "runtime_ms": (time.perf_counter() - t0) * 1000
        }

    # Reconstruct path
    path = []
    node = goal

    while node is not None:
        path.append(node)
        node = parent[node]

    path.reverse()

    return {
        "path": path,
        "distance": g[goal],
        "nodes_expanded": nodes_expanded,
        "max_frontier": max_frontier,
        "explored": explored,
        "runtime_ms": (time.perf_counter() - t0) * 1000
    }

# def drawPaths(G,path):
#     coords = [
#         (float(G.nodes[n]["y"]), float(G.nodes[n]["x"]))
#         for n in path
#     ]
#
#     map = folium.Map(location=coords[0], zoom_start=16)
#     folium.PolyLine(coords, color="red", weight=5).add_to(map)
#     for n in path:
#         lat = float(G.nodes[n]["y"])
#         lon = float(G.nodes[n]["x"])
#
#         folium.Marker(
#             location=(lat, lon),
#             popup=str(n)
#         ).add_to(map)
#
#     map.save("../../frontend/bfspath.html")

# def gettingLocations():
#     with open("../../data/landmarks.json", "r") as file:
#         data = json.load(file)
#     return data
#
# def find_nearest_node(G, lat, lon):
#     return min(
#         G.nodes(data=True),
#         key=lambda n: (float(n[1]["y"]) - lat)**2 +
#                      (float(n[1]["x"]) - lon)**2
#     )[0]

#this is a testing method to ensure nodes follow
# def drawAllNodes(G):
#     m = folium.Map(location=[43.0059, -81.2747], zoom_start=16)
#
#     for node, data in G.nodes(data=True):
#         lat = float(data["y"])
#         lon = float(data["x"])
#
#         folium.CircleMarker(
#             location=(lat, lon),
#             radius=3,
#             popup=str(node),
#             color="blue",
#             fill=True
#         ).add_to(m)
#
#     m.save("all_nodes.html")

# def get_highway_types(value):
#     if isinstance(value, list):
#         return value
#     return [value]



# testing area
# locations = gettingLocations()
# G = getGraph()
# start = locations["Alumni Hall"]
# startingNode=find_nearest_node(G, start["lat"], start["lon"])
#
# end= locations["North Campus Building"]
# endNode=find_nearest_node(G, end["lat"], end["lon"])
#
# bfsResult = Bfs(G, startingNode, endNode)
#
# #drawPaths(G, bfsResult["path"])
#
# print(bfsResult)
