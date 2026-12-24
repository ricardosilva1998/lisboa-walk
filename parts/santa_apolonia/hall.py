# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Santa Apolónia inside and before the door: train hall, entrance hall, tracks out to our border, glass shelter -> hall.glb, data/solid.json (what one bumps into). No Blender: kit.py of Terreiro do Trigo writes the file.
Frame of station.py: o metres out of the front, y from the north corner; F = floor (laser: platforms -5.7, ballast -6.36, roof 2.5 at the walls, 5.0 at the ridge). Looks: Wikimedia photos 635 (2015, walls blue then), 45 (2024), 252 (2025), shelter 614 and 177.
uv run -q --with numpy --with scipy --with shapely --with pillow python parts/santa_apolonia/hall.py      after floors.py"""
import json, math, pathlib, struct, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from floors import A, D, E, F, ME, MID, PIT, PLAT, ROOFED, STATION, U, W_IN, frame, world
import indoor
from kit import MATS, Front, Model, arch, beam, write
ORANGE, TEAL = (.66, .10, .018), (.035, .075, .08); RED, STONE, DARK, CREAM, WHITE, STEEL = (.34, .062, .072), (.66, .635, .575), (.09, .09, .095), (.56, .54, .48), (.74, .74, .71), (.33, .34, .35)
MATS['sky'] = MATS['lamp'] = ((1, 1, 1), .6, None, None, 1); GLOW = dict(sky=1., lamp=1.6)      # milky roof glass and lamps shine by themselves
P = lambda o, y, z: (*(A + U * o + D * y), z); front = lambda m, a, b: Front(m, P(*a, 0)[:2], P(*b, 0)[:2])
Y0, Y1 = W_IN; BACK, CROSS, VEST, SEAM = -156., -17.9, -17.1, 25.235      # hall from CROSS to BACK, entrance hall from VEST to -.6
def hexa(m, mat, c, col, skip=()):
    """Eight corners: four below, four above, both in the same turn."""
    c = np.array([P(*q) for q in c]); mid = c.mean(0)
    for i, f in enumerate(((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))):
        if i in skip: continue
        q = c[list(f)]; n = np.cross(q[1] - q[0], q[2] - q[0]); m.quad(mat, *(q if n @ (q.mean(0) - mid) > 0 else q[::-1]), col=col)
def bx(m, mat, o0, o1, y0, y1, z0, z1, col, skip=()): hexa(m, mat, [(o0, y0, z0), (o1, y0, z0), (o1, y1, z0), (o0, y1, z0), (o0, y0, z1), (o1, y0, z1), (o1, y1, z1), (o0, y1, z1)], col, skip)
def reveal(f, h, deep, col):
    h = np.array(shapely.geometry.polygon.orient(Polygon(h)).exterior.coords)
    for p, q in zip(h, h[1:]):
        if min(p[1], q[1]) > F + .01 or abs(p[0] - q[0]) < .01: f.m.quad('stone', f.at(*p), f.at(*q), f.at(*q, -deep), f.at(*p, -deep), col=col)
def long_wall(m, a, b):
    f = front(m, a, b); n = 36; s = f.L / n; H = []
    for i in range(n):
        c = s * (i + .5); door = i % 2 == 0; H += [arch(c - .85, c + .85, F + (0 if door else 1.2), F + 3.5, .85, 7), arch(c - .48, c + .48, F + 5.2, F + 6.4, 0)]
        f.bars('plain', H[-2], 2, 5 if door else 3, -.2, .05, TEAL if door else DARK); f.bars('plain', H[-1], 2, 2, -.2, .05, WHITE); f.surround('stone', H[-2], .3, .05, STONE, not door); f.surround('stone', H[-1], .2, .04, STONE)
    f.wall('plaster', F - .1, F + 8.6, H, RED, .24, rcol=STONE)
    for i in range(n + 1): f.box('stone', max(0, s * (i - .5) + 1.15), min(f.L, s * (i + .5) - 1.15), F, F + 1.3, 0, .05, STONE, under=False); i % 2 and i < n and f.box('stone', s * (i + .5) - 1.15, s * (i + .5) + 1.15, F, F + .9, 0, .05, STONE, under=False)
    f.box('stone', 0, f.L, F + 7.45, F + 7.75, 0, .2, STONE, ends=False)
def roof(m):
    z = lambda y: 5.0 - abs(y - SEAM) * 2.35 / (SEAM - Y0); G_ = 5.6      # half width of the glazed strip
    for s in (-1, 1):
        e, g = (Y0 if s < 0 else Y1), SEAM + s * G_
        for o0, o1 in zip(np.linspace(BACK, CROSS, 10), np.linspace(BACK, CROSS, 10)[1:]):
            hexa(m, 'plain', [(o0, e, z(e) - .06), (o1, e, z(e) - .06), (o1, g, z(g) - .06), (o0, g, z(g) - .06), (o0, e, z(e) + .06), (o1, e, z(e) + .06), (o1, g, z(g) + .06), (o0, g, z(g) + .06)], CREAM, (1, 3, 5)); hexa(m, 'plain', [(o0, e, z(e) + .02), (o1, e, z(e) + .02), (o1, g, z(g) + .02), (o0, g, z(g) + .02), (o0, e, z(e) + .06), (o1, e, z(e) + .06), (o1, g, z(g) + .06), (o0, g, z(g) + .06)], (.30, .31, .32), (0, 3, 5)); hexa(m, 'sky', [(o0, g, z(g) - .03), (o1, g, z(g) - .03), (o1, SEAM, 4.97), (o0, SEAM, 4.97), (o0, g, z(g) + .03), (o1, g, z(g) + .03), (o1, SEAM, 5.03), (o0, SEAM, 5.03)], WHITE, (2, 3, 4, 5))
        for y in np.linspace(e, g, 7)[1:]: bx(m, 'plain', BACK, CROSS, y - .05, y + .05, z(y) - .24, z(y) - .07, CREAM, (1, 3, 5))      # purlins
        for y in np.linspace(g, SEAM, 6)[1:-1]: bx(m, 'plain', BACK, CROSS, y - .025, y + .025, z(y) - .10, z(y) - .03, WHITE, (1, 3, 5))
        for o in np.arange(BACK + .5, CROSS, 1.28): hexa(m, 'plain', [(o - .025, g, z(g) - .12), (o + .025, g, z(g) - .12), (o + .025, SEAM, 4.88), (o - .025, SEAM, 4.88), (o - .025, g, z(g) - .04), (o + .025, g, z(g) - .04), (o + .025, SEAM, 4.96), (o - .025, SEAM, 4.96)], WHITE, (1, 2, 4))
        for o in np.arange(BACK + .3, CROSS - 1, 7.67):      # the white beams: web, wide flange below, foot on the wall
            for w, a, b in ((.06, .70, .10), (.17, .78, .70)): hexa(m, 'plain', [(o - w, e, z(e) - a), (o + w, e, z(e) - a), (o + w, SEAM, 5 - a), (o - w, SEAM, 5 - a), (o - w, e, z(e) - b), (o + w, e, z(e) - b), (o + w, SEAM, 5 - b), (o - w, SEAM, 5 - b)], WHITE, (2, 4))
            bx(m, 'stone', o - .25, o + .25, *sorted((e, e - s * .35)), F + 7.75, z(e) - .7, STONE)
    bx(m, 'plain', BACK, CROSS, SEAM - .12, SEAM + .12, 4.62, 4.95, WHITE, (1, 3, 5))
def cross(m):      # five arches between entrance hall and trains
    f = front(m, (CROSS, Y1), (CROSS, Y0)); H = [arch(Y1 - c - 1.35, Y1 - c + 1.35, F, F + 4.4, 1.35, 12) for c in MID]; f.face('plaster', shapely.union_all([box(0, F - .1, f.L, F + 8.6)]).difference(shapely.union_all([Polygon(h) for h in H])), 0, RED)
    g = front(m, (VEST, 15.6), (VEST, 34.9)); K = [arch(c - 15.6 - 1.35, c - 15.6 + 1.35, F, F + 4.4, 1.35, 12) for c in MID]; g.face('plain', box(0, F, g.L, F + 6).difference(shapely.union_all([Polygon(h) for h in K])), 0, WHITE)
    for h in H: reveal(f, h, CROSS - VEST if CROSS > VEST else VEST - CROSS, STONE); f.surround('stone', h, .38, .05, STONE, False)
    for h in K: g.surround('stone', h, .38, .05, STONE, False)
def entrance(m):
    b = front(m, (-.6, 34.9), (-.6, 15.6)); H = [arch(34.9 - c - 1.15, 34.9 - c + 1.15, F, F + 4.55, 1.15, 10) for c in MID]; b.face('plain', box(0, F, b.L, F + 6).difference(shapely.union_all([Polygon(h) for h in H])), 0, WHITE); [b.surround('stone', h, .3, .04, STONE, False) for h in H]
    n = front(m, (-.6, 15.6), (VEST, 15.6)); H = [arch(c - 1.3, c + 1.3, F, F + 4.4, 1.3, 10) for c in np.linspace(2.3, n.L - 2.3, 4)]; n.wall('plain', F, F + 6, H, WHITE, .3, rcol=STONE); [(n.surround('stone', h, .35, .05, STONE, False), n.bars('plain', h, 4, 6, -.25, .05, DARK)) for h in H]
    t = front(m, (VEST, 34.9), (-.6, 34.9)); desk = [(1.5, F + 1.05), (t.L - 1.5, F + 1.05), (t.L - 1.5, F + 2.7), (1.5, F + 2.7)]; t.wall('plain', F, F + 6, [desk], WHITE, .5, rcol=STONE); t.bars('plain', desk, 9, 1, -.05, .06, STEEL); t.box('stone', 1.2, t.L - 1.2, F, F + 1.05, 0, .35, (.42, .33, .28)); t.box('stone', 1.2, t.L - 1.2, F + 2.7, F + 3.5, 0, .12, (.42, .33, .28))      # ticket windows
    m.quad('plain', P(-.6, 15.6, F + 6), P(VEST, 15.6, F + 6), P(VEST, 34.9, F + 6), P(-.6, 34.9, F + 6), col=WHITE)
    os, ys = np.linspace(VEST, -.6, 6), np.linspace(15.6, 34.9, 7)
    for o in os[1:-1]: bx(m, 'plain', o - .22, o + .22, 15.6, 34.9, F + 5.5, F + 6, WHITE, (1, 2, 4))
    for y in ys[1:-1]: bx(m, 'plain', VEST, -.6, y - .22, y + .22, F + 5.52, F + 6, WHITE, (1, 3, 5))
    for o in (os[1:] + os[:-1]) / 2:
        for y in (ys[1:] + ys[:-1]) / 2: bx(m, 'lamp', o - .45, o + .45, y - .45, y + .45, F + 5.9, F + 5.97, WHITE, (1,))
def tracks(m):
    from floors import height
    def z(o, y):
        if BACK < o < -28: return -6.36
        q = height(*P(o, y, 0)[:2]); return -6.33 if q is None else min(q[0], -6.0)
    T = json.loads((ME / 'data/tracks.json').read_text())['tracks']; out = shapely.transform(OUT_(), lambda c: np.c_[(c - A) @ U, (c - A) @ D]); n = 0
    for t in T:
        g = LineString(t['p']).intersection(out.buffer(-.3).intersection(box(-400, -5, -28.6, 60)))
        for l in getattr(g, 'geoms', [g]):
            if l.geom_type != 'LineString' or l.length < 3: continue
            s = np.linspace(0, l.length, max(2, round(l.length / 6) + 1)); q = np.array([l.interpolate(v).coords[0] for v in s]); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; k = np.c_[-d[:, 1], d[:, 0]]; h = np.array([z(*v) for v in q])
            for e in (-.87, .87):
                for w, a, b, col in ((.036, .10, .22, (.42, .38, .35)), (.075, .06, .10, (.16, .10, .07))):
                    for i in range(len(q) - 1): u, v = q[i] + k[i] * e, q[i + 1] + k[i + 1] * e; hexa(m, 'plain', [(*(u - k[i] * w), h[i] + a), (*(u + k[i] * w), h[i] + a), (*(v + k[i + 1] * w), h[i + 1] + a), (*(v - k[i + 1] * w), h[i + 1] + a), (*(u - k[i] * w), h[i] + b), (*(u + k[i] * w), h[i] + b), (*(v + k[i + 1] * w), h[i + 1] + b), (*(v - k[i + 1] * w), h[i + 1] + b)], col, (0, 2, 4))
            for v in np.arange(.4, l.length, .62):
                c = np.array(l.interpolate(v).coords[0]); i = min(int(v / l.length * (len(q) - 1)), len(q) - 2); a, b = d[i] * .13, k[i] * 1.3; r = np.interp(v, s, h); n += 1; hexa(m, 'plain', [(*(c + x * a + y * b), r + w) for w in (-.05, .06) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (.25, .24, .22), (0, 2, 4) if abs(c[0]) > 100 else (0,))
    print(n, 'sleepers')
    for back, y in ((0, 20.34), (0, 29.72), (-135.2, 6.05), (-135.2, 9.67), (-137.6, 40.6), (-137.6, 44.3)):      # buffers after photos 168 and 09: orange frame, two plates; steel rail before them
        bx_ = lambda a, b, *r: bx(m, 'plain', a + back, b + back, *r); hexa_ = lambda c, col: hexa(m, 'plain', [(o + back, y_, z_) for o, y_, z_ in c], col)
        for s in (-.87, .87): bx_(-29.6, -29.3, y + s - .14, y + s + .14, -6.3, F + .75, ORANGE); hexa_([(-29.3, y + s - .1, -6.3), (-27.9, y + s - .1, -6.3), (-27.9, y + s + .1, -6.3), (-29.3, y + s + .1, -6.3), (-29.3, y + s - .1, F + .6), (-29.1, y + s - .1, F + .6), (-29.1, y + s + .1, F + .6), (-29.3, y + s + .1, F + .6)], ORANGE); bx_(-30.05, -29.7, y + s - .2, y + s + .2, F + .12, F + .52, DARK)
        bx_(-29.7, -29.3, y - 1.25, y + 1.25, F + .08, F + .55, ORANGE)
        for z0 in (.5, 1.0): bx_(-27.05, -27.0, y - 1.9, y + 1.9, F + z0 - .025, F + z0 + .025, STEEL)
        for v in (-1.9, 0, 1.9): bx_(-27.05, -27.0, y + v - .025, y + v + .025, F, F + 1.0, STEEL)
    for y in (22.3, 27.0): bx(m, 'plain', -73, -28.2, y, y + .15, F - .01, F + .01, (.72, .50, .06))      # yellow line along both edges of the middle platform (photos 635, 07)
def furniture():
    """parts/props/station_hall.glb (small-objects) placed after photos 635 and 07: name, o, y, way of its front, half width, half depth. Machines and clocks at the piers, benches under the windows."""
    s = (CROSS - BACK) / 36; pier = lambda i: CROSS - s * i; window = lambda i: CROSS - s * (i + .5); L = [('st_sign', -26., 19.4, 'u', .65, .18), ('st_sign_b', -26., 30.6, 'u', .65, .18)]
    for o in (-28.8, -95.): L += [('st_screen_post', o, 17., '-u', 0, 0), ('st_screen_post', o, 33.4, 'u', 0, 0)]      # arm towards the wall
    L += [('st_drinks', pier(i), Y0 + .54, 'd', .5, .46) for i in (3, 4)] + [('st_tickets', pier(i), Y1 - .46, '-d', .42, .37) for i in (3, 4)]
    L += [('st_bench', window(i), Y0 + .44, 'd', .9, .36) for i in (5, 9, 13, 17, 23, 29)] + [('st_bench', window(i), Y1 - .44, '-d', .9, .36) for i in (7, 11, 15, 19, 25, 31)]
    return L + [('st_clock', pier(i), Y0 + .05, 'd', 0, 0) for i in (8, 22)] + [('st_clock', pier(i), Y1 - .05, '-d', 0, 0) for i in (8, 22)]
def covered(m):
    """Platforms outside the hall, photos 168, 08, 09 (ground plan: OpenStreetMap; heights by eye): thin concrete roof, higher at its edges, on one row of round columns with ring bands; lamps along the columns; the two outer ones end at a wall. -> feet of the columns"""
    feet = []; end = ROOFED + 1; grey, under, stone = (.50, .49, .45), (.33, .32, .29), (.34, .28, .17)
    for y0, y1, wall in ((10.5, 20.5, 0), (29., 39.9, 0), (-.5, 5., -1), (45., 51., 1)):
        S = []
        for o in np.arange(BACK - (.7 if not wall else 1.2), end, -4.5):
            c = LineString([(o, y0), (o, y1)]).intersection(PLAT).bounds; assert c, (o, y0); a, b = c[1], c[3]; mid = (a + b) / 2 if not wall else a + .5 if wall < 0 else b - .5; S.append((o, a + .3 if wall >= 0 else a - .1, mid, b - .3 if wall <= 0 else b + .1))
        high = lambda k: F + (3.0 if k == 2 or wall and (k == 1) == (wall < 0) else 3.55)      # flat over the wall side
        for i, (p, q) in enumerate(zip(S, S[1:])):
            for k in (1, 2):
                l = [(p[0], p[k], high(k)), (q[0], q[k], high(k)), (q[0], q[k + 1], high(k + 1)), (p[0], p[k + 1], high(k + 1))]; hexa(m, 'plain', [*l, *((o, y, F + 3.62 if z > F + 3.1 else F + 3.4) for o, y, z in l)], grey, (0, 2, 4)); quad = [P(*v) for v in l]; m.quad('plain', *quad, col=under)
            bx(m, 'lamp', q[0] + .4, p[0] - .4, p[2] + .34, p[2] + .44, F + 2.88, F + 2.98, (1, .96, .86), (1,))
        for o, a, c, b in (S[0], S[-1]):
            for u, v in ((a, c), (c, b)): z = [high(k) for k in ((1, 2) if u == a else (2, 3))]; e = [P(o, u, z[0]), P(o, v, z[1]), P(o, v, F + (3.62 if z[1] > F + 3.1 else 3.4)), P(o, u, F + (3.62 if z[0] > F + 3.1 else 3.4))]; m.quad('plain', *(e if o == S[0][0] else e[::-1]), col=grey)
        for o, a, c, b in S[1:]:
            feet.append((o + .6, c)); x = P(o + .6, c, 0)[:2]; beam(m, 'plain', (*x, F), (*x, F + 3.05), .3, stone, 12); [beam(m, 'plain', (*x, F + h), (*x, F + h + .07), .325, (.22, .17, .09), 12) for h in (.2, .42, .64)]
        if wall:      # wall behind the outer platforms, photo 168 on the right, 09 on the right: pale stone foot, paint above. Its colour in 2022 is a guess
            for p, q in zip(S, S[1:]): u, v = (p[1], q[1]) if wall < 0 else (p[3], q[3]); [m.quad('plain', *(w if wall < 0 else w[::-1]), col=c_) for w, c_ in (([P(q[0], v, F), P(p[0], u, F), P(p[0], u, F + 1.45), P(q[0], v, F + 1.45)], (.36, .34, .30)), ([P(q[0], v, F + 1.45), P(p[0], u, F + 1.45), P(p[0], u, F + 3.4), P(q[0], v, F + 3.4)], (.40, .37, .31)))]; bx(m, 'plain', q[0], p[0], min(u, v) + (.02 if wall > 0 else -.27), max(u, v) + (.27 if wall > 0 else -.02), F - .6, F + 3.45, (.45, .43, .38))
        rim = [(p[0], p[1]) for p in S], [(p[0], p[3]) for p in S]      # yellow line 0.9 m from the edge
        for k, l in enumerate(rim):
            if wall < 0 and k == 0 or wall > 0 and k == 1: continue
            for p, q in zip(l, l[1:]): t = .6 if k == 0 else -.6; m.quad('plain', *[P(o, y, F + .012) for o, y in ((q[0], q[1] + t), (p[0], p[1] + t), (p[0], p[1] + t + .12), (q[0], q[1] + t + .12))], col=(.36, .25, .03))
    return feet
OUT_ = lambda: Polygon(json.loads((ME / 'place.json').read_text())['outline'])
def shelter(m):
    from floors import height
    y, z0 = 24.3, -5.78; pitch, n = 1.4, 13; o0 = 4.2; b, t, s = z0 + 2.35, z0 + 2.63, z0 + 2.68; bx(m, 'plain', o0, o0 + pitch * n, y - .09, y + .09, b, t, DARK); posts = [o0 + 1.2 + 3.95 * k for k in range(5)]
    for o in posts:
        g = height(*P(o, y, 0)[:2])[0]; bx(m, 'plain', o - .15, o + .15, y - .03, y + .03, g - .05, b, (.045, .04, .04)); [bx(m, 'plain', o + e - .02, o + e + .02, y - .12, y + .12, g - .05, b, (.045, .04, .04)) for e in (-.15, .15)]
    k = 8; W = np.linspace(0, math.pi, k + 1)
    for i in range(n):
        c = o0 + pitch * (i + .5); arc = [(c - .68 * math.cos(w), s + .52 * math.sin(w)) for w in W]
        for (a, u), (e, v) in zip(arc, arc[1:]):
            q = [P(a, y - 1.3, u), P(a, y + 1.3, u), P(e, y + 1.3, v), P(e, y - 1.3, v)]; m.quad('plain', *q, col=(.34, .37, .38)); m.quad('plain', *q[::-1], col=(.42, .45, .46))
            for r in (-1.3, 1.3): m.quad('plain', *(w_ := [P(a, y + r, u - .03), P(e, y + r, v - .03), P(e, y + r, v + .03), P(a, y + r, u + .03)]), col=DARK); m.quad('plain', *w_[::-1], col=DARK)
        for r in (-1.3, 1.3): bx(m, 'plain', c - .7, c + .7, y + r - .025, y + r + .025, s - .06, s, DARK)
    for i in range(n + 1): bx(m, 'plain', o0 + pitch * i - .03, o0 + pitch * i + .03, y - 1.3, y + 1.3, s - .06, s + .02, DARK)
    return posts, y
def glow(f):      # kit.py knows no shining materials
    b = f.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n])
    for q in j['materials']:
        for k, v in GLOW.items():
            if q['name'].endswith('_' + k): q['emissiveFactor'] = [min(1, v)] * 3; v > 1 and (q.setdefault('extensions', {}).update(KHR_materials_emissive_strength=dict(emissiveStrength=v)), j.setdefault('extensionsUsed', []).append('KHR_materials_emissive_strength'))
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); f.write_bytes(struct.pack('<4sII', b'glTF', 2, len(b) - n + len(t)) + struct.pack('<I4s', len(t), b'JSON') + t + b[20 + n:])
def solid(posts, y):
    """Walls with the free side on the left from a to b: the station without its open rooms, and the track pits."""
    free = shapely.union_all([box(BACK - 1, Y0 + .2, CROSS, Y1 - .2), box(VEST, 15.75, -.6, 34.4), *(box(-1, c - .57, 2, c + .57) for c in MID[1:4]), *(box(CROSS - .1, c - 1.35, VEST + .1, c + 1.35) for c in MID)]); S = shapely.union_all([STATION, box(0, 15.4, 1.2, 35.05), box(-85.7, -1.5, -48.7, E + 1.5)]).difference(free); W = []
    boards = [box(o - (d if 'u' in g else w), y_ - (w if 'u' in g else d), o + (d if 'u' in g else w), y_ + (w if 'u' in g else d)) for n, o, y_, g, w, d in furniture() if w]; posts = [*posts, *((o, y_) for n, o, y_, *_ in furniture() if n == 'st_screen_post')]
    way_ = dict(u=U, d=D); lay = [[n, *(round(float(v), 3) for v in P(o, y_, 0)[:2]), F, round(math.atan2(*(np.array((1, -1)) * way_[g[-1]] * (-1 if g[0] == '-' else 1))), 4)] for n, o, y_, g, *_ in furniture()]; (ME / 'data/hall_things.json').write_text(json.dumps(lay, separators=(',', ':')))
    edge = PLAT.buffer(.9, join_style='mitre').difference(shapely.union_all([PLAT, box(BACK, -20, 0, 90)]))
    for g, z0, z1 in [(S, -7.5, 13), (edge, -7.5, -5.0), (PIT.union(box(-27.8, 18, -27, 22)).union(box(-27.8, 27.7, -27, 31.6)), -7.5, -5.0), *((q, -7.5, -3.2) for q in boards)]:
        for p in getattr(g, 'geoms', [g]):
            p = shapely.geometry.polygon.orient(p, -1)
            for r in (p.exterior, *p.interiors):
                for a, b in zip(r.coords, r.coords[1:]):
                    if min(a[0], b[0]) <= BACK + .01 and g is not S and abs(a[0] - b[0]) < .01: continue
                    if math.dist(a, b) < .05: continue
                    n = np.array((-(b[1] - a[1]), b[0] - a[0])) / math.dist(a, b); assert not p.contains(Point(*(np.add(a, b) / 2 + n * .02))), 'free side is not free'; W.append([*(round(v, 2) for v in (*P(*a, 0)[:2], *P(*b, 0)[:2])), z0, z1])
    way = LineString([(12, 26.6), (3, MID[2]), (-40, MID[2]), (-70, MID[2])]); assert not way.intersects(S) and not way.intersects(PIT), 'the way in is shut'
    (ME / 'data/solid.json').write_text(json.dumps(dict(walls=W, posts=[[*(round(v, 2) for v in P(*(o if isinstance(o, tuple) else (o, y)), 0)[:2]), .2, -7, -3] for o in posts]), separators=(',', ':'))); print(len(W), 'walls', len(posts), 'posts')
if __name__ == '__main__':
    M = {k: Model() for k in ('hall_walls', 'hall_roof', 'entrance', 'tracks', 'platforms', 'shelter')}; long_wall(M['hall_walls'], (CROSS, Y0), (BACK, Y0)); long_wall(M['hall_walls'], (BACK, Y1), (CROSS, Y1)); cross(M['hall_walls']); roof(M['hall_roof']); entrance(M['entrance']); tracks(M['tracks']); feet = covered(M['platforms']); p = shelter(M['shelter']); [indoor.bake(M[k], frame, longest=v) for k, v in dict(hall_walls=4.5, hall_roof=20, entrance=2, tracks=9).items()]
    f = ME / 'hall.glb'; write(f, M, prefix='hall_'); glow(f); print({k: v.count() for k, v in M.items()}, round(f.stat().st_size / 1e6, 2), 'MB'); solid(p[0] + feet, p[1])
