# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Miradouro da Senhora do Monte: terrace with stone pines and railing, chapel with porch and bell turret, shrine, tile panel, steps on all sides. Built by parts/arte_antiga/stand.py through make.py.
Numbers: map lines (ids in NOTES.md), laser (cache/scan.npz), photos reference/refs/monte/<n>.jpg. (g) = guessed."""
import json
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from stand import LOOK, MAT, ccw, flat, lin, polys
LOOK.update(diamond=('diamond', 5.6, '#ffffff'), bands=('bands', 4.4, '#ffffff'), earth=('gravel', 3.7, '#ffffff'), grass=('grass', 7.3, '#b9ab88'))
MAT.update(lime=('plaster', .85), wire=(None, .6), lock=(None, .45), post=(None, .6), blue=(None, .6), slabstone=('concrete', .85), stonework2=('concrete', .88))
WHITE, STONE, OLD, GREEN, TILE = '#fbf9f3', '#e2dbcc', '#d2cabb', '#20372c', '#96503a'
WALL = [(746.6, 408.7), (726.7, 401.0), (718.5, 396.7), (712.8, 389.2), (711.8, 386.2), (713.1, 380.4), (715.0, 375.8), (718.8, 370.6), (723.7, 365.0), (723.3, 363.4), (724.0, 361.8), (725.2, 361.2), (726.6, 361.0)]      # retaining wall 526128219, from the north-east corner round to the south
STREET = [(726.6, 361.0), (735.1, 349.8)]      # the same wall goes on along the street
RIM = [(746.6, 408.7), (726.7, 401.0), (723.4, 399.9), (720.3, 398.0), (718.2, 395.3), (717.0, 392.5), (716.7, 389.9), (717.5, 387.2), (718.2, 384.0), (718.9, 381.4), (720.1, 378.4), (721.4, 375.5), (722.7, 372.6), (723.5, 369.5), (723.9, 366.5), (723.7, 364.6), (723.9, 362.9), (725.0, 361.6), (726.6, 361.0)]      # upper edge with the railing, from the laser: in the west it stands 4 to 6 m inside the map's wall, a green ledge at 85 m lies between
TERRACE = Polygon([*RIM, (729.2, 362.5), (736.2, 362.1), (736.7, 373.6), (735.6, 376.3), (735.3, 379.3), (736.7, 383.6), (738.9, 386.2), (741.1, 388.7), (742.9, 397.2), (748.7, 396.0), (750.1, 395.7), (750.7, 398.6)]).buffer(0)
YARD = Polygon([(740.9, 406.5), (742.2, 402.6), (743.6, 399.4), (750.6, 398.8), (746.6, 408.7)])      # lower floor of slabs before the three steps, photo 369
O_, U_ = np.array([746.9, 387.4]), np.array([.9786, -.2057]); V_ = np.array([.2057, .9786])      # chapel: south-west corner of the nave, along the nave, across it to the north
c = lambda u, v: O_ + U_ * u + V_ * v
strip = lambda P, r: LineString(P).buffer(r, cap_style='flat', join_style='mitre')
def curve(P, step):      # points along a line at most step apart, its corners kept
    P = np.array(P, float); return np.concatenate([np.linspace(a, b, max(1, int(np.ceil(np.hypot(*(b - a)) / step))), endpoint=False) for a, b in zip(P, P[1:])] + [P[-1:]])
def sides(P):      # left normal at every point of a line, mitred
    t = np.diff(P, axis=0); t /= np.hypot(*t.T)[:, None]; a, b = np.r_[t[:1], t], np.r_[t, t[-1:]]; m = a + b; m /= np.hypot(*m.T)[:, None]; return np.c_[-m[:, 1], m[:, 0]] / np.maximum((m * a).sum(1), .5)[:, None]
def run(M, P, Z, o0, o1, z0, z1, col, tex=2.):      # long stone lying along a line, from offset o0 to o1 (left), z0 to z1 above Z; both ends closed
    n = sides(P); A, B = P + n * o0, P + n * o1; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] / tex; q = lambda X, i, z: [*X[i], Z[i] + z]; k = lin(col); h = (z1 - z0) / tex; w = abs(o1 - o0) / tex
    for i in range(len(P) - 1):
        j = i + 1; uv = lambda t: [(L[i], 0), (L[j], 0), (L[j], t), (L[i], t)]
        M.quad(q(A, i, z0), q(A, j, z0), q(A, j, z1), q(A, i, z1), k, uv(h)); M.quad(q(A, i, z1), q(A, j, z1), q(B, j, z1), q(B, i, z1), k, uv(w)); M.quad(q(B, j, z0), q(B, i, z0), q(B, i, z1), q(B, j, z1), k, uv(h))
    for i, (X, Y) in ((0, (B, A)), (len(P) - 1, (A, B))): M.quad(q(X, i, z0), q(Y, i, z0), q(Y, i, z1), q(X, i, z1), k, [(0, 0), (w, 0), (w, h), (0, h)])
def ring(s, P, z0, z1): P = [*P, P[0]]; s.walls += [[*map(float, b), *map(float, a), z0, z1] for a, b in zip(P, P[1:])]      # corners counter-clockwise: free side outside
def balustrade(s, line, mesh=True, coping=.24, side=1, floor=None):
    """Railing of photos 307, 369: stone kerb, green posts and rails, wire mesh between them. line: outer edge, the terrace on its left (side 1) or right (-1). Mesh and rails stand near by, posts and top rail always."""
    P = curve(line, 2.1); n = sides(P) * side; Z = np.array([floor if floor is not None else s.at(*(p + m * .8)) for p, m in zip(P, n)]); run(s.S('slabstone'), *((P, Z) if side == 1 else (P[::-1], Z[::-1])), -.05, .36, -.75, coping, STONE); g = lin(GREEN); Q = P + n * .18; e = lambda i, h: np.array([*Q[i], Z[i] + coping + h]); B, W = s.S('post'), s.N('wire')
    for i in range(len(P)): B.rod(e(i, -.05), e(i, .98), .028, g, 6)
    for i in range(len(P) - 1):
        B.rod(e(i, .96), e(i + 1, .96), .026, g, 6); B.rod(e(i, .06), e(i + 1, .06), .016, g, 4)
        if mesh:
            a, b = e(i, 0), e(i + 1, 0); L = np.hypot(*(b - a)[:2]); up = np.array([0, 0, 1.]); u = (b - a) / L; t = .004
            for h in np.arange(.12, .95, .06): q = (a + up * (h - t), b + up * (h - t), b + up * (h + t), a + up * (h + t)); W.quad(*q, g); W.quad(*q[::-1], g)      # both sides, or the locks hang in the air seen from the terrace
            for x in np.arange(.06, L, .06): p = a + u * x; q = (p + up * .06 - u * t, p + up * .06 + u * t, p + up * .96 + u * t, p + up * .96 - u * t); W.quad(*q, g); W.quad(*q[::-1], g)
            r = np.random.default_rng(int(P[i][0] * 7 + P[i][1])); LOCK = ('#b58d3a', '#8f9296', '#2b2d31', '#a33a3a', '#b9476f', '#34567f', '#c9a94e')
            for _ in range(r.integers(3, 8)): p = a + u * r.uniform(.15, L - .15) + up * (.12 + .06 * r.integers(9, 14)) + n[i].tolist()[0] * np.array([.02, 0, 0]) + n[i].tolist()[1] * np.array([0, .02, 0]); k = r.uniform(.8, 1.3); s.N('lock').box(p, u[:2] / np.hypot(*u[:2]), (.042 * k, .02, .04 * k), lin(LOCK[r.integers(7)])); s.N('lock').rod(p + up * .035 * k, p + up * .066 * k, .011 * k, lin('#9a9c9e'), 4)
        else:
            for h in (.36, .66): s.N('bars').rod(e(i, h), e(i + 1, h), .012, g, 4)
        for k in np.arange(-.1, .4, .09): a, b = P[i] + n[i] * k, P[i + 1] + n[i + 1] * k; lo, hi = min(Z[i], Z[i + 1]) - .4, max(Z[i], Z[i + 1]) + 1.3; s.walls.append([*a, *b, lo, hi] if side == 1 else [*b, *a, lo, hi])      # a band: the walk steps 15 cm and feels a line only within 5
def levels(s):
    s.next, s.raised = [], set(); s.avoid = strip([(733, 405.4), (745, 409.3)], 2.2)
    wc = strip([(732.6, 405.28), (743.9, 408.95)], .85).difference(TERRACE.buffer(.02)); top = Polygon([(743.9, 406.5), (745.7, 406.5), (746.5, 408.65), (746.3, 409.9), (743.6, 409.9)]).difference(TERRACE)
    trav = Polygon([(748.4, 402.7), (750.25, 398.5), (751.2, 398.9), (764.4, 407.1), (763.2, 409.2), (755., 405.25), (749.5, 402.85)]).union(strip([(763.4, 409.3), (755., 405.24), (749.5, 402.8)], .4)); three = Polygon([(738.6, 405.7), (739.7, 402.1), (741.9, 402.9), (740.9, 406.5)]).intersection(TERRACE.buffer(-.02)); five = strip([(729.0, 362.7), (732.5, 359.6)], 1.3).difference(TERRACE)
    west = Polygon([*STREET, (735.4, 340), (690, 340), (690, 415), (730, 415), *WALL[1:]]).buffer(0).difference(TERRACE).difference(Polygon(WALL).buffer(0)); north = Polygon([(726.7, 401), (746.6, 408.7), (747.1, 412), (720, 412)]).difference(TERRACE).difference(top)
    s.levels = [*s.flight('wc', wc, (733.9, 405.7), (743.9, 408.95), 88.25, 91.2, 17), ('wctop', top, 91.2, None), *s.flight('three', three, (741.4, 404.7), (739.15, 403.9), 91.25, 91.72, 3), ('yard', YARD, 91.25, None), ('travtop', trav.intersection(YARD.buffer(.62, join_style='mitre')), 91.1, None), *s.flight('trav', trav, (762.4, 407.2), (750.75, 401.2), 86.75, 91.1, 25), *s.flight('five', five, (732.4, 359.7), (729.8, 362.0), 89.76, 91.15, 8),
        ('terrace', TERRACE, 'laser', None), ('ledge', Polygon(WALL).buffer(0).difference(TERRACE), 'laser', None), ('north', north, 'laser', None), ('west', west, 'laser', None), ('ground', s.O.buffer(5), 'laser', None)]
    s.wall_of = {'terrace': ('plaster', '#ddd8cc'), 'yard': ('plaster', '#ddd8cc'), 'west': ('plaster', '#cfc9bb'), **{n: ('stone', STONE) for n, *_ in s.levels if n[:2] == 'st'}}
    path = unary_union([strip([(p[0], p[1]) for p in s.way(678398890)], 1.9), TERRACE.difference(TERRACE.buffer(-.4)), LineString(RIM).buffer(3.4)]).intersection(TERRACE).difference(Polygon([(735.2, 362), (742, 362), (742, 390), (735.2, 383)])).difference(box(733.2, 372, 742, 384)); walk = unary_union([strip(s.way(i), 1.3) for i in (851796079, 678398888)]).union(LineString(RIM[13:]).buffer(4.6)).intersection(TERRACE)
    kerb = s.way(1299516706); street = unary_union([strip([(743.0, 345), (743.51, 359.38), (744.15, 365.54)], 3.4), strip([(744.15, 365.54), (775, 371.6)], 3.1), Point(745.5, 366.6).buffer(5.2), Polygon([(741.5, 366), (750.7, 377.9), *kerb[1:7], (757, 366)])]).difference(Polygon([(700, 345), (740, 345), (740, 365), (741.5, 377), (700, 377)]))
    garden = Polygon([*s.way(851588155)]).buffer(0).union(Polygon([(753.8, 380.4), (755.2, 385.7), (764, 384), (764, 376)])); lozenge = Polygon([(736.9, 383.4), (734.8, 379.3), (735.2, 376.2), (736.2, 373.6), (735.7, 362.2), (740.0, 361.9), (741.4, 366.9), (750.8, 378), (753, 377), (755, 385.8), (746.8, 387.6), (741.7, 389.3), (738.9, 386.4)]).union(Polygon([(751.0, 377.9), (750.5, 374), (753.5, 371), (757, 370.4), (776, 374.2), (776.6, 375.7), (760, 373), (753.2, 376.6)]))
    front = Polygon([(738.6, 383.4), (739.2, 389.2), (740.6, 397.5), (742.6, 399.6), (752, 398.6), (750, 385)]); s.surfaces = [('slabs', YARD), ('earth', Polygon([(736.6, 386.4), (738.6, 386.9), (739.5, 389.2), (739.2, 391.0), (737.8, 391.6), (736.4, 391.2)])), ('diamond', front), ('bands', path.union(walk)), ('earth', TERRACE), ('grass', unary_union([west, north, garden, Polygon(WALL).buffer(0).difference(TERRACE)])), ('sett', street), ('diamond', lozenge.union(strip([(744, 389), (745.5, 401)], 6)))]; s.rest = {}; s.garden = garden; return s
def gable(s, u0, u1, v0, v1, foot, eaves, ridge, over=.28):
    """White box with a tiled saddle roof along the nave."""
    m = (v0 + v1) / 2; M, T = s.S('lime'), s.S('tiles'); k, r = lin(WHITE), np.array(lin(TILE)); t4 = lambda a, b, z0, z1: [(0, z0 / 4), (np.hypot(*(b - a)) / 4, z0 / 4), (np.hypot(*(b - a)) / 4, z1 / 4), (0, z1 / 4)]
    for a, b in ((c(u0, v0), c(u1, v0)), (c(u1, v1), c(u0, v1)), (c(u1, v0), c(u1, v1)), (c(u0, v1), c(u0, v0))): M.quad([*a, foot], [*b, foot], [*b, eaves], [*a, eaves], k, t4(a, b, foot, eaves))
    for u, (a, b) in ((u0, (v1, v0)), (u1, (v0, v1))): M.add([[[*c(u, a), eaves], [*c(u, b), eaves], [*c(u, m), ridge]]], k, [[(0, eaves / 4), ((v1 - v0) / 4, eaves / 4), ((v1 - v0) / 8, ridge / 4)]])
    slope = (ridge - eaves) / (m - v0); n = max(1, round((u1 - u0 + 2 * over) / 1.2)); us = np.linspace(u0 - over, u1 + .1, n + 1)
    for e in (-1, 1):
        lo, zl = m + e * (m - v0 + over), eaves - slope * over + .08; zr = ridge + .08
        for i, (a, b) in enumerate(zip(us, us[1:])):
            q = [[*c(a, lo), zl], [*c(b, lo), zl], [*c(b, m), zr], [*c(a, m), zr]]; h = np.hypot(m - v0 + over, zr - zl) / 2; uv = [(a / 2, 0), (b / 2, 0), (b / 2, h), (a / 2, h)]; q, uv = (q, uv) if e < 0 else (q[::-1], uv[::-1]); T.quad(*q, r * (1 + .04 * np.sin(i * 2.4)), uv)
            d = [[*p[:2], p[2] - .1] for p in q]; s.S('stone').quad(*d[::-1], lin('#b5ad9b'))      # underside
        a, b, z = c(u0 - over, lo), c(u1 + .1, lo), zl; E = [[*a, z - .12], [*b, z - .12], [*b, z + .02], [*a, z + .02]]; s.S('stone').quad(*(E if e < 0 else E[::-1]), lin('#a08a78'))
        w = [[*c(u0 - over, lo), zl - .14], [*c(u0 - over, m), zr - .14], [*c(u0 - over, m), zr + .05], [*c(u0 - over, lo), zl + .05]]; s.S('stone').quad(*(w[::-1] if e < 0 else w), lin('#c9a58c'))      # edge of tiles on the gable
def disc(M, at, m, z, r, d, col, n=20, r0=0.): k = np.linspace(0, 2 * np.pi, n + 1); f = lambda a, q: at(m + q * np.cos(a), d, z + q * np.sin(a)); [M.quad(f(a, r0), f(a, r), f(b, r), f(b, r0), lin(col)) for a, b in zip(k, k[1:])]
def lathe(P, prof, n=20, sq=0.):
    """Turned shape: prof [(radius, z)...]; sq 1 = square with round corners. Returns triangles."""
    a = np.linspace(0, 2 * np.pi, n + 1); f = lambda r, z, w: [P[0] + r * np.cos(w), P[1] + r * np.sin(w), P[2] + z]; return np.array([t for (r0, z0), (r1, z1) in zip(prof, prof[1:]) for i in range(n) for t in ([f(r0, z0, a[i]), f(r0, z0, a[i + 1]), f(r1, z1, a[i + 1])], [f(r0, z0, a[i]), f(r1, z1, a[i + 1]), f(r1, z1, a[i])])])
def four(M, p, u, z0, z1, a, b, col):      # square post that grows thinner: half width a below, b above
    v = np.array([-u[1], u[0]]); q = lambda h, i, j, z: [*(np.asarray(p) + u * i * h + v * j * h), z]; C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for (i, j), (k, l) in zip(C, C[1:] + C[:1]): M.quad(q(a, i, j, z0), q(a, k, l, z0), q(b, k, l, z1), q(b, i, j, z1), lin(col), [(0, z0 / 2), (a, z0 / 2), (a, z1 / 2), (0, z1 / 2)])
    M.quad(*[q(b, i, j, z1) for i, j in C], lin(col), [(0, 0), (b, 0), (b, b), (0, b)])
def chapel(s):
    g = 90.6; gable(s, 0, 15.2, 0, 8.8, g - 1.5, 97.0, 100.35); S, L, B, D = s.S('stonework2'), s.S('lime'), s.N('bars'), s.S('door')
    for u, v in ((0, 0), (0, 8.8)): p = c(u + .28, v + (.28 if v == 0 else -.28)); S.box([*p, g - 1], U_, (.72, .72, 6.75), lin(OLD)); S.box([*p, 96.55], U_, (.9, .9, .42), lin(STONE))      # corner pillars
    P = Polygon([c(15.2, 1.8), c(29.3, 1.9), c(29.2, 12.), c(15., 12.), c(15.2, 8.8)]); s.body(P, 95.6, WHITE, foot=86., mat='lime'); s.hip(P, 95.6, 98.6, TILE); s.windows(P, 95.6, doors=False)      # behind the nave, no photo (g)
    P = Polygon([c(1.4, 8.8), c(15, 8.8), c(15, 12.0), c(1.4, 11.8)]); s.body(P, 94.8, WHITE, foot=86., mat='lime'); a, b, d, e = c(1.2, 12.15), c(15, 12.3), c(15, 8.8), c(1.2, 8.8); s.S('tiles').quad([*b, 94.75], [*a, 94.75], [*e, 96.3], [*d, 96.3], lin(TILE), [(0, 0), (6.9, 0), (6.9, 1.8), (0, 1.8)]); L.quad([*c(1.4, 11.8), 94.8], [*c(1.4, 8.8), 94.8], [*c(1.4, 8.8), 96.3], [*c(1.4, 11.8), 94.81], lin(WHITE))
    at = lambda x, o, z: [*c(-o, 8.8 - x), z]      # the west front, x from north to south
    disc(s.S('stone'), at, 4.4, 97.55, .72, .03, STONE); disc(s.S('glass'), at, 4.4, 97.55, .52, .045, '#262d33')
    for i in range(-3, 4): h = .52 * np.sqrt(max(0, 1 - (i / 4)**2)); x = i * .13; B.rod(at(4.4 + x, .06, 97.55 - h), at(4.4 + x, .06, 97.55 + h), .012, lin('#33312e'), 4); B.rod(at(4.4 - h, .06, 97.55 + x), at(4.4 + h, .06, 97.55 + x), .012, lin('#33312e'), 4)
    f = 91.85; pane = lambda M, x0, x1, z0, z1, o, col: M.quad(at(x0, o, z0), at(x1, o, z0), at(x1, o, z1), at(x0, o, z1), lin(col), [(0, 0), ((x1 - x0) / 2, 0), ((x1 - x0) / 2, (z1 - z0) / 2), (0, (z1 - z0) / 2)])
    pane(S, 3.7, 5.7, f, f + 2.95, .05, STONE); pane(S, 3.55, 5.85, f + 2.95, f + 3.2, .12, STONE); pane(D, 3.95, 5.45, f, f + 2.65, .07, '#3b2a22'); [pane(B, 3.95 + .75 * k, 4.0 + .75 * k, f, f + 2.65, .08, '#1f1713') for k in (0, 1, 1.93)]
    q = lambda x, o, z: [*c(x, -o), z]; south = lambda M, x0, x1, z0, z1, o, col: M.quad(q(x0, o, z0), q(x1, o, z0), q(x1, o, z1), q(x0, o, z1), lin(col), [(0, 0), ((x1 - x0) / 2, 0), ((x1 - x0) / 2, (z1 - z0) / 2), (0, (z1 - z0) / 2)])      # south side door with three steps, photo 298
    south(S, 9.6, 11.3, 91.0, 94.1, .04, STONE); south(D, 9.8, 11.1, 91.3, 93.9, .06, '#4a2f2a')
    for i in range(3): S.box([*c(10.45, -.2 - .16 * (3 - i)), 90.2], U_, (2.5 - .2 * i, .34 * (3 - i), .75 + .17 * i), lin(STONE))
    south(S, 0, 15.2, 90, 91.35, .02, '#ded8ca')
    # porch: 5.25 deep, 7.35 wide, its floor .65 above the paving
    A = lambda a, b: c(-a, .72 + b); W, H = 7.35, 5.2; foot, sill, head, top = 89.9, 92.15, 94.55, 94.95; sp = s.S('stonework2')
    posts = [(H - .25, b) for b in (.25, W / 2, W - .25)] + [(a, b) for a in (H - 1.95, H - 3.55, .28) for b in (.25, W - .25)]
    for a, b in posts: p = A(a, b); four(sp, p, U_, foot, f - .1, .27, .27, OLD); four(sp, p, U_, f - .1, head, .225, .225, OLD); sp.box([*p, head - .32], U_, (.52, .52, .07), lin(STONE)); sp.box([*p, head - .06], U_, (.54, .54, .1), lin(STONE))
    def bay(p0, p1, open_=False):      # low white wall with stone band and coping, spiked bars above it (photos 298, 301)
        p0, p1 = np.array(p0), np.array(p1); L_ = np.hypot(*(p1 - p0)); u = (p1 - p0) / L_; m = [*(p0 + p1) / 2]; k = lin('#2b2a28')
        if not open_: L.box([*m, foot], u, (L_, .34, sill - foot - .1), lin(WHITE)); sp.box([*m, 91.35], u, (L_, .4, .2), lin(OLD)); sp.box([*m, sill - .1], u, (L_, .44, .12), lin(STONE))
        z = f + .02 if open_ else sill + .06; n = round(L_ / .125); [B.rod([*(p0 + u * L_ * (i + .5) / n), z], [*(p0 + u * L_ * (i + .5) / n), 93.72], .009, k, 4) for i in range(n)]; [B.rod([*(p0 + u * L_ * (i + .5) / n), 93.72], [*(p0 + u * L_ * (i + .5) / n), 93.84], .02, k, 4, .002) for i in range(n)]; [B.rod([*p0, h], [*p1, h], .014, k, 4) for h in (z + .04, 93.5)]
    b0, b1, hb = .25, W - .25, .25; bay(A(H - .25, b0 + hb), A(H - .25, W / 2 - hb)); bay(A(H - .25, W / 2 + hb), A(H - .25, b1 - hb))
    for b in (b0, b1):
        for a0, a1 in ((H - .5, H - 1.7), (H - 2.2, H - 3.3), (H - 3.8, .5)): bay(A(a0, b), A(a1, b), open_=b == b0 and a0 == H - 2.2)
    F = [A(H, 0), A(0, 0), A(0, W), A(H, W)]; s.S('stone').quad(*[[*p, f] for p in F], lin('#a9a294'), [(0, 0), (H / 4, 0), (H / 4, W / 4), (0, W / 4)])
    sp.box([*(A(H - 2.75, -.0)), foot], U_, (1.1, .5, f - foot), lin(OLD))
    for i in range(4): sp.box([*A(H - 2.75, -.2 - .16 * (4 - i)), 90.], U_, (2.3 - .1 * i, .32 * (4 - i), 1.35 + .155 * i), lin(STONE))
    for (p, q_) in ((A(H - .25, b0), A(H - .25, b1)), (A(H - .25, b0), A(.0, b0)), (A(H - .25, b1), A(.0, b1))): p, q_ = np.array(p), np.array(q_); sp.box([*(p + q_) / 2, head], (q_ - p) / np.hypot(*(q_ - p)), (np.hypot(*(q_ - p)) + .5, .5, top - head), lin(STONE))
    t, T, k = .35, s.S('tiles'), np.array(lin(TILE)); C_ = [A(H + t, -t), A(-0.0, -t), A(-0.0, W + t), A(H + t, W + t)]; r0, r1 = A(H + t - 3.1, W / 2), A(-0.0, W / 2); zt, ze = 96.65, top + .02; hl = np.hypot(W / 2 + t, 1.7) / 2      # hipped roof against the front
    T.quad([*C_[0], ze], [*C_[1], ze], [*r1, zt], [*r0, zt], k, [(0, 0), (2.8, 0), (2.8, hl), (1.5, hl)]); T.quad([*C_[2], ze], [*C_[3], ze], [*r0, zt], [*r1, zt], k * .96, [(0, 0), (2.8, 0), (1.3, hl), (0, hl)]); T.add([[[*C_[3], ze], [*C_[0], ze], [*r0, zt]]], k * .9, [[(0, 0), (4, 0), (2, hl)]])
    s.S('bars').quad(*[[*p, ze - .03] for p in C_[::-1]], lin('#1c1a18'))      # dark boards inside
    for a, b in zip([C_[2], C_[3], C_[0]], [C_[3], C_[0], C_[1]]): s.S('stone').quad([*a, ze - .1], [*b, ze - .1], [*b, ze + .05], [*a, ze + .05], lin('#a08a78'))
    # cross on the gable
    p = c(.05, 4.4); S.box([*p, 100.25], U_, (.5, .5, .32), lin(STONE)); W_ = s.S('lime'); W_.box([*p, 100.55], U_, (.1, .1, 1.15), lin(STONE)); W_.box([*p, 101.25], V_, (.62, .1, .1), lin(STONE))
    # bell turret, photos 299, 302: open on all four sides, bell-shaped cap
    p = c(2.9, 9.75); L.box([*p, 94.], U_, (2.3, 2.3, 3.), lin(WHITE)); S.box([*p, 97.], U_, (2.5, 2.5, .22), lin(STONE)); z0 = 97.22
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): L.box([*(p + U_ * i * .78 + V_ * j * .78), z0], U_, (.62, .62, 2.6), lin(WHITE))
    for (u, v) in ((U_, V_), (V_, -U_)):
        for e in (-1, 1):      # arches between the pillars
            o = p + v * e * .92; k = np.linspace(0, np.pi, 11); f_ = lambda x, z, d=0.: [*(o + u * x + v * e * d), z]
            for a, b in zip(k, k[1:]):
                Q_ = [f_(.47 * np.cos(a), 98.95 + .47 * np.sin(a), .1), f_(.47 * np.cos(a), 99.85, .1), f_(.47 * np.cos(b), 99.85, .1), f_(.47 * np.cos(b), 98.95 + .47 * np.sin(b), .1)]; L.quad(*Q_, lin(WHITE)); L.quad(*Q_[::-1], lin(WHITE))
    S.box([*p, 99.8], U_, (2.45, 2.45, .16), lin(WHITE)); S.box([*p, 99.96], U_, (2.7, 2.7, .16), lin(WHITE)); s.S('bars').rod([*p, 98.75], [*p, 99.5], .34, lin('#4b4a3c'), 10, .16)
    s.objects.append(('turret', lathe([*p, 100.1], [(1.24, 0), (1.2, .18), (.98, .3), (.93, .45), (1.02, .62), (.98, .85), (.78, 1.1), (.48, 1.35), (.3, 1.6), (.26, 1.75), (.36, 1.82), (.34, 1.95), (.2, 2.1), (.17, 2.25), (.22, 2.38), (.12, 2.52), (0.001, 2.58)], 24), np.array(lin(WHITE))[None, None], None, None, 'floor'))
    # obelisk before the porch, photos 301, 311
    p = A(H + 1.35, W / 2 + .35); z = s.at(*p); M = s.S('stonework2')
    for a, b, d, e in ((-.2, .22, .62, .62), (.22, .42, .52, .5), (.42, .95, .36, .33), (.95, 1.03, .4, .4), (1.03, 1.25, .33, .3), (1.25, 3.0, .3, .165), (3.0, 3.1, .22, .24), (3.1, 3.22, .2, .1)): four(M, p, U_, z + a, z + b, d, e, STONE)
    ring(s, [p + U_ * i * .55 + V_ * j * .55 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z - .5, z + 3); ring(s, [A(H - 1.55, -.85), A(H - 3.95, -.85), A(H - 3.95, .1), A(H - 1.55, .1)][::1], 90, 93)
def lady(s, p):
    """Photo 319: veiled figure 1.05 m high, leaning forward, hands held out, folds in the robe; no face."""
    f = np.array([-.6, -.8]); w = np.array([.8, -.6]); p = np.array(p); T, C = [], []; k = np.linspace(0, 2 * np.pi, 41); white, blue, gold, skin = (np.array(lin(q)) for q in ('#eceeea', '#a9cbd6', '#c9a13b', '#d8b59a'))
    def tube(rows, col, fold=0.):      # rows: height, how far forward, half depth, half width
        q = lambda i, a: [*(p[:2] + f * (rows[i][1] + rows[i][2] * np.cos(a) * (1 + fold * np.sin(9 * a + i * .3) * max(0, 1 - rows[i][0]))) + w * rows[i][3] * np.sin(a) * (1 + fold * np.sin(9 * a + i * .3) * max(0, 1 - rows[i][0]))), p[2] + rows[i][0]]
        for i in range(len(rows) - 1):
            for a, b in zip(k, k[1:]): t = [q(i, a), q(i, b), q(i + 1, b), q(i + 1, a)]; T.extend([[t[0], t[2], t[1]], [t[0], t[3], t[2]]]); C.extend([col, col])
    tube([(0, 0, .2, .2), (.05, 0, .19, .19), (.1, 0, .12, .12)], blue); tube([(.06, -.01, .14, .15), (.2, -.01, .125, .14), (.45, 0, .11, .135), (.65, .01, .1, .14), (.76, .02, .09, .135), (.82, .03, .07, .1), (.86, .045, .062, .07), (.9, .055, .068, .064), (.96, .06, .07, .064), (1.0, .055, .05, .05), (1.03, .05, .002, .002)], white, .1)
    tube([(.97, .06, .062, .056), (1.0, .06, .064, .058), (1.05, .06, .075, .07), (1.051, .06, .06, .055), (.99, .06, .05, .045)], gold)
    for e in (-1, 1):
        a, b, h = (np.array([*(p[:2] + f * x + w * e * y), p[2] + z]) for x, y, z in ((.03, .1, .74), (.17, .07, .64), (.25, .05, .66)))
        for P, Q, r0, r1, col in ((a, b, .045, .04, white), (b, h, .02, .012, skin)):
            d = (Q - P) / np.linalg.norm(Q - P); m = np.cross(d, (0, 0, 1.)); m /= np.linalg.norm(m); n = np.cross(m, d); g = lambda X, R, t: X + (m * np.cos(t) + n * np.sin(t)) * R; t = np.linspace(0, 2 * np.pi, 11)
            for x, y in zip(t, t[1:]): T.extend([[g(P, r0, x), g(Q, r1, y), g(P, r0, y)], [g(P, r0, x), g(Q, r1, x), g(Q, r1, y)], [g(Q, r1, x), Q + d * r1, g(Q, r1, y)]]); C.extend([col] * 3)
    T, C = np.array(T, float), np.array(C)[:, None].repeat(3, 1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s.objects.append(('lady', T[np.linalg.norm(n, axis=1) > 1e-9], C[np.linalg.norm(n, axis=1) > 1e-9], None, None, 'floor'))
def shrine(s):
    """Photos 318, 319: stepped foot, four white pillars with glass between them, small tiled roof; the figure is a plain robe."""
    p = np.array((723.5, 386.1)); z = s.at(*p); u = np.array([.94, -.34]); u /= np.hypot(*u); v = np.array([-u[1], u[0]]); M, L = s.S('stonework2'), s.S('lime')
    for d, a, b in ((1.25, -.2, .16), (.98, .16, .32)): four(M, p, u, z + a, z + b, d, d, STONE)
    for d, e, a, b in ((.78, .78, .32, .42), (.7, .64, .42, 1.0), (.74, .74, 1.0, 1.1)): four(L, p, u, z + a, z + b, d, e, WHITE)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): L.box([*(p + u * i * .5 + v * j * .5), z + 1.1], u, (.24, .24, 1.5), lin(WHITE))
    L.box([*p, z + 2.5], u, (1.3, 1.3, .22), lin(WHITE)); s.hip(Polygon([p + u * i * .66 + v * j * .66 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), z + 2.72, z + 3.3, TILE, out=.26, steep=.6)
    lady(s, [*p, z + 1.22])
    for e, w in ((u, v), (v, u)):
        for k in (-1, 1): L.box([*(p + e * k * .5), z + 1.1], w, (.76, .16, .14), lin(WHITE)); L.box([*(p + e * k * .5), z + 2.28], w, (.76, .16, .22), lin(WHITE))
    ring(s, [p + u * i * 1.1 + v * j * 1.1 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z - .5, z + 3)
def panel(s):
    """Photos 310, 370, 378: tile picture of the view on a leaning stone table with three round feet, at the rounded corner in the south-west."""
    p = np.array((725.75, 364.0)); d = np.array((-.72, -.69)); d /= np.hypot(*d); u = np.array([-d[1], d[0]]); z = s.at(*p); W, D = 1.65, .62; h = lambda t: .78 + .2 * t; M = s.S('stonework2'); q = lambda i, t, k: [*(p + u * i * W + d * t * D), z + h((t + 1) / 2) + k]
    a, b, c_, e = q(-1, -1, 0), q(1, -1, 0), q(1, 1, 0), q(-1, 1, 0); f = lambda P, k: [P[0], P[1], P[2] + k]; R = [a, b, c_, e]
    if (b[0] - a[0]) * (c_[1] - b[1]) - (b[1] - a[1]) * (c_[0] - b[0]) < 0: R = R[::-1]
    M.quad(*R, lin(STONE), [(0, 0), (1.6, 0), (1.6, .6), (0, .6)]); M.quad(*[f(k, -.16) for k in R[::-1]], lin(OLD)); [M.quad(f(x, -.16), f(y, -.16), y, x, lin(STONE), [(0, 0), (1, 0), (1, .1), (0, .1)]) for x, y in zip(R, R[1:] + R[:1])]
    for i in (-.72, 0, .72): M.rod([*(p + u * i * W), z - .1], [*(p + u * i * W), z + .74], .17, lin(STONE), 14)
    q2 = lambda i, t: [*(p + u * i * W * .94 + d * t * D * .86), z + h((t * .86 + 1) / 2) + .006]; T = [q2(-1, -1), q2(1, -1), q2(1, 1), q2(-1, 1)]; U = [(0, 1), (1, 1), (1, 0), (0, 0)]; n = np.cross(np.subtract(T[1], T[0]), np.subtract(T[2], T[0]))[2]
    if n < 0: T, U = T[::-1], U[::-1]
    s.objects.append(('tiles', np.array([[T[0], T[1], T[2]], [T[0], T[2], T[3]]], float), np.ones((1, 1, 3)), np.array([[U[0], U[1], U[2]], [U[0], U[2], U[3]]], float), 'panel', 'floor')); K = [p - u * W - d * D, p + u * W - d * D, p + u * W + d * D, p - u * W + d * D]; K = K if n > 0 else K[::-1]; ring(s, K, z - .5, z + 2)
def bench(s, a, b, h=.44, w=.46):
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); v = np.array([-u[1], u[0]]) * w / 2; z = s.at(*((a + b) / 2)); s.S('stonework2').box([*(a + b) / 2, z - .3], u, (np.hypot(*(b - a)), w, h + .3), lin(STONE)); ring(s, [a - v, b - v, b + v, a + v], z - .4, z + h)
def trees(s):
    r = np.random.default_rng(8); out = {}
    for x, y, _, h, k in json.loads((s.D / 'data/tree_tops.json').read_text()):
        if k == 'cypress': x, y = 738.3, 389.3      # photo 298: in the bed south of the obelisk, the city's list has it on the obelisk
        k = 'pine' if k == 'dark' else 'olive' if k == 'judas' else k      # (g) the round crown in the south: pines all round it in photo 369
        if np.hypot(x - 723.5, y - 386.1) < 2.4: x, y = 725.9, 387.3      # clear of the shrine's foot
        if s.built.buffer(.6).contains(Point(x, y)): q = s.built.buffer(1.).exterior if s.built.geom_type == 'Polygon' else s.built.buffer(1.).boundary; w = q.interpolate(q.project(Point(x, y))); x, y = w.x, w.y
        out.setdefault(k, []).append([round(float(x), 1), round(float(y), 1), round(s.at(x, y) + .02, 2), round(r.uniform(0, 360)), round(h / 9, 2), h])
    line = LineString(WALL[1:]); n = 0      # shrubs before the white walls, photo 325
    for t in np.arange(1.5, line.length - 1, 2.3):
        if r.random() < .22: continue
        a, b = (np.array(line.interpolate(q).coords[0]) for q in (t, t + .1)); w = np.array([b[1] - a[1], a[0] - b[0]]) / np.hypot(*(b - a)); p = a - w * r.uniform(.9, 2.6) * (1 if Polygon(WALL).contains(Point(a + w * .1)) else -1)
        if s.O.buffer(-.8).contains(Point(p)): out.setdefault('zbush', []).append([round(float(p[0]), 1), round(float(p[1]), 1), round(s.at(*p) - .7, 2), round(r.uniform(0, 360)), .3, round(r.uniform(3., 4.4), 1)])
    ledge = Polygon(WALL).buffer(0).difference(TERRACE).buffer(-1.1)
    for x, y in r.uniform((711, 361), (727, 402), (400, 2)):
        if len(out['zbush']) < 34 and ledge.contains(Point(x, y)) and all(np.hypot(x - q[0], y - q[1]) > 2.4 for q in out['zbush']): out['zbush'].append([round(x, 1), round(y, 1), round(s.at(x, y) - .8, 2), 0, .3, round(r.uniform(3., 3.6), 1)])
    (s.D / 'data/trees.json').write_text(json.dumps(out)); print({k: len(v) for k, v in out.items()}, 'trees')
def build(s):
    s.own['238326582'] = 1; s.feet['238326582'] = s.feet['238326582'].union(Polygon([c(-5.2, .72), c(0, .72), c(0, 8.07), c(-5.2, 8.07)])).buffer(.02); levels(s); s.joins = [('terrace', 'ground', [(735.3, 379.3), (736.7, 383.6), (738.9, 386.2), (741.1, 388.7), (742.9, 397.2)])]; s.ground(); [s.houses[i].update(top=s.houses[i]['eaves'] + 1.) for i in ('238346315', '851796080')]; s.solid(); s.plain({'185492962': '#f0ead8', '851588159': '#e9e4da'})
    balustrade(s, [(743.5, 407.5), *RIM[1:15]]); balustrade(s, [*RIM[14:], *STREET[1:]]); q = lambda a, b, t: tuple(np.array(a) + np.subtract(b, a) * t); balustrade(s, [q(WALL[2], WALL[3], .3), *WALL[3:8], q(WALL[7], WALL[8], .5)], mesh=False)
    chapel(s); shrine(s); panel(s); bench(s, (742.15, 402.35), (743.3, 399.7)); bench(s, (739.3, 401.75), (741.7, 402.6), .5, .4); bench(s, (734.6, 366.2), (734.9, 372.)); bench(s, (722.2, 379.), (722.3, 383.3))
    w = s.way(851588155)[1:]; s.barrier([tuple(p) for p in w], 1.05, WHITE, .22); z = [s.at(*p) + 1.05 for p in w]
    for a, b, i, j in zip(w, w[1:], z, z[1:]): [s.S('blue').quad(*q, lin('#4f9fc4')) for q in ([[*a, i], [*b, j], [*b, j + .75], [*a, i + .75]], [[*b, j], [*a, i], [*a, i + .75], [*b, j + .75]])]
    s.barrier([(751.3, 399.05), (757.8, 403.05), (764.3, 407.05)], 1.5, '#dcd8cd', .25)
    for x, y in ((741.2, 401.2), (737.9, 384.0), (729.4, 398.9), (726.6, 369.4)): z = s.at(x, y); M = s.S('post'); M.rod([x, y, z - .1], [x, y, z + 1.15], .03, lin('#23262a'), 6); M.rod([x + .2, y, z + .42], [x + .2, y, z + 1.05], .19, lin('#23262a'), 12); M.rod([x + .2, y, z + 1.09], [x + .2, y, z + 1.14], .215, lin('#1b1d20'), 12); ring(s, [(x - .1, y - .2), (x + .42, y - .2), (x + .42, y + .2), (x - .1, y + .2)], z - .4, z + 1.2)      # litter bins, photos 298, 301, 369
    lamps = [(734.7, 396.4), (726.3, 393.6), (721.2, 384.0), (721.6, 374.6), (727.5, 367.4), (738.3, 385.0), (750.1, 379.3), (739.6, 359.9)]; (s.D / 'data/things.json').write_text(json.dumps({'garden_lamp': [[x, y, round(s.at(x, y), 2), 0] for x, y in lamps]})); s.lamps = lamps
    s.objects.append(('globes', np.concatenate([lathe([x, y, s.at(x, y) + 2.79], [(.06, 0), (.13, .03), (.18, .09), (.212, .17), (.222, .25), (.205, .34), (.15, .42), (.09, .46), (.05, .5), (.001, .52)], 20) for x, y in lamps]), np.array(lin('#eceeec'))[None, None], None, None, 'part'))      # round glass over the many-cornered one of the shared lamp
    for x, y in lamps: z = s.at(x, y); ring(s, [(x - .14, y - .14), (x + .14, y - .14), (x + .14, y + .14), (x - .14, y + .14)], z - .4, z + 4)
    # buttresses of the white wall, photo 325
    P = curve(RIM, 100.); n = -sides(P)
    for i in (5, 8, 11, 14):
        p, m = P[i], n[i]; t = np.array([-m[1], m[0]]); z1 = s.at(*(p - m * .8)) - .5; z0 = s.at(*(p + m * 1.3)) - .4; M = s.S('plaster'); k = lin('#ddd8cc'); q = lambda i, d, z: [*(p + t * i * .55 + m * d), z]; h = z1 - z0
        if h < 1.5: continue
        M.quad(q(-1, 1.25, z0), q(1, 1.25, z0), q(1, .22, z1), q(-1, .22, z1), k, [(0, 0), (.3, 0), (.3, h / 4), (0, h / 4)])
        for e in (-1, 1):
            Q = [q(e, -.1, z0), q(e, 1.25, z0), q(e, .22, z1), q(e, -.1, z1)]; out = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[:2] @ (t * e); M.quad(*(Q if out > 0 else Q[::-1]), k, [(0, 0), (.33, 0), (.1, h / 4), (0, h / 4)])
        s.S('stone').quad(*[q(a, d, z1 + .01) for a, d in ((-1, -.1), (-1, .24), (1, .24), (1, -.1))][::-1], lin(STONE), [(0, 0), (.1, 0), (.1, .5), (0, .5)])
    trees(s)
    for to, names in (('stone', ('slabstone', 'stonework2', 'kerb', 'roof')), ('plaster', ('cliff',)), ('bars', ('post', 'door', 'blue'))):      # one draw per picture: the light version may have 20
        for k in names:
            if (v := s.soup.pop(k, None)) and v.n: s.S(to).add(*v.get())
    two = [o for o in s.objects if o[0] in ('turret', 'lady')]; s.objects = [o for o in s.objects if o[0] not in ('turret', 'lady')]; s.objects.append(('turret', np.concatenate([o[1] for o in two]), np.concatenate([np.broadcast_to(o[2], o[1].shape) for o in two]), None, None, 'floor'))
    return s
