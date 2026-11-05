import json
from pathlib import Path

import folium

LANDMARKS_PATH = Path(__file__).resolve().parent.parent / "data" / "landmarks.json"


def load_landmarks():
    with open(LANDMARKS_PATH, "r") as file:
        data = json.load(file)
    return data


def build_map(landmarks):
    m = folium.Map([43.00897756988349, -81.27271612188628], zoom_start=16)
    for name, coords in landmarks.items():
        folium.Marker(
            location=[coords["lat"], coords["lon"]],
            tooltip=name,
            popup=name,
            icon=folium.Icon(icon="cloud"),
        ).add_to(m)
    return m


if __name__ == "__main__":
    m = build_map(load_landmarks())
    m.save("map.html")