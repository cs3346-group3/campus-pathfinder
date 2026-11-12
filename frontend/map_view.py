import json
from pathlib import Path

import folium

LANDMARKS_PATH = Path(__file__).resolve().parent.parent / "data" / "landmarks.json"


def load_landmarks():
    with open(LANDMARKS_PATH, "r") as file:
        data = json.load(file)
    return data


def build_map(landmarks, route=None):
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
    if route:
       folium.PolyLine(route, color="blue", weight=5).add_to(m)
    return m


if __name__ == "__main__":
    m = build_map(load_landmarks())
    m.save("map.html")