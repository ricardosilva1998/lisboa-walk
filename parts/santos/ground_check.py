# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Faults of the drawn ground (cache/floors.npz) that a walk test does not see: cracks, steps, hills, houses in the air. Lists the places, exit code 1.     ./run.sh ground_check.py"""
import sys, numpy as np, shapely, floors, build
from scipy.ndimage import label
from shapely.ops import unary_union
STEP, HILL, bad = .3, .3, 0      # ballast to grass, behind the fence, is .27
def spots(p, v, r=6.):      # places closer than r together count as one: middle, worst value, how many
    if not len(p): return []
    ij = np.floor((p - p.min(0))/r).astype(int); g = np.zeros(ij.max(0) + 1, bool); g[tuple(ij.T)] = 1; l, n = label(g, np.ones((3, 3))); l = l[tuple(ij.T)]; return sorted(((round(float(v[l == i].max()), 2), *p[l == i][v[l == i].argmax()].round().astype(int).tolist(), int((l == i).sum())) for i in range(1, n + 1)), reverse=True)
def say(name, s):
    global bad; bad += bool(s); print(('BAD ' if s else 'ok  ') + name, len(s), s[:14])
T, K = floors.floor(); N = T[~np.isin(K, ['kerb', 'skirt'])]; k = K[~np.isin(K, ['kerb', 'skirt'])]; (a, b, l, r), (c, d, _) = floors.pairs(N); m = (a + b)/2
free = unary_union([p.buffer(.3) for p in [*floors.HOUSE.values(), *floors.PLATFORM.values()]] + [floors.slope_area().buffer(.5), floors.TRACKS.buffer(11), shapely.Point(-1290, -278).buffer(26)]); out = lambda p: ~shapely.contains_xy(free, *p.T)      # not walked on: under houses and platforms, river slope, grass bank inside the railway fence, back court beside a pit of the simple city
net = shapely.union_all(shapely.polygons(N[:, :, :2]), grid_size=.01); quay = unary_union([net.buffer(.02), floors.quayland()]); over = net.intersection(floors.sea().buffer(-.05)); gap = floors.shore().buffer(4, single_sided=True, join_style='mitre').difference(floors.shore().buffer(.6, cap_style='flat')).intersection(floors.ours()).difference(quay)
for name, q in (('paving over the water, m2', over), ('holes behind the coping, m2', gap)): say(name, [(round(p.area, 2), *p.centroid.coords[0]) for p in getattr(q, 'geoms', [q]) if p.area > .1])
rim = shapely.distance(unary_union([floors.OUT.exterior.difference(floors.shore().buffer(12)), floors.quayland().boundary, floors.ours().boundary]), shapely.points((c + d)/2)); k2 = (rim > .3) & (np.hypot(*(d - c).T) > .1); say('cracks: edges with nothing beside them', spots(((c + d)/2)[k2], np.hypot(*(d - c).T)[k2]))
h = np.abs(l - r).max(1); q = (h > STEP) & (np.hypot(*(b - a).T) > .15) & out(m); say(f'steps over {STEP} m', spots(m[q], h[q]))
n = np.cross(N[:, 1] - N[:, 0], N[:, 2] - N[:, 0]); A = np.linalg.norm(n, axis=1)/2; s = np.hypot(n[:, 0], n[:, 1])/np.maximum(n[:, 2], 1e-9); g = N.mean(1)[:, :2]; long = np.linalg.norm(N - np.roll(N, 1, 1), axis=2).max(1); q = (s > HILL) & (A > .5) & (2*A/long > .3) & out(g); say(f'steeper than {HILL:.0%}, more than 4 m2 together', [t for t in ((*t[:3], round(float(A[q][np.hypot(*(g[q] - t[1:3]).T) < 12].sum()))) for t in spots(g[q], s[q])) if t[3] > 4])
e = []
for i, p in floors.HOUSE.items():
    z = floors.H(*np.array([p.exterior.interpolate(t).coords[0] for t in np.arange(0, p.length, 2.)]).T)
    if np.ptp(z) > 1.5: e.append((round(float(np.ptp(z)), 2), i, *map(round, p.centroid.coords[0])))
say('houses with more than 1.5 m of slope round them', sorted(e, reverse=True)); sys.exit(bool(bad))
