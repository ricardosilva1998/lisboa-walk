# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city round us, only for preview.py -> cache/context.npz.   ./run.sh context.py [--sample]"""
import json, sys
import numpy as np, shapely
from shapely.geometry import Polygon
from study import HERE
from simple import ground, houses
OUT = Polygon(json.loads((HERE / 'data/outline.json').read_text())).difference(Polygon([(-1700, -300), (-700, -300), (-700, -470), (-1700, -460)])) if '--sample' in sys.argv else Polygon(json.loads((HERE / 'data/outline.json').read_text())); OWN = json.loads(p.read_text())['houses'] if (p := HERE / 'data/own.json').exists() else []; T, K = ground(); c = T.mean(1); s = ~shapely.contains_xy(OUT, c[:, 0], c[:, 1]); COL = dict(asphalt=(.075, .076, .08), sett=(.17, .168, .16), green=(.075, .11, .035), quay=(.27, .265, .25), water=(.03, .06, .07), pool=(.03, .04, .03)); t, k = [T[s]], [np.array([COL.get(q, (.38, .365, .34)) for q in K[s]])]
def around():      # footprints of the simple city's houses that stay, within 12 m of our border -> data/kept_houses.json (floors.rim)
    near = OUT.exterior.buffer(12); out = [shapely.convex_hull(shapely.multipoints(t.reshape(-1, 3)[:, :2])) for t, *_ in houses().values()]; out = [p for p in out if p.geom_type == 'Polygon' and p.intersects(near) and not OUT.contains(p.centroid)]; (HERE / 'data/kept_houses.json').write_text(json.dumps([np.round(p.exterior.coords, 2).tolist() for p in out])); print(len(out), 'houses along the border')
def relations():      # large houses the map keeps as relations: footprint from the simple city's own roof -> data/extra.json, floors.HOUSE
    H = {}
    for i, (t, *_) in houses().items():
        if i[0] == 'r' and OUT.contains(shapely.Point(t.reshape(-1, 3)[:, :2].mean(0))): p = shapely.polygons(t.reshape(-1, 3, 3)[:, :, :2]); p = shapely.union_all(p[shapely.area(p) > .01], grid_size=.01).buffer(.05, join_style='mitre').buffer(-.05, join_style='mitre'); H[i[1:]] = [[round(float(a), 2) for a in q] for q in max(getattr(p, 'geoms', [p]), key=lambda g: g.area).simplify(.2).exterior.coords[:-1]]
    (HERE / 'data/extra.json').write_text(json.dumps(H)); print('relations', {k: len(v) for k, v in H.items()})
if '--sample' not in sys.argv: relations(); around()
R = np.random.default_rng(2)
for h, (a, kind, _) in houses().items():
    if '--sample' not in sys.argv and OUT.contains(shapely.Point(*a.reshape(-1, 3)[:, :2].mean(0))): continue
    if h in OWN or '--sample' in sys.argv and -560 < a[..., 1].mean() < -490 and -1610 < a[..., 0].mean() < -1290: continue
    w = np.array([(.72, .69, .62), (.70, .60, .42), (.62, .44, .36), (.74, .73, .70)][R.integers(4)]); t.append(a); k.append(np.where((kind == 1)[:, None], (.33, .125, .07), np.where((kind == 2)[:, None], (.38, .36, .33), w)))
T, C = np.concatenate(t), np.concatenate(k); p = HERE / 'place.json'; gone = shapely.union_all([Polygon(h) for h in (json.loads(p.read_text())['hide'] if p.exists() else [])]); keep = ~shapely.contains_xy(gone, *T.mean(1)[:, :2].T)      # as the page does
np.savez_compressed(HERE / 'cache/context.npz', T=T[keep].astype('f4'), C=C[keep].astype('f4')); print(keep.sum(), 'triangles')
