# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Check: open ground of every triangle the page hides for us (its centre lies inside our outline) that our floor does not cover.   $U parts/bica/holes.py   (after paving.py)"""
import json
import numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
import place, tiles, lines
F = np.load(place.H / 'cache/floors.npz'); T, M = F['T'].astype(float), F['M']; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = (np.abs(n[:, 2]) > .05*np.linalg.norm(n, axis=1) + 1e-9) & ~np.isin(M, ['steel', 'groove']); h = lines.Height(T[up])
o = Polygon(json.loads((place.H / 'data/outline.json').read_text())['outline']); hs = unary_union([g for g, *_ in place.feet().values()]); x0, y0, x1, y1 = o.bounds; q = np.array(np.meshgrid(np.arange(x0 - 8, x1 + 8, .25), np.arange(y0 - 8, y1 + 8, .25))).reshape(2, -1).T
C = tiles.ground()[0]; c = C.mean(1); mine = unary_union(shapely.buffer(shapely.polygons(C[shapely.contains_xy(o, c[:, 0], c[:, 1])][:, :, :2]), .001)); al = Polygon(json.loads(tiles.ALECRIM.read_text())['outline']).buffer(0)
q = q[shapely.contains_xy(mine.difference(hs.buffer(.05)).difference(al.buffer(.05)), q[:, 0], q[:, 1])]; P = shapely.polygons(C[~shapely.contains_xy(o, c[:, 0], c[:, 1])][:, :, :2]); stay = shapely.STRtree(P[shapely.area(P) > 1e-6])
z = np.concatenate([h(p) for p in np.array_split(q, 60)]); b = q[np.isnan(z)]; hit = np.zeros(len(b), bool); hit[np.unique(stay.query(shapely.points(b), 'intersects')[0])] = True; b = b[~hit]
print('open ground points', len(q), 'covered by nobody', len(b)); g, k = np.unique((b/2).round().astype(int), axis=0, return_counts=True); print([(*(g[i]*2).tolist(), int(k[i])) for i in k.argsort()[::-1][:15]])
assert len(b) < 40, 'holes in the floor'
