# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tree crowns from the laser: outside every house of the map, 4 m or more above the ground -> data/trees.json [x, y, ground, top, m2]. Trunks are guessed at the highest point (+-2 m).
uv run -q --with numpy --with scipy --with 'shapely>=2.1' python parts/sao_carlos/trees.py"""
import json
import numpy as np, shapely
from scipy import ndimage as nd
from laser import x, y, G, S, m, HERE
house = shapely.union_all([shapely.make_valid(shapely.Polygon(r[0], r[1:])) for r in (h['rings'] for h in m['houses'])]).buffer(1.2)
zone = shapely.make_valid(shapely.Polygon(json.loads((HERE/'place.json').read_text())['outline']))
free = shapely.contains_xy(zone, x, y) & ~shapely.contains_xy(house, x, y)
g = nd.generic_filter(G, np.nanmedian, 9, mode='nearest'); h = np.where(free & np.isfinite(S), S - g, 0)
s = nd.gaussian_filter(h, 1.2); peak = (s == nd.maximum_filter(s, 7)) & (s > 3.5); out = []
own = nd.label(h > 3)[0]
for i, j in zip(*np.nonzero(peak)):
    near = (np.hypot(x - x[i, j], y - y[i, j]) < 6) & (h > 3) & (own == own[i, j])
    if near.sum() >= 12: out.append([float(x[i, j]), float(y[i, j]), round(float(g[i, j]), 1), round(float(np.percentile(S[near], 95)), 1), int(near.sum())])
assert len(out) > 5
(HERE/'data/trees.json').write_text('[\n' + ',\n'.join(map(json.dumps, out)) + '\n]\n')
for t in out: print(t)
