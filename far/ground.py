# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground height of the whole area on a 1 m grid in our own metres: far/cache/ground.npz (ground, where the laser is known) and top.npy (roofs, trees, bridges).
Laser scan where reference/dgt/ has a tile (any MDT-2m or MDS-2m tile put there is picked up), the city's street levels everywhere else, blended over 60 m.
python3 tools/slot.py uv run -q --with numpy --with scipy --with rasterio --with pyproj python far/ground.py"""

import glob, json, math, pathlib, sys, time
import numpy as np, shapely
from scipy import ndimage as nd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT / "city"), str(ROOT / "tools")]
from map import xy, back
from fetch import S, N, W, E, MORE
from osm import city

quad = lambda s, n, w, e: shapely.Polygon([xy(s, w), xy(s, e), xy(n, e), xy(n, w)])
s, n, w, e = MORE["west"][:4]
s_, n_, w_, e_ = MORE["north"][:4]
s3, n3, w3, e3 = MORE["east"][:4]
AREA = shapely.union_all(  # the first area, Belém down to the tower, Marquês and the park above it, Santa Apolónia; they overlap a little, so that no line is left between them
    [quad(S, N, W, E), quad(s, n, w, e + 0.0005).intersection(shapely.box(-7450, -900, 0, 1250)), quad(s_ - 0.0002, n_, w_, e_), quad(s3, n3, w3 - 0.0002, e3)], grid_size=1 / 16
)
if (f := HERE / "data/area.json").exists():  # a small city of its own, see small.py
    q = json.loads(f.read_text())
    AREA = shapely.set_precision(shapely.Polygon(q["polygon"]) if "polygon" in q else shapely.Point(q["circle"][:2]).buffer(q["circle"][2], quad_segs=16), 1 / 16)
    AREA = shapely.Polygon(AREA.exterior.coords)  # without its grid: on one, buffer(-2) of a large plain shape comes back empty (GEOS 3.14.1)
assert AREA.geom_type == "Polygon" and not AREA.interiors
CORNERS = [tuple(c) for c in shapely.get_coordinates(AREA.simplify(0.2).exterior)[:-1]]  # in our metres
X0, Y0 = (math.floor((min(c[i] for c in CORNERS) - 40) / 256) * 256 for i in (0, 1))
X1, Y1 = (math.ceil((max(c[i] for c in CORNERS) + 40) / 256) * 256 for i in (0, 1))
NX, NY = X1 - X0 + 1, Y1 - Y0 + 1
RIVER = -10.0


def sample(a, x, y):  # bilinear, a[row = y - Y0, column = x - X0]
    fx, fy = np.clip(np.asarray(x) - X0, 0, NX - 1.001), np.clip(np.asarray(y) - Y0, 0, NY - 1.001)
    i, j = fx.astype(int), fy.astype(int)
    u, v = fx - i, fy - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def laser(kind="MDT"):  # MDT bare ground, MDS top of roofs, trees and bridges
    import rasterio
    from height import TO_GRID

    step = 64
    gx, gy = np.meshgrid(np.arange(X0, X1 + 1, step), np.arange(Y0, Y1 + 1, step))
    lat, lon = back(gx, gy)
    e, n = TO_GRID.transform(lon, lat)
    up = lambda a: nd.map_coordinates(a, np.mgrid[0:NY, 0:NX].astype(np.float32) / step, order=1, output=np.float64)
    e, n = up(e), up(n)
    z = np.full(e.shape, np.nan, np.float32)
    for f in sorted(glob.glob(str(ROOT / f"reference/dgt/{kind}-2m-*.tif"))):
        with rasterio.open(f) as d:
            b, r = d.bounds, d.res[0]
            hit = (e >= b.left) & (e < b.right) & (n > b.bottom) & (n <= b.top)
            if hit.any():
                a = d.read(1).astype(np.float32)
                a[(a == d.nodata) | (a < -50)] = np.nan
                z[hit] = nd.map_coordinates(a, [(b.top - n[hit]) / r - 0.5, (e[hit] - b.left) / r - 0.5], order=1, mode="nearest") - 10.3
    return z


def levels():  # the city's street levels: highest-quality points we have without the laser, about one a metre
    p = [
        (*xy(q[1], q[0]), q[2] - 10.3)
        for f in city("levels")
        for path in f["geometry"]["paths"]
        for q in path[::4]
        if q[2]
    ]
    return np.array(p, np.float32)


def fill(z, known):  # smooth surface through the known cells: averages on ever coarser grids, then finer again (pull-push)
    if min(z.shape) < 3:
        return np.full(z.shape, (z * known).sum() / max(known.sum(), 1e-9), np.float32)
    h, w = (z.shape[0] + 1) // 2, (z.shape[1] + 1) // 2
    pad = np.pad(np.stack([z * known, known]), ((0, 0), (0, 2 * h - z.shape[0]), (0, 2 * w - z.shape[1])))
    s = pad.reshape(2, h, 2, w, 2).sum((2, 4))
    small = fill(s[0] / np.maximum(s[1], 1e-9), np.minimum(s[1], 1))
    big = nd.map_coordinates(
        small, np.mgrid[0 : z.shape[0], 0 : z.shape[1]].astype(np.float32) / 2 - 0.25, order=1, mode="nearest", output=np.float32
    )
    return z * known + big * (1 - known)


def base():
    L = laser()
    have = np.isfinite(L)
    j, i = np.nonzero(~have)
    open_ = shapely.contains_xy(AREA, i + X0, j + Y0)  # the scan leaves out open water far from the shore
    assert not (j[open_] + Y0 > -290).any(), "a laser tile is missing on land"
    L[j[open_], i[open_]] = RIVER - 0.3
    have = np.isfinite(L)
    P = levels()
    s, c = (np.zeros((NY, NX), np.float32) for _ in range(2))
    i, j = np.round(P[:, 0] - X0).astype(int), np.round(P[:, 1] - Y0).astype(int)
    ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
    np.add.at(s, (j[ok], i[ok]), P[ok, 2])
    np.add.at(c, (j[ok], i[ok]), 1)
    c1 = np.minimum(c, 1)
    city = nd.gaussian_filter(fill(s / np.maximum(c, 1), c1), 5)
    w = np.clip(nd.distance_transform_edt(have) / 60, 0, 1).astype(np.float32) if not have.all() else np.ones_like(L)
    z = np.where(have, np.nan_to_num(L) * w + city * (1 - w), city).astype(np.float32)
    flat = nd.uniform_filter(
        nd.grey_opening(z, size=(19, 19)), 5
    )  # needles left over from houses and trees in the scan: nothing on bare ground is both narrower than 19 m and higher than 3 m
    return np.where(z - flat > 3, flat, z), have


if __name__ == "__main__":
    t = time.time()
    z, have = base()
    P = levels()
    inside = (P[:, 0] > X0) & (P[:, 0] < X1) & (P[:, 1] > Y0) & (P[:, 1] < Y1)
    d = np.abs(sample(z, P[inside, 0], P[inside, 1]) - P[inside, 2])
    print(
        f"grid {NX} x {NY}, laser {have.mean():.0%}, {time.time() - t:.0f} s; off the street levels: median {np.median(d):.2f}, 95% {np.percentile(d, 95):.2f}"
    )
    assert np.isfinite(z).all() and np.median(d) < 0.4 and ((HERE / "data/area.json").exists() or abs(sample(z, 10, 20) - 0.2) < 0.4)
    np.savez(HERE / "cache/ground.npz", z=z, laser=have)
    np.save(HERE / "cache/top.npy", laser("MDS"))
