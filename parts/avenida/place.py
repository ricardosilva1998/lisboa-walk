# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where everything stands: trees, lamps, benches, fences, kiosks, plants, and what one bumps into. Writes data/things.json for near.js and build.py: {name: [[x, y, z, turn, scale, s], ...]}, walls and posts.
uv run -q --with numpy --with shapely python parts/avenida/place.py   (after ground.py)"""
import functools, json, math, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box, unary_union
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from fronts import READY, SPECIAL
from map import A, O, su
import park, terrace
from plan import CUTS, GAPS, parts, plan, side, xy
LOWER = {'Lagerstroemia', 'Laurus', 'Punica', 'Arbutus', 'Schinus', 'Pyrus', 'Viburnum', 'Trachycarpus'}
GROTTO = dict(west=(-237.10, 578.44), east=(-197.48, 591.64))      # parts/avenida_water, made by the fountain session
FIGURES = 'marques' in READY and b'fig_marques' not in (HERE / 'marques.glb').read_bytes()[:400000]
def kiosks(p):
    """Where the map has them: cafes green, lottery and newspapers red."""
    out = []
    for v in p['M']['houses'].values():
        t = v['tags']; g = Polygon(v['ring']).centroid
        if t.get('building') == 'kiosk' and p['region'].contains(g): out.append((g.x, g.y, 'kiosk' if 'amenity' in t else 'booth'))
    return out
def strip():
    """Floor of Restauradores in its garden strips: height at (s, u) if there is paving e metres all round, else None."""
    d = np.load(HERE.parent / 'restauradores/cache/floor.npz'); q = d['xy']; m = q[..., 1].min(1) > 345; q, zz, lab = q[m], d['z'][m], [str(d['labels'][i]) for i in d['k'][m]]; tree = shapely.STRtree(shapely.polygons(q)); trees = np.array([t[:2] for t in json.loads((HERE.parent / 'restauradores/data/floor.json').read_text())['trees']]); lifts = np.array([v[:2] for v in json.loads((HERE.parent / 'restauradores/data/things.json').read_text())['spots']['lift']])
    def f(s, u, e):
        c = np.array(xy(s, u))
        if not 356 < c[1] < 404.5 or np.hypot(*(trees - c).T).min() < 1.3 or np.hypot(*(lifts - c).T).min() < 4: return None
        for o in ((e, 0), (-e, 0), (0, e), (0, -e), (0, 0)):
            i = tree.query(Point(c + o), 'intersects')
            if not len(i) or lab[i[0]] not in ('ribbon', 'dark', 'kerb'): return None
        A = np.c_[q[i[0]], np.ones(3)]; return float(np.linalg.solve(A, zz[i[0]]) @ (*c, 1))
    return f
def main():
    p = plan(); KIOSKS = kiosks(p); q = json.loads((HERE / 'cache/plan.json').read_text()); h = dict(np.load(HERE / 'cache/height.npz')); z = lambda s, u: float(h['z'][int(round((s + 110) * 2)), int(round((u - h['corner'][1]) * 2))]); T = {}; posts, walls = [], []; r = np.random.default_rng(22)
    away = math.atan2(xy(0, 1)[1] - xy(0, 0)[1], xy(0, 1)[0] - xy(0, 0)[0])           # world turn of the direction 'right of the avenue'
    turn = lambda d: math.atan2(xy(*d)[1] - xy(0, 0)[1], xy(*d)[0] - xy(0, 0)[0])      # world turn of a direction (ds, du); (s, u) is mirrored, so no adding of angles
    def put(name, s, u, turn=0., scale=1., up=.12, r_=0, tall=3):
        x, y = xy(s, u); g = z(s, u) + up; T.setdefault(name, []).append([round(float(x), 2), round(float(y), 2), round(g, 2), round(float(turn) % math.tau, 2), round(float(scale), 2), round(float(s), 1)])
        if r_: posts.append([round(float(x), 2), round(float(y), 2), r_, round(g, 1), round(g + tall, 1)])
    def wall(a, b, up, side_=1):                       # free side on the left from a to b
        (xa, ya), (xb, yb) = xy(*a), xy(*b); g = z(*a); walls.append([round(float(v), 2) for v in (xa, ya, xb, yb, g - (4 if up == .95 else .3), g + up)])
    no = unary_union([p['ponds'].buffer(.5), *[s.buffer(1.2) for s in p['stairs']], *[Point(s, u).buffer(3.2) for s, u, _ in KIOSKS], p['memorial'].buffer(1.5)]); zebra = unary_union([LineString([c[:2], c[2:4]]).buffer(c[4] + .6) for c in q['crossings']]); up = p['up']
    inner_ = functools.lru_cache(None)(lambda e: up.buffer(-e)); edge = up.boundary; [shapely.prepare(g) for g in (up, no, zebra, edge)]
    def on(s, u, e): g = inner_(e); shapely.prepare(g); return shapely.contains_xy(g, s, u)
    free = lambda s, u, e=.4: on(s, u, e) and not shapely.contains_xy(no, s, u) and not shapely.contains_xy(zebra, s, u)
    for s, u, n in p['trees']:
        kind = 'date_palm' if n.split()[0] == 'Phoenix' else 'washingtonia' if n.split()[0] in ('Washingtonia', 'Trachycarpus') else 'plane' if 'Platanus' in n else 'coral' if n.split()[0] == 'Erythrina' else 'oak' if n.split()[0] == 'Quercus' else 'nettle'; small = .62 if n.split()[0] in LOWER and kind == 'nettle' else 1       # shortcut: myrtles and the like stand in as small nettle trees
        put(f'{kind}_{r.integers(0, 3)}', s, u, r.uniform(0, math.tau), small * r.uniform(.92, 1.08), .08, .35 if 'palm' in kind else .25 if kind == 'washingtonia' else .32 if kind == 'plane' else .28 if kind in ('coral', 'oak') else .2, 4)
    for w in p['paths']:
        near = w['s0'] > -1e9 and any(abs(w['a'] - side(i, i.centroid.y < 0)[0]) < 8 for i in [p['islands'][w['island']]]); inner = w['sg'] * (1 if near else -1); at = lambda s, o: w['a'] + w['b'] * s + o; n0, n1 = math.ceil((w['s0'] - w['phase']) / w['step'] - .5), math.floor((w['s1'] - w['phase']) / w['step'] - .5)
        for k in range(n0, n1 + 1):
            s = w['phase'] + (k + .5) * w['step']; u = at(s, inner * (w['half'] + .25)); face = away + (math.pi / 2 if inner > 0 else -math.pi / 2)      # bench sits towards +y: +y must look to the axis
            if k % 4 == 0 and free(s, u): put('lamp', s, u, r.uniform(0, 1), r_=.2)
            elif k % 4 in (1, 3) and free(s, u + inner * .35, .3): put('bench', s, u + inner * .35, face); b = u + inner * .35; [wall((s + e * i, b - inner * .45), (s - e * i, b - inner * .45), .9) for i, e in ((.95, -inner),)]; wall((s - .95 * -inner, b + inner * .35), (s + .95 * -inner, b + inner * .35), .9)
            v = at(s, -inner * w['half'])
            if near and k % 15 == (4 if w['sg'] > 0 else 11) and free(s, v, .9) and all(math.hypot(s - a, v - b) > 4 for a, b, _ in KIOSKS): put('panel', s, v, away, r_=.2, tall=2.6); [posts.append([*[round(float(c), 2) for c in xy(s, v + o)], .2, *posts[-1][3:]]) for o in (-.5, .5)]
            if near and k % 30 == (10 if w['sg'] > 0 else 25) and free(s, v, .7): put('sign', s, v, away if w['sg'] > 0 else away + math.pi, r_=.06, tall=3.3)
            if near and k % 5 == 2 and free(s, at(s, -inner * w['half'])): put('mast', s, at(s, -inner * w['half']), away + (0 if w['sg'] < 0 else math.pi), r_=.25, tall=9)
            if k % 9 == 4 and free(s, at(s, inner * (w['half'] + .5))): put('bin_', s + 1.6, at(s, inner * (w['half'] + .4)), 0, r_=.26, tall=1.1)
    south = strip()                                     # Restauradores has no lamps or seats in the garden strips from y 356 to our border: the same rows go on there
    for w in p['paths']:
        if p['islands'][w['island']].bounds[0] > -60: continue
        near = abs(w['a'] - side(p['islands'][w['island']], w['sg'] < 0)[0]) < 8; inner = w['sg'] * (1 if near else -1); n0 = math.ceil((w['s0'] - w['phase']) / w['step'] - .5)
        for k in range(n0 - 1, n0 - 16, -1):
            s = w['phase'] + (k + .5) * w['step']; u = w['a'] + w['b'] * s + inner * (w['half'] + .25); v = w['a'] + w['b'] * s - inner * w['half']; face = away + (math.pi / 2 if inner > 0 else -math.pi / 2)
            if k % 4 == 0 and (g := south(s, u, .4)): put('lamp', s, u, .3, r_=.2, up=g - z(s, u))
            elif k % 4 in (1, 3) and (g := south(s, u + inner * .35, .8)): b = u + inner * .35; put('bench', s, b, face, up=g - z(s, b)); wall((s + .95 * -inner, b - inner * .45), (s - .95 * -inner, b - inner * .45), .9); wall((s - .95 * -inner, b + inner * .35), (s + .95 * -inner, b + inner * .35), .9)
            if near and k % 5 == 2 and (g := south(s, v, .4)): put('mast', s, v, away + (0 if w['sg'] < 0 else math.pi), r_=.25, tall=9, up=g - z(s, v))
            if k % 9 == 4 and (g := south(s + 1.6, u + inner * .15, .3)): put('bin_', s + 1.6, u + inner * .15, 0, r_=.26, tall=1.1, up=g - z(s + 1.6, u + inner * .15))
    put('memorial', 297.1, -17.2, away, r_=6.45, tall=9); [put('yew', s, u, r.uniform(0, 6), r.uniform(.95, 1.08), .1, 1.2) for s, u in ((289.4, -13.9), (289.4, -20.3), (304.7, -13.9), (304.7, -20.3))]; put('bust', 708, -25.1, away, r_=1.)
    for x0, y0, x1, y1, w in q['crossings']:            # traffic lights and bollards at the two ends
        a, b = np.array([x0, y0]), np.array([x1, y1]); d = (b - a) / np.hypot(*(b - a)); m = np.array([-d[1], d[0]])
        for e, f in ((a, -d), (b, d)):
            c = e + f * .75 + m * (w + .5)
            if free(*c, .2) or up.contains(Point(c)): put('signal', *c, turn(f) + math.pi / 2, r_=.1)
            for g in (-1, 1):
                for i in range(4):
                    c = e + f * .55 + m * g * (w + 1.3 + 1.5 * i)
                    if on(*c, .3) and edge.distance(Point(c)) < 1.2: put('bollard', *c, r_=.06, tall=.9)
    for s0, u0, s1, u1, w in p['flights']:               # parapets of the stairs: solid from both sides, and the shutter at the foot
        a, b = np.array([s0, u0]), np.array([s1, u1]); d = (b - a) / np.hypot(*(b - a)); e = np.array([-d[1], d[0]])
        for o in (-1, 1): P, Q = a + e * o * w, b + e * o * w; [wall(*q, .95) for q in ((P, Q), (Q, P))]
        P, Q = b - e * w - d * .06, b + e * w - d * .06; [wall(*q, .95) for q in ((P, Q), (Q, P))]
    for s0, u0, s1, u1 in GAPS: P, Q = np.array([s0, u0]), np.array([s1, u1]); [wall(*q, 2.4) for q in ((P, Q), (Q, P))]
    for s, u, n in KIOSKS:
        put(n, s, u, away + (math.pi / 2 if u < 0 else -math.pi / 2), 1); N, R = (4, 1.85 * math.sqrt(2)) if n == 'kiosk' else (8, 1.05); c = [(s + R * math.cos(t), u + R * math.sin(t)) for t in (np.arange(N) + .5) * math.tau / N]; [wall(c[i], c[(i + 1) % N], 3) for i in range(N)]
    for s0, sg in ((303, 1), (60, 1), (396, -1), (905, -1)):      # bus stops: the flag and the timetable hang on the nearest mast (map; 60: photo 11)
        o = min((v for v in T['mast'] if su(*v[:2])[1] * sg > 0 and abs(su(*v[:2])[1] - 4) < 18), key=lambda v: abs(v[5] - s0)); T.setdefault('stop', []).append(list(o))
    B = [(s, u) for s, u, t in p['M']['nodes'] if t.get('advertising') == 'billboard']      # the map gives both faces of each
    for i, (s, u) in enumerate(B):
        for a, b in B[i + 1:]:
            if math.hypot(a - s, b - u) < 1.6 and free((s + a) / 2, (u + b) / 2, .9): put('panel', (s + a) / 2, (u + b) / 2, turn((a - s, b - u)) - math.pi / 2, r_=.6, tall=2.6)
    from_ground = __import__('ground').BRIDGES; wet = [b for b in parts(unary_union([p['beds'], p['grass'], p['ponds']]).buffer(1.6).buffer(-1.6).simplify(.12).difference(unary_union(from_ground))) if b.intersects(p['ponds'])]; fenced = 0
    for b in wet:
        g = b.buffer(.05); n = max(3, round(g.exterior.length / 2)); c = [g.exterior.interpolate(i / n, normalized=True).coords[0] for i in range(n)]; ccw = g.exterior.is_ccw
        for i in range(n):
            a, e = np.array(c[i]), np.array(c[(i + 1) % n]); L = np.hypot(*(e - a)); a, e = (a, e) if ccw else (e, a); d = e - a; put('fence', *a, turn(d), L / 2); fenced += L; wall(a, e, .8); wall(e, a, .8)
    seats = []
    for g in parts(p['ponds']):
        s1 = g.bounds[2]; c = g.intersection(box(s1 - 3, -60, s1, 60)).centroid
        if g.area > 100:
            seats.append((s1 + .9, c.y))      # the grottoes with the river gods of parts/avenida_water stand here (photos 257, 405)
    fr = np.random.default_rng(5); bedded = p['beds'].buffer(-.5)      # palms and big leaves round the rocks (photo 267)
    in_grotto = lambda a, b: any(abs(a - s) < 2.35 and abs(b - u) < 2.9 for s, u in seats)
    for s, u in seats:
        for ds, du, k in ((3.1, -1.9, .46), (3.3, 1.7, .55), (3.6, 0, .36)):
            if up.contains(Point(s + ds, u + du)) and not p['ponds'].buffer(.3).contains(Point(s + ds, u + du)): put('date_palm_1', s + ds, u + du, fr.uniform(0, 6), k, .1, .25, 3)
        for _ in range(26):
            a, b = s + fr.uniform(-3.5, 4.5), u + fr.uniform(-3.4, 3.4)
            if bedded.contains(Point(a, b)) and not in_grotto(a, b) and not p['ponds'].buffer(.4).contains(Point(a, b)): put(f'clump_0_{fr.integers(0, 2)}', a, b, fr.uniform(0, 6), fr.uniform(1.7, 2.9), .13)
    dry = unary_union([p['ponds'], *p['stairs']]).buffer(1.3); shapely.prepare(dry)
    for s, u, n in p['trees']:                          # leaves drift round the trunks
        if n.split()[0] in ('Phoenix', 'Washingtonia', 'Trachycarpus'): continue
        for _ in range(4 if 'Platanus' in n else 2):
            a, b = s + fr.normal(0, 2.4), u + fr.normal(0, 1.6)
            if on(a, b, 1.6) and not shapely.contains_xy(dry, a, b): put('litter', a, b, fr.uniform(0, math.tau), fr.uniform(.8, 1.15), .122)
    mown = p['north']['grass']; land = unary_union([p['beds'], p['grass']]).difference(mown.buffer(.1)).difference(p['ponds'].buffer(.5)).buffer(-.25).difference(unary_union(from_ground).buffer(.3)); a = land.bounds; n = 0
    for part in parts(land):
        near_pond = part.distance(p['ponds']) < 1; k = int(part.area * (4.4 if near_pond else 1.4)); b = part.bounds; pts = r.uniform((b[0], b[1]), (b[2], b[3]), (int(k * (b[2] - b[0]) * (b[3] - b[1]) / part.area) + 1, 2)); pts = pts[shapely.contains_xy(part, *pts.T)]
        for s, u in pts:
            if in_grotto(s, u): continue
            v = math.sin(s * .21 + 2 * math.sin(s * .05)) + .5 * math.sin(u * .9 + s * .4); kind = (0 if v > -.1 else 1) if near_pond else (2 if v > -.5 else 1 if v > -.9 else 3); put(f'clump_{kind}_{r.integers(0, 2)}', s, u, r.uniform(0, math.tau), r.uniform(.75, 1.3), .13); n += 1
    for g in parts(p['north']['up']):                     # street masts along the kerbs of the roundabout, about 28 m apart (photo 273)
        if g.area < 150: continue
        ring = g.buffer(-.8); ring = max(parts(ring), key=lambda q: q.area).exterior
        for k in np.arange(6, ring.length - 10, 28):
            q = ring.interpolate(k); e = shapely.shortest_line(q, p['road']).coords; d = np.array(e[-1]) - e[0]
            if np.hypot(*d) < 1.2 and q.x > 950 and not zebra.buffer(.6).contains(q) and all(math.dist((q.x, q.y), su(*v[:2])) > 12 for v in T['mast']): put('mast', q.x, q.y, turn(d), r_=.25, tall=9)
    for g in parts(mown.intersection(p['north']['centre'])):      # clipped hedges round the lawns of the middle (photos 865, 866)
        e = g.buffer(-.3).exterior; n = round(e.length / 2)
        for i in range(n):
            (s, u), (t, w) = (e.interpolate(k / n, normalized=True).coords[0] for k in (i, i + 1)); put('hedge', (s + t) / 2, (u + w) / 2, turn((t - s, w - u)), 1, .13); wall((s, u), (t, w), .6); wall((t, w), (s, u), .6)
    (HERE / 'data').mkdir(exist_ok=True); M = terrace.triangles() if 'marques' in READY else None      # FIGURES: marques.glb built with --nofigs: the sculpted figures of parts/pombal stand there (near.js, 'figures')
    for g in terrace.walls(M) if M else []: c = list(shapely.geometry.polygon.orient(g, -1).exterior.coords); walls += [[*(round(v, 2) for v in (*a, *b)), 44.4, 47.7] for a, b in zip(c, c[1:])]      # clockwise: the free side, on the left, is outside
    W = {}                                             # the park's trees, only ever seen from afar; mixed, so that any first part of a list is spread over the whole park
    for s, u, g, kind in (lambda L: [L[i] for i in r.permutation(len(L))])(park.trees(p, park.data(p)[0])): x, y = xy(s, u); W.setdefault(kind + '_1', []).append([round(float(v), 2) for v in (x, y, g - .1, r.uniform(0, math.tau), r.uniform(.6, 1.05))])
    for kind, L in list(W.items()):                    # a wood, not a plantation: a low bush beside every second tree, a palm here and there (photos 719, 816)
        for x, y, g, *_ in L[::2]: W.setdefault(kind, []).append([round(float(x + r.uniform(-4, 4)), 2), round(float(y + r.uniform(-4, 4)), 2), round(float(g - .8), 2), round(float(r.uniform(0, math.tau)), 2), round(float(r.uniform(.25, .42)), 2)])
        for x, y, g, *_ in L[1::18]: W.setdefault('date_palm_1', []).append([round(float(x + 3), 2), round(float(y + 3), 2), g, round(float(r.uniform(0, math.tau)), 2), round(float(r.uniform(.7, 1.1)), 2)])
    for kind, L in W.items(): W[kind] = [L[i] for i in r.permutation(len(L))]
    D = dict(things=T, park=W, posts=posts, walls=walls, terrace=terrace.floor(M).round(3).tolist() if M else [], cuts=CUTS, hand=[dict(file=f, s=s) for f, s in READY.items()] + [dict(file='figures', s=READY['marques'])] * FIGURES + [dict(file=n, s=round(float(su(*at)[0]), 1)) for n, at in GROTTO.items()])
    (HERE / 'data/things.json').write_text(json.dumps(D)); print({k: len(v) for k, v in sorted(T.items())}, 'posts', len(posts), 'walls', len(walls), 'fence m', round(fenced), 'KB', (HERE / 'data/things.json').stat().st_size // 1024)
# corner houses built by hand (houses4.py) that are only the front piece of a deeper map house: outline of the model in project metres, measured in the glb at 20 m, then foot (3 m in the ground) and top of what stands behind
FRONT = {'w96192125': ([(-246.22, 478.7), (-242.6, 466.3), (-237.64, 449.12), (-225.2, 452.66), (-233.3, 481.), (-235.07, 481.91)], 5., 29.6), 'w96192114': ([(-237.49, 449.16), (-231.38, 427.71), (-218.9, 431.26), (-225., 452.72)], 5., 28.5),
         'w96192097': ([(-118.19, 482.93), (-115.46, 469.81), (-122.75, 468.3), (-115.25, 441.97), (-127.9, 438.36), (-139.8, 478.6)], 3., 23.5)}
def gate(f):
    """The way through house front f (`gate` in fronts.py: from, to along the front), 60 m deep, in s, u."""
    a, b = (np.ravel(su(*f[k])) for k in 'ab'); d = (b - a) / np.hypot(*(b - a)); n = np.array([d[1], -d[0]]); return Polygon([a + d * f['gate'][i] + n * y for i, y in ((0, 0), (1, 0), (1, 60), (0, 60))])
def shell(p):
    """data/height.json (floor height every 2 m, outline), data/bodies.json (what stands behind the house rows) and place.json."""
    h = dict(np.load(HERE / 'cache/height.npz')); z, (s0, u0, st) = h['z'], h['corner']; k = 4; Z = z[::k, ::k]; ring = [[round(float(v), 2) for v in xy(*c)] for c in p['region'].simplify(.05).exterior.coords[:-1]]
    (HERE / 'data/height.json').write_text(json.dumps(dict(o=O.tolist(), a=A.tolist(), s0=float(s0), u0=float(u0), step=float(st * k), ns=Z.shape[0], nu=Z.shape[1], z=[int(round(v * 100)) for v in Z.ravel()], outline=ring), separators=(',', ':')))
    F = json.loads((HERE / 'data/houses.json').read_text()); mine = {}; [mine.setdefault(f['id'].rsplit('_', 1)[0], []).append(f) for f in F if not f.get('stub')]; out, hide = [], []; w = lambda g: [[round(float(v), 2) for v in xy(*c)] for c in g.exterior.coords[:-1]]
    every = shapely.STRtree(list(p['H'].values()))
    def outer(q):
        """Edges of a body with 4 m of open ground in front: near.js hangs a picture of windows there; walls against a neighbour stay blind."""
        r = np.array(shapely.geometry.polygon.orient(q, -1).exterior.coords); L = np.hypot(*(r[1:] - r[:-1]).T); keep = []
        for a, b, l in zip(r, r[1:], L):
            n = np.array([-(b - a)[1], (b - a)[0]]) / max(l, 1e-9)
            if l > 4 and not any(len(every.query(shapely.Point(a + (b - a) * t + n * d), 'intersects')) for t in (.1, .5, .9) for d in (.6, 2, 4)): keep.append([round(float(v), 2) for c in (a + n * .04, b + n * .04) for v in xy(*c)])
        return keep
    for i, L in mine.items():
        g = p['H'][i]; cut = unary_union([LineString([su(*f['a']), su(*f['b'])]).buffer(10.9, cap_style='flat' if f.get('side') else 'square') for f in L]); hide.append(w(g.simplify(.3)))
        rest = g.difference(cut).buffer(-.05); way = unary_union([gate(f) for f in L if f.get('gate')])      # over a way through the house the body begins at the ceiling
        out += [dict(ring=w(q.simplify(.2)), z0=z0, z1=round(L[0]['top'] - .3, 1), open=outer(q.simplify(.2))) for r, z0 in ((rest if way.is_empty else rest.difference(way), round(min(L[0]['z']) - 4, 1)), (rest.intersection(way), round(L[0]['base'] + L[0].get('gate', [0, 0, 0])[2], 2))) for q in parts(r) if q.area > 12]
    for i, (r, foot, top) in FRONT.items():      # without these one saw from the side streets into an open house
        rest = p['H'][i].difference(Polygon([tuple(map(float, su(*q))) for q in r])).buffer(-.2, join_style='mitre').buffer(.2, join_style='mitre')
        out += [dict(ring=w(q.simplify(.1)), z0=foot, z1=top, open=outer(q.simplify(.1))) for q in parts(rest) if q.area > 1]
    hide += [w(p['H'][k].simplify(.3)) for k in SPECIAL] + [json.loads((HERE / 'data/park.json').read_text())]; 
    grown = [[round(float(v), 2) for v in q] for q in Polygon(hide[-1]).buffer(.5, join_style='mitre').exterior.coords[:-1]]      # near.js ground() answers there with the park one sees; .5 so that no gap stays at the line
    (HERE / 'data/bodies.json').write_text(json.dumps(out)); (HERE / 'place.json').write_text(json.dumps(dict(name='Avenida da Liberdade', add='addAvenida', outline=ring, floors=[grown], hide=hide, noCars=[], files=[f'avenida/{n}' for n in ['light', 'afar', 'park', 'stuff', *[f'ground_{i}' for i in range(len(CUTS) - 1)], *[f + e for f in READY for e in ('', '_far')]]] + ['pombal/top', 'pombal/groups', 'pombal/far'] * FIGURES + [f'avenida_water/{n}{e}' for n in GROTTO for e in ('', '_far')])))      # files: for publish/build.py, near.js puts these names together
    print('bodies', len(out), 'hidden houses', len(hide), 'outline points', len(ring))
if __name__ == '__main__': main(); shell(plan())
