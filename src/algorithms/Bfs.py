import ast

import folium
import networkx as nx
import matplotlib.pyplot as plt
from collections import deque
import json

#global to show walkable areas
WALKABLE = {
    "footway",
    "path",
    "pedestrian",
    "steps"
}

def getGraph():
    G = nx.read_graphml("../../data/western_walk.graphml")
    return G

def is_walkable(data):
    highway = data.get("highway", [])

    if isinstance(highway, str):
        if highway.startswith("["):
            highway = ast.literal_eval(highway)
        else:
            highway = [highway]

    return bool(highway) and all(h in WALKABLE for h in highway)

def Bfs( G,start, goal):
    queue = deque([start])
    visited = {start}
    parent = {start: None}

    while queue:
        #onqueue
        node = queue.popleft()
        #if at goal, leave
        if node == goal:
            break

        #else, for all their neighbors
        for neighbor in G.neighbors(node):
            if neighbor not in visited:

                edges = G.get_edge_data(node, neighbor)

                if any(is_walkable(edgeData) for edgeData in edges.values()):
                    ''' if not visited,
                    visit, get set up who parent is of,
                    add to queue'''
                    visited.add(neighbor)
                    parent[neighbor] = node
                    queue.append(neighbor)

    if node not in parent:
        return None, None
    # Reconstruct path
    path = []
    node = goal

    while node is not None:
        path.append(node)
        node = parent[node]

    path.reverse()

    # Build BFS tree
    tree = nx.DiGraph()
    for child, par in parent.items():
        if par is not None:
            tree.add_edge(par, child)

    return path, tree

def drawPaths(G,path):
    coords = [
        (float(G.nodes[n]["y"]), float(G.nodes[n]["x"]))
        for n in path
    ]

    map = folium.Map(location=coords[0], zoom_start=16)
    folium.PolyLine(coords, color="red", weight=5).add_to(map)
    for n in path:
        lat = float(G.nodes[n]["y"])
        lon = float(G.nodes[n]["x"])

        folium.Marker(
            location=(lat, lon),
            popup=str(n)
        ).add_to(map)

    map.save("../../frontend/bfspath.html")

def gettingLocations():
    with open("../../data/landmarks.json", "r") as file:
        data = json.load(file)
    return data

def find_nearest_node(G, lat, lon):
    return min(
        G.nodes(data=True),
        key=lambda n: (float(n[1]["y"]) - lat)**2 +
                     (float(n[1]["x"]) - lon)**2
    )[0]

#this is a testing method to ensure nodes follow
def drawAllNodes(G):
    m = folium.Map(location=[43.0059, -81.2747], zoom_start=16)

    for node, data in G.nodes(data=True):
        lat = float(data["y"])
        lon = float(data["x"])

        folium.CircleMarker(
            location=(lat, lon),
            radius=3,
            popup=str(node),
            color="blue",
            fill=True
        ).add_to(m)

    m.save("all_nodes.html")

def get_highway_types(value):
    if isinstance(value, list):
        return value
    return [value]

# testing area
locations = gettingLocations()
G = getGraph()
start = locations["Alumni Hall"]
startingNode=find_nearest_node(G, start["lat"], start["lon"])

end= locations["North Campus Building"]
endNode=find_nearest_node(G, end["lat"], end["lon"])

bfsPath, bfsTree = Bfs(G, startingNode, endNode)

drawPaths(G,bfsPath)

highway_types = set()





