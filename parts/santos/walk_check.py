# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? Takes the floor out of floor.glb and the walls out of data/walk.json, half-metre cells, steps up to 45 cm, and lists what cannot be reached, which way out is open and where one could fall off.     ./run.sh walk_check.py   -> cache/walk.png"""
import json, sys
import numpy as np, shapely
from scipy.ndimage import label
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import study
from study import HERE
import floors, look
S, KNEE, HEAD = .5, .45, 1.7; x0, x1, y0, y1 = -1620., -730., -775., -240.; nx, ny = int((x1 - x0)/S), int((y1 - y0)/S)
T = np.concatenate([v[:, :3].reshape(-1, 3, 3) for n, M, v in look.load(HERE / 'floor.glb') if 'floor_' in M['name'] or 'coping5' in M['name']]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[n[:, 2] > .25*np.linalg.norm(n, axis=1)]
Z = np.full((2, ny, nx), np.nan)      # lower and upper floor of each cell
for a, b, c in T:
    d = (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0])
    if abs(d) < 1e-6: continue
    lo, hi = np.floor((np.minimum(np.minimum(a, b), c)[:2] - (x0, y0))/S).astype(int), np.ceil((np.maximum(np.maximum(a, b), c)[:2] - (x0, y0))/S).astype(int); j, i = np.meshgrid(np.arange(max(0, lo[0]), min(nx, hi[0] + 1)), np.arange(max(0, lo[1]), min(ny, hi[1] + 1))); px, py = x0 + (j + .5)*S - a[0], y0 + (i + .5)*S - a[1]; v = (px*(c[1] - a[1]) - py*(c[0] - a[0]))/d; w = ((b[0] - a[0])*py - (b[1] - a[1])*px)/d; ok = (v > -1e-6) & (w > -1e-6) & (v + w < 1 + 1e-6)
    if not ok.any(): continue
    i, j, z = i[ok], j[ok], (a[2] + v*(b[2] - a[2]) + w*(c[2] - a[2]))[ok]; l, u = Z[0, i, j], Z[1, i, j]; up = z > l + HEAD; under = z < l - HEAD; Z[1, i, j] = np.where(up, np.fmax(u, z), np.where(under, np.fmax(u, l), u)); Z[0, i, j] = np.where(under, z, np.where(up, l, np.fmax(l, z)))
W = json.loads((HERE / 'data/walk.json').read_text()); B = np.zeros_like(Z, bool); tr = json.loads((HERE / 'data/trees.json').read_text()); posts = [*W['posts'], *([x, y, .16, z, z + 2] for v in tr.values() for x, y, z, *_ in v)]
def stop(px, py, r, z0, z1):
    j0, j1, i0, i1 = (int(np.floor(q/S)) for q in (px - r - x0, px + r - x0, py - r - y0, py + r - y0)); i0, j0 = max(i0, 0), max(j0, 0); q = Z[:, i0:i1 + 1, j0:j1 + 1]; yy, xx = np.mgrid[i0:i0 + q.shape[1], j0:j0 + q.shape[2]]; near = np.hypot(x0 + (xx + .5)*S - px, y0 + (yy + .5)*S - py) < r; B[:, i0:i1 + 1, j0:j1 + 1] |= near & (q + 1.5 > z0) & (q + .3 < z1)
for ax, ay, bx, by, z0, z1 in W['walls']:
    for t in np.linspace(0, 1, max(2, int(np.hypot(bx - ax, by - ay)/.25) + 1)): stop(ax + (bx - ax)*t, ay + (by - ay)*t, .4, z0, z1)
for px, py, r, z0, z1 in posts: stop(px, py, r + .25, z0, z1)
ok = np.isfinite(Z) & ~B; idx = np.arange(Z.size).reshape(Z.shape); E = []
for la in (0, 1):
    for lb in (0, 1):
        for p, q in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))): k = ok[(la, *p)] & ok[(lb, *q)] & (np.abs(Z[(la, *p)] - Z[(lb, *q)]) < KNEE); E.append(np.c_[idx[(la, *p)][k], idx[(lb, *q)][k]])
E = np.concatenate(E); _, C = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (Z.size, Z.size)), False); C = C.reshape(Z.shape)
def cell(x, y, up=0): return up, int((y - y0)/S), int((x - x0)/S)
home = C[cell(-1200, -497)]; R = (C == home) & ok; print('reached', round(R.sum()*S*S), 'of', round(ok.sum()*S*S), 'm2')
inside = np.zeros(Z.shape[1:], bool); yy, xx = np.mgrid[:ny, :nx]; X, Y = x0 + (xx + .5)*S, y0 + (yy + .5)*S
for p in floors.HOUSE.values(): b = p.bounds; i0, i1, j0, j1 = (max(0, int(q)) for q in ((b[1] - y0)/S, (b[3] - y0)/S + 1, (b[0] - x0)/S, (b[2] - x0)/S + 1)); inside[i0:i1, j0:j1] |= shapely.contains_xy(p.buffer(.4), X[i0:i1, j0:j1], Y[i0:i1, j0:j1])
lost = (ok & (C != home)).any(0) & ~inside & ~R.any(0); L, k = label(lost); big = sorted(((np.sum(L == i)*S*S, i) for i in range(1, k + 1) if np.sum(L == i) > 60), reverse=True)[:16] if k < 4000 else []; print('cannot be reached (m2, middle, height):', [(round(a), round(X[L == i].mean()), round(Y[L == i].mean()), round(float(np.nanmean(Z[0][L == i])), 1)) for a, i in big])
# ways out: every stretch of the border where a reached cell lies within 1 m of it; falls: reached cells beside nothing or a drop, away from the border
near = lambda g, d: shapely.dwithin(g, shapely.points(X, Y), d); shapely.prepare(floors.OUT); land = floors.OUT.exterior.difference(floors.WATER.buffer(2.5)); out = R.any(0) & near(land, 1.); L, k = label(out, np.ones((3, 3))); print('ways out:', [(round(X[L == i].min()), round(Y[L == i].min()), round(X[L == i].max()), round(Y[L == i].max())) for i in range(1, k + 1) if np.sum(L == i) > 6])
z = np.where(R[0], Z[0], np.nan); fall = np.zeros_like(out)
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): q = np.roll(Z[0], (dy, dx), (0, 1)); fall |= R[0] & ~(np.roll(B[0], (dy, dx), (0, 1))) & ~(q > z - .7)
fall &= ~near(land, 2.) & ~inside; L, k = label(fall, np.ones((3, 3))); print('edges one can fall off:', [(round(X[L == i].mean()), round(Y[L == i].mean()), int(np.sum(L == i)), round(float(np.nanmean(Z[0][L == i])), 1)) for i in range(1, k + 1) if np.sum(L == i) > 1][:40])
PLACES = dict(poem=(-1400, -553, 0), path_west=(-1590, -536, 0), rest_corner=(-1060, -600, 0), cais_gas=(-960, -688, 0), brasilia=(-1200, -497, 0), platform_s=(-1500, -392, 0), platform_n=(-1535, -374.5, 0), bridge=(-1545, -378, 1), av24=(-1160, -452, 0), garden=(-1490, -325, 0), carlos=(-1320, -330, 0), east=(-830, -700, 0), edp=(-1022, -450, 0), monte_mar=(-1045, -597, 0))
bad = [n for n, (x, y, up) in PLACES.items() if not R[cell(x, y, up)]] + ['(open!) ' + n for n, p in dict(track=(-1200, -479), track_halt=(-1560, -377), river=(-960, -712)).items() if R[cell(*p)]]
from scipy.ndimage import binary_dilation; R1 = binary_dilation(R.any(0), iterations=2)      # one walks round a tree
ways = json.loads((HERE / 'ways.json').read_text())
for n, w in ways.items():
    l = shapely.LineString(w); q = [l.interpolate(s).coords[0] for s in np.arange(0, l.length, .5)]; miss = [(round(a), round(b)) for a, b in q if floors.OUT.buffer(-1.5).contains(shapely.Point(a, b)) and not R1[int((b - y0)/S), int((a - x0)/S)]]
    if miss: bad.append(f'way {n} at {miss[:3]}')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; im = np.zeros((*out.shape, 3)); im[np.isfinite(Z[0])] = (.55, .55, .55); im[R.any(0)] = (.55, .8, .55); im[lost] = (.95, .5, .1); im[B.any(0)] = (.1, .1, .1); im[fall] = (1, 0, 0); plt.imsave(HERE / 'cache/walk.png', im[::-1]); print('not reached:', bad); sys.exit(bool(bad))
