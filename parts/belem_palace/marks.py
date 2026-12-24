# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything that stands here, one maker each: maker(m, fine). Heights: STUDY.md and the laser. WALLS (ax, ay, bx, by, z0, z1) and POSTS (x, y, r, z0, z1) stop the visitor.
Plain code; what the specialists deliver replaces the stand-ins (roofs, ovals, urns, benches, trees, posts)."""
import json, math, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
import floors as F
sys.path.append(str(F.HERE.parent / 'carved')); import belem as CB      # rings and urns of the carved stone team
sys.path.append(str(F.HERE.parent / 'windows')); from shutters import shutters      # white double doors of the windows team
import shape
from shape import *
WALLS, POSTS, SPOTS = [], [], {}; S = F.S      # SPOTS: places for the specialists' pieces -> data/spots.json
def stop(l, z0, z1, closed=False):
    l = [*l, l[0]] if closed else l; WALLS.extend([round(float(v), 2) for v in (*a[:2], *b[:2], z0, z1)] for a, b in zip(l, l[1:]) if math.dist(a[:2], b[:2]) > .05)
def body(m, q, z0, z1, *a, **k): stop(q, z0, z1, True); shape.body(m, q, z0, z1, *a, **k)      # every building stops the visitor
def gz(x, y, top=1e9): h = F.height(x, y, top); return h[0] if h else F.city(x, y)
def statue(m, file, x, y, z, turn, mat='statue', prefix='', s=1.):
    d = np.load(P / f'statues/cache/{file}.npz'); c, w = math.cos(turn), math.sin(turn); R = np.array([[c, w, 0], [-w, c, 0], [0, 0, 1]]); m.tris(mat, (d[prefix + 'v'] @ R*s + (x, y, z))[d[prefix + 'f']], d[prefix + 'col'][d[prefix + 'f']], nor=(d[prefix + 'n'] @ R)[d[prefix + 'f']])
# ---- 1 the monument
MX, MY = -5619.3, -166.3; TURN = math.radians(-2)      # Albuquerque looks south to the river
def monument(m, fine):
    g = -6.2; c, s = math.cos(TURN), math.sin(TURN); at = lambda pts: [(MX + x*c - y*s, MY + x*s + y*c) for x, y in pts]
    def cross(a, b): return [(-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b)]      # a: half width over the four pedestals, b: half width of one
    def sq(a, cut=0): return [(-a, -a + cut), (-a + cut, -a), (a - cut, -a), (a, -a + cut), (a, a - cut), (a - cut, a), (-a + cut, a), (-a, a - cut)] if cut else [(-a, -a), (a, -a), (a, a), (-a, a)]
    lay = lambda ring, z0, z1, col=LIOZ, mat='lioz': m.prism(mat, at(ring), z0, z1, col)
    for i, a in enumerate((7., 6.4, 5.6)): lay(sq(a, 1.8), g - .4, g + .27*(i + 1), (.74, .71, .63))
    stop(at(sq(5.6, 1.8)), g - .4, g + 4, True); base = g + .8
    lay(cross(4.3, 1.5), base, -4.55); lay(sq(3.5), base, -4.55)
    for z0, z1, o in ((-4.55, -4.2, .12), (-4.2, -3.95, 0), (-3.95, -3.65, .1)): lay(cross(4.15 + o, 1.35 + o), z0, z1); lay(sq(3.3 + o), z0, z1)
    lay(cross(3.95, 1.05), -3.65, -2.2); lay(cross(4.05, 1.15), -2.2, -2.1); lay(sq(2.75), -3.65, -2.1)
    deck = Polygon(sq(3.0)).difference(shapely.union_all([box(1.8, -1.1, 9, 1.1), box(-9, -1.1, -1.8, 1.1), box(-1.1, 1.8, 1.1, 9), box(-1.1, -9, 1.1, -1.8)])); lay(list(deck.exterior.coords)[:-1], -2.1, -1.65)
    n = 24 if fine else 8; bell = [(2.3, -1.65), (2.3, -1.3), (2.05, -1.2), (2.12, -.95), (2.0, -.8), (1.9, -.4), (1.95, .1), (1.75, .75), (2.0, .85), (2.2, 1.05), (2.25, 1.35), (1.7, 1.4), (1.62, 1.8), (1.45, 1.95), (1.4, 2.7), (1.2, 2.85), (1.12, 3.4), (.82, 3.5), (.82, 9.0), (1.0, 9.1), (1.02, 9.35), (.84, 9.5), (.84, 10.4), (1.05, 10.7), (1.1, 11.2), (1.2, 11.5), (1.15, 11.8), (0, 11.8)]; lathe(m, 'lioz', bell, (MX, MY, 0), n, LIOZ)
    for k in range(4):      # twisted shafts at the corners
        a = TURN + math.pi/4 + k*math.pi/2; p = np.array((MX + .8*math.cos(a), MY + .8*math.sin(a)))
        if not fine: beam(m, 'lioz', (*p, 3.4), (*p, 10.4), .2, LIOZ, 4); continue
        z = np.linspace(3.4, 10.4, 57); w = z*4.2; q = np.array([[(p[0] + (.17 + .05*math.cos(2*(t - v)))*math.cos(t), p[1] + (.17 + .05*math.cos(2*(t - v)))*math.sin(t), h) for t in np.arange(11)*math.tau/10] for h, v in zip(z, w)]); A, B, C, D = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; m.tris('lioz', np.concatenate([np.stack([A, B, C], 2).reshape(-1, 3, 3), np.stack([A, C, D], 2).reshape(-1, 3, 3)]), LIOZ)
    far = '' if fine else '_far'; statue(m, 'albuquerque' + far, MX, MY, 11.8, TURN - math.pi/2, 'bronze')
    for name, a in (('belem_banner', -90), ('belem_banner', 0), ('belem_shield', 90), ('belem_shield', 180)): t = TURN + math.radians(a); statue(m, name + far, MX + 1.85*math.cos(t), MY + 1.85*math.sin(t), -2.1, t)
# ---- 3 the garden wall with the fountain bay
A0, A1, B0, B1 = (-5658.0, -71.4), (-5614.6, -78.5), (-5607.4, -80.2), (-5567.4, -90.2)
def wall(m, a, b, z1, mat, col, thick_=.45, foot=-.4, seg=6., cope=True, solid=True):
    """Garden or retaining wall from a to b, its foot in the ground, top level at z1 (or two heights)."""
    L = math.dist(a, b); n = max(1, round(L/seg)); a, b = np.array(a, float), np.array(b, float); d = (b - a)/L; o = np.array((d[1], -d[0]))*thick_/2; h = (lambda t: z1) if np.isscalar(z1) else (lambda t: z1[0] + (z1[1] - z1[0])*t)
    for i in range(n):
        t0, t1 = i/n, (i + 1)/n; p, q = a + (b - a)*t0, a + (b - a)*t1; lo = min(gz(*(p + o*3), h(t0) - .1), gz(*(q + o*3), h(t1) - .1), gz(*(p - o*3), h(t0) - .1), gz(*(q - o*3), h(t1) - .1)) + foot
        for s in (1, -1): u, v = (p, q) if s > 0 else (q, p); hu, hv = (h(t0), h(t1)) if s > 0 else (h(t1), h(t0)); m.quad(mat, (*(u + o*s), lo), (*(v + o*s), lo), (*(v + o*s), hv), (*(u + o*s), hu), col)
        k = 1.35 if cope else 1; m.quad('lioz' if cope else mat, (*(p + o*k), h(t0)), (*(q + o*k), h(t1)), (*(q - o*k), h(t1)), (*(p - o*k), h(t0)), LIOZ if cope else col)
        if cope and not m.light: [m.quad('lioz', (*(u + o*s*k), hu - .14), (*(v + o*s*k), hv - .14), (*(v + o*s*k), hv), (*(u + o*s*k), hu), LIOZ) for s in (1, -1) for u, v, hu, hv in ([(p, q, h(t0), h(t1))] if s > 0 else [(q, p, h(t1), h(t0))])]
        if solid: stop([p, q], lo, max(h(t0), h(t1)) + 1)
    m.quad(mat, (*(a - o), lo), (*(a + o), lo), (*(a + o), h(0)), (*(a - o), h(0)), col); m.quad(mat, (*(b + o), lo), (*(b - o), lo), (*(b - o), h(1)), (*(b + o), h(1)), col)
def pier(m, x, y, z0, z1, w, col=LIOZ, mat='lioz', turn=0.):
    c, s = math.cos(turn)*w/2, math.sin(turn)*w/2; m.prism(mat, [(x - c + s, y - s - c), (x + c + s, y + s - c), (x + c - s, y + s + c), (x - c - s, y - s + c)], z0, z1, col)
def urn(m, x, y, z, s=1.): lathe(m, 'lioz', [(.16*s, 0), (.1*s, .16*s), (.3*s, .42*s), (.42*s, .7*s), (.44*s, .82*s), (.36*s, .84*s), (0, .8*s)], (x, y, z), 10 if not m.light else 5, (.70, .67, .58))
def hedge(m, l, z, h, w, col=GREEN, mat='hedge'):
    for a, b in zip(l, l[1:]):
        if math.dist(a, b) > .1: g = thick([a, b], w); m.prism(mat, list(g.exterior.coords)[:-1], z(*a) - .1 if callable(z) else z, (max(z(*a), z(*b)) if callable(z) else z) + h, col)
def gardenwall(m, fine):
    SPOTS.pop('oranges', 0)
    for a, b in ((A0, A1), (B0, B1)):
        wall(m, a, b, -2.5, 'gardenwall', PINK); L = math.dist(a, b); n = round(L/5.5); t = math.atan2(b[1] - a[1], b[0] - a[0]); ps = [np.array(a) + (np.subtract(b, a))*i/n for i in range(n + 1)]
        for p in ps: pier(m, *p, gz(*(p + (0, -1.5)), -4) - .3, -1.55, .8, turn=t); pier(m, *p, -1.55, -1.42, .95, turn=t); urn(m, *p, -1.42, 1.05)
        for p, q in zip(ps, ps[1:]): fence(m, p, q, -2.5, .85)
    for a, b in (((-5657.4, -67.1), (-5613.8, -73)), ((-5606, -74.2), (-5562.1, -80.2))):
        wall(m, a, b, 2.5, 'gardenwall', PINK, seg=9); d = np.subtract(b, a)/math.dist(a, b); o = np.array((d[1], -d[0])); l = [tuple(np.array(a) + d*s + o*1.25) for s in np.linspace(.6, math.dist(a, b) - .6, 30 if fine else 5)]
        r = np.random.default_rng(3)      # tall orange bushes against the upper wall
        for p, q in zip(l, l[1:]) if not fine else (): h = r.uniform(3.6, 4.7); hedge(m, [p, q], -2.5, h, r.uniform(1.5, 2.1), np.array(GREEN)*r.uniform(.75, 1.25))
        if fine: SPOTS.setdefault('oranges', []).extend([round(x + r.uniform(-.3, .3), 2), round(y, 2), -4.0, round(r.uniform(0, 6.28), 2), round(r.uniform(1.45, 1.75), 2)] for x, y in (l[0] + np.subtract(l[-1], l[0])*k/17 for k in range(18))); [beam(m, 'plain', (x, y, -2.6), (x, y, -4. + 2.6*s), .09, (.15, .105, .08), 5) for x, y, _, _, s in SPOTS['oranges'][-18:]]; k = [tuple(np.array(a) + d*s + o*3.7) for s in np.linspace(.6, math.dist(a, b) - .6, 12)]; hedge(m, k, -2.5, .85, .6, np.array(GREEN)*1.1)      # one dense row, a low hedge at the railing (photos 13, 25)
    wall(m, B1, (-5561.9, -91.5), -2.5, 'gardenwall', PINK); wall(m, (-5652.1, -15.2), (-5662.8, -66.1), 2.6, 'gardenwall', PINK); wall(m, (-5553.9, -24.8), (-5560.4, -81), 2.6, 'gardenwall', PINK); wall(m, (-5638.6, -16.8), (-5652.1, -15.2), 2.9, 'gardenwall', PINK)
def bay(m, fine):
    q = [A1, B0, (-5606, -74.2), (-5613.8, -73)]; f = Front(m, *q[:2]); c = f.L/2; g = gz(*f.at(c, 0, 1)[:2]) ; L = f.L
    niche = arch(c - 1., c + 1., g + .02, g + 2.75, 1.); f.wall('gardenwall', g - .4, -2.65, [niche], PINK, deep=.9, pane='lioz', glass=(.62, .58, .5)); f.surround('lioz', niche, .42, .1, LIOZ)
    f.box('lioz', c - .85, c + .85, g, g + .75, -.88, -.1, LIOZ); f.box('water', c - .7, c + .7, g + .7, g + .76, -.8, -.18)
    for s in (-1, 1): f.box('lioz', c + s*2.35 - .6, c + s*2.35 + .6, g + 1.85, g + 2.6, 0, .06, LIOZ); f.box('plain', c + s*2.35 - .48, c + s*2.35 + .48, g + 1.96, g + 2.49, .06, .07, (.5, .5, .49))
    f.box('lioz', -.35, L + .35, -2.75, -2.5, -.1, .35, LIOZ); a, b = f.at(-.3, 0, .28)[:2], f.at(L + .3, 0, .28)[:2]; fence(m, a, b, -2.5, .95)
    doors = [arch(c + s*1.18 - .66, c + s*1.18 + .66, -2.48, -.3, 0) for s in (-1, 1)]; f.wall('gardenwall', -2.65, 1.5, doors, PINK, deep=.12, pane='white', glass=(1, 1, 1)); [f.surround('lioz', d, .22, .07, LIOZ) for d in doors]; [shutters(f, c + s*1.18 - .66, c + s*1.18 + .66, -2.48, -.3) for s in (-1, 1) if fine]
    for s in (0, L - .75): f.box('lioz', s, s + .75, g - .3, 1.5, 0, .12, LIOZ)
    f.box('lioz', -.15, L + .15, 1.3, 1.55, -.1, .25, LIOZ)
    for i in (1, 2, 3): Front(m, q[i], q[(i + 1) % 4]).wall('gardenwall', g - .4, 1.5, (), PINK)
    m.flat('lioz', Polygon(q), 1.5, (.6, .57, .5))
    ends = [f.at(y, 0, -.4)[:2] for y in (.4, L - .4)]; t = math.atan2(f.d[1], f.d[0])
    for p, k in zip(ends, ('left', 'right')): pier(m, *p, 1.5, 2.45, .62, turn=t); pier(m, *p, 2.45, 2.55, .74, turn=t); statue(m, 'belem_fountain', *p, 2.55, math.atan2(f.o[1], f.o[0]), prefix=k + ('_' if fine else '_far_'))
    fence(m, *ends, 1.5, .85); stop(q[:2], g - .4, 3)
# ---- 2 the palace
def pinnacle(m, x, y, z, h=1.7): pier(m, x, y, z - .2, z + .35, .42); lathe(m, 'lioz', [(.17, .35), (.22, .5), (.1, .7), (0, h)], (x, y, z), 6 if not m.light else 4, LIOZ)
def carved(m, mat, piece, at, col=(1, 1, 1)):
    """A piece of parts/carved on our model; at: its (out, right, up) -> x, y, z."""
    v, t, c = piece.tris(); c = np.asarray(c, float); p = np.array([at(*q) for q in np.asarray(v, float)]); t = np.asarray(t); m.tris(mat, p[t], (c[t] if len(c) == len(v) else c)*col)
AXES = dict(w=(2.8, 6.5), ml=(3.7, 7.05, 10.4), c=(2.47, 5.32, 8.17), mr=(2.2, 5.5, 8.7), e=(2.3, 6.5))      # rings, doors and windows, metres along each front: measured in photos 7, 13, 25 (carved stone team), good to .3
def palace(m, fine):
    g = F.GARDEN_Z; B = [('w', (-5629.9, -17.5), (-5621, -18.2), 20, 12., 16.4), ('ml', (-5620.9, -15.2), (-5608.7, -16.2), 19, 12.9, 15.1), ('c', (-5608.7, -13.7), (-5598.1, -14.6), 17, 15.2, 18.7), ('mr', (-5598.3, -17.2), (-5585.5, -18.2), 20, 12.4, 14.6), ('e', (-5585.7, -21.9), (-5576.6, -22.65), 23, 12.2, 16.4)]
    for a, b, deep, e, r in (((-5638., -15.2), (-5629.9, -15.85), 18, 10.4, 13.6), ((-5576.6, -20.9), (-5570.8, -21.4), 22, 10.8, 14.2)): q = quad(a, b, deep); body(m, q, g - .3, e, 'pinkwall', PINK, [(6.4, 9., 1.24, 0, True), (3.1, 4.7, 1., 0, False)], (0, 1, 3), 3.6)      # the low part beside each end, set back (laser, photos 13, 25)
    for k, a, b, deep, eave, ridge in B:
        q = quad(a, b, deep); out_ = k in 'we'; stop(q, g - .3, eave, True)
        for i in range(4):
            f = Front(m, q[i], q[(i + 1) % 4]); holes, tall = [], []
            if i == 0:
                ys = AXES[k]; zo = 12.7 if k == 'c' else 10.45; o = [oval(y, zo) for y in ys]      # white rings filled with wall plaster, no windows (photos 7, 38, 40)
                for w in o:
                    if fine: b_ = Polygon(w).centroid; carved(m, 'white', CB.ring('point' if k == 'c' else 'square', 1), lambda o_, y_, z_: f.at(b_.x + y_, b_.y + z_, o_))
                    else: f.face('plain', Polygon(w).buffer(.34, 2), .16, (.62, .62, .6))
                if out_: tall = [arch(y - .62, y + .62, 6.4, 9.0, 0) for y in ys]; low = [arch((p[0][0] + p[1][0])/2 - .5, (p[0][0] + p[1][0])/2 + .5, 3.1, 4.7, 0) for p in tall]; holes += tall + low; [f.surround('lioz', h, .2, .07, LIOZ) for h in tall + low]; [rail(m, f, h[0][0] - .35, h[1][0] + .35, 6.35, .45) for h in tall]
                elif k == 'c': sq = [arch(y - .85, y + .85, 10.45, 11.55, 0) for y in ys]; holes += sq; [f.surround('lioz', h, .18, .07, LIOZ) for h in sq]
                if not out_: d = [arch(y - .7, y + .7, 6.25, 8.75, 0) for y in ys]; holes += d; [f.surround('lioz', h, .2, .06, LIOZ) for h in d]
                for h in holes + o if fine else []: b = Polygon(h).bounds; SPOTS.setdefault('ovals' if len(h) > 9 else 'palace_windows', []).append([*np.round(f.at((b[0] + b[2])/2, (b[1] + b[3])/2), 2).tolist(), round(b[2] - b[0], 2), round(b[3] - b[1], 2), round(math.degrees(math.atan2(f.o[1], f.o[0])), 1)])
            f.wall('pinkwall', g - .3, eave, holes, PINK, deep=.04, pane='glass_palace'); f.box('lioz', -.15, f.L + .15, eave - .45, eave, 0, .26, LIOZ)
            for y in (0, f.L - .7): f.box('lioz', y, y + .7, g - .3, eave - .4, 0, .07, LIOZ)
        # roofs of the palace, the wing of 1903 and the riding school: data/roofs.json, drawn by parts/roofs/roofs.js in near.js
        for x, y in q[:2] + (q[2:] if out_ else []): pinnacle(m, x, y, eave + .1)
    x, y = -5603, -7.5; beam(m, 'steel', (x, y, 17.5), (x, y, 25.5), .05, (.7, .7, .7))      # flagpole
    # terrace before the middle: white wall, floor 6.2, balustrade, long white awning
    t = [(-5621, -20.2), (-5585.8, -23.2)]; q = quad(*t, 7.5); stop(q, g - .3, 6.2, True); f = Front(m, *t); c = f.L/2; ho = [arch(c + y - .68, c + y + .68, 3.1, 4.7, 0) for y in (-14.7, -4.7, 4.7, 14.7)]; gate_ = arch(c - 1.3, c + 1.3, g - .3, 5.2, 1.3); [f.surround('lioz', h, .18, .05, LIOZ) for h in ho]; f.surround('lioz', gate_, .2, .05, LIOZ, sill=False); f.wall('pinkwall', g - .3, 6.2, ho, PINK, deep=.04, pane='glass_palace', shape=box(0, g - .3, f.L, 6.2).difference(Polygon(gate_)))
    f.face('plain', Polygon(gate_), -3, (.30, .22, .15)); [m.quad('plain', f.at(*p_, 0), f.at(*q_, 0), f.at(*q_, -3), f.at(*p_, -3), col=(.42, .33, .23)) for p_, q_ in zip(gate_, gate_[1:] + gate_[:1])]      # passage under the terrace
    f.box('lioz', 0, f.L, 5.95, 6.25, 0, .2, LIOZ); m.flat('lioz', Polygon(q), 6.2, (.7, .67, .6)); [Front(m, q[i], q[(i + 1) % 4]).wall('pinkwall', g - .3, 6.2, (), PINK) for i in (1, 3)]
    f.box('lioz', 0, f.L, 7.15, 7.3, -.25, .05, LIOZ)
    for i, y in enumerate(np.linspace(.15, f.L - .15, int(f.L/.32) if fine else 9)): f.box('lioz', y - (.07 if i % 8 or not fine else .2), y + (.07 if i % 8 or not fine else .2), 6.25, 7.15, -.2, 0, LIOZ, ends=fine, under=False)
    a, b = np.array(f.at(.3, 0, -.3)[:2]), np.array(f.at(f.L - .3, 0, -.3)[:2]); n = -f.o*4.; w = (.66, .65, .60); m.quad('plain', (*a, 8.35), (*b, 8.35), (*(b + n), 9.35), (*(a + n), 9.35), w); m.quad('plain', (*a, 8.35), (*(a + n), 9.35), (*(b + n), 9.35), (*b, 8.35), w); f.box('plain', .3, f.L - .3, 8.05, 8.36, -.32, -.28, w)
    for y in np.linspace(.4, f.L - .4, 10): p = f.at(y, 0, -.3)[:2]; beam(m, 'iron', (*p, 6.2), (*p, 8.35), .03)
    # wings round the inner garden, seen from afar only
    for q, e, r in (([(-5635.3, 3.2), (-5616.6, 2.), (-5615.1, 37.1), (-5627.7, 46.2)], 12.6, 15.6), ([(-5628.2, 46.2), (-5615.1, 36.6), (-5598.1, 39.5), (-5602.2, 48.7)], 16.5, 21.1), ([(-5588.8, 1.8), (-5568.9, .2), (-5567.2, 16.4), (-5584.6, 17.7)], 9.8, 12.6)): body(m, q, 0, e, 'pinkwall', PINK, [(6.6, 9., 1.1, 0, False)] + [(11.4, 13.8, 1.1, 0, False)]*(e > 15), (0, 1, 2, 3), 3.6)      # the northern one is the high one: laser, eave about 16.5, ridge 21.1
    # wing of 1903
    q = [(-5568.4, 6), (-5526.1, .4), (-5524.3, 14.2), (-5566.9, 18.2)]; body(m, q, -1.8, 12.6, 'pinkwall', PINK, [(.2, 2.4, 1.2, .25, False), (4.2, 7., 1.2, 0, True), (8.6, 11.2, 1.2, 0, False)], (0, 1, 2), 3.4)
    for x, y, h in ((-5629, -6, 17.6), (-5613, -4, 16), (-5590, -6, 15.6), (-5575, -9, 17.6), (-5548, 10, 17)): pier(m, x, y, h - 3, h, .9, PINK, 'pinkwall'); pier(m, x, y, h, h + .15, 1.1)
    q = [(-5641.6, 57.6), (-5629, 56.6), (-5628.5, 63.4), (-5637.6, 73.4)], [(-5671.1, 59.8), (-5657.6, 61), (-5656.8, 72.1), (-5665, 73)]
    for r in q: body(m, r, 5, 11.4, 'pinkwall', PINK, [(6., 9., 1.2, .4, False)], (0,), 3.6); hip(m, r, 11.4, 13)      # pavilions of the cascade garden
# ---- 8 the riding school
def riding(m, fine):
    a, b = (-5561.9, -91.5), (-5518.9, -95.8); q = [a, b, (-5517.7, -85.6), (-5560.7, -81.3)]; f = Front(m, a, b); L, c = f.L, f.L/2; g = min(gz(*f.at(y, 0, 1)[:2]) for y in (1, c, L - 1)); e = 2.9; z1 = g + 4.55
    side = [y for y in (2.6, 6.6, 10.6) for y in (y, L - y)]; mid = [c - 4.7, c, c + 4.7]
    low = [arch(y - .75, y + .75, g + 1.1, g + 3.2, .28) for y in side]; gates = [arch(y - 1.25, y + 1.25, g + .35, g + 3.7, 1.) for y in mid]; up_ = [arch(y - .75, y + .75, z1 + .55, z1 + 2.95, 0) for y in side + mid]
    f.wall('lioz', g - .5, z1, low + gates, (.78, .72, .61), deep=.3); f.wall('pinkwall', z1, e, up_, PINK, deep=.2)
    f.box('lioz', c - 7.6, c + 7.6, z1, e - .3, 0, .05, (.78, .72, .61)) if not fine else None
    for h in low + up_: f.surround('lioz', h, .24, .08, LIOZ)
    if fine:
        ring = box(c - 7.6, z1, c + 7.6, e - .3).difference(shapely.union_all([Polygon(h).buffer(.24, join_style='mitre') for h in up_])); f.face('lioz', ring, .05, (.78, .72, .61))
    for y in (0, L - 1.1): f.box('lioz', y, y + 1.1, g - .5, e, 0, .1, (.74, .68, .57))
    for y in side: rail(m, f, y - 1.2, y + 1.2, z1 + .5, .5)
    f.box('lioz', -.2, L + .2, z1 - .3, z1 + .02, 0, .16, LIOZ); f.box('lioz', -.3, L + .3, e - .35, e, 0, .35, LIOZ)
    for y in (c - 7.1, c - 6.3, c - 2.75, c - 1.95, c + 1.95, c + 2.75, c + 6.3, c + 7.1): p = f.at(y, 0, 1.25)[:2]; h = gz(*p); lathe(m, 'lioz', [(.36, 0), (.36, .8), (.24, .85), (.21, 3.35), (.3, 3.5), (.3, 3.75)], (*p, h), 10 if fine else 5, LIOZ); POSTS.append([*np.round(p, 2).tolist(), .3, round(h - .3, 2), round(h + 3, 2)])
    f.box('lioz', c - 7.6, c + 7.6, g + 3.7, z1 + .1, 0, 1.6, LIOZ); f.box('lioz', c - 7.5, c + 7.5, z1 + .85, z1 + 1., 1.25, 1.55, LIOZ)
    for i, y in enumerate(np.linspace(c - 7.35, c + 7.35, 60 if fine else 9)): w = .055 if i % 10 or not fine else .25; f.box('lioz', y - w, y + w, z1 + .1, z1 + .85, 1.3, 1.5, LIOZ, under=False)
    for y in mid: f.box('darkbox', y - 1.25, y + 1.25, g + .3, g + 3.7, -.29, -.2, (.02, .05, .035))
    body(m, [q[1], q[2], q[3], q[0]], g - .5, e, 'pinkwall', PINK, [(z1 + .55, z1 + 2.95, 1.4, 0, True), (g + 1.5, g + 3.6, 1.4, .28, False)], (0,), 4.8, without=(3,), paint=False)
    k = [(-5528.3, -84.6), (-5522.0, -25.8), (-5542.9, -23.6), (-5549.5, -82.2)]; body(m, k, -5.5, 4.6, 'pinkwall', PINK)
    d = [(-5517.7, -85.6), (-5510.5, -22.9), (-5522.0, -21.6), (-5529.2, -84.4)]; body(m, d, -5.6, 3.3, 'pinkwall', PINK, [(.3, 2.3, 1.3, 0, True)], (0,), 5.2)
    stop([a, b, (-5510.5, -22.9)], -7, 6); stop([a, B1], -7, 4)
# ---- 9 the gate, the Presidency museum, walls of the closed grounds
def gate(m, fine):
    q = [(-5684.3, -63.8), (-5672.7, -67.7), (-5669.2, -51), (-5679.3, -47.8)]; body(m, q, -7.2, 2.7, 'pinkwall', PINK, [(-1.6, .8, 1., 0, True)], (0, 1), 3.4, frame=(1, .98, .95)); hip(m, q, 2.7, 7.2); f = Front(m, q[0], q[1]); f.box('lioz', 0, f.L, -7, -5.2, 0, .06, (.7, .7, .68)); g = gz(*f.at(f.L/2, 0, 1)[:2])
    for y in (2.4, 6.1, 9.8): f.box('lioz', y - .75, y + .75, g, g + 3.5, .05, .12, (.72, .72, .7)); f.box('darkbox', y - .5, y + .5, g, g + 2.4, .12, .14, (.03, .03, .03)); f.box('shopglass', y - .5, y + .5, g + 2.5, g + 3.3, .12, .14)
    q = [(-5663.8, -70.5), (-5658, -71.4), (-5657.4, -67.1), (-5662.8, -66.1)]; body(m, q, -6.7, .8, 'pinkwall', PINK, [(-3.2, -1.4, .9, 0, False)], (3,), 3., frame=(1, .98, .95)); m.flat('rooftile', Polygon(q).buffer(.25, join_style='mitre'), .82, TILE); pier(m, -5663.1, -70.0, -6.7, 1.7, 1.5, PAINT, 'whitewall', -.16); pier(m, -5663.1, -70.0, 1.7, 2.05, 1.85, PAINT, 'whitewall', -.16)      # white pillar beside the gate (photos 11, 30)
    ps = [(-5672.4, -67.8), (-5670.9, -68.35), (-5666.5, -69.6), (-5664.0, -70.4)]
    for x, y in ps[1:3]: h = gz(x, y - .6); pier(m, x, y, h - .4, h + .8, .85, turn=-.27); pier(m, x, y, h + .8, h + 3.4, .62, turn=-.27); pier(m, x, y, h + 3.4, h + 3.6, .95, turn=-.27); lathe(m, 'iron', [(.05, 0), (.08, .25), (.22, .5), (.26, 1.), (.1, 1.2), (0, 1.4)], (x, y, h + 3.6), 6); POSTS.append([x, y, .45, round(h - .3, 2), round(h + 3, 2)])
    for a, b in zip(ps, ps[1:]):
        fence(m, a, b, (gz(*a), gz(*b)), 2.7, .13); stop([a, b], -8, -2)
    for x, y in ((-5672.2, -69.9), (-5666.3, -71.4)):      # sentry boxes, empty
        h = gz(x, y); g_ = (.012, .075, .045); d = np.array((math.cos(-.2), math.sin(-.2))); o = np.array((d[1], -d[0])); c = np.array((x, y)); f = Front(m, tuple(c - d*.55 + o*.55), tuple(c + d*.55 + o*.55)); bx = lambda *k: f.box('darkbox', *k, g_)
        if not fine: pier(m, x, y, h, h + 2.3, 1.05, g_, 'darkbox', -.2)
        else:      # open in front, a window in each side, an awning on two poles (photos 11, 30)
            for y0 in (0, 1.02): bx(y0, y0 + .08, h, h + 1.25, -1.1, 0); bx(y0, y0 + .08, h + 1.75, h + 2.3, -1.1, 0); bx(y0, y0 + .08, h + 1.25, h + 1.75, -1.1, -.75); bx(y0, y0 + .08, h + 1.25, h + 1.75, -.35, 0)
            bx(.08, 1.02, h, h + 2.3, -1.1, -1.04); bx(.08, 1.02, h + 2.05, h + 2.3, -.08, 0); b = [f.at(*p) for p in ((0, h, -1.1), (1.1, h, -1.1), (1.1, h + 2.3, -1.1), (0, h + 2.3, -1.1))]; m.quad('darkbox', *b[::-1], col=g_)
            a = [f.at(*p) for p in ((-.12, h + 2.0, 1.15), (1.22, h + 2.0, 1.15), (1.22, h + 2.3, 0), (-.12, h + 2.3, 0))]; v = [f.at(*p) for p in ((-.12, h + 1.82, 1.15), (1.22, h + 1.82, 1.15))]
            for q in (a, a[::-1], [v[0], v[1], a[1], a[0]], [a[0], a[1], v[1], v[0]]): m.quad('darkbox', *q, col=(.015, .10, .06))
            for y0 in (-.1, 1.2): beam(m, 'darkbox', f.at(y0, h + .75, .02), f.at(y0, h + 2.05, 1.2), .02, g_)
        hip(m, [(x - .75, y - .85), (x + .75, y - .85), (x + .75, y + .7), (x - .75, y + .7)], h + 2.3, h + 2.75, .12, g_, 'darkbox', soffit=g_); POSTS.append([x, y, .7, round(h - .3, 2), round(h + 3, 2)])
    for q, z0, e, r in (([(-5718.7, -35.3), (-5696, -42.5), (-5692.5, -30.4), (-5718.6, -21.8)], -7.6, 3.8, 5.6), ([(-5710.1, -18.3), (-5710, 3.5), (-5718.4, 3.2), (-5718.6, -17.6)], -6.5, 6.2, 8.), ([(-5706, -1.9), (-5680, -6.2), (-5678.8, 1.9), (-5705.1, 5.2)], -4., 6.3, 8.2), ([(-5701.5, 8.4), (-5679.6, 6.7), (-5679.2, 11.3), (-5701.5, 13.2)], 1., 5.2, 6.8), ([(-5548, -24.2), (-5528.7, -25.8), (-5528.6, -19.8), (-5547.4, -17.7)], -2.8, 2.9, 3.7)): body(m, q, z0, e, 'pinkwall', PINK, [(e - 3., e - 1.1, 1., 0, False)], (0, 1, 2, 3), 3.6); hip(m, q, e, r)
    for r, z0, e in ((S['r15482569']['rings'][1], -6.5, 7.), ([(-5718.4, 7.1), (-5710, 5.2), (-5705, 5.2), (-5704.7, 10.2), (-5718.3, 15.7)], -4.5, 5.8)):      # the L-shaped house of the Presidency museum, and the piece behind the yard
        g = shapely.orient_polygons(Polygon(r).buffer(0)); body(m, list(g.exterior.coords)[:-1], z0, e, 'pinkwall', PINK, [(e - 3., e - 1.1, 1., 0, False)], range(12), 3.6, corner=0); m.flat('rooftile', g, e, TILE)
    q = [(-5514.2, 20.4), (-5508.8, -9.7), (-5504.5, 24.5), (-5517.8, 25.5)]; m.prism('pinkwall', [(-5511.4, -9.3), (-5508.8, -9.7), (-5504.5, 24.5), (-5517.8, 25.5), (-5523.3, 26.2), (-5524, 21.3), (-5511.6, 19.4)], -3.2, 2.2, PINK, topmat='rooftile', topcol=TILE)
    wall(m, (-5510.5, -22.9), (-5509.7, -16.2), 3., 'pinkwall', PINK); a, b = (-5509.7, -16.2), (-5508.8, -9.9); fence(m, a, b, (gz(*a), gz(*b)), 2.9, .13); [pier(m, *p, gz(*p) - .4, 2.2, .8) for p in (a, b)]
    stop([(-5510.5, -22.9), (-5508.8, -9.7), (-5504.5, 24.5)], -6, 6)
    N = [(-5504.5, 24.5), (-5524, 26.2), (-5531.2, 27.4), (-5534.3, 55.6), (-5552.4, 62.4), (-5553, 93.3), (-5619, 101.4), (-5621, 107.5), (-5675.8, 71.4), (-5716.4, 32), (-5729, 20.4), (-5718.3, 15.7)]      # wall of the palace grounds, north and west
    for a, b in zip(N, N[1:]): z = max(gz(*a, 7), gz(*b, 7)) + 2.6; wall(m, a, b, z, 'whitewall', WHITE, .4, seg=8)
    stop([(-5718.3, 15.7), (-5718.6, -46)], -9, 9)
# ---- 4 the new museum, 7 its annex with the folded ramp
import plan_pillars as PP
def museum(m, fine):
    q = [PP.pavilion(u, v) for u, v in ((0, 0), (126, 0), (126, 48), (0, 48))]; z0, z1 = -1.9, 10.1; f = [Front(m, q[i], q[(i + 1) % 4]) for i in range(4)]
    for i, w in enumerate(f):
        slot = [box(4, 1.6, w.L - 9, 2.3)] if i == 1 else []; w.face('museum', box(0, z0, w.L, z1).difference(shapely.union_all(slot)), 0, WHITE); [w.face('shopglass_hall', s, -.05) for s in slot]
        if fine: [w.box('museum', y - .02, y + .02, z0, z1, 0, .012, (.25, .24, .2), ends=False, under=False) for y in np.arange(6, w.L - 1, 6)]
        w.box('concrete', 0, w.L, z0 - .02, z0 + .55, -.5, .03, (.42, .41, .39))
    m.flat('concrete', Polygon(q), z0, (.20, .20, .20), False); m.flat('plain', Polygon(q), z1, (.55, .55, .54)); roof = [PP.pavilion(u, v) for u, v in ((3, 19), (123, 19), (123, 29), (3, 29))]; m.prism('plain', roof, z1, z1 + .6, (.30, .32, .34))
    if fine:      # deep beams under the box
        for v in (12, 18, 24, 30, 36): a, b = PP.pavilion(.5, v), PP.pavilion(125.5, v); m.prism('concrete', list(thick([a, b], .5).exterior.coords)[:-1], z0 - .35, z0, (.24, .24, .24), bottom=True)
    for x, y in PP.PILLARS: h = gz(x, y, -4); lathe(m, 'concrete', [(.9, -.3), (.9, z0 - h - .45), (.55, z0 - h - .45), (.55, z0 - h)], (x, y, h), 20 if fine else 8, (.72, .70, .66)); POSTS.append([round(x, 2), round(y, 2), .95, round(h - .4, 2), z0])
    def block(u0, u1, v0, v1): return [PP.pavilion(u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    d = block(54, 118, 14, 33); g = min(gz(*p, -4) for p in d); m.prism('darkbox', d, g - .3, z0 - .3, (.14, .016, .014), top=False); stop(d, g - .3, z0, True)      # dark red closed block
    h = block(24, 50, 13, 35); g = min(gz(*p, -4) for p in h)      # glass entrance hall: one bare pane per bay, the hall behind is drawn by glaze(room: 'hall') once parts/windows has it
    for i in range(4):
        w = Front(m, h[i], h[(i + 1) % 4]); n = round(w.L/2.6); s = w.L/n; [w.face('shopglass_hall', box(k*s + .11, g + .1, (k + 1)*s - .11, z0 - .3), 0) for k in range(n)]
        for k in range(n + 1): w.box('steel', k*s - .12, k*s + .12, g - .2, z0 - .3, -.06, .01, (.25, .26, .27)); w.box('steel', k*s - .04, k*s + .04, g - .2, z0 - .3, 0, .07, (.25, .26, .27))
        w.box('concrete', 0, w.L, g - .3, g + .12, -.1, .08, (.5, .49, .46))
    stop(h, g - .3, z0, True)
    # white boxed stair on the south side, climbing to the west
    a, b = np.array((-5490.6, -239.6)), np.array((-5423.1, -250.1)); lo, hi = (lambda t: 4.6 - 6.4*t), (lambda t: 8.6 - 6.4*t)
    p = lambda t, s, z: (float(a[0] + (b - a)[0]*t + IN[0]*s), float(a[1] + (b - a)[1]*t + IN[1]*s), z); IN = np.array((.6, 3.8))
    m.quad('museum', p(0, 0, lo(0)), p(1, 0, lo(1)), p(1, 0, hi(1)), p(0, 0, hi(0)), WHITE); m.quad('museum', p(0, 0, hi(0)), p(1, 0, hi(1)), p(1, 1, hi(1)), p(0, 1, hi(0)), WHITE); m.quad('museum', p(0, 1, lo(0)), p(1, 1, lo(1)), p(1, 0, lo(1)), p(0, 0, lo(0)), WHITE); m.quad('shopglass_hall', p(0, 1, lo(0)), p(0, 0, lo(0)), p(0, 0, hi(0)), p(0, 1, hi(0))); m.quad('museum', p(1, 0, lo(1)), p(1, 1, lo(1)), p(1, 1, hi(1)), p(1, 0, hi(1)), WHITE)
AO = np.array((-5516.8, -172.1)); AE = np.array((-5473.3, -178.9)) - AO; EL = float(np.hypot(*AE)); AE = AE/EL; AN = np.array((-AE[1], AE[0])); NL = 45.
def an(e, n): return tuple(AO + AE*e + AN*n)
def annex(m, fine):
    R = lambda e0, e1, n0, n1: [an(e0, n0), an(e1, n0), an(e1, n1), an(e0, n1)]; top, lo, hi = 10.9, 4.4, 9.4; CONC = (.68, .66, .62)
    ramp = LineString([p[:2] for p in F.legs()]).buffer(F.RAMP_W/2 + .3)
    for e0, e1 in ((0, 11), (EL - 11, EL)):      # the two long glass boxes between their concrete girders
        q = R(e0, e1, 0, NL); m.prism('concrete', q, lo - .8, lo, CONC, bottom=True); m.prism('concrete', q, hi, top, CONC, bottom=True)
        for i in range(4):
            w = Front(m, q[i], q[(i + 1) % 4]); w.face('shopglass_museum', box(0, lo, w.L, hi), -.25, (1, 1.6, 1.4))
            for y in np.arange(0, w.L + .1, w.L/round(w.L/(2.2 if fine else 9))): w.box('steel', max(0, y - .05), min(w.L, y + .05), lo, hi, -.3, -.12, (.06, .16, .14))
    piers = [R(8.6, 12, .3, 3.6), R(10.3, 12.6, NL - 3.2, NL - .3), R(.1, .9, 6, 10), R(.1, .9, 30, 34), R(EL - 9, EL - 2, .3, 3.2), R(EL - 9, EL - 2, NL - 3.2, NL - .3)]
    for q in piers: assert not Polygon(q).intersects(ramp), ('pier in the ramp', q); g = min(gz(*p, -4) for p in q); m.prism('concrete', q, g - .4, lo - .8, CONC, top=False); stop(q, g - .4, lo, True)
    # ceiling of square funnels between the boxes, open to the sky above each
    e0, e1, z = 11., EL - 11, 9.0; ne, nn = 10, 20; ce, cn = (e1 - e0)/ne, NL/nn; r = .3
    if fine:
        for i in range(ne):
            for j in range(nn):
                a = [(e0 + ce*(i + u), cn*(j + v)) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; c = (e0 + ce*(i + .5), cn*(j + .5)); b = [(c[0] + (p[0] - c[0])*r, c[1] + (p[1] - c[1])*r) for p in a]
                for k in range(4): l = (k + 1) % 4; m.quad('concrete', (*an(*a[l]), z), (*an(*a[k]), z), (*an(*b[k]), top - .1), (*an(*b[l]), top - .1), CONC)
                m.flat('plain', Polygon([an(*p) for p in b]), top - .1, (1, 1, 1), False)
    else: m.flat('concrete', Polygon(R(e0, e1, 0, NL)), z, (.4, .39, .37), False)
    m.flat('concrete', Polygon(R(e0, e1, 0, NL)), top - .05, (.5, .5, .5))
    for a, b in ((an(e0, 0), an(e1, 0)), (an(e1, NL), an(e0, NL))): Front(m, a, b).box('concrete', 0, e1 - e0, z - .1, top, -.4, 0, CONC)
    q = R(16.5, EL - 11.5, 9, 37); g = min(gz(*p, -4) for p in q); m.prism('pinkbox', q, g - .3, 1.6, (.80, .52, .47), topmat='concrete', topcol=(.16, .15, .14)); stop(q, g - .3, 2, True)      # auditorium
    q = [(-5486.8, -187.7), (-5478.9, -188.9), (-5477.2, -178.2), (-5485.1, -177.0)]; m.prism('museum', q, 3., 7.9, WHITE, bottom=True)      # bridge between the two houses
    # folded ramp: slab and white concrete panels on both sides
    G = F.legs(); _, L_, R_ = F.ribbon(G, F.RAMP_W)
    for t in _: m.tris('concrete', [np.array(t)[::-1] - (0, 0, .28)], (.5, .49, .46))
    for E, s in ((L_, -1), (R_, 1)):
        for a, b in zip(E, E[1:]):
            if math.dist(a[:2], b[:2]) < .3: continue
            d = (b - a)/math.dist(a, b); o = np.array((d[1], -d[0], 0))*s*.08; u = np.array((0, 0, 1.)); lo_, hi_ = -.32, 1.05
            for p, r_ in ((o, 1), (o*0, -1)):
                c = [a + p + u*lo_, b + p + u*lo_, b + p + u*hi_, a + p + u*hi_]; m.quad('museum', *(c if r_*s > 0 else c[::-1]), WHITE)
            c = [a + u*hi_, b + u*hi_, b + o + u*hi_, a + o + u*hi_]; m.quad('museum', *(c if s < 0 else c[::-1]), WHITE); m.quad('museum', *(c[::-1] if s < 0 else c), WHITE)
            n = max(1, round(math.dist(a, b)/4)); [stop([a + (b - a)*i/n, a + (b - a)*(i + 1)/n], (a + (b - a)*i/n)[2] - .3, (a + (b - a)*(i + 1)/n)[2] + 1.1) for i in range(n)]
    for i in np.linspace(.12, .88, 3 if not fine else 5):      # thin supports of the ramp
        for a, b in ((G[1], G[2]), (G[3], G[4])): p = np.array(a) + (np.array(b) - a)*i; g = gz(*p[:2], -5.7); g < p[2] - .6 and pier(m, *p[:2], g - .3, p[2] - .28, .3, CONC, 'concrete')
# ---- retaining walls, square, street
def terraces(m, fine):
    for l in (F.N1, F.N2, F.N3, F.N4):
        for p in l[1:-1] if fine else (): h = max(gz(p[0] + a, p[1] + b, 0) for a in (-.5, .5) for b in (-.5, .5)) + .94; lathe(m, 'whitewall', [(.15, -9 - h), (.15, 0), (0, 0)], (*p, h), 10, (.36, .34, .28))      # closes the slit at every bend
        for a, b in zip(l, l[1:]):
            a, b = np.array(a), np.array(b); L = math.dist(a, b); n = max(1, round(L/4)); d = (b - a)/L; o = np.array((d[1], -d[0]))*.5
            for i in range(n):
                p, q = a + (b - a)*i/n, a + (b - a)*(i + 1)/n; h = [max(gz(*(v + o*s), 0) for s in (1, -1)) + .95 for v in (p + d*.05, q - d*.05)]; wall(m, p, q, tuple(h), 'whitewall', (.36, .34, .28), .3, seg=9, cope=False)
    for k, (a, b, w) in F.ways().items():
        if 'stair' not in k: continue
        n = round((b[2] - a[2])/.16); a, b = np.array(a), np.array(b); d = (b - a)[:2]; d /= np.hypot(*d); o = np.array((-d[1], d[0]))*w/2
        for i in range(n):
            p, q = a + (b - a)*i/n, a + (b - a)*(i + 1)/n; z = q[2] + .01; m.quad('lioz', (*(p[:2] + o), p[2] - .1), (*(p[:2] - o), p[2] - .1), (*(p[:2] - o), z), (*(p[:2] + o), z), (.66, .64, .57)); m.quad('lioz', (*(p[:2] - o), z), (*(q[:2] - o), z), (*(q[:2] + o), z), (*(p[:2] + o), z), (.74, .71, .63))
def metres(l, z):
    """A place for the kit's hedge_1m at every metre of the line (build.py puts them there)."""
    n = max(1, round(l.length)); p = [l.interpolate(i/n, normalized=True).coords[0] for i in range(n + 1)]
    for a, b in zip(p, p[1:]): x, y = (a[0] + b[0])/2, (a[1] + b[1])/2; SPOTS.setdefault('hedges', []).append([round(x, 2), round(y, 2), round(z(x, y), 2), round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 1), round(math.dist(a, b), 2)])
def park(m, fine):
    if fine: SPOTS['hedges'] = []
    z = lambda x, y: gz(x, y, -5); inside = F.PARK.buffer(-1)
    for k, s in S.items():
        if s['tags'].get('barrier') != 'hedge': continue
        for r in s['rings'] or [s['line']]:
            l = LineString(r)
            if not inside.contains(Point(l.centroid)): continue
            g = l.simplify(.15 if fine else .8).difference(PATHS).difference(WAYS); [(metres(p, z) if fine else hedge(m, list(p.coords), z, .55, .6)) or stop(list(p.coords), -7.2, -5.2) for p in getattr(g, 'geoms', [g]) if p.length > .6]
    for k in ('w587883504', 'w587883309', 'w587882278', 'w587882797'):      # four ponds
        p = Polygon(S[k]['rings'][0]); h = max(z(*q) for q in p.buffer(.8).exterior.coords) + .28; rim = p.buffer(.5, join_style='mitre'); m.flat('lioz', rim.difference(p), h, LIOZ)
        for g, s in ((rim, 1), (p, -1)):
            r = np.array(shapely.geometry.polygon.orient(g).exterior.coords); [m.quad('lioz', *[(*v, w) for v, w in (((a, h - .9), (b, h - .9), (b, h), (a, h)) if s > 0 else ((b, h - .9), (a, h - .9), (a, h), (b, h)))], LIOZ) for a, b in zip(r, r[1:])]
        m.flat('water', p, h - .16); c = p.centroid; pier(m, c.x, c.y, h - .5, h + .8, .85); statue(m, 'standing_jug' + ('' if fine else '_far'), c.x, c.y, h + .8, math.atan2(MY - c.y, MX - c.x)); stop(list(rim.exterior.coords), -7.5, h + .6)
    if fine: SPOTS['urns'] = [[x, y, round(z(x, y), 2)] for x, y in URNS]; SPOTS['benches'] = [[round(x, 2), round(y, 2), round(z(x, y), 2), round(math.degrees(t), 1)] for x, y, t in BENCHES]
    for x, y in URNS: h = z(x, y); carved(m, 'lioz', CB.urn(0), lambda o_, y_, z_: (x + o_, y + y_, h + z_)) if fine else (pier(m, x, y, h - .2, h + 1.3, .74), urn(m, x, y, h + 1.3, .7)); POSTS.append([x, y, .4, round(h - .3, 2), round(h + 2, 2)])
    for x, y, t in BENCHES:
        h = z(x, y); c, s = math.cos(t), math.sin(t); f = Front(m, (x - c, y - s), (x + c, y + s)); fine or f.box('lioz', 0, 2, h, h + .5, -.25, .25, LIOZ); stop([(x - c, y - s), (x + c, y + s)], h - .2, h + 1)
_p = [Polygon(t[:, :2]).buffer(.01) for t, k in zip(F.T0, F.K0) if k == 'path' and F.PARK.contains(Point(t[:, :2].mean(0))) and Polygon(t[:, :2]).area > 1e-3]; PATHS = shapely.union_all(_p).buffer(.35)
WAYS = shapely.union_all([thick([(MX - 22*c, MY - 22*s), (MX + 22*c, MY + 22*s)], 2.6) for c, s in ((.7071, .7071), (.7071, -.7071))])      # ways through the round hedges to the monument (our choice, no photo shows them)
URNS = [(-5625.7, -108.2), (-5606.9, -109.6), (-5667, -104.6), (-5573, -112.5), (-5632.5, -226.6), (-5613.5, -227.9), (-5679.7, -220.6), (-5571, -229.5), (-5638.8, -154.8), (-5600, -154.8), (-5638.8, -178), (-5600, -178)]
BENCHES = [(MX + 17.4*math.cos(a), MY + 17.4*math.sin(a), a - math.pi/2) for a in np.radians((22, 68, 112, 158, 202, 248, 292, 338))]
def rails(m, fine):
    for k, l in F.json.loads((HERE / 'data/rails.json').read_text()).items():
        l = LineString(l); s = np.arange(0, l.length, 3. if fine else 12.); s = np.r_[s, l.length] if l.length - s[-1] > .05 else s
        for side in (-.45, .45):
            q = [l.parallel_offset(abs(side), 'left' if side > 0 else 'right')]
            for g in q:
                pts = [np.array(g.interpolate(v/l.length, normalized=True).coords[0]) for v in s]
                for a, b in zip(pts, pts[1:]):
                    d = (b - a)/(np.hypot(*(b - a)) + 1e-9); o = np.array((-d[1], d[0]))*.035; c = [a - o, b - o, b + o, a + o]; h = [F.height(*v, 0) for v in c]
                    if all(h): m.quad('steel', *[(*v, w[0] + .012) for v, w in zip(c, h)], (.20, .19, .18))
BODIES = json.loads((HERE / 'data/bodies.json').read_text()); PASTEL = ((.62, .56, .42), (.66, .63, .55), (.60, .44, .34), (.50, .55, .56), (.63, .50, .30), (.64, .64, .61))
def bodies(m, fine):
    """What stands behind the street fronts (data/houses.json, parts/chiado/rows.js), and the low houses whole."""
    for n, h in enumerate(BODIES):
        g = shapely.orient_polygons(Polygon(h['ring'])); col = PASTEL[n % len(PASTEL)]; keep = [i for i in range(len(h['ring'])) if i in h['front']]
        if keep:
            q = g.buffer(-.4, join_style='mitre')
            for r in getattr(q, 'geoms', [q]): m.prism('whitewall', list(r.exterior.coords)[:-1], h['z0'], h['z1'] - .25, np.array(col)*.9, topmat='rooftile', topcol=TILE)
            stop(list(g.exterior.coords), h['z0'], h['z1']); continue
        q = [tuple(p) for p in list(g.exterior.coords)[:-1]]; tall = h['z1'] - h['base']; rows = [(h['base'] + .9, h['base'] + 2.2, 1., 0, False)]*(tall > 2.6) + [(h['base'] + 3.7, h['base'] + 5.1, 1., 0, False)]*(tall > 5.7); body(m, q, h['z0'], h['z1'], 'whitewall', col, rows, h['open'], 3.2, corner=0); m.flat('rooftile', g, h['z1'] + .01, TILE)
def yard(m, fine):
    """Low houses behind Rua da Junqueira above the museum square: one body under a flat roof where the city's list has none."""
    g = F.ring('w138027267').difference(shapely.union_all([Polygon(h['ring']).buffer(.05) for h in F.HOUSES]), grid_size=.01).intersection(F.OUT)
    for p in getattr(g, 'geoms', [g]):
        if p.area < 9: continue
        p = shapely.orient_polygons(Polygon(p.exterior).simplify(.2)); r = list(p.exterior.coords)[:-1]; lo = min(gz(*q) for q in r) - .6; body(m, r, lo, 1.3, 'whitewall', PASTEL[1], [(-1.1, .2, 1., 0, False)], range(len(r)), 3.4, corner=0); m.flat('rooftile', p, 1.31, TILE)
MAKERS = dict(monument=monument, gardenwall=gardenwall, bay=bay, palace=palace, riding=riding, gate=gate, museum=museum, annex=annex, terraces=terraces, park=park, rails=rails, bodies=bodies, yard=yard)
