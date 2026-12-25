# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The land round a small city (small.py): a ring from its edge to 1000 m from its middle -> data/outside.json as outside.py writes it, and data/ends.json, where its streets stop: x, y, z, direction, width.
At the inner side it runs in under the ground of the tiles, at the outer side it has exactly the heights of the big city's far/data/outside.json, which the page leaves out inside the ring.
Runs in the folder of the small city, after build.py; far/small.sh does it."""

import json, math, sys
import numpy as np, shapely
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
from ground import AREA, HERE, sample
from osm import kind, load, width

OUTER, BIG = 1000, (HERE / "cache/around.npz").resolve().parents[1] / "data/outside.json"
own_area = json.loads((HERE / "data/area.json").read_text())
PIECE = "polygon" in own_area  # a piece that joins the big city: a belt of 600 m round its other sides
if PIECE:
    BELT = 600
    (x, y), r = shapely.get_coordinates(AREA.centroid)[0], 0
    OUTER = int(max(np.hypot(*(shapely.get_coordinates(AREA) - (x, y)).T)) + 1.5 * BELT)
    CITY = shapely.Polygon([p[:2] for p in json.loads((HERE.parent / "parts/edge/city.json").read_text())])  # where the big city has its own ground
else:
    x, y, r = own_area["circle"]
S = np.load(HERE / "cache/around.npz")
x0, y0, _, _, cell = (int(v) for v in S["box"])
i, j = int((x - OUTER - 100 - x0) // cell), int((y - OUTER - 100 - y0) // cell)
n = int((2 * OUTER + 200) // cell)
scan = S["ground"][j : j + n, i : i + n]
known = np.isfinite(scan)
scan = nd.gaussian_filter(np.nan_to_num(scan), 5) / np.maximum(nd.gaussian_filter(known.astype(np.float32), 5), 1e-3)  # 20 m
at = lambda p: nd.map_coordinates(scan, [(p[:, 1] - y0) / cell - 0.5 - j, (p[:, 0] - x0) / cell - 0.5 - i], order=1, mode="nearest")
J = json.loads(BIG.read_text())
V = np.array(J["points"]).reshape(-1, 3)
T = V[np.array(J["triangles"]).reshape(-1, 3)]
T = T[np.hypot(*(T[:, :, :2].mean(1) - (x, y)).T) < OUTER + 2000]


def big(p):  # the land as the page draws it
    q, t = shapely.STRtree(shapely.polygons(T[:, :, :2])).query(shapely.points(p), "intersects")
    m = np.cross(T[t, 1] - T[t, 0], T[t, 2] - T[t, 0])
    z = np.full(len(p), np.nan)
    z[q] = T[t, 0, 2] - ((p[q] - T[t, 0, :2]) * m[:, :2]).sum(1) / m[:, 2]
    out = ~np.isfinite(z)
    if PIECE:  # its land ends some metres before the big city's own ground
        z[out] = at(p[out])
        river = z < -8.4  # no land of the big city there but water: the belt goes on under it
        assert (river | ~out | shapely.dwithin(CITY, shapely.points(p), 80)).all(), "the belt reaches beyond the land of the big city"
        z[out & river] = -12
    assert np.isfinite(z).all(), "the ring reaches beyond the land of the big city"
    return z


Z = np.load(HERE / "cache/graded.npz")["z"]
P = []
if PIECE:
    grown = lambda q: AREA.buffer(q, join_style="mitre")
    for q in (-3, 4, 16, 34, 58, 90, 130, 180, 240, 310, 390, 480, BELT):  # coarser further out: nobody walks there
        P.append(shapely.get_coordinates(shapely.segmentize(grown(q).exterior, 7 if q < 20 else 24 if q < 130 else 48))[:-1])
    P = [p[~shapely.contains_xy(CITY.buffer(-3), *p.T)] for p in P]
    P.append(shapely.get_coordinates(shapely.segmentize(shapely.intersection(shapely.LineString(CITY.exterior.coords), shapely.difference(grown(BELT), AREA.buffer(3))), 12)))  # along the big city's edge
    P = np.unique(np.round(np.concatenate(P), 2), axis=0)
    off, rim = shapely.distance(AREA, shapely.points(P)), shapely.distance(grown(BELT).exterior, shapely.points(P))
    w = np.maximum(np.clip(1 - rim / 250, 0, 1), np.clip(1 - shapely.distance(CITY, shapely.points(P)) / 60, 0, 1) * (off > 5))
    near_, just = shapely.contains_xy(AREA, *P.T), off < 5
else:
    for q in (r - 3, r + 4, *range(r + 16, OUTER - 10, 24), OUTER):
        k = max(96, round(2 * math.pi * q / (7 if q < r + 20 else 24)))
        a = (np.arange(k) + (q // 24 % 2) / 2) * 2 * math.pi / k
        P.append(np.column_stack([x + q * np.cos(a), y + q * np.sin(a)]))
    far_ = np.concatenate([np.full(len(p), np.hypot(*(p[0] - (x, y)))) for p in P])
    P = np.concatenate(P)
    w = np.clip((far_ - (OUTER - 250)) / 250, 0, 1)
    near_, just = far_ < r, far_ < r + 5
own = np.minimum.reduce([sample(Z, *(P + d).T) for d in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3))])  # in a 6 m square, the lowest
h = at(P) * (1 - w)
h[w > 0] += big(P[w > 0]) * w[w > 0]
h = np.where(near_, own - 0.5, np.where(just, own - 0.15, h))
F = Delaunay(P).simplices
c = P[F].mean(1)
F = F[~shapely.contains_xy(AREA.buffer(-3), *c.T) & ~shapely.contains_xy(CITY.buffer(-1), *c.T) if PIECE else np.hypot(*(c - (x, y)).T) > r - 3]
t = P[F]
turn = (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0]) < 0
F[turn] = F[turn][:, ::-1]
(HERE / "data/outside.json").write_text(json.dumps({"points": np.round(np.column_stack([P, h]), 1).ravel().tolist(), "triangles": F.ravel().tolist()}, separators=(",", ":")))
edge = LinearNDInterpolator(P, h)
q = shapely.get_coordinates(shapely.segmentize(AREA.buffer(-0.5).exterior, 5)) if PIECE else np.column_stack([x + (r - 0.5) * np.cos(a := np.linspace(0, 2 * math.pi, 1200)), y + (r - 0.5) * np.sin(a)])
over = edge(q) - sample(Z, *q.T)
print(f"ring: {len(P)} points, {len(F)} triangles; against the ground at the edge {np.nanpercentile(over, 1):+.1f} to {np.nanpercentile(over, 99):+.1f} m")

# where a street stops: a fence across it, a metre inside the edge
nodes, _, _, ways, L, A = load()
line_of = lambda ring: shapely.LineString(ring.coords)  # a difference with a closed ring comes back empty
rim, ends = shapely.difference(line_of(AREA.buffer(-1.2).exterior), CITY.buffer(3)) if PIECE else shapely.Point(x, y).buffer(r - 1.2, quad_segs=64).exterior, []
for i, t in ways.items():
    k = kind(t)
    if k is None or t.get("area") == "yes" or t.get("bridge") not in (None, "no"):
        continue
    for p in shapely.get_parts(shapely.intersection(L[i], rim)):
        if p.geom_type != "Point":
            continue
        s = L[i].project(p)
        a, b = L[i].interpolate(max(s - 1, 0)), L[i].interpolate(s + 1)
        ends.append([round(p.x, 2), round(p.y, 2), round(float(sample(Z, p.x, p.y)), 2), round(math.atan2(b.y - a.y, b.x - a.x), 3), round((width(t)[1] + 5) if k == "car" else 4, 1)])
(HERE / "data/ends.json").write_text(json.dumps(ends))
print(len(ends), "streets and paths stop at the edge")
