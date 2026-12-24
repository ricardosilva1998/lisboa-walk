# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city's own ground triangles round the castle, read from far/tiles: our paving lies exactly on them."""
import gzip, json, struct
import numpy as np
from plan import ROOT, HERE
def ground(x0, y0, x1, y1):
    """Triangles that touch the box, from our own copy: corners (n, 3, 3) in project metres, kind name per triangle, way number per triangle."""
    z = np.load(HERE/'data/ground.npz'); T = z['T'].astype(float); ok = (T[:, :, 0].max(1) > x0) & (T[:, :, 0].min(1) < x1) & (T[:, :, 1].max(1) > y0) & (T[:, :, 1].min(1) < y1); return T[ok], z['kinds'][z['K'][ok]], z['W'][ok]
def top(T, p):
    """Height of the highest triangle over each point, nan where there is none."""
    import shapely; z = np.full(len(p), np.nan); i, j = shapely.STRtree([shapely.Polygon(q[:, :2]) for q in T]).query(shapely.points(p), 'intersects'); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = abs(n[j, 2]) > 1e-6; i, j = i[up], j[up]
    h = T[j, 0, 2] - ((p[i] - T[j, 0, :2])*n[j, :2]).sum(1)/n[j, 2]; o = np.argsort(h); z[i[o]] = h[o]; return z
def freeze(ROOT, box=(300, -450, 700, 0)):
    """python city.py freeze [folder that holds far/]: copy the ground round the castle out of far/tiles. Then near.py, far.py, place.py, walk.py, and woods.py if lamps.json changed.
    The smooth height grid moves by as much as the tiles did: far/cache/graded.npz is shared and often belongs to another build than far/tiles."""
    old = np.load(HERE/'data/ground.npz'); x0, y0, x1, y1 = box; T, K, W = tiles(ROOT, *box); kinds, k = np.unique(K, return_inverse=True); x, y = np.meshgrid(np.arange(x0, x1 + 1.), np.arange(y0, y1 + 1.)); p = np.c_[x.ravel(), y.ravel()]
    d = np.nan_to_num(top(T.astype(float), p) - top(old['T'].astype(float), p)).reshape(x.shape); assert old['grid'].shape == x.shape
    np.savez_compressed(HERE/'data/ground.npz', T=T.astype('f4'), K=k.astype('u1'), kinds=kinds.astype(str), W=W.astype(str), grid=(old['grid'] + d).astype('f4'), at=old['at']); print(len(T), 'triangles; grid moved > 5 cm at', int((abs(d) > .05).sum()), 'of', d.size, 'most', round(float(abs(d).max()), 2))
def tiles(ROOT, x0, y0, x1, y1):
    index = json.loads((ROOT/'far/data/index.json').read_text()); S = index['tile']; T, K, W = [], [], []
    for t, x, y, *_ in index['tiles']:
        if x + S < x0 or x > x1 or y + S < y0 or y > y1: continue
        raw = gzip.decompress((ROOT/f'far/tiles/{t}.tile').read_bytes()); h, = struct.unpack('<I', raw[:4]); head = json.loads(raw[4:4 + h]); n, m, o = head['n'], head['m'], 4 + h
        p = np.frombuffer(raw, '<u2', 4*n, o).reshape(-1, 4); kind = np.frombuffer(raw, np.uint8, n, o + 10*n); idx = np.frombuffer(raw, '<u4' if n > 65535 else '<u2', m, o + 12*n).reshape(-1, 3).astype(int)
        way = np.zeros(len(idx), object)
        for r in head['runs']: way[r[2]:r[2] + r[3]] = r[0]
        P = np.c_[p[:, 0]*.01 - S/2 + x, p[:, 1]*.01 - S/2 + y, p[:, 2]*.004 - 20.][idx]; ok = (P[:, :, 0].max(1) > x0) & (P[:, :, 0].min(1) < x1) & (P[:, :, 1].max(1) > y0) & (P[:, :, 1].min(1) < y1); T.append(P[ok]); K.append(kind[idx[:, 0]][ok]); W.append(way[ok])
    return np.concatenate(T), np.array(index['kinds'])[np.concatenate(K)], np.concatenate(W)
if __name__ == '__main__':
    import collections, pathlib, shapely, sys, plan
    if sys.argv[1:2] == ['freeze']: freeze(pathlib.Path(sys.argv[2]).resolve() if sys.argv[2:] else ROOT)
    T, K, W = ground(370, -370, 645, -45); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = n[:, 2]/(np.linalg.norm(n, axis=1) + 1e-12); o = shapely.contains_xy(shapely.Polygon(plan.OUTLINE), T[:, :, 0].mean(1), T[:, :, 1].mean(1)); print(len(T), 'triangles', collections.Counter(zip(K[o], (up[o] > .5).tolist())))
    g = plan.city_ground(); d = T[o & (up > .5)].mean(1); print('mesh against the graded grid', np.percentile(d[:, 2] - g(d[:, 0], d[:, 1]), [1, 5, 50, 95, 99]).round(2))
    near = np.hypot(T[:, :, 0].mean(1) - 483, T[:, :, 1].mean(1) + 190) < 5; print(collections.Counter(zip(K[near], W[near].tolist())), T[near][:, :, 2].max(1).round(1)[:60])
