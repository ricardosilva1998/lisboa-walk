# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bakes the light of the fixed sun and sky into one picture of the whole city (data/light.bin). Run after houses.py:
uv run -q --with numpy --with scipy --with rasterio --with "shapely>=2.1" --with pyproj python far/light.py
Per 2 m cell: the height below which a point there lies in shadow, how much sky the surface sees, and how high the houses round it are."""

import gzip
import json
import struct
import time
import numpy as np, scipy.ndimage as nd, shapely
from affine import Affine
from rasterio.features import rasterize
from ground import HERE, X0, Y0, NX, NY

PIECE = (HERE / "data/area.json").exists() and "polygon" in json.loads((HERE / "data/area.json").read_text())  # a piece of the rest of Lisbon (small.py)

T0 = time.time()
say = lambda *a: print(f"{time.time() - T0:5.0f} s", *a, flush=True)
SUN = np.array(json.loads((HERE.parent / "layout.json").read_text())["sun"]["to_sun_xyz"])
INDEX = json.loads((HERE / "data/index.json").read_text())
TILE = INDEX["tile"]
NX_, NY_ = NX // 2 * 2, NY // 2 * 2
PX = Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5)


def heights(tri, floor):  # the highest of these triangles at each 1 m cell
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ok = np.abs(n[:, 2]) > 0.02
    tri, n = tri[ok], n[ok]
    o = np.argsort(tri[:, :, 2].mean(1), kind="stable")
    tri, n = tri[o], n[o]
    who = rasterize(zip(shapely.polygons(tri[:, :, :2]), range(1, len(tri) + 1)), (NY, NX), transform=PX, dtype=np.int32)
    j, i = np.nonzero(who)
    k = who[j, i] - 1
    p = np.column_stack([i + X0, j + Y0]) - tri[k, 0, :2]
    z = tri[k, 0, 2] - (p * n[k, :2]).sum(1) / n[k, 2]
    out = floor.copy()
    out[j, i] = np.maximum(out[j, i], z.clip(tri[k, :, 2].min(1), tri[k, :, 2].max(1)))
    return out


M = np.load(HERE / "cache/mesh.npz")
ground = heights(M["X"].astype(np.float64), np.full((NY, NX), INDEX["river"], np.float32))
roofs, trees = [], []
for f in sorted((HERE / "tiles").glob("*.house")):
    raw = gzip.decompress(f.read_bytes())
    h = struct.unpack("<I", raw[:4])[0]
    head = json.loads(raw[4 : 4 + h])
    n, m, t = head["n"], head["m"], head["trees"]
    o = 4 + h
    p = np.frombuffer(raw, "<u2", 4 * n, o).reshape(-1, 4)
    tr = np.frombuffer(raw, "<u2", 5 * t, o + 10 * n).reshape(-1, 5).astype(float)
    o += 10 * (n + t)
    o += -o % 4 if (n + t) % 2 else 0
    code = np.frombuffer(raw, "u1", n, o)
    o += 2 * n + (2 if n % 2 else 0)
    idx = np.frombuffer(raw, "<u4" if n > 65535 else "<u2", m, o).reshape(-1, 3)
    idx = idx[: sum(r[3] for r in head["runs"])]  # not the balconies and eaves
    k = int(f.stem)
    at = np.array([X0 + k // 1000 * TILE - 128, Y0 + k % 1000 * TILE - 128])
    xyz = np.column_stack([p[:, :2] / 125 + at, p[:, 2] / 250 - 20])
    roofs.append(xyz[idx[np.isin(code[idx[:, 0]] // 32, (1, 2))]])
    trees.append(np.column_stack([tr[:, :2] / 125 + at, tr[:, 2] / 250 - 20, tr[:, 3:] / 1000]))
roofs, trees = np.concatenate(roofs), np.concatenate(trees)
top = heights(roofs, ground)
np.save(HERE / "cache/roofs.npy", top.astype(np.float32))  # tops of the finished tiles, for known.py
if (f := HERE.parent / "parts/castle/far.bin").exists():  # the castle throws its shadow as well; layout of the file: parts/castle/far.js
    raw = f.read_bytes()
    n, m, t = struct.unpack("<3I", raw[:12])
    p = np.frombuffer(raw, "<f4", 3 * n, 16).reshape(-1, 3)[:, [0, 2, 1]] * (1, -1, 1)
    top = heights(p[np.frombuffer(raw, "<u4", m, 16 + 16 * n)].reshape(-1, 3, 3).astype(np.float64), top)
    t = np.frombuffer(raw, "<f4", 8 * t, 16 + 16 * n + 4 * m).reshape(-1, 8).astype(float)
    trees = np.concatenate([trees, np.column_stack([t[:, 0], -t[:, 2], t[:, 1], t[:, 3], t[:, 4] / 2])])
say(len(roofs), "roof triangles,", len(trees), "trees")
high = top.copy()
for x, y, z, tall, r in trees:  # crowns as in tiles.js: the lower 0.28 of a tree is trunk
    i0, i1, j0, j1 = int(max(x - r - X0, 0)), int(min(x + r - X0 + 2, NX)), int(max(y - r - Y0, 0)), int(min(y + r - Y0 + 2, NY))
    q = 1 - ((np.arange(i0, i1) + X0 - x) ** 2 + (np.arange(j0, j1)[:, None] + Y0 - y) ** 2) / r**2
    high[j0:j1, i0:i1] = np.maximum(high[j0:j1, i0:i1], np.where(q > 0, z + tall * (0.64 + 0.36 * np.sqrt(q.clip(0))), -99))


def moved(a, dx, dy):  # a as seen from a point dx, dy further on
    return nd.shift(a, (-dy, -dx), order=1, mode="nearest")


w = SUN[:2] / np.hypot(*SUN[:2])
rise = SUN[2] / np.hypot(*SUN[:2])
shadow = moved(high, *(w * 1.5)) - 1.5 * rise
step = 1.0
while step < 260:  # twice as far each time: the highest line towards the sun
    shadow = np.maximum(shadow, moved(shadow, *(w * step)) - step * rise)
    step *= 2
even = np.repeat(np.repeat(nd.minimum_filter(ground, 9)[::8, ::8], 8, 0), 8, 1)[:NY, :NX] - 4
shadow = np.where(shadow > ground + 0.3, shadow, even)  # where the ground is lit any low value will do, and an even one packs better
say("shadows")

sky = np.zeros((NY, NX), np.float32)
low = np.maximum(ground, top)
for a in np.arange(16) * np.pi / 8 + 0.2:
    s = np.zeros((NY, NX), np.float32)
    for d in (1.5, 3, 5, 8, 13, 21, 34, 60, 110):
        far = low if d < 9 else nd.uniform_filter(low, int(d / 6) * 2 + 1)
        s = np.maximum(s, (moved(far, np.cos(a) * d, np.sin(a) * d) - low) / d)
    sky += 1 / (1 + s * s) / 16
round_ = nd.maximum_filter(nd.uniform_filter(top - ground, 5), 25)
round_ = nd.gaussian_filter(round_, 4)
say("sky")
half = lambda a: a[:NY_, :NX_].reshape(NY_ // 2, 2, NX_ // 2, 2).mean((1, 3))
quarter = lambda a: a[: NY // 4 * 4, : NX // 4 * 4].reshape(NY // 4, 4, NX // 4, 4).mean((1, 3))
layers = [
    np.round((half(shadow) + 20) * 2.5).clip(0, 65535).astype("<u2"),
    np.round(quarter(sky) * 31).astype(np.uint8),
    np.round((half(round_)[::4, ::4] * 4).clip(0, 255)).astype(np.uint8),
    np.round(half(nd.uniform_filter(ground, 9))[::4, ::4] + 20).clip(0, 255).astype(np.uint8),
]
# what lies on the ground, 2 m cells: 0 paved, 0.5 bare, 1 grass; tiles.js breaks the edges between them with it. Houses and water do not count: they take the value beside them
m = np.cross(M["X"][:, 1] - M["X"][:, 0], M["X"][:, 2] - M["X"][:, 0])[:, 2] > 0
o = np.flatnonzero(m)[np.argsort(M["X"][m][:, :, 2].mean(1), kind="stable")]
kind_ = rasterize(zip(shapely.polygons(M["X"][o][:, :, :2].astype(float)), (M["K"][o] + 1).tolist()), (NY, NX), transform=PX, dtype=np.uint8)
names = ["", *INDEX["kinds"]]
open_ = (kind_ > 0) & (top < ground + 1.5) & (kind_ != names.index("pool"))
if PIECE:  # nor does a road: grass and paving run on evenly to its kerb
    open_ &= ~np.isin(kind_, [names.index(k) for k in ("asphalt", "sett", "tram", "rail", "ballast")])
grows = (kind_ == names.index("green")) * 1.0 + (kind_ == names.index("block")) * 0.5
if PIECE:  # nobody has bare earth: 2 m of paving along the houses, rather more than half of the yards paved all over, gardens in the others
    block = kind_ == names.index("block")
    yards = nd.label(block)[0]
    lucky = np.random.default_rng(5).random(yards.max() + 1) < 0.6
    big = np.bincount(yards.ravel(), minlength=len(lucky)) > 2500
    lucky &= ~big
    grows[block] = 1  # what is not paved is garden: a plot of bare earth in front of a house looked like a hole in the map
    thin = block & ~nd.binary_opening(block, np.ones((5, 5), bool))  # what the map leaves between a road and its pavement
    lawn = kind_ == names.index("green")
    grows[lawn & ~nd.binary_opening(lawn, np.ones((3, 3), bool))] = 0
    high_ = top > ground + 2.2
    grows[block & (nd.binary_dilation(high_, iterations=2) | big[yards] & nd.binary_dilation(high_, iterations=7) | lucky[yards] | thin)] = 0  # a big plot: 7 m of drive and parking along the houses
    say(f"yards {block.sum():.0f} m2, paved {(block & (grows == 0)).sum() / max(block.sum(), 1):.0%}")
soft = lambda s: nd.gaussian_filter(np.where(open_, grows, 0).astype(np.float32), s) / np.maximum(nd.gaussian_filter(open_.astype(np.float32), s), 1e-6)
grown = np.where(nd.gaussian_filter(open_.astype(np.float32), 0.7) > 0.02, soft(0.7), np.where(nd.gaussian_filter(open_.astype(np.float32), 2.0) > 0.001, soft(2.0), 0))
layers.append((np.round(half(grown) * 15).clip(0, 15) * 17).astype(np.uint8))
ny, nx = layers[0].shape
out = b""
for a in layers:  # difference to the left neighbour, high and low bytes apart
    d = np.diff(a.astype(np.int64), axis=1, prepend=0).astype(a.dtype)
    out += b"".join((d >> (8 * b)).astype(np.uint8).tobytes() for b in range(a.itemsize))
packed = gzip.compress(
    struct.pack("<4I2f", nx, ny, layers[2].shape[1], layers[2].shape[0], X0, Y0)  # the sky picture has cells of 4 m, the last two of 8 m
    + out,
    9,
    mtime=0,
)
(HERE / "data/light.bin").write_bytes(packed)
np.savez(HERE / "cache/light.npz", top=top, high=high)
say(f"{nx} x {ny} cells, {len(packed) / 1e6:.2f} MB; in shadow {(shadow > low + 0.2).mean():.0%} of the area, mean sky {sky.mean():.2f}")
