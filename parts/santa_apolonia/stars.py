# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Black pinwheels in the white paving before the station, as shapes: black = wheels(area), area and result in the station's frame (o metres out of the front, y from its north corner, see station.py).
Read from Wikimedia photo santa-apolonia-614 (2017) laid flat, checked with 177 (2022). A wheel is four right-angled triangles, long side on the grid line, a quarter turn apart; the arms of two neighbours fill the line between them.
Safe: middle part y 18 to 34, o 4 to 19. Beyond it the same rule goes on, shortcut: nobody has seen those parts, correct them when a photo from above turns up.
uv run -q --with numpy --with shapely --with pillow python parts/santa_apolonia/stars.py      self-check and shots/05-stars.jpg"""
import math, pathlib
from shapely import Polygon, box
from shapely.ops import unary_union
STEP, O0, Y0 = 3.6, 18.7, 19.5      # grid; row 0 lies 18.7 m before the front, column 0 at y 19.5
def arm(i, c):
    """Arm of the wheel at row i (towards the front), column c; 0: none."""
    if i % 8 == 4 and c % 4 == 0: return 4.8
    if (i % 8 in (3, 5) and c % 4 == 0) or (i % 8 == 4 and c % 4 in (1, 3)): return 0
    if i % 8 in (3, 5): return 1.2      # quiet rows beside the large wheels
    return 2.4 if (i + c) % 2 == 0 else 1.2
def nodes(o0, o1, y0, y1):
    for i in range(math.floor((O0 - o1) / STEP) - 2, math.ceil((O0 - o0) / STEP) + 3):
        for c in range(math.floor((y0 - Y0) / STEP) - 2, math.ceil((y1 - Y0) / STEP) + 3):
            a = arm(i, c)
            if a: yield O0 - i * STEP, Y0 + c * STEP, a
            for di, dc in ((1, 0), (0, 1)):      # two small neighbours leave a gap: a tiny wheel in it
                if a == arm(i + di, c + dc) == 1.2: yield O0 - (i + di / 2) * STEP, Y0 + (c + dc / 2) * STEP, .6
def wheel(o, y, a):
    for k in range(4): c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]; yield Polygon([(o, y), *((o + u * c - v * s, y + u * s + v * c) for u, v in ((a, 0), (a / 2, -a / 2)))])
def wheels(area): o0, y0, o1, y1 = area.bounds; return unary_union([t.buffer(-.004) for n in nodes(o0, o1, y0, y1) for t in wheel(*n)]).intersection(area)
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    A = box(1, 0, 20.5, 50.4); T = [t for n in nodes(1, 20.5, 0, 50.4) for t in wheel(*n)]; U = unary_union(T); lost = sum(t.area for t in T) - U.area; assert lost < 1e-3 * U.area, f'wheels overlap: {lost:.2f} m2'
    B = wheels(A); print('black', round(B.area / A.area * 100), '% of the paving,', len(B.geoms), 'triangles')
    f = pathlib.Path(__file__).resolve().parent; im = Image.open(f / 'cache/f4.jpg').convert('RGB'); d = ImageDraw.Draw(im); [d.polygon([((y - 17) * 75, (o - 1) * 75) for o, y in g.exterior.coords], outline=(255, 30, 30), width=4) for g in B.geoms]      # cache/f4.jpg: photo 614 laid flat by cache/flat.py
    im2 = Image.new('RGB', (1500, 585), (214, 205, 186)); d = ImageDraw.Draw(im2); [d.polygon([(y * 29.7, (o - 1) * 29.7) for o, y in g.exterior.coords], fill=(52, 54, 54)) for g in B.geoms]; both = Image.new('RGB', (1500, im.height + 593), 'white'); both.paste(im, (0, 0)); both.paste(im2, (0, im.height + 8)); both.save(f / 'shots/05-stars.jpg', quality=88)
