# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What a walker sees at eye level on the house fronts along the tram line: stone base, fallen plaster, tiles, old doors, barred windows, steps, pipes, meters, cables, numbers; and the bare gables below the viewpoint and the Se square.
python3 tools/slot.py blender -b --factory-startup -P parts/alfama/street.py      -> cache/street_raw.glb (one material: street_low, street_high, street_hill, street_gables), street.blend; then street_pack.py -> street.glb.
Reads data/street.json (street_fronts.mjs), data/street_cells.json and tex/street_* (street_paint.py), cache/context.npz (context.py).
Local frame of a front: y along it from its left end, H height above its level line, x out of the wall. s: height before the slope is taken up, as in parts/chiado/rows.js bender()."""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
TOOL = pathlib.Path(__file__).resolve().parent; PLACE = sys.argv[sys.argv.index('--place') + 1] if '--place' in sys.argv else 'alfama'; HERE = TOOL.parent / PLACE; FR = json.loads((HERE / 'data/street.json').read_text()); CELL = json.loads((TOOL / 'data/street_cells.json').read_text()); PLAIN = CELL['plain']
V, UV, COL, KEY = [], [], [], []      # one entry per triangle; KEY: which mesh
part = 'a'
WALL, UPPER, BASE = .045, 0., .108      # the house tool's planes: plastered ground floor, upper floors; our stone base just in front of its foot in the ground (.102)
def hexc(s, k=1.): return tuple((int(s[i:i + 2], 16)/255)**2.2*k for i in (0, 2, 4))
class Front:
    def __init__(f, d):
        f.__dict__.update(d); f.plastered = f.__dict__.pop('ground', '') == 'plaster'; f.u = (np.array(f.b) - f.a)/f.L; f.o = np.array([f.u[1], -f.u[0]]); f.r = np.random.default_rng(sum(map(ord, f.id))*77); f.ky, f.kz = np.array(f.knots).T
    def at(f, y): return float(np.interp(y, np.linspace(0, f.L, len(f.z)), f.z)) - f.base if len(f.z) > 1 else f.z[0] - f.base      # pavement
    def ground(f, y): return float(np.interp(y, f.ky, f.kz))
    def lift(f, y, s): return s + f.ground(y)*(1 - max(0, s)/f.band)
    def world(f, x, y, H): p = np.array(f.a) + f.u*y + f.o*x; return (p[0], p[1], f.base + H)
def tri(P, uv, col):      # P: three world points
    V.append(P); UV.append(uv); COL.append(col if np.ndim(col) == 2 else (col,)*3); KEY.append(part)
def face(f, pts, uv, col):
    """pts: (x, y, H), counter-clockwise from outside. uv: one per point, or a cell's box laid over four points. col: one, or one per point."""
    if len(uv) == 4 and np.ndim(uv[0]) == 0: a, b, c, d = uv; uv = [(a, b), (c, b), (c, d), (a, d)]
    W = [f.world(*p) for p in pts]; many = np.ndim(col) == 2
    for i in range(1, len(pts) - 1): tri((W[0], W[i], W[i + 1]), (uv[0], uv[i], uv[i + 1]), (col[0], col[i], col[i + 1]) if many else col)
def box(f, x0, x1, y0, y1, H0, H1, col, cell=PLAIN, back=False, ends=True, sides=True, tilt=0.):
    """Front, sides, top and bottom. H0, H1: numbers, or pairs for the left and right end. sides: cell on the front only."""
    a0, b0 = H0 if np.ndim(H0) else (H0, H0); a1, b1 = H1 if np.ndim(H1) else (H1, H1); face(f, [(x1, y0, a0), (x1, y1, b0), (x1, y1, b1), (x1, y0, a1)], cell, col); q = cell if cell in (PLAIN, CELL['wood'], CELL['stone']) else PLAIN; c = tuple(v*.97 for v in col)
    if sides: face(f, [(x0, y0, a0), (x1, y0, a0), (x1, y0, a1), (x0, y0, a1)], q, c); face(f, [(x1, y1, b0), (x0, y1, b0), (x0, y1, b1), (x1, y1, b1)], q, c)
    if ends: face(f, [(x1, y0, a1), (x1, y1, b1), (x0, y1, b1), (x0, y0, a1)], q, c); face(f, [(x0, y0, a0), (x0, y1, b0), (x1, y1, b0), (x1, y0, a0)], q, tuple(v*.8 for v in col))
def clip(P, g):      # keep the side where g(p) >= 0; g linear
    out = []
    for i, p in enumerate(P):
        q = P[(i + 1) % len(P)]; a, b = g(p), g(q)
        if a >= 0: out.append(p)
        if a*b < 0: t = a/(a - b); out.append((p[0] + (q[0] - p[0])*t, p[1] + (q[1] - p[1])*t))
    return out
def sheet(f, y0, y1, H0, H1, x, cell, col, size=None, holes=(), floor=None, dirt=0., flip=False, top=None):
    """A flat picture on the wall. size: metres of a cell that repeats, else the cell is laid over the whole. holes: (y0, y1, H0, H1). floor: s below which nothing is (follows the slope). dirt: darker towards the pavement."""
    y0, y1 = max(y0, .02), min(y1, f.L - .02)
    if y1 - y0 < .05: return
    w, h = size or (y1 - y0, H1 - H0); ys = {y0, y1, *(v for v in f.ky if y0 < v < y1), *(v for q in holes for v in q[:2] if y0 < v < y1)}; hs = {H0, H1, *(v for q in holes for v in q[2:] if H0 < v < H1)}
    if size: ys |= {y0 + w*k for k in range(1, int((y1 - y0)/w - 1e-6) + 1)}; hs |= {H0 + h*k for k in range(1, int((H1 - H0)/h - 1e-6) + 1)}
    if dirt: hs |= {v for v in (H0 + .25, H0 + .6, H0 + 1.) if v < H1}
    ys, hs = sorted(ys), sorted(hs); u0, v0, u1, v1 = cell
    if flip: u0, u1 = u1, u0
    for a, b in zip(ys, ys[1:]):
        if b - a < 1e-4: continue
        for c, d in zip(hs, hs[1:]):
            if d - c < 1e-4 or any(q[0] < (a + b)/2 < q[1] and q[2] < (c + d)/2 < q[3] for q in holes): continue
            P = [(a, c), (b, c), (b, d), (a, d)]
            if floor is not None: l0, l1 = f.lift(a + 1e-5, floor), f.lift(b - 1e-5, floor); P = clip(P, lambda p: p[1] - l0 - (l1 - l0)*(p[0] - a)/(b - a))
            if len(P) < 3: continue
            i, j = ((math.floor((a + b)/2/w - y0/w)), math.floor(((c + d)/2 - H0)/h)) if size else (0, 0); uv = [(u0 + (u1 - u0)*((p[0] - y0)/w - i), v0 + (v1 - v0)*((p[1] - H0)/h - j)) for p in P]
            k = [tuple(q*(1 - dirt*math.exp(-max(0, p[1] - f.ground(p[0]))/.45)*t) for q, t in zip(col, (.85, 1, 1.15))) for p in P] if dirt else col; face(f, [(x, *p) for p in P], uv, k)
def openings(f, grow=.205): return [(y - w/2 - grow, y + w/2 + grow, -9., f.lift(y, h) + .27) for y, w, h, _ in f.shops]
def free(f, y0, y1, pad=.24): return all(y1 < y - w/2 - pad or y0 > y + w/2 + pad for y, w, *_ in f.shops) and y0 > .3 and y1 < f.L - .35
IRON, GREEN, WOODS = (.022, .024, .024), hexc('2f4a3c'), ['7f8a86', '4d5f52', '6e2f28', '5a4632', '8f8c80', '3d5266', '39463c', '8a7458']
def base(f, high, tint):
    """Stone slabs along the foot of the wall, between the door frames; a thin ledge on top."""
    holes = openings(f); ks = sorted({.02, f.L - .02, *(v for v in f.ky if 0 < v < f.L), *(min(max(v, .02), f.L - .02) for q in holes for v in q[:2]), *np.arange(1.5, f.L, 1.5)}); u0, v0, u1, v1 = CELL['stone']
    for a, b in zip(ks, ks[1:]):
        if b - a < 1e-3 or any(q[0] < (a + b)/2 < q[1] for q in holes): continue
        i = math.floor((a + b)/2/1.5); U = [u0 + (u1 - u0)*(v/1.5 - i) for v in (a, b)]
        foot = lambda y: min(f.lift(y, 0), f.at(y)) - .26; low = lambda y, s: foot(y) if s < 0 else f.lift(y, s)      # well below the pavement: between the front's nine height samples it can lie 20 cm lower
        for y, e in ((a, 0), (b, 1)):
            if any(abs(y - q[e ^ 1]) < 1e-3 for q in holes): P = [(WALL, y, foot(y)), (BASE, y, foot(y)), (BASE, y, f.lift(y, high)), (WALL, y, f.lift(y, high))]; face(f, P[::-1] if e else P, (u0, v0, u0 + .02, v0 + .1), tuple(c*.85 for c in tint))
        for s0, s1 in ((-.06, .22), (.22, high)):
            W = [v0 + (v1 - v0)*(s + .06)/1.5 for s in (s0, s1)]; k = [tuple(c*q for c, q in zip(tint, m)) for m in ((.55, .52, .47), (.95, .94, .92))]; k0, k1 = (k[0], k[1]) if s0 < 0 else (k[1], tint)
            face(f, [(BASE, a, low(a, s0)), (BASE, b, low(b, s0)), (BASE, b, f.lift(b, s1)), (BASE, a, f.lift(a, s1))], [(U[0], W[0]), (U[1], W[0]), (U[1], W[1]), (U[0], W[1])], [k0, k0, k1, k1])
        face(f, [(BASE, a, f.lift(a, high)), (BASE, b, f.lift(b, high)), (WALL, b, f.lift(b, high) + .012), (WALL, a, f.lift(a, high) + .012)], [(U[0], v0), (U[1], v0), (U[1], v0 + .004), (U[0], v0 + .004)], tuple(c*.9 for c in tint))
def step(f, y, w, tint):
    """A worn stone step where the pavement falls away under the level sill."""
    a, b = y - w/2 - .12, y + w/2 + .12; top = f.ground(y) - .012; low = [f.at(v) for v in (a, b)]
    if top - min(low) < .05: return False
    box(f, .0, .34, a, b, [v - .15 for v in low], top, tint, CELL['stone']); return True
def bars(f, y0, y1, H0, H1, x, kind, col=IRON):
    n = max(3, round((y1 - y0)/.115)); t = .008
    def rod(p, q, t=t):      # square bar without its back
        d = np.array([q[0] - p[0], q[1] - p[1]]); m = np.array([-d[1], d[0]])/np.hypot(*d)*t; c = [(x - t, -1), (x + t, -1), (x + t, 1), (x - t, 1)]
        for (xa, sa), (xb, sb) in zip(c, c[1:]): face(f, [(xa, p[0] - m[0]*sa, p[1] - m[1]*sa), (xb, p[0] - m[0]*sb, p[1] - m[1]*sb), (xb, q[0] - m[0]*sb, q[1] - m[1]*sb), (xa, q[0] - m[0]*sa, q[1] - m[1]*sa)], PLAIN, col)
    if kind == 'lattice':
        s = .17; k = H0 - (y1 - y0)
        while k < H1:
            for sg in (1, -1):
                P = [(0, k), (y1 - y0, k + y1 - y0)]; lo, hi = max(0, H0 - k), min(y1 - y0, H1 - k)
                if hi - lo > .03: rod(*[(y0 + t if sg > 0 else y1 - t, k + t) for t in (lo, hi)], .006)
            k += s*1.41
        rod((y0, H0), (y1, H0)), rod((y0, H1), (y1, H1)); return
    for i in range(n + 1): v = y0 + (y1 - y0)*i/n; rod((v, H0), (v, H1))
    for h in (H0 + .10, (H0 + H1)/2, H1 - .10): rod((y0 - .02, h), (y1 + .02, h), .010)
def window(f, y, w, h, stone):
    """A window with a stone apron where the house tool left a shutter: sash bars, dark glass with a curtain, iron bars."""
    r = f.r; g = f.ground(y); a, b = y - w/2, y + w/2; sill = 1.0 + .12*r.random(); H0, H1 = g + sill, f.lift(y, h); paint = [hexc('e4e2d8'), hexc('e4e2d8'), GREEN, hexc('6b4a34')][r.integers(4)]
    face(f, [(.03, a, g - .02), (.03, b, g - .02), (.03, b, H0 - .06), (.03, a, H0 - .06)], CELL['stone'], tuple(v*.93 for v in stone)); box(f, -.11, .115, a - .06, b + .06, H0 - .06, H0, stone, CELL['stone'])
    m = (a + b)/2; cell = CELL[f'glass{r.integers(2)}']; face(f, [(-.095, a, H0), (-.095, m, H0), (-.095, m, H1), (-.095, a, H1)], cell, (1, 1, 1)); face(f, [(-.095, m, H0), (-.095, b, H0), (-.095, b, H1), (-.095, m, H1)], cell, (1, 1, 1)); t = .045
    for u0, u1 in ((a, a + t), (b - t, b), (m - .035, m + .035)): box(f, -.11, -.055, u0, u1, H0, H1, paint, CELL['wood'], ends=False)
    for v in (H0, H1 - t, H0 + (H1 - H0)*.68): box(f, -.11, -.06, a, b, v, v + t, paint, sides=False)
    if r.random() < .8: bars(f, a + .03, b - .03, H0 + .02, H1 - .03, .0, 'lattice' if r.random() < .22 else 'bars')
def door(f, y, w, h, stone):
    """An old double door, painted long ago, with a fanlight (photo 35)."""
    r = f.r; g = f.ground(y); a, b = y - w/2, y + w/2; H1 = f.lift(y, h); fan = H1 - (.42 if h > 2.3 else .0); col = hexc(WOODS[r.integers(len(WOODS))], 1.35); col = tuple(min(v, .85) for v in col); m = (a + b)/2; big = w > 1.7; H0 = g + .035
    if fan < H1: face(f, [(-.095, a, fan), (-.095, b, fan), (-.095, b, H1), (-.095, a, H1)], CELL['glass0'][:1] + [CELL['glass0'][1] + .5*(CELL['glass0'][3] - CELL['glass0'][1])] + CELL['glass0'][2:], (1, 1, 1)); box(f, -.11, -.045, a, b, fan - .03, fan + .04, col); bars(f, a + .03, b - .03, fan + .04, H1 - .02, -.07, 'bars')
    for u0, u1 in ((a, m - .004), (m + .004, b)):
        box(f, -.11, -.075, u0, u1, H0, fan, col, CELL['wood'], ends=False)
        if big: [box(f, -.075, -.055, u0 + .03, u1 - .03, v, v + .11, tuple(c*.92 for c in col), ends=True) for v in (H0 + .3, fan - .4)]; continue
        for v0, v1 in ((H0 + .12, H0 + .62), (H0 + .76, fan - .12)):      # raised frames round two panels a leaf
            for q in ((u0 + .08, u1 - .08, v0, v0 + .022), (u0 + .08, u1 - .08, v1 - .022, v1), (u0 + .08, u0 + .102, v0, v1), (u1 - .102, u1 - .08, v0, v1)): box(f, -.075, -.056, *q, tuple(c*1.06 for c in col), sides=q[3] - q[2] > .1, ends=q[3] - q[2] < .1)
        box(f, -.075, -.062, u0, u1, H0, H0 + .09, tuple(c*.7 for c in col))
    box(f, -.075, -.03, m + .05, m + .08, g + 1.02, g + 1.14, (.30, .24, .12)); box(f, -.075, -.066, m - .30, m - .08, g + 1.12, g + 1.17, (.26, .21, .11))
def plate(f, y, H, w, h, name, x=.092, col=(1, 1, 1)): box(f, x - .03, x, y - w/2, y + w/2, H - h/2, H + h/2, col, CELL[name])
def pipe(f, y, s1, col, x=.125, t=.068):
    """Cast iron foot of the rainwater pipe."""
    H0, H1 = f.at(y) - .05, f.lift(y, s1)
    for a, b, q in ((H0, H1, t), (H1 - .09, H1, t + .016), (H0 + .9, H0 + .96, t + .012)):
        c = [(x + q*math.cos(k), y + q*math.sin(k)) for k in np.arange(6)*math.pi/3]
        for i, (p, e) in enumerate(zip(c, c[1:] + c[:1])): i in (2, 3) or face(f, [(*p, a), (*e, a), (*e, b), (*p, b)], PLAIN, col)      # 2, 3: towards the wall
        face(f, [(*p, b) for p in c], [(PLAIN[0], PLAIN[1])]*6, col)
def cable(f, pts, t=.011, x=WALL + .006):
    for (y0, a), (y1, b) in zip(pts, pts[1:]):
        d = np.array([y1 - y0, b - a]); m = np.array([-d[1], d[0]])/max(np.hypot(*d), 1e-6)*t; q = lambda p, s, x: (x, p[0] + m[0]*s, p[1] + m[1]*s); p, e = (y0, a), (y1, b)
        face(f, [q(p, -1, x), q(e, -1, x), q(e, 0, x + 1.7*t), q(p, 0, x + 1.7*t)], PLAIN, (.03, .03, .03)); face(f, [q(p, 0, x + 1.7*t), q(e, 0, x + 1.7*t), q(e, 1, x), q(p, 1, x)], PLAIN, (.04, .04, .04))
def weed(f, y):
    r = f.r; w, h = .16 + .16*r.random(), .14 + .24*r.random(); H = f.at(y) - .02; c = CELL[f'weed{r.integers(2)}']
    for a in (-1, 1): p, q = (BASE + .02 + .06*a, y - w/2, H), (BASE + .06 - .06*a, y + w/2, H); up = lambda v: (v[0] + .05, v[1], v[2] + h); P = [p, q, up(q), up(p)]; face(f, P, c, (.8, .8, .7)); face(f, P[::-1], [(c[0], c[3]), (c[2], c[3]), (c[2], c[1]), (c[0], c[1])], (.8, .8, .7))
TILED = {'w96322179_0': 'tile_blue', 'w96322165_0': 'tile_green', 'w96322155_0': 'tile_lines', 'w98618222_0': 'tile_ochre', 'w98618249_1': 'tile_blue', 'w98618217_1': 'tile_green'}      # tiles up to the first floor
SIZE = dict(fr=(1.25, 2.75), re=(1.2, 2.1), lo=(1.2, 1.8), sg=(1.15, 1.75), br=(1.15, 2.75), tri=(3.9, 2.95))      # windows of the house tool, WIN in city/build.js
CLOTHES = ['f2f0ea', 'f2f0ea', 'e9e4d6', '6f87a8', '3c4a63', 'a8443c', 'c9b27c', '7d8f7c', 'd9a9a4', '4a4a4c']
def upper(f, old):
    """Above the ground floor: bare patches, washing on two lines below a window, geraniums on rails and sills."""
    r = np.random.default_rng(sum(map(ord, f.id))*91); gap = min([b - a for a, b in zip(f.bays, f.bays[1:])], default=f.L); wins = []
    for z0, kind, *more in f.floors:
        bal, own = (more + [None]*4)[0], (more + [None]*4)[3]
        for q in own or f.bays:
            y, k = q if isinstance(q, list) else (q, kind); w, h = SIZE[k]; wins.append((y, w*min(1, max(.7, (gap - .75)/w)), z0, h, bal, k in ('fr', 'br', 'tri')))
    holes = [(y - w/2 - .32, y + w/2 + .32, z - .30, z + h + .45) for y, w, z, h, *_ in wins] + [(y - 1.1, y + 1.1, z - .35, z + .1) for y, w, z, h, bal, _ in wins if bal] + [(-1, f.L + 1, a - .1, b + .1) for a, b in f.strings]
    for i in range(round(f.L*(f.eave - f.band)*.022*old) if not f.tiles else 0):
        w = r.uniform(.4, .9) + 1.0*r.random()**3; h = w*r.uniform(.6, 1.2); y = r.uniform(w/2, max(w/2 + .1, f.L - w/2)); H = r.uniform(f.band + .5, max(f.band + .6, f.eave - 1. - h))
        if H + h < f.eave - .9: sheet(f, y - w/2, y + w/2, H, H + h, .005 + .001*(i % 5), CELL[f'fallen{r.integers(0, 3) if r.random() < .35*old else r.integers(3, 5)}'], tuple(np.array([1, .98, .94])*r.uniform(.85, 1.05)), holes=holes, flip=r.random() < .5)
    both = lambda P, c, col: (face(f, P, c, col), face(f, P[::-1], [(c[0], c[3]), (c[2], c[3]), (c[2], c[1]), (c[0], c[1])], tuple(.8*v for v in col)))
    def plants(x, y, H, w): box(f, x - .09, x + .09, y - w/2, y + w/2, H, H + .15, [(.42, .19, .11), (.10, .13, .10), (.55, .53, .48)][r.integers(3)]); [both([(x + a, y - w/2, H + .12), (x + b, y + w/2, H + .12), (x + b + .03, y + w/2, H + .46), (x + a + .03, y - w/2, H + .46)], CELL['flowers'], (.95, .95, .95)) for a, b in ((-.05, .07), (.06, -.04))]
    for y, w, z, h, bal, tall in wins:
        k = r.random()
        if bal: k < .24 and plants(.67 if bal == 'e' else .67, y + r.uniform(-.2, .2), z + .66, r.uniform(.6, .8)); continue
        if tall: continue
        if k < .14: plants(.14, y, z + .02, .72)
        elif k < .30 and z - .95 > f.band - .3 and .9 < y < f.L - .9 and not any(b and abs(a - y) < 2.3 and -3.4 < c - z < -.1 for a, _, c, _, b, _ in wins):
            H = z - .27; [box(f, 0, .46, y + s*.66 - .012, y + s*.66 + .012, H - .012, H + .012, IRON) for s in (-1, 1)]
            for x in (.24, .43):
                box(f, x - .004, x + .004, y - .66, y + .66, H - .003, H + .003, (.6, .6, .58), sides=False, ends=False); a = y - .60
                while a < y + .3 and r.random() < .85:
                    e = min(a + r.uniform(.28, .62), y + .62); d = r.uniform(.34, .72); c = hexc(CLOTHES[r.integers(len(CLOTHES))], .95); both([(x + .02, a + .02, H - d), (x + .02 + r.uniform(-.03, .05), e - .02, H - d - r.uniform(-.04, .04)), (x, e, H + .004), (x, a, H + .004)], CELL['cloth'], c); a = e + r.uniform(.02, .10)
def dress(f):
    r = f.r; plaster = f.plastered; stone = np.array(hexc('ffffff'))*r.uniform(.78, .98)*np.array([1, r.uniform(.96, 1), r.uniform(.90, 1)]); stone = tuple(np.minimum(stone*[1.06, 1.08, 1.14], 1)); holes = openings(f); tile = TILED.get(f.id); old = min(1., f.wear*1.5 + .25*r.random()); high = float(r.choice([.62, .78, .92, 1.05]))
    base(f, high if plaster else .62, stone if plaster else tuple(v*q for v, q in zip(stone, (.86, .82, .76)))); upper(f, old)
    if tile and plaster:
        H0 = min(f.kz) + .4; H0 = math.floor(H0/.14)*.14; sheet(f, 0, f.L, H0, f.band - .01, WALL + .009, CELL[tile], (.92, .92, .92), (1.12, 1.12), holes, floor=high - .02, dirt=.30)
        for _ in range(round(f.L*.5)):      # a tile that was replaced, or has fallen off
            y, H = round(r.uniform(.5, f.L - .5)/.14)*.14 + .02, H0 + .14*r.integers(4, 26)
            if H > f.lift(y, high) and H < f.band - .2 and free(f, y, y + .14): sheet(f, y + .003, y + .137, H + .003, H + .137, WALL + .011, CELL['plain'] if r.random() < .5 else CELL['fallen3'], (.80, .79, .74) if r.random() < .6 else (.62, .52, .40))
    for y, w, h, kind in f.shops:      # openings
        g = f.ground(y) + .006; q = CELL['stone']; k = (y - w/2 - .02, y + w/2 + .02); face(f, [(.116, k[0], g), (.116, k[1], g), (-.10, k[1], g), (-.10, k[0], g)], q, stone); face(f, [(.116, k[0], g - .3), (.116, k[1], g - .3), (.116, k[1], g), (.116, k[0], g)], q, tuple(.9*v for v in stone))      # stone sill over the house tool's plaster-coloured one
        if kind == 'shutter':
            k = r.random(); wide = w > 1.45; what = ('store' if k < .6 else 'metal') if wide else 'window' if k < .75 and h > 2.1 else 'door'
            if what == 'window': window(f, y, w, h, stone); continue
            if what != 'metal': door(f, y, w, h, stone)
            if not wide or r.random() < .4: plate(f, y, f.lift(y, h) + .135, .17, .125, f'no{r.integers(16)}')
        step(f, y, w, stone)
    n = 0
    if plaster and not tile:      # fallen plaster: a ragged seam above the stone, then patches, most of them low
        if old > .45:
            y = -1. - 3*r.random()
            while y < f.L:
                if r.random() < old: k = r.integers(2); s = r.uniform(.7, 1.15); H = f.lift(min(max(y + 2*s, 0), f.L), high); lo = min(f.lift(v, high) for v in np.clip((y, y + 2*s, y + 4*s), 0, f.L)); sheet(f, y, y + 4*s, lo - .01, lo + s*(1 + .0), WALL + .006, CELL[f'strip{k}'], tuple(np.array([1, .98, .95])*r.uniform(.82, 1.)), holes=holes, floor=high - .01, flip=r.random() < .5)
                y += r.uniform(3.6, 6.5)
        for _ in range(round(f.L*(.10 + .34*old))):
            y = r.uniform(.1, f.L - .1); w = r.uniform(.45, 1.) + 1.1*r.random()**3; h = w*r.uniform(.6, 1.15); H = f.lift(y, high + .15) + (r.random()**1.7)*(f.band - high - .5) - .1; H = min(H, f.band - .1 - h); deep = r.random() < .45*old; sheet(f, y - w/2, y + w/2, H, H + h, WALL + .010 + .001*n, CELL[f'fallen{r.integers(0, 3) if deep else r.integers(3, 5)}'], tuple(np.array([1, .98, .94])*r.uniform(.85, 1.05)), holes=holes, floor=high - .01, flip=r.random() < .5); n = (n + 1) % 5
    piers = [p for p in np.arange(.5, f.L - .4, .12)]; r.shuffle(piers); taken = []
    def room(w):
        for p in piers:
            if free(f, p - w/2, p + w/2) and all(abs(p - q) > (w + v)/2 + .12 for q, v in taken): taken.append((p, w)); return p
    line = f.lift(f.L/2, 3.3)
    for _ in range(min(3, 1 + int(f.L/9))):      # meters: grey steel doors, often two side by side, a pipe up to the cable
        if r.random() < .75 and (p := room(.42)) is not None:
            k, w, h = r.integers(4), r.uniform(.30, .40), r.uniform(.44, .58); H = f.lift(p, high) + r.uniform(.08, .35); tone = (.80, .79, .76)
            box(f, WALL, WALL + .035, p - w/2 - .03, p + w/2 + .03, H - .03, H + h + .03, tuple(.72*v for v in tone)); face(f, [(WALL + .037, p - w/2, H), (WALL + .037, p + w/2, H), (WALL + .037, p + w/2, H + h), (WALL + .037, p - w/2, H + h)], CELL[f'meter{k}'], tone)
            if k in (0, 3): box(f, WALL, WALL + .032, p - .016, p + .016, H + h + .03, line, (.55, .54, .51), ends=False)
    if (p := room(.24)) is not None and r.random() < .8: H = f.lift(p, high) + .10; box(f, WALL, WALL + .014, p - .11, p + .11, H, H + .15, (.7, .7, .68), CELL['vent'])
    if r.random() < .22 and (p := room(.62)) is not None: k = r.integers(2); H = f.lift(p, 1.95); box(f, WALL, WALL + .022, p - .27, p + .27, H - .03, H + .70, stone, CELL['stone']); face(f, [(WALL + .024, p - .24, H), (WALL + .024, p + .24, H), (WALL + .024, p + .24, H + .60 + .07), (WALL + .024, p - .24, H + .67)], CELL[f'picture{k}'], (.95, .95, .95))
    if f.L > 4 and f.band > 3.8:      # cables from clip to clip, over the doors
        for q in range(1 + int(r.random() < .5)):
            pts, y = [], .12
            while y < f.L - .1: pts.append((y, line + .16*q + .03*r.normal())); y += .85 if len(pts) % 2 else 1.15
            pts = [(y, H - (.03*r.random() if i % 2 else 0)) for i, (y, H) in enumerate(pts)]; top = max((f.lift(v, h) + .30 for v, _, h, _ in f.shops), default=0); pts = [(y, min(max(H, top + .02*q), f.band - .08)) for y, H in pts]; cable(f, pts)
    if f.pipe: pipe(f, .2 if f.pipe == 2 else f.L - .22, r.choice([1.6, 1.9, 2.2]), [(.10, .11, .10), (.045, .07, .055), (.36, .35, .32)][r.integers(3)])
    for _ in range(int(f.L*.14*(.4 + old))):
        y = r.uniform(.3, f.L - .3)
        if free(f, y - .15, y + .15, .1): weed(f, y)
def gables():
    """The bare end walls of the simple city's houses that one sees from close by (finding R11): repaired plaster, small windows, sheet metal, pipes, damp."""
    cams = json.loads((HERE / 'cams.json').read_text()); eyes = [Vector(cams[k]['pos']) for k in ('pool', 'drop', 'pergola', 'garden', 'beds', 'se_west', 'se_south')] + [Vector(p) for p in ((672, -487, 42.4), (655, -505, 42.4), (690, -470, 46.5), (318, -590, 14.), (335, -597, 14.))]
    D = np.load(HERE / 'cache/context.npz'); T, S = D['T'].astype(float), D['S']; own = np.char.startswith(S, 'x'); m = np.min([np.hypot(*(T.mean(1)[:, :2] - e[:2]).T) for e in eyes], 0) < 75; T, S, own = T[m], S[m], own[m]; tree = BVHTree.FromPolygons([tuple(p) for p in T.reshape(-1, 3)], [(3*i, 3*i + 1, 3*i + 2) for i in range(len(T))]); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1); N = N/np.maximum(A, 1e-9)[:, None]; made = 0
    for s in np.unique(S[~own]):
        ix = np.flatnonzero((S == s) & (np.abs(N[:, 2]) < .05) & (A > .02)); mid = T[S == s].reshape(-1, 3)[:, :2].mean(0)
        while len(ix):
            i = ix[0]; n = N[i, :2]; n = n if n @ (T[i].mean(0)[:2] - mid) > 0 else -n; same = ix[(np.abs(N[ix, :2] @ n) > .995) & (np.abs((T[ix].mean(1)[:, :2] - T[i, 0, :2]) @ n) < .06)]; ix = np.setdiff1d(ix, [*same, i]); u = np.array([-n[1], n[0]])
            if not len(same): continue
            Q = T[same]; y = (Q[:, :, :2] - T[i, 0, :2]) @ u; z = Q[:, :, 2]; y0, y1, z0, z1 = y.min(), y.max(), z.min(), z.max()
            if y1 - y0 < 4.5 or A[same].sum()/2 < 25: continue
            P = np.dstack([y, z]); inside = lambda a, b: any(all(((q[(k + 1) % 3] - q[k])[0]*(b - q[k][1]) - (q[(k + 1) % 3] - q[k])[1]*(a - q[k][0]))*g >= -1e-6 for k in range(3)) for q in P for g in [np.sign((q[1] - q[0])[0]*(q[2] - q[0])[1] - (q[1] - q[0])[1]*(q[2] - q[0])[0])])
            corner = [z[(y < y0 + .3)].max(initial=z0), z[y > y1 - .3].max(initial=z0)]
            if z1 - max(corner) < .7: continue      # level top: a front, it has painted windows
            f = Front(dict(id=str(s), a=list(T[i, 0, :2] + u*y0), b=list(T[i, 0, :2] + u*y1), L=y1 - y0, z=[z0], base=z0, band=99., knots=[[0, 0], [y1 - y0, 0]], shops=[])); fits = lambda a, b, c, d: all(inside(p + y0, q + z0) for p in (a, (a + b)/2, b) for q in (c, d))
            def seen(a, H):
                p = Vector(f.world(.06, a, H)); o = Vector((*f.o, 0))
                if tree.ray_cast(p, o, 2.5)[0]: return False
                return any((e - p).length < 75 and (e - p).dot(o) > 0 and not tree.ray_cast(p, (e - p).normalized(), (e - p).length)[0] for e in eyes)
            r = f.r; L, top = f.L, z1 - z0; spots = [(a, H) for a in np.arange(.8, L - .7, .8) for H in np.arange(top - 9, top - .5, 1.) if H > .5 and inside(a + y0, H + z0) and seen(a, H)]
            if len(spots) < 5: continue
            made += 1; print('gable', s, round(L, 1), 'x', round(top, 1), 'at', [round(float(v), 1) for v in f.world(0, L/2, top)], len(spots)); tone = r.uniform(.8, 1.); stone = (.62, .59, .52); wins = []; lo = min(h for _, h in spots)
            if r.random() < .3:      # upper part clad with corrugated sheet against the rain
                H0 = max(corner) - z0 - 1.5; ys = np.unique(np.r_[0, np.arange(1, L, 1.), L, *[(v - y0) for v in y.ravel()]]); high = lambda a: max((q[1] for q in ((a, h) for h in np.arange(H0, top, .05)) if inside(np.clip(a, .01, L - .01) + y0, q[1] + z0)), default=H0); hs = [high(a) for a in ys]; c = CELL['sheet']
                for a, b, h0, h1 in zip(ys, ys[1:], hs, hs[1:]):
                    if b - a < .02: continue
                    q = (math.floor((a + b)/4)); U = [c[0] + (c[2] - c[0])*(v/2 - q) for v in (a, b)]; W = lambda h: c[1] + (c[3] - c[1])*min(1, (h - H0)/max(4., top - H0 + .1)); face(f, [(.05, a, H0), (.05, b, H0), (.05, b, h1), (.05, a, h0)], [(U[0], W(H0)), (U[1], W(H0)), (U[1], W(h1)), (U[0], W(h0))], (.62, .60, .56))
                wins.append((0, L, H0 - .2, top))
            clear = lambda a, b, c_, d: all(b < q[0] or a > q[1] or d < q[2] or c_ > q[3] for q in wins)
            for H in np.arange(top - 4.2, lo - .5, -3.1):      # small windows, storey by storey, not in line
                for a in np.arange(1.3 + r.random(), L - 1.2, 2.6):
                    a += r.uniform(-.4, .4); w, h = r.choice([.55, .75, .9]), r.choice([.7, 1.05, 1.3]); q = (a - w/2 - .2, a + w/2 + .2, H - .2, H + h + .2)
                    if r.random() < .8 and fits(*q) and clear(*q) and seen(a, H + h/2):
                        wins.append(q); y_, H1 = a, H + h; t = .11
                        for p in ((a - w/2 - t, a + w/2 + t, H1, H1 + t), (a - w/2 - t, a - w/2, H, H1), (a + w/2, a + w/2 + t, H, H1), (a - w/2 - t - .03, a + w/2 + t + .03, H - .08, H)): box(f, 0, .05 if p[3] - p[2] != .08 else .08, *p, stone)
                        face(f, [(.012, a - w/2, H), (.012, a + w/2, H), (.012, a + w/2, H1), (.012, a - w/2, H1)], CELL[f'glass{r.integers(2)}'], (1, 1, 1)); c = [hexc('dddbd0'), GREEN][r.integers(2)]; box(f, .01, .03, a - .02, a + .02, H, H1, c, ends=False); box(f, .01, .03, a - w/2, a + w/2, H + h*.62, H + h*.62 + .035, c, sides=False)
            for k in range(round(L*min(top, 9)/16)):      # repairs and bare patches; the bigger ones above
                a, H = spots[r.integers(len(spots))]; name = ['repair', 'repair', 'repair', 'fallen3', 'fallen4', 'fallen2'][r.integers(6)]; w = r.uniform(1.8, 4.2) if name == 'repair' else r.uniform(.6, 1.6); h = w*r.uniform(.5, 1.1); H -= h/2
                if fits(a - w/2, a + w/2, H, H + h): sheet(f, a - w/2, a + w/2, H, H + h, .006 + .0015*(k % 4), CELL[name], tuple(np.array([1, .98, .94])*tone*(r.uniform(1., 1.3) if name == 'repair' else .95)), holes=[q for q in wins], flip=r.random() < .5)
            for a in (.35, L - .35):      # rainwater pipe down one corner
                H1 = corner[0 if a < 1 else 1] - z0 - .2
                if r.random() < .6: box(f, .0, .09, a - .045, a + .045, max(0, H1 - 10), H1, (.40, .39, .36), ends=False)
            a, H = spots[r.integers(len(spots))]; cable(f, [(v, H + .05*math.sin(v*2)) for v in np.arange(.2, L - .1, .8) if inside(v + y0, H + z0 + .2)], .012, .006)
    return made
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.materials.new('alfama_street'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']
    def img(k, cs): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(TOOL / f'tex/street_{k}.webp')); t.image.colorspace_settings.name = cs; t.image.alpha_mode = 'CHANNEL_PACKED'; return t
    c = img('c', 'sRGB'); a = n.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; l.new(c.outputs[0], x.inputs[6]); l.new(a.outputs[0], x.inputs[7]); l.new(x.outputs[2], p.inputs['Base Color'])
    g = n.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; l.new(c.outputs[1], g.inputs[0]); l.new(g.outputs[0], p.inputs['Alpha']); k = n.new('ShaderNodeNormalMap'); l.new(img('n', 'Non-Color').outputs[0], k.inputs['Color']); l.new(k.outputs[0], p.inputs['Normal'])
    q = n.new('ShaderNodeSeparateColor'); l.new(img('m', 'Non-Color').outputs[0], q.inputs[0]); l.new(q.outputs[1], p.inputs['Roughness']); l.new(q.outputs[2], p.inputs['Metallic']); m.use_backface_culling = True; out = []
    key = np.array(KEY); vv, uu, cc = np.array(V, 'f8'), np.array(UV, 'f8'), np.clip(np.array(COL, 'f8'), 0, 1)
    for name in sorted(set(KEY)):
        i = key == name; T, U, K = vv[i], uu[i], cc[i]; o = T.reshape(-1, 3).mean(0).round(); area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); ok = area > 1e-7; T, U, K = T[ok], U[ok], K[ok]
        W, ix = np.unique(np.c_[(T - o).reshape(-1, 3).round(4), K.reshape(-1, 3).round(3)], axis=0, return_inverse=True); me = bpy.data.meshes.new('street_' + name); F = ix.reshape(-1, 3); same = (F[:, 0] == F[:, 1]) | (F[:, 1] == F[:, 2]) | (F[:, 0] == F[:, 2]); F, U = F[~same], U[~same]; me.from_pydata(W[:, :3].tolist(), [], F.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', U.reshape(-1).astype('f4')); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[W[:, 3:], np.ones(len(W))].ravel().astype('f4')); me.color_attributes.active_color = a; me.materials.append(m); ob = bpy.data.objects.new('street_' + name, me); ob.location = o; bpy.context.scene.collection.objects.link(ob); out.append(ob); print(ob.name, len(F), 'triangles')
    assert sum(len(o.data.polygons) for o in out) < (150_000 if PLACE == 'alfama' else 260_000), 'over the share of the triangle budget'
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=str(HERE / 'cache/street_raw.glb'), export_format='GLB', use_selection=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); print('GLB', round((HERE / 'cache/street_raw.glb').stat().st_size/1e6, 2), 'MB'); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'street.blend'), compress=True)
if __name__ == '__main__':
    for d in FR:
        part = d.get('part') or ('hill' if d['a'][0] < 650 and d['a'][1] > -441 else 'low' if d['s'] < 245 else 'high'); k = len(V); dress(Front(d)); print(d['id'], len(V) - k)
    if PLACE == 'alfama': part = 'gables'; print(gables(), 'gables')
    build()
