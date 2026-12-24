# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our trees -> data/plants.json [x, y, foot, height, radius, kind]: the city's list and the big ones of the palace grounds, on our own ground.   ../belem_river/run.sh ../belem_palace/trees.py
Kinds: plane (every leafy tree, the river team's plane model), palm, pine (umbrella) and tip (araucaria, cypress): both in plain code until the real ones come."""
import json
import numpy as np, shapely
from shapely.geometry import Point, Polygon
import floors as F
SOLID = shapely.union_all([F.ring(k) for k in F.BUILT] + [Polygon(h['ring']).buffer(0) for h in F.HOUSES] + [F.MUSEUM, shapely.LineString([p[:2] for p in F.legs()]).buffer(2.5)]).buffer(.6); out = []; import collections; skip = collections.Counter()
def add(x, y, h, r, kind):
    p = Point(x, y); why = 'outside' if not F.OUT.buffer(-.5).contains(p) else 'in a building' if SOLID.contains(p) else 'too close' if any(np.hypot(x - q[0], y - q[1]) < (3 if kind != 'pine' else 5) for q in out) else 'too small' if h < 2 else ''
    if why: skip[why] += 1; return
    bad = ('asphalt', 'tram', 'water', 'steps', 'deck'); f = F.height(x, y, 9)
    if f and f[1] == 'asphalt' and x >= -5676:      # the map's point is up to 3 m off: the nearest footway; car park trees stay
        q = [(x + r*np.cos(a), y + r*np.sin(a)) for r in (1, 1.7, 2.4, 3.1) for a in np.arange(12)*np.pi/6]; q = [v for v in q if not SOLID.contains(Point(v)) and (F.height(*v, 9) or (0, 'water'))[1] not in bad]
        if q: x, y = q[0]; f = F.height(x, y, 9)
    if f is None or f[1] in bad and not (f[1] == 'asphalt' and x < -5676): skip[f and f[1]] += 1; return
    out.append([round(x, 1), round(y, 1), round(f[0], 2), round(h, 1), round(r, 1), kind])
for t in json.loads((F.HERE / 'data/palace_trees.json').read_text()): x, y, h = t['x'], t['y'], t['h']; tip = min(np.hypot(x + 5593, y - 53), np.hypot(x + 5610, y - 43)) < 3; add(x, y, h, min(t['wide']/2, 9.), 'tip' if tip else 'pine' if h > 14 else 'plane')
for t in json.loads((F.HERE / 'data/trees.json').read_text()): k = t['kind']; add(t['x'], t['y'], t['h'], max(1.2, min(4.5, t['h']*.36)), 'pine' if k == 'Pinus pinea' and t['h'] > 6 else 'palm' if 'Washingtonia' in k else 'tip' if 'Araucaria' in k or 'canariensis' in k else 'plane')
(F.HERE / 'data/plants.json').write_text('[' + ',\n'.join(json.dumps(t) for t in out) + ']\n'); print(len(out), {k: sum(t[5] == k for t in out) for k in ('plane', 'pine', 'tip', 'palm')}, 'left out:', dict(skip), 'heights', np.percentile([t[3] for t in out], [0, 50, 100]))
