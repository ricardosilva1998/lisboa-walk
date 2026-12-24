# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Do our ground and the neighbours' meet? Compares heights every metre along the shared border. uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/border.check.py"""
import json, pathlib, sys
import numpy as np, shapely
from shapely.geometry import Polygon, Point
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / 'parts/cais_do_sodre'), str(ROOT / 'far')]
import tiles
def tops(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]; T = T[np.abs(n) > 1e-3]; return T, shapely.STRtree(shapely.polygons(T[:, :, :2]))
def at(F, p, d=.3): T, t = F; i = t.query(Point(p), predicate='dwithin', distance=d); return [float(np.linalg.solve(np.c_[T[j][:, :2], np.ones(3)], T[j][:, 2]) @ [*p, 1]) for j in i]
G = np.load(HERE / 'cache/ground.npz'); mine = tops(G['T']); R = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); X, *_ = tiles.read(R.bounds); city = tops(X); C = tops(np.load(ROOT / 'parts/cais_do_sodre/cache/ground.npz')['T0'].astype(float)); worst = []; lift = Polygon(json.loads((ROOT / 'parts/bica/place.json').read_text())['outline']).buffer(0)      # houses of the lift stand along that line, no ground meets there
cais = Polygon(json.loads((ROOT / 'parts/cais_do_sodre/place.json').read_text())['outline']).buffer(0)
for s in np.arange(0, R.length, 1.):
    p = np.array(R.exterior.interpolate(s).coords[0]); a = at(mine, p); b = at(C if cais.distance(Point(p)) < .5 else city, p)
    if a and b and lift.distance(Point(p)) > .4: worst.append((min(abs(u - v) for u in a for v in b), *p.round(1), 'cais' if cais.distance(Point(p)) < .5 else 'city'))
w = sorted(worst)[::-1]; print(len(w), 'points,', sum(q[0] > .1 for q in w), 'steps over 10 cm,', sum(q[0] > .05 for q in w), 'over 5 cm; highest:'); [print('  %.2f m at %.1f %.1f %s' % q) for q in w[:14]]
