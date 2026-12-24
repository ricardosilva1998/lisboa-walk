# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Royal coats of arms in stone relief, one kit for every zone: shield with seven castles and five small shields, crown, scrolls, laurel, palms, lion mask.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY parts/statues/crest.py museum granary well     -> cache/crest_<name>.npz (v, f, uv), tex/crest_<name>{,_n,_orm}.webp, cache/crest_look/<name>_*.png (grey)
No Blender: a relief is seen only from the front, so its sheet is the front view itself, and colour, normals and dirt are read off the full shape. One mesh, one draw each.
Saved frame: metres, origin = middle of the flat back, front towards +x, z up; there is no back face. Work frame here: x to the viewer's right, z up, o = how far out of the wall (y = -o).
museum: Museu Militar, 3.2 x 3.2 m. granary: Terreiro do Trigo, 1.9 m high. well: Chafariz d'El-Rei, 2.2 m high, no crown.
carlos_arms, carlos_panel, carlos_clock, carlos_urn: opera front of São Carlos (photos 65, 300 of that zone). roque: museum of São Roque, 2.3 x 2.5 m (1094, 1282). vicente: monastery gate of São Vicente, 1.5 x 2.5 m (344), without the two boys. ajuda: pediment of the palace, 2.1 x 3.7 m (262)."""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cap      # memory guard outside the queue
import math
import numpy as np
import arch_out as O
from sdf import Field, ell, tube, V
HERE = pathlib.Path(__file__).resolve().parent; F = np.float32; TAU = math.tau; OUT = V(0, -1, 0)
SPEC = dict(museum=((3.2, 3.2, .50), .006, 4000, 1024), granary=((1.45, 1.9, .30), .004, 2200, 512), well=((1.45, 2.2, .32), .004, 2200, 512),
    carlos_arms=((6.5, 2.86, .62), .008, 10500, 1024), carlos_panel=((2.1, 1.55, .22), .004, 10000, 1024), carlos_clock=((3.0, 3.5, .36), .006, 6000, 1024), roque=((2.3, 2.5, .42), .005, 6000, 1024), vicente=((1.6, 2.5, .42), .005, 4500, 1024),
    ajuda=((2.1, 3.7, .46), .007, 5000, 1024))      # box (wide, high, deep), voxel, triangles, texture
FREE = {'carlos_arms'}      # stands free: keeps its back
SIZE = dict(carlos_panel=(1, 1.06, .967), carlos_clock=(.73, 1, 1))      # finished piece out, wide, high: panel measured in 285 and 299, clock at most .35 m before the wall

P = lambda x, z, o: V(x, -o, z)
def line(f, pts, w, th=None, k=.012, n=6, sub=False): f.add(tube([P(*p) for p in pts], np.asarray(w, float), None if th is None else np.asarray(th, float), OUT, n=n), k, sub=sub)      # pts (x, z, o)
def ball(f, x, z, o, r, k=.01, sub=False): r = np.broadcast_to(r, 3); f.add(ell(P(x, z, o), (r[0], r[2], r[1])), k, sub=sub)      # radii: wide, high, deep
def plate(f, poly, o0, o1, k=.008, sub=False):
    """A flat piece with the outline poly (x, z), from o0 to o1."""
    p = np.asarray(poly, float); q = np.roll(p, -1, 0)
    def fn(X, Y, Z):
        x, z = X[:, 0, :], Z[0, 0, :][None]; d = np.full(np.broadcast_shapes(x.shape, z.shape), 9., F); ins = np.zeros(d.shape, bool)
        for (ax, az), (bx, bz) in zip(p, q):
            e = (bx - ax, bz - az); u = np.clip(((x - ax) * e[0] + (z - az) * e[1]) / (e[0] ** 2 + e[1] ** 2 + 1e-12), 0, 1); d = np.minimum(d, np.hypot(x - ax - u * e[0], z - az - u * e[1]))
            if az != bz: ins ^= ((az > z) != (bz > z)) & (x < e[0] * (z - az) / e[1] + ax)
        return np.maximum(np.where(ins, -d, d)[:, None, :], np.maximum(F(-o1) - Y, Y + F(o0)))
    f.add((V(p[:, 0].min(), -o1, p[:, 1].min()), V(p[:, 0].max(), -o0, p[:, 1].max()), fn), k, sub=sub)
def coil(x, z, r, a0, turns, side, o0, o1, n=9):
    """Points of a scroll's end: from the rim r at angle a0 (radians) inwards, side +1 anticlockwise; rises from o0 to o1."""
    t = np.linspace(0, 1, max(5, int(n * turns) + 1)); a = a0 + side * TAU * turns * t; q = r * (1 - .78 * t); return [(x + c * math.cos(b), z + c * math.sin(b), o0 + (o1 - o0) * u) for c, b, u in zip(q, a, t)]
def band(f, pts, w, th, k=.012):
    """A scroll as carved: a strip with a hollow along its middle and a round rim on both sides."""
    q = np.asarray(pts, float); w, th = (np.broadcast_to(np.asarray(a, float), len(q)) for a in (w, th)); line(f, q, w, th, k); c = q.copy(); c[:, 2] += th * 1.05; line(f, c, w * .50, th * .55, .010, sub=True)
def escutcheon(w, h, top=.0):
    """Portuguese shield: straight top, round bottom with a small point."""
    a = np.linspace(0, math.pi, 17); return [(w / 2, h / 2 + top)] + [(w / 2 * math.cos(b), -h / 2 + w / 2 * .72 - w / 2 * .72 * math.sin(b) - (.03 * h if i == 8 else 0)) for i, b in enumerate(a)] + [(-w / 2, h / 2 + top)]
move = lambda poly, x, z, s=1.: [(x + s * a, z + s * b) for a, b in poly]
def castle(f, x, z, s, o):
    plate(f, move([(-.5, -.5), (.5, -.5), (.5, -.32), (.38, -.32), (.38, .15), (.5, .15), (.5, .5), (.28, .5), (.28, .32), (.12, .32), (.12, .5), (-.12, .5), (-.12, .32), (-.28, .32), (-.28, .5), (-.5, .5), (-.5, .15), (-.38, .15), (-.38, -.32), (-.5, -.32)], x, z, s), o - .02, o + .2 * s, .004)
    plate(f, move([(-.13, -.5), (.13, -.5), (.13, -.12), (0, .0), (-.13, -.12)], x, z, s), o + .1 * s, o + .3 * s, .004, True)
def shield(f, x, z, w, h, o, castles=.15, inner=(.50, .56), dz=0.):
    """Inner shield with the five small ones in a cross and, round it, seven castles (share of w)."""
    plate(f, move(escutcheon(w * inner[0], h * inner[1]), x, z + dz), o - .03, o + .055 * w, .006); s = w * inner[0] * .23
    for a, b in ((0, 0), (-1, 0), (1, 0), (0, 1.15), (0, -1.15)): plate(f, move(escutcheon(s, s * 1.15), x + a * s * 1.3, z + dz + b * s * 1.25), o, o + .095 * w, .004)
    e = w * (inner[0] / 2 + castles * .78); g = h * inner[1] / 2 + w * castles * .72
    for a, b in ((-1, 1), (0, 1), (1, 1), (-1, .12), (1, .12), (-.86, -.72), (.86, -.72)): castle(f, x + a * e, z + dz + b * g, w * castles, o)
def crown(f, x, z, r, o, deep):
    """Closed royal crown seen a little from below: band, leaves, five arches with pearls, ball and cross; z = band. r = half width of the band."""
    a = np.linspace(-.12, math.pi + .12, 15); ring = lambda q, dz, dr=1.: (x + r * dr * math.cos(q), z + dz * r - .16 * r * math.sin(q), o + deep * dr * math.sin(q))
    ball(f, x, z + .42 * r, o, (1.0 * r, .52 * r, deep * .82), .01)      # the cap inside: no hole
    for dz, w in ((0, .10), (.26, .07)): line(f, [ring(q, dz) for q in a], w * r, w * r, .008)
    line(f, [ring(q, .13, .97) for q in a], .13 * r, .05 * r, .006)
    for q in np.linspace(.25, math.pi - .25, 7): ball(f, *ring(q, .13, 1.02), .055 * r, .004)
    for q in np.linspace(.08, math.pi - .08, 5):
        pts = [ring(q, .28, 1.0), ring(q, .60, 1.30), ring(q, .95, 1.18), ring(q, 1.13, .68), ring(q, 1.12, .12)]; line(f, pts, [.10 * r, .11 * r, .10 * r, .08 * r, .06 * r], .07 * r, .008)
        for u in ((.44, 1.19), (.62, 1.34), (.80, 1.32), (.97, 1.18), (1.10, .92)): ball(f, *[c for c in ring(q, *u)], .075 * r, .004)
    for q in np.linspace(.08 + math.pi * .118, math.pi - .08 - math.pi * .118, 4): c = ring(q, .46, 1.08); ball(f, *c, (.10 * r, .17 * r, .07 * r), .006)
    ball(f, x, z + 1.22 * r, o + .1 * deep, .13 * r, .006)
    for p, q in (((0, 1.28), (0, 1.60)), ((-.11, 1.46), (.11, 1.46))): line(f, [(x + p[0] * r, z + p[1] * r, o + .1 * deep), (x + q[0] * r, z + q[1] * r, o + .1 * deep)], .035 * r, None, .004)
def leaf(f, x, z, a, l, w, o, lift=.3, k=.006):
    """A pointed leaf from (x, z) along the angle a, with a middle rib."""
    c, s = math.cos(a), math.sin(a); p = lambda t, u: (x + c * l * t, z + s * l * t, o + u * l); line(f, [p(0, 0), p(.35, lift * .5), p(.72, lift * .75), p(1, lift * .45)], [.25 * w, .5 * w, .38 * w, .06 * w], [.18 * w, .20 * w, .16 * w, .05 * w], k); line(f, [p(.1, lift * .2 + .10 * w / l), p(.45, lift * .6 + .20 * w / l), p(.85, lift * .7 + .16 * w / l)], .055 * w, None, .004)
def swag(f, pts, n, l, w, seed=1):
    """Laurel along a line: leaves in three rows, lying like tiles, berries between."""
    from sdf import spline
    q = spline(np.asarray(pts, float), 12); t = np.linspace(0, len(q) - 2, n).astype(int); r = np.random.default_rng(seed); line(f, pts, .28 * w, None, .01)
    for i in t:
        d = q[i + 1] - q[i]; a = math.atan2(d[1], d[0])
        for s in (-1, 0, 1): leaf(f, *q[i][:2], a + s * .78 + r.uniform(-.15, .15) * (1 if s else 2.6), l * r.uniform(.85, 1.12) * (1 if s else .8), w * (1 if s else .85), q[i][2] + (.42 * w if s == 0 else .25 * w), .28 if s else .5, .003)
        if r.random() < .4: ball(f, q[i][0] + r.uniform(-w, w) * .5, q[i][1] + r.uniform(-w, w) * .5, q[i][2] + .55 * w, .20 * w, .004)
def palm(f, pts, l, n, w=.030, o=.03):
    """Palm branch lying flat on the wall: rib and narrow leaves to both sides, longest in the middle."""
    from sdf import spline
    q = spline(np.asarray(pts, float), 10); line(f, [(*p, o + .012) for p in pts], np.linspace(w, w * .5, len(pts)), None, .006)
    for i in np.linspace(len(q) * .16, len(q) - 2, n).astype(int):
        d = q[i + 1] - q[i]; a = math.atan2(d[1], d[0]); g = l * (.55 + .45 * math.sin(math.pi * i / len(q)))
        for s in (-1, 1): b = a + s * .55; line(f, [(*q[i], o), (q[i][0] + .55 * g * math.cos(b), q[i][1] + .55 * g * math.sin(b), o + .016), (q[i][0] + g * math.cos(b + s * .10), q[i][1] + g * math.sin(b + s * .10), o - .004)], [w * .5, w * .8, w * .2], [w * .5, w * .6, w * .3], .005)
def lion(f, x, z, s, o):
    """Lion's mask, s = half width of the face, a wreath in its mouth."""
    for q in np.linspace(-.35, math.pi + .35, 13):
        c = math.cos(q), math.sin(q); line(f, [(x + .7 * s * c[0], z + .25 * s + .75 * s * c[1], o + .35 * s), (x + 1.3 * s * c[0], z + .2 * s + 1.15 * s * c[1], o + .45 * s), (x + 1.75 * s * c[0], z - .15 * s + 1.35 * s * c[1], o + .05 * s)], [.22 * s, .24 * s, .07 * s], .16 * s, .012)
    ball(f, x, z + .15 * s, o + .15 * s, (.82 * s, .95 * s, .62 * s), .03); ball(f, x, z - .38 * s, o + .62 * s, (.46 * s, .36 * s, .40 * s), .04); line(f, [(x, z + .62 * s, o + .66 * s), (x, z - .12 * s, o + 1.0 * s)], [.17 * s, .20 * s], .16 * s, .03); ball(f, x, z - .16 * s, o + 1.03 * s, (.22 * s, .12 * s, .10 * s), .01)
    for q in (-1, 1): ball(f, x + q * .38 * s, z + .22 * s, o + .74 * s, (.19 * s, .13 * s, .16 * s), .012, True); ball(f, x + q * .37 * s, z + .20 * s, o + .64 * s, (.10 * s, .08 * s, .08 * s), .006); line(f, [(x + q * .14 * s, z + .36 * s, o + .84 * s), (x + q * .58 * s, z + .46 * s, o + .62 * s)], .11 * s, None, .02); ball(f, x + q * .20 * s, z - .42 * s, o + .88 * s, (.24 * s, .20 * s, .18 * s), .02)
    line(f, [(x - .5 * s, z - .74 * s, o + .55 * s), (x, z - .62 * s, o + 1.0 * s), (x + .5 * s, z - .74 * s, o + .55 * s)], .07 * s, None, .01, sub=True)
def both(fn):
    for q in (-1, 1): fn(q)

def museum(f):
    """394, panteao-108: riveted round shield behind, a big crown, scrolled frame, ribbon below, lion with a laurel swag in its mouth, four palms on the wall."""
    a = np.linspace(0, TAU, 49)[:-1]; plate(f, [(.92 * math.cos(q), .42 + .98 * math.sin(q)) for q in a], -.02, .09, .02); line(f, [(.88 * math.cos(q), .42 + .94 * math.sin(q), .09) for q in np.r_[a, 0]], .045, .03, .01, 2); [ball(f, .78 * math.cos(q), .42 + .84 * math.sin(q), .09, .022, .004) for q in a[::2]]
    for p, l, n in (([(-.72, .92), (-1.15, 1.25), (-1.52, 1.52)], .42, 13), ([(.72, .92), (1.15, 1.25), (1.52, 1.52)], .42, 13), ([(-.30, -.35), (-.80, -.95), (-1.20, -1.55)], .40, 13), ([(.30, -.35), (.80, -.95), (1.20, -1.55)], .40, 13), ([(-.85, .55), (-1.25, .62), (-1.56, .60)], .30, 8), ([(.85, .55), (1.25, .62), (1.56, .60)], .30, 8)): palm(f, p, l, n)
    plate(f, move(escutcheon(.92, 1.12), 0, .42), .05, .20, .02); shield(f, 0, .42, .92, 1.0, .20)      # the body of the arms
    def side(q):
        band(f, [*[(q * x, z, o) for x, z, o in coil(.52, .98, .15, -.3, .9, 1, .27, .36)][::-1], (q * .70, .80, .27), (q * .58, .52, .25), (q * .47, .24, .23), (q * .46, -.02, .23)], .075, .07)
        band(f, [(q * .30, -.16, .20), (q * .50, .02, .24), (q * .62, .26, .28), (q * .80, .34, .32), (q * .94, .24, .30), (q * .92, .12, .24)], [.05, .10, .13, .13, .10, .05], [.05, .07, .08, .08, .07, .05], .02); leaf(f, q * .74, .12, -math.pi / 2 - q * .3, .24, .12, .20); leaf(f, q * .58, 1.02, math.pi / 2 - q * .2, .20, .10, .22)
        band(f, [(q * .01, -.30, .30), (q * .30, -.23, .28), (q * .50, -.12, .26), (q * .62, -.03, .24), (q * .70, -.10, .26), (q * .64, -.17, .28)], [.10, .10, .085, .07, .05, .035], .045, .010); ball(f, q * 1.24, .28, .10, (.10, .10, .07), .01)
        swag(f, [(q * 1.26, .24, .10), (q * 1.18, -.22, .14), (q * .92, -.62, .18), (q * .50, -.86, .22), (q * .14, -.90, .26)], 26, .27, .115, 3 + q); swag(f, [(q * .10, -.90, .24), (q * .14, -1.12, .20), (q * .17, -1.34, .14)], 7, .24, .11, 9 + q)
        swag(f, [(q * 1.26, .22, .10), (q * 1.36, -.02, .08), (q * 1.38, -.22, .06)], 6, .22, .095, 12 + q)
    both(side); [leaf(f, 0, .93, math.pi / 2 + q, .27, .10, .22, .25) for q in (-1.9, -1.25, -.65, 0, .65, 1.25, 1.9)]
    [leaf(f, 0, -.28, math.pi / 2 + q, .22, .13, .27, .2) for q in (-1.2, -.6, 0, .6, 1.2)]; lion(f, 0, -.62, .23, .12); crown(f, 0, 1.12, .33, .16, .28)
def granary(f):
    """trigo-193: a tall cartouche, small crown, the frame all scrolls and leaves, ribbons at the foot."""
    plate(f, [(x, z) for q in (1, -1) for x, z in [(q * a, b) for a, b in ((.12, .74), (.44, .84), (.56, .62), (.55, .36), (.60, .10), (.55, -.28), (.40, -.58), (.10, -.76))][::q]], -.02, .045, .02)      # the ground all scrolls grow from
    plate(f, move(escutcheon(.66, .86), 0, .10), -.02, .10, .02); shield(f, 0, .10, .66, .78, .10)
    def side(q):
        m = lambda pts: [(q * x, z, o) for x, z, o in pts]
        band(f, m([(.10, .60, .14), (.26, .62, .15), (.38, .50, .15), (.36, .30, .14), (.44, .12, .14), (.38, -.12, .14), (.24, -.34, .14), (.02, -.44, .15)]), .050, .042)
        for x, z, r, a, s in ((.40, .74, .13, 3.6, 1), (.48, .42, .13, 3.4, -1), (.51, .08, .14, 2.6, -1), (.46, -.25, .13, 2.0, -1), (.26, -.55, .13, 1.4, -1)): band(f, m(coil(x, z, r, a, 1.15, s, .10, .17)), np.linspace(.055, .030, len(coil(x, z, r, a, 1.15, s, 0, 0))), .042, .008); [leaf(f, q * (x + .04), z + b, (c if q > 0 else math.pi - c), (.72 - x) * .85 if abs(c) < .3 else .20, .11, .07, .35) for b, c in ((.06, .85), (0, .15), (-.06, -.6))]
        line(f, m([(.20, -.66, .06), (.42, -.58, .08), (.55, -.68, .07), (.66, -.60, .06), (.68, -.72, .04)]), [.035, .055, .055, .045, .02], .018, .008); leaf(f, q * .06, -.62, -math.pi / 2 + q * .5, .24, .10, .10)
    both(side); ball(f, 0, -.66, .10, (.09, .09, .08), .01); leaf(f, 0, -.68, -math.pi / 2, .25, .11, .10); crown(f, 0, .64, .17, .09, .13)
def well(f):
    """trigo-6: a pointed oval with castles on the hollow ground, broad C-scrolls all round, a leaf tuft on both upper corners, no crown."""
    oval = lambda s: [(s * (.60 * math.cos(q)) * (1 - .22 * max(0, -math.sin(q)) ** 1.5), s * (.92 * math.sin(q) if math.sin(q) > 0 else 1.0 * math.sin(q))) for q in np.linspace(0, TAU, 49)[:-1]]
    plate(f, oval(1.), -.02, .11, .02); plate(f, oval(.80), .055, .3, .02, True); shield(f, 0, .06, .92, 1.25, .055, .15, (.40, .44), .03)
    def side(q):
        m = lambda pts: [(q * x, z, o) for x, z, o in pts]
        band(f, m([(.0, .84, .20), (.18, .82, .20), (.28, .70, .18), (.40, .62, .18)]), [.08, .08, .07, .05], .05)
        band(f, m([*coil(.46, .66, .13, .6, .9, 1, .20, .25)[::-1], (.62, .56, .18), (.63, .32, .17), (.58, .16, .17), *coil(.47, .14, .09, .3, .7, -1, .19, .23)]), .066, .055)
        band(f, m([*coil(.45, -.12, .12, .9, .9, 1, .20, .25)[::-1], (.58, -.16, .17), (.55, -.38, .16), (.44, -.56, .16), *coil(.33, -.58, .09, .2, .7, -1, .19, .23)]), .066, .055)
        band(f, m([(.34, -.72, .15), (.22, -.90, .15), *coil(.13, -.84, .09, -1.2, 1.0, 1, .17, .23)]), .052, .048)
        [leaf(f, q * .50, .80, math.pi / 2 + a, .28 - .08 * abs(a), .10, .10, .25) for a in (-.6, 0, .6)]; [leaf(f, q * (.56 - .055 * i), -.10 - .13 * i, (-.35 - .2 * i if q > 0 else math.pi + .35 + .2 * i), .17, .10, .06) for i in range(5)]
    both(side); leaf(f, 0, -.80, -math.pi / 2, .28, .15, .12); leaf(f, 0, .74, -math.pi / 2, .20, .13, .12); both(lambda q: leaf(f, 0, .74, -math.pi / 2 + q * .9, .18, .10, .11))

def rosette(f, x, z, r, o, n=8, turn=0.):
    """Open flower: outer petals, inner ring, hollow heart."""
    for i in range(n): a = turn + TAU * i / n; ball(f, x + .66 * r * math.cos(a), z + .66 * r * math.sin(a), o + .16 * r, (.36 * r, .36 * r, .26 * r), .004)
    a = np.linspace(0, TAU, 13); line(f, [(x + .40 * r * math.cos(q), z + .40 * r * math.sin(q), o + .42 * r) for q in a], .13 * r, None, .004, 2); ball(f, x, z, o + .30 * r, .22 * r, .004)
def carlos_arms(f):
    """65: tall cartouche on the parapet, crown and leaf tufts, C-scrolls at the sides, scrolled leaves at the foot; two laurel garlands that stand on short props, sky between them. z = -1.43 is the attic's cornice, -1.01 the parapet's top."""
    egg = lambda s: [(s * .70 * math.cos(q), -.10 + s * (.88 if math.sin(q) > 0 else .98) * math.sin(q)) for q in np.linspace(0, TAU, 49)[:-1]]
    plate(f, egg(1.), 0, .32, .03); plate(f, [(-.62, -1.43), (.62, -1.43), (.52, -.9), (-.52, -.9)], 0, .34, .04); a = np.linspace(0, TAU, 41); line(f, [(.67 * math.cos(q), -.10 + (.85 if math.sin(q) > 0 else .95) * math.sin(q), .33) for q in a], .065, .06, .012, 2)
    [ball(f, .575 * math.cos(q), -.10 + (.74 if math.sin(q) > 0 else .84) * math.sin(q), .32, (.030, .042, .035), .006) for q in np.linspace(0, TAU, 27)[:-1]]      # the drops along the rim
    plate(f, move(escutcheon(.86, 1.16), 0, -.10), .28, .40, .02); shield(f, 0, -.10, .86, 1.04, .40)
    def side(q):
        m = lambda pts: [(q * x, z, o) for x, z, o in pts]
        band(f, m([*coil(.80, .42, .14, -.6, 1.0, 1, .30, .42)[::-1], (.93, .38, .30), (.84, .10, .30), (.80, -.16, .30)]), .085, .08, .02)
        band(f, m([(.78, -.10, .30), (.92, -.22, .32), (.98, -.40, .34), *coil(.86, -.44, .13, .3, 1.0, -1, .34, .44)]), .085, .08, .02)
        band(f, m([(.72, -.62, .32), (.88, -.80, .36), (.84, -1.02, .38), (.60, -1.14, .42), (.30, -1.08, .44), (.0, -1.16, .46)]), [.06, .09, .11, .11, .09, .07], .09, .02)
        band(f, m([(.34, -1.32, .44), (.66, -1.34, .46), (.90, -1.24, .46), *coil(.98, -1.24, .13, .4, 1.0, 1, .44, .52)]), .075, .08, .02)
        [leaf(f, q * x, z, (c if q > 0 else math.pi - c), l, w, o, .3) for x, z, c, l, w, o in ((.58, .56, .95, .50, .23, .28), (.62, .50, .35, .48, .21, .28), (.50, .62, 1.55, .42, .20, .28), (.74, .26, -.1, .36, .17, .26), (.86, -.12, .1, .34, .16, .28), (.80, -.62, -.3, .30, .15, .28), (.74, -.86, -.6, .32, .15, .30), (.30, -1.10, -1.2, .26, .15, .42), (.55, -1.12, -.8, .26, .14, .42))]
        band(f, m([(.24, .72, .30), (.40, .80, .30), (.46, .94, .30), *coil(.36, .95, .10, .0, .9, 1, .30, .38)]), .06, .06, .012)
        pts = [(q * .98, -.30, .20), (q * 1.30, -.44, .22), (q * 1.75, -.58, .23), (q * 2.25, -.69, .22), (q * 2.70, -.75, .21), (q * 3.04, -.80, .20)]; swag(f, pts, 30, .33, .15, 5 + q)
        for i in range(9): x = 1.12 + .235 * i; z = float(np.interp(x, [p[0] * q for p in pts], [p[1] for p in pts])); leaf(f, q * x, z + .02, math.pi / 2 - q * .75, .30 - .010 * i, .14, .22, .2)      # the saw of leaf points against the sky
        for x in (1.10, 1.52, 1.96, 2.40, 2.86): z = float(np.interp(x, [p[0] * q for p in pts], [p[1] for p in pts])); line(f, [(q * x, z, .18), (q * (x + .10), z * .45 - .57, .17), (q * (x + .03), -1.04, .16)], [.060, .040, .065], .06, .02)
        band(f, m(coil(3.06, -.92, .13, 1.7, 1.1, -1, .22, .32)), .06, .07, .012); leaf(f, q * 3.10, -.98, -math.pi / 2 + q * .2, .24, .14, .26)
    both(side); [leaf(f, 0, .66, math.pi / 2 + q, .24, .13, .34, .3) for q in (-1.3, -.7, 0, .7, 1.3)]; [leaf(f, 0, -1.16, -math.pi / 2 + q, .24, .16, .44, .2) for q in (-.8, 0, .8)]; crown(f, 0, .86, .33, .20, .24)
def carlos_panel(f):
    """300: frame, winged staff with two snakes, two horns of plenty with flowers and leaves, ribbons."""
    w, h = 1.035, .755; plate(f, [(-w, -h), (w, -h), (w, h), (-w, h)], -.02, .040, .004)
    for a, b in (((-w, h), (w, h - .055)), ((-w, -h + .055), (w, -h)), ((-w, h), (-w + .055, -h)), ((w - .055, h), (w, -h))): plate(f, [a, (b[0], a[1]), b, (a[0], b[1])], .0, .085, .006)
    line(f, [(0, -.72, .075), (0, .58, .075)], .030, None, .004); ball(f, 0, .60, .085, (.055, .040, .055), .006); ball(f, 0, .66, .085, (.036, .036, .04), .004); ball(f, 0, .715, .085, (.028, .035, .03), .004); line(f, [(-.055, .55, .085), (.055, .55, .085)], .018, .03, .004)
    for s in (-1, 1):
        T = [(0, -.71, .07), (s * .105, -.58, .10), (0, -.445, .10 + s * .035), (-s * .115, -.345, .10), (0, -.245, .10 - s * .035), (s * .19, -.085, .10), (0, .075, .10 + s * .035), (-s * .12, .19, .10), (0, .31, .10 - s * .035), (s * .20, .40, .10), (s * .25, .54, .10), (s * .20, .67, .10)]
        line(f, T, [.014, .026, .031, .033, .034, .035, .035, .035, .035, .036, .037, .034], None, .003, 9); line(f, [T[-1], (s * .150, .722, .115), (s * .075, .712, .115)], [.036, .046, .022], [.034, .036, .018], .008); ball(f, s * .150, .735, .150, .010, .002, True); line(f, [(s * .135, .698, .14), (s * .075, .696, .13)], .006, None, .001, 3, True)
    def side(q):
        m = lambda pts: [(q * x, z, o) for x, z, o in pts]
        plate(f, [(q * a, b) for a, b in [(.10, .24), (.22, .36), (.31, .50), (.40, .53), (.48, .46), (.505, .30), (.485, .10), (.45, .02), (.38, .02), (.31, .12), (.24, .17), (.12, .15)][::q]], .03, .070, .012); line(f, m([(.13, .27, .08), (.26, .38, .09), (.36, .485, .095), (.45, .44, .09)]), [.03, .045, .05, .04], .025, .012)
        for r, (x0, z0, x1, z1, l, n) in enumerate(((.14, .22, .47, .32, .13, 7), (.17, .17, .47, .16, .13, 6), (.33, .10, .475, .02, .15, 5))):
            for i in range(n): t = i / (n - 1); leaf(f, q * (x0 + (x1 - x0) * t), z0 + (z1 - z0) * t + .05, (-math.pi / 2 + q * (.5 - .5 * t)), l, .062, .070 - .008 * r, .12, .002)      # feathers in three rows
        H = [(.02, -.45, .07), (.20, -.43, .075), (.38, -.36, .085), (.54, -.22, .09), (.645, -.03, .095)]; line(f, m(H), [.020, .045, .070, .098, .125], [.02, .035, .05, .06, .07], .006, 9)
        for i, t in enumerate((.35, .5, .65, .8, .92)):      # ribs of the horn
            c = np.array(H[0]) * (1 - t) ** 2 + 2 * t * (1 - t) * np.array((.44, -.46, .085)) + t * t * np.array(H[-1]); d = math.atan2(.55 * t + .02, .60 - .30 * t) + math.pi / 2; r = .02 + .105 * t; line(f, m([(c[0] - .8 * r * math.cos(d), c[1] - .8 * r * math.sin(d), .082 + .36 * r), (c[0], c[1], .085 + .60 * r), (c[0] + .8 * r * math.cos(d), c[1] + .8 * r * math.sin(d), .082 + .36 * r)]), .008, None, .006)
        line(f, m([(.525, .01, .10), (.65, .015, .15), (.77, -.055, .10)]), .020, .024, .006)      # its rim
        for x, z, r, n, a in ((.545, .075, .080, 7, 0), (.700, .125, .100, 9, .2), (.865, .065, .085, 8, .4)): rosette(f, q * x, z, r, .085, n, a)
        for x, z, a, l, w in ((.74, .20, 1.45, .24, .10), (.77, .20, 1.0, .24, .10), (.70, .21, 1.95, .21, .09), (.80, .17, .55, .17, .09), (.60, .15, 2.0, .16, .09), (.52, .14, 2.5, .13, .08), (.88, .0, -1.35, .20, .10), (.84, .0, -1.8, .19, .09), (.92, .0, -.95, .13, .08), (.90, .14, 1.0, .13, .08)): leaf(f, q * x, z, a if q > 0 else math.pi - a, l, w, .06, .22, .004)
        band(f, m([(.06, -.36, .05), (.18, -.27, .06), (.29, -.155, .075), (.355, -.19, .07), (.34, -.29, .05)]), [.03, .045, .045, .035, .02], .022, .006)
        band(f, m([(.10, -.47, .05), (.28, -.50, .06), (.44, -.56, .07), (.55, -.47, .075), (.66, -.385, .08), (.735, -.43, .07), (.715, -.54, .055), (.62, -.60, .05), (.69, -.66, .06), (.80, -.67, .07), (.85, -.60, .07), (.92, -.69, .05)]), [.02, .035, .045, .045, .04, .035, .032, .03, .03, .035, .03, .015], .022, .006)
        line(f, m([(.02, -.47, .07), (.18, -.52, .07), (.33, -.60, .07), (.40, -.68, .065), (.36, -.70, .065)]), [.02, .035, .030, .016, .012], None, .006)
    both(side)
def carlos_clock(f):
    """65: the carving round the clock: palmette, two eared shoulders with short garlands, long laurel drops, a shell and a hanging garland below. The dial (centre z = .07) and its plain ring, 1.12 m in radius, belong to the zone."""
    C = .07; [leaf(f, 0, C + 1.10, math.pi / 2 + a, .46 - .10 * abs(a), .15, .12, .30, .004) for a in (-1.35, -.9, -.45, 0, .45, .9, 1.35)]; ball(f, 0, C + 1.10, .20, (.13, .10, .10), .012)
    for i, a in enumerate(np.linspace(-1.45, 1.45, 9)): line(f, [(0, C - 1.16, .235), (.25 * math.sin(a), C - 1.16 + .25 * math.cos(a), .235)], [.018, .040], [.04, .05], .004)      # shell, on the ring's lower edge
    ball(f, 0, C - 1.18, .22, (.075, .06, .07), .008)
    def side(q):
        m = lambda pts: [(q * x, z, o) for x, z, o in pts]
        band(f, m([*coil(.24, C + 1.16, .10, 2.9, 1.0, -1, .18, .26)[::-1], (.36, C + 1.26, .16), (.62, C + 1.30, .12), (.92, C + 1.27, .11), (1.14, C + 1.27, .13), *coil(1.18, C + 1.19, .085, 1.6, 1.0, -1, .14, .22)]), .058, .055, .010)
        line(f, m([(1.26, C + 1.20, .05), (1.24, C + .95, .05), (1.30, C + .70, .05), (1.30, C + .30, .05)]), [.035, .035, .025, .02], .035, .01)
        swag(f, m([(.40, C + 1.32, .10), (.72, C + 1.13, .14), (1.06, C + 1.22, .12)]), 8, .20, .085, 21 + q); [leaf(f, q * (1.26 - .02 * i), C + 1.05 - .13 * i, -math.pi / 2 - q * .5, .18, .08, .08, .3) for i in range(4)]
        swag(f, m([(1.30, C + .28, .08), (1.29, C - .30, .12), (1.29, C - .85, .14), (1.30, C - 1.32, .13)]), 20, .21, .105, 31 + q); [ball(f, q * x, C - 1.44 + z, .13, .062, .01) for x, z in ((1.25, .02), (1.35, .02), (1.30, -.07), (1.30, .06))]
        swag(f, m([(1.03, C - .62, .12), (.98, C - .98, .15), (.66, C - 1.36, .18), (.22, C - 1.53, .20), (0, C - 1.55, .20)]), 22, .23, .115, 41 + q); [rosette(f, q * x, z, .075, .24, 7, x) for x, z in ((.30, C - 1.50), (.80, C - 1.20))]
        [leaf(f, q * .06, C - 1.24, -math.pi / 2 + q * a, .24, .12, .14, .3) for a in (.35, 1.0)]; band(f, m([(.06, C - 1.22, .16), (.28, C - 1.27, .16), (.40, C - 1.19, .15)]), [.04, .05, .03], .04, .008)
    both(side)

# ---------------------------------------------------------------- from the full shape to mesh and sheet
def roque(f):
    """1094, 1282: scrolled cartouche with two leaning ovals, big crown, a palm branch on both sides that meet in a bow at the foot."""
    egg = lambda s: [(s * .66 * math.cos(q) * (1 - .30 * max(0, -math.sin(q)) ** 1.6), -.08 + s * (.70 if math.sin(q) > 0 else .84) * math.sin(q)) for q in np.linspace(0, TAU, 49)[:-1]]
    plate(f, egg(1.), -.02, .16, .03); plate(f, [(-.34, .45), (.34, .45), (.30, .80), (-.30, .80)], -.02, .16, .03); a = egg(.93); line(f, [(x, z, .17) for x, z in a + a[:1]], .050, .045, .010, 2); [ball(f, x, z, .165, (.022, .030, .024), .004) for x, z in egg(.80)[::2]]
    def oval(q, s, o0, o1, k=.008, sub=False): c, n = math.cos(q * .22), math.sin(q * .22); plate(f, [(q * .235 + c * x - n * z, -.07 + n * x + c * z) for x, z in ((s * .205 * math.cos(b), s * .345 * math.sin(b)) for b in np.linspace(0, TAU, 33)[:-1])], o0, o1, k, sub)
    def side(q):
        m = lambda pts: [(q * x, z, o) for x, z, o in pts]
        plate(f, [(q * x, z) for x, z in ((.40, .70), (.66, .72), (.74, .56), (.73, .28), (.66, .0), (.40, .0))], -.02, .11, .02)      # solid behind the scroll
        oval(q, 1.12, .12, .245); oval(q, .93, .215, .4, .006, True)
        band(f, m([*coil(.56, .56, .13, 3.6, 1.1, -1, .22, .30)[::-1], (.46, .72, .20), (.66, .74, .20), (.75, .56, .19), (.73, .28, .18), (.66, .02, .18)]), .060, .055, .012); leaf(f, q * .60, .70, math.pi / 2 - q * .3, .20, .10, .16)
        band(f, m([(.70, .10, .18), (.64, -.22, .19), (.52, -.50, .20), (.36, -.72, .21), *coil(.22, -.66, .10, -.6, .9, 1, .20, .27)]), .055, .05, .012)
        for x, z, c, l, w in ((.22, .56, 1.2, .26, .13), (.30, .50, .4, .24, .12), (.14, .44, -.6, .22, .11), (.10, -.52, -.9, .20, .10), (.16, -.80, -.2, .22, .11), (.10, .62, 2.0, .20, .11)): leaf(f, q * x, z, c if q > 0 else math.pi - c, l, w, .20, .3)
        palm(f, [(q * x, z) for x, z in ((.06, -1.02), (.52, -.88), (.86, -.46), (.95, .06), (.98, .58))], .34, 17, .040, .07)
        band(f, m([(.02, -1.02, .16), (.16, -.93, .20), (.27, -1.00, .20), (.17, -1.09, .18), (.03, -1.04, .17)]), [.03, .045, .05, .045, .03], .03, .006); line(f, m([(.03, -1.06, .15), (.12, -1.15, .15), (.17, -1.23, .12)]), [.035, .05, .055], .022, .006)
    both(side); ball(f, 0, -1.03, .20, (.055, .055, .05), .006); ball(f, 0, .55, .22, (.10, .09, .08), .01); leaf(f, 0, .46, -math.pi / 2, .24, .12, .24)
    plate(f, move(escutcheon(.20, .27), -.235, -.04), .19, .27, .004); [ball(f, -.235 + x * .052, -.04 + z * .062, .275, .019, .003) for x, z in ((0, 0), (-1, 0), (1, 0), (0, 1), (0, -1))]; [ball(f, -.235 + .165 * math.cos(b), -.05 + .255 * math.sin(b), .222, .020, .003) for b in np.linspace(0, TAU, 9)[:-1]]
    line(f, [(.235, -.27, .23), (.235, .13, .23)], .024, .03, .003); line(f, [(.15, .03, .23), (.32, .03, .23)], .024, .03, .003); [ball(f, .235 + x, z, .225, .026, .003) for x, z in ((-.10, -.10), (.10, -.10), (-.08, -.24), (.08, -.24), (-.09, .13), (.09, .13))]
    crown(f, 0, .68, .345, .13, .24)
def vicente(f):
    """344: royal shield in a scrolled frame, big crown, broad leaves and a shell at the foot."""
    plate(f, move(escutcheon(.94, 1.20), 0, .02), -.02, .15, .025); plate(f, move(escutcheon(.78, 1.02), 0, .04), .10, .21, .012); shield(f, 0, .04, .78, .92, .21)
    def side(q):
        m = lambda pts: [(q * x, z, o) for x, z, o in pts]
        band(f, m([*coil(.46, .56, .12, 3.5, 1.0, -1, .20, .28)[::-1], (.38, .70, .18), (.56, .70, .18), (.61, .50, .17), (.54, .26, .16), (.52, .0, .16), (.56, -.20, .17), *coil(.46, -.26, .10, .4, .9, -1, .18, .25)]), .058, .055, .012)
        for i in range(6): b = -.25 - .24 * i; leaf(f, q * (.08 + .035 * (5 - i)), -.50 - .02 * i, b if q > 0 else math.pi - b, .50 - .018 * i, .19, .12 + .012 * i, .28, .006)      # leaves spread like wings
        band(f, m([(.02, -.52, .24), (.20, -.46, .22), (.36, -.38, .19), (.44, -.44, .17)]), [.05, .06, .05, .03], .045, .010)
    both(side); [leaf(f, 0, -.66, -math.pi / 2 + b, .40, .17, .22, .25) for b in (-.55, 0, .55)]; [line(f, [(0, -.72, .30), (.17 * math.sin(b), -.72 + .19 * math.cos(b), .27)], [.022, .038], [.03, .04], .005) for b in np.linspace(-1.5, 1.5, 7)]; ball(f, 0, -.73, .30, .055, .006)
    plate(f, [(-.57, -.24), (.57, -.24), (.60, .66), (.34, .82), (-.34, .82), (-.60, .66)], -.02, .11, .02); [leaf(f, 0, .60, math.pi / 2 + b, .20, .12, .22, .3) for b in (-1.35, -.7, 0, .7, 1.35)]      # solid behind the scrolls, tuft under the crown
    crown(f, 0, .70, .335, .14, .24)
def ajuda(f):
    """ajuda-262: slim shield narrowing to a foot, two big curls at its upper corners, oval inner shield, a large crown standing free above. No leaves outside."""
    out = [(.0, .52), (.20, .34), (.50, .30), (.86, .26), (.90, -.10), (.80, -.55), (.60, -.98), (.34, -1.28), (.24, -1.50)]; plate(f, out + [(-x, z) for x, z in out[:0:-1]], -.02, .13, .03)
    inn = [(.0, .40), (.14, .22), (.40, .13), (.64, .15), (.66, -.12), (.58, -.52), (.42, -.90), (.20, -1.08), (0, -1.14)]; plate(f, inn + [(-x, z) for x, z in inn[-2:0:-1]], .08, .21, .014)
    egg = lambda s: [(s * .235 * math.cos(b), -.36 + s * .345 * math.sin(b)) for b in np.linspace(0, TAU, 37)[:-1]]; plate(f, egg(1.12), .18, .27, .008); plate(f, egg(1.), .20, .29, .012); [plate(f, move(escutcheon(.095, .115), x * .125, -.36 + z * .165), .26, .325, .004) for x, z in ((0, 0), (-1, 0), (1, 0), (0, 1), (0, -1))]
    for x, z in ((0, .16), (-.43, -.04), (.43, -.04), (-.43, -.40), (.43, -.40), (-.27, -.80), (.27, -.80)): castle(f, x, z, .165, .21)
    def side(q):
        m = lambda pts: [(q * x, z, o) for x, z, o in pts]
        band(f, m([*coil(.56, .56, .23, 3.4, 1.25, -1, .20, .32)[::-1], (.42, .74, .20), (.66, .82, .20), (.90, .62, .19), (.95, .28, .18), (.90, -.12, .18), (.80, -.55, .18), (.62, -.95, .19), *coil(.44, -1.10, .15, -.5, 1.0, -1, .20, .28)]), .072, .066, .014)
        band(f, m([(.05, .50, .24), (.16, .36, .24), (.32, .30, .23), (.46, .36, .22)]), .045, .045, .010); plate(f, [(q * x, z) for x, z in ((.40, .20), (.40, .70), (.66, .78), (.88, .58), (.92, .20))], -.02, .10, .03)
        band(f, m([(.10, -1.20, .22), (.22, -1.36, .22), (.20, -1.54, .21), *coil(.38, -1.62, .12, 2.6, .9, 1, .18, .24)]), .055, .050, .012); leaf(f, q * .62, -.98, -1.2 if q > 0 else math.pi + 1.2, .22, .10, .15)
    both(side); ball(f, 0, -1.16, .20, (.11, .13, .10), .015); plate(f, [(-.24, -1.30), (.24, -1.30), (.30, -1.60), (.52, -1.72), (.52, -1.83), (-.52, -1.83), (-.52, -1.72), (-.30, -1.60)], -.02, .17, .03)
    ball(f, 0, .55, .20, (.10, .13, .10), .015); line(f, [(0, .55, .16), (0, 1.08, .16)], [.09, .12], [.10, .12], .02); [leaf(f, 0, .58, math.pi / 2 + b, .24, .11, .22, .2) for b in (-.7, .7)]      # stem that carries the crown
    plate(f, [(-.40, 1.02), (.40, 1.02), (.46, 1.45), (.20, 1.66), (-.20, 1.66), (-.46, 1.45)], -.02, .14, .04); crown(f, 0, 1.06, .46, .13, .30)
def blur(a, r):
    for ax in (0, 1): c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], 'edge'), ax); n = a.shape[ax]; a = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)
    return a
def front(f, X, Z):
    """How far out the shape stands at the points (x, z), and its normal there."""
    s = f.d < 0; y = np.where(s.any(1), s.argmax(1), -1); i, k = np.meshgrid(np.arange(f.n[0]), np.arange(f.n[2]), indexing='ij'); b = np.maximum(y, 1); d1, d0 = f.d[i, b, k], f.d[i, b - 1, k]; Y = f.ax[1][b] - f.h * np.clip(d1 / np.minimum(d1 - d0, -1e-6), 0, 1); Y = np.where(y > 0, Y, 0.)
    g = lambda a, u, v: a[np.clip(np.rint(u).astype(int), 0, a.shape[0] - 1), np.clip(np.rint(v).astype(int), 0, a.shape[1] - 1)]
    u, v = (X - f.lo[0]) / f.h, (Z - f.lo[2]) / f.h; return g(Y, u, v), g(y > 0, u, v)
def save_webp(name, a, q):
    import OpenImageIO as oi
    b = np.ascontiguousarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); s = oi.ImageSpec(b.shape[1], b.shape[0], 3, 'uint8'); s.attribute('Compression', f'webp:{q}'); p = str(HERE / 'tex' / f'{name}.webp'); o = oi.ImageOutput.create(p); assert o and o.open(p, s), oi.geterror(); o.write_image(b); o.close(); return pathlib.Path(p).stat().st_size
def bake(f, S, R, tri, free=False, clean=False, cliff=.02):
    """From a full shape to its light mesh and its front sheet (S metres wide and high, R pixels): v, f, uv per point, colour, normals, dirt, full mesh. free: keeps its back. clean: pale stone, little dirt. cliff: depth step per pixel that counts as a steep side."""
    vox = f.h
    v, q = f.mesh(); t = O.tris(q); assert O.closed(t) and O.volume(v, t) > 0; v, t = O.main_pieces(v, t, .0005)[:2]; lv, lf, _ = O.reduce(v, t, int(tri * (.97 if free else 1.12))); n = O.normals(lv, lf); a, b, c = (lv[lf[:, i]] for i in range(3)); fn = np.cross(b - a, c - a); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    back = (lv[lf][..., 1] > -.004).all(1) | ((fn[:, 1] > .75) & (not free)); rear = O.used(lv, lf[(lv[lf][..., 1] > -.004).all(1)], n)[:2]; lv, lf, n = O.used(lv, lf[~back], n); assert len(lf) <= tri, len(lf); n[~(np.linalg.norm(n, axis=1) > .5)] = OUT; n[:, 1] = np.minimum(n[:, 1], .2); n /= np.linalg.norm(n, axis=1, keepdims=True)      # nothing of what lies on the wall
    uv = np.stack([lv[:, 0] / S + .5, lv[:, 2] / S + .5], 1); g = (np.arange(R) + .5) / R; X, Z = np.meshgrid((g - .5) * S, (.5 - g) * S); Y, hit = front(f, X, Z)
    p = np.stack([X, Y, Z], -1).reshape(-1, 3); N = f.grad(np.clip(p, f.lo + 3 * vox, np.array([a[-1] for a in f.ax]) - 3 * vox)); N[~hit.ravel()] = OUT; N[:, 1] = np.minimum(N[:, 1], -.05); N /= np.linalg.norm(N, axis=1, keepdims=True)
    out = -Y; dirt = sum(k * np.clip((blur(out, max(1, int(r / S * R))) - out) / r, 0, 1) for r, k in ((.02, .55), (.06, .75), (.16, .5))); dirt = np.clip(dirt * 1.15 + .25 * np.clip(-N[:, 2].reshape(R, R) - .2, 0, 1), 0, 1)
    col = O.stone(p + V(3.1, 0, 7.7), N, dirt.ravel() * (.45 if clean else 1)).reshape(R, R, 3) / 255; col[~hit] = O.OPEN / 255 if clean else O.GRIME / 255 * .8      # São Carlos was cleaned (299, 300)
    # normals against the light mesh: three.js puts the sheet's x and y axes into the surface, so the same is undone here
    px = np.stack([uv[:, 0] * R, (1 - uv[:, 1]) * R, lv[:, 1]], 1); _, who, ab = O._splat(px[lf].astype(np.float32), R, R, 6); W = np.stack([1 - ab.sum(1), ab[:, 0], ab[:, 1]], 1); Nl = np.where((who >= 0)[:, None], (n[lf[np.maximum(who, 0)]] * W[..., None]).sum(1), N); Nl /= np.linalg.norm(Nl, axis=1, keepdims=True) + 1e-9
    T, B = (e - Nl * (Nl @ e)[:, None] for e in (V(1, 0, 0), V(0, 0, 1))); m = 1 / np.maximum(np.maximum(np.linalg.norm(T, axis=1), np.linalg.norm(B, axis=1)), 1e-6)[:, None]; M = np.stack([T * m, B * m, Nl], -1); det = np.abs(np.linalg.det(M)); ok = det > .05; ts = np.tile(V(0, 0, 1), (len(N), 1)); ts[ok] = np.linalg.solve(M[ok], N[ok][..., None])[..., 0]; ts[:, 2] = np.maximum(ts[:, 2], .15); ts /= np.linalg.norm(ts, axis=1, keepdims=True)
    jump = np.maximum(np.abs(np.gradient(Y, axis=0)), np.abs(np.gradient(Y, axis=1))) > cliff; near = (blur(jump.astype(float), 2) > 1e-6) & hit; ts = ts.reshape(R, R, 3); seen_ = blur(hit.astype(float), 4) + 1e-9      # a steep side shows one row of pixels drawn long: calm there, or it reads as stripes
    for q in (ts, col): soft = np.stack([blur(q[..., c] * hit, 4) / seen_ for c in range(3)], -1); q[near] = soft[near]
    dirt[near] = (blur(dirt * hit, 4) / seen_)[near]; ts /= np.linalg.norm(ts, axis=-1, keepdims=True)
    if free: lf = np.concatenate([lf, rear[1] + len(lv)]); lv = np.concatenate([lv, rear[0]]); uv = np.concatenate([uv, np.full((len(rear[0]), 2), .02)])      # the flat back takes plain stone from the sheet's empty corner
    return lv, lf, uv, col, ts, dirt, v, t
def make(name):
    (w, h, deep), vox, tri, R = SPEC[name]; f = Field((-w / 2 - .02, -deep - .02, -h / 2 - .02), (w / 2 + .02, .03, h / 2 + .02), vox); globals()[name](f)
    x, y, z = (a.reshape([-1 if i == j else 1 for j in range(3)]) for i, a in enumerate(f.ax)); f.d = np.maximum(f.d, np.maximum(np.maximum(y, F(-deep) - y), np.maximum(np.abs(x) - F(w / 2), np.abs(z) - F(h / 2))))      # inside its box, flat at the wall
    S = max(w, h); free = name in FREE; lv, lf, uv, col, ts, dirt, v, t = bake(f, S, R, tri, free, name.startswith('carlos'))
    k = save_webp(f'crest_{name}', col, 82) + save_webp(f'crest_{name}_n', ts.reshape(R, R, 3) * .5 + .5, 82) + save_webp(f'crest_{name}_orm', np.stack([1 - .8 * dirt, .82 + .12 * dirt, 0 * dirt], -1), 75)
    np.savez_compressed(HERE / f'cache/crest_{name}.npz', v=(np.stack([-lv[:, 1], lv[:, 0], lv[:, 2]], 1) * SIZE.get(name, (1, 1, 1))).astype('f4'), f=lf.astype('i4'), uv=uv[lf].astype('f4')); print(f'CREST {name}: {len(lf)} triangles, sheets {k / 1e6:.2f} MB, box', np.round(lv.min(0), 2), np.round(lv.max(0), 2), flush=True)
    L = HERE / 'cache/crest_look'; L.mkdir(exist_ok=True); full = np.array([V(0, -12, -5 if name == 'museum' else -2), V(-7, -9, -4)]); vc = O.stone(v + V(3.1, 0, 7.7), O.normals(v, t), np.clip(dirt[np.clip(((.5 - v[:, 2] / S) * R).astype(int), 0, R - 1), np.clip(((v[:, 0] / S + .5) * R).astype(int), 0, R - 1)], 0, 1))
    for i, e in enumerate(full): O.picture(L / f'{name}_{i}.png', v, t, e, V(0, 0, 0), S * 1.12, 800, 1., None, vc if i == 0 else None)

def carlos_urn(R=512, n=28):
    """65: covered urn on the parapet, 1.5 m high, turned round an upright axis, two small ears. Origin = middle of its foot; sheet = angle across, way along the outline up."""
    prof = np.array([(.17, 0), (.17, .05), (.11, .09), (.10, .15), (.13, .19), (.26, .28), (.38, .42), (.45, .58), (.47, .72), (.475, .73), (.475, .80), (.45, .81), (.45, .88), (.49, .89), (.49, .94), (.46, .96), (.42, 1.05), (.33, 1.14), (.20, 1.20), (.09, 1.23), (.055, 1.27), (.055, 1.36), (.10, 1.40), (.095, 1.43), (.05, 1.47), (.004, 1.50)])
    way = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]; L = way[-1]; t = np.linspace(-math.pi, math.pi, n + 1); V_ = np.stack([np.outer(prof[:, 0], np.cos(t)), np.outer(prof[:, 0], np.sin(t)), np.repeat(prof[:, 1:], n + 1, 1)], -1).reshape(-1, 3); U_ = np.stack(np.broadcast_arrays(t / TAU + .5, (way / L)[:, None]), -1).reshape(-1, 2)
    i, j = np.meshgrid(np.arange(len(prof) - 1), np.arange(n), indexing='ij'); a = (i * (n + 1) + j).ravel(); f = np.concatenate([np.stack([a, a + 1, a + n + 2], 1), np.stack([a, a + n + 2, a + n + 1], 1)])
    for q in (-1, 1):      # ears at both sides, along the front
        c = np.linspace(-.45 * math.pi, .55 * math.pi, 9); d = np.linspace(0, TAU, 7); e = np.array([[(.030 * math.sin(y), q * (.45 + (.10 + .030 * math.cos(y)) * math.cos(x)), .80 + (.13 + .030 * math.cos(y)) * math.sin(x)) for y in d] for x in c]); k = len(V_); i, j = np.meshgrid(np.arange(8), np.arange(6), indexing='ij'); a = (i * 7 + j).ravel() + k
        g = np.concatenate([np.stack([a, a + 1, a + 8], 1), np.stack([a, a + 8, a + 7], 1)]); V_ = np.concatenate([V_, e.reshape(-1, 3)]); U_ = np.concatenate([U_, np.stack([np.tile(d / TAU, 9), np.repeat(np.linspace(.60, .66, 9), 7)], 1)]); m = np.cross(V_[g[:, 1]] - V_[g[:, 0]], V_[g[:, 2]] - V_[g[:, 0]]); mid = V_[g].mean(1) - np.repeat(np.array([[(0, q * (.45 + .10 * math.cos(x)), .80 + .13 * math.sin(x)) for _ in range(6)] for x in (c[1:] + c[:-1]) / 2]).reshape(-1, 3)[None], 2, 0).reshape(-1, 3); f = np.concatenate([f, g if (m * mid).sum() > 0 else g[:, ::-1]])
    w = (np.arange(R) + .5) / R; U, W = np.meshgrid(w - .5, 1 - w); rad, z = np.interp(W * L, way, prof[:, 0]), np.interp(W * L, way, prof[:, 1]); slope = np.gradient(np.interp(np.linspace(0, L, 400), way, prof[:, 0])) / (L / 399), np.gradient(np.interp(np.linspace(0, L, 400), way, prof[:, 1])) / (L / 399); dr, dz = (np.interp(W * L, np.linspace(0, L, 400), s_) for s_ in slope)
    P_ = np.stack([rad * np.cos(U * TAU), rad * np.sin(U * TAU), z], -1); N = np.stack([dz * np.cos(U * TAU), dz * np.sin(U * TAU), -dr], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    flute = np.clip((z - .22) / .06, 0, 1) * np.clip((.66 - z) / .06, 0, 1) + .8 * np.clip((z - .98) / .03, 0, 1) * np.clip((1.18 - z) / .04, 0, 1); side = np.sin(U * TAU * 20); hollow = .5 + .5 * np.cos(U * TAU * 20)
    dirt = np.clip(.55 * np.exp(-((z - .13) / .07) ** 2) + .5 * np.exp(-((z - .845) / .03) ** 2) + .45 * np.exp(-((z - 1.25) / .05) ** 2) + .40 * flute * hollow + .30 * np.clip(-N[..., 2], 0, 1), 0, 1); col = O.stone(P_.reshape(-1, 3) + V(9.3, 0, 7.7), N.reshape(-1, 3), dirt.ravel() * .45).reshape(R, R, 3) / 255
    ts = np.stack([.30 * flute * side, 0 * side, np.ones_like(side)], -1); ts /= np.linalg.norm(ts, axis=-1, keepdims=True); k = save_webp('crest_carlos_urn', col, 82) + save_webp('crest_carlos_urn_n', ts * .5 + .5, 82) + save_webp('crest_carlos_urn_orm', np.stack([1 - .8 * dirt, .82 + .12 * dirt, 0 * dirt], -1), 75)
    x = np.cross(V_[f[:, 1]] - V_[f[:, 0]], V_[f[:, 2]] - V_[f[:, 0]]); f = f[np.linalg.norm(x, axis=1) > 1e-7]; assert ((V_[f].mean(1)[:, :2] * np.cross(V_[f[:, 1]] - V_[f[:, 0]], V_[f[:, 2]] - V_[f[:, 0]])[:, :2]).sum(1) > -1e-6)[: 2 * n * 8].all()      # faces look outwards
    np.savez_compressed(HERE / 'cache/crest_carlos_urn.npz', v=V_.astype('f4'), f=f.astype('i4'), uv=U_[f].astype('f4')); print(f'CREST carlos_urn: {len(f)} triangles, sheets {k / 1e6:.2f} MB, box', V_.min(0).round(2), V_.max(0).round(2), flush=True)

if __name__ == '__main__':
    for k in sys.argv[1:]: carlos_urn() if k == 'carlos_urn' else make(k)
