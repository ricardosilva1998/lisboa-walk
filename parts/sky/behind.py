# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Compares the pictures of behind.mjs: what is there with everything drawn (b) but not with the rule (a, c)? uv run --with pillow --with numpy python parts/sky/behind.py <folder>"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
bad = 0; folder = Path(sys.argv[1])
for f in sorted(folder.glob('*-a.png')):
    a, b, c = (np.asarray(Image.open(str(f)[:-5] + k + '.png').convert('RGB').filter(ImageFilter.BoxBlur(1)), int) for k in 'abc')
    off = (np.abs(a - b).max(2) > 22) & (np.abs(c - b).max(2) > 22) & (np.abs(a - c).max(2) < 14); solid = np.asarray(Image.fromarray((off * 255).astype('uint8')).filter(ImageFilter.MinFilter(3))) > 0; n = int(solid.sum())      # c: what moves by itself (water, leaves) does not count
    if n > 12: bad += 1; ys, xs = np.nonzero(solid); print('LOOK', f.name[:-6], n, 'pixels, x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
print(len(list(folder.glob('*-a.png'))), 'views,', bad, 'to look at')
