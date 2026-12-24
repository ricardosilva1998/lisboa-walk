# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The map of an area as one small file for the other parts: every house, street, wall, water edge and tree with its map number, in our metres.   python3 far/plan.py west north
Writes far/cache/plan-<area>.json: {"houses": [...], "streets": [...], "areas": [...], "trees": [[x, y], ...]}
house, area: {"id": "w24341353", "tags": {...}, "outline": [[x, y], ...], "holes": [[...]]}; street (also rails, walls, fences): {"id": 118490306, "tags": {...}, "line": [[x, y], ...]}
The ids are the ones data/hide.json uses: houses with w or r, streets as plain numbers. (c) OpenStreetMap contributors, ODbL."""

import json, sys
import numpy as np, shapely
from osm import HERE, load

flat = lambda c: np.round(np.asarray(c)[:, :2], 2).tolist()
for name in sys.argv[1:]:
    nodes, P, _, T, L, A = load(name)
    out = {
        "houses": [],
        "streets": [],
        "areas": [],
        "trees": [np.round(P[i], 2).tolist() for i, n in nodes.items() if n.get("tags", {}).get("natural") == "tree"],
    }
    for i, (t, g) in A.items():
        for g in (g for g in shapely.get_parts(g) if g.geom_type == "Polygon"):
            house = {"id": i, "tags": t, "outline": flat(g.exterior.coords)} | (
                {"holes": [flat(r.coords) for r in g.interiors]} if g.interiors else {}
            )
            out["houses" if "building" in t or "building:part" in t else "areas"].append(house)
    out["streets"] = [
        {"id": i, "tags": t, "line": flat(L[i].coords)}
        for i, t in T.items()
        if t.keys() & {"highway", "railway", "barrier", "waterway", "man_made"} and "building" not in t
    ]
    f = HERE / f"cache/plan-{name}.json"
    f.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False))
    c = np.array([p for h in out["houses"] for p in h["outline"]])
    print(f, {k: len(v) for k, v in out.items()}, "x", c[:, 0].min(), c[:, 0].max(), "y", c[:, 1].min(), c[:, 1].max(), f.stat().st_size >> 10, "KB")
