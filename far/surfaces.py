# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Checks the built ground (cache/mesh.npz) for what the first review found. Run after build.py:
uv run -q --with numpy --with scipy --with "shapely>=2.1" --with rasterio --with pyproj python far/surfaces.py"""

import json
import numpy as np, shapely
from ground import HERE, sample
from osm import kind, load, places

KINDS = json.loads((HERE / "data/index.json").read_text())["kinds"]
K = {k: i for i, k in enumerate(KINDS)}
M = np.load(HERE / "cache/mesh.npz")
X, k = M["X"].astype(float), M["K"]
HIDE = json.loads((HERE / "data/hide.json").read_text())
_, _, _, T, L, A = load()
n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
flat = n[:, 2] > 1e-4
area = np.abs(n[:, 2]) / 2
slope = np.hypot(n[:, 0], n[:, 1]) / np.maximum(n[:, 2], 1e-6)
bad = []
AREA = shapely.Polygon(json.loads((HERE / "data/index.json").read_text())["area"]).buffer(-5)

road = flat & np.isin(k, [K[q] for q in ("asphalt", "sett", "tram")])
steep = road & (slope > 0.4)
c = X[:, :, :2].mean(1)
worst = np.argsort(-(area * steep))[:5]
print(f"road surface steeper than 40%: {area[steep].sum():.0f} of {area[road].sum():.0f} m2; biggest at", c[worst].round().tolist())
if area[steep].sum() > 0.01 * area[road].sum():
    bad.append("steep roads")

low = (k != K["stone"]) & (X[:, :, 2].mean(1) < sample(np.load(HERE / "cache/graded.npz")["z"], *c[:, :2].T) + 0.5)  # bridges and jetties are not cut, and a kerb stone may reach a hand over the border
for name, o in places().items():  # after hiding by the middle of each triangle nothing may stick out or be missing
    if not AREA.contains(o):
        continue
    near = np.flatnonzero(flat & low & (area > 0) & shapely.dwithin(o, shapely.points(c), 40))
    tri = shapely.polygons(X[near][:, :, :2])
    inner = shapely.contains_xy(o, *c[near].T)
    part = shapely.area(shapely.intersection(tri, o))
    off = np.where(inner, shapely.area(tri) - part, part)
    print(f"{name}: {off[~inner].sum():.1f} m2 stays inside, {off[inner].sum():.1f} m2 lost outside, border {o.length:.0f} m, biggest {off.max():.1f}")
    if off.sum() > max(5, 0.01 * o.length) or off.max() > 1:
        bad.append("hide list: " + name)

seen, seen_k = X[flat], k[flat]
if "tube" in M:  # floors of road tunnels: not ground, but streets
    seen, seen_k = np.concatenate([seen, M["tube"][M["tube_kind"] == K["asphalt"]]]), np.append(seen_k, M["tube_kind"][M["tube_kind"] == K["asphalt"]])
tree = shapely.STRtree(shapely.polygons(seen[:, :, :2]))
kinds, z = seen_k, seen[:, :, 2].mean(1)


def at(p):  # surfaces at a point, lowest first
    i = tree.query(shapely.Point(p), "within")
    return [(KINDS[kinds[j]], round(float(z[j]), 1)) for j in i[np.argsort(z[i])]]


OPEN = {
    "car": {"asphalt", "sett", "tram", "lane", "rail", "square", "pavement", "steps"},
    "walk": {"square", "path", "lane", "asphalt", "sett", "tram", "tram_up", "pavement", "steps", "rail"},
}
missing = total = 0
where = []
for i, t in T.items():
    q = kind(t)
    if q not in OPEN or i in HIDE["left_out"] or (HERE / "data/area.json").exists() and t.get("highway") == "service" and str(t.get("level", "")).startswith("-") or L[i].length < 12:  # the last but one: a car park below ground, as in build.py
        continue
    ring = t.get("area") == "yes"  # a square: one point inside, not its edge
    for s in [6] if ring else np.arange(6, L[i].length - 5, 25):
        p = A[f"w{i}"][1].representative_point() if ring and f"w{i}" in A else L[i].interpolate(s)
        if not AREA.contains(p):
            continue
        total += 1
        if not any(kk in OPEN[q] for kk, _ in at(p)):
            missing += 1
            where.append((i, t.get("name", "-"), round(p.x), round(p.y), at(p)[:2]))
import collections

by = collections.Counter(q[0] for q in where)
print(
    f"points on car and pedestrian streets without a street under them: {missing} of {total};",
    [
        (
            i,
            m,
            T[i].get("name", "-"),
            {q: v for q, v in T[i].items() if q in ("highway", "area", "tunnel", "covered", "layer", "bridge")},
            next(q[2:] for q in where if q[0] == i),
        )
        for i, m in by.most_common(40)
    ],
)
if missing > 0.005 * total:
    bad.append("missing streets")
high = [
    (i, round(L[i].length))
    for i, t in T.items()
    if kind(t) in ("foot", "steps")
    and t.get("bridge") not in (None, "no")
    and AREA.contains(L[i])
    and i not in HIDE["left_out"]
    and len(a := at(L[i].interpolate(0.5, normalized=True))) > 1
    and a[-1][1] - a[0][1] > 9
]
print("footbridges more than 9 m above the ground (look at each):", high)
print("FAIL: " + ", ".join(bad) if bad else "OK")
raise SystemExit(bool(bad))
