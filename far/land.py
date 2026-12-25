# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What one sees of the land beyond the map, from the laser scan (cache/around.npz, made by around.py): data/land.webp, a picture from straight above with roofs, woods, open land and the shadows of
layout.json's sun, 8 m a pixel (see-through where there is no scan), and data/land.bin, plain blocks for the houses within REACH of the edge: x, y, foot, width, depth, height, turn, tone (2 bytes each).
python3 tools/slot.py uv run -q --with numpy --with scipy --with rasterio --with pyproj --with "shapely>=2.1" --with pillow python far/land.py"""

import gzip, json
import numpy as np, shapely
from PIL import Image
from scipy import ndimage as nd
from shapely import Polygon
from ground import CORNERS, HERE, ROOT

SMALL = (HERE / "data/area.json").exists()  # a small city (small.py): only the blocks on its ring; the picture is the big city's
REACH, MOST = (540, 2500) if SMALL else (2600, 9000)  # metres; blocks
D = np.load(HERE / "cache/around.npz")
X0, Y0, X1, Y1, CELL = (int(v) for v in D["box"])
ground, over, kind = D["ground"], D["over"] / 10, D["kind"]
known = np.isfinite(ground)
z = np.where(known, ground, -10).astype(np.float32)
h, w = z.shape
area = Polygon(CORNERS)
rng = np.random.default_rng(7)
blur = lambda a, n: nd.uniform_filter(a.astype(np.float32), n)

# ---------- the picture
label, n = nd.label(kind == 1)
size = np.bincount(label.ravel(), minlength=n + 1) * CELL**2
tone = rng.random(n + 1).astype(np.float32)
clay = np.array([[150, 84, 62], [176, 106, 80], [163, 95, 70], [188, 124, 97]], np.float32)
pale = np.array([[190, 184, 172], [165, 162, 156], [205, 200, 190]], np.float32)
big = (size > 2600) | (tone > 0.8)
roof = np.where(big[:, None], pale[(tone * 97 % 3).astype(int)], clay[(tone * 89 % 4).astype(int)])
built = np.clip(blur(kind == 1, 61) * 6, 0, 1)[..., None]  # how much of a town the surroundings are: 250 m
field = nd.zoom(rng.random((h // 60 + 2, w // 60 + 2)).astype(np.float32), 60, order=1)[:h, :w, None]
open_ = built * np.array([150, 143, 132], np.float32) + (1 - built) * (field * np.array([136, 134, 92], np.float32) + (1 - field) * np.array([164, 150, 112], np.float32))
rgb = np.where((kind == 1)[..., None], roof[label], np.where((kind == 2)[..., None], np.array([66, 82, 44], np.float32), open_))
rgb *= (0.92 + 0.16 * nd.zoom(rng.random((h // 4 + 1, w // 4 + 1)).astype(np.float32), 4, order=1)[:h, :w])[..., None]
sun = np.array(json.loads((ROOT / "layout.json").read_text())["sun"]["to_sun_xyz"], float)
flat = sun[:2] / np.hypot(*sun[:2])
rise = sun[2] / np.hypot(*sun[:2]) * CELL
top = z + over
shade = np.zeros_like(known)
for k in range(1, 11):  # up to 40 m away towards the sun: does something stand in the way?
    i, j = np.round(flat * k).astype(int)
    shade |= nd.shift(top, (-j, -i), order=0, mode="nearest") > top + k * rise + 1
gy, gx = np.gradient(blur(z, 9), CELL)
slope = (sun[2] - gx * sun[0] - gy * sun[1]) / np.sqrt(1 + gx**2 + gy**2) / sun[2]
rgb *= (np.where(shade, 0.5, 1) * np.clip(slope, 0.55, 1.25))[..., None]
half = lambda a: (a[: h // 2 * 2 : 2, : w // 2 * 2 : 2] + a[1 : h // 2 * 2 : 2, : w // 2 * 2 : 2] + a[: h // 2 * 2 : 2, 1 : w // 2 * 2 : 2] + a[1 : h // 2 * 2 : 2, 1 : w // 2 * 2 : 2]) / 4
near = nd.distance_transform_edt(~known, return_distances=False, return_indices=True)
fade = np.clip(nd.distance_transform_edt(known) * CELL / 500, 0, 1)
fade *= z > -9.7  # the river
picture = np.dstack([half(rgb[tuple(near)]), half(fade) * 255]).clip(0, 255).astype(np.uint8)
if not SMALL:
    Image.fromarray(picture[::-1], "RGBA").save(HERE / "data/land.webp", quality=68, method=6, exact=True, alpha_quality=60)

# ---------- blocks: every roof piece as one box along its own direction; one that fills its box badly is cut in two
gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
x, y = X0 + (gx + 0.5) * CELL, Y0 + (gy + 0.5) * CELL
ring = shapely.transform(area.buffer(REACH), lambda p: (p - (X0, Y0)) / CELL)
from rasterio.features import rasterize

want = rasterize([(ring, 1)], (h, w)).astype(bool) & ~rasterize([(shapely.transform(area.buffer(6), lambda p: (p - (X0, Y0)) / CELL), 1)], (h, w)).astype(bool)
bank = [Polygon(q) for q in json.loads((HERE / "data/hide.json").read_text())["backdrop_left_out"]]  # Cristo Rei brings its own
want &= ~rasterize([(shapely.transform(b, lambda p: (p - (X0, Y0)) / CELL), 1) for b in bank], (h, w)).astype(bool)
label, n = nd.label((kind == 1) & want)
out = []


def box(p, deep=0):
    if len(p) < 6:
        return
    m = p[:, :2].mean(0)
    v = np.linalg.svd(p[:, :2] - m, full_matrices=False)[2]
    q = (p[:, :2] - m) @ v.T
    lo, hi = np.percentile(q, 2, 0) - CELL / 2, np.percentile(q, 98, 0) + CELL / 2
    s = hi - lo
    if deep < 6 and (len(p) * CELL**2 < 0.72 * s.prod() or s[0] > 90 or p[:, 3].std() > 5):
        side = q[:, 0] > np.median(q[:, 0])
        box(p[side], deep + 1), box(p[~side], deep + 1)
        return
    if s.min() < 5:
        return
    c = m + (lo + hi) / 2 @ v
    out.append((*c, np.percentile(p[:, 2], 10) - 1, *s, np.percentile(p[:, 3], 60) + 1, np.arctan2(v[0, 1], v[0, 0]) % np.pi, label_tone[0]))


order = np.argsort(label, axis=None, kind="stable")
order = order[np.searchsorted(label.ravel()[order], 1) :]
P = np.column_stack([a.ravel()[order] for a in (x, y, z, over)])
whole, _ = nd.label(kind == 1)  # the same tone as on the picture
for a, b in zip(*(lambda c: (np.r_[0, c[:-1]], c))(np.cumsum(np.bincount(label.ravel(), minlength=n + 1)[1:]))):
    t = whole.ravel()[order[a]]
    label_tone = [(4 + tone[t] * 97 % 3 if big[t] else tone[t] * 89 % 4) // 1]
    box(P[a:b])
B = np.array(out)
from_edge = shapely.distance(area, shapely.points(B[:, :2]))
score = from_edge - 0.4 * B[:, 3] * B[:, 4] ** 0.5 - 12 * B[:, 5]  # the near, the large and the tall ones first
B = B[np.argsort(score)[:MOST]]
# every block stands on the land as outside.json draws it, whose few points miss the scan by some metres
J = json.loads((HERE / "data/outside.json").read_text())
V = np.array(J["points"], float).reshape(-1, 3)[np.array(J["triangles"]).reshape(-1, 3)]
turn, half = B[:, 6], B[:, 3:5] / 2
foot = []
for a, b in ((0, 0), (-1, -1), (1, -1), (1, 1), (-1, 1)):
    q = B[:, :2] + np.column_stack([np.cos(turn) * a * half[:, 0] - np.sin(turn) * b * half[:, 1], np.sin(turn) * a * half[:, 0] + np.cos(turn) * b * half[:, 1]])
    i, j = shapely.STRtree(shapely.polygons(V[:, :, :2])).query(shapely.points(q), "intersects")
    n = np.cross(V[j, 1] - V[j, 0], V[j, 2] - V[j, 0])
    z_ = np.full(len(B), np.nan)
    z_[i] = V[j, 0, 2] - ((q[i] - V[j, 0, :2]) * n[:, :2]).sum(1) / n[:, 2]
    foot.append(z_)
foot = np.array(foot)
on = np.isfinite(foot).all(0)
B, foot = B[on], foot[:, on]
B[:, 5] += foot[0] - foot.min(0)
B[:, 2] = foot.min(0) - 1
print("blocks off the scan by more than 5 m before:", int((abs(foot[0] - 1 - np.array(out)[np.argsort(score)[:MOST]][on][:, 2]) > 5).sum()), "without land under them, left out:", int((~on).sum()))
q = np.column_stack([B[:, 0] - X0, B[:, 1] - Y0, B[:, 2] + 20, B[:, 3:6], B[:, 6] * 100, B[:, 7]]) * (2, 2, 50, 100, 100, 100, 100, 1)
(HERE / "data/land.bin").write_bytes(np.round(q).clip(0, 65535).astype("<u2").tobytes())
(HERE / "data/land.json").write_text(json.dumps({"x": X0, "y": Y0, "w": w * CELL, "h": h * CELL}, separators=(",", ":")))
print(picture.shape, f"land.bin {(HERE / 'data/land.bin').stat().st_size >> 10} KB", len(out), "blocks,", len(B), "kept, the farthest", int(from_edge[np.argsort(score)[:MOST]].max()), "m from the edge")
Image.fromarray(picture[::-1][:, :, :3]).resize((1400, 1100)).save(HERE / "cache/checks/land.jpg", quality=88)
