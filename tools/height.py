# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Real ground and roof heights (DGT laser scan, 2024) at points in our own coordinates: 50 cm grid round Rossio, 2 m grid west to the bridge.
uv run -q --with rasterio --with pyproj python tools/height.py x,y x,y ...     (no points: self-check)
From Python: height([x...], [y...]) gives (ground, surface), both in our z = height above sea - 10.3."""
import glob, math, pathlib, sys
import numpy as np, rasterio
from pyproj import Transformer
DIR = pathlib.Path(__file__).resolve().parent.parent / 'reference/dgt'
LAT, LON, B = 38.713798, -9.13937, math.radians(341.9)   # column of Pedro IV; true bearing of our +Y (layout.json)
TO_GRID = Transformer.from_crs(4326, 3763, always_xy=True)

def height(x, y):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    east, north = x*math.cos(B) + y*math.sin(B), -x*math.sin(B) + y*math.cos(B)
    e, n = TO_GRID.transform(LON + east/(111320*math.cos(math.radians(LAT))), LAT + north/111000)
    out = []
    for kind in ('MDT', 'MDS'):
        z = np.full(x.shape, np.nan)
        for f in sorted(glob.glob(f'{DIR}/{kind}-50cm-*.tif')) + sorted(glob.glob(f'{DIR}/{kind}-2m-*.tif')):   # the coarse grid only fills what is still empty
            with rasterio.open(f) as d:
                b = d.bounds; i = np.isnan(z) & (e >= b.left) & (e < b.right) & (n > b.bottom) & (n <= b.top)
                if i.any():
                    v = d.read(1)[((b.top - n[i])/d.res[1]).astype(int), ((e[i] - b.left)/d.res[0]).astype(int)].astype(float)
                    z[i] = np.where(v == d.nodata, np.nan, v - 10.3)
        out.append(z)
    return out

if __name__ == '__main__':
    p = [tuple(map(float, a.split(','))) for a in sys.argv[1:]]
    if p:
        for (x, y), g, s in zip(p, *height(*zip(*p))): print(f'{x:8.1f} {y:8.1f}  ground {g:6.2f}  surface {s:6.2f}')
    else:
        x, y = np.meshgrid(np.arange(-3, 3.1, .5), np.arange(-3, 3.1, .5)); s = height(x.ravel(), y.ravel())[1]; g = height(10, 20)[0]
        assert abs(np.nanmax(s) - 27.7) < .3 and abs(g[0] - .2) < .4, (np.nanmax(s), g); print('ok: column top', round(np.nanmax(s), 1))
        x, y = np.meshgrid(np.arange(-3960, -3750, 2), np.arange(-2950, -2750, 2)); w = np.nanmax(height(x.ravel(), y.ravel())[1])
        assert 195 < w < 220, w; print('ok: Cristo Rei top', round(w, 1))   # the 2 m tiles in the west
