# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""data/yard.json: paving for the yard behind the passage of w98544542 (gate in fronts.py) and for the gap between the houses at s 567 on the west side: the simple city's bare ground there, piece by piece, 3 cm higher, up to the houses round it. near.js lays av_sett on it in the full version.
python yard.py <tiles> <index.json> [other tiles, other index.json: only compares the heights]"""
import json, pathlib, sys
import numpy as np, shapely
from shapely import Point, Polygon, box
HERE = pathlib.Path(__file__).parent; YARDS, UP = (((-146., 571.), (-215, 500, -85, 720)), ((-395., 1007.), (-440, 985, -380, 1035))), .03      # a point in it, how far it may reach
def city(tiles, index, ROOM):
    s = (HERE / 'cache/edgecity.py').read_text(); s = s[:s.index('ring=reg.exterior')]; a = 'x0,y0=rx.min(0)-5; x1,y1=rx.max(0)+5'; assert a in s; s = s.replace(a, f'rx=np.array([[{ROOM[0]},{ROOM[1]}],[{ROOM[2]},{ROOM[3]}]],float); ' + a)
    was = sys.argv; sys.argv = ['x', tiles, index]; g = {'__file__': str(HERE / 'cache/edgecity.py')}; exec(s, g); sys.argv = was; return g
def flat(g, kinds): m = np.isin(np.array(g['K'])[g['KD']], kinds); return g['X'][m]
if __name__ == '__main__':
    out = []
    for AT, ROOM in YARDS:
        g = city(*sys.argv[1:3], ROOM); T = flat(g, ['block', 'path']); P = shapely.polygons(T[:, :, :2]); houses = shapely.unary_union([Polygon([tuple(map(float, np.ravel(g['xy'](*c)))) for c in h.exterior.coords]).buffer(0) for h in g['p']['H'].values()])
        yard = shapely.unary_union(P).buffer(.02).intersection(box(*ROOM)).difference(houses.buffer(-.05)).buffer(-.4).buffer(.4, join_style='mitre'); yard = next(q for q in shapely.get_parts(yard) if q.contains(Point(AT)))
        for t, q in zip(T, P):
            for c in shapely.get_parts(shapely.intersection(q, yard)):
                if c.geom_type != 'Polygon' or c.area < 1e-3: continue
                n = np.cross(t[1] - t[0], t[2] - t[0])
                if abs(n[2]) < .3 * np.linalg.norm(n): continue
                z = lambda x, y: t[0, 2] - (n[0] * (x - t[0, 0]) + n[1] * (y - t[0, 1])) / n[2] + UP; r = np.array(shapely.geometry.polygon.orient(c, 1).exterior.coords[:-1])
                for i in range(1, len(r) - 1): out.append([round(float(v), 3) for k in (0, i, i + 1) for v in (*r[k], z(*r[k]))])      # a triangle cut by the yard: convex except at house corners, there the overlap lies under the house
        print('yard m2', round(yard.area), 'box', [round(v) for v in yard.bounds], 'open to', [round(v, 1) for v in yard.exterior.difference(houses.buffer(.6)).bounds], 'triangles so far', len(out))
    import place; way = shapely.unary_union([Polygon([np.ravel(g['xy'](*q)) for q in place.gate(f).exterior.coords[:-1]]).buffer(.3, join_style='mitre') for f in json.loads((HERE / 'data/houses.json').read_text()) if f.get('gate')])
    out += [[round(v + (.012 if i % 3 == 2 else 0), 3) for i, v in enumerate(t[:9])] for t in json.loads((HERE / 'data/things.json').read_text())['gaps'] if t[9] == 2 and way.contains(Point(sum(t[:9:3]) / 3, sum(t[1:9:3]) / 3))]      # the same stones through the passage
    print('triangles', len(out), 'KB', len(json.dumps(out)) // 1024)
    if len(sys.argv) > 4:
        import scipy.spatial as sp; h = city(*sys.argv[3:5], YARDS[0][1]); at = h['at']; o = np.array(out).reshape(-1, 3); o = np.unique(o.round(2), axis=0); d = []
        for x, y, z in o[::3]:
            v = at(h['X'], h['T'], (x, y)); v and d.append((min(v, key=lambda q: abs(q - z)) - (z - UP), x, y))
        d.sort(key=lambda q: -abs(q[0])); print('other build, height differs', len(d), 'points, worst', [[round(float(v), 2) for v in q] for q in d[:6]], 'over 2 cm', sum(abs(q[0]) > .02 for q in d))
    else: (HERE / 'next/data').mkdir(exist_ok=True); (HERE / 'next/data/yard.json').write_text(json.dumps(out))      # tried in the walk page first, then copied to data/
