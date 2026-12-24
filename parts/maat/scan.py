# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The laser heights in the building's own frame (u along the power station's river front, v towards the city), kept in cache/scan.npz.
uv run -q --with rasterio --with pyproj --with pillow python parts/maat/scan.py [out.png]     frame: world() and local() below, angle fitted to the station's walls"""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ANGLE, ORIGIN = math.radians(-17.6), (-5250., -400.)
def world(u, v): return ORIGIN[0] + u * math.cos(ANGLE) - v * math.sin(ANGLE), ORIGIN[1] + u * math.sin(ANGLE) + v * math.cos(ANGLE)
def local(x, y): x, y = x - ORIGIN[0], y - ORIGIN[1]; return x * math.cos(ANGLE) + y * math.sin(ANGLE), -x * math.sin(ANGLE) + y * math.cos(ANGLE)
U, V = np.arange(-60, 260.1, .5), np.arange(-50, 130.1, .5)
def grids():
    f = HERE / 'cache/scan.npz'
    if not f.exists():
        sys.path.insert(0, str(HERE.parents[1] / 'tools')); from height import height
        u, v = np.meshgrid(U, V); g, s = height(*(a.ravel() for a in world(u, v))); f.parent.mkdir(exist_ok=True); np.savez_compressed(f, g=g.reshape(u.shape).astype('f4'), s=s.reshape(u.shape).astype('f4'))
    d = np.load(f); return d['g'], d['s']
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    x, y = world(100, 37); assert np.allclose(local(x, y), (100, 37)); g, s = grids(); print(s.shape, 'empty', np.isnan(s).mean())
    if len(sys.argv) > 1:
        z = s[::-1]; gy, gx = np.gradient(z); sh = np.clip(1 - .35 * (gx - gy), .4, 1.5); t = np.clip((z + 10.5) / 38, 0, 1) ** .6; h = np.stack([t * 255, 80 + 160 * np.abs(np.sin(t * 9)), 255 - t * 200], -1) * sh[..., None]
        K = 3; im = Image.fromarray(np.clip(h, 0, 255).astype('u1')).resize((z.shape[1] * K, z.shape[0] * K), 0); d = ImageDraw.Draw(im)
        for a in range(-60, 261, 10): c = (255, 255, 255) if a % 50 == 0 else (0, 0, 0); X = (a + 60) * 2 * K; d.line([(X, 0), (X, im.height)], fill=c); d.text((X + 1, 1), str(a), fill=(255, 255, 0))
        for a in range(-50, 131, 10): c = (255, 255, 255) if a % 50 == 0 else (0, 0, 0); Y = (130 - a) * 2 * K; d.line([(0, Y), (im.width, Y)], fill=c); d.text((1, Y + 1), str(a), fill=(255, 255, 0))
        im.save(sys.argv[1])
