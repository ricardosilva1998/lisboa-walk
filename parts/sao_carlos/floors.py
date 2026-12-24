# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground straight to GLB, no Blender: roads, pavements, the Largo, stairs, garden walls, tram rails -> floor.glb (what one sees and walks on), walk.json (walls, posts, open borders), cache/plan.json.
uv run -q --with numpy --with scipy --with 'shapely>=2.1' --with triangle --with pillow --with mapbox_earcut python parts/sao_carlos/floors.py
Materials sc_floor_<kind> carry the walking. Stairs: the steps one sees are sc_stair; under them lies the ramp sc_floor_steps, which near.js hides (no step over 10 cm for the walker)."""
import json, math, sys
import numpy as np, shapely, shapely.ops
from shapely import LineString, MultiPoint, Point, Polygon, box, union_all
import field as V
from field import Z, OUT, HERE, only, polys, line, street, road, houses
sys.path[:0] = [str(HERE.parent/'restauradores'), str(HERE.parent/'buildings')]
import dry                                                   # noqa: E402,F401  stands in for Blender's modules
from glb import save                                         # noqa: E402
R = HERE.parent; T1, T2, T3, TA = R/'restauradores/tex', R/'buildings/tex', R/'calcada_square/tex', R/'avenida/tex'
LOOK = {'sc_floor_calcada': dict(c=T1/'field_c.webp', n=T3/'field_normal.webp', rough=.85), 'sc_floor_sett': dict(c=T1/'sett_c.webp', n=T1/'sett_n.webp', rough=.8, col=(.62, .60, .56)), 'sc_floor_asphalt': dict(c=TA/'asphalt_c.webp', n=TA/'asphalt_n.webp', rough=.9),
        'sc_floor_kerb': dict(c=T1/'dressed_c.webp', n=T1/'dressed_n.webp', rough=.8, col=(.78, .76, .71)), 'sc_floor_slab': dict(c=T1/'dressed_c.webp', n=T1/'dressed_n.webp', rough=.8, col=(.23, .278, .345)), 'sc_floor_band': dict(c=T1/'dressed_c.webp', n=T1/'dressed_n.webp', rough=.8, col=(.90, .85, .78)), 'sc_floor_grass': dict(col=(.10, .14, .045), rough=1.), 'sc_floor_steps': dict(col=(.5, .5, .5), rough=.9),
        'sc_stair': dict(c=T1/'dressed_c.webp', n=T1/'dressed_n.webp', rough=.8, col=(.74, .71, .66)), 'sc_stair_calcada': dict(c=T1/'field_c.webp', n=T3/'field_normal.webp', rough=.85), 'sc_yard': dict(c=T1/'sett_c.webp', rough=.9, col=(.7, .68, .62)), 'sc_green': dict(col=(.085, .12, .04), rough=1.), 'sc_plaster': dict(c=T2/'plaster_c.webp', n=T2/'plaster_n.webp', rough=.9), 'sc_stone': dict(c=T1/'block_c.webp', n=T1/'block_n.webp', rough=.85), 'sc_cope': dict(c=T1/'dressed_c.webp', n=T1/'dressed_n.webp', rough=.8, col=(.80, .78, .73)),
        'sc_steel': dict(col=(.15, .145, .14), rough=.5, metal=.5), 'sc_groove': dict(col=(.012, .012, .012), rough=.9), 'sc_iron': dict(col=(.02, .022, .02), rough=.5), 'sc_rail': dict(col=(.012, .075, .06), rough=.5)}
SIZE = {'sc_floor_calcada': 3., 'sc_floor_sett': (7.5, 3.75), 'sc_floor_asphalt': 4., 'sc_floor_kerb': 2., 'sc_floor_slab': 2., 'sc_floor_band': 2., 'sc_stair': 2., 'sc_stair_calcada': 3., 'sc_yard': (7.5, 3.75), 'sc_plaster': 3., 'sc_stone': 3., 'sc_cope': 2.}
KERB = .08; LARGO = Polygon(next(a['rings'][0] for a in V.MAP['areas'] if a['id'] == 'r15354117')).buffer(.05); OPEN = V.open_
LANE = Polygon([(-391.3, -352.1), (-387.5, -345.3), (-362., -353.1), (-364.4, -357.4), (-368.9, -358.7)]).intersection(shapely.ops.substring(line(146784836), 6.4, 29.4).buffer(9, cap_style='flat'))      # Travessa dos Teatros: between the house corners, neither tram street nor its footway
STAIRS = [('Travessa dos Teatros', line(146784836), 28, LANE.intersection(OPEN)), ('Largo', line(309423399), 24, V.STAIR_LARGO.intersection(line(309423399).buffer(4, cap_style='flat'))),
          ('Calçada Nova', LineString([(-199.27, -360.8), (-195.9, -361.09), (-191.9, -361.42)]), 9, line(23658593).buffer(5).intersection(OPEN).intersection(box(-196.2, -370, -190, -350)))]
STAIRS = [(n, l, c, max(polys(a), key=lambda g: g.area)) for n, l, c, a in STAIRS]; FLIGHT = union_all([a for *_, a in STAIRS])
def cuts(l, count, area):      # the flight cut across the way into `count` treads
    k = l.intersection(area.buffer(.4)); k = l if k.geom_type != 'LineString' else k; s = np.linspace(l.project(Point(k.coords[0])), l.project(Point(k.coords[-1])), count + 1); out = []
    for a, b in zip(s, s[1:]):
        p, q = (np.array(l.interpolate(v).coords[0]) for v in (a, b)); u = (q - p)/np.hypot(*(q - p)); n = np.array([-u[1], u[0]]); g = Polygon([p + 9*n - (.5*u if a == s[0] else 0), q + 9*n + (.5*u if b == s[-1] else 0), q - 9*n + (.5*u if b == s[-1] else 0), p - 9*n - (.5*u if a == s[0] else 0)]).intersection(area)
        if g.area > .03: out.append((only(g), (p + q)/2))
    return out
def net(area, u=(1, 0), gap=3.2, wide=.38):      # Largo: pale bands in a slanted net between grey slabs (photos 285, 299)
    x, y = area.centroid.coords[0]; a = np.arctan2(u[1], u[0]); L = []
    for t in (a + np.pi/4, a - np.pi/4):
        d, n = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        for k in np.arange(-9, 10)*gap: c = np.array([x, y]) + n*k; L.append(LineString([c - 40*d, c + 40*d]).buffer(wide/2, cap_style='flat'))
    return only(union_all(L).union(area.boundary.buffer(.55)).intersection(area))
def tread(name, l, g, p):      # Travessa dos Teatros: small paving with a stone edge on the lower side; elsewhere all stone
    if name != STAIRS[0][0]: return [('stair', g, 'sc_stair', 0., p)]
    s = l.project(Point(p)); u = np.array(l.interpolate(s + .5).coords[0]) - np.array(l.interpolate(s - .5).coords[0]); low = max((np.array(q) - p)@u for q in g.exterior.coords); n_ = np.array([-u[1], u[0]]); a = p + u*(low - .3); edge = g.intersection(Polygon([a + 9*n_, a - 9*n_, a - 9*n_ + 2*u, a + 9*n_ + 2*u]))
    return [('stair', only(edge), 'sc_stair', 0., p), ('stair', only(g.difference(edge)), 'sc_stair_calcada', 0., p)]
def zones(light=False):
    """[(name, polygon, material, raise, level of a tread or None)], first wins."""
    clean = lambda g, r=.25: only(g.buffer(-r, quad_segs=2).buffer(r, quad_segs=2).simplify(.03)); z = []
    for n, l, c, a in STAIRS: z += [('stair', a, 'sc_floor_steps', 0., None)] if light else [q for g, p in cuts(l, c, a) for q in tread(n, l, g, p)]
    hard = clean(union_all([road.buffer(.15).buffer(-.15)]).intersection(street).difference(LARGO).difference(FLIGHT)); walk = only(street.difference(hard).difference(V.ISLAND).difference(LARGO)); tarmac = only(V.kinds('asphalt').union(line(460588087).buffer(9)).union(line(480306591).buffer(9)).intersection(hard)); sett = box(-262, -590, -196, -430).union(box(-262, -600, -120, -490))
    if light: return [q for q in [*z, ('slab', LARGO.intersection(street), 'sc_floor_slab', 0., None), ('island', V.ISLAND, 'sc_floor_grass', .05, None), ('sett', only(hard.intersection(sett)), 'sc_floor_sett', 0., None), ('asphalt', only(hard), 'sc_floor_asphalt', 0., None), ('walk', walk, 'sc_floor_calcada', KERB, None), ('street', street, 'sc_floor_calcada', 0., None), ('garden', only(V.YARD.intersection(box(-460, -416, -374, -312))), 'sc_green', 0., None), ('yard', only(V.open_), 'sc_yard', 0., None)] if q[1].area > .02]
    z += [('band', net(LARGO.intersection(street), (30.8, -6.3)), 'sc_floor_band', 0., None), ('slab', LARGO.intersection(street), 'sc_floor_slab', 0., None), ('island', only(V.ISLAND.buffer(-.02)), 'sc_floor_grass', .05, None)]
    z += [('sett', only(hard.intersection(sett)), 'sc_floor_sett', 0., None), ('asphalt', only(hard), 'sc_floor_asphalt', 0., None), ('kerb', only(hard.buffer(.17, join_style='mitre').difference(hard).intersection(walk)), 'sc_floor_kerb', KERB, None), ('walk', walk, 'sc_floor_calcada', KERB, None), ('street', street, 'sc_floor_calcada', 0., None)]
    grass = only(V.YARD.intersection(box(-460, -416, -374, -312))); z += [('garden', grass, 'sc_green', 0., None), ('yard', only(V.open_), 'sc_yard', 0., None)]
    return [q for q in z if not q[1].is_empty and q[1].area > .02]
EDGE = OUT.exterior; NOKERB = union_all([FLIGHT, LARGO])
def lift(p, up):      # the kerb runs out at our border (the neighbour's kerb is not ours to know), at the stairs and at the Largo
    if not up: return np.zeros(len(p))
    q = shapely.points(p); return up*np.clip(np.minimum(shapely.distance(OPENING, q)/3, shapely.distance(NOKERB, q)/1.5), 0, 1)
def gates():
    """Where one walks over our border: pieces of the street's edge on our outline with no house behind. The other side lies on the left from a to b."""
    streets = MultiPoint([b['at'] for b in json.loads((HERE/'data/borders.json').read_text())])      # a border without a street is a wall
    others = only(union_all([g for k, g in V.HOUSE.items() if k not in V.MINE and g.distance(OUT) < 5])).buffer(1.); e = shapely.line_merge(EDGE.intersection(street.buffer(.12)).difference(others)); out = []
    for l in shapely.get_parts(e):
        c = np.array(l.coords)
        if l.length < 1.2 or l.distance(streets) > 2: continue
        m = l.interpolate(.5, normalized=True); d = c[-1] - c[0]; n = np.array([-d[1], d[0]])/max(np.hypot(*d), 1e-6); c = c if not street.buffer(.3).contains(Point(m.x + n[0]*.8, m.y + n[1]*.8)) else c[::-1]; out.append(c)
    return out
GATES = gates(); OPENING = union_all([LineString(c) for c in GATES])
def mesh(Z_, grid=2., step=2.5, rough=.02):
    import triangle
    whole = only(union_all([q[1] for q in Z_])); lines = shapely.segmentize(union_all([whole.boundary, *[q[1].boundary for q in Z_], V.CUT.intersection(whole)]).simplify(rough), step); lines = union_all(shapely.get_parts(lines), grid_size=.01); c, i = shapely.get_coordinates(shapely.get_parts(lines), return_index=True); s = np.stack([c[:-1], c[1:]], 1)[i[1:] == i[:-1]]
    v, I = np.unique(np.round(s.reshape(-1, 2), 3), axis=0, return_inverse=True); I = I.reshape(-1, 2); I = np.unique(np.sort(I[I[:, 0] != I[:, 1]], 1), axis=0); x0, y0, x1, y1 = whole.bounds; g = np.stack(np.meshgrid(np.arange(x0, x1, grid), np.arange(y0, y1, grid)), -1).reshape(-1, 2); g = g[shapely.contains_xy(whole, *g.T)]; g = g[shapely.distance(lines, shapely.points(g)) > .5]
    r = triangle.triangulate(dict(vertices=np.r_[v, g], segments=I), 'pQ'); v, f = r['vertices'], r['triangles']; e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; a = e1[:, 0]*e2[:, 1] - e1[:, 1]*e2[:, 0]; f = np.where((a < 0)[:, None], f[:, ::-1], f)[np.abs(a) > 2e-5]; m = v[f].mean(1); k = np.full(len(f), -1)
    for j in range(len(Z_) - 1, -1, -1): k[shapely.contains_xy(Z_[j][1].buffer(.004), *m.T)] = j
    f, m, k = f[k >= 0], m[k >= 0], k[k >= 0]; p = v[f]; z = Z(p.reshape(-1, 2), np.repeat(m, 3, 0)).reshape(-1, 3)
    key = np.repeat(np.arange(0), 0); beside = shapely.contains_xy(V.BESIDE, *v.T); by = {}      # beside a wall: corners of one side meet at one height
    for t, i_ in zip(*np.nonzero(beside[f])): by.setdefault(f[t, i_], []).append((t, i_))
    for l in by.values():
        h = np.array([z[q] for q in l]); o = np.argsort(h); group = np.cumsum(np.r_[0, np.diff(h[o]) > .35])
        for u in range(group[-1] + 1): w = o[group == u]; [z.__setitem__(l[q], h[w].mean()) for q in w]
    for j, (n, _, _, up, tread) in enumerate(Z_):
        t = k == j
        if tread is not None: z[t] = Z(np.array([tread]))[0]
        elif up: z[t] += lift(p[t].reshape(-1, 2), up).reshape(-1, 3)
    P = np.concatenate([p, z[..., None]], -1); mats = np.array([q[2] for q in Z_], object)[k]; edge = {}; W, H = [], []
    for t, tri in enumerate(f):
        for a in range(3): edge[(tri[a], tri[(a + 1) % 3])] = (t, a)
    for (a, b), (t, i_) in edge.items():                     # upright faces, seen from the lower side
        o = edge.get((b, a))
        if o is None: continue
        ha, hb, la, lb = z[t][i_], z[t][(i_ + 1) % 3], z[o[0]][(o[1] + 1) % 3], z[o[0]][o[1]]
        if ha - la + hb - lb > .008: q = [[*v[a], max(ha, la)], [*v[a], la], [*v[b], lb], [*v[b], max(hb, lb)]]; (H if max(ha - la, hb - lb) > .6 else W).append(q)
    return P, mats, k, W, H
def smooth(p, n):      # the slope looks round, edges stay
    key = np.round(p.reshape(-1, 3), 3); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); N = np.repeat(n, 3, 0); s = np.zeros((inv.max() + 1, 3)); np.add.at(s, inv, N); s = s[inv]; s /= np.linalg.norm(s, axis=1)[:, None]; return np.where(((s*N).sum(1) > .985)[:, None], s, N).reshape(-1, 3, 3)
def flat(name, mat, p, n=None, tint=None):
    p = np.asarray(p, float); 
    if n is None: g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); L = np.linalg.norm(g, axis=1); ok = L > 1e-7; p = p[ok]; n = np.repeat((g[ok]/L[ok][:, None])[:, None], 3, 1); tint = tint if tint is None else np.asarray(tint)[ok]
    a = np.abs(n[:, 0]); s = SIZE.get(mat, 1.); up = a[:, 2:3] > .6; along = np.where(up, p[..., 0], np.where((a[:, 0] > a[:, 1])[:, None], p[..., 1], p[..., 0])); return dict(name=name, mat=mat, P=p, N=n, uv=np.stack([along, np.where(up, p[..., 1], p[..., 2])], -1)/s, tint=None if tint is None else np.repeat(np.asarray(tint, float)[:, None], 3, 1))
class Pile:
    """Quads by material, collected and turned into GLB items."""
    def __init__(s): s.q = {}
    def quad(s, a, b, c, d, mat, tint=(1, 1, 1)): s.q.setdefault(mat, []).extend([((a, b, c), tint), ((a, c, d), tint)])
    def tri(s, a, b, c, mat, tint=(1, 1, 1)): s.q.setdefault(mat, []).append(((a, b, c), tint))
    def box(s, a, b, t0, t1, za, zb, mat, tint=(1, 1, 1)):      # a wall from a to b, from t0 to t1 metres left of the line, za = (foot, top) at a, zb at b
        a, b = np.array(a, float), np.array(b, float); u = (b - a)/max(np.hypot(*(b - a)), 1e-9); n = np.array([-u[1], u[0]]); c = [(a + n*t0, za), (b + n*t0, zb), (b + n*t1, zb), (a + n*t1, za)]; lo, hi = [(*p, z[0]) for p, z in c], [(*p, z[1]) for p, z in c]
        for i in range(4): j = (i + 1) % 4; s.quad(lo[i], lo[j], hi[j], hi[i], mat, tint)
        s.quad(*hi, mat, tint)
        if mat == 'sc_cope': s.quad(*lo[::-1], mat, tint)      # it juts out: without an underside one sees the sky through it
    def items(s, name): return [flat(f'{name}_{m[3:]}', m, [q for q, _ in l], None, [t for _, t in l]) for m, l in s.q.items()]
def ribbon(pile, l, t0, t1, up, mat, step=.6, Z=Z):
    n = max(1, round(l.length/step)); s = np.linspace(0, l.length, n + 1); c = np.array([l.interpolate(v).coords[0] for v in s]); d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None]; w = np.stack([-d[:, 1], d[:, 0]], 1); a, b = c + w*t0, c + w*t1; za, zb = Z(a) + up, Z(b) + up
    for i in range(n): pile.quad((*a[i], za[i]), (*a[i + 1], za[i + 1]), (*b[i + 1], zb[i + 1]), (*b[i], zb[i]), mat)
CREAM, OLD = (.93, .86, .70), (.80, .77, .70)
def walls(pile):
    """Garden and yard walls (plaster, 2.6 m), the parapet over the Calçada, the sill for the Largo's railing. -> lines [a, b, foot, top] that stop the walker on both sides"""
    stop = []; low = V.HIGH[2]
    for l in shapely.get_parts(shapely.line_merge(V.CUT.difference(union_all(V.HIGH).buffer(.4)))):
        if l.length < .8: continue
        q = np.array(l.simplify(.03).coords)      # CUT ends .3 m before a house: the wall runs on into it
        for e in (0, -1):
            h = union_all(list(V.HOUSE.values())); p = Point(q[e])
            if .01 < h.distance(p) < .5: t = np.array(shapely.shortest_line(p, h).coords); t = t[1] + (t[1] - t[0])/np.hypot(*(t[1] - t[0]))*.06; q = np.vstack([t, q]) if e == 0 else np.vstack([q, t])
        l = LineString(q)
        h = 1.15 if l.distance(Point(-229.5, -508)) < 8 else 3. ; c = np.array(shapely.segmentize(l, 3.).coords); g = np.nanmax([Z(c + o) for o in ((.6, 0), (-.6, 0), (0, .6), (0, -.6))], 0); f = np.nanmin([Z(c + o) for o in ((.6, 0), (-.6, 0), (0, .6), (0, -.6))], 0)
        for i in range(len(c) - 1): pile.box(c[i], c[i + 1], -.16, .16, (f[i] - .4, g[i] + h), (f[i + 1] - .4, g[i + 1] + h), 'sc_plaster', CREAM); pile.box(c[i], c[i + 1], -.21, .21, (g[i] + h, g[i] + h + .1), (g[i + 1] + h, g[i + 1] + h + .1), 'sc_cope'); stop.append([c[i], c[i + 1], f[i:i + 2].min() - 1, g[i:i + 2].max() + h])
    for k, l in enumerate(V.HIGH):
        c = np.array(shapely.segmentize(l, 2.).coords); d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); zl, zr = Z(c + n*.05, c + n), Z(c - n*.05, c - n); hi, lo = np.maximum(zl, zr), np.minimum(zl, zr)
        for i in range(len(c) - 1):
            top = .22 if k < 2 else .95; pile.box(c[i], c[i + 1], -.17, .17, (lo[i] - .3, hi[i] + top), (lo[i + 1] - .3, hi[i + 1] + top), 'sc_stone' if k < 2 else 'sc_plaster', OLD if k == 2 else (1, 1, 1)); pile.box(c[i], c[i + 1], -.22, .22, (hi[i] + top, hi[i] + top + .1), (hi[i + 1] + top, hi[i + 1] + top + .1), 'sc_cope'); stop.append([c[i], c[i + 1], lo[i:i + 2].min() - 1, hi[i:i + 2].max() + 1.2])
            if k < 2:      # plain green railing till the specialists' cast-iron one comes (photos 212, 285)
                a, b = (np.array([*c[j], hi[j] + top + .1]) for j in (i, i + 1)); L = np.hypot(*(b - a)[:2]); m = max(2, round(L/.14)); pile.box(c[i], c[i + 1], -.025, .025, (a[2] + .86, a[2] + .92), (b[2] + .86, b[2] + .92), 'sc_rail'); pile.box(c[i], c[i + 1], -.02, .02, (a[2] + .06, a[2] + .10), (b[2] + .06, b[2] + .10), 'sc_rail')
                for t in np.linspace(0, 1, m, endpoint=False): q = a + (b - a)*t; e = (b - a)[:2]/L*.012; pile.box(q[:2] - e, q[:2] + e, -.012, .012, (q[2], q[2] + .88), (q[2], q[2] + .88), 'sc_rail')
    return stop
def rounded(l, step=.5):      # the map's line has a corner every 5 to 10 m, a rail has none: a spline through its points
    from scipy.interpolate import CubicSpline
    c = np.array(l.simplify(.03).coords); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T)**.5)]; return l if len(c) < 3 else LineString(CubicSpline(s, c)(np.linspace(0, s[-1], max(3, round(l.length/step)))))
def surface(P):      # height of the ground as drawn: a rail over the field Z sinks where the triangles cut a hollow
    T = shapely.polygons(P[..., :2]); tree = shapely.STRtree(T)
    def z(p):
        p = np.asarray(p, float).reshape(-1, 2); out = Z(p); i, t = tree.query(shapely.points(p), predicate='intersects'); a, b, c = P[t, 0], P[t, 1], P[t, 2]; n = np.cross(b - a, c - a); ok = n[:, 2] > 1e-6; i, a, n = i[ok], a[ok], n[ok]; h = np.full(len(p), -np.inf); np.maximum.at(h, i, a[:, 2] - ((p[i] - a[:, :2])*n[:, :2]).sum(1)/n[:, 2]); return np.where(np.isfinite(h), h, out)
    return z
def tracks(pile, P):
    ways = [rounded(l) for l in shapely.get_parts(shapely.line_merge(union_all([LineString(w['line']) for w in V.MAP['ways'] if w['tags'].get('railway') == 'tram'])))]; total = 0; top = surface(P)
    for w in ways:
        for l in shapely.get_parts(shapely.line_merge(w.intersection(street))):
            if l.geom_type != 'LineString' or l.length < 1: continue
            total += l.length
            for g in (-.45, .45): s = np.sign(g); ribbon(pile, l, *sorted((g - .035, g + .035)), .012, 'sc_steel', Z=top); ribbon(pile, l, *sorted((g - s*.035, g - s*.085)), .009, 'sc_groove', Z=top)
    return total
def stops(extra):
    """What stops the walker: the street's edge except the open borders, walls with two sides. Free side on the left from a to b."""
    out = []; clear = OPENING.buffer(.25).union(Point(-378.2, -294.82).buffer(.5));      # the pavement between the open border and Chiado's house front, where the yard wall stood until 11.1
    inside = shapely.orient_polygons(only(street.buffer(.01)))
    for ring in [r for g in polys(inside) for r in (g.exterior, *g.interiors)]:
        c = np.array(ring.simplify(.02).coords)
        for a, b in zip(c, c[1:]):
            for l in shapely.get_parts(LineString([a, b]).difference(clear)):
                if l.length > .05: q = np.array(l.coords); z = Z(q); out.append([*q[0], *q[1], np.nanmin(z) - 2, np.nanmax(z) + 6])
    for a, b, z0, z1 in extra: out += [[*a, *b, z0, z1], [*b, *a, z0, z1]]
    for k, h in V.HOUSE.items():      # houses on our line: the front towards the neighbour's street stops too, the city's house with its own wall is hidden there (Ground, 24 December)
        if not V.OUT.contains(h.representative_point()): continue
        c = np.array(shapely.orient_polygons(h).exterior.coords); beside = shapely.union_all([o for q, o in V.HOUSE.items() if q != k and o.distance(h) < 1]).buffer(.3)
        for a, b in zip(c[1:], c):
            if math.dist(a, b) > .05: out += [[*np.array(l.coords)[0], *np.array(l.coords)[-1], -12, 45] for l in shapely.get_parts(LineString([a, b]).difference(V.OUT.buffer(-1.)).difference(beside).difference(clear)) if l.length > .3]
    return out
if __name__ == '__main__':
    ZO = zones(); P, mats, k, W, H = mesh(ZO); assert np.isfinite(P).all(), 'a corner of the ground has no height'; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; sm = smooth(P, n); items = [flat('floor_' + m[3:], m, P[mats == m], sm[mats == m]) for m in sorted(set(mats))]
    flat_area = np.abs((P[:, 1, 0] - P[:, 0, 0])*(P[:, 2, 1] - P[:, 0, 1]) - (P[:, 1, 1] - P[:, 0, 1])*(P[:, 2, 0] - P[:, 0, 0])).sum()/2; assert abs(flat_area - V.open_.area) < 3, ('the ground has a hole or lies double', flat_area, V.open_.area)
    for name, q, mat in (('risers', W, 'sc_stair'), ('steep', H, 'sc_stone')):
        if q: items.append(flat('floor_' + name, mat, np.array(q)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3)))
    P2, m2, _, W2, H2 = mesh(zones(True), 6., 8., .12); assert np.isfinite(P2).all(); far = [flat('floor_' + m[3:], m, P2[m2 == m]) for m in sorted(set(m2))] + [flat('floor_steep', 'sc_stone', np.array(W2 + H2)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3))]; thin = Pile(); walls(thin); far += [i for i in thin.items('things') if i['mat'] != 'sc_rail']      # the light version: no kerbs, no steps, no relief
    save(HERE/'floor_light.glb', far, {m: {a: b for a, b in v.items() if a != 'n'} for m, v in LOOK.items() if m in {i['mat'] for i in far}})
    pile = Pile()
    for name, l, c, a in STAIRS:      # the ramp the walker feels
        g = cuts(l, max(4, c//2), a)
        for q, _ in g:
            t = shapely.constrained_delaunay_triangles(q)
            for tri in shapely.get_parts(t): p = np.array(tri.exterior.coords[:3]); p = p if shapely.is_ccw(tri.exterior) else p[::-1]; h = Z(np.array([l.interpolate(l.project(Point(e))).coords[0] for e in p])); pile.tri(*[(*e, v) for e, v in zip(p, h)], 'sc_floor_steps')
    extra = walls(pile); rails = tracks(pile, P); items += pile.items('things'); save(HERE/'floor.glb', items, {m: v for m, v in LOOK.items() if m in {i['mat'] for i in items}})
    rnd = lambda q: [[round(float(v), 2) for v in r] for r in q]; opened = [[*a, *b] for c in GATES for a, b in zip(c, c[1:]) if np.hypot(*(b - a)) > .3]; S = stops(extra)
    (HERE/'walk.json').write_text(json.dumps(dict(walls=rnd(S), posts=[], open=rnd(opened)))); np.savez_compressed(HERE/'cache/net.npz', P=P, mats=mats.astype(str)); print(len(P), 'triangles of ground,', len(S), 'walls,', len(GATES), 'open borders', [(np.round(c.mean(0)).tolist(), round(LineString(c).length, 1)) for c in GATES], f'{rails:.0f} m of track, tallest upright', round(max([q[0][2] - q[1][2] for q in H] or [0]), 1))
