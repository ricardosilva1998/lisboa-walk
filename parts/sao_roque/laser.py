# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The laser heights of the place on a 50 cm grid, once: uv run -q --with rasterio --with pyproj python parts/sao_roque/laser.py  -> cache/laser.npz (ground, surface; x0, y0)"""
import pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'tools'))
from height import height
X0, X1, Y0, Y1 = -430, -270, -30, 375; x, y = np.meshgrid(np.arange(X0, X1 + .1, .5), np.arange(Y0, Y1 + .1, .5)); g, s = height(x.ravel(), y.ravel())
np.savez_compressed(ROOT / 'parts/sao_roque/cache/laser.npz', ground=g.reshape(x.shape).astype('f4'), surface=s.reshape(x.shape).astype('f4'), at=[X0, Y0]); print(x.shape, np.isnan(g).sum())
