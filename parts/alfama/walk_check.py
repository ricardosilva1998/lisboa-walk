# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? Fills our floor from the west end like water: steps up to 0.32 m, 0.3 m away from walls and posts.   $U parts/alfama/walk_check.py   -> shots/03-reach.png"""
import json, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw
from study import HERE
import zones as Z
F = np.load(HERE / 'cache/floors.npz'); T, M = F['T'].astype(float), F['M']; T = T[~np.isin(M, ('steel', 'groove'))]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[np.abs(n[:, 2]) > .5*np.linalg.norm(n, axis=1)]
O = np.array(json.loads((HERE / 'data/outline.json').read_text())['outline']); S = .25; X0, Y0 = O.min(0) - 1; W, H = (np.ceil((O.max(0) - O.min(0) + 2)/S)).astype(int); G = np.full((H, W), np.nan)
for t in T[np.argsort(T[:, :, 2].max(1))]:                                             # highest floor wins
    lo, hi = ((t[:, :2].min(0) - (X0, Y0))/S).astype(int), ((t[:, :2].max(0) - (X0, Y0))/S).astype(int) + 1; x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); px, py = x*S + X0, y*S + Y0; a, b, c = t; d = (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])
    if abs(d) < 1e-9: continue
    u = ((px-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(py-a[1]))/d; v = ((b[0]-a[0])*(py-a[1]) - (px-a[0])*(b[1]-a[1]))/d; k = (u >= -.02) & (v >= -.02) & (u + v <= 1.02) & (x < W) & (y < H); G[y[k], x[k]] = (a[2] + u*(b[2]-a[2]) + v*(c[2]-a[2]))[k]
solid, things, houses = (json.loads((HERE / f'data/{f}.json').read_text()) for f in ('solid', 'things', 'churches')); B = np.zeros((H, W), bool); R = .28
def near(x0, y0, x1, y1): return slice(max(0, int((y0 - Y0)/S)), max(0, int((y1 - Y0)/S) + 2)), slice(max(0, int((x0 - X0)/S)), max(0, int((x1 - X0)/S) + 2))
yy, xx = np.mgrid[0:H, 0:W]; xx = xx*S + X0; yy = yy*S + Y0
for ax, ay, bx, by, z0, z1 in solid['walls'] + houses['walls']:
    s = near(min(ax, bx) - 1, min(ay, by) - 1, max(ax, bx) + 1, max(ay, by) + 1); x, y, g = xx[s], yy[s], G[s]; L = np.hypot(bx - ax, by - ay)
    if L < .02 or not x.size: continue
    d = ((bx - ax)/L, (by - ay)/L); t = np.clip((x - ax)*d[0] + (y - ay)*d[1], 0, L); q = np.hypot(x - ax - d[0]*t, y - ay - d[1]*t); B[s] |= (q < R) & (g + 1.6 > z0) & (g + .32 < z1)
for x_, y_, r, z0, z1 in solid['posts'] + things['posts']: s = near(x_ - 1, y_ - 1, x_ + 1, y_ + 1); g = G[s]; B[s] |= (np.hypot(xx[s] - x_, yy[s] - y_) < r + R) & (g + 1.6 > z0) & (g + .32 < z1)
def fill(p):
    i, j = int((p[1] - Y0)/S), int((p[0] - X0)/S); seen = np.zeros((H, W), bool); free = ~np.isnan(G) & ~B
    c = np.argwhere(free[max(0, i-6):i+7, max(0, j-6):j+7]); i, j = c[len(c)//2] + (max(0, i-6), max(0, j-6)); seen[i, j] = True; q = deque([(i, j)])
    while q:
        i, j = q.popleft()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k, l = i + a, j + b
            if 0 <= k < H and 0 <= l < W and free[k, l] and not seen[k, l] and abs(G[k, l] - G[i, j]) < .32: seen[k, l] = True; q.append((k, l))
    return seen
R_ = fill((312, -560)); AIMS = {'cathedral front': (357, -583), 'cathedral porch': (370, -586), 'Rua Augusto Rosa': (448, -577), 'Limoeiro': (590, -555), 'pool terrace': (652, -500), 'Santa Luzia garden': (684, -462), 'under the pergola': (690, -466), 'cafe over the pool': (666, -478), 'Portas do Sol': (695, -400), 'roof terrace': (700, -440), 'lower cafe terrace': (722, -380), 'Santa Luzia lane': (629, -433), 'Chao da Feira': (578, -380), 'castle gate': (490, -350), 'Sao Tome end': (688, -354)}; bad = 0
for k, p in AIMS.items(): s = near(p[0] - 1.5, p[1] - 1.5, p[0] + 1.5, p[1] + 1.5); ok = R_[s].any(); bad += not ok; print('reached' if ok else 'NOT REACHED', k, 'z', round(float(np.nanmedian(G[s])), 2) if (~np.isnan(G[s])).any() else 'no floor')
ways = [w for w in json.loads((HERE / 'data/osm.json').read_text())['ways'] if w['tags'].get('highway') and w['tags'].get('layer', '0')[0] != '-' and 'tunnel' not in w['tags'] and w['tags']['highway'] not in ('elevator', 'corridor')]; from shapely.geometry import LineString, Polygon; ring = Polygon(O).exterior; out = []
for w in ways:
    if len(w['p']) < 2: continue
    c = LineString(w['p']).intersection(ring)
    for q in getattr(c, 'geoms', [c]):
        if q.is_empty or q.geom_type != 'Point': continue
        s = near(q.x - 2.5, q.y - 2.5, q.x + 2.5, q.y + 2.5); out.append((bool(R_[s].any()), round(q.x), round(q.y), w['tags'].get('name', w['tags']['highway'])))
print('ways over the border', len(out), 'closed:', [q[1:] for q in out if not q[0]])
im = np.zeros((H, W, 3), 'u1'); im[~np.isnan(G)] = (150, 60, 50); im[R_] = (90, 160, 90); im[B & ~np.isnan(G)] = (30, 30, 30); Image.fromarray(im[::-1]).save(HERE / 'shots/03-reach.png'); print('reached', round(R_.sum()*S*S), 'of', round((~np.isnan(G)).sum()*S*S), 'm2'); sys.exit(bad)
