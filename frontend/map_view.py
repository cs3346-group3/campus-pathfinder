import json
from html import escape
from pathlib import Path

import folium
from folium.map import CustomPane

LANDMARKS_PATH = Path(__file__).resolve().parent.parent / "data" / "landmarks.json"
CAMPUS_CENTER = [43.00897756988349, -81.27271612188628]


def load_landmarks():
    with open(LANDMARKS_PATH, "r") as file:
        data = json.load(file)
    return data


def _add_landmarks(m, landmarks):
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


def build_map(landmarks, routes=None):
    """routes: list of dicts with keys name, coords ([[lat, lon], ...]), color."""
    m = folium.Map(CAMPUS_CENTER, zoom_start=16)
    _add_landmarks(m, landmarks)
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


def build_pins(pins):
    """Start/destination markers for the Sweep screen's pick map.

    pins: list of dicts with keys label, lat, lon, color, icon.
    Pass the result to st_folium(feature_group_to_add=...) so the map does not
    reload (and lose its zoom) every time a pin moves.
    """
    group = folium.FeatureGroup(name="Selected points")
    for p in pins:
        folium.Marker(
            [p["lat"], p["lon"]],
            tooltip=p["label"],
            icon=folium.Icon(color=p["color"], icon=p["icon"], prefix="fa"),
        ).add_to(group)
    return group


# ----------------------------------------------------------------------------
# Sweep playback. The whole animation runs in the browser (no Streamlit reruns),
# so it stays smooth. Jinja treats Element text as a template, hence the raw block.
# ----------------------------------------------------------------------------
_SWEEP_JS = r"""
{% raw %}
window.addEventListener('load', function () {
  var map = __MAP__;
  var D = __DATA__;
  var algos = D.algos, maxLen = 0;
  algos.forEach(function (a) {
    a.markers = []; a.shown = 0; a.line = null; a.on = true;
    maxLen = Math.max(maxLen, a.explored.length);
  });
  var step = 0, playing = false, speed = 60, lastTs = null;

  var css = document.createElement('style');
  css.textContent =
    '.sweep-panel{background:#fff;padding:10px 12px;border-radius:8px;box-shadow:0 1px 6px rgba(0,0,0,.35);' +
    'font:13px/1.35 system-ui,sans-serif;color:#1c2a2e;width:330px}' +
    '.sweep-panel b.t{font-size:14px}' +
    '.sweep-panel .row{display:flex;gap:6px;align-items:center;margin:6px 0}' +
    '.sweep-panel button{font:inherit;padding:4px 9px;border:1px solid #bbb;border-radius:6px;background:#f6f7f4;cursor:pointer}' +
    '.sweep-panel button.go{background:#0b6e75;color:#fff;border-color:#0b6e75;font-weight:600}' +
    '.sweep-panel input[type=range]{flex:1}' +
    '.sweep-panel table{border-collapse:collapse;width:100%;margin-top:4px}' +
    '.sweep-panel td{padding:3px 4px;border-top:1px solid #e3e7e5;vertical-align:middle}' +
    '.sweep-panel td.n{text-align:right;font-variant-numeric:tabular-nums}' +
    '.sweep-panel tr.best td{background:#e9f5ec;font-weight:600}' +
    '.sweep-panel .sw{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px;vertical-align:-1px}';
  document.head.appendChild(css);

  var panel = L.DomUtil.create('div', 'sweep-panel');
  panel.innerHTML =
    '<b class="t">Sweep</b> <span style="color:#5b6b70">nodes expanded so far</span>' +
    '<div class="row"><button id="sw-restart" title="Restart">&#8634;</button>' +
    '<button id="sw-back" title="Back 10 nodes">&#9664;</button>' +
    '<button id="sw-play" class="go">Play</button>' +
    '<button id="sw-fwd" title="Forward 10 nodes">&#9654;</button>' +
    '<select id="sw-speed" style="margin-left:auto">' +
    '<option value="15">Slow</option><option value="60" selected>Normal</option>' +
    '<option value="200">Fast</option><option value="600">Very fast</option></select></div>' +
    '<div class="row"><input id="sw-slider" type="range" min="0" max="' + maxLen + '" value="0"></div>' +
    '<table id="sw-table"></table>';
  var Ctl = L.Control.extend({
    options: { position: 'topright' },
    onAdd: function () {
      L.DomEvent.disableClickPropagation(panel);
      L.DomEvent.disableScrollPropagation(panel);
      return panel;
    }
  });
  new Ctl().addTo(map);

  var table = panel.querySelector('#sw-table');
  algos.forEach(function (a) {
    var tr = document.createElement('tr');
    var cb = document.createElement('input');
    cb.type = 'checkbox'; cb.checked = true;
    cb.addEventListener('change', function () { a.on = cb.checked; applyVisibility(a); render(); });
    var c1 = document.createElement('td');
    c1.appendChild(cb);
    var c2 = document.createElement('td');
    c2.innerHTML = '<span class="sw" style="background:' + a.color + '"></span>' + a.name;
    a.cellN = document.createElement('td'); a.cellN.className = 'n';
    a.cellR = document.createElement('td'); a.cellR.className = 'n';
    tr.appendChild(c1); tr.appendChild(c2); tr.appendChild(a.cellN); tr.appendChild(a.cellR);
    a.row = tr;
    table.appendChild(tr);
  });

  function applyVisibility(a) {
    a.markers.forEach(function (m) { if (a.on) { m.addTo(map); } else { map.removeLayer(m); } });
    if (!a.on && a.line) { map.removeLayer(a.line); }
  }

  function render() {
    var s = Math.floor(step), allDone = s >= maxLen, bestMin = Infinity;
    algos.forEach(function (a) {
      var target = Math.min(s, a.explored.length);
      while (a.shown < target) {
        var mk = L.circleMarker(a.explored[a.shown], {
          radius: 3, weight: 0, color: a.color, fillColor: a.color, fillOpacity: 0.55
        });
        if (a.on) { mk.addTo(map); }
        a.markers.push(mk); a.shown++;
      }
      while (a.shown > target) { map.removeLayer(a.markers.pop()); a.shown--; }
      var done = s >= a.explored.length;
      if (a.path && done && a.on) {
        if (!a.line) { a.line = L.polyline(a.path, { color: a.color, weight: 6, opacity: 0.9 }); }
        a.line.addTo(map);
      } else if (a.line) { map.removeLayer(a.line); }
      a.cellN.textContent = target;
      a.cellR.textContent = !done ? 'searching…' :
        (a.path ? a.minutes.toFixed(1) + ' min · ' + Math.round(a.distance) + ' m' : 'no path');
      if (done && a.path) { bestMin = Math.min(bestMin, a.minutes); }
    });
    algos.forEach(function (a) {
      var isBest = allDone && a.path && a.minutes === bestMin;
      a.row.className = isBest ? 'best' : '';
    });
    panel.querySelector('#sw-slider').value = s;
  }

  function tick(ts) {
    if (!playing) { return; }
    if (lastTs === null) { lastTs = ts; }
    step = Math.min(maxLen, step + speed * (ts - lastTs) / 1000);
    lastTs = ts;
    render();
    if (step >= maxLen) { setPlaying(false); return; }
    requestAnimationFrame(tick);
  }
  function setPlaying(p) {
    playing = p; lastTs = null;
    panel.querySelector('#sw-play').textContent = p ? 'Pause' : 'Play';
    if (p) { if (step >= maxLen) { step = 0; } requestAnimationFrame(tick); }
  }

  panel.querySelector('#sw-play').addEventListener('click', function () { setPlaying(!playing); });
  panel.querySelector('#sw-restart').addEventListener('click', function () { setPlaying(false); step = 0; render(); });
  panel.querySelector('#sw-back').addEventListener('click', function () { setPlaying(false); step = Math.max(0, Math.floor(step) - 10); render(); });
  panel.querySelector('#sw-fwd').addEventListener('click', function () { setPlaying(false); step = Math.min(maxLen, Math.floor(step) + 10); render(); });
  panel.querySelector('#sw-speed').addEventListener('change', function (e) { speed = +e.target.value; });
  panel.querySelector('#sw-slider').addEventListener('input', function (e) { setPlaying(false); step = +e.target.value; render(); });

  map.fitBounds([D.start, D.goal], { padding: [90, 90] });
  render();
});
{% endraw %}
"""


def build_sweep_html(landmarks, start, goal, traces, colors):
    """Self-contained HTML map that replays the four searches in the browser.

    start / goal: dicts with lat, lon, label.  traces: output of trace_all().
    colors: {algorithm name: hex colour}.
    """
    m = folium.Map(CAMPUS_CENTER, zoom_start=16, prefer_canvas=True)
    _add_landmarks(m, landmarks)
    for p, color, icon in ((start, "green", "play"), (goal, "red", "flag")):
        folium.Marker(
            [p["lat"], p["lon"]],
            tooltip=p["label"],
            icon=folium.Icon(color=color, icon=icon, prefix="fa"),
            z_index_offset=1000,
        ).add_to(m)

    payload = {
        "start": [start["lat"], start["lon"]],
        "goal": [goal["lat"], goal["lon"]],
        "algos": [
            {
                "name": t["name"],
                "color": colors[t["name"]],
                "explored": t["explored_coords"],
                "path": t["path_coords"],
                "minutes": t["minutes"],
                "distance": t["distance"],
            }
            for t in traces
        ],
    }
    data = json.dumps(payload).replace("</", "<\\/")
    js = _SWEEP_JS.replace("__MAP__", m.get_name()).replace("__DATA__", data)
    m.get_root().script.add_child(folium.Element(js))
    return m.get_root().render()


if __name__ == "__main__":
    m = build_map(load_landmarks())
    m.save("map.html")
