# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""rings.py photo x0 y0 x1 y1 k out z:r[:label] ...   draw front half rings (height above foot, radius) of the solved camera over a photo crop"""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys, json, numpy as np
sys.path.insert(0, '.'); sys.dont_write_bytecode = True      # run from parts/monument/measure
import ov
from camfit import cam, proj
from PIL import Image, ImageDraw
n = sys.argv[1]; x0, y0, x1, y1, k = map(int, sys.argv[2:7]); out = sys.argv[7]; c = cam(np.array(ov.CAMS[n]), ov.size(n))
im = Image.open(ov.REF + n + '.jpg').convert('RGB').crop((x0, y0, x1, y1)); im = im.resize((im.width * k, im.height * k), Image.LANCZOS); d = ImageDraw.Draw(im)
e = c[0][:2] / np.linalg.norm(c[0][:2]); pp = np.array([-e[1], e[0]]); cols = [(255, 0, 0), (255, 255, 0), (0, 255, 0), (0, 255, 255), (255, 0, 255), (255, 128, 0)]
for i, a in enumerate(sys.argv[8:]):
    z, r = map(float, a.split(':')[:2]); t = np.radians(np.linspace(-90, 90, 60)); P = np.column_stack([r * (np.cos(t)[:, None] * e + np.sin(t)[:, None] * pp), np.full(60, z)]); uv = (proj(c, P) - [x0, y0]) * k
    d.line([tuple(p) for p in uv], fill=cols[i % 6], width=1); d.text(tuple(uv[30 + 8 * (i % 3 - 1)] + [0, -11]), f'{z:g}', fill=cols[i % 6])
im.save(out, quality=92); print(im.size)
