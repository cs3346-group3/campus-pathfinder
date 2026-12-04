"""Sweep screen: pick a start and destination anywhere on campus, then watch
BFS, DFS, UCS and A* search the walking graph and compare estimated walk times."""
import streamlit as st
import streamlit.components.v1 as components
from streamlit_folium import st_folium

from map_view import build_map, build_pins, build_sweep_html
from src.algorithms.trace import WALK_M_PER_MIN, nearest_node, trace_all

WHICH = {"Start": "start", "Destination": "destination"}


def _point(G, node, label, lat, lon, snap_m):
    return {"node": node, "label": label, "lat": lat, "lon": lon, "snap_m": snap_m}


def _choose_landmark(which, snapped):
    """selectbox callback: use a named landmark as the start/destination."""
    name = st.session_state[f"sweep_pick_{which}"]
    if name:
        s = snapped[name]
        st.session_state[f"sweep_{which}"] = {
            "node": s["node"], "label": name,
            "lat": s["lat"], "lon": s["lon"], "snap_m": s["snap_m"],
        }


def _clear_run():
    st.session_state["sweep_view"] = "pick"
    st.session_state.pop("sweep_traces", None)


def sweep_screen(G, landmarks, snapped, colors, algorithms):
    ss = st.session_state
    ss.setdefault("sweep_start", None)
    ss.setdefault("sweep_destination", None)
    ss.setdefault("sweep_view", "pick")

    col1, col2 = st.columns([1, 4])

    # The map is drawn first so a click can update the pickers before they appear.
    with col2:
        if ss["sweep_view"] == "pick":
            pins = []
            if ss["sweep_start"]:
                pins.append({**ss["sweep_start"], "color": "green", "icon": "play"})
            if ss["sweep_destination"]:
                pins.append({**ss["sweep_destination"], "color": "red", "icon": "flag"})
            out = st_folium(
                build_map(landmarks),
                feature_group_to_add=build_pins(pins) if pins else None,
                height=520,
                use_container_width=True,
                returned_objects=["last_clicked"],
                key="sweep_pick_map",
            )
            click = (out or {}).get("last_clicked")
            if click and click != ss.get("sweep_last_click"):
                ss["sweep_last_click"] = click
                which = WHICH[ss.get("sweep_mode", "Start")]
                node, d = nearest_node(G, click["lat"], click["lng"])
                ss[f"sweep_{which}"] = _point(
                    G, node, f"Map point ({click['lat']:.4f}, {click['lng']:.4f})",
                    click["lat"], click["lng"], round(d, 1),
                )
                ss[f"sweep_pick_{which}"] = None  # clear the landmark dropdown
                st.rerun()
        else:
            traces = ss["sweep_traces"]
            components.html(
                build_sweep_html(
                    landmarks, ss["sweep_start"], ss["sweep_destination"], traces, colors
                ),
                height=560,
            )

    with col1:
        if ss["sweep_view"] == "pick":
            st.radio(
                "Next map click sets:",
                list(WHICH),
                key="sweep_mode",
                help="Click anywhere on the map to drop a point, or pick a landmark below.",
            )
            for label, which in WHICH.items():
                st.selectbox(
                    f"{label.upper()}:",
                    sorted(snapped),
                    index=None,
                    placeholder=f"Landmark ... or click map",
                    key=f"sweep_pick_{which}",
                    on_change=_choose_landmark,
                    args=(which, snapped),
                )
                p = ss[f"sweep_{which}"]
                if p:
                    st.caption(f"{label}: {p['label']}")
                    if p["snap_m"] > 100:
                        st.warning(f"That point is {p['snap_m']:.0f} m from the nearest walkway.")

            a, b = ss["sweep_start"], ss["sweep_destination"]
            same = bool(a and b and a["node"] == b["node"])
            if same:
                st.warning("Start and destination snap to the same spot.")
            if st.button("Run sweep", disabled=not (a and b) or same, type="primary"):
                with st.spinner("Running all four algorithms ..."):
                    ss["sweep_traces"] = trace_all(G, a["node"], b["node"], algorithms)
                ss["sweep_view"] = "run"
                st.rerun()
        else:
            st.markdown(f"**From:** {ss['sweep_start']['label']}")
            st.markdown(f"**To:** {ss['sweep_destination']['label']}")
            st.button("← Change points", on_click=_clear_run)

    if ss["sweep_view"] == "run":
        traces = ss["sweep_traces"]
        st.caption(
            f"Estimated walk time = route distance / {WALK_M_PER_MIN} m per minute. "
            "Each algorithm's route appears on the map when its search finishes."
        )
        cols = st.columns(len(traces))
        for c, t in zip(cols, traces):
            with c:
                st.markdown(
                    f"<h4 style='border-bottom:4px solid {colors[t['name']]};"
                    f"padding-bottom:4px'>{t['name']}</h4>",
                    unsafe_allow_html=True,
                )
                if t["distance"] is None:
                    st.warning("No path found.")
                else:
                    st.metric("Estimated walk time", f"{t['minutes']:.1f} min")
                    st.metric("Distance", f"{t['distance']:.0f} m")
                    st.metric("Nodes expanded", t["nodes_expanded"])
                    st.metric("Runtime", f"{t['runtime_ms']:.2f} ms")
