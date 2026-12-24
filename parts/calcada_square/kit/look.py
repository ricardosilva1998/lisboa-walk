# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The kit laid flat, seen from above: checks places and size of the drawings.   ... python parts/calcada_square/kit/look.py <out.png> x0 y0 x1 y1 [pixels per metre]   (Marques ring, middle 0, 0, avenue along +y)"""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
import shapely, kit
def sample(name, uv): a = np.asarray(Image.open(kit.HERE / f'{name}_c.webp').convert('RGB')); h, w = a.shape[:2]; return a[((1 - uv[..., 1] % 1) * h).astype(int) % h, (uv[..., 0] % 1 * w).astype(int) % w]
def view(black, cells, x0, y0, x1, y1, k):
    x, y = np.meshgrid(np.arange(x0, x1, 1 / k), np.arange(y1, y0, -1 / k)); p = np.stack([x, y], -1); out = sample('white', p / 3)
    def inside(rings):
        im = Image.new('L', x.shape[::-1]); d = ImageDraw.Draw(im); [d.polygon([((a - x0) * k, (y1 - b) * k) for a, b in r], fill=v) for r, v in rings]; return np.asarray(im) > 0
    m = inside([(r, v) for g in shapely.get_parts(black) for r, v in [(g.exterior.coords, 255), *((i.coords, 0) for i in g.interiors)]]); out = np.where(m[..., None], sample('black', p / 3), out)
    for c in cells: q, uv = kit.cell(*c); m = inside([(q, 255)]); out = np.where(m[..., None], sample(kit.CELLS[c[0]][0], uv(p)), out)
    return Image.fromarray(out)
if __name__ == '__main__': b = [float(v) for v in sys.argv[2:]]; view(*kit.marques(0, 0, math.pi / 2), *b[:4], b[4] if len(b) > 4 else 40).save(sys.argv[1])
