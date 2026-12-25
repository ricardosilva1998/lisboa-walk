# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roads and rails of stage 1 from OpenStreetMap (ODbL), only once: parts/roads_plan/cache/roads.json.   python3 parts/roads_plan/fetch.py
Only the lines and their crossings; buildings and the rest are fetched by far/fetch.py."""

import json, pathlib, sys, urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "far"))
from fetch import get

BOX = "38.720,-9.195,38.772,-9.118"  # Marquês and Anjos to beyond the 2a Circular, Sete Rios to Areeiro
f = HERE / "cache/roads.json"
if not f.exists():
    q = f'[out:json][timeout:170][bbox:{BOX}];(way[highway];way[railway];way["area:highway"];way[barrier=kerb];node[highway];node[barrier];node[railway=level_crossing];rel[type=restriction];);out body;>;out skel qt;'
    raw = get("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode())
    d = json.loads(raw)
    assert d["elements"] and "remark" not in d, d.get("remark")
    f.write_bytes(raw)
d = json.loads(f.read_text())["elements"]
print(len(d), "elements,", f.stat().st_size >> 20, "MB,", sum(e["type"] == "way" for e in d), "ways")
