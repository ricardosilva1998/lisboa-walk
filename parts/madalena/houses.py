# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fronts of Rua da Madalena for parts/chiado/rows.js -> data/houses.json, data/walls.json, cache/shell.npz.   $U parts/madalena/houses.py [--list]   then: node parts/chiado/rows.check.mjs parts/madalena/data/houses.json
Every house edge that looks onto our floor: foot from the floor, eave from the simple city (laser), storeys from the eave. FACTS: what the photos show (numbers: data/photos.md); the rest is dealt out by the shares in docs/city/baixa-grid.md, section 10. Tools: parts/alfama/rows.py."""
import os, json, math, sys, zlib
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
import place                                # sets the search path: our study.py, then Alfama's tools
import rows as A
H = place.H; SPECIAL = set()         # houses without rows; the church of the Madalena is a row front with its own stone on it (church.py)
FACTS = {      # who is who: position on the photo against the map; heights above the base
    # west side, north to south
    'w96313060': dict(plaster='bf5a44', joinery='white', upper=3), 'w96313110': dict(plaster='d6caa6', joinery='white', roof='tile', upper=2, dorm=[0, 1, 2, 3, 4, 5], pitch=3.1, floors=[[4.45, 'fr', 'c', 'bars'], [8.9, 'br']]),      # 21, 23
    'w96313018': dict(plaster='ddd3a8', joinery='green', upper=4, pitch=2.9, floors=[[4.45, 'fr', 'c', 'bars'], [9.0, 're'], [12.4, 'fr', 'e', 'bars'], [16.0, 'sg']]), 'w96313082': dict(plaster='dc9086', joinery='green', roof='tile', upper=2, pitch=2.9, floors=[[4.45, 'fr', 'e', 'lace'], [8.8, 'br']], wear=.25, age='fresh'),      # 23
    'w96313081': dict(plaster='e2ddcd', joinery='white', wear=.2, age='fresh'), 'w96313113': dict(plaster='dfe2d2', tiles=[3, 'd3dccb'], joinery='green', rail='green', upper=2, pitch=2.9, floors=[[4.45, 'fr', 'c', 'lace'], [8.9, 'sg']], wear=.2), 'w96313015': dict(plaster='b93240', joinery='white', upper=4, wear=.2, age='fresh', pitch=2.75, floors=[[4.45, 'fr', 'c', 'bars'], [8.6, 're'], [11.6, 're'], [14.4, 'sg']]), 'w96313062': dict(plaster='e8d68e', upper=3), 'w96313072': dict(plaster='dca99b', upper=3), 'w96313115': dict(plaster='ded5bf', upper=4), 'w96313065': dict(plaster='cfc4ae', upper=4), 'w96313094': dict(plaster='ddd6c5', upper=5), 'w96313106': dict(plaster='cdc4b1', upper=6),      # 22, 06, 16, 01
    'w96313063': dict(plaster='dfe3e2', tiles=[6, '8db0d2'], joinery='white', quoin=1, upper=5, pitch=3.05, wear=.3, age='streaks', roof='mansard', floors=[[4.5, 'br'], [7.75, 'fr', 'e', 'lace'], [11.9, 'fr', 'e', 'lace'], [15.7, 're'], [18.7, 'fr', 'c', 'bars']]),      # blue tiles, corner of Rua da Conceicao: 03, 04, 26, 27
    'r12285696': dict(plaster='cb9c3c', joinery='white', quoin=1, upper=4, wear=.2, age='fresh', roof='tile', floors=[[4.6, 're'], [8.6, 're'], [12.4, 're'], [16.0, 'fr', 'c', 'bars']]),      # ochre: 26
    # east side
    'w96313049': dict(plaster='e9e5da'), 'w96313016': dict(plaster='bccbd4', joinery='white'), 'w96313014': dict(plaster='c23d4c', joinery='white', upper=4, tiles=None), 'w96313071': dict(plaster='ded5b4', joinery='white', upper=4, roof='tile', dorm=[0, 2, 4], pitch=2.9, floors=[[4.45, 'fr', 'e', 'bars'], [8.4, 'fr', 'e', 'bars'], [12.2, 'fr', 'e', 'bars'], [16.2, 'sg']]),      # 18, 21
    'w96313024': dict(plaster='d8d0bc', joinery='green'), 'w96322163': dict(plaster='a3cfb6', joinery='green', upper=4, pitch=3.2, wear=.25, floors=[[4.4, 're'], [8.1, 'fr', 'e', 'lace'], [12.1, 're'], [15.2, 'sg']]), 'w96322158': dict(plaster='c9dccd', tiles=[5, 'b9d3c1'], joinery='white', upper=4, pitch=3.0, wear=.2, floors=[[4.4, 'sg'], [7.0, 'fr', 'c', 'bars'], [10.7, 're'], [13.7, 'fr', 'c', 'bars']]), 'w96322169': dict(plaster='a4bfe0', joinery='white', upper=4, wear=.2, age='fresh', floors=[[4.45, 'fr', 'c', 'bars'], [8.4, 're'], [11.4, 'fr', 'c', 'bars'], [14.9, 'sg']]), 'w96322170': dict(plaster='e9e3d1'), 'w96313017': dict(plaster='e8c96c', joinery='green'),      # 17, 20
    'w96313031': dict(plaster='bdb5a4', upper=3, floors=[[4.45, 'fr', 'c', 'bars'], [8.3, 'fr', 'c', 'bars'], [12.2, 'fr', 'e', 'bars']]), 'w96313117': dict(plaster='e8e1c6', joinery='green', floors=[[4.45, 'br'], [7.7, 'fr', 'e', 'bars'], [11.6, 'fr', 'e', 'bars'], [15.4, 'fr', 'e', 'bars']], upper=4), 'w96313032': dict(plaster='e3cd95', joinery='green', upper=5, pitch=3.9, floors=[[4.5, 'br'], [7.7, 'fr', 'e', 'bars'], [11.7, 'fr', 'e', 'bars'], [15.6, 'fr', 'e', 'bars'], [19.4, 'sg']]),      # 19, 02, 05, 24
    'w96319703': dict(plaster='e3b5a1', joinery='white'), 'w96319657': dict(plaster='e8e4d8'), 'w96306232': dict(plaster='e6d9b2', joinery='green', roof='tile', upper=2)}      # 19; the palace of the Largo: own guess
FACTS['w96319771_1'] = dict(plaster='e9e5d9', joinery='brown', upper=1, pitch=6.2, floors=[[7.4, 're', '', '']], ground='smooth', roof='tile', wear=.45, age='streaks', tiles=None, shops=[]); FACTS['w96319771_0'] = dict(plaster='e9e5d9', joinery='brown', upper=1, pitch=5.5, floors=[[7.4, 're', '', '']], ground='smooth', roof='tile', bare=True, wear=.5, age='streaks', tiles=None, shops=[])      # the church: this is its side, roof and back from nave()
up = lambda **k: dict(FACTS['w96313071'], upper=3, **k)      # the narrow house at the Largo: its end and its back stand on the upper street, one floor less there (23)
FACTS['w96313071_1'] = up(base=23., z=[18.1]*7, band=.4, shops=[], floors=[[1.3, 'sg', '', ''], [4.92, 'fr', 'e', 'bars'], [8.22, 'fr', 'e', 'bars'], [11.42, 'sg', '', '']]); FACTS['w96313071_2'] = up(floors=[[4.45, 'fr', 'e', 'bars'], [7.75, 'fr', 'e', 'bars'], [10.95, 'sg', '', '']])
FACTS['w96313014_0'] = dict(FACTS['w96313014'], upper=2)      # its back is only 10 m high
A.SPECIAL, A.FACTS = SPECIAL, FACTS
PLASTER = ['ebe8df', 'e9e4d6', 'e6dcc0', 'eee9dc', 'e3d3a6', 'e0c890', 'e2bfa6', 'd9a58c', 'cfd8d8', 'e6e2d4', 'd8cfb4', 'ddb878']; TILE = ['4f7ba0', '5f8f78', 'c9b45c', '6d86b8', 'a7b9bd']
SHOPS = ['display', 'display', 'souvenir', 'cafe', 'empty', 'shutter', 'shutter', 'clothes', 'display', 'souvenird']; SIGN = dict(display=['CANDEEIROS', 'FERRAGENS', 'ILUMINAÇÃO', 'PAPELARIA', 'TECIDOS', 'ELECTRICIDADE', 'BORRACHAS'], souvenir=['LEMBRANÇAS', 'MINIMERCADO', 'FRUTARIA'], cafe=['CAFÉ', 'PASTELARIA', 'BAR'], clothes=['RETROSARIA', 'MALHAS'])
TRADE = lambda s: 'lamps' if s in ('CANDEEIROS', 'ILUMINAÇÃO', 'ELECTRICIDADE') else s      # the same window behind three signs
def spread(fr, far=60.):
    """The dice dealt four lamp shops into 110 m, and rubber shops facing each other: where one of these two trades stands within 60 m already, the sign becomes the one that stands furthest away. In place."""
    done = []
    for f in fr:
        L = math.dist(f['a'], f['b'])
        for s in f.get('shops', []):
            if len(s) < 5 or s[4] not in SIGN.get(s[3], []): continue
            at = [f['a'][i] + (f['b'][i] - f['a'][i])*s[0]/L for i in (0, 1)]; gap = lambda n: min((math.dist(at, q) for t, q in done if t == TRADE(n)), default=1e3)
            if TRADE(s[4]) in ('lamps', 'BORRACHAS') and gap(s[4]) < far: s[4] = max(SIGN[s[3]], key=gap)
            done.append((TRADE(s[4]), at))
    return fr
def look(k, tall, last):
    """What all fronts of one house share. last: plaster of the house next door."""
    r = np.random.default_rng(zlib.crc32(k.encode())); n = max(1, round((tall - 4.12 - .7)/3.45)); c = str(r.choice([p for p in PLASTER if p != last])); d = dict(plaster=c, upper=n, joinery=str(r.choice(['green', 'white', 'white', 'wine', 'brown'])), wear=round(float(r.uniform(.3, .7)), 2), age=str(r.choice(['streaks', 'patches', 'soot', 'damp', 'streaks'])), roof='mansard' if r.random() < .3 else 'tile', pitch=round(float(r.uniform(2.85, 3.3)), 2), ac=int(r.integers(0, 4)))
    if r.random() < .13: d['tiles'] = [n + 1, str(r.choice(TILE))]; d['wear'] = .25
    return d
def fill(f, own):
    L = math.dist(f['a'], f['b']); r = np.random.default_rng(zlib.crc32(f['id'].encode()) + 5); n = max(1, round(L/own.pop('pitch', 3.05))); g = L/n; bays = f['bays'] = [round((i + .5)*g, 2) for i in range(n)]; f.update(own); N = f['upper']; band = 4.12; step = (f['top'] - f['base'] - band - .75)/N; rail = str(r.choice(['turned', 'bars', 'bars', 'lace']))
    slope = (max(f['z']) - min(f['z']))/L
    if 'floors' not in f:
        f['floors'] = []
        for i in range(N): last = i == N - 1; z = band + i*step; q = ('fr', str(r.choice(['e', 'e', 'e', 'c'])), rail) if i == 0 and step > 3 else ('fr', 'e', 'bars') if not last and step > 3.1 and r.random() < .3 else ('re', '', '') if not last and step > 2.9 else ('sg', '', ''); f['floors'].append([round(z + (.32 if q[0] == 'fr' else .85 if step > 2.9 else .6), 2), *q])
        if f['roof'] == 'mansard' or r.random() < .35: f['dorm'] = list(range(0, n, 2))
    if 'shops' not in f:
        door = int(r.integers(n)) if n > 1 else -1; w = min(2.1, g - .85); kinds = [str(r.choice(SHOPS)) for _ in range(n)]; seen = set(); f['shops'] = []
        for i, b in enumerate(bays):
            k = 'house' if i == door or slope > .1 and i % 3 == 1 else kinds[i - i % 2]; k = 'display' if slope > .07 and k.startswith(('cafe', 'souvenir')) else k; s = [b, 1.3 if k == 'house' else round(w, 2), 2.75, k]
            if k in SIGN and k not in seen: seen.add(k); s += [str(r.choice(SIGN[k])), 'board']
            f['shops'].append(s)
    return f
def gate(f):
    """Opening of the stair passage (place.GATE) in the fronts it runs through; back lanes have doors, no shops."""
    a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L
    if f.pop('quiet', 0): f['shops'] = [[y, 1.3, 2.75, 'house'] if i % 3 == 0 else [y, 1.1, 2.4, 'shutter'] for i, y in enumerate(f['bays'])]
    if f['id'].startswith('w96313049'):
        for (x, y), z in zip(place.GATE, json.loads((H / 'data/gate.json').read_text())['z']):
            s = float((np.array((x, y)) - a) @ d)
            if abs((np.array((x, y)) - a) @ (d[1], -d[0])) < .3 and 0 < s < L: r = place.GATE_W/2 + .17; f['deep'] = .8; f['open'] = [round(s - r, 2), round(s + r, 2), round(z + 3.3, 2)]; f['shops'] = [[1.2, 1.2, 2.75, 'house'], [7.1, 1.9, 2.75, 'display', 'BORRACHAS', 'board'], [9.8, 1.9, 2.75, 'display'], [12.6, 1.9, 2.75, 'empty']] if L > 10 else []
    return f
ALONE = bool(os.environ.get('ALONE'))      # ALONE=1: the version for a release without parts/fanqueiros, whose fronts then do not hide our plain walls
def behind(fr):
    """The side walls of a front end at least 1 m behind the other fronts of its house, or they stand in a shop there or come out of the wall."""
    for f in fr:
        a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/math.dist(a, b); inn = np.array([-d[1], d[0]])
        for g in fr:
            c, e = np.array(g['a']), np.array(g['b']); L = math.dist(c, e); u = (e - c)/L; w = np.array([u[1], -u[0]])
            for p in (a, b):
                h, h1 = (p - c) @ w, (p + inn*f['deep'] - c) @ w
                if g is not f and h < -.3 and h1 > -1 and 0 < (p + inn*f['deep']*h/(h - h1) - c) @ u < L: f['deep'] = round(max(.8, f['deep']*(h + 1)/(h - h1)), 1)
def cut():
    """Takes the plain back walls out of the shell wherever a neighbour's list has its own front; up to 1.6 m behind it, or a bare wall stands in its shop rooms (Fanqueiros 96313080)."""
    z = np.load(H / 'cache/shell.npz'); T, C = z['T'], z['C']; keep = np.ones(len(T), bool); up = np.ptp(T[:, :, 2], axis=1) > .5; keep &= ~(up & shapely.intersects(shapely.linestrings(np.concatenate([T, T[:, :1]], 1)[:, :, :2].astype(float)), place.PASS)); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); wall = up & (np.abs(n[:, 2]) < .2*np.linalg.norm(n, axis=1))
    for f in (H.parent / k / 'data/houses.json' for k in (() if ALONE else ('fanqueiros',)) + ('cebolas',)):
        for g in json.loads(f.read_text()) if f.exists() else []: a, b = np.array(g['a']), np.array(g['b']); L = math.dist(a, b); d = (b - a)/L; s, q = (T[:, :, :2] - a) @ d, (T[:, :, :2] - a) @ np.array([d[1], -d[0]]); keep &= ~(wall & (q < .7).all(1) & (q > -1.6).all(1) & (s.mean(1) > -.5) & (s.mean(1) < L + .5))
    print('back walls left to the neighbours', (~keep).sum()); np.savez_compressed(H / 'cache/shell.npz', T=T[keep], C=C[keep])
def cut_body(house, p, n):
    """The part of a house on the side of p that n points to, closed by a wall there."""
    T, kind, f = house; p, n = np.array(p, float), np.array(n, float)/math.hypot(*n); out, k2, cap = [], [], []
    for t, k in zip(T, kind):
        e = (t[:, :2] - p) @ n
        if (e >= 0).all(): out.append(t); k2.append(k); continue
        if (e <= 0).all(): continue
        q, on = [], []
        for i in range(3):
            j = (i + 1) % 3
            if e[i] >= 0: q.append(t[i])
            if e[i]*e[j] < 0: c = t[i] + (t[j] - t[i])*e[i]/(e[i] - e[j]); q.append(c); on.append(c)
        for i in range(1, len(q) - 1): out.append(np.array([q[0], q[i], q[i + 1]])); k2.append(k)
        if k in (1, 2) and len(on) == 2: cap.append(sorted(on, key=lambda c: c[0]*n[1] - c[1]*n[0]))
    assert cap, 'no roof over the cut'
    for a, b in cap: lo = [np.array([*c[:2], 1.]) for c in (a, b)]; out += [np.array([a, lo[0], lo[1]]), np.array([a, lo[1], b])]; k2 += [0, 0]
    return np.array(out), np.array(k2), f
BACK = dict(x=197., eave=33.9, y=(-337.17, -352.13))      # rear of w96313081 over the roofs of Rua dos Fanqueiros, seen through Rua da Vitoria (photo 502): five windows, three storeys of balconies, dormers in a red roof
def rear(body):
    """The gable that cut_body() leaves over the yard becomes a front with a hipped roof: everything above the eave leans back 1.1 m for each metre of height."""
    T, kind, f = body; x, e, (y0, y1) = BACK['x'], BACK['eave'], BACK['y']; wall = (np.abs(T[:, :, 0] - x) < .02).all(1); T, kind = T[~wall].copy(), list(kind[~wall]); at = (np.abs(T[:, :, 0] - x) < .02) & (T[:, :, 2] > e)
    T[:, :, 0] += np.where(at, (T[:, :, 2] - e)*1.1, 0); rim = np.unique(np.round(T[at], 3), axis=0); rim = rim[np.argsort(rim[:, 1])]; assert len(rim) > 2, 'no roof at the rear'
    P = [np.array([x, y1, e]), *rim, np.array([x, y0, e])]; top = P[int(np.argmax([p[2] for p in P]))]; add = [np.array(t) for a, b in zip(P, P[1:]) for t in ([top, b, a],) if not (a is top or b is top)]; k2 = [1]*len(add)
    lo = lambda y, z: np.array([x, y, z]); side = rim[-1]; add += [np.array([lo(y0, .1), lo(y0, e), side]), np.array([lo(y0, .1), side, lo(y0, e)]), np.array([lo(y0, .1), lo(y1, .1), lo(y1, 14.2)]), np.array([lo(y0, .1), lo(y1, 14.2), lo(y0, 14.2)])]
    return np.concatenate([T, add]), np.array(kind + k2 + [0]*4), f
def rear_front():
    x, e, (y0, y1) = BACK['x'], BACK['eave'], BACK['y']; g = (y0 - y1)/5
    return dict(id='w96313081_back', a=[x, y0], b=[x, y1], z=[14.]*7, top=e, deep=.6, base=14., bays=[round((i + .5)*g, 2) for i in range(5)], plaster='e6dcc0', upper=4, joinery='white', wear=.6, age='streaks', roof='tile', ac=1, floors=[[6.6, 'sg', '', ''], [9.9, 'fr', 'c', 'bars'], [13.2, 'fr', 'c', 'bars'], [16.5, 'fr', 'c', 'bars']], dorm=[0, 1, 2, 3, 4], shops=[])
def nave(P):
    """Body of the church behind its carved front: walls, one roof with the ridge behind the gable (laser: ridge 25.4, eaves 20.1), 0.9 m higher because A.shell() lowers it."""
    a, b = map(np.array, place.CHURCH); d = (b - a)/math.dist(a, b); q = np.array([d[1], -d[0]]); up = lambda p: 25.4 - .59*abs((np.asarray(p, float) - a) @ d - place.front.MID) + .9; big = 60; T, kind = [], []
    body = P.intersection(Polygon([a - d*big - q, a + d*big - q, a + d*big - q*big, a - d*big - q*big]))      # starts 1 m behind the front: its doors and windows lie up to .6 m deep
    for s in (-1, 1):
        r = a + d*place.front.MID; half = body.intersection(Polygon([r + q*big, r + d*s*big + q*big, r + d*s*big - q*big, r - q*big])); half = shapely.geometry.polygon.orient(half)
        for g in shapely.constrained_delaunay_triangles(half).geoms: c = np.array(shapely.geometry.polygon.orient(g).exterior.coords)[:3]; T.append([(*v, up(v)) for v in c]); kind.append(1)
        c = np.array(half.exterior.coords)
        for v, w in zip(c, c[1:]):
            if abs((v - r) @ d) + abs((w - r) @ d) > .01: T += [[(*v, 1.), (*w, 1.), (*w, up(w))], [(*v, 1.), (*w, up(w)), (*v, up(v))]]; kind += [0, 0]
    return np.array(T), np.array(kind), None
def main(show=False):
    S = {k: (t, np.where(c == 4, 0, c), f) for k, (t, c, f) in A.houses().items()}; P, out, W = A.outlines(), [], []; P.update({k: (Polygon([place.CHURCH[1] if math.dist(c, place.WRONG) < .02 else c for c in P[k][0].exterior.coords]), P[k][1]) for k in ('w96319771', 'w96319703')}); mine = place.json.loads((H / 'data/outline.json').read_text()); o = Polygon(mine['outline']); tree = shapely.STRtree([p for p, _ in P.values()]); names = list(P); before = {}
    x0, y0, x1, y1 = map(int, place.SEEN.bounds); eyes = [e for e in np.stack(np.meshgrid(np.arange(x0, x1, 4), np.arange(y0, y1, 5)), -1).reshape(-1, 2) if place.SEEN.contains(Point(e)) and not len(tree.query(Point(e), 'intersects'))]; eyes = np.array(eyes, float)
    def visible(m, q): v = eyes - m; r = np.linalg.norm(v, axis=1); return any(not len(tree.query(LineString([m, e]), 'intersects')) for e in eyes[(r < 70) & (v @ q > .15*r)])      # can a walker in the street see this wall
    for k in sorted(mine['houses'], key=lambda k: -S[k][0][:, :, 1].mean()):
        if k not in P or not (S[k][1] == 0).any(): print('no outline or no walls:', k); continue
        p = P[k][0]; tri, kind, _ = S[k]; w = tri[kind == 0].reshape(-1, 3); ring = np.array(shapely.geometry.polygon.orient(p.simplify(.12)).exterior.coords); W += [[*(round(float(v), 2) for v in (*b, *a)), round(float(w[:, 2].min()) - 1, 1), round(float(w[:, 2].max()), 1)] for a, b in zip(ring, ring[1:])]
        if k in SPECIAL: continue
        runs = []
        for a, b in zip(ring[:-1], ring[1:]):
            L = math.dist(a, b); d = (b - a)/L; q = np.array([d[1], -d[0]]); m = Point((a + b)/2 + q*1.2); z = [A.ground(*(a + (b - a)*t + q*1.2)) for t in (.15, .5, .85)]
            lane = place.LANE.contains(m); open_ = (lane or place.SEEN.contains(Point((a + b)/2 + q*2)) or visible((a + b)/2 + q*.6, q)) and not any(names[j] != k for j in tree.query(m, 'intersects')) and sum(v is not None for v in z) > 1 and o.buffer(1).contains(m) and (lane or sum(not len(tree.query(Point((a + b)/2 + q*e), 'intersects')) for e in (2.5, 4)) == 2)
            if not open_: runs.append(None)
            elif runs and runs[-1] and abs(runs[-1][2][0]*d[1] - runs[-1][2][1]*d[0]) < .1: runs[-1][1] = b
            else: runs.append([a, b, d])
        if len(runs) > 1 and runs[0] and runs[-1] and abs(runs[-1][2][0]*runs[0][2][1] - runs[-1][2][1]*runs[0][2][0]) < .1: runs[0][0] = runs.pop()[0]
        fr = []
        for j, (a, b, _) in enumerate(r for r in runs if r):
            L = math.dist(a, b)
            if L < 2.4: continue
            d = (b - a)/L; q = np.array([d[1], -d[0]]); z = [A.ground(*(a + (b - a)*np.clip(t, .02, .98) + q*.4)) for t in np.linspace(0, 1, 7)]; ok = [i for i, v in enumerate(z) if v is not None]; z = np.interp(range(7), ok, [z[i] for i in ok]); near = w[np.abs((w[:, :2] - a) @ q) < 1]; near = near if len(near) > 3 else w
            deep = min(next((e for e in np.arange(.6, 12, .3) if not p.contains(Point(m - q*e))), 12) - .3 for m in (a + (b - a)*s for s in (.05, .5, .95))); fr.append(dict(id=f'{k}_{j}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(float(v), 2) for v in z], top=round(float(np.percentile(near[:, 2], 85)), 2), deep=round(float(max(1.2, min(11., deep))), 1)))
        if not fr: continue
        for f in fr:
            for g in fr:
                if f is not g and math.dist(f['b'], g['a']) < .4:
                    u, v = (np.subtract(t['b'], t['a']) for t in (f, g))
                    if (u[0]*v[1] - u[1]*v[0])/math.hypot(*u)/math.hypot(*v) > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
        behind(fr)
        if k == 'w96313080' and not ALONE: next(f for f in fr if f['id'] == k + '_0').setdefault('corner', [False, False])[0] = True      # Fanqueiros' front 96313080_FE goes on round this corner: no side wall of ours in its windows
        zs = [v for f in fr for v in f['z']]; top = max(f['top'] for f in fr); main_ = max(fr, key=lambda f: math.dist(f['a'], f['b'])); side = np.mean([f['a'][0] for f in fr]) > place.CX(fr[0]['a'][1]); own = {**look(k, top - np.mean(zs), before.get(side)), **FACTS.get(k, {})}; before[side] = own['plaster']
        for f in fr:
            f['base'] = round(max((max(f['z']) + min(f['z']))/2, max(f['z']) - 1.22), 2) if max(zs) - min(zs) > 2.4 else round(max((max(zs) + min(zs))/2, max(zs) - 1.22), 2); f['top'] = max(top if abs(f['top'] - top) < 4 else f['top'], round(max(f['z']) + 5.4, 2)); mine_ = {**own, **FACTS.get(f['id'], {})}
            if 'upper' not in FACTS.get(k, {}) and f['id'] not in FACTS: mine_['upper'] = max(1, round((f['top'] - f['base'] - 4.82)/3.45))
            if show: print(f['id'], round(math.dist(f['a'], f['b']), 1), f['a'], f['b'], 'z', f['z'][0], f['z'][-1], 'top', f['top'], 'upper', mine_['upper'], 'deep', f['deep'], mine_['plaster'], P[k][1].get('name', ''))
            if place.LANE.contains(Point((np.array(f['a']) + f['b'])/2 + np.array([f['b'][1] - f['a'][1], f['a'][0] - f['b'][0]])/math.dist(f['a'], f['b'])*1.2)): mine_['quiet'] = True
            out.append(gate(fill(f, mine_)))
    r = json.loads((H / 'data/ramp.json').read_text()); W += [[230.4 + e, *p, 230.4 + e, *q, 16., 24.5] for e, p, q in ((-.2, [r[1][0]], [r[-1][0]]), (.2, [r[-1][0]], [r[1][0]]))]; W += [[x, y0, x, y1, 19., 26.] for x, y0, y1 in ((239.65, -286., -269.2), (240.05, -269.2, -286.))]      # the wall at the Largo, from both sides
    W += [[*p, *q, -7.7, 14.] for p, q in (((213.4, -638.52), (213.23, -656.33)), ((213.23, -656.33), (213.4, -638.52)))]      # Fanqueiros' house w96315906 has no front of its own on our street: one could walk into it (sky, 23 December)
    N = []      # walls are left open where the passage runs through, and it gets its own two
    for w in W: g = LineString([w[:2], w[2:4]]).difference(place.PASS.buffer(.05)); N += [[*(round(v, 2) for v in (*q.coords[0], *q.coords[-1])), *w[4:]] for q in getattr(g, 'geoms', [g]) if q.length > .05]
    c = np.array(place.PASS.exterior.coords)[:4]; sides = [(p, q) for p, q in zip(c, np.roll(c, -1, 0)) if math.dist(p, q) > 4]; W = N + [[*(round(float(v), 2) for v in (*p, *q)), 9., 17.] for a, b in sides for p, q in ((a, b), (b, a))]
    (H / 'data/walls.json').write_text(json.dumps(W, separators=(',', ':'))); S.update({} if ALONE else {'w96313081': rear(cut_body(S['w96313081'], (197., -340.), (1, 0)))})      # one outline on the map, two houses in the laser scan: a low one on Rua dos Fanqueiros to x 193 (parts/fanqueiros has it), a yard, the tall one from x 197
    S['w96319771'] = nave(P['w96319771'][0]); e = np.subtract(place.NEXT, place.CHURCH[1]); S['w96319703'] = cut_body(S['w96319703'], place.NEXT, (-e[1], e[0]))
    front = [f for f in out if f['id'] == 'w96319771_1']; assert len(front) == 1; out.remove(front[0]); W.append([*place.CHURCH[0], *place.CHURCH[1], .2, 19.9]); W += [[*(round(float(v), 2) for v in (*p, *q)), 1., place.TERRACE + 1.] for r in (place.rail(), *place.guard()) for u, v in zip(r, r[1:]) for p, q in ((u, v), (v, u))]      # the church front is parts/carved/madalena.py, laid on by glb.py
    (H / 'data/walls.json').write_text(json.dumps(W, separators=(',', ':'))); A.shell(S, P, out); cut(); out.append(rear_front()); (H / 'data/houses.json').write_text(json.dumps(spread(out), ensure_ascii=False, separators=(',', ':'))); return out
if __name__ == '__main__': o = main('--list' in sys.argv); print(len(o), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in o}), 'houses, floors', {n: sum(f['upper'] == n for f in o) for n in range(1, 9)})
