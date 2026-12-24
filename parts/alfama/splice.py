# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Take one corner of a new floor into the reviewed one: outside BOX the old floor stays to the last centimetre.   $U parts/alfama/splice.py <old floors.npz>   (new = cache/floors.npz, result goes there)"""
import sys
import numpy as np, shapely
from shapely.geometry import Polygon
from study import HERE
from floors import tri, area2
import lines
BOX = shapely.box(523.6, -568.9, 543.5, -559.0)      # corner of Rua da Saudade
def cut(D, keep):
    T, M, UV = D['T'].astype(float), D['M'], D['uv'].astype(float); P = shapely.polygons(T[:, :, :2]); flat = np.abs(area2(T)) > 1e-4; far = ~shapely.intersects(P, BOX.boundary); mid = shapely.contains_xy(BOX, *T.mean(1)[:, :2].T) == keep
    out = [(T[m], M[m], UV[m]) for m in [(far | ~flat) & mid]]
    for i in np.flatnonzero(~far & flat):
        q = tri(P[i].buffer(0).intersection(BOX) if keep else P[i].buffer(0).difference(BOX))
        if not len(q): continue
        if (area2(T[i][None])[0] < 0) != (area2(q[:1])[0] < 0): q = q[:, ::-1]
        A = np.linalg.solve(np.c_[T[i][:, :2], np.ones(3)], np.c_[T[i][:, 2], UV[i]]); v = np.dstack([q, np.ones(q.shape[:2])]) @ A; out.append((np.dstack([q, v[..., :1]]), np.repeat(M[i], len(q)), v[..., 1:]))
    return [np.concatenate(c) for c in zip(*out)]
if __name__ == '__main__':
    old, new = np.load(sys.argv[1]), np.load(HERE / 'cache/floors.npz'); new = {k: new[k] for k in new.files}; a, b = cut(old, False), cut(new, True)
    lie = lambda D: lines.Height(D['T'][(np.abs(area2(D['T'])) > 1e-3) & ~np.isin(D['M'], ('steel', 'groove', 'kerb'))].astype(float)); q = shapely.get_coordinates(BOX.exterior.segmentize(.25)); d = lie(old)(q) - lie(new)(q); d = d[np.isfinite(d)]; print('step along the cut: most', np.abs(d).max().round(3), 'm, over 3 cm at', [(round(float(x), 1), round(float(y), 1)) for (x, y), v in zip(q[np.isfinite(lie(old)(q) - lie(new)(q))], d) if abs(v) > .03][:12])
    np.savez_compressed(HERE / 'cache/floors.npz', T=np.concatenate([a[0], b[0]]).astype('f4'), M=np.concatenate([a[1], b[1]]), uv=np.concatenate([a[2], b[2]]).astype('f4')); print('floor', len(a[0]), 'old +', len(b[0]), 'new triangles')
