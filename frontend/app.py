import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))  # repo root

import streamlit as st
from streamlit_folium import st_folium
from src.graph import load_graph, snap_landmarks
from src.algorithms.astar import astar
from src.algorithms.bfs import bfs
from src.algorithms.ucs import ucs
from src.algorithms.dfs import dfs
from map_view import load_landmarks, build_map
from sweep_screen import sweep_screen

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
    "BFS (Breadth First Search)": bfs,
    "DFS (Depth First Search)": dfs,
    "UCS": ucs,
    "A*": astar,
}

COLORS = {
    "BFS (Breadth First Search)": "#e41a1c",
    "DFS (Depth First Search)": "#4daf4a",
    "UCS": "#ff7f00",
    "A*": "#377eb8",
}

# Streamlit forgets a widget's value when the widget isn't drawn in a run, so
# re-save every screen's widget keys to keep selections when switching screens.
for _key in ("origin", "destination", "sweep_mode", "sweep_pick_start", "sweep_pick_destination"):
    if _key in st.session_state:
        st.session_state[_key] = st.session_state[_key]

# hide default streamlit header
st.markdown(
    "<style>"
    "header, [data-testid='stHeader']{display:none !important;} "
    ".block-container, [data-testid='stMainBlockContainer']{padding-top:0.5rem !important; padding-bottom:0 !important;}"
    "</style>",
    unsafe_allow_html=True,
)


def route_screen():
    """Building to building: run every algorithm and compare the final routes."""
    # Layout
    col1, col2 = st.columns([1, 4])   # ratios set relative widths
    with col1:
        landmark_names = sorted(snapped)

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
            disabled=not (origin and destination and origin != destination),
        )

    if find_path:
        start = snapped[origin]["node"]
        goal = snapped[destination]["node"]
        # run every algorithm on the same origin/destination
        results = {}
        for name, fn in ALGORITHMS.items():
            result = fn(G, start, goal)
            result["coords"] = [[G.nodes[n]["y"], G.nodes[n]["x"]] for n in result["path"]]
            results[name] = result
        st.session_state["results"] = results

    results = st.session_state.get("results")

    with col2:
        routes = (
            [
                {"name": name, "coords": r["coords"], "color": COLORS[name]}
                for name, r in results.items()
                if r["distance"] is not None
            ]
            if results
            else None
        )
        m = build_map(landmarks, routes)
        st_folium(m, height=500, use_container_width=True, returned_objects=[])

    # metrics side by side, one column per algorithm
    if results:
        metric_cols = st.columns(len(results))
        for mc, (name, r) in zip(metric_cols, results.items()):
            with mc:
                st.markdown(
                    f"<h4 style='border-bottom:4px solid {COLORS[name]};padding-bottom:4px'>{name}</h4>",
                    unsafe_allow_html=True,
                )
                if r["distance"] is not None:
                    st.metric("Distance", f"{r['distance']:.0f} m")
                    st.metric("Walk time", f"{r['distance'] / 84:.1f} min")
                    st.metric("Nodes expanded", r["nodes_expanded"])
                    st.metric("Runtime", f"{r['runtime_ms']:.2f} ms")
                else:
                    st.warning("No path found.")


st.title("Campus Pathfinder")
screen = st.radio(
    "Screen",
    ["Building to Building", "Sweep"],
    horizontal=True,
    label_visibility="collapsed",
    key="screen",
)
st.divider()

if screen == "Building to Building":
    route_screen()
else:
    sweep_screen(G, landmarks, snapped, COLORS, ALGORITHMS)
