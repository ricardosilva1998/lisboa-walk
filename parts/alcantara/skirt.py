# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Upright faces under the ground edges along Rocha's outline, ours and the neighbours', where the ground beside them lies lower and no wall stands: a step without a face lets one look under the ground (Ground, 24 December).
./run.sh skirt.py boxes -> boxes along the outline for dump.mjs; SITE=<package with only Rocha and Santos, Rocha WITHOUT these faces> node dump.mjs $PWD/cache/apart/edge.json <boxes>; ./run.sh skirt.py -> data/rocha_edge.json [ax, ay, bx, by, low a, high a, low b, high b]. After every change of a neighbour (Alcantara comes, new city) again."""
import json, pathlib, sys, numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
H = pathlib.Path(__file__).resolve().parent; ring = Polygon(json.loads((H.parent/'rocha/place.json').read_text())['outline']).exterior; shapely.prepare(ring); M = 40
if sys.argv[1:] == ['boxes']:
    cells = sorted({(int(p.x//M), int(p.y//M)) for p in (ring.interpolate(s) for s in np.arange(0, ring.length, 2))}); print(' '.join(f'{x*M},{x*M + M},{y*M},{y*M + M}' for x, y in cells)); sys.exit()
flat, up, seen = [], [], set()
for name, *t in json.loads((H/'cache/apart/edge.json').read_text()):
    if (name, *t) in seen: continue
    seen.add((name, *t)); t = np.array(t).reshape(3, 3); n = np.cross(t[1] - t[0], t[2] - t[0]); L = np.linalg.norm(n)
    if L < 1e-7: continue
    if abs(n[2])/L < .3: up.append(t)
    elif name == '/' or 'floor_' in name: flat.append((t, n))
P = np.array([shapely.Polygon(t[:, :2]) for t, _ in flat]); tree = shapely.STRtree(P); walls = np.array([shapely.LineString(t[:, :2]) for t in up]); wood = shapely.STRtree(walls); best = {}
def top(x, y):          # highest ground at a point
    z = [t[0, 2] - ((x - t[0, 0])*n[0] + (y - t[0, 1])*n[1])/n[2] for t, n in (flat[i] for i in tree.query(Point(x, y), 'intersects'))]; return max(z) if z else -99
for t, _ in flat:
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        d = (b - a)[:2]; L = np.hypot(*d)
        if L < .02 or max(ring.distance(Point(*q)) for q in (a[:2], b[:2], (a + b)[:2]/2)) > .06: continue
        o = np.array([-d[1], d[0]])/L*.05; need = False
        for k in np.linspace(.1, .9, max(3, int(L/2))):
            m = a + (b - a)*k
            if min(top(*(m[:2] + o)), top(*(m[:2] - o))) < m[2] - .02 and not any(up[i][:, 2].min() < m[2] - .15 and up[i][:, 2].max() > m[2] - .03 for i in wood.query(Point(*m[:2]), 'dwithin', .1)): need = True; break
        if need: best[tuple(sorted((tuple(a.round(2)), tuple(b.round(2)))))] = [*a[:2], *b[:2], a[2] - .6, a[2], b[2] - .6, b[2]]
out = [[round(float(v), 3) for v in q] for q in best.values()]; print(len(out), 'faces,', round(sum(np.hypot(q[2] - q[0], q[3] - q[1]) for q in out)), 'm; west of -2674:', sum(q[0] < -2674 for q in out), '; outline', round(ring.length), 'm')
assert 100 < len(out) < 2200; (H/'data/rocha_edge.json').write_text(json.dumps(out))
