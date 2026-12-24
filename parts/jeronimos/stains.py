# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stains as thin see-through sheets 12 mm before the walls: grey runs under parapets and gutters, black crust on west faces, rust-brown damp at the foot (places from photos 013, 682, 171)."""
import math
import numpy as np
from kit import *
from ground import E, EP, W_, WP
import paint
S = paint.SIZE['ashlar']; R = np.random.default_rng(81)
def soak(m, y0, y1, top, h, t0=0., part=0, o=.012, less=0):
    """Grey rain stain hanging from the edge at `top`, h metres long at most, on the joints of the wall. t0 as in crust(); part: which quarter of the sheet; less: starts so many courses further down, where it is fainter."""
    C_ = .36; edge = math.ceil(top / C_ - 1e-6) * C_; u = lambda y: (t0 + y) / (4 * S) + part / 4; v = lambda z: 1 - (edge - z) / S - less / 16; h = min(h, S - (edge - top) - less * C_ - .02)
    m.add([(o, y0, top - h), (o, y1, top - h), (o, y1, top), (o, y0, top)], [[0, 1, 2, 3]], 'soak', uv=[(u(a), v(b)) for a, b in ((y0, top - h), (y1, top - h), (y1, top), (y0, top))])
def rust(m, y0, y1, z0, h=2.3, o=.014):
    a = R.uniform(0, 1); w = (y1 - y0) / 11.5 * 2.3 / h; m.add([(o, y0, z0), (o, y1, z0), (o, y1, z0 + h), (o, y0, z0 + h)], [[0, 1, 2, 3]], 'rust', uv=[(a, 0), (a + w, 0), (a + w, 1), (a, 1)])
def drip(m, y0, y1, top, h, o=.014):
    """The rust sheet upside down: ochre runs below a sill (photo 1542)."""
    t = Mesh(); rust(t, y0, y1, 0, h, o); m.add([(a, b, top - c) for a, b, c in t.v], [f[::-1] for f in t.f], 'rust', uv=t.uv[0])
def crust(m, y0, y1, z0, z1, t0, zt, o=.013):
    """Black blocks; the sheet's joints are those of the wall. t0: wall coordinate of y = 0 (what the wall's own projection counts), zt: whole sheets up."""
    u = lambda y: (t0 + y) / (2 * S); m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], 'crust', uv=[(u(a), (b - zt * S) / (3 * S)) for a, b in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))])
def shaft(m, u, w, o, top, h, part, less):
    """The sheet folded round a buttress: flanks, cut corners and front."""
    q = half_oct(w, o)[1:] + [half_oct(w, o)[0]]
    for (oa, ya), (ob, yb) in zip(q, q[1:]):
        a, b = np.array([ya, -oa]), np.array([yb, -ob]); a, b = (np.array([a[0], 0.]), b) if oa < 0 else (a, np.array([b[0], 0.])) if ob < 0 else (a, b); n = math.dist(a, b); t = Mesh(); soak(t, 0, n, top, h, float((b - a) @ a / n), part, .012, less); stand(m, t, (u + a[0], a[1]), (u + b[0], b[1]))
def wing(m):
    f = Mesh()
    for first, pitch, sgn in ((E, EP, 1), (W_, WP, -1)):
        for k in range(11):
            u = first + sgn * pitch * k; w = sgn < 0; c = u - sgn * pitch / 2; lo, hi = c - pitch / 2 + .40, c + pitch / 2 - .40; p = int(R.integers(4)); less = 0 if w else int(R.integers(1, 4)); t0 = -c      # each bay is a copy: its joints count from its own middle
            for a, b, h in ((lo, c - .98, 5.4), (c + .98, hi, 5.4), (c - .98, c + .98, 1.55)): R.random() < .62 and soak(f, a, b, 9.26, h * R.uniform(.3, 1.), t0, int(R.integers(4)), .012, less + int(R.integers(3)))      # under the parapet, clear of the window
            R.random() < .5 and soak(f, lo, hi, 2.0, 1.5, t0, (p + 1) % 4, .012, less + 5)
            p = int(R.integers(4)); less = int(R.integers(0, 3)); shaft(m, u, .83, .75, 10.44, 5.6, p, less); shaft(m, u, .85, 1.0, 2.7, 2.8, (p + 2) % 4, less)
            R.random() < .5 and rust(f, u - .47, u + .47, -5.4, 1.2, 1.315)
    for a, b in ((-9.1, -5.7), (6.3, 9.0)): t = Mesh(); soak(t, a, b, 13.1, 1.4, 0, 1, .012, 6); moved(f, t, 3.0, -.0)
    for c, w in ((-10.22, 1.3), (-5.5, .9), (4.45, .9), (9.4, 1.3)): t = Mesh(); soak(t, -w / 2, w / 2, 15.4, 2.2, 0, int(R.integers(4)), 1.03, 5); moved(f, t, 3.0, c)
    south(m, f)
def side(m, t, u, s):
    """Sheet on the flank of a buttress; y of the drawing = v (from -1 to 0)."""
    east(m, t, u, 0) if s > 0 else west(m, mirrored(t), u, 0)
def mirrored(t): k = Mesh(); k.join(t, (0, 0, 0), True); return k
def church(m):
    # The south front was cleaned (photos 597, 598): damp at its foot, ochre runs below the sills, faint grey under cornice and strings. Black stays on the west faces of the transept (013).
    f = Mesh(); W = -7.7
    for a, b in ((115.3, 123.2), (125.6, 133.6), (147.2, 153.8)): rust(f, a, b, G)
    for c, h in ((130.05, 3.4), (150.75, 4.2)): drip(f, c - 2.2, c + 2.2, 1.24, h)
    for i, (a, b, top, h) in enumerate(((115.3, 123.2, 15.1, 3.0), (125.7, 133.9, 15.1, 2.4), (147, 153.7, 15.1, 3.2), (115.3, 117.2, 9.5, 2.2), (125.7, 127.0, 9.5, 2.6), (133.1, 134.4, 10.6, 3.0), (146.4, 147.6, 10.6, 3.0), (115.3, 117.5, 2.4, 2.0), (120.8, 123.2, 2.4, 2.4), (133.0, 134.4, 2.4, 2.4), (146.4, 147.7, 2.4, 2.4))): soak(f, a, b, top, h, 0, i % 4, .012, 4 + i % 3)
    south(m, f, W); f = Mesh(); rust(f, 104.3, 115, G); soak(f, 104.4, 114.9, 15.4, 2.6, 0, 2, .012, 5); soak(f, 104.4, 107.0, 9.4, 2.4, 0, 1, .012, 5); soak(f, 112.3, 114.9, 9.4, 2.0, 0, 3, .012, 4); south(m, f, -8.9)
    # west faces: y of the drawing runs from north to south, the wall's own projection counts -v
    t = Mesh(); crust(t, 0, 9.35, -3.5, 11.5, 11.5, -1); rust(t, 0, 9.3, G); soak(t, 0, 9.35, 11.4, 3.6, 11.5, 2, .012, 1); west(m, t, 158.85, -11.5)
    t = Mesh(); crust(t, 0, 3.8, 2.0, 17.8, 7.7, 0); soak(t, 0, 3.8, 17.7, 5, 7.7, 1); rust(t, 0, 3.8, G); west(m, t, 153.9, -7.7)
    f = Mesh(); soak(f, 159, 173.1, 11.2, 2.6, 0, 0, .012, 4); rust(f, 159, 173, G, 1.3); south(m, f, -20.85); f = Mesh(); rust(f, 154, 158.8, G); soak(f, 154, 157.8, 17.4, 4.4, 0, 3, .012, 1); south(m, f, -11.5)
    f = Mesh(); soak(f, 179.4, 198.4, 12.1, 3.6, 0, 1, .012, 3); south(m, f, -1.0)
