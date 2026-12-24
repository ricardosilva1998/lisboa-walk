# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can you walk everywhere? Floor (cache/floor.npz) and data/solid.json on a 0.3 m grid; from the middle of the square on foot to every way out. No Blender, no browser.
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/martim_moniz/check.py [picture]"""
import json, math, pathlib, sys
import numpy as np, shapely
from scipy import ndimage as nd
from shapely import Polygon, LineString, Point
HERE = pathlib.Path(__file__).resolve().parent; load = lambda p: json.loads((HERE / p).read_text()); S = .3; RISE = .42; BODY = .28
O = Polygon(load('place.json')['outline']); x0, y0, x1, y1 = O.bounds; nx, ny = int((x1 - x0)/S) + 1, int((y1 - y0)/S) + 1; X, Y = x0 + (np.arange(nx) + .5)*S, y0 + (np.arange(ny) + .5)*S; gx, gy = np.meshgrid(X, Y); Z = np.full((ny, nx), np.nan)
d = np.load(HERE / 'cache/floor.npz'); V, F = d['V'], d['F']; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = F[n[:, 2] > .3*np.linalg.norm(n, axis=1)]
for a, b, c in V[F]:      # highest floor over each grid point
    i0, i1 = np.searchsorted(X, [min(a[0], b[0], c[0]), max(a[0], b[0], c[0])]); j0, j1 = np.searchsorted(Y, [min(a[1], b[1], c[1]), max(a[1], b[1], c[1])])
    if i0 == i1 or j0 == j1: continue
    x, y = gx[j0:j1, i0:i1], gy[j0:j1, i0:i1]; D = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]); u = ((x-a[0])*(c[1]-a[1]) - (y-a[1])*(c[0]-a[0]))/D; w = ((b[0]-a[0])*(y-a[1]) - (b[1]-a[1])*(x-a[0]))/D; z = a[2] + u*(b[2]-a[2]) + w*(c[2]-a[2]); q = (u > -1e-6) & (w > -1e-6) & (u + w < 1 + 1e-6); Z[j0:j1, i0:i1] = np.where(q, np.fmax(Z[j0:j1, i0:i1], z), Z[j0:j1, i0:i1])
inside = shapely.contains_xy(O.buffer(-.3), gx, gy); holes = inside & np.isnan(Z); solid = load('data/solid.json'); full = np.zeros_like(inside); houses = shapely.union_all([Polygon(w['p']).buffer(0) for w in load('data/osm.json')['ways'] if 'building' in w['tags'] and w['closed'] and len(w['p']) > 3 and w['tags']['building'] not in ('roof', 'kiosk')])
full |= shapely.contains_xy(houses.buffer(BODY), gx, gy)
for x, y, r, *_ in solid['posts'] + load('data/spots.json')['posts']: full |= (gx - x)**2 + (gy - y)**2 < (r + .2)**2 if abs(x) < 1e4 else False
lines = shapely.STRtree([LineString([w[:2], w[2:4]]) for w in solid['walls']]); W = np.array([w[4:] for w in solid['walls']])
pts = shapely.points(gx.ravel(), gy.ravel()); i, j = lines.query(pts, 'dwithin', .2); z = Z.ravel()[i]; hit = (z > W[j, 0] - .3) & (z < W[j, 1] - .3); full.ravel()[i[hit]] = True      # a wall stops who stands below its top
free = inside & ~full & ~np.isnan(Z); start = (int((210 - y0)/S*0 + (150 - y0)/S), int((335 - x0)/S)); seen = np.zeros_like(free); assert free[start]; seen[start] = True
while True:      # flood: up or down a step, also down any drop is not allowed
    new = seen.copy()
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
        r = np.roll(seen, s, ax); dz = np.abs(Z - np.roll(Z, s, ax)); new |= r & free & (dz < RISE)
    if (new == seen).all(): break
    seen = new
ways = [w for w in load('data/osm.json')['ways'] if w['tags'].get('highway') not in (None, 'corridor', 'elevator') and len(w['p']) > 1 and w['tags'].get('layer', '0')[0] != '-' and 'tunnel' not in w['tags'] and w['tags'].get('indoor') != 'yes' and w['tags'].get('conveying') is None]
bad = []; good = 0; edge = O.exterior
for w in ways:
    c = LineString(w['p']).intersection(edge)
    for p in getattr(c, 'geoms', [c]):
        if p.geom_type != 'Point': continue
        jj, ii = int((p.y - y0)/S), int((p.x - x0)/S); k = seen[max(0, jj-12):jj+13, max(0, ii-12):ii+13]
        if k.any(): good += 1
        else: bad.append((w['tags'].get('name', w['tags']['highway']), round(p.x), round(p.y)))
off = []      # lanes inside that cannot be reached
for w in ways:
    l = LineString(w['p']).intersection(O.buffer(-2))
    for t in np.arange(1, l.length, 3.) if not l.is_empty else []:
        p = l.interpolate(t); jj, ii = int((p.y - y0)/S), int((p.x - x0)/S)
        if not seen[max(0, jj-6):jj+7, max(0, ii-6):ii+7].any(): off.append((w['tags'].get('name', w['tags']['highway']), round(p.x), round(p.y)))
print('holes in the floor:', int(holes.sum()), [(round(gx.ravel()[k]), round(gy.ravel()[k])) for k in np.flatnonzero(holes)[::max(1, holes.sum()//6)]][:6]); print('ways out reached:', good, 'NOT reached:', bad); print('lane points not reached:', len(off), off[:14]); print(f'walkable {seen.sum()*S*S:.0f} m2 of {free.sum()*S*S:.0f}')
if 'picture' in sys.argv:
    from PIL import Image; a = np.zeros((ny, nx, 3), np.uint8); a[inside] = (90, 90, 90); a[full & inside] = (30, 30, 40); a[free & ~seen] = (220, 60, 40); a[seen] = (120, 190, 120); a[holes] = (255, 0, 255); Image.fromarray(a[::-1]).save(HERE / 'cache/check.png')
