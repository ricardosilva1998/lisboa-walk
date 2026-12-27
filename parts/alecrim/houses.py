# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""House rows: map outlines + our ground + facts from photos -> data/houses.json, built by parts/chiado/rows.js. After place.py.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/houses.py"""
import json, math, pathlib, random, sys
import numpy as np, shapely
from shapely.geometry import Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE), str(ROOT / 'parts/chiado')]
import fronts, place as P
import tiles
from osm import load
MODELLED = {'w95417232'}                                              # the church: church.py
# Facts from photos (numbers in NOTES.md); what no photo shows is dealt out by rows.js
FOUNTAIN = dict(plaster='f2dfa0', upper=3, eave=13.9, roof='mansard', dorm=[0, 1, 2, 3, 4], joinery='white')      # one long yellow front behind the fountain: three floors, then red mansard with a dormer over every window (655, 670)
H = {'w96356482': dict(**FOUNTAIN), 'w95417212': dict(band=3.05, floors=[], ac=0, plaster='e9dcc0'),
    'w96356477': dict(**FOUNTAIN), 'w96356476': dict(plaster='f3dfd6', upper=4, dorms=1), 'w96322633': dict(plaster='f1ebe0', upper=4, joinery='white'), 'w96322584': dict(plaster='f1cfc4', upper=4),      # 655, 720, 723, 1473
    'w708571910': dict(plaster='e8d6b0', joinery='green', age='streaks', wear=.5), 'w96897255': dict(plaster='e8d6b0', joinery='green', age='streaks', wear=.5), 'w96897248': dict(plaster='eec3b4', upper=4, joinery='white'), 'w96321720': dict(plaster='e6e8e6', upper=4, joinery='white'),      # 722, 723, 738, 1405
    'w96358481': dict(plaster='c8584c', upper=2, joinery='white', dorms=1, ac=0),      # the red corner house beyond the church, 721
    'w243451547': dict(plaster='f3f0e6', upper=4), 'w243451392': dict(plaster='c4c8d4', tiles=[1, '7f86a3'], upper=3), 'w243451543': dict(plaster='edbf3c', upper=3), 'w243451468': dict(plaster='f5f3ec', upper=4), 'w243451397': dict(plaster='e3b9ac', tiles=[3, 'b56f62'], upper=4), 'w243451452': dict(plaster='f5dc84', upper=4), 'w243451513': dict(plaster='e6a34a', upper=3, ac=0),      # 678, 739
    'w96358468': dict(plaster='d3dbe6', tiles=[2, '5f7cb0'], upper=3), 'w96358464': dict(plaster='ece5cf', upper=3), 'w96358438': dict(plaster='efe9dc'),      # south-west of the church, 633
    'w96592825': dict(plaster='b4cdeb', upper=4, joinery='white'), 'w96592805': dict(plaster='e8961f', upper=3, joinery='white'), 'w96592876': dict(plaster='e9d3bd', upper=3), 'w96592853': dict(plaster='f1efe8', upper=2, joinery='white'), 'w96592799': dict(plaster='f3f2ee'), 'w96322610': dict(plaster='bfe0e2', upper=5, joinery='white'), 'w96322577': dict(plaster='d9e6ee', upper=5),      # round the garden of Quintela, 1402, 1438, 1474
    'w96897264': dict(plaster='e9c982', upper=4, dorms=1), 'w96897260': dict(plaster='f1efe9', upper=4), 'w96897268': dict(plaster='ebcabc'), 'w96897245': dict(plaster='efcf7c'), 'w96897259': dict(plaster='efd68c'), 'w96322607': dict(plaster='efede7', upper=4, joinery='white'), 'w96322583': dict(plaster='e9e7df', age='fresh', wear=.15), 'w96322639': dict(plaster='e2cf94', age='patches', wear=.6),      # up both streets and the steps, geo-050, 061, 071, 072, 098
    'w96322622': dict(plaster='ebe4d3', stone='e6dfd0', base=23.5, band=3.4, pitch=4.15, floors=[[4.3, 're', None, 'lace'], [7.85, 'fr', 'e', 'lace']], shops=[[22.84, 2.4, 2.9, 'house'], [39.45, 1.5, 2.7, 'house'], [43.6, 1.7, 2.7, 'shutter']], ground='smooth', head='straight', joinery='white', rail='iron', age='streaks', wear=.3, ac=0)}      # Palácio Quintela, the rest of its front: palace.py
# No photo shows these fronts: the shades of the photographed neighbours (cream and ochre most, then rose, blue, white, pale green, tiles), never the same one twice side by side
G = dict(w96897239='d6dde4', w96897269='e6bba9', w96897243='c8d6c2', w96322588='dcab52', w569644955='b7cddd', w96322621='f1ebdd', w96322613='d3dbd0', w96322624='dfae9c', r19382183='efe2c0', w96322599='d8bf90', w96322642='c4d4e2', w96322591='dbe2e6', w96322587='f0e8d8',
    w96322586='d9b46c', w96322581='e7c5b2', w96592765='d5dfca', w96592792='e8c4b2', w96592819='dde3ea', w96592860='eedda8', w96592807='b8cedf', w96592855='f0ebe0', w96592774='e3b7a3', 
    w96356480='eadcb6', w96356490='c9d8e0', w96356485='f1ece2', w96356481='e7bda8', w96356491='ead08a', w96356486='dfe3df', w96356475='e9d8b2', w243451563='cfdcc8', w243451484='e8c0ae', w96358474='e6c9a0', w96358456='d9dee2', w96358444='edd8b4', w96358454='e2b6a2', w96358493='ebdfbf', r1394832='e8d9b4', w95417328='efe8da')
for k, c in G.items(): H.setdefault(k, {}).setdefault('plaster', c)
for k, t in dict(w96897239=[2, '4f6fa5'], w96322613=[1, '5c8a72'], w96322591=[3, '5b86ad'], w96592819=[1, '6477a8'], w96356486=[2, '819977'], w96358456=[1, '6d92a3']).items(): H[k]['tiles'] = t
YARD = set('w96322581_1 w96322581_2 w96322583_2 w96322599_0 w96322599_1 w96322642_0 w96322642_1 w96592825_2 w96358456_0 w96358456_4 w96358474_0 w96358474_1 w96358474_2 w96322584_2 w96592765_2 r1394832_2 r1394832_3 r1394832_4 r1394832_5 r1394832_6'.split())      # sides to a garden or a court, no street before them
OWN = {**{k: dict(shops=[], ground='plaster') for k in ('w96322581_3', 'w96322607_2', 'w96322583_0', 'w96322587_0')},      # sides to a passage or a steep lane: no shops, no doors
    'w96356476_1': dict(plaster='5e1c2a'), 'w708571910_1': dict(plaster='dea868', joinery='white'), 'w96897255_1': dict(plaster='dea868', joinery='white')}                                                               # the same for one front
# Ground floors (the tool alone gives every house the same stone arcade): what photos show, the rest dealt out house by house, never like the neighbour's
LOOK = {'w96897264': 'plaster', 'w96897260': 'smooth', 'w96322583': 'smooth', 'w96321720': 'plaster', 'w96358481': 'smooth', 'w96897248': 'plaster', 'w96592805': 'plaster', 'w96322610': 'plaster', 'w96322639': 'plaster', 'w243451547': 'stone', 'w243451392': 'granite', 'w243451543': 'plaster', 'w243451468': 'granite', 'w96356477': 'plaster', 'w96356482': 'plaster'}      # geo-098, 721, 723, 1402, geo-122, 678, 670
BUSY = 'clothes cafe shutter cakes display cafe souvenir shutter empty clothesd cakesd shutter'.split(); QUIET = 'house house shutter house display house shutter house cafe'.split(); LIVELY = 'cafe house display shutter clothes house cafe display house souvenir cakesd shutter'.split(); ALECRIM = shapely.LineString([(-536.8, -525.5), (-420.8, -261.9)])      # Rua do Alecrim: shops, bars and awnings between the doors (geo-098, cais-do-sodre 684)
AWNING = ('1b2742', '7a1f1d', '1f4a34', 'c9b27a')
def ground_floors(res):
    """band, ground, head and the openings; doors and shutters at corners, where a shop's room would come out of the other front."""
    mid = {}; [mid.setdefault(f['id'].rsplit('_', 1)[0], []).append(((f['a'][0] + f['b'][0]) / 2, (f['a'][1] + f['b'][1]) / 2)) for f in res]; got = {}
    for f in res:
        k = f['id'].rsplit('_', 1)[0]; own = random.Random(k); r = random.Random(f['id']); L = math.dist(f['a'], f['b'])
        if 'shops' in f or k in ('w95417212', 'w96322622'): continue
        if k not in got:
            near = {got[q][:2] for q in got if min(math.dist(a, b) for a in mid[k] for b in mid[q]) < 24}; look = LOOK.get(k)
            for _ in range(30):
                g = look or own.choice(['plaster', 'plaster', 'plaster', 'smooth', 'smooth', 'granite', 'stone']); band = own.choice([3.4, 3.6, 3.8, 4.0, 4.2])
                if (g, band) not in near and not (g == 'stone' and any(n[0] == 'stone' for n in near)): break
            got[k] = (g, band, own.random() < .82 if g != 'stone' else own.random() < .4, own.choice([2.6, 2.9, 3.2, 3.5]))
        g, band, straight, pitch = got[k]; lively = ALECRIM.distance(Point((f['a'][0] + f['b'][0]) / 2, (f['a'][1] + f['b'][1]) / 2)) < 14; busy = mid[k][0][1] < -300 and max(f['z']) < -4.5
        f['band'] = band; f['ground'] = {'stone': ''}.get(g, g); f['head'] = 'straight' if straight else 'cut'; f.setdefault('pitch', pitch); n = max(1, round(L / f['pitch'])); w = L / n; h = round(band - .8, 2); door = r.randrange(n); kinds = BUSY if busy else LIVELY if lively else QUIET; s = r.randrange(len(kinds)); shops = []
        for i in range(n):
            y = (i + .5) * w; corner = f.get('corner') and (f['corner'][0] and y < 2.6 or f['corner'][1] and L - y < 2.6); kind = 'house' if i == door and n > 1 else ('shutter' if r.random() < .5 else 'house') if corner else kinds[(s + i) % len(kinds)]
            wide = 1.15 if kind == 'house' else min(round(w - .85, 2), 1.35 if not (busy or lively) and r.random() < .6 else 2.1); q = [round(y, 2), max(.95, round(wide, 2)), h, kind]
            if (busy or lively) and kind in ('cafe', 'cakes', 'clothes', *(['display', 'souvenir'] if lively else [])) and r.random() < .55: q += [None, 'stone', round(r.uniform(.9, 1.3), 2), r.choice(AWNING)]
            elif lively and kind in ('cafe', 'clothes', 'souvenir', 'cakesd'): q[1], q[3] = 1.15, 'house'      # a furnished room only behind an awning: 17 of them round one point weighed 0.2 million triangles
            shops.append(q)
        f['shops'] = shops
def level(T, d):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]; T = T[np.abs(n) > 1e-3]; tree = shapely.STRtree(shapely.polygons(T[:, :, :2]))
    def z(x, y): r = [(np.linalg.solve(np.c_[T[i][:, :2], np.ones(3)], T[i][:, 2]) @ [x, y, 1]) for i in tree.query(Point(x, y), predicate='dwithin', distance=d)]; return float(np.median(r)) if r else math.nan
    return z
def main():
    A = load(); H_ = A[-1]; G = np.load(HERE / 'cache/ground.npz'); mine = level(G['T'], .35); X, K, *_ = tiles.read(P.STREETS.buffer(60).bounds); city = level(X[K != tiles.INDEX['kinds'].index('block')], .5)
    ground = lambda x, y: z if (z := mine(x, y)) == z else city(x, y)
    far = json.loads((ROOT / 'far/data/houses.json').read_text())['houses']; one = lambda g: shapely.geometry.polygon.orient(max(shapely.get_parts(g), key=lambda q: q.area)); ring = lambda g: [[round(a, 2), round(b, 2)] for a, b in one(g).exterior.coords]
    zone = P.STREETS.buffer(40); M = {k: dict(p=ring(g), tags={'building': 'yes'}) for k, (t, g) in H_.items() if 'building' in t and t['building'] not in ('roof', 'kiosk', 'kindergarten') and g.area > 15 and g.intersects(zone)}
    for i, t in A[3].items():
        if 'highway' in t and i in A[4] and A[4][i].intersects(zone): M[f's{i}'] = dict(p=[list(p) for p in A[4][i].coords], tags={**t, 'highway': 'footway' if t['highway'] == 'steps' else t['highway']})      # beside steps houses have fronts too
    M['salley'] = dict(p=[(-557, -477.5), (-590, -458.5)], tags={'highway': 'footway'})      # passage beside Largo dos Stephens, not on the map as a way
    (HERE / 'data').mkdir(exist_ok=True); fronts.M, fronts.ground, fronts.HERE = M, ground, HERE; fronts.OWN = [list(p) for p in zone.exterior.coords[:-1]]; res = []; own = set(P.MINE) - MODELLED
    for f in fronts.main():
        k = f['house']
        if k not in own or f['id'] in YARD: continue
        if f['id'] == 'w708571910_2': f['z'] = [-6.28] * 9      # its last metres stand beside the arch
        z = f['z']; ok = [i for i in range(9) if z[i] == z[i]]; step = .8 * math.dist(f['a'], f['b']) / 8
        for side in (0, -1):      # an end that rises or falls steeper than any stair is a yard or terrace behind the corner, not the street
            while len(ok) > 2 and abs(z[ok[side]] - z[ok[1 if side == 0 else -2]]) > step * abs(ok[side] - ok[1 if side == 0 else -2]): ok.pop(side)
        if len(ok) < 2: print('no street before', f['id'], f['a'], f['b'], len(ok)); continue
        z = [round(float(v), 2) for v in np.interp(range(9), ok, [z[i] for i in ok])]
        res.append(dict(id=f['id'], a=f['a'], b=f['b'], z=z, top=round(far[k][3] + .2, 2), **{**H.get(k, {}), **OWN.get(f['id'], {})}))
    for f in res:                                                    # a right-angled corner of one house: mouldings and roof run round it
        for g in res:
            if f is not g and f['id'].rsplit('_', 1)[0] == g['id'].rsplit('_', 1)[0] and f['b'] == g['a']:
                (a, b), (c, d) = ([(q['b'][i] - q['a'][i]) / math.dist(q['a'], q['b']) for i in (0, 1)] for q in (f, g))
                if a * d - b * c > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
    ground_floors(res); base = {}
    for f in res: base.setdefault(f['id'].rsplit('_', 1)[0], []).extend(f['z'])
    for f in res:
        z = base[f['id'].rsplit('_', 1)[0]]
        if max(z) - min(z) < 2.4: f['base'] = round(max((max(z) + min(z)) / 2, max(z) - f.get('band', 4.12) + 2.9), 2) if 'base' not in f else f['base']
    none = own - {f['id'].rsplit('_', 1)[0] for f in res}; print('houses without a front', none)
    (HERE / 'data/houses.json').write_text(json.dumps(res, separators=(',', ':'))); (HERE / 'data/fronts.json').unlink(missing_ok=True); return res
if __name__ == '__main__':
    o = main(); print(len(o), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in o}), 'houses')
    for f in o: print(f['id'], round(math.dist(f['a'], f['b']), 1), [round(v) for v in f['a'] + f['b']], f['z'][0], f['z'][-1], f['top'], f.get('base', ''))
