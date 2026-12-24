# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""House fronts for parts/chiado/rows.js and plain bodies behind them: data/houses.json, data/bodies.json. After ground.py.
zsh parts/sao_bento/run.sh houses; node parts/chiado/rows.check.mjs parts/sao_bento/data/houses.json
After parts/santa_catarina/houses.py. Lines from data/footprints.json (map and laser), eaves from parts/roofs/data/sao_bento_bodies.json, feet from floor.json. Colours from the photos where one shows the house (LOOK), else dealt out. A front that climbs more than 2 m is cut into pieces: every piece has its own ground floor, the window rows above run through."""
import json, math, pathlib, random, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
FL = json.loads((HERE / 'data/floor.json').read_text()); T = []
for m, o in FL['mesh'].items():
    if m != 'wall': v = np.array(o['v'], float).reshape(-1, 3) / 100 + [*FL['at'], 0]; T.append(v[np.array(o['f']).reshape(-1, 3)])
T = np.concatenate(T); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[n[:, 2] > .3 * np.linalg.norm(n, axis=1) + 1e-6]; TREE = shapely.STRtree(shapely.polygons(T[:, :, :2]))
def ground(x, y):
    z = [float(np.linalg.solve(np.vstack([t[:, :2].T, np.ones(3)]), [x, y, 1]) @ t[:, 2]) for t in T[TREE.query(Point(x, y), 'intersects')]]; return max(z) if z else None
MODERN = ('475487282', '476162236')      # the parliament's new building of 1999, made in palace.js
LOOK = {      # colours by photo (STUDY.md); the others are dealt out
 '271704587': dict(plaster='a9c3cf', stone='e6e0d2', joinery='white', roof='mansard', dorm=1, age='streaks', wear=.2, pitch=2.9, kinds=[('re', None), ('fr', 'c', 'lace'), ('fr', 'e', 'lace')]),      # 351, 354, 225
 '270742197': dict(plaster='ece8dd', stone='ddd6c6', joinery='white', roof='tile', age='streaks', wear=.2), '270742263': dict(plaster='e0c274', joinery='white', roof='tile', age='streaks'),      # 351, 354
 '476964738': dict(plaster='c9d6e0', tiles=[2, '4d74a8'], joinery='green', stone='e6e0d2', roof='tile', age='fresh', kinds=[('fr', 'e', 'lace')])}      # 299
def cuts(z, L):      # where a climbing front is cut: pieces of 2 m climb at most and 3 m length at least
    climb = np.r_[0, np.cumsum(np.abs(np.diff(z)))]; k = max(1, min(int(climb[-1] / 2) + (climb[-1] > 2), int(L / 3.2)))      # climb and fall both count
    if k == 1: return [0, round(L, 2)]
    c = np.interp(np.arange(k + 1) / k, (climb / climb[-1] * .7 + np.linspace(0, .3, len(z))), np.linspace(0, L, len(z))); c = [0, *[round(float(v), 2) for v in c[1:-1]], round(L, 2)]
    return [c[0], *[v for a, v in zip(c, c[1:-1]) if v - a >= 3 and L - v >= 3], c[-1]] if min(np.diff(c)) < 3 else c
def pulled(p, keep, d=.35):      # walls without a front stand a little further in, the simple city's houses share the line
    m = len(p); e = np.roll(p, -1, 0) - p; n = np.stack([-e[:, 1], e[:, 0]], 1) / np.hypot(*e.T)[:, None]; off = [0 if i in keep else d for i in range(m)]; out = []
    for i in range(m): j = i - 1; M = np.array([n[j], n[i]]); out.append(p[i] + (np.linalg.solve(M, [off[j], off[i]]) if abs(np.linalg.det(M)) > .3 else n[i] * max(off[i], off[j])))
    return np.array(out)
H = json.loads((HERE / 'data/footprints.json').read_text()); BASE = shapely.from_wkt((HERE / 'cache/base.wkt').read_text()); HOMES = {k: shapely.orient_polygons(Polygon(h['xy']).buffer(0).simplify(.35)) for k, h in H.items() if k not in MODERN}; fronts, bodies, by, F = [], [], {}, []
EAVES = {r['id'].removeprefix('sao_bento_'): r['z'] for r in json.loads((HERE.parent / 'roofs/data/sao_bento_bodies.json').read_text())}      # the wall ends where the roofs session's roof begins
for k, g in HOMES.items():      # a front is a side that looks on our open ground
    c = np.array(g.exterior.coords)
    for i, (a, b) in enumerate(zip(c, c[1:])):
        L = math.dist(a, b); o = np.array([b[1] - a[1], a[0] - b[0]]) / L
        if L > 1.5 and BASE.contains(Point((a + b) / 2 + o * .5)): F.append(dict(id=f'{k}_{i}', a=a.tolist(), b=b.tolist(), length=L, top=EAVES[k]))
P = dict(homes=HOMES)
for f in F: by.setdefault(f['id'].split('_')[0], []).append(f)
for k, own in by.items():
    look = LOOK.get(k, {}); rnd = random.Random(k); ends = [tuple(np.round(q, 1)) for f in own for q in (f['a'], f['b'])]; g = P['homes'][k]; top = own[0]['top']; area = g.area
    zs = {}
    for f in own:
        a, b = np.array(f['a']), np.array(f['b']); L = np.hypot(*(b - a)); u = (b - a) / L; o = np.array([u[1], -u[0]])
        zs[f['id']] = [next((round(z + .01, 2) for d in (.35, .15, .6, 1.) if (z := ground(*(a + (b - a) * t + o * d))) is not None), None) for t in np.linspace(.02, .98, 25)]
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
            shops = [q for q in shops if np.ptp([at(s + min(w, max(0, q[0] + t))) for t in (-1.2, -.6, 0, .6, 1.2)]) < .75]      # no door where the ground falls away under it
            d = dict(id=f"{f['id']}{'abcdefgh'[j] if len(c) > 2 else ''}", a=np.round(a + u * s, 2).tolist(), b=np.round(a + u * e, 2).tolist(), z=zz, top=round(top, 2), base=round(base, 2), band=round(band, 2), bays=bays, floors=floors, shops=shops, deep=round(float(min(9, max(2.5, area / L * .7))), 1), corner=[j == 0 and share(f['a']), j == len(c) - 2 and share(f['b'])], ac=0, **{q: look[q] for q in ('plaster', 'stone', 'joinery', 'age', 'wear', 'roof', 'tiles', 'quoin', 'balustrade') if q in look})
            if 'plaster' not in look: r_ = random.Random(k); d |= dict(plaster=r_.choice(['e6d9b8', 'e9e2d0', 'd9c08a', 'dfb9a0', 'e8e6df', 'd8cfae', 'd7a58f', 'e2cfa4']), joinery=r_.choice(['green', 'white', 'white', 'wine']), age=r_.choice(['streaks', 'patches', 'soot', 'fresh']), wear=round(r_.uniform(.15, .4), 2), roof='tile')
            if low: d['ground'] = 'plaster'
            if look.get('dorm') and w > 5: d['dorm'] = list(range(0, n, 2))
            fronts.append(d)
    ring = np.array(shapely.orient_polygons(g.simplify(.03)).exterior.coords)[:-1]; lines = [LineString([f['a'], f['b']]) for f in good]; keep = [i for i in range(len(ring)) if (lambda c: any(l.distance(Point(c)) < .15 for l in lines) and np.hypot(*(ring[(i + 1) % len(ring)] - ring[i])) > .5)((ring[i] + ring[(i + 1) % len(ring)]) / 2)]
    bodies.append(dict(id=k, p=np.round(pulled(ring, keep), 2).tolist(), z=round(min(min(z) for z in zs.values() if z) - 3, 2), top=round(top - .05, 2), front=keep))
(HERE / 'data/houses.json').write_text(json.dumps(fronts, separators=(',', ':'))); (HERE / 'data/bodies.json').write_text(json.dumps(bodies, separators=(',', ':'))); ids = [f['id'] for f in fronts]; assert len(set(ids)) == len(ids)
print(len(bodies), 'houses,', len(fronts), 'fronts,', round(sum(math.dist(f['a'], f['b']) for f in fronts)), 'm, bays', sum(len(f['bays']) for f in fronts), '| band', min(f['band'] for f in fronts), max(f['band'] for f in fronts), '| left out', [f['id'] for f in F if not any(i.startswith(f['id']) for i in ids)])
