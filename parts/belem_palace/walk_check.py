# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? Floods our floors in 1 m steps like the page does (highest floor not above knee height), blocked by data/solid.json, 55 cm free round the body; PLACES must be reached, CLOSED must not; lists steps over 22 cm; and no spot without ground or building.   ../belem_river/run.sh ../belem_palace/walk_check.py   -> cache/walk.png"""
import sys; sys.path[:0] = ['tools']; import guard
import collections, json
import numpy as np, shapely
from shapely.geometry import LineString, Point
import floors as F
J = json.loads((F.HERE / 'data/solid.json').read_text()); shapes = [LineString([w[:2], w[2:4]]) for w in J['walls']] + [Point(p[:2]).buffer(p[2] + .25) for p in J['posts']]; wz = [w[4:6] for w in J['walls']] + [p[3:5] for p in J['posts']]; tree = shapely.STRtree(shapes)
def free(a, b, z): return not any(wz[i][0] < z + 1.5 and wz[i][1] > z + .3 for i in tree.query(LineString([a, b]), 'dwithin', distance=.55))
start = (-5605., -188.); z0 = F.height(*start)[0]; key = lambda x, y, z: (round(x*2), round(y*2), round(z/.25)); seen = {key(*start, z0): (*start, z0)}; todo = collections.deque([(*start, z0)]); steps = []; S = 1.
while todo:
    x, y, z = todo.popleft()
    for dx, dy in ((S, 0), (-S, 0), (0, S), (0, -S)):
        a, b = x + dx, y + dy; h = F.height(a, b, z + .45)
        if h is None or h[1] == 'water' or h[0] < z - .6 or not free((x, y), (a, b), max(z, h[0])): continue
        k = key(a, b, h[0])
        if k in seen: continue
        seen[k] = (a, b, h[0]); todo.append((a, b, h[0]))
        if abs(h[0] - z) > .22 and h[1] not in ('steps',): steps.append((round(abs(h[0] - z), 2), round(a), round(b), h[1]))
P = np.array(list(seen.values())); print(len(P), 'square metres reached, lowest', P[:, 2].min().round(2), 'highest', P[:, 2].max().round(2))
PLACES = dict(monument=(-5619, -175, -6), hedge_ring=(-5601, -166, -6.2), car_park=(-5700, -160, -6.5), front_wall=(-5630, -78, -5.9), bay=(-5611, -82, -5.8), gate=(-5668, -73, -6), riding_front=(-5540, -96, -4.8), riding_side=(-5512.5, -60, -3.5), ajuda_top=(-5500, 15, 1), ajuda_houses=(-5502, -40, -1.5), belem_street=(-5420, -136, -2.5), belem_east=(-5360, -157, -1.7), square_nw=(-5475, -150, -6.4), square_mid=(-5440, -195, -6.6), under_museum=(-5505, -205, -6.3), under_east=(-5385, -230, -6.7), square_south=(-5440, -250, -6.7), stair_a_top=(-5451.8, -145, -4), stair_b_top=(-5359, -194, -3.9), slope_top=(-5411, -178.6, -4.3), ramp_foot=(-5503.5, -124.5, -5.3), ramp_1=(-5509, -161, -4.4), ramp_2=(-5499.5, -139, -3.3), bridge=(-5511.6, -168.5, -2), west_street=(-5718, -62, -6.9), museum_road=(-5530, -200, -6))
CLOSED = dict(garden=(-5610, -50, 2), terrace=(-5630, -73, -2.5), courtyard=(-5545, -10, -1.5), behind_gate=(-5660, -40, -3), palace_garden=(-5650, 40, 3)); bad = []
for n, L in (('reached', PLACES), ('open', CLOSED)):
    for k, p in L.items():
        ok = (np.linalg.norm((P - p)*(1, 1, .8), axis=1).min() < 2) == (n == 'reached')
        if not ok: bad.append(k)
print(len(PLACES), 'places and', len(CLOSED), 'closed grounds; wrong:', bad or 'none'); steps.sort(reverse=True); print('steps over 22 cm:', len(steps), steps[:20])
# every spot has ground or a building that is really drawn (map outlines are larger than our buildings)
import marks; from shape import Model
m = Model(); [f(m, True) for f in marks.MAKERS.values()]; Q = np.concatenate([np.load(F.HERE / 'cache/floors.npz')['T'][:, :, :2].astype(float)] + [np.asarray(a[0])[:, :, :2] for v in m.p.values() for a in v]); Q = shapely.polygons(Q); Q = shapely.make_valid(Q[shapely.area(Q) > 1e-4])
hole = F.OUT.buffer(-.3).difference(shapely.union_all(Q, grid_size=.01).buffer(.02)).buffer(-.05); print('neither ground nor building:', round(hole.area, 1), 'm2'); assert hole.area < .5, [np.round(g.bounds, 1).tolist() for g in getattr(hole, 'geoms', [hole])][:10]
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f = plt.figure(figsize=(20, 20)); a = f.add_axes([.03, .03, .96, .96]); a.scatter(P[:, 0], P[:, 1], c=P[:, 2], s=6, cmap='turbo', vmin=-7.2, vmax=0); a.plot(*F.OUT.exterior.xy, 'r', lw=.8); [a.plot(w[0::2][:2], w[1::2][:2], 'k', lw=.8) for w in J['walls']]; [a.plot(*p[:2], 'k.', ms=3) for p in J['posts']]; [a.plot(*p[:2], 'rx' if k in bad else 'g+', ms=10) for k, p in {**PLACES, **CLOSED}.items()]; a.set_aspect('equal'); f.savefig(F.HERE / 'cache/walk.png', dpi=75); assert not bad
