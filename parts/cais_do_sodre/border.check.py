# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does the ground of this place still fit the simple city as it is now? The page hides simple triangles by their middles inside the outline of place.json; what is hidden and not covered by our ground is a hole.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/cais_do_sodre/border.check.py [place.json] [ground.npz]"""
import json, sys
import numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
import plan, tiles
def check(place, ground):
    d = json.loads(open(place).read()); out = Polygon(d['outline']); G = np.load(ground); T = G['T0'].astype(float); X = tiles.read(out.buffer(60).bounds)[0]; P = shapely.make_valid(shapely.polygons(X[:, :, :2])); flat = shapely.area(P) > 1e-3; hid = flat & shapely.contains_xy(out, *X[:, :, :2].mean(1).T)
    n = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-6; ours = unary_union(shapely.make_valid(shapely.polygons(T[n][:, :, :2]))).buffer(.02).buffer(-.02); near = out.exterior.buffer(25)
    H = unary_union(P[hid]).buffer(.01); lost = H.difference(out).difference(ours); twice = unary_union(P[flat & ~hid]).buffer(-.01).intersection(out).intersection(ours)
    for name, g in (('holes (hidden there, not ours)', lost), ('double ground', twice)): q = sorted((k for k in getattr(g, 'geoms', [g]) if k.area > .5), key=lambda k: -k.area); print(name, round(sum(k.area for k in q), 1), 'm2', [(round(k.area, 1), [round(v) for v in k.centroid.coords[0]]) for k in q[:8]])
    return lost.area, twice.area
def vanished(place):
    """Simple houses hidden though nobody rebuilds them: 23 on 23 December, when the page changed which middle it hides houses by. Repair: plan.py --outline"""
    o = Polygon(json.loads(open(place).read())['outline']); ours = {*plan.OURS, *json.loads((plan.HERE / 'cache/rows.json').read_text())}
    return [k for k, v in tiles.read(o.bounds)[2].items() if k not in ours and any(o.contains(shapely.Point(p)) for p in v)]
if __name__ == '__main__': a = sys.argv[1:] or [str(plan.HERE / 'place.json'), str(plan.HERE / 'cache/ground.npz')]; lost, twice = check(*a); gone = vanished(a[0]); print('houses hidden by mistake', gone); sys.exit(bool(lost > 25 or twice > 150 or gone))
