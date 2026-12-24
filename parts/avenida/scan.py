# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights along the avenue in its own directions, cut once: cache/scan.npz (ground, top; our z; every 0.5 m), s -140 to 1240, u -120 to 120.
uv run -q --with rasterio --with pyproj --with shapely --with numpy python parts/avenida/scan.py"""
import glob, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; F = HERE / 'cache/scan.npz'; S0, S1, U0, U1, STEP = -140, 1240, -120, 120, .5
_c = {}
def read(kind='top'):
    if kind not in _c: _c[kind] = np.load(F)[kind]
    return _c[kind]
def at(kind, s, u):
    """Height at (s, u), smooth between the points."""
    a = read(kind); i, j = np.clip((np.asarray(s, float) - S0) / STEP, 0, a.shape[0] - 1.001), np.clip((np.asarray(u, float) - U0) / STEP, 0, a.shape[1] - 1.001); i0, j0 = i.astype(int), j.astype(int); f, g = i - i0, j - j0
    return a[i0, j0] * (1 - f) * (1 - g) + a[i0 + 1, j0] * f * (1 - g) + a[i0, j0 + 1] * (1 - f) * g + a[i0 + 1, j0 + 1] * f * g
if __name__ == '__main__':
    sys.path[:0] = [str(HERE.parents[1] / 'tools'), str(HERE)]; import height as h; from map import xy
    real = glob.glob; h.glob.glob = lambda p: real(p) if '50cm' in p else []
    s, u = np.meshgrid(np.arange(S0, S1 + .1, STEP), np.arange(U0, U1 + .1, STEP), indexing='ij'); x, y = xy(s, u); g, t = h.height(x.ravel(), y.ravel())
    np.savez_compressed(F, ground=g.reshape(s.shape).astype('f4'), top=t.reshape(s.shape).astype('f4')); print(s.shape, 'missing', np.isnan(t).mean(), np.isnan(g).mean())
