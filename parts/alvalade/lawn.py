# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Before the white steps, on city's ground: paving up to the lawn (photo 14), then the lawn -> data/lawn.json, triangles relative to the middle of the pitch. City's own surface there, read from its finished tiles and lifted by LIFT.
WALK=<site> uv run -q --with numpy --with shapely python parts/alvalade/lawn.py alvalade"""
import json, pathlib, sys
import numpy as np, shapely
from shapely.geometry import Polygon
P = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(P.parent/'stadium_kit'))
import edge
LIFT = .025; MID = np.array(json.loads((P/'data/seats.json').read_text())['mid']); O = np.array(json.loads((P/'place.json').read_text())['outline'])
green = Polygon(next(w['pts'] for w in json.loads((P/'data/osm.json').read_text())['ways'] if w['id'] == 933324134)).buffer(0); foot = O[[65, 66]]          # the two ends of the steps' foot
ring = np.array(green.exterior.coords); near = [ring[np.argmin(np.hypot(*(ring - p).T))] for p in foot]; pave = Polygon([foot[0], near[0], near[1], foot[1]]).buffer(0).difference(green); assert pave.is_valid and 100 < pave.area < 260, pave.area
T = edge.city(); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[(n[:, 2] > .7*np.linalg.norm(n, axis=1)) & (shapely.distance(shapely.points(T.mean(1)[:, :2]), green.union(pave)) < 30)]
def cut(area):
    out = []
    for t in T:
        q = Polygon(t[:, :2])
        if q.area < 1e-4 or not q.intersects(area): continue
        k = np.linalg.solve(np.c_[t[:, :2], np.ones(3)], t[:, 2]); q = q.intersection(area)
        for g in getattr(q, 'geoms', [q]):
            if g.area < 1e-3: continue
            for d in shapely.delaunay_triangles(g).geoms:
                if d.area > 1e-4 and g.contains(d.representative_point()): X = np.array(shapely.geometry.polygon.orient(d).exterior.coords)[:3]; out.append(np.c_[X, X @ k[:2] + k[2] + LIFT] - MID)
    return np.array(out)
out = {k: cut(a) for k, a in (('pave', pave), ('lawn', green))}
for k, a in (('pave', pave), ('lawn', green)): X = out[k]; s = shapely.area(shapely.polygons(X[..., :2])).sum(); print(k, len(X), 'triangles', round(s), 'of', round(a.area), 'm2, z', X[..., 2].min().round(2), 'to', X[..., 2].max().round(2)); assert abs(s - a.area) < .02*a.area + 2, 'holes or two layers'
(P/'data/lawn.json').write_text(json.dumps({k: [round(float(v), 3) for v in X.ravel()] for k, X in out.items()}))
