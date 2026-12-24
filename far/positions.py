# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Are the streets where they should be? Compares the finished tiles with sources they were not made from.   uv run -q --with numpy --with scipy --with "shapely>=2.1" --with rasterio --with pyproj python far/positions.py
1. 50 random crossings of the map against the crossings in the city's own street survey (CC0), 2. the surface and its height at each of them, 3. Rossio's west road against layout.json, 4. streets running through houses of the city's survey."""

import collections, json, random, sys
import numpy as np, shapely
from scipy.spatial import cKDTree
from osm import HERE, city as layer, kind, load, xy

sys.path.insert(0, str(HERE.parent / "tools"))
from height import height

M = np.load(HERE / "cache/mesh.npz")
X, K = M["X"].astype(float), M["K"]
KINDS = json.loads((HERE / "data/index.json").read_text())["kinds"]
flat = K != KINDS.index("stone")
X, K = X[flat], K[flat]
tree = shapely.STRtree(shapely.polygons(X[:, :, :2]))


def surface(x, y):  # every surface at a point: (kind, height)
    out = []
    for i in tree.query(shapely.Point(x, y), "intersects"):
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = X[i]
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) > 1e-6:
            u, v = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / d, ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / d
            out.append((KINDS[K[i]], u * z0 + v * z1 + (1 - u - v) * z2))
    return out


_, P, REFS, T, L, A = load()
arms = collections.Counter()
names = collections.defaultdict(set)
for i, t in T.items():
    if kind(t) == "car" and t["highway"] != "service" and t.get("bridge") is None:
        for k, n in enumerate(REFS[i]):
            arms[n] += 1 if k in (0, len(REFS[i]) - 1) else 2
            names[n].add(t.get("name"))
ends, along = collections.Counter(), []
for f in layer("levels"):
    for q in f["geometry"]["paths"]:
        along.append(np.column_stack(xy([v[1] for v in q], [v[0] for v in q])))
        ends[tuple(q[0][:2])] += 1
        ends[tuple(q[-1][:2])] += 1
city = np.array([xy(b, a) for (a, b), n in ends.items() if n >= 3])
near = cKDTree(city)
lines = cKDTree(np.concatenate(along))
area = shapely.Polygon(json.loads((HERE / "data/index.json").read_text())["area"]).buffer(-30)
pick = [n for n, c in arms.items() if c >= 3 and len(names[n]) > 1 and area.contains(shapely.Point(P[n]))]
random.seed(7)
pick = random.sample(sorted(pick), min(50, len(pick)))
every = np.array([P[n] for n, c in arms.items() if c >= 3 and area.contains(shapely.Point(P[n]))])
d, i = near.query(every)
off = np.median(
    (city[i] - every)[d < 8], 0
)  # the city's street lines are all drawn a little to one side (its houses are not, they agree with the map)
at = np.array([P[n] for n in pick]) + off
d, _ = lines.query(at)
dn, _ = near.query(at)
print(f"the city draws its street lines {off.round(1)} m from ours, everywhere the same; taken out below")
bad = 0
dz = []
for n, e in zip(pick, d):
    s = surface(*P[n])
    g = height(*P[n])[0][0]
    low = min(s, key=lambda q: q[1]) if s else ("nothing", np.nan)
    dz.append(low[1] - g)
    ok = low[0] in ("asphalt", "sett", "tram", "lane")
    bad += not ok
    print(
        f"{P[n][0]:8.1f} {P[n][1]:8.1f}  off {e:5.1f} m  {low[0]:9} z {low[1]:6.2f}  scan {g:6.2f}  ",
        " / ".join(sorted(q or "-" for q in names[n])),
        "" if ok else "  <-- not a street",
    )
dz = np.array(dz)
print(
    f"{len(pick)} crossings: median {np.median(d):.1f} m from the nearest city street line, {np.mean(d < 3):.0%} within 3 m, worst {d.max():.1f}; median {np.median(dn):.1f} m from the nearest city crossing; {bad} not on a street surface; height off the scan: median {np.nanmedian(np.abs(dz)):.2f} m, worst {np.nanmax(np.abs(dz)):.2f} m ({np.isfinite(dz).sum()} measured)"
)
row = [(x, surface(x, -50)) for x in np.arange(-47, 25, 0.1)]
road = [x for x, s in row if s and s[0][0] in ("asphalt", "sett", "tram")]
west = [x for x in road if x < -15]
print(
    "Rossio, y -50: west road",
    round(min(west), 1),
    "to",
    round(max(west), 1),
    "(layout.json: -33.4 to -22.4)",
    "| height at the column",
    surface(4, 4),
)
lay = json.loads((HERE.parent / "layout.json").read_text())["west_road"]["x"]
own = [g for t, g in A.values() if t.get("building")]
houses = [
    shapely.make_valid(shapely.Polygon(np.column_stack(xy(np.array(f["geometry"]["rings"][0])[:, 1], np.array(f["geometry"]["rings"][0])[:, 0]))))
    for f in layer("houses")
    if f["geometry"].get("rings") and len(f["geometry"]["rings"][0]) > 3
]
T_ = shapely.STRtree(houses)
move = [
    (h.centroid.x - g.centroid.x, h.centroid.y - g.centroid.y)
    for g in own
    for h in T_.geometries[T_.query(g, "intersects")]
    if 0.85 < h.area / g.area < 1.18 and h.intersection(g).area > 0.75 * g.area
]
print(f"{len(move)} houses in both surveys: shift {np.median(move, 0).round(2)} m")
street = np.isin(K, [KINDS.index(k) for k in ("asphalt", "sett")])
a = shapely.area(tree.geometries)
c = shapely.points(X[street, :, :2].mean(1))
hit = np.unique(shapely.STRtree(c).query(houses, "contains")[1])
share = a[street][hit].sum() / a[street].sum()
print(f"carriageway inside houses of the city survey: {share:.1%}")
assert (
    np.mean(d < 3) > 0.9
    and bad <= 2
    and np.nanmedian(np.abs(dz)) < 0.3
    and abs(min(west) - lay[0]) < 1.5
    and abs(max(west) - lay[1]) < 1.5
    and share < 0.03
), "streets are off"
print("OK")
