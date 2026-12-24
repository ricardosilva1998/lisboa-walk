# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pieces of the square of 2018 that are not floor: covered wall on the west side, parapet along the avenue, rails round the openings, low hall and patent office. Shapes in project metres; WALLS and POSTS stop the walker (free side on the left of a -> b)."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import floors as F
from kit import Front, Shape, rgb
from bicos import face, sides
WALLS, POSTS = [], []; STONE = np.array([.92, .90, .86]); CONC = rgb('b9b2a6'); IRON = rgb('2c2f30')
ring = lambda g: list(zip(*(lambda c: (c, c[1:]))(list(shapely.geometry.polygon.orient(g).exterior.coords))))
def stop(a, b, z0, z1): WALLS.append([round(float(v), 2) for v in (*a, *b, z0, z1)])
def block(s, g, z0, z1, mat, col=(1, 1, 1), top=True, solid=True):
    """A plan polygon as a body; z0, z1 numbers or functions of x, y."""
    f0, f1 = (z if callable(z) else (lambda x, y, z=z: z) for z in (z0, z1)); g = shapely.geometry.polygon.orient(g.segmentize(4.) if callable(z1) else g)      # lid and walls bend at the same points, or a slit opens between them
    for a, b in ring(g):
        L = math.dist(a, b); n = max(1, round(L/4)); P = [(a[0] + (b[0] - a[0])*i/n, a[1] + (b[1] - a[1])*i/n) for i in range(n + 1)]
        for i, (p, q) in enumerate(zip(P, P[1:])): s.quad([[(*p, f0(*p)), (*q, f0(*q)), (*q, f1(*q)), (*p, f1(*p))]], mat, col, [[(L*i/n, f0(*p)), (L*(i + 1)/n, f0(*q)), (L*(i + 1)/n, f1(*q)), (L*i/n, f1(*p))]])
        if solid: stop(b, a, min(f0(*a), f0(*b)) - .3, max(f1(*a), f1(*b)))
    if top: s.flat(g, 0, mat, col, lambda x, y, z: (x, y, f1(x, y)))
def rail(s, pts, z, h=1.05, step=1.6, bars=True):
    """Steel rail: posts, handrail and thin upright bars."""
    l = LineString(pts); n = max(1, round(l.length/step)); P = [l.interpolate(i/n, normalized=True).coords[0] for i in range(n + 1)]; Q = [(*p, z(*p)) for p in P]
    for p in Q: s.box((p[0] - .02, p[1] - .02, p[2] - .1), (p[0] + .02, p[1] + .02, p[2] + h), 'iron', IRON, 'z')
    for k, r in ((h, .025), (.10, .014)): s.tube([(p[0], p[1], p[2] + k) for p in Q], r, 'iron', 6 if k > .5 else 4, IRON)
    if bars:
        m = max(1, round(l.length/.13)); 
        for i in range(m): p = l.interpolate((i + .5)/m, normalized=True).coords[0]; q = z(*p); s.box((p[0] - .007, p[1] - .007, q + .1), (p[0] + .007, p[1] + .007, q + h), 'iron', IRON, 'zZ')
    for a, b in zip(P, P[1:]): stop(a, b, z(*a) - .3, z(*a) + h); stop(b, a, z(*a) - .3, z(*a) + h)
def make():
    s = Shape(); W = F.WAY[983756127].buffer(0); top = lambda x, y: -3.93
    # covered wall: a slab of pale concrete on a wall along its east side, open to Rua dos Arameiros, laser top -3.9
    east = LineString([(321.8, -702.0), (320.4, -726.5), (320.0, -733.4), (316.4, -796.6)]); block(s, W, -4.22, -3.93, 'plain', CONC, solid=False); s.flat(W, -4.22, 'plain', CONC*.8, up=False)
    wall = east.buffer(.17, cap_style=2); block(s, wall, lambda x, y: -7.3, -4.22, 'plain', CONC, top=False); n = 17
    for i in range(n): x, y = east.interpolate((i + .5)/n, normalized=True).coords[0]; s.box((x - 2.0, y - .09, -7.2), (x - 1.82, y + .09, -4.22), 'plain', CONC, 'zZ'); POSTS.append([round(x - 1.91, 2), round(y, 2), .14, -7.3, -4.2])
    line = LineString([(326.6, -805.6), (395., -791.9), (500.2, -770.6)]); block(s, line.buffer(-.36, single_sided=True, cap_style=2), lambda x, y: -7.2, lambda x, y: F.square_z(x, y) + .85, 'stone', STONE)
    z = F.square_z; rail(s, [(336.8, -758.4), (351.7, -759.7), (351.5, -763.4), (336.8, -762.2)], z); rail(s, [(322.3, -797.6), (323.4, -775.2), (326.9, -775.6), (325.9, -797.8), (326.6, -805.2)], z)
    rail(s, [(389.0, -762.0), (391.9, -776.8), (441.6, -766.4), (447.3, -765.1), (447.2, -752.0)], z); rail(s, [(382.4, -729.0), (389.0, -762.0)], z); rail(s, [(417.6, -760.6), (410.6, -762.0)], F.city); rail(s, [(392.75, -763.1), (392.75, -770.3)], lambda x, y: F.city(391, -762.8) + (F.yard_z(391, -770) - F.city(391, -762.8))*min(max((-763. - y)/7.4, 0), 1) + .02); rail(s, [(392.75, -761.5), (392.75, -763.0)], F.city); stop((337.3, -758.6), (337.1, -762.0), -9.5, -4.8); stop((337.1, -762.0), (337.3, -758.6), -9.5, -4.8); stop((326.2, -797.7), (322.2, -797.4), -9, -4.5); stop((322.2, -797.4), (326.2, -797.7), -9, -4.5)
    hall(s); office(s); kiosks(s); pavilion(s); street(s); play(s); return s
class Ground:
    """Height of our highest floor at a point, and the materials as plan areas."""
    def __init__(g):
        f = np.load(F.HERE / 'cache/floors.npz'); T, M = f['T'].astype(float), f['M'].astype(str); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = n[:, 2] > .5*np.linalg.norm(n, axis=1); g.T, g.M = T[ok], M[ok]; g.P = shapely.polygons(g.T[:, :, :2]); g.tree = shapely.STRtree(g.P)
    def z(g, x, y): i = g.tree.query(shapely.Point(x, y), 'intersects'); return max((F.plane(g.T[j], x, y) for j in i if g.P[j].area > 1e-5), default=None)
    def area(g, *k): return shapely.union_all(shapely.set_precision(g.P[np.isin(g.M, k)], .001))
def street(s):
    """Rails of the closed tram line (two tracks, 90 cm gauge, from the map) and of the running line that crosses our corner from Rua dos Fanqueiros, bollards along the kerbs of Rua da Alfandega (ceb-c973: every 2.7 m), tall lamps of the square (ceb-a1354; their places are judged by eye)."""
    import json
    G = Ground(); O = json.loads((F.HERE / 'data/osm.json').read_text()); tracks = [LineString(w['p']) for w in O['ways'] if w['id'] in (537307167, 537307169, 689203547)]; drive = G.area('asphalt', 'sett', 'granite')
    for t in tracks:
        for side in (-.45, .45):
            for mat, col, half, up in (('dark', (.02, .02, .02), .052, .006), ('iron', rgb('8d8b86'), .030, .009)):
                l = t.offset_curve(side).segmentize(3.).intersection(F.OUT.buffer(-.05)).intersection(drive)
                for g in getattr(l, 'geoms', [l]):
                    if g.geom_type != 'LineString' or g.length < .3: continue
                    p = np.array(g.coords); z = [G.z(*q) for q in p]
                    for a, b, za, zb in zip(p, p[1:], z, z[1:]):
                        if za is None or zb is None: continue
                        d = (b - a)/np.hypot(*(b - a)); o = np.array([-d[1], d[0]])*half; s.quad([[(*(a - o), za + up), (*(b - o), zb + up), (*(b + o), zb + up), (*(a + o), za + up)]], mat, col)
    zone = Polygon([(165, -640), (300, -676), (322, -690), (322, -703), (296, -699), (165, -662)]); road = G.area('sett', 'asphalt').buffer(.02).buffer(-.02); side = G.area('cubes', 'kerb', 'granite', 'slab').buffer(.02); n = 0
    for g in getattr(road, 'geoms', [road]):
        l = LineString(g.exterior.coords).buffer(.42).boundary.intersection(side.buffer(-.05)).intersection(zone); l = shapely.line_merge(l)
        for q in getattr(l, 'geoms', [l]):
            if q.geom_type != 'LineString' or q.length < 6: continue
            for t in np.arange(1.35, q.length - .5, 2.7):
                x, y = q.interpolate(t).coords[0]; z = G.z(x, y)
                if z is None or shapely.Point(x, y).distance(F.HOUSES) < 1.1: continue
                s.lathe([(.045, 0), (.045, .96), (.036, .985), (0, .99)], (x, y, z - .02), 'iron', 8, rgb('3f4446')); POSTS.append([round(x, 2), round(y, 2), .05, round(z - .2, 2), round(z + 1, 2)]); n += 1
    for x, y in ((345, -683), (372, -693), (400, -707), (432, -723), (333, -712), (356, -733), (379, -757), (346, -778), (418, -750)):
        z = G.z(x, y)
        if z is None: continue
        s.lathe([(.11, 0), (.11, .5), (.075, .55), (.055, 8.6), (0, 8.62)], (x, y, z - .02), 'iron', 10, rgb('34383a')); POSTS.append([x, y, .12, round(z - .2, 2), round(z + 3, 2)])
        for k in (-1, 1): s.box((x + k*.05, y - .10, z + 8.35), (x + k*.75, y + .10, z + 8.45), 'iron', rgb('34383a')); s.box((x + k*.15, y - .08, z + 8.335), (x + k*.72, y + .08, z + 8.35), 'plain', (.8, .8, .76))
    print('bollards', n)
def kiosks(s, plain=False):
    """Two cafes on the dock front (map: 3.3 m wide, laser: 3.2 m high): coloured foot, band of glass, pale roof. No photo of them found; colours after their names on the map, names left out."""
    for k, col in ((935203993, rgb('b03a2e')), (935203997, rgb('e0b030'))):
        g = shapely.geometry.polygon.orient(F.WAY[k].buffer(0)); z = F.city(*g.centroid.coords[0]); block(s, g, z - .3, z + .95, 'plain', col, top=False); block(s, g.buffer(-.06, join_style=2), z + .95, z + 2.45, 'glass', (.05, .065, .075), top=False, solid=False); block(s, g, z + 2.45, z + 2.8, 'plain', col, top=False, solid=False); block(s, g.buffer(.25, join_style=2), z + 2.8, z + 3.0, 'plain', rgb('e8e2d2'), solid=False); block(s, g.buffer(-.7, join_style=2), z + 3.0, z + 3.2, 'plain', rgb('d8d2c2'), solid=False); s.flat(g.buffer(.25, join_style=2), z + 2.8, 'plain', rgb('bdb7a8'), up=False)
        if plain: continue
        for a, b in ring(g):
            n = max(1, round(math.dist(a, b)/1.3))
            for i in range(n): x, y = (a[j] + (b[j] - a[j])*i/n for j in (0, 1)); s.box((x - .04, y - .04, z + .95), (x + .04, y + .04, z + 2.45), 'wood', rgb('e8e2d2'), 'zZ')
def pavilion(s, plain=False):
    """Restaurant over the dock's corner (map outline, laser: eaves -2.4 to -1.7, roof -1.1): low pale house with large panes. No photo found: walls, panes and colour are judged. Its south-east half stands on the river team's strip."""
    g = shapely.geometry.polygon.orient(F.WAY[935203994].buffer(0)); around(s, g, -12., -2.0, [(-6.1, -3.1, 0)], 2.7, rgb('d9d6cd')*1.2, STONE, 2.3, (), None, plain); block(s, g.buffer(.7, join_style=2), -2.0, -1.65, 'plain', rgb('c9c6be'), solid=False); s.flat(g.buffer(.7, join_style=2), -2.0, 'plain', rgb('a9a69e'), up=False); block(s, g.buffer(-3.5, join_style=2), -1.65, -1.1, 'plain', rgb('b9b6ae'), solid=False)
def play(s):
    """Climbing ring of the lawn (ceb-a1427): two tilted rings on posts, red ropes between; three dark climbing stones with grips under the trees (ceb-a1420)."""
    G = Ground(); g = F.WAY[702182572]; c = g.centroid; R = math.sqrt(g.area/math.pi)*.86; z = G.z(c.x, c.y); a = np.linspace(0, 2*np.pi, 41); A = np.c_[c.x + R*np.cos(a), c.y + R*np.sin(a), z + 2.0 + .45*np.cos(a - .6)]; B = np.c_[c.x + .4 + R*.58*np.cos(a), c.y + R*.58*np.sin(a), z + 2.1 - .5*np.cos(a - .6)]
    for q in (A, B): s.tube(q, .055, 'iron', 8, rgb('aab0b4'))
    for i in range(0, 40, 5): s.tube([(A[i][0], A[i][1], z - .05), A[i]], .05, 'iron', 7, rgb('aab0b4')); POSTS.append([round(A[i][0], 2), round(A[i][1], 2), .07, round(z - .2, 2), round(z + 2, 2)])
    for i in range(40): s.tube([A[i], B[(i + 1) % 40]], .010, 'iron', 4, rgb('a02a2a'))
    from scipy.spatial import ConvexHull
    p = (1 + 5**.5)/2; V = np.array([(x, y, w) for x in (-1, 1) for y in (-1, 1) for w in (-1, 1)] + [q for u in (-1, 1) for v in (-1, 1) for q in ((0, u/p, v*p), (u/p, v*p, 0), (u*p, 0, v/p))])/3**.5; H = ConvexHull(V); c = F.WAY[983756113].centroid; z = G.z(c.x, c.y)
    for dx, dy, h, r in ((-.85, 0, .80, 1.0), (.85, .1, .80, 1.0), (0, .05, 2.2, .86)):
        t = V[H.simplices]*r; n = H.equations[:, :3]; w = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])*n).sum(1) < 0; t[w] = t[w][:, ::-1]; o = np.array([c.x + dx, c.y + dy, z + h]); s.tri(t + o, 'iron', rgb('74787b')); m = np.unique(np.round(n, 4), axis=0); [s.lathe([(0, -.05), (.05, -.02), (.045, .04), (0, .06)], tuple(o + q*r*.80), 'iron', 6, rgb('17181a')) for q in m]
        if h < 1: POSTS.append([round(o[0], 2), round(o[1], 2), 1.0, round(z - .2, 2), round(z + 3, 2)])
def facade(s, a, b, z0, z1, wins, col, trim=STONE, bands=(), join='e6e4dc', mat='plaster', plain=False):
    """Wall from a to b (left to right seen from outside) with sunk windows: wins = [(middle, width, foot, head, round head?)]."""
    f = Front(a, b); o = Shape(); holes = []
    for u, w, h0, h1, arc in wins: g = box(u - w/2, h0, u + w/2, h1); holes.append(g.union(shapely.affinity.scale(Point(u, h1).buffer(w/2, 6), 1, .55 if arc == 1 else 1)) if arc else g)
    H = unary_union(holes); W = box(0, z0, f.L, z1); face(o, W.difference(H), 0, mat, col)
    if not plain:
        for g in holes:
            r = g.buffer(.15, join_style=2).difference(g).intersection(W); face(o, r, -.04, 'stone', trim); sides(o, g.buffer(.15, join_style=2).intersection(W), -.04, .01, 'stone', trim*.85); sides(o, g, -.04, .2, 'stone', trim*.8, inward=True); face(o, g, .17, 'glass', (.05, .065, .075)); u0, h0, u1, h1 = g.bounds; m = (u0 + u1)/2
            bars = unary_union([g.difference(g.buffer(-.06)), box(m - .035, h0, m + .035, h1), *(box(u0, h - .02, u1, h + .02) for h in np.linspace(h0, h1, 4)[1:-1])]).intersection(g); face(o, bars, .13, 'wood', rgb(join)); o.box((u0 - .2, -.10, h0 - .08), (u1 + .2, .02, h0), 'stone', trim, 'Y')
        for h0, h1, out in bands: o.box((-out, -out, h0), (f.L + out, .02, h1), 'stone', trim, 'Y')
    else: face(o, H.intersection(W), 0, 'glass', (.06, .07, .075))
    s.put(o, f.world)
def around(s, g, z0, z1, rows, pitch, col, trim=STONE, wide=1.1, bands=(), pil=None, plain=False, skip=None, mat='plaster'):
    """Every side of a plan with windows at even steps; rows = [(foot, head, round?)]; pil: colour of flat pilasters between them."""
    for a, b in ring(shapely.geometry.polygon.orient(g)):
        L = math.dist(a, b); n = int((L - .6)/pitch); u = [L*(i + .5)/n for i in range(n)] if n else []; far_ = skip and skip(a, b); facade(s, a, b, z0, z1, [] if far_ else [(q, wide, *r) for q in u for r in rows], col, trim, () if far_ else bands, plain=plain, mat=mat)
        if pil is not None and n and not plain and not far_: o = Shape(); [o.box((L*i/n - .22, -.09, z0), (L*i/n + .22, .02, z1 - .3), 'stone', pil, 'YzZ') for i in range(n + 1)]; s.put(o, Front(a, b).world)
        stop(b, a, z0, z1)
def hip(s, g, eave, top, inset, over=.35, red=(1, .9, .84)):
    """Tiled roof: from the eaves in to a smaller ring, closed there."""
    o = shapely.geometry.polygon.orient(g.simplify(.6).buffer(over, join_style=2)); c = np.array(o.exterior.coords)[:-1]; q = shapely.geometry.polygon.orient(o.buffer(-inset, join_style=2)); q = max(getattr(q, 'geoms', [q]), key=lambda k: k.area)
    line = o.exterior; tri = []; n = max(24, int(line.length/2.)); P = sorted({*(line.project(Point(p)) for p in c), *np.linspace(0, line.length, n, endpoint=False)}); P = [line.interpolate(t).coords[0] for t in P]; Q = [q.exterior.interpolate(q.exterior.project(Point(p))).coords[0] for p in P]
    for i in range(len(P)):
        a, b, d, e = P[i], P[(i + 1) % len(P)], Q[(i + 1) % len(P)], Q[i]; L = math.dist(a, b); s.quad([[(*a, eave), (*b, eave), (*d, top), (*e, top)]], 'tile', red, [[(0, 0), (L, 0), (L, inset*1.15), (0, inset*1.15)]])
    s.flat(q, top, 'tile', red); s.flat(o, eave - .02, 'plain', (.45, .42, .36), up=False)
def hall(s, plain=False):
    """Old hall (ceb-a1419): yellow, two rows of windows between white pilasters, hipped roof (laser: eaves 2, ridge 5.9); on its south end a rose shed with a gable to the west, fan window and a side wall of bare stone."""
    Y, G, WH = rgb('dcc06a')*1.35, F.WAY[96595218].buffer(0), np.array([1.05, 1.03, .98]); south = lambda a, b: max(a[1], b[1]) < -753; around(s, G, -7.4, 2.0, [(-5.9, -3.7, 0), (-2.4, .3, 0)], 2.75, Y, WH, 1.15, [(-3.05, -2.85, .07), (1.55, 2.0, .28)], WH, plain, south); hip(s, G, 2.0, 5.85, 6.6)
    a, b, c, d = [np.array(q) for q in ((393.04, -754.04), (392.81, -761.37), (410.11, -762.33), (410.36, -754.46))]; R = rgb('9c5c5b')*1.1; mw, me = (a + b)/2, (c + d)/2; L = math.dist(a, b); facade(s, a, b, -7.4, .7, [(L*.5, 1.3, -6.9 + .02, -4.2, 0), (L*.2, .9, -5.6, -4.3, 0), (L*.8, .9, -5.6, -4.3, 0)], R, plain=plain); s.tri([[(*a, .7), (*b, .7), (*mw, 2.4)], [(*c, .7), (*d, .7), (*me, 2.4)]], 'plaster', R)
    facade(s, a, b, -2.2, -2.15, [], R, plain=True); f = Front(a, b); o = Shape(); fan = shapely.affinity.scale(Point(L/2, -1.6).buffer(1.1, 12), 1, 1).intersection(box(0, -1.6, L, 5)); face(o, fan, -.03, 'glass', (.05, .06, .07)); face(o, fan.buffer(.14).difference(fan), -.05, 'stone', STONE); [o.box((L/2 + x - .04, -.06, -1.6), (L/2 + x + .04, -.03, -.75), 'stone', STONE, 'Y') for x in (-.4, .4)]; plain or s.put(o, f.world)
    facade(s, b, c, -9.9, .7, [], np.array([.95, .88, .76]), mat='wallstone', plain=True); facade(s, c, d, -7.4, .7, [], R, plain=True); stop(b, a, -10, 2); stop(c, b, -10, 2); stop(d, c, -10, 2); e = .3
    for p, q, r, t in ((b, c, me, mw), (d, a, mw, me)): L = math.dist(p, q); v = (p - r)/np.linalg.norm(p - r)*e; w = (q - t)/np.linalg.norm(q - t)*e; s.quad([[(*(p + v), .6), (*(q + w), .6), (*r, 2.45), (*t, 2.45)]], 'tile', (.8, .72, .68), [[(0, 0), (L, 0), (L, 4), (0, 4)]])
def office(s, plain=False):
    """Patent office with its round corner: two tall storeys over a low one, pitched roof (laser: eaves 6.1, ridge 8.5), low annex in the south-west. No photo of its walls yet: windows and colour are judged from its neighbours."""
    g = F.INPI; low = g.intersection(box(405, -770, 429, -746.2)); low = max(getattr(low, 'geoms', [low]), key=lambda q: q.area); main = g.difference(low.buffer(.01)); main = max(getattr(main, 'geoms', [main]), key=lambda q: q.area).simplify(.35); C = rgb('d6c9a8')*1.3
    around(s, main, -9.6, 6.1, [(-5.9, -3.9, 0), (-2.3, .1, 0), (1.9, 4.3, 1)], 2.9, C, STONE, 1.15, [(-3.1, -2.85, .08), (5.55, 6.1, .35)], None, plain); hip(s, main, 6.1, 8.4, 4.2); around(s, low.simplify(.2), -9.6, 1.2, [(-5.8, -4., 0)], 3.2, C, STONE, 1., [(.9, 1.2, .15)], None, plain); s.flat(low, 1.2, 'plain', (.42, .40, .36))
def far():
    """Big plain bodies for the light version: (T, colours)."""
    s = make_far(); T, U, C, M, S = s.all(); return T, C
def make_far():
    global WALLS, POSTS; keep = (list(WALLS), list(POSTS)); s = Shape(); W = F.WAY[983756127].buffer(0); block(s, W, -4.22, -3.93, 'plain', CONC); block(s, LineString([(321.8, -702.0), (320.0, -733.4), (316.4, -796.6)]).buffer(.17, cap_style=2), -7.3, -4.22, 'plain', CONC, top=False); hall(s, True); office(s, True); kiosks(s, True); pavilion(s, True); WALLS[:], POSTS[:] = keep
    M = np.array(s.M); k = 0
    for i, C in enumerate(s.C): m = M[k:k + len(C)]; k += len(C); C[m == 'tile'] = (.33, .125, .07); C[(m == 'plaster') | (m == 'wallstone')] *= .62
    return s
