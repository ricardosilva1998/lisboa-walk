# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights of this part's area, cut once from the 50 cm tiles: cache/scan.npz (ground, top; our z), then read in milliseconds.
uv run -q --with rasterio --with pyproj --with numpy python parts/restauradores/scan.py     makes the file"""
import glob, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; F = HERE / 'cache/scan.npz'; X0, X1, Y0, Y1, STEP = -260, 60, 60, 430, .5
def read(kind='top'): return np.load(F)[kind]
def at(a, x, y): i, j = (np.asarray(y) - Y0) / STEP, (np.asarray(x) - X0) / STEP; return a[np.clip(np.round(i).astype(int), 0, a.shape[0] - 1), np.clip(np.round(j).astype(int), 0, a.shape[1] - 1)]
if __name__ == '__main__':
    sys.path.insert(0, str(HERE.parents[1] / 'tools')); import height as h
    real = glob.glob; h.glob.glob = lambda p: real(p) if '50cm' in p else []      # the 2 m tiles are not needed here: 440 files less to open
    x, y = np.meshgrid(np.arange(X0, X1 + .1, STEP), np.arange(Y0, Y1 + .1, STEP)); g, t = h.height(x.ravel(), y.ravel())
    np.savez_compressed(F, ground=g.reshape(x.shape).astype('f4'), top=t.reshape(x.shape).astype('f4')); print(x.shape, 'missing', np.isnan(t).mean())
