# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Every tree inside the castle's outline: place and species from the city's list (CC0), height and crown from the laser scan. Writes trees.json: x, y, ground, height, crown radius, kind.
uv run -q --with numpy --with scipy --with rasterio --with pyproj --with matplotlib --with shapely python parts/castle/trees.py"""
import json, sys
import numpy as np
from matplotlib.path import Path
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import plan
from plan import HERE, ROOT, OUTLINE
sys.path[:0] = [str(ROOT/p) for p in ('far', 'city', 'tools')]
from height import height
from map import xy
KIND = {'Pinus': 'pine', 'Cupressus': 'cypress', 'Cedrus': 'cypress', 'Olea': 'olive', 'Citrus': 'small', 'Arbutus': 'small', 'Laurus': 'small', 'Ligustrum': 'small'}      # all others: broad
ground = plan.city_ground(); P = Path(OUTLINE); S = .5; X0, Y0 = 370, -375
X, Y = np.meshgrid(np.arange(X0, 650, S) + S/2, np.arange(Y0, -40, S) + S/2); top = height(X.ravel(), Y.ravel())[1].reshape(X.shape); tall = np.nan_to_num(top - ground(X, Y))
at = lambda x, y: (((np.asarray(y) - Y0)/S).astype(int), ((np.asarray(x) - X0)/S).astype(int))
# what is wall is no crown
M = plan.build(lambda x, y: np.zeros(np.shape(x))); wall = np.zeros(X.shape, bool); pts = np.c_[X.ravel(), Y.ravel()]
for p, tag, name in M.f:
    n = np.cross(p[1] - p[0], p[2] - p[0])
    if abs(n[2]) > .7*np.linalg.norm(n) and tag != 'old': wall |= Path(p[:, :2]).contains_points(pts, radius=.9).reshape(X.shape) | Path(p[::-1, :2]).contains_points(pts, radius=.9).reshape(X.shape)
houses = json.loads((ROOT/'far/data/houses.json').read_text())['houses']      # ids only: their outlines come from the map
from osm import load
A = load()[-1]; mine = 'w1382432568 w27022973 w246379169 w591833135 w1382769668 w168984058'.split() + [f'r{i}' for i in range(19072289, 19072301)]      # the towers, which the map calls buildings
for k, (t, g) in A.items():
    if k in houses and k not in mine and g.centroid.x > 370 and g.centroid.x < 650 and -375 < g.centroid.y < -40: wall |= Path(np.array(g.exterior.coords)).contains_points(pts, radius=.6).reshape(X.shape)
leaf = (tall > 2.2) & ~wall; T = []
for e in json.loads((ROOT/'far/cache/city-trees.json').read_text()):
    if not e['geometry'].get('x'): continue
    a, b = xy(e['geometry']['y'], e['geometry']['x'])
    if P.contains_point((a, b)) and not wall[at(a, b)]: T.append((a, b, KIND.get(e['attributes']['ESPECIE_VA'].split()[0], 'broad'), e['attributes']['ESPECIE_VA'].startswith('N')))
keep = [];                                                                     # one trunk per 1.5 m
for t in T:
    if all((t[0] - q[0])**2 + (t[1] - q[1])**2 > 2.2 for q in keep): keep.append(t)
T = keep; xyT = np.array([t[:2] for t in T]); cells = np.argwhere(leaf); cx = np.c_[X[leaf], Y[leaf]]
soft = nd.gaussian_filter(np.where(leaf, tall, 0), 2); peak = (soft == nd.maximum_filter(soft, 13)) & (soft > 4)      # crowns the list does not know
for a, b in np.c_[X[peak], Y[peak]]:
    if P.contains_point((a, b)) and cKDTree(xyT).query((a, b))[0] > 6: T.append((a, b, 'broad', True))
xyT = np.array([t[:2] for t in T]); wide = np.array([{'pine': 1.0, 'cypress': 2.4, 'olive': 1.35, 'small': 2.2, 'broad': 1.1}[t[2]] for t in T])
d, i = cKDTree(xyT).query(cx, k=6, distance_upper_bound=11); w = d*np.append(wide, 1)[np.minimum(i, len(T))]; own = np.where(np.isfinite(w.min(1)), i[np.arange(len(i)), w.argmin(1)], -1)
out = []
for k, (a, b, kind, unknown) in enumerate(T):
    c = own == k; n = c.sum()
    if n < 6: h, r = 2.6, 1.1
    else: h = float(np.percentile(tall[leaf][c], 92)); r = float(np.sqrt(n*S*S/np.pi))*1.08
    if n < 6 and unknown: continue
    if unknown and h > 11.5 and r > 3 and b < -190: kind = 'pine'               # the tall ones in the park are pines in every photo
    lo, hi = {'pine': (.3, .75), 'cypress': (.09, .16), 'olive': (.32, .6), 'small': (.3, .55), 'broad': (.28, .5)}[kind]; h = min(h, {'olive': 9, 'small': 5}.get(kind, 25)); r = float(np.clip(r, lo*h, hi*h)); r = min(r, 8.5)
    out.append([round(a, 2), round(b, 2), round(float(ground(a, b)), 2), round(h, 2), round(r, 2), kind])
# leaves the list does not explain: more trees, biggest free spots first
free = leaf & P.contains_points(pts).reshape(X.shape)
for a, b, _, h, r, k in out: free &= (X - a)**2 + (Y - b)**2 > (r*.9)**2
for _ in range(90):
    room = nd.distance_transform_edt(free)*S; j, i = np.unravel_index(room.argmax(), room.shape); r = room[j, i]
    if r < 1.3: break
    a, b = float(X[j, i]), float(Y[j, i]); near = (X - a)**2 + (Y - b)**2 < r*r; h = float(np.percentile(tall[near & free], 80)); r = float(np.clip(r*1.25, .28*h, 6)); low = h < 5.5
    out.append([round(a, 2), round(b, 2), round(float(ground(a, b)), 2), round(h, 2), round(r, 2), 'pine' if h > 12 and b < -190 else 'small' if low else 'broad']); free &= (X - a)**2 + (Y - b)**2 > r*r
out = [t for t in out if np.hypot(t[0] - 485.5, t[1] + 205.8) > .5]      # photo 636 is taken from this spot: open sky, no tree
# no crown grows through a wall: where wall and crown are at one height, the crown ends at the wall
import shapely, plan
solid = [(shapely.Polygon(q), top) for q, _, _, top, _ in plan.TOWERS.values()]
for A, B, l, r, z, side in plan.WALLS.values(): a, b, L, t, m = plan.unit(A, B); solid.append((shapely.Polygon([a - m*r, b - m*r, b + m*l, a + m*l]), max(np.atleast_1d(z)) + 1.9*(side != '')))
for A, B, foot, _, _, top, thick in plan.BARBICAN: a, b, L, t, m = plan.unit(A, B); solid.append((shapely.Polygon([a - m*foot, b - m*foot, b + m*thick, a + m*thick]), top))
cut = 0
for t in out:
    d = min([w.distance(shapely.Point(t[:2])) for w, top in solid if top > t[2] + t[3]*{'pine': .62, 'cypress': 0}.get(t[5], .30)], default=99)
    if d + .3 < t[4]: t[4] = round(max(d + .3, .16*t[3] if t[5] != 'cypress' else .09*t[3]), 2); cut += 1
print('crowns cut back at walls:', cut)
(HERE/'trees.json').write_text('[' + ',\n'.join(json.dumps(t) for t in out) + ']\n')
import collections; print(len(out), collections.Counter(t[5] for t in out)); [print(k, 'height', np.percentile([t[3] for t in out if t[5] == k], [10, 50, 90]).round(1), 'radius', np.percentile([t[4] for t in out if t[5] == k], [10, 50, 90]).round(1)) for k in ('pine', 'olive', 'broad', 'cypress', 'small')]
cover = np.zeros(X.shape, bool)
for a, b, _, h, r, k in out: cover |= (X - a)**2 + (Y - b)**2 < r*r
q = leaf & P.contains_points(pts).reshape(X.shape); print('laser crowns covered', round((cover & q).sum()/q.sum(), 2), ' crowns where the laser sees none', round((cover & ~leaf & ~wall).sum()/cover.sum(), 2))
