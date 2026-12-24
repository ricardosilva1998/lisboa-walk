# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights of the park as a grid in the avenue's (s, u): data/laser.npz (ground, surface; 1 m) and cache/laser.png.
uv run -q --with rasterio --with pyproj --with numpy --with pillow python parts/parque/laser.py"""
import pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'parts/avenida')]
import guard; from height import height; from map import xy
S, U = np.arange(1120, 1960.), np.arange(-290, 291.)
if __name__ == '__main__':
    s, u = np.meshgrid(S, U, indexing='ij'); x, y = xy(s.ravel(), u.ravel()); g, t = (q.reshape(s.shape).astype('f4') for q in height(x, y)); print('empty', np.isnan(g).mean().round(4), 'ground', np.nanmin(g), np.nanmax(g))
    np.savez_compressed(HERE / 'data/laser.npz', g=g, t=t); gy, gx = np.gradient(np.nan_to_num(t)); shade = np.clip(.62 + .35 * (gy - gx) / np.sqrt(1 + gx**2 + gy**2), 0, 1); h = np.clip((t - g) / 30, 0, 1)[..., None]
    im = shade[..., None] * ((1 - h) * np.array([235, 230, 215]) + h * np.array([40, 120, 60])); Image.fromarray(np.nan_to_num(im[::-1]).astype('u1')).resize((1162, 1680)).save(HERE / 'cache/laser.png')
