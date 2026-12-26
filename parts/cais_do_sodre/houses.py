# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain house rows round the square, Pink Street and Rua do Alecrim: map + my ground + facts from photos -> data/houses.json, built by parts/chiado/rows.js. After plan.py.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/cais_do_sodre/houses.py"""
import json, math, pathlib, sys
import numpy as np, shapely
from shapely.geometry import Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE), str(ROOT / 'far'), str(ROOT / 'parts/chiado')]
import plan, fronts
G = np.load(HERE / 'cache/ground.npz'); T = G['T0']; T = T[np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-3]; TREE = shapely.STRtree(shapely.polygons(T[:, :, :2]))
OUTSIDE = set('w96358435 w96358477 w96358494 w96356478 w96356477 w96356482 w96356476'.split())      # no row: no street of ours in front, or a public building
# Facts from photos c244, c336 (square), c563, c538 (Pink Street), c478; what no photo shows is dealt out by rows.js
H = {
    'w96358489': dict(plaster='dfb0a6', upper=4, joinery='white', wear=.3), 'w96358446': dict(plaster='e6b9b4', upper=4, dorm=[0, 2, 4], joinery='green', quoin=1), 'w96322595': dict(plaster='bcd3df', upper=5, dorm=[0, 2, 4], joinery='white', age='fresh', quoin=1),
    'w96322611': dict(plaster='e3bfb6', upper=4, joinery='white'), 'w96322589': dict(plaster='e4ddcb', upper=4), 'w96322627': dict(plaster='ddcdb4', upper=4), 'w96319741': dict(plaster='ebe8e0', upper=5, joinery='white', dorm=[0, 1, 2]), 'w96319695': dict(plaster='ebe8e0', upper=5, joinery='white'), 'w96319761': dict(plaster='e9e5da', upper=5, joinery='white'),
    'w310182764': dict(plaster='7ea9c4', upper=5, joinery='white', age='fresh', quoin=1), 'w96321672': dict(plaster='d99a92', upper=4, joinery='white'), 'w96358442': dict(plaster='cfcabf', upper=5), 'w96358465': dict(plaster='d9cba0', upper=5, age='streaks', wear=.6), 'w96358448': dict(plaster='b9bcb6', upper=5), 'w96358452': dict(plaster='e6dcc4', upper=5), 'w96358443': dict(plaster='e2d6bb', upper=5), 'tri': dict(plaster='d8bf86', upper=4),
}
ON_RAMP = ('w96321715_0', 'w310182764_1', 'tri_2')      # their foot is on Rua do Alecrim, not on the lane under the arch
SQUARE = ('w96358446_0', 'w96358446_1', 'w96322595_0', 'w96322611_0', 'w96322589_0', 'w96322627_0', 'w96319741_1', 'w96319695_0', 'w96319761_0', 'w96358465_0')      # photo c244: big dormers, iron balconies and awnings on the first floor
PINK_SW = ('w96358465_1', 'w96358448_0', 'w96358442_2')                # long dark green awnings on the Rio Grande side (photos c543, c575), no lettering: the name would be a brand
PINK_ALL = PINK_SW + ('w96358443_2', 'w96321672_0', 'w310182764_0', 'tri_0')      # balconies almost all along (photo c563)
def dress(f):
    """Floors, dormers and awnings in the words of parts/chiado/rows.js, which else deals them out by chance."""
    k, L, z = f['id'], math.dist(f['a'], f['b']), f['z']; n = max(1, round(L / 3.1))
    if k not in SQUARE + PINK_ALL: return
    eave = f['top'] - f.get('base', max((max(z) + min(z)) / 2, max(z) - 1.22)); up = f.get('upper') or max(1, round((eave - 4.72) / 3.3)); step = (eave - 4.87) / up; bal = (0,) if k in SQUARE else (0, 1)
    floors = []
    for i in range(up):
        tall = step > 2.9 if i in bal else step > 3.25 and not (i == up - 1 and up > 2)
        floors.append([round(4.12 + (.28 if tall else .85 if step > 2.9 else .6) + i * step, 2), 'fr' if tall else 're' if step > 2.9 else 'sg', 'c' if i in bal and tall else None, 'lace'])
    f['floors'] = floors
    if k in SQUARE: f.update(roof='mansard', dorm=list(range(0, n, 2)))
    if k in PINK_SW or k.startswith(('w96358446', 'w96322611')):
        cloth = '1f3d2c' if k in PINK_SW else 'e8e2d4'
        f['shops'] = [[round((i + .5) * L / n, 2), round(min(2.2, L / n - .85), 2), 3.2, ('cafe', 'display', 'clothesd')[i % 3], None, 'awning', 1.1, cloth] for i in range(n)]
def ground(x, y):
    z = [np.linalg.solve(np.c_[T[i][:, :2], np.ones(3)], T[i][:, 2]) @ [x, y, 1] for i in TREE.query(Point(x, y), predicate='dwithin', distance=.4)]; return float(min(z)) if z else math.nan      # the lower one: beside the ramp the house stands on the lane
def main():
    B = plan.buildings(); out = Polygon(plan.OUT); far = json.loads((ROOT / 'far/data/houses.json').read_text())['houses']; mine = {}
    for k, g in B.items():
        if k in plan.OURS or k in OUTSIDE or not g.centroid.within(out) or g.centroid.y < -676 or g.area < 90 or g.centroid.x < -680: continue
        mine[k] = shapely.geometry.polygon.orient(g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda q: q.area))
    ring = lambda g: [[round(a, 2), round(b, 2)] for a, b in g.exterior.coords]; allb = {k: g for k, g in B.items() if k not in mine and k != 'w708571908' and g.geom_type == 'Polygon'}
    from osm import load
    A = load(); M = {k: dict(p=ring(g), tags={'building': 'yes'}) for k, g in {**mine, **allb}.items()}; M['tri'] = dict(p=ring(shapely.geometry.polygon.orient(Polygon(plan.TRIANGLE))), tags={'building': 'yes'})
    for i, t in A[3].items():
        if 'highway' in t and i in A[4] and A[4][i].intersects(out): M[f's{i}'] = dict(p=[list(p) for p in A[4][i].coords], tags=t)
    fronts.M, fronts.ground, fronts.HERE, own = M, ground, HERE, set(mine) | {'tri'}; (HERE / 'data').mkdir(exist_ok=True)
    fronts.OWN = [list(p) for p in out.buffer(1).exterior.coords[:-1]]; rows = [f for f in fronts.main() if f['house'] in own]; res = []
    for f in rows:      # its middle is more than 11 m from a mapped street (the square lies before it), so fronts.py left out 16 m of it; fronts.check.py looks for more
        if f['id'] == 'w96358485_0': a, b = np.array((-677.62, -598.78)), np.array(f['b']); d = (b - a) / math.dist(a, b); f.update(a=tuple(a.tolist()), z=[round(ground(*(a + (b - a) * t / 8 + .3 * np.array((d[1], -d[0])))), 2) for t in range(9)])
    was = {f['id']: f['z'] for f in json.loads((HERE / 'data/houses.json').read_text())}
    for f in rows:
        k = f['house']
        if k == 'w96322595' and math.dist(f['a'], f['b']) < 4: continue      # a light well
        if f['id'] in ON_RAMP: f['z'] = [round(float(plan.ramp_z([[a + (b - a) * t / 8 for a, b in zip(f['a'], f['b'])]])[0]) + .12, 2) for t in range(9)]
        if any(v != v for v in f['z']) and f['id'] in was: f['z'] = was[f['id']]      # its pavement belongs to a neighbouring place now: the heights of before
        z = [v for v in f['z'] if v == v]
        if len(z) < 9: print('no ground', f['id'], f['a'], f['b'], len(z)); continue
        res.append(dict(id=f['id'], a=f['a'], b=f['b'], z=f['z'], top=round((far[k][3] if k in far else 12.9) + .2, 2), **H.get(k, {})))
    for f in res:                                                    # a right-angled corner of one house: mouldings and roof run round it, and no side wall stands there. Sharp tips: prepare() in parts/chiado/rows.js, for every place
        for g in res:
            if f is not g and f['id'].rsplit('_', 1)[0] == g['id'].rsplit('_', 1)[0] and f['b'] == g['a']:
                (a, b), (c, d) = ([(q['b'][i] - q['a'][i]) / math.dist(q['a'], q['b']) for i in (0, 1)] for q in (f, g))
                if a * d - b * c > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
    base = {}
    for f in res: base.setdefault(f['id'].rsplit('_', 1)[0], []).extend(f['z'])
    for f in res:
        z = base[f['id'].rsplit('_', 1)[0]]
        if max(z) - min(z) < 2.4: f['base'] = round(max((max(z) + min(z)) / 2, max(z) - 1.22), 2)
    for f in res: dress(f)
    # w96321717, between the viaduct and the lane (photos c702, c709: pale lilac, stone piers with shops on the lane, two floors of doors with single iron balconies, arched windows, plain ones; c738). Its ground floor on the viaduct is the second floor on the lane.
    C = [(-545.5, -559.8), (-528.5, -574.4), (-516.2, -559.8), (-537.4, -542.0)]; up, top = 2.95, round(far['w96321717'][3] + .2, 2); step = (top - up - 4.87) / 4; H4 = [round(4.12 + .45 + i * step, 2) for i in range(4)]
    look = dict(top=top, plaster='dcd8e2', joinery='white', age='fresh', wear=.2, head='cut'); high = [[H4[0], 'sg', None, 'lace'], [H4[1], 'sg', None, 'lace'], [H4[2], 're', None, 'lace'], [H4[3], 're', None, 'lace']]; lane = -6.22
    n = 7; w = math.dist(C[0], C[1]) / n; res += [
        dict(look, id='w96321717_0', a=C[0], b=C[1], z=[-6.29, -6.23, -6.22, -6.21, -6.2, -6.17, -6.12, -6.09, -6.1], base=lane, corner=[True, False], floors=[[4.4, 'fr', 'e', 'lace'], [round(up - lane + .1, 2), 'fr', 'e', 'lace'], *[[round(h + up - lane, 2), *q] for h, *q in high]],
             shops=[[round((i + .5) * w, 2), 1.4 if i == 3 else 2.2, 3.2, ('display', 'cafe', 'shutter', 'house', 'cakes', 'display', 'clothesd')[i]] for i in range(n)]),
        dict(look, id='w96321717_2', a=C[2], b=C[3], z=[2.01, 2.1, 2.19, 2.28, 2.37, 2.46, 2.55, 2.64, 2.82], base=up, corner=[False, True], floors=high), dict(look, id='w96321717_3', a=C[3], b=C[0], z=[3.07, 3.06, 3.03, 2.95, 2.9, 2.9, 2.9, 2.9, 2.9], base=up, corner=[True, True], floors=high)]
    # its two neighbours down the lane (photos c702, c709: pale cream, green windows, long iron balconies on two floors and again under the roof), with their backs on the street above
    P, Q = [(-528.5, -574.4), (-520., -581.7), (-507.7, -567.1), (-516.2, -559.8)], [(-520., -581.7), (-505.7, -593.2), (-498.5, -574.8), (-507.7, -567.1)]
    for k, c, col, dorm, low, high_, n in (('w96321684', P, 'e4dcc0', [1, 2], [-6.1] * 9, [1.93, 1.95, 1.97, 1.98, 2., 2.03, 2.06, 2.09, 2.11], 4), ('w96321686', Q, 'd9cfae', [0, 2, 4], [-6.09, -6.09, -6.08, -6.07, -6.07, -6.07, -6.06, -6.06, -6.05], [1.81, 1.82, 1.83, 1.85, 1.87, 1.88, 1.9, 1.92, 1.93], 6)):
        top = round(far[k][3] + .2, 2); step = (top - up - 4.87) / 3; H3 = [round(4.12 + .45 + i * step, 2) for i in range(3)]; w = math.dist(c[0], c[1]) / n; look = dict(top=top, plaster=col, joinery='green', wear=.35, age='streaks')
        res += [dict(look, id=k + '_0', a=c[0], b=c[1], z=low, base=lane, roof='mansard', dorm=dorm, corner=[False, False], floors=[[4.4, 'fr', 'c', 'lace'], [round(up - lane + .1, 2), 'fr', 'c', 'lace'], *[[round(h + up - lane - (.25 if bal else 0), 2), q, bal, 'lace'] for h, q, bal in zip(H3, ('sg', 'sg', 'fr'), (None, None, 'c'))]],
                     shops=[[round((i + .5) * w, 2), 1.4 if i == n // 2 else 2.0, 3.2, ('display', 'cakes', 'house', 'cafe', 'shutter', 'clothesd')[i] if i != n // 2 else 'house'] for i in range(n)]),
                dict(look, id=k + '_2', a=c[2], b=c[3], z=high_, base=2.0, corner=[False, False], floors=[[h, 'sg', None, 'lace'] for h in H3])]
    (HERE / 'data/houses.json').write_text(json.dumps(res, separators=(',', ':'))); (HERE / 'data/fronts.json').unlink(missing_ok=True); json.dump(sorted(own - {'tri'}), open(HERE / 'cache/rows.json', 'w')); return res
if __name__ == '__main__':
    o = main(); print(len(o), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in o}), 'houses')
    for f in o: print(f['id'], round(math.dist(f['a'], f['b']), 1), [round(v) for v in f['a'] + f['b']], f['z'][0], f['z'][-1], f['top'], f.get('base'), f.get('corner', ''))
