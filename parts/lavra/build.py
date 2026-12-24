# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground, tracks, walls, posts, trees of the Largo and the Lavra lane, straight to GLB without Blender (parts/restauradores/glb.py). Houses: fronts.py.
uv run -q --with numpy --with shapely --with triangle --with pillow --with mapbox_earcut python parts/lavra/build.py -> floor_light.glb, floor.glb, things.glb, trees.glb, walk.json, place.json
The light floor is smooth and carries the walking; the full floor shows the real steps, at most 9 cm above or below it."""
import json, sys
import numpy as np, shapely
from shapely import LineString, Polygon, unary_union
import lav as V
sys.path[:0] = [str(V.HERE.parent / 'restauradores'), str(V.HERE.parent / 'buildings')]
import dry                                                   # noqa: E402,F401  stands in for Blender's modules
from glb import save, borrow                                 # noqa: E402
from mesh import Mesh, box, tube, lathe                      # noqa: E402
R = V.HERE.parent; T1, T2, T3, TA = R / 'restauradores/tex', R / 'buildings/tex', R / 'calcada_square/tex', R / 'avenida/tex'
LOOK = {'lv_field': dict(c=T1 / 'field_c.webp', n=T3 / 'field_normal.webp', rough=.85), 'lv_sett': dict(c=R / 'ground/tex/worn_c.webp', n=R / 'ground/tex/worn_n.webp', rough=.95, col=(.80, .78, .75)), 'lv_sett_rail': dict(c=R / 'ground/tex/worn_c.webp', n=R / 'ground/tex/worn_n.webp', rough=.95, col=(.38, .355, .335)), 'lv_road': dict(c=TA / 'asphalt_c.webp', n=TA / 'asphalt_n.webp', rough=.9), 'lv_kerb': dict(c=T1 / 'dressed_c.webp', n=T1 / 'dressed_n.webp', rough=.8, col=(.72, .70, .66)),
        'lv_stop': dict(c=T2 / 'plaster_c.webp', n=T2 / 'plaster_n.webp', rough=.6), 'lv_plaster': dict(c=T2 / 'plaster_c.webp', n=T2 / 'plaster_n.webp', rough=.9), 'lv_stone': dict(c=T1 / 'block_c.webp', n=T1 / 'block_n.webp', rough=.85), 'lv_iron': dict(col=(.03, .085, .055), rough=.5), 'lv_black': dict(col=(.02, .02, .022), rough=.55), 'lv_cover': dict(col=(.13, .125, .12), rough=.95), 'lv_steel': dict(col=(.10, .082, .068), rough=.95), 'lv_worn': dict(col=(.22, .21, .195), rough=.85), 'lv_dark': dict(col=(.006, .006, .006), rough=.95), 'lv_globe': dict(col=(.72, .43, .13), rough=.3), 'lv_grey': dict(col=(.30, .31, .31), rough=.6), 'lv_door': dict(col=(.10, .045, .025), rough=.55), 'lv_soil': dict(col=(.07, .085, .035), rough=1.)}
LOOK['lv_field_old'] = {**LOOK['lv_field'], 'rough': .95, 'col': (0.528, 0.509, 0.475)}; LOOK['lv_kerb_old'] = {**LOOK['lv_kerb'], 'rough': .9, 'col': (0.325, 0.364, 0.446)}      # footway steps of the lane (photos 871, 875, 913): grey, trodden
LOOK['lv_cope'] = LOOK['lv_kerb']      # stone on walls: another name, so that nobody can walk on it
SIZE = {'lv_cope': 2., 'lv_field': 3., 'lv_sett': 3., 'lv_sett_rail': 3., 'lv_road': 4., 'lv_kerb': 2., 'lv_field_old': 3., 'lv_kerb_old': 2., 'lv_plaster': 3., 'lv_stop': 3., 'lv_stone': 3.}
KERB = .08; FOOT = dict(tread=1.35, keep=.5); STAIR = dict(tread=.70, keep=.25)      # keep: the part of the slope that stays in the tread (photos 911, 934)
FLOOR = Polygon(V.OUTLINE); EXIT = Polygon(V.EXIT); WHOLE = unary_union([FLOOR, EXIT.buffer(.01, join_style='mitre')]).buffer(-.01, join_style='mitre').buffer(.0001).simplify(.001)
P, Q = np.array(V.OUTLINE), np.roll(np.array(V.OUTLINE), -1, 0); SEAM = [k for k, (a, b) in enumerate(zip(P, Q)) if any({tuple(a), tuple(b)} == {tuple(np.round(p, 6)) for p in s} for s in V.SEAMS.values())]
def box2(x0, y0, x1, y1): return shapely.box(x0, y0, x1, y1)
def strips(way, zone, tread, s0, s1, nose=.17):
    """The zone cut across the way every `tread` metres: [(polygon, s middle, is the stone edge)]."""
    out = []; n = max(1, round((s1 - s0) / tread)); cut = np.linspace(s0, s1, n + 1)
    for a, b in zip(cut, cut[1:]):
        for p, q, stone in ((a, a + nose, 1), (a + nose, b, 0)):
            c = np.r_[way.at(np.array([p, p, p]), np.array([-9., 0., 9.])), way.at(np.array([q, q, q]), np.array([9., 0., -9.]))]; g = Polygon(c).buffer(0).intersection(zone)
            if g.area > .02: out.append((g, (a + b) / 2, stone))
    return out
def zones():
    """[(name, polygon, material, raise, way, s middle, keep)], first wins."""
    band = unary_union([LineString(w.p).buffer(1.02) for w in (V.TN, V.TS)] + [Polygon(np.r_[V.TN.p, V.TS.p[::-1]]).buffer(0)]); stair = Polygon([V.LANE_N[-1], *V.STAIR_W, *V.STAIR_E]).buffer(0).difference(band); lane = unary_union([Polygon(V.LANE_N[2:] + V.STAIR_E[-1:] + V.BEND_N + V.BEND_S + V.LANE_S[:8]).buffer(0)]).difference(unary_union([band, stair])); u = lambda s, k: V.LANE.at(np.array([s]), np.array([k]))[0]
    north = lane.intersection(Polygon(np.r_[V.LANE.p, V.LANE.at(np.linspace(V.LANE.L, 0, 200), np.full(200, 12.))]).buffer(0)); south = lane.difference(north); low = south.intersection(box2(-61.5, 470, -8, 500)); z = []
    for g, s, st in strips(V.LANE, north.intersection(box2(-61.5, 480, 97, 540)), FOOT['tread'], 1.2, V.LANE.L - 6): z.append(('step', g, 'lv_kerb_old' if st else 'lv_field_old', .09, V.LANE, s, FOOT['keep']))
    for g, s, st in strips(V.LANE, low, FOOT['tread'], 1.2, 56): z.append(('step', g, 'lv_kerb_old' if st else 'lv_field_old', .09, V.LANE, s, FOOT['keep']))
    z.insert(0, ('edge', unary_union([q[1] for q in z]).intersection(band.buffer(.20)), 'lv_kerb_old', .13, None, 0, 1))      # sloping kerb between rails and steps, only on the steps: the light floor stays as it is
    for g, s, st in strips(V.STAIRS, stair, STAIR['tread'], 0, V.STAIRS.L, .14): z.append(('stair', g, 'lv_kerb_old' if st else 'lv_sett', 0., V.STAIRS, s, STAIR['keep']))
    n = 13; e = np.linspace(*V.EXIT_STEPS, n + 1); up = V.Way([V.at_exit(q, 0) for q in np.linspace(-1, 9, 60)])
    for a, b in zip(e, e[1:]): z.append(('exit', Polygon([V.at_exit(a, 2), V.at_exit(b, 2), V.at_exit(b, -2), V.at_exit(a, -2)]).intersection(EXIT), 'lv_kerb', 0., up, (a + b) / 2 + 1, 0.))
    z += [('exit', EXIT, 'lv_field', 0., None, 0, 1), ('band', band.intersection(FLOOR), 'lv_sett_rail', 0., None, 0, 1), ('lane', lane, 'lv_sett', 0., None, 0, 1), ('stair', stair, 'lv_sett', 0., None, 0, 1)]
    # the Largo: a road through it from the avenue and from Rua de Sao Jose; the street south of it is for walking only (one paving with Sao Domingos)
    big = FLOOR.difference(unary_union([lane, band, stair])).intersection(box2(-150, 466, -61.6, 531)); walls = unary_union([LineString([a, b]) for k, (a, b) in enumerate(zip(P, Q)) if k not in SEAM and k != 71]); road = big.difference(walls.buffer(2.2)).buffer(-1.6).buffer(1.6).difference(LineString([(-70, 466), (-56, 466)]).buffer(6)); road = road.difference(unary_union([shapely.Point(t).buffer(2.) for t, *_ in TREES])).buffer(-.8).buffer(.8)
    flush = unary_union([LineString([(-62.9, 494.6), (-62, 489)]).buffer(2.6), *[LineString(V.SEAMS[k]).buffer(3.5) for k in ('Avenida', 'Rua de Sao Jose')], LineString([(-70, 466), (-56, 466)]).buffer(6)])
    z += [('road', road, 'lv_road', 0., None, 0, 1), ('kerb', road.buffer(.22).intersection(big).difference(flush), 'lv_kerb', KERB, None, 0, 1), ('pave', big.difference(flush), 'lv_field', KERB, None, 0, 1), ('street', FLOOR, 'lv_field', 0., None, 0, 1)]
    return [q for q in z if not q[1].is_empty]
TREES = [((-77., 494.3), 0, 1.), ((-88., 494.6), 1, .95), ((-99.5, 494.7), 2, 1.05), ((-111., 494.2), 0, .9), ((-82., 483.), 1, .9), ((-95.5, 481.), 2, 1.), ((-108.5, 478.9), 0, .95)]      # the laser sees crowns over the whole Largo; the trunks are ours, by photo 894
def ground(Z, light):
    """One triangle net over everything, cut at every zone's edge; where two sides differ in height an upright face goes in."""
    import triangle
    Z = [q for q in Z if q[0] not in ('step', 'stair', 'exit') or q[4] is None] if light else Z; grid = 2.5 if light else 1.
    if light: Z = [('walk', unary_union([q[1] for q in ZONES if q[0] == 'step']), 'lv_field', .045, None, 0, 1)] + Z
    lines = shapely.segmentize(shapely.set_precision(unary_union([WHOLE.boundary, *[q[1].boundary for q in Z]]).simplify(.03 if light else .008), .005), 3. if light else 1.); c, i = shapely.get_coordinates(shapely.get_parts(lines), return_index=True); S_ = np.stack([c[:-1], c[1:]], 1)[i[1:] == i[:-1]]; v, I = np.unique(np.round(S_.reshape(-1, 2), 3), axis=0, return_inverse=True); I = I.reshape(-1, 2); I = I[I[:, 0] != I[:, 1]]
    x0, y0, x1, y1 = WHOLE.bounds; G = np.stack(np.meshgrid(np.arange(x0, x1, grid), np.arange(y0, y1, grid)), -1).reshape(-1, 2); G = G[shapely.contains_xy(WHOLE.buffer(-.25), *G.T)]; G = G[shapely.distance(lines, shapely.points(G)) > .25]
    r = triangle.triangulate(dict(vertices=np.r_[v, G], segments=I), 'pQ'); v, f = r['vertices'], r['triangles']; m = v[f].mean(1); ok = shapely.contains_xy(WHOLE, *m.T); f, m = f[ok], m[ok]
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; a2 = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; f = np.where((a2 < 0)[:, None], f[:, ::-1], f)[np.abs(a2) > 1e-5]; m = v[f].mean(1); k = np.full(len(f), len(Z) - 1)
    for j in range(len(Z) - 1, -1, -1): k[shapely.contains_xy(Z[j][1], *m.T)] = j
    q = v[f]; ex = ~shapely.contains_xy(FLOOR, *m.T); base = np.where(ex[:, None], V.z_exit(q[..., 0], q[..., 1]), V.z(q[..., 0], q[..., 1])); z = base.copy()
    for j, (n, g, mat, up, way, s, keep) in enumerate(Z):
        t = k == j
        if way is None: z[t] += up; continue
        h = (lambda w: V.z_exit(*w.T)) if n == 'exit' else (lambda w: V.z(*w.T)); sp, _ = way.find(q[t][..., 0], q[t][..., 1]); z[t] += up - (1 - keep) * (h(way.at(sp.ravel())).reshape(sp.shape) - h(way.at(np.array([s])))[0])
    p = np.concatenate([q, z[..., None]], -1); nor = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); size = np.linalg.norm(nor, axis=1); nor /= size[:, None]; thin = size / np.max([np.hypot(*(q[:, i] - q[:, i - 1]).T) for i in range(3)], 0) < .08; c_ = q.mean(1); nor[thin] = (lambda g: g / np.linalg.norm(g, axis=1)[:, None])(np.stack([V.z(c_[:, 0] - .3, c_[:, 1]) - V.z(c_[:, 0] + .3, c_[:, 1]), V.z(c_[:, 0], c_[:, 1] - .3) - V.z(c_[:, 0], c_[:, 1] + .3), np.full(len(c_), .6)], 1))[thin]; nor[thin & ex] = [0, 0, 1]; bad = nor[:, 2] < .8; [print('steep', c.round(1), c2.round(2)) for c, c2 in zip(p[bad].mean(1)[:14], nor[bad, 2])]; assert not (bad & (nor[:, 2] < .6)).any()
    mats = np.array([q_[2] for q_ in Z], object)[k]; e = {}; W = []
    for t, tri in enumerate(f):
        for a in range(3): e[(tri[a], tri[(a + 1) % 3])] = (t, a)
    for (a, b), (t, i_) in e.items():                        # seen from the lower side
        o = e.get((b, a))
        if o is None: continue
        ha, hb, la, lb = z[t][i_], z[t][(i_ + 1) % 3], z[o[0]][(o[1] + 1) % 3], z[o[0]][o[1]]
        if ha - la + hb - lb > .008: W.append(([[*v[a], max(ha, la)], [*v[a], la], [*v[b], lb], [*v[b], max(hb, lb)]], mats[t]))
    items = []; sm = smooth(p, nor)
    for n in sorted(set(mats)):
        t = mats == n; items.append(flat('floor_' + n[3:], n, p[t], sm[t]))
    w = [x for x, _ in W]
    if w: w = np.array(w)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3, 3); g = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); L = np.linalg.norm(g, axis=1); w, g, L = w[L > 1e-6], g[L > 1e-6], L[L > 1e-6]; old = (w[..., 0].mean(1) > -62.5) & (w[..., 1].mean(1) > 480); gn = np.repeat((g / L[:, None])[:, None], 3, 1); items += [flat('floor_risers' + n, 'lv_kerb' + n, w[t], gn[t]) for n, t in (('', ~old), ('_old', old)) if t.any()]
    return items, p
def smooth(p, n):
    """Corner normals averaged over faces that differ by less than about 8 degrees: the slope looks round, edges stay."""
    key = np.round(p.reshape(-1, 3), 3); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); N = np.repeat(n, 3, 0); s = np.zeros((inv.max() + 1, 3)); np.add.at(s, inv, N); s = s[inv]; s /= np.linalg.norm(s, axis=1)[:, None]; return np.where(((s * N).sum(1) > .985)[:, None], s, N).reshape(-1, 3, 3)
def flat(name, mat, p, n, tint=None):
    a = np.abs(n[:, 0]); s = SIZE.get(mat, 1.); up = a[:, 2:3] > .6; q = np.stack([p[..., 1]*.971 - p[..., 0]*.239, -p[..., 0]*.971 - p[..., 1]*.239, p[..., 2]], -1) if mat.startswith('lv_sett') else p; side = np.where((a[:, 0] > a[:, 1])[:, None], p[..., 1], p[..., 0]); return dict(name=name, mat=mat, P=p, N=n, uv=np.stack([np.where(up, q[..., 0], side), np.where(up, q[..., 1], q[..., 2])], -1) / s, tint=tint)
class Bag(Mesh):
    """Mesh of parts/buildings plus walls: turned into GLB items by material."""
    def quad(s, q, mat, tint=(1, 1, 1)): s.add([tuple(map(float, c)) for c in q], [[0, 1, 2, 3]], mat, tint=tint)
    def items(s, name):
        out = {}
        for f, m, t in zip(s.f, s.m, s.t): out.setdefault(m, []).extend((s.v[f[0]], s.v[f[i]], s.v[f[i + 1]], t) for i in range(1, len(f) - 1))
        for m, l in out.items():
            p = np.array([x[:3] for x in l], float); g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); L = np.linalg.norm(g, axis=1); ok = L > 1e-9; t = np.array([x[3][:3] for x in l], float)[ok]; yield flat(f'{name}_{m[3:]}', m, p[ok], np.repeat((g[ok] / L[ok][:, None])[:, None], 3, 1), np.repeat(t[:, None], 3, 1))
CREAM, OLD, WARM = (.92, .84, .66), (.80, .76, .68), (.86, .70, .50)
# garden and retaining walls: piece of the outline -> height at both ends, colour, bushes on top (laser; photos 929, 939, 892)
WALLS = {22: (1.6, 1.6, OLD, 0), 31: (6.7, 6.6, WARM, 1), 32: (3.1, 3.1, OLD, 1), 38: (2.2, 2.2, OLD, 1), 47: (1.1, 1.1, CREAM, 0), 48: (1., 1., CREAM, 0), 49: (3.2, 3.6, CREAM, 1), 53: (3.6, 3.4, CREAM, 0), 55: (3.4, 3.8, CREAM, 0), 56: (1.1, 1.1, OLD, 0), 57: (1.1, 1.1, OLD, 1), 59: (8.2, 8.4, OLD, 1), 61: (7.2, 8., CREAM, 1), 62: (8.8, 9., CREAM, 1), 63: (9.4, 9.8, CREAM, 1), 64: (9.6, 8.4, CREAM, 0), 65: (8.4, 7., CREAM, 0), 67: (2.6, 3.4, OLD, 1), 69: (5.2, 4., OLD, 1), 76: (6.8, 7., OLD, 1)}
def things(net):
    """Tracks, wires, posts, lanterns, handrails, walls -> (near items, wall items, collision posts, bush spots)."""
    m, w, posts, bush = Bag(), Bag(), [], []; X = net[..., :2]; tree = shapely.STRtree(shapely.polygons(X))
    def top(p):
        p = np.asarray(p, float).reshape(-1, 2); out = np.full(len(p), -99.); i, t = tree.query(shapely.points(p), predicate='intersects'); a, b, c = X[t, 0], X[t, 1], X[t, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); r = p[i] - a; u = (r[:, 0] * (c[:, 1] - a[:, 1]) - r[:, 1] * (c[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * r[:, 1] - (b[:, 1] - a[:, 1]) * r[:, 0]) / d; z = net[t, :, 2]; np.maximum.at(out, i, z[:, 0] + u * (z[:, 1] - z[:, 0]) + v * (z[:, 2] - z[:, 0])); return np.where(out < -90, V.z(*p.T), out)
    def ribbon(way, u0, u1, mat, h, s0=0., s1=None, step=.6):
        s1 = way.L if s1 is None else s1; s = np.linspace(s0, s1, max(2, int((s1 - s0) / step) + 1)); a, b = (np.c_[way.at(s, np.full(len(s), u)), top(way.at(s, np.full(len(s), u))) + h] for u in (u0, u1)); [m.quad((a[i], a[i + 1], b[i + 1], b[i]), mat) for i in range(len(s) - 1)]
    for way, inner in ((V.TN, -1), (V.TS, 1)):
        ribbon(way, -.036, .036, 'lv_dark', .017); [ribbon(way, g - .022, g + .022, 'lv_steel', .019) for g in (-.06, .06)]
        for g in (-.45, .45): [ribbon(way, g + u, g + v, k, .024) for u, v, k in ((-.035, -.013, 'lv_steel'), (-.013, .013, 'lv_worn'), (.013, .035, 'lv_steel'))]; a, b = sorted((g - np.sign(g) * .035, g - np.sign(g) * .085)); ribbon(way, a, b, 'lv_dark', .016)
        for s in np.arange(3, way.L - 2, 2.1): ribbon(way, .12, .34, 'lv_cover', .020, s, s + .24, .24)                        # small covers beside the slot
    ribbon(V.LANE, -.7, .7, 'lv_dark', .026, .3, .75, .45); [ribbon(V.LANE, -.68, .68, 'lv_cover', .030, s, s + .04, .04) for s in np.arange(.33, .72, .08)]
    # posts with cross arm and wires (photos 911, 934, 939): on the north side, where the footway is. The posts themselves: parts/trees_lamps/lavra_kit.glb, which reads these places; here only what stops the walker, and the lanterns
    ends = []; arm = [5., 27., 49., 71., 88., 106., 124., 142., 158., 172.]
    for i, s in enumerate(arm):
        c = V.LANE.at(np.array([s]))[0]; d = max(abs(float(V.TN.find(*c)[1])), .3); side = d + 1.32; foot = V.LANE.at(np.array([s]), np.array([side]))[0]
        if not FLOOR.buffer(-.2).contains(shapely.Point(foot)): side = -side; foot = V.LANE.at(np.array([s]), np.array([side]))[0]
        z = float(top(foot)[0]); g = np.sign(side); far = V.LANE.at(np.array([s]), np.array([-g * (d + .5)]))[0]; posts.append([*foot, .12, z - 1, z + 7]); ends.append((s, z))
        if i % 2 == 0: q = foot - (far - foot) / np.hypot(*(far - foot)) * .0 + (far - foot) / np.hypot(*(far - foot)) * .75; tube(m, [(*foot, z + 4.1), (*q, z + 4.35)], .02, 'lv_iron', 5); lathe(m, [(.0, -.05), (.10, -.02), (.17, .18), (.15, .34), (.05, .42)], (*q, z + 3.9), 'lv_globe', 10); lathe(m, [(.17, .33), (.12, .42), (.03, .52), (.0, .56)], (*q, z + 3.9), 'lv_iron', 8)
    for way in (V.TN, V.TS):
        at = [way.find(*V.LANE.at(np.array([s]))[0])[0] for s in [.5, *arm, V.LANE.L - 1]]; at = np.array([float(a) for a in at]); p = way.at(at); h = V.z(*p.T) + 5.75; [tube(m, [(*p[i], h[i]), *([(*((p[i] + p[i + 1]) / 2), (h[i] + h[i + 1]) / 2 - .12)]), (*p[i + 1], h[i + 1])], .009, 'lv_black', 3) for i in range(len(p) - 1)]; [tube(m, [(*p[i], h[i]), (*p[i], h[i] + .45)], .008, 'lv_black', 3) for i in range(1, len(p) - 1)]
    def handrail(k, t0, t1, off=.28, h=.92):
        a, b = P[k], Q[k]; L = np.hypot(*(b - a)); u = (b - a) / L; n = np.array([u[1], -u[0]]); s = np.arange(t0 * L, t1 * L, 1.9); q = a + u * s[:, None] + n * off; z = top(q); tube(m, [(*c, e + h) for c, e in zip(q, z)], .022, 'lv_black', 6); [tube(m, [(*c, e - .05), (*c, e + h)], .017, 'lv_black', 5) for c, e in zip(q, z)]
    handrail(25, .02, .97); handrail(71, .06, .94); handrail(24, .3, .95); [handrail(k, .05, .95) for k in (28, 29, 30, 31)]
    for k, (h0, h1, tint, green) in WALLS.items():           # outside of the outline: thickness .35, foot 1 m under the ground, a stone on top, earth and bushes behind
        a, b = P[k], Q[k]; L = np.hypot(*(b - a)); u = (b - a) / L; out = np.array([-u[1], u[0]]); n = max(1, round(L / 2.5)); t = np.linspace(0, 1, n + 1); q = a + (b - a) * t[:, None]; g = V.z(*(q - out * .15).T); hi = g + h0 + (h1 - h0) * t; hi = hi if max(h0, h1) < 2.5 else np.maximum.accumulate(hi) if g[-1] > g[0] else np.maximum.accumulate(hi[::-1])[::-1]; tint = np.array(tint)
        face = lambda q_, *k_: w.quad(q_[::-1], *k_); F = lambda i, o, z: (*(q[i] + out * o), z)
        for i in range(n):
            face((F(i + 1, 0, g[i + 1] - 1), F(i, 0, g[i] - 1), F(i, 0, hi[i]), F(i + 1, 0, hi[i + 1])), 'lv_plaster', tint); face((F(i + 1, -.02, g[i + 1] - .3), F(i, -.02, g[i] - .3), F(i, -.02, g[i] + .45), F(i + 1, -.02, g[i + 1] + .45)), 'lv_stone', (.8, .8, .8)); face((F(i + 1, -.02, g[i + 1] + .45), F(i, -.02, g[i] + .45), F(i, 0, g[i] + .45), F(i + 1, 0, g[i + 1] + .45)), 'lv_stone')
            c = [(-.05, 0.), (-.05, .11), (.40, .11), (.40, -.9)]; [face((F(i + 1, o0, hi[i + 1] + z0), F(i, o0, hi[i] + z0), F(i, o1, hi[i] + z1), F(i + 1, o1, hi[i + 1] + z1)), 'lv_cope') for (o0, z0), (o1, z1) in zip(c, c[1:])]; face((F(i + 1, 0, hi[i + 1]), F(i, 0, hi[i]), F(i, -.05, hi[i]), F(i + 1, -.05, hi[i + 1])), 'lv_cope')
            if green: face((F(i + 1, .38, hi[i + 1] - .15), F(i, .38, hi[i] - .15), F(i, 5., hi[i] + .3), F(i + 1, 5., hi[i + 1] + .3)), 'lv_soil')
        if green: bush += [(*(a + u * s + out * .75), float(np.interp(s / L, t, hi)), k) for s in np.arange(1.2, L - .6, 2.6)]
    # the two house ends that stand bare over a garden wall: worn plaster, small windows, a downpipe (guessed, no photo shows them). ends, foot, top, floors, windows a floor, tint
    for a, b, z0, z1, rows_, n, tint in (((9.1, 488.9), (8.8, 484.2), 20.8, 31., (24.4, 27.5), 2, (.93, .88, .74)), ((-49.4, 426.1), (-19., 431.6), 2.3, 19., (9.2, 12.4, 15.6), 7, (.90, .80, .68))):
        a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)); u = (b - a) / L; out = np.array([u[1], -u[0]]); at = lambda s, o, z: (*(a + u * s + out * o), z); plate = lambda s0, s1, h0, h1, o, mat, t=(1, 1, 1): w.quad((at(s0, o, h0), at(s1, o, h0), at(s1, o, h1), at(s0, o, h1)), mat, t)
        for i in range(k := max(1, round(L / 5))): plate(L * i / k, L * (i + 1) / k, z0, z1, .06, 'lv_plaster', tint)
        for h in rows_:
            for i in range(n):
                if (i * 5 + round(h)) % 4 == 0 and n > 2: continue      # not every place has one
                s = L * (i + .5) / n; plate(s - .5, s + .5, h - .12, h + 1.32, .09, 'lv_cope'); plate(s - .38, s + .38, h, h + 1.2, .10, 'lv_dark'); plate(s - .02, s + .02, h, h + 1.2, .11, 'lv_cope'); plate(s - .38, s + .38, h + .7, h + .74, .11, 'lv_cope')
        tube(w, [at(L * .5, .14, z0), at(L * .5, .14, z1)], .055, 'lv_grey', 6)
    # stone foot of the tile house along the lane, over the pavement (photos 871, 911, 955)
    a, b = P[71], Q[71]; L = np.hypot(*(b - a)); u = (b - a) / L; inn = np.array([u[1], -u[0]]); q = a + u * np.linspace(0, L, 12)[:, None]; g = V.z(*(q + inn * .2).T); at = lambda i, o, z: (*(q[i] + inn * o), z)
    for i in range(11): w.quad((at(i, .085, g[i] - .5), at(i + 1, .085, g[i + 1] - .5), at(i + 1, .085, g[i + 1] + .8), at(i, .085, g[i] + .8)), 'lv_stone', (.95, .95, .95)); w.quad((at(i, .085, g[i] + .8), at(i + 1, .085, g[i + 1] + .8), at(i + 1, .0, g[i + 1] + .8), at(i, .0, g[i] + .8)), 'lv_stone')
    # the concrete frame on the wall at the bend: posts, two beams, slanting struts (photos 875, 913)
    a, b = P[64], Q[64]; L = np.hypot(*(b - a)); u = (b - a) / L; inn = np.array([u[1], -u[0]]); spot = lambda s, h: (*(a + u * s + inn * .06), float(V.z(*(a + u * s))) + h); beam = lambda p, q, r: tube(w, [p, q], r, 'lv_plaster', 4, True, (.86, .80, .66)); ts = np.linspace(.4, L - .4, 5)
    for s in ts: beam(spot(s, -.2), spot(s, 8.2), .2)
    for h in (3.2, 7.4): beam(spot(ts[0], h), spot(ts[-1], h), .16)
    for s, t in zip(ts, ts[1:]): beam(spot(s, 3.3), spot(t, 7.3), .13)
    # the upper stop: roof on iron posts over the stairs, walls beside them up to the roof. lv_stop: their inner faces, blue and white tiles in photos 957, 926 (order for walls)
    Z = lambda s: float(V.z_exit(*V.at_exit(s, 0))); hi = Z(9) + 2.75
    for g in (-1, 1):
        for s0, s1 in zip(np.linspace(-.35, V.EXIT_L, 6), np.linspace(-.35, V.EXIT_L, 6)[1:]):
            e = [np.array(V.at_exit(s, g * V.EXIT_W)) for s in (s0, s1)]; h = [Z(s0), Z(s1)]; d = np.array(V.N_) * g * .2; q = [(*e[0], h[0] - 1.5), (*e[1], h[1] - 1.5), (*e[1], hi), (*e[0], hi)]; q = q if g < 0 else q[::-1]; w.quad(q[::-1], 'lv_stop', (1, 1, 1)); o = [(x + d[0], y + d[1], z_) for x, y, z_ in q]; w.quad(o, 'lv_plaster', CREAM); t = [q[2], q[3], o[3], o[2]] if g < 0 else [q[0], q[1], o[1], o[0]]; w.quad(t, 'lv_cope'); w.quad(t[::-1], 'lv_cope')
        for s in (0., 3.6, 7.3): p = V.at_exit(s, g * (V.EXIT_W + .1)); tube(m, [(*p, Z(s) + 1), (*p, hi)], .05, 'lv_iron', 8)
    c = [V.at_exit(s, u_) for s, u_ in ((-1.2, 1.9), (V.EXIT_L + .3, 1.9), (V.EXIT_L + .3, -1.9), (-1.2, -1.9))]; w.add([(*p, hi) for p in c] + [(*p, hi + .16) for p in c], [[0, 1, 2, 3], [7, 6, 5, 4], [4, 5, 1, 0], [5, 6, 2, 1], [6, 7, 3, 2], [7, 4, 0, 3]], 'lv_grey')
    for k in (53, 56):                                       # grey roofs beside the end of the rails (photos 926, 957)
        a, b = P[k], Q[k]; u = (b - a) / np.hypot(*(b - a)); inn = np.array([u[1], -u[0]]); zc = float(V.z(*((a + b) / 2))) + 2.9; c = [(*(a - inn * .3), zc + .35), (*(b - inn * .3), zc + .35), (*(b + inn * 1.25), zc), (*(a + inn * 1.25), zc)]; w.add(c + [(x, y, q + .09) for x, y, q in c], [[0, 1, 2, 3], [7, 6, 5, 4], [4, 5, 1, 0], [5, 6, 2, 1], [6, 7, 3, 2], [7, 4, 0, 3]], 'lv_grey')
        for e in (a + u * .3, b - u * .3): e = e + inn * .12; tube(m, [(*e, float(V.z(*e)) - .1), (*e, zc + .2)], .05, 'lv_iron', 8)
    # the church's front on the plain wall of piece 16: base, corner strips, portal, window, cornice, gable with cross. Guessed: only the height is from the laser, no photo found
    a, b = P[16], Q[16]; L = np.hypot(*(b - a)); u = (b - a) / L; inn = np.array([u[1], -u[0]]); g = float(V.z(*((a + b) / 2)))
    def slab(s0, s1, z0, z1, o, mat, tint=(1, 1, 1)):
        c = [(*(a + u * s + inn * d), z) for d in (0., o) for s, z in ((s0, z0), (s1, z0), (s1, z1), (s0, z1))]; w.add(c, [[4, 5, 6, 7], [7, 6, 2, 3], [5, 1, 2, 6], [0, 4, 7, 3], [1, 5, 4, 0]], mat, tint=tint)
    zc = 15.3; mid = L / 2; slab(0, L, g + 1., zc, .03, 'lv_plaster', (1, .98, .93)); slab(0, L, g - 1, g + 1., .10, 'lv_cope'); [slab(s, s + .7, g + 1., zc - .3, .14, 'lv_cope') for s in (0, L - .7)]; slab(-.1, L + .1, zc - .4, zc, .32, 'lv_cope')
    slab(mid - 1.35, mid + 1.35, g - .2, g + 4.1, .16, 'lv_cope'); slab(mid - .95, mid + .95, g - .2, g + 3.65, .18, 'lv_door'); slab(mid - 1.6, mid + 1.6, g + 4.1, g + 4.4, .34, 'lv_cope'); slab(mid - .02, mid + .02, g - .2, g + 3.65, .19, 'lv_dark')
    for s, z0, z1, h in ((mid, g + 5.1, g + 7.3, .7), (mid - 2.9, g + 1.9, g + 3.6, .45), (mid + 2.9, g + 1.9, g + 3.6, .45)): slab(s - h - .2, s + h + .2, z0 - .2, z1 + .2, .12, 'lv_cope'); slab(s - h, s + h, z0, z1, .13, 'lv_dark'); slab(s - .03, s + .03, z0, z1, .15, 'lv_cope'); slab(s - h, s + h, (z0 + z1) / 2 - .03, (z0 + z1) / 2 + .03, .15, 'lv_cope')
    q = [(*(a + inn * .05), zc), (*(b + inn * .05), zc), (*((a + b) / 2 + inn * .05), zc + 2.1)]; w.add(q, [[0, 1, 2], [2, 1, 0]], 'lv_plaster', tint=(1, .98, .93)); [tube(w, [p, r], .15, 'lv_cope', 6) for p, r in ((q[0], q[2]), (q[1], q[2]))]; c = (a + b) / 2; tube(w, [(*c, zc + 2), (*c, zc + 3.1)], .05, 'lv_cope', 4, True); tube(w, [(*(c - u * .3), zc + 2.75), (*(c + u * .3), zc + 2.75)], .05, 'lv_cope', 4, True)
    # the lookout tower on the palace at the bend: eight sides, two galleries, small dome (photos 929, 948; top from the laser)
    c = (73.7, 500.7); lathe(w, [(1.75, 58.), (1.75, 63.3), (1.95, 63.5), (2.55, 63.9), (2.55, 64.1), (1.45, 64.1), (1.45, 67.6), (1.95, 67.9), (1.95, 68.05), (1.35, 68.05), (1.3, 68.7), (1.0, 69.6), (.5, 70.2), (.08, 70.4), (.04, 71.6)], (*c, 0.), 'lv_plaster', 8, (.95, .91, .80))
    for k in range(8):
        t, t1 = (np.pi / 4 * (k + d) for d in (0, 1)); at = lambda r, v: np.array([c[0] + r * np.cos(v), c[1] + r * np.sin(v)]); 
        for r, z0 in ((2.45, 64.1), (1.88, 68.05)): p, q = at(r, t), at(r, t1); tube(w, [(*p, z0 + .95), (*q, z0 + .95)], .035, 'lv_black', 4); [tube(w, [(*(p + (q - p) * f), z0), (*(p + (q - p) * f), z0 + .95)], .018, 'lv_black', 3) for f in (0, .25, .5, .75)]
        for r, z0, z1, h in ((1.45, 64.2, 66.5, .3), (1.75, 60.6, 62.3, .35)): p, q = at(r, t), at(r, t1); d = (q - p) / np.hypot(*(q - p)); n = np.array([d[1], -d[0]]); o = (p + q) / 2 + n * .02; w.quad(((*(o - d * h), z0), (*(o + d * h), z0), (*(o + d * h), z1), (*(o - d * h), z1)), 'lv_dark')
    return m, w, posts, bush
def plants():
    """Seven nettle trees out of the avenue's trees, baked in place. The green on the garden walls: parts/trees_lamps/lavra_kit.glb, at the bush spots of things()."""
    items, looks = borrow(R / 'avenida/stuff.glb', {f't{i}': ([f'nettle_{i}_near_leaf', f'nettle_{i}_near_wood'], (0, 0, 0)) for i in range(3)}); out = {}; rng = np.random.default_rng(4)
    def put(i, at, k):
        a = rng.uniform(0, 6.28); c, s = np.cos(a), np.sin(a); T = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        for it in items:
            if it['name'].split('__')[0] != f't{i}': continue
            p = it['P']; o = out.setdefault(it['mat'], dict(P=[], N=[], uv=[], tint=[])); o['P'].append((p * k) @ T + at); o['N'].append(it['N'] @ T); o['uv'].append(it['uv']); o['tint'].append(np.ones_like(p) if it['tint'] is None else it['tint'])
    for (x, y), i, k in TREES: put(i, (x, y, float(V.z(x, y)) + KERB), k)
    return [dict(name='plants_' + m, mat=m, **{k: np.concatenate(v) for k, v in o.items()}) for m, o in out.items()], looks
ZONES = zones()
if __name__ == '__main__':
    light, walk = ground(ZONES, True); near, net = ground(ZONES, False); m, w, posts, bush = things(net); walls = list(w.items('wall')); up = [i for i in walls if i['mat'] == 'lv_soil'][0]['N'][..., 2]; assert (up > .5).all(), 'garden walls are inside out'; green, looks = plants()
    used = lambda it: {k: v for k, v in {**LOOK, **looks}.items() if k in {i['mat'] for i in it}}
    # the light file without relief
    save(V.HERE / 'floor_light.glb', light + walls, {k: {a: b for a, b in q.items() if a != 'n'} for k, q in used(light + walls).items()}); save(V.HERE / 'floor.glb', near, used(near)); t = list(m.items('things')); save(V.HERE / 'things.glb', t + walls, used(t + walls)); save(V.HERE / 'trees.glb', green, used(green)); np.savez_compressed(V.HERE / 'cache/net.npz', walk=walk, net=net)
    # what stops the walker: free side on the left from a to b, so the outline backwards; the exit's mouth is open
    L = [];
    for k, (a, b) in enumerate(zip(P, Q)):
        if k in SEAM: continue
        parts = [(a, b)]
        if k == 54: j = [np.array(V.at_exit(-.05, g * V.EXIT_W)) for g in (1, -1)]; parts = [(a, j[0]), (j[1], b)]
        for c, d in parts:
            if np.hypot(*(d - c)) > .05: z = V.z(*np.array([c, d]).T); L.append([*d, *c, z.min() - 2, z.max() + 4])
    for g in (1, -1): c, d = (np.array(V.at_exit(s, g * V.EXIT_W)) for s in (-.05, V.EXIT_L)); c, d = (c, d) if g < 0 else (d, c); L.append([*c, *d, 45., 54.])
    import car; q = car.corners(); z = float(V.z(*car.C)); L += [[*c, *d, z - 2, z + 4] for c, d in zip(q[1:] + q[:1], q)]      # round the parked lift car, free side outside
    for (x, y), i, k in TREES: z = float(V.z(x, y)); posts.append([x, y, .22, z - 1, z + 5])
    ring = shapely.get_coordinates(WHOLE.simplify(.02).exterior)[:-1]; gone = json.loads((V.HERE / 'data/gone.json').read_text()); import hide; L += hide.backs(ring, gone)      # the backs of the plain houses, from yards and streets behind
    rnd = lambda q: [[round(float(v), 2) for v in r] for r in q]; (V.HERE / 'walk.json').write_text(json.dumps(dict(walls=rnd(L), posts=rnd(posts), open=rnd([[*a, *b] for a, b in V.SEAMS.values()]), meet=rnd([[*a, *b] for k, (a, b) in V.SEAMS.items() if k not in ('Avenida', 'Sao Domingos')]))))
    (V.HERE / 'place.json').write_text(json.dumps(dict(name='Ascensor do Lavra', add='addLavra', outline=rnd(ring), hide=hide.hide(rnd(ring), [g['p'] for g in gone if 'strip' not in g]), noCars=[rnd(ring)]), ensure_ascii=False)); print(len(ring), 'outline points,', len(L), 'walls,', len(posts), 'posts,', len(bush), 'bushes')
