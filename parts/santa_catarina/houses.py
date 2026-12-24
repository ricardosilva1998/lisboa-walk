# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""House fronts for parts/chiado/rows.js and plain bodies behind them: data/houses.json, data/bodies.json. After ground.py.
uv run -q --with numpy --with "shapely>=2.1" --with pillow --with rasterio --with pyproj python parts/santa_catarina/houses.py; node parts/chiado/rows.check.mjs parts/santa_catarina/data/houses.json
Lines and eaves from plan.json, feet from floor.json. Colours from the photos where one shows the house, else dealt out by rows.js. A front that climbs more than 2 m is cut into pieces: every piece has its own ground floor, the window rows above run through."""
import json, math, pathlib, random, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import plan
FL = json.loads((HERE / 'data/floor.json').read_text()); T = []
for m, o in FL['mesh'].items():
    if m == 'wall': continue      # tops of garden walls
    v = np.array(o['v'], float).reshape(-1, 3) / 100 + [*FL['at'], 0]; T.append(v[np.array(o['f']).reshape(-1, 3)])
T = np.concatenate(T); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[n[:, 2] > .3 * np.linalg.norm(n, axis=1) + 1e-6]; TREE = shapely.STRtree(shapely.polygons(T[:, :, :2]))
def ground(x, y):
    z = [float(np.linalg.solve(np.vstack([t[:, :2].T, np.ones(3)]), [x, y, 1]) @ t[:, 2]) for t in T[TREE.query(Point(x, y), 'intersects')]]; return max(z) if z else None
R = {'white': 'ece8dd', 'grey': 'b9b6ad'}
LOOK = {      # colours by photo (plan.py FACTS); the others get theirs from rows.js
 'w242731077': dict(plaster='e3c069', stone='efebdf', joinery='green', rail='green', roof='parapet', balustrade=True, quoin=1, age='fresh', wear=.12, pitch=3.15, kinds=[('re', None), ('fr', 'low', 'lace')], low=True, rows=[49.9, 45.75], arch={'w242731077_0': [4, 5]}),
 'w272456332': dict(plaster='efece2', stone='e2dccd', joinery='white', roof='attic', age='fresh', wear=.1, pitch=3.6, dorm=1, kinds=[('fr', None), ('fr', 'c', 'bars'), ('re', None)], low=True, quoin=1, rows=[53.4, 48.2, 43.55], arch={'w272456332_0': [3]}),
 'w2724563329': dict(plaster='efece2', stone='e2dccd', joinery='white', roof='tile', age='fresh', wear=.15, pitch=4.2, rows=[43.7, 39.7]), 'w272465057': dict(pitch=4.6),      # both few windows: seen from afar only, the light version is full
 'w476387977': dict(plaster='8f3a2e', stone='c9bfae', joinery='green', roof='tile', age='streaks', wear=.25), 'w272456333': dict(plaster='d6b06a', joinery='green', age='streaks'),
 'w285262258': dict(plaster='ddcfae', joinery='white', roof='tile', kinds=[('fr', 'e', 'bars')]), 'w285262253': dict(plaster='d9ae62', joinery='wine', age='streaks'), 'w270896648': dict(plaster='b9c6d2', tiles=[2, '8ea4bd'], joinery='white', age='fresh'),
 'w271452806': dict(plaster='ece8dd', joinery='green'), 'w270897045': dict(plaster='e3bdac', joinery='white', dorm=1), 'w270897046': dict(plaster='d8b374', joinery='green'), 'w290237676': dict(plaster='b9c9ae', joinery='white', dorm=1),
 'w290237678': dict(plaster='bdb8ab', stone='c8c2b4', joinery='white', roof='mansard', dorm=1, age='soot', wear=.3, pitch=3.0), 'w271657387': dict(plaster='dc9f8e', joinery='white', roof='tile', dorm=1), 'w271454788': dict(plaster='e6dcc0', joinery='green', age='streaks'),
 'w272465053': dict(plaster='e8ddc4', joinery='white', age='streaks'), 'w272465054': dict(plaster='c9d3d6', tiles=[1, '9db1bd'], joinery='white'), 'w290237758': dict(plaster='d9c08a', joinery='green', age='patches', wear=.35), 'w290237759': dict(plaster='e6d9b8', joinery='wine', dorm=1),
 'w272465066': dict(plaster='dfb9a0', joinery='white'), 'w290237760': dict(plaster='e9e2d0', joinery='green', age='streaks')}
def cuts(z, L):      # where a climbing front is cut: pieces of 2 m climb at most and 3 m length at least
    k = max(1, min(int(abs(z[-1] - z[0]) / 2.0) + (abs(z[-1] - z[0]) > 2.0), int(L / 3.2))); return [round(L * i / k, 2) for i in range(k + 1)]
def pulled(p, keep, d=.35):      # walls without a front stand a little further in, the simple city's houses share the line
    m = len(p); e = np.roll(p, -1, 0) - p; n = np.stack([-e[:, 1], e[:, 0]], 1) / np.hypot(*e.T)[:, None]; off = [0 if i in keep else d for i in range(m)]; out = []
    for i in range(m): j = i - 1; M = np.array([n[j], n[i]]); out.append(p[i] + (np.linalg.solve(M, [off[j], off[i]]) if abs(np.linalg.det(M)) > .3 else n[i] * max(off[i], off[j])))
    return np.array(out)
P = plan.build(); F = json.loads((HERE / 'data/plan.json').read_text())['houses']; fronts, bodies, by = [], [], {}
YARD = 'w272465057', 56.3      # stands in the yard behind Calçada do Combro, on nobody's street, so plan.py leaves it out; seen through the gap between w272465053 and w272465054 (tools/holes.py, 24 December). Eave: far-2350
ring = list(shapely.simplify(shapely.orient_polygons(P['homes'][YARD[0]]), .15).exterior.coords); F += [dict(id=f'{YARD[0]}_{i}', a=a, b=b, top=YARD[1], length=math.dist(a, b)) for i, (a, b) in enumerate(zip(ring, ring[1:])) if math.dist(a, b) > 10 and (b[0] - a[0]) * (b[1] - a[1]) < 0]      # the two long sides; the third faces a back wall
# Verride: the palace ends at the line from its corner pilaster (photo 09) to the yard; what the map draws as one house goes on behind it nine metres lower (laser: 47 to 48.4). Its number is the palace's with a 9; feet of the walls nobody walks along: laser
PALACE, SOUTH = 'w272456332', 'w2724563329'; q = [(-781.0, -238.47), (-785.61, -243.82), (-787.01, -246.95), (-770.2, -257.56), (-767.77, -254.77), (-771.4, -252.28), (-763.98, -241.48), (-774.51, -234.86)]; low = Polygon(q)
P['homes'][SOUTH] = low; P['homes'][PALACE] = Polygon([(-777.54, -209.51), (-791.99, -231.3), q[0], q[-1], (-763.74, -218.06)])
for f in F:
    if f['id'] in (PALACE + '_2', PALACE + '_3', PALACE + '_4'): f.update(id=f['id'].replace(PALACE, SOUTH), top=47.4, **({'a': q[4]} if f['id'].endswith('_3') else {}))      # square to the next front, half a metre off the map: else the roof tool cuts a sliver there
F += [dict(id=k, a=a, b=b, top=t, length=math.dist(a, b), foot=z) for k, a, b, t, z in ((SOUTH + '_6', q[2], q[3], 47.4, 28.5), (PALACE + '_8', q[0], q[-1], 56.7, 47.6))]
(HERE / 'data/city.json').write_text(json.dumps(dict(houses=[dict(id=SOUTH[1:], ring=q)])))      # parts/roofs/make.py finds the outline here
for f in F: by.setdefault(f['id'].split('_')[0], []).append(f)
for k, own in by.items():
    look = LOOK.get(k, {}); rnd = random.Random(k); ends = [tuple(np.round(q, 1)) for f in own for q in (f['a'], f['b'])]; g = P['homes'][k]; top = own[0]['top']; area = g.area
    zs = {}
    for f in own:
        a, b = np.array(f['a']), np.array(f['b']); L = np.hypot(*(b - a)); u = (b - a) / L; o = np.array([u[1], -u[0]])
        zs[f['id']] = [f['foot']] * 25 if 'foot' in f else [next((round(z + .01, 2) for d in (.35, .15, .6, 1.) if (z := ground(*(a + (b - a) * t + o * d))) is not None), None) for t in np.linspace(.02, .98, 25)]
        z = zs[f['id']]; zs[f['id']] = [v if v is not None else next(w for w in [*z[i:], *z[::-1]] if w is not None) for i, v in enumerate(z)] if any(v is not None for v in z) else None
    good = [f for f in own if zs[f['id']] and f['length'] > 1.5]; big = max(good, key=lambda f: f['length']); hi = max(zs[big['id']]); top = max(top, hi + 3.4); room = top - .75 - hi - 3.4; up = max(0, round(room / 3.25)); storey = room / up if up else 0; rows = [top - .75 - storey * (i + 1) for i in range(up)]      # feet of the window rows, project height, from the top down
    if 'rows' in look: rows, storey = list(look['rows']), 4.; up = len(rows)
    while up and rows[-1] - storey > min(min(z) for z in zs.values() if z) + 3.: rows.append(rows[-1] - storey)
    for f in good:
        a, b, z, L = np.array(f['a']), np.array(f['b']), zs[f['id']], math.dist(f['a'], f['b']); u = (b - a) / L; c = cuts(z, L); at = lambda s: float(np.interp(s / L, np.linspace(.02, .98, 25), z)); share = lambda q: ends.count(tuple(np.round(q, 1))) > 1
        for j, (s, e) in enumerate(zip(c, c[1:])):
            w = e - s; zz = [round(at(t), 2) for t in np.linspace(s, e, max(3, min(9, int(w / 1.5) + 2)))]; lo, h = min(zz), max(zz); mine = [r for r in rows if r - .3 - (h - 1.2) > 3.0]; n = max(1, round(w / look.get('pitch', 3.1))); bays = [round((i + .5) * w / n, 2) for i in range(n)]; gap = w / n
            if mine: r0 = min(mine); base = min(max((lo + h) / 2, h - 1.2, r0 - .3 - 4.6), max(h, r0 - .3 - 3.0)); band = r0 - .3 - base
            else: base = max((lo + h) / 2, h - 1.2, top - 5.2); band = min(4.12, top - base - .5)
            kinds = look.get('kinds') or [('fr', 'c' if rnd.random() < .25 else 'e', rnd.choice(['bars', 'bars', 'lace'])), *[(('fr', 'e', 'bars') if storey > 3.1 and i < 1 else ('re', None)) for i in range(5)]]; m = sorted(mine); floors = []
            for i, r in enumerate(m): q = kinds[min(max(0, i - (len(m) - up)), len(kinds) - 1)] if len(m) - up <= i else ('re', None); tall = q[0] in ('fr', 'hb') and storey > 2.9; floors.append([round(r - base + (0 if tall else .55), 2), q[0] if tall or q[0] not in ('fr', 'hb') else 're', q[1] if tall else None, q[2] if len(q) > 2 else 'bars'])
            flat = h - lo < .055 * w + .1; door = look.get('arch', {}).get(f['id'], [rnd.randrange(n)])[0]; bare = look.get('arch', {}).get(f['id'], [door]); high = round(min(3.0, band - .7), 2); low = look.get('low') or flat and rnd.random() < .6 and band > 3.2
            if low and n > 1 and (flat or look.get('low')) and band > 3.2: floors = [[round(min(1.35, band - 2.3), 2), 're', None, 'bars', '', [y for i, y in enumerate(bays) if i not in bare]]] + floors; shops = [[bays[door], round(min(1.5, gap - .7), 2), high, 'house']]
            elif look.get('low'): shops = [[bays[door], round(min(1.5, gap - .7), 2), high, 'house']]
            else: shops = [[y, round(min(1.35 if t == 'house' else 2.0, max(1., gap - .75)), 2), high, t] for i, y in enumerate(bays) for t in ['house' if i == door or gap < 1.9 else rnd.choice(['house', 'shutter', 'shutter', 'empty', 'house', 'display'])]]
            d = dict(id=f"{f['id']}{'abcdefgh'[j] if len(c) > 2 else ''}", a=np.round(a + u * s, 2).tolist(), b=np.round(a + u * e, 2).tolist(), z=zz, top=round(top, 2), base=round(base, 2), band=round(band, 2), bays=bays, floors=floors, shops=shops, deep=round(float(min(9, max(2.5, area / L * .7), {'w2724563329_3': 3.}.get(f['id'], 9))), 1), corner=[j == 0 and share(f['a']), j == len(c) - 2 and share(f['b'])], ac=0, **{q: look[q] for q in ('plaster', 'stone', 'joinery', 'rail', 'age', 'wear', 'roof', 'tiles', 'quoin', 'balustrade') if q in look})
            if 'plaster' not in look: r_ = random.Random(k); d |= dict(plaster=r_.choice(['e6d9b8', 'e9e2d0', 'd9c08a', 'dfb9a0', 'e8e6df', 'd8cfae', 'd7a58f', 'e2cfa4']), joinery=r_.choice(['green', 'white', 'white', 'wine']), age=r_.choice(['streaks', 'patches', 'soot', 'fresh']), wear=round(r_.uniform(.15, .4), 2), roof='tile')
            if low: d['ground'] = 'plaster'
            if k == 'w242731077': d['trim'] = [None] * (len(floors) - 1) + ['hood']      # museum: a straight stone cornice over the French windows (photo 16)
            if look.get('dorm') and w > 5: d['dorm'] = list(range(0, n, 2))
            fronts.append(d)
    ring = np.array(shapely.orient_polygons(g.simplify(.03)).exterior.coords)[:-1]; lines = [LineString([f['a'], f['b']]) for f in good]; keep = [i for i in range(len(ring)) if (lambda c: any(l.distance(Point(c)) < .15 for l in lines) and np.hypot(*(ring[(i + 1) % len(ring)] - ring[i])) > .5)((ring[i] + ring[(i + 1) % len(ring)]) / 2)]
    bodies.append(dict(id=k, p=np.round(pulled(ring, keep), 2).tolist(), z=round(min(min(z) for z in zs.values() if z) - 6, 2), top=round(top - .05, 2), front=keep))
(HERE / 'data/houses.json').write_text(json.dumps(fronts, separators=(',', ':'))); (HERE / 'data/bodies.json').write_text(json.dumps(bodies, separators=(',', ':'))); ids = [f['id'] for f in fronts]; assert len(set(ids)) == len(ids)
print(len(bodies), 'houses,', len(fronts), 'fronts,', round(sum(math.dist(f['a'], f['b']) for f in fronts)), 'm, bays', sum(len(f['bays']) for f in fronts), '| band', min(f['band'] for f in fronts), max(f['band'] for f in fronts), '| left out', [f['id'] for f in F if not any(i.startswith(f['id']) for i in ids)])
