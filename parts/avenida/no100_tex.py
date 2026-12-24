# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Wall tiles of no100.py, drawn after photo pr-01 (nothing copied from it): tex/no100_tile_c, 1.12 m wide, repeats sideways; tex/no100_rail_c, the cast-iron rail, 1.8 m wide, .95 m high (twice, for the two rows houses.railing knows). Lower three quarters: the wall pattern, three medallions of 2 x 2 tiles high; above it the blue border strip.
uv run -q --with numpy --with pillow python parts/avenida/no100_tex.py"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw
from houses2_tex import Pen, bend, save
N, UP = 1024, 2; M = N * UP // 4; T = pathlib.Path(__file__).resolve().parent / 'tex'; WHITE, BLUE, PALE = (218, 218, 210), (88, 102, 140), (158, 167, 182)
def medallion():
    """One medallion of 28 cm: rings and an eight-cornered frame in the middle, a rosette on the four corners."""
    im = Image.new('RGB', (M, M), WHITE); d = ImageDraw.Draw(im); k = M / 28; at = lambda x, y: (x * k, y * k)
    def ring(x, y, r, w, c): d.ellipse([*at(x - r, y - r), *at(x + r, y + r)], outline=c, width=round(w * k))
    def dot(x, y, r, c): d.ellipse([*at(x - r, y - r), *at(x + r, y + r)], fill=c)
    def poly(x, y, r, n, turn, w, c): p = [at(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1) + turn]; d.line(p + p[1:2], fill=c, width=round(w * k), joint='curve')
    for x in (0, 28):
        for y in (0, 28): ring(x, y, 5.4, .8, PALE); ring(x, y, 4.2, .35, BLUE); dot(x, y, 1.5, BLUE); [dot(x + 2.9 * math.cos(a), y + 2.9 * math.sin(a), .75, BLUE) for a in np.arange(8) * math.pi / 4]
    poly(14, 14, 13.2, 8, math.pi / 8, .9, BLUE); poly(14, 14, 11.6, 8, math.pi / 8, .4, PALE); ring(14, 14, 8.6, 1., PALE); ring(14, 14, 7.2, .35, BLUE); dot(14, 14, 1.7, BLUE); ring(14, 14, 3., .4, BLUE)
    for i in range(8):
        a = i * math.pi / 4; p = lambda r, b: at(14 + r * math.cos(a + b), 14 + r * math.sin(a + b)); d.polygon([p(3.4, 0), p(5.2, .22), p(6.8, 0), p(5.2, -.22)], fill=BLUE if i % 2 else PALE); dot(14 + 10.1 * math.cos(a), 14 + 10.1 * math.sin(a), .7, BLUE)
    return im
def border(h):
    """Chain of dark links on a pale ground between two blue lines."""
    im = Image.new('RGB', (N * UP, h), (186, 196, 210)); d = ImageDraw.Draw(im); s = N * UP / 16
    for y0, y1 in ((0, .10), (.90, 1.)): d.rectangle([0, h * y0, N * UP, h * y1], fill=BLUE)
    for i in range(16): x = i * s; d.rectangle([x + s * .10, h * .36, x + s * .62, h * .64], fill=(52, 70, 124)); d.ellipse([x + s * .66, h * .28, x + s * 1.06, h * .72], fill=WHITE, outline=BLUE, width=6)
    return im
def rail(p):
    """Photo pr-01, second floor: close upright bars joined by small arches, a lyre in every second field, rings along the foot (drawn .95 m high)."""
    [p.line([(0, z), (1.8, z)], w) for z, w in ((.02, .012), (.16, .008), (.80, .007), (.935, .014))]; B = .12
    for i in range(15):
        x = B * i; p.line([(x, .02), (x, .86)], .0085); p.line([(x + B / 2 + B / 2 * math.cos(a), .86 + .065 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], .0065); p.line([(x + B / 2 + .036 * math.cos(a), .09 + .046 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)], .0065); p.dot(x, .48, .014)
    for i in range(5):
        c = .36 * i + .18
        for s in (-1, 1):
            f = lambda a: a if s > 0 else 180 - a; p.line(bend([(c + s * u, z) for u, z in ((0, .20), (.055, .27), (.095, .40), (.085, .54), (.050, .66))]), .010); p.curl(c + s * .075, .70, .045, f(200), s * -430, .008); p.curl(c + s * .042, .34, .036, f(-60), s * 400, .007)
        p.dot(c, .46, .022); p.line([(c, .20), (c, .72)], .008); p.dot(c, .74, .018)
if __name__ == '__main__':
    p = Pen(1.8, .95, True); rail(p); q = p.done((N, N // 2)); save('no100_rail', np.vstack([q, q]))
    r = np.random.default_rng(100); A = Image.new('RGB', (N * UP, N * UP), WHITE); m = medallion(); [A.paste(m, (i * M, N * UP - (j + 1) * M)) for i in range(4) for j in range(4)]; b = border(round(N * UP * .19)); A.paste(b, (0, round(N * UP * .03)))
    a = np.asarray(A.resize((N, N), Image.LANCZOS), float) / 255; t = N // 8; tone = np.kron(r.normal(1, .035, (8, 8)), np.ones((t, t))); a *= tone[..., None]
    g = np.zeros((N, N)); [(g.__setitem__((slice(None), slice(i * t, i * t + 3)), 1), g.__setitem__((slice(max(i, 2) * t, max(i, 2) * t + 3), slice(None)), 1)) for i in range(8)]; a = a * (1 - .32 * g[..., None])
    f = T / 'no100_tile_c.webp'; Image.fromarray((a.clip(0, 1) * 255 + .5).astype('u1')).save(f, quality=88, method=6); lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); print(f.name, f.stat().st_size // 1024, 'kB; mean light, wall and border', lin[N // 4:].mean((0, 1)).round(3), lin[40:220].mean((0, 1)).round(3))
