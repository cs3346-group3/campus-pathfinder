import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))  # repo root

import streamlit as st
from streamlit_folium import st_folium
from src.graph import load_graph, snap_landmarks
from src.algorithms.astar import astar
from src.algorithms.bfs import bfs
from src.algorithms.ucs import ucs
from map_view import load_landmarks, build_map

st.set_page_config(page_title="Campus Pathfinder", layout="wide")

#load the graph and save all of the landmark nodes
@st.cache_resource
def get_graph():
    return load_graph()

@st.cache_resource
def get_snapped(_G, landmarks):
    return snap_landmarks(_G, landmarks)

G = get_graph()
landmarks = load_landmarks()
snapped = get_snapped(G, landmarks)

ALGORITHMS = {
    # "BFS (Breadth First Search)": bfs,
    # "DFS (Depth First Search)": dfs,
    # "UCS": ucs,
    "A*": astar,
}

# hide default streamlit header
st.markdown(
    "<style>"
    "header, [data-testid='stHeader']{display:none !important;} "
    ".block-container, [data-testid='stMainBlockContainer']{padding-top:0.5rem !important; padding-bottom:0 !important;}"
    "</style>",
    unsafe_allow_html=True,
)

st.title("Campus Pathfinder")
st.divider()


# Layout
col1, col2, col3 = st.columns([1, 4, 1])   # ratios set relative widths
with col1:
    landmarks = load_landmarks()
    landmark_names = sorted(snapped)

    option = st.selectbox(
        "PATHFINDING ALGORITHM:",
        ("BFS (Breadth First Search)", "DFS (Depth First Search)", "UCS", "A*"),
        index=None,
        placeholder="Select Algorithm ..."
    )

    origin = st.selectbox(
        "ORIGIN:",
        landmark_names,
        index=None,
        placeholder="Select Origin ...",
        key="origin",
    )

    destination = st.selectbox(
        "DESTINATION:",
        landmark_names,
        index=None,
        placeholder="Select Destination ...",
        key="destination",
    )

    if origin and destination and origin == destination:
        st.warning("Origin and destination must be different.")

    find_path = st.button(
        "Find Path",
        disabled=not (option and origin and destination and origin != destination),
    )


if find_path:
    start = snapped[origin]["node"]
    goal = snapped[destination]["node"]
    #call the selected search algorithm
    result = ALGORITHMS[option](G, start, goal)
    st.session_state["result"] = result
    st.session_state["route"] = [[G.nodes[n]["y"], G.nodes[n]["x"]] for n in result["path"]]

with col2:
    m = build_map(landmarks, st.session_state.get("route"))
    st_folium(m, height=500, use_container_width=True, returned_objects=[])

with col3:
    r = st.session_state.get("result")
    if r and r["distance"] is not None:
        st.metric("Distance", f"{r['distance']:.0f} m")
        st.metric("Walk time", f"{r['distance'] / 84:.1f} min")
        st.metric("Nodes expanded", r["nodes_expanded"])
        st.metric("Runtime", f"{r['runtime_ms']:.2f} ms")
    elif r:
        st.warning("No path found.")


