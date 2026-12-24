# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our plain houses -> data/houses.json (street fronts for parts/chiado/rows.js) and data/bodies.json (what stands behind them, and the low houses).   ../belem_river/run.sh ../belem_palace/houses.py ; node parts/chiado/rows.check.mjs parts/belem_palace/data/houses.json
After floors.py. Lines and heights from data/plots.json (map and laser). A front is a side that looks on ground one can walk on; colours are dealt out by the house's id."""
import json, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
import floors as F
from plan import ours
CLOSED = shapely.union_all([F.GARDEN, F.ring('r15482599'), F.ring('r15482600'), F.ring('r15482568')]); GATE = Point(-5676.5, -57)      # the gate house is made in marks.py
OWN = shapely.union_all([F.ring(k) for k in F.BUILT if k not in ('r15482597', 'w138027267')])      # made in marks.py; the post office is a plain house
# Calçada da Ajuda 52-56 is one outline with two houses: the half on the street is 8.6 m high at the eaves, the one behind 5.5 (laser)
i = [h['id'] for h in F.HOUSES].index('3202705003001'); h = F.HOUSES[i]; c = h['ring'][:-1]; assert '3202705003902' not in [q['id'] for q in F.HOUSES]
N, S = [-5477.9, 7.7], [-5478.8, -1.2]; west = [N, S, [-5489.6, -.3], [-5488., 9.1], N]; east = [[-5477.4, 7.6]] + [p for p in c if p[0] > -5473] + [[-5478.3, -1.2], [-5477.4, 7.6]]      # rows.js makes a house at most 11 m deep: the low one begins right behind it
F.HOUSES[i:i + 1] = [h | dict(id='3202705003902', ring=west, top=[8.6, 9.4, 10.5]), h | dict(ring=east, top=[5.3, 5.6, 6.])]
R = [Polygon(h['ring']).buffer(0) for h in F.HOUSES]; TREE = shapely.STRtree(R); fronts, bodies = [], []
TORN = shapely.union_all([F.ring(k) for k in ('w137247022', 'w1247314277', 'w138024616')])      # blocks of the simple city that reach over our border: the page hides them whole, so their other houses are ours too (the last one has its middle outside: `hide` in place.json)
CITY = shapely.STRtree(shapely.polygons(F.T0[:, :, :2]))
def kind(x, y, top):
    h = F.height(x, y, top)
    if h: return h[1]
    k = [F.K0[i] for i in CITY.query(Point(x, y), 'intersects')]; return k[0] if k else ''
def gz(x, y, top): h = F.height(x, y, top); return h[0] if h else F.city(x, y)
for n, h in enumerate(F.HOUSES):
    torn = R[n].intersection(TORN).area > .4*R[n].area; land = (lambda p: True) if torn else F.OUT.contains
    if not (ours(h) or torn) or R[n].contains(GATE) or R[n].intersects(F.MUSEUM) or R[n].intersection(OWN).area > .3*R[n].area: continue
    g = shapely.orient_polygons(max(getattr(R[n].simplify(.35), 'geoms', [R[n].simplify(.35)]), key=lambda q: q.area)); c = np.array(g.exterior.coords)[:-1]; open_ = []
    for i, (a, b) in enumerate(zip(c, np.roll(c, -1, 0))):
        L = math.dist(a, b); d = (b - a)/L; o = np.array((d[1], -d[0])); free = [not any(k != n for k in TREE.query(Point(a + d*L*t + o*w), 'intersects')) and land(Point(a + d*L*t + o*w)) and not CLOSED.contains(Point(a + d*L*t + o*w)) for t in (.15, .5, .85) for w in (.8, 2.2)]
        if L > 2.6 and all(free): open_.append((i, a, b, L, o))
    foot = [gz(*(a + (b - a)*t + o*.6), h['foot'][2] + 2.5) for _, a, b, L, o in open_ for t in (.1, .5, .9)] or [h['foot'][1]]; eave = round(float(h['top'][0]), 2); base = round((max(foot) + min(foot))/2, 2); rows = []
    if eave - max(foot) > 5.2:
        for i, a, b, L, o in open_:
            z = [round(gz(*(a + (b - a)*min(max(t, .03), .97) + o*.5), max(foot) + 1), 2) for t in np.linspace(0, 1, 5)]
            if eave - max(z) < 5: continue
            f = dict(id=f"{h['id'][-7:]}_{i}", a=np.round(a, 2).tolist(), b=np.round(b, 2).tolist(), z=z, top=eave, band=3.3 if eave - max(z) < 9 else 3.7, deep=round(min(11., max(3., g.area/L*.9)), 1)); street = any(kind(*((a + b)/2 + o*w), max(z) + 1) in ('asphalt', 'tram', 'sett', 'lane', 'rail') for w in np.arange(1, 9, 1.))
            if not street: f |= dict(ground='plaster', shops=[[round(L*.5, 2), 1.15, 2.4, 'house']])      # a side or back: a door and windows, no shops
            fronts.append(f); rows.append(i)
    bodies.append(dict(id=h['id'][-7:], ring=np.round(c, 2).tolist(), front=rows, open=[i for i, *_ in open_], z0=round(min([*foot, h['foot'][0]]) - .5, 2), base=base, z1=eave))
for f in fronts:      # a corner of one house, as in parts/chiado/houses.py: without the field each front's side wall stands in the windows of the next one
    for g in fronts:
        if f is not g and f['id'].split('_')[0] == g['id'].split('_')[0] and f['b'] == g['a']:
            (p, q), (r, s) = ([(k['b'][i] - k['a'][i])/math.dist(k['a'], k['b']) for i in (0, 1)] for k in (f, g))
            if p*s - q*r > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
for k, side in (('2045001_3', 1), ('2003001_10', 0)): next(f for f in fronts if f['id'] == k).setdefault('corner', [False, False])[side] = True      # beside a cut-off corner: the side wall closed one window of the front round it
(F.HERE / 'data/houses.json').write_text('[' + ',\n'.join(json.dumps(f, separators=(',', ':')) for f in fronts) + ']\n'); (F.HERE / 'data/bodies.json').write_text('[' + ',\n'.join(json.dumps(f, separators=(',', ':')) for f in bodies) + ']\n')
print(len(fronts), 'fronts of', sum(bool(b['front']) for b in bodies), 'houses;', sum(not b['front'] for b in bodies), 'low houses in plain code; slope of a front at most', max(max(f['z']) - min(f['z']) for f in fronts))
