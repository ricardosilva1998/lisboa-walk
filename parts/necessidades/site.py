# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Palácio das Necessidades with its square: levels, streets, palace, chapel, fountain. Built by parts/arte_antiga/stand.py. Numbers: laser (cache/roofmap, groundmap of parts/arte_antiga/cache/roofmap.py) and map lines (ids in the code), photos in STUDY.md."""
import json, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from stand import P, ccw, flat, lin, polys, sweep
sys.path.insert(0, str(P / 'carved')); import necessidades as N; N.PORCH, N.WALL = 4.65, 4.2      # carved front: axis of its columns, wall behind them (porch 5.2 m deep: map line 965245041 and laser)
PINK, STONE, DARK, GREEN, WHITE = '#dfb3ad', '#d3ccbd', '#2a3138', '#22382f', '#e9e6de'
big = lambda *p: Polygon(p).buffer(0)
FRONT = [(-2870.2, 111.8), (-2864.5, 96.3), (-2863.7, 96.3), (-2848.3, 69.9), (-2848.6, 69.2), (-2836.0, 56.1), (-2829.4, 60.), (-2815.8, 70.8), (-2809.4, 75.7), (-2802.6, 67.2), (-2796.1, 58.8), (-2799.7, 55.9), (-2785.2, 64.9), (-2800.4, 84.1), (-2797.2, 86.7), (-2782., 67.5), (-2773.9, 73.3), (-2821.8, 156.), (-2825.5, 161.4), (-2834.5, 156.2), (-2849.9, 147.)]
MAIN, NARROW = big((-2850.0, 101.2), (-2838., 81.4), (-2816.7, 93.1), (-2828.4, 112.5)), big((-2833.6, 149.5), (-2817.6, 122.8), (-2819.9, 121.4), (-2808., 101.6), (-2801.7, 105.4), (-2829.7, 151.8))
TERR = big((-2836., 56.1), (-2829.4, 60.), (-2815.8, 70.8), (-2809.4, 75.7), (-2802.6, 67.2), (-2796.1, 58.8), (-2799.7, 55.9), (-2801., 53.1), (-2821.1, 37.6))
TALL = big((-2811.8, 148.6), (-2820.5, 163.2), (-2815.5, 167.2), (-2806.3, 172.7), (-2792.1, 180.8), (-2793.2, 182.6), (-2771.9, 194.8), (-2763., 199.9), (-2742.6, 163.2), (-2766.5, 149.5), (-2777.8, 143.), (-2789.5, 163.)).difference(big((-2772.6, 172.6), (-2767.9, 164.4), (-2759.7, 169.1), (-2764.3, 177.2)))
WINGS = big((-2803.2, 153.4), (-2791.2, 132.7), (-2779.3, 139.7), (-2777.7, 137.), (-2789.4, 130.1), (-2784.2, 121.4), (-2791.8, 117.), (-2776.9, 91.2), (-2777.6, 90.8), (-2773.2, 83.1), (-2763.7, 88.5), (-2757.9, 78.5), (-2734., 91.6), (-2738.9, 100.1), (-2749.4, 94.1), (-2767.6, 125.8), (-2766.1, 126.7), (-2760.3, 130.), (-2758.6, 127.2), (-2749.1, 132.6), (-2751., 135.8), (-2743.8, 139.9), (-2725.3, 107.9), (-2734.3, 102.7), (-2729.5, 94.2), (-2705.9, 107.3), (-2710.7, 115.5), (-2714., 113.6), (-2742.6, 163.2), (-2766.5, 149.5), (-2777.8, 143.), (-2789.5, 163.))
PORCH = [(-2878.5, 119.3), (-2875.1, 110.)]; C = np.array([-2912.6, 103.]); TURN = np.arctan2(12., 35.6)      # fountain; the masks look at the chapel and at right angles to it
# Beco do Tremoceiro: 6 m up between two houses. R corner of the house 894759283, D along its lane side, E along its street side (south), F away from it over the pavement
R, D, E = np.array([-2889.15, 171.03]), np.array([.845, -.534]), np.array([-.236, -.972]); F = np.array([-E[1], E[0]]); BECO = (10.9, 13.46, 16.9)      # heights: lane, landing, pavement
# where the simple city's ground jumps up and down along our outline: (x, y, height our ground takes there, top of the low wall on it or None)
CALM = [[(-2874.75, 194.81, 17.3, 18.5), (-2873.7, 195.4, 17.7, 18.8), (-2873.43, 196.68, 18.1, 19.4), (-2873.19, 196.62, 18.1, 19.5), (-2872.3, 198.45, 18.7, 20.1), (-2871.3, 199.3, 18.9, 20.2), (-2871.3, 200.5, 19.0, 20.3), (-2868.5, 206.25, 19.4, 20.6), (-2867.19, 208.44, 19.5, 20.7), (-2865.9, 209.76, 19.5, 20.7)],
    [(-2946.3, 109.7, 9.6, 10.3), (-2946.3, 108.3, 9.0, 10.2), (-2946.56, 107.19, 8.5, 9.6), (-2944.19, 106., 7.8, 8.8)], [(-2765.56, 13.94, 26.3, 26.9), (-2769.19, 12.88, 26.4, 27.1), (-2771.2, 11.12, 25.4, 26.3), (-2773.06, 9.5, 24.1, None)], [(-2889.69, 173.59, 17.1, None), (-2888.19, 174.45, 17.1, None)]]
def along(pts, q, k):      # value k of the points of a line, at points q beside it
    l = LineString([p[:2] for p in pts]); return np.interp(shapely.line_locate_point(l, shapely.points(q)), [l.project(Point(p[:2])) for p in pts], [p[k] for p in pts])
def calm(s):
    s.__class__.border(s)
    for pts in CALM: m = shapely.distance(LineString([p[:2] for p in pts]), shapely.points(s.edge[:, :2])) < .03; s.edge[m, 2] = along(pts, s.edge[m, :2], 2)
def ledge(s, pts, down, colour='#cfc5ad'):
    """Low wall just inside the outline, its top along the points (x, y, .., top); stops the walk on both sides."""
    g = ccw(max(polys(LineString([p[:2] for p in pts]).buffer(.3, cap_style='flat', join_style='mitre').intersection(s.O)), key=lambda g: g.area)); M, c, h = s.S('plaster'), lin(colour), lambda q: along(pts, q, -1); t = flat(g); M.add(np.dstack([t, h(t.reshape(-1, 2)).reshape(t.shape[:2])]), c, t / 4)
    q = np.array(g.exterior.coords)[:, :2]; z = h(q); [M.quad([*a, y - down], [*b, w - down], [*b, w], [*a, y], c, [(0, 0), (1, 0), (1, 1), (0, 1)]) for a, b, y, w in zip(q, q[1:], z, z[1:])]
    for a, b in zip(pts, pts[1:]): z = (min(a[-1], b[-1]) - down, max(a[-1], b[-1])); s.walls += [[*a[:2], *b[:2], *z], [*b[:2], *a[:2], *z]]
def sheet(M, at, g, d, c, back=False): t = flat(g); t = t[:, ::-1] if back else t; M.add([[at(x, d, z) for x, z in q] for q in t], c, t / 4)      # upright wall with holes: g in (x, z), at of Stand.front
def reveal(M, at, h, d0, d1, c): [M.quad(at(p[0], d0, p[1]), at(q[0], d0, q[1]), at(q[0], d1, q[1]), at(p[0], d1, p[1]), c) for p, q in zip(h, [*h[1:], h[0]])]
arch = lambda m, r, z0, z1, n=12: [(m + r, z0), *[(m + r * np.cos(k), z1 + r * np.sin(k)) for k in np.linspace(0, np.pi, n + 1)], (m - r, z0)]
def ring(M, at, m, z, r0, r1, d, c, d0=None, a=(0, np.pi), n=12):
    """Flat ring round (m, z) at d out of the wall; d0: its thickness goes back to there."""
    k = np.linspace(*a, n + 1); p = lambda r, w, e: at(m + r * np.cos(w), e, z + r * np.sin(w))
    for v, w in zip(k, k[1:]):
        M.quad(p(r0, v, d), p(r1, v, d), p(r1, w, d), p(r0, w, d), c) if r0 else M.add([[at(m, d, z), p(r1, v, d), p(r1, w, d)]], c)
        if d0 is not None: M.quad(p(r1, v, d), p(r1, v, d0), p(r1, w, d0), p(r1, w, d), c); r0 and M.quad(p(r0, v, d0), p(r0, v, d), p(r0, w, d), p(r0, w, d0), c)
def hood(M, at, m, w, z0, z1, t, d, c, d0=0.):      # two slanting stones that meet over m
    for x0, x1, a, b, e in ((m - w, m, z0, z1, 1), (m, m + w, z1, z0, -1)):
        M.quad(at(x0, d, a - t), at(x1, d, b - t), at(x1, d, b), at(x0, d, a), c); M.quad(at(x0, d, a), at(x1, d, b), at(x1, d0, b), at(x0, d0, a), c); M.quad(at(x1, d, b - t), at(x0, d, a - t), at(x0, d0, a - t), at(x1, d0, b - t), c); x, z = (x0, a) if e > 0 else (x1, b); M.quad(*[at(x, *q) for q in ((d0, z - t), (d, z - t), (d, z), (d0, z))][::e], c)
def levels(s):
    W = s.way; s.next, s.raised = [], {'hill', 'plots', 'road'}; L = []; a, b = np.array(PORCH[0]), np.array(PORCH[1]); u = (b - a) / np.hypot(*(b - a)); o = np.array([u[1], -u[0]]); q = lambda x, d: tuple(a + u * x + o * d); W_ = np.hypot(*(b - a))
    s.porch = big(q(0, -.95), q(W_, -.95), q(W_, -5.2), q(0, -5.2)); L.append(('porch', s.porch, 17.55, 'slabs')); L += [(f'stc{i}', big(q(-k, k - 1), q(W_ + k, k - 1), q(W_ + k, -5.2), q(-k, -5.2)), 17.55 - .14 * (i + 1), 'steps') for i in range(4) for k in [.05 + .33 * (i + 1)]]      # the steps run between the blocks of the columns and round to the side arches (photos 171, 125)
    L += [(f'stf{i}', Point(C).buffer(7.7 + .42 * i, 24), 17.05 - .14 * i, 'steps') for i in range(4)]
    L += [('terrace', TERR, 21.3, 'gravel')]
    lane = lambda x0, x1: big(*[tuple(R + D * x + np.array([-D[1], D[0]]) * y) for x, y in ((x0, -1.5), (x1, -1.5), (x1, 8), (x0, 8))]); P0, NE = CALM[3][0][:2], tuple(R + F * 1.45 - E * 2.6); high = big(P0, NE, (-2884, 180), (P0[0], 180)); side = (lambda x0, x1, y0, y1: big(*[tuple(R + F * x + E * y) for x, y in ((x0, y0), (x0, y1), (x1, y1), (x1, y0))]))
    L += [*s.flight('l', lane(-4.22, -.3).difference(high), R - D * 4.22, R - D * .3, *BECO[:2], 14), *s.flight('m', side(-1, 1.45, 0, 5.32), R, R + E * 5.32, *BECO[1:], 19), ('stland', big(tuple(R - D - F), (-2890.13, 174.22), P0, NE, tuple(R + F * 1.45), tuple(R - F)), BECO[1], 'steps'), ('beco', lane(-13, -4.2), lambda x, y: BECO[0] + .09 * ((x - R[0]) * D[0] + (y - R[1]) * D[1] + 4.22), None)]
    L += s.flight('b', big((-2798.6, 28.), (-2795.8, 29.9), (-2804.6, 43.4), (-2807.4, 41.6)), (-2805., 41.), (-2797.2, 29.2), 19.7, 23.1, 20)
    wall, foot = [(-2904, 158), (-2913, 157), (-2920, 155), (-2936, 134), (-2931, 102)], [(-2929, 88), (-2924, 62), (-2924, 57), (-2925, 52), (-2926, 49)]
    L += [('road', big(*wall, *foot, (-2930, 30), (-2990, 30), (-2990, 190), (-2907, 190)), 'laser', None), ('plots', big(*wall[-1:], (-2909, 77), (-2890, 55), (-2870, 32), (-2869, 31), (-2866, 28), (-2855.1, 44.2), (-2841.1, 29.3), (-2838.6, 17.7), (-2826.6, -3.5), (-2821.1, -13.8), (-2810.8, -32.3), (-2806, -45), (-2960, -45), (-2940, 40), *foot[::-1]), 'laser', None)]
    L += [('park', big((-2866, 157.6), (-2872, 162), (-2876, 195), (-2866, 217), (-2856, 245), (-2700, 260), (-2705, 231), (-2744, 210), (-2763, 200), (-2790, 178), (-2811.7, 181.9), (-2823.4, 175.1), (-2839, 169), (-2842, 167), (-2857, 161)), 'laser', None), ('gard1', big((-2763, 200), (-2744, 210), (-2705, 231), (-2685, 197), (-2713, 182), (-2743, 165)), 'laser', None), ('gard2', big((-2743, 165), (-2713, 182), (-2685, 197), (-2670, 171), (-2656, 148), (-2651, 141), (-2689, 120), (-2706, 107.3), (-2714, 113.6)), 'laser', None)]
    L += [('lawn', big((-2704, 88), (-2709, 70), (-2701, 61), (-2690, 57), (-2670, 57), (-2670, 95), (-2694, 93)), 'laser', 'grass'), ('yard', big((-2805, 42), (-2790, 52), (-2783, 41), (-2791, 37), (-2788, 32), (-2796.5, 27.5), (-2799, 27.8)), 23.1, 'paving'), ('hill', box(-2960, -60, -2600, 280), 'laser', None)]
    s.levels = L; s.joins = [('road', 'hill', [(-2904, 158), (-2905.5, 172)]), ('plots', 'hill', [(-2841.1, 29.3), (-2838.6, 17.7)])]; s.wall_of = {'terrace': ('plaster', PINK), 'porch': 'block', **{n: 'block' for n, *_ in L if n[:3] in ('stl', 'stm')}}; s.border = lambda: calm(s)
    s.avoid = Point(C).buffer(10.)
    b_ = lambda i, r: s.line(i).buffer(r, cap_style='flat', join_style='mitre'); street = unary_union([b_(758624438, 4.6), *[b_(i, 3.2) for i in (51598392, 209558825, 226968493, 1157019468, 23686516, 23686525, 226966282, 226966283, 226966284, 226966285, 226966286, 371759000, 965245030, 226966280)], *[b_(i, 2.3) for i in (226966279, 226968494, 226968492, 236953024, 965261138)], *[Polygon(W(i)).buffer(.02) for i in (966811313, 966811312)]]).buffer(1.5).buffer(-1.5)
    square = big(*wall, (-2909, 77), (-2890, 55), (-2870, 32), (-2856, 46), (-2850, 52), (-2872, 78), (-2888, 112), (-2893, 143), (-2893, 158)).difference(b_(758624438, 6.4))
    way = unary_union([*[LineString(W(i)).buffer(1.7) for i in (236953022, 236953025, 236953026, 236953027, 585931183, 965260719, 1047671531, 965245026, 1150190800)], LineString(W(236953387)).buffer(2.3), Point(C).buffer(13.5), *[LineString(w['pts']).buffer(1.3) for w in s.W.values() if w['tags'].get('surface') == 'fine_gravel'], LineString([(-2888, 108.8), (-2900, 104.5)]).buffer(3.2)])
    court = unary_union([MAIN.buffer(-1.4), NARROW.buffer(1), big((-2738.9, 100.1), (-2749.4, 94.1), (-2767.6, 125.8), (-2743.8, 139.9), (-2725.3, 107.9), (-2734.3, 102.7)), b_(247941038, 2.5), big((-2773.9, 73.3), (-2821.8, 156), (-2817, 158), (-2770, 77))])
    rilvas = unary_union([b_(i, 3.4) for i in (371759000, 965245030, 226966286)]).buffer(4).buffer(-4).difference(Polygon(W(966811313)))      # small stones before the gate (photos 119, 124)
    s.surfaces = [('sett', rilvas), ('asphalt', street), ('gravel', way.intersection(unary_union([square, L[-6][1], TERR]))), ('grass', square), ('sett', court)]; s.rest = {'park': 'grass', 'gard1': 'gravel', 'gard2': 'gravel'}; return s
def bays(s, a, b, n, gate=None, wide=False):
    """Front of the palace: ground windows with louvres, stone band, balcony windows with pointed hoods and white shutters, frieze and cornice."""
    L, u, o, slab, pane, at = s.front(a, b, STONE); w = L / n      # riv_standin: seen from afar only; near by near.js hangs the frames, hoods, railings and shutters of parts/windows
    slab(0, L, 15.5, 17.75, .1); slab(0, L, 21.75, 22.05, .14); slab(0, L, 27.75, 28.7, .1); slab(-.3, L + .3, 28.7, 29.2, .5)
    for x in (0, L - .7): slab(x, x + .7, 17.75, 27.75, .1)
    for i in range(n):
        m = w * (i + .5)
        if i == gate:      # arch with its stone balcony; the big door stays shut (photo 177)
            slab(m - 2.2, m - 1.55, 16., 21., .35); slab(m + 1.55, m + 2.2, 16., 21., .35); pane(m - 2.1, m + 2.1, 20.2, 22.4, 'stone', STONE, .16); pane(m - 1.55, m + 1.55, 16., 20., 'door', '#24382f', .2); k = np.linspace(0, np.pi, 11); s.S('door').add([[at(m, .2, 20.), at(m + 1.55 * np.cos(p), .2, 20. + 1.45 * np.sin(p)), at(m + 1.55 * np.cos(q), .2, 20. + 1.45 * np.sin(q))] for p, q in zip(k, k[1:])], lin('#24382f')); slab(m - 1.9, m + 1.9, 22.2, 22.55, 1.2); slab(m - 1.9, m + 1.9, 23.35, 23.5, .2, 1.)
            for x in np.arange(m - 1.75, m + 1.8, .29): s.N('stonework').rod(at(x, 1.1, 22.55), at(x, 1.1, 23.35), .07, lin(STONE), 6, .05)
            for e in (-1, 1):      # sentry boxes, empty
                sentry(s, at, m + e * 3.7)
        else:
            pane(m - .9, m + .9, 17.85, 20.9, 'standin', STONE, .06); pane(m - .65, m + .65, 18.15, 20.65, 'glass', DARK, .09); slab(m - 1.25, m + 1.25, 22.05, 22.2, .75, mat='standin')
        pane(m - .95, m + .95, 22.2, 25.85, 'standin', STONE, .06); pane(m - .68, m + .68, 22.25, 25.55, 'glass', DARK, .1)
        for e in (-1, 1): pane(m + e * 1.1 - .34, m + e * 1.1 + .34, 22.35, 25.5, 'standin', WHITE, .13)
        S = s.S('standin'); st = lin(STONE)      # pointed hood
        for x0, x1, z0, z1 in ((-1.3, 0, 26.15, 27.), (0, 1.3, 27., 26.15)): p = [at(m + x0, 0, z0 - .25), at(m + x1, 0, z1 - .25), at(m + x1, 0, z1), at(m + x0, 0, z0)]; q = [[*(np.array(v[:2]) + o * .35), v[2]] for v in p]; S.quad(*q, st); S.quad(p[1], p[0], q[0], q[1], st); S.quad(q[3], q[2], p[2], p[3], st)
        slab(m - .2, m + .2, 25.85, 26.75, .3, mat='standin')
def sentry(s, at, m, d=.85):
    """White sentry box, empty: narrower towards the top, open arch in front (photo 119). m along the wall, d out of it: its middle."""
    z = s.at(*at(m, d, 0)[:2]) - .04; W, c, H = s.S('white'), lin(WHITE), 2.4; k = lambda h: 1 - .2 * h / H; f = lambda x, e, h: at(m + x * k(h), d + .6 * k(h) + e, z + h); h = arch(0, .37, .14, 1.62, 8); sheet(W, f, box(-.62, 0, .62, H).difference(Polygon(h)), 0, c); reveal(W, f, h, 0, -.95, lin('#a7a49c')); sheet(W, f, Polygon(h), -.95, lin('#8f8c85'))
    p = lambda r, h: [at(m + i * r[0], d + j * r[1], z + h) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; a, b = p((.62, .6), 0), p((.496, .48), H); [W.quad(a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i], c) for i in (1, 2, 3)]
    for r0, h0, r1, h1 in ((.72, -.2, .72, .1), (.62, H, .62, H + .09), (.62, H + .09, .05, H + .38)): a, b = p((r0, r0), h0), p((r1, r1), h1); [W.quad(a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i], c) for i in range(4)]; W.quad(*b, c); W.quad(*a[::-1], c)
    s.walls += [[*at(m + x0, d + y0, 0)[:2], *at(m + x1, d + y1, 0)[:2], z - .5, z + 3] for x0, y0, x1, y1 in ((-.65, -.8, -.65, .65), (-.65, .65, .65, .65), (.65, .65, .65, -.8))]
def sash(s, at, slab, m, z0, z1, w, split=.6, rim=.27):
    """Window of the gate houses: stone frame, dark green box, white casements with small panes (photo 124). From afar one flat stone behind the glass."""
    for x0, x1, a, b in ((m - w / 2 - rim, m - w / 2, z0 - rim, z1 + rim), (m + w / 2, m + w / 2 + rim, z0 - rim, z1 + rim), (m - w / 2, m + w / 2, z0 - rim, z0), (m - w / 2, m + w / 2, z1, z1 + rim)): slab(x0, x1, a, b, .12, near=True)
    s.S('standin').quad(at(m - w / 2 - rim, .01, z0 - rim), at(m + w / 2 + rim, .01, z0 - rim), at(m + w / 2 + rim, .01, z1 + rim), at(m - w / 2 - rim, .01, z1 + rim), lin('#cdc9be'))
    M = s.N('stonework'); s.S('shopglass').quad(at(m - w / 2, .02, z0), at(m + w / 2, .02, z0), at(m + w / 2, .02, z1), at(m - w / 2, .02, z1), lin(DARK)); q = lambda x0, x1, a, b, d, c: M.quad(at(x0, d, a), at(x1, d, a), at(x1, d, b), at(x0, d, b), lin(c)); t = z0 + (z1 - z0) * split
    q(m - w / 2, m + w / 2, z0, z1, .03, GREEN)
    for x0 in (m - w / 2 + .06, m + .012):
        for a, b in ((z0 + .06, t - .04), (t + .04, z1 - .06)):
            x1 = x0 + w / 2 - .072; q(x0, x1, a, b, .04, WHITE); n = max(2, round((b - a) / .42)); X, Y = np.linspace(x0 + .04, x1 - .015, 3), np.linspace(a + .04, b - .015, n + 1); [q(x, x + X[1] - X[0] - .025, y, y + Y[1] - Y[0] - .025, .05, '#39434a') for x in X[:2] for y in Y[:-1]]
def pavilion(s, p, k, d, e):
    """The two faces of a gate house on Largo do Rilvas that one sees: p its corner at the gate, k 1 or -1 the side it lies on (photos 124, 119)."""
    p = np.array(p); far, back = p + d * k * 7., p + e * 9.8
    for front, (a, b) in ((True, (far, p) if k > 0 else (p, far)), (False, (p, back) if k > 0 else (back, p))):
        L, u, o, slab, pane, at = s.front(a, b, '#cdc9be'); g = max(s.at(*at(x, .5, 0)[:2]) for x in (.5, L / 2, L - .5)); m = L / 2; gate = (0, 1)[k > 0] if front else (0, 1)[k < 0]      # which end lies at the gate
        slab(0, L, 31., g + .42, .1); slab(0, L, 36.25, 36.55, .07); slab(0, L, 38.98, 39.36, .06, col=WHITE); slab(-.2, L + .2, 39.36, 39.58, .32, col=WHITE)
        for x in (0, L - .9):      # block-stone corners, joints near by
            slab(x, x + .9, 31., 38.98, .1); [s.N('stonework').quad(at(x, .105, z), at(x + .9, .105, z), at(x + .9, .105, z + .025), at(x, .105, z + .025), lin('#96928a')) for z in np.arange(g + .42, 38.9, .4)]; [s.N('stonework').quad(at(x + v, .105, z), at(x + v + .02, .105, z), at(x + v + .02, .105, z + .4), at(x + v, .105, z + .4), lin('#96928a')) for i, z in enumerate(np.arange(g + .42, 38.6, .4)) for v in [(.3, .58)[i % 2]]]
        if front:
            sash(s, at, slab, m, 37.22, 38.62, 1.5, .55); f = max(s.at(*at(m, .5, 0)[:2]) + .12, 33.2); sash(s, at, slab, m, 34.08, 35.42, 1.45, .66, .3); slab(m - 1.05, m + 1.05, 35.72, 36.25, .1); hood(s.S('stone'), at, m, 1.4, 36.12, 36.6, .24, .5, lin('#cdc9be')); slab(m - .17, m + .17, 35.6, 36.2, .26)
            slab(m - 1.02, m + 1.02, 31., f, .16); slab(m - 1.02, m + 1.02, 33.76, 33.92, .24); pane(m - .75, m + .75, f, 33.76, 'stone', '#7d7a72', .11); [slab(m + x, m + x + .3, f, 33.76, .13) for x in (-1.02, .72)]; [lathe(s.N('stonework'), at(x, .19, f), [(.05, 0), (.085, .28 * (33.76 - f)), (.04, .7 * (33.76 - f)), (.07, 33.76 - f)], lin('#d6d2c7'), 6) for x in np.linspace(m - .62, m + .62, 6)]
            sentry(s, at, L - 1.95 if gate else 1.95)
        else:
            for x in (1.95, m, L - 1.95): sash(s, at, slab, x, 37.22, 38.62, 1.1, .55)
            for x in (1.95, L - 1.95): sash(s, at, slab, x, 33.75, 35.35, 1.1, .6)
            pane(m - .62, m + .62, 32.3, 35.1, 'door', GREEN, .03); [slab(m + x, m + x + .27, 32.3, 35.1, .14) for x in (-.89, .62)]; slab(m - .89, m + .89, 35.1, 35.4, .14); hood(s.S('stone'), at, m, 1.05, 35.55, 35.95, .2, .4, lin('#cdc9be'))
def gate(s, a, b):
    """Shut iron gate between the two houses: two leaves, a small door on each side, lanterns on the tall posts (photos 119, 124)."""
    L, u, o, slab, pane, at = s.front(a, b); z = s.at(*(np.array(a) + b) / 2); B, D, g = s.N('bars'), s.S('door'), lin('#1f3a2e'); H = lambda x: 2.6 + (.6 * (abs(x - L / 2) / (L / 2 - 1.2))**2 if 1.2 < x < L - 1.2 else 0); r = lambda x0, z0, x1, z1, w, e=None, n=4: B.rod(at(x0, 0, z + z0), at(x1, 0, z + z1), w, g, n, e)
    for x, w, h in ((.08, .13, 2.75), (L - .08, .13, 2.75), (1.2, .17, 3.), (L - 1.2, .17, 3.)):
        D.box(at(x, 0, z - .3), u, (w, w, h + .3), g)
        if h == 3.: c = at(x, 0, z + 3.); lathe(D, c, [(.05, 0), (.16, .12), (.17, .15)], g, 6); lathe(D, c, [(.15, .15), (.25, .62)], lin('#cfcabb'), 6); lathe(D, c, [(.34, .6), (.33, .68), (.17, .9), (.13, .98), (.05, 1.02), (.08, 1.1), (0, 1.25)], g, 6); [B.rod([c[0] + .155 * np.cos(k), c[1] + .155 * np.sin(k), c[2] + .15], [c[0] + .255 * np.cos(k), c[1] + .255 * np.sin(k), c[2] + .62], .016, g, 4) for k in np.arange(6) * np.pi / 3]
    for x0, x1 in ((.14, 1.12), (1.28, L / 2 - .02), (L / 2 + .02, L - 1.28), (L - 1.12, L - .14)):
        n = round((x1 - x0) / .115); w = (x1 - x0) / n; X = x0 + w * np.arange(n + 1)
        for h in (.1, .16, .82, 1.9): r(x0, h, x1, h, .02)
        for p, q in zip(X, X[1:]): m = (p + q) / 2; r(p, H(p) - .16, q, H(q) - .16, .02); r(m, .82, m, 1.0, .01); r(m, 1.0, m, 1.14, .024, .002); [ring(B, at, m, z + h, .03, .048, .012, g, a=(0, 2 * np.pi), n=7) for h in (.28, .49, .7)]; ring(B, at, m, z + 1.9, w / 2 - .018, w / 2, .012, g, n=5); ring(B, at, m, z + H(m) - .3, w / 2 - .018, w / 2, .012, g, a=(np.pi, 2 * np.pi), n=5)
        for p in X: r(p, .1, p, H(p), .013); r(p, H(p), p, H(p) + .2, .034, .002)
    s.barrier([tuple(a), tuple(b)], 3.4, GREEN, mat=None)
def arcade(s, a, b, n, door=None):
    """Front of the court behind the gate: round arches between flat pillars (photo 174)."""
    L, u, o, slab, pane, at = s.front(a, b, '#cdc9be'); w = L / n; r = min(1.25, w / 2 - .5); slab(0, L, 36.75, 37., .2); slab(0, L, 31.9, 32.95, .06)
    for i in range(n + 1): x = np.clip(w * i, .25, L - .25); slab(x - .25, x + .25, 31.9, 36.75, .14)
    for i in range(n):
        m = w * (i + .5); h = arch(m, r, 32.6 if i == door else 33.2, 35.); sheet(s.S('door' if i == door else 'shopglass'), at, Polygon(h), .02, lin('#201a17' if i == door else DARK)); ring(s.N('stonework'), at, m, 35., r, r + .25, .1, lin('#cdc9be'), 0.); [slab(m + x, m + x + .25, 32.6, 35., .1) for x in (-r - .25, r)]
        if i != door: q = lambda x0, x1, z0, z1: s.N('stonework').quad(at(x0, .04, z0), at(x1, .04, z0), at(x1, .04, z1), at(x0, .04, z1), lin(WHITE)); [q(m + x - .025, m + x + .025, 33.2, 35 + np.sqrt(max(r * r - x * x, 0))) for x in np.linspace(-r + .04, r - .04, 7)]; [q(m - k, m + k, z, z + .05) for z in np.arange(33.2, 35 + r, .42) for k in [r if z < 35 else np.sqrt(max(r * r - (z - 35)**2, 0))]]
def palace(s):
    F = ccw(shapely.Polygon(FRONT).buffer(0).difference(unary_union([MAIN, NARROW, s.church, TERR]))); F = max(polys(F), key=lambda g: g.area); s.body(F, 29.2, PINK); s.hip(F, 29.2, 0, colour='#8f6a50', out=.5, steep=.52, stop=33.8)
    pts = [(FRONT[0], FRONT[1], 5, None), (FRONT[2], FRONT[3], 9, 4), (FRONT[4], FRONT[5], 5, None)]
    for a, b, n, g in pts: bays(s, a, b, n, g)
    line = LineString(FRONT[:6]).buffer(.6); keep = s.free; s.free = lambda p, q, own=None: keep(p, q) and not line.contains(Point((p + q) / 2)); s.windows(F, 29.2, storey=4.8, bay=4., w=1.3, h=2.6, top=1.7); s.free = keep
    G = s.wing; s.body(G, 28.8, PINK); t = flat(G); s.S('roof').add(np.dstack([t, np.full(t.shape[:2], 28.8)]), lin('#a49c8f'), t / 4); bays(s, (-2877.5, 137.1), (-2872.7, 121.3), 5)
    c = np.array(ccw(G).exterior.coords)[:, :2]      # stone rail on the roof
    for a, b in zip(c, c[1:]):
        if np.hypot(*(b - a)) > 2: L, u, o, slab, pane, at = s.front(a, b, STONE); slab(0, L, 28.8, 29.05, .35, -.35); slab(0, L, 29.65, 29.85, .35, -.35); [s.N('stonework').rod(at(x, -.17, 29.05), at(x, -.17, 29.65), .08, lin(STONE), 5) for x in np.arange(.2, L, .45)]; [slab(x, x + .5, 29.05, 29.65, .35, -.35) for x in np.arange(0, L - .4, 3.6)]
    line = LineString([(-2877.5, 137.1), (-2872.7, 121.3)]).buffer(.6); s.free = lambda p, q, own=None: keep(p, q) and not line.contains(Point((p + q) / 2)); s.windows(G, 28.8, storey=4.8, bay=4., w=1.2, h=2.7, top=2.6); s.free = keep
    s.body(TALL, 49.3, PINK); s.hip(TALL, 49.3, 0, colour='#8f5a42', out=.6, steep=.5, stop=53.2); s.windows(TALL, 49.3, storey=4.4, bay=4.2, w=1.35, h=2.1, top=1.6, doors=False)
    strip = big((-2791.8, 117.), (-2776.9, 91.2), (-2777.6, 90.8), (-2773.2, 83.1), (-2766.5, 87.), (-2783.5, 116.5), (-2786., 120.4)).intersection(WINGS); mid = big((-2803.2, 153.4), (-2791.2, 132.7), (-2779.3, 139.7), (-2777.7, 137.), (-2776, 143.), (-2789.5, 163.)).intersection(WINGS)
    d, e = np.array([-.877, -.48]), np.array([-.5, .866]); pav = lambda p, k: big(p, tuple(np.array(p) + d * k * 7.), tuple(np.array(p) + d * k * 7. + e * 9.8), tuple(np.array(p) + e * 9.8)); A, Z = pav((-2734., 91.6), 1), pav((-2729.5, 94.2), -1); low = WINGS.difference(unary_union([strip, mid, A, Z]).buffer(.03))
    court = [((-2766.1, 126.7), (-2760.3, 130.), 2, None), ((-2758.6, 127.2), (-2749.1, 132.6), 3, 1), ((-2751., 135.8), (-2743.8, 139.9), 2, None)]; seen = unary_union([LineString(q).buffer(.6) for q in (*[c[:2] for c in court], [np.array((-2734., 91.6)) + d * 7., (-2734., 91.6), np.array((-2734., 91.6)) + e * 9.8], [np.array((-2729.5, 94.2)) - d * 7., (-2729.5, 94.2), np.array((-2729.5, 94.2)) + e * 9.8])]); s.free = lambda p, q, own=None: keep(p, q) and not seen.contains(Point((p + q) / 2)); [arcade(s, *c) for c in court]
    for g in polys(low):
        if g.area > 12: s.body(g, 37.6, PINK); s.hip(g, 37.6, 0, colour='#9a5f45', out=.4, steep=.55, stop=42.); s.windows(g, 37.6, storey=3.9, bay=3.6, w=1.35, h=2., top=.9, doors=False)
    for g, z in ((strip, 36.), (mid, 32.5)):
        for q in polys(g): s.body(q, z, PINK); t = flat(q); s.S('roof').add(np.dstack([t, np.full(t.shape[:2], z)]), lin('#a49c8f'), t / 4)
    for g, p, k in ((A, (-2734., 91.6), 1), (Z, (-2729.5, 94.2), -1)): s.body(g, 39.6, PINK); s.hip(g, 39.6, 43.4, colour='#a0805c', out=.55); s.windows(g, 39.6, storey=4.2, bay=9., w=1.5, h=2.2, top=1., doors=False); pavilion(s, p, k, d, e)
    s.free = keep; gate(s, (-2734., 91.6), (-2729.5, 94.2))
    from_ = s.S('plaster'); from_.rod([-2741., 152., 36.], [-2741., 152., 45.6], 1.5, lin(PINK), 14, 1.05); s.S('stone').rod([-2741., 152., 45.6], [-2741., 152., 46.1], 1.4, lin(STONE), 14); from_.rod([-2741., 152., 46.1], [-2741., 152., 47.6], .7, lin(PINK), 10, .55)
def chapel(s):
    """Chapel: carved front from parts/carved (photo 122), its walls with recessed window and niches, the porch with arch, side openings and roof."""
    a, b = np.array(PORCH[0]), np.array(PORCH[1]); u = (b - a) / np.hypot(*(b - a)); o = np.array([u[1], -u[0]]); st = lin(WHITE); a, b = a - o * 5.2, b - o * 5.2; mid = (a + b) / 2; H = N.HOLE; Z = 17.
    at = lambda y, d, z: [*(mid + u * y + o * d), z + Z]; g = max(polys(s.church.difference(Polygon([at(-6, -.5, 0)[:2], at(6, -.5, 0)[:2], at(6, 1, 0)[:2], at(-6, 1, 0)[:2]]))), key=lambda g: g.area)
    s.body(g, 28.9, PINK); s.hip(g, 28.9, 0, colour='#8f6a50', out=.3, steep=.36, stop=31.6); S = s.S('stone')
    wall_ = lambda at, d, g, holes, back=False: sheet(S, at, g.difference(unary_union([Polygon(h) for h in holes])), d, st, back); side = lambda h, d0, d1: reveal(S, at, h, d0, d1, st)
    move = lambda h, y: [(p + y, z) for p, z in h]; fill = lambda h, d, M, col: s.S(M).add([[at(y, d, z) for y, z in t] for t in flat(Polygon(h))], lin(col)); niches = [move(H['niche'], y) for y in (-2.85, 2.85)]; sides = [move(H['side'], y) for y in (-3.15, 3.15)]; door = [(1.25, .5), (1.25, 4.3), (-1.25, 4.3), (-1.25, .5)]
    low, bars = [move(arch(0, .5, 2.75, 4.5, 8), y) for y in (-2.85, 2.85)], [[(y + .5, 1.15), (y + .5, 2.35), (y - .5, 2.35), (y - .5, 1.15)] for y in (-2.85, 2.85)]      # inside the porch: a saint in his niche over a small lattice window on each side of the door (photos 128, 171, 102)
    wall_(at, 0, box(-4.95, -.3, 4.95, 12.3), [H['window'], *niches, *low, *bars, door]); side(H['window'], 0, -.22); fill(H['window'], -.22, 'glass', DARK); side(door, 0, -.3); fill(door, -.3, 'door', GREEN); [S.box(at(y, .05, z), u, (w, .1, h), st) for y, z, w, h in ((-1.4, .5, .3, 4.1), (1.4, .5, .3, 4.1), (0, 4.3, 2.5, .3))]
    for e in (-1, 1): S.quad(*[at(e * 4.95, d, z) for d, z in ((-.5, -.3), (0, -.3), (0, 12.3), (-.5, 12.3))][::e], st)
    k = np.linspace(0, np.pi, 9); f = np.linspace(0, np.pi / 2, 5); grey = lin('#a9a294')
    for y, z0, z1 in [(y, *z) for y in (-2.85, 2.85) for z in ((8.7, 10.7), (2.75, 4.5))]:      # niche: half a tube with a quarter ball on top
        rows = [[at(y + .5 * np.cos(q), -.45 * np.sin(q), z0) for q in k]] + [[at(y + .5 * np.cos(q) * np.cos(w), -.45 * np.sin(q) * np.cos(w), z1 + .5 * np.sin(w)) for q in k] for w in f]
        for A, B in zip(rows, rows[1:]): [S.quad(A[i + 1], A[i], B[i], B[i + 1], grey) for i in range(8)]
    B = s.N('bars')
    for y, h in zip((-2.85, 2.85), bars):
        s.figure('standing_raised' if y < 0 else 'standing_reader', at(y, -.1, 8.72), o, .95); s.note.setdefault('niche statues of the chapel, foot', []).append(at(y, -.08, 8.82)); s.figure('standing_reader' if y < 0 else 'standing_raised', at(y, -.1, 2.77), o, .88); [l.pop() for l in (s.S('carved').T, s.S('carved').C, s.S('carved').U)]      # the lower one near by only: from afar nobody looks into the porch
        S.box(at(y, .12, 2.55), u, (1.3, .24, .2), st); S.quad(*[at(y + i, d, 2.55) for i, d in ((-.65, 0), (.65, 0), (.65, .24), (-.65, .24))], st); fill(h, -.12, 'door', '#17191a'); side(h, 0, -.12); [S.box(at(y + i * .58, .04, 1.07), u, (.16, .08, 1.36), st) for i in (-1, 1)]; [S.box(at(y, .04, z), u, (1.0, .08, .08), st) for z in (1.07, 2.35)]
        for i in np.arange(-1.45, 1.5, .26):      # lattice on the slant
            for e in (-1, 1): p, q = [(np.clip(x, -.5, .5), 1.75 + e * (np.clip(x, -.5, .5) - i)) for x in (i - .6, i + .6)]; x0, x1 = sorted((p[0], q[0])); x0 < x1 and B.rod(at(y + p[0], -.03, p[1]), at(y + q[0], -.03, q[1]), .016, lin('#7d786c'), 4)
    s.figure('standing_mary', at(0, .02, 5.07), o)      # round relief over the door
    W, w = N.WALL, 4.9; g = box(-w, .3, w, 5.85); wall_(at, W, g, [H['arch'], *sides]); wall_(at, W - .4, g, [H['arch'], *sides], True); [side(h, W, W - .4) for h in (H['arch'], *sides)]      # wall of the porch, both faces
    for e in (-1, 1):      # its two sides: a tall open arch between flat pillars (photo 125); x from left to right as seen from there
        r = -o * e; far = lambda d: W - d if e > 0 else d; at2 = lambda x, d, z: at(e * (w + d), far(x), z); h = arch(far(2.05), 1.12, .5, 4.4); g = box(0, .3, W, 5.85); wall_(at2, 0, g, [h]); wall_(at2, -.4, g, [h], True); reveal(S, at2, h, 0, -.4, st); ring(S, at2, far(2.05), 4.4, 1.12, 1.38, .08, st, 0.)
        for x, wd in ((far(.5), .62), (far(3.72), .62)):
            for z0, z1, p, d in ((.0, .5, .16, .2), (.5, .72, .10, .14), (.72, 5.24, 0, .09), (5.76, 6.0, 0, .12)): S.box(at2(x, d / 2, z0), r, (wd + p, d, z1 - z0), st)
            s.carved(lambda lod: N.C.flat_capital(.62, .56, .09, 2, max(lod, 1), **N.STONE), at2(x, 0, 5.22), r)
        for x in (-1, 1): S.box(at2(far(2.05) + x * 1.25, .06, .5), r, (.26, .12, 3.7), st); S.box(at2(far(2.05) + x * 1.25, .09, 4.2), r, (.34, .18, .2), st)
    s.carved(N.front, (*mid, Z), u); c = lambda y, d: at(y, d, 0)[:2]; wall = lambda p, q: s.walls.append([*p, *q, 17., 23.])
    for e in (-1, 1):      # stopped by what is stone, free through the front openings and the side arches
        for p, q in ((c(e * 1.15, W), c(e * 2.39, W)), (c(e * 3.91, W), c(e * w, W)), (c(e * w, W), c(e * w, 3.17)), (c(e * w, .93), c(e * w, 0))): wall(p, q); wall(q, p)
    for y in N.AT: q = [c(y + i * .5, N.PORCH + j * .5) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [wall(p, r) for p, r in zip(q, [*q[1:], q[0]])]
    s.note['front of the chapel, middle of the terrace over the porch'] = at(0, 2.2, 7.17)
def tower(s):
    """Bell tower behind the left wing (photos 125, 146, 122): square shaft with clock, open belfry with an arch and a small gable on every side, block with round openings, bulb cap, ball, cock and cross. Heights from photo 122 over the roof rail."""
    c = np.array([-2852.2, 141.8]); u = np.array([.945, .326]) * -1; u = u / np.hypot(*u); v = np.array([-u[1], u[0]]); S, st = s.S('stone'), lin(WHITE); q = lambda r: [tuple(c + u * r * i + v * r * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; box_ = lambda r, z0, z1: (S.box([*c, z0], u, (2 * r, 2 * r, z1 - z0), st), S.quad(*[(*p, z0) for p in q(r)[::-1]], st))      # kit boxes have no underside
    s.body(q(3.7), 33.4, WHITE, 16., 'white'); box_(4.1, 33.4, 34.); box_(3.9, 40.2, 40.9); box_(2.65, 40.9, 41.9); box_(1.85, 41.9, 43.65); box_(2.05, 43.3, 43.55); black, bronze, green = lin('#1f1f1f'), lin('#4d5a48'), lin('#46645a'); up = lambda a, b: (np.radians(a), np.radians(b)); W = s.S('white'); near = s.N('stonework')
    for i in range(4):
        L, *_, slab, pane, at = s.front(q(3.3)[i], q(3.3)[(i + 1) % 4], WHITE); m = L / 2; h = arch(m, 1.1, 34.2, 37.9)
        sheet(W, at, box(0, 34., L, 40.2).difference(Polygon(h)), 0, st); sheet(W, at, box(.7, 34., L - .7, 40.2).difference(Polygon(h)), -.7, st, True); reveal(S, at, h, 0, -.7, st); ring(S, at, m, 37.9, 1.1, 1.38, .08, st, 0.); [slab(m + x, m + x + .28, 34.2, 37.9, .08) for x in (-1.38, 1.1)]; [slab(x, x + .7, 34., 40.2, .3) for x in (.1, L - .8)]; [slab(x, x + .45, 34., 39.6, .14) for x in (.85, L - 1.3)]
        slab(m - 1.1, m + 1.1, 34.2, 34.36, .3, -.35); slab(m - 1.1, m + 1.1, 34.98, 35.12, .3, -.35); [near.rod(at(x, -.2, 34.36), at(x, -.2, 34.98), .09, st, 6, .06) for x in np.arange(m - .96, m + 1., .24)]      # rail
        lathe(s.S('metal'), at(m, -.5, 35.45), [(.56, 0), (.4, .3), (.32, .8), (0, .95)], bronze, 10); lathe(near, at(m, -.5, 37.2), [(.34, 0), (.24, .2), (.2, .5), (0, .6)], bronze, 8); [near.box(at(m, -.5, z), _[0], (w, .2, .22), lin('#b0553c')) for z, w in ((36.45, 1.7), (37.85, 1.2))]
        hood(S, at, m, 2.35, 40.98, 41.98, .3, .68, st, -.65); S.add([[at(m - 2.3, .42, 40.9), at(m + 2.3, .42, 40.9), at(m, .42, 41.8)]], st); slab(m - .22, m + .22, 39.25, 40.2, .3)      # gable over the bells
        L, *_, slab, pane, at = s.front(q(3.7)[i], q(3.7)[(i + 1) % 4], WHITE); m, z = L / 2, 31.35; [slab(x, x + .8, 17., 33.4, .15) for x in (0, L - .8)]
        ring(S, at, m, z, 0, 1.2, .05, lin('#e9e6dd'), n=20, a=(0, 2 * np.pi)); ring(S, at, m, z, 1.2, 1.42, .14, st, 0., (0, 2 * np.pi), 20); ring(S, at, m, z, 1.62, 1.9, .3, st, 0., up(12, 168))
        def hand(M, w, r0, r1, b, d, col): e, n = np.array([np.cos(w), np.sin(w)]), np.array([-np.sin(w), np.cos(w)]) * b; M.quad(*[at(m + p[0], d, z + p[1]) for p in (e * r0 - n, e * r1 - n, e * r1 + n, e * r0 + n)], col)
        for k in range(12): hand(s.S('door'), k * np.pi / 6, .82, 1.08, .055 if k % 3 else .08, .07, lin('#4a4741'))
        hand(s.S('door'), .9, -.22, .62, .07, .09, black); hand(s.S('door'), 2.4 + np.pi, -.25, .98, .05, .1, black)
        L, *_, slab, pane, at = s.front(q(1.85)[i], q(1.85)[(i + 1) % 4], WHITE); m, z = L / 2, 42.75; ring(s.S('door'), at, m, z, 0, .5, .02, lin('#26241f'), n=16, a=(0, 2 * np.pi)); ring(S, at, m, z, .5, .92, .2, st, .02, (0, 2 * np.pi), 16); ring(S, at, m, z, .92, 1.2, .42, st, -.5, up(20, 160), 10)      # round opening under a bent hood
        p = q(3.35)[i]; S.box([*p, 40.9], u, (.85, .85, 1.05), st); s.carved(lambda lod: N.C.Piece(**N.STONE).join(N.terrace_vase(lod), scale=1.8), (*p, 41.95), u)
    lathe(S, [*c, 43.6], [(1.3, 0), (1.62, .28), (1.7, .6), (1.55, .95), (1.15, 1.3), (.82, 1.7), (.64, 2.2)], st, 16); lathe(S, [*c, 45.8], [(.64, 0), (.64, .3), (.95, .62), (1., .66), (1., .86), (0, .9)], lin('#c9d3c2'), 8)
    I = s.S('metal'); lathe(I, [*c, 46.68], [(.34, 0), (.2, .4), (.28, .72)], green, 8); lathe(I, [*c, 48.0], [(.66 * np.cos(k), .66 * np.sin(k)) for k in np.linspace(-1.35, np.pi / 2, 9)], green, 16)
    I.rod([*c, 48.6], [*c, 53.2], .07, green, 6, .045); [I.rod([*(c - v * .52 * k), 52.2 + .52 * j], [*(c + v * .52 * k), 52.2 + .52 * j], .06, green, 5) for k, j in ((1, 0),)]; at = lambda x, d, z: [*(c + v * x + u * d), 49.75 + z]
    cock = [(-.62, .84), (-.52, .74), (-.48, .4), (-.3, .1), (0, 0), (.35, .1), (.55, .3), (.8, .42), (.9, .16), (1.06, .42), (1.14, .82), (1.3, .56), (1.22, 1.08), (1.02, 1.17), (.62, 1.13), (.36, .98), (.24, .74), (.28, .46), (0, .44), (-.2, .6), (-.32, .94), (-.5, 1.03)]; sheet(I, at, Polygon(cock), .07, green); sheet(I, at, Polygon(cock), -.07, green, True); reveal(I, at, cock[::-1], .07, -.07, green)
def lathe(M, c, prof, col, n=20):
    k = np.linspace(0, 2 * np.pi, n + 1); R = [np.c_[c[0] + r * np.cos(k), c[1] + r * np.sin(k), np.full(n + 1, c[2] + z)] for r, z in prof]
    for A, B in zip(R, R[1:]): [M.quad(A[i], A[i + 1], B[i + 1], B[i], col, [(i / 3, 0), ((i + 1) / 3, 0), ((i + 1) / 3, .5), (i / 3, .5)]) for i in range(n)]
def fountain(s):      # sizes by photo 105, taken straight on, with the basin of the map (water 10.5 m across) as measure; 192, 198 agree
    z = 17.05; st = lin('#d9d2c4'); S = s.S('stone'); ang = TURN + np.arange(4) * np.pi / 2; d = np.c_[np.cos(ang), np.sin(ang)]; B = ccw(unary_union([Point(C).buffer(4.3, 16), *[Point(C + k * 3.5).buffer(2.3, 12) for k in d]]).buffer(.3).buffer(-.3).simplify(.012)); I = ccw(B.buffer(-.38)); top = z + .95
    prof = [(-.08, -.2), (-.08, .1), (0, .14), (-.1, .26), (-.17, .42), (-.12, .57), (-.02, .65), (-.02, .7), (-.15, .75), (-.21, .82), (-.19, .91), (-.12, .95), (.38, .95), (.38, .3)]      # bulging wall under a round lip (photo 179); from afar a plainer one
    for M, tol, p in ((s.N('stonework'), .001, prof), (s.S('standin'), .05, [prof[i] for i in (0, 2, 4, 6, 9, 11, 12, 13)])): e = np.array(B.exterior.simplify(tol).coords)[:, :2]; sweep(M, [*e, e[1]], p, lambda x, y: x * 0 + z, st, 4.)
    t = flat(I); s.S('shopglass').add(np.dstack([t, np.full(t.shape[:2], top - .16)]), lin('#3c4a46'), t / 4)      # bulging wall under a round lip (photo 179)
    c = [tuple(p) for p in B.exterior.simplify(.15).coords]; s.walls += [[*b, *a, z - 1, z + 1.6] for a, b in zip(c, c[1:])]
    u = d[0]; v = np.array([-u[1], u[0]]); red, g = lin('#d9b09c'), lin('#46645a'); I_ = s.S('metal'); sq = lambda r, h: [[*(C + u * r * i + v * r * j), z + h] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def rise(M, col, prof): [M.quad(sq(r0, h0)[i], sq(r0, h0)[(i + 1) % 4], sq(r1, h1)[(i + 1) % 4], sq(r1, h1)[i], col) for (r0, h0), (r1, h1) in zip(prof, prof[1:]) for i in range(4)]
    rise(S, st, [(.86, 0), (.86, 1.3), (.72, 1.4), (.72, 3.1), (.78, 3.14), (.78, 3.24), (.92, 3.34), (.92, 3.5), (.8, 3.5), (.8, 3.58), (.64, 3.64), (.53, 3.74), (.46, 3.88), (.42, 4.06)]); rise(s.S('white'), red, [(.4, 4.06), (.23, 11.6)]); rise(I_, g, [(.25, 11.55), (.25, 11.68), (.13, 11.9), (.16, 12.05), (.04, 12.3)])      # block, curved foot, needle: 6.7 times as high as wide over its corners
    m = np.array([*C, z + 13.05]); I_.rod([*C, z + 12.2], [*C, z + 14.6], .045, g, 5); I_.rod([*(C - v * .38), z + 14.2], [*(C + v * .38), z + 14.2], .045, g, 5); lathe(I_, m, [(.2 * np.cos(k), .2 * np.sin(k)) for k in np.linspace(-np.pi / 2, np.pi / 2, 5)], g, 8)
    for i in range(34): h = 1 - (2 * i + 1) / 34; r, k = np.sqrt(1 - h * h), i * 2.39996; n = np.array([r * np.cos(k), r * np.sin(k), h]); I_.rod(m + n * .16, m + n * .56, .06, g, 3, .004)      # the spiky star
    k_ = .72; far = 4.05      # masks on blocks of their own, foot at the height of the rim: 1.9 m wide and 2.1 m high beside the basin on photos 105, 192, 198 (made 2.6 by 2.9 m)
    for k in d: S.box([*(C + k * far), z + .3], [-k[1], k[0]], (1.94, 1.42, .69), st)
    for f, near in (('mask_necessidades_far', 'floor'), ('mask_necessidades', 'part')):
        m = np.load(P / f'statues/cache/{f}.npz'); T = m['v'].astype(float)[m['f']] * k_; Q = [np.concatenate([(C + k * far) + T[..., :1] * k + T[..., 1:2] * np.array([-k[1], k[0]]), T[..., 2:] + z + .98], -1) for k in d]; col = np.clip(m['col'].astype(float)[m['f']] * 1.23, 0, 1); s.objects.append(('statue_masks' + ('_light' if near == 'floor' else ''), np.concatenate(Q), np.concatenate([col] * 4), None, None, near))
    s.note['fountain, middle, first step under the basin'] = [*C, z]; s.note['masks, middle, and where they look (degrees)'] = [[*(C + k * far), z + .98, float(np.degrees(a))] for k, a in zip(d, ang)]
def garden(s):
    M = s.S('leaf'); H = [(w['pts'], lin('#46582f')) for i, w in s.W.items() if w['tags'].get('barrier') == 'hedge' and 'landuse' in w['tags']]
    for p, c in H:
        q = shapely.Polygon(p).buffer(0)
        for q in polys(q):
            if not s.O.contains(q) or q.area < 3: continue
            z = s.at(*q.representative_point().coords[0]); q = ccw(q); e = np.array(q.exterior.coords)[:, :2]; [M.quad([*a, z - .5], [*b, z - .5], [*b, z + .8], [*a, z + .8], c) for a, b in zip(e, e[1:])]; i = q.buffer(-.7); t = flat(q.difference(i)); M.add(np.dstack([t, np.full(t.shape[:2], z + .8)]), c * np.array(1.25)); t = flat(i); len(t) and M.add(np.dstack([t, np.full(t.shape[:2], z + .35)]), c * np.array([1.5, 1.6, 1.3]))
    for p in ((-2886.5, 114.), (-2889., 105.6)): z = s.at(*p); s.carved(N.garden_urn, (*p, z - .05), (.32, -.95)); s.note.setdefault('garden urns, foot of the pillar', []).append([*p, z]); s.walls += [[p[0] + i * .6, p[1] + j * .6, p[0] + k * .6, p[1] + l * .6, z - .5, z + 3] for i, j, k, l in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1))]
def build(s):
    s.note = {}; Q = lambda i: Polygon(s.houses[i]['ring']).buffer(0); a, b = map(np.array, PORCH); u = (b - a) / np.hypot(*(b - a)); o = np.array([u[1], -u[0]]); porch = big(a, b, b - o * 5.2, a - o * 5.2).buffer(.02, join_style='mitre')
    s.church = max(polys(Q('r12988833').difference(porch.buffer(.05))), key=lambda g: g.area); s.wing = max(polys(Q('r12988912').difference(s.church.buffer(.02))), key=lambda g: g.area)
    s.feet['r12988833'], s.feet['r12988912'], s.feet['r12988834'] = s.church, s.wing, unary_union([shapely.Polygon(FRONT).buffer(0).difference(unary_union([MAIN, NARROW, TERR, porch.buffer(.05)])), TALL, WINGS]); levels(s).ground(); s.solid()
    q = [np.array(CALM[3][0][:2]) + (.25, -.12), *[R + F * 1.45 + E * y for y in (-2.6, 0, 2.4, 4.6)]]; q = [[*p, s.at(*(np.array(p) + v))] for p, v in zip(q, (-E * .1, F * .1, F * .1, F * .1, F * .1))]; s.rail += [(a, b, 'road|paving') for a, b in zip(q, q[1:])]; s.railing()
    [ledge(s, [p for p in c if p[3]], 1.8) for c in CALM[:3]]; ledge(s, [(-2891.25, 175.81, 11.8), (-2889.69, 173.59, 14.4)], 4.)
    s.own['r12988939'] = 1; g = s.feet['r12988939']; s.body(g, 28.3, '#e5e0d4'); s.windows(ccw(g), 28.3); s.hip(g, 28.3, 30.1)
    s.plain({'890798351': '#d8a56a', '891072255': '#e2c987', '891072256': '#e9e3d3', '758624443': '#e0c584', '758624444': '#d9cfb8'}); palace(s); chapel(s); tower(s); fountain(s); garden(s)
    s.barrier([(-2857., 161.3), (-2850.5, 147.6)], 3., PINK); s.barrier([(-2773.7, 72.9), (-2771., 75.), (-2766., 77.8), (-2761., 77.), (-2758., 78.4)], 3., PINK); s.barrier([(-2866., 157.6), (-2863.4, 158.6)], 2.6, '#cfc5ad')
    palms = [[-2926., 120., 16.9, 13.], [-2918.5, 126., 16.8, 12.]]      # photo 198 (2014); the laser of 2024 shows only the first
    s.trees(kinds=lambda x, y, h: 'palm' if any(np.hypot(x - p[0], y - p[1]) < 3 and h == p[3] for p in palms) else None, more=palms); # benches between the urns (photo 122); lamps on the diagonals of the garden ring (one seen in photo 106, the rest guessed)
    t = {'stone_bench': [(-2886.8, 112., 253.5), (-2888.2, 107.4, 253.5)], 'garden_lamp': [(-2912.6 + 13.5 * np.cos(k), 103 + 13.5 * np.sin(k), 0) for k in np.radians([63.6, 153.6, 243.6, 333.6])]}
    [s.barrier([(x - .1, y - .1), (x + .1, y + .1)], 3., WHITE, mat=None) for x, y, _ in t['garden_lamp']]; [s.barrier([(x - .27, y - .9), (x + .27, y + .9)], .9, WHITE, mat=None) for x, y, _ in t['stone_bench']]
    (s.D / 'data/things.json').write_text(json.dumps({k: [[round(float(q), 2) for q in (x, y, s.at(x, y), w)] for x, y, w in v] for k, v in t.items()})); (s.D / 'data/spots.json').write_text(json.dumps({k: np.round(np.array(v, float), 2).tolist() for k, v in s.note.items()}, ensure_ascii=False, indent=1)); return s
