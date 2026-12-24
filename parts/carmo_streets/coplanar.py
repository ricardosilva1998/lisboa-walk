# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Surfaces of different colour that lie in one plane and overlap flicker in the walk (REVIEW1, finding 26). Lists them for the sample, no Blender:
uv run -q --with numpy --with shapely --with pillow python parts/carmo_streets/coplanar.py"""
import collections, pathlib, sys
import numpy as np, shapely
sys.argv = ['dry']; H = pathlib.Path(__file__).resolve().parent; src = (H / 'dry.py').read_text(); G = {'__name__': 'x', '__file__': str(H / 'dry.py')}; exec(compile(src[:src.index('COL=dict')], 'dry.py', 'exec'), G)
T, M = [], []
for side, kit in (('front', G['K']), ('room', G['R'])):
    for m, L in kit.data.items():
        if m not in ('leaded_uv', 'leather', 'paper'): t = np.concatenate([t for t, _ in L]); T.append(t); M += [(side, m)] * len(t)
T = np.concatenate(T); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); ok = a > 4e-5; T, n, M = T[ok], (n / np.maximum(a, 1e-12)[:, None])[ok], [m for m, o in zip(M, ok) if o]
key = np.round(np.c_[n * 200, (n * T[:, 0]).sum(1) * 4000]).astype(int); planes = collections.defaultdict(list); [planes[tuple(k)].append(i) for i, k in enumerate(key)]; found = collections.Counter(); where = {}
for ids in planes.values():
    if len({M[i] for i in ids}) < 2: continue
    drop = int(np.abs(n[ids[0]]).argmax()); keep = [q for q in range(3) if q != drop]; P = [shapely.Polygon(T[i][:, keep]) for i in ids]; tree = shapely.STRtree(P)
    for u, v in zip(*tree.query(P, predicate='intersects')):
        if u < v and M[ids[u]] != M[ids[v]] and (x := P[u].intersection(P[v]).area) > 4e-5: k = tuple(sorted((M[ids[u]], M[ids[v]]))); found[k] += x; where.setdefault(k, T[ids[u]].mean(0).round(2).tolist())
for k, x in found.most_common(): print(k, f'{x * 1e4:.0f} cm2, first at', where[k])
print('none' if not found else f'{len(found)} pairs')
