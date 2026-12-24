# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What stands behind the station's front: the station's body, the long roof over the platforms and the retaining building beside Avenida Palace, as plain bodies with roofs at the laser's height -> hall.glb (same file near and far).
uv run -q --with numpy --with shapely --with scipy --with triangle python hall.py"""
import json, pathlib
import numpy as np, shapely, triangle
from scipy import ndimage as nd
from shapely import Polygon, box
import scan
from glb import save
HERE = pathlib.Path(__file__).resolve().parent; A = json.loads((HERE / 'data/map.json').read_text())['areas']; TOP = scan.read('top'); GROUND = scan.read('ground')
OWN = HERE / 'tex'; LOOK = dict(wall=dict(c=OWN / 'flank_c.webp', n=OWN / 'flank_n.webp', rough=.85), roof=dict(col=(.30, .30, .295), rough=.7), tiles=dict(col=(.36, .17, .10), rough=.9), dark=dict(col=(.03, .028, .026), rough=1.))
FRONT = Polygon([(-85, 78), (-112.9, 78), (-112.9, 129), (-85, 129)])                        # station.py stands here
def body(ring, step, mat, name, even=False):
    """Upright walls from the ground to the roof, the roof as triangles at the laser's height, calmed over 3 m; the foot never above 14, or the station's side hangs over the covered road (15.55), where the laser sees the hill; even: one sloping plane (the laser sees through the glass over the platforms)."""
    g = shapely.set_precision(ring.buffer(-.05).simplify(.3), .01); h = TOP.copy(); x, y = np.meshgrid(scan.X0 + np.arange(h.shape[1]) * scan.STEP, scan.Y0 + np.arange(h.shape[0]) * scan.STEP); inn = shapely.contains_xy(g.buffer(-1), x, y); low = np.nanpercentile(h[inn], 15); ok = inn & (h > low - 3)
    f = nd.gaussian_filter(np.where(ok, h, 0), 4) / np.maximum(nd.gaussian_filter(ok.astype(float), 4), 1e-6); near = nd.distance_transform_edt(~ok, return_indices=True)[1]; f = np.where(ok, f, f[tuple(near)]); z = lambda p: scan.at(f, p[..., 0], p[..., 1]); out = []
    if even: c = np.linalg.lstsq(np.c_[x[ok], y[ok], np.ones(ok.sum())], h[ok], rcond=None)[0]; print(name, 'plane', c[:2].round(4)); z = lambda p: p[..., 0] * c[0] + p[..., 1] * c[1] + c[2]
    for q in shapely.get_parts(g):
        if q.area < 12: continue
        q = shapely.segmentize(q, step); rings = [np.array(r.coords)[:-1] for r in (q.exterior, *q.interiors)]; V = np.concatenate(rings); n = np.cumsum([0] + [len(r) for r in rings]); S = np.concatenate([np.stack([np.arange(a, b), np.r_[np.arange(a + 1, b), a]], 1) for a, b in zip(n, n[1:])])
        gx, gy = np.meshgrid(np.arange(q.bounds[0], q.bounds[2], step), np.arange(q.bounds[1], q.bounds[3], step)); G = np.c_[gx.ravel(), gy.ravel()]; G = G[shapely.contains_xy(q.buffer(-step * .4), *G.T)]
        r = triangle.triangulate(dict(vertices=np.r_[V, G], segments=S), 'pQ'); v, t = r['vertices'], r['triangles']; t = t[shapely.contains_xy(q, *v[t].mean(1).T)]; e = v[t]; a, b = e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]; turn = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] < 0; t[turn] = t[turn][:, ::-1]; P = np.dstack([v[t], z(v[t])]); out.append((mat, P, P[..., :2] / 4))
        a, b = V[S[:, 0]], V[S[:, 1]]; za, zb = z(a), z(b); ga, gb = (np.minimum(scan.at(GROUND, p[:, 0], p[:, 1]) - 3, 14.) for p in (a, b)); cw = 1 if q.exterior.is_ccw else -1; l = np.r_[0, np.cumsum(np.linalg.norm(b - a, axis=1))]
        q4 = np.stack([np.c_[a, ga], np.c_[b, gb], np.c_[b, zb], np.c_[a, za]], 1)[:, ::cw]; u = np.stack([np.c_[l[:-1], ga], np.c_[l[1:], gb], np.c_[l[1:], zb], np.c_[l[:-1], za]], 1)[:, ::cw] / 7.2; [out.append(('wall', q4[:, i], u[:, i])) for i in ([0, 1, 2], [0, 2, 3])]
    I = []
    for m in {o[0] for o in out}: P = np.concatenate([o[1] for o in out if o[0] == m]); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); I.append(dict(name=f'{name}_{m}', mat=m, P=P, N=np.repeat(N[:, None], 3, 1), uv=np.concatenate([o[2] for o in out if o[0] == m]), light=None, tint=None))
    print(name, round(g.area), 'm2, roof', z(np.array(g.representative_point().coords[0])).round(1)); return I
ring = lambda k: Polygon(A[k]['ring'])
if __name__ == '__main__':
    from largo import SOUTH; from shapely import LineString
    d = np.array((-.272, .962)); o = np.array((-115.05, 122.5)); court = Polygon([o + d * s + np.array((d[1], -d[0])) * w for s, w in ((-.5, -1.2), (11.5, -1.2), (11.5, 3.), (-.5, 3.))])      # the hotel's court wing (avenida.py, side C) lies inside w96301724: this body's wall stands 1 m behind its glass (review 2, 5)
    station = ring('w96530649'); wall = ring('w96301724'); own = shapely.unary_union([ring('r9583723'), FRONT]); I = body(station.difference(FRONT), 7, 'tiles', 'station_body') + body(wall.difference(shapely.unary_union([own, court])), 7, 'roof', 'beside_palace') + body(ring('w1337161018').difference(shapely.unary_union([station, wall, own]).buffer(.1)), 30, 'roof', 'platforms', True)      # beside_palace: 1 m behind the glass on the hotel's court side (review 2, 5)
    a, b = (np.array(p) for p in ((-85., 84.1), (-97.8, 127.6))); d = (b - a) / np.hypot(*(b - a)); behind = Polygon([a + d * s + np.array([-d[1], d[0]]) * w for s, w in ((-9, 1.6), (54, 1.6), (54, 40), (-9, 40))])      # roof between the front's parapet and the body; no walls, the entrance hall is below
    for g in I:      # largo.py builds this side with its windows
        if g['mat'] == 'wall': keep = shapely.distance(LineString(SOUTH), shapely.points(g['P'].mean(1)[:, :2])) > .3; g.update({k: g[k][keep] for k in ('P', 'N', 'uv')})
    I += [q for q in body(station.intersection(FRONT).intersection(behind), 7, 'tiles', 'station_roof') if q['mat'] != 'wall']
    P = I[-1]['P']; P[..., 2] = np.minimum(P[..., 2], 22.2 + .14 * ((P[..., :2] - a) @ np.array([-d[1], d[0]])))                     # starts below the parapet (23.2), so nobody sees it from the square
    g = [q for q in body(ring('w96299654').buffer(3), 4, 'roof', 'ground_backs') if q['mat'] != 'wall']; g[0]['P'][..., 2] = scan.at(GROUND, g[0]['P'][..., 0], g[0]['P'][..., 1]) - .6; I += g      # under the white hotel group: light shafts would show the river
    # pavement under the strip the court wall left when it moved back: the floor ends where that wall stood
    q = np.array([[*(o + d * s + np.array((d[1], -d[0])) * w), 1.47] for s, w in ((-1.5, -1.3), (3.2, -1.3), (3.2, 1.2), (-1.5, 1.2))]); P = np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])
    P[np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] < 0] = P[np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 2] < 0][:, ::-1]
    # a strip 1.5 cm under the deck's south edge: place.json's outline cuts the corner at (-153.1, 42.32), so the simple city's ground ends up to 4 cm before our floor
    c, e = np.array((-159.35, 40.9)), np.array((-149.05, 43.16)); d = (e - c) / np.hypot(*(e - c)); n = np.array((-d[1], d[0])); Z_ = [(0, 15.59), (1.45, 15.565), (1.45, 15.445), (2.95, 15.41), (4.9, 15.385), (7.3, 15.383), (8.15, 15.367), (8.6, 15.35), (9.03, 15.288), (9.47, 15.22), (9.77, 15.225), (9.77, 15.345), (10.54, 15.485)]
    for (s0, z0), (s1, z1) in zip(Z_, Z_[1:]): q = np.array([[*(c + d * s + n * w), z] for s, z, w in ((s0, z0, -.06), (s1, z1, -.06), (s1, z1, .12), (s0, z0, .12))]); P = np.concatenate([P, q[[[0, 1, 2], [0, 2, 3]]]]) if s1 > s0 else P
    I.append(dict(name='court_ground_wall', mat='wall', P=P, N=np.tile([0., 0., 1.], (len(P), 3, 1)), uv=P[..., :2] / 2.4, light=None, tint=None))
    # the station's two short sides (station.py) wear a stone picture whose joints nobody sees: the weathered one 4 cm in front of it, open at the windows
    import dry      # noqa: F401  (stand-ins for Blender's modules)
    from station_base import SILL, Z, place as spot; from station_top_cut import E0, E1; w = next(i for i in I if i['name'] == 'station_body_wall')
    a, b = (np.array(spot.STATION[k]) for k in 'ab'); d = (b - a) / np.hypot(*(b - a)); place = lambda Q: [(*(a + d * y + np.array([d[1], -d[0]]) * x), z) for x, y, z in Q]
    for y, s in ((E0, 1), (E1, -1)):
        g = box(1.1, -.9, 14.95, Z(401)).difference(shapely.unary_union([box(u - .65, b, u + .65, e) for u in (3.6, 7.5, 11.4) for b, e in ((Z(898), Z(898) + 2.4), (Z(664), Z(664) + 2.4), (SILL + .4, SILL + 3.2))]))
        t = np.array([np.array(q.exterior.coords)[:3] for q in shapely.get_parts(shapely.constrained_delaunay_triangles(g))]); P = np.array(place([(-u, y - s * .04, z) for u, z in t.reshape(-1, 2)])).reshape(-1, 3, 3); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); out = P.mean((0, 1)) - np.array(place([(-7., (E0 + E1) / 2, 9.)]))[0]; f = n @ out < 0; P[f] = P[f][:, ::-1]; t[f] = t[f][:, ::-1]; n[f] *= -1; n /= np.linalg.norm(n, axis=1, keepdims=True)
        for k, v in (('P', P), ('N', np.repeat(n[:, None], 3, 1)), ('uv', t / 7.2)): w[k] = np.concatenate([w[k], v])
    # a dark plate right behind each roller shutter of Rua 1º de Dezembro's east row: the house code's own one lies 1.7 m back, behind Rossio's sunlit wall, which shone through between the slats
    from houses import REAR; P = []
    for f in json.loads((HERE / 'data/houses.json').read_text()):
        if f['id'].rsplit('_', 1)[0] not in REAR: continue
        a, b = np.array(f['a']), np.array(f['b']); d = (b - a) / np.hypot(*(b - a)); back = np.array([-d[1], d[0]]) * .25
        for y, w, h, kind, *_ in f['shops']:
            if kind != 'shutter': continue
            p, q = (a + d * (y + e * (w / 2 + .05)) + back for e in (-1, 1)); lo, hi = min(f['z']) - .2, f['base'] + h + .05
            P += [[(*p, lo), (*q, lo), (*q, hi)], [(*p, lo), (*q, hi), (*p, hi)]]
    P = np.array(P); N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True); assert (N[:, 0] < -.9).all(), 'the plates look at the street'
    I.append(dict(name='shutter_backs_dark', mat='dark', P=P, N=np.repeat(N[:, None], 3, 1), uv=P[..., 1:], light=None, tint=None)); print(len(P) // 2, 'shutters backed')
    save(HERE / 'hall.glb', I, LOOK)
