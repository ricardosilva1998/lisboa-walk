# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? Floods our floors in 1 m steps like the page does (highest floor not above knee height), blocked by data/solid.json, two levels included, 55 cm free round the body; lists steps over 22 cm and writes ways.json: the way from place to place, for look.mjs --walk to follow in the page.   ./run.sh walk_check.py"""
import sys; sys.path[:0] = ['tools']; import guard
import json, collections
import numpy as np, shapely
from shapely.geometry import LineString, Point
from study import HERE
import floors as F
S = 1.; f = HERE / 'data/solid.json'; J = json.loads(f.read_text()) if f.exists() else dict(walls=[], posts=[]); J['walls'] += json.loads((HERE.parent / 'maat/floor.json').read_text())['walls']      # beside MAAT their walls stand too
walls = [LineString([w[:2], w[2:4]]) for w in J['walls']] + [Point(p[:2]).buffer(p[2] + .25) for p in J['posts']]; wz = [w[4:6] for w in J['walls']] + [p[3:5] for p in J['posts']]; tree = shapely.STRtree(walls) if walls else None
def free(a, b, z):
    if tree is None: return True
    l = LineString([a, b]); return not any(wz[i][0] < z + 1.5 and wz[i][1] > z + .3 for i in tree.query(l, 'dwithin', distance=.55))
start = (-5420., -420.); z0 = F.height(*start)[0]; key = lambda x, y, z: (round(x), round(y), round(z/.25)); seen = {}; q = collections.deque([(*start, z0)]); seen[key(*start, z0)] = (*start, z0); steps = []; near = collections.defaultdict(list); wet = set()
while q:
    x, y, z = q.popleft()
    for dx, dy in ((S, 0), (-S, 0), (0, S), (0, -S)):
        a, b = x + dx, y + dy; h = F.height(a, b, z + .45)
        if h is None or h[0] < z - .5 or not free((x, y), (a, b), max(z, h[0])): continue
        k = key(a, b, h[0])
        near[key(x, y, z)].append(k)
        if k in seen: continue
        seen[k] = (a, b, h[0]); wet.update([k] if h[1] == 'bank' else []); q.append((a, b, h[0]))
        if abs(h[0] - z) > .22 and h[1] not in ('bank', 'edge', 'steps', 'lawn'): steps.append((round(abs(h[0] - z), 2), round(a), round(b), h[1]))
P = np.array(list(seen.values())); print(len(P), 'square metres reached; lowest', P[:, 2].min().round(2))
PLACES = dict(maat_promenade=(-5381, -415, -6.7), park=(-5400, -350, -6), park_north=(-5400, -315, -6), river_station=(-5535, -381, -6.6), pier=(-5538, -440, -9.3), bridge_mid=(-5526.5, -264, -.4), bridge_north=(-5513, -178, -1.9), platform_north=(-5430, -279.8, -5.7), platform_south=(-5430, -292, -5.7), ramp_foot=(-5535, -347.5, -6.5), car_park=(-5490, -320, -6.6), missas=(-5645, -340, -6.5), india=(-5600, -238, -6.4), brasilia=(-5700, -258, -6.6), yard=(-5760, -300, -6.6), dock_side=(-5908, -300, -6.7), mole=(-5970, -362, -6.8), promenade_west=(-5900, -372, -6.8), dock_north=(-5960, -245, -6.7), fuel=(-6004, -254, -6.8), padrao_side=(-6036, -238, -6.7), east_road=(-5010, -370, -6.6), east_brasilia=(-5010, -395, -6.6), junqueira_road=(-4940, -392, -6.8), junqueira_india=(-4935, -365, -6.9))
bad = []
for k, p in PLACES.items():
    d = np.linalg.norm((P - p)*(1, 1, .8), axis=1).min(); print(f"{k:16s} {'reached' if d < 1.6 else 'NOT REACHED'}"); d < 1.6 or bad.append(k)
steps.sort(reverse=True); print('steps over 22 cm:', len(steps), steps[:14])
K = list(seen)
def way(p, q):
    a, b = (K[np.linalg.norm((P - PLACES[n])*(1, 1, .8), axis=1).argmin()] for n in (p, q)); back = {a: None}; todo = collections.deque([a])
    while todo and b not in back:
        for k in near[k0 := todo.popleft()]:
            if k not in back and k not in wet: back[k] = k0; todo.append(k)
    out = [b]; assert b in back, (p, q)
    while back[out[-1]] is not None: out.append(back[out[-1]])
    w = [seen[k] for k in out[::-1]]; return [w[0]] + [m for l, m, n in zip(w, w[1:], w[2:]) if (m[0] - l[0], m[1] - l[1]) != (n[0] - m[0], n[1] - m[1])] + [w[-1]]
WAYS = dict(river='maat_promenade river_station promenade_west mole', pier='river_station pier', park='maat_promenade park park_north', bridge='car_park ramp_foot bridge_mid bridge_north', trains='platform_north bridge_mid platform_south', missas='river_station missas brasilia', yard='missas yard', dock='promenade_west dock_side dock_north fuel padrao_side', avenue='junqueira_road east_brasilia east_road brasilia', india='junqueira_india india')
SQUARE = [(-5380, -379.8, -6.22), (-5347, -390.2, -6.41), (-5339, -371.8, -6.42), (-5373.9, -360.7, -6.09), (-5361.8, -322.6, -6.3), (-5327, -333.6, -6.37)]      # park to MAAT's square and back, three times over their west line; their floor is not in our calculation
if not bad: (HERE / 'ways.json').write_text(json.dumps({n: sum((way(a, b)[i > 0:] for i, (a, b) in enumerate(zip(l.split(), l.split()[1:]))), []) for n, l in WAYS.items()} | dict(square=SQUARE, maat_cross=[[-5342, -412], [-5345, -424]], maat_promenade=sum((w['path'] for w in json.loads((HERE / 'waysout.json').read_text()) if w['name'].startswith('walk in from MAAT')), [])), default=float).replace('], [', '],[') + '\n')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig = plt.figure(figsize=(22, 8)); ax = fig.add_axes([.02, .04, .97, .95]); ax.scatter(P[:, 0], P[:, 1], c=P[:, 2], s=1, cmap='viridis', vmin=-7.2, vmax=-4); ax.set_aspect('equal'); ax.plot(*F.OUT.exterior.xy, 'r', lw=.6); fig.savefig(HERE / 'cache/walk.png', dpi=80); assert not bad, bad; assert P[:, 2].min() > -9.9, 'one can stand in the water'
