# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground lost beyond hidden areas (tiles.js drops a triangle whole when its middle lies in one): uv run -q --with numpy --with 'shapely>=2.1' python far/hidden.py <far folder> [place...]"""
import sys, json, gzip, struct, pathlib
import numpy as np, shapely
from shapely import Polygon, unary_union

F = pathlib.Path(sys.argv[1])
D = json.loads((F / "data/index.json").read_text())
T = []
for t in D["tiles"]:
    b = gzip.decompress((F / f"tiles/{t[0]}.tile").read_bytes())
    h = struct.unpack_from("<I", b)[0]
    j = json.loads(b[4 : 4 + h])
    n, m, o = j["n"], j["m"], 4 + h
    p = np.frombuffer(b, "<u2", 4 * n, o).reshape(-1, 4)[:, :2] * 0.01 + (t[1] - 128, t[2] - 128)
    T.append(p[np.frombuffer(b, "<u4" if n > 65535 else "<u2", m, o + 12 * n).reshape(-1, 3)])
T = np.concatenate(T)
a = (T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
T = T[np.abs(a[0][:, 0] * a[1][:, 1] - a[0][:, 1] * a[1][:, 0]) > 0.02]
tree = shapely.STRtree(shapely.points(T.mean(1)))
P = {f.parent.name: json.loads(f.read_text()) for f in sorted((pathlib.Path(__file__).resolve().parent.parent / "parts").glob("*/place.json"))}
rest = 0
for k, d in P.items():
    if k.endswith("_next") or (sys.argv[2:] and k not in sys.argv[2:]) or not d.get("hide"):
        continue
    g = unary_union([shapely.make_valid(Polygon(q)) for q in [d.get("outline") or [], *d["hide"]] if len(q) > 2])
    i = np.unique(tree.query(shapely.get_parts(g), "contains")[1])
    if not len(i):
        continue
    lost = shapely.difference(shapely.polygons(T[i]), g)
    lost = [q for q in shapely.get_parts(unary_union(lost).buffer(-0.15)) if q.area > 0.5]
    rest += 0 if d.get("marks") else sum(q.area for q in lost)  # marks take whole triangles on purpose
    if lost:
        lost.sort(key=lambda q: -q.area)
        print(f"{k:20} {sum(q.area for q in lost):7.1f} m2 in {len(lost)} spots, largest", [(round(q.area, 1), round(q.centroid.x, 1), round(q.centroid.y, 1)) for q in lost[:4]], "marks: meant to go" if d.get("marks") else "")
print(f"{len(T)} ground triangles, {rest:.0f} m2 lost beyond hidden areas")
