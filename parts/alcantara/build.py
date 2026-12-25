# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds floor.glb (light version: ground, quay, rock bank, railway, fences, plain houses), data/walk.json and place.json of one piece.      [OUT=folder instead of parts/] ./run.sh build.py alcantara|rocha|junqueira"""
import json, os, pathlib, sys
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union, substring
import decks, kit, land, port
from kit import Soup, lin
from land import COAST, LAND, NORTH, BANK, H, W
from glb import Glb, noise
HERE = pathlib.Path(__file__).resolve().parent; name = sys.argv[1]; OUT = pathlib.Path(os.environ.get('OUT') or HERE.parent)/name; d = land.place(name); O, L = d['outline'], d['land']; (OUT/'data').mkdir(parents=True, exist_ok=True)
RAISED = {'paving': .09, 'grass': .09, 'cycle': .09}; CROSS = [(-1727, -385), (-2274, -447)]          # level crossings
DRY = [Polygon(W[i]['pts']).buffer(0) for i in (155614417, 155614418, 155614419, 155614421)] if name == 'rocha' else []
SHED = {155614364, 98709816, 155614384, 98960372, 1299150370, 155614393, 155614400, 131745554, 386884184, 155614366, 155614387, 155614395, 98709804, 1299150371, 98960359}; WALL = ['#d9d2c0', '#cfc9bb', '#d6c39a', '#c9ccc9', '#e0dccf', '#c8b79c']
BRICK = {155614393: '#8f9290', 155614411: '#e4e0d4', 155614414: None, 155614377: None}          # red brick with the colour of pillars and eaves band: riverside-200, 544, 559
def side(a, b): return COAST.buffer(b).difference(COAST.buffer(a)).intersection(LAND)
def inland(x, y): p = shapely.points(x, y); q = shapely.distance(COAST, p); return np.where(shapely.contains_xy(LAND, x, y), q, -q)
def bank(x, y): z = np.interp(inland(x, y), [-6, 2.9, 3.4, 3.75, 4.2], [-11.35, -7.2, -6.98, -6.88, -6.8]); return z + np.interp(z, [-10, -9.5, -9, -8.5, -8, -7.5, -7.1, -6.9, -6.8], [.48, .47, .39, .27, .17, .1, .09, .13, .17])*np.clip(1 - shapely.distance(land.STRIP, shapely.points(x, y))/8, 0, 1)          # at MAAT's quay as high as its slope, 8 m of transition.          # laser sections, NOTES
soup, more = {}, {}; S = lambda k: soup.setdefault(k, Soup()); N = lambda k: more.setdefault(k, Soup())          # floor.glb (always there) and part.glb (near only)
# ground
Z = dict(d['zones']); body = L.difference(unary_union(DRY)) if DRY else L; z = lambda k, x, y: RAISED.get(k, 0.)
bankbox = box(BANK[0] - 200, -900, BANK[1], 0) if name == 'junqueira' else Polygon()
quay = side(0, .8).intersection(body).difference(bankbox)
if DRY: quay = quay.union(unary_union([q.buffer(.7) for q in DRY]).intersection(body))
Z = {'coping': quay, **{k: g.difference(quay) for k, g in Z.items()}}; b = Z.pop('building').intersection(body)
if not d['slope'].is_empty:
    s = COAST.buffer(5.5).intersection(O.union(land.STRIP)).intersection(bankbox).difference(L); Z['bank'] = s; body = body.union(s).buffer(.02).buffer(-.02)
top = lambda k, x, y: np.where(inland(x, y) < 4.35, bank(x, y) - H(x, y), .09) if k == 'bank' else np.full(len(x), RAISED.get(k, 0.))
t = land.theirs(); SEAM = shapely.union_all([*(shapely.buffer(shapely.points(t[0].data), 3.) if t else []), *(land.outline(n).boundary.buffer(1.) for n in land.NAMES if n != name)]).simplify(.3)
tri, kerb = kit.ground({'building': b, **Z}, body, H, top, 36. if name == 'alcantara' else 24., seam=SEAM, every=6. if name == 'alcantara' else 4., pins=[q.intersection(body) for c, w in decks.ROADS[name] for p in (c[0], c[-1]) for r in (w/2, w) for q in [Point(p[:2]).buffer(r, quad_segs=2).exterior] if body.contains(Point(p[:2]))] + ([shapely.segmentize(O.boundary.intersection(land.CORNER.boundary.buffer(.05)), .5), shapely.segmentize(LineString([(-4481.3, -341), (-4481.3, -386)]), 1.), shapely.segmentize(land.STRIP.boundary.intersection(box(-4965, -471, -4940, -461)).intersection(body), 1.)] if name == 'junqueira' else [])); tri.pop('building', None)
LOOK = dict(coping=('concrete', 4, '#aaa598'), ballast=('gravel', 2.4, '#8d857a'), cycle=('asphalt', 4, '#6d6d70'), road=('asphalt', 4, '#d4d4d4'), paving=('paving', 7.2, '#ffffff'), grass=('grass', 7.3, '#c8c4a4'), gravel=('gravel', 2.4, '#a89e8c'), yard=('yard', 16, '#a3a19a'), rough=('grass', 7.3, '#d2c69c'), bank=('bank', 4.2, '#dcdad4'))
def shade(T, c, seed, k=.10): p = T.reshape(-1, 3)[:, :2]; return (np.array(lin(c))*(1 + k*noise(p, 38., seed) + k*.7*noise(p, 9., seed + 1))[:, None]).reshape(T.shape)
CITY_TONE = np.array((1.62, 1.37, 1.13))          # the simple city's asphalt against ours, measured in one picture (25 December)
def mouths(T, C):          # where a street of the city meets our road, ours goes over to its tone in 14 m; triangles there are cut small enough to carry it
    line = shapely.from_geojson(json.dumps(json.loads((HERE/'data/city_ground.json').read_text())['mouth'])); away = lambda p: shapely.distance(line, shapely.points(p.reshape(-1, 3)[:, :2])).reshape(p.shape[:-1]); done = []
    while len(T):
        big = (shapely.distance(line, shapely.polygons(T[..., :2])) < 14) & (np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1) > 4); done.append((T[~big], C[~big])); T, C = T[big], C[big]
        j = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2).argmax(1) if len(T) else np.zeros(0, int); turn = (j[:, None] + np.arange(3)) % 3; T, C = np.take_along_axis(T, turn[..., None], 1), np.take_along_axis(C, turn[..., None], 1)          # longest side first, halved
        h, e = (T[:, 0] + T[:, 1])/2, (C[:, 0] + C[:, 1])/2; T, C = (np.concatenate([np.stack([a[:, 0], m, a[:, 2]], 1), np.stack([m, a[:, 1], a[:, 2]], 1)]) for a, m in ((T, h), (C, e)))
    T, C = (np.concatenate([d[i] for d in done]) for i in (0, 1)); w = np.clip(1 - away(T)/14, 0, 1)[..., None]; w = w*w*(3 - 2*w); return T, np.minimum(C*(1 + w*(CITY_TONE - 1)), 1)
for i, (k, T) in enumerate(tri.items()):
    f, tile, c = LOOK[k]; C = shade(T, c, i, .04 if name == 'junqueira' and k == 'road' else .10)
    if name == 'junqueira' and k == 'road': T, C = mouths(T, C)
    if name == 'junqueira' and k in ('grass', 'rough'): p = T.reshape(-1, 3)[:, :2]; w = np.clip(.5 + .5*noise(p, 17, 8) + .3*noise(p, 4.5, 9), 0, 1)[:, None]; C = np.minimum(C*(1 + w*(.75, .12, .25)).reshape(T.shape), 1)          # dry patches, the same as on Belem riverside's lawn
    S('floor_' + f).add(T, C, T[..., :2]/tile)
if len(kerb): N('kerb').add(kerb, lin('#b9b5aa'), (kerb[..., :2].sum(-1, keepdims=True)*[1, 0] + kerb[..., 2:]*[0, 1])/4)
west = HERE/'data/rocha_edge.json'          # upright faces under Rocha's edges where the neighbour lies lower: else one looks under the ground. shortcut: measured beside the simple city and Santos of r34; run skirt.py again when Alcantara goes online or a neighbour changes
if name == 'rocha' and west.exists():
    for ax, ay, bx, by, a0, a1, b0, b1 in json.loads(west.read_text()):
        A, B, C_, D = [ax, ay, a0], [bx, by, b0], [bx, by, b1], [ax, ay, a1]; l = float(np.hypot(bx - ax, by - ay))/4; uv = [(0, 0), (l, 0), (l, .15), (0, .15)]; S('wall').quad(A, B, C_, D, lin('#a8a398'), uv); S('wall').quad(D, C_, B, A, lin('#a8a398'), uv[::-1])          # seen from both sides
# quay walls down into the water, and the dry docks
walls = []
HIDE = json.loads((HERE/'data/hide.json').read_text())[name]          # single triangles of the simple city, see hide.py
SWING = np.array([(-2241.2, -566.8), (-2262.2, -631.)]); swing = LineString(SWING).buffer(2.3, cap_style='flat') if name == 'rocha' else Polygon()          # swing bridge over the mouth of the dock: OpenStreetMap 46473013
def both(P, z0=-1., z1=2.2):
    P = np.asarray(P, float)[:, :2]; h = H(*P.T)
    for i in range(len(P) - 1): a, b = P[i], P[i + 1]; lo, hi = float(min(h[i], h[i + 1])) + z0, float(max(h[i], h[i + 1])) + z1; walls.append([*a, *b, lo, hi]); walls.append([*b, *a, lo, hi])
stone = lambda P, foot: kit.sweep(S('wall'), P, [(0, 0), (-.05, -.35), (-.02, -.4), (.05, foot)], H, lin('#8b8679'), 4)
inner = O.buffer(-.05); wet = COAST.intersection(inner.union(O.buffer(.3).intersection(land.outline('alcantara').buffer(.3)).difference(land.outline('alcantara').buffer(-.05))) if name == 'rocha' else inner).difference(bankbox)          # rocha also makes the wall where the common line runs along the quay edge
for q in kit.lines(wet):
    P = kit.cut(q, 14); kit.sweep(S('wall'), P, [(.05, -5.2), (-.02, -.42), (-.06, -.36), (0, 0)], H, lin('#8b8679'), 4)
for q in kit.lines(COAST.buffer(3.4 if name == 'junqueira' else .4, join_style='mitre').boundary.intersection(LAND).intersection(inner).difference(swing.buffer(-.1))): both(kit.cut(q.simplify(.05), 60))
for q in DRY:
    r = shapely.geometry.polygon.orient(q.simplify(.2), -1); kit.sweep(S('wall'), np.array(r.exterior.coords), [(0, -5.6), (0, 0)], H, lin('#8b8679'), 4); both(np.array(q.buffer(.75, join_style='mitre').simplify(.2).exterior.coords))
    for t in shapely.constrained_delaunay_triangles(r).geoms: c = np.array(t.exterior.coords)[:3, :2]; c = c if (c[1, 0] - c[0, 0])*(c[2, 1] - c[0, 1]) - (c[1, 1] - c[0, 1])*(c[2, 0] - c[0, 0]) > 0 else c[::-1]; S('wall').add([np.c_[c, [-11.6]*3]], lin('#4a4a44'), c[None]/4)
# railway
def laid(l):          # points of a siding: every 22 m, and wherever the ground between two of them bends away more than 3 cm
    s = [l.project(Point(p)) for p in kit.cut(l, 22)]; s = [0., *s[1:-1], l.length]; z = lambda v: H(*np.array([l.interpolate(k).coords[0][:2] for k in v]).T)
    while True:
        m = [(a + b)/2 for a, b in zip(s, s[1:])]; h = z(s); add = [c for c, a, b, d, e in zip(m, h, h[1:], z(m), np.diff(s)) if e > 3 and abs(d - (a + b)/2) > .03]
        if not add: return np.array([l.interpolate(k).coords[0][:2] for k in s])
        s = sorted(s + add)
for i, r in enumerate(land.RAILS[4:]):          # yards and sidings
    for q in kit.lines(land.line(r).intersection(inner)): kit.rails(S('floor_track'), N('iron'), laid(q.simplify(.03)), H, i % 4)
no_mast = unary_union([Point(p).buffer(6) for p in CROSS] + [LineString([p[:2] for p in c]).buffer(w/2 + 1) for c, w in [*decks.ROADS['alcantara'], (decks.FOOT, 3.)]] + [Polygon(W[k]['pts']).buffer(1) for k in (98431022, 98431026)] + [g.buffer(1) for g in d['blocks'].values()] + [Point(-4161, y).buffer(3) for y in (-423.5, -438.6)])
rail, fine = land.track.railway(O, clear=no_mast, fine=False), land.track.railway(O, clear=no_mast)          # both running tracks, wires and masts: shared by all river places (vehicles)
S('floor_track').add(*rail['bed'].get()); N('iron').add(*rail['iron'].get()); N('wires').add(*fine['wires'].get()); copies_near = [('wire_masts', fine['mast'], fine['masts'])]
def south():          # fence between railway and walk; wider round the platforms of Alcantara-Mar
    s = np.arange(0, NORTH.length, 6.); o = NORTH if NORTH.coords[0][0] < NORTH.coords[-1][0] else NORTH.reverse(); p = np.array([o.interpolate(v).coords[0] for v in s])[:, :2]; _, t, n, _ = kit.frames(p); w = np.interp(p[:, 0], [-3375, -3355, -3085, -3065], [7.1, 12.2, 12.2, 7.1]); return LineString(p - n*w[:, None]).simplify(.04)
gaps = unary_union([Point(p).buffer(5.5) for p in CROSS])
FENCES = [south(), LineString(land.BARRIER).parallel_offset(.25, 'right')]
SLIT = [[-3386.5, -291.8], [-3380.7, -285.8], [-3382.5, -284.], [-3388.3, -290.]] if name == 'alcantara' else []
PATCH = json.loads((HERE/'data/patch.json').read_text()) if name == 'alcantara' else []          # hide.py
for p in PATCH: S('floor_paving').add(p['triangles'], lin(LOOK['paving'][2]))
if name == 'junqueira':          # the docks' paving begins up to 22 cm behind our common line at the foot of the bridge: a strip just under it closes the slit
    A, B = np.array((-3815.12, -567.56)), np.array((-3802.38, -572.69)); u = (B - A)/np.hypot(*(B - A)); n = np.array((-u[1], u[0]))
    for k, col, s0, s1, w, z_ in (('floor_concrete', LOOK['coping'][2], 9.8, 13.6, .35, -6.97), ('floor_grass', LOOK['rough'][2], -.1, 1., .2, -6.85)): S(k).quad(*[[*(A + u*s + n*e), z_] for s, e in ((s0, -.03), (s1, -.03), (s1, w), (s0, w))], lin(col))
    S('floor_concrete').quad(*[[*q, -6.97] for q in ((-3802.6, -572.72), (-3800.3, -572.82), (-3800.3, -572.2), (-3802.6, -572.2))], lin(LOOK['coping'][2]))
if SLIT: S('floor_asphalt').quad(*[[*q, -6.38] for q in SLIT], lin(LOOK['road'][2])); STRIP = [[-3394.0, -293.2], [-3391.5, -291.9], [-3387.8, -291.6], [-3387.8, -291.4], [-3392.6, -291.75]]; [S('floor_asphalt').add([[[*STRIP[k], -6.385] for k in f]], lin(LOOK['road'][2])) for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4))]          # under the viaduct the simple city's street has a slit along our outline; a little lower than both sides
for f in FENCES:
    for q in kit.lines(f.intersection(inner).difference(gaps)): P = kit.cut(q.simplify(.05), 20); kit.fence(S('fence'), P, H, 1.45 if name == 'junqueira' else 1.9); both(kit.cut(q.simplify(.15), 60))
for c in CROSS:          # plates between the rails of a level crossing
    if O.contains(Point(c)):
        s = NORTH.project(Point(c)); q = substring(NORTH, s - 3.6, s + 3.6); q = q if q.coords[0][0] < q.coords[-1][0] else q.reverse(); kit.sweep(S('floor_concrete'), kit.cut(q, 3.6), [(-6.4, 0), (-5.6, .2), (1.9, .2), (2.7, 0)], H, lin('#77756f'), 4)
if name == 'alcantara':          # both platforms of the railway station, 0.95 m over the rails, with light roofs; seen only, the way to them (underpass) is on the later list
    f = port.Frame(S, N('bars'), (0, 0), 0, -6.05); steel = lin('#5f6b70')
    for i in (98431022, 98431026):
        q = Polygon(W[i]['pts']).buffer(0).difference(unary_union([land.line(r).buffer(1.62) for r in land.RAILS])); q = max(getattr(q, 'geoms', [q]), key=lambda g: g.area).simplify(.2); f.prism(np.array(q.exterior.coords), -.9, .95, lin('#a9a69c'), 'plaster'); f.prism(np.array(q.buffer(.02).simplify(.05).exterior.coords), .86, .965, lin('#c9c6bb'), 'stone')
        r = np.array(q.minimum_rotated_rectangle.exterior.coords)[:4]; e = max(((r[j], r[(j + 1) % 4]) for j in range(4)), key=lambda s: np.hypot(*(s[1] - s[0]))); u = (e[1] - e[0])/np.hypot(*(e[1] - e[0])); m = np.array(q.representative_point().coords[0]); S('plaster').box([*m, -1.75], u, (42, 3.4, .22), lin('#d5d7d4'))
        for k in np.arange(-18, 19, 7.2): S('stone').box([*(m + u*k), -5.1], u, (.18, .18, 3.4), steel)
# plain houses
houses = []
for j, (i, g) in enumerate(d['blocks'].items()):
    if i in land.OWN: continue
    h, r = land.levels(name, g)
    kit.house(S('brick' if i in BRICK else 'plaster'), S('band_glass' if i == 155614383 else 'tall_glass' if i in SHED else 'glass'), S('roof'), S('box' if i in SHED else 'door'), list(g.exterior.coords), h, r, '#cba89c' if i in BRICK else WALL[i % len(WALL)], '#a5532f' if i in (155614414, 155614377) else '#8f8b83' if i in SHED else '#aaa69c', i in SHED, half=1.55 if i == 155614383 else .7, crown=S('tall_glass') if i == 155614383 else None, near=N, tile=1.44 if i in BRICK else 4., trim=BRICK.get(i), gable=i in (155614414,))
    houses.append(dict(id=i, kind='shed' if i in SHED else 'office', ring=[[round(x, 2), round(y, 2)] for x, y in shapely.geometry.polygon.orient(g).exterior.coords[:-1]], ground=round(h, 2), eaves=round(r, 2), wall='#a5472f' if i in BRICK else WALL[i % len(WALL)]))
    P = np.array(shapely.geometry.polygon.orient(g.simplify(.3), -1).exterior.coords)[:, :2]; walls += [[*a, *b, h - 1, r] for a, b in zip(P, P[1:])]
for make in dict(alcantara=(port.gare_alcantara, port.museum), rocha=(port.gare_rocha,)).get(name, ()):
    for r in make(S, N('bars')): walls += [[*b, *a, float(H(*a)[0]) - 1, float(H(*a)[0]) + 6] for a, b in zip(r, r[1:])]
if name == 'alcantara': port.museum_near(N('stone'), N('bars'))
# the two stone figures at the museum door (parts/statues, riverside-714), each on a block in the outer opening, near only
figures = []
if name == 'alcantara':
    turn = np.radians(port.TURN); u, v = np.array([np.cos(turn), np.sin(turn)]), np.array([-np.sin(turn), np.cos(turn)])
    for y, who in ((-3.68, 'shawl'), (3.68, 'fisher')):          # from the front the left one is the woman
        q = np.array((-2951., -308.)) + 64.85*u + y*v; g = float(H(*q)[0]); d_ = np.load(HERE.parent/f'statues/cache/standing_{who}.npz'); V = d_['v']; T = np.c_[q + V[:, :1]*u + V[:, 1:2]*v, V[:, 2] + g + .65]; F_ = d_['f']; figures.append((T[F_], d_['col'][F_]))
        N('stone').box([*q, g - .3], u, (.84, 1.06, .95), lin('#cfc9ba')); c = np.array([q + i*.42*u + j*.53*v for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))]); walls += [[*a, *e, g - 1, g + 3] for a, e in zip(c, c[1:])]; print('figure', who, q.round(2), round(g, 2))
copies = []
if name in port.CRANES:
    YARDS = dict(alcantara=[(-3480, -622), (-3150, -628), (-2700, -664), (-2695, -790), (-3480, -790)], rocha=[(-2695, -664), (-2480, -664), (-2480, -790), (-2695, -790)])
    walls += port.containers(S('box'), name, Polygon(YARDS[name]).intersection(L.buffer(-1)).difference(unary_union(list(d['blocks'].values())).buffer(3))); T = np.degrees(port.A) + 180
    copies = [('cranes', port.crane(), [[x, y, float(H(x, y)[0]), np.radians(T), k] for x, y, k in port.CRANES[name]]), ('yard_cranes', port.yard_crane(), [[x, y, float(H(x, y)[0]), port.A, 1.] for x, y in port.YARD[name]]), ('light_masts', port.light_mast(), [[x, y, float(H(x, y)[0]), 0., 1.] for x, y in port.MASTS[name]])]
    for x, y, k in port.CRANES[name]:
        for i in (-8.6, 8.6):
            for j in (-9, 9): c = np.array([x, y]) + port.U*i*k + port.V*j*k; q = np.array(box(*(c - 1.6), *(c + 1.6)).exterior.coords); walls += [[*b, *a, -7.5, -3] for a, b in zip(q[::-1], q[::-1][1:])][::-1]
more_walls, floors = decks.build(name, S, N, H, O); walls += more_walls; floors += [[[round(v, 2) for v in p] for p in g.exterior.coords[:-1]] for g in land.strips(name)]; floors += [[[round(v, 2) for v in p] for p in swing.exterior.coords[:-1]]] if name == 'rocha' else []; over = unary_union([Polygon(f).buffer(2) for f in floors] or [Polygon()])
# trees where the laser has them (cache/tops_*.json from tops.py: x, y, height)
TREES = {'olive': 5.55, 'young': 6.28, 'nettle': 9.12, 'jacaranda': 9.63, 'plane': 16.2, 'pine': 13.4}; rnd = np.random.default_rng(8); trees = {k: [] for k in TREES}; near_built = unary_union([g.buffer(2.5) for g in d['blocks'].values()] + [NORTH.buffer(8.5), COAST.buffer(3.5 if name == 'junqueira' else 1.5), *[LineString([w[:2], w[2:4]]).buffer(1.) for w in walls]]); shapely.prepare(near_built); roads = d['zones']['road'].union(d['zones']['cycle']).buffer(-1.2); shapely.prepare(roads); last = []
KIND = json.loads((HERE/'data/tree_kinds_junqueira.json').read_text()) if name == 'junqueira' else {}          # trees_lamps made the small ones after these kinds: they stay when a tree more or less falls away
for x, y, h in json.loads((HERE/f'cache/tops_{name}.json').read_text()):
    p = Point(x, y)
    if h < 2.6 or h > 15 or not L.contains(p) or near_built.intersects(p) or roads.contains(p) or over.contains(p) or any((x - a)**2 + (y - b)**2 < 9 for a, b in last): continue
    k = rnd.choice(['olive', 'young', 'nettle'], p=[.5, .3, .2]) if h < 6.5 else rnd.choice(['nettle', 'jacaranda', 'pine'], p=[.55, .15, .3]) if h < 10.5 else rnd.choice(['plane', 'pine'], p=[.6, .4]); k = KIND.get(f'{x:g},{y:g}', k); last.append((x, y)); trees[k].append([x, y, round(float(H(x, y)[0]) + .02, 2), round(rnd.uniform(0, 360)), round(h*1.08/TREES[k], 2), h])
if name == 'junqueira':          # street beside the Cordoaria, laser of 25 December (cache/g4/corner_laser.npz): big trees on the strip between the two roadways, two small ones at the avenue; stem x, y, height
    for i, (x, y, h) in enumerate(((-4546., -352., 14.5), (-4546.8, -361.5, 15.), (-4547.8, -370.5, 11.5), (-4549.3, -389.5, 7.4), (-4525.5, -403., 5.2), (-4524.5, -408.8, 5.6))): k = 'plane' if h > 10 else 'nettle'; trees[k].append([x, y, 0., 77*i, round(h*1.08/TREES[k], 2), h])
# the floor as drawn: its triangles are up to 24 m long and H() lies up to half a metre off it, so trees, lamps and benches stand on this
drawn = np.concatenate([v.get()[0] for k, v in soup.items() if k.startswith('floor_')]); near_ = shapely.STRtree(shapely.polygons(drawn[..., :2]))
def level(p): return max([float(np.linalg.solve(np.c_[t[:, :2], np.ones(3)], t[:, 2]) @ [*p, 1]) for t in drawn[near_.query(Point(p), 'intersects')] if abs(np.linalg.det(np.c_[t[:, :2], np.ones(3)])) > .02] or [float(H(*p)[0])])
trees = {k: [[*t[:2], round(level(t[:2]) - .03, 2), *t[3:]] for t in v] for k, v in trees.items() if v}; (OUT/'data/trees.json').write_text(json.dumps(trees))
# bank: loose rocks at the water, near only; white line of the road, lamps
def rock(seed):
    r = np.random.default_rng(seed); g = (1 + 5**.5)/2; v = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], float); f = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    v /= np.linalg.norm(v, axis=1)[:, None]; T = v[f]; m = [(T[:, i] + T[:, (i + 1) % 3])/2 for i in range(3)]; T = np.concatenate([np.stack([T[:, 0], m[0], m[2]], 1), np.stack([T[:, 1], m[1], m[0]], 1), np.stack([T[:, 2], m[2], m[1]], 1), np.stack(m, 1)]); T /= np.linalg.norm(T, axis=2)[..., None]; n = r.normal(size=(9, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; k = np.min(r.uniform(.62, .95, 9)/np.maximum(T @ n.T, .05), -1)          # a ball cut by nine planes
    return T*np.minimum(k, 1.12)[..., None]*np.array([.62, .48, .36])
if name == 'junqueira':
    b = COAST.intersection(box(BANK[0] - 60, -700, BANK[1], -300)).intersection(O); P = kit.cut(b, 1.); p, t_, n, s = kit.frames(P); r = np.random.default_rng(6); k = 3200; i = r.integers(0, len(p), k); o = r.triangular(-5.6, -3.4, -2.5, k);          # photos 1155, 1191: dark lumps of 30 to 50 cm in the shallow water, the slope above is bare
    q = p[i] + n[i]*o[:, None] + t_[i]*r.uniform(-.6, .6, k)[:, None]; ok = shapely.contains_xy(O, *q.T); q = q[ok]; z = np.maximum(bank(*q.T) + .05, -10 - r.uniform(0, .1, len(q)))          # those further out stand on others under the water
    for v in range(5):
        a = Soup(); T = rock(v); c = np.array(lin('#3f3b35'))*(.8, 1., 1.25, .92, 1.1)[v]; a.add(T, c*(1 + .28*T[..., 2:]/.36)); m = np.arange(len(q)) % 5 == v; copies_near.append(('rocks', a, np.c_[q[m], z[m], r.uniform(0, 6.28, m.sum()), np.where(r.random(m.sum()) < .05, .9, r.uniform(.25, .6, m.sum()))]))
    for off in (11.75, 16.6):
        for q in kit.lines(COAST.buffer(off, join_style='mitre').boundary.intersection(LAND).intersection(d['zones']['road'])): kit.sweep(N('paint'), kit.cut(q.simplify(.05), 14), [(-.06, .012), (.06, .012)], H, lin('#c9c9c4'))
    # lanes of both avenues beside the railway (photo 969): a thin line at the fence, then a broken one every 3.3 m as long as a whole lane is left before the kerb
    o = NORTH if NORTH.coords[0][0] < NORTH.coords[-1][0] else NORTH.reverse(); way = d['zones']['road'].difference(COAST.buffer(18)).difference(land.CORNER); shapely.prepare(way); count = 0
    for sign, first in ((1, 5.7), (-1, 7.6)):
        for k in range(5):
            for a in np.arange(0, o.length - 7, 12. if k else 6.):
                P = np.array([o.interpolate(v).coords[0][:2] for v in np.arange(a, a + (4.1 if k else 6.1), 2.)]); _, _, n, _ = kit.frames(P); Q = P + sign*n*(first + 3.3*k); far_ = P + sign*n*(first + 3.3*k + (2.9 if k else 1.))
                if len(Q) > 1 and all(way.contains(LineString(v)) for v in (Q, far_)): kit.sweep(N('paint'), Q, [(-.06, .014), (.06, .014)], lambda x, y: np.array([level(p) for p in np.c_[np.atleast_1d(x), np.atleast_1d(y)]]), lin('#c9c9c4')); count += 1
    print('lane marks', count)
    # street beside the Cordoaria (photos cordoaria-016, 026): a broken line in the middle of each carriageway, and grey posts on the pavement along the wall
    post, posts, e = Soup(), [], np.array(((-.06, -.06), (-.06, .06), (.06, .06), (.06, -.06))); post.rod([0, 0, -.1], [0, 0, .86], .05, lin('#6b6e70'), 8, .05); post.rod([0, 0, .86], [0, 0, .88], .05, lin('#8a8d8e'), 8, .02)
    def lanes_at(y): return sorted((g.bounds[0], g.bounds[2]) for g in kit.lines(LineString([(-4562, y), (-4533, y)]).intersection(d['zones']['road'])) if 6 < g.length < 9)
    for y in np.arange(-397, -345, 7.):
        for (a0, a1), (b0, b1) in zip(lanes_at(y), lanes_at(y + 3)): kit.sweep(N('paint'), np.array([((a0 + a1)/2, y), ((b0 + b1)/2, y + 3)]), [(-.06, .014), (.06, .014)], lambda x, y: np.array([level(p) for p in np.c_[np.atleast_1d(x), np.atleast_1d(y)]]), lin('#c9c9c4'))
    for y in np.arange(-394, -341, 2.2):
        p = np.array((lanes_at(y)[0][0] - .4, y))
        if d['zones']['paving'].buffer(-.1).contains(Point(p)): posts.append([*p, level(p), 0., 1.]); walls += [[*(p + e[i]), *(p + e[(i + 1) % 4]), posts[-1][2] - .5, posts[-1][2] + .9] for i in range(4)]
    copies.append(('posts', post, posts)); print('posts beside the Cordoaria', len(posts))
    zlevel = lambda x, y: np.array([level(p) for p in np.c_[np.atleast_1d(x), np.atleast_1d(y)]]); road = d['zones']['road']; near_street = land.CORNER.intersection(box(-4562, -404, -4528, -340.2))
    for q in kit.lines(road.buffer(.12).boundary.intersection(near_street).intersection(d['zones']['paving'])):          # pale kerb stones (photo 026)
        if q.length > 1: kit.sweep(N('stone'), kit.cut(q.simplify(.02), 6), [(-.12, .012), (.12, .012)], zlevel, lin('#d8d3c6'))
    for t in trees['plane'] + trees['nettle']:          # earth round the stems on the strip
        if land.CORNER.contains(Point(t[:2])) and d['zones']['paving'].contains(Point(t[:2])):
            r = np.c_[np.cos(np.arange(8)*np.pi/4), np.sin(np.arange(8)*np.pi/4)]*.95 + t[:2]; z = level(t[:2]) + .015; S('floor_gravel').add([[[*t[:2], z], [*r[i], z], [*r[(i + 1) % 8], z]] for i in range(8)], lin('#6d5c48'), None)
    W0, W1 = np.array((-4481.5, -386.)), np.array((-4481.5, -341.)); zs = [level(W0), level(W1)]; c = lin('#d9d5ca')          # low white wall behind the plot (laser: 1 m high at x -4482; photo 043)
    f = lambda e, k, h: [(W0, W1)[k][0] + e, (W0, W1)[k][1], zs[k] + h]
    for a, b in (((-.13, -.2), (-.13, 1.1)), ((-.13, 1.1), (.13, 1.1)), ((.13, 1.1), (.13, -.2))): S('wall').quad(f(a[0], 1, a[1]), f(a[0], 0, a[1]), f(b[0], 0, b[1]), f(b[0], 1, b[1]), c, [(0, 0), (11, 0), (11, .3), (0, .3)])
    for k, s in ((0, -1), (1, 1)): p = [f(-.13, k, -.2), f(.13, k, -.2), f(.13, k, 1.1), f(-.13, k, 1.1)]; S('wall').quad(*(p if s < 0 else p[::-1]), c, [(0, 0), (.1, 0), (.1, .3), (0, .3)])
    walls += [[*W0, *W1, min(zs) - .5, max(zs) + 1.2], [*W1, *W0, min(zs) - .5, max(zs) + 1.2]]
    side_lamps = [[p[0], p[1], level(p), np.pi/2, .9] for y in (-393., -367., -342.) for p in [(lanes_at(y)[-1][1] + .8, y)]]
    lamp = Soup(); c = lin('#7d8486'); lamp.rod([0, 0, -.2], [0, 0, 9.2], .1, c, 6, .06)
    for e in (-1, 1): lamp.rod([0, 0, 9.1], [0, e*1.5, 9.35], .035, c, 4); lamp.box([0, e*1.75, 9.3], [0, 1], (.75, .26, .1), c)
    l = COAST.buffer(17.6, join_style='mitre').boundary.intersection(LAND).intersection(inner); l = max(kit.lines(l), key=lambda g: g.length); at = [[*l.interpolate(k).coords[0], *H(*l.interpolate(k).xy), -.0884, 1.] for k in np.arange(12, l.length, 36)]; at += side_lamps; copies.append(('lamps', lamp, at)); walls += [[*(np.array(a[:2]) + e), *(np.array(a[:2]) + f), a[2] - 1, a[2] + 3] for a in at for e, f in (((-.15, -.15), (-.15, .15)), ((-.15, .15), (.15, .15)), ((.15, .15), (.15, -.15)), ((.15, -.15), (-.15, -.15)))]
    # benches and bins on the lawn beside the road, looking at the river (photo 1145), and concrete blocks on the pale strip, two of them painted (photo 1072, without its writing)
    def prop(kind):          # one model of parts/props/promenade.glb: triangles and their colours
        b = (HERE.parent/'props/promenade.glb').read_bytes(); n = int.from_bytes(b[12:16], 'little'); J = json.loads(b[20:20 + n]); p, = J['meshes'][next(q['mesh'] for q in J['nodes'] if q['name'] == kind)]['primitives']
        def get(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; assert not v.get('byteStride'); t = np.dtype({5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]); w = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; q = np.frombuffer(b, t, a['count']*w, 28 + n + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w); return q/np.iinfo(t).max if a.get('normalized') else q
        i = get(p['indices']).ravel(); V = get(p['attributes']['POSITION'])[i]; return np.c_[V[:, 0], -V[:, 2], V[:, 1]].reshape(-1, 3, 3), get(p['attributes']['COLOR_0'])[i, :3].reshape(-1, 3, 3).mean(1)
    for a in at: a[2] = level(a[:2]) - .03
    # the row of small trees comes ready made from trees_lamps: the same file, every tree set to our height -> trees.glb
    b = bytearray((HERE.parent/'trees_lamps/trees_junqueira.glb').read_bytes()); n = int.from_bytes(b[12:16], 'little'); J = json.loads(b[20:20 + n]); foot = np.array([t[:3] for k in ('olive', 'young') for t in trees[k]]); moved = 0
    for q in J['nodes']:
        a = J['accessors'][q['extensions']['EXT_mesh_gpu_instancing']['attributes']['TRANSLATION']]; v = J['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and not v.get('byteStride'); P = np.frombuffer(b, '<f4', a['count']*3, 28 + n + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3)          # x, height, -y; a view into b
        e = np.hypot(foot[:, :1] - P[:, 0], foot[:, 1:2] + P[:, 2]); off = e.min(0) > .1; P[:, 1] = np.where(off, -60, foot[e.argmin(0), 2]); moved += len(P); off.any() and print('   on the road now, sunk out of sight:', q['name'], P[off][:, ::2].round().tolist())
        if 'min' in a: a['min'], a['max'] = P.min(0).tolist(), P.max(0).tolist()
    h = json.dumps(J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); rest = bytes(b[20 + n:]); (OUT/'trees.glb').write_bytes(b'glTF' + b''.join(int(k).to_bytes(4, 'little') for k in (2, 20 + len(h) + len(rest), len(h))) + b'JSON' + h + rest); print('small trees set down', moved)
    def stand(T, C, p, a, half): c, s = np.cos(a), np.sin(a); z = min(level(p + k*half*np.array((c, s))) for k in (-1, 0, 1)) - .01; N('stone').add(T @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1))) + (*p, z), C); e = np.array((c, s))*half; walls.append([*(p - e), *(p + e), z - .5, z + .9]); walls.append([*(p + e), *(p - e), z - .5, z + .9])
    def row(off, first, step): g = max(kit.lines(COAST.buffer(off, join_style='mitre').boundary.intersection(LAND).intersection(inner)), key=lambda g: g.length); return [(np.array(g.interpolate(k).coords[0]), np.arctan2(*(lambda t: (t[1], t[0]))(np.subtract(g.interpolate(k + .1).coords[0], g.interpolate(k).coords[0])))) for k in np.arange(first, g.length - 5, step)]
    out = unary_union([Point(t[:2]).buffer(1.8) for v in trees.values() for t in v] + [Point(a[:2]).buffer(1.5) for a in at] + [over]); lawn = d['zones']['grass'].union(d['zones']['rough']).buffer(-.6); river = lambda p: np.subtract(COAST.interpolate(COAST.project(Point(p))).coords[0], p); count = {}
    for i, (p, _) in enumerate(row(20.4, 20, 21)):
        kind = 'bin' if i % 4 == 2 else 'bench'
        if lawn.contains(Point(p)) and not out.intersects(Point(p).buffer(.9)): v = river(p); stand(*prop(kind), p, np.arctan2(v[0], -v[1]), .95 if kind == 'bench' else .28); count[kind] = count.get(kind, 0) + 1
    side_ = [(-.3, 0), (.3, 0), (.3, .12), (.14, .36), (.09, .8), (-.09, .8), (-.14, .36), (-.3, .12)]          # section of a road barrier
    for i, (p, a) in enumerate(row(5.6, 55, 90)):
        A, B = [np.array([(x, y, z) for y, z in side_]) for x in (-1.1, 1.1)]; n = len(side_); T = [t for j in range(n) for t in ((A[j], B[(j + 1) % n], B[j]), (A[j], A[(j + 1) % n], B[(j + 1) % n]))] + [t for j in range(1, n - 1) for t in ((A[0], A[j + 1], A[j]), (B[0], B[j], B[j + 1]))]
        T = np.array(T); back = np.einsum('ij,ij->i', np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), T.mean(1) - (0, 0, .3)) < 0; T[back] = T[back][:, ::-1]; stand(T, lin({3: '#5fb3bd', 8: '#c9a34e'}.get(i, '#a9a69c')), p, a, 1.1); count['block'] = count.get('block', 0) + 1
    print('on the promenade', count)
if name == 'rocha': walls += decks.swing(S, N, H, SWING)
# places for the orders to the specialists (ORDERS.md): [x, y, z, heading in radians]
def spots(lines, step, clear=None, apart=0):
    out = []
    for q in lines:
        for k in np.arange(step/2, q.length, step):
            p, e = q.interpolate(k), q.interpolate(k + .1)
            if (clear is None or not clear.contains(p)) and all(np.hypot(p.x - o[0], p.y - o[1]) > apart for o in out): out.append([round(float(v), 2) for v in (p.x, p.y, float(H(p.x, p.y)[0]), np.arctan2(e.y - p.y, e.x - p.x))])
    return out
quays = [g for q in kit.lines(COAST.buffer(.85, join_style='mitre').boundary.intersection(LAND).intersection(inner)) for g in [q] if name != 'junqueira']
streets = [g for i, w in W.items() if land.ROAD.get(w['tags'].get('highway'), 0) >= 6 and not w['tags'].get('bridge') and len(w['pts']) > 1 for g in kit.lines(LineString(w['pts']).offset_curve(-land.ROAD[w['tags']['highway']]/2 - .9).intersection(inner))]
no_lamp = unary_union([d['zones'][k] for k in ('building', 'ballast', 'road', 'cycle')] + DRY).buffer(.3).union(unary_union([Polygon(f) for f in floors] or [Polygon()]))
places = {'bollards': spots(quays, 20), 'street_lamps': spots(streets if name != 'junqueira' else [], 35, no_lamp, 28)}; (OUT/'data/order_spots.json').write_text(json.dumps(places)); print({k: len(v) for k, v in places.items()}, 'places for the orders')
for k, v in soup.items():          # a floor that shows downwards is invisible in the walk
    if k.startswith('floor_'): T = v.get()[0]; bad = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] < -1e-3; assert not bad.any(), (k, int(bad.sum()), T[bad][0].round(1).tolist())
# files
MAT = dict(wall=('concrete', .9), kerb=('concrete', .9), fence=('fence', .6), iron=(None, .55), plaster=('plaster', .92), brick=('brick', .9), glass=(None, .18), tall_glass=(None, .18), band_glass=(None, .18), roof=(None, .9), door=(None, .6), stone=(None, .85), bars=(None, .6), paint=(None, .7), box=('ribs', .6), wires=(None, .7), steel=(None, .55))
def write(soup, copies, path, figures=()):
    G = Glb()
    for k, v in soup.items():
        if not v.n: continue
        tex, rough = (None, .9) if k == 'floor_hidden' else (k[6:], .93) if k.startswith('floor_') else MAT[k]; T, C, U = v.get(); G.mesh(k, T, C, G.material('riv_' + k, rough, tex, metal=.5 if k == 'iron' else 0, veil=k == 'fence'), U if tex else None)
    for k, v, at in copies:
        if len(at): T, C, U = v.get(); rock_ = k == 'rocks'; G.mesh(k, T, C, G.material('riv_rock', .95, 'concrete') if rock_ else G.material('riv_steel', .55), T[..., :2]*.8 + T[..., 2:]*.5 if rock_ else None, smooth=.7*rock_, at=at)
    if figures: G.mesh('figures', *(np.concatenate(x) for x in zip(*figures)), G.material('riv_figures', .88), smooth=True)
    G.save(path)
write(soup, copies, OUT/'floor.glb'); write(more, copies_near, OUT/'part.glb', figures)
(OUT/'data/footprints.json').write_text(json.dumps(houses)); (OUT/'data/walk.json').write_text(json.dumps([[round(float(x), 2) for x in w] for w in walls], separators=(',', ':')))
ring = [[round(x, 2), round(y, 2)] for x, y in O.exterior.coords[:-1]]
# our height along the north line, every metre, 2 cm inside: for the places beyond the railway (arte_antiga, congressos). Taken from the floor that is drawn
e = O.exterior; p = np.array([e.interpolate(k).coords[0] for k in np.arange(0, e.length, 1.)]); p = p[shapely.distance(NORTH, shapely.points(p)) < 45]; p = p[p[:, 1] > np.array([NORTH.interpolate(NORTH.project(Point(q))).y for q in p])]
F = np.concatenate([v.get()[0] for k, v in soup.items() if k.startswith('floor_')]); tree = shapely.STRtree(shapely.polygons(F[..., :2])); edge = []
for q in p:
    i = tree.query(Point(q), 'dwithin', .03); z = [float(np.linalg.solve(np.c_[t[:, :2], np.ones(3)], t[:, 2]) @ [*q, 1]) for t in F[i] if abs(np.linalg.det(np.c_[t[:, :2], np.ones(3)])) > .02]; z = [v for v in z if v < -2]
    if z: edge.append([round(float(q[0]), 2), round(float(q[1]), 2), round(max(z), 3)])
(OUT/'data/edge_north.json').write_text(json.dumps(edge)); print(len(edge), 'of', len(p), 'metres of the north line with a height')
MORE = dict(junqueira=['junqueira/trees', 'ground/pale', 'ground/kerb', 'ground/asphalt', 'ground/paint'], alcantara=['ground/worn', 'ground/paint', 'ground/pale', 'ground/kerb', 'props/quay_alcantara'], rocha=['ground/paint', 'ground/rail', 'props/quay_rocha'])          # files: every model near.js loads, for the public version (publish/)
(OUT/'place.json').write_text(json.dumps({'name': land.NAMES[name], 'add': 'add' + name.title(), 'outline': ring, 'hide': HIDE, 'marks': True, 'files': [f'{name}/floor', 'cais_do_sodre/trees_far', *MORE[name], f'{name}/part', 'cais_do_sodre/trees_near'], 'noCars': [[[round(x, 2), round(y, 2)] for x, y in land.plan(name).exterior.coords[:-1]]], **({'floors': floors + ([SLIT, STRIP] if SLIT else []) + [p['edge'] for p in PATCH]} if floors else {})}, ensure_ascii=False))
print({k: len(v) for k, v in trees.items()}, 'trees over 7 m:', sum(t[5] >= 7 for v in trees.values() for t in v), len(walls), 'walls;', {k: v.n for k, v in soup.items()}, {k: v.n*len(a) for k, v, a in copies})
