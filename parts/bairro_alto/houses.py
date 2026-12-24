# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The lane houses of the Bairro Alto: data/fronts.json + the rules below -> data/houses.json for parts/chiado/rows.js. python3 parts/bairro_alto/houses.py
Type from photos 1097, 162, 48 (reference/refs/bairro): narrow old houses, plaster down to the street, stone round the openings, nearly only narrow dark green doors, a small iron balcony at most windows."""
import json, math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
FAR = {'1460415265'}      # no ground known
PLASTER = ['f4f1e8', 'f6f0dc', 'f3ead2', 'f0dda4', 'efc978', 'e9b86a', 'e8b9a6', 'dd8f7c', 'cf7462', 'e7c9bd', 'dbe3ea', 'dfe6cf']      # Rua da Rosa (1097): brick red, pink, ochre, yellow, cream, white and pale blue side by side
PALE = {'f4f1e8', 'f6f0dc', 'f3ead2', 'dbe3ea', 'dfe6cf', 'eef1f4'}      # never two of these beside or opposite each other: the lanes looked like any old town (review of 24 December)
TILES = [[2, '9fb6d6'], [1, '7d92b8'], [3, '8fa9c4']]      # one front in seven is tiled, mostly pale blue (1097 left)
ARCH, CEILING = {'r8302952_4': (28.45, 32.55), 'r8302952_0': (.3, 4.4)}, 47.35
LOST = {'c2801202011001': [[-578.5, 186.6], [-579.6, 181.8], [-574.3, 179.1], [-571.9, 183.5]]}      # only the city survey knows this house (Rua da Vinha), not the map: its outline, the first edge is the front; backs.py closes the other sides
Z_LOST = {'c2801202011001': [59.59, 59.61, 59.63, 59.66, 59.69, 59.73, 59.77, 59.82, 59.87]}      # field.json along that edge
BARS = ['cafe', 'display', 'cafed', 'souvenir', 'shutter', 'shutter']
MAIN = {'149309274', '97006923', '153978452', '754765179', '1500295713', '1500295714', '149309263', '24279297', '1484421331'}      # Loreto, Calhariz, Combro, Misericórdia (map.json)
def mid(f): return [(f['a'][i] + f['b'][i]) / 2 for i in (0, 1)]
def taken():      # middles of the fronts another place already builds (its ids are written in other ways, so by position)
    out = []
    for p in ROOT.glob('parts/*/data/houses.json'):
        if p.parents[1] == HERE: continue
        try: L = json.loads(p.read_text())
        except ValueError: sys.exit(f'{p} is being written this moment: run again')
        out += [(mid(f), p.parts[-3]) for f in L if isinstance(f, dict) and 'a' in f and 'b' in f] if isinstance(L, list) else []
    return out
def street():      # points every 2 m along Loreto, Calhariz and Combro
    W = json.loads((HERE / 'data/map.json').read_text())['ways']; return [[p[i] + (q[i] - p[i]) * t / 10 for i in (0, 1)] for k in MAIN if k in W for p, q in zip(W[k]['p'], W[k]['p'][1:]) for t in range(11)]
def depth(f, ring):
    """How far the house goes back behind this front, by its outline: rows.js builds 11 m, open at the back, and that stood in the yards. A tenth of the front may be shallower."""
    (ax, ay), (bx, by) = f['a'], f['b']; L = math.dist(f['a'], f['b']); dx, dy = (bx - ax) / L, (by - ay) / L; n = max(3, round(L / .5)); got = []
    for i in range(n):
        x, y = ax + dx * L * (i + .5) / n, ay + dy * L * (i + .5) / n; far = 99      # inwards is (-dy, dx)
        for (px, py), (qx, qy) in zip(ring, ring[1:] + ring[:1]):
            u, v, w = (px - x) * dx + (py - y) * dy, (qx - x) * dx + (qy - y) * dy, 0
            if (u > 0) != (v > 0): w = ((px - x) * -dy + (py - y) * dx) + ((qx - px) * -dy + (qy - py) * dx) * u / (u - v)
            if .5 < w < far: far = w
        got.append(far)
    return sorted(got)[n // 10]
def hidden():      # our outline takes the simple city's house away when its middle lies in here
    P = json.loads((HERE / 'place.json').read_text())['outline']; return lambda x, y: sum((a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2 == 1
def main():
    F = json.loads((HERE / 'data/fronts.json').read_text()) + [dict(id=k + '_0', house=k, a=p[0], b=p[1], z=Z_LOST[k], eave=json.loads((ROOT / 'far/data/houses.json').read_text())['houses'][k]) for k, p in LOST.items()]; other, main_street = taken(), street(); out, left, low = [], {}, []; near = {}; ours = hidden()
    gone = {f['house']: o for f in F for p, o in other if math.dist(p, mid(f)) < 3}      # agreed with carmo and big-monuments: a house is theirs as a whole
    RING = {k: w['p'][:-1] for k, w in json.loads((HERE / 'data/map.json').read_text())['ways'].items() if w['p'][0] == w['p'][-1]} | LOST
    line = lambda x: -141.5 - (x + 645) * .55 if x < -512 else -188      # south of the street's middle
    south = {f['house'] for f in F if mid(f)[1] < line(mid(f)[0])}; faces = {f['house'] for f in F if min(math.dist(mid(f), p) for p in main_street) < 13}
    high = {f['house'] for f in F if f['eave'][3] + .2 - max(f['z']) >= 6}      # one side may be lower where the street climbs: the house still needs its wall there
    for f in F:
        k = f['house'].split('_')[0]; m = mid(f); who = gone.get(f['house'])
        if who: left[f['id']] = who; continue
        if k in FAR or f['house'] in south - faces and not ours(*f['eave'][:2]): continue      # Rua da Horta Seca and Rua das Chagas: their houses stood there as blank boxes of backs.py
        r = random.Random(f['id']); own = random.Random(k); L = math.dist(f['a'], f['b']); hi, lo = max(f['z']), min(f['z']); top = f['eave'][3] + .2
        if top - hi < (4.3 if f['house'] in high else 3.4 if ours(*f['eave'][:2]) else 6): low.append(f['id']); continue      # yards, garages, one storey: the simple city keeps them until seen in a picture
        band = round(own.uniform(3.3, 3.7), 2); base = round(max((hi + lo) / 2, hi - band + 2.9), 2); eave = top - base; band = round(min(band, eave - .5), 2); upper = max(1, round((eave - band - .6) / own.uniform(2.75, 3.05)))
        n = max(1, round(L / own.uniform(2.25, 2.75))); w = L / n; step = (eave - band - .6) / upper; upper, step = (upper, step) if step > 2 else (0, 0); style = own.choice(['bars', 'lace']); door = r.randrange(n); floors = []
        for i in range(upper):
            bal = 'e' if i < upper - 1 and step > 2.7 and own.random() < .72 else None; kind = 'fr' if bal and step > 3.15 else 're' if bal or step > 2.75 else 'sg'; z = band + i * step + (.25 if bal else .6 if kind == 're' else .75)
            floors.append([round(z, 2), kind, bal, style])
        shops = [[round((i + .5) * w, 2), 1.1 if i == door or r.random() < .72 else round(min(1.7, w - .75), 2), round(band - .85, 2), 'house'] for i in range(n)]
        for s in shops:
            if s[1] > 1.1: s[3] = r.choice(BARS)
        q = dict(id=f['id'], a=f['a'], b=f['b'], z=f['z'], top=round(top, 2), base=base, band=band, bays=[s[0] for s in shops], floors=floors, upper=upper, shops=shops, ground='plaster', head='straight', joinery=own.choice(['green', 'green', 'white', 'white', 'brown', 'wine']), rail=own.choice(['iron', 'iron', 'green']), wear=round(own.uniform(.25, .5), 2), age=own.choice(['streaks', 'patches', 'soot', 'streaks']))
        seen = {c for p, c in near.values() if math.dist(p, m) < 16}; q['plaster'] = near[k][1] if k in near else own.choice([c for c in PLASTER if c not in seen and not (c in PALE and seen & PALE)] or [c for c in PLASTER if c not in PALE]); near.setdefault(k, (m, q['plaster']));
        if own.random() < .34 and not seen & PALE: q.update(tiles=own.choice(TILES), plaster='eef1f4'); near[k, 'tiles'] = (m, 'eef1f4')
        if own.random() < .3 and any(v[2] for v in floors): q['flowers'] = [i for i, v in enumerate(floors) if v[2]][:2]
        q['doors'] = ['iron', 'green', 'iron', 'green', 'brown']      # nearly black, dark green, few brown (photos 162, 1097); works once parts/windows/doors.json is in city/build.js
        d = depth(f, RING[f['house']]); q.update(deep=round(max(2.5, d - .2), 2)) if d < 11.2 else None
        out.append(q)
    for f in out:      # Rua da Rosa runs under this house (photo 1103): both fronts open up to the ceiling of the passage; its walls and arches: backs.py
        if f['id'] in ARCH: y0, y1 = ARCH[f['id']]; f['open'] = [y0, y1, CEILING]; f['shops'] = [q for q in f['shops'] if q[0] + q[1]/2 < y0 - .3 or q[0] - q[1]/2 > y1 + .3]
        if f['id'] == 'r8302952_0': f['floors'] = [q for q in f['floors'] if q[0] + f['base'] > CEILING]; f['upper'] = len(f['floors'])      # the narrow end over the arch: no window through its ceiling
    for f in out:      # a right-angled corner of one house: mouldings and roof run round it
        for g in out:
            if f is not g and f['id'].split('_')[0] == g['id'].split('_')[0] and f['b'] == g['a']:
                (a, b), (c, d) = ([(q['b'][i] - q['a'][i]) / math.dist(q['a'], q['b']) for i in (0, 1)] for q in (f, g))
                if a * d - b * c > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
    (HERE / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); return out, left, low
if __name__ == '__main__':
    out, left, low = main(); by = {}; [by.setdefault(v, []).append(k) for k, v in left.items()]
    print(len(out), 'fronts of', len({f['id'].split('_')[0] for f in out}), 'houses; built by others:', {k: len(v) for k, v in by.items()}, '; too low, left out:', len(low))
