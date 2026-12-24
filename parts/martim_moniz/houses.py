# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain house fronts of the place, map + laser -> data/houses.json, the list parts/chiado/rows.js builds.
uv run -q --with numpy --with "shapely>=2.1" python parts/martim_moniz/houses.py [picture]; check: node parts/chiado/rows.check.mjs parts/martim_moniz/data/houses.json
Heights come from far/data/houses.json, which moved up to 0.8 m for 7 houses on 23 Dec 04:10, after the last build: a full run needs cache/chain6.sh after it. Only lived() was applied to the built heights."""
import json, math, pathlib, random, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
import place, study
OWN = {96306167, 97498838, 97498827, 96306155, 96306171, 97498832, 678788955, 678788956, 187314200, 483468702, 483468703, 483468704, 483468705, 483468706, 483468707, 242483142, 242483143, 242483144, 242483145, 242483146}      # blocks.py builds these
TAKE = {98032014, 98035580, 98035611, 98035597, 98035606, 98112593, 98036749, 98036756, 98118315}      # outside the outline, first row behind the square's north end: plain boxes of the simple city until 23 December
PLAIN = {98307884}      # one storey with a roof far too big for it: only backs() builds it
IRON = ['fr e bars', 'fr c bars', 'fr e bars']
FACTS = {      # map id: what a photo shows, fields of parts/chiado/NOTES.md; rows = the storeys above the shops from below, spread over the height. Rua da Mouraria from photos 153, 860, 871
    **{k: dict(plaster='f1e29c', stone='e6dfcf', joinery='white', roof='tile', dorm=d, age='fresh', wear=.25, top=19.2, rows=['fr e bars', 're']) for k, d in ((98036751, [1, 3]), (1280209081, []))},      # one house on the corner, light yellow (183, 282)
    98036748: dict(plaster='efdc9c', joinery='wine', quoin=1, age='fresh', rows=['re', 'fr c turned', 'fr e turned', 'fr e turned', 'fr e turned'], top=22.6, wear=.3),
    98036753: dict(plaster='e8e6df', dorm=[0, 2], roof='tile', age='patches', wear=1., joinery='white', rows=['fr e bars', 'fr e bars', 're', 'fr c bars']),
    98036757: dict(plaster='f3eab4', top=20.4, dorm=[5, 6], roof='tile', age='fresh', joinery='white', rows=['fr e bars', 're', 're']), 98036764: dict(plaster='f3eab4', age='fresh', joinery='white'),
    98307967: dict(age='patches', wear=.7, plaster='e6e4e4', joinery='white', rows=IRON), 98307928: dict(age='streaks', wear=.7, plaster='dfe3e6', rows=['fr c bars', 'fr e bars', 're']), 98307963: dict(plaster='e6e2dc', rows=['fr c bars', 'fr c bars', 'fr c bars'], roof='parapet'), 98307877: dict(plaster='e8e6df', joinery='wine', rows=IRON), 98307927: dict(plaster='e9d7a6', rows=IRON)}
SPLIT = {      # one outline on the map, two houses in the street: [metres from the left end, facts]
    98036745: [(7.4, dict(plaster='eeb0bb', roof='mansard', dorm=[0, 1], joinery='white', age='patches', wear=.3, rows=['fr e bars', 'fr e bars', 'fr e bars', 'fr e bars'], up=20.4)), (99, dict(plaster='c9d8e8', roof='parapet', joinery='white', age='streaks', wear=.4, rows=['re', 'fr e bars', 'fr e bars', 'fr e bars', 're'], up=21.4))],
    98036762: [(7.6, dict(plaster='c4a674', age='patches', wear=1., up=17.3, rows=['re', 'fr c bars', 're'])), (99, dict(plaster='9db39a', age='soot', wear=.6, tiles=[1, '7f9f86'], up=17.6, joinery='white', rows=['fr e bars', 'fr e bars', 're']))]}
def storeys(f):
    """rows -> floors: sill heights above the foot of the front."""
    r = f.pop('rows', None)
    if not r or f.get('band'): return f
    s = (f['top'] - max(f['z']) - 4.9)/len(r)
    if s < 2.4: return f
    f['upper'] = len(r); f['floors'] = [[round(4.55 + s*k + (.55 if t.startswith('re') else 0), 2), *(t.split() + ['', ''])[:3]] for k, t in enumerate(r)]; return f
TRADES = [('MERCEARIA', 'display'), ('CAFÉ', 'cafe'), ('TALHO', 'display'), ('CABELEIREIRO', 'display'), ('BAZAR', 'clothesd'), ('SAPATEIRO', 'shutter'), ('FRUTARIA', 'display'), ('TASCA', 'cafe'), ('TECIDOS', 'clothesd'), ('DROGARIA', 'display'), ('LAVANDARIA', 'shutter'), ('MINIMERCADO', 'display'), ('BARBEIRO', 'display'), ('PADARIA', 'display')]      # invented, no real shop
BUILT = ('98036748', )      # the pharmacy: its shopfront is in blocks.py
MORE = [{"id": "98307912_2", "a": [364.66, 37.2], "b": [362.95, 38.67], "shops": [[1.13, 1.0, 2.7, "house"]], "corner": [False, True], "z": [12.17, 12.17, 12.16, 12.16, 12.19, 12.19, 12.13, 12.13, 12.13], "top": 24.8, "age": "damp", "wear": 0.69, "ground": "plaster", "head": "straight"}, {"id": "98307912_3", "a": [362.95, 38.67], "b": [360.19, 35.25], "shops": [[1.0, 1.1, 2.7, "house"], [2.95, 1.1, 2.7, "shutter"]], "corner": [True, False], "z": [12.23, 12.39, 12.39, 12.45, 12.6, 12.6, 12.85, 12.79, 12.79], "top": 24.8, "age": "damp", "wear": 0.69, "ground": "plaster", "head": "straight"}]      # the corner of 98307912 stands free on the street for 4.0 and 1.8 m; the outline check took both sides for party walls. 40 cm out: part.glb has a back wall on the line itself from 15.7 up
def deep(out):
    """A front of another house less than 11 m behind this one: rows.js builds no deeper than that, else its back wall stands in the other's openings (parts/mouraria/fronts.py, same rule)."""
    for f in out:
        a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); hits = []
        for g in out:
            if g is f or min(math.dist(f['a'], g['b']), math.dist(f['b'], g['a'])) < .1 or math.dist(f['a'], g['a']) > L + 60: continue
            (s0, q0), (s1, q1) = [((np.array(g[c]) - a) @ d, -(np.array(g[c]) - a) @ o) for c in 'ab']
            hits += [q0 + (q1 - q0)*(y - s0)/(s1 - s0) for y in (*np.linspace(.01, .99, 25)*L, s0, s1) if 0 < y < L and abs(s1 - s0) > 1e-6 and 0 <= (y - s0)/(s1 - s0) <= 1]
        if 4 < (q := min((q for q in hits if q > .5), default=99)) < 11.6: f['deep'] = round(q - .6, 2)
def within(out):
    """rows.js builds 11 m deep and leaves the back open. Shorter, down to 3 m, until no more than 1.5 m2 stand outside the houses of the map, in a yard or across a lane: behind it is the back wall of part.glb (blocks.py, backs). 96306188: a strip only, behind it lies the flat terrace at 12.2 m. 98307933_2: the house is 2.6 m thick at that end; 98036759_0: a pointed corner, its back stood across the lane."""
    ways = json.loads((HERE / 'data/osm.json').read_text())['ways']; houses = shapely.union_all([Polygon(w['p']).buffer(0) for w in ways if w['closed'] and len(w['p']) > 3 and 'building' in w['tags'] and w['id'] != 96306188]).buffer(.3)
    for f in out:
        a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/math.dist(a, b); i = np.array([-d[1], d[0]]); D = D0 = f.get('deep', 11)
        while D > 3 and Polygon([a, b, b + i*D, a + i*D]).difference(houses).area > 1.5: D = max(3., D - .25)
        if D < D0: f['deep'] = {'96306188_1': 3.5, '98307933_2': 3., '98036759_0': 3.}.get(f['id'], round(D, 2))
def lived(out):
    """Washing, shop signs, dirt and plaster down to the pavement (photos 153, 860, 871), all fields rows.js knows. Changes no height: needs no new build."""
    said = 0
    for f in sorted(out, key=lambda f: (f['a'][1], f['a'][0])):
        k = f['id'].split('_')[0]; h, r = random.Random(k), random.Random(f['id'])      # h: the same for every front of a house
        if k in BUILT: continue
        f.setdefault('age', h.choice(['streaks', 'streaks', 'patches', 'soot', 'damp'])); fresh = f['age'] == 'fresh'; f.setdefault('wear', round(h.uniform(.25, .4) if fresh else h.uniform(.55, .95), 2))
        if k in map(str, FACTS) or k in map(str, SPLIT) or h.random() < .7: f.update(ground='plaster', head='straight')
        L = math.dist(f['a'], f['b']); lo, hi = min(f['z']), max(f['z']); band = f.get('band', 4.12); eave = f['top'] - f.get('base', max((hi + lo)/2, hi - band + 2.9)); n = max(1, int(L/3.1 + .5)); up = len(f['floors']) if 'floors' in f else max(1, int((eave - band - .6)/3.3 + .5))      # as complete() in rows.js counts them
        if 'shops' not in f and 'band' not in f:
            w = round(min(2.2, L/n - .85), 2); door = r.randrange(n); f['shops'] = []
            for i in range(n):
                y = round((i + .5)*L/n, 2)
                if i == door or w < 1.2: f['shops'].append([y, min(1.3, w), 3.2, 'house']); continue
                if r.random() > (.6 if hi - lo < .35 else .25): f['shops'].append([y, w, 3.2, r.choice(['shutter', 'shutter', 'empty', 'display'])]); continue      # level streets have the shops, lanes few
                name, kind = TRADES[said % len(TRADES)]; how = ('board', 'awning', 'stone')[said % 3]; said += 1
                f['shops'].append([y, w, 3.2, kind, name, how] + ([round(r.uniform(.9, 1.2), 2), r.choice(['7a1f1c', '1c3a2c', 'd9cfb4', '20304e'])] if how == 'awning' else []))
        if fresh or eave - band < 2.6: continue
        spots = [(q, i) for q in range(min(1, up - 1), up) for i in range(n)]; r.shuffle(spots); f['wash'] = [list(s) for s in sorted(spots[:min(4, max(r.random() < .6, round(len(spots)*r.uniform(.08, .22))))])]
    return out
def main():
    ways = json.loads((HERE / 'data/osm.json').read_text())['ways']; O = Polygon(json.loads((HERE / 'place.json').read_text())['drawn']); F = json.loads((ROOT / 'far/data/houses.json').read_text()); F = F.get('houses', F); g = study.scan('ground')
    H = {w['id']: shapely.geometry.polygon.orient(Polygon(w['p']).buffer(0)) for w in ways if w['tags'].get('building') not in (None, 'roof', 'kiosk') and w['closed'] and len(w['p']) > 3}; H = {k: p for k, p in H.items() if p.geom_type == 'Polygon'}; all_ = shapely.union_all(list(H.values())); shapely.prepare(all_)
    streets = shapely.union_all([LineString(w['p']) for w in ways if w['tags'].get('highway') not in (None, 'corridor') and len(w['p']) > 1 and w['tags'].get('layer', '0')[0] != '-' and 'tunnel' not in w['tags']]).buffer(9); shapely.prepare(streets); out = []; lost = []
    P = json.loads((HERE / 'place.json').read_text()); own = Polygon(P['outline']); mid = lambda k: Point(F[f'w{k}'][:2]) if f'w{k}' in F else H[k].centroid; mine = {k for k in H if k not in OWN and H[k].area >= 12 and (k in TAKE or own.contains(mid(k)) or O.contains(H[k].centroid))}
    P['hide'] = P['hide'][:5] + [[[round(x + a, 2), round(y + b, 2)] for a, b in ((-.1, -.1), (.1, -.1), (.1, .1), (-.1, .1))] for x, y in [mid(k).coords[0] for k in sorted(mine) if not own.contains(mid(k))] + [t[:2] for t in [*place.PINES, place.STREET_TREE]]]; (HERE / 'place.json').write_text(json.dumps(P) + '\n')      # the simple city hides a house or tree whose middle lies in one of these
    for k, p in H.items():
        if k not in mine or k in PLAIN: continue
        c = np.array(p.simplify(.25).exterior.coords)[:-1]; runs = []
        if not p.exterior.is_ccw: c = c[::-1]
        for a, b in zip(c, np.roll(c, -1, 0)):
            L = np.linalg.norm(b - a); d = (b - a)/L; m = (a + b)/2 + np.array([d[1], -d[0]])*1.2; free = not all_.contains(Point(m)) and streets.contains(Point(m))
            if not free: runs.append(None)
            elif runs and runs[-1] and abs(runs[-1][2][0]*d[1] - runs[-1][2][1]*d[0]) < .07: runs[-1][1] = b
            else: runs.append([a, b, d])
        if len(runs) > 1 and runs[0] and runs[-1] and abs(runs[-1][2][0]*runs[0][2][1] - runs[-1][2][1]*runs[0][2][0]) < .07: runs[0][0] = runs.pop()[0]
        e = F.get(f'w{k}'); top = e[3] if e else None
        for j, (a, b, d) in enumerate(r for r in runs if r):
            L = np.linalg.norm(b - a)
            if L < 2.2: continue
            q = a + d*np.linspace(0, L, 9)[:, None] + np.array([d[1], -d[0]])*.6; z = study.at(g, *q.T)
            if top is None or top - z.max() < 2.4 or top - z.min() < 3.4: lost.append((k, j, round(L, 1), top, round(float(z.max()), 1))); continue
            for _ in range(2): z = np.convolve(np.pad(z, 1, mode='edge'), (.25, .5, .25), 'valid')      # stair treads and scan noise
            steep = np.abs(np.diff(z)).max() / (L/8); low = {}; shops = {}
            if steep > .2:      # lanes of stairs: plain wall, a house door where it is flattest
                n = max(1, round(L/3.1)); y = (np.arange(n) + .5)*L/n; q = np.interp(y, np.linspace(0, L, 9), np.abs(np.gradient(z, L/8))); shops = dict(shops=[[round(float(y[i]), 2), 1.1, 2.7, 'house'] for i in sorted(np.argsort(q)[:1 + (L > 11)])])
            hi, lo = float(z.max()), float(z.min()); base = max((hi + lo)/2, hi - 4.12 + 2.9)
            if top + .2 - base < 4.9: base = max((hi + lo)/2, hi - .3); low = dict(base=round(base, 2), band=round((top + .2 - base)*.86, 2)) if top + .2 - base > 2.6 else None      # one storey
            if low is None: lost.append((k, j, round(L, 1), top, round(hi, 1))); continue
            out.append(dict(id=f'{k}_{j}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(float(v), 2) for v in z], **{"top": round(top + .2, 2), **low, **shops, **FACTS.get(k, {})}))
    cut = []
    for f in out:
        k = int(f['id'].split('_')[0]); L = math.dist(f['a'], f['b'])
        if k not in SPLIT: cut.append(f); continue
        s0 = 0.
        for n, (s1, facts) in enumerate(SPLIT[k]):
            s1 = min(s1, L); at = lambda s: [round(f['a'][i] + (f['b'][i] - f['a'][i])*s/L, 2) for i in (0, 1)]; facts = dict(facts); top = facts.pop('up', f['top']); cut.append({**f, 'id': f"{f['id']}{'ab'[n]}", 'a': at(s0), 'b': at(s1), 'z': np.interp(np.linspace(s0, s1, 9), np.linspace(0, L, 9), f['z']).round(2).tolist(), 'top': top, **facts}); s0 = s1
    out = [storeys(f) for f in cut]
    for f in out:      # right-angled corners of one house
        for h in out:
            if f is not h and f['id'].split('_')[0] == h['id'].split('_')[0] and math.dist(f['b'], h['a']) < .3:
                (a, b), (c, d) = ([(q['b'][i] - q['a'][i]) / math.dist(q['a'], q['b']) for i in (0, 1)] for q in (f, h))
                if a*d - b*c > .8: f.setdefault('corner', [False, False])[1] = True; h.setdefault('corner', [False, False])[0] = True
    out += [dict(f) for f in MORE]; lived(out); deep(out); within(out)
    # lanterns on the walls of the lanes, one about every 20 m; the terrace before the pink house (photo 871)
    spots, posts = [], []
    for f in out:
        d = np.subtract(f['b'], f['a']); L = np.hypot(*d); d /= L; o = np.array([d[1], -d[0]]); p = np.array(f['a']) + d*min(.7, L/2)
        if L > 4 and f['top'] - max(f['z']) > 6.5 and all(math.dist(p, s[1:3]) > 19 for s in spots): spots.append(['lamp', *p.round(2).tolist(), round(f['z'][0] + 4.9, 2), round(math.atan2(o[1], o[0]), 3), 1, [1, 1, 1]])
    f = next(f for f in out if f['id'] == '98036745_0b'); d = np.subtract(f['b'], f['a']); d /= np.hypot(*d); o = np.array([d[1], -d[0]]); q = lambda s, e: np.array(f['a']) + d*s + o*e; put = lambda n, p, t, tint, s=1: spots.append([n, *p.round(2).tolist(), round(float(study.at(g, *p)), 2), round(t, 2), s, tint]); r = np.random.default_rng(3)
    for s in (-3.2, 0.9):
        p = q(s, 5.2); put('parasol', p, .3, [.05, .05, .055], .8); posts.append([*p.round(2).tolist(), .2, 0, 60])
    for s in (-4.6, -2.7, -.8, 1.1, 3.):
        for e in (4.1, 6.3):
            p = q(s, e); put('table', p, r.uniform(0, 1), [.32, .05, .05]); posts.append([*p.round(2).tolist(), .5, 0, 60])
            for t in (0, 2.1, 4.2): t += r.uniform(-.3, .3); put('chair', p + .68*np.array([math.cos(t), math.sin(t)]), t + math.pi, [.36, .035, .045])
    (HERE / 'data/spots.json').write_text(json.dumps(dict(spots=spots, posts=posts))); print(sum(s[0] == 'lamp' for s in spots), 'wall lamps')
    # 98036760 and 98307932 have no street front: only backs() in blocks.py draws them (named here for tools/notches.py)
    backs = []; street = shapely.union_all([LineString([f['a'], f['b']]) for f in out]).buffer(.35)      # what rows.js does not draw
    for k, p in H.items():
        if k not in mine or not F.get(f'w{k}'): continue
        c = np.array(p.simplify(.15).exterior.coords)[:-1]; edges = []
        for a, b in zip(c, np.roll(c, -1, 0)):
            L = np.linalg.norm(b - a); d = (b - a)/max(L, 1e-9)
            if L < .3 or street.contains(LineString([a, b])): continue
            m = (a + b)/2 + np.array([d[1], -d[0]])*1.; edges.append([a.round(2).tolist(), b.round(2).tolist(), not all_.contains(Point(m))])
        backs.append(dict(id=k, top=round(F[f'w{k}'][3] + .1, 2), edges=edges, roof=[c.round(2).tolist()]))
    (HERE / 'cache/backs.json').write_text(json.dumps(backs)); (HERE / 'data/houses.json').write_text(json.dumps(out)); hs = [f['top'] - max(f['z']) for f in out]
    print(len(out), 'fronts of', len({f['id'].split('_')[0] for f in out}), 'houses,', round(sum(math.dist(f['a'], f['b']) for f in out)), 'm; eave over ground', np.percentile(hs, [0, 25, 50, 75, 100]).round(1), 'left out:', len(lost), lost[:8]); return out, H, O
if __name__ == '__main__':
    out, H, O = main()
    if 'picture' in sys.argv:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(14, 13)); [ax.fill(*p.exterior.xy, fc='#999' if k in OWN else '#ddd', ec='#666', lw=.5) for k, p in H.items()]; ax.plot(*O.exterior.xy, 'b-'); [ax.plot(*zip(f['a'], f['b']), 'r-', lw=2.5) for f in out]; ax.set_xlim(190, 490); ax.set_ylim(-20, 280); ax.set_aspect('equal'); fig.tight_layout(); fig.savefig(HERE / 'cache/fronts.png', dpi=80)
