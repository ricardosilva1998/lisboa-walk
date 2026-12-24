# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The plain house rows: map outlines + ground of floor.py + the facts below -> data/houses.json, the list parts/chiado/rows.js builds (form: parts/chiado/NOTES.md).
uv run -q --with numpy --with shapely --with scipy --with triangle --with pillow --with mapbox_earcut python parts/restauradores/houses.py        check: node parts/chiado/rows.check.mjs parts/restauradores/data/houses.json
Facts from photos 118, 119, 162, 144; what no photo shows is dealt out by rows.js."""
import json, math, pathlib
import numpy as np
from shapely import LineString, Point, Polygon, box, unary_union
import plan
from square import road, KERB
HERE = pathlib.Path(__file__).resolve().parent
OTHER = 'w77473968 w96188732 w96188746 w96192142 w96299654 w96299630 w96299598 w96530649 w663347630 w696491837 r9583723 w96301724 w664138736 w96188736 w96188737 w96530642'.split()      # built by hand (eden, foz, condes, backs, station, obelisk, avenida, boulevard, north), the theatre, or not a house
rows = lambda n, z0, step, *k: [[round(z0 + i * step, 2), *(k[i] if i < len(k) else k[-1])] for i in range(n)]
FR, FC, RE, LO = ('fr', 'e', 'bars'), ('fr', 'c', 'lace'), ('re', '', '', ''), ('lo', '', '', '')
H = {
 # the next six end at `top` with a flat line: east.py builds the top floor, roof and corner pieces on it (heights: photo 118 solved with the map, laser)
 'r1389359': dict(plaster='e6bfa8', stone='e4dccb', joinery='white', roof='parapet', age='streaks', pitch=2.87, band=4.9, top=22.33, floors=lambda e: [[e - 11.5, 're', '', '', 'shut'], [e - 7.5, 're', '', '', 'shut'], [e - 3.5, 're', '', '', 'shut']]),
 'w96299604': dict(plaster='dcd4c2', upper=4), 'w96299606': dict(plaster='bfa68c', tiles=[1, '9d8167'], joinery='white', rail='green', upper=4, floors=lambda e: rows(4, 4.5, (e - 5.0) / 4, FC), dorms=1, stone='ddd5b8', age='streaks'),
 'w96299615': dict(plaster='b98a62', tiles=[1, '8d6440'], joinery='white', rail='green', upper=4, dorms=1, stone='ddd5b8', age='streaks'), 'w96299626': dict(plaster='e6e0cf', upper=4), 'w96299642': dict(plaster='d9c79f', upper=4), 'w96390010': dict(plaster='e8e4da', upper=4, joinery='white'),
 'w96390009': dict(plaster='8396cf', tiles=[2, '6c84c4'], joinery='white', roof='parapet', top=19.55, floors=lambda e: ([[4.5, *RE]] if e > 17 else []) + [[e - q, *FC] for q in (10.8, 7.2, 3.6)], age='fresh', stone='e8e1cf'),
 'w96390014': dict(plaster='ece9e2', upper=4, joinery='green', floors=lambda e: rows(4, 4.5, (e - 5.2) / 4, FR, FR, ('fr', 'c', 'bars')), age='fresh'),
 'w96390007': dict(plaster='ead79a', upper=4, joinery='white', floors=lambda e: rows(4, 4.5, (e - 5.2) / 4, FR), quoin=1, age='streaks'),
 'w96390024': dict(plaster='cfd3d4', joinery='white', roof='parapet', top=23.76, floors=lambda e: [[4.35, *FC], [8.35, *RE], [11.7, 'fr', 'low', 'bars'], [15.9, *RE]], age='streaks'),
 'w96390012': dict(plaster='a9835f', tiles=[1, 'a47a56'], joinery='white', roof='parapet', top=16.15, bays=[1.3, 3.9, 6.55, 9.25, 11.95], floors=lambda e: [[4.35, *FC], [8.0, *RE]]),
 'w96390025': dict(plaster='e9dfc2', joinery='white', roof='parapet', top=16.87, bays=[2.2, 4.9, 7.6, 10.2, 12.8], floors=lambda e: [[4.3, *FC], [7.9, 'fr', 'low', 'bars']], stone='e8e1cf'),
 'w96390031': dict(plaster='ebe8e0', joinery='white', roof='attic', top=21.83, floors=lambda e: [[e - 12.3, 'fr', ''], [e - 7.3, *RE], [e - 3.4, *RE]], age='fresh', stone='e8e1cf'),
 'w96390031_1': dict(floors=lambda e: [[e - 12.3, 'fr', ''], [e - 7.3, 're', '', '', '', [5.4, 7.8]], [e - 3.4, 're', '', '', '', [5.4, 7.8]]]),
 'w96192104': dict(plaster='ddd0b4', upper=5, joinery='white', roof='mansard', dorms=1), 'w96192134': dict(plaster='c98f78', upper=4, joinery='white'),
 'w96192123': dict(plaster='e3dcc8', upper=3, joinery='wine'), 'w96390018': dict(plaster='e6d3ae', upper=3, joinery='white'), 'w96390000': dict(plaster='d8c79a', upper=4), 'w96390017': dict(plaster='e8e4da', upper=2),
 'w96390030': dict(plaster='e3dcc8', upper=1, joinery='green'), 'w96390032': dict(plaster='e5dfcd', upper=4), 'w96299655': dict(plaster='ddd3bd', upper=3), 'w96299641': dict(plaster='d9c9a8', upper=3),
 # the block between Rua 1º de Dezembro and the Largo (photos 509, 1221, 848, 859): yellow, red roof, eaves by the laser; on the Largo the two middle houses stand 3 m behind their low wing (largo.py)
 **{k: dict(plaster=c, joinery='white', stone='e4dccb', age='streaks', top=15.8, upper=3) for k, c in (('w96293783', 'e2c47c'), ('w96293797', 'e6d2a0'), ('w96293801', 'ece3cf'), ('w96293787', 'e2c47c'))}}
# Rua 1º de Dezembro, east side: the houses are Rossio's west row (parts/west), whose backs are only a painted wall at x -69.3; a thin front of ours stands 42 cm before it (doors and shutters lie up to 36 cm deep), as high as that wall (photo 848: long iron balcony on the first floor, tall windows, grey plaster, stone ground floor)
REAR = {'w96151193': ('d5d3c9', 18.1), 'w96151194': ('cfcfc8', 19.3), 'w96151195': ('d9d2c0', 17.9), 'r9696045': ('cdcfcc', 17.8), 'w95408980': ('d8d6cd', 17.9)}
H |= {k: dict(plaster=c, joinery='white', stone='cfcabd', age=('streaks', 'soot')[i % 2], roof='parapet', deep=.5, top=t, floors=lambda e: [[4.5, 'fr', 'c', 'bars'], *[[e - q, *RE] for q in (9.3, 6.1, 3.0)]]) for i, (k, (c, t)) in enumerate(REAR.items())}
DEEP = {'w96390002_0': 3.2, 'w96390003_0': 4, 'w96390032_1': 3}      # metres; at 11, as all others, the first one's chimney stands beside its roof and the other two stick out into the street behind them
BACK = {'w96293797': 3., 'w96293801': 3.}      # metres the front on the Largo stands behind the map's outline, laser
TOP = {'w96390007': 22.5, 'w96390014': 24.}      # laser, place.py
# The house code strews its chimneys by chance, and `wear` moves that chance on. With these values, hardly different from the ones drawn, no chimney stands in the joint of two roofs at a street corner (near.check.mjs looks)
for k, wear in {'w96299595_1': .46, 'w96299600_1': .311, 'w96299613_0': .162, 'w96299615_0': .289, 'w96299655_0': .274, 'w96390007_1': .144, 'w96293783_0': .18, 'w96293783_1': .18, 'w96293783_2': .18}.items(): H[k] = dict(wear=wear)
def main():
    import largo; p = plan.plan(); south = largo.region(p['region']); end = box(-98.4, 3., -76.4, 5.); whole = unary_union([p['region'], south, end]); level = largo.tops(p['region']); own = lambda q: largo.graded([q[0]], [q[1]])[0] + KERB if end.contains(Point(q)) else level(q) if south.buffer(.8).contains(Point(q)) else road(*q) + KERB * up.contains(Point(q))
    far = json.loads((plan.ROOT / 'far/data/houses.json').read_text()); far = far.get('houses', far); up = p['up'].buffer(.3); out = []      # end: the block's south end looks onto the simple city
    for k, v in p['M']['areas'].items():
        if 'building' not in v['tags'] or v['tags']['building'] == 'roof' or k in OTHER: continue
        r = [tuple(q) for q in v['ring']]; r = r[:-1] if r[0] == r[-1] else r
        if Polygon(r).area < 30: continue
        r = r if Polygon(r).exterior.is_ccw else r[::-1]; runs = []
        for a, b in zip(r, r[1:] + r[:1]):                         # edges that look onto our floor; straight neighbours become one front
            L = math.dist(a, b); d = ((b[0] - a[0]) / max(L, .01), (b[1] - a[1]) / max(L, .01))
            if L < 1.5 or not whole.contains(Point((a[0] + b[0]) / 2 + d[1] * 1.2, (a[1] + b[1]) / 2 - d[0] * 1.2)): continue
            if runs and runs[-1][1] == a and abs(runs[-1][2][0] * d[1] - runs[-1][2][1] * d[0]) < .12: runs[-1] = (runs[-1][0], b, d)
            else: runs.append((a, b, d))
        if k in REAR: runs = [((q[0][0] - .22, min(q[0][1], 86.6)), (q[1][0] - .22, q[1][1]), q[2]) for q in runs if max(q[0][0], q[1][0]) < -69]
        h = far.get(k[1:]) or far.get(k); top = TOP.get(k) or H.get(k, {}).get('top') or (h[3] if h else None)
        if top is None: print('no height for', k); continue
        base = None
        for i, (a, b, d) in enumerate(runs):
            L = math.dist(a, b); z = [round(float(own(np.array(a) + (np.array(b) - a) * t + np.array([d[1], -d[0]]) * .7)), 2) for t in np.linspace(.02, .98, 9)]
            if k == 'w96390009' and i == 0: z = [max(q, 4.0) for q in z]      # its rooms stay level with the terrace; beside the stair stands a plain wall (square.py, photo 119)
            f = H.get(k, {}) | H.get(f'{k}_{i}', {}); f.pop('top', None); n = max(1, round(L / f.get('pitch', 3.1))); lo, hi = min(z), max(z); base = round(max((lo + hi) / 2, hi - 1.22), 2); e = top - base
            if e < 5.6: e = 5.6; top = base + e                  # one-storey sheds: the house code needs a floor above the shop
            if f.pop('dorms', 0) and L > 6: f['dorm'] = list(range(0, n, 2 if n > 6 else 1))
            if k in REAR: f['shops'] = [[round((i + .5) * L / n, 2), *((1.3, 3.0, 'house') if i % 4 == 1 else (1.75, 2.9, 'shutter')), ''] for i in range(n)]      # doors and shutters: a shop window would show the painted wall behind it; photo 848 has grilles and doors there too
            if callable(f.get('floors')): f['floors'] = [[round(q[0], 2), *q[1:]] for q in f['floors'](e)]; f.pop('upper', None)
            if e < 8.5: f['upper'] = 1
            if k == 'w96390009' and i == 0: f['shops'] = [[y, 2.2, 3.0, s, '', 0, 1.5, '1b2338'] for y, s in ((1.5, 'cafe'), (4.4, 'cafe'), (7.4, 'cafe'), (10.4, 'display'), (13.1, 'display'))]
            a_, b_ = a, b
            if k in BACK and a[0] < -98 and b[0] < -98: a_, b_ = (tuple(np.array(q) - np.array([d[1], -d[0]]) * BACK[k]) for q in (a, b))
            c = [any(q[1] == a and q[2][0] * d[1] - q[2][1] * d[0] > .8 for q in runs), any(q[0] == b and d[0] * q[2][1] - d[1] * q[2][0] > .8 for q in runs)]
            out.append(dict(id=f'{k}_{i}', a=[round(q, 1) for q in a_], b=[round(q, 1) for q in b_], z=z, base=base, top=round(top, 1), **({'corner': c} if any(c) else {}), **({'deep': 8} if a_ != a else {'deep': DEEP[f'{k}_{i}']} if f'{k}_{i}' in DEEP else {}), **f))
    theirs = [(LineString([f['a'], f['b']]), f['id']) for f in json.loads((HERE.parent / 'sao_domingos/data/houses.json').read_text())]      # Sao Domingos builds some corners of the side streets: their front stays, ours goes
    out = [f for f in out if not any(LineString([f['a'], f['b']]).buffer(1.2, cap_style='flat').intersection(q).length > .7 * min(q.length, math.dist(f['a'], f['b'])) for q, _ in theirs)]
    (HERE / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); return out
if __name__ == '__main__': o = main(); print(len(o), 'fronts,', round(sum(math.dist(f['a'], f['b']) for f in o)), 'm; without facts:', sorted({f['id'].split('_')[0] for f in o} - set(H)))
