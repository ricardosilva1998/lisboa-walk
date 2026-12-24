# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What every finished house of the row shares: joinery with its states, tile roofs, wear, cables, stone ground floors. All of it is driven by the table in west_houses.py.
A house counts as finished when its entry has 'paint'; the others keep plain walls."""
import functools, math, random, types, numpy as np
import elements, fronts
from mesh import *
from elements import *
from west_houses import *
from west_tex import PX, PY, NX, NY, LIFT

# ---------------------------------------------------------------- joinery
_made = {}
def bar3(m, o0, o1, y0, y1, z0, z1, mat):
    """Glazing bar: front and two flanks. Its ends always butt against another bar."""
    q = [(o0, y0, z0), (o1, y0, z0), (o1, y0, z1), (o0, y0, z1), (o0, y1, z0), (o1, y1, z0), (o1, y1, z1), (o0, y1, z1)]; m.add(q, [[1, 5, 6, 2]] + ([[0, 1, 2, 3], [5, 4, 7, 6]] if z1 - z0 > y1 - y0 else [[3, 2, 6, 7], [0, 4, 5, 1]]), mat)
def sash(w, h, rise=0, leaves=2, rows=2, trans=.32, panel=0, frame='green', cols=1, one=False, open=0, dark=False):
    """The kit's window in the kit's sizes with half its triangles, and more kinds. cols: panes side by side in each leaf; one: undivided fanlight; open: number of the casement that stands open into a dark room; dark: broad dark outer frame and transom, as in photo 12; 'proud': the frame stands out further, for a front seen along the wall."""
    key = (w, h, rise, leaves, rows, trans, panel, frame, cols, one, open, dark)
    if key in _made: return _made[key]
    m, panes = Mesh(), []; a = w / 2; f, s = .062 if dark else .045, .05; e = .035 if dark == 'proud' else 0; zt = h - rise; zm = h * (1 - trans); bar = lambda y0, y1, z0, z1, o1, mat='white', to=m, o0=-.2, put=bar3: (put if to is m else box)(to, o0, o1, y0, y1, z0, z1, mat); P = lambda o, q: [(o, y, z) for y, z in q]
    for q in ((-a, -a + f, 0, zt), (a - f, a, 0, zt), (-a, a, 0, f)): bar(*q, e - .12, frame)
    hi = arc(-a, a, zt, rise); lo, lo2 = [[(y * (a - e) / a, z - e) for y, z in hi] for e in (f, f + .05)]; strip(m, P(e - .12, lo), P(e - .12, hi), frame); strip(m, P(-.2, lo), P(e - .12, lo), frame); strip(m, P(-.145, lo2), P(-.145, lo), 'white'); strip(m, P(-.2, lo2), P(-.145, lo2), 'white')
    a -= f; bar(-a, a, zm - .035, zm + .035, -.115, frame if frame != 'green' or h > 2.6 or dark else 'white'); lw = 2 * a / leaves; top = zm - .035
    def leaf(to, y0, y1):
        g0, g1 = y0 + s, y1 - s; b0 = f + max(s + .02, panel); zs = [b0 + (top - s - b0) * j / rows for j in range(rows + 1)]; ys = [g0 + (g1 - g0) * j / cols for j in range(cols + 1)]
        for q in ((y0, g0, f, top), (g1, y1, f, top), (g0, g1, f, b0), (g0, g1, top - s, top)): bar(*q, -.14, to=to)
        if panel: bar(g0 + .05, g1 - .05, f + .08, b0 - .06, -.13, to=to, put=box)
        for z in zs[1:-1]: bar(g0, g1, z - .012, z + .012, -.15, to=to)
        for y in ys[1:-1]: bar(y - .012, y + .012, b0, top - s, -.151, to=to)
        return [(p, q, r, t) for r, t in zip(zs, zs[1:]) for p, q in zip(ys, ys[1:])]
    for i in range(leaves):
        y0, y1 = -a + i * lw, -a + (i + 1) * lw
        if open != i + 1: panes += leaf(m, y0, y1)
        else:                                   # hinged at the wall, turned inwards; behind it a dark closed room
            t = Mesh(); L = leaf(t, 0, lw); t.add([(-.17, y, z) for p, q, r, u in L for y, z in ((p, r), (q, r), (q, u), (p, u))], [[4 * k + j for j in range(4)] for k in range(len(L))], 'glass', uv=[(.03, .03)] * 4 * len(L)); g = 1 if i < leaves / 2 else -1; w_ = math.radians(68 if rise else 57)
            t.v = [((o + .2) * math.cos(w_) - y * math.sin(w_) - .2, (o + .2) * math.sin(w_) + y * math.cos(w_), z) for o, y, z in t.v]; m.join(t, (0, y0 if g > 0 else y1, 0), g < 0)
            B = [(-.2, y0, f), (-.2, y1, f), (-.2, y1, top), (-.2, y0, top)]; C_ = [(-.95, p - .2 * (1 if p == y0 else -1) * -1, q) for _, p, q in B]; m.add(B + C_, [[4, 5, 6, 7], [0, 4, 7, 3], [5, 1, 2, 6], [0, 1, 5, 4], [7, 6, 2, 3]], 'matte', tint=[(.05, .046, .042)] * 4 + [(.012, .011, .010)] * 4)
        for q0, q1 in ((y0, y0 + s), (y1 - s, y1)):
            inner = 0 < i + (q0 != y0) < leaves
            if not (one and inner): bar(q0, q1, zm + .035, zt + rise * .55 if rise and inner else zt - f, -.145)
        bar(y0 + s * (i == 0 or not one), y1 - s * (i == leaves - 1 or not one), zm + .035, zm + .075, -.145)
        if one: panes += [(-a + s, a - s, zm + .075, h - f)] if i == 0 else []
        else:
            e = [y0 + s + (lw - 2 * s) * j / cols for j in range(cols + 1)]; [bar(y - .012, y + .012, zm + .075, zt - f + rise * .5, -.151) for y in e[1:-1]]; panes += [(p, q, zm + .075, h - f) for p, q in zip(e, e[1:])]
    _made[key] = (m, panes); return _made[key]
def casement(w, h, rows, open=0):
    """Dormer window (1292, 1293; 12 with three rows): two casements with slim bars and no transom in a dark frame. open: the casement that stands open, the dark room behind it."""
    key = ('casement', w, h, rows, open)
    if key in _made: return _made[key]
    m, panes = Mesh(), []; a = w / 2; f, s = .055, .042
    for q in ((-a, -a + f, 0, h), (a - f, a, 0, h), (-a, a, 0, f), (-a, a, h - f, h)): bar3(m, -.2, -.10, *q, 'pine')
    for i in (0, 1):
        y0, y1 = (-a + f, 0) if i == 0 else (0, a - f); g0, g1 = y0 + s, y1 - s; zs = np.linspace(f + s, h - f - s, rows + 1)
        if open == i + 1: m.add([(-.19, y, z) for y, z in ((y0, f), (y1, f), (y1, h - f), (y0, h - f))], [[0, 1, 2, 3]], 'matte', tint=(.012, .011, .010)); continue
        for q in ((y0, g0, f, h - f), (g1, y1, f, h - f), (g0, g1, f, f + s), (g0, g1, h - f - s, h - f)): bar3(m, -.2, -.14, *q, 'white')
        for z in zs[1:-1]: bar3(m, -.2, -.15, g0, g1, z - .011, z + .011, 'white')
        panes += [(g0, g1, p, q) for p, q in zip(zs, zs[1:])]
    _made[key] = (m, panes); return _made[key]
elements.sash = sash      # window() and dormer() of the kit look it up there; nothing in the kit's files changes

MOOD = {'sky': [6, 8, 14, 0, 1, 13, 5, 3, 2, 12, 16], 'net': [1, 4, 13, 2, 10, 8, 14, 0, 5, 7, 12, 16, 17],      # cells of west_tex.interiors a house draws from (0 dark, 6 8 14 sky, 1 4 13 net, 2 10 drawn aside, 3 11 blind, 5 9 12 inner shutters, 7 café curtain, 15 drape); 16, 17: left, right casement open
    'old': [0, 6, 8, 14, 1, 4, 2, 5, 12, 3, 9, 7, 13, 16, 17], 'office': [3, 11, 1, 13, 8, 6, 0, 7, 2, 14, 12, 16], 'home': [0, 6, 14, 8, 1, 4, 13, 2, 10, 3, 11, 5, 12, 15, 16, 17]}
_seen = {}
def looks(key, h, floor, bays, french=False):
    """What each window of a floor shows. Never the same twice within five bays, counted on across the joint of two houses; a table entry looks={floor: [...]} decides for itself, the rule is checked either way."""
    if 'paint' not in h: return [{} for _ in bays]
    rnd = random.Random(f'{key} {floor}'); row = _seen.setdefault((floor, key if 'side' in key else h['y'][0] > 0), [])      # the row is broken once, by Calçada do Carmo
    own = h.get('looks', {}).get(floor); out = []
    for i in range(len(bays)): c = own[i] if own and own[i] is not None else rnd.choice([k for k in MOOD[h['mood']] if k not in row[-4:]]); row.append(c); out.append(dict(cell=c) if c < 16 else dict(cell=0, open=c - 15))
    assert all(a not in row[max(0, i - 4):i] for i, a in enumerate(row)), f'{key} floor {floor}: the same window twice within five bays {row}'; return out

# ---------------------------------------------------------------- roofs
def _cut(q, k, v, keep):
    """Part of a convex polygon (rows u, v, x, y, z) on one side of the line column k = v."""
    out = []
    for a, b in zip(q, np.roll(q, -1, 0)):
        da, db = (a[k] - v) * keep, (b[k] - v) * keep
        if da >= -1e-9: out.append(a)
        if (da > 1e-9 and db < -1e-9) or (da < -1e-9 and db > 1e-9): out.append(a + (b - a) * da / (da - db))
    return np.array(out).reshape(-1, 5)
def sag(p, k): return k * (math.sin(p[1] * .9 + p[0] * .5 + 1) + .6 * math.sin(p[1] * 2.3 - p[0] * 1.7) + .4 * math.sin(p[1] * 4.1 + p[2] * 3)) if k else 0
SAG = dict(new=0, mid=.012, old=.022)
def moss(u, h):
    """How much light a roof tile keeps: black growth from the foot of the slope upwards, in runs of uneven height (photo 12)."""
    n = lambda x: (math.sin(x * 12.9898 + 4.1) * 43758.5453) % 1; i = math.floor(u / .43); top = .35 + 1.0 * n(i) * n(i // 3 + 77) + .45 * n(i // 5 + 9); k = min(1, max(0, (h / top - .35) / .75)); return .20 + .12 * n(i + 31) + (.70 - .02 * n(i)) * k * k * (3 - 2 * k)
def tiled(m, poly, kind, v0=0., seed=0, fine=False):
    """One flat piece of tile roof: the canal sheet laid up the slope, in patches of 8 x 5 tiles that each start somewhere else in the sheet, so nothing repeats. v0: how far up the slope the piece begins."""
    P = np.array(poly, float); n = sum(np.cross(a - P[0], b - P[0]) for a, b in zip(P[1:], P[2:])); n /= np.linalg.norm(n); n = n if n[2] >= 0 else -n; hh = np.cross((0, 0, 1), n); hh = hh / np.linalg.norm(hh) if np.linalg.norm(hh) > 1e-6 else np.array([0, 1., 0]); s = np.cross(n, hh); v = P @ s; q = np.c_[P @ hh, v - v.min() + v0, P]
    if sum(np.cross(a - P[0], b - P[0]) for a, b in zip(P[1:], P[2:])) @ n < 0: q = q[::-1]
    z_ = .6 if fine else 1; nu, nv = (13, 8) if fine else (8, 5); PX_, PY_ = PX * z_, PY * z_; U = nu * PX_; hmax = q[:, 1].max(); cuts = [0, *([.28, .62, 1.1] if kind != 'new' and v0 < 1.1 else []), *np.arange(nv * PY_, hmax + nv * PY_, nv * PY_)]      # fine at the foot, where the moss needs its own shape
    for j, (h0, h1) in enumerate(zip(cuts, cuts[1:])):
        w = 2 * PX if h1 < 1.2 else U
        if h1 <= q[:, 1].min() or h0 >= hmax: continue
        b = _cut(_cut(q, 1, h0, 1), 1, h1, -1)
        for i in range(math.floor(q[:, 0].min() / w + 1e-6), math.ceil(q[:, 0].max() / w - 1e-6)) if len(b) > 2 else ():
            d = _cut(_cut(b, 0, i * w, 1), 0, (i + 1) * w, -1)
            if len(d) < 3: continue
            r = random.Random(f'{seed} {math.floor(i * w / U + 1e-6)} {math.floor(h0 / nv / PY_ + 1e-6)}'); du, dv = r.randrange(NX) / NX, r.randrange(NY) / NY; t = r.uniform(.90, 1.06) / LIFT; sun = (.80, .68, .66) if kind == 'new' and P[:, 2].min() > 17.9 else (1, 1, 1); wet = lambda u, h: t if kind == 'new' else t * moss(u + seed * 3.7, h)
            m.add([tuple(p + n * sag(p, SAG[kind])) for p in d[:, 2:]], [list(range(len(d)))], 'canal_' + kind, True, [tuple(wet(*g) * q for q in sun) for g in d[:, :2]], [(p / (NX * PX_) + du, k / (NY * PY_) + dv) for p, k in d[:, :2]])
def _barrel(m, p, d, side, up, L, r0, r1, kind, rnd, mouth, n=4, h0=1., h1=1., dirt=1., eave=False):
    """One cover tile: half round, from p along d; the mouth at p is stopped with mortar or left dark."""
    if p[2] > 17.5: n = n if eave else 2        # ridges: 2 pixels wide from the square; eaves stand against the sky
    warm = (1.12, .96, .78) if kind != 'new' else (.80, .68, .66) if p[2] > 17.9 else (1, 1, 1)      # photo 12: orange-brown ends; the upper roofs lie in the sun and paled beside the mansard (1293)
    v = [p + d * t + side * (-r * math.cos(w)) + up * (r * h * math.sin(w)) for t, r, h in ((0, r0, h0), (L, r1, h1)) for w in np.linspace(0, math.pi, n + 1)]; c, e = .5 / NX, rnd.randrange(3) / NY; k = rnd.uniform(.90, 1.08) / LIFT * dirt      # from the three clean tiles of the sheet: no green or black ones
    m.add([tuple(q) for q in v], [[j + 1, j, j + n + 1, j + n + 2] for j in range(n)], 'canal_' + kind, True, tuple(k * q for q in warm), [(c + (j / n - .5) * .024, e + (.02 + .066 * i)) for i in (0, 1) for j in range(n + 1)])
    m.add([tuple(q) for q in v[:n + 1]], [list(range(n + 1))], 'plaster' if mouth else 'dark', tint=tuple((g := rnd.uniform(.50, .66)) * q for q in (1, .92, .85)))
def eave_row(m, a, b, up_slope, kind, mouth=.9, seed=0, near=.9, n_=3):
    """Real tiles along an eave from a to b (outside on the right hand when seen from above): covers with their mouths, the pan lips between them. Simpler deeper than near behind the front (dormers, hips): there nobody sees between them. n_: sides of a cover's half round."""
    a, b, s = (np.array(q, float) for q in (a, b, up_slope)); L = np.linalg.norm(b - a); d = (b - a) / L; s /= np.linalg.norm(s); n = np.cross(d, s); n = n if n[2] > 0 else -n; k = max(1, round(L / PX)); rnd = random.Random(f'{seed} {a}'); g = .3 if kind == 'new' else 1
    for i in range(k):
        dirt = 1 if kind == 'new' else rnd.uniform(.72, 1); p = a + d * (L * (i + .5) / k + g * rnd.gauss(0, .008)) - s * (.05 + g * rnd.gauss(0, .010)); p = p + n * (.008 + sag(p, SAG[kind])); _barrel(m, p, s, d, n, .46, .083, .072, kind, rnd, True, n_, 1, .25, dirt, True)
    q0, q1 = a + s * .03, b + s * .03; m.add([tuple(q0 - n * .02), tuple(q1 - n * .02), tuple(q1 + n * .07), tuple(q0 + n * .07)], [[0, 1, 2, 3]], 'plaster', tint=(.58, .52, .46))
    for i in range(k + 1):
        p = a + d * (L * min(max(i / k, .02), .98)); t = .055
        if p[0] < -near: continue               # from here on nobody sees between them
        q = [p - d * t - s * .04, p + d * t - s * .04, p + d * t + s * .02 + n * .012, p - d * t + s * .02 + n * .012]; m.add([tuple(r) for r in q], [[0, 1, 2, 3]], 'canal_' + kind, True, (.55, .54, .52) if kind == 'new' else (.32, .31, .295), [(.0, .02), (.0, .02), (.0, .05), (.0, .05)])
def ridge_row(m, pts, kind, r=.105, seed=0):
    """Half-round tiles in mortar along a hip or ridge, laid from the low end upwards."""
    P = [np.array(p, float) for p in (pts if pts[0][2] <= pts[-1][2] else pts[::-1])]; rnd = random.Random(f'{seed} {pts[0]}'); at, L = 0., [np.linalg.norm(q - p) for p, q in zip(P, P[1:])]
    for p, q, l in zip(P, P[1:], L):
        d = (q - p) / l; side = np.cross(d, (0, 0, 1.)); side /= np.linalg.norm(side); up = np.cross(side, d); k = max(1, round(l / .37))
        for i in range(k): c = p + d * (l * i / k - .03) + side * rnd.gauss(0, .006) + up * (.012 + rnd.uniform(0, .008)); _barrel(m, c, d, side, up, l / k + .05, r, r * .84, kind, rnd, True, 3)
        for g in (-1, 1): m.add([tuple(p + side * g * (r + .035) - up * .05), tuple(q + side * g * (r + .035) - up * .05), tuple(q + side * g * r * .85 + up * .03), tuple(p + side * g * r * .85 + up * .03)], [[0, 1, 2, 3][::-g]], 'plaster', tint=(.52, .47, .42))

# ---------------------------------------------------------------- walls
class House(Building):
    """One elevation. paint: colours of its sheet, plaster and three stones; without it the stone blocks keep a stone material of their own."""
    def __init__(s, key, y0, y1, frame, paint=None, ztop=19): super().__init__(key, y0, y1, ztop); s.frame, s.paint, s.street, s.brands = frame, paint, None, {}; s.done = paint is not None
    def tone(s, rgb): return {STONE: s.paint['stone'], PALE: s.paint['pale'], GREYP: s.paint['strip']}.get(rgb, rgb)
    def block(s, o0, o1, y0, y1, z0, z1, b=.008, rgb=STONE, course=None):
        if z0 > 8.5: b = 0                     # 8 mm of chamfer, 9 m up: never seen
        if s.done: super().block(o0, o1, y0, y1, z0, z1, b, s.tone(rgb), course)
        else: f, s.fac = s.fac, 'stone'; super().block(o0, o1, y0, y1, z0, z1, b, rgb, course); s.fac = f
    def shape(s, poly, o0, o1, b=.008, rgb=STONE):
        if poly[0][1] > 8.5: b = 0
        if s.done: super().shape(poly, o0, o1, b, s.tone(rgb))
        else: f, s.fac = s.fac, 'stone'; super().shape(poly, o0, o1, b, rgb); s.fac = f
    def dirt(s, kind, y0, y1, z, length, k): super().dirt(kind, y0, y1, z, length, k * (s.paint['dirt'] if s.done else 1))
    def stone(s, y0, y1, z0, z1, rgb=PALE, course=None): s.ops.append(('stone', (y0, y1, z0, z1), s.tone(rgb)) + ((course,) if course else ()))

def wear(b, h):
    """Dirt every house has, by its place: under the cornice, below the string course, over the shops; then what the table adds for this house (kind, y, y, z, length, strength)."""
    y0, y1 = b.y0, b.y1; t = h.get('top_z', 15.24); b.dirt('soot', y0, y1, t, .5, .45); b.dirt('drip', y0, y1, t, .8, .35); b.dirt('drip', y0, y1, h['string'] - .19, .7, .4); b.dirt('rise', y0, y1, h['string'], .12, .35); b.dirt('soot', y0, y1, 4.5, .4, .3); b.dirt('rise', y0, y1, F1, .25, .35)
    for q in h.get('stains', []): b.dirt(*q)
    r = random.Random(b.key)                    # the grey growth on old window stone: under sills, on lintels, never twice alike (photo 12)
    for a, c, z0, z1 in b.holes:
        if z0 < 5: continue
        for _ in range(3): s, w, up = r.choice((-1, 1)), r.uniform(.10, .45), r.random() < .6; y = r.uniform(a - .2, c + .2 - w); b.dirt('soot' if up else 'drip', y, y + w, z1 + .24 if up else z0, r.uniform(.12, .30), r.uniform(.35, .85))

def fixtures(b, h):
    """What hangs on a wall, by table: cables, drain pipes, lanterns on their arm, street plates, air conditioners, flower boxes under windows."""
    m = b.m
    for pts, sg in h.get('cables', []): cable(m, pts, sg)
    for y, z0, z1 in h.get('pipes', []): drainpipe(m, y, z0, z1, .09, .045)
    for make, y, z, turn in h.get('lanterns', []): hang(b, globals()[make], y, z, math.radians(turn), .07)
    for y0, y1, z, o in h.get('troughs', []): n = max(1, round((y1 - y0) / .8)); [box(m, o - .20, o, y0 + (y1 - y0) * i / n + .02, y0 + (y1 - y0) * (i + 1) / n - .02, z, z + .17, 'matte', 0, True, (.10, .055, .035)) for i in range(n)]      # flower boxes in a row behind the rail
    for i, (y, z, w, t, d) in enumerate(h.get('meters', [])):      # junction boxes: painted tin, a door in a dark joint, lock, sticker, rust at the foot
        a, c = y - w / 2, y + w / 2; k = (.92, 1.06)[i % 2]; rgb = tuple(k * q for q in (.36, .34, .285)); box(m, 0, d, a, c, z, z + t, 'matte', .008, tint=rgb); fronts.quad(m, d + .002, a + .022, c - .022, z + .025, z + t - .025, 'matte', (.05, .048, .042)); m.add([(d + .012, p, q) for p, q in ((a + .028, z + .031), (c - .028, z + .031), (c - .028, z + t - .031), (a + .028, z + t - .031))], [[0, 1, 2, 3]], 'matte', tint=[tuple(q * v for q, v in zip(rgb, s)) for s in ((.72, .62, .52), (.78, .70, .60), (1.06, 1.06, 1.06), (1.02, 1.02, 1.02))])
        fronts.quad(m, d + .014, c - .075, c - .050, z + t * .48, z + t * .48 + .045, 'matte', (.02, .02, .02)); s = min(w, t) * .13; fronts.quad(m, d + .014, y - s, y + s * .8, z + t * .70, z + t * .70 + s * 1.7, 'matte', (.52, .40, .04) if i % 2 == 0 else (.50, .51, .50)); fronts.quad(m, d + .015, y - s * .6, y + s * .4, z + t * .70 + s * .5, z + t * .70 + s * .75, 'matte', (.05, .05, .05))
    for y, z, w, t, lines in h.get('plates', []): box(m, .0, .05 + .035, y - w / 2, y + w / 2, z - t / 2, z + t / 2, 'matte', .01, tint=(.50, .49, .46)); [fronts.lettering(m, text, y, z + dz, size, .087, 'matte', 'Times New Roman Bold.ttf', (.05, .05, .055)) for text, dz, size in lines]
    for y, z in h.get('units', []): ac_unit(m, y, z)
    for y, z, w in h.get('boxes', []): flower_box(m, y, z, w, random.Random(f'{y} {z}'))
    for q in h.get('flowers', []): flowers(m, *q)
def oneside(m, k):
    """Take the unseen back off the raised letters added since face k."""
    o = min(m.v[a][0] for f in m.f[k:] for a in f) + 1e-5; keep = [i for i in range(k, len(m.f)) if any(m.v[a][0] > o for a in m.f[i])]
    assert not any(i >= k for i in m.uv), 'letters have no uv of their own'
    for q in (m.f, m.m, m.s): q[k:] = [q[i] for i in keep]
def awning(m, y0, y1, z, out, drop, tint=(1, 1, 1), val=.22, scallop=False):
    """Folding-arm awning: cloth a little slack between its arms, a hemmed valance with real thickness, straight or in even scallops."""
    n = max(4, round((y1 - y0) / .45)); ys = np.linspace(y0, y1, round(1.5 * n) + 1); rows = [[(.12 + (out - .12) * k, y, z - drop * k - (.030 + .010 * math.sin(y * 3)) * math.sin(math.pi * k)) for y in ys] for k in np.linspace(0, 1, 5)]; [strip(m, b, a, 'cloth', True, [tuple(q * (.88 + .12 * math.sin(y * 5.3 + i * 1.7) + .05 * math.sin(y * 13)) for q in tint) for _ in (0, 1) for y in ys]) for i, (a, b) in enumerate(zip(rows, rows[1:]))]
    c = max(2, round((y1 - y0) / .26)); t = np.linspace(0, c, c * 6 + 1) if scallop else np.linspace(0, n, n + 1); top = z - drop + .012; Y = y0 + (y1 - y0) * t / t[-1]; low = [top - val + (.075 * (1 - abs(math.sin(math.pi * u)) ** .7) if scallop else 0) for u in t]; hang = [out + .006 * math.sin(y * 4.1) for y in Y]
    for d, g, k in ((.0, 1, 1.), (-.014, -1, .8)): a, b = [(o + d, y, h) for o, y, h in zip(hang, Y, low)], [(out + d, y, top) for y in Y]; strip(m, *((a, b) if g > 0 else (b, a)), 'cloth', False, tuple(q * k for q in tint))
    strip(m, [(o - .014, y, h) for o, y, h in zip(hang, Y, low)], [(o, y, h) for o, y, h in zip(hang, Y, low)], 'cloth', False, tuple(q * .75 for q in tint)); strip(m, [(out - .014, y0, top), (out - .014, y1, top)][::-1], [(out, y0, top), (out, y1, top)][::-1], 'cloth', False, tint)
    if not scallop: a, b = [(o + .001, y, h + .035) for o, y, h in zip(hang, Y, low)], [(o + .001, y, h + .040) for o, y, h in zip(hang, Y, low)]; strip(m, a, b, 'cloth', False, tuple(q * .55 for q in tint))      # seam of the hem
    box(m, 0, .14, y0 - .03, y1 + .03, z - .06, z + .10, 'grey', .02); tube(m, [(out - .02, y0, top - .005), (out - .02, y1, top - .005)], .020, 'grey', 6, True)
    for y, s in ((y0 + .30, 1), (y1 - .30, -1)): tube(m, [(.10, y, z - .10), (.1 + (out - .1) * .5, y + s * .28, z - .12 - drop * .45), (out - .03, y, z - drop - .02)], .016, 'grey', 5)

@functools.cache
def crown_lamp():
    """The big six-sided lantern at the corners of A and B, unlit (photo 12): crowned body with dull green panes, dome, tulip on top, hung from a lattice arm. Wall plate at the origin, lamp .75 out."""
    m = Mesh(); I = 'iron'; o = .75; hexa = lambda r, z, n=6, t=0.: [(o + r * math.cos(w), r * math.sin(w), z) for w in np.arange(n + 1) * math.tau / n + t]; T = lambda *p, r=.012, n=4: tube(m, p, r, I, n)
    box(m, 0, .05, -.035, .035, .0, 1.05, I); box(m, 0, .08, -.055, .055, 1.02, 1.09, I); a, b = (.05, 0, .96), (o - .01, 0, 1.30); T(a, b, r=.020); T((.05, 0, .52), (.05 + .42 * (o - .06), 0, .98), r=.016); T((.05, 0, .80), (o - .10, 0, 1.12), r=.012)
    for i in range(6): t = (i + .5) / 6; x = .05 + t * (o - .16); z = .96 + t * .30; T((x, 0, z), (x + .05, 0, z - .16), r=.007, n=3); T((x + .05, 0, z), (x - .02, 0, z - .15), r=.007, n=3)
    for x, z, r in ((.13, .70, .075), (.24, .86, .06)): T(*[(x + r * (1 - q / 16) * math.cos(q * .9), 0, z + r * (1 - q / 16) * math.sin(q * .9)) for q in range(12)], r=.008, n=3)
    T((o, 0, .86), (o, 0, 1.36), r=.016, n=6); lathe(m, [(.02, 1.26), (.045, 1.28), (.02, 1.31), (.028, 1.345), (.050, 1.385), (.055, 1.42), (.038, 1.47), (.0, 1.49)], (o, 0, 0), I, 8)      # tulip
    for w in np.arange(5) * math.tau / 5: c, s = math.cos(w), math.sin(w); T(*[(o + r * c, r * s, z) for r, z in ((.045, 1.38), (.070, 1.44), (.062, 1.49), (.085, 1.525))], r=.009, n=3)
    zt, zb, rt, rb = .58, -.14, .335, .20
    A, B = hexa(rb, zb), hexa(rt, zt); strip(m, A, B, 'oldglass'); strip(m, hexa(rb - .02, zb + .01), hexa(rt - .02, zt - .01), 'matte', tint=(.16, .18, .16))      # panes, and behind them the dull inside of the panes opposite
    for p, q in zip(A, B): T(p, q, r=.014)
    for i in range(6): p, q = [tuple((np.array(e[i]) + e[i + 1]) / 2) for e in (A, B)]; T(p, q, r=.006, n=3)
    for k in (.16, .84): r = rb + (rt - rb) * k + .003; T(*hexa(r, zb + (zt - zb) * k), r=.005, n=3)
    for r0, z0, r1, z1 in ((rb - .03, zb - .02, rb + .025, zb), (rb + .025, zb, rb + .01, zb + .035), (rt - .01, zt - .04, rt + .035, zt), (rt + .035, zt, rt + .04, zt + .035), (rt + .04, zt + .035, rt - .06, zt + .05)): strip(m, hexa(r0, z0), hexa(r1, z1), I)
    n = 30; R = lambda t: (rt + .04) * math.cos(math.pi / 6) / math.cos((t % (math.pi / 3)) - math.pi / 6); ring = [(o + R(t) * math.cos(t), R(t) * math.sin(t), zt + .03 + (.055 if i % 2 else 0)) for i, t in enumerate(np.arange(2 * n) * math.pi / n)]      # crown of small leaves, seen from both sides
    for i in range(0, 2 * n, 2): p, q, r = ring[i], ring[i + 1], ring[(i + 2) % (2 * n)]; m.add([p, r, q], [[0, 1, 2], [2, 1, 0]], I)
    lathe(m, [(rt - .06, zt + .04), (rt - .09, zt + .09), (.20, zt + .16), (.115, zt + .215), (.085, zt + .235), (.075, zt + .275), (.115, zt + .335)], (o, 0, 0), I, 12)
    for w in np.arange(8) * math.tau / 8: c, s = math.cos(w), math.sin(w); T((o + .105 * c, .105 * s, zt + .30), (o + .125 * c, .125 * s, zt + .36), (o + .155 * c, .155 * s, zt + .40), r=.014, n=3)
    for w in np.arange(6) * math.tau / 6: c, s = math.cos(w), math.sin(w); T(*[(o + r * c, r * s, z) for r, z in ((rb + .04, zb - .02), (rb - .02, zb - .10), (.10, zb - .19), (.03, zb - .24))], r=.011, n=3)
    lathe(m, [(.0, zb - .34), (.018, zb - .30), (.012, zb - .27), (.035, zb - .235), (.012, zb - .19), (.02, zb - .12), (.01, zb - .02)], (o, 0, 0), I, 6); return m
@functools.cache
def street_lamp():
    """Four-sided street lantern on a long scrolled bracket, as they hang in Calçada do Carmo and at house Y (12, 1193). Wall plate at the origin, lamp 1.55 out."""
    m = Mesh(); I = 'iron'; o = 1.55; T = lambda *p, r=.014, n=4: tube(m, p, r, I, n); sq = lambda r, z: [(o + r * math.cos(w), r * math.sin(w), z) for w in np.arange(5) * math.tau / 4 + math.pi / 4]
    box(m, 0, .03, -.03, .03, -.95, .10, I); T((0, 0, .02), (.6, 0, .10), (1.2, 0, .13), (o, 0, .12), r=.018); T((.0, 0, -.85), (.22, 0, -.62), (.42, 0, -.28), (.80, 0, .02), (1.1, 0, .11)); lathe(m, [(.0, .30), (.02, .22), (.03, .16), (.03, .08), (.012, .02)], (o, 0, 0), I, 6)
    for x, z, r, g in ((.18, -.18, .15, 1), (.46, -.02, .10, 1), (.16, -.56, .10, -1), (.68, .04, .055, -1)): T(*[(x + r * (1 - q / 17) * math.cos(g * q * .85), 0, z + r * (1 - q / 17) * math.sin(g * q * .85)) for q in range(14)], r=.010, n=3)
    T((o, 0, .1), (o, 0, -.16), r=.012); strip(m, sq(.17, -1.02), sq(.30, -.42), 'lampglass'); ball(m, (o, 0, -.62), (.05, .05, .075), 'opal', 8, 6); T((o, 0, -.98), (o, 0, -.70), r=.010); [T(p, q, r=.013) for p, q in zip(sq(.17, -1.02)[:4], sq(.30, -.42))]
    for r0, z0, r1, z1 in ((.12, -1.05, .19, -1.02), (.19, -1.02, .175, -.99), (.30, -.44, .335, -.41), (.335, -.41, .12, -.22), (.12, -.22, .13, -.17), (.13, -.17, .05, -.12)): strip(m, sq(r0, z0), sq(r1, z1), I)
    return m
def hang(b, make, y, z, turn=0., o=0.):
    """Hang a shared lantern on the wall: every one is a copy of the same mesh."""
    b.inst.append((make(), make.__name__, y, z, o, turn))
def flowers(m, y0, y1, z0, z1, o0, o1, n, fall=.5, leaf=.32, red=.75):
    """A loose hedge of painted sprays (west_tex.sprig), n of them; fall: how far the outer ones hang down over the edge; red: share of flowering ones, below 0 evergreens only."""
    r = random.Random(f'{y0} {z0} {n}'); k = lambda y: .55 + .30 * math.sin(y * 2.9) + .25 * math.sin(y * 6.7 + 1)      # it grows in clumps
    for _ in range(n):
        y = r.uniform(y0, y1); u = r.random() ** .7; t = r.betavariate(1.4, 1.6)
        if r.random() > k(y) + .45: continue
        z = z0 + (z1 - z0) * t * min(1, .45 + k(y)) - fall * u * (1 - t) * k(y); o = o0 + (o1 - o0) * u; i = 3 if red < 0 else r.choice((0, 0, 1)) if r.random() < red else 2; e = r.uniform(.8, 1.2) * leaf / 2; w = r.uniform(-.8, .8); s = r.uniform(-.7, .7); lean = r.uniform(-.1, .5)
        a = np.array([math.sin(s), math.cos(s) * math.cos(w), math.sin(w)]) * e; d = np.array([-lean, -math.sin(w), math.cos(w)]); d *= e / np.linalg.norm(d); q = np.array([o, y, z]); g = r.uniform(.80, 1.30) * (.60 + .40 * u); x, v = (i % 2) / 2, (i // 2) / 2; m.add([tuple(q - a - d), tuple(q + a - d), tuple(q + a + d), tuple(q - a + d)], [[0, 1, 2, 3]], 'sprig', False, (g, g, g), [(x + .005, v + .005), (x + .495, v + .005), (x + .495, v + .495), (x + .005, v + .495)])
def flower_box(m, y, z, w, r):
    a = w / 2; [tube(m, [(.05, y - a, z + h), (.24, y - a, z + h), (.24, y + a, z + h), (.05, y + a, z + h)], .008, 'iron', 4) for h in (0, .20)]; [tube(m, [(.24, y + t * a, z), (.24, y + t * a, z + .2)], .006, 'iron', 3) for t in (-.6, -.2, .2, .6)]; box(m, .06, .22, y - a + .05, y + a - .05, z + .01, z + .15, 'matte', 0, True, (.20, .085, .045))

FLAT = ('blade', 'case', 'fairground', 'letters', 'panel', 'band', 'disc', 'column', 'brick', 'canopy', 'marquee', 'surround', 'pilaster', 'window')      # entries of a shop front that need no hole in the wall
def corner_ends(b, h):
    """How far the main front's mouldings run past the wall, to meet those of a side front in the corner."""
    return ('S' in h['hip'], 'N' in h['hip']) if 'side' not in b.key else (False, False)
def ac_unit(m, y, z, o=.12):
    """The kit's air conditioner with a round fan instead of its 14-sided one."""
    box(m, o, o + .3, y - .42, y + .42, z, z + .58, 'grey', .012, True); ring = lambda r, n=28: [(y - .12 + r * math.cos(w), z + .29 + r * math.sin(w)) for w in np.arange(n) * math.tau / n]
    for r in (.24, .15, .06): q = [(o + .305, *p) for p in ring(r)]; tube(m, q + q[:1], .005, 'iron', 3)
    prism(m, ring(.235), o + .3, o + .302, 'rubber'); [box(m, 0, o + .3, y + s - .015, y + s + .015, z - .04, z, 'grey') for s in (-.3, .3)]
def ground_floor(b, h, front):
    """Stone street level by the kit's cladding: piers between the openings, a band above, plinth, dirt at the foot; its painted sheet is st_<key>. front: holes' common top, stone colours, courses."""
    k = b.key; f = dict(dict(rgb='cfc8ba', foot='aea697', rows=(1.45, 2.75), upper=(), step=1.6, plinth=.40, seed=1, w=2048, o=.04, bond=False, proud=.022), **front); o, sp, rgb = f['o'], f['sp'], f['rgb']; S, N = corner_ends(b, h); y0, y1 = b.y0 - S * (o - .004), b.y1 + N * (o - .004)
    H = sorted((*s['y'], G, sp) for s in f['shops'] if s['kind'] not in FLAT); fronts.street(k, y0, y1, f['w'], rgb, f['seed']); fronts.STREET[k].h = f.get('h', 1024); m = Mesh(); fronts.clad(m, k, y0, y1, H, sp, f['rows'], f['upper'], o, rgb, f['step'], f['plinth'], f['foot'], .009 if k in ('T', 'P', 'A', 'B', 'C', 'D', 'E', 'F', 'G1', 'G2') else 0, f['proud'], f['bond'])      # no chamfers off the square: the viewer's shadow map ends there and every edge that faces up would shine
    for s in f['shops']:
        if s['kind'] in FLAT: continue
        (a, c), t, d, arch = s['y'], s.get('top', sp), s.get('sill', G), s.get('arch', 0); hi = arc(a, c, t - arch, arch, 24) if arch else [(a, t), (c, t)]; q = [(a, d), (c, d)] + hi[::-1]; fronts.reveal(m, q[::-1], o - .058, -.34, tint=(.80, .78, .74))      # starts behind the facing stones, whose own sides show in front
        if t < sp and not arch: fronts.stone(m, k, a, c, t, sp, o, rgb)
        if arch: poly = hi + [(c, sp), (a, sp)]; prism(m, poly, -.06, o, 'facade_st_' + k, .009); fronts.STREET[k].ops.append(('stone', poly, rgb))
        if d > G: fronts.stone(m, k, a, c, G, d, o, f['foot']); fronts.STREET[k].ops += [('rise', a, c, G, .15, .45), ('drip', a, c, d, .6, .5)]
        fronts.STREET[k].ops += [('rise', a - .1, c + .1, t, .30, .25)]      # fades upwards: with 'soot' its upper edge drew a straight line across the lintels
    fronts.STREET[k].ops[:] = [(*q[:5], q[5] * .45) if q[0] == 'rise' else q for q in fronts.STREET[k].ops]      # the kit's foot dirt is too hard on this pale stone
    fronts.STREET[k].ops += [('stone', z, c_) if len(z) == 4 else z for z, c_ in f.get('patches', [])] + f.get('ops', [])
    box(m, -.05, o + .015, y0, y1, BASE, G + .004, 'stone', tint=(.62, .60, .56)); return m
