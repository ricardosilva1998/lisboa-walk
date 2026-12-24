# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk from the viewpoint down to the Largo and out of every lane? Fills the floor like water, 0.3 m off the house walls, steps up to 0.32 m.   $U parts/alfama_core/walk_check.py   -> shots/03-reach.png"""
import json, os, pathlib, sys
os.environ['PLACE'] = 'alfama_core'; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'alfama')); sys.dont_write_bytecode = True
from collections import deque
import numpy as np, shapely
from PIL import Image
from shapely.geometry import LineString, Polygon
from study import HERE
from simple import houses
F = np.load(HERE / 'cache/floors.npz'); T, M = F['T'].astype(float), F['M']; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[np.abs(n[:, 2]) > .5*np.linalg.norm(n, axis=1)]
P = json.loads((HERE / 'data/outline.json').read_text()); O = np.array(P['outline']); S = .25; X0, Y0 = O.min(0) - 1; W, H = np.ceil((O.max(0) - O.min(0) + 2)/S).astype(int); G = np.full((H, W), np.nan)
for t in T[np.argsort(T[:, :, 2].max(1))]:
    lo, hi = ((t[:, :2].min(0) - (X0, Y0))/S).astype(int), ((t[:, :2].max(0) - (X0, Y0))/S).astype(int) + 1; x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); px, py = x*S + X0, y*S + Y0; a, b, c = t; d = (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])
    if abs(d) < 1e-9: continue
    u = ((px-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(py-a[1]))/d; v = ((b[0]-a[0])*(py-a[1]) - (px-a[0])*(b[1]-a[1]))/d; k = (u >= -.02) & (v >= -.02) & (u + v <= 1.02) & (x < W) & (y < H) & (x >= 0) & (y >= 0); G[y[k], x[k]] = (a[2] + u*(b[2]-a[2]) + v*(c[2]-a[2]))[k]
E = []                                                                     # every upright wall of the simple houses, as lines
for k, (t, *_) in houses().items():
    m = t.reshape(-1, 3)[:, :2].mean(0)
    if not (X0 - 20 < m[0] < X0 + W*S + 20 and Y0 - 20 < m[1] < Y0 + H*S + 20): continue
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); up = np.abs(n[:, 2]) < .1*np.linalg.norm(n, axis=1); t = t[up]
    if len(t): L = np.stack([np.linalg.norm(t[:, i, :2] - t[:, (i + 1) % 3, :2], axis=1) for i in range(3)], 1).argmax(1); r = np.arange(len(t)); E.append(np.stack([t[r, L, :2], t[r, (L + 1) % 3, :2]], 1))
own = shapely.union_all(shapely.linestrings(np.unique(np.round(np.concatenate(E), 2), axis=0))).buffer(.28); yy, xx = np.mgrid[0:H, 0:W]; B = shapely.contains_xy(own, xx*S + X0, yy*S + Y0); free = ~np.isnan(G) & ~B
cell = lambda p: (int((p[1] - Y0)/S), int((p[0] - X0)/S))
def around(p, r=8): i, j = cell(p); return slice(max(0, i - r), i + r + 1), slice(max(0, j - r), j + r + 1)
i, j = cell((752, -560)); assert free[i, j], 'the start must stand on the square'; R = np.zeros((H, W), bool); R[i, j] = True; q = deque([(i, j)])
while q:
    i, j = q.popleft()
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k, l = i + a, j + b
        if 0 <= k < H and 0 <= l < W and free[k, l] and not R[k, l] and abs(G[k, l] - G[i, j]) < .32: R[k, l] = True; q.append((k, l))
bad = 0
for k, p in {'top, Rua Norberto de Araujo': (706, -460), 'bend under the wall': (690, -487), 'lower end at Adica': (665, -588), 'Largo de Sao Miguel': (742, -560), 'Calcadinha': (734, -534), 'Rua de Sao Miguel east': (838, -512), 'Rua de Sao Pedro': (780, -580), 'Largo do Chafariz de Dentro': (858, -575), 'Beco do Mexias': (842, -538), 'Travessa': (797, -556)}.items(): ok = R[around(p)].any(); bad += not ok; print('reached' if ok else 'NOT REACHED', k)
ring = Polygon(O).exterior; out = []
for w in json.loads((HERE / 'data/osm.json').read_text())['ways']:
    if not w['tags'].get('highway') or len(w['p']) < 2 or 'tunnel' in w['tags']: continue
    c = LineString(w['p']).intersection(ring)
    for g in getattr(c, 'geoms', [c]):
        if not g.is_empty and g.geom_type == 'Point': out.append((bool(R[around((g.x, g.y), 10)].any()), round(g.x), round(g.y), w['tags'].get('name', w['tags']['highway'])))
np.savez_compressed(HERE / 'cache/reach.npz', R=R, G=G.astype('f4'), x=[X0, Y0, S]); print('ways over the border', len(out), 'closed:', [q[1:] for q in out if not q[0]]); im = np.zeros((H, W, 3), 'u1'); im[~np.isnan(G)] = (150, 60, 50); im[free] = (200, 170, 60); im[R] = (90, 160, 90); Image.fromarray(im[::-1]).save(HERE / 'shots/03-reach.png'); print('reached', round(R.sum()*S*S), 'of', round(free.sum()*S*S), 'free m2'); sys.exit(bad)
