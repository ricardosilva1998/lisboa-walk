# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What shows behind the row: the São Domingos front with its roof, the cream house left of it, the castle on its hill. World coordinates.
Places: layout.json "surroundings"; shapes: photos 1455, 1009, 300. Cheap on purpose, at most 5,000 triangles: the church is never nearer than 25 m, the castle 380 m."""
import json, math, random, numpy as np
from hill import block, pierced, slab
from mesh import Mesh, ball, tube
from east_houses import NEW, ROOT
from east_parts import plane_uv
r = random.Random(1147); L = {b['id']: b for b in json.loads((ROOT / 'layout.json').read_text())['surroundings']['blocks']}
WHITE, LIME, DARK = (.60, .59, .555), (.80, .77, .70), (.018, .020, .022)
HAZE = lambda c, k=.16: tuple(a * (1 - k) + b * k for a, b in zip(c, (.36, .43, .52)))      # 450 m of air
def tiled(m, pts, tint=(1, 1, 1)): m.add(pts, [list(range(len(pts)))], NEW, tint=tuple(t / 1.15 for t in tint), uv=plane_uv(pts))

class Wall:
    """Upright plane from plan point a to b: s metres along it, o metres in front of it."""
    def __init__(s, m, a, b): s.m, a, b = m, np.array(a, float), np.array(b, float); s.L = np.linalg.norm(b - a); s.a, s.d = a, (b - a) / s.L; s.n = np.array([s.d[1], -s.d[0]])
    def p(s, u, z, o=0.): return (*(s.a + s.d * u + s.n * o), z)
    def flat(s, pts, o, mat, tint): s.m.add([s.p(u, z, o) for u, z in pts], [list(range(len(pts)))], mat, tint=tint)      # pts anticlockwise as seen
    def bar(s, u0, u1, z0, z1, o, mat='stone', tint=LIME, back=0.):
        s.flat([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], o, mat, tint); q = lambda u, z, f: s.p(u, z, f)
        for a, b, c, d, k in (((u0, z1, o), (u1, z1, o), (u1, z1, back), (u0, z1, back), 1.05), ((u0, z0, back), (u1, z0, back), (u1, z0, o), (u0, z0, o), .45), ((u0, z0, back), (u0, z0, o), (u0, z1, o), (u0, z1, back), .9), ((u1, z0, o), (u1, z0, back), (u1, z1, back), (u1, z1, o), .9)): s.m.add([q(*a), q(*b), q(*c), q(*d)], [[0, 1, 2, 3]], mat, tint=tuple(v * k for v in tint))
    def line(s, pts, w, o, mat='stone', tint=LIME, back=0.):
        """Moulding along a rising or curved line, w thick upwards."""
        for (u0, z0), (u1, z1) in zip(pts, pts[1:]): s.flat([(u0, z0), (u1, z1), (u1, z1 + w), (u0, z0 + w)], o, mat, tint); s.m.add([s.p(u0, z0 + w, o), s.p(u1, z1 + w, o), s.p(u1, z1 + w, back), s.p(u0, z0 + w, back)], [[0, 1, 2, 3]], mat, tint=tint); s.m.add([s.p(u0, z0, back), s.p(u1, z1, back), s.p(u1, z1, o), s.p(u0, z0, o)], [[0, 1, 2, 3]], mat, tint=tuple(v * .5 for v in tint))
    def wall(s, z0, z1, holes, tint, frame=LIME): pierced(s.m, s.a, s.a + s.d * s.L, z0, z1, [(u / s.L, w, a, b, rise, sash) for u, w, a, b, rise, sash in holes], 'matte', tint, .35, frame)

def urn(w, u, z, h, o=-.4):
    x, y, _ = w.p(u, 0, o); a = np.arange(5) * math.tau / 5; prof = [(.30, 0), (.20, .30), (.46, .36), (.20, .42), (.17, .62), (.38, .67), (.20, .72), (.30, .84), (0, 1)]
    w.m.add([(x + q * math.cos(k), y + q * math.sin(k), z + t * h) for q, t in prof for k in a], [[j * 5 + i, j * 5 + (i + 1) % 5, j * 5 + 5 + (i + 1) % 5, j * 5 + 5 + i] for j in range(len(prof) - 1) for i in range(5)], 'stone', True, tint=tuple(v * .82 for v in LIME))

def church(m):
    B = L['Sao Domingos front']; w = Wall(m, *B['front']); W, c, ev, rg = w.L, w.L / 2, B['eave'], B['ridge']; side = 8.0
    w.wall(-.2, 8.6, [(c - side, 1.9, .2, 4.2, .3, False), (c, 2.9, .2, 6.2, 1.2, False), (c + side, 1.9, .2, 4.2, .3, False)], WHITE); w.wall(8.6, ev, [(c - side, 1.5, 10.2, 13.0, .15, True), (c, 1.8, 10.4, 13.6, .5, True), (c + side, 1.5, 10.2, 13.0, .15, True)], WHITE)
    for u in (c - side, c, c + side):                       # broken pediments over doors and windows
        for z, h in ((13.35 + .55 * (u == c), 1.5 + .3 * (u == c)), (4.9 + 1.8 * (u == c), 1.9 + 1.0 * (u == c))): w.bar(u - h, u + h, z, z + .22, .40); w.line([(u - h, z + .22), (u - h * .5, z + .62), (u - .12, z + .80)], .16, .40); w.line([(u + .12, z + .80), (u + h * .5, z + .62), (u + h, z + .22)], .16, .40)
    for u in (c - 3.0, c - 2.1, c + 2.1, c + 3.0): tube(m, [w.p(u, z, .9) for z in (-.1, .9, .95, 8.4)], [.42, .42, .30, .26], 'stone', 5, tint=LIME)
    w.bar(c - 3.7, c + 3.7, 8.4, 9.1, 1.4); w.bar(c - 3.7, c + 3.7, 10.1, 10.28, 1.4, back=1.2); [w.flat([(u - .09, 9.1), (u + .09, 9.1), (u + .09, 10.1), (u - .09, 10.1)], 1.3, 'stone', LIME) for u in np.linspace(c - 3.55, c + 3.55, 15)]
    for u0, u1 in ((0, 1.25), (1.7, 2.3), (W - 2.3, W - 1.7), (W - 1.25, W)): w.bar(u0, u1, -.2, ev - .9, .16)
    for z0, z1, o in ((ev - 1.5, ev - 1.3, .22), (ev - .9, ev - .5, .35), (ev - .5, ev - .22, .62), (ev - .22, ev, .80)): w.bar(-o, W + o, z0, z1, o)
    curve = [(1.9, ev), (2.05, ev + .9), (2.9, ev + 2.0), (4.0, ev + 3.4), (4.8, ev + 5.2), (5.1, ev + 7.0), (5.2, ev + 8.3)]; peak = [(8.3, ev + 8.4), (c, rg)]; flip = lambda p: [(W - u, z) for u, z in p[::-1]]      # curved shoulders, then the pointed gable (1455)
    hole = [(c + 2.0 * math.cos(a), ev + 3.4 + 2.0 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi * 1.5, 17)]; right = flip(curve); body = [(W - 1.9, ev), *right[::-1][1:], (W - 8.3, ev + 8.4), (c, rg)]
    w.flat([(c, ev), *body, *hole[8::-1]], 0, 'matte', WHITE); w.flat([(c, rg), *[(W - u, z) for u, z in body[::-1][1:]], (c, ev), *hole[16:7:-1]], 0, 'matte', WHITE)
    w.flat(hole[:-1], -.3, 'gloss', DARK); ring = [(c + 2.3 * (u - c) / 2.0, ev + 3.4 + (z - ev - 3.4) * 1.15) for u, z in hole]; [w.flat([hole[i], ring[i], ring[i + 1], hole[i + 1]], .10, 'stone', LIME) for i in range(14)]
    for k in np.linspace(-1.5, 1.5, 6): h = math.sqrt(4 - k * k); w.flat([(c + k - .05, ev + 3.4 - h), (c + k + .05, ev + 3.4 - h), (c + k + .05, ev + 3.4 + h), (c + k - .05, ev + 3.4 + h)], -.26, 'matte', (.30, .30, .29)); w.flat([(c - h, ev + 3.35 + k), (c + h, ev + 3.35 + k), (c + h, ev + 3.45 + k), (c - h, ev + 3.45 + k)], -.25, 'matte', (.30, .30, .29))
    for p in (curve, flip(curve)): w.line(p, .30, .34, back=-.8)
    w.bar(4.9, W - 4.9, ev + 8.2, ev + 8.5, .45); w.line([(7.9, ev + 8.4), (c, rg)], .38, .55, back=-.8); w.line([(c, rg), (W - 7.9, ev + 8.4)], .38, .55, back=-.8); [w.bar(*sorted((u, u + e)), ev, ev + 8.2, .14) for u, e in ((5.3, .8), (W - 5.3, -.8), (7.6, .4), (W - 7.6, -.4))]
    x, y, _ = w.p(c, 0, .1); ball(m, (x, y, ev + 7.3), (.32, 1.15, 1.45), 'stone', 8, 5, LIME); [ball(m, (*w.p(c + e, 0, .15)[:2], ev + z), (.2, .5, .6), 'stone', 6, 4, LIME) for e, z in ((-1.2, 7.9), (1.2, 7.9), (0, 8.9), (-1.0, 6.5), (1.0, 6.5))]
    for u, z, h in ((.7, ev, 5.8), (W - .7, ev, 5.8), (7.3, ev + 8.5, 4.6), (W - 7.3, ev + 8.5, 4.6)): urn(w, u, z, h)
    for u, k in ((5.8, 1), (W - 5.8, -1)): w.line([(u - k * .75 * math.cos(q), ev + 8.6 + .85 * math.sin(q)) for q in (np.linspace(0, 2.6, 6) if k > 0 else np.linspace(2.6, 0, 6))], .34, .25, back=-.7)      # scrolls on the shoulders
    w.bar(c - 1.1, c + 1.1, rg - .4, rg + 1.0, .35, back=-.8); w.bar(c - .6, c + .6, rg + 1.0, rg + 2.5, .2, back=-.7); w.bar(c - .8, c + .8, rg + 2.5, rg + 2.7, .35, back=-.8); top = B['cross']; tube(m, [w.p(c, rg + 2.5, -.1), w.p(c, top, -.1)], .09, 'iron', 4); tube(m, [w.p(c - 1.0, top - 1.2, -.1), w.p(c + 1.0, top - 1.2, -.1)], .08, 'iron', 4)
    Q = lambda u, z, back: w.p(u, z, -back)                  # nave behind the front: long red roof (1058)
    tiled(m, [Q(1.0, ev - .4, .3), Q(c, rg - 2.6, .3), Q(c, rg - 2.6, 44), Q(1.0, ev - .4, 44)][::-1], (.92, .9, .9)); tiled(m, [Q(W - 1.0, ev - .4, 44), Q(c, rg - 2.6, 44), Q(c, rg - 2.6, .3), Q(W - 1.0, ev - .4, .3)][::-1], (.92, .9, .9))
    for u in (0, W): slab(m, *((Q(u, 0, 44)[:2], Q(u, 0, 0)[:2]) if u == 0 else (Q(u, 0, 0)[:2], Q(u, 0, 44)[:2])), -.2, ev - .2, 'matte', WHITE)
    m.add([Q(0, ev, 44), Q(W, ev, 44), Q(c, rg - 2.6, 44)], [[0, 1, 2], [2, 1, 0]], 'matte', tint=WHITE)
    m.add([Q(1.9, ev, .8), Q(W - 1.9, ev, .8), Q(W - 5.2, rg - 2.5, .8), Q(c, rg, .8), Q(5.2, rg - 2.5, .8)], [[4, 3, 2, 1, 0]], 'matte', tint=WHITE)

def cream(m):
    """Ground floor and three floors, four bays; the shop front is left dark."""
    B = L['cream house left of the church']; o = B['outline']; w = Wall(m, o[1], o[0]); W, ev, t = w.L, B['eave'], (.60, .53, .38); bays = [W - u for u in (1.5, 4.7, 7.8, 11.1)]
    w.flat([(0, -.2), (W, -.2), (W, 3.5), (0, 3.5)], 0, 'matte', LIME); [w.flat([(u - .85, 0), (u + .85, 0), (u + .85, 3.0), (u - .85, 3.0)], .02, 'gloss', DARK) for u in bays]
    for z0, z1, a, b, rise, wd in ((3.5, 7.3, 4.0, 6.9, .02, 1.15), (7.3, 11.2, 7.9, 10.5, .02, 1.15), (11.2, ev, 12.6, 14.4, .3, 1.1)): w.wall(z0, z1, [(u, wd, a, b, rise, z0 > 0) for u in bays], t)
    for u0, u1 in ((0, .6), (W - .6, W)): w.bar(u0, u1, 0, ev - .3, .10)
    w.bar(-.2, W + .2, ev - .35, ev, .45); [w.bar(0, W, z, z + .18, .12) for z in (3.4, 7.3)]
    for u in bays:
        for z in (3.75, 7.65):
            w.bar(u - .95, u + .95, z - .12, z, .50); [w.flat([(u - .95, z + k), (u + .95, z + k), (u + .95, z + k + .05), (u - .95, z + k + .05)], .49, 'iron', (1, 1, 1)) for k in (.08, .95)]; [w.flat([(u - .93 + i * .61, z), (u - .90 + i * .61, z), (u - .90 + i * .61, z + .95), (u - .93 + i * .61, z + .95)], .48, 'iron', (1, 1, 1)) for i in range(4)]
    P = [np.array(p) for p in o]; mid = lambda a, b: (*((a + b) / 2), ev + 2.6); e = lambda p: (*p, ev); f, g = mid(P[1], P[0]), mid((P[2] + P[3]) / 2, P[4])
    tiled(m, [e(P[1]), e(P[0]), f]); tiled(m, [e(P[0]), e(P[4]), g, f]); tiled(m, [e(P[2]), e(P[1]), f]); tiled(m, [e(P[3]), e(P[2]), f, g]); tiled(m, [e(P[4]), e(P[3]), g])
    for a, b in ((P[2], P[1]), (P[3], P[2]), (P[4], P[3]), (P[0], P[4])): slab(m, tuple(a), tuple(b), -.2, ev, 'matte', t)

def ground(x, y): return min(16, x - 239) + 70 * min(1, max(0, (x - 255) / 178)) ** 1.15 - .0011 * (y + 125) ** 2 * (x > 300) + 1.6 * math.sin(x * .07 + y * .05)
def castle(m):
    """Towers and wall with square merlons, a belt of dark trees, rows of houses down the hill (1009); a bit of air in every colour."""
    xs, ys = (239, 255, 300, 345, 390, 450), np.linspace(-225, 25, 7); n = len(ys); m.add([(x, y, ground(x, y)) for x in xs for y in ys], [[i * n + j, i * n + n + j, i * n + n + j + 1, i * n + j + 1] for i in range(len(xs) - 1) for j in range(n - 1)], 'matte', True, tint=[HAZE((.050, .062, .026) if r.random() < .7 else (.12, .11, .065)) for _ in range(len(xs) * n)])
    B = L['castle']; T, foot = B['tower_top'], B['wall_foot']; rub = lambda k=1.: HAZE(tuple(k * v * r.uniform(.94, 1.06) for v in (.66, .57, .42)))
    def teeth(a, b, z, pitch=2.3): a, b = np.array(a, float), np.array(b, float); k = max(2, round(np.linalg.norm(b - a) / pitch)); [slab(m, tuple(a + (b - a) * (i + .02) / k), tuple(a + (b - a) * (i + .58) / k), z, z + 1.5, 'masonry', rub()) for i in range(k)]
    P = [(463, -74), (468, -100), *map(tuple, B['towers']), (446, -205)]
    for i, (a, b) in enumerate(zip(P, P[1:])): z = (87, 90, 92, 91.5, 89)[i]; slab(m, a, b, foot - 14, z, 'masonry', rub(.92)); teeth(a, b, z)
    for (x, y), w, top in zip(B['towers'], (9.5, 8.5, 13), (T, T + 1.5, T - 1)):
        block(m, x - 2, y, w, w, foot - 14, top, 'masonry', rub()); c = [(x - 2 + a * w / 2, y + b * w / 2) for a, b in ((-1, 1), (-1, -1), (1, -1), (1, 1))]; [teeth(p, q, top, 2.2) for p, q in zip(c[:2], c[1:3])]
        m.add([(x - 2.1 - w / 2, y + k, top - 9 + h) for k, h in ((.35, 0), (-.35, 0), (-.35, 2.2), (.35, 2.2))], [[0, 1, 2, 3]], 'matte', tint=HAZE(DARK))
    block(m, 466, -100, 5, 5, foot - 10, T - 5, 'masonry', rub()); m.add([(466 + a, -100 + b, T - 5) for a, b in ((-3, 3), (-3, -3), (3, -3), (3, 3))] + [(466, -100, T - 2.6)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], NEW, tint=(.7, .7, .7))
    for (x, y), t in zip(B['towers'], (((.03, .16, .05), (.42, .03, .02)), ((.6, .6, .6),) * 2)):
        tube(m, [(x, y, T), (x, y, T + 13)], .10, 'matte', 3, tint=(.5, .5, .5))
        for i, c in enumerate(t): m.add([(x, y - k, T + z) for k, z in ((i * 1.6, 10.4 - .2 * i), (i * 1.6 + 1.6, 10.2 - .5 * i), (i * 1.6 + 1.6, 12.4 - .5 * i), (i * 1.6, 12.8 - .2 * i))], [[0, 1, 2, 3], [3, 2, 1, 0]], 'matte', tint=c)
    n = 118; y = np.linspace(-20, -192, n); crest = np.zeros(n); V, C = [], []      # belt of dark trees below the wall: a sheet whose upper edge follows round crowns, seen from the west only
    for _ in range(34): c, w = r.uniform(-192, -20), r.uniform(3, 7.5); crest = np.maximum(crest, w * r.uniform(.15, .45) + w * .55 * np.sqrt(np.clip(1 - ((y - c) / w) ** 2, 0, 1)))
    for k, out in ((0, 0), (.6, 5), (1, 2)):
        for u, h in zip(y, crest): x = 432 - .05 * abs(u + 125); V.append((x - out + r.uniform(-1.2, 1.2), u + r.uniform(-.5, .5), ground(x, u) - 1.5 + k * (h + 1.5) * r.uniform(.9, 1.06))); C.append(HAZE(tuple((.45 + .75 * k) * r.uniform(.55, 1.45) * v for v in (.040, .056, .022))))
    m.add(V, [[q * n + i, q * n + i + 1, q * n + n + i + 1, q * n + n + i] for q in (0, 1) for i in range(n - 1)], 'matte', True, tint=C)
    for x in (380, 353, 326, 299, 272, 246):      # houses climb the hill in rows, fronts to the west
        y = -166 + r.uniform(0, 8)
        while y < -48:
            w, h, d = r.uniform(13, 25), r.uniform(8, 13) + 8 * (x < 280), 10; g = ground(x, y + w / 2) - 2; e = g + h; c = HAZE(r.choice(((.55, .53, .48), (.60, .58, .53), (.48, .46, .42), (.56, .50, .38), (.52, .49, .43), (.50, .36, .32), (.40, .45, .50), (.60, .57, .50)))); a, b = (x, y + w), (x, y)
            slab(m, a, b, g - 6, e, 'matte', c); k = r.uniform(.6, 1.05); t = tuple(k * v for v in HAZE((.80, .84, .88), .22)); tiled(m, [(x - .5, y + w + .3, e), (x - .5, y - .3, e), (x + d / 2, y - .3, e + 2.8), (x + d / 2, y + w + .3, e + 2.8)], t)
            f = y + w / 2 < -93; s = y + w if f else y; q = [(x, s, g - 6), (x + d, s, g - 6), (x + d, s, e), (x + d / 2, s, e + 2.7), (x, s, e)]; m.add(q[::-1] if f else q, [[0, 1, 2, 3, 4]], 'matte', tint=tuple(v * .85 for v in c))      # only the gable that the square can see
            nw = int(w / 4.1)
            for fl in range(4 if x < 250 else 3 if x < 280 else 2 if x < 330 else 1):
                for i in range(nw): u = y + w * (i + .5) / nw; z = e - 2.6 - 3.1 * fl; m.add([(x - .08, u + .5, z), (x - .08, u - .5, z), (x - .08, u - .5, z + 1.7), (x - .08, u + .5, z + 1.7)], [[0, 1, 2, 3]], 'matte', tint=HAZE((.05, .055, .06)))
            y += w + (0 if r.random() < .7 else r.uniform(2, 9))
FAR = dict(far_church=church, far_cream=cream, far_castle=castle)
