import json
from pathlib import Path

import folium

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
    for i, r in enumerate(routes or []):
        if not r["coords"]:
            continue
        # vary weight so overlapping paths stay visible (earlier = thicker, underneath)
        folium.PolyLine(
            r["coords"],
            color=r["color"],
            weight=max(9 - 2 * i, 3),
            opacity=0.85,
            tooltip=r["name"],
        ).add_to(m)

    if routes:
        items = "".join(
            f"<div style='margin:2px 0'><span style='display:inline-block;width:22px;"
            f"height:4px;background:{r['color']};margin-right:6px;vertical-align:middle'></span>"
            f"{r['name']}</div>"
            for r in routes
        )
        legend = (
            "<div style='position:fixed;bottom:25px;left:25px;z-index:9999;background:white;"
            "padding:8px 12px;border:1px solid #888;border-radius:6px;font-size:13px;"
            f"color:#222'><b>Algorithms</b>{items}</div>"
        )
        m.get_root().html.add_child(folium.Element(legend))
    return m


if __name__ == "__main__":
    m = build_map(load_landmarks())
    m.save("map.html")