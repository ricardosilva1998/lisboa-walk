# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? Joins floor squares of 25 cm on every level (streets under the arches too) round all walls and posts, body .3 m, steps up to 40 cm. Lists floor nobody reaches and ways out that are closed. No queue.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/cais_do_sodre/walk.check.py      (--map also draws cache/walk.png)"""
import json, sys
import numpy as np, shapely
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import plan
H, S, BODY, STEP = plan.HERE, .25, .3, .4; G = np.load(H / 'cache/ground.npz'); T, K, N = G['T0'].astype(float), G['K0'], [str(k) for k in G['kinds']]; out = plan.region()[0]
W = json.loads((H / 'data/walk.json').read_text()); F = json.loads((H / 'data/houses.json').read_text()); walls = W['walls'] + [[*f['a'], *f['b'], min(f['z']) - 1, 9e3] for f in F]
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
print('kinds', {N[k]: int((K == k).sum()) for k in range(len(N))}); T = T[(np.abs(n[:, 2]) > 1e-6)]; K = K[np.abs(n[:, 2]) > 1e-6]
o = T[:, :, :2].min((0, 1)) - 1; size = np.ceil((T[:, :, :2].max((0, 1)) + 1 - o) / S).astype(int)
def squares(b): i = [np.arange(max(0, int((b[k] - o[k]) / S)), min(size[k], int((b[k + 2] - o[k]) / S) + 2)) for k in (0, 1)]; return (g.ravel() for g in np.meshgrid(*i, indexing='ij'))
I, J, Z, Q = [], [], [], []
for t, k in zip(T, K):
    i, j = squares((*t[:, :2].min(0), *t[:, :2].max(0))); p = np.c_[i, j] * S + o; M = np.c_[t[:, :2], np.ones(3)]; w = np.c_[p, np.ones(len(p))] @ np.linalg.inv(M); m = (w > -1e-6).all(1)
    I.append(i[m]); J.append(j[m]); Z.append(w[m] @ t[:, 2]); Q.append(np.full(m.sum(), k))
I, J, Z, Q = map(np.concatenate, (I, J, Z, Q)); cell = I.astype(np.int64) * size[1] + J; r = np.lexsort((Z, cell)); I, J, Z, Q, cell = (v[r] for v in (I, J, Z, Q, cell))
keep = np.r_[True, (np.diff(cell) > 0) | (np.diff(Z) > .1)] & ~((Q == N.index('sand')) & (Z < -9.9));      # sand under the river is no floor
I, J, Z, Q, cell = (v[keep] for v in (I, J, Z, Q, cell)); keep = np.ones(len(I), bool); I, J, Z, Q, cell = (v[keep] for v in (I, J, Z, Q, cell)); P = np.c_[I, J] * S + o; free = np.ones(len(I), bool)
def stamp(g, z0, z1, r):
    i, j = squares(g.buffer(r).bounds); c = i * size[1] + j; a, b = np.searchsorted(cell, c), np.searchsorted(cell, c, 'right'); q = np.concatenate([np.arange(x, y) for x, y in zip(a, b)] or [[]]).astype(int)
    q = q[(Z[q] < z1 - .1) & (Z[q] + 1.7 > z0)]; free[q[shapely.distance(g, shapely.points(P[q])) < r]] = False
for ax, ay, bx, by, z0, z1 in walls: stamp(shapely.LineString([(ax, ay), (bx, by)]), z0, z1, BODY)
for x, y, r, z0, z1 in W['posts']: stamp(shapely.Point(x, y), z0, z1, r + BODY)
E = []
for d in (1, size[1]):      # to the next square, on every level within a step
    c = cell + d; a = np.searchsorted(cell, c)
    for k in range(3): b = np.minimum(a + k, len(cell) - 1); m = (cell[b] == c) & (np.abs(Z[b] - Z) < STEP) & free & free[b]; E.append(np.c_[np.flatnonzero(m), b[m]])
E = np.concatenate(E); lab = connected_components(coo_matrix((np.ones(len(E)), E.T), (len(cell),) * 2), directed=False)[1]; main = np.bincount(lab[free]).argmax(); shore = np.flatnonzero(free & (Q == N.index('sand'))); wet = free & np.isin(lab, [main, lab[shore[np.hypot(*(P[shore] - (-67.5, -826)).T).argmin()]]])      # down to the beach one comes over the steps of Praça do Comércio
print('floor m2', round(len(cell) * S * S), 'free', round(free.sum() * S * S), f'reached {wet.sum() / free.sum():.4f}'); dry = np.bincount(lab[free & ~wet], minlength=lab.max() + 1)
for l in np.argsort(-dry)[:25]:
    q = lab == l
    if dry[l] * S * S > 1 and {N[k] for k in Q[q]} != {'block'}: print('  closed off', round(dry[l] * S * S, 1), 'm2 at', P[q].mean(0).round(1).tolist(), 'z', Z[q].mean().round(2), sorted({N[k] for k in Q[q]}))
block = np.array(['block' in k for k in N])[Q]; street = shapely.STRtree(shapely.points(P[~block]))      # block: ground between the houses, no way out
e, shut, near = out.exterior, [], shapely.STRtree(shapely.points(P[wet])); solid = shapely.union_all([shapely.LineString([w[:2], w[2:4]]) for w in walls]).buffer(.7); last = -9
for d in np.arange(0, e.length, 1.):
    p = e.interpolate(d)
    if solid.contains(p) or len(near.query(p, predicate='dwithin', distance=1.2)) or not len(street.query(p, predicate='dwithin', distance=.5)): continue
    if d - last > 1: shut.append([0, (round(p.x, 1), round(p.y, 1)), 0])
    last = d; shut[-1][0] += 1; shut[-1][2] = (round(p.x, 1), round(p.y, 1))
shut = [q for q in shut if q[0] > 1]      # one step beside a house corner is no closed way
print('closed at the border (m, from, to):', *shut or ['nowhere'], sep='\n  ')
if '--map' in sys.argv:
    from PIL import Image, ImageDraw
    a = np.full((*size, 3), 255, np.uint8); a[I[block], J[block]] = 215; a[I[~block], J[~block]] = (230, 60, 40); a[I[wet], J[wet]] = (150, 205, 150); a[I[wet & block], J[wet & block]] = (240, 200, 90); m = Image.fromarray(a.transpose(1, 0, 2)[::-1]); d = ImageDraw.Draw(m)
    for w in walls: d.line([((w[k] - o[0]) / S, size[1] - 1 - (w[k + 1] - o[1]) / S) for k in (0, 2)], fill=(0, 0, 0))
    m.save(H / 'cache/walk.png'); print('map', H / 'cache/walk.png', m.size, 'red: nobody gets there, yellow: inside a block but reached')
blocks = shapely.get_parts(shapely.union_all([*plan.buildings().values()]).buffer(3).buffer(-3)); shut_ok = shapely.union_all([shapely.Polygon(g.exterior) for g in blocks] + [shapely.Polygon(plan.RAMP_W + plan.RAMP_E[::-1]).buffer(1), shapely.Point(-594.4, -656).buffer(5)])      # courtyards, below the ramp, the Duke's pedestal
big = [l for l in np.flatnonzero(dry * S * S > 4) if shapely.contains_xy(shut_ok, *P[lab == l].T).mean() < .8 and {N[k] for k in Q[lab == l]} != {'sand'}]      # a patch of sand with water all round is right; print('wrongly closed areas:', len(big), [P[lab == l].mean(0).round(1).tolist() for l in big]); sys.exit(bool(big or shut))
