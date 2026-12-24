# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fronts of Rua do Crucifixo for parts/chiado/rows.js -> data/houses.json, data/walls.json, cache/shell.npz.   $U parts/crucifixo/houses.py [--list]   then: node parts/chiado/rows.check.mjs parts/crucifixo/data/houses.json
Every house edge that looks onto our floor: foot from the floor, eave from the simple city (laser), storeys from the eave. FACTS: what the photos show (numbers: data/photos.md); the rest is dealt out by the shares in docs/city/baixa-grid.md, section 10. Tools: parts/alfama/rows.py."""
import json, math, sys, zlib
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
import place                                # sets the search path: our study.py, then Alfama's tools
import rows as A
H = place.H; SPECIAL = set()
METRO, ARCH = 'w97032423_0', 7.89      # front and place of the station's arch: metro.py
GATE = lambda y: [round(y, 2), 1.45, 3.2, 'shutter', '', 'board', 0, '1f3a2c']      # dark green iron gate
FACTS = {'w97032423': dict(plaster='e3e6dd', stone='d2cfc6', age='fresh', joinery='white', shops=[[1.6, 1.3, 2.75, 'house'], [14.2, 1.3, 2.75, 'house']], open=[ARCH - 2.7, ARCH + 2.7, 4.75]), 'w97032423_1': dict(shops=[], open=None),      # way out of the station Baixa-Chiado, photo 560
    'w97035329': dict(plaster='b7d2c0', joinery='white', upper=4, wear=.3, age='fresh', dorm=[], strings=[[4.0, 4.35], [8.05, 8.3]], pitch=2.35),      # the former bank, photos 565, 569, 574; its sculpture is in docs/polish/crucifixo.md
    'w97035254': dict(plaster='dfbdb8', joinery='white'), 'w97035244': dict(plaster='efede6'), 'w97035295': dict(plaster='cdd0cb'),      # photo 565: pink, white, grey
    **{k: dict(plaster=c) for k, c in dict(w97035305='e3b48c', w95417297='e6cc88', w97035233='bccdb6', w97035268='d39a78', w97032405='c6d6dc').items()}}      # no photo: neighbours that differ, the rule gave cream beside cream
A.SPECIAL, A.FACTS = SPECIAL, FACTS
CITY = []
def ground(x, y):
    """Our floor, else the simple city's: 95417323 and 97035280 reach through to Rua Aurea, whose ground belongs to others."""
    z = A.ground(x, y)
    if z is not None: return z
    if not CITY: CITY.append(place.lines.Height((lambda T: T[np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-3])(place.simple.ground()[0])))
    z = float(CITY[0](np.array([(x, y)]))[0]); return z if np.isfinite(z) else None
PLASTER = ['ebe8df', 'e9e4d6', 'e6dcc0', 'eee9dc', 'e3d3a6', 'e0c890', 'e2bfa6', 'd9a58c', 'cfd8d8', 'e6e2d4', 'd8cfb4', 'ddb878']; TILE = ['4f7ba0', '5f8f78', 'c9b45c', '6d86b8', 'a7b9bd']
SHOPS = ['display', 'display', 'souvenir', 'cafe', 'empty', 'shutter', 'shutter', 'clothes', 'display', 'souvenird']; SIGN = dict(display=['PAPELARIA', 'TECIDOS', 'BOTAS', 'FOTOGRAFIA', 'UTILIDADES', 'LIVRARIA', 'FERRAGENS', 'ARTIGOS DE COSTURA', 'MOLDURAS'], souvenir=['LEMBRANÇAS', 'AZULEJOS', 'ARTESANATO', 'BRINDES', 'PRENDAS', 'ARTIGOS REGIONAIS'], cafe=['CAFÉ', 'PASTELARIA', 'BAR'], clothes=['RETROSARIA', 'MALHAS', 'CAMISARIA', 'ATELIER', 'ALFAIATE'])
def words(out):
    """Shop words dealt out in turn along the street, so that none stands beside itself."""
    n = {}
    for f in sorted(out, key=lambda f: -(f['a'][1] + f['b'][1])):
        for s in f['shops']:
            if len(s) > 4 and s[3] in SIGN and s[4]: i = n.get(s[3], 0); s[4] = SIGN[s[3]][i % len(SIGN[s[3]])]; n[s[3]] = i + 1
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
def main(show=False):
    S = {k: (t, np.where(c == 4, 0, c), f) for k, (t, c, f) in A.houses().items()}; P, out, W = A.outlines(), [], []; mine = place.json.loads((H / 'data/outline.json').read_text()); o = Polygon(mine['outline']); tree = shapely.STRtree([p for p, _ in P.values()]); names = list(P); before = {}
    for k in sorted(mine['houses'], key=lambda k: -S[k][0][:, :, 1].mean()):
        if k not in P or not (S[k][1] == 0).any(): print('no outline or no walls:', k); continue
        p = P[k][0]; tri, kind, _ = S[k]; w = tri[kind == 0].reshape(-1, 3); ring = np.array(shapely.geometry.polygon.orient(p.simplify(.12)).exterior.coords); W += [[*(round(float(v), 2) for v in (*b, *a)), round(float(w[:, 2].min()) - 1, 1), round(float(w[:, 2].max()), 1)] for a, b in zip(ring, ring[1:])]
        if k in SPECIAL: continue
        runs = []
        for a, b in zip(ring[:-1], ring[1:]):
            L = math.dist(a, b); d = (b - a)/L; q = np.array([d[1], -d[0]]); m = Point((a + b)/2 + q*1.2); z = [ground(*(a + (b - a)*t + q*1.2)) for t in (.15, .5, .85)]
            open_ = place.SEEN.contains(Point((a + b)/2 + q*2)) and not any(names[j] != k for j in tree.query(m, 'intersects')) and sum(v is not None for v in z) > 1 and o.buffer(1.6).contains(m) and sum(not len(tree.query(Point((a + b)/2 + q*e), 'intersects')) for e in (2.5, 3.4)) == 2
            if not open_: runs.append(None)
            elif runs and runs[-1] and abs(runs[-1][2][0]*d[1] - runs[-1][2][1]*d[0]) < .1: runs[-1][1] = b
            else: runs.append([a, b, d])
        if len(runs) > 1 and runs[0] and runs[-1] and abs(runs[-1][2][0]*runs[0][2][1] - runs[-1][2][1]*runs[0][2][0]) < .1: runs[0][0] = runs.pop()[0]
        fr = []
        for j, (a, b, _) in enumerate(r for r in runs if r):
            L = math.dist(a, b)
            if L < 2.4: continue
            d = (b - a)/L; q = np.array([d[1], -d[0]]); z = [ground(*(a + (b - a)*np.clip(t, .02, .98) + q*.4)) for t in np.linspace(0, 1, 7)]; ok = [i for i, v in enumerate(z) if v is not None]; z = np.interp(range(7), ok, [z[i] for i in ok]); near = w[np.abs((w[:, :2] - a) @ q) < 1]; near = near if len(near) > 3 else w
            deep = min(min((g.length for g in getattr(back, 'geoms', [back]) if g.distance(Point(m - q*.2)) < .1), default=11.) for m in (a + (b - a)*t for t in (.05, .5, .95)) for back in [shapely.intersection(LineString([m - q*.2, m - q*40]), p)]);      # at both ends too: at a slanted corner the side walls would stick out of the house next door
            fr.append(dict(id=f'{k}_{j}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(float(v), 2) for v in z], top=round(float(np.percentile(near[:, 2], 85)), 2), deep=round(min(11., deep - .1), 1)))
        if not fr: continue
        for f in fr:
            for g in fr:
                if f is not g and math.dist(f['b'], g['a']) < .4:
                    u, v = (np.subtract(t['b'], t['a']) for t in (f, g))
                    if (u[0]*v[1] - u[1]*v[0])/math.hypot(*u)/math.hypot(*v) > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
        zs = [v for f in fr for v in f['z']]; top = max(f['top'] for f in fr); main_ = max(fr, key=lambda f: math.dist(f['a'], f['b'])); side = np.mean([f['a'][0] for f in fr]) > place.CX(fr[0]['a'][1]); own = {**look(k, top - np.mean(zs), before.get(side)), **FACTS.get(k, {})}; before[side] = own['plaster']
        for f in fr:
            f['base'] = round(max((max(f['z']) + min(f['z']))/2, max(f['z']) - 1.22), 2) if max(zs) - min(zs) > 2.4 else round(max((max(zs) + min(zs))/2, max(zs) - 1.22), 2); f['top'] = max(top if abs(f['top'] - top) < 4 else f['top'], round(max(f['z']) + 5.4, 2)); mine_ = {**own, **FACTS.get(f['id'], {})}
            if 'upper' not in FACTS.get(k, {}) and f['id'] not in FACTS: mine_['upper'] = max(1, round((f['top'] - f['base'] - 4.82)/3.45))
            if show: print(f['id'], round(math.dist(f['a'], f['b']), 1), f['a'], f['b'], 'z', f['z'][0], f['z'][-1], 'top', f['top'], 'upper', mine_['upper'], 'deep', f['deep'], mine_['plaster'], P[k][1].get('name', ''))
            q = fill(f, mine_)
            if k == 'w97035329': q['shops'] = [GATE(b) if i != len(q['bays'])//2 else [b, 1.3, 3.2, 'house'] for i, b in enumerate(q['bays'])]; q['floors'] = [[5.0 if i == 0 else v[0], 're', '', ''] for i, v in enumerate(q['floors'])]
            if not q.get('open'): q.pop('open', None)
            out.append(q)
    words(out); (H / 'data/walls.json').write_text(json.dumps(W, separators=(',', ':'))); A.shell(S, P, out); s = dict(np.load(H / 'cache/shell.npz')); n = np.cross(s['T'][:, 1] - s['T'][:, 0], s['T'][:, 2] - s['T'][:, 0]); m = s['T'].mean(1); flat = (np.abs(n[:, 2]) > .2*np.linalg.norm(n, axis=1)) & shapely.contains_xy(P['w97035329'][0].buffer(.4), m[:, 0], m[:, 1]); np.savez_compressed(H / 'cache/shell.npz', T=s['T'][~flat], C=s['C'][~flat])      # the bank's old roof hung over its carved front: bankhouse.py
    (H / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); return out
if __name__ == '__main__': o = main('--list' in sys.argv); print(len(o), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in o}), 'houses, floors', {n: sum(f['upper'] == n for f in o) for n in range(1, 9)})
