# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The floor of the Bica street -> cache/floors.npz, cache/ground.png.   $U parts/bica/paving.py   (after place.py)
Side lanes and squares: the simple city's own surface, as in parts/madalena. The street itself is drawn anew along the two tracks: setts, rails, cable slots, sloping edge stones, and on both sides the broad steps of the photos (426, 442, 470: a sloping field of cubes about 1.3 m deep, a flat stone sill, then a step down).
s = metres down the street from the mouth at Calhariz, u = metres to the left looking down (east)."""
import json
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import place, study, tiles, lines
from scipy.interpolate import LinearNDInterpolator
H = place.H; PITCH, KERB = 1.3, .24
D = json.loads((H / 'data/osm.json').read_text()); TR = [np.array(next(w['p'] for w in D['ways'] if w['id'] == i), float) for i in (1378977865, 1378977866)]; TR = [t if t[0, 1] > t[-1, 1] else t[::-1] for t in TR]
S0 = LineString(place.STREET); _s = np.arange(0, S0.length + .01, 1.)
def _cross(line, s):          # where a track crosses the square line at s
    p, a, b = (np.array(S0.interpolate(np.clip(v, 0, S0.length)).coords[0]) for v in (s, s - 1, s + 1)); d = (b - a)/np.linalg.norm(b - a); e = np.array([-d[1], d[0]]); i = LineString([p - 5*e, p + 5*e]).intersection(line)
    return np.array(i.coords[0]) if i.geom_type == 'Point' else None
def _axis():
    R = []
    for s in _s:
        q = [_cross(LineString(t), s) for t in TR]
        if all(v is not None for v in q): R.append((s, *(q[0] + q[1])/2, np.linalg.norm(q[0] - q[1])))
    R = np.array(R); R = np.array([np.interp(_s, R[:, 0], R[:, i]) for i in range(4)]).T; k = np.hanning(9); k /= k.sum(); sm = lambda v: np.convolve(np.pad(v, 4, mode='reflect', reflect_type='odd'), k, 'valid')
    P = np.c_[sm(R[:, 1]), sm(R[:, 2])]; return np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))], P, sm(R[:, 3])
S, AX, GAP = _axis(); END = S[-1]; _z = study.at(study.scan('ground'), AX[:, 0], AX[:, 1]); _k = np.hanning(7)[1:-1]; _k /= _k.sum(); Z = np.convolve(np.pad(_z, 2, mode='reflect', reflect_type='odd'), _k, 'valid')
SLOPE = (Z[-1] - Z[-12])/(S[-1] - S[-12]); HALL = 25.4; LOW = -6.1          # the hall of the station goes on with the same slope down to the floor of Rua de Sao Paulo
HALL_L, HALL_R, HALL_IN = 1.62, -2.95, 231.2          # its walls: metres to the left and right of the tracks; wider from HALL_IN on, where stairs go down beside the car
def gate(u): return 255.9 + (2.39 - u)*.131          # line of the front on Rua de Sao Paulo
def frame(s):
    s = np.atleast_1d(np.asarray(s, float)); f = lambda q: np.c_[np.interp(q, S, AX[:, 0]), np.interp(q, S, AX[:, 1])]; m = np.clip(s, .8, END - .8); t = f(m + .8) - f(m - .8); t /= np.hypot(*t.T)[:, None]; return f(np.clip(s, 0, END)) + t*(s - np.clip(s, 0, END))[:, None], t, np.c_[-t[:, 1], t[:, 0]]
def zs(s): s = np.asarray(s, float); return np.interp(s, S, Z) + np.maximum(s - END, 0)*SLOPE
def pt(s, u, dz=0.): p, _, e = frame(s); s, u = np.broadcast_arrays(np.asarray(s, float), u); return np.c_[p + e*np.reshape(u, (-1, 1)), zs(s).ravel() + dz]
def gap(s): return np.interp(s, S, np.maximum(GAP, 1.06))/2
def bed(s): return np.interp(s, [0, 84, 97, 148, 160, 300], [1.55, 1.6, 2.0, 2.0, 1.36, 1.36])          # half the width of the setts
def rise(s): return np.interp(s, [208, 210, RAMP], [0, .35, .72])          # below the last houses the pavement stays up while the tracks go down (461)
RAMP = 211.5          # from here the tracks run down between two tiled walls (461, 486)
STAIR = (220.5, 3.5, 14)          # the flight from the upper terrace down to the station's doors: from this s, length, steps
def shift(u): return 3.*np.clip((-np.asarray(u, float) - 4)/10, 0, 1)          # towards the west the laser has its edge later
R_ = 6.          # metres from the seam over which a side lane bends to the height of our setts
def terrace(s, u):
    """Height of the lanes beside the ramp, from the laser and photos 461, 482, 486: level to 220.5, then down to the station's doors; east of the narrow strip along the ramp a lower lane past the tiled house."""
    s = np.asarray(s, float) - shift(u)*np.clip((np.asarray(s, float) - 214)/4, 0, 1); hi = np.interp(s, [200, 202, 204, 206, 208, 210, 212, 214, 216, 218, 220.5, 224, 228.5], [8.95, 8.45, 7.8, 7.2, 6.6, 6.4, 6.25, 5.5, 5.1, 4.9, 4.7, 2.6, 2.55]); lo = np.interp(s, [206, 208, 210, 212, 214, 216, 218, 222, 226, 228.5], [7.2, 6.1, 5.8, 5., 4.2, 3.4, 2.7, 2.3, 1.9, 1.9]); return hi + (np.minimum(lo, hi) - hi)*np.clip((u - 3.9)/.4, 0, 1)
PIT = [(-636.86, -144.1), (-638.71, -154.09), (-631.74, -146.87)]          # as in place.py
BESIDE = (200., -14., 13.)          # the terraces: from this s to the station, u from, to
def main():
    T, K = tiles.ground(); o = Polygon(json.loads((H / 'data/outline.json').read_text())['outline']); c = T.mean(1); m = shapely.contains_xy(o, c[:, 0], c[:, 1]); T, K = T[m], K[m]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lie = np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9; dn = lie & (n[:, 2] < 0); T[dn] = T[dn][:, ::-1]; wall = T[~lie]; T, K = T[lie], K[lie]; city = lines.Height(T)
    F = place.feet(); houses = unary_union([g for g, *_ in F.values()]); shapely.prepare(houses); out = []
    def add(t, k, uv=None): t = np.asarray(t, float).reshape(-1, 3, 3); out.append((t, np.full(len(t), k, object), np.asarray(uv if uv is not None else t[:, :, :2], float)))
    def quad(a, b, c, d, k, uv=None): a, b, c, d = (np.asarray(v, float).reshape(-1, 3) for v in (a, b, c, d)); t = np.stack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)], 1).reshape(-1, 3, 3); add(t, k, uv)
    def up(a, b, c, d, k): quad(a, b, c, d, k) if np.cross(np.subtract(b, a), np.subtract(c, a)).reshape(-1, 3)[0, 2] > 0 else quad(d, c, b, a, k)
    # setts and rails
    s = np.r_[np.arange(0, END, .65), END]; hall = np.r_[np.arange(END, END + HALL, 1.), END + HALL]; whole = np.r_[s, hall[1:]]; b = bed(whole); up(pt(whole[:-1], -b[:-1]), pt(whole[1:], -b[1:]), pt(whole[1:], b[1:]), pt(whole[:-1], b[:-1]), 'sett')
    for g in (-1, 1):
        mid = g*gap(whole)
        for a, w, k, z in ((-.47, .045, 'steel', .012), (.47, .045, 'steel', .012), (-.425, .04, 'groove', .006), (.425, .04, 'groove', .006), (-.034, .024, 'steel', .011), (.034, .024, 'steel', .011), (0, .042, 'groove', .007)): up(pt(whole[:-1], mid[:-1] + a - w/2, z), pt(whole[1:], mid[1:] + a - w/2, z), pt(whole[1:], mid[1:] + a + w/2, z), pt(whole[:-1], mid[:-1] + a + w/2, z), k)
    # both pavements
    n = round(RAMP/PITCH); e = np.linspace(0, RAMP, n + 1); cover = [Polygon(np.r_[pt(s, bed(s))[:, :2], pt(s[::-1], -bed(s[::-1]))[:, :2]]).buffer(0)]
    bare = []
    def reach(q, g):          # to the wall on that side, None at a side lane
        p, _, d = frame(q); r = LineString([p[0], p[0] + g*d[0]*6]).intersection(houses); return None if r.is_empty else r.distance(Point(p[0]))
    for g in (1, -1):
        for i in range(n):
            q = np.linspace(e[i] + .02, e[i + 1] - .02, 3); w = [reach(v, g) for v in q]
            if e[i] > 200: w = [1.36 + .9 if v is None or v > 4.6 else v for v in w]          # below the last houses, down to the bollards
            if any(v is None or v > 4.6 for v in w): bare.append((g, i)); continue
            a, z = e[i], e[i + 1]; ba, bz = bed(a), bed(z); zp = lambda v: float(zs(v) + rise(v)); drop = zp(a) - zp(z); r = min(.14, max(0, .62*drop)); top0, top1 = .05, .05 + r; wa, wz = w[0] + .2, w[2] + .2; k = a + (z - a)*.78; bk, wk, tk = bed(k), w[1] + .2 if w[1] > max(w[0], w[2]) else (w[0]*.22 + w[2]*.78 + .2), None
            zt = lambda v: zp(a) + top0 - (v - a)/(z - a)*(drop - r); P = lambda v, u, h: np.r_[pt(v, g*u)[0][:2], h]
            up(P(a, ba + KERB, zt(a)), P(k, bk + KERB, zt(k)), P(k, wk, zt(k)), P(a, wa, zt(a)), 'cubes'); up(P(k, bk + KERB, zt(k)), P(z, bz + KERB, zt(z)), P(z, wz, zt(z)), P(k, wk, zt(k)), 'cubes' if e[i] > 206 else 'step')
            for v0, v1, u0, u1 in ((z, z, bz + KERB, wz),): f = [P(v0, u0, zt(z) - r - .02), P(v0, u1, zt(z) - r - .02), P(v0, u1, zt(z)), P(v0, u0, zt(z))]; quad(*(f if g > 0 else f[::-1]), 'riser')
            kz = lambda v: float(zs(v)) + .05; up(P(a, ba, kz(a)), P(z, bz, kz(z)), P(z, bz + KERB, kz(z)), P(a, ba + KERB, kz(a)), 'edge')
            f = [P(a, ba + KERB, kz(a)), P(z, bz + KERB, kz(z)), P(z, bz + KERB, zt(z)), P(a, ba + KERB, zt(a))]; quad(*(f if g > 0 else f[::-1]), 'riser'); f = [P(a, ba, kz(a) - .08), P(z, bz, kz(z) - .08), P(z, bz, kz(z)), P(a, ba, kz(a))]; quad(*(f if g > 0 else f[::-1]), 'riser')
            if e[i] > 200 and w[1] == 1.36 + .9:
                h1, h0 = (float(np.nan_to_num(terrace(v, g*(wa + .06)), nan=zt(v))) for v in (a, z)); f = [P(a, wa, min(h1, zt(a)) - .03), P(z, wz, min(h0, zt(z)) - .03), P(z, wz, max(h0, zt(z))), P(a, wa, max(h1, zt(a)))]; quad(*f, 'riser'); quad(*f[::-1], 'riser')
            cover.append(Polygon([P(a, ba, 0)[:2], P(z, bz, 0)[:2], P(z, wz, 0)[:2], P(k, wk, 0)[:2], P(a, wa, 0)[:2]]).buffer(.002))
    q = np.linspace(END + .2, gate(0) + .1, 30); hallway = Polygon(np.r_[pt(q, 2.0)[:, :2], pt(q[::-1], -3.1)[:, :2]]); cover.append(hallway); q = np.array([END - .05, END + .35]); cover.append(Polygon(np.r_[pt(q, 1.62)[:, :2], pt(q[::-1], -1.62)[:, :2]])); end = END + HALL          # nothing of the city's floor inside the station
    up(pt(hall[:-1], HALL_R - .1, -.03), pt(hall[1:], HALL_R - .1, -.03), pt(hall[1:], HALL_L + .1, -.03), pt(hall[:-1], HALL_L + .1, -.03), 'sett'); L = lambda v, u, h=LOW: np.r_[pt(v, u)[0][:2], h]; up(L(end, HALL_R - .1), L(gate(HALL_R) + .05, HALL_R - .1), L(gate(HALL_L) + .05, HALL_L + .1), L(end, HALL_L + .1), 'cubes')
    n = 37; v = np.linspace(HALL_IN, end, n + 1); h = np.linspace(float(zs(HALL_IN)) + .02, LOW, n + 1)
    for i in range(n): up(L(v[i], HALL_R, h[i]), L(v[i + 1], HALL_R, h[i]), L(v[i + 1], -1.3, h[i]), L(v[i], -1.3, h[i]), 'step'); f = [L(v[i + 1], HALL_R, h[i + 1]), L(v[i + 1], -1.3, h[i + 1]), L(v[i + 1], -1.3, h[i]), L(v[i + 1], HALL_R, h[i])]; quad(*f, 'riser'); f = [L(v[i], -1.3, h[i] - .35), L(v[i + 1], -1.3, h[i] - .35), L(v[i + 1], -1.3, h[i]), L(v[i], -1.3, h[i])]; quad(*f, 'riser'); quad(*f[::-1], 'riser')
    mine = unary_union(cover).buffer(.04, join_style='mitre').buffer(-.04, join_style='mitre').simplify(.01); shapely.prepare(mine); under = houses.buffer(-.25)          # under: ground nobody sees
    for g, i in bare:          # beside a side lane the city's surface bends to our setts (bend); a skirt under the seam
        q = np.linspace(e[i], e[i + 1], 4); A = np.array([pt(v, g*bed(v))[0] for v in q])
        for k in range(3): f = [A[k] - (0, 0, .2), A[k + 1] - (0, 0, .2), A[k + 1], A[k]]; quad(*f, 'riser'); quad(*f[::-1], 'riser')
    laid = np.concatenate([q for q, k, _ in out if len(k) and k[0] not in ('riser', 'steel', 'groove')]); laid = laid[np.abs(np.cross(laid[:, 1] - laid[:, 0], laid[:, 2] - laid[:, 0])[:, 2]) > 1e-6]; there = lines.Height(laid); round_ = np.array([(0, 0), *((r*np.cos(a), r*np.sin(a)) for r in (.03, .07, .12) for a in np.arange(0, 6.2, .785))]); fill = []
    for part in shapely.get_parts(mine.difference(shapely.unary_union(shapely.buffer(shapely.polygons(laid[:, :, :2]), .0005))).difference(under)):          # slits up to 8 cm, closed on paper by the two buffers above: something must lie in them
        if part.geom_type != 'Polygon' or part.area < 1e-5: continue
        for tri in shapely.constrained_delaunay_triangles(part.buffer(.004, join_style='mitre')).geoms: q = np.array(shapely.geometry.polygon.orient(tri).exterior.coords)[:3]; z = there((q[:, None] + round_).reshape(-1, 2)).reshape(3, -1); z = np.array([(v[np.isfinite(v)] if np.isfinite(v).any() else z[np.isfinite(z)])[0] if np.isfinite(z).any() else np.nan for v in z]); np.isfinite(z).all() and fill.append(np.c_[q, z - .004])
    print('slits filled', len(fill)); fill and add(np.array(fill), 'sett')
    # a pit 2 m deep in the simple city beside the upper end of the setts, on Calhariz: level ground between what lies round it
    pit = Polygon(PIT).buffer(1.); ring = shapely.get_coordinates(shapely.segmentize(pit.boundary, .5)); ring = ring[~shapely.contains_xy(houses, ring[:, 0], ring[:, 1])]; z = np.where(np.isfinite(there(ring)), there(ring), city(ring)); ok = np.isfinite(z) & (z > np.nanmedian(z) - 1.2); fill_ = LinearNDInterpolator(ring[ok], z[ok])
    m = shapely.contains_xy(pit, T[..., 0], T[..., 1]); zz_ = fill_(T[..., :2]); T[..., 2] = np.where(m & np.isfinite(zz_), zz_, T[..., 2]); city = lines.Height(T); print('pit filled,', int(m.sum()), 'corners')
    # the simple city's surface beside it
    KIND = dict(asphalt='sett', sett='sett', tram='sett', lane='sett', tram_up='sett', pavement='cubes', square='cubes', path='cubes', block='cubes', steps='cubes', stone='kerb', green='cubes', rail='sett', ballast='sett'); G = np.array([KIND[k] for k in K], object); rest, kind = [], []
    for t, k in zip(T, G):
        p = Polygon(t[:, :2])
        if p.area < 1e-6 or not mine.intersects(p): rest.append(t); kind.append(k); continue
        x = t[1] - t[0], t[2] - t[0]; nn = np.cross(*x); zz = lambda q: t[0, 2] - (nn[0]*(q[:, 0] - t[0, 0]) + nn[1]*(q[:, 1] - t[0, 1]))/nn[2]
        for part in shapely.get_parts(p.difference(mine).difference(under)):
            if part.geom_type != 'Polygon' or part.area < 1e-4: continue
            for tri in shapely.constrained_delaunay_triangles(part).geoms: q = np.array(shapely.geometry.polygon.orient(tri).exterior.coords)[:3]; rest.append(np.c_[q, zz(q)]); kind.append(k)
    runs = {}          # each lane mouth as one line along the edge of our setts
    for g, i in bare: runs.setdefault(g, []).append(i)
    mouths = [LineString(pt(np.arange(e[r[0]], e[r[-1] + 1] + .01, .3), g*bed(np.arange(e[r[0]], e[r[-1] + 1] + .01, .3)))) for g, l in runs.items() for r in np.split(l, np.flatnonzero(np.diff(l) > 1) + 1)]
    all_ = shapely.unary_union(mouths); edge_ = o.boundary; zone = all_.buffer(R_ - .05).difference(mine); shapely.prepare(zone); grid = np.array([(x, y) for x in np.linspace(-1.2, 1.2, 7) for y in np.linspace(-1.2, 1.2, 7)])
    def even(q):          # the city's surface without its kerbs and jumps: mean of what lies open around a point
        a = (q[:, None, :2] + grid).reshape(-1, 2); z = city(a); z[shapely.contains_xy(houses, a[:, 0], a[:, 1])] = np.nan; z = z.reshape(len(q), -1); n = np.isfinite(z).sum(1); return np.where(n > 5, np.nansum(z, 1)/np.maximum(n, 1), q[:, 2])
    def bend(q):          # nothing moves farther than R_ from the seam, and nothing at the outline, where the neighbour's ground begins
        q = q.copy(); P2 = shapely.points(q[:, :2]); d = shapely.distance(P2, all_); near = d < R_; keep = np.clip(shapely.distance(P2, edge_)/1.5, 0, 1)
        if not near.any(): return q
        z0 = q[:, 2].copy(); w = np.clip(d[near] - R_ + 1, 0, 1); q[near, 2] = even(q[near])*(1 - w) + z0[near]*w
        for m in mouths: d = shapely.distance(P2, m); near = d < R_; x = np.clip(d[near]/R_, 0, 1); q[near, 2] += (shapely.get_z(shapely.line_interpolate_point(m, shapely.line_locate_point(m, P2[near]))) - q[near, 2])*(1 - x*x*(3 - 2*x))
        q[:, 2] = z0 + (q[:, 2] - z0)*keep; return q
    lane, lk = [], []
    cutr, ck = [], []          # a lane runs into the street as one plain surface of setts: no old kerb and no pavement in the piece that bends
    for t, k in zip(rest, kind):
        p = Polygon(t[:, :2])
        if k == 'sett' or p.area < 1e-6 or not zone.intersects(p): cutr.append(t); ck.append(k); continue
        nn = np.cross(t[1] - t[0], t[2] - t[0]); zz = lambda q: t[0, 2] - (nn[0]*(q[:, 0] - t[0, 0]) + nn[1]*(q[:, 1] - t[0, 1]))/nn[2]
        for part, kk_ in [(g, 'sett') for g in shapely.get_parts(p.intersection(zone))] + [(g, k) for g in shapely.get_parts(p.difference(zone))]:
            if part.geom_type != 'Polygon' or part.area < 1e-4: continue
            for tri in shapely.constrained_delaunay_triangles(part).geoms: q = np.array(shapely.geometry.polygon.orient(tri).exterior.coords)[:3]; cutr.append(np.c_[q, zz(q)]); ck.append(kk_)
    for part in shapely.get_parts(zone.intersection(o).difference(shapely.unary_union(shapely.buffer(shapely.polygons(np.array(cutr)[:, :, :2]), .0005))).difference(under)):          # where the sloping side of a kerb lay
        if part.geom_type != 'Polygon' or part.area < 1e-4: continue
        for tri in shapely.constrained_delaunay_triangles(part.buffer(.004, join_style='mitre')).geoms: q = np.array(shapely.geometry.polygon.orient(tri).exterior.coords)[:3]; q = np.c_[q[:, :2], city(q[:, :2])]; q[:, 2] = np.where(np.isfinite(q[:, 2]), q[:, 2], np.nanmean(q[:, 2]) if np.isfinite(q[:, 2]).any() else np.nan); q[:, 2] = even(q); np.isfinite(q).all() and (cutr.append(q), ck.append('sett'))
    rest, kind = cutr, ck; wall = wall[~shapely.contains_xy(zone, wall[:, :, 0].mean(1), wall[:, :, 1].mean(1))]
    for t, k in zip(rest, kind):
        todo = [t] if Polygon(t[:, :2]).distance(all_) < R_ else []
        if not todo: lane.append(t); lk.append(k)
        while todo:
            t = todo.pop(); l = np.linalg.norm(np.roll(t, -1, 0)[:, :2] - t[:, :2], axis=1); j = l.argmax()
            d = Polygon(t[:, :2]).distance(all_)
            if l[j] < 1. + .5*d or d >= R_: lane.append(bend(t)); lk.append(k); continue
            a, b, c = t[j], t[(j + 1) % 3], t[(j + 2) % 3]; h = (a + b)/2; todo += [np.array([a, h, c]), np.array([h, b, c])]
    rest, kind = lane, lk
    # terraces beside the ramp instead of the city's surface, which has heaps and holes there
    s0, u0, u1 = BESIDE; o_ = lambda s, u: pt(np.asarray(s, float), np.asarray(u, float))[:, :2]; ss, us = np.linspace(s0, END + 6, 40), np.linspace(u0, u1, 12); region = Polygon(np.r_[o_(ss, u0), o_(np.full(12, END + 6), us), o_(ss[::-1], u1), o_(np.full(12, s0), us[::-1])]).buffer(0).intersection(o); rim = region.boundary
    cut = Polygon(np.r_[o_(ss, u0), o_(np.full(12, END + 6), us), o_(ss[::-1], u1), o_(np.full(12, s0), us[::-1])]).buffer(0).intersection(Polygon(np.r_[o_(np.full(12, s0 - 3), us*1.3), o_(np.full(12, END + .3), us[::-1]*1.3)]).buffer(0)).intersection(o); keep, kk = [], []; shapely.prepare(cut)
    for t, k in zip(rest, kind):
        p = Polygon(t[:, :2])
        if p.area < 1e-6 or not cut.intersects(p): keep.append(t); kk.append(k); continue
        nn = np.cross(t[1] - t[0], t[2] - t[0]); zz = lambda q: t[0, 2] - (nn[0]*(q[:, 0] - t[0, 0]) + nn[1]*(q[:, 1] - t[0, 1]))/nn[2]
        for part in shapely.get_parts(p.difference(cut)):
            if part.geom_type != 'Polygon' or part.area < 1e-3: continue
            for tri in shapely.constrained_delaunay_triangles(part).geoms: q = np.array(shapely.geometry.polygon.orient(tri).exterior.coords)[:3]; keep.append(np.c_[q, zz(q)]); kk.append(k)
    free = cut.difference(mine).difference(houses); rest, kind = keep, kk; a0, long_, n = STAIR; uu = np.r_[np.linspace(u0, -4, 9), -1.3]; h_ = [float(terrace(a0 + long_*i/n, 0.)) for i in range(n + 1)]
    for uu in (uu, np.array([1.3, 2.6, 3.9])):          # the flight, on both sides of the ramp
        line = lambda i: o_(a0 + long_*i/n + shift(uu), uu)
        for i in range(n):
            z = h_[i + 1] if i < n - 1 else h_[-1]
            for part in shapely.get_parts(Polygon(np.r_[line(i), line(i + 1)[::-1]]).intersection(free)):
                if part.geom_type != 'Polygon' or part.area < 1e-3: continue
                for tri in shapely.constrained_delaunay_triangles(part).geoms: q = np.array(shapely.geometry.polygon.orient(tri).exterior.coords)[:3]; rest.append(np.c_[q, np.full(3, z)]); kind.append('step')
            for p in shapely.get_parts(LineString(line(i)).intersection(free)):
                if p.geom_type == 'LineString': c = np.array(p.coords); [(quad(*f, 'riser'), quad(*f[::-1], 'riser')) for a, b in zip(c, c[1:]) for f in [[np.r_[a, z - .02], np.r_[b, z - .02], np.r_[b, h_[i]], np.r_[a, h_[i]]]]]
        free = free.difference(Polygon(np.r_[line(0), line(n)[::-1]]))
    gs = np.r_[np.arange(s0, 219, 2.), 220.5, 222, 223.5, 225, 226.5, END + .3]; gu = np.r_[np.arange(u0, -2, 3.), -1.4, 1.4, 2.6, 3.9, 4.3, 5.5, 7., 9., 11., u1]
    lev = lambda q: (lambda S_, U_, w, c: np.where(np.isfinite(c), w*terrace(S_, U_) + (1 - w)*np.nan_to_num(c), terrace(S_, U_)))(*su(q), low_yard(q, np.clip(shapely.distance(shapely.points(q), rim)/2.5, 0, 1)), city(q))
    def low_yard(q, w): S_, U_ = su(q); return np.where((S_ - shift(U_) > STAIR[0] - 2) & ~(np.abs(city(q) - terrace(S_, U_)) < .7), 1., w)          # round the flight: no heap and no dip at the border, a wall instead
    def su(q): S_ = np.linspace(s0 - 4, END + 4, 700); c, _, e_ = frame(S_); d = np.linalg.norm(q[:, None] - c[None], axis=2); i = d.argmin(1); return S_[i], ((q - c[i])*e_[i]).sum(1)
    for a, b in zip(gs, gs[1:]):
        for c, d in zip(gu, gu[1:]):
            for part in shapely.get_parts(Polygon(o_([a, b, b, a], [c, c, d, d])).buffer(0).intersection(free)):
                if part.geom_type != 'Polygon' or part.area < 1e-3: continue
                for tri in shapely.constrained_delaunay_triangles(part).geoms: q = np.array(shapely.geometry.polygon.orient(tri).exterior.coords)[:3]; rest.append(np.c_[q, lev(q)]); kind.append('cubes')
    edge = shapely.segmentize(cut.boundary, .3)          # retaining wall where the city's lane west of the yard lies higher
    for g in shapely.get_parts(shapely.line_merge(edge) if edge.geom_type != 'LineString' else edge):
        c = np.array(g.coords)[:, :2]; S_, U_ = su(c); mine_z = terrace(S_, U_); there = np.array([np.nanmedian(np.r_[city(v + np.array([(dx, dy) for dx in (-.3, 0, .3) for dy in (-.3, 0, .3)])), np.nan, mine_z[j]]) for j, v in enumerate(c)]); on = (S_ - shift(U_) > STAIR[0] - 2.5) & (U_ < -6) & (S_ < END + .2) & (np.abs(there - mine_z) > .3)
        for i in np.flatnonzero(on[1:] & on[:-1]): lo, hi = np.minimum(mine_z, there) - .2, np.maximum(mine_z, there); f = [np.r_[c[i], lo[i]], np.r_[c[i + 1], lo[i + 1]], np.r_[c[i + 1], hi[i + 1]], np.r_[c[i], hi[i]]]; quad(*f, 'riser'); quad(*f[::-1], 'riser')
    wall = wall[~shapely.contains_xy(cut, wall[:, :, 0].mean(1), wall[:, :, 1].mean(1))]
    rest, kind = np.array(rest), np.array(kind, object)
    for k in set(kind): add(rest[kind == k], k)
    wall = wall[~shapely.contains_xy(mine.union(hallway).buffer(.05), wall[:, :, 0].mean(1), wall[:, :, 1].mean(1))]; add(wall, 'kerb')
    # the page hides a ground triangle of its own whole when its middle lies inside our outline: what sticks out of it is ours to lay
    L = tiles.ground()[0]; c = L.mean(1); L = L[shapely.contains_xy(o, c[:, 0], c[:, 1])]; n = np.cross(L[:, 1] - L[:, 0], L[:, 2] - L[:, 0]); lie = np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9; L, n = L[lie], n[lie]; g = shapely.polygons(L[:, :, :2]); m = shapely.distance(g, edge_) < 1; L, n, g = L[m], n[m], g[m]
    laid = np.concatenate([q for q, k, _ in out if len(k) and k[0] not in ('steel', 'groove', 'riser')]); laid = shapely.polygons(laid[:, :, :2]); laid = laid[(shapely.area(laid) > 1e-6) & (shapely.distance(laid, edge_) < 6)]; other = Polygon(json.loads(tiles.ALECRIM.read_text())['outline']); have = shapely.unary_union([shapely.unary_union(shapely.buffer(laid, .0005)), houses, other.buffer(0), under]); rim, rk = [], []; kinds = shapely.STRtree(shapely.polygons(T[:, :, :2]))
    for t, nn, w in zip(L, n, shapely.difference(g, have)):
        for part in shapely.get_parts(w):
            if part.geom_type != 'Polygon' or part.area < 1e-4: continue
            for tri in shapely.constrained_delaunay_triangles(part.buffer(.004, join_style='mitre')).geoms: q = np.array(shapely.geometry.polygon.orient(tri).exterior.coords)[:3]; rim.append(np.c_[q, t[0, 2] - (nn[0]*(q[:, 0] - t[0, 0]) + nn[1]*(q[:, 1] - t[0, 1]))/nn[2]]); rk.append(G[kinds.nearest(part.representative_point())])
    print('laid beyond the outline', len(rim), 'triangles,', round(sum(Polygon(t[:, :2]).area for t in rim), 1), 'm2'); rim, rk = np.array(rim), np.array(rk, object)
    for k in set(rk): add(rim[rk == k], k)
    gapz = [abs(float(city(pt(v, g*(bed(v) + .1))[:, :2])[0]) - float(zs(v))) for v in e for g in (1, -1)]; print('city beside our setts: height differs at most', np.round(np.nanmax(gapz), 2), 'median', np.round(np.nanmedian(gapz), 3))
    t = np.concatenate([q for q, *_ in out]); k = np.concatenate([q for _, q, _ in out]); u = np.concatenate([q for *_, q in out])
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); l = np.linalg.norm(n, axis=1) + 1e-12; on = lines.Height(t[(n[:, 2] > .3*l) & ~np.isin(k, ['steel', 'groove'])]); up_ = np.flatnonzero((np.abs(n[:, 2]) < .3*l) & (l > 1e-6) & np.isin(k, ['riser', 'kerb'])); c, d = t[up_].mean(1)[:, :2], n[up_, :2]; d = d/np.linalg.norm(d, axis=1)[:, None]*.06; a_, b_ = on(c + d), on(c - d)
    twin = np.ones(len(t), bool); twin[up_[(k[up_] == 'riser') & (a_ > b_ + .04) & (a_ >= t[up_][..., 2].max(1) - .05)]] = False; t, k, u = t[twin], k[twin], u[twin]; print('hidden twins of step faces left out', int((~twin).sum()))          # steps are laid with a face to each side; the one towards the higher step lies in the ground
    np.savez_compressed(H / 'cache/floors.npz', T=t.astype('f4'), M=k.astype(str), uv=u.astype('f4')); print(len(t), {q: int((k == q).sum()) for q in sorted(set(k))})
    from PIL import Image, ImageDraw
    s = 12; X0, Y1 = -800, -140; im = Image.new('RGB', (170*s, 215*s), 'white'); dr = ImageDraw.Draw(im); col = dict(sett='#76706a', cubes='#d8d0c0', kerb='#a09a90', step='#b8b0a4', edge='#c08070', steel='#3030c0', groove='#101010', riser='#ff4040')
    for q, j in zip(t, k): dr.polygon([((x - X0)*s, (Y1 - y)*s) for x, y in q[:, :2]], fill=col[j])
    im.save(H / 'cache/ground.png')
if __name__ == '__main__': main()
