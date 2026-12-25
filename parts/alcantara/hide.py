# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pieces of the simple city that our places take away one by one: writes data/hide.json {place: [small squares, each on the middle of one triangle]}, read by build.py.      CITY=far/cache/next/far-2200 ./run.sh hide.py
Alcantara: the footbridge beside the Infante Santo viaduct (map 98709811), cut by our outline, the rest hung in the air; what sticks out of our three viaduct decks, below or beside; a pavement edge and a painted line under the Alcantara viaduct, whose pavement our road replaces.
Junqueira: two footbridge stairs that end in the air at our outline (98491671, and the one that our own footbridge at x -4160 replaces). Rocha: a slope into the water in the dock mouth.
Again when the simple city changes; it stops if a square would also take something else away."""
import json, os, numpy as np, shapely, decks, land
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
t = land._load('city_tiles', land.P/'cais_do_sodre/tiles.py'); t.FAR = land.P.parent/os.environ.get('CITY', 'far'); t.INDEX = json.loads((t.FAR/'data/index.json').read_text()); OURS = shapely.union_all([land.outline(n) for n in land.NAMES]); out = {n: [] for n in land.NAMES}
def take(name, what, bounds, pick):
    X = t.read(bounds)[0]; m = X.mean(1); free = ~shapely.contains_xy(OURS, *m[:, :2].T); on = pick(X, m) & free; assert on.any(), what
    q = shapely.union_all(shapely.box(*(m[on, :2] - .02).T, *(m[on, :2] + .02).T)); extra = shapely.contains_xy(q, *m[:, :2].T) & ~on & free; assert not (extra & (m[:, 2] < land.H(*m[:, :2].T) + .2)).any(), (what, m[extra].round(2).tolist())
    print(f'{name}: {what}, {on.sum()} triangles', f'and {extra.sum()} straight above or below' if extra.any() else ''); out[name] += [[[round(v, 3) for v in p] for p in g.exterior.coords[:-1]] for g in getattr(q, 'geoms', [q])]
def parts(X):              # number of the piece that each triangle hangs together with
    u, i = np.unique(np.round(X.reshape(-1, 3), 2), axis=0, return_inverse=True); i = i.ravel().reshape(-1, 3); return connected_components(coo_matrix((np.ones(2*len(i)), (np.r_[i[:, 0], i[:, 1]], np.r_[i[:, 1], i[:, 2]])), shape=(len(u),)*2), directed=False)[1][i[:, 0]]
def piece(p, most): return lambda X, m: (lambda L: (lambda k: k if k.sum() < most else 1/0)(L == L[np.argmin(np.linalg.norm(m - p, axis=1))]))(parts(X))
def under(X):              # sides and undersides of the biggest thing that hangs together above the street
    n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); high = X[..., 2].max(1) > land.H(*X.mean(1)[:, :2].T) + .4; L = np.full(len(X), -1); L[high] = parts(X[high]); return (L == np.argmax(np.bincount(L[high]))) & (n[:, 2] < .3*np.linalg.norm(n, axis=1))
def deck(c, w):            # what shows below, beside or on our deck (the city's own road lies up to 9 cm above ours): over 1 m above the ground, undersides and sides of the viaduct itself down to its foot
    c = decks.smooth(c); l = shapely.LineString(c[:, :2]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]
    def pick(X, m):
        V = shapely.points(X[..., :2]); d = shapely.distance(V, l); z = np.interp(shapely.line_locate_point(l, V), s, c[:, 2]); return (d.min(1) < w/2 + 1.5) & (m[:, 2] > land.H(*m[:, :2].T) + np.where(under(X), .3, 1)) & (X[..., 2] < z + .3).all(1) & ((d.max(1) > w/2 + .02) | ((X[..., 2] - z).min(1) < -decks.DEEP[w]) | ((X[..., 2] - z).min(1) > -.1))
    return l.buffer(12).bounds, pick
EDGE = shapely.Polygon([(-3394.1, -293.25), (-3393.5, -292.4), (-3392.6, -291.8), (-3387.8, -291.4), (-3387.8, -291.7), (-3391.9, -292.), (-3392.6, -292.4), (-3393.7, -293.3)])
take('alcantara', 'footbridge', (-2800, -420, -2600, -200), piece((-2718.7, -304.4, -2.2), 200))
for k, (c, w) in enumerate(decks.ROADS['alcantara']): take('alcantara', f'deck {k}', *deck(c, w))
take('alcantara', 'pavement edge and paint', (-3400, -300, -3380, -285), lambda X, m: shapely.contains_xy(EDGE, *m[:, :2].T) & (m[:, 2] < -6))
# the city's own pavement and lawn climb up to its ramp, which is gone: hidden too, and data/patch.json has triangles that lie flat between the street and our floor
def hump(X, m): return (X[..., 2].max(1) > -5.75) & (X[..., 2].max(1) < -4.6) & (np.hypot(*(m[:, :2] - (-3342.5, -259.5)).T) < 14)
BOX = (-3365, -285, -3315, -235); take('alcantara', 'hump at the ramp', BOX, hump)
X = t.read(BOX)[0]; m = X.mean(1); free = ~shapely.contains_xy(OURS, *m[:, :2].T); on = hump(X, m) & free; left = X[free & ~on & (X[..., 2].max(1) < -5)].reshape(-1, 3); patch = []
for p in shapely.get_parts(shapely.union_all([shapely.Polygon(x[:, :2]) for x in X[on]]).buffer(.03).buffer(-.03).simplify(.02)):
    if p.area < .3: continue
    q = np.array([v for v in shapely.get_coordinates(p.exterior)[:-1]]); z = []
    for v in q: near = left[np.hypot(*(left[:, :2] - v).T) < .06]; z.append(float(near[:, 2].max()) if len(near) else float(land.H(v[:1], v[1:])[0]))
    height = lambda v: z[int(np.argmin(np.hypot(*(q - v).T)))]; patch.append({'edge': q.round(3).tolist(), 'triangles': [[[round(float(a), 3), round(float(b), 3), round(height((a, b)), 3)] for a, b in shapely.get_coordinates(shapely.orient_polygons(k))[:3]] for k in shapely.get_parts(shapely.constrained_delaunay_triangles(p))]})
(land.HERE/'data/patch.json').write_text(json.dumps(patch)); print('patches', [(round(shapely.Polygon(p['edge']).area, 1), len(p['triangles']), min(v[2] for k in p['triangles'] for v in k), max(v[2] for k in p['triangles'] for v in k)) for p in patch])
take('junqueira', 'stairs west', (-4240, -520, -4080, -330), piece((-4157, -428, -3.5), 500))          # the stairs at (-4524, -408) lie inside our line since 25 December: the page hides them with the ground
take('rocha', 'dock mouth', (-2270, -620, -2235, -590), lambda X, m: np.hypot(*(m[:, :2] - (-2252, -603)).T) < 9)
(land.HERE/'data/hide.json').write_text(json.dumps(out)); print({n: len(v) for n, v in out.items()})
