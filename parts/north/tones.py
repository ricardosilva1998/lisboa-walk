# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tone of named boxes in a photo or browser picture, linear light: brightness, red/blue, and brightness against the box called wall.
uv run --with numpy --with pillow python parts/north/tones.py <picture> name=x0,y0,x1,y1 ...   (boxes as shares of width and height)"""
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB'), np.float32) / 255; a = np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); h, w = a.shape[:2]; got = {}
for s in sys.argv[2:]:
    n, b = s.split('='); x0, y0, x1, y1 = map(float, b.split(',')); p = a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3); assert len(p), n
    y = p @ np.float32([.2126, .7152, .0722]); got[n] = (np.median(y), np.median(p[:, 0]) / np.median(p[:, 2]), y.std() / y.mean())
for n, (y, rb, sd) in got.items(): print(f"{n:12} light {y:.3f}  red/blue {rb:.2f}  spread {sd:.2f}" + (f"  of wall {y / got['wall'][0]:.2f}" if 'wall' in got else ''))
