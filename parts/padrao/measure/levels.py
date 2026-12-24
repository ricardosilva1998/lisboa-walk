# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Smooth height of the paving from the laser's 2 m ground -> levels.json (4 m grid; monument, kiosks and water edges left out and filled from their neighbours).
uv run -q --with rasterio --with pyproj --with scipy python parts/padrao/measure/levels.py"""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import json, pathlib, sys
import numpy as np
from scipy.ndimage import gaussian_filter
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parents[2] / 'tools'), str(HERE.parent)]
from height import height
from ground import inland
X0, Y0, NX, NY, D = -6244, -388, 57, 44, 4
x, y = np.meshgrid(np.arange(X0, X0 + NX * D, 2.), np.arange(Y0, Y0 + NY * D, 2.)); g = height(x.ravel(), y.ravel())[0].reshape(x.shape)
ok = (inland(x, y) > 3) & (g > -7.05) & ~((abs(x + 6172) < 11) & (y < -319) & (y > -368)) & ~((abs(x + 6150) < 9) & (y > -240)) & ~((abs(x + 6196) < 5) & (abs(y + 336) < 6)) & ~((abs(x + 6156) < 5) & (abs(y + 312) < 5)) & ~((abs(x + 6200) < 9) & (y > -242) & (y < -232))
w = gaussian_filter(ok.astype(float), 1.7); near = gaussian_filter(np.where(ok, g, 0), 1.7) / (w + 1e-9); wf = gaussian_filter(ok.astype(float), 9); wide = gaussian_filter(np.where(ok, g, 0), 9) / (wf + 1e-12); k = np.clip(w / .3, 0, 1); z = near * k + wide * (1 - k)
print('rest against the laser', np.abs(z - g)[ok].mean().round(3), np.percentile(np.abs(z - g)[ok], 99).round(3), 'range', z[ok].min().round(2), z[ok].max().round(2))
(HERE / 'levels.json').write_text(json.dumps(dict(x0=X0, y0=Y0, d=D, z=z[::2, ::2].round(3).tolist())))
