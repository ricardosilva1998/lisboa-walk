# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reads the laser scan round this piece once -> data/scan.npz (ground, surface, 25 cm grid resampled from 50 cm), and prints what stands there. uv run -q --with numpy --with rasterio --with pyproj --with pillow python parts/jose_c/study.py"""
import pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
from height import height
X0, X1, Y0, Y1 = -165, -60, 585, 715
gx, gy = np.meshgrid(np.arange(X0, X1 + .1, .5), np.arange(Y0, Y1 + .1, .5)); g, s = height(gx.ravel(), gy.ravel())
np.savez_compressed(HERE / 'data/scan.npz', box=[X0, X1, Y0, Y1], step=.5, ground=g.reshape(gx.shape).astype('f4'), surface=s.reshape(gx.shape).astype('f4'))
from PIL import Image, ImageDraw
import json, re
t = (ROOT / 'docs/study/test/jose_one.md').read_text(); O = json.loads(re.search(r'`(\[\[.*?\]\])`', t).group(1))
S = s.reshape(gx.shape); a = np.clip((S - 9) / 26, 0, 1); im = Image.fromarray(np.uint8(np.nan_to_num(a)[::-1] * 255)).resize((gx.shape[1] * 6, gx.shape[0] * 6), 0).convert('RGB'); d = ImageDraw.Draw(im); at = lambda p: ((p[0] - X0) * 12 + 3, (Y1 - p[1]) * 12 + 3)
d.line([at(p) for p in O + O[:1]], fill=(255, 0, 255), width=2)
for m in re.finditer(r'^\| [WE] \| ([^|]+)\|.*\| ([-\d., ]+) \|$', t, re.M):
    c = [tuple(map(float, q.split(','))) for q in m.group(2).split()]; d.line([at(p) for p in c + c[:1]], fill=(0, 255, 255)); d.text(at(np.mean(c, 0)), m.group(1).strip()[:14], fill=(255, 255, 0))
im.save(HERE / 'cache/scan.png')
