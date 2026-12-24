# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground at our open ends that would be missing: the page hides a triangle of the simple city as a whole when its middle lies in our outline (place.json), up to 2 m beyond our floor nobody could walk (found 23 December with walkview.mjs --walk). Those triangles come back, cut along our floor, at the city's own heights.
uv run -q --with numpy --with "shapely>=2.1" --with scipy python parts/carmo_streets/apron.py      -> data/apron.json (read by near.js)
shortcut: only the end towards Rua 1o de Dezembro; the strip at Rua Garrett (y -282 to -285) belongs to Chiado's floor and closes when that place is on."""
import json, pathlib
import numpy as np, shapely
from shapely import Polygon
HERE = pathlib.Path(__file__).resolve().parent; P = json.loads((HERE / 'place.json').read_text()); END = shapely.box(-79, -90.5, -45, -84)
X = np.load(HERE.parent.parent / 'far/cache/mesh.npz')['X'].astype(float); t2 = shapely.polygons(X[..., :2]); near = shapely.intersects(t2, END) & (shapely.area(t2) > 1e-6); X, t2 = X[near], t2[near]; c = X.mean(1)
hid = np.zeros(len(X), bool)
for o in (P['outline'], *P['hide']): hid |= shapely.contains_xy(Polygon(o), c[:, 0], c[:, 1])
ours = shapely.unary_union([Polygon(q[:, :2]).buffer(.002) for q in np.load(HERE / 'cache/floor.npz')['far_light']]); out = []
for q, g in zip(X[hid], t2[hid]):
    M = np.linalg.inv(np.c_[q[:, :2], np.ones(3)]); left = g.difference(ours)
    for p in getattr(left, 'geoms', [left]):
        if p.geom_type != 'Polygon' or p.area < .001: continue
        for v in shapely.constrained_delaunay_triangles(p).geoms: xy = np.array(v.exterior.coords)[:3]; xy = xy if shapely.is_ccw(v.exterior) else xy[::-1]; out.append(np.c_[xy, np.c_[xy, np.ones(3)] @ M @ q[:, 2]].round(3).tolist())
a = np.array(out); (HERE / 'data/apron.json').write_text(json.dumps(out) + '\n'); print(len(X), 'triangles near,', hid.sum(), 'hidden ->', len(out), 'in the apron; x', a[..., 0].min(), a[..., 0].max(), 'y', a[..., 1].min(), a[..., 1].max(), 'z', a[..., 2].min(), a[..., 2].max(), 'area', round(sum(Polygon(q[:, :2]).area for q in a), 1))
