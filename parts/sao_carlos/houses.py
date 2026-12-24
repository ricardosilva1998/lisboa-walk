# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain houses for parts/chiado/rows.js: every edge of a house that looks onto a street is a front -> data/houses.json; the bodies behind them -> data/gone.json. Facts from photos in FACT, all else dealt out by the house's number.
parts/sao_carlos/run.sh houses.py, then: node parts/chiado/rows.check.mjs parts/sao_carlos/data/houses.json"""
import json, math, random
import numpy as np, shapely
from shapely import LineString, Point, Polygon
from laser import at
import field as V
from field import HERE, ROOT, MAP
OWN = {'w96321688', 'w426369217', 'w146784835', 'w96321716', 'r3264274', 'w481297693'}      # opera and portico, São Luiz, museum, art school, gallery house: big.py
FAR = json.loads((ROOT/'far/data/houses.json').read_text())['houses']; HIGH = json.loads((HERE/'data/heights.json').read_text()); PAVE = .08
PLASTER = ['efe3c4', 'e9e2d0', 'e6cf9a', 'f0ead9', 'e8cdb6', 'dfe0da', 'ead9ae', 'e3c7ae', 'd9dcd2', 'f1e8cf']      # cream, white, pale yellow, pale pink (photos 1, 128, 167, 212)
SHOPS = ('Rua Serpa Pinto', 'Rua Capelo', 'Rua Ivens', 'Rua Anchieta', 'Rua Paiva de Andrada')      # shop windows; elsewhere doors
black = lambda n, w=1.5: [[None, w, 3.1, 'display', None, None, 1.1, '17171a']]*n
FACT = {'w96494557': dict(plaster='ecdfb6', stone='d8d0bd', joinery='white', rail='iron', roof='mansard', dorm='all', balustrade=True, wear=.75, age='patches', awning='17171a'),      # Pessoa's birthplace (216, 218, carmo-238)
        'w97030536': dict(plaster='ecd59b', stone='e6dfce', joinery='green', rail='iron', roof='mansard', dorm='all', wear=.35, age='streaks', band=5.2, plain=True),      # palace on Largo da Academia (166)
        'r7084698': dict(plaster='ece9e0', joinery='white', rail='iron', wear=.3, plain=True), 'w97030529': dict(plaster='ecd08a', roof='mansard', dorm='all', plain=True), 'w97030523': dict(plaster='e4e3dd', roof='mansard', dorm='all', plain=True),      # 167
        'w96636876': dict(plaster='efe6b8', joinery='white', rail='green', plain=True, wear=.25), 'w96494657': dict(plaster='e8d4ca', dorm='all', roof='mansard', rail='iron', joinery='white', wear=.25), 'w96636830': dict(plaster='8f9fca', stone='e6dfce', joinery='white', rail='iron', wear=.2, plain=True, age='fresh'),      # 128; pink house beside the Largo 299; light blue corner house of the museum 228, 227
        'w96636855': dict(plaster='e9e0c8', plain=True), 'w96319775': dict(plaster='e9dcb9', plain=True, balustrade=True), 'w96322623': dict(plaster='e9e6dc', plain=True)}
streets = [(w['tags'].get('name', ''), LineString(w['line'])) for w in MAP['ways'] if w['tags'].get('highway') in ('residential', 'tertiary', 'pedestrian', 'steps', 'unclassified', 'service', 'living_street') and w['tags'].get('layer', '0')[0] != '-' and len(w['line']) > 1]
others = shapely.STRtree(list(V.HOUSE.values()))
def fronts(k, g):
    """Runs of outline edges with a street before them, straight ones joined: [(a, b, name of the street, edges)]; outline counterclockwise, so a is the left end seen from the street."""
    p = np.array(shapely.orient_polygons(max(V.polys(g), key=lambda q: q.area)).exterior.simplify(.12).coords)[:-1]; n = len(p); runs = []
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]; L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); mid = [Point(a + (b - a)*t + o*1.2) for t in (.2, .5, .8)]; free = sum(not len(others.query(q, predicate='within')) for q in mid) >= 2; name = None
        if free and sum(V.YARD.buffer(-.3).contains(q) for q in mid) < 2 and not all(V.STAIR_LARGO.buffer(.5).contains(q) for q in mid):
            near = sorted((l.distance(mid[1]), s) for s, l in streets); name = near[0][1] if near[0][0] < 13 or V.street.contains(mid[1]) else None
            if name is not None and not V.OUT.buffer(.1).contains(mid[1]) and near[0][0] > 9: name = None
        if name is None: runs.append(None); continue
        if runs and runs[-1] and abs(np.cross([*runs[-1][3], 0], [*d, 0])[2]) < .06: runs[-1][1] = b; runs[-1][4].append(i)
        else: runs.append([a, b, name, d, [i]])
    if len(runs) > 1 and runs[0] and runs[-1] and runs[0] is not runs[-1] and abs(np.cross([*runs[-1][3], 0], [*runs[0][3], 0])[2]) < .06: runs[0][0] = runs[-1][0]; runs[0][4] += runs.pop()[4]
    return p, [r for r in runs if r and math.dist(r[0], r[1]) > 1.9]
def level(a, b, n=9):
    d = (b - a)/math.dist(a, b); o = np.array([d[1], -d[0]]); q = a + (b - a)*np.linspace(0, 1, n)[:, None]; e = q + o*.35; z = V.Z(e, e + o); inn = V.street.buffer(.4).contains(Point(*(a + b)/2 + o*.6)); return z + PAVE if inn else np.array([at(*(c + o*1.5), 1) for c in q])
def deal(k, name, a, b, z, j, top):
    fact = dict(FACT.get(k, {})); own, r = random.Random(k), random.Random(f'{k}{j}'); L = math.dist(a, b); hi, lo = z.max(), z.min(); plain = fact.pop('plain', False) or name not in SHOPS; cloth = fact.pop('awning', None); band = fact.pop('band', 4.12 if not plain else round(own.uniform(3.7, 4.1), 2)); band = round(max(band, 2.95 + (hi - lo)/2), 2) if hi - lo > 1.6 else band
    base = round(max((hi + lo)/2, hi - band + 2.9), 2); eave = top - base; dorm = fact.pop('dorm', None); n = max(1, round(L/own.uniform(2.8, 3.3)))
    if eave < band + 2.2: band = round(max(2.9, eave - .7), 2); up = 0
    else: up = max(1, round((eave - band - .7)/own.uniform(3.3, 3.7)))
    f = dict(id=f'{k[0]*(k[0] == "r")}{k[1:]}_{j}', a=np.round(a, 3).tolist(), b=np.round(b, 3).tolist(), z=np.round(z, 2).tolist(), top=round(top, 2), base=base, band=band, bays=[round((i + .5)*L/n, 2) for i in range(n)], plaster=own.choice(PLASTER), joinery=own.choice(['green', 'green', 'white', 'white', 'brown']), rail=own.choice(['iron', 'iron', 'green']), wear=round(own.uniform(.2, .5), 2), age=own.choice(['streaks', 'patches', 'soot', 'fresh']), upper=max(up, 1))
    step = (eave - band - .75)/max(up, 1); style = own.choice(['bars', 'lace']); bal = own.random(); w = L/n; f['floors'] = []
    for i in range(up): tall = step > 3.15 and (i < up - 1 or up < 3); f['floors'].append([round(band + i*step + (.28 if tall else .8 if step > 2.9 else .6), 2), ('fr' if tall else 're' if step > 2.9 else 'sg') if w > 1.95 else 'sg', ('c' if i == 0 and bal < .3 and L > 6 else 'e') if tall and w > 1.95 and bal < .85 else None, style])
    f['upper'] = max(1, len(f['floors'])); h = round(min(3.2, band - (hi - base) - .55), 2); door = r.randrange(n)
    if plain or cloth: f['shops'] = [[y, round(min(1.25 if i == door else 1.05, max(.9, w - .8)), 2), h if i == door else round(min(h, 2.7), 2), 'house' if i == door or (r.random() < .35) else 'shutter'] for i, y in enumerate(f['bays'])]
    if cloth: f['shops'] = [[y, round(min(1.6, w - .85), 2), h, 'display', '', '', 1.1, cloth] if i != door else [y, 1.3, h, 'house'] for i, y in enumerate(f['bays'])]
    if not f['floors']: f.update(ac=0, upper=0)
    if dorm: f['dorm'] = list(range(n))
    if name in ('Largo da Academia Nacional de Belas Artes', 'Rua Vítor Cordon', 'Rua dos Duques de Bragança'): f['ground'] = own.choice(['', 'plaster'])
    f.update(fact); return f
def depths(fronts_):      # rows.js draws a house 11 m deep and trims its ends along the next front at a corner; a thinner house must end inside its own walls
    for f in fronts_:
        g = V.MINE[f['_k']]; a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; n = np.array([-d[1], d[0]]); solid = g.buffer(.15); out = 11.; cut = [0., 0.]; side = []
        for h in fronts_:
            if h is f: continue
            for i, (own, end, far) in enumerate(((f['a'], h['b'], h['a']), (f['b'], h['a'], h['b']))):
                if math.dist(own, end) < .1: v = np.array(far) - np.array(own); y, z = (v@d)*(1 - 2*i), v@n; cut[i] = min(3, max(0, y/z)) if z > .3 else 0; side.append(LineString([own, far]).buffer(.5))
        for t in np.linspace(.04, .96, 9):
            p = a + (b - a)*t + n*.2; l = min((q for q in shapely.get_parts(LineString([p, p + n*11.5]).intersection(solid)) if q.distance(Point(p)) < .2), key=lambda q: -q.length, default=None)
            if l is None: out = .8; continue
            end = max(l.coords, key=lambda c: math.dist(c, p))
            if not any(s.contains(Point(end)) for s in side): out = min(out, l.length + .2)
        f['deep'] = 11 if out > 10.9 else round(max(out - .35, .8), 2); q = [a, b, b + n*f['deep'] - d*cut[1]*f['deep'], a + n*f['deep'] + d*cut[0]*f['deep']]; spill = shapely.make_valid(Polygon(q)).intersection(V.street.buffer(-.4)).area; assert spill < 1.5, ('a house stands in the street', f['id'], f['deep'], spill)
def free_part(a, b):      # simplify() swallows small corners: a front that runs on along a neighbour's party wall ends where the neighbour begins
    L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); t = np.arange(.25, L, .25); shut = [len(others.query(Point(a + d*s + o*.6), predicate='within')) > 0 for s in t]; i, j = 0, len(t)
    while i < j and shut[i]: i += 1
    while j > i and shut[j - 1]: j -= 1
    lo, hi = (t[i] - .125 if i > 5 else 0), (t[j - 1] + .125 if len(t) - j > 5 else L); return (a, b) if hi - lo < 1.9 or hi - lo == L else (a + d*lo, a + d*hi)      # up to 1.5 m stays: bay windows, pilasters
def main():
    out, gone = [], []
    for k, g in V.MINE.items():
        if k in OWN: continue
        p, runs = fronts(k, g); h = HIGH.get(k); q = FAR.get(k); used = set(); gz = min([at(*c, 1) for c in p if np.isfinite(at(*c, 1))] or [20.]); top = (q[3] if q else h[2] - .5 if h else gz + 9)
        for j, (a, b, name, d, idx) in enumerate(runs):
            a, b = free_part(np.array(a), np.array(b)); z = level(a, b); L = math.dist(a, b)
            if not np.isfinite(z).all() or top - z.max() < 3.4: continue
            m = max(1, math.ceil((z.max() - z.min())/2.)); m = min(m, max(1, int(L/5))); used |= set(idx); cut = [np.array(a) + (np.array(b) - np.array(a))*t for t in np.linspace(0, 1, m + 1)]
            for s in range(m): f = deal(k, name, cut[s], cut[s + 1], level(cut[s], cut[s + 1]), f'{j}{"abcdefg"[s]}' if m > 1 else j, top); f['corner'] = [False, False]; f['_k'] = k; out.append(f)
        gone.append(dict(id=k, p=np.round(p, 2).tolist(), front=sorted(used), z=round(gz - 1.5, 1), top=round(top - .35, 1)))
    for f in out:      # a right-angled corner of one house: mouldings and roof run round it
        for g in out:
            if f is not g and f['_k'] == g['_k'] and math.dist(f['b'], g['a']) < .02:
                (a, b), (c, d) = ([(q['b'][i] - q['a'][i])/math.dist(q['a'], q['b']) for i in (0, 1)] for q in (f, g))
                if a*d - b*c > .8: f['corner'][1] = g['corner'][0] = True
    depths(out)
    for f in out:      # no room for a mansard on a sliver
        if f['deep'] < 5: f.pop('roof', None); f.pop('dorm', None)
    for f in out: f.pop('_k')
    dump = lambda n, l: (HERE/f'data/{n}.json').write_text('[' + ',\n'.join(json.dumps(o, ensure_ascii=False) for o in l) + ']'); dump('houses', out); dump('gone', gone); return out, gone
if __name__ == '__main__':
    out, gone = main(); print(len(out), 'fronts,', len(gone), 'houses,', round(sum(math.dist(f['a'], f['b']) for f in out)), 'm; no front:', [g['id'] for g in gone if not g['front']])
