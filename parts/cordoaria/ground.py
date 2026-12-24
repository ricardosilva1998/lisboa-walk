# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Height of the streets round the Cordoaria from the laser scan, every 4 m in the building frame: ground.json (rows v, columns u). The lowest of five points, so kerbs and parked things do not lift it.
uv run -q --with rasterio --with pyproj --with numpy python parts/cordoaria/ground.py"""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1]/'tools'))
from height import height
u, v = np.arange(-240, 241, 4.), np.arange(-40, 101, 4.); U, V = np.meshgrid(u, v); a = math.radians(-6.45); x, y = -4759.98 + U*math.cos(a) - V*math.sin(a), -359.66 + U*math.sin(a) + V*math.cos(a)
p = [(0, 0), (1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3)]; z = np.nanmin(np.reshape(height(np.concatenate([(x + a).ravel() for a, b in p]), np.concatenate([(y + b).ravel() for a, b in p]))[0], (5, *U.shape)), 0); assert np.isfinite(z).all() and -8 < z.min() and z.max() < 3, (z.min(), z.max())
(HERE/'ground.json').write_text(json.dumps(dict(u=u.tolist(), v=v.tolist(), z=z.round(2).tolist()))); print(z.min(), z.max())
