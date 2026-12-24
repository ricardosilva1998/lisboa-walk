# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground as one sees it from far away: data/sheet.webp, a map of the surfaces with 4 m a pixel (water left open), and data/sheet.bin, heights every 32 m. Run after build.py:
uv run -q --with numpy --with scipy --with rasterio --with "shapely>=2.1" --with pyproj --with pillow python far/sheet.py
tiles.js draws it wherever the real ground tile is more than about 2 km away; the colours are the ones of its own list."""

import gzip, json, re
import numpy as np, scipy.ndimage as nd, shapely
from affine import Affine
from PIL import Image
from rasterio.features import rasterize
from ground import HERE, X0, Y0, NX, NY

CELL, STEP = 4, 32
COLOURS = re.findall(r"'([0-9a-f]{6})'", re.search(r"const COLOURS = \[(.*?)\];", (HERE / "tiles.js").read_text(), re.S)[1])
RGB = np.array([[int(c[i : i + 2], 16) for i in (0, 2, 4)] for c in COLOURS], np.uint8)
M = np.load(HERE / "cache/mesh.npz")
X, K = M["X"].astype(float), M["K"]
n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
flat = n[:, 2] > 0.02 * np.linalg.norm(n, axis=1)
X, K = X[flat], K[flat]
o = np.argsort(X[:, :, 2].mean(1), kind="stable")  # bridges over streets
w, h = (NX - 1) // CELL, (NY - 1) // CELL
kinds = rasterize(zip(shapely.polygons(X[o][:, :, :2]), (K[o] + 1).tolist()), (h, w), transform=Affine(CELL, 0, X0, 0, CELL, Y0), dtype=np.uint8)
near = nd.distance_transform_edt(kinds == 0, return_distances=False, return_indices=True)  # the colour runs on under the open water, so that the edge stays clean
picture = np.dstack([RGB[kinds[tuple(near)] - 1], np.where(kinds > 0, 255, 0).astype(np.uint8)])
Image.fromarray(picture[::-1], "RGBA").save(HERE / "data/sheet.webp", quality=82, method=6, exact=True)
z = np.load(HERE / "cache/graded.npz")["z"][::STEP, ::STEP]
land = nd.binary_dilation(kinds > 0, iterations=1)[np.minimum(np.arange(z.shape[0]) * STEP // CELL, h - 1)][:, np.minimum(np.arange(z.shape[1]) * STEP // CELL, w - 1)]
z = z[tuple(nd.distance_transform_edt(~land, return_distances=False, return_indices=True))] - 0.4
packed = gzip.compress(np.round((z + 20) * 250).clip(0, 65535).astype("<u2").tobytes(), 9, mtime=0)
(HERE / "data/sheet.bin").write_bytes(packed)
(HERE / "data/sheet.json").write_text(json.dumps({"x": X0, "y": Y0, "w": w * CELL, "h": h * CELL, "step": STEP, "nx": z.shape[1], "ny": z.shape[0]}, separators=(",", ":")))
print("far ground", picture.shape[:2], (HERE / "data/sheet.webp").stat().st_size >> 10, "KB, heights", z.shape, len(packed) >> 10, "KB")
assert set(np.unique(kinds)) <= set(range(len(COLOURS) + 1)) and np.isfinite(z).all()
