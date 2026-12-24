# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights round the MAAT as a picture and a table.  uv run -q --with rasterio --with pyproj --with pillow python parts/maat/laser.py x0 x1 y0 y1 out.png [surface|ground]"""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools'))
from height import height
x0, x1, y0, y1 = map(float, sys.argv[1:5]); kind = sys.argv[6] if len(sys.argv) > 6 else 'surface'
X, Y = np.meshgrid(np.arange(x0, x1, 1.), np.arange(y1, y0, -1.)); g, s = (a.reshape(X.shape) for a in height(X.ravel(), Y.ravel()))
z = s if kind == 'surface' else g; print('range', np.nanmin(z), np.nanmax(z), 'empty', np.isnan(z).mean())
S = 4; gy, gx = np.gradient(np.nan_to_num(z, nan=-11)); shade = np.clip(1 - .35 * (gx - gy), .35, 1.5)
t = np.clip((np.nan_to_num(z, nan=-11) + 11) / 45, 0, 1) ** .5; im = np.clip(np.stack([t * 255 * shade, t * 235 * shade, (.25 + t * .6) * 230 * shade], -1), 0, 255).astype('u1')
im = Image.fromarray(im).resize((X.shape[1] * S, X.shape[0] * S), 0); d = ImageDraw.Draw(im)
for x in range(int(x0 // 20 * 20 + 20), int(x1), 20): d.line([((x - x0) * S, 0), ((x - x0) * S, im.height)], fill=(255, 0, 0) if x % 100 == 0 else (90, 90, 90)); d.text(((x - x0) * S + 2, 2), str(x), fill=(255, 255, 0))
for y in range(int(y0 // 20 * 20 + 20), int(y1), 20): d.line([(0, (y1 - y) * S), (im.width, (y1 - y) * S)], fill=(255, 0, 0) if y % 100 == 0 else (90, 90, 90)); d.text((2, (y1 - y) * S + 1), str(y), fill=(255, 255, 0))
im.save(sys.argv[5])
