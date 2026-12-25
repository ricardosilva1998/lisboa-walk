# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roads and rails of stages 1 and 2 from OpenStreetMap (ODbL), each box only once: parts/roads_plan/cache/roads*.json.   python3 parts/roads_plan/fetch.py
Only the lines and their crossings; buildings and the rest are fetched by far/fetch.py."""

import json, pathlib, sys, urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "far"))
from fetch import CITY, LAYERS, get

BOX = {
    "roads": "38.720,-9.195,38.772,-9.118",  # Marquês and Anjos to beyond the 2a Circular, Sete Rios to Areeiro
    "roads-east": "38.715,-9.120,38.802,-9.086",  # Beato to Moscavide, the river front
    "roads-north": "38.770,-9.195,38.802,-9.118",  # the airport and what lies west of Olivais
}
for name, box in BOX.items():
    f = HERE / f"cache/{name}.json"
    if not f.exists():
        q = f'[out:json][timeout:170][bbox:{box}];(way[highway];way[railway];way["area:highway"];way[barrier=kerb];node[highway];node[barrier];node[railway=level_crossing];rel[type=restriction];);out body;>;out skel qt;'
        raw = get("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode())
        d = json.loads(raw)
        assert d["elements"] and "remark" not in d, d.get("remark")
        f.write_bytes(raw)
    d = json.loads(f.read_text())["elements"]
    print(name, len(d), "elements,", f.stat().st_size >> 20, "MB,", sum(e["type"] == "way" for e in d), "ways")

# the kerbs of the city's own map (CC0) round every block, one file a piece; cache/pieces.json is PIECES of plan.py
sys.path[:0] = [str(HERE.parents[1] / d) for d in ("tools", "city", "far")]
from map import back

for name, p in json.loads((HERE / "cache/pieces.json").read_text()).items():
    f = HERE / f"cache/blocks-{name}.json"
    if f.exists():
        continue
    lat, lon = zip(*(back(x, y) for x, y in p))
    out = []
    while True:
        q = {"where": "1=1", "geometry": f"{min(lon) - .002},{min(lat) - .002},{max(lon) + .002},{max(lat) + .002}", "geometryType": "esriGeometryEnvelope", "inSR": 4326, "outSR": 4326, "resultOffset": len(out), "resultRecordCount": 1000, "f": "json"}
        d = json.loads(get(CITY + LAYERS["blocks"] + "/query?" + urllib.parse.urlencode(q)))
        out += d["features"]
        if not d.get("exceededTransferLimit"):
            break
    f.write_text(json.dumps(out))
    print(f.name, len(out), "blocks", flush=True)
