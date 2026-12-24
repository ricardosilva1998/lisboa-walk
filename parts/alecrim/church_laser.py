# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The church in the laser scan, in its own frame: y along the front from its left end, u into the building -> cache/church.jpg, rows of heights on the console.
uv run -q --with numpy --with shapely --with rasterio --with pyproj --with matplotlib python parts/alecrim/church_laser.py"""
import pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
from height import height
A, B = np.array([-693.5, -478.2]), np.array([-677.3, -460.2]); d = (B - A) / np.hypot(*(B - A)); n = np.array([-d[1], d[0]])
ys, us = np.arange(-2, 27, .5), np.arange(-4, 58, .5); Y, U = np.meshgrid(ys, us); p = A + Y[..., None] * d + U[..., None] * n; g, s = height(p[..., 0].ravel(), p[..., 1].ravel()); s = np.asarray(s).reshape(Y.shape)
print('front length', np.hypot(*(B - A)));
for u in range(0, len(us), 3): print('%5.1f' % us[u], ' '.join('%3.0f' % v for v in s[u, ::2]))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f = plt.figure(figsize=(6, 10)); plt.imshow(s, origin='lower', extent=(ys[0], ys[-1], us[0], us[-1]), cmap='nipy_spectral'); plt.colorbar(); f.savefig(HERE / 'cache/church.jpg', dpi=80)
