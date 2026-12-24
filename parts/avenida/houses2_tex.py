# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Iron of heritage.py and no69.py, drawn with pillow after the photos (nothing copied from them): tex/heritage_rail_c (upper half: open wrought scrolls, lower half: dense cast iron, each 1.8 m wide and repeating sideways), tex/no69_rail_c (one window panel, 2 : 1). Alpha = iron.
uv run -q --with numpy --with pillow python parts/avenida/houses2_tex.py"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw
N, UP = 1024, 2; T = pathlib.Path(__file__).resolve().parent / 'tex'
class Pen:
    """Draws in metres, z up, on a piece wide x high metres that becomes N x N/2 points; wrap: goes on at the other edge."""
    def __init__(s, wide, high, wrap): s.im = Image.new('L', (N * UP, N * UP // 2)); s.d = ImageDraw.Draw(s.im); s.kx, s.kz, s.wide, s.wrap, s.fat = N * UP / wide, N * UP / 2 / high, wide, wrap, 1.25 if wrap else 1.
    def line(s, P, r):
        for d in (-s.wide, 0, s.wide) if s.wrap else (0,):
            Q = [((x + d) * s.kx, N * UP // 2 - z * s.kz) for x, z in P]; q = r * (s.kx + s.kz) / 2 * s.fat; s.d.line(Q, fill=255, width=max(1, round(2 * q)), joint='curve'); [s.d.ellipse([x - q, z - q, x + q, z + q], fill=255) for x, z in Q]
    def dot(s, x, z, r): s.line([(x, z), (x + .0005, z)], r)
    def curl(s, x, z, r, a, turn, w, to=.25, n=40):
        """Scroll round (x, z): starts at angle a (degrees) and radius r, winds turn degrees inwards to the share to of r."""
        t = np.linspace(0, 1, n); s.line([(x + r * (1 - (1 - to) * q) * math.cos(math.radians(a + turn * q)), z + r * (1 - (1 - to) * q) * math.sin(math.radians(a + turn * q))) for q in t], w); s.dot(x + r * to * math.cos(math.radians(a + turn)), z + r * to * math.sin(math.radians(a + turn)), w * 1.7)
    def done(s, size): return np.asarray(s.im.resize(size, Image.LANCZOS), float) / 255
def bend(P, n=10):
    """Smooth curve through the points."""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; return [tuple(q) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for q in .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)] + [tuple(P[-1])]
def ends(p, h): W = p.wide; p.line([(0, .02), (W, .02)], .012); p.line([(0, h - .015), (W, h - .015)], .014)
def wrought(p):
    """Photo he-06, first and second floor: upright bars far apart, thin lyres and curls between them (drawn 1.1 m high)."""
    ends(p, 1.1); p.line([(0, .13), (1.8, .13)], .006); B = .6
    for i in range(3):
        x = B * i; p.line([(x, 0), (x, 1.1)], .013); c = x + B / 2
        for s in (-1, 1):
            f = lambda a: a if s > 0 else 180 - a; k = lambda q: q * s
            p.line(bend([(c + s * u, z) for u, z in ((.0, .13), (.10, .22), (.20, .38), (.235, .55), (.20, .70), (.12, .80))]), .0065); p.curl(c + s * .115, .895, .10, f(-80), k(430), .0065); p.curl(c + s * .10, .50, .085, f(-60), k(420), .0060); p.line(bend([(c + s * .14, .43), (c + s * .06, .30), (c, .24)]), .006); p.curl(c + s * .21, .22, .062, f(100), k(-400), .0060); p.curl(c + s * .235, .985, .05, f(180), k(-380), .0055)
        p.line([(c, .13), (c, .36)], .0065); p.dot(c, .40, .020); p.dot(c, .66, .016); p.line([(c, .66), (c, .80)], .006)
def cast(p):
    """Photo he-06, third and fourth floor: close cast iron, a shield in every field, leaves and rings round it (drawn .92 m high)."""
    ends(p, .92); p.line([(0, .12), (1.8, .12)], .007); p.line([(0, .80), (1.8, .80)], .007); B = .3
    for i in range(6):
        x = B * i; c = x + B / 2; p.line([(x, .02), (x, .90)], .011); [p.dot(x, z, r) for z, r in ((.20, .020), (.33, .015), (.46, .023), (.60, .015), (.73, .020))]; [p.dot(x + d, .86, .021) for d in (.05, .15, .25)]; [p.dot(x + d, .07, .019) for d in (.075, .15, .225)]
        for s in (-1, 1):
            f = lambda a: a if s > 0 else 180 - a; k = lambda q: q * s
            p.curl(c + s * .075, .68, .062, f(200), k(-420), .0095); p.curl(c + s * .072, .24, .060, f(160), k(420), .0095); p.line(bend([(c + s * u, z) for u, z in ((.0, .15), (.05, .33), (.062, .46), (.05, .58), (0, .74))]), .0095); p.line([(c + s * .062, .46), (c + s * .15, .46)], .008); p.line([(c + s * .06, .40), (c + s * .13, .33)], .008); p.line([(c + s * .06, .52), (c + s * .13, .60)], .008)
        p.dot(c, .46, .034); p.line([(c, .15), (c, .40)], .008); p.line([(c, .52), (c, .76)], .008)
def panel(p):
    """Photo re-11: a mask in an oval, two pairs of scrolls, a frame of thin bars, leaves at the ends (1.2 x .6 m)."""
    p.line([(0, .02), (1.2, .02)], .012); p.line([(0, .575), (1.2, .575)], .022); p.line([(.02, .52), (1.18, .52)], .007); p.line([(.02, .075), (1.18, .075)], .007)
    for x in (.012, .16, 1.04, 1.188): p.line([(x, .02), (x, .57)], .010)
    p.line([(.6 + .085 * math.cos(t), .30 + .15 * math.sin(t)) for t in np.linspace(0, math.tau, 40)], .012); p.dot(.6, .33, .040); p.line([(.6, .20), (.6, .30)], .022); p.dot(.6, .49, .026); p.dot(.6, .11, .026)
    for s in (-1, 1):
        f = lambda a: a if s > 0 else 180 - a; k = lambda q: q * s; X = lambda u: .6 + s * u
        p.curl(X(.21), .39, .105, f(215), k(-480), .0100); p.curl(X(.21), .19, .100, f(145), k(480), .0100); p.curl(X(.345), .30, .085, f(180), k(420), .0090); p.line([(X(.28), .30), (X(.12), .30)], .009); p.curl(X(.375), .45, .050, f(-90), k(400), .0085); p.curl(X(.375), .14, .050, f(90), k(-400), .0085)
        for z in (.13, .21, .29, .37, .45): p.line([(X(.515), z - .02), (X(.47), z + .035)], .012); p.line([(X(.515), z - .02), (X(.56), z + .035)], .012)
        p.line([(X(.515), .08), (X(.515), .51)], .010)
def save(name, a): out = np.zeros((*a.shape, 4)); out[..., :3] = .12; out[..., 3] = a; f = T / f'{name}_c.webp'; Image.fromarray((out * 255 + .5).astype('u1')).save(f, quality=88, method=6, exact=True); print(f.name, a.shape, f.stat().st_size // 1024, 'kB; iron', [round(float(q.mean()), 2) for q in np.array_split(a, 2)])
if __name__ == '__main__':
    a, b, c = Pen(1.8, 1.1, True), Pen(1.8, .92, True), Pen(1.2, .6, False); wrought(a); cast(b); panel(c); save('heritage_rail', np.vstack([a.done((N, N // 2)), b.done((N, N // 2))])); save('no69_rail', c.done((512, 256)))
