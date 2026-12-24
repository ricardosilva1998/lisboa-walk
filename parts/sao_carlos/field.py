# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Height of the ground from the laser, smoothed over 2 m, cut at walls: on both sides of a retaining wall the ground keeps its own height. Everything else in this folder asks here.
plan.py and laser.py first. Z(p, toward): heights at points p, each seen from the side of `toward` (needed only beside a wall)."""
import json, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box, union_all
from laser import G as LASER, x as LX, y as LY, m as MAP, HERE, ROOT
valid = shapely.make_valid; line = lambda i: LineString(next(w['line'] for w in MAP['ways'] if w['id'] == i))
OUT = valid(Polygon(json.loads((HERE/'place.json').read_text())['outline'])); shapely.prepare(OUT)
HOUSE = {h['id']: valid(union_all([valid(Polygon(r)) for r in h['rings']])) if h['id'][0] == 'w' else valid(Polygon(h['rings'][0], h['rings'][1:])) for h in MAP['houses']}
PORCH = HOUSE.pop('w426369217')      # the opera's arcade: one walks under it
MINE = {k: HOUSE[k] for k in json.loads((HERE/'data/houses-in.json').read_text()) if k in HOUSE}
polys = lambda g: [q for q in shapely.get_parts(g) if q.geom_type == 'Polygon' and q.area > .02]
only = lambda g: union_all(polys(g)) if polys(g) else Polygon()
houses = only(union_all([g for g in HOUSE.values() if g.distance(OUT) < 12]).buffer(.02))
HIGH = [line(98670115), line(98670114), LineString([*line(708589478).coords, (-243.44, -565.43), (-241.38, -565.52), (-239.3, -564.2)])]      # the only walls with two real heights: terrace over the Largo (and its stair), Calçada de São Francisco
STAIR_LARGO = Polygon([(-354.03, -357.16), (-351.84, -348.02), (-348.62, -348.45), (-350.81, -357.77)])      # between the two terrace walls: 24 steps
def kinds(*names):
    """Ground of the city map by kind (far/cache/mesh.npz), inside our outline."""
    global _far
    if '_far' not in globals():
        f = np.load(ROOT/'far/cache/mesh.npz'); X, K = f['X'], f['K']; c = X[:, :, :2].mean(1); b = OUT.bounds; q = (c[:, 0] > b[0] - 9) & (c[:, 0] < b[2] + 9) & (c[:, 1] > b[1] - 9) & (c[:, 1] < b[3] + 9); X, K = X[q].astype(float), K[q]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); q = n[:, 2] > 1e-4; _far = X[q], K[q], json.loads((ROOT/'far/data/index.json').read_text())['kinds']
    X, K, names_ = _far; q = np.isin(K, [names_.index(n) for n in names]); return union_all(shapely.set_precision(shapely.polygons(X[q][:, :, :2]), .001)).buffer(.02).buffer(-.02).intersection(OUT)
# ---------- what is street, what is a yard behind walls
open_ = only(OUT.difference(union_all(list(MINE.values()))))
road = only(kinds('asphalt', 'sett', 'tram', 'tram_up', 'lane').intersection(open_)); green = only(kinds('green').intersection(open_)); ISLAND = only(green.intersection(box(-378.6, -347, -351, -314)))
street = only(kinds('asphalt', 'sett', 'tram', 'tram_up', 'lane', 'pavement', 'square', 'path', 'steps', 'stone', 'pool').buffer(.25, join_style='mitre').buffer(-.25, join_style='mitre').union(ISLAND.buffer(.6)).union(STAIR_LARGO.buffer(.05)).union(PORCH.buffer(.6, join_style='mitre')).intersection(open_))
inner = Polygon([*line(426369209).coords, (-355, -506), (-355, -448)])      # the hospital's own car yard lies behind a wall
street = only(street.difference(inner).buffer(-.3).buffer(.3)); street = max(polys(street), key=lambda g: g.area)
near = open_.difference(street); street = only(street.union(union_all([g for g in polys(near) if g.area < 25 and g.intersection(street.buffer(.05)).area > 0 or g.buffer(-.7).is_empty]))).intersection(open_); street = max(polys(street.buffer(.02).buffer(-.02)), key=lambda g: g.area)      # slivers between map and houses belong to the street
street = only(street.union(only(Polygon([(-380.65, -299.91), (-378.61, -294.75), (-377.6, -294.6), (-379.6, -300.6)]).intersection(open_)))); street = max(polys(street.buffer(.02).buffer(-.02)), key=lambda g: g.area)      # Rua Antonio Maria Cardoso: the yard wall between two houses stands in line with their fronts, not .65 m before them (main, 24 December, 11.1)
YARD = only(open_.difference(street.buffer(.01))); shapely.prepare(street)
CUT = union_all([*HIGH, only(street).boundary.difference(houses.buffer(.3)).difference(OUT.exterior.buffer(.3))])      # and every garden or yard wall
# ---------- the field: data plus smoothing on a .5 m grid; neighbours on two sides of a wall do not know each other
STEP = .5; X0, Y0 = np.floor(OUT.bounds[0]) - 6, np.floor(OUT.bounds[1]) - 6; NX, NY = int((OUT.bounds[2] + 6 - X0)/STEP) + 1, int((OUT.bounds[3] + 6 - Y0)/STEP) + 1
def solve():
    from scipy import sparse, ndimage as nd
    from scipy.sparse.linalg import spsolve
    gx, gy = np.meshgrid(X0 + STEP*np.arange(NX), Y0 + STEP*np.arange(NY)); use = shapely.contains_xy(OUT.buffer(5), gx, gy) & ~shapely.contains_xy(houses.buffer(-2), gx, gy)
    d = nd.map_coordinates(np.nan_to_num(LASER, nan=-999.), [(gy - LY[0, 0]), (gx - LX[0, 0])], order=1, mode='nearest')
    ok = use & (d > -20) & ~shapely.contains_xy(houses.buffer(.7), gx, gy) & ~shapely.contains_xy(union_all(HIGH).buffer(1.6), gx, gy) & ~shapely.contains_xy(CUT.buffer(.8), gx, gy) & ~shapely.contains_xy(STAIR_LARGO, gx, gy) & ~shapely.contains_xy(PORCH.buffer(1.2), gx, gy)
    s = np.clip(((gx + 350.3)*-2.15 + (gy + 348.8)*-8.55)/77.7, 0, 1); step = use & shapely.contains_xy(STAIR_LARGO, gx, gy); d = np.where(step, 27. - 4.2*s, d); ok |= step      # its two ends, measured on both sides of it: 27.0 and 22.8
    ident = np.full(gx.shape, -1); ident[use] = np.arange(use.sum()); n = use.sum(); a, b = [], []; zone = CUT.buffer(STEP*1.1); shapely.prepare(zone)
    for ax in (0, 1):
        p, q = (ident[:, :-1], ident[:, 1:]) if ax else (ident[:-1], ident[1:]); px, py, qx, qy = (gx[:, :-1], gy[:, :-1], gx[:, 1:], gy[:, 1:]) if ax else (gx[:-1], gy[:-1], gx[1:], gy[1:]); t = (p >= 0) & (q >= 0); p, q, px, py, qx, qy = (v[t] for v in (p, q, px, py, qx, qy))
        near_ = shapely.contains_xy(zone, px, py); L = shapely.linestrings(np.stack([np.stack([px, py], -1), np.stack([qx, qy], -1)], 1)[near_]); bad = np.zeros(len(p), bool); bad[near_] = shapely.intersects(L, CUT); a.append(p[~bad]); b.append(q[~bad])
    a, b = np.concatenate(a), np.concatenate(b); k = (2./STEP)**2; w = np.where(step, 60., ok)[use].astype(float) + 1e-7; A = sparse.coo_matrix((np.r_[np.full(2*len(a), -k)], (np.r_[a, b], np.r_[b, a])), (n, n)).tocsr(); A = A + sparse.diags(w - np.asarray(A.sum(1)).ravel())
    level = np.where(ok[use], d[use], 20.); z = np.full(gx.shape, np.nan); z[use] = spsolve(A.tocsc(), w*level); return z
F = HERE/'cache/field.npz'
def load():
    key = f'{OUT.area:.3f} {street.area:.3f} stair'
    if F.exists() and str((f := np.load(F))['key']) == key: return f['z']
    z = solve(); np.savez_compressed(F, z=z.astype('f4'), key=key); return z
FIELD = load(); shapely.prepare(CUT); BESIDE = CUT.buffer(1.1); shapely.prepare(BESIDE)
def Z(p, toward=None):
    p = np.asarray(p, float).reshape(-1, 2); u, v = (p[:, 0] - X0)/STEP, (p[:, 1] - Y0)/STEP; i, j = np.clip(u.astype(int), 0, NX - 2), np.clip(v.astype(int), 0, NY - 2); s, t = u - i, v - j
    c = np.stack([FIELD[j, i], FIELD[j, i + 1], FIELD[j + 1, i], FIELD[j + 1, i + 1]]); w = np.stack([(1 - s)*(1 - t), s*(1 - t), (1 - s)*t, s*t]); w = np.where(np.isnan(c), 0, w); z = (np.nan_to_num(c)*w).sum(0)/np.maximum(w.sum(0), 1e-9); z[w.sum(0) < 1e-6] = np.nan
    if toward is None: toward = p
    toward = np.asarray(toward, float).reshape(-1, 2); side = np.flatnonzero(shapely.contains_xy(BESIDE, *p.T) | np.isnan(z))
    for n in side:      # beside a wall: a plane through the field's points on the same side
        d = toward[n] - p[n]; L = np.hypot(*d); eye = p[n] + d/max(L, 1e-9)*min(L*.5, .12); r = 5
        jj, ii = np.mgrid[max(j[n] - r, 0):min(j[n] + r + 2, NY), max(i[n] - r, 0):min(i[n] + r + 2, NX)]; q = np.stack([X0 + STEP*ii.ravel(), Y0 + STEP*jj.ravel()], -1); h = FIELD[jj.ravel(), ii.ravel()]; good = ~np.isnan(h); q, h = q[good], h[good]
        if not len(q): continue
        see = ~shapely.intersects(shapely.linestrings(np.stack([np.repeat(eye[None], len(q), 0), q], 1)), CUT); q, h = q[see], h[see]
        if len(q) < 4: continue
        dist = np.hypot(*(q - p[n]).T); w_ = np.exp(-(dist/.9)**2) + 1e-4; M = np.c_[np.ones(len(q)), q - p[n]]; R = np.diag([0, .02, .02])*w_.sum(); z[n] = np.linalg.solve(M.T@(M*w_[:, None]) + R, M.T@(h*w_))[0]
    lost = np.flatnonzero(np.isnan(z))
    if len(lost):      # a corner so tight that no point of the grid is seen: the nearest one
        jj, ii = np.nonzero(~np.isnan(FIELD)); q = np.stack([X0 + STEP*ii, Y0 + STEP*jj], -1)
        for n in lost: d = np.hypot(*(q - p[n]).T); n_ = d.argmin(); z[n] = FIELD[jj[n_], ii[n_]]; assert d[n_] < 6, ('no height near', p[n])
    return z
if __name__ == '__main__':
    print('street', round(street.area), 'yards', round(YARD.area), 'island', round(ISLAND.area), 'road', round(road.area), 'field', FIELD.shape, 'range', np.nanmin(FIELD), np.nanmax(FIELD))
    for n, p, t in [('Largo by the wall', (-347.4, -343), (-346, -343)), ('terrace by the wall', (-347.4, -343), (-349, -343)), ('stair foot', (-352.5, -357.3), (-352.5, -356)), ('stair middle', (-351.4, -353), (-351.4, -353)), ('stair top', (-350.3, -348.8), (-350.3, -349)), ('Academia', (-246, -577), (-248, -577)), ('Calçada', (-245.6, -577), (-243, -577)), ('Almada', (-126.2, -498), (-127, -498))]: print(n, Z(p, t).round(2))
    from PIL import Image
    q = FIELD[::-1]; g = np.hypot(*np.gradient(q))/STEP; im = np.stack([np.clip(255*(np.nan_to_num(q) + 5)/38, 0, 255), np.clip(g*900, 0, 255), np.where(np.isnan(q), 255, (np.nan_to_num(q)*8 % 8)*30)], -1).astype('u1'); Image.fromarray(im).save(HERE/'cache/field.png')
