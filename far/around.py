# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The laser scan far beyond the edges of far/ (reference/dgt/ reaches some 8 km further north, east and south) for the backdrop in outside.py: far/cache/around.npz, a 4 m grid in our metres with
ground (nan: no scan), over (metres above the ground) and kind (0 open, 1 house, 2 trees).
python3 tools/slot.py uv run -q --with numpy --with scipy --with rasterio --with pyproj --with "shapely>=2.1" python far/around.py"""

import glob, sys
import numpy as np, rasterio
from scipy import ndimage as nd
from ground import HERE, ROOT
from height import TO_GRID
from map import back, xy

CELL = 4
X0, Y0, X1, Y1 = -12800, -6400, 9600, 11200


def scan(kind, look=lambda a: a - 10.3):  # as ground.laser, on this grid, and one tile at a time
    z = np.full(((Y1 - Y0) // CELL, (X1 - X0) // CELL), np.nan, np.float32)
    for f in sorted(glob.glob(str(ROOT / f"reference/dgt/{kind}-2m-*.tif"))):
        with rasterio.open(f) as d:
            b, r = d.bounds, d.res[0]
            lon, lat = TO_GRID.transform([b.left, b.right, b.left, b.right], [b.bottom, b.bottom, b.top, b.top], direction="INVERSE")
            c = np.array([xy(q, p) for p, q in zip(lon, lat)])
            i0, i1 = (int(v) for v in ((c[:, 0].min() - X0) // CELL - 1, (c[:, 0].max() - X0) // CELL + 2))
            j0, j1 = (int(v) for v in ((c[:, 1].min() - Y0) // CELL - 1, (c[:, 1].max() - Y0) // CELL + 2))
            i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, z.shape[1]), min(j1, z.shape[0])
            if i1 <= i0 or j1 <= j0:
                continue
            x, y = np.meshgrid(X0 + CELL * (np.array([i0, i1 - 1]) + 0.5), Y0 + CELL * (np.array([j0, j1 - 1]) + 0.5))
            la, lo = back(x, y)
            e, n = TO_GRID.transform(lo, la)
            g = np.mgrid[0 : 1 : (j1 - j0) * 1j, 0 : 1 : (i1 - i0) * 1j]
            e, n = (nd.map_coordinates(np.asarray(q, float), g, order=1) for q in (e, n))
            hit = (e >= b.left) & (e < b.right) & (n > b.bottom) & (n <= b.top)
            a = d.read(1).astype(np.float32)
            a[(a == d.nodata) | (a < -50)] = np.nan
            at = np.clip([(b.top - n[hit]) / r - 0.5, (e[hit] - b.left) / r - 0.5], 0, np.array(a.shape)[:, None] - 1).round().astype(int)
            z[j0:j1, i0:i1][hit] = look(a)[tuple(at)]
    return z


def rough(a):  # how far the top bends from one 2 m cell to the next: a roof is made of flat pieces, leaves are not
    b = np.where(np.isfinite(a), a, 0)
    bend = np.minimum(abs(nd.correlate1d(b, [1, -2, 1], 0)), abs(nd.correlate1d(b, [1, -2, 1], 1)))
    return nd.median_filter(bend, 3)


if __name__ == "__main__":
    ground, top = scan("MDT"), scan("MDS")
    over = np.nan_to_num(top - ground).clip(0, 120)
    kind = np.where(over < 2.5, 0, np.where(scan("MDS", rough) < 0.45, 1, 2)).astype(np.uint8)
    n = nd.uniform_filter((kind == 1).astype(np.float32), 5), nd.uniform_filter((kind == 2).astype(np.float32), 5)
    kind[kind > 0] = np.where(n[0] > 0.8 * n[1], 1, 2)[kind > 0]  # what most of the neighbours are
    np.savez(HERE / "cache/around.npz", ground=ground, over=(over * 10).round().astype(np.uint16), kind=kind, box=[X0, Y0, X1, Y1, CELL])
    print("scan on", f"{np.isfinite(ground).mean():.0%}", "of the box;", *(f"{n} {(kind == k)[np.isfinite(ground)].mean():.1%}" for k, n in enumerate(("open", "houses", "trees"))))
    if sys.argv[1:]:  # a picture to look at, 16 m a pixel
        from PIL import Image

        q = np.array([[176, 170, 150], [190, 90, 60], [60, 100, 40]], np.uint8)[kind]
        q[~np.isfinite(ground)] = 30
        Image.fromarray(q[::-1][::3, ::3]).save(sys.argv[1], quality=88)
