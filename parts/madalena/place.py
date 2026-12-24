# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua da Madalena: which ground and houses are ours, and the floor -> place.json, data/outline.json, cache/floors.npz.   $U parts/madalena/place.py
$U = uv run -q --with numpy --with shapely --with scipy --with pillow python.   The floor is the simple city's own surface (streets, kerbs, slopes), so the border has no step; kerb stones, rails, crossings and real stairs lie on it. Tools: parts/alfama/simple.py, lines.py."""
import json, math, pathlib, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path[:0] = [str(H), str(R / 'parts/alfama')]; sys.dont_write_bytecode = True
import study, simple, lines
WEST = 198      # border with parts/fanqueiros
FIGUEIRA = Polygon([(190, -90), (200, -90), (200, -105.1), (200.3, -118.5), (190, -118.5)])      # its ground in Rua dos Condes de Monsanto; accepted first, so it keeps it
CX = lambda y: np.interp(y, [-650, -92], [216.2, 224.3])      # middle of the street
OURS = [([(217.5, -652), (223.8, -92)], 17),      # the street with both rows; then: Largo Adelino Amaro da Costa, Largo da Madalena, side streets up to the simple city
        ([(222, -320), (262, -300)], 17), ([(222, -335), (252, -338)], 5), ([(219, -503), (246, -497), (262, -512)], 13), ([(222, -412), (242, -422)], 6), ([(222, -452), (242, -463)], 6), ([(219, -544), (242, -546)], 6), ([(217, -607), (246, -616)], 7), ([(224, -300), (238, -268)], 9)]
CROSS = [(-110, -94), (-201, -189), (-267, -253), (-352, -334), (-428, -412), (-509, -491), (-553, -535), (-597, -583)]      # where the cross streets of the Baixa come in, from x 198
SEEN = unary_union([LineString(p).buffer(w, cap_style='flat') for p, w in [([(217.5, -652), (223.8, -92)], 7), ([(222, -318), (270, -297)], 12), ([(236, -300), (243, -268)], 5), ([(222, -330), (262, -350)], 6), *((OURS[i][0], 6) for i in (3, 4, 5, 6)), ([(219, -503), (252, -492), (278, -520)], 11), ([(228, -196), (262, -212)], 5), ([(228, -130), (246, -127)], 3)]] + [box(WEST - (14 if a == -201 else 3), a + 2, 222, b - 2) for a, b in CROSS])      # streets a walker stands in: only fronts that look onto these become real ones
KEEP = {'w96306216'}      # behind the square, stays with the simple city
GIVEN = {'w96319747'}      # half on our outline, built by parts/cebolas
GATE = [(228.57, -195.1), (233.62, -196.1)]; GATE_W = 2.5      # the stair passage of Escadinhas de São Cristóvão through house w96313049 (niches on the city map, OpenStreetMap way 146791726)
LANE = unary_union([LineString([(248.2, -154.7), (238.7, -171.8), (236.5, -181.7), (234.9, -197.7), (242.1, -205.2)]).buffer(1.6), LineString([(225, -145.3), (227.9, -146.4), (237.7, -149.8), (248.2, -154.7)]).buffer(2.2), LineString([(227, -162.5), (236, -162.7)]).buffer(1.6), LineString([(238.6, -150.6), (234.2, -162)]).buffer(1.8), LineString([(239.4, -149), (239.6, -139)]).buffer(1.2)])      # Travessa da Madalena and the way on uphill: narrow, but one walks there
PASS = LineString(GATE).buffer(GATE_W/2, cap_style='flat')
def feet(): return {k: (unary_union([p for p in map(Polygon, T[:, :, :2]) if p.area > .01]).buffer(.02), T, c) for k, (T, c, f) in simple.houses().items()}
def choose(F):
    street = unary_union([LineString(p).buffer(w, cap_style='flat') for p, w in OURS] + [box(WEST, a, 222, b) for a, b in CROSS]).intersection(box(WEST, -652, 290, -92)).union(box(184.6, -199.5, 200, -191.3)); near = unary_union([LineString(p).buffer(w + (3 if w < 15 else 0)) for p, w in OURS]).intersection(box(WEST, -652, 290, -92))
    mid = {k: v[1].reshape(-1, 3)[:, :2].mean(0) for k, v in F.items()}; mine = {k for k, (g, *_) in F.items() if k not in KEEP and not g.is_empty and mid[k][0] > WEST and g.intersection(near).area > min(12, .25*g.area)}
    for _ in range(3):
        o = unary_union([street] + [F[k][0].buffer(.6, join_style='mitre') for k in mine]).buffer(3, join_style='mitre').buffer(-3, join_style='mitre').intersection(box(184, -652, 290, -92)); o = Polygon(max(getattr(o, 'geoms', [o]), key=lambda g: g.area).exterior).simplify(.4); more = {k for k in F if k not in KEEP and mid[k][0] > WEST and o.contains(Point(mid[k]))}
        if more <= mine: break
        mine |= more
    o = o.difference(FIGUEIRA); assert o.geom_type == 'Polygon'
    return o, mine, [k for k in sorted(mine) if not o.contains(Point(mid[k]))]
KIND = dict(asphalt='asphalt', sett='sett', tram='sett', lane='sett', tram_up='sett', pavement='cubes', square='cubes', path='cubes', block='cubes', steps='cubes', stone='kerb', green='cubes'); KIND['stone'] = 'stone'; SIZE = dict(stone=3.6, asphalt=4, sett=4, cubes=3, kerb=1.2, white=3, steel=1, groove=1, step=2.4)
def split(T, K, most=3.):
    while True:
        L = np.linalg.norm(T[:, [1, 2, 0], :2] - T[:, :, :2], axis=2); k = L.argmax(1); m = L.max(1) > most
        if not m.any(): return T, K
        t = T[m]; i = np.arange(len(t)); a, b, c = t[i, k[m]], t[i, (k[m] + 1) % 3], t[i, (k[m] + 2) % 3]; h = (a + b)/2; T = np.concatenate([T[~m], np.stack([a, h, c], 1), np.stack([h, b, c], 1)]); K = np.concatenate([K[~m], K[m], K[m]])
turn = lambda a, b, c: (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])
def clip(o, T, K):
    """The city's ground cut exactly along our outline: whole triangles left gaps in the mouths of the cross streets."""
    P = shapely.polygons(T[:, :, :2]); flat = shapely.area(P) > 1e-6; hit = flat & shapely.intersects(P, o); whole = hit & shapely.contains(o, P); up = ~flat & shapely.contains_xy(o, *T.mean(1)[:, :2].T); out, kind = [T[whole | up]], [K[whole | up]]
    for i in np.flatnonzero(hit & ~whole):
        a, b, c = T[i]; M = np.linalg.inv(np.array([b[:2] - a[:2], c[:2] - a[:2]]).T)      # each piece keeps the turn of its triangle: shapely's own is random, face down the road was see-through
        for g in getattr(shapely.constrained_delaunay_triangles(P[i].intersection(o)), 'geoms', []):
            q = np.array(g.exterior.coords)[:3]; q = q[::-1] if turn(*q) * turn(a[:2], b[:2], c[:2]) < 0 else q; w = (q - a[:2]) @ M.T; out.append(np.c_[q, a[2] + w @ [b[2] - a[2], c[2] - a[2]]][None]); kind.append(K[i:i + 1])
    T, K = np.concatenate(out), np.concatenate(kind); print('floor covers', round(shapely.union_all(shapely.polygons(T[:, :, :2])).area), 'of', round(o.area), 'm2'); return T, K
def level(T, K, a=(222., -498.), b=(232., -488.), d=.5):
    """The road round the traffic island at Largo da Madalena (05): the city has a bank of 1 m there. One smooth sheet between the heights round the patch, the island 12 cm above it."""
    H = lines.Height(T[(np.abs(T[:, :, :2].mean(1) - np.add(a, b)/2) < 12).all(1)]); X, Y = np.meshgrid(np.arange(a[0], b[0] + .01, d), np.arange(a[1], b[1] + .01, d)); edge = np.ones(X.shape, bool); edge[1:-1, 1:-1] = False; Z = np.full(X.shape, 1.5); Z[edge] = H(np.c_[X[edge], Y[edge]]); assert np.isfinite(Z).all()
    for _ in range(3000): Z[1:-1, 1:-1] = (Z[:-2, 1:-1] + Z[2:, 1:-1] + Z[1:-1, :-2] + Z[1:-1, 2:])/4
    V = np.stack([X, Y, Z], -1); q = [V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]]; G = np.concatenate([np.stack(q[:3], 2).reshape(-1, 3, 3), np.stack([q[0], q[2], q[3]], 2).reshape(-1, 3, 3)]); reg = box(*a, *b); P = shapely.polygons(T[:, :, :2]); m = shapely.intersects(P, reg)
    isl = unary_union([p for p in P[m & np.isin(K, ['pavement', 'stone', 'path'])] if p.area > 1e-4]).buffer(.05).buffer(-.05).intersection(reg).simplify(.1); isl = max(getattr(isl, 'geoms', [isl]), key=lambda g: g.area).convex_hull; print('island', round(isl.area), 'm2'); out = [clip(box(*T[:, :, :2].reshape(-1, 2).min(0), *T[:, :, :2].reshape(-1, 2).max(0)).difference(reg), T, K), clip(reg.difference(isl), G, np.where(G[:, :, 0].mean(1) < 222.6, 'asphalt', 'sett')), clip(isl, G + (0, 0, .12), np.full(len(G), 'pavement'))]
    return np.concatenate([t for t, _ in out]), np.concatenate([k for _, k in out])
def runs(ok, x, step=.98):
    """Places in rows across the street (x +- 6 m) where ok holds without a break."""
    out = [[]]
    for u in np.arange(x - 6, x + 6, step): out[-1].append(float(u)) if ok(u) else out.append([])
    return out
sys.path.append(str(R / 'parts/carved')); import madalena as front      # the stone of the church front, with its measures
WRONG = (234.04, -510.72); NEXT = (226.21, -510.8); CHURCH = ((247.34, -497.77), tuple(247.34 - 13.30*front.END/18.563 if i == 0 else -497.77 - 12.95*front.END/18.563 for i in (0, 1)))      # the church front is front.END = 21.3 m long, on the map 18.56 (WRONG): the bay under the bell tower was given to the house next door, whose front runs from there to NEXT
TERRACE = 2.47; RAIL = (front.MID - 3.8, front.MID + 3.5, front.MID + 8.1, 2.3)      # before the church doors: height; metres along the front where the lower steps begin and end, where the terrace ends, its depth. A railing stands from the second to the third and back to the wall
def rail(): a, b = map(np.array, CHURCH); d = (b - a)/math.dist(a, b); q = np.array([d[1], -d[0]]); return [a + d*u + q*o for u, o in ((RAIL[1], RAIL[3] - .08), (RAIL[2] - .08, RAIL[3] - .08), (RAIL[2] - .08, .1))]
def guard():      # The page's step climbs 1.1 m: without these lines the walker is lifted from the street onto the 8 cm of terrace before the railing. 10 cm outside the stone; at the open side of the steps, where they are more than one tread high, 10 cm inside as well; last the terrace edge left of the steps (30 to 38 cm high)
    a, b = map(np.array, CHURCH); d = (b - a)/math.dist(a, b); q = np.array([d[1], -d[0]]); u0, u1, u2, o = RAIL; end = o + 4*.34
    return [[a + d*u + q*v for u, v in l] for l in (((u1 + .1, end), (u1 + .1, o + .1), (u2 + .1, o + .1), (u2 + .1, -.1)), ((u1, o - .08), (u1 - .1, o - .08), (u1 - .1, end)), ((4.9, o), (u0 - .1, o)))]
def forecourt(T, M, U):
    """Ground where the neighbour's corner stood, and terrace and steps before the three church doors (sill 2.95: parts/carved/madalena.py). Added to the finished floor, metres as uv."""
    a, b = map(np.array, CHURCH); L = math.dist(a, b); d = (b - a)/L; q = np.array([d[1], -d[0]]); w = np.isin(M, ['cubes', 'sett']); near = np.abs(T[:, :, :2].mean(1) - (236, -507)).max(1) < 16; H0 = lines.Height(T[w & near]); out, mat, uv = [], [], []
    def quad(m, *p):
        p = np.array(p, float); n = np.cross(p[1] - p[0], p[2] - p[0]); t = np.stack([p[[0, 1, 2]], p[[0, 2, 3]]]); out.extend(t); mat.extend([m]*2); uv.extend(t[:, :, :2] if abs(n[2]) > 1e-9 else np.stack([(t[:, :, :2] - a) @ (d if abs(n[:2] @ q) > abs(n[:2] @ d) else q), t[:, :, 2]], -1))
    k = np.linspace(0, 1, 9)[:, None]; old = np.array(WRONG)*(1 - k) + np.array(NEXT)*k; new = b*(1 - k) + np.array(NEXT)*k + (0, -.25); z = H0(old + (0, .3)); z = np.interp(k[:, 0], k[np.isfinite(z), 0], z[np.isfinite(z)])
    for i in range(8): quad('cubes', (*old[i], z[i]), (*old[i + 1], z[i + 1]), (*new[i + 1], z[i + 1]), (*new[i], z[i]))
    P = lambda u, o, z: (*(a + d*u + q*o), z)
    def step(u0, u1, o0, o1, top, low): quad('step', P(u0, o0, top), P(u0, o1, top), P(u1, o1, top), P(u1, o0, top)); quad('step', P(u0, o1, low), P(u1, o1, low), P(u1, o1, top), P(u0, o1, top)); quad('step', P(u0, max(o0, 0), low), P(u0, o1, low), P(u0, o1, top), P(u0, max(o0, 0), top)); quad('step', P(u1, o1, low), P(u1, max(o0, 0), low), P(u1, max(o0, 0), top), P(u1, o1, top))
    u0, u1, u2, deep = RAIL; step(1.4, u2, 0, deep, TERRACE, 1.)      # photo 6: three steps to every door, a terrace, more steps down to the street before the portal alone
    for u, half in ((front.SIDES[0], 1.2), (front.MID, 2.1), (front.SIDES[1], 1.2)): [step(u - half - .15*i, u + half + .15*i, -.9 if i == 0 else 0, .4 + .32*i, front.SILL - .16*i, TERRACE - .02) for i in range(3)]
    foot = np.nanmin(H0(np.array([a + d*u + q*(deep + 1.5) for u in np.linspace(u0, u1, 9)]))); n = math.ceil((TERRACE - foot)/.16); r = (TERRACE - foot)/n; print('church:', n - 1, 'lower steps of', round(r, 3)); [step(u0, u1, 0, deep + .34*i, TERRACE - r*i, 1.) for i in range(1, n)]
    t, u_ = np.array(out), np.array(uv); m = np.array(mat); down = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] < -1e-9; t[down], u_[down] = t[down][:, ::-1], u_[down][:, ::-1]
    return np.r_[T, t], np.r_[M, m], np.r_[U, u_/np.array([SIZE[k] for k in m])[:, None, None]]
def yard(o, F):
    """The outline the walk uses, without the houses given away: the simple city's house stays until its new owner hides it (Holes, 23 December: w96319747 was missing in r31)."""
    q = o.difference(unary_union([F[k][0] for k in GIVEN]).simplify(.05)); assert q.geom_type == 'Polygon' and not q.interiors; return [[round(x, 2), round(y, 2)] for x, y in q.exterior.coords[:-1]]
def main():
    F = feet(); o, mine, odd = choose(F); mine -= GIVEN; odd = [k for k in odd if k not in GIVEN]; print('outline', round(o.area), 'm2,', len(o.exterior.coords), 'corners,', len(mine), 'houses, middle outside:', odd)
    d = dict(outline=[[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]], houses=sorted(mine)); (H / 'data/outline.json').write_text(json.dumps(d))
    (H / 'place.json').write_text(json.dumps(dict(name='Rua da Madalena', add='addMadalena', outline=yard(o, F), hide=[[[round(x, 1), round(y, 1)] for x, y in F[k][0].convex_hull.exterior.coords[:-1]] for k in odd], noCars=[])) + '\n')
    T, K = simple.ground(); s = (np.abs(T[:, :, :2].mean(1) - (241.5, -271)) < (2.8, 3.2)).all(1) & (T[:, :, 2].max(1) > 23.6); print('stump of the wall', s.sum()); T, K = T[~s], K[~s]; m = np.abs(T[:, :, :2].mean(1) - (230, -283)).max(1) < 25; H0 = lines.Height(T[m]); X0, X1, WX, Y0, Y1 = 227.9, 231.8, 230.4, -298., -267.95      # Largo Adelino Amaro da Costa: the upper street stands on a wall (21, 23), the city has a slope there
    ys = np.linspace(Y0, Y1, 31); at = lambda x: (lambda z: np.interp(ys, ys[np.isfinite(z)], z[np.isfinite(z)]))(H0(np.c_[np.full(31, x), ys])); s = np.clip((ys - Y0)/5, 0, 1); lo, up, mid = at(227.8), at(232.), at(WX)[0]; w = np.clip((ys - Y0)/1.5, 0, 1); lr, ul = (lo*w + mid*(1 - w), up*s + mid*(1 - s)); R = []
    for i in range(30):
        for xa, xb, za, zb in ((X0, WX, lo, lr), (WX, X1, ul, up)): a, b, c, d = ((xa, ys[i], za[i]), (xb, ys[i], zb[i]), (xb, ys[i + 1], zb[i + 1]), (xa, ys[i + 1], za[i + 1])); R += [(a, b, c), (a, c, d)]
    (H / 'data/ramp.json').write_text(json.dumps([[round(float(v), 3) for v in q] for q in zip(ys, lr, ul)])); gh = lines.Height(T[np.abs(T[:, :, :2].mean(1) - (231, -195.6)).max(1) < 12]); T, K = level(T, K); w = K == 'stone'; w[w] = (np.abs(T[w][:, :, :2].mean(1) - (239.6, -277.5)) < (1.4, 9.5)).all(1); T[w, :, 2] -= .08; K[w] = 'sett'; T, K = (q[~w | (shapely.area(shapely.polygons(T[:, :, :2])) > 1e-6)] for q in (T, K)); inside = unary_union([F[k][0].buffer(-.25) for k in mine]); T, K = clip(o.difference(box(X0, Y0, X1, Y1)).difference(PASS).difference(inside), T, K);      # no ground inside the houses: it stood in the shop rooms
    T, K = np.r_[T, np.array(R)], np.r_[K, np.full(len(R), 'pavement')]
    band = LineString([(CX(y), y) for y in (-655, -90)]).buffer(5.6, cap_style='flat').difference(box(205, -504.8, 235, -498.3)).union(unary_union([box(190, -551, 217, -539), box(190, -598, 217, -582), box(212, -557, 226.5, -533), box(212, -602, 225.5, -578)])); a = K == 'asphalt'; (A, KA), (B, KB) = clip(band.intersection(o), T[a], K[a]), clip(o.difference(band), T[a], K[a]); T, K = np.r_[T[~a], A, B], np.r_[K[~a], KA, np.full(len(B), 'sett')]      # asphalt on the street alone; lanes, mouths and the tram crossing are setts (03, 23)
    k = np.clip(1 - (T[:, :, 0] - WEST)/8, 0, 1)*((T[:, :, 1] < -496) & (T[:, :, 1] > -512)); T[:, :, 2] -= .13*k      # Rua da Conceicao meets Fanqueiros' floor, 13 cm lower there
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lie = np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9; down = lie & (n[:, 2] < 0); T[down] = T[down][:, ::-1]
    T0, M0 = T[lie], np.array([KIND[k] for k in K[lie]]); S, Q = split(T[lie], K[lie]);      # T0: as large as the city made them, for the light version
    G = np.array([KIND[k] for k in Q]); out, mat, uv = [S, T[~lie]], [G, np.full((~lie).sum(), 'kerb')], [S[:, :, :2], np.stack([T[~lie][:, :, 0] + T[~lie][:, :, 1], T[~lie][:, :, 2]], -1)]
    def add(t, m, u): t = np.asarray(t, float); u = np.asarray(u, float); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] < -1e-9; t[n], u[n] = t[n][:, ::-1], u[n][:, ::-1]; len(t) and (out.append(t), mat.append(np.full(len(t), m)), uv.append(u))
    street = lines.Height(S); D = json.loads((H / 'data/osm.json').read_text()); lines.rails(o, street, D, add); lines.kerbs(S, np.where(G == 'asphalt', 'sett', G), add, street)
    lines.stairs([(p, None, w) for p, w in STAIRS], street, add)
    e = np.array(GATE); lines.stairs([(GATE, None, GATE_W)], lambda p: np.interp((np.asarray(p, float) - e[0]) @ (e[1] - e[0])/((e[1] - e[0]) @ (e[1] - e[0])), (0, 1), gh(e)), add); (H / 'data/gate.json').write_text(json.dumps(dict(ends=GATE, w=GATE_W, z=[round(float(v), 3) for v in gh(np.array(GATE))])))
    for x0, x1, z, low in ((184.15, 184.6, 3.23, .4), (184.6, 184.98, 3.37, .16)):      # two first steps down to Fanqueiros' pavement at 3.1
        q = lambda *v: np.array(v, float); a, b, c, d = q(x0, -198.2, z), q(x1, -198.2, z), q(x1, -191.2, z), q(x0, -191.2, z); add([(a, b, c), (a, c, d)], 'step', [((0, 0), (x1 - x0, 0), (x1 - x0, 7)), ((0, 0), (x1 - x0, 7), (0, 7))])
        out.append(np.array([(d, a, a - (0, 0, low)), (d, a - (0, 0, low), d - (0, 0, low))])); mat.append(np.full(2, 'step')); uv.append(np.array([((7, .17), (0, .17), (0, 0)), ((7, .17), (0, 0), (7, 0))], float))
    P, G2 = shapely.polygons(S[:, :, :2]), G; tree = shapely.STRtree(P); kind = lambda x, y: next((str(G2[i]) for i in tree.query(Point(x, y), 'intersects')), None); posts = []
    for i in np.flatnonzero((Q == 'stone') & (shapely.area(P) < .2)): c = S[i, :, :2].mean(0); G[i] = 'groove' if sum(kind(c[0] + u, c[1] + v) in ('asphalt', 'sett') for u, v in ((.6, 0), (-.6, 0), (0, .8), (0, -.8))) > 2 else G[i]      # gullies in the road: iron, not stone
    for i in range(2, len(out)):      # single kerb stones that ended up on the road
        if mat[i][0] == 'kerb': c = out[i][:, :, :2].reshape(len(out[i])//2, 6, 2).mean(1); k = np.repeat([kind(*q) not in ('asphalt', 'sett') and not (237.8 < q[0] < 240.6 and -286.6 < q[1] < -268) for q in c], 2); out[i], mat[i], uv[i] = out[i][k], mat[i][k], uv[i][k]
    for (x, y), _ in ZEBRA:      # white bars along the street, side by side across it: on the road alone, where it is widest within 4 m
        row = max((max((sorted(g) for g in runs(lambda u: all(kind(u + e, v + f) in ('asphalt', 'sett') for e in (-.4, .4) for f in (-1.8, 0, 1.8)), x)), key=len, default=[]), -abs(v - y), v) for v in np.arange(y - 4, y + 4.1, 1)); print('zebra', y, '->', row[2], len(row[0]))
        for u in row[0]: add(*(lambda t, u: (t, 'white', u))(*lines.ribbon(*lines.even([(u, row[2] - 1.6), (u, row[2] + 1.6)], .8), -.25, .25, street, lines.LIFT)))
    hide = inside.buffer(.1); E = {}      # a skirt under every open edge of the pavement, so that nothing shows between it and the road
    for q in S[G == 'cubes']:
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault(frozenset((tuple(np.round(q[a, :2], 2)), tuple(np.round(q[b, :2], 2)))), []).append((q[a], q[b]))
    sk = np.array([(a - (0, 0, .35), b - (0, 0, .35), b, a - (0, 0, .35), b, a) for e in E.values() if len(e) == 1 for a, b in e if not hide.contains(Point((a + b)[:2]/2))]).reshape(-1, 3, 3); out.append(sk); mat.append(np.full(len(sk), 'kerb')); uv.append(np.stack([sk[:, :, 0] + sk[:, :, 1], sk[:, :, 2]], -1))
    for side in (-1, 1):      # iron posts behind both kerbs (01, 19, 22), lanterns on the walls
        for y in np.arange(-646, -98, 2.6):
            xs = [CX(y) + side*d for d in np.arange(1.5, 9, .1)]; ks = [kind(x, y) for x in xs]; j = next((i for i, k in enumerate(ks) if k == 'cubes'), None)
            if j is None or ks[min(j + 12, 74)] != 'cubes' or any(kind(xs[j] + side*.3, y + e) != 'cubes' for e in (-1.6, 1.6)) or any(abs(y - q[1]) < 2.2 for q, _ in ZEBRA): continue
            x = xs[j] + side*.28; z = street([(x, y)])[0]
            if np.isfinite(z): posts.append([round(float(x), 2), round(float(y), 2), round(float(z), 3)])
    (H / 'data/posts.json').write_text(json.dumps(posts)); print(len(posts), 'posts')
    T, M, U = np.concatenate(out), np.concatenate(mat), np.concatenate(uv)/np.array([SIZE[k] for k in np.concatenate(mat)])[:, None, None]; T, M, U = forecourt(T, M, U); np.savez_compressed(H / 'cache/floors.npz', T0=T0.astype('f4'), M0=M0, T=T.astype('f4'), M=M, uv=U.astype('f4')); print(len(T), {k: int((M == k).sum()) for k in np.unique(M)})
    from PIL import Image, ImageDraw
    s = 4; im = Image.new('RGB', (105*s, 600*s), 'white'); dr = ImageDraw.Draw(im); P = lambda q: [((x - 185)*s, (-70 - y)*s) for x, y in q]; col = dict(asphalt='#5a5a60', sett='#8a8078', cubes='#d8d0c0', kerb='#a09a90', stone='#b0a8a0', white='#ffffff', steel='#3030c0', groove='#202020', step='#e08840')
    for t, k in zip(T, M): dr.polygon(P(t[:, :2]), fill=col[k])
    for k in mine: [dr.polygon(P(g.exterior.coords), fill='#ead0a8', outline='#604020') for g in getattr(F[k][0], 'geoms', [F[k][0]])]
    dr.line(P(o.exterior.coords), fill='red', width=3); w = Image.new('RGB', (105*s*3 + 20, 200*s)); [w.paste(im.crop((0, k*200*s, 105*s, (k + 1)*200*s)), (k*(105*s + 10), 0)) for k in range(3)]; w.save(H / 'cache/place.png')
STAIRS = [([(184.9, -194.7), (220, -195)], 5.2), ([(227, -133), (235.5, -130.6), (244.7, -130.4)], 2.9)]      # Rua de Santa Justa, Beco do Rosendo; the passage of São Cristóvão: GATE
ZEBRA = [((219.2, -489.5), 8), ((217.6, -507.3), 8), ((222.0, -320.5), 8), ((219.0, -533.5), 7), ((220.6, -412.5), 7), ((217.2, -588), 7)]      # 01, 05, 23, 26; the last three by rule
CORNER = [(243.25, -270.30, 20.40), (243.56, -270.44, 20.41), (243.70, -270.50, 20.43), (244.50, -270.84, 20.47), (243.75, -269.75, 20.52)]      # pavement of far-2350 round a hump of 29 cm at the house corner: inside our outline its seven triangles go, one flat piece on the same corner points stands instead
HILL = [(239.732, -268.727), (243.286, -270.284)]      # 3 cm outside our outline, so that no slit stays between wall and city: here the pavement of the simple city runs 2.7 m up to the upper street; the laser scan has a flat lane (20.3) up to the wall's foot. A wall along this line instead (church.ramp), top HILL_TOP
HILL_TOP = 24.05; HILL_W = .34      # as high as the simple city's parapet behind it
def hill_lines(): a, b = map(np.array, HILL); d = (b - a)/math.dist(a, b); q = np.array([d[1], -d[0]])*(HILL_W + .2); b = b + d*.2; return [(a, b), (b, b + q), (b + q, a + q)]      # for data/walls.json: the outline's side, the end, the lane's side; 20 cm before the stone like the high wall's, the page stops you only 5 cm from a line
def hill(T, K):
    """The slope east of the high wall (x 239.85) becomes flat pavement at the height of its own kerb."""
    P = shapely.polygons(T[:, :, :2]); near = (np.abs(T[:, :, :2] - (242, -275.2)) < (3.2, 7)).all(2).any(1) & (T[:, :, 0].max(1) > 239.86); top = T[:, :, 2].max(1); up = near & (((K == 'cubes') & (top > 20.62)) | (np.isin(K, ['sett', 'stone', 'kerb']) & (top > np.where(K == 'sett', 20.5, 20.62)))); east = box(239.85, -282, 244, -268)
    R = unary_union(P[up & np.isin(K, ['cubes', 'sett']) & (shapely.area(P) > 1e-6)]).buffer(.002).buffer(-.002).intersection(east); R = max(getattr(R, 'geoms', [R]), key=lambda g: g.area); low = T[near & (K == 'cubes')].reshape(-1, 3); low = low[low[:, 2] < 20.6]; z = lambda p: low[np.hypot(*(low[:, :2] - p).T).argmin(), 2]; out, kind = clip(box(200, -300, 260, -250).difference(east), T[up], K[up])
    flat = np.array([[(*p, z(p)) for p in np.array(g.exterior.coords)[:3]] for g in shapely.constrained_delaunay_triangles(R).geoms]); n = np.cross(flat[:, 1] - flat[:, 0], flat[:, 2] - flat[:, 0])[:, 2] < 0; flat[n] = flat[n][:, ::-1]; print('hill:', up.sum(), 'triangles out,', len(flat), 'flat ones in,', round(R.area, 1), 'm2, heights', flat[:, :, 2].min().round(2), flat[:, :, 2].max().round(2))
    return ~up, np.concatenate([out, flat]), np.concatenate([kind, np.full(len(flat), 'cubes')])
EDGE = np.array([(-283.3, 21.07, 21.07), (-281.83, 21.38, 21.53), (-281.25, 21.5, 21.61), (-279.08, 21.74, 21.87), (-278.3, 21.82, 21.94), (-276.6, 22.07, 22.14)])      # the upper street along x 239.2: y, road, narrow pavement
def ledge(T, K):
    """The narrow pavement between the upper street and the high wall: the simple city's ran down to the lane there, .7 m deep at the wall's foot. Now level to the wall, running out into the road in the south."""
    W = box(239.2, EDGE[0, 0], 239.85, EDGE[-1, 0]); P = shapely.polygons(T[:, :, :2]); flat = shapely.area(P) > 1e-6; m = np.where(flat, shapely.area(shapely.intersection(P, W)) > 1e-4, shapely.contains_xy(W.buffer(.12), *T.mean(1)[:, :2].T)); out, kind = clip(box(200, -300, 260, -250).difference(W), T[m & flat], K[m & flat]); new = []
    for (a, r0, t0), (b, r1, t1) in zip(EDGE, EDGE[1:]): p, q, u, v = (239.2, a, t0), (239.85, a, t0), (239.85, b, t1), (239.2, b, t1); new += [('cubes', (p, q, u)), ('cubes', (p, u, v)), ('kerb', (p, v, (239.2, b, r1 - .1))), ('kerb', (p, (239.2, b, r1 - .1), (239.2, a, r0 - .1)))]
    print('ledge:', m.sum(), 'triangles touched'); return ~m, np.concatenate([out, np.array([t for _, t in new])]), np.concatenate([kind, np.array([k for k, _ in new])])
def under(points, kind, low=.03, inn=.05, out=.1, end=.1):
    """A strip of the same floor under a stretch of the outline: the simple city ends there up to 3 mm early and the sky shone through."""
    t = []
    for a, b in zip(points, points[1:]): a, b = np.array(a, float), np.array(b, float); d = (b - a)/np.linalg.norm(b[:2] - a[:2]); q = np.array([-d[1], d[0], 0]); e = d*end; v = [a - e - q*inn, b + e - q*inn, b + e + q*out, a - e + q*out]; t += [(v[0], v[1], v[2]), (v[0], v[2], v[3])]
    t = np.array(t) - (0, 0, low); return t, np.full(len(t), kind)
if __name__ == '__main__' and '--corner' in sys.argv:      # only that, once, on the floor and outline that are there
    for f, k in (('place.json', 'outline'), ('data/outline.json', 'outline')):
        d = json.loads((H / f).read_text()); o = d[k]; i = next(i for i, q in enumerate(o) if math.dist(q, (238.82, -268.36)) < .02); assert math.dist(o[i + 1], (246.25, -271.61)) < .02; o[i + 1:i + 1] = [list(CORNER[j][:2]) for j in (0, 4, 3)]; (H / f).write_text(json.dumps(d))
    F = dict(np.load(H / 'cache/floors.npz')); t = np.array([(CORNER[4], CORNER[i], CORNER[i + 1]) for i in range(3)]); assert (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] > 0).all()
    for k, v in dict(T=t, T0=t, M=['cubes']*3, M0=['cubes']*3, uv=t[:, :, :2]/SIZE['cubes']).items(): F[k] = np.concatenate([F[k], np.asarray(v).astype(F[k].dtype)])
    np.savez_compressed(H / 'cache/floors.npz', **F)
elif __name__ == '__main__' and '--hill' in sys.argv:      # only that, once, on the floor that is there; then glb.py
    F = dict(np.load(H / 'cache/floors.npz')); W = json.loads((H / 'data/walls.json').read_text()); lines_ = [[*(round(float(v), 2) for v in (*p, *q)), 19., 26.] for a, b in hill_lines() for p, q in ((a, b), (b, a))]; assert lines_[0] not in W; (H / 'data/walls.json').write_text(json.dumps(W + lines_, separators=(',', ':')))
    for t, m in (('T', 'M'), ('T0', 'M0')):
        keep, T, K = hill(F[t].astype(float), F[m]); u = F['uv'][keep] if t == 'T' else None; more = [under(p, k, end=e) for p, k, e in (([CORNER[0], CORNER[4], CORNER[3]], 'cubes', 0), ([(244.5, -270.84, 20.35), (246.25, -271.61, 20.26), (244.36, -275.91, 20.25), (245.5, -276.38, 20.25)], 'sett', 0))] if t == 'T' else []; T, K = (np.concatenate([q, *(e[i] for e in more)]) for i, q in ((0, T), (1, K)))
        if t == 'T': F['uv'] = np.concatenate([u, (T[:, :, :2]/3).astype('f4')])
        F[t] = np.concatenate([F[t][keep], T.astype('f4')]); F[m] = np.concatenate([F[m][keep], K]); keep, T, K = ledge(F[t].astype(float), F[m])
        if t == 'T': F['uv'] = np.concatenate([F['uv'][keep], (T[:, :, :2]/3).astype('f4')])
        F[t] = np.concatenate([F[t][keep], T.astype('f4')]); F[m] = np.concatenate([F[m][keep], K])
    n = np.cross(F['T0'][:, 1] - F['T0'][:, 0], F['T0'][:, 2] - F['T0'][:, 0])[:, 2]; assert n.min() > -2e-3, ('floor faces down', int((n < -2e-3).sum()))
    np.savez_compressed(H / 'cache/floors.npz', **F)
elif __name__ == '__main__' and '--forecourt' in sys.argv:      # only that, once, on the floor that is there
    F = dict(np.load(H / 'cache/floors.npz')); F['T'], F['M'], F['uv'] = forecourt(F['T'].astype(float), F['M'], F['uv'].astype(float)); np.savez_compressed(H / 'cache/floors.npz', **{k: v.astype('f4') if v.dtype.kind == 'f' else v for k, v in F.items()})
elif __name__ == '__main__': main()
