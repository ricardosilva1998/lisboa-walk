# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees of the zone from the laser: every crown top over 4 m high that is not a building -> data/trees.json [x, y, foot, height, crown radius, kind from the city list or null].
uv run -q --python 3.13 --with shapely --with scipy --with numpy --with rasterio --with pyproj python parts/estrela/trees.py"""
import sys; sys.path[:0] = ['tools', 'parts/estrela']
import guard, json, pathlib, numpy as np, shapely
from scipy.ndimage import maximum_filter, gaussian_filter
from height import height
HERE = pathlib.Path(__file__).resolve().parent; M = json.loads((HERE / 'data/map.json').read_text()); Z = shapely.Polygon(json.loads((HERE / 'place.json').read_text())['outline'])
houses = shapely.unary_union([shapely.make_valid(shapely.Polygon(r[0], r[1:])) for a in M['areas'].values() if 'building' in a['tags'] for r in a['rings'] if len(r[0]) > 3]).buffer(1.5)
x0, y0, x1, y1 = Z.bounds; X, Y = np.meshgrid(np.arange(x0, x1, 1.), np.arange(y0, y1, 1.)); g, t = [a.reshape(X.shape) for a in height(X.ravel(), Y.ravel())]; h = t - g; h[~shapely.contains_xy(Z, X, Y) | shapely.contains_xy(houses, X, Y)] = 0; s = gaussian_filter(np.nan_to_num(h), 1.2)
top = (s == maximum_filter(s, footprint=np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.2)) & (s > 3.5); out = []; P = np.argwhere(top); xy = np.array([[X[i, j], Y[i, j]] for i, j in P])
city = [(a['ESPECIE_VA'], *g_[0]) for a, g_ in M['city-trees'] if shapely.contains_xy(Z, *g_[0])]
def tree(x, y, r, kind): i, j = round(y - y0), round(x - x0); q = np.nan_to_num(h[max(i - 2, 0):i + 3, max(j - 2, 0):j + 3]).max(); return [round(float(x), 1), round(float(y), 1), round(float(g[min(i, g.shape[0] - 1), min(j, g.shape[1] - 1)]), 2), round(float(q), 1), round(float(r), 1), kind]
own = np.array([c[1:] for c in city]); wild = [p for p in xy if np.hypot(*(own - p).T).min() > 4]; every = np.array([*own, *wild])      # the city's list first (exact place and kind), then crowns that it does not know
for n, p in enumerate(every): d = np.hypot(*(every - p).T); d[n] = 99; out.append(tree(*p, np.clip(d.min() * .55, 1.5, 7), city[n][0] if n < len(city) else None))
(HERE / 'data/trees.json').write_text(json.dumps(out)); H = np.array([o[3] for o in out]); park = shapely.Polygon(M['lines']['23697561']['xy']); print(len(out), 'crowns, in the garden', int(shapely.contains_xy(park, every[:, 0], every[:, 1]).sum()), 'height quarters', np.percentile(H, [0, 25, 50, 75, 100]), 'cover', round(float((h > 3).sum() / Z.area), 2), 'from the city list', len(city), 'only in the laser', len(wild)); print('tallest', sorted(out, key=lambda o: -o[3])[:12])
