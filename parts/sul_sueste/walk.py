# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""data/walk.json: walls and posts for the feet, trees. The free side of a wall lies on the left from a to b. python3 parts/sul_sueste/walk.py (no Blender)"""
import json, math, pathlib
HERE = pathlib.Path(__file__).resolve().parent; D = json.loads((HERE / 'place_data.json').read_text()); B = D['bodies']; G0 = -6.97
W, DEEP = 25.05, 32.3; w = math.radians(D['frame']['turn_deg']); OX, OY = D['frame']['origin']; at = lambda u, v: (OX + u * math.cos(w) + v * math.sin(w), OY + u * math.sin(w) - v * math.cos(w))
DOORS = ((2.05, 7.95), (9.7, 15.6), (17.35, 23.2)); PIERS_U, PIERS_V = (8.75, 16.55), (6.7, 12.85, 19.0, 25.15)
walls, posts = [], []; ccw = lambda r: r if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) > 0 else r[::-1]
def wall(a, b, z0=G0 - .6, z1=G0 + 4): walls.append([round(v, 2) for v in (*a, *b, z0, z1)])
def both(a, b, t=.17, **k):
    """Free-standing wall t thick to each side, ends closed."""
    d = math.dist(a, b); nx, ny = (b[1] - a[1]) / d * t, -(b[0] - a[0]) / d * t; r = ccw([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]); solid(r, **k)
def solid(r, skip=(), **k):
    r = ccw([tuple(p) for p in r]); [wall(b, a, **k) for i, (a, b) in enumerate(zip(r, r[1:] + r[:1])) if math.dist(a, b) > .05]
# hall: one opening of 1.85 m in every door, wall .55 thick
gaps = [((a + b) / 2 - .92, (a + b) / 2 + .92) for a, b in DOORS]; cuts = [0, *(q for g in gaps for q in g), W]
for v0, v1 in ((0, .56), (DEEP - .56, DEEP)): [solid([at(a, v0), at(b, v0), at(b, v1), at(a, v1)]) for a, b in zip(cuts[::2], cuts[1::2])]
wall(at(.46, .5), at(.46, DEEP - .5)); wall(at(W - .46, DEEP - .5), at(W - .46, .5)); [posts.append([*(round(q, 2) for q in at(u, v)), .56, G0 - .1, G0 + 4]) for u in PIERS_U for v in PIERS_V]
O = B['station_outline']['ring']; solid([at(0, 0), O[3], O[4], O[6], O[7], at(0, DEEP)]); solid([O[0], O[15], O[14], O[13], O[11], at(W, DEEP), at(W, 0)])
solid([(229.7, -871.7), (224.5, -873.3), (225.4, -902.9), (224.1, -910.9), (219.5, -915.5), (224.5, -919.7), (335.0, -914.9), (334.4, -899.6), (306.9, -900.5), (305.3, -868.2), (264.9, -870.3), (250.9, -870.6)]); solid(B['annex_east']['ring'])
WL = D['walls']; f = WL[0]['line']; c = WL[2]['line']; fences = [(f[0], (143.9, -896.87)), ((141.3, -896.93), (140.0, -896.97)), ((136.0, -897.07), f[-1]), (c[0], c[1]), (c[1], c[3]), WL[1]['line']]; [both(a, b, .2) for a, b in (*fences, WL[3]['line'])]; both((165.7, -895.95), (171.1, -895.85), .2)      # the big west gate's leaves stand in front of the wall line
for u, v, r in ((12.65, 8.6, 180), (12.65, 11.0, 0), (12.65, 21.0, 180), (12.65, 23.4, 0), (4.4, 15.9, 90), (20.6, 15.9, -90), (5.6, 9.8, 0), (19.6, 22.1, 180)):      # hall.py, hall_bench
    x, y = at(u, v); t = math.radians(2.3 + r); solid([(x + a * math.cos(t) - b * math.sin(t), y + a * math.sin(t) + b * math.cos(t)) for a, b in ((-.95, -.3), (.95, -.3), (.95, .33), (-.95, .33))], z1=-6)
both((305.2, -868.35), (312.3, -867.65), .2); both((337.7, -868.6), (355.0, -868.6), .2); both((224.6, -871.6), (224.6, -873.6), .2); wall((337.9, -871), (337.9, -911.6)); wall((337.9, -911.6), (337.9, -871)) # closed yard in the east
low = D['lawns']['low_wall']; [both(a, b, .22, z1=-6.3) for a, b in zip(low, low[1:])]
sw = D['metro']['stair_west']['walls']; [both(a, b, .15) for a, b in zip([*sw, sw[0]], [*sw, sw[0]][1:])]; solid([(276.0, -857.0), (263.0, -857.0), (263.0, -863.5), (276.0, -863.5)]); [solid(r) for r in D['metro']['shafts']]; solid(D['metro']['lift'][:4])
for x, y in (D['gates']['cais_a'], D['gates']['cais_b']): both((x - 1.3, y), (x + 4.0, y), .2)
src = (HERE / 'things.py').read_text(); ns = {}; [exec(l, ns) for l in src.splitlines() if l.startswith(('LAMPS', 'BINS', 'BENCHES', 'SEATS'))]
posts += [[x, y, .09, -7.3, -3] for x, y, _ in ns['LAMPS']] + [[x, y, .27, -7.3, -6] for x, y, _ in ns['BINS']] + [[round(x, 2), round(y, 2), .75, -7.3, -6] for x, y, _ in ns['SEATS']] + [[round(166.3 + 3.6 * i, 2), -906.9, .3, -7.3, -5.8] for i in range(4)]; [solid([(x - .9, y - .4), (x + .9, y - .4), (x + .9, y + .3), (x - .9, y + .3)], z1=-6) for x, y, _ in ns['BENCHES']]
trees = {'tipuana': [], 'young': [], 'pine': []}
for i, (x, y) in enumerate(D['trees']): trees['young' if x > 345.5 and y < -870 else 'tipuana'].append([x, y, -6.92, 47 * i % 360, round(.85 + .22 * ((i * 37) % 10) / 10, 2)])
trees['pine'].append([163.5, -875.0, -6.95, 200, .42]); posts += [[x, y, .22 * s, z - .2, z + 3] for t in trees.values() for x, y, z, _, s in t]
(HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/walk.json').write_text(json.dumps({'walls': walls, 'posts': posts, 'trees': trees}, separators=(',', ':'))); print(len(walls), 'walls', len(posts), 'posts', {k: len(v) for k, v in trees.items()})
