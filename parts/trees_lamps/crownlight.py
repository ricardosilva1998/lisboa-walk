# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""How bright is a crown beside a white wall in the same picture? Linear light, dark tenth / middle / bright tenth of the crown over the wall's middle.
  uv run -q --with pillow --with numpy python parts/trees_lamps/crownlight.py <picture> <crown x0,y0,x1,y1> <wall x0,y0,x1,y1>      (0..1 of width and height; sky pixels, bluer than green, are left out)"""
import sys
import numpy as np
from PIL import Image
def measure(f, crown, wall):
    a = np.asarray(Image.open(f).convert('RGB'), float) / 255; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); h, w = a.shape[:2]
    cut = lambda b: a[int(b[1] * h):int(b[3] * h), int(b[0] * w):int(b[2] * w)].reshape(-1, 3); c = cut(crown); c = c[c[:, 2] < c[:, 1] * 1.05 + .002]; L = np.array([.2126, .7152, .0722]); y = np.sort(c @ L); m = c.mean(0)
    white = np.median(cut(wall) @ L); return [round(float(y[int(q * len(y))] / white), 3) for q in (.1, .5, .9)], [round(float(v), 2) for v in m / m[1]], round(float(white), 2), len(y)
if __name__ == '__main__': print(sys.argv[1].split('/')[-1], *measure(sys.argv[1], *[[float(v) for v in k.split(',')] for k in sys.argv[2:4]]))
