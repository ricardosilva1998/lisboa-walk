# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What stands on city's car park east of the stadium: cars, lamps, trees -> data/forecourt.json. Bays and lanes: city (bays.json of its small city); heights: read from city's finished tiles, because obstacles are fixed before those tiles are loaded in the page.
WALK=<site> uv run -q --with numpy --with shapely python parts/luz/forecourt.py luz"""
import json, pathlib, sys
import numpy as np
from shapely.geometry import LineString, Point
P = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(P.parent/'stadium_kit'))
import edge
B = json.loads((P.parents[1]/'far/cache/small/luz/far/cache/bays.json').read_text()); near = lambda q: -2300 < q[0][0] < -2190 and 5330 < q[0][1] < 5455
T = edge.city(); c = T.mean(1); G = edge.Ground(T[(abs(c[:, 0] + 2245) < 75) & (abs(c[:, 1] - 5395) < 85)]); z = lambda q: round(float(G.at(q)), 3)
rows = [q for q in B if 'line' in q and near(q['line'])]; free = [LineString(q[k]).buffer(max(q['half']) + (.5 if k == 'lane' else .1)) for q in B for k in ('lane', 'walk') if k in q]
def frame(q): a, b = np.array(q['line']); l = np.hypot(*(b - a)); u = (b - a)/l; return a, u, np.array([-u[1], u[0]]), l
bays = [LineString(q['line']).buffer(4.9, cap_style='flat', single_sided=True) for q in rows]; out = dict(rows=[], lamps=[], trees=[])
for q in rows:
    a, u, n, l = frame(q); s = np.linspace(0, l, max(2, round(l/2.5) + 1)); out['rows'].append(dict(line=q['line'], z=[[z(a + u*v + n*w) for v in np.clip(s, .05, l - .05)] for w in (.1, 2.5, 4.9)]))
    clear = lambda p, r: not any(f.distance(Point(p)) < r for f in free + bays) and all(np.hypot(*(p - np.array(k[:2]))) > (4 if r > .5 else 1.5) for k in out['trees'] + out['lamps']) and np.isfinite(z(p))
    back = [k for k in range(1, round(l/2.5)) if k % 3 == 1]; mid = 2.5*round(l/5)
    p = a + u*mid - n*.45
    if clear(p, .15) and l > 18: out['lamps'].append([*p.round(2).tolist(), z(p), round(float(np.arctan2(u[1], u[0])), 3)])
    for k in back:
        p = a + u*2.5*k - n*1.3
        if clear(p, .7): out['trees'].append([*p.round(2).tolist(), z(p), round(5.2 + 2.2*((k*7 + len(out['trees'])*3) % 10)/10, 1)])
e = [abs(np.array(r['z'])[1] - np.array(r['z'])[[0, 2]].mean(0)).max() for r in out['rows']]; print(len(rows), 'rows', len(out['lamps']), 'lamps', len(out['trees']), 'trees; ground in a bay is flat to', np.round(np.nanmax(e)*100, 1), 'cm;', [r['z'][0][:3] for r in out['rows'][:4]])
assert all(np.isfinite(r['z']).all() for r in out['rows']); (P/'data/forecourt.json').write_text(json.dumps(out))
