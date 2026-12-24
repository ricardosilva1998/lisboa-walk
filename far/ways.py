# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Every street and named way on foot, a point per metre, for ways.mjs, which walks them all: far/cache/ways.json. Run after build.py when streets changed:
uv run -q --with numpy --with scipy --with rasterio --with pyproj --with "shapely>=2.1" python far/ways.py && node far/ways.mjs"""

import json
import shapely
from osm import HERE, load

nodes, P, REFS, T, L, A = load()
left = set(json.loads((HERE / "data/hide.json").read_text())["left_out"])
area = shapely.Polygon(json.loads((HERE / "data/index.json").read_text())["area"]).buffer(-8)
WALK = "primary secondary tertiary residential living_street unclassified pedestrian steps footway service".split()
out = []
for i, t in T.items():
    k = t.get("highway")
    if (
        k not in WALK
        or i in left
        or t.get("tunnel") not in (None, "no")
        or t.get("area") == "yes"
        or t.get("access") in ("private", "no")
        or t.get("indoor") == "yes"
    ):
        continue
    if k in ("service", "footway") and "name" not in t or k == "footway" and t.get("layer"):
        continue
    for g in shapely.get_parts(shapely.intersection(L[i], area)):
        if g.geom_type == "LineString" and g.length >= 6:
            p = shapely.get_coordinates(shapely.line_interpolate_point(g, range(int(g.length) + 1)))
            out.append([i, k, t.get("name", ""), t.get("bridge") not in (None, "no"), p.round(2).tolist()])
out.sort(key=lambda q: q[4][0][0])
(HERE / "cache/ways.json").write_text(json.dumps(out, separators=(",", ":")))
print(len(out), "ways,", round(sum(len(q[4]) for q in out) / 1000), "km")
