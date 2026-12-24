# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fronts of the Bica street for parts/chiado/rows.js -> data/houses.json, data/walls.json, cache/shell.npz.   $U parts/bica/fronts.py [--list]   then: node parts/chiado/rows.check.mjs parts/bica/data/houses.json
look() and main() are Rua da Madalena's (parts/madalena/houses.py of 23 Dec, 11:25), copied so that work there does not stop us; free space before a front 2.6 m instead of 4. FACTS: read off photos 399-402, 422, 423, 426, 461, 462, 467, 470; the rest is dealt out. The shared tool takes about a third of the light off: colours are lighter than the photos."""
import math, sys, zlib
import numpy as np
import place, study
import json, shapely
from shapely.geometry import LineString, Point, Polygon
import lines, study, rows as A
H = place.H; SPECIAL = {'w757671388'}          # station: models.py
import paving as _G
_s = np.linspace(_G.END, _G.gate(0), 20); STATION = Polygon(np.r_[_G.pt(_s, _G.HALL_L + .3)[:, :2], _G.pt(_s[::-1], _G.HALL_R - .3)[:, :2]])          # the open hall
W = 'f1efe6'; Y = 'f2dc8c'; PINK = 'efc0ba'
F = {
 'r1396073': dict(plaster='f0dc92', joinery='white', wear=.25, age='streaks', roof='tile', pitch=3.5, tiles=None),
 'w96592847': dict(plaster=W, joinery='green', wear=.35, age='damp', roof='tile', pitch=3.0), 'w96592771': dict(plaster=W, joinery='green', wear=.4, age='streaks', roof='tile'), 'w96592749': dict(plaster='efece2', joinery='green', wear=.45, age='streaks', roof='tile'),
 'w96592796': dict(plaster='eacb83', joinery='green', wear=.5, age='patches', roof='tile'), 'w243451469': dict(plaster=Y, joinery='white', wear=.45, age='streaks'), 'w243451482': dict(plaster='efe0a4', joinery='green', wear=.5, age='patches'), 'w243451524': dict(plaster='eee2cc', joinery='green', wear=.45, age='damp'),
 'w243451399': dict(plaster=PINK, joinery='green', wear=.35, age='streaks', roof='tile'), 'w1136027877': dict(plaster='ddd3c0', joinery='green', wear=.75, age='soot'), 'w243451500': dict(plaster='e6dcc9', joinery='green', wear=.6, age='damp'), 'w243451489': dict(plaster=W, joinery='green', wear=.4, age='streaks'),
 'w243451555': dict(plaster='f0d9c4', joinery='green', wear=.45, age='patches'), 'w243451498': dict(plaster='efe9da', joinery='white', wear=.4, age='streaks'), 'w243451394': dict(plaster='edd59a', joinery='green', wear=.5, age='damp'),
 'w317130983': dict(plaster='eebcae', joinery='green', wear=.65, age='patches'), 'w317130986': dict(plaster='e9b5ab', joinery='green', wear=.5, age='streaks'), 'w317130985': dict(plaster='a85a50', joinery='green', wear=.3, age='fresh', roof='tile'), 'w317130984': dict(plaster='f3b7bb', joinery='white', wear=.3, age='fresh', roof='tile'), 'w757671402': dict(plaster='f3b7bb', joinery='white', wear=.35, age='streaks', roof='tile'),
 'w271452808': dict(plaster=W, joinery='green', wear=.35, age='streaks', roof='tile'),
 'w757671391': dict(plaster='e4ebdc', joinery='white', wear=.3, age='streaks', roof='tile', tiles=[4, '5f8f78']),
 'w1378976013': dict(plaster='efe3c0', joinery='green', wear=.5, age='streaks'), 'w1378976012': dict(plaster='f0de9c', joinery='green', wear=.45, age='streaks'), 'w1378976011': dict(plaster='efcf96', joinery='green', wear=.5, age='patches'), 'w666306718': dict(plaster='e8c79a', joinery='green', wear=.55, age='damp'),
 'w666306719': dict(plaster='e6eef0', joinery='white', wear=.35, age='streaks'), 'w1378976030': dict(plaster='efe3d4', joinery='green', wear=.45, age='damp'), 'w1378976031': dict(plaster='eedccb', joinery='green', wear=.5, age='damp'),
 'w272456323': dict(plaster='f3c97c', joinery='green', wear=.25, age='fresh', roof='tile'), 'w272456331': dict(plaster=W, joinery='white', wear=.35, age='streaks', roof='tile'), 'w1136027875': dict(plaster='b0584e', joinery='white', wear=.3, age='streaks', roof='tile'), 'w1136027876': dict(plaster='efe8dc', joinery='green', wear=.45, age='streaks'),
 'w1378976015': dict(plaster='f1df8d', joinery='green', wear=.4, age='streaks'), 'w1378976016': dict(plaster='eae6da', joinery='green', wear=.5, age='damp'), 'w1378976017': dict(plaster='efd49a', joinery='green', wear=.45, age='patches'), 'w1378976018': dict(plaster='f2c67a', joinery='green', wear=.4, age='patches', roof='tile'),
 'w1378976019': dict(plaster='e3dccb', joinery='green', wear=.65, age='soot', roof='tile'), 'w1378976020': dict(plaster='f4d97f', joinery='green', wear=.3, age='streaks', roof='tile'), 'w1378976021': dict(plaster='f1ead9', joinery='green', wear=.45, age='streaks'), 'w757671397': dict(plaster='f2dfc6', joinery='green', wear=.35, age='damp', roof='tile'),
}
for v in F.values(): v.pop('tiles') if v.get('tiles', 1) is None else None
FACTS = F; A.FACTS, A.SPECIAL = FACTS, SPECIAL
_houses = A.houses; A.houses = lambda: {k: (t, np.where(c == 5, 0, c), f) for k, (t, c, f) in _houses().items()}          # 5: walls the city file marks apart, here ordinary ones
PLASTER = ['f1efe6', 'eee6d4', 'f0dda0', 'efc9b0', 'eedbb4', 'e6ecec', 'eebfae', 'f2d08c', 'e9e2d2', 'e3dfd2']
SHOPS = ['house', 'house', 'shutter', 'house', 'house', 'display', 'house']          # doors and closed shutters; hardly a shop
STONE = {'r1396073'}; FLAT = {'w96592847', 'w96592771', 'w96592749'}          # the only stone ground floor; the long white house: small windows, no balcony (426, 473)
def fill(f, own):
    """Low old houses: ground floor 3.1 m, floors of about 2.9 m counted from the measured eave; small sash windows, some with a balcony, doors on the slope."""
    z = np.array(f['z']); z = np.median([np.r_[z[0], z[:-1]], z, np.r_[z[1:], z[-1]]], axis=0); f['z'] = [round(float(v), 2) for v in z]          # single kerbs out; the floor really built needs no straightening, a straight line hung up to 4 m above it
    f['base'] = max(f['base'], min(f['z']))          # a fault taken out above must not leave the foot under the pavement
    L = math.dist(f['a'], f['b']); r = np.random.default_rng(zlib.crc32(f['id'].encode()) + 5); n = max(1, round(L/own.pop('pitch', 2.75))); g = L/n; f.update(own); house = f['id'].rsplit('_', 1)[0]; f['head'] = 'straight'; house in STONE or f.update(ground='plaster'); f['bays'] = [round((i + .5)*g, 2) for i in range(n)]; f['band'] = 3.1; room = f['top'] - f['base'] - 3.1 - .7; N = f['upper'] = max(1, round(room/2.9)); step = room/N; f['floors'] = []
    for i in range(N):
        z = 3.1 + i*step; k = ('fr', 'e', str(r.choice(['bars', 'lace']))) if step > 2.7 and house not in FLAT and r.random() < (.45 if i == 0 else .25) else ('re', '', '') if step > 2.9 else ('sg', '', ''); f['floors'].append([round(z + (.28 if k[0] == 'fr' else .8 if step > 2.8 else .6), 2), *k])
    if any(q[2] for q in f['floors']) and r.random() < .35: f['flowers'] = [i for i, q in enumerate(f['floors']) if q[2]][:2]
    if f['roof'] == 'mansard' or r.random() < .3: f['dorm'] = list(range(0, n, 2))
    door = int(r.integers(n)); w = min(1.5, g - .8); f['shops'] = [[b, *((1.1, 2.35, 'house') if i == door or (kind := str(r.choice(SHOPS))) == 'house' else (round(w, 2), 2.35, kind))] for i, b in enumerate(f['bays'])]
    a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/L; o = np.array([d[1], -d[0]]); at = lambda y: float(np.interp(np.clip(y/L, 0, 1), np.linspace(0, 1, len(f['z'])), f['z']))
    def hangs(s): g = A.ground(*(a + d*s[0] + o*.5)); return g is not None and max(at(s[0] - s[1]/2 - .2), at(s[0]), at(s[0] + s[1]/2 + .2)) - g > .45
    f['shops'] = [s for s in f['shops'] if not hangs(s)]          # no door more than 45 cm above the floor before it: plain wall there
    return f
_ground, _laser, _paulo = A.ground, study.scan('ground'), LineString(place.PAULO)
A.ground = lambda x, y: float(study.at(_laser, x - .54, y - .84)) if _paulo.distance(place.Point(x, y)) < 1.6 else _ground(x, y)          # the city's surface is 1 to 3 m wrong before the station
_z = np.load(H / 'cache/floors.npz'); _T = _z['T'].astype(float); _n = np.cross(_T[:, 1] - _T[:, 0], _T[:, 2] - _T[:, 0]); _built = lines.Height(_T[(_n[:, 2] > .3*np.linalg.norm(_n, axis=1) + 1e-9) & ~np.isin(_z['M'], ['steel', 'groove'])]); _map = A.ground
def built(x, y): v = float(_built([(x, y)])[0]); return v if np.isfinite(v) else _map(x, y)
A.ground = built          # doors stand on the floor that is really there (paving.py), which bends at the side lanes; the map only where we have none
TILE = ['5f8f78', '7d9fb5', 'c9b46a']
def look(k, tall, last):
    """What all fronts of one house share. last: plaster of the house next door."""
    r = np.random.default_rng(zlib.crc32(k.encode())); n = max(1, round((tall - 4.12 - .7)/3.45)); c = str(r.choice([p for p in PLASTER if p != last])); d = dict(plaster=c, upper=n, joinery=str(r.choice(['green', 'white', 'white', 'wine', 'brown'])), wear=round(float(r.uniform(.3, .7)), 2), age=str(r.choice(['streaks', 'patches', 'soot', 'damp', 'streaks'])), roof='mansard' if r.random() < .3 else 'tile', pitch=round(float(r.uniform(2.85, 3.3)), 2), ac=int(r.integers(0, 4)))
    if r.random() < .13: d['tiles'] = [n + 1, str(r.choice(TILE))]; d['wear'] = .25
    return d
def main(show=False):
    S = {k: (t, np.where(c == 4, 0, c), f) for k, (t, c, f) in A.houses().items()}; P, out, W = A.outlines(), [], []; mine = place.json.loads((H / 'data/outline.json').read_text()); o = Polygon(mine['outline']); tree = shapely.STRtree([p for p, _ in P.values()]); names = list(P); before = {}; near_ = shapely.unary_union([g for k, (g, *_) in place.feet().items() if k not in P])          # houses the map has no outline for
    x0, y0, x1, y1 = map(int, place.SEEN.bounds); eyes = [e for e in np.stack(np.meshgrid(np.arange(x0, x1, 4), np.arange(y0, y1, 5)), -1).reshape(-1, 2) if place.SEEN.contains(Point(e)) and not len(tree.query(Point(e), 'intersects'))]; eyes = np.array(eyes, float)
    def visible(m, q): v = eyes - m; r = np.linalg.norm(v, axis=1); return any(not len(tree.query(LineString([m, e]), 'intersects')) for e in eyes[(r < 70) & (v @ q > .15*r)])      # can a walker in the street see this wall
    for k in sorted(mine['houses'], key=lambda k: -S[k][0][:, :, 1].mean()):
        if k not in P or not (S[k][1] == 0).any(): print('no outline or no walls:', k); continue
        p = P[k][0]; tri, kind, _ = S[k]; w = tri[kind == 0].reshape(-1, 3); ring = np.array(shapely.geometry.polygon.orient(p.simplify(.12)).exterior.coords); W += [[*(round(float(v), 2) for v in (*b, *a)), round(float(w[:, 2].min()) - 1, 1), round(float(w[:, 2].max()), 1)] for a, b in zip(ring, ring[1:])]
        if k in SPECIAL: continue
        runs = []
        for a, b in zip(ring[:-1], ring[1:]):
            L = math.dist(a, b); d = (b - a)/L; q = np.array([d[1], -d[0]]); m = Point((a + b)/2 + q*1.2); z = [A.ground(*(a + (b - a)*t + q*1.2)) for t in (.15, .5, .85)]
            open_ = near_.distance(Point((a + b)/2 + q*.2)) > .5 and (place.SEEN.contains(Point((a + b)/2 + q*2)) or visible((a + b)/2 + q*.6, q)) and not any(names[j] != k for j in tree.query(m, 'intersects')) and sum(v is not None for v in z) > 1 and o.buffer(2).contains(m) and sum(not len(tree.query(Point((a + b)/2 + q*e), 'intersects')) for e in (1.5, 2.6)) == 2
            if not open_: runs.append(None)
            elif runs and runs[-1] and abs(runs[-1][2][0]*d[1] - runs[-1][2][1]*d[0]) < .1: runs[-1][1] = b
            else: runs.append([a, b, d])
        if len(runs) > 1 and runs[0] and runs[-1] and abs(runs[-1][2][0]*runs[0][2][1] - runs[-1][2][1]*runs[0][2][0]) < .1: runs[0][0] = runs.pop()[0]
        fr = []
        for j, (a, b, _) in enumerate(r for r in runs if r):
            L = math.dist(a, b)
            if L < 2.4: continue
            d = (b - a)/L; q = np.array([d[1], -d[0]]); n_ = max(7, math.ceil(L/.7) + 1); z = [A.ground(*(a + (b - a)*np.clip(t, .02, .98) + q*.25)) for t in np.linspace(0, 1, n_)]; ok = [i for i, v in enumerate(z) if v is not None]; z = np.interp(range(n_), ok, [z[i] for i in ok]); near = w[np.abs((w[:, :2] - a) @ q) < 1]; near = near if len(near) > 3 else w
            back = shapely.intersection(LineString([(a + b)/2 - q*.2, (a + b)/2 - q*40]), p); deep = min((g.length for g in getattr(back, 'geoms', [back]) if g.distance(Point((a + b)/2 - q*.2)) < .1), default=11.); fr.append(dict(id=f'{k}_{j}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(float(v), 2) for v in z], top=round(float(np.percentile(near[:, 2], 85)), 2), deep=round(min(11., deep - .1), 1)))
        if not fr: continue
        for f in fr:          # its simple box must not stand in the hall of the station
            a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/math.dist(a, b); q = np.array([d[1], -d[0]])
            while f['deep'] > .5 and Polygon([a, b, b - q*f['deep'], a - q*f['deep']]).intersects(STATION): f['deep'] = round(f['deep'] - .2, 1)
        for f in fr:
            for g in fr:
                if f is not g and math.dist(f['b'], g['a']) < .4:
                    u, v = (np.subtract(t['b'], t['a']) for t in (f, g))
                    if (u[0]*v[1] - u[1]*v[0])/math.hypot(*u)/math.hypot(*v) > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
        for f in fr:
            if f['a'][1] < -353 and f['b'][1] < -353 and f['a'][0] < f['b'][0] and max(f['z']) < -6: f['z'] = [-6.16]*len(f['z'])          # on Rua de Sao Paulo: the pavement of parts/alecrim
        zs = [v for f in fr for v in f['z']]; top = max(f['top'] for f in fr); main_ = max(fr, key=lambda f: math.dist(f['a'], f['b'])); side = np.mean([f['a'][0] for f in fr]) > place.CX(fr[0]['a'][1]); own = {**look(k, top - np.mean(zs), before.get(side)), **FACTS.get(k, {})}; before[side] = own['plaster']
        for f in fr:
            f['base'] = round(max((max(f['z']) + min(f['z']))/2, max(f['z']) - 1.22), 2) if max(zs) - min(zs) > 2.4 else round(max((max(zs) + min(zs))/2, max(zs) - 1.22), 2); f['top'] = max(top if abs(f['top'] - top) < 4 else f['top'], round(max(f['z']) + 5.4, 2)); mine_ = {**own, **FACTS.get(f['id'], {})}
            if 'upper' not in FACTS.get(k, {}) and f['id'] not in FACTS: mine_['upper'] = max(1, round((f['top'] - f['base'] - 4.82)/3.45))
            if show: print(f['id'], round(math.dist(f['a'], f['b']), 1), f['a'], f['b'], 'z', f['z'][0], f['z'][-1], 'top', f['top'], 'upper', mine_['upper'], 'deep', f['deep'], mine_['plaster'], P[k][1].get('name', ''))
            out.append(fill(f, mine_))
    (H / 'data/walls.json').write_text(json.dumps(W, separators=(',', ':'))); A.shell(S, P, out); (H / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); return out
if __name__ == '__main__':
    o = main('--list' in sys.argv); print(len(o), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in o}), 'houses, floors', {n: sum(f['upper'] == n for f in o) for n in range(1, 9)})
