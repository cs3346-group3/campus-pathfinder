import json
from html import escape
from pathlib import Path

import folium
from folium.map import CustomPane

LANDMARKS_PATH = Path(__file__).resolve().parent.parent / "data" / "landmarks.json"


def load_landmarks():
    with open(LANDMARKS_PATH, "r") as file:
        data = json.load(file)
    return data


def build_map(landmarks, routes=None):
    """routes: list of dicts with keys name, coords ([[lat, lon], ...]), color."""
    m = folium.Map([43.00897756988349, -81.27271612188628], zoom_start=16)
    for name, data in landmarks.items():
        folium.Marker(
            location=[data["lat"], data["lon"]],
            tooltip=name,
            popup=folium.Popup(name, max_width=250),
            icon=folium.Icon(
                color=data.get("color", "cadetblue"),
                icon=data.get("icon", "location-dot"),
                prefix="fa",
                icon_color="white",
            ),
        ).add_to(m)
    has_routes = False
    for i, r in enumerate(routes or []):
        if not r["coords"]:
            continue
        pane = f"route-{i}"
        CustomPane(pane, z_index=400 + i, pointer_events=True).add_to(m)
        color = escape(r["color"], quote=True)
        label = (
            '<span aria-hidden="true" style="display:inline-block;width:18px;'
            f'height:4px;background:{color};margin-right:5px;vertical-align:middle"></span>'
            f'{escape(r["name"])}'
        )
        layer = folium.FeatureGroup(name=label, overlay=True, show=True).add_to(m)
        # vary weight so overlapping paths stay visible (earlier = thicker, underneath)
        folium.PolyLine(
            r["coords"],
            color=r["color"],
            weight=max(9 - 2 * i, 3),
            opacity=0.85,
            tooltip=r["name"],
            pane=pane,
        ).add_to(layer)
        has_routes = True

    if has_routes:
        folium.LayerControl(collapsed=False).add_to(m)
    return m


if __name__ == "__main__":
    m = build_map(load_landmarks())
    m.save("map.html")
