# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The city's own ground inside our outline (triangles as the page loads them, far/cache/small/saldanha/far/cache/uncut), cut at the outline.
Writes cache/city-ground.npz (t: triangles, k: kind) and shots/04-ground.jpg. uv run -q --with numpy --with shapely --with matplotlib --with pillow python parts/saldanha/ground.py"""
import gzip, json, pathlib, struct
import numpy as np, shapely
from shapely import Polygon
HERE = pathlib.Path(__file__).resolve().parent; FAR = HERE.parents[1] / 'far/cache/small/saldanha/far/cache/uncut'
def city(box):
    ix = json.loads((FAR / 'index.json').read_text()); T, K = [], []
    for t in ix['tiles']:
        if not (box[0] < t[1] + 128 and t[1] - 128 < box[2] and box[1] < t[2] + 128 and t[2] - 128 < box[3]): continue
        b = gzip.decompress((FAR / f'{t[0]}.tile').read_bytes()); h = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4 + h]); n, m, o = j['n'], j['m'], 4 + h
        v = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :3] * (.01, .01, .004) + (t[1] - 128, t[2] - 128, -20); k = np.frombuffer(b, 'u1', n, o + 10 * n); f = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3)
        T.append(v[f]); K.append(k[f[:, 0]])
    return np.concatenate(T), np.concatenate(K), ix['kinds']
if __name__ == '__main__':
    P = Polygon(json.loads((HERE / 'data/plan.json').read_text())['outline']); T, K, names = city(P.bounds); poly = shapely.polygons(T[:, :, :2]); hit = shapely.intersects(poly, P); T, K, poly = T[hit], K[hit], poly[hit]; a = np.abs(shapely.area(poly)); up = a > 1e-4
    print(len(T), 'triangles touch the outline,', int((~up).sum()), 'upright'); inside = shapely.area(shapely.intersection(shapely.make_valid(poly), P)); [print(names[i], int((K[up] == i).sum()), 'triangles', round(float(inside[up & (K == i)].sum())), 'm2, z', T[up & (K == i)][:, :, 2].min().round(1), T[up & (K == i)][:, :, 2].max().round(1)) for i in np.unique(K[up])]
    np.savez_compressed(HERE / 'cache/city-ground.npz', t=T, k=K, names=np.array(names))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
    C = {'asphalt': '#444', 'calcada': '#ddd', 'grass': '#6a4', 'stone': '#a87', 'steps': '#c84', 'sett': '#777', 'cycle': '#a55'}; f, x = plt.subplots(figsize=(11, 15)); x.add_collection(PolyCollection(T[up][:, :, :2], facecolors=[C.get(names[i], '#e6e') for i in K[up]], edgecolors='#0002', linewidths=.2)); x.plot(*np.array(P.exterior.coords).T, 'r', lw=.8); b = P.bounds; x.set_xlim(b[0] - 5, b[2] + 5); x.set_ylim(b[1] - 5, b[3] + 5); x.set_aspect('equal'); x.grid(alpha=.3); f.tight_layout(); f.savefig(HERE / 'shots/04-ground.jpg', dpi=95)
