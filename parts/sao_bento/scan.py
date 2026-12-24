# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights round the palace -> cache/scan.npz (ground, top; 1 m grid, our z) and a relief picture cache/relief.png.
uv run -q --with rasterio --with pyproj --with matplotlib python parts/sao_bento/scan.py"""
import pathlib, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'tools'))
X0, X1, Y0, Y1 = -1440, -1080, 80, 460
def at(kind, x, y):
    "median of 3 x 3 m round each point"
    g = np.load(HERE / 'cache/scan.npz')[kind]; i, j = np.round(np.atleast_1d(y) - Y0).astype(int), np.round(np.atleast_1d(x) - X0).astype(int)
    return np.array([np.nanmedian(g[max(a-1, 0):a+2, max(b-1, 0):b+2]) for a, b in zip(i, j)])
if __name__ == '__main__':
    from height import height
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    x, y = np.meshgrid(np.arange(X0, X1 + 1.), np.arange(Y0, Y1 + 1.)); g, s = (h.reshape(x.shape).astype('f4') for h in height(x.ravel(), y.ravel()))
    np.savez_compressed(HERE / 'cache/scan.npz', ground=g, top=s); print('ground', np.nanmin(g), np.nanmax(g), 'empty', np.isnan(g).sum(), np.isnan(s).sum())
    f, a = plt.subplots(1, 2, figsize=(24, 12))
    for q, h, t in ((a[0], s, 'top'), (a[1], g, 'ground')):
        i = q.imshow(h, origin='lower', extent=(X0, X1, Y0, Y1), cmap='turbo'); f.colorbar(i, ax=q, shrink=.7); q.set_title(t); q.contour(x, y, g, np.arange(-10, 80, 2), colors='k', linewidths=.4)
    f.tight_layout(); f.savefig(HERE / 'cache/relief.png', dpi=70)
