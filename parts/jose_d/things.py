# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small things of jose_d -> things.glb, data/street.json (posts, walls, kerb lines, name plates, white dashes).   $U parts/jose_d/things.py   (after floor.py, houses.py; $U as in floor.py)
Lamp on a wall arm, bollards, traffic lights, bottle bank, litter bin, cabinet, hydrant: photos 01, 03, 04, 05. Wall before the plot 44-44A: not known for 2022 (scan of 2024: open ground), a plain old wall with a gate is our choice."""
import json, math
from houses import F, corner      # first: plan puts tools/ on the path, which has a houses.py too
import numpy as np
from shapely import LineString, Polygon, Point
from plan import H, HOUSES
from floor import HOUSE, S, pave, yard, spot, ss, KERBS, road, frame, glb, Glb, built
T, C = [], []; rng = np.random.default_rng(3)
lin = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2
def tri(q, c): T.append(q); C.append(np.broadcast_to(c, (3, 3)))
def quad(a, b, c, d, col): tri((a, b, c), col); tri((a, c, d), col)
def box(o, u, v, w, lo, hi, col):      # o: point; u, v, w: axes; lo, hi: from, to along them
    P = lambda i, j, k: tuple(np.array(o) + np.array(u) * (lo[0], hi[0])[i] + np.array(v) * (lo[1], hi[1])[j] + np.array(w) * (lo[2], hi[2])[k])
    for q in (((0,0,0),(0,1,0),(1,1,0),(1,0,0)), ((0,0,1),(1,0,1),(1,1,1),(0,1,1)), ((0,0,0),(1,0,0),(1,0,1),(0,0,1)), ((1,0,0),(1,1,0),(1,1,1),(1,0,1)), ((1,1,0),(0,1,0),(0,1,1),(1,1,1)), ((0,1,0),(0,0,0),(0,0,1),(0,1,1))): quad(*(P(*i) for i in q), col)
def tube(path, r, col, n=6, cap=False):
    p = np.array(path, float); r = np.broadcast_to(r, len(p)); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; ref = np.array([0, 0, 1.]) if abs(d[:, 2]).max() < .9 else np.array([.31, .95, 0]); a = np.cross(d, ref); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a); t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    R = p[:, None] + r[:, None, None] * (a[:, None] * np.cos(t)[None, :, None] + b[:, None] * np.sin(t)[None, :, None])
    for i in range(len(p) - 1):
        for k in range(n): m = (k + 1) % n; quad(tuple(R[i, k]), tuple(R[i, m]), tuple(R[i + 1, m]), tuple(R[i + 1, k]), col)
    if cap:
        for i, s in ((0, -1), (-1, 1)):
            for k in range(n): m = (k + 1) % n; tri((tuple(p[i]), tuple(R[i, k]), tuple(R[i, m])) if s < 0 else (tuple(p[i]), tuple(R[i, m]), tuple(R[i, k])), col)
def lathe(x, y, z, prof, col, n=12):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for k in range(n):
            a, b = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n; g = lambda r, t, h: (x + r * math.cos(t), y + r * math.sin(t), z + h); quad(g(r0, a, z0), g(r0, b, z0), g(r1, b, z1), g(r1, a, z1), col)
IRON, GREY, UP = lin('23272a'), lin('8b9092'), np.array([0, 0, 1.])
def front(k): f = F[k]; h = f.get('h', k); a, b = np.array(corner(h, *f['a'])), np.array(corner(h, *f['b'])); u = (b - a) / math.dist(a, b); return a, b, u, np.array([u[1], -u[0]])
def lamp(k, y, high=6.2):      # photo 03, 04: scroll bracket, bent arm, grey head like a drop
    a, b, u, n = front(k); y = y if y >= 0 else math.dist(a, b) + y; w = a + u * y; z = pave(w + n * .3)[0] + high; at = lambda o, dz, s=0.: (*(w + n * o + u * s), z + dz); U3, N3 = np.array([*u, 0]), np.array([*n, 0])
    box(at(0, 0), U3, N3, UP, (-.05, .10, -.38), (.05, .15, .16), IRON); tube([at(.1, 0), at(.5, .06), at(1.0, .2), at(1.45, .3)], .022, IRON); tube([at(.1, -.32), at(.42, -.2), at(.72, .1)], .014, IRON, 5)
    tube([at(.27 + .13 * math.cos(t), -.06 + .13 * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 13)], .011, IRON, 4)
    e = np.array([.0, .10, .35, .62, .78]); c = [at(1.36 + v, .31 + .05 * math.sin(v * 3)) for v in e]; tube(c, [.045, .10, .145, .12, .03], GREY, 9, True); quad(at(1.55, .225, -.10), at(2.0, .245, -.10), at(2.0, .245, .10), at(1.55, .225, .10), lin('e9e4d2')); quad(at(1.55, .225, .10), at(2.0, .245, .10), at(2.0, .245, -.10), at(1.55, .225, -.10), lin('e9e4d2'))
for k, y in (('W47', -.35), ('W67', -.3), ('P2e', -.35), ('W99', .35), ('E34', 9.0), ('E68', .3), ('T2n', 6.0), ('P1n', -.3)): lamp(k, y)
# cables: along the fronts from house to house, some across
def cable(p, q, sag, r=.011): t = np.linspace(0, 1, 9)[:, None]; P = np.array(p) * (1 - t) + np.array(q) * t; P[:, 2] -= sag * 4 * (t * (1 - t))[:, 0]; tube(P, r, lin('1a1b1c'), 3)
for ks in (('W47', 'W53', 'W61', 'W67', 'W73'), ('P2e', 'W93', 'W99'), ('E86', 'E80', 'E74', 'E68', 'E64')):
    p = None
    for i, k in enumerate(ks):
        a, b, u, n = front(k); L = math.dist(a, b); band = pave((a + b) / 2 + n * .3)[0] + F[k]['band'] + .12 + .1 * (i % 2)
        for y in np.linspace(.2, L - .2, max(2, round(L / 3) + 1)): q = (*(a + u * y + n * .16), band); p and cable(p, q, .07 if y > .3 else .02); p = q
for s, h0, h1 in ((12, 8.6, 9.4), (38, 7.4, 8.2), (63, 7.2, 7.9), (79, 7.6, 7.0)):
    wl = LineString([spot(s, 0), spot(s, 9)]).intersection(built); el = LineString([spot(s, 0), spot(s, -9)]).intersection(built); d = lambda g: Point(spot(s, 0)).distance(g); z = S(spot(s, 0))[0]
    if not wl.is_empty and not el.is_empty: cable((*spot(s, d(wl) - .05), z + h0), (*spot(s, -d(el) + .05), z + h1), .35)
posts, walls = [], []; post = lambda p, r, h: posts.append([round(float(p[0]), 3), round(float(p[1]), 3), r, round(float(pave(p)[0]) - .2, 2), round(float(pave(p)[0]) + h, 2)])
T_, C_ = T, C; T, C = [], []      # from here to the crossing: wall.glb, there from the start, also from far
# the plot 44-44A: wall with coping, gate of sheet metal
a, b = np.array(corner('E44', -106.0, 627.5)), np.array(corner('E44', -109.3, 638.4)); a, b = b, a; L = math.dist(a, b); u = (b - a) / L; n = np.array([u[1], -u[0]]); U3, N3 = np.array([*u, 0]), np.array([*n, 0]); zs = lambda y: float(pave(a + u * y + n * .2)[0]); W_, ST = lin('cbbf9f'), lin('b9b2a2'); top = max(zs(0), zs(L)) + 3.3; g0, g1 = 3.6, 6.8
for y0, y1 in ((0, g0), (g1, L)): box((*a, 0), U3, N3, UP, (y0, -.35, min(zs(0), zs(L)) - .6), (y1, 0, top), W_); box((*a, 0), U3, N3, UP, (y0, -.42, top), (y1, .07, top + .12), ST); box((*a, 0), U3, N3, UP, (y0, 0, min(zs(0), zs(L)) - .4), (y1, .03, max(zs(y0), zs(y1)) + .55), lin('9d968a'))
for y in (g0, g1): box((*a, 0), U3, N3, UP, (y - .16, -.4, zs(y) - .5), (y + .16, .08, top + .22), ST)
for y, w, h, sill in ((1.75, 1.15, 2.45, 0), (g1 + 1.5, 1.05, 2.45, 0), (g1 + 3.3, 1.0, 1.35, 1.05)):      # what is left of the house that stood here: a walled-up door, another, a window
    z = zs(y) + sill; F_ = lambda y0, y1, z0, z1, o, c: box((*a, 0), U3, N3, UP, (y0, 0, z0), (y1, o, z1), c)
    F_(y - w / 2 - .17, y - w / 2, z, z + h + .19, .085, ST); F_(y + w / 2, y + w / 2 + .17, z, z + h + .19, .085, ST); F_(y - w / 2, y + w / 2, z + h, z + h + .19, .085, ST); sill and F_(y - w / 2 - .22, y + w / 2 + .22, z - .13, z, .12, ST)
    for r_ in range(int(h / .2)):      # blocks of cement in courses
        o = .2 * (r_ % 2); e = [y - w / 2, *[v for v in np.arange(y - w / 2 + .2 + o, y + w / 2 - .08, .4)], y + w / 2]
        for y0, y1 in zip(e, e[1:]): F_(y0 + .006, y1 - .006, z + .2 * r_ + .006, z + .2 * (r_ + 1) - .006, .055 + .006 * rng.random(), lin('9b978d') * (.85 + .3 * rng.random()))
zg = min(zs(g0), zs(g1)); GR = lin('2f5644'); box((*a, 0), U3, N3, UP, (g0 + .16, -.16, zg + .03), (g1 - .16, -.12, top - .35), GR)
for y in np.arange(g0 + .3, g1 - .2, .23): box((*a, 0), U3, N3, UP, (y, -.12, zg + .06), (y + .05, -.085, top - .4), GR * 1.15)
mid = (g0 + g1) / 2; box((*a, 0), U3, N3, UP, (mid - .015, -.125, zg + .03), (mid + .015, -.08, top - .35), IRON); box((*a, 0), U3, N3, UP, (mid - .2, -.12, zg + 1.05), (mid + .2, -.06, zg + 1.12), GREY)
PLOT = (a, u, L, top, g0, g1, zs); walls.append([*b.round(3).tolist(), *a.round(3).tolist(), round(zg - 1, 2), round(top, 2)])
# T2: railing of the terrace and windows of the set-back top floor
E2 = F['T2n']['eave'] + .1; back = json.loads((H / 'data/setback.json').read_text()); BK = Polygon(back)
for k in ('T2n', 'T2w'):
    a, b, u, n = front(k); L = math.dist(a, b); U3, N3 = np.array([*u, 0]), np.array([*n, 0]); box((*a, E2), U3, N3, UP, (0, -.12, .94), (L, -.08, .99), IRON); box((*a, E2), U3, N3, UP, (0, -.12, .06), (L, -.08, .09), IRON)
    for y in np.arange(.06, L, .125): q = a + u * y - n * .1; quad(*[(*(q + d * .008), E2 + h) for d, h in ((u, 0), (-u, 0), (-u, .95), (u, .95))], IRON); quad(*[(*(q + d * .008), E2 + h) for d, h in ((-u, 0), (u, 0), (u, .95), (-u, .95))], IRON)
    for y in np.arange(2.2, L - 1.8, 2.7):
        o = a + u * y - n * 1.5; box((*o, E2), U3, N3, UP, (-.66, -.02, 0), (.66, .05, 2.3), lin('e8e4da')); box((*o, E2), U3, N3, UP, (-.55, 0, .08), (.55, .056, 2.2), lin('2a3034')); box((*o, E2), U3, N3, UP, (-.025, 0, .08), (.025, .065, 2.2), lin('e8e4da')); box((*o, E2), U3, N3, UP, (-.72, 0, 2.3), (.72, .16, 2.5), lin('3f5c4c'))
# 1-5: a lip of tiles under the low top floor, all round (04); 2-6: dark eave far out over the wall (03)
HJ = {h['id']: h for h in json.loads((H / 'data/houses.json').read_text())}; TILE = lin('b4623f')
def lip(k, z, prof, cols, e0, e1):      # prof: (out, up) from the wall outwards; e0, e1: 1 where the front meets the other one, so both meet on the bisector
    a, b, u, n = front(k); L = math.dist(a, b)
    for (o0, h0), (o1, h1), c in zip(prof, prof[1:], cols):
        P = lambda y, o, h, e: (*(a + u * (y + o * e) + n * o), z + h); N = max(1, round(L / .22)) if c is TILE else 1
        for i in range(N): y0, y1 = L * i / N, L * (i + 1) / N; f = lambda i, e: e if i in (0, N) else 0; t = c * (.82 + .3 * rng.random()) if c is TILE else c; quad(P(y0, o0, h0, -e0 if i == 0 else 0), P(y0, o1, h1, -e0 if i == 0 else 0), P(y1, o1, h1, e1 if i == N - 1 else 0), P(y1, o0, h0, e1 if i == N - 1 else 0), t)
for k, e0, e1 in (('P1e', 0, 1), ('P1n', 1, 0)): lip(k, HJ[k]['base'] + HJ[k]['floors'][-1][0] - .62, [(0, .34), (.42, .1), (.42, .03), (.3, -.02), (0, -.16)], [TILE, lin('8a4a30'), lin('d6cfbf'), lin('d6cfbf')], e0, e1)
for k, e0, e1 in (('P2s', 0, 1), ('P2e', 1, 0)): lip(k, HJ[k]['top'], [(.25, .5), (.95, .2), (.95, .08), (0, .02), (0, -.22)], [TILE, lin('3a322b'), lin('4b4037'), lin('4b4037')], e0, e1)
WT, WC = T, C; T, C = T_, C_
# traffic lights at the corners (brief: on the arms; 03, 04), bottle bank, litter bin, cabinet before T2 (03), pillar hydrant (map: -110, 648)
def signal(p, look):      # look: the way the lamps face
    z = float(pave(p)[0]); l = np.array(look, float) / np.hypot(*look); s = np.array([-l[1], l[0]]); L3, S3 = np.array([*l, 0]), np.array([*s, 0]); tube([(*p, z - .05), (*p, z + 3.35)], .05, GREY * .55, 8, True); lathe(*p, z, [(.09, 0), (.09, .28), (.05, .34)], GREY * .5, 8)
    for h, sc in ((2.45, 1.), (1.55, .72)):
        c = (*(p + l * .13), z + h); box(c, S3, L3, UP, (-.15 * sc, -.09, 0), (.15 * sc, .07, .84 * sc), lin('15171a'))
        for i, col in enumerate(('ff2a18', '3a2a08', '0a3018') if sc == 1 else ('ff2a18', '0a3018')):
            m = np.array(c) + UP * ((.70 - .27 * i) * sc) + L3 * .076; t = np.linspace(0, 2 * np.pi, 13); R = [tuple(m + S3 * .095 * sc * math.cos(v) + UP * .095 * sc * math.sin(v)) for v in t]
            for q, r in zip(R, R[1:]): tri((tuple(m), q, r), lin(col))
            box(m, S3, L3, UP, (-.11 * sc, 0, .09 * sc), (.11 * sc, .13, .105 * sc), lin('15171a'))
    post(p, .07, 3.4)
def kerbside(x, y, d=.32): q = road.exterior.interpolate(road.exterior.project(Point(x, y))); p = np.array([q.x, q.y]); v = (np.array([x, y]) - p) * (-1 if road.contains(Point(x, y)) else 1); return p + v / np.hypot(*v) * d      # so far behind the kerb nearest to a point on the pavement
for (x, y), look in (((-120.6, 646.6), (-.94, -.33)), ((-112.6, 655.9), (.86, .5)), ((-120.9, 655.3), (.27, 1)), ): signal(kerbside(x, y), look)
def bank(p): z = float(pave(p)[0]); lathe(*p, z, [(.55, 0), (.60, .12), (.60, 1.02), (.55, 1.32), (.40, 1.56), (.18, 1.68), (.001, 1.71)], lin('1e6a55'), 28); lathe(*p, z, [(.612, .98), (.612, 1.06)], lin('17503f'), 28); post(p, .62, 1.7)
bank(np.array([-110.35, 646.95]) + np.array([-.2, .75]))
p = kerbside(-108.9, 648.6, .35); z = float(pave(p)[0]); tube([(*p, z), (*p, z + 1.25)], .035, IRON, 6, True); lathe(p[0], p[1], z, [(.16, .45), (.20, .5), (.215, 1.05), (.17, 1.1)], lin('3c4244'), 10); post(p, .2, 1.2)
p = np.array(front('T2n')[0]) * .55 + np.array(front('T2n')[1]) * .45 + front('T2n')[3] * .22; _, _, u, n = front('T2n'); z = float(pave(p)[0]); box((*p, z - .1), [*u, 0], [*n, 0], UP, (-.42, -.18, 0), (.42, .18, 1.35), lin('8f958f')); box((*p, z - .1), [*u, 0], [*n, 0], UP, (-.45, -.21, 1.35), (.45, .21, 1.4), lin('7b817c')); [box((*p, z - .1), [*u, 0], [*n, 0], UP, (e - .008, .18, .2), (e + .008, .184, 1.28), lin('4a4f4b')) for e in (0,)]; post(p, .4, 1.3)
p = kerbside(-110.0, 648.0, .34) if road.distance(Point(-110, 648)) > .2 else kerbside(-109.4, 647.6, .34); p = p + front('T2n')[2] * -1.9; z = float(pave(p)[0]); RED = lin('a3211b'); lathe(*p, z, [(.13, 0), (.13, .06), (.085, .08), (.085, .5), (.11, .52), (.11, .6), (.07, .68), (.001, .72)], RED, 10); box((*p, z + .42), [*front('T2n')[2], 0], [*front('T2n')[3], 0], UP, (-.15, -.045, 0), (.15, .045, .09), RED); post(p, .13, .7)
# lines for parts/kerb: cars along the west kerb north of the crossing (01), traffic runs south
K = lambda side, s0, s1: [[round(float(v), 3) for v in spot(s, (1 if side == 'W' else -1) * float(np.interp(s, ss, KERBS[side])))] for s in np.linspace(s0, s1, max(2, round(abs(s1 - s0) / 1.5)))]
q0, q1 = (road.exterior.project(Point(p)) for p in ((-109.6, 648.4), (-101.4, 653.3))); tel = [[round(v, 3) for v in road.exterior.interpolate(d).coords[0]] for d in np.linspace(q0, q1, 8)]
corner_ = lambda k, y, up: (lambda a, b, u, n: dict(at=[round(float(v), 3) for v in (*(a + u * (y if y >= 0 else math.dist(a, b) + y) + n * .11), pave(a + u * (y if y >= 0 else math.dist(a, b) + y) + n * .3)[0] + up)], face=n.round(4).tolist()))(*front(k))
dash = lambda p, q: [[round(float(v), 3) for v in e] for e in (p, q)]
EDGE = lambda s, side, d: (1 if side == 'W' else -1) * (float(np.interp(s, ss, KERBS[side])) - d)
spots = []
for kind, s_, o in (('drain', 9, EDGE(9, 'E', .26)), ('drain', 30, EDGE(30, 'W', .26)), ('drain', 42, EDGE(42, 'E', .26)), ('drain', 66, EDGE(66, 'E', .26)), ('drain', 84, EDGE(84, 'E', .26)), ('cover', 16, .5), ('cover', 37, -.4), ('cover', 50, .6), ('cover', 73, -.5), ('cover', 88, .3)): q, w = spot(s_, o), np.subtract(spot(s_ + .5, o), spot(s_ - .5, o)); spots.append([kind, round(float(q[0]), 3), round(float(q[1]), 3), round(float(S(q)[0]) + .012, 3), round(math.atan2(w[0], w[1]), 3)])
side = lambda a, b, top, paint, windows: dict(a=list(a), b=list(b), z=[round(float(yard(q)[0]) - .5, 2) for q in (a, b)], top=top, paint=paint, windows=windows, roof=False, wear=.25)
sides = [side((-108.0, 700.9), (-125.0, 695.3), 19.25, 'efece2', 3), side((-97.8, 610.3), (-78.9, 618.4), 30.5, 'd8ccab', 5), side((-109.3, 638.4), (-101.2, 642.2), 25.4, 'dccbb8', 0), side((-96.5, 632.8), (-106.0, 627.5), 30.5, 'd8ccab', 2)]
for y0, y1 in ((.02, PLOT[4] - .18), (PLOT[5] + .18, PLOT[2] - .02)): A0, u_, _, top_, *_ = PLOT; sides.append(dict(a=(A0 + u_ * y0).tolist(), b=(A0 + u_ * y1).tolist(), z=[round(PLOT[6](v) + .5, 2) for v in (y0, y1)], top=round(top_ - .02, 2), paint='c9bb95', windows=0, roof=False, pipe=False, patches=0, wear=.4))      # old plaster with streaks on the front wall of the plot
for q in sides:      # 3 cm before the wall of the house
    d = np.subtract(q['b'], q['a']); n = np.array([d[1], -d[0]]) / np.hypot(*d) * .034
    for k in 'ab': q[k] = np.add(q[k], n).round(3).tolist()
street = dict(sides=sides, spots=spots, posts=posts, walls=walls, kerbs=[dict(line=K('W', 88, 57.5), full=.95, vans=.12, bikes=.1, ends=1.2, seed=4), dict(line=tel, cars=False, bollards=1.5, signs=[]), dict(line=K('E', 57, 66), cars=False, signs=[dict(at=1.2, kind='no_entry')])],
    names=[dict(**corner_('P1e', -.3, 2.98), text='RUA DE|SÃO JOSÉ'), dict(**corner_('P1n', .3, 2.98), text='RUA DAS|PRETAS'), dict(**corner_('T1s', .3, 3.7), text='RUA DO|TELHAL')], dashes=[dash((-119.3, 650.35), (-130.4, 647.0)), dash((-113.2, 651.2), (-103.2, 657.0))])
(H / 'data/street.json').write_text(json.dumps(street, ensure_ascii=False)); 
for name, T, C in (('things', T, C), ('wall', WT, WC)): G = Glb(); G.mesh(name, np.array(T, float), np.array(C, float), 'jose_' + name, .62 if name == 'things' else .9, crease=.6); G.J['materials'][-1]['doubleSided'] = True; G.save(H / (name + '.glb')); print(name, len(T), end=' ')
print('triangles', len(posts), 'posts')
