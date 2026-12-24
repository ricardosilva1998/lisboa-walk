# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights of the place, cut once on a 0.5 m grid -> cache/scan.npz (ground, top). at(a, x, y) reads it.
uv run -q --with rasterio --with pyproj --with numpy python parts/martim_moniz/study.py"""
import pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
X0, X1, Y0, Y1, STEP = 180, 520, -30, 330, .5
def scan(kind='top'): return np.load(HERE / 'cache/scan.npz')[kind]
def at(a, x, y):      # bilinear
    i, j = np.clip((np.asarray(y, float) - Y0) / STEP, 0, a.shape[0] - 1.001), np.clip((np.asarray(x, float) - X0) / STEP, 0, a.shape[1] - 1.001); k, l = i.astype(int), j.astype(int); u, v = i - k, j - l
    return a[k, l]*(1-u)*(1-v) + a[k+1, l]*u*(1-v) + a[k, l+1]*(1-u)*v + a[k+1, l+1]*u*v
if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'tools')); import height as h
    real = h.glob.glob; h.glob.glob = lambda p: real(p) if '50cm' in p else []
    x, y = np.meshgrid(np.arange(X0, X1 + .1, STEP), np.arange(Y0, Y1 + .1, STEP)); g, t = h.height(x.ravel(), y.ravel())
    assert np.isnan(t).mean() < .01, 'the 50 cm tiles do not cover the place'
    np.savez_compressed(HERE / 'cache/scan.npz', ground=g.reshape(x.shape).astype('f4'), top=t.reshape(x.shape).astype('f4')); print(x.shape, 'missing', np.isnan(t).mean(), np.isnan(g).mean())
