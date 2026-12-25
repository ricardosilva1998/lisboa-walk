# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Basilica, convent, garden buildings, bandstand, gate and railing by plain code, no Blender. Measures: STUDY.md (its photo u is mirrored: here + u is the visitor's left).
sh: uv run -q --python 3.13 --with shapely --with numpy --with pillow --with scipy --with mapbox-earcut --with rasterio --with pyproj python parts/estrela/church.py [--far]      -> part.glb or far.glb (first ground.py)"""
import sys, math, json, pathlib, importlib.util as il
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE.parent / 'panteao')]
import whole as P0, numpy as np, shapely
from shapely import Polygon, Point
from kit import FAR, L, Mesh, box, lathe, tube, ball, skirt, pane, stand, run, plate, sweep, loft
from church import bars, cross          # parts/alfama/church.py, found through the kit
def mod(name, f): s = il.spec_from_file_location(name, f); m = il.module_from_spec(s); s.loader.exec_module(m); return m
sys.path.append(str(HERE.parent / 'carved')); S = mod('e_front', HERE.parent / 'carved/estrela.py')          # carved front set of the kit; its y = - our u
G = mod('e_ground', HERE / 'ground.py'); W, hat = G.W, G.hat
FLOOR, LEDGE, TOP, TERR = 64.30, 76.0, 84.6, 86.0; W1 = (1, 1, 1); OLD, PALE = (.80, .79, .76), (1.04, 1.03, 1.0)
LINE = [tuple(p) for p in G.CH['outline']]; LINE = LINE if Polygon(LINE).exterior.is_ccw else LINE[::-1]; D = ((-1775.9 - G.O[0]) * G.A[0] + (494.8 - G.O[1]) * G.A[1], (-1775.9 - G.O[0]) * G.B[0] + (494.8 - G.O[1]) * G.B[1])
WOMAN = (-1537., 632., G.POND[1] - .05, math.atan2(632 - G.PLAY.centroid.y, -1537 - G.PLAY.centroid.x))          # her back to the playground
TOWER = [(-12., -7.2), (11.5, -7.2)]
def hole(c, w, z0, zs, n=None, g=0.):
    """Opening with a round head, counterclockwise; zs = where the arch begins."""
    n = n or L(12, 6); a = w / 2 + g; return [(c + a, z0)] + [(c + a * math.cos(t), zs + a * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)] + [(c - a, z0)]
def rect(c, w, z0, z1): return [(c + w / 2, z0), (c + w / 2, z1), (c - w / 2, z1), (c - w / 2, z0)]
def opening(F, r, d, fill, frame=.26, tint=W1, grid=None, sill=True):
    """Reveal, filling and flat stone frame of one opening; returns the hole for the wall. Far: a dark pane on the wall."""
    if FAR: pane(F, r, [], .05, fill, tint); return None
    n = len(r); F.add([(0, *q) for q in r] + [(-d, *q) for q in r], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'trim', tint=(.8, .78, .74)); pane(F, r, [], -d, fill, tint)
    if frame: sweep(F, r, [(-.01, 0), (frame, 0), (frame, .09), (.03, .12)], 'trim', PALE)
    if sill and r[0][1] > FLOOR + .5: a, b = r[-1][0], r[0][0]; box(F, 0, .28, a - .4, b + .4, r[0][1] - .28, r[0][1] - .02, 'trim', .04)
    if grid: y0, y1, z0, z1 = min(q[0] for q in r), max(q[0] for q in r), r[0][1], max(q[1] for q in r); bars(F, y0, y1, z0, min(z1, r[1][1] + .02), -d + .02, *grid, mat='wood', r=.03)
    return r
def cut(kind, y, z):
    """Opening of the carved set (S.HOLE) at its place in the wall."""
    return [(y + a, z + b) for a, b in S.HOLE[kind]]
def upper(F, H, y):
    """Upper window: glass below, dark red wooden head."""
    r = cut('window', y, 77.3); H.append(opening(F, r, .4, 'wood' if FAR else 'glass', 0, (1.5, .5, .45) if FAR else W1, (4, 6), False))
    if not FAR: pane(F, [(y + .75, 79.95), *[q for q in r if q[1] > 80.05], (y - .75, 79.95)], [], -.33, 'wood', (1.5, .5, .45))
def pilaster(F, c, w, z0, z1, d=.2, plain=False):
    box(F, 0, d, c - w / 2, c + w / 2, z0, z1, 'trim', L(.02, 0))
    if FAR: return
    box(F, 0, d + .1, c - w / 2 - .1, c + w / 2 + .1, z0, z0 + .45, 'trim', .04)
    if plain: return          # its capital comes from the carved set
    for i, (za, zb, e) in enumerate(((z1 - 1.05, z1 - .95, .06), (z1 - .95, z1 - .5, .08), (z1 - .5, z1 - .14, .16), (z1 - .14, z1, .24))): box(F, 0, d + e, c - w / 2 - e, c + w / 2 + e, za, zb, 'trim', .05)
def vase(m, u, v, z, h):
    """Flame vase (photo 527)."""
    k = h / 3.2; lathe(m, [(a * k, b * k) for a, b in L([(.42, 0), (.42, .25), (.2, .4), (.16, .7), (.5, 1.1), (.56, 1.5), (.4, 1.75), (.46, 1.85), (.3, 2.), (.36, 2.35), (.22, 2.8), (.0, 3.2)], [(.42, 0), (.18, .5), (.55, 1.4), (.3, 2.), (.0, 3.2)])], (u, v, z), 'trim', L(12, 5), OLD)
def carved_vase(m, u, v, z, h): m.join(S.vase(h, 2), (u, v, z))
def mullions(F, c, w, z0, zs, d):
    """Iron grille of a doorway: bars, two rails and a fan in the round head."""
    if FAR: return
    n = 13; [tube(F, [(-d, c - w / 2 + w * i / n, z0), (-d, c - w / 2 + w * i / n, zs)], .018, 'iron', 3) for i in range(1, n)]; [box(F, -d - .03, -d + .03, c - w / 2, c + w / 2, z, z + .09, 'iron') for z in (z0 + .1, z0 + 1.1, zs - .12)]
    for t in np.linspace(0, math.pi, 11)[1:-1]: tube(F, [(-d, c + .25 * math.cos(t), zs + .25 * math.sin(t)), (-d, c + w / 2 * math.cos(t), zs + w / 2 * math.sin(t))], .02, 'iron', 3)
    for r in (.25, .62, w / 2 - .03): tube(F, [(-d, c + r * math.cos(t), zs + r * math.sin(t)) for t in np.linspace(0, math.pi, 13)], .025, 'iron', 4)
def door(F, H, c):
    r = cut('door', c, FLOOR + .02); H.append(opening(F, r, 1.3, 'wood', 0, (1.4, .55, .5), None)); mullions(F, c, 2.1, FLOOR + .02, FLOOR + 4.65, .35)
def wall(m, a, b, z0, z1, draw=None):
    """One stretch of the outline, a -> b with the building on the left; draw(F, H, width) puts on what it has."""
    w = math.dist(a, b); F = Mesh(); H = []; draw and draw(F, H, w); pane(F, [(0, z0), (w, z0), (w, z1), (0, z1)], [h for h in H if h], 0, 'stone'); stand(m, F, a, b)
def front(F, H, w):
    c = w / 2; [door(F, H, c + x) for x in (-4, 0, 4)]
    for x in (-3.85, 3.85): upper(F, H, c + x)
    for x in (-6.2, 6.2): pilaster(F, c + x, 1.28, 76.1, L(82.57, 83.4), plain=True)
    for x in (-2.0, 2.0): pilaster(F, c + x, .70, 76.1, L(82.57, 83.4), plain=True)
    if not FAR:          # flat frame round the relief of the statues session
        for q in ((-1.55, -1.4, 76.7, 81.95), (1.4, 1.55, 76.7, 81.95), (-1.4, 1.4, 81.8, 81.95), (-1.4, 1.4, 76.7, 77.05)): box(F, 0, .14, c + q[0], c + q[1], q[2], q[3], 'trim', .03)
    for x in (-6, -2, 2, 6):          # four columns before the wall, each with its own piece of ledge
        y = c + x; box(F, 0, 1.12, y - .58, y + .58, FLOOR - .3, 65.5, 'trim', L(.05, 0)); lathe(F, [(.55, 65.5), (.55, 65.65), (.45, 65.85), (.44, 69.), (.38, 72.9)] if not FAR else [(.45, 65.5), (.39, 72.9)], (.62, y, 0), 'stone', L(18, 7), PALE)
        FAR and lathe(F, [(.39, 72.9), (.6, 73.85)], (.62, y, 0), 'trim', 6); box(F, 0, 1.2, y - .58, y + .58, 73.85, 74.75, 'trim', L(.03, 0)); box(F, 0, 1.45, y - .8, y + .8, 75.3, LEDGE + .02, 'trim', L(.08, 0), tint=OLD); box(F, 0, 1.3, y - .7, y + .7, 74.75, 75.3, 'trim', L(.05, 0)); box(F, .12, 1.12, y - .5, y + .5, LEDGE, 76.6, 'trim', L(.03, 0), tint=(.6, .59, .56))
def tower(side):
    """Front of a tower base: doorway, two niches, window. side: +1 when the niche lies at its right end (visitor's left tower)."""
    def draw(F, H, w):
        mid = lambda u: (16.75 - abs(u)) if side < 0 else (15.73 - abs(u))          # distance from the outer corner
        y = lambda u: mid(u) if side > 0 else w - mid(u)
        door(F, H, y(13.0)); upper(F, H, y(13.0))
        for k, z in (('low_niche', 66.3), ('niche', 77.2)): H.append(opening(F, cut(k, y(8.45), z), .75, 'trim', 0, (.62, .6, .57), None, False))
        for u in (10.6, 15.0 if side > 0 else 15.9): pilaster(F, y(u), 1.40, FLOOR + 1.2, L(72.86, 74.6), plain=True); pilaster(F, y(u), 1.28, 76.1, L(82.57, 83.4), plain=True)
    return draw
def side(F, H, w):
    """Side walls: flat pillars and tall windows in the upper storey."""
    if w < 4: return
    k = max(1, round((w - 1.4) / 6.2)); s = (w - 1.4) / k
    for i in range(k + 1): pilaster(F, .7 + i * s, 1.0, 76.1, 83.4) if not FAR or w > 9 else None
    for i in range(k): c = .7 + (i + .5) * s; r = hole(c, 1.7, 77.6, 80.6); H.append(opening(F, r, .4, 'glass', .3, W1, (4, 6)))
def body(m):
    n = len(LINE)
    for i in range(n):
        a, b = LINE[i], LINE[(i + 1) % n]; draw = side
        if a[1] == b[1] == 0 or max(abs(a[1]), abs(b[1])) < .02: draw = front
        elif abs(a[1] + 3.2) < .03 and abs(b[1] + 3.2) < .03: draw = tower(1 if a[0] > 0 else -1)
        wall(m, a, b, 61.8, TOP, draw)
    skirt(m, LINE, L([(0, 74.5), (.1, 74.6), (.12, 75.1), (.4, 75.35), (.6, 75.6), (.62, 75.95), (0, 76.1)], [(0, 75.), (.55, 75.6), (.55, 75.95), (0, 76.1)]), 'trim', W1, True); skirt(m, LINE, L([(0, 83.3), (.12, 83.4), (.16, 83.75), (.45, 83.9), (.75, 84.15), (.8, 84.55), (0, 84.7)], [(0, 83.6), (.75, 84.15), (.75, 84.55), (0, 84.7)]), 'trim', W1, True)
    skirt(m, LINE, [(-.1, TOP), (-.1, TERR + .02)], 'stone', W1, True); plate(m, LINE, TERR, 'stone', (.82, .81, .78))
    # rail round the flat roof
    for i in range(n):
        a, b = np.array(LINE[i]), np.array(LINE[(i + 1) % n]); w = math.dist(a, b)
        if max(abs(a[1]), abs(b[1])) < .02 or (min(a[1], b[1]) > -11.5): continue          # pediment and towers stand there
        F = Mesh(); box(F, -.35, 0, 0, w, TERR, TERR + .14, 'trim', back=True); box(F, -.4, .05, 0, w, TERR + .92, TERR + 1.1, 'trim', L(.04, 0), back=True); k = max(1, round(w / 3.4))
        for j in range(k + 1): y = w * j / k; box(F, -.38, .03, y - .22, y + .22, TERR, TERR + 1.1, 'trim', back=True)
        if FAR: box(F, -.25, -.1, 0, w, TERR + .1, TERR + .95, 'shade', back=True)
        else: [lathe(F, [(.07, 86.14), (.11, 86.35), (.045, 86.62), (.07, 86.92)], (-.17, y, 0), 'trim', 6) for y in np.arange(.4, w - .3, .3)]
        stand(m, F, a, b)
    F = Mesh(); w = 14.5; c = w / 2; tri = [(c + 7.9, TOP + .1), (c, 89.0), (c - 7.9, TOP + .1)]; pane(F, tri, [], .02, 'stone'); pane(F, tri, [], -1.6, 'stone', flip=True)          # pediment with a small roof behind it
    for s in (-1, 1): p = [(c + s * 8.1, TOP + .1), (c, 89.05)]; q = np.array([p[1][0] - p[0][0], p[1][1] - p[0][1]]); q /= np.hypot(*q); u = np.array([-q[1], q[0]]) * (-1 if s > 0 else 1) * .55; u = u if u[1] > 0 else -u; poly = [p[0], p[1], (p[1][0], p[1][1] + .62), (p[0][0] + u[0] * 0, p[0][1] + .62)]; poly = poly if s < 0 else poly[::-1]; P0.shape.kit.K_prism(F, poly, -1.6, .8, 'trim', tint=OLD)
    stand(m, F, (7.25, 0), (-7.25, 0))
    if FAR: [vase(m, u, -1.1 + (abs(u) > 6) * -.9, TERR + .1, 2.8) for u in (-6.9, -5.7, 5.7, 6.9)]
    else:          # the carved front; vases on our terrace, so 2.8 high: their tops then stand as in photo 460
        K = S.kinds(0, up=1); K['vase'] = S.vase(2.8); q = S.C.Piece(); [q.join(K[k], (o, y, TERR + .1 if k == 'vase' else z)) for k, L_ in S.PLACES.items() for o, y, z in L_]; m.join(S.C.Piece().join(q, turn=90))
def towers(m):
    for cu, cv in TOWER:
        sq = lambda r: [(cu + r, cv + r), (cu - r, cv + r), (cu - r, cv - r), (cu + r, cv - r)]          # counterclockwise
        q = sq(3.8)
        for i in range(4):          # clock storey
            F = Mesh(); H = []; c = 3.8; [pilaster(F, y, .9, TERR - .9, 89.6, .15) for y in (.6, 7.0)]
            pane(F, [(c + 1.15 * math.cos(t), 87.9 + 1.15 * math.sin(t)) for t in np.arange(L(24, 10)) * math.tau / L(24, 10)], [], .1, 'trim', PALE)
            if not FAR:
                tube(F, [(.1, c + 1.25 * math.cos(t), 87.9 + 1.25 * math.sin(t)) for t in np.linspace(0, math.tau, 25)], .13, 'trim', 6)
                for k in range(12): t = k * math.tau / 12; F.add([(.12, c + r * math.cos(t + e), 87.9 + r * math.sin(t + e)) for r, e in ((.86, -.04), (1.05, -.035), (1.05, .035), (.86, .04))], [[0, 1, 2, 3]], 'dark')
                for t, r, w in ((2.1, .55, .05), (.6, .85, .035)): d = np.array([math.cos(t), math.sin(t)]); e = np.array([-d[1], d[0]]) * w; F.add([(.13, c + a[0], 87.9 + a[1]) for a in (-.15 * d - e, r * d - e * .4, r * d + e * .4, -.15 * d + e)], [[0, 1, 2, 3]], 'dark')
            pane(F, [(0, TOP), (7.6, TOP), (7.6, 90.6), (0, 90.6)], [], 0, 'stone'); stand(m, F, q[i], q[(i + 1) % 4])
        skirt(m, q, L([(0, 89.6), (.12, 89.8), (.4, 90.05), (.5, 90.45), (0, 90.6)], [(0, 89.9), (.45, 90.1), (.45, 90.5), (0, 90.6)]), 'trim', W1, True); plate(m, sq(3.9), 90.58, 'stone', OLD); q = sq(3.0)
        for i in range(4):          # open belfry
            F = Mesh(); h = hole(3.0, 2.5, 91.3, 93.9); n = len(h); wl = [(0, 90.5), (6, 90.5), (6, 97.0), (0, 97.0)]; pane(F, wl, [h], 0, 'stone'); F.add([(0, *p) for p in h] + [(-.9, *p) for p in h], [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)], 'trim', tint=OLD); inner = [(.9, 90.5), (5.1, 90.5), (5.1, 97.0), (.9, 97.0)]; pane(F, inner, [h], -.9, 'stone', OLD, flip=True)
            [pilaster(F, y, .75, 90.7, 96.1, .22) for y in (.5, 5.5)]
            if not FAR: sweep(F, h, [(0, 0), (.22, 0), (.22, .1), (.03, .14)], 'trim', PALE); ball(F, (.1, 3.0, 95.5), (.2, .4, .35), 'trim', 10, 6)
            box(F, -1.3, -1.05, 1.75, 4.25, 93.75, 94.05, 'wood', back=True, tint=(1.9, .5, .4)); stand(m, F, q[i], q[(i + 1) % 4])
        lathe(m, L([(.62, 91.7), (.58, 91.85), (.42, 92.4), (.36, 93.), (.2, 93.35), (.0, 93.45)], [(.6, 91.7), (.38, 92.9), (.0, 93.45)]), (cu, cv, 0), 'dark', L(14, 6)); skirt(m, q, L([(0, 96.0), (.12, 96.2), (.4, 96.55), (.6, 96.7), (.62, 97.05), (0, 97.2)], [(0, 96.4), (.55, 96.7), (.55, 97.05), (0, 97.2)]), 'trim', W1, True); plate(m, sq(3.05), 97.18, 'stone', OLD); plate_down(m, sq(2.1), 96.9)
        prof = [(3.15, 97.2), (3.0, 97.8), (2.35, 98.6), (2.05, 99.8), (2.0, 101.2), (1.75, 102.3), (1.15, 103.2), (.7, 103.8), (.5, 104.6)]; loft(m, cu, cv, prof if not FAR else prof[::2], 0, 8, .5, 'trim')
        for k in range(4):          # curled ribs over the corners, round hole between them
            a = math.pi / 4 + k * math.pi / 2; e = lambda r, z: (cu + r * math.cos(a), cv + r * math.sin(a), z); tube(m, [e(*p) for p in ((3.45, 97.25), (3.35, 98.0), (2.55, 98.8), (2.15, 100.0), (2.08, 101.3), (1.75, 102.4), (.95, 103.6))][::L(1, 2)], L([.35, .42, .3, .26, .3, .26, .14], [.38, .3, .28, .14]), 'trim', L(7, 4), tint=PALE)
            b = k * math.pi / 2; c_, s_ = math.cos(b), math.sin(b); N = L(14, 6); o = 1.98; ring = lambda r, d: [(cu + (o + d) * c_ - r * math.cos(t) * s_, cv + (o + d) * s_ + r * math.cos(t) * c_, 100.5 + r * math.sin(t)) for t in np.arange(N + 1) * math.tau / N]
            m.add(ring(.62, .02)[:-1], [list(range(N))], 'dark')
            if not FAR: tube(m, ring(.72, .05), .13, 'trim', 6)
            (vase if FAR else carved_vase)(m, cu + 2.85 * (1 if math.cos(a) > 0 else -1), cv + 2.85 * (1 if math.sin(a) > 0 else -1), 97.2, 1.9)
        lathe(m, [(.55, 104.5), (.75, 105.1), (.3, 105.7), (.22, 106.6)], (cu, cv, 0), 'trim', L(12, 6)); ball(m, (cu, cv, 107.1), .5, 'copper', L(14, 7), L(9, 5)); spike(m, cu, cv, 107.5, 109.8, .07, .5)
def plate_down(m, pts, z): m.add([(*p, z) for p in pts], [list(range(len(pts)))[::-1]], 'stone', tint=OLD)
def spike(m, u, v, z0, z1, r, arm):
    tube(m, [(u, v, z0), (u, v, z1)], r, 'copper', L(6, 3)); z = z1 - (z1 - z0) * .3; tube(m, [(u - arm, v, z), (u + arm, v, z)], r * .9, 'copper', L(6, 3))
def dome(m):
    cu, cv = D; P = lambda r, a, z: (cu + r * math.cos(a), cv + r * math.sin(a), z); R = 8.2; bay = math.pi / 4; hw = 1.1 / R; N = L(8, 4); hs = L(4, 2)
    for b in range(8):
        a0 = b * bay; arch = lambda a: 93.5 + math.sqrt(max(0, 1.1 ** 2 - ((a - a0) * R) ** 2))
        for x, y, k in ((a0 - bay / 2, a0 - hw, hs), (a0 + hw, a0 + bay / 2, hs)): t = np.linspace(x, y, k + 1); m.add([P(R, a, z) for a in t for z in (TERR, 96.2)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(k)], 'stone', True)
        t = np.linspace(a0 - hw, a0 + hw, N + 1); m.add([P(R, a, z) for a in t for z in (TERR, 89.4, arch(a), 96.2)], [f for i in range(N) for f in ([4 * i, 4 * i + 4, 4 * i + 5, 4 * i + 1], [4 * i + 2, 4 * i + 6, 4 * i + 7, 4 * i + 3])], 'stone', True)
        g = R - L(.75, .15); m.add([P(g, a, z) for a in t for z in (89.4, arch(a))], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(N)], 'glass')
        if not FAR:
            m.add([P(r, a, arch(a)) for a in t for r in (R, g)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(N)], 'trim', tint=OLD); m.add([P(r, a, 89.4) for a in t for r in (R, g)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(N)], 'trim')
            for a, s in ((t[0], 1), (t[-1], -1)): m.add([P(R, a, 89.4), P(g, a, 89.4), P(g, a, arch(a)), P(R, a, arch(a))], [[0, 1, 2, 3][::s]], 'trim', tint=OLD)
            for z in np.arange(90.1, 94.4, .75): tube(m, [P(g + .04, a, z) for a in t[[0, 4, 8]]], .03, 'wood', 3)
            for a in t[[2, 4, 6]]: tube(m, [P(g + .04, a, 89.4), P(g + .04, a, arch(a))], .03, 'wood', 3)
            edge = [P(R + .06, a0 - hw - .02, 89.2)] + [P(R + .06, a0 + (1.24 / R) * -math.cos(q), 93.5 + 1.24 * math.sin(q)) for q in np.linspace(0, math.pi, 11)] + [P(R + .06, a0 + hw + .02, 89.2)]; tube(m, edge, .15, 'trim', 5, tint=PALE)
        for s in (-1, 1):          # pairs of flat pillars between the windows
            a = a0 + bay / 2 + s * .085; F = Mesh(); pilaster(F, .45, .9, 87.4, 95.4, .32); w = .45; ca, sa = math.cos(a), math.sin(a); r = R - .03; stand(m, F, (cu + r * ca + w * sa, cv + r * sa - w * ca), (cu + r * ca - w * sa, cv + r * sa + w * ca))
    n = L(64, 24); lathe(m, [(R, 86.), (R + .35, 86.0), (R + .35, 87.2), (R, 87.4)], (cu, cv, 0), 'trim', n); lathe(m, L([(R, 95.3), (R + .3, 95.5), (R + .35, 95.9), (R + .75, 96.15), (R + .8, 96.5), (R + .1, 96.7), (R + .1, 97.7), (R + .3, 97.9), (R - .1, 98.0)], [(R, 95.4), (R + .7, 96.1), (R + .7, 96.5), (R + .1, 96.7), (R + .1, 97.9), (R - .1, 98.0)]), (cu, cv, 0), 'trim', n)
    rad = lambda z: 8.1 if z < 100 else 8.1 * max(0, 1 - ((z - 100) / 8.6) ** 2.5) ** .4; zs = [98., 99., 100., 101.5, 103, 104.3, 105.5, 106.5, 107.3, 107.9, 108.3][::L(1, 2)]; lathe(m, [(rad(z), z) for z in zs], (cu, cv, 0), 'dome', n)
    for k in range(16): a = (k + .5) * math.tau / 16; tube(m, [P(rad(z) + .04, a, z) for z in zs[:-1]], L([.26, .26, .26, .25, .24, .22, .2, .18, .16, .14], .22), 'trim', L(6, 3), tint=PALE)
    for k in range(8):          # round windows low in the shell
        a = k * bay; r = rad(101.6); N2 = L(16, 7); c_, s_ = math.cos(a), math.sin(a); ring = lambda q, d: [(cu + (r + d) * c_ - q * math.cos(t) * s_, cv + (r + d) * s_ + q * math.cos(t) * c_, 101.4 + q * 1.15 * math.sin(t)) for t in np.arange(N2 + 1) * math.tau / N2]
        m.add(ring(.62, .28)[:-1], [list(range(N2))], 'glass')
        if not FAR: tube(m, ring(.8, .22), .26, 'trim', 7, tint=PALE); ball(m, P(r + .25, a, 102.75), (.35, .35, .4), 'trim', 9, 6); [ball(m, (cu + (r + .15) * c_ + s * 1.0 * s_, cv + (r + .15) * s_ - s * 1.0 * c_, 100.6), (.3, .3, .5), 'trim', 8, 5) for s in (-1, 1)]
        else: tube(m, ring(.8, .2)[::1], .22, 'trim', 3)
    lathe(m, L([(2.75, 107.9), (2.75, 108.5), (2.3, 108.7), (2.3, 109.1)], [(2.7, 107.9), (2.3, 108.8)]), (cu, cv, 0), 'trim', L(32, 12)); lathe(m, [(1.75, 108.9), (1.75, 113.4)], (cu, cv, 0), 'glass', L(16, 8))
    for k in range(8): a = (k + .5) * bay; F = Mesh(); pilaster(F, .33, .66, 109., 113.3, .5); ca, sa = math.cos(a), math.sin(a); r = 1.65; stand(m, F, (cu + r * ca + .33 * sa, cv + r * sa - .33 * ca), (cu + r * ca - .33 * sa, cv + r * sa + .33 * ca)); not FAR and lathe(m, [(.2, 114.3), (.1, 114.6), (.2, 115.1), (.12, 115.7), (0, 116.3)], P(2.15, a, 0), 'trim', 7)
    lathe(m, L([(2.1, 113.3), (2.55, 113.6), (2.6, 114.2), (2.1, 114.4), (1.75, 114.9), (1.6, 115.8), (1.15, 116.8), (.75, 118.), (.6, 119.2), (.75, 119.6), (.4, 119.9)], [(2.1, 113.3), (2.55, 114.), (1.7, 115.), (.8, 118.), (.45, 119.9)]), (cu, cv, 0), 'trim', L(24, 10)); tube(m, [(cu, cv, 119.6), (cu, cv, 121.4)], .2, 'copper', L(8, 4)); ball(m, (cu, cv, 121.9), .75, 'copper', L(20, 9), L(12, 6)); spike(m, cu, cv, 122.5, 126., .1, .75)
# ---------------------------------------------------------------- in map metres: convent, garden buildings, railing
def hip(poly, eave, slope, step=1.5):
    """Triangles of a hipped tile roof over any outline with courtyards: every edge rises alike."""
    out = []; d = 0; g = poly
    while not g.is_empty and d < 40:
        n = g.buffer(-step, join_style='mitre', mitre_limit=3); ringed = g - n if not n.is_empty else g
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.set_precision(ringed, .001))):
            q = shapely.get_coordinates(t)[:3]; x, y = q[1] - q[0], q[2] - q[0]; q = q if x[0] * y[1] - x[1] * y[0] > 0 else q[::-1]
            if abs(x[0] * y[1] - x[1] * y[0]) > 1e-4: out.append(q)
        g = n; d += step
    b = poly.boundary; return [[(*p, eave + slope * b.distance(Point(p))) for p in q] for q in out]
def house(m, poly, eave, floors, wall_='ochre', roof='tiles', slope=.45, over=.45, pitch=3.6, w=1.15, tint=W1, avoid=None, base=1.2):
    """Plain building: walls with rows of windows [(sill, height)...], white strips at the corners, hipped roof."""
    for r in [shapely.geometry.polygon.orient(poly).exterior, *shapely.geometry.polygon.orient(poly).interiors]:
        q = np.array(r.coords)
        for a, b in zip(q, q[1:]):
            l = math.dist(a, b); 
            if l < .05: continue
            mid = (a + b) / 2; lo = float(hat([a[0], b[0], mid[0]], [a[1], b[1], mid[1]]).min()); F = Mesh(); H = []
            if avoid is None or avoid.distance(Point(mid)) > .4:
                k = int((l - 1.0) // pitch)
                for i in range(k):
                    c = l / 2 + (i - (k - 1) / 2) * pitch
                    for z, h in floors:
                        if z < lo + .6: continue
                        H.append(opening(F, rect(c, w, z, z + h), .22, 'glass', .2, W1, (2, 3), False))
                if l > 5 and not FAR: [box(F, 0, .1, y0, y1, lo - 1, eave - .1, 'trim', tint=PALE) for y0, y1 in ((0, .7), (l - .7, l))]
                if not FAR: box(F, 0, .3, 0, l, eave - .4, eave, 'trim', .1); box(F, 0, .08, 0, l, lo - 1, lo + base, 'trim', tint=OLD)
            pane(F, [(0, lo - 1.2), (l, lo - 1.2), (l, eave), (0, eave)], [h for h in H if h], 0, wall_, tint); stand(m, F, a, b)
    o = poly.buffer(over, join_style='mitre', mitre_limit=2)
    for t in hip(o, eave, slope, L(3., 5.)): m.add(t, [[0, 1, 2]], roof)
    for r in [o.exterior, *o.interiors]: q = list(shapely.geometry.polygon.orient(Polygon(r)).exterior.coords)[:-1]; skirt(m, q, [(0, eave - .02), (0, eave + .14)] if r is o.exterior else [(0, eave + .14), (0, eave - .02)], roof, (.8, .8, .8), True)
def convent(m):
    c = shapely.set_precision(U_(G.BLOCK) - G.CHURCH.buffer(.02), .02); main = max(shapely.get_parts(c), key=lambda g: g.area).simplify(.25); UV = lambda *p: Polygon([W(*q) for q in p])
    high = [UV((-79, -2), (-69.7, -2), (-69.7, -17.6), (-79, -17.6)), UV((-79, -77), (-69.5, -77), (-69.5, -94), (-79, -94))]; F3 = [(66.6, 2.1), (70.7, 2.5), (74.3, 1.7)]
    for h in high: g = max(shapely.get_parts(main & h), key=lambda g: g.area); house(m, g, 79.6, F3 + [(77.3, 1.5)], avoid=G.CHURCH, pitch=3.4)
    low = max(shapely.get_parts(shapely.set_precision(main - U_(high), .02)), key=lambda g: g.area); house(m, low, 76.6, F3, avoid=G.CHURCH, slope=.42)
U_ = shapely.unary_union
def turned(m, x, y, z, prof, mat, n, tint=W1): lathe(m, prof, (x, y, z), mat, L(n, max(5, n // 2)), tint)
def garden(m):
    S = G.SMALL; g = lambda k: float(hat(*S[k].centroid.coords[0])[0]) + G.KERB
    house(m, S['w587885179'].simplify(.2), g('w587885179') + 4.6, [(g('w587885179') + 1.1, 2.0)], 'plaster', slope=.5, pitch=3.)
    house(m, S['w415289271'].simplify(.2), g('w415289271') + 4.2, [(g('w415289271') + 1.2, 1.8)], 'plaster', slope=.4, pitch=3.4)
    for k, h in (('w412058424', 2.7), ('w1302161150', 2.8), ('w651566432', 2.4), ('w1560917423', 2.8)): house(m, S[k].simplify(.1), g(k) + h, [(g(k) + .95, 1.2)], 'green', 'green', .35, .5, 1.6, 1.1, base=.3)
    # round cafe: white lattice windows under a low tile roof (photo 410)
    p = S['w1293269967']; x, y = p.centroid.coords[0]; r = math.sqrt(p.area / math.pi); z = g('w1293269967'); turned(m, x, y, z, [(r, -1), (r, .8)], 'plaster', 24); turned(m, x, y, z, [(r - .08, .8), (r - .08, 3.1)], 'glass', 24); turned(m, x, y, z, [(r, 3.1), (r + .1, 3.4), (r + .8, 3.45), (r + .8, 3.6)], 'plaster', 24); turned(m, x, y, z, [(r + .85, 3.55), (1.2, 5.4), (0, 5.6)], 'tiles', 24)
    if not FAR:
        for t in np.arange(24) * math.tau / 24: tube(m, [(x + r * math.cos(t), y + r * math.sin(t), z + .8), (x + r * math.cos(t), y + r * math.sin(t), z + 3.1)], .06, 'plaster', 4)
    # bandstand (photos 96, 245): stone base, eight iron columns, roof edge in eight lobes
    p = S['w415289273']; x, y = p.centroid.coords[0]; r = 5.0; z = g('w415289273'); turned(m, x, y, z, [(r + .35, -.8), (r + .35, .25), (r + .1, .4), (r + .1, 1.45), (r + .35, 1.6), (r + .35, 1.75), (0, 1.76)], 'trim', 32); n = L(96, 32); lob = lambda a: 1 + .055 * abs(math.cos(4 * a))
    rows = [(r * 1.0, 5.6), (r * 1.16, 5.45), (r * 1.18, 5.75), (r * .8, 6.35), (r * .42, 7.2), (r * .2, 8.1), (.25, 8.6)]; m.add([(x + q * (lob(a) if q > 3 else 1) * math.cos(a), y + q * (lob(a) if q > 3 else 1) * math.sin(a), z + h) for q, h in rows for a in np.arange(n) * math.tau / n], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(rows) - 1) for i in range(n)], 'green', True, (1.5, 1.5, 1.4)); m.add([(x + r * 1.12 * math.cos(a), y + r * 1.12 * math.sin(a), z + 5.55) for a in np.arange(n) * math.tau / n], [list(range(n))[::-1]], 'plaster'); lathe(m, [(.25, 8.5), (.4, 8.8), (.12, 9.1), (.2, 9.5), (0, 10.4)], (x, y, z), 'green', L(8, 5))
    for k in range(8):
        a, b = [(k + e) * math.tau / 8 for e in (0, 1)]; e = lambda t, h, q=r: (x + q * math.cos(t), y + q * math.sin(t), z + h); tube(m, [e(a, 1.7), e(a, 2.6), e(a, 2.7), e(a, 5.6)], [.11, .09, .06, .055], 'green', L(8, 4))
        if FAR: continue
        t = np.linspace(a, b, 15); tube(m, [e(q, 2.72) for q in t], .035, 'green', 4); tube(m, [e(q, 1.9) for q in t], .02, 'green', 4); [tube(m, [e(q, 1.76), e(q, 2.72)], .014, 'green', 3) for q in np.linspace(a, b, 24)[1:-1]]
        for s in (0, 1): tube(m, [e(a + (b - a) * (s + (1 - 2 * s) * w), h) for w, h in ((0, 4.2), (.10, 4.55), (.22, 5.0), (.36, 5.3), (.5, 5.42))], .035, 'green', 4)
        tube(m, [e(q, 5.2 + .22 * abs(math.sin((q - a) * 8 * 3))) for q in np.linspace(a, b, 37)], .025, 'green', 3)
def fence(m):
    wk = json.loads((HERE / 'data/walk.json').read_text())
    for line in wk['rail']:
        for a, b in zip(line, line[1:]):
            l = math.dist(a[:2], b[:2]); 
            if l < .1: continue
            F = Mesh(); box(F, -.16, .16, 0, l, -.4, .55, 'trim', L(.03, 0), back=True, tint=OLD)
            if FAR: box(F, -.02, .02, 0, l, .55, 2.2, 'lattice', back=True)
            else:
                for h in (.75, 2.0): box(F, -.02, .02, 0, l, h, h + .05, 'iron', back=True)
                k = max(1, round(l / .17)); [tube(F, [(0, l * (j + .5) / k, .55), (0, l * (j + .5) / k, 2.3)], [.014, .010], 'iron', 3) for j in range(k)]; box(F, -.05, .05, -.05, .05, .5, 2.45, 'iron', back=True)
            F.v = [(o, y, z + a[2] + (b[2] - a[2]) * y / l) for o, y, z in F.v]; stand(m, F, a[:2], b[:2])
    for x, y, main in wk['gates']:          # two stone pillars at every gate, open wings; the main gate is larger (photo 159)
        e = min((s for q in G.PARK.exterior.coords[:-1] for s in [q]), key=lambda q: 0); s = G.PARK.exterior; d = s.project(Point(x, y)); hw = 3.2 if main else 2.; p, q = [np.array(s.interpolate((d + k * hw) % s.length).coords[0]) for k in (-1, 1)]; z = float(hat(x, y)[0]) + G.KERB; t = (q - p) / np.linalg.norm(q - p); nrm = np.array([-t[1], t[0]]); nrm = nrm if G.PARK.contains(Point(np.array([x, y]) + nrm * .5)) else -nrm; h = 4.0 if main else 2.9; c = .55 if main else .38
        for o, sgn in ((p, 1), (q, -1)):
            F = Mesh(); box(F, -c, c, -c, c, -.8, .5, 'trim', .03, back=True); box(F, -c + .08, c - .08, -c + .08, c - .08, .5, h, 'trim', .03, back=True); box(F, -c - .08, c + .08, -c - .08, c + .08, h, h + .28, 'trim', .06, back=True); lantern(F, h + .28); F.v = [(a, b, k + z) for a, b, k in F.v]; stand(m, F, o, o + t)
            if FAR: continue
            wing = Mesh(); l = hw - c - .1; k = 14; top = lambda y: (3.4 if main else 2.5) - .9 * (y / l) ** 1.5
            for j in range(k + 1): tube(wing, [(0, l * j / k, .08), (0, l * j / k, top(l * j / k))], .016, 'iron', 3)
            for f in (lambda y: .12, lambda y: 1.1, lambda y: top(y) - .1): tube(wing, [(0, y, f(y)) for y in np.linspace(0, l, 9)], .025, 'iron', 4)
            wing.v = [(a, b, v + z) for a, b, v in wing.v]; o2 = o + t * sgn * c; stand(m, wing, o2, o2 + nrm); 
def lantern(F, h):
    """Six-sided iron lantern with glass, a roof and a knob on a short foot (photo 159), 1.9 m high."""
    lathe(F, [(.17, h), (.17, h + .1), (.07, h + .18), (.06, h + .36), (.16, h + .46), (.2, h + .5)], (0, 0, 0), 'iron', 6); lathe(F, [(.17, h + .5), (.27, h + 1.2)], (0, 0, 0), 'plaster', 6)
    if not FAR:
        for i in range(6): a = i * math.pi / 3; c, s = math.cos(a), math.sin(a); tube(F, [(.19 * c, .19 * s, h + .48), (.29 * c, .29 * s, h + 1.22)], .016, 'iron', 4)
    lathe(F, [(.34, h + 1.2), (.34, h + 1.25), (.2, h + 1.42), (.14, h + 1.6), (.05, h + 1.66), (.09, h + 1.76), (0, h + 1.9)], (0, 0, 0), 'iron', 6)
def bollards(m):
    for x, y, r, z0, z1 in json.loads((HERE / 'data/walk.json').read_text())['posts']: turned(m, x, y, z0, L([(.42, -.2), (.42, .12), (.33, .2), (.4, .45), (.3, .85), (.26, .95), (.4, 1.0), (.4, 1.3), (.26, 1.42), (.0, 1.5)], [(.4, -.2), (.3, .9), (.4, 1.2), (0, 1.5)]), 'trim', 14)
def rails(m):
    """Two grooved rails a track, 0.9 m apart, cut along the triangles of our own floor (floor.npz) and a few mm over each, so they never sink in."""
    f = np.load(HERE / 'cache/floor.npz'); T = np.concatenate([f[k] for k in ('sett', 'road', 'paving')]).astype(float); nz = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]; T = T[nz > .01]; T = T[shapely.intersects(G.SETT.buffer(.3), shapely.polygons(T[:, :, :2]))]; flat = shapely.polygons(T[:, :, :2]); tree = shapely.STRtree(flat); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); laid = 0
    for t in G.TRAM:
        p = np.array(t.coords)[:, :2]
        for _ in range(3): p = np.r_[p[:1], np.stack([.75 * p[:-1] + .25 * p[1:], .25 * p[:-1] + .75 * p[1:]], 1).reshape(-1, 2)[1:-1], p[-1:]]
        q = np.array(shapely.LineString(p).simplify(.004).coords); d = np.diff(q, axis=0); d /= np.hypot(*d.T)[:, None]; d = np.r_[d[:1], d[:-1] + d[1:], d[-1:]]; d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]
        for e in (-1, 1):
            for o, w, mat, h, tint in ((.45, .055, 'iron', .010, (12, 11, 10.6)), (.40, .042, 'dark', .008, (.5, .5, .5))):
                a, b = (q + n * (e * o + k * w / 2) for k in (1, -1)); bands = shapely.polygons(np.stack([b[:-1], b[1:], a[1:], a[:-1]], 1)); i, j = tree.query(bands, 'intersects')
                for c, k in zip(shapely.intersection(bands[i], flat[j]), j):
                    if c.geom_type != 'Polygon' or c.area < 1e-5: continue
                    v = np.array(shapely.geometry.polygon.orient(c).exterior.coords)[:-1]; m.add(np.c_[v, T[k, 0, 2] - ((v - T[k, 0, :2]) * N[k, :2]).sum(1) / N[k, 2] + h], [tuple(range(len(v)))], mat, tint=tint); laid += c.area
    print('rails:', round(laid / .097 / 2), 'm of track')
def feet(m):
    """Under the houses of the rows, whose side and back walls end 0.8 m below the street: plain wall down to the ground behind, which falls away towards Sao Bento."""
    front = shapely.union_all([shapely.LineString([f['a'], f['b']]) for f in json.load(open(HERE / 'data/houses.json'))])          # there it stays below the doors and shop windows
    for h in G.ROWS.values():
        q = np.array(shapely.geometry.polygon.orient(h.buffer(-.04, join_style='mitre')).exterior.segmentize(3.).coords); c = np.array(h.centroid.coords[0]); out_ = q + (q - c) / np.hypot(*(q - c).T)[:, None] * 1.2; z = hat(*q.T); top = np.where(shapely.distance(front, shapely.points(q)) < 1, z - .3, max(z) - .4); low = np.minimum(z, hat(*out_.T)) - 1.2
        for a, b, y, w, s, t in zip(q, q[1:], low, low[1:], top, top[1:]): m.add([(*a, y), (*b, w), (*b, t), (*a, s)], [(0, 1, 2, 3)], 'plaster', tint=(.80, .77, .71))
# ---------------------------------------------------------------- writing
LOOK = dict(stone=('panteao/tex/stone', 6., .8, (.93, .91, .87)), trim=('carmo/tex/dressed', 2.2, .8, (.95, .93, .89)), dome=('panteao/tex/stone', 6., .8, (.97, .95, .91)), glass=(None, 1, .1, (.028, .032, .036)), wood=(None, 1, .55, (.070, .022, .018)), iron=(None, 1, .5, (.018, .020, .020)), dark=(None, 1, .8, (.03, .03, .03)), copper=(None, 1, .6, (.16, .34, .28)), ochre=('carmo/tex/plaster', 4., .9, (.92, .66, .30)), plaster=('carmo/tex/plaster', 4., .9, (.88, .85, .78)), tiles=(None, 1, .85, (.34, .11, .047)), green=(None, 1, .55, (.035, .085, .055)), figure=(None, 1, .85, W1))
FLAT = dict(stone=(.68, .62, .51), trim=(.60, .54, .425), dome=(.70, .645, .53), glass=(.045, .048, .052), wood=(.09, .035, .028), iron=(.03, .032, .032), dark=(.04, .04, .04), copper=(.16, .34, .28), ochre=(.78, .555, .25), plaster=(.75, .715, .66), tiles=(.34, .11, .047), green=(.04, .09, .06), shade=(.45, .43, .40), lattice=(.17, .18, .13))          # LOOK times the mean of its picture (tiles: near.js lays the roofs kit's, this is their colour in the page), so both versions have one colour
def soot(p, church):
    """Black run-off under and on the ledges, in patches (photo 460)."""
    if not church: return np.zeros(len(p))
    z = p[:, 2]; r = np.hypot(p[:, 0] - D[0], p[:, 1] - D[1]); q = np.maximum(np.interp(z, [72.8, 75.2, 75.9, 76.2, 77.4], [0, .35, .8, .5, 0]), np.interp(z, [82., 84.0, 84.6, 84.8, 86.2], [0, .3, .8, .45, .1])); q = np.where(r < 9.5, np.interp(z, [86, 86.4, 88, 95.5, 96.4, 96.8, 98.2, 99], [.5, .4, 0, .1, .7, .45, .5, 0]), q); g = np.clip(.45 + .75 * P0.noise(p, 4, 11) + .5 * P0.noise(p, 1.1, 12), 0, 1.1); return np.clip(q * g, 0, .8)
def emit(out, m, R, church):
    P, T, mat, sm = P0.triangles(m); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); area = np.linalg.norm(n, axis=1) / 2; ok = area > (1e-3 if FAR else 1e-7); P, T, mat, sm, n = P[ok], T[ok], mat[ok], sm[ok], n[ok]
    for k in dict.fromkeys(mat):
        i = mat == k; p, t, s = P[i], T[i], sm[i]
        if k in ('stone', 'dome', 'ochre') and not FAR: a, b = P0.finer(p[~s], t[~s], 2.6); p, t, s = np.concatenate([a, p[s]]), np.concatenate([b, t[s]]), np.r_[np.zeros(len(a), bool), np.ones(s.sum(), bool)]
        q = p.reshape(-1, 3); shade = 1 + .06 * P0.noise(q, 9, 1) + .035 * P0.noise(q, 3, 2); d = soot(q, church) if k in ('stone', 'trim', 'dome') else np.zeros(len(q)); base = np.array(FLAT[k] if FAR else LOOK[k][3]); col = t * base * (shade[:, None] * (1 - d[:, None] * np.array([.90, .92, .95]))).reshape(p.shape) if k in FLAT and k not in ('glass', 'dark', 'iron') else t * base
        N = P0.normals(p, s, None); fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-20; h = np.c_[-fn[:, 1], fn[:, 0]]; hl = np.linalg.norm(h, axis=1); flat = hl < .35; h /= np.maximum(hl, 1e-9)[:, None]
        if k == 'tiles': along = np.where(hl[:, None] > .02, h, [1, 0]); up = np.c_[-along[:, 1], along[:, 0]]; uv = np.stack([(p[..., :2] * along[:, None]).sum(2), (p[..., :2] * up[:, None]).sum(2) * 1.09], -1)
        else: uv = np.where(flat[:, None, None], p[..., :2], np.stack([(p[..., :2] * h[:, None]).sum(2), -p[..., 2]], -1))
        if church and k == 'dome': a = np.arctan2(p[..., 1] - D[1], p[..., 0] - D[0]); a0 = a[:, :1]; a = a0 + (a - a0 + np.pi) % math.tau - np.pi; uv = np.stack([a * 7.6, -p[..., 2]], -1)
        out.setdefault(k, []).append((p @ R[0] + R[1], col, N @ R[0], uv))
def figures(out, R):
    """From parts/statues: the reliefs over the door and in the gable, the woman in the east pond (photo 413, the playground behind her), the eight saints; see ORDERS.md."""
    turn = lambda a: np.stack([-a[..., 1], a[..., 0], a[..., 2]], -1); at = lambda n: np.load(HERE.parent / f'statues/cache/{n}{"_far" if FAR else ""}.npz')
    for n, z, o in (('estrela_door', 77.1, 0.), ('estrela_star', 85.95, .02)): d = at(n); i = d['f']; p = d['v'][i].astype(float); out.setdefault('figure', []).append(((turn(p) + (0, o, z)) @ R[0] + R[1], d['col'][i].astype(float), turn(d['n'][i].astype(float)) @ R[0], p[..., :2]))
    d = at('standing_flowers'); i = d['f']; c, k = math.cos(WOMAN[3]), math.sin(WOMAN[3]); spin = np.array([[c, k, 0], [-k, c, 0], [0, 0, 1]]); p = d['v'][i].astype(float); out.setdefault('figure', []).append((p @ spin + WOMAN[:3], d['col'][i].astype(float), d['n'][i].astype(float) @ spin, p[..., :2]))
    f = HERE.parent / 'statues/cache/estrela_figures.npz'
    if FAR or not f.exists(): return
    d = np.load(f)
    for s, u, v, z, k in [(f'column_{i + 1}', x, .62, 76.56, 1.08) for i, x in enumerate((6, 2, -2, -6))] + [('niche_low_left', 8.45 - .16, -3.6, 66.31, 1.08), ('niche_low_right', -8.45, -3.6, 66.31, 1.08), ('niche_high_left', 8.45, -3.6, 77.21, 1.04), ('niche_high_right', -8.45, -3.6, 77.21, 1.04)]:
        i = d[s + '_f']; p, n, c = d[s + '_v'][i].astype(float) * k, d[s + '_n'][i].astype(float), d[s + '_col'][i].astype(float)
        if s[0] == 'c':          # soot on the column figures is too black: in photo 460 hoods and shoulders are about .57 as bright as the robe, and the faces are light
            z0 = d[s + '_v'][i][..., 2]; robe = np.median(c[z0 < 1.1], 0); top = z0.max(); face = np.clip((n[..., 0] - .35) / .3, 0, 1) * np.clip((z0 - top + .42) / .06, 0, 1) * np.clip((top - .06 - z0) / .05, 0, 1); c = c + np.maximum(robe - c, 0) * (.42 + .38 * face)[..., None]
        out.setdefault('figure', []).append(((turn(p) + (u, v, z)) @ R[0] + R[1], c, turn(n) @ R[0], p[..., :2]))
def main():
    a, b = np.array(G.A), np.array(G.B); a = a / np.hypot(*a); b = np.array([-a[1], a[0]]); R = (np.array([[*a, 0], [*b, 0], [0, 0, 1]]), np.array([*G.O, 0])); out = {}; count = {}
    for f, own in ((body, True), (towers, True), (dome, True), (convent, False), (garden, False), (fence, False), (bollards, False), (feet, False), *([] if FAR else [(rails, False)])): m = Mesh(); f(m); count[f.__name__] = sum(len(q) - 2 for q in m.f); emit(out, m, R if own else (np.eye(3), np.zeros(3)), own)
    figures(out, R); g = P0.Glb(); g.full = False; total = 0; cat = lambda l, i: np.concatenate([x[i] for x in l]); sys.path[:0] = [str(HERE)]
    if FAR: l = [x for v in out.values() for x in v]; total = g.mesh('estrela_far', cat(l, 0), cat(l, 1), 'estrela_far', .85, normal=cat(l, 2))
    else:
        for k, l in out.items():
            pic, size, rough, _ = LOOK[k]
            if pic == 'bica/tex/roof': f = HERE / 'tex/roof_c.webp'; f.parent.mkdir(exist_ok=True); f.write_bytes((HERE.parent / 'bica/tex/roof_b.webp').read_bytes()); pic = 'estrela/tex/roof'
            total += g.mesh('estrela_' + k, cat(l, 0), cat(l, 1), 'estrela_' + k, rough, cat(l, 3) / size if pic else None, pic, normal=cat(l, 2))
    f = HERE / ('far.glb' if FAR else 'part.glb'); g.save(f); print(count, '|', f.name, total, 'triangles', round(f.stat().st_size / 1e6, 2), 'MB', len(g.J['meshes']), 'draws'); np.savez_compressed(HERE / f'cache/{f.stem}.npz', T=np.concatenate([cat(l, 0) for l in out.values()]).astype('f4'), C=np.concatenate([np.broadcast_to(cat(l, 1), cat(l, 0).shape) * (np.array({'stone': .74, 'trim': .8, 'dome': .75, 'tiles': .77, 'ochre': .8, 'plaster': .8}.get(k, 1.)) if not FAR else 1) for k, l in out.items()]).astype('f4'), N=np.concatenate([cat(l, 2) for l in out.values()]).astype('f4'))
    assert total < (30000 if FAR else 420000)
if __name__ == '__main__': main()
