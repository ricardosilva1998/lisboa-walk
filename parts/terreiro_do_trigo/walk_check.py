# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? Half-metre grid over our floors, blocked by the walls and posts the page gets (0.3 m clear), steps over 10 cm between neighbours counted, seam with the simple city measured.   ./run.sh walk_check.py"""
import json, sys
import numpy as np, shapely
from scipy.ndimage import label
from shapely.ops import substring
from shapely.geometry import LineString, Point, Polygon
from study import HERE, ROOT
from floors import BASIN, DOCK, OUT
import simple
S = .5; F = np.load(HERE / 'cache/floors.npz'); T, M = F['T'].astype(float), F['M']; J = json.loads((HERE / 'data/solid.json').read_text()); H = json.loads((HERE / 'data/houses.json').read_text())
def raster(T, x0, y0, w, h, top=1e9):
    Z = np.full((h, w), np.nan)
    for t in T:
        n = np.cross(t[1] - t[0], t[2] - t[0])
        if abs(n[2]) < .05*np.linalg.norm(n) or abs(n[2]) < 1e-9: continue
        i0, i1 = np.ceil((t[:, 0].min() - x0)/S).astype(int), np.floor((t[:, 0].max() - x0)/S).astype(int); j0, j1 = np.ceil((t[:, 1].min() - y0)/S).astype(int), np.floor((t[:, 1].max() - y0)/S).astype(int); i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, w - 1), min(j1, h - 1)
        if i1 < i0 or j1 < j0: continue
        X, Y = np.meshgrid(x0 + S*np.arange(i0, i1 + 1), y0 + S*np.arange(j0, j1 + 1)); e = [(b[0] - a[0])*(Y - a[1]) - (b[1] - a[1])*(X - a[0]) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]; s = np.sign(n[2]); g = np.all([q*s >= -1e-6 for q in e], 0); z = t[0, 2] - (n[0]*(X - t[0, 0]) + n[1]*(Y - t[0, 1]))/n[2]; v = Z[j0:j1 + 1, i0:i1 + 1]; v[g] = np.fmax(v[g], z[g])
    return Z
x0, y0, x1, y1 = OUT.bounds; x0, y0 = np.floor(x0) - 4, np.floor(y0) - 4; w, h = int((x1 - x0)/S) + 16, int((y1 - y0)/S) + 16; ok = ~np.isin(M, ('water', 'blocks')); Z = raster(T[ok], x0, y0, w, h); C = simple.ground()[0]; Zc = raster(C[~shapely.contains_xy(OUT, *C[:, :, :2].mean(1).T)], x0, y0, w, h)
def fronts(f):      # a front with a passage through it (f['open'], metres along it) stops the walker only beside the opening
    l = LineString([f['a'], f['b']]); return [substring(l, 0, f['open'][0]), substring(l, f['open'][1], l.length)] if 'open' in f else [l]
free = ~np.isnan(Z); seg = [LineString([q[:2], q[2:4]]) for q in J['walls'] if np.hypot(q[0] - q[2], q[1] - q[3]) > .01] + [g for f in H for g in fronts(f)]; bar = shapely.union_all([s.buffer(.3) for s in seg] + [Point(p[:2]).buffer(p[2] + .25) for p in J['posts']]); solid = shapely.union_all([Polygon(q).buffer(0) for q in []]); X, Y = np.meshgrid(x0 + S*np.arange(w), y0 + S*np.arange(h)); shapely.prepare(bar); free &= ~shapely.contains_xy(bar, X, Y)
dx, dy = np.abs(np.diff(Z, axis=1)), np.abs(np.diff(Z, axis=0)); L, n = label(free)      # the page climbs anything up to a stair step; a step in the open is only reported
at = lambda x, y: (round((y - y0)/S), round((x - x0)/S)); start = L[at(800, -700)]; assert start, 'the start is blocked'
PLACES = dict(stairs_top=(501.5, -704.6), stairs_foot=(503, -722.5), west_road=(604, -740), west_street=(604, -731.5), fountain=(676, -707), trigo_square=(712, -676), granary_north=(790, -632), granary_south=(802, -678), museum_door=(874, -589.5), chafariz=(858, -588), museum_side=(853, -606), tabacco_west=(935, -566), tabacco_east=(1060, -539), lingueta=(907, -612), road_east=(1070, -612), promenade=(760, -735), parking=(860, -700), terminal_front=(880, -712), terminal_foot=(960, -688), dock_rim=(842, -760), quay_side=(790, -800), harbour_west=(720, -800), east_edge=(1060, -640), customs_south=(715, -720), campo_side=(640, -760), west_seam=(502, -731), west_avenue=(502, -785), west_basin=(560, -808), block_south=(550, -761), arco_foot=(539, -722), quay_corner=(692, -885), quay_east=(1108, -737), seam_road=(1086, -600), largo_mouth=(860, -588))
bad = 0
for k, p in PLACES.items():
    j, i = at(*p); v = L[max(0, j - 2):j + 3, max(0, i - 2):i + 3]; good = (v == start).any(); bad += not good; print(f"{k:16s} {'reached' if good else 'NOT REACHED'}  z {Z[j, i]:.2f}")
R = L == start; big = [(round(float(v), 2), round(float(X[a, b])), round(float(Y[a, b]))) for D, ax in ((dx, 1), (dy, 0)) for a, b in zip(*np.nonzero(np.nan_to_num(D) > .2)) if R[a, b] and R[a + (ax == 0), b + (ax == 1)] for v in [D[a, b]]]; sp, cnt = {}, {}
for v, x, y in big: k = (x//12*12, y//12*12); sp[k] = max(sp.get(k, 0), v)
for v, x, y in big: cnt[(x//12*12, y//12*12)] = cnt.get((x//12*12, y//12*12), 0) + 1
print('squares with the most steps:', sorted(((n, k, sp[k]) for k, n in cnt.items()), reverse=True)[:40]); print('steps over 20 cm on the way:', len(big), 'cells, worst per 12 m square:', dict(sorted(sp.items(), key=lambda q: -q[1])[:14]))
near = ~np.isnan(Z) & ~np.isnan(np.roll(Zc, 1, 0)) & R; d = np.abs(Z - np.roll(Zc, 1, 0))[near]; print('seam with the city:', near.sum(), 'cells, off by', np.percentile(d, [50, 95, 100]).round(3) if len(d) else '-')
holes = np.isnan(Z) & shapely.contains_xy(OUT.buffer(-1), X, Y) & ~shapely.contains_xy(DOCK.buffer(1), X, Y) & ~shapely.contains_xy(BASIN.buffer(1), X, Y); hl, k = label(holes); print('holes in the floor (water left out):', [(int((hl == i).sum()), round(float(X[hl == i].mean())), round(float(Y[hl == i].mean()))) for i in range(1, k + 1) if (hl == i).sum() > 3])
from PIL import Image
im = np.zeros((h, w, 3), 'u1'); im[~np.isnan(Z)] = (90, 90, 90); im[R] = (70, 170, 90); im[free & ~R] = (200, 120, 40); [im.__setitem__((round((y - y0)/S), round((x - x0)/S)), (255, 0, 0)) for v, x, y in big]; Image.fromarray(im[::-1]).save(HERE / 'cache/walk.png'); assert not bad, f'{bad} places not reached'
assert max(sp.values(), default=0) < 1, 'a drop of over 1 m on the way'
