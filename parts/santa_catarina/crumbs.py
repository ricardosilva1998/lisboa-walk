# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Crumbs of retaining wall: pieces less than 70 cm long but more than 1.5 m high stand on the pavement like boards (before number 63 of Calçada do Combro, 24 December). Takes them out of data/floor.json, picture and obstacle. After ground.py, before edge.py; a second run finds nothing.
uv run -q --with numpy --with scipy python parts/santa_catarina/crumbs.py"""
import json, pathlib, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P = pathlib.Path(__file__).resolve().parent / 'data/floor.json'; D = json.loads(P.read_text()); M = D['mesh']['wall']; V = np.array(M['v'], float).reshape(-1, 3) / 100 + [*D['at'], 0]; F = np.array(M['f']).reshape(-1, 3)
key = np.unique((V[:, :2] * 12).round().astype(int), axis=0, return_inverse=True)[1].reshape(-1); K = key[F]; n = key.max() + 1      # joined in plan, corners up to 8 cm apart
c = connected_components(coo_matrix((np.ones(2 * len(K)), (np.r_[K[:, 0], K[:, 1]], np.r_[K[:, 1], K[:, 2]])), (n, n)), False)[1][K[:, 0]]; gone = np.zeros(len(F), bool); spots = []
for k in np.unique(c):
    v = V[F[c == k]].reshape(-1, 3); lo, hi = v.min(0), v.max(0)
    if np.hypot(*(hi - lo)[:2]) < .7 and hi[2] - lo[2] > 1.5: gone |= c == k; spots.append((lo + hi) / 2); print('crumb at', ((lo + hi) / 2).round(1).tolist(), 'size', (hi - lo).round(2).tolist(), (c == k).sum(), 'triangles')
near = lambda w: any(np.hypot((w[0] + w[2]) / 2 - s[0], (w[1] + w[3]) / 2 - s[1]) < .35 and np.hypot(w[2] - w[0], w[3] - w[1]) < .3 and w[5] < s[2] + 6 for s in spots)
walls = [w for w in D['walls'] if not near(w)]; print(len(spots), 'crumbs,', int(gone.sum()), 'triangles,', len(D['walls']) - len(walls), 'obstacles'); M['f'] = F[~gone].reshape(-1).tolist(); D['walls'] = walls
if spots: P.write_text(json.dumps(D, ensure_ascii=False, separators=(',', ':')))
