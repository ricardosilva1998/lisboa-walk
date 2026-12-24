# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? Floods the floor from the south end round every wall and post of data/things.json (body .3 m) and reports dry spots and closed ways out. No queue, seconds.
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/avenida/walk.check.py"""
import json, pathlib, sys
import numpy as np, shapely
from scipy import ndimage as nd
from shapely import LineString, Point, unary_union
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import terrace
from map import su
from plan import plan
p = plan(); T = json.loads((HERE / 'data/things.json').read_text()); BODY, G = .3, .2; a, b, c, d = p['region'].bounds
S, U = np.meshgrid(np.arange(a, c, G), np.arange(b, d, G), indexing='ij'); floor = shapely.contains_xy(p['region'], S, U); free = floor.copy()
def stamp(g, r):
    x0, y0, x1, y1 = g.bounds; i = slice(max(0, int((x0 - r - a) / G)), int((x1 + r - a) / G) + 2); j = slice(max(0, int((y0 - r - b) / G)), int((y1 + r - b) / G) + 2); q = S[i, j]
    if q.size: free[i, j] &= shapely.distance(g, shapely.points(q, U[i, j])) > r
for x0, y0, x1, y1, *_ in T['walls']: stamp(LineString([su(x0, y0), su(x1, y1)]), BODY)
for g in terrace.walls(terrace.triangles()) if T['terrace'] else []: free &= ~shapely.contains_xy(shapely.Polygon([su(*c) for c in g.exterior.coords]).buffer(BODY), S, U)      # solid through and through
for x, y, r, *_ in T['posts']: stamp(Point(su(x, y)), r + BODY)
lab, n = nd.label(free); size = np.bincount(lab.ravel()); size[0] = 0; main = size.argmax(); wet = lab == main
YARD = shapely.box(299.4, 48.5, 303.6, 53.5)      # behind the garden wall (GAPS in plan.py)
shut = unary_union([YARD, p['ponds'].buffer(1.5), p['beds'].buffer(1), *[s.buffer(.6) for s in p['stairs']], p['grass'].buffer(.6), p['memorial'], *[Point(su(*q[:2])).buffer(1) for k in ('kiosk', 'booth') for q in T['things'][k]]]); dry = [(int(size[k]) * G * G, *[round(float(v.mean()), 1) for v in (S[lab == k], U[lab == k])]) for k in np.argsort(-size)[1:60] if size[k] * G * G > 1.5]; bad = [q for q in dry if not shut.buffer(.5).contains(Point(q[1:]))]
print('floor m2', round(floor.sum() * G * G), 'reached', f'{wet.sum() / free.sum():.4f}', 'of the free floor; closed off, not a pond, bed, lawn or stair (m2, s, u):', bad)
line = p['region'].exterior; solid = unary_union([*p['blocks'], *p['H'].values()]).buffer(.6).union(YARD); out = 0; closed = []
for k in np.arange(0, line.length, 1.):
    q = line.interpolate(k)
    if solid.contains(q) or q.distance(p['ponds']) < 3: continue
    i, j = int((q.x - a) / G), int((q.y - b) / G); out += 1
    if not wet[max(0, i - 7):i + 8, max(0, j - 7):j + 8].any(): closed.append((round(q.x), round(q.y)))
print('open outline m', out, 'closed at', closed); assert not bad and not closed, 'some floor or a way out is closed'
# the monument: from the paving up to the terrace no step over 26 cm where a body can pass, and the terrace is reached
# pits and humps: the simple city's laser ground had a funnel 24 m deep at s 740 that nobody saw. Road level against the median of the 30 m around it, houses and the last 6 m before the outline left out
R = np.load(HERE / 'cache/height.npz'); (h0, k0, h), z = R['corner'], R['z'][::2, ::2]; gs, gu = np.meshgrid(h0 + 2 * h * np.arange(z.shape[0]), k0 + 2 * h * np.arange(z.shape[1]), indexing='ij'); flat = z - .045 * gs
off = np.where(shapely.contains_xy(p['region'].buffer(-6).difference(unary_union(list(p['H'].values()))), gs, gu), np.abs(flat - nd.median_filter(flat, 31)), 0); q = np.unravel_index(off.argmax(), off.shape); print('largest pit or hump m', round(float(off.max()), 2), 'at s, u', gs[q], gu[q]); assert off.max() < 1, 'a pit or hump in the floor'
H = np.load(HERE / 'cache/height.npz'); t = np.array(T['terrace'])
if len(t):
    i = np.flatnonzero((S[:, 0] > 1035) & (S[:, 0] < 1080)); j = np.flatnonzero((U[0] > -20) & (U[0] < 18)); s_, u_ = S[np.ix_(i, j)], U[np.ix_(i, j)]; z = H['z'][np.rint((s_ + 110) * 2).astype(int), np.rint((u_ - H['corner'][1]) * 2).astype(int)] + .12
    for q in t: r = [su(*v[:2]) for v in q]; g = shapely.Polygon(r); m = shapely.intersects_xy(g, s_, u_); z[m] = np.maximum(z[m], q[:, 2].max())
    ok = free[np.ix_(i, j)]; worst = max(np.where(ok[1:] & ok[:-1], abs(np.diff(z, axis=0)), 0).max(), np.where(ok[:, 1:] & ok[:, :-1], abs(np.diff(z, axis=1)), 0).max()); top = ok & (z > 45.99)
    print('monument: biggest step', round(float(worst), 2), 'm; terrace to stand on', round(top.sum() * G * G), 'm2, reached', round(float((top & wet[np.ix_(i, j)]).sum() / max(1, top.sum())), 3)); bad = np.argwhere(ok[1:] & ok[:-1] & (abs(np.diff(z, axis=0)) > .26)); print([(round(float(s_[a, b]), 1), round(float(u_[a, b]), 1)) for a, b in bad[:8]])
