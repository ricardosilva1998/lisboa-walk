# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The land beyond the edges of far/: far/data/outside.json (points x y z, triangles). Heights from the laser scan as far as it reaches (cache/around.npz, made by around.py), hills by eye further out; the shore from the scan, beyond it and on the far bank rough points set by hand.
python3 tools/slot.py uv run -q --with numpy --with scipy --with rasterio --with pyproj --with "shapely>=2.1" python far/outside.py   (1.8 GB)"""

import json
import numpy as np, shapely
from scipy import ndimage as nd
from rasterio.features import shapes
from rasterio.transform import Affine
from scipy.spatial import Delaunay, cKDTree
from shapely import Polygon
from ground import CORNERS, HERE, sample
from osm import xy

# the hills one sees from the city, by eye: Monsanto twice, Ajuda, Sintra, the heights of Odivelas and Loures
HILLS = [(38.728, -9.186 - 0.012, 110, 1300), (38.738, -9.208, 90, 1200), (38.712, -9.205, 35, 900), (38.787, -9.39, 420, 3800), (38.815, -9.20, 190, 3000), (38.86, -9.13, 210, 3600)]
to = lambda pts: np.column_stack(xy(*np.array(pts).T))
area = Polygon(CORNERS)
z = np.load(HERE / "cache/graded.npz")["z"]
NORTH = [
    (38.6972, -9.1846),
    (38.700, -9.200),
    (38.697, -9.213),
    (38.69257, -9.22013),  # the shore as it leaves the map west of the tower
    (38.69308, -9.22519),
    (38.6950, -9.230),
    (38.6965, -9.243),
    (38.6925, -9.260),
    (38.672, -9.33),
    (38.90, -9.42),
    (38.92, -9.00),
    (38.80, -9.090),
    (38.770, -9.0925),
    (38.750, -9.097),
    (38.732, -9.107),
    (38.7215, -9.1155),
    (38.7150, -9.1215),
    (38.7118, -9.1253),
    (38.716, -9.15),
]
SOUTH = [
    (38.660, -9.262),
    (38.6735, -9.237),
    (38.6775, -9.208),
    (38.6790, -9.190),
    (38.6815, -9.172),
    (38.6855, -9.156),
    (38.6885, -9.1475),
    (38.6860, -9.1430),
    (38.6760, -9.1390),
    (38.6600, -9.120),
    (38.6630, -9.075),
    (38.700, -8.980),
    (38.55, -8.90),
    (38.50, -9.24),
]
BANK = shapely.union_all([Polygon(q) for q in json.loads((HERE / "data/hide.json").read_text())["backdrop_left_out"]])  # Cristo Rei brings its own bank
GAP = BANK.buffer(-150)  # the backdrop runs on under its edge, lower, so that no water shows between them
north, south = Polygon(to(NORTH)), Polygon(to(SOUTH))
# where the laser has looked its own shore counts, water is flat at -10.3 there: harbours and mudflats narrower than 60 m do not matter from above
S = np.load(HERE / "cache/around.npz")
x0, y0, _, _, cell = (int(v) for v in S["box"])
outline = lambda m: shapely.union_all([shapely.geometry.shape(q) for q, v in shapes(m.astype(np.uint8), m, transform=Affine(cell, 0, x0, 0, cell, y0)) if v]).simplify(20)
known = nd.binary_closing(np.isfinite(S["ground"]), iterations=7)  # small gaps in the scan are not its edge
dry = nd.binary_opening(nd.binary_closing(S["ground"] > -9.9, iterations=7), iterations=7)
looked = outline(nd.binary_erosion(known, iterations=30)).difference(shapely.box(-1e5, -1e5, 1e5, south.bounds[3] + 60)).union(shapely.box(1500, -2300, 9600, 9000).intersection(outline(nd.binary_erosion(known, iterations=30))))
north = max(shapely.get_parts(shapely.union_all([north.difference(looked), outline(dry).intersection(looked)]).buffer(15).buffer(-15)), key=lambda q: q.area)
water = north.boundary  # with the edge of the map cut out next, this is still the true shore
north = north.difference(area)
edge = shapely.get_coordinates(shapely.segmentize(area.exterior, 6))
land_edge = sample(z, *edge.T)
hi = (land_edge > -8.4) & shapely.dwithin(north, shapely.points(edge), 3)  # in the river the height grid holds only filling
E, own = edge[hi], land_edge[hi]
near = cKDTree(E)
H = np.array([np.median(own[k]) for k in near.query_ball_point(E, 130)])
own = np.array([own[k].min() for k in near.query_ball_point(E, 7)])  # right at the edge the lowest ground there: the land never stands above the street
pts = [E]  # the first row meets the city a little below its edge
for d in (120, 350, 800, 1600, 3500, 8000, 16000):
    pts.append(shapely.get_coordinates(shapely.segmentize(area.buffer(d).exterior, max(120, d * 0.5))))
for d, step in ((3000, 110), (9000, 260)):  # where the laser has looked: its hills
    x, y = np.meshgrid(np.arange(-12700, 9500, step), np.arange(-6300, 11100, step))
    x, y = x + (y // step % 2) * step / 2, y  # rows shifted by half, no straight folds
    pts.append(np.column_stack([x.ravel(), y.ravel()])[shapely.contains_xy(area.buffer(d), x.ravel(), y.ravel()) & ~shapely.contains_xy(area.buffer(60 if d == 3000 else 3000), x.ravel(), y.ravel())])
for a, step in ((24000, 1500),):
    x, y = np.meshgrid(np.arange(-a - 1500, a, step), np.arange(-a, a, step))
    pts.append(np.column_stack([x.ravel(), y.ravel()])[~shapely.contains_xy(area.buffer(60), x.ravel(), y.ravel())])
for g in shapely.get_parts([north, south]):
    pts.append(shapely.get_coordinates(shapely.segmentize(g.exterior, 400)))
for d in (45, 110, 190, 320):
    pts.append(shapely.get_coordinates(shapely.segmentize(south.buffer(-d).exterior, 150)))
pts.append(shapely.get_coordinates(shapely.segmentize(shapely.union_all([GAP.boundary, BANK.boundary]), 60)))
P = np.unique(np.round(np.concatenate(pts), 1), axis=0)
rest = south.difference(BANK)
both = shapely.union_all([north, rest.buffer(-40).buffer(40).intersection(rest), south.intersection(BANK)]).difference(GAP)  # no thin strip of land beside the bank of Cristo Rei
P = P[shapely.dwithin(both, shapely.points(P), 0.2)]
F = Delaunay(P).simplices
c = shapely.points(P[F].mean(1))
keep = shapely.contains(both, c)
F = F[keep]
t = P[F]
F[(t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0]) < 0] = F[
    (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0]) < 0
][:, ::-1]
d, n = near.query(P)
shore = shapely.distance(water.difference(area.buffer(5)), shapely.points(P))
far_ = 55 + 25 * np.sin(P[:, 0] / 700) * np.cos(P[:, 1] / 900) + 12 * np.sin(P[:, 0] / 310 + P[:, 1] / 430)
for lat, lon, high, wide in HILLS:
    x, y = xy(lat, lon)
    far_ += high * np.exp(-(((P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2) / wide**2))
rise = 330 * np.clip((d - 11000) / 9000, 0, 1) ** 1.5  # the hills of Loures and Arrábida: they close the gap between flat land and horizon for an eye 300 m up
far_ += rise
g, k = S["ground"], np.isfinite(S["ground"]).astype(np.float32)
g, k_ = (nd.uniform_filter(q, 15) for q in (np.nan_to_num(g), k))  # 60 m
at = [(P[:, 1] - y0) / cell - 0.5, (P[:, 0] - x0) / cell - 0.5]
seen = nd.map_coordinates(np.clip(nd.distance_transform_edt(known) * cell / 900, 0, 1).astype(np.float32), at, order=1)  # how far inside the scan
real = nd.map_coordinates(g / np.maximum(k_, 1e-3), at, order=1)
far_ = far_ * (1 - seen) + real * seen
w = np.clip(d / (1500 - 1300 * seen), 0, 1)
h = (H[n] - 0.6) * (1 - w) + far_ * w
h = own[n] - 0.4 + (h - own[n] + 0.4) * np.clip(d / 110, 0, 1)
h = np.where(d < 1, h, np.minimum(h, np.maximum(-8.5 + shore * (0.12 + 0.5 * seen), own[n] - 0.4 - d)))
on_south = shapely.dwithin(south, shapely.points(P), 1)
bank = shapely.distance(south.exterior, shapely.points(P))[on_south]
high = np.exp(-(((P[on_south, 0] + 3900) / 2600) ** 2))  # the bluff of Almada: steep along the narrows, the road of the bridge reaches it at z 63.5
bluff = rise[on_south] - 9.3 + np.clip(bank - 15, 0, None).clip(0, 95) / 95 * (12 + 60 * high + 5 * np.sin(P[on_south, 0] / 310) * high)
inland = np.clip((bank - 60) / 160, 0, 1) * seen[on_south]  # the shore itself stays the hand-made one, down to the water
h[on_south] = bluff * (1 - inland) + np.maximum(real[on_south], -8.5) * inland
from scipy.interpolate import LinearNDInterpolator

land = LinearNDInterpolator(P, h)
q = shapely.get_coordinates(shapely.segmentize(area.exterior, 2.5))
q = q[(sample(z, *q.T) > -8.4) & shapely.dwithin(north, shapely.points(q), 3)]
over = land(q) - sample(z, *q.T)
over = over[np.isfinite(over)]
print(f"land against the street at the edge: highest {over.max():+.1f} m, lowest {over.min():+.1f} m, above eye height at {(over > 1).sum()} of {len(over)} points")
miss = np.abs(h - real)[(seen > 0.99) & (d > 300) & (shore > 700) & ~on_south & (real > -5)]
print('land against the scan: half within', np.median(miss).round(1), 'm, 95 % within', np.percentile(miss, 95).round(1), 'm')
assert np.percentile(miss, 95) < 8, 'the land beyond the map does not follow the scan'
print('far edge, metres high:', np.percentile(h[d > 20000], [5, 50, 95]).round())
assert (over > 1).mean() < 0.01, "the land beyond the map stands above the streets at its edge"

print(
    "ground under the south end of the bridge",
    land(-4107.6, -2623.8),
    "from the shore",
    south.exterior.distance(shapely.Point(-4107.6, -2623.8)),
)
low = -12 + np.clip(shapely.distance(south.exterior, shapely.points(P)) - 100, 0, None) * 0.3  # near the water the bank of Cristo Rei is as low as that
h = np.where(shapely.distance(BANK, shapely.points(P)) < 1, np.minimum(h - 14, low), h)
# the triangles do not follow the shore line: under the edge of the far bank a wall down into the water, or one looks under the hills
ab = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
_, at, count = np.unique(np.sort(ab, 1), axis=0, return_index=True, return_counts=True)
ab = ab[at[count == 1]]  # edges of one triangle only, the land on their left
ab = ab[shapely.dwithin(south.exterior, shapely.points(P[ab].mean(1)), 500) & (h[ab].max(1) > -10)]
low_ = np.unique(ab)  # corners of its own for the wall, top and foot, so that its sides do not darken the shore's shading
top_, under = np.zeros((2, len(P)), int)
top_[low_] = len(P) + np.arange(len(low_))
under[low_] = top_[low_] + len(low_)
out_ = np.zeros((len(P), 2))  # which way is off the land at each corner
way = P[ab[:, 1]] - P[ab[:, 0]]
way = np.column_stack([way[:, 1], -way[:, 0]]) / np.hypot(*way.T)[:, None]
np.add.at(out_, ab[:, 0], way)
np.add.at(out_, ab[:, 1], way)
out_ /= np.maximum(np.linalg.norm(out_, axis=1), 1e-9)[:, None]
foot = P[low_] + out_[low_] * np.maximum(h[low_] + 11, 0)[:, None] * 4  # a slope of 1 in 4, lit like the land: an upright wall stood dark against the sun
P, h = np.concatenate([P, P[low_], foot]), np.concatenate([h, h[low_], np.full(len(low_), -11.0)])
i, j = ab.T
F = np.concatenate([F, np.column_stack([top_[i], under[i], top_[j]]), np.column_stack([top_[j], under[i], under[j]])])
print(len(ab), "edges of the far bank closed down to the water")
(HERE / "data/outside.json").write_text(
    json.dumps({"points": np.round(np.column_stack([P, h]), 1).ravel().tolist(), "triangles": F.ravel().tolist()}, separators=(",", ":"))
)
print(len(P), "points", len(F), "triangles", (HERE / "data/outside.json").stat().st_size >> 10, "KB")
