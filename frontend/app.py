import streamlit as st
from streamlit_folium import st_folium
from map_view import load_landmarks, build_map

# Must be the first Streamlit call
st.set_page_config(page_title="Campus Pathfinder", layout="wide")

st.title("Campus Pathfinder")
st.divider()


# Layout
col1, col2, col3 = st.columns([1, 4, 1])   # ratios set relative widths
with col1:
    st.write("This goes in the middle column")

    # Create the dropdown for pathfinding algorithm the user would like to use
    option = st.selectbox(
        "PATHFINDING ALGORITHM:",
        ("BFS (Breadth First Search)", "DFS (Depth First Search)", "UCS", "A*"),
        index=None,
        placeholder="Select Algorithm ..."
    )
with col2:
    m = build_map(load_landmarks())
    st_folium(m, height=600, use_container_width=True, returned_objects=[])

with col3:
    st.write("This goes in the middle column")
