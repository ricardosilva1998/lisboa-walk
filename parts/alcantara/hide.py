# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pieces of the simple city that Alcantara takes away one by one: writes data/hide.json (small squares, each on the middle of one triangle), read by build.py.      CITY=far/cache/next/far-2200 ./run.sh hide.py
1. The footbridge beside the Infante Santo viaduct (map 98709811): our outline cuts it, the rest hung in the air. 2. A pavement edge under the Alcantara viaduct whose pavement our road replaces.
Again when the simple city changes; it stops if a square would also take something else away."""
import json, os, numpy as np, shapely, land
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
t = land._load('city_tiles', land.P/'cais_do_sodre/tiles.py'); t.FAR = land.P.parent/os.environ.get('CITY', 'far'); t.INDEX = json.loads((t.FAR/'data/index.json').read_text()); O = land.outline('alcantara')
def take(bounds, pick):
    X = t.read(bounds)[0]; m = X.mean(1); on = pick(X, m) & ~shapely.contains_xy(O, *m[:, :2].T); assert on.any(); q = shapely.union_all(shapely.box(*(m[on, :2] - .02).T, *(m[on, :2] + .02).T)); extra = shapely.contains_xy(q, *m[:, :2].T) & ~on & ~shapely.contains_xy(O, *m[:, :2].T); assert not extra.any(), m[extra].round(2).tolist(); print(on.sum(), 'triangles'); return [[[round(v, 3) for v in p] for p in g.exterior.coords[:-1]] for g in getattr(q, 'geoms', [q])]
def bridge(X, m):          # everything that hangs together with the piece at (-2718.7, -304.4)
    u, i = np.unique(np.round(X.reshape(-1, 3), 2), axis=0, return_inverse=True); i = i.ravel().reshape(-1, 3); lab = connected_components(coo_matrix((np.ones(2*len(i)), (np.r_[i[:, 0], i[:, 1]], np.r_[i[:, 1], i[:, 2]])), shape=(len(u),)*2), directed=False)[1][i[:, 0]]
    k = lab == lab[np.argmin(np.linalg.norm(m - (-2718.7, -304.4, -2.2), axis=1))]; assert k.sum() < 200 and X[k][..., 2].min() > -4.3, k.sum(); return k
EDGE = shapely.Polygon([(-3394.1, -293.25), (-3393.5, -292.4), (-3392.6, -291.8), (-3387.8, -291.4), (-3387.8, -291.7), (-3391.9, -292.), (-3392.6, -292.4), (-3393.7, -293.3)])
def kerb(X, m): return shapely.contains_xy(EDGE, *m[:, :2].T) & (m[:, 2] < -6) & (X[..., 2].max(1) > -6.3)
out = take((-2800, -420, -2600, -200), bridge) + take((-3400, -300, -3380, -285), kerb); (land.HERE/'data/hide.json').write_text(json.dumps(out)); print(len(out), 'squares')
