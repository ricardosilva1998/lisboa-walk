# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights over the memorial, and the map outline. uv run -q --with rasterio --with pyproj --with numpy python parts/memorial/measure/laser.py"""
import sys; sys.path[:0] = ['tools', 'parts/avenida']; import guard
import numpy as np, map as M
from height import height
g = np.arange(-9, 9.1, .75); S, U = np.meshgrid(g, g, indexing='ij'); x, y = M.xy(297.1 + S.ravel(), -17.2 + U.ravel()); lo, hi = height(x, y); lo, hi = lo.reshape(S.shape), hi.reshape(S.shape)
print('ground', lo.min(), lo.max()); print('rows along s, columns u from -9'); print(np.round(hi - np.median(lo), 1).astype(str).tolist().__str__().replace("'", '').replace('], [', '\n'))
print('top', hi.max(), 'median ground', np.median(lo))
