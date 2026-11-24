import networkx as nx
from src.algorithms.dfs import dfs

# Create a small test graph
G = nx.MultiDiGraph()

# Add connections
G.add_edge("A", "B", highway="footway", length=50)
G.add_edge("A", "C", highway="footway", length=30)
G.add_edge("B", "D", highway="footway", length=40)
G.add_edge("C", "E", highway="footway", length=60)

# Run DFS
result = dfs(G, "A", "E")

print(result)

# Test 2: Start and goal are the same
print("Test 2:", dfs(G, "A", "A"))

# Test 3: Unreachable destination
G.add_node("F")
print("Test 3:", dfs(G, "A", "F"))

# Test 4: Non-walkable connection
G.add_edge("A", "F", highway="motorway", length=10)
print("Test 4:", dfs(G, "A", "F"))

# Test 5: Graph containing a cycle
G.add_edge("C", "A", highway="footway", length=30)
print("Test 5:", dfs(G, "A", "E"))

# Test 6: Multiple connecting edges
G.add_edge("A", "C", highway="footway", length=10)
print("Test 6:", dfs(G, "A", "E"))