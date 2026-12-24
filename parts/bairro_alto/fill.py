# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Slivers between our outline and a neighbour's: the page hides the simple city's triangle there (its middle lies in a neighbour's outline), and nobody's floor reaches it. We lay them, at the city's own height.
uv run -q --with numpy --with "shapely>=2.1" python parts/bairro_alto/fill.py      -> data/fill.json [[x, y, z] * 3, ...]; build.py adds them to both floors. Run it after a new simple city or a new outline of Bica, Chiado, São Roque, Santa Catarina"""
import json, pathlib, numpy as np, shapely
from shapely.geometry import Polygon, Point
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; line = lambda n: Polygon(json.loads((ROOT / f'parts/{n}/place.json').read_text())['outline']).buffer(0)
US, NEXT = line('bairro_alto'), [line(n) for n in ('bica', 'chiado', 'sao_roque', 'santa_catarina')]; m = np.load(ROOT / 'far/cache/mesh.npz'); names = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; X, K = m['X'].astype(float), np.array(names)[m['K']]
b = US.bounds; c = X[:, :, :2].mean(1); n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); q = (n[:, 2] > .3 * np.linalg.norm(n, axis=1) + 1e-9) & (c[:, 0] > b[0] - 20) & (c[:, 0] < b[2] + 20) & (c[:, 1] > b[1] - 20) & (c[:, 1] < b[3] + 20) & np.isin(K, ['asphalt', 'tram', 'sett', 'pavement', 'square', 'path', 'lane', 'stone', 'steps']); X, K, c = X[q], K[q], c[q]
hid = np.any([shapely.contains_xy(o, *c.T) for o in NEXT], 0) & ~shapely.contains_xy(US, *c.T); own = shapely.union_all([US, *NEXT]); edge = US.buffer(1.5); out, found = [], []
for t, k in zip(X[hid], K[hid]):
    r = Polygon(t[:, :2]).difference(own).intersection(edge); a, b_, c_ = t; w = np.cross(b_ - a, c_ - a)
    for g in getattr(r, 'geoms', [r]):
        if g.geom_type != 'Polygon' or g.buffer(-.015).is_empty: continue
        g = g.buffer(.03, join_style='mitre'); found.append((round(g.area, 2), k, [round(v, 1) for v in g.representative_point().coords[0]]))
        for s in shapely.constrained_delaunay_triangles(g).geoms: s = np.array(shapely.geometry.polygon.orient(s).exterior.coords[:3]); out.append(np.c_[s, a[2] - ((s - a[:2]) @ w[:2]) / w[2]].round(3).tolist())
(HERE / 'data/fill.json').write_text(json.dumps(out)); print(len(out), 'triangles,', round(sum(f[0] for f in found), 1), 'm2 in', len(found), 'slivers; largest', sorted(found, key=lambda f: -f[0])[:8])
