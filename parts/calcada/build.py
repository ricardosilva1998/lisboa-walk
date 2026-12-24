# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Calcada of the Rossio corner: wave paving, west pavement, kerbs.
blender -b --factory-startup -P parts/calcada/build.py [-- --px 2048] [--tex]   (--tex remakes the textures; they are made when missing)"""
import ast, json, math, pathlib, sys
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
bpy.ops.wm.read_factory_settings(use_empty=True)
import stones
L = json.loads((HERE.parent.parent / 'layout.json').read_text()); arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if '--tex' in arg or len(list((HERE / 'tex').glob('*.webp'))) < 19: stones.main(int(arg[arg.index('--px') + 1]) if '--px' in arg else 4096)

Z0 = L['ground_z']['pavement_and_square']; FX, FY = L['fountain_south']['centre']; FR = L['fountain_south']['basin_outer_radius']
SX0, SX1 = L['square_paving']['x']; SY0, SY1 = L['square_paving']['south_edge_y'], 74.; PX0, PX1 = L['west_pavement']['x']; PY0, PY1 = L['corner']['y'][0], 74.
CORNER_X, CORNER_Y = L['corner']['x'][1], L['corner']['y'][1]
KW, KO, KI, STEP = .42, .42, .55, .065        # west kerb; square: outer (lower) and inner slab course and the step between them (photos 122, 184)
KS = KO + KI; PIT = .85                       # half size of the flat ground kept for the surround at a tree (trees_lamps)
DRAIN = [3.3, -61.9]                          # grate in front of the fountain (photo 231)
FINE_Y = CORNER_Y + 1.2                       # fine mesh and short slabs end here, north of the tree at y -27.9
TREES = L['trees'] + L['trees_second_row']['at']
rng = np.random.default_rng(1974)
smooth = stones.smooth


def waves(seed, lo, hi, n=16):
    """Smooth random field in metres with unit variance, defined everywhere."""
    r = np.random.default_rng(seed); k = 2 * np.pi / np.exp(r.uniform(np.log(lo), np.log(hi), n)); a = r.uniform(0, 2 * np.pi, n); p = r.uniform(0, 2 * np.pi, n)
    kx, ky = k * np.cos(a), k * np.sin(a); return lambda x, y: sum(np.sin(x * kx[i] + y * ky[i] + p[i]) for i in range(n)) / math.sqrt(n / 2)


def outline():
    """Outer kerb line of the square, counterclockwise from the north-west: straight as in layout.json, corners rounded as in the OSM kerb way 696491835 (photos 122, 184)."""
    way = next(l for l in (HERE.parent.parent / 'reference/osm-local.txt').read_text().splitlines() if l.startswith('W 696491835')); q = np.array(ast.literal_eval(way[way.rindex('}') + 1:].strip()))   # map text is data, never code
    q[:, 1] += (SY0 + 76.0) * np.clip((-63 - q[:, 1]) / 12, 0, 1); low = q[:, 1] < -62; west, east = q[low & (q[:, 0] < -11)], q[low & (q[:, 0] > 11)]   # eased onto the layout's south edge
    west = west[np.argsort(-west[:, 1])]; east = east[np.argsort(east[:, 1])]; west = west[west[:, 0] > SX0 + .05]; east = east[east[:, 0] < SX1 - .3]
    c = np.concatenate([[(SX0, SY1), (SX0, -61.)], west, [(-9., SY0), (10., SY0)], east, [(SX1, -60.), (SX1, SY1)]]).astype(float)
    c = c[np.r_[True, np.linalg.norm(np.diff(c, axis=0), axis=1) > .05]]; at = lambda c, t: np.c_[np.interp(t, d, c[:, 0]), np.interp(t, d, c[:, 1])]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = np.linspace(0, d[-1], int(d[-1] / .2)); f = at(c, t); w = np.exp(-.5 * (np.arange(-20, 21) * .2 / 1.1) ** 2); w /= w.sum()   # smooth over about 1 m
    f[20:-20] = np.stack([np.convolve(f[:, i], w, 'valid') for i in (0, 1)], 1); f[:, 1] = np.maximum(f[:, 1], SY0); bend = np.where(f[:, 1] < -58)[0]; c = np.concatenate([f[:1], f[bend[0]:bend[-1]:3], f[-1:]])
    return c


def offset(c, d):   # d metres to the left, which is inside
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return c + np.c_[-t[:, 1], t[:, 0]] * d


RIM = outline()                                # kerb lines: lists of points with the paving on their left
WEST = np.array([(PX1, PY0), (PX1, PY1)], float)


def inset(x, y):
    """Distance from the outer kerb line."""
    x, y = np.atleast_1d(x), np.atleast_1d(y); a, b = RIM[:-1], RIM[1:]; e = b - a; L2 = (e ** 2).sum(1); d = np.full(len(x), 1e9)
    for i in range(len(a)):
        t = np.clip(((x - a[i, 0]) * e[i, 0] + (y - a[i, 1]) * e[i, 1]) / L2[i], 0, 1); d = np.minimum(d, np.hypot(x - a[i, 0] - t * e[i, 0], y - a[i, 1] - t * e[i, 1]))
    return d


def inside(poly, p):
    a, b = poly, np.roll(poly, -1, 0); c = np.zeros(len(p), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: c ^= ((y0 > p[:, 1]) != (y1 > p[:, 1])) & (p[:, 0] < (x1 - x0) * (p[:, 1] - y0) / (y1 - y0) + x0)
    return c


W_big, W_mid, W_u, W_v = waves(1, 4, 11), waves(2, 1.3, 3.2), waves(3, 5, 13), waves(4, 5, 13)
T_big, T_mid, T_small, T_hue = waves(5, 6, 18), waves(6, 1.6, 4.5, 24), waves(7, .7, 1.6, 30), waves(8, 3, 12)
DIPS = [(x, y, rng.uniform(.35, .8), rng.uniform(.006, .014)) for x, y in zip(rng.uniform(SX0 + 1, CORNER_X, 26), rng.uniform(SY0 + 1, CORNER_Y, 26))] + \
       [(x, y, rng.uniform(.3, .6), rng.uniform(.005, .010)) for x, y in zip(rng.uniform(-43, -34.5, 14), rng.uniform(PY0 + 1, CORNER_Y, 14))]


def lowered(x, y):
    """Dropped kerb of the west pavement at the crossing (y -77.4 to -74.2 in the road part): 8.5 cm down, 1.2 m ramps. The kerb line itself does not move."""
    return .085 * np.clip((-73. - y) / 1.2, 0, 1) * np.clip((x - (PX1 - KW - 1.2)) / 1.2, 0, 1) * (x < -30)


def height(x, y):
    """Ground height: old paving rolls by 1 to 2 cm, but meets kerbs, basin and facade on the layout's level."""
    sq = np.reshape(inset(np.ravel(x), np.ravel(y)), np.shape(x)); e = np.where(x > -30, np.minimum(sq - KS, SY1 - y), np.minimum(PX1 - KW - x, x - PX0 - 1))
    e = np.minimum(e, np.hypot(x - FX, y - FY) - FR)
    for tx, ty in TREES + [DRAIN]: e = np.minimum(e, np.maximum(abs(x - tx), abs(y - ty)) - PIT - .3)
    z = .0072 * W_big(x, y) + .0026 * W_mid(x, y)
    for dx, dy, r, d in DIPS: z = z - d * np.exp(-((x - dx) ** 2 + (y - dy) ** 2) / r ** 2)
    return Z0 + z * smooth(0, 1.1, e) - lowered(x, y)


def tone(x, y, square):
    """Large-scale wear and dirt as vertex colour (multiplies the base colour, 1 = clean and worn)."""
    v = .90 + .040 * T_big(x, y) + .045 * T_mid(x, y) + .034 * T_small(x, y); h = .011 * T_hue(x, y)
    st = smooth(1.35, 2.4, T_mid(x + 40, y) + .5 * T_small(x, y + 40)); v = v - .06 * st   # old spills, faint: stains in the photos are small and dark (027, 231)
    if square:
        r = np.hypot(x - FX, y - FY) - FR; ang = np.arctan2(y - FY, x - FX)
        v = v - .30 * np.exp(-np.maximum(r, 0) / .10) - .10 * np.exp(-np.maximum(r, 0) / .7) * (1 + .6 * np.sin(ang * 5 + 1) * np.sin(ang * 3))   # splash and moss ring
        v = v - .20 * np.exp(-np.maximum(inset(x, y) - KS, 0) / .16)
        wet = smooth(.1, .9, .5 + .45 * np.sin(ang * 7 + 2 * T_mid(x, y)) + .3 * T_small(x, y) - np.maximum(r, 0) / 1.1); v = v - .13 * wet                 # spray darkens the ring unevenly
        h = h - .03 * np.exp(-np.maximum(r, 0) / .35)
        lane = np.exp(-((x - 10.5 - .8 * np.sin(y * .12)) / 2.2) ** 2) + np.exp(-((x + 13 + np.sin(y * .1)) / 2) ** 2); v = v + .055 * lane
    else:
        v = v - .14 * np.exp(-np.maximum(PX1 - KW - x, 0) / .14) - .10 * np.exp(-np.abs(x + 42.6) / .2) + .05 * np.exp(-((x + 40.6) / 1.1) ** 2) - .05 * np.exp(-((x + 36) / 1.2) ** 2)
    v = np.clip(v, .38, 1); return np.clip(np.stack([v * (1 + h), v, v * (1 - 1.5 * h), np.ones_like(v)], 1), 0, 1)


def material(name, tex, colour_attr=True, alpha=False, normal=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .4

    def img(suffix, data):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(HERE / 'tex' / f'{tex}_{suffix}.webp'), check_existing=True)
        if data: n.image.colorspace_settings.name = 'Non-Color'
        return n
    c = img('color', False); out = c.outputs[0]
    if colour_attr:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'
        nt.links.new(out, mx.inputs[6]); nt.links.new(a.outputs[0], mx.inputs[7]); out = mx.outputs[2]
    nt.links.new(out, b.inputs['Base Color'])
    if alpha:
        nt.links.new(c.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .7; m.surface_render_method = 'BLENDED'; return m
    r = img('rough', True); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
    n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value = normal; nt.links.new(img('normal', True).outputs[0], n.inputs[1]); nt.links.new(n.outputs[0], b.inputs['Normal']); return m


coll = bpy.data.collections.new('calcada'); bpy.context.scene.collection.children.link(coll); report = {}


def mesh(name, co, faces, uv, lm, col, mat, flat=False):
    """uv, lm and col are per vertex. Smooth shading."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, c)) for c in co], [], [tuple(map(int, f)) for f in faces]); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi)
    for nm, a in (('UVMap', uv), ('lightmap', lm)):
        if a is not None: me.uv_layers.new(name=nm).data.foreach_set('uv', np.asarray(a, np.float32)[vi].ravel())
    if col is not None: at = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER'); at.data.foreach_set('color', np.asarray(col, np.float32)[vi].ravel())
    me.materials.append(mat); me.validate(); me.update(); (me.shade_flat if flat else me.shade_smooth)(); ob = bpy.data.objects.new(name, me); coll.objects.link(ob); me.calc_loop_triangles(); report[name] = len(me.loop_triangles); return ob


def norm01(p): lo, hi = p.min(0), p.max(0); return .002 + .996 * (p - lo) / (hi - lo).max()          # keeps the aspect


def wave_uv(x, y):
    """Crest line and a band edge on the fountain centre; the hand-laid pattern wanders a few cm."""
    return np.stack([(x - FX + .045 * W_u(x, y)) / stones.WAVE_TILE[0], (y - FY + .035 * W_v(x, y)) / stones.WAVE_TILE[1]], 1)


def lines(*parts):   # (start, stop, step) pieces joined
    return np.unique(np.round(np.concatenate([np.linspace(a, b, max(2, round((b - a) / s) + 1)) for a, b, s in parts]), 4))


def square():
    rim = offset(RIM, KS - .02); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rim, axis=0), axis=1))]; at = [0.]
    while at[-1] < d[-1]: at.append(at[-1] + (.3 if np.interp(at[-1], d, rim[:, 1]) < CORNER_Y and np.interp(at[-1], d, rim[:, 0]) < CORNER_X + 2 else 1.))
    at[-1] = d[-1]; rim = np.c_[np.interp(at, d, rim[:, 0]), np.interp(at, d, rim[:, 1])]
    xs = lines((SX0 + KS, CORNER_X + 2, .30), (CORNER_X + 2, SX1, .9)); ys = lines((SY0 + KS, CORNER_Y, .30), (CORNER_Y, -8, .8), (-8, SY1, 2.2))
    X, Y = np.meshgrid(xs, ys); g = np.stack([X.ravel(), Y.ravel()], 1); g = g[(np.hypot(g[:, 0] - FX, g[:, 1] - FY) > FR + .52) & inside(rim, g) & (inset(g[:, 0], g[:, 1]) > KS + .12)]
    pts = [g, rim]; n = len(g) + len(rim); edges = [(i, i + 1) for i in range(len(g), n - 1)] + [(n - 1, len(g))]; seg = 144
    for r in (FR, FR + .06, FR + .16, FR + .34):
        a = np.arange(seg) / seg * 2 * np.pi; pts.append(np.stack([FX + r * np.cos(a), FY + r * np.sin(a)], 1)); edges += [(n + i, n + (i + 1) % seg) for i in range(seg)]; n += seg
    p = np.concatenate(pts); co, _, fa, *_ = delaunay_2d_cdt([tuple(q) for q in p], edges, [], 0, 1e-6); co = np.array(co)
    mid = np.array([co[list(f)].mean(0) for f in fa]); fa = [f for f, k in zip(fa, inside(rim, mid) & (np.hypot(mid[:, 0] - FX, mid[:, 1] - FY) > FR)) if k]
    x, y = co.T; z = height(x, y) - .005 * (inset(x, y) < KS - .01); ring = [i for i in range(len(co)) if abs(np.hypot(x[i] - FX, y[i] - FY) - FR) < 1e-3]
    ring.sort(key=lambda i: math.atan2(y[i] - FY, x[i] - FX)); k = len(co)                # small skirt so no gap shows at the basin
    co3 = np.r_[np.c_[x, y, z], np.c_[x[ring], y[ring], np.full(len(ring), Z0 - .06)]]
    fa = [tuple(f) for f in fa] + [(ring[i], ring[(i + 1) % len(ring)], k + (i + 1) % len(ring), k + i) for i in range(len(ring))]
    x, y = co3[:, 0], co3[:, 1]; inn = np.r_[np.zeros(k), np.full(len(ring), .06)]; d = np.hypot(x - FX, y - FY); lm = np.c_[x - (x - FX) / d * inn, y - (y - FY) / d * inn]   # skirt unfolds into the hole
    used = np.zeros(len(co3), bool); used[[i for f in fa for i in f]] = True; new = np.cumsum(used) - 1; fa = [tuple(new[i] for i in f) for f in fa]
    co3, lm, x, y = co3[used], lm[used], x[used], y[used]
    return mesh('calcada_square', co3, fa, wave_uv(x, y), norm01(lm), tone(x, y, True), material('calcada_wave', 'wave'))


def pavement_strip(name, x0, x1, u0, vshift, mat, uv=None):
    xs = lines((x0, x1, .3)); ys = lines((PY0, FINE_Y, .3), (FINE_Y, PY1, 2.2)); X, Y = np.meshgrid(xs, ys); x, y = X.ravel(), Y.ravel(); nx = len(xs); T = stones.PLAIN_TILE[0]
    f = [(i + j * nx, i + 1 + j * nx, i + 1 + (j + 1) * nx, i + (j + 1) * nx) for j in range(len(ys) - 1) for i in range(nx - 1)]
    t = uv(x, y) if uv else np.c_[(x - x0 + u0 + .02 * W_u(x, y)) / T, (y + vshift + .02 * W_v(x, y)) / T]
    return mesh(name, np.c_[x, y, height(x, y) - (.004 if uv else 0) - .005 * (x > PX1 - KW)], f, t, norm01(np.c_[x, y]), tone(x, y, False), mat)


def slabs(name, items, follow=True, lift=0., tint=(1, 1, 1), side='joint'):
    """Cut stone slabs, flat with a 3 mm arris and nearly flush dirt joints of 3 to 8 mm, uneven in width (122, 184). Each item: origin xy, along unit xy, length, across unit xy, width, drop at the outer side (t = 0),
    and for curves how much each end leans per metre of width. A slab carries the joint at its start and, with side 'joint', along t = 0; its far edges are 12 mm skirts that close the joint of the next slab.
    With a drop, t = 0 is a kerb face with a worn arris. side 'skirt': the long edges are left to the edge decals."""
    co, fa, uv, lm, col, items = [], [], [], [], [], list(items); T = stones.LIOZ_TILE[0]; JD = .002; P = lambda s, t: np.array((ox + ax * s + bx * t, oy + ay * s + by * t))
    high = max(w + d + .08 for _, _, _, _, w, d, *_ in items); wide = math.sqrt(sum(i[2] + .07 for i in items) * high) + 4; cx = cy = 0.
    for (ox, oy), (ax, ay), ln, (bx, by), w, drop, *lean in items:
        k0, k1 = lean or (0, 0); near = oy < FINE_Y and ox < CORNER_X + 2; k = len(co); mx, my = ox + ax * ln / 2 + bx * w / 2, oy + ay * ln / 2 + by * w / 2
        free = not any(abs(mx - x) < PIT + .3 and abs(my - y) < PIT + .3 for x, y in TREES)       # slabs under a tree surround lie exactly level (joints are cut at its edge, see strip)
        tilt = rng.uniform(-.0015, .0015, 2) * free; q = rng.uniform(0, .005 if drop else .0015) * free; jw = rng.uniform(.005, .008) if drop else rng.uniform(.002, .005); taper = rng.uniform(-.5, .5) * jw; dirt = np.array([.20, .175, .15]) * rng.uniform(.7, 1.25)
        p = rng.random() ** 1.3; c0 = rng.uniform(*((.70, 1.16) if drop else (.74, 1.12) if side == 'joint' else (.88, 1.05))) * (1 - p * np.array([0, .09, .17])) * tint; us, vs = rng.uniform(0, 1, 2); turn = rng.random() < .5   # tone from cream to pink, slab by slab (122)
        if cx + ln > wide: cx, cy = 0., cy + high
        # rows along the slab: (place, height, kind, wear of the kerb arris in metres); kind 0 top, 1 arris, 2 joint dirt or skirt, 3 foot of the kerb face, 4 dirty edge against the paving
        mids = [(ln * rng.uniform(.35, .65), 0, 0, 0)] if follow and ln > 1 else []
        w0, w1 = [rng.uniform(.015, .045) if drop and rng.random() < .25 else rng.uniform(0, .008) for _ in (0, 1)]   # one corner in four is broken off
        if drop and near:                   # the arris wanders and is chipped all along, each stone more or less (122, 187); the top is dirty towards the joints
            rough = rng.uniform(.3, 1); mids = [(t, 0, 0, rough * rng.uniform(0, .012)) for t in np.arange(.16, ln - .12, .19) + rng.uniform(-.04, .04)]
            for _ in range(rng.choice((0, 1, 2), p=(.55, .35, .10))):       # few breaks, each a different size and rounded: a sharp notch on every stone reads as a saw
                h = rng.uniform(.035, .12); t = rng.uniform(.08 + h, ln - .08 - h) if ln > .2 + 2 * h else ln / 2; dp = h * rng.uniform(.16, .32); lean_ = rng.uniform(-.2, .2)
                mids = [m for m in mids if abs(m[0] - t) > h + .02] + [(t + (o + lean_ * (1 - o * o)) * h, 0, 0, dp * k_ + rng.uniform(0, .002)) for o, k_ in ((-1, .05), (-.7, .55), (-.25, .95), (.25, 1), (.7, .6), (1, .05))]
            mids = [(jw + .02, 0, 0, w0 * .72), (jw + .05, 0, 0, w0 * .25)] + sorted(m for m in mids if jw + .06 < m[0] < ln - .06) + [(ln - .05, 0, 0, w1 * .25), (ln - .02, 0, 0, w1 * .72)]
        elif near: JOINTS.extend([(P(jw / 2, 0), P(jw / 2, w))] + ([(P(0, jw / 2), P(ln, jw / 2))] if side == 'joint' else []))   # grit lies in these joints
        S = [(0, -.012, 2, w0), (0, -JD, 2, w0), (jw, -JD, 2, w0), (jw + .003, 0, 1, w0)] + mids + [(ln - .003, 0, 1, w1), (ln, -.012, 2, w1)] if near else [(0, 0, 0, 0), (ln, 0, 0, 0)]   # skirts at both ends: stones stand 2 to 4 mm proud of each other without open gaps
        push = rng.uniform(0, .006) if drop and near else 0   # kerb stones stand a little out of line, never beyond the kerb line
        prof = ([(0, -drop, 3), (0, -.009, 0), (.010, 0, 1), (.075, 0, 0), (w - .04, 0, 0), (w - .003, 0, 4)] if drop else [(0, -.012, 2), (0, -JD, 2), (jw, -JD, 2), (jw + .003, 0, 1), (w - .003, 0, 1)] if side == 'joint' else [(0, -.012, 2), (.003, 0, 1), (w - .003, 0, 1)]) + [(w, -.012, 2)]
        arc, run = [np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(v, v[1:])])] for v in (prof, S)]; M, n = len(S), len(prof)   # unfolded lengths for the light map
        for r, (s_, sz, sk, wear) in enumerate(S):
            for i, ((t, tz, tk), ar) in enumerate(zip(prof, arc)):
                f = s_ / ln; dz = min(sz, tz); kind = max(sk, tk); js = 0.
                if drop and i < 3: t, dz = t + push + wear * (i == 2), dz - wear * .8 * (i == 1)
                elif near and free and sk == 1 and tk == 1 and rng.random() < .25: js, t, dz = rng.uniform(.004, .014) * (1 if f < .5 else -1), t + rng.uniform(.004, .014) * (1 if t < w / 2 else -1), -rng.uniform(.002, .005)   # a corner knocked off
                s1 = s_ + js + t * ((1 - f) * k0 + f * k1) + (taper * t / w if near and r in (2, 3) else 0); co.append((ox + ax * s1 + bx * t, oy + ay * s1 + by * t, lift + q + tilt[0] * (f - .5) + tilt[1] * (t / w - .5) + dz))
                a, b = (s_, ar) if not turn else (ar, s_); uv.append((us + a / T, vs + b / T)); lm.append((cx + run[r], cy + ar))
                col.append((*(dirt if kind == 2 else c0 * (.3 if kind == 3 else rng.uniform(.5, .75) if kind == 4 else (rng.uniform(.5, .85) if drop else rng.normal(.95, .04)) if kind == 1 else rng.normal(1, .10 if drop else .025))), 1))
        fa += [(k + i * n + m, k + (i + 1) * n + m, k + (i + 1) * n + m + 1, k + i * n + m + 1) for i in range(M - 1) for m in range(n - 1)]; cx += run[-1] + .03
        mid = np.mean(co[k:], 0)
        for f in range(len(fa) - (M - 1) * (n - 1), len(fa)):                       # upward faces up, vertical faces outwards
            c = np.array([co[i] for i in fa[f]]); nrm = np.cross(c[1] - c[0], c[2] - c[0]); flat = abs(nrm[2]) < .05 * np.linalg.norm(nrm)
            if (nrm @ (c.mean(0) - mid) < 0) if flat else nrm[2] < 0: fa[f] = fa[f][::-1]
    co, col = np.array(co), np.array(col); x, y = co[:, 0], co[:, 1]; co[:, 2] += height(x, y) if follow else Z0 - lowered(x, y); col[:, :3] *= .62 + .42 * tone(x, y, x[0] > -30)[:, 1:2]
    return mesh(name, co, fa, uv, norm01(np.array(lm)), np.clip(col, 0, 1), KERB if items[0][5] else LIOZ, flat=True)


def course(line, d, w, drop, lo, hi):
    """Kerb slabs along a kerb line, d metres inside it, each end cut to the joint line."""
    c = offset(line, d); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; P = lambda t: np.array([np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])]); at = [0.]
    while at[-1] < s[-1] - lo:
        x, y = P(at[-1]); bend = y < -60; at.append(at[-1] + (rng.uniform(lo, 1.1 if y < -61 and abs(x) > 9 else hi) if (y < FINE_Y and x < CORNER_X + 2) or bend else 4.))   # shorter on the rounded corners
    p = np.array([P(t) for t in at]); a = np.diff(p, axis=0); ln = np.linalg.norm(a, axis=1); a /= ln[:, None]; ang = np.unwrap(np.arctan2(a[:, 1], a[:, 0])); half = np.r_[0, np.tan(np.diff(ang) / 2), 0]
    return [(tuple(p[i]), tuple(a[i]), ln[i], (-a[i, 1], a[i, 0]), w, drop, half[i], -half[i + 1]) for i in range(len(a))]


def run(a, b, lo, hi):   # slab lengths that fill a..b
    out = []; t = a
    while t < b - 1e-6:
        ln = rng.uniform(lo, hi) if t < FINE_Y else 4.
        if b - t - ln < lo * .6: ln = b - t
        out.append((t, ln)); t += ln
    return out


LIOZ = material('calcada_lioz', 'lioz'); KERB = material('calcada_kerb', 'kerb'); JOINTS = []
square()
plain = material('calcada_plain', 'plain')
# west pavement, facade to road: slabs, drain, calcada, slab strip, calcada, slab strip, calcada with dashes, kerb (photos 188, 187, 295)
XS = dict(face=PX0 - .05, drain=(-42.75, -42.45), a=(-42.45, -41.00), s1=(-41.00, -40.58), b=(-40.58, -39.53), s2=(-39.53, -39.11), c=(-39.11, PX1 - KW))
pavement_strip('calcada_pavement_a', *XS['a'], 2.9, 1.7, plain); pavement_strip('calcada_pavement_b', *XS['b'], 4.6, 4.9, plain); pavement_strip('calcada_pavement_c', XS['c'][0], XS['c'][1] + .02, 0, 0, plain)
d0 = XS['drain'][0]; pavement_strip('calcada_drain', *XS['drain'], 0, 0, material('calcada_grate', 'grate'), uv=lambda x, y: np.c_[y / .6, (x - d0) / .3])
N = (0., 1.); E = (1., 0.); W = (-1., 0.)
cuts = [PY0] + sorted(ty + d for tx, ty in TREES if XS['s1'][0] - PIT < tx < XS['s2'][1] + PIT for d in (-PIT - .3, PIT + .3)) + [PY1]   # joints at the edge of the level ground of each tree
strip = lambda x0, x1, lo, hi: [((x0, t), N, ln, E, x1 - x0, 0) for a, b in zip(cuts, cuts[1:]) for t, ln in run(a, b, lo, hi)]
def across(y0, w):                           # by the facade the courses run towards the wall, joints staggered (295)
    t = XS['face']; out = []
    while t < d0 - 1e-6:
        ln = d0 - t if d0 - t < 1.1 or y0 > FINE_Y else rng.uniform(.55, .95) * (1 if out else rng.uniform(.5, 1)); out.append(((t, y0), E, ln, N, w, 0)); t += ln
    return out


slabs('calcada_slabs_facade', [s for t, w in run(PY0, PY1, .58, .64) for s in across(t, w)], tint=(.66, .65, .64))
slabs('calcada_slabs_strips', strip(*XS['s1'], .7, 1.6) + strip(*XS['s2'], .7, 1.6), tint=(.87, .82, .81), side='skirt')   # pink-cream, about 5 % darker than the white stones (294, 295)
# kerbs: outer side (t = 0) towards the road, going down to 6 cm below it
drop = Z0 + .06
slabs('calcada_kerb_west', course(WEST, 0, KW, drop, .55, 1.7), follow=False, tint=(.88, .95, 1.04))   # greyer than the square's kerb, a little lighter than its pavement (187)
# square: the outer course lies one step lower than the paving
slabs('calcada_kerb_square', course(RIM, 0, KO + .05, drop - STEP, .55, 1.7), follow=False, lift=-STEP)   # 5 cm wider than seen: on the corners it runs on under the straight slabs of the inner course
slabs('calcada_kerb_square_inner', course(RIM, KO, KI, STEP + .03, .55, 1.7), follow=False)
# drain in front of the fountain (231); the tree surrounds are built by trees_lamps, the paving runs on flat under them
x, y = DRAIN; gw, gh = stones.DRAIN_SIZE; co = [(x + a * gw / 2, y + b * gh / 2, Z0 + .004) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; xy = np.array(co)[:, :2]
mesh('calcada_grate_square', co, [(0, 1, 2, 3)], (xy - xy[0]) / (gw, gh), norm01(xy), np.ones((4, 4)), material('calcada_drain_square', 'drain'))


def ribbon(line, step=.3):   # points every `step` along a line of points
    line = np.asarray(line, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; t = np.r_[np.arange(0, max(d[-1] - step / 2, 1e-9), step), d[-1]]; return np.c_[np.interp(t, d, line[:, 0]), np.interp(t, d, line[:, 1])]


def surface():
    """Height of the highest face over a point, from the finished meshes: slabs are flat and tilted, so the ground formula is up to 2 cm off there."""
    co, fa = [], []
    for ob in coll.objects: k = len(co); co += [v.co[:] for v in ob.data.vertices]; fa += [tuple(k + i for i in p.vertices) for p in ob.data.polygons]
    tree = BVHTree.FromPolygons(co, fa); top = lambda x, y: (tree.ray_cast((x, y, 1), (0, 0, -1))[0] or (0, 0, -9))[2]   # -9: beside the paving
    def high(x, y, r): z = max(top(x + a * r, y + b * r) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (.7, -.7), (-.7, .7), (-.7, -.7))); return z if z > -9 else Z0 - float(lowered(x, y))
    return high


def blots(name, spots, edges, scuffs):
    """Everything laid flat on the stones with a cut-out texture. Spots: gum, droppings, leaves and pit clusters. Edges: the open, uneven dirt joint where cut slabs meet the small stones (294),
    a ribbon along each (line of points, +1 when the stones are on its left, else -1; 0 = soft dirt on both sides, for the joints between slabs and the foot of the wall (295); width as a fraction). Scuffs: tyre marks on the face and arris of the west kerb (187), each (y, length)."""
    co, fa, uv = [], [], []; ground = surface()
    for x, y, r, kind in spots:
        a = rng.uniform(0, 6.3); cv, cu = divmod(int(rng.choice(stones.CELLS[kind])), 4); k = len(co); z = ground(x, y, r * 1.2) + .0015
        for v in (-1, 1):
            for u in (-1, 1): co.append((x + r * (u * math.cos(a) - v * math.sin(a)), y + r * (u * math.sin(a) + v * math.cos(a)), z)); uv.append((cu / 4 + (u + 1) / 8, cv / 4 + (v + 1) / 8))
        fa.append((k, k + 1, k + 3, k + 2))
    EL, EW, EA = stones.EDGE
    for line, sg, wd in edges:
        t = np.gradient(line, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nl = np.c_[-t[:, 1], t[:, 0]] * (sg or 1); lane, ea = (0, EA) if sg else (2, EW / 2); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))] + rng.uniform(0, 40) * EL; which = lane + rng.integers(0, 2, int(d[-1] / 2.4) + 2)
        for j in range(len(line) - 1):
            v0 = which[int(d[j] / 2.4)] / 16 + .5; k = len(co)                   # one of the two strips for every 2.4 m
            for i in (j, j + 1):
                for off, v in ((-ea, v0), (EW - ea, v0 + 1 / 16)): q = line[i] + nl[i] * off * wd; co.append((*q, ground(*q, .012) + .002)); uv.append((d[i] / EL / wd, v))
            fa.append((k, k + 2, k + 3, k + 1) if sg >= 0 else (k, k + 1, k + 3, k + 2))
    cv, cu = divmod(stones.CELLS['scuff'][0], 4)
    for y, ln in scuffs:
        k = len(co); a, b = sorted(rng.uniform(.04, .96, 2)); b = max(b, a + .25); a, b = (a, b) if rng.random() < .5 else (b, a); up = rng.uniform(.45, 1)   # another piece of the scuff each time
        for i, yy in enumerate((y, y + ln)):
            for x, z, v in ((PX1 + .0015, -.09, .04), (PX1 + .0015, -.004, .70), (PX1 - .012, 0, .82), (PX1 - .04, 0, .96)): co.append((x, yy, ground(x, yy, .02) + .002 if x < PX1 else z + Z0 - float(lowered(x, yy)))); uv.append(((cu + np.clip((a, b)[i], .02, .98)) / 4, (cv + v * up) / 4))
        fa += [(k + i, k + 4 + i, k + 5 + i, k + 1 + i) for i in range(3)]
    m = material('calcada_blots', 'decals', colour_attr=False, alpha=True); return mesh(name, co, fa, uv, None, None, m)


def scatter(n, x0, x1, y0, y1, kind, r0, r1):
    x, y = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n); ok = (np.hypot(x - FX, y - FY) > FR + .5) & ((x < -30) | (inset(x, y) > KS + .4)) & np.all([np.maximum(abs(x - a), abs(y - b)) > PIT + .5 for a, b in TREES], 0) & (rng.random(n) < smooth(-1.4, 1.2, T_mid(x, y + 20))); return [(a, b, rng.uniform(r0, r1), kind) for a, b in zip(x[ok], y[ok])]


along = lambda x: np.c_[np.full(2, x), (PY0, FINE_Y)]; rim = ribbon(offset(RIM, KS)); rim = rim[(rim[:, 1] < CORNER_Y) & (rim[:, 0] < CORNER_X + 2)]
blots('calcada_blots', scatter(1500, SX0 + 1.1, CORNER_X, SY0 + 1, CORNER_Y, 'gum', .010, .024) + scatter(1300, -46.4, -34.1, PY0 + .2, CORNER_Y, 'gum', .010, .026) + scatter(110, SX0 + 1, CORNER_X, SY0 + 1.3, CORNER_Y, 'drop', .02, .05)
      + scatter(90, -46.5, XS['drain'][0] - .2, PY0 + .3, CORNER_Y, 'pits', .08, .17) + scatter(260, -46.3, -34, PY0 + .2, CORNER_Y, 'leaf', .028, .048) + scatter(60, SX0 + 1, -15, SY0 + 1, CORNER_Y, 'leaf', .028, .048),
      [(ribbon(along(XS['s1'][0])), 1, 1), (ribbon(along(XS['s1'][1])), -1, 1), (ribbon(along(XS['s2'][0])), 1, 1), (ribbon(along(XS['s2'][1])), -1, 1), (ribbon(along(PX1 - KW)), 1, 1), (rim, 1, 1)]
      + [(ribbon(j, 1.), 0, rng.uniform(.5, 1.7)) for j in JOINTS if rng.random() < .8] + [(ribbon(along(PX0 + .01)), 0, 3.2), (ribbon(along(XS['drain'][0])), 0, 1.6)],
      [(y, rng.uniform(.2, .6)) for y in rng.uniform(PY0 + .5, CORNER_Y, 26)])


def overlaps(ob, n=4096):
    """Light map pixels claimed by more than one triangle (pixel centres, triangles shrunk a little)."""
    me = ob.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['lightmap'].data.foreach_get('uv', uv); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('loops', t)
    p = uv.reshape(-1, 2)[t].reshape(-1, 3, 2) * n; assert p.min() >= 0 and p.max() <= n, ob.name; grid = np.zeros((n, n), np.uint8); p = p.mean(1, keepdims=True) + (p - p.mean(1, keepdims=True)) * .97
    for a, b, c in p:
        lo, hi = np.floor(np.minimum(np.minimum(a, b), c)).astype(int), np.ceil(np.maximum(np.maximum(a, b), c)).astype(int); X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5)
        s = [(q[0] - o[0]) * (Y - o[1]) - (q[1] - o[1]) * (X - o[0]) for o, q in ((a, b), (b, c), (c, a))]; grid[lo[1]:hi[1], lo[0]:hi[0]] += np.all([v > 0 for v in s], 0) | np.all([v < 0 for v in s], 0)
    return int((grid > 1).sum())


for ob in coll.objects:                                           # tree surrounds (trees_lamps) need the ground exactly level: every face top within PIT of a trunk
    v = np.array([p.co for p in ob.data.vertices]); near = np.any([(abs(v[:, 0] - x) <= PIT) & (abs(v[:, 1] - y) <= PIT) for x, y in TREES], 0) & (v[:, 2] > Z0 - .0015)
    assert ob.name == 'calcada_blots' or not near.any() or abs(v[near, 2] - Z0).max() < 1e-6, ob.name
for ob in coll.objects:
    if 'lightmap' in ob.data.uv_layers: k = overlaps(ob); print('light map', ob.name, 'overlapping pixels', k); assert k == 0 or '--loose' in arg, ob.name
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
bpy.ops.export_scene.gltf(filepath=str(HERE / 'part.glb'), export_format='GLB', export_image_format='AUTO', export_yup=True, export_apply=False, export_vertex_color='MATERIAL', export_cameras=False, export_lights=False)
print(report, 'triangles', sum(report.values()), 'GLB %.1f MB' % ((HERE / 'part.glb').stat().st_size / 1e6))
assert sum(report.values()) < 150_000 and (HERE / 'part.glb').stat().st_size < 45e6, 'over budget'
