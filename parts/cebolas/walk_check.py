# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? Our floor filled like water from Rua da Alfandega: steps up to 0.32 m, 0.28 m away from walls and posts, 25 cm grid.   $U parts/cebolas/walk_check.py   -> cache/reach.png. Exit code 1 if an aim is not reached or a way of the map is closed at our border."""
import json, sys
from collections import deque
import numpy as np, shapely
from shapely.geometry import LineString, LinearRing
from PIL import Image
from study import HERE
f = np.load(HERE / 'cache/floors.npz'); T, M = f['T'].astype(float), f['M'].astype(str); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[(np.abs(n[:, 2]) > .5*np.linalg.norm(n, axis=1)) & (M != 'wallstone')]
O = np.array(json.loads((HERE / 'data/outline.json').read_text())['outline']); S = .25; X0, Y0 = O.min(0) - 1; W, H = (np.ceil((O.max(0) - O.min(0) + 2)/S)).astype(int); G = np.full((H, W), np.nan)
for t in T[np.argsort(T[:, :, 2].max(1))]:
    lo, hi = np.maximum(((t[:, :2].min(0) - (X0, Y0))/S).astype(int), 0), ((t[:, :2].max(0) - (X0, Y0))/S).astype(int) + 1; x, y = np.meshgrid(np.arange(lo[0], min(hi[0] + 1, W)), np.arange(lo[1], min(hi[1] + 1, H))); px, py = x*S + X0, y*S + Y0; a, b, c = t; d = (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])
    if abs(d) < 1e-9: continue
    u = ((px-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(py-a[1]))/d; v = ((b[0]-a[0])*(py-a[1]) - (px-a[0])*(b[1]-a[1]))/d; k = (u >= -.02) & (v >= -.02) & (u + v <= 1.02); G[y[k], x[k]] = (a[2] + u*(b[2]-a[2]) + v*(c[2]-a[2]))[k]
solid, houses, trees = (json.loads((HERE / f'data/{q}.json').read_text()) for q in ('solid', 'solid_houses', 'trees_placed')); B = np.zeros((H, W), bool); R = .28; yy, xx = np.mgrid[0:H, 0:W]; xx = xx*S + X0; yy = yy*S + Y0
def near(x0, y0, x1, y1): return slice(max(0, int((y0 - Y0)/S)), max(0, int((y1 - Y0)/S) + 2)), slice(max(0, int((x0 - X0)/S)), max(0, int((x1 - X0)/S) + 2))
for ax, ay, bx, by, z0, z1 in solid['walls'] + houses:
    s = near(min(ax, bx) - 1, min(ay, by) - 1, max(ax, bx) + 1, max(ay, by) + 1); x, y, g = xx[s], yy[s], G[s]; L = np.hypot(bx - ax, by - ay)
    if L < .02 or not x.size: continue
    d = ((bx - ax)/L, (by - ay)/L); t = np.clip((x - ax)*d[0] + (y - ay)*d[1], 0, L); q = np.hypot(x - ax - d[0]*t, y - ay - d[1]*t); B[s] |= (q < R) & (g + 1.6 > z0) & (g + .32 < z1)
for x_, y_, r, z0, z1 in solid['posts'] + json.loads((HERE / 'data/terraces.json').read_text())['posts'] + [(t['x'], t['y'], .22, t['z'] - .2, t['z'] + 2.4) for t in trees]: s = near(x_ - 2, y_ - 2, x_ + 2, y_ + 2); g = G[s]; B[s] |= (np.hypot(xx[s] - x_, yy[s] - y_) < r + R) & (g + 1.6 > z0) & (g + .32 < z1)
free = ~np.isnan(G) & ~B
def fill(p):
    i, j = int((p[1] - Y0)/S), int((p[0] - X0)/S); c = np.argwhere(free[i-8:i+9, j-8:j+9]); i, j = c[len(c)//2] + (i - 8, j - 8); seen = np.zeros((H, W), bool); seen[i, j] = True; q = deque([(i, j)])
    while q:
        i, j = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k, l = i + a, j + b
            if 0 <= k < H and 0 <= l < W and free[k, l] and not seen[k, l] and abs(G[k, l] - G[i, j]) < .32: seen[k, l] = True; q.append((k, l))
    return seen
A = fill((250, -676)); AIMS = {'Alfandega west': (166, -650), 'Conceicao Velha door': (254, -671.5), 'Casa dos Bicos door': (386.5, -687.5), 'square west': (345, -725), 'lawn': (365, -745), 'river side of the square': (360, -790), 'sunken yard west stair': (391, -772), 'sunken yard east': (445, -762), 'Bacalhoeiros west': (255, -618), 'Arco Escuro': (278, -621), 'Portas do Mar': (354, -662), 'Conceicao arch, low': (421, -699), 'Conceicao arch, top': (428.6, -686), 'east end': (490, -742), 'dock front west': (337, -850), 'dock front': (420, -834), 'dock front east': (490, -822), 'avenue': (430, -800)}; bad = 0      # car park stair and ramp are closed on purpose: there is no car park in the walk
for k, p in AIMS.items(): s = near(p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1); ok = A[s].any(); bad += not ok; print('reached    ' if ok else 'NOT REACHED', k, 'z', round(float(np.nanmedian(G[s])), 2) if (~np.isnan(G[s])).any() else 'no floor')
ring = LinearRing(O); out = []
for w in json.loads((HERE / 'data/osm.json').read_text())['ways']:
    t = w['tags']
    if not t.get('highway') or t.get('layer', '0')[0] == '-' or t['highway'] in ('elevator', 'proposed', 'platform') or len(w['p']) < 2: continue
    c = LineString(w['p']).intersection(ring)
    for q in getattr(c, 'geoms', [c]):
        if q.is_empty or q.geom_type != 'Point': continue
        s = near(q.x - 2.5, q.y - 2.5, q.x + 2.5, q.y + 2.5); out.append((bool(A[s].any()), round(q.x), round(q.y), t.get('name', t['highway']), t.get('tunnel', ''), t['highway']))
shut = [q[1:] for q in out if not q[0]]; print('ways over the border', len(out), 'closed:', *shut, sep='\n  '); im = np.zeros((H, W, 3), 'u1'); im[~np.isnan(G)] = (170, 60, 50); im[A] = (90, 160, 90); im[B & ~np.isnan(G)] = (30, 30, 30); Image.fromarray(im[::-1]).save(HERE / 'cache/reach.png'); print('reached', round(A.sum()*S*S), 'm2 of', round(free.sum()*S*S)); sys.exit(bool(bad or shut))
