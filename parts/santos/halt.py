# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Santos halt: two platforms, the cream building, the two shelters, and the white footbridge that carries people across the railway (photos 188, 190).     ./run.sh halt.py checks itself."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box
import study
import builds, floors, kit, quay, things
from builds import CREAM, DARK, PANE, WHITE, K, opening, sq
from floors import H, OUT, WAY, river
from kit import Front, Model, beam, tri
N, S = (floors.PLATFORM[i].intersection(OUT) for i in (98434729, 1101397915)); STEEL = (.60, .61, .60); DECK = -.95; TREAD, RISE = .30, .168
A, B = np.array((-1544.24, -369.66)), np.array((-1545.95, -386.18)); NF, SF = np.array((-1556.9, -368.34)), np.array((-1558.44, -384.88))      # bridge ends, foot of each stair (OSM)
GATE = shapely.union_all([box(-1567.5, -388, -1561.5, -383)])      # way out of the south platform to Avenida de Brasília
def pz(x, south):      # platform tops, laser; the south one runs out in a ramp at its east end
    x = np.asarray(x, float)
    if not south: return np.full(x.shape, -5.82)
    return np.interp(x, [-1610, -1500, -1440, -1430, -1419], [-6.03, -6.18, -6.24, -6.55, -6.93])
def flight(a, b, z0, z1):      # list of (centre, z, depth) of the steps from a (top) towards b, with a landing half way
    d = (b - a)/np.hypot(*(b - a)); n = round((z0 - z1)/RISE); r = (z0 - z1)/n; s, z, out = 0., z0, []
    for i in range(1, n): z -= r; l = 1.5 if i == n//2 else TREAD; out.append((s, s + l, z)); s += l
    return d, out
NZ = floors.height(-1554.6, -368.6)[0]      # ground at the foot of the north stair
def stairs(): return [(A, *flight(A, NF, DECK, NZ), 1.0), (B, *flight(B, SF, DECK, float(pz(-1557, True))), 1.0)]
def floor(m):
    """What feet need: platforms with their walls, deck, steps, steps to the avenue."""
    for P, south in ((N, False), (S, True)):
        for t in tri(shapely.segmentize(P, 12)): z = pz(t[:, 0], south); w = .8 + .35*quay.cloud(t[:, 0], t[:, 1], 31); m.tris('floor_paving', [np.c_[t, z]], [np.array((.80, .72, .60))*w[:, None]])
        for r in getattr(P, 'geoms', [P]):
            c = np.array(shapely.geometry.polygon.orient(r.simplify(.1)).segmentize(12).exterior.coords)
            for p, q in zip(c, c[1:]):
                zp, zq = pz(p[0], south), pz(q[0], south); m.quad('wallplain', (*p, -7.6), (*q, -7.6), (*q, zq), (*p, zp), (.34, .32, .29))
                g = [floors.height(*(e + np.array([(q - p)[1], -(q - p)[0]])/np.hypot(*(q - p))*.05)) for e in (p + (q - p)*.02, q - (q - p)*.02)]
                if all(g) and max(g[0][0] - zp, g[1][0] - zq) > 0: m.quad('wallplain', (*q, zq - .02), (*p, zp - .02), (*p, max(g[0][0], zp)), (*q, max(g[1][0], zq)), (.42, .40, .36))      # the ground outside is higher
    d = (B - A)/np.hypot(*(B - A)); n = np.array([-d[1], d[0]])*1.0; a, b = A - d*1., B + d*1.; m.quad('floor_yard', *[(*p, DECK) for p in (a - n, b - n, b + n, a + n)], (.40, .41, .42))
    for o, d, L, w in stairs():
        n = np.array([-d[1], d[0]])*w; o = o + d*1.
        for s0, s1, z in L: p = lambda s, k, h: (*(o + d*s + n*k), h); m.quad('floor_yard', p(s0, -1, z), p(s1, -1, z), p(s1, 1, z), p(s0, 1, z), (.36, .37, .38)); m.quad('floor_yard', p(s0, -1, z + RISE), p(s0, -1, z), p(s0, 1, z), p(s0, 1, z + RISE), (.20, .20, .21))
    for i in range(5): z = float(pz(-1564.5, True)) - .16*(i + 1); y = -385.85 - .32*i; m.quad('floor_yard', (-1566.8, y - .32, z), (-1562.2, y - .32, z), (-1562.2, y, z), (-1566.8, y, z), (.5, .48, .45)); m.quad('floor_yard', (-1566.8, y, z), (-1562.2, y, z), (-1562.2, y, z + .16), (-1566.8, y, z + .16), (.36, .34, .32))
def rail(m, P, walls=None, gap=.13, h=1.05, STEEL=STEEL):      # white railing along points (x, y, z)
    for p, q in zip(P, P[1:]):
        p, q = np.array(p, float), np.array(q, float); l = np.hypot(*(q - p)[:2])
        if l < .05: continue
        up = np.array((0, 0, h)); beam(m, 'plain', p + up, q + up, .035, STEEL)
        if walls is not None: z = sorted((p[2], q[2])); walls.extend([[*p[:2], *q[:2], z[0] - .9, z[1] + 1.1], [*q[:2], *p[:2], z[0] - .9, z[1] + 1.1]])
        if m.light: continue
        beam(m, 'plain', p + up*.14, q + up*.14, .02, STEEL)
        for t in np.arange(gap/2, l, gap)/l: c = p + (q - p)*t; beam(m, 'plain', c + up*.14, c + up, .008, STEEL, 3)
        for t in np.linspace(0, 1, max(2, int(l//1.8) + 1)): c = p + (q - p)*t; beam(m, 'plain', c - (0, 0, .15), c + up, .03, STEEL)
def bridge(m, walls):
    d = (B - A)/np.hypot(*(B - A)); n = np.array([-d[1], d[0]]); a, b = A - d*1., B + d*1.
    for k in (-1, 1):
        f = Front(m, a + n*k, b + n*k) if k < 0 else Front(m, b + n*k, a + n*k); f.box('plain', 0, f.L, DECK - .5, DECK, -.08, .04, STEEL)
    m.quad('plain', *[(*p, DECK - .3) for p in (a + n, b + n, b - n, a - n)], (.3, .3, .3)); e = np.r_[d, 0]
    ways = stairs(); rail(m, [(*(a - n), DECK), (*(a + n), DECK)] if (ways[0][1]@n) < 0 else [(*(a - n), DECK), (*(a + n), DECK)], walls)
    rail(m, [(*(b + n), DECK), (*(b - n), DECK)], walls); side = 1 if ways[0][1]@n > 0 else -1      # both stairs leave to the west
    rail(m, [(*(a - n*side), DECK), (*(b - n*side), DECK)], walls); rail(m, [(*(a + n*side + d*2), DECK), (*(b + n*side - d*2), DECK)], walls)
    for o, u, L, w in ways:
        v = np.array([-u[1], u[0]])*w; o = o + u*1.
        for k in (-1, 1):
            pts = [(*(o + v*k), DECK)]; i = 0
            for j, (s0, s1, z) in enumerate(L):
                if s1 - s0 > 1: pts += [(*(o + u*s0 + v*k), z), (*(o + u*s1 + v*k), z)]
            pts.append((*(o + u*L[-1][1] + v*k), L[-1][2] - RISE)); rail(m, pts, walls)
            for p, q in zip(pts, pts[1:]): p, q = np.array(p), np.array(q); r = np.array((0, 0, .32)); m.quad('plain', p - r, q - r, q + (0, 0, .02), p + (0, 0, .02), STEEL); m.quad('plain', q - r, p - r, p + (0, 0, .02), q + (0, 0, .02), STEEL)
    for p, top in ((A - d*.6, DECK), (B + d*.6, DECK)):      # on the platforms only, trains run on both tracks (photos 190, 192)
        if m.light: continue
        g = float(pz(p[0], True)) if p[1] < -380 else NZ
        for k in (-.8, .8): q = p + n*k; beam(m, 'plain', (*q, g - .2), (*q, DECK - .3), .09, STEEL, 6); walls is None or None
def text(m, f, word, y, z, h, o=.02, col=(.01, .01, .01)):
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    p = FontProperties(family='DejaVu Sans', weight='bold'); g = Polygon()
    for q in TextPath((0, 0), word, 10, prop=p).to_polygons(): g = g.symmetric_difference(Polygon(q).buffer(0)) if len(q) > 3 else g
    k = h/7.3; w = g.bounds[2]*k; f.face('plain', shapely.affinity.affine_transform(g.simplify(.05), [k, 0, 0, k, y - w/2, z]), o, col)
def building(m, walls, r=(-1584.5, -1568.1)):
    P = shapely.geometry.polygon.orient(Polygon(WAY[429914778]['p']).simplify(.2)); c = np.array(P.exterior.coords); g, top = -5.82, -2.35
    for p, q in zip(c, c[1:]):
        f = Front(m, p, q); k = int(f.L//2.7); H_ = []
        if f.L < .5: continue
        for j in range(k): y = f.L/2 + (j - (k - 1)/2)*2.7; H_.append((sq(y - .5, y + .5, g, g + 2.3), 'gate', K('#8a8f8c')) if j % 3 == 1 and f.L > 9 else (sq(y - .5, y + .5, g + 1.15, g + 2.2), 'window', PANE))
        if m.light: f.face('plaster', box(0, g - .5, f.L, top), 0, CREAM); continue
        f.face('plaster', box(0, g - .5, f.L, top).difference(shapely.union_all([Polygon(h) for h, *_ in H_])), 0, CREAM); [opening(f, h, k_, col) for h, k_, col in H_]; f.box('plain', 0, f.L, g - .1, g + .35, 0, .03, (.5, .5, .48)) if f.L < 9 else None
        if f.L < 9: text(m, f, 'SANTOS', f.L*.5, g + 2.65, .34)
        walls.extend([[*q, *p, g - .5, top]])
    m.prism('plain', P.buffer(1.1, join_style='mitre').exterior.coords, top, top + .26, (.62, .62, .59), bottom=True, topcol=(.45, .44, .42))
def shelter(m, walls, posts, x, L=9.5, W=3.2, old=True):
    """On the south platform, open to the rails: the old one has a cream back and end walls and a hipped sheet roof, the new one is white steel."""
    ln = WAY[1101397915]['p']; s = LineString([p for p in S.exterior.coords]); c = np.array((x, 0.)); lo, hi = [S.intersection(LineString([(x + e, -420), (x + e, -370)])).bounds for e in (-2, 2)]; u = np.array([4., hi[1] - lo[1]]); u /= np.hypot(*u); n = np.array([-u[1], u[0]]); mid = np.array((x, (lo[1] + hi[1])/2)) + n*.5; z = float(pz(x, True)); back = mid - n*(W/2 + .2); f = Front(m, back - u*L/2, back + u*L/2); g = z
    if old:      # wall thickness .2, front posts, roof
        for f_, l in ((Front(m, back - u*L/2, back + u*L/2), L), (Front(m, back + u*L/2, back - u*L/2), L)): f_.face('plaster', box(0, g - .3, l, g + 2.7), .1, CREAM); f_.box('plain', 0, l, g - .3, g + .32, .1, .13, (.5, .52, .54))
        for e in (-1, 1):
            p = back + u*L/2*e; q = p + n*2.; a, b = (p, q) if e > 0 else (q, p); w = Front(m, a, b); w2 = Front(m, b, a); [k.face('plaster', box(0, g - .3, 2., g + 2.7), .1, CREAM) for k in (w, w2)]; text(m, w, 'SANTOS', 1., g + 2.05, .26, .12)
            Front(m, q - u*.1, q + u*.1).box('plaster', 0, .2, g - .3, g + 2.7, -.0, .02, CREAM); Front(m, q + u*.1, q - u*.1).box('plaster', 0, .2, g - .3, g + 2.7, 0, .02, CREAM); walls.extend([[*p, *q, g - .5, g + 2.7], [*q, *p, g - .5, g + 2.7]])
        o = [back - u*(L/2 + .5) - n*.4, back + u*(L/2 + .5) - n*.4, back + u*(L/2 + .5) + n*(W + .5), back - u*(L/2 + .5) + n*(W + .5)]; r = [back - u*(L/2 - 1.6) + n*1.5, back + u*(L/2 - 1.6) + n*1.5]; lo_, hi_ = g + 2.7, g + 3.6; q3 = [(*p, lo_) for p in o]; R = [(*p, hi_) for p in r]; c_ = K('#d8d3bd')
        m.quad('paint', q3[0], q3[1], R[1], R[0], c_); m.quad('paint', q3[2], q3[3], R[0], R[1], c_); m.tris('paint', [[q3[1], q3[2], R[1]], [q3[3], q3[0], R[0]]], c_); m.quad('plain', *q3[::-1], (.5, .47, .4))
        for i in range(4):
            a, b = o[i], o[(i + 1) % 4]; m.quad('plain', (*a, lo_ - .16), (*b, lo_ - .16), (*b, lo_ + .02), (*a, lo_ + .02), c_)
        front = W - .1
    else:
        q3 = [back - u*L/2 - n*.3, back + u*L/2 - n*.3, back + u*L/2 + n*(W + .2), back - u*L/2 + n*(W + .2)]; m.prism('plain', q3, g + 2.55, g + 2.85, (.66, .67, .66), bottom=True); f.face('darkglass', box(.4, g + .3, L - .4, g + 2.3), 0, PANE); Front(m, back + u*L/2, back - u*L/2).face('darkglass', box(.4, g + .3, L - .4, g + 2.3), 0, PANE); front = W - .2
        [quay.box(m, 'plain', np.r_[back - u*L/2 + u*(.4 + k*(L - .8)/3), g], np.r_[u, 0], np.r_[n, 0], .06, .06, -.1, 2.6, (.66, .67, .66)) for k in range(4)]
    walls.extend([[*(back - u*L/2), *(back + u*L/2), g - .5, g + 2.7], [*(back + u*L/2), *(back - u*L/2), g - .5, g + 2.7]])
    if m.light: return
    for k in range(4): p = back + u*(-L/2 + .5 + k*(L - 1)/3) + n*front; beam(m, 'plain', (*p, g), (*p, g + 2.7), .05, (.62, .62, .58), 8); posts.append((*p, .07, g, g + 2.5))
    seat = K('#d9a514') if not old else (.42, .40, .36)
    for k in range(int((L - 2)//.62)): p = back - u*(L/2 - 1.2) + u*.62*k + n*.5; quay.box(m, 'plain', np.r_[p, g], np.r_[u, 0], np.r_[n, 0], .25, .22, .42, .47, seat); quay.box(m, 'plain', np.r_[p - n*.22, g], np.r_[u, 0], np.r_[n, 0], .25, .02, .47, .82, seat)
def edge(m, P, south):      # pale kerb stones, dark tactile strip and yellow line along the track side
    line = P.exterior; side = [w for w in floors.RAIL]; near = shapely.union_all([LineString(w['p']) for w in side]).buffer(3.4)
    for g in river.lines(line.intersection(near).intersection(OUT.buffer(-.3))) if line.intersection(near).geom_type != 'LineString' else [line.intersection(near)]:
        p = river.cut(g.simplify(.05), 6)
        if g.length < 8: continue
        inside = np.array([-(p[1] - p[0])[1], (p[1] - p[0])[0]]); inside /= np.hypot(*inside); p = p if P.buffer(.01).contains(shapely.Point(*((p[0] + p[1])/2 + inside*.4))) else p[::-1]; s = river.Soup()
        for a, b, z, c in ((0, .5, .015, (.62, .60, .54)), (.5, 1.0, .012, (.13, .13, .135)), (1.02, 1.12, .012, (.66, .50, .12))): river.sweep(s, p, [(a, z), (b, z)], lambda x, y: pz(x, south), c)
        T, C, _ = s.get(); nz = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] < 0; T[nz], C[nz] = T[nz][:, ::-1], C[nz][:, ::-1]; m.tris('plain', T, C)
def keep_off(walls):      # nobody steps down onto the tracks: the whole rim of the south platform but its gate, the track side and the end of the north one
    rail = shapely.union_all([LineString(w['p']) for w in floors.RAIL]).buffer(3.6).union(box(-1526, -385, -1510, -365)).union(box(-1601, -385, -1600, -365))
    for g in (S.exterior.difference(GATE), N.exterior.intersection(rail)):
        for q in river.lines(shapely.line_merge(g.intersection(OUT.buffer(-.05)))):
            c = np.array(q.simplify(.1).coords); [walls.extend([[*a, *b, -8., -4.], [*b, *a, -8., -4.]]) for a, b in zip(c, c[1:])]
def build(m, walls, posts):
    keep_off(walls)
    building(m, walls); shelter(m, walls, posts, -1508); shelter(m, walls, posts, -1528, 8., 2.8, old=False); bridge(m, walls)
    if m.light: return
    edge(m, N, False); edge(m, S, True); rail(m, [(-1526, -376.9, -5.82), (-1526, -369.3, -5.82)], walls, gap=.6)      # end of the north platform, white railing (photo 188)
    for P, x, south in ((N, -1600.3, False), (S, -1592.3, True)): _, a, _, b = P.intersection(LineString([(x, -420), (x, -355)])).bounds; z = float(pz(x, south)); rail(m, [(x, a + .1, z), (x, b - .1, z)], walls)      # west ends
    for x, south in ((-1589, True), (-1575, True), (-1540, True), (-1490, True), (-1470, True), (-1555, False), (-1530, False)):      # lamps with a name board
        P = S if south else N; b = P.intersection(LineString([(x, -420), (x, -355)])).bounds; y = b[1] + .5 if south else b[3] - .5; z = float(pz(x, south)); beam(m, 'plain', (x, y, z), (x, y, z + 4.4), .05, (.42, .43, .43), 8); quay.box(m, 'plain', (x, y + (.35 if south else -.35), z), (1, 0, 0), (0, 1, 0), .16, .38, 4.36, 4.46, (.42, .43, .43)); posts.append((x, y, .08, z, z + 4))
        if x in (-1575, -1540, -1490, -1555):
            for a, b_ in (((x - .7, y), (x + .7, y)), ((x + .7, y), (x - .7, y))): f = Front(m, a, b_); f.box('plain', 0, 1.4, z + 2.5, z + 2.86, .05, .07, (.7, .71, .7)); text(m, f, 'SANTOS', .7, z + 2.58, .19, .075)
if __name__ == '__main__':
    m = Model(); floor(m); T = np.concatenate([t for k in m.p.values() for t, *_ in k]); assert T[:, :, 2].max() < DECK + .2; w = []; p = []; f = Model(); build(f, w, p)
    for (o, d, L, _), foot, z in zip(stairs(), (NF, SF), (NZ, float(pz(-1557, True)))): e = o + d*(1 + L[-1][1]); assert np.hypot(*(e - foot)) < 3, (e, foot); assert abs(L[-1][2] - RISE - z) < .03; assert S.contains(shapely.Point(*e)) if z < -6 else abs(floors.height(*e)[0] - z) < .06, (e, floors.height(*e))
    print('halt fine', m.count(), f.count(), 'triangles')
