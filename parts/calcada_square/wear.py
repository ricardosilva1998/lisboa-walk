# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What 170 years of people did to the paving: walked paths, dirt, dips, repaired patches, stains, weeds, water marks. Everything is a function of the place (x, y), used by corner.py and build.py alike, so nothing shows at their seam.
finish() works on the finished meshes and adds two: calcada_repairs (stones laid anew) and calcada_joint_blots (dirt, damp and lime in the joints of the waves, never on whole stones). Stains, grit, litter and weeds join the corner's own calcada_blots.
Heights over the floor: film 2.2 mm, marks 2.4 mm (see-through, they write no depth), repairs 4.4 mm; all of them follow the floor's own triangles, so nothing cuts through.
Photos: 230, 231, 027, 122, 344, 018. Where each mark lies is an estimate unless a photo is named."""
import math
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
import base, wear_tex
HERE, CELLS, Z0 = base.HERE, wear_tex.CELLS, .12
FILM, MARK, PATCH = .0022, .0024, .0044
PICTURES = ('worn_wave_color', 'worn_wave_color_half', 'worn_plain_color', 'worn_plain_color_half', 'worn_field_color', 'film_color', 'film_half_color', 'marks_color'); GROUND = ('calcada_wave', 'calcada_plain', 'calcada_field')
BASINS = ((.1, -50.5), (.1, 47.6)); BASIN = 7.8
P = lambda *p: np.array(p, float)
# lines people take: half width, strength, points
PATHS = [(1.7, 1., P((16, -76), (13.2, -66), (10.8, -57), (10.2, -46), (7, -37), (3.6, -27), (.5, -14), (-1, -7))),            # Rua Augusta, east round the basin, to the monument
         (1.5, .85, P((16, -76), (3, -72.6), (-10, -72.4), (-22, -74))),                                                       # along the kiosks to Cafe Nicola
         (1.5, .8, P((13.2, -66), (3.5, -63.6), (-6, -61.8), (-10.6, -55), (-10.4, -46), (-6.5, -37), (-2.5, -27), (-1.5, -14))),      # west round the basin
         (1.3, .6, P((-22, -74), (-15, -62), (-13, -46), (-14, -26), (-21, -2))), (1.6, .85, P((24, -.8), (13, -5.6), (5, -8.3), (-6, -8.2), (-14, -4), (-23, -.1))),
         (1.7, .9, P((8.2, -4), (8.4, 6), (6, 22), (9.7, 38), (10, 50), (6, 60), (-2, 71))), (1.6, .8, P((-8.2, -5), (-8, 8), (-6.4, 25), (-9.8, 41), (-9.6, 54), (-17, 67.5))),      # to the theatre
         (1.3, .55, P((23, 0), (17, 20), (11, 36))), (1.2, .7, P((-34.6, -77), (-37.8, -66), (-38.4, -46), (-37.9, -28), (-37.6, 0), (-37.8, 40), (-37.2, 82))),
         (.9, .8, P((37.2, -80), (36.9, -20), (36.9, 16), (36.8, 64))), (1.2, .75, P((44.6, -90), (44.9, -20), (44.9, 18), (45.2, 88))),      # the metro stairs between them
         (1.6, .9, P((36.8, -99), (30, -95), (24, -88.5), (17, -82.4))), (1.2, .7, P((30, -97.5), (0, -98.2), (-29, -97.8))), (1.6, .75, P((24.6, 82), (12, 90), (-10, 89.5), (-17.5, 86.6))), (1.2, .6, P((-28, 92.6), (30, 92.8)))]
# sunk places (depth above 0) and swells (below 0) in metres: x, y, radius where they end, depth
DIPS = [(-12.6, -60.4, 1.3, .016), (-1.2, -61.2, 1.1, .013), (6.2, -34.4, 1.9, .022), (11.6, -55.2, 1.2, .018), (-8.2, -34.6, 1.4, .014), (-15.4, -47.2, 1.5, .019), (1.8, 26.6, 1.7, .020), (-4.6, 31.8, 1.3, .015), (11.6, 30.4, 1.6, .021),
        (-11.4, -13.2, 1.5, .017), (12.4, 3.4, 1.2, .012), (-15.6, 15.2, 1.4, .016), (7.4, 63.6, 1.2, .015), (-37.9, -49.2, 1.1, .012), (36.95, -27.4, 1.0, .011), (45.2, -28.6, 1.1, .013),
        (-17.40, -32.05, .75, -.014), (-20.55, -39.7, .55, -.011), (-17.2, -54.6, .80, -.016)]
SUNK = [(-21.7, -35.3, .013, .003), (-21.7, -44.6, .008, .002), (1.4, -74.1, .012, .003)]      # slabs of the square's inner kerb: near x, y; sunk at the outer and at the inner edge. The inner one stays above the paving that runs on under it
# stones taken up and laid again, dug out in straight lines (230, 301): middle, half sizes, turn, how far the waves miss (along x, along y), turn of the pattern, brightness
REPAIRS = [(-8.9, -61.2, 1.75, .21, .30, .020, -.024, .02, .97), (-15.9, -47.6, 1.05, .62, .22, -.022, -.018, .03, 1.03), (5.9, -34.0, 1.22, .55, -.34, .026, .015, -.03, .97), (3.9, 25.6, 2.30, .19, 1.32, -.018, .026, .02, 1.04), (-14.2, 15.8, .42, .34, .06, .030, .022, .04, .96)]
SHINE = .40      # how much smoother the most walked stones are (_ROUGH), judged in the browser against 230
DARK, MOSS, SAND = (.026, .022, .017), (.050, .062, .022), (.300, .262, .200)
# dirt in the joints: x, y, half sizes, turn, strength, colour
JOINTS = [(-13.6, -61.4, 1.3, .7, .6, .6, DARK), (-2.4, -62.6, 1.5, .6, -.2, .85, SAND), (3.0, -60.2, .55, 1.7, -.15, .6, DARK), (12.6, -57.6, 1.0, 1.9, .1, .8, SAND), (-18.6, -43.6, 1.1, 1.5, .2, .8, MOSS), (-18.2, -33.4, 1.4, .9, .5, .85, MOSS),
          (-6.4, 23.2, 1.6, .9, -.5, .8, SAND), (12.2, 30.6, 1.7, 1.2, .8, .6, DARK), (6.0, 35.2, 2.0, .9, .3, .75, SAND), (-11.4, -13.4, 1.9, 1.2, -.2, .6, DARK), (.2, -21.0, 1.2, 2.1, .1, .75, SAND), (19.6, -19.5, 1.0, 2.2, .1, .6, DARK), (-17.8, 60.6, 1.4, 1.0, .4, .8, MOSS)]
# the same, drawn finer: soil in the hollows, one damp spot at each basin, lime where water dried (230: long patches south of the wall, dense in the joints, a thin veil round them)
SOIL, WET, LIME = (.090, .085, .076), (.010, .010, .011), (.86, .86, .84)
FINE = [(-12.7, -60.5, .62, .42, .5, .45, SOIL), (11.7, -55.1, .45, .62, .1, .40, SOIL), (-11.5, -13.0, .75, .50, -.3, .45, SOIL), (11.7, 30.3, .70, .52, .6, .40, SOIL), (7.3, 63.5, .5, .36, .2, .40, SOIL),
        (-5.05, -43.4, .80, .48, .5, 1., WET), (-4.4, 55.0, .70, .50, -.3, 1., WET),
        (-1.5, -59.6, .95, .22, .06, 1., LIME), (1.3, -60.0, .85, .20, -.12, 1., LIME), (.5, -61.3, 1.00, .20, .10, 1., LIME), (3.7, -59.7, .55, .15, .16, .85, LIME),
        (1.6, 37.9, 1.0, .22, .08, 1., LIME), (3.4, 37.0, .7, .18, .3, .8, LIME), (-1.7, 37.3, .8, .19, -.15, .9, LIME), (-7.9, -44.0, .5, .16, .9, .6, LIME), (-8.0, 53.2, .5, .17, .8, .6, LIME)]
CROWD = [(38.0, 4.6, 1.6, 26), (15.6, -72.6, 2.2, 112), (-20.6, -1., 2.2, 22), (22., -.8, 2.0, 22), (-16.6, 66.4, 2.2, 18), (6.6, -72.6, 1.8, 34), (-6.8, -72.3, 1.7, 28), (0, -65.6, 1.6, 16), (-35.6, -40.4, 1.6, 44), (-35.4, -44.2, 1.3, 20), (40.3, -19.6, 1.5, 34), (40.3, 17.4, 1.5, 30), (-34.8, -75.4, 1.4, 22), (36.2, -96.4, 1.6, 22),
         (-6.6, -57.9, 1.0, 16), (7.9, -56.2, 1.1, 18), (9.2, -48.0, .9, 12), (-8.9, -46.6, .9, 10), (8.2, 41.8, 1.1, 16), (-15.2, -32.1, .8, 14), (-14.9, -42.2, .8, 16), (-14.8, -52.4, .8, 12), (-8.8, 45.2, 1.0, 14)]      # where people stand: x, y, spread, pieces of gum
CROSSINGS = [((-22.4, -.1), 2.4), ((23.2, -.8), 2.4), ((-17.4, 67.9), 2.0), ((16., -74.8), 3.0)]


def dist(line, x, y):
    d = np.full(np.shape(x), 1e9)
    for a, b in zip(line[:-1], line[1:]): e = b - a; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], y - a[1] - t * e[1]))
    return d


def relief(x, y):
    z = np.zeros(np.shape(x))
    for a, b, r, d in DIPS: z = z - d * np.cos(np.minimum(np.hypot(x - a, y - b) / r, 1) * math.pi / 2) ** 2
    return z


def fields(G, arc):
    """look(x, y): factor on the colour and on the roughness. joint(x, y): strength and colour of the dirt in the joints. noise(x, y): a small uneven field."""
    sm, wv = G['smooth'], G['waves']; bx, by, fx, fy = wv(41, 4, 9), wv(42, 4, 9), wv(43, 1.1, 2.6), wv(44, 1.1, 2.6); broad, patch, fine = wv(45, 6, 26, 40), wv(46, 1.2, 5, 60), wv(47, .5, 1.3, 30)

    def walked(x, y):
        X, Y = x + .55 * bx(x, y) + .17 * fx(x, y), y + .55 * by(x, y) + .17 * fy(x, y); wide = np.clip(1.45 + .45 * broad(x + 60, y), .8, 2.5); rest = 1.
        for w, s, line in PATHS: rest = rest * (1 - s * np.exp(-(dist(line, X, Y) / (w * wide)) ** 2))
        for cx, cy in BASINS: rest = rest * (1 - .7 * np.exp(-((np.hypot(X - cx, Y - cy) - BASIN - 1.5) / .9) ** 2))
        return (1 - rest) * np.clip(.86 + .13 * patch(x, y), .4, 1)

    def look(x, y):
        p = walked(x, y); soil = (1 - p) * np.clip(.56 + .20 * broad(x, y) + .13 * patch(x + 30, y) + .04 * fine(x, y + 30), 0, 1.2); shine = p * (.30 + .70 * sm(-1.0, 1.0, patch(x - 50, y))); v = 1 + .13 * p - .25 * soil + (.034 * fine(x, y) + .030 * patch(x, y + 70)) * (1 - .4 * p); tint = soil[:, None] * np.array([0, .012, .050])
        if arc is not None: v = v * (1 - .10 * np.exp(-(dist(arc, x, y) / .30) ** 2) * (.55 + .45 * sm(-1, 1, fine(x, y))))      # stones beside the grating's rim are sunk and dark
        for cx, cy in BASINS: r = np.hypot(x - cx, y - cy) - BASIN; a = np.arctan2(y - cy, x - cx); moss = np.exp(-np.maximum(r, 0) / .13) * sm(-.9, .5, np.cos(a - .5) + .35 * np.sin(5 * a) * np.sin(3 * a + 1)); tint = tint + moss[:, None] * np.array([.10, .02, .24])      # green-brown at the wall's shaded foot: the sun stands in the west
        return v[:, None] * (1 - tint), 1 + .12 * soil - SHINE * shine

    crumb = wv(48, .22, .6, 40)

    def joint(x, y, entries=JOINTS + FINE):
        a, c = np.zeros(len(x)), np.zeros((len(x), 3)); f = .16 * fine(x, y) + .10 * patch(x, y); g = crumb(x, y)
        def lay(s, col): k = s > a; a[k] = s[k]; c[k] = col
        for e in entries: cx, cy, w, h, t, s, col = e; u, v = (x - cx) * math.cos(t) + (y - cy) * math.sin(t), (y - cy) * math.cos(t) - (x - cx) * math.sin(t); lay(s * sm(1.25, .35, np.hypot(u / w, v / h) + f + (.17 * g if e in FINE else 0)), col)
        if entries is FINE: return a
        for cx, cy in BASINS: r, t = np.hypot(x - cx, y - cy) - BASIN, np.arctan2(y - cy, x - cx); lay(.95 * sm(1.35, .45, r + f * 1.4) * sm(.95, .4, np.abs((t - 2.36 + math.pi) % (2 * math.pi) - math.pi) + f) * (r > -.01), DARK)      # the spray's side, north-west
        a = np.clip((a - .08) / .92, 0, 1); return a, c      # ends in nothing before the last triangle ends
    return look, joint, fine


def coords(me): a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)


def loops(me): vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); return vi


def finish(G, coll, sharp, arc=None):
    """G: the corner's functions (base.load()); coll: the collection to work on; sharp: 4096 or 2048 wave picture; arc: line of the round grating, if it is in here."""
    lost = {next(n for n in wear_tex.ALL if n in p.replace('film', 'wave')) for p in PICTURES if not (HERE / 'tex' / f'{p}.webp').exists()} | ({'wave'} if not wear_tex.IDS.exists() else set())
    if lost: here = G['stones'].HERE; wear_tex.main(G['stones'], sorted(lost)); G['stones'].HERE = here
    G['coll'], G['HERE'] = coll, HERE; sm = G['smooth']; rng = np.random.default_rng(1849); look, joint, fine = fields(G, arc); before = sum(len(o.data.loop_triangles) for o in coll.objects if o.data.calc_loop_triangles() is None); inset, KO, KI = G['inset'], G['KO'], G['KI']
    mats = {o.data.materials[0].name: o.data.materials[0] for o in coll.objects}; wave = mats['calcada_wave']
    for k in GROUND:
        if k in mats: n = next(n for n in mats[k].node_tree.nodes if n.type == 'TEX_IMAGE' and 'color' in n.image.name); n.image = bpy.data.images.load(str(HERE / 'tex' / f'worn_{k[8:]}_color{"" if sharp or k == "calcada_field" else "_half"}.webp'))
    flat = {o for o in coll.objects if 'ball' not in o.name}; blots = next(o for o in flat if 'blots' in o.name)

    # ---------- colour, relief and roughness of what is there
    kerbs = [o for o in flat if o.name.startswith('calcada_kerb_square_inner')]; lots = []
    for x, y, out, in_ in SUNK if sharp else ():
        me = kerbs[0].data; co = coords(me); lab = base.pieces(co, loops(me), np.repeat(np.arange(len(me.polygons)), [p.loop_total for p in me.polygons])); mid = np.stack([np.bincount(lab, co[:, k]) for k in (0, 1)], 1) / np.bincount(lab)[:, None]; k = np.hypot(*(mid - (x, y)).T).argmin(); c = co[lab == k][:, :2]; m = c.mean(0); u = np.linalg.svd(c - m)[2][0]; s = (c - m) @ u; lots.append((m, u, np.abs(s).max(), out, in_))

    def sunk(x, y):
        z = np.zeros(len(x))
        for m, u, half, out, in_ in lots: s = (x - m[0]) * u[0] + (y - m[1]) * u[1]; t = (y - m[1]) * u[0] - (x - m[0]) * u[1]; k = (abs(s) < half + 2e-3) & (abs(t) < KI / 2 + .012); z[k] = -(in_ + (out - in_) * np.clip(1 - (inset(x[k], y[k]) - KO) / KI, 0, 1)) * (.65 + .35 * s[k] / half)      # tilted: lower outside and lower at one end
        return z
    tints = P((.88, .90, .91), (1.04, .95, .92), (1.06, 1.06, 1.04), (.80, .80, .80), (.97, .91, .84), (.97, .98, .98)); chance = np.random.default_rng(122)

    def mixed(o, co):      # slabs of one kerb came from different quarries and years (122): grey, pink, cream, dark
        me = o.data; lab = base.pieces(co, loops(me), np.repeat(np.arange(len(me.polygons)), [p.loop_total for p in me.polygons])); n = lab.max() + 1; k = chance.choice(6, n, p=(.24, .16, .18, .12, .10, .20)); return (1 + (tints[k] - 1) * chance.uniform(.6, 1.15, (n, 1)))[lab] * np.exp(chance.normal(0, .04, (n, 1)))[lab] * (1 + fine(co[:, 0] * 2.3 + 7, co[:, 1] * 2.3)[:, None] * P(.055, .015, -.03) + fine(co[:, 0] * 2.3, co[:, 1] * 2.3 + 50)[:, None] * .035)      # pink and grey mix inside each slab

    def step(o):      # dirt on the faces that stand upright, darkest at the foot
        me = o.data; n = [p.loop_total for p in me.polygons]; up = np.empty(len(n) * 3); me.polygons.foreach_get('normal', up); return (1 - .50 * sm(.95, .15, np.repeat(up[2::3], n)))[:, None]
    for o in flat:
        me = o.data; mat = me.materials[0].name; co = coords(me); x, y = co[:, 0], co[:, 1]; ground = mat in GROUND; dz = relief(x, y)
        if o in kerbs or o is blots: dz = dz + sunk(x, y) + .0009 * (o is blots)
        if ground and arc is not None: dz = dz - .003 * np.clip(1 - dist(arc, x, y) / .75, 0, 1)
        co[:, 2] += dz; me.vertices.foreach_set('co', co.ravel()); me.update()
        if o is blots: continue
        if 'steel' in mat: continue      # dark and even (179)
        c, r = look(x, y); c = c if ground else (1 + .6 * (c - 1)) * (P(.90, .92, .93) if 'grating_rim' in o.name else 1); c = c * mixed(o, co) if 'kerb_square' in o.name or 'grating_rim' in o.name else c; c = c[loops(me)] * (step(o) if 'kerb_square' in o.name else 1); a = me.color_attributes['Color']; q = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', q); q = q.reshape(-1, 4); q[:, :3] = np.clip(q[:, :3] * c, 0, 1); a.data.foreach_set('color', q.ravel())
        if ground: me.attributes.new('_ROUGH', 'FLOAT', 'POINT').data.foreach_set('value', r.astype(np.float32))

    # gum lies where people stand, not evenly everywhere: most of the scattered pieces go
    import bmesh
    bm = bmesh.new(); bm.from_mesh(blots.data); uv = bm.loops.layers.uv[0]; gone = []
    for f in bm.faces:
        u, v = f.loops[0][uv].uv; m = f.calc_center_median(); cell = int(v * 4 + .02) * 4 + int(u % 1 * 4 + .02)
        if len(f.verts) == 4 and cell in (0, 1, 2, 3, 4) and rng.random() > .02 + .45 * max(math.exp(-((m.x - x) ** 2 + (m.y - y) ** 2) / (2 * r * r)) for x, y, r, _ in CROWD): gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(blots.data); bm.free()

    # ---------- the surface, to lay things on
    def tree(objects):
        co, fa = [], []
        for o in objects: k = len(co); co += [v.co[:] for v in o.data.vertices]; fa += [tuple(k + i for i in p.vertices) for p in o.data.polygons]
        return BVHTree.FromPolygons(co, fa)
    waves_ = [o for o in flat if o.data.materials[0].name == 'calcada_wave']; bare = tree(waves_); below = lambda T: lambda x, y: (lambda h: None if h[0] is None else h[0].z)(T.ray_cast((x, y, 1), (0, 0, -1)))
    floor = np.concatenate([coords(o.data)[P(*[p.vertices[:] for p in o.data.polygons if p.loop_total == 3]).astype(int)] for o in waves_]); floor = floor[floor[:, :, 2].min(1) > .05]

    # ---------- repairs: one skin along whole stones of the old floor: the new stones and round them the joint
    S = np.load(wear_tex.IDS)['seeds']; W, H = G['stones'].WAVE_TILE; made = []

    def sheet(q, qi):
        """Triangles inside the outline q over the floor's own corners: places, those of the joint, those of the stones inside qi."""
        k = np.unique(floor.reshape(-1, 3)[:, :2].round(5), axis=0); k = k[(k > q.min(0)).all(1) & (k < q.max(0)).all(1)]; k = k[G['inside'](qi, k)] if len(k) else k; k = k[dist(np.r_[q, q[:1]], *k.T) > .05] if len(k) else k; n = len(q); ring_ = lambda s: [(s + i, s + (i + 1) % n) for i in range(n)]
        co, _, fa, *_ = delaunay_2d_cdt([tuple(v) for v in np.r_[q, qi, k]], ring_(0) + ring_(n), [], 0, 1e-5); co = np.array(co); fa = np.array([f for f in fa if len(f) == 3]); a, b, c = co[fa[:, 0]], co[fa[:, 1]], co[fa[:, 2]]
        area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); fa[area < 0] = fa[area < 0][:, ::-1]; mid = (a + b + c) / 3; ok = (abs(area) > 3e-6) & G['inside'](q, mid); mine = G['inside'](qi, mid); z = [below(bare)(*v) for v in co]
        if any(z[i] is None for i in np.unique(fa[ok])): return None, None, None
        z = P(*[0 if v is None else v for v in z]); big = fa[ok & (area > .002)]; w = P((1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (3, 3, 0), (0, 3, 3), (3, 0, 3)); w = w / w.sum(1)[:, None]; spots = np.einsum('kc,tcd->tkd', w, np.c_[co, z][big]).reshape(-1, 3); proud = max(below(bare)(*p[:2]) - p[2] for p in spots); return np.c_[co, z + max(PATCH, .0024 + proud)], fa[ok & ~mine], fa[ok & mine]      # nowhere closer than 2.4 mm
    cos, fas, uvs, cols = [], [], [], []
    for cx, cy, a, b, t, du, dv, turn, tone in REPAIRS:
        if below(bare)(cx, cy) is None: continue
        r = np.random.default_rng(int(abs(cx * 77 + cy))); c0 = G['wave_uv'](P(cx), P(cy))[0] * (W, H); n = max(2, round(a / .45)); u = np.linspace(-1, 1, 2 * n + 1); bend = lambda: r.normal(0, .007, len(u)) + .02 * b * np.sin(u * 2 + r.uniform(0, 6.3))
        q = np.r_[np.c_[u * a, -b + bend()], np.c_[u * a, b + bend()][::-1]] @ P((math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))) + (cx, cy); e = np.roll(q, -1, 0) - np.roll(q, 1, 0); e /= np.hypot(*e.T)[:, None]; gap = r.uniform(.003, .010, len(q))
        co, joint_, new = sheet(q, q + np.c_[-e[:, 1], e[:, 0]] * gap[:, None])
        if co is None: print('   repair crosses the seam, left out', cx, cy); continue
        at = G['wave_uv'](co[:, 0], co[:, 1]) * (W, H) - c0; col = look(co[:, 0], co[:, 1])[0] * G['tone'](co[:, 0], co[:, 1], True)[:, :3]; made.append((cx, cy))
        dirt = np.broadcast_to(P(.42, .39, .33), col.shape) * (1 + .3 * fine(co[:, 0] * 3, co[:, 1] * 3)).clip(.4, 1.6)[:, None]
        for fa, uv_, col in ((joint_, np.tile(S[S[:, 5] > .5][0, :2] / (W, H), (len(co), 1)) + at * .002, dirt), (new, (at @ P((math.cos(turn), math.sin(turn)), (-math.sin(turn), math.cos(turn))) + c0 + (du, dv)) / (W, H), col * tone)):      # the joint: one spot of a white stone, darkened
            if not len(fa): continue
            used, fa = np.unique(fa, return_inverse=True); k = sum(map(len, cos)); cos.append(co[used]); fas += (fa.reshape(-1, 3) + k).tolist(); uvs.append(uv_[used]); cols.append(np.c_[col[used], np.ones(len(used))])
    co = np.concatenate(cos); o = G['mesh']('calcada_repairs', co, fas, np.concatenate(uvs), G['norm01'](co[:, :2]), np.clip(np.concatenate(cols), 0, 1), wave); o.data.attributes.new('_ROUGH', 'FLOAT', 'POINT').data.foreach_set('value', (look(co[:, 0], co[:, 1])[1] * 1.06).astype(np.float32)); flat.add(o)

    # ---------- dirt in the joints: the ground's own triangles once more, seen where the picture has a joint and on some stones; finer where the mark is small
    def thin_film(name, picture):
        m = G['material'](name, picture, alpha=True); nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .88; pic, vc = (next(n for n in nt.nodes if n.type == t) for t in ('TEX_IMAGE', 'VERTEX_COLOR')); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        nt.links.new(pic.outputs[1], mu.inputs[0]); nt.links.new(vc.outputs[1], mu.inputs[1]); nt.links.new(mu.outputs[0], b.inputs['Alpha']); return m
    co, uvs, fa = [], [], []
    for o in waves_:
        me = o.data; c = coords(me); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', u); uv_ = np.empty((len(c), 2), np.float32); uv_[loops(me)] = u.reshape(-1, 2); f = P(*[p.vertices[:] for p in me.polygons if p.loop_total == 3]).astype(int); f = f[c[f, 2].min(1) > .05]; mid = c[f].mean(1); long = np.linalg.norm(c[f] - np.roll(c[f], 1, 1), axis=2).max(1); keep = np.zeros(len(f), int)
        for e in JOINTS + FINE: u, v = (mid[:, 0] - e[0]) * math.cos(e[4]) + (mid[:, 1] - e[1]) * math.sin(e[4]), (mid[:, 1] - e[1]) * math.cos(e[4]) - (mid[:, 0] - e[0]) * math.sin(e[4]); hit = np.hypot(np.maximum(abs(u) - long, 0) / e[2], np.maximum(abs(v) - long, 0) / e[3]) < 1.35; keep = np.maximum(keep, hit * (2 if e in FINE and (e[3] < .3 or long.mean() > .5) else 1))      # only streaks narrower than the floor's own triangles need finer ones
        for x, y in BASINS: keep = np.maximum(keep, np.hypot(mid[:, 0] - x, mid[:, 1] - y) < BASIN + 2.4)
        for n in (1, 2):
            i, j = [q.ravel() for q in np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing='ij')]; ok = i + j <= n; i, j = i[ok], j[ok]; w = np.c_[n - i - j, i, j] / n; at = {q: m for m, q in enumerate(zip(i.tolist(), j.tolist()))}; small = [(at[a, b], at[a + 1, b], at[a, b + 1]) for a, b in at if a + b < n] + [(at[a + 1, b], at[a + 1, b + 1], at[a, b + 1]) for a, b in at if a + b < n - 1]
            g = f[keep == n]
            if not len(g): continue
            p = np.einsum('kc,tcd->tkd', w, c[g]).reshape(-1, 3); q = np.einsum('kc,tcd->tkd', w, uv_[g].astype(float)).reshape(-1, 2); tri = (np.array(small)[None] + (np.arange(len(g)) * len(w))[:, None, None]).reshape(-1, 3); s = joint(p[:, 0], p[:, 1])[0]; tri = tri[s[tri].max(1) > .12]
            if len(tri): _, first, new = np.unique(np.c_[p, q].round(5), axis=0, return_index=True, return_inverse=True); tri = new.ravel()[tri]; used, tri = np.unique(tri, return_inverse=True); k = sum(map(len, co)); co.append(p[first][used]); uvs.append(q[first][used]); fa += (tri.reshape(-1, 3) + k).tolist()
    co = np.concatenate(co); s, c = joint(co[:, 0], co[:, 1]); co[:, 2] += FILM; c[s == 0] = DARK; G['mesh']('calcada_joint_blots', co, fa, np.concatenate(uvs), None, np.c_[c, s], thin_film('calcada_joint_blots', 'film' if sharp else 'film_half'))

    # ---------- single marks
    top = below(tree(flat - {blots})); own = blots.data; u = np.empty(len(own.loops) * 2, np.float32); own.uv_layers['UVMap'].data.foreach_get('uv', u); vi = loops(own); first = np.empty((len(own.vertices), 2)); first[vi] = u.reshape(-1, 2) * (1, .5); co, fa, uv, col = [coords(own)], [tuple(p.vertices) for p in own.polygons], [first], [np.ones((len(own.vertices), 4))]
    skin = []      # every upward triangle, for marks that lie over several
    for o in flat - {blots}: o.data.calc_loop_triangles(); n = np.empty(len(o.data.loop_triangles) * 3, int); o.data.loop_triangles.foreach_get('vertices', n); skin.append(coords(o.data)[n.reshape(-1, 3)])
    skin = np.concatenate(skin); e, f = skin[:, 1] - skin[:, 0], skin[:, 2] - skin[:, 0]; n = np.cross(e, f); skin = skin[n[:, 2] > .8 * np.linalg.norm(n, axis=1)]; low, high = skin.min(1), skin.max(1)

    def drape(name, x, y, r, a, strength, tint, long, whole, bend):
        """A larger mark: the triangles it lies on, cut to its square. Nothing is laid when part of it would hang over a step or the end of this file's paving."""
        R = r * (abs(math.cos(a)) * long + abs(math.sin(a))), r * (abs(math.sin(a)) * long + abs(math.cos(a))); k = np.nonzero((low[:, 0] < x + R[0]) & (high[:, 0] > x - R[0]) & (low[:, 1] < y + R[1]) & (high[:, 1] > y - R[1]))[0]; got, out = 0., []
        for t in skin[k]:
            d = t[:, :2] - (x, y); poly = np.c_[(d[:, 0] * math.cos(a) + d[:, 1] * math.sin(a)) / (r * long), (d[:, 1] * math.cos(a) - d[:, 0] * math.sin(a)) / r, t[:, 2]]
            for i in (0, 1):
                for sg in (1, -1):
                    new = []
                    for p, q in zip(poly, np.roll(poly, -1, 0)):
                        dp, dq = 1 - sg * p[i], 1 - sg * q[i]
                        if dp >= 0: new.append(p)
                        if dp * dq < 0: new.append(p + (q - p) * dp / (dp - dq))
                    poly = np.array(new)
                    if len(poly) < 3: break
                if len(poly) < 3: break
            if len(poly) < 3: continue
            s, u = poly[:, 0], poly[:, 1]; size = abs((s * np.roll(u, -1) - u * np.roll(s, -1)).sum()) / 8; m = poly.mean(0); h = top(x + r * (m[0] * long * math.cos(a) - m[1] * math.sin(a)), y + r * (m[0] * long * math.sin(a) + m[1] * math.cos(a)))
            if size > 1e-5 and h is not None and m[2] > h - .0025: got += size; out.append(poly)
        if got < whole or np.ptp(np.concatenate(out)[:, 2]) > bend + .03 * r: return False
        u0, v0, w, h = CELLS[name]; flip = rng.choice((-1, 1))
        for q in out: k = sum(map(len, co)); U, V, z = q.T; co.append(np.c_[x + r * (U * long * math.cos(a) - V * math.sin(a)), y + r * (U * long * math.sin(a) + V * math.cos(a)), z + MARK]); uv.append(np.c_[u0 + w * (.5 + .499 * U), v0 + h * (.5 + .499 * flip * V)]); col.append(np.tile([*tint, strength], (len(q), 1))); fa.append(tuple(range(k, k + len(q))))
        return True

    def lay(name, x, y, r, a=None, strength=1., tint=(1, 1, 1), long=1., whole=.985, bend=.015):
        """A piece of the atlas flat on the stones: half size r, long times that along its own u."""
        a = rng.uniform(0, 6.3) if a is None else a
        if r * long >= .12: return drape(name, x, y, r, a, strength, tint, long, whole, bend)
        U, V = P(-1, 1, 1, -1), P(-1, -1, 1, 1); px, py = x + r * (U * long * math.cos(a) - V * math.sin(a)), y + r * (U * long * math.sin(a) + V * math.cos(a)); z = [top(*p) for p in (*zip(px, py), (x, y))]
        if None in z or np.ptp(z) > .012: return False      # never across a step
        u0, v0, w, h = CELLS[name]; k = sum(map(len, co)); flip = rng.choice((-1, 1)); co.append(np.c_[px, py, np.full(4, max(z) + MARK)]); uv.append(np.c_[u0 + w * (.5 + .499 * U), v0 + h * (.5 + .499 * flip * V)]); col.append(np.tile([*tint, strength], (4, 1))); fa.append((k, k + 1, k + 2, k + 3)); return True

    def gather(line, side, name, wide, strength, clear=.004, step=.55, gap=0.):
        """Grit gathered against an edge: a ribbon on the left (side 1) or right (-1) of a line, thickest at the edge, fading in and out along it."""
        line = G['ribbon'](line, min(step, .25)); keep = [0]      # up to `step` apart on the straight, closer in a bend: never more than 1.5 cm off the line
        for i in range(2, len(line)):
            if math.dist(line[keep[-1]], line[i]) > step or dist(line[[keep[-1], i]], *line[keep[-1] + 1:i].T).max() > .015: keep.append(i - 1)
        t = np.gradient(line, axis=0)[keep + [-1]]; line = line[keep + [-1]]; t /= np.linalg.norm(t, axis=1)[:, None]; nl = np.c_[-t[:, 1], t[:, 0]] * side; s = strength * sm(gap - .6, gap + 1., fine(line[:, 0] + 9, line[:, 1]) + rng.normal(0, .25, len(line))); s[[0, -1]] = 0; run = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))] / wear_tex.GRIT + rng.uniform(0, 1); u0, v0, w, h = CELLS[name]; last = None
        for q, d, a, u in zip(line, nl, s, run):
            e = [q + d * clear, q + d * wide]; z = [top(*e[0]), top(*e[1])]; ok = None not in z and abs(z[0] - z[1]) < .02
            if ok: k = sum(map(len, co)); co.append(np.array([[*e[0], z[0] + MARK], [*e[1], z[1] + MARK]])); uv.append(np.array([[u, v0 + h * .54], [u, v0 + h * .985]])); col.append(np.array([[1, 1, 1, a]] * 2))
            if ok and last is not None and max(a, last[1]) > .12: fa.append((last[0], k, k + 1, last[0] + 1)[::-side])
            last = (k, a) if ok else None

    def weed(x, y, h, kind=None):
        z = top(x, y)
        if z is None: return
        a = rng.uniform(0, 3.1); kind = rng.integers(0, 6) if kind is None else kind; u0, v0, w, d = CELLS[f'weed{kind}']; b = rng.uniform(.65, 1.); tint = P(1., rng.uniform(.88, 1), .9) * b
        for t in (a, a + rng.uniform(1.2, 1.8)):
            e = P(math.cos(t), math.sin(t)) * h * .5; o = rng.normal(0, .16 * h, 2); k = sum(map(len, co)); fa.append((k, k + 1, k + 2, k + 3)); co.append(P((x - e[0], y - e[1], z), (x + e[0], y + e[1], z), (x + e[0] + o[0], y + e[1] + o[1], z + h), (x - e[0] + o[0], y - e[1] + o[1], z + h))); uv.append(P((u0 + .002, v0), (u0 + w - .002, v0), (u0 + w - .002, v0 + d), (u0 + .002, v0 + d))); col.append(np.tile([*tint, 1.], (4, 1)))
        if h > .10: lay('soft', x, y, h * .6)

    def clump(x, y, h, wide, kind='clump0', along=0., n=3):
        """A ragged clump (018): crossed cards, the first along the wall, the others leaning out."""
        z = top(x, y)
        if z is None: return
        u0, v0, w, d = CELLS[kind]; lay('soft', x, y, wide * .55, whole=.3); shade = rng.uniform(.75, 1.05)
        for i in range(n):
            a = along + i * math.pi / n + rng.normal(0, .15); e = P(math.cos(a), math.sin(a)) * wide * .5 * (1 if i == 0 else rng.uniform(.7, .95)); m = rng.normal(0, .06 * wide, 2); o = rng.normal(0, .14 * h, 2); g = h * rng.uniform(.8, 1.05); k = sum(map(len, co)); s = rng.choice((0, 1)); us = (u0 + w * s, u0 + w * (1 - s)); fa.append((k, k + 1, k + 2, k + 3))
            co.append(P((x + m[0] - e[0], y + m[1] - e[1], z), (x + m[0] + e[0], y + m[1] + e[1], z), (x + m[0] + e[0] + o[0], y + m[1] + e[1] + o[1], z + g), (x + m[0] - e[0] + o[0], y + m[1] - e[1] + o[1], z + g))); uv.append(P((us[0], v0), (us[1], v0), (us[1], v0 + d), (us[0], v0 + d))); col.append(np.tile([shade, shade * rng.uniform(.93, 1), shade * .9, 1.], (4, 1)))
    ring = lambda c, r, a, b: P(*[(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(a, b, max(3, round(abs(b - a) * r / .5)))]); ink = lambda lo, hi: float(np.exp(rng.uniform(math.log(lo), math.log(hi))))
    # water round the basins: dirt at the wall's foot; lime and damp are in the film
    for cx, cy in BASINS:
        for a in rng.uniform(0, 2 * math.pi, 3): gather(ring((cx, cy), BASIN + .012, a, a + rng.uniform(.4, 1.)), -1, 'grit_dark', .07, .8, 0.)
    x, y = G['DRAIN']; run = P((2.35, -57.98), (2.45, -58.6), (2.72, -59.2), (2.66, -59.9), (2.95, -60.6), (3.2, -61.2), (3.26, y + .27))      # a thin run to the grate, dried
    for s, w in ((1, .055), (-1, .075)): gather(run, s, 'grit_dark', w, .75, 0., .3, -1.2)
    for s in (1, -1): gather(P((x - .74, y + s * .265), (x + .74, y + s * .265)), s, 'grit_dark', .10, .9, 0., .3, -.8)
    # gum, spilled drinks, grease, cigarette ends where people stand
    for x, y, r, n in CROWD:
        for _ in range(int(n * 1.5)): lay(f'gum{rng.choice(3, p=(.40, .38, .22))}', *rng.normal((x, y), r * .75), min(.013 * math.exp(rng.exponential(.40)), .036), strength=rng.uniform(.45, .9))      # discs of 2 to 5 cm, mostly small
        for _ in range(rng.integers(0, 4)): lay('butt0' if rng.random() < .5 else 'butt1', *rng.normal((x, y), r), .0165)
    for x, y, r, n in ((6.7, -71.6, 1.3, 4), (-6.7, -71.2, 1.2, 3), (0, -66.2, 1.0, 2), (-35.5, -41.5, 1.2, 2), (38.9, -5.7, .5, 2), (41.6, 6.3, .4, 1), (-7.5, -93., .6, 2), (19., -86.5, .5, 1), (40.4, 17.6, 1.2, 1), (10.6, -58.6, 1., 1), (-9.8, 38.4, 1., 1)):
        for _ in range(n): lay('drink' if rng.random() < .62 else 'grease', *rng.normal((x, y), r), ink(.07, .42), strength=ink(.25, .95))
    # droppings under trees and lamps
    for x, y in [t for t in G.get('PLANTED', G['TREES']) if abs(t[0]) < 47] + [(-20.5, -47.3), (-20.5, -25.9), (-34.4, -49.8), (-34.4, -64.6)]:
        for _ in range(rng.choice((0, 1, 3, 5), p=(.45, .25, .2, .1)) if rng.random() < .8 else 0): t = rng.uniform(0, 6.3); r = rng.uniform(1.1, 2.6); lay('droppings', x + r * math.cos(t), y + r * math.sin(t), ink(.05, .16), strength=rng.uniform(.5, .95))
    # kerb step of the square, the tyres at its crossings, broken arrises
    line = G['offset'](G['RIM'], G['KO']); gather(line, -1, 'grit_dark', .13, 1., .006, 2., -.5); gather(line, -1, 'grit_pale', .15, .9, .012, 2., .9)
    along = G['ribbon'](G['RIM'], .1); normal = np.gradient(along, axis=0); normal = np.c_[-normal[:, 1], normal[:, 0]] / np.linalg.norm(normal, axis=1)[:, None]
    for (cx, cy), half in CROSSINGS:
        k = np.nonzero(np.hypot(*(along - (cx, cy)).T) < half)[0]
        for i in rng.choice(k, min(len(k), 5), False) if len(k) else (): p = along[i] + normal[i] * rng.uniform(.10, .30); lay('tyre', *p, rng.uniform(.07, .11), math.atan2(-normal[i][0], normal[i][1]), ink(.3, .95), long=rng.uniform(1.5, 3.2))
    # slabs broken across, the break filled with dirt (122)
    for x, y in ((17.0, -74.6), (12.6, -75.4), (-4.6, -75.), (-22.2, -41.5), (-22.2, -20.6), (22.9, 14.)):
        i = np.hypot(*(along - (x, y)).T).argmin(); d, a = rng.choice((.21, KO + KI * .5)), math.atan2(normal[i][1], normal[i][0]); lay('crack', *(along[i] + normal[i] * d), .5 * (KI if d > KO else KO) - .02, a + rng.normal(0, .06), whole=.70, bend=.03)
    for i in rng.choice(len(along), 340, False):
        p = along[i] + normal[i] * (KO + rng.uniform(-.09, -.03)); q = rng.random()
        if q < .16: lay(f'butt{rng.integers(0, 2)}', *p, .0165)
        elif q < .27 and -56 < p[1] < 30: weed(*(along[i] + normal[i] * (KO - .012)), ink(.022, .06))
    # the grating before the monument: soil and sand in its rim joint, broken slabs, grass
    if arc is not None:
        for s, off, name, w, k, g in ((-1, 0, 'grit_dark', .20, .8, .4), (1, 0, 'grit_dark', .14, .8, .5), (1, 0, 'grit_pale', .12, 1., -.8), (1, .5, 'grit_dark', .24, 1., -.8), (-1, .5, 'grit_dark', .20, .9, .1), (-1, 0, 'grit_pale', .40, 1., -1.2)): gather(G['offset'](arc, off), s, name, w, k, .002, 1., g)
        gather(arc[[-1, 0]], 1, 'grit_dark', .26, 1., .002, .8, -.8); gather(arc[[-1, 0]], -1, 'grit_pale', .40, 1., .002, .8, -.3)
        rim = G['ribbon'](arc, .05); out = np.gradient(rim, axis=0); out = np.c_[out[:, 1], -out[:, 0]] / np.linalg.norm(out, axis=1)[:, None]; grey = lambda lo, hi: np.full(3, rng.uniform(lo, hi))
        for i in rng.choice(len(rim), 40, False): side = rng.random() < .6; lay(f'chip{rng.integers(0, 2)}', *(rim[i] - out[i] * (.012 if side else .485)), ink(.03, .115), math.atan2(out[i][0], -out[i][1]) + (0 if side else math.pi), rng.uniform(.75, 1), whole=.6)
        for i in rng.choice(len(rim), 40, False): weed(*(rim[i] + out[i] * .006), ink(.022, .075))
        steel = lambda n: [p for p in np.c_[rng.uniform(1.4, 18, n * 3), rng.uniform(-25.4, -8.1, n * 3)] if G['inside'](np.asarray(arc), p[None])[0]][:n]
        for x, y in {(math.floor(x) + .5, 2 * math.floor(y / 2) + 1.) for x, y in steel(18)}: lay('flat', x + .01, y + .01, .5, math.pi / 2, rng.uniform(.04, .14), (.012, .012, .013), long=2.)      # single panels a little darker
        for i in rng.choice(len(rim), 6, False): lay('grease' if rng.random() < .4 else 'drink', *(rim[i] - out[i] * .25), rng.uniform(.08, .20), strength=rng.uniform(.3, .9))      # stains on the pale slabs
        edge_ = rim[rng.choice(len(rim), 22, False)] + rng.normal(0, .02, (22, 2)); edge_ = edge_ + out[[np.hypot(*(rim - p).T).argmin() for p in edge_]] * -1 * rng.uniform(.56, .95, (22, 1))
        for x, y in [*steel(26), *edge_]: k = rng.random(); lay(*((f'leaf{rng.integers(0, 2)}', x, y, rng.uniform(.026, .045)) if k < .55 else (f'butt{rng.integers(0, 2)}', x, y, .0165) if k < .8 else (f'gum{rng.integers(1, 3)}', x, y, rng.uniform(.014, .024))))
    # weeds where nobody walks: wall feet (018, 231), backs of the kiosks. Few big ones
    for x0, y0, x1, y1, n in ((38.58, -17.6, 38.58, -7.2, 13), (42.22, -17.6, 42.22, -7.2, 9), (39.3, -6.88, 41.4, -6.88, 6), (38.58, 7.7, 38.58, 14.9, 9), (42.22, 7.7, 42.22, 14.9, 8), (39.3, 7.38, 41.4, 7.38, 6), (5., -67.05, 8.3, -67.05, 6), (-1.7, -66.85, 1.7, -66.85, 6), (-8.4, -66.56, -5.1, -66.56, 6)):
        for t in np.clip(rng.normal(rng.uniform(.1, .9, 3)[rng.integers(0, 3, n)], .06), 0, 1): h = ink(.03, .09); clump(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h, h * rng.uniform(1.6, 3.2), f'clump{rng.integers(0, 2)}', math.atan2(y1 - y0, x1 - x0), 2)
        gather(P((x0, y0), (x1, y1)), -1 if (x0 < 40 and x0 == x1) == (y1 > y0) and x0 == x1 else 1, 'grit_dark', .09, 1., .003, .5, .1)
    up = math.pi / 2      # 018: a bush before the cabinet, dense grass between it and the wall, clumps along the wall's foot
    for x, y, h, w, kind, a, n in ((40.05, 6.80, .62, .66, 'bush', 0., 5), (39.62, 6.80, .17, .42, 'clump1', 0., 3), (40.35, 6.80, .15, .34, 'clump0', 0., 3), (39.24, 7.22, .36, .46, 'clump0', .3, 4), (39.02, 7.36, .24, .40, 'clump1', 0., 3), (41.33, 6.86, .14, .20, 'clump0', .5, 3), (38.55, 7.95, .15, .52, 'clump1', up, 3), (38.54, 8.75, .11, .36, 'clump0', up, 3), (38.55, 10.3, .10, .28, 'clump1', up, 3), (38.55, 11.3, .08, .24, 'clump0', up, 2), (38.55, 12.4, .12, .34, 'clump1', up, 3), (38.66, 7.52, .09, .18, 'clump0', 0., 2),
                                   (39.05, -6.86, .22, .38, 'clump1', 0., 3), (40.9, -6.28, .26, .34, 'clump0', 0., 3), (38.55, -8.3, .13, .40, 'clump0', up, 3), (38.55, -11.6, .09, .28, 'clump1', up, 2), (42.25, 8.5, .12, .34, 'clump1', up, 3), (42.25, -12.4, .10, .26, 'clump0', up, 2), (-5.6, -66.53, .13, .30, 'clump1', 0., 2), (7.7, -67.02, .10, .24, 'clump0', 0., 2)): clump(x, y, h, w, kind, a, n)
    for (cx, cy) in BASINS:
        for t in np.r_[rng.normal(.4, .5, 12), rng.normal(2.3, .5, 5), rng.normal(5.2, .4, 5)]: weed(cx + (BASIN + .008) * math.cos(t), cy + (BASIN + .008) * math.sin(t), ink(.016, .042))
    bpy.data.objects.remove(blots); bpy.data.meshes.remove(own); m = bpy.data.materials.get('calcada_blots'); m.name = 'old'; G['mesh']('calcada_blots', np.concatenate(co), fa, np.concatenate(uv), None, np.clip(np.concatenate(col), 0, 1), thin_film('calcada_blots', 'marks')); bpy.data.materials.remove(m)
    count = {o.name: len(o.data.loop_triangles) for o in coll.objects if o.data.calc_loop_triangles() is None}; print('WEAR triangles', before, 'to', sum(count.values()), {k: v for k, v in count.items() if 'repairs' in k or 'blots' in k}, 'gum taken away', len(gone), 'repairs', made)


def shine():
    """After the GLB is written: glTF cannot say that _ROUGH multiplies the roughness, the browser does it by itself, Blender needs the nodes."""
    for m in {o.data.materials[0] for o in bpy.data.objects if o.type == 'MESH' and '_ROUGH' in o.data.attributes}:
        nt = m.node_tree; r = nt.nodes['Principled BSDF'].inputs['Roughness']; old = r.links[0].from_socket; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = '_ROUGH'; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(old, mu.inputs[0]); nt.links.new(at.outputs['Fac'], mu.inputs[1]); nt.links.new(mu.outputs[0], r)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
