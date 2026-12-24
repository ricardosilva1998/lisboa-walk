# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Street furniture of the avenue, each a function that returns a bpy mesh (origin on the paving, near or far): lamp, mast, bench, fence, kiosk, booth, panel, stop, sign, litter, bollard, bin_, signal, clump, rocks.
Shapes after photos 223, 262, 264 (lamp, bench, bin), 11 (mast), 405, 282 (fence, grotto), 12 (green kiosk), 215 (red kiosk, bollards). Colours go into the vertex colour, so all iron shares one material."""
import functools, math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'parts/buildings')); from mesh import Mesh, ball, box, fuse, text, tube
pi, tau = math.pi, math.tau; GREEN = (.012, .062, .036); DARK = (.014, .020, .017); BLACK = (.012, .012, .013); RED = (.30, .012, .012); CREAM = (.62, .52, .34); GREY = (.10, .11, .12); COPPER = (.16, .30, .22); WHITE = (.68, .66, .60); ROCK = (.17, .145, .11)
def turn(m, prof, n, mat='iron', tint=GREEN, c=(0, 0), rot=0., smooth=None, flute=0., squash=1.):
    """Profile (radius, height) from bottom to top, turned with n sides. Few sides: flat faces, radius = middle of a side."""
    smooth = n > 8 if smooth is None else smooth; k = 1 if smooth else 1 / math.cos(pi / n); a = (np.arange(n) + (0 if smooth else .5)) * tau / n + rot; v = [(c[0] + r * k * (1 - flute * (i % 2)) * math.cos(w), c[1] + squash * r * k * (1 - flute * (i % 2)) * math.sin(w), z) for r, z in prof for i, w in enumerate(a)]
    m.add(v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)], mat, smooth, tint)
    if prof[-1][0] > 1e-3: m.add(v[-n:], [list(range(n))], mat, False, tint)
    return m
def block(m, x0, x1, y0, y1, z0, z1, mat='iron', tint=GREEN, b=.0): return box(m, x0, x1, y0, y1, z0, z1, mat, b, True, tint)
# ---- materials: a picture each, colour from the vertices
S, P, T, C = (ROOT / 'parts' / p for p in ('street/tex', 'props/tex', 'trees_lamps/tex', 'carmo/tex'))
LOOK = dict(iron=(None, S / 'paint_n.webp', .38, .5), glass=(None, None, .22, 1), cloth=(None, P / 'props_canvas_n.webp', .85, 1), leaf=(None, None, .55, 1), rock=(ROOT / 'parts/calcada_square/tex/lioz_color.webp', ROOT / 'parts/calcada_square/tex/lioz_normal.webp', .9, 1.6), stone=(ROOT / 'parts/calcada_square/tex/lioz_color.webp', ROOT / 'parts/calcada_square/tex/lioz_normal.webp', .7, 1), dark=(None, None, .5, 1))
def material(name):
    m = bpy.data.materials.get('av_' + name)
    if m and 'things' in m: return m
    m = bpy.data.materials.new('av_' + name); m['things'] = 1; m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; c, n, r, k = LOOK[name]; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'tint'; out = vc.outputs[0]; b.inputs['Roughness'].default_value = r; m.use_backface_culling = name not in ('leaf', 'cloth')
    def img(f, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(f), check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t
    if c: mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; i = [q for q in mx.inputs if q.type == 'RGBA']; nt.links.new(img(c, False).outputs[0], i[0]); nt.links.new(out, i[1]); out = next(q for q in mx.outputs if q.type == 'RGBA')
    if n: q = nt.nodes.new('ShaderNodeNormalMap'); q.uv_map = 'UVMap'; q.inputs['Strength'].default_value = k; nt.links.new(img(n, True).outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal'])
    nt.links.new(out, b.inputs['Base Color']); return m
def finish(m, name, angle=40, dirt=.35, foot=.5):
    """Mesh kit to bpy mesh: box mapping (1 m), vertex colour with dust near the ground, second UV layer."""
    me = bpy.data.meshes.new(name); me.from_pydata(m.v, [], m.f); mats = sorted(set(m.m)); [me.materials.append(material(q)) for q in mats]; me.polygons.foreach_set('material_index', [mats.index(q) for q in m.m]); me.polygons.foreach_set('use_smooth', m.s); V = np.array(m.v); uv = me.uv_layers.new(name='UVMap').data; me.update()
    for i, p in enumerate(me.polygons):
        k = int(np.argmax(np.abs(p.normal))); a, b = [(1, 2), (0, 2), (0, 1)][k]
        for j, l in enumerate(p.loop_indices): uv[l].uv = m.uv[i][j] if i in m.uv else V[me.loops[l].vertex_index][[a, b]]
    t = np.array(m.t, float); z = np.clip(1 - V[:, 2] / foot, 0, 1)[:, None] * dirt; t = t * (1 - z) + np.array([.14, .125, .10]) * z; at = me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[t, np.ones(len(t))].astype('f4').ravel()); me.color_attributes.render_color_index = 0; me.validate(); return me
PLAIN = ('lamp', 'mast', 'bin_', 'signal', 'kiosk', 'panel', 'stop', 'sign')
def plain(m): m.t = [tuple(q * .6 for q in t) if k == 'stone' else t for t, k in zip(m.t, kinds_of(m))]; m.m = ['iron'] * len(m.m); return m      # from afar one material: one draw call
def kinds_of(m):
    k = ['iron'] * len(m.v)
    for f, q in zip(m.f, m.m):
        for i in f: k[i] = q
    return k
def piece(f):
    @functools.wraps(f)
    def g(*a, **k):
        name = 'av_' + '_'.join([f.__name__.strip('_'), *map(str, a), *[f'{q}{v}' for q, v in sorted(k.items())]]); return bpy.data.meshes.get(name) or finish(plain(f(*a, **k)) if k.get('far') and f.__name__ in PLAIN else f(*a, **k), name)
    return g
# ---- pieces
@piece
def lamp(far=False):
    """Green post with one six-sided lantern, 4.6 m."""
    m = Mesh(); n = 6 if far else 14
    turn(m, [(.36, -.1), (.36, .10), (.33, .13)], 8 if far else 20, 'stone', (.95, .93, .88))
    turn(m, [(.25, .13), (.25, .19), (.21, .23), (.16, .30), (.145, .36), (.13, .42), (.125, 1.12), (.15, 1.15), (.155, 1.20), (.125, 1.24), (.12, 1.36), (.10, 1.44), (.075, 1.50), (.072, 1.58), (.062, 3.30)] if not far else [(.25, .13), (.13, .4), (.125, 1.2), (.075, 1.5), (.062, 3.3)], n)
    turn(m, [(.062, 3.30), (.085, 3.32), (.085, 3.36), (.06, 3.40), (.095, 3.46), (.105, 3.52), (.07, 3.58), (.075, 3.60), (.14, 3.68), (.17, 3.74)] if not far else [(.062, 3.3), (.10, 3.5), (.07, 3.58), (.17, 3.74)], n, tint=DARK)
    if far: turn(m, [(.17, 3.74), (.30, 4.36)], 6, 'glass', (.42, .42, .38)); turn(m, [(.33, 4.36), (.31, 4.46), (.10, 4.60)], 6); return m
    turn(m, [(.165, 3.76), (.285, 4.32)], 6, 'glass', (.50, .50, .46)); k = 1 / math.cos(pi / 6)
    for i in range(6):
        a, b = (i + .5) * tau / 6, (i + 1.5) * tau / 6; q = lambda r, w, z: (r * k * math.cos(w), r * k * math.sin(w), z); tube(m, [q(.172, a, 3.73), q(.296, a, 4.36)], .013, 'iron', 4, tint=GREEN); tube(m, [q(.170, a, 3.76), q(.170, b, 3.76)], .012, 'iron', 4, tint=GREEN); tube(m, [q(.283, a, 4.25), q(.283, b, 4.25)], .008, 'iron', 4, tint=GREEN)
        tube(m, [q(.32, a, 4.38), q(.35, a, 4.44), q(.33, a, 4.52), q(.34, a, 4.57)], [.02, .022, .014, .004], 'iron', 5, tint=DARK)
        for t in (.25, .5, .75): p = [x * (1 - t) + y * t for x, y in zip(q(.31, a, 4.40), q(.31, b, 4.40))]; tube(m, [p, (p[0] * 1.03, p[1] * 1.03, 4.48 if t == .5 else 4.45)], [.018, .004], 'iron', 4, tint=DARK)
    turn(m, [(.30, 4.32), (.325, 4.34), (.325, 4.41), (.28, 4.43), (.24, 4.50), (.12, 4.58), (.05, 4.62), (.03, 4.70), (.0, 4.73)], 6, tint=DARK); return m
@piece
def mast(far=False):
    """Tall green road mast with two slim arms, one over the road (towards +x) and a lower one over the path, 9.5 m."""
    m = Mesh(); n = 6 if far else 16; turn(m, [(.40, -.1), (.40, .14), (.37, .17)], 8 if far else 24, 'stone', (.95, .93, .88))
    turn(m, [(.20, .17), (.20, .34), (.18, .38), (.175, .62), (.19, .66), (.175, .70), (.175, .98), (.19, 1.02), (.155, 1.08), (.115, 1.12), (.11, 3.6), (.09, 3.65), (.075, 9.3), (.0, 9.42)] if not far else [(.2, .17), (.17, 1.05), (.115, 1.12), (.075, 9.3), (0, 9.42)], n, tint=(.012, .040, .028))
    for s, z, L in ((1, 8.9, 2.5), (-1, 5.2, 1.5)):
        tube(m, [(0, 0, z), (s * L * .6, 0, z + .14), (s * L, 0, z + .18)], [.05, .04, .034], 'iron', 4 if far else 8, tint=DARK); v = [(s * (L + .36) + .44 * math.cos(w) * f, .23 * math.sin(w) * f, z + .18 + h) for f, h in ((.55, -.05), (1, -.02), (1, .02), (.5, .07)) for w in np.arange(8 if far else 14) * tau / (8 if far else 14)]; k = 8 if far else 14
        m.add(v, [[j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(3) for i in range(k)] + [list(range(3 * k, 4 * k))], 'iron', True, (.03, .035, .035)); m.add(v[:k], [list(range(k))[::-1]], 'glass', False, (.6, .6, .56))
    return m
@piece
def bench(far=False):
    """Slatted bench with a rolled back on black iron legs, 1.9 m along x, sitting towards +y."""
    m = Mesh(); L = .95; q = [(.42, .41), (.33, .43), (.24, .435), (.15, .43), (.06, .42), (-.03, .425), (-.10, .47), (-.145, .55), (-.175, .64), (-.20, .73), (-.235, .815), (-.30, .85)]      # slats: (y, z) along the curve
    if far: q = q[::3] + q[-1:]
    for i, (y, z) in enumerate(q):
        a, b = np.array(q[max(0, i - 1)]), np.array(q[min(len(q) - 1, i + 1)]); d = (b - a) / np.linalg.norm(b - a) * (.032 if not far else .09); n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * .014; c = np.array([y, z]); o = [c - d - n, c + d - n, c + d + n, c - d + n]; w = 1 + .25 * math.sin(i * 7.3)
        m.add([(x, *p) for x in (-L, L) for p in o], [[j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j] for j in range(4)] + [[3, 2, 1, 0], [4, 5, 6, 7]], 'iron', False, tuple(np.array((.018, .036, .026)) * w))
    for x in ((-.80, 0, .80) if not far else (-.8, .8)):
        r, n = (.02, 6) if not far else (.02, 3); tube(m, [(x, a, b - .025) for a, b in q[1:-1]], r, 'iron', n, tint=BLACK, up=(1, 0, 0)); t = np.linspace(0, 1, 9 if not far else 4)
        tube(m, [(x, .33 + .10 * math.sin(k * pi), .40 * (1 - k)) for k in t], r * 1.15, 'iron', n, tint=BLACK, up=(1, 0, 0)); tube(m, [(x, -.10 - .16 * k - .07 * math.sin(k * tau), .43 * (1 - k)) for k in t], r * 1.15, 'iron', n, tint=BLACK, up=(1, 0, 0))
        if not far:
            a = np.linspace(0, 1.6 * tau, 22); tube(m, [(x, .10 + (.12 - .065 * k / a[-1]) * math.cos(k), .24 + (.12 - .065 * k / a[-1]) * math.sin(k)) for k in a], .012, 'iron', 5, tint=BLACK, up=(1, 0, 0)); tube(m, [(x, .36, .42), (x, .40, .56), (x, .30, .64), (x, .10, .64), (x, -.13, .60)], .016, 'iron', 6, tint=BLACK, up=(1, 0, 0))
    return m
@piece
def fence(far=False):
    """2 m of the hooped iron fence round the ponds, along x; the hoops lean towards +y."""
    m = Mesh(); n = 13; 
    for i in range(n):
        x = (i + .5) * 2 / n; p = [(x, 0, 0), (x, 0, .30), (x, .01, .58), (x, .05, .72), (x, .12, .775), (x, .19, .74), (x, .215, .68)]; p = [p[0], p[3], p[5]] if far else p; tube(m, p, [.013, .021, .019] if far else [.011, .011, .017, .021, .021, .019, .012], 'iron', 3 if far else 4, tint=(.013, .058, .042), flat=.6, up=(1, 0, 0))
        if not far: turn(m, [(.012, .27), (.024, .30), (.012, .33)], 5, c=(x, 0), tint=GREEN, smooth=True)
    for y, z in ((0, .10), (.03, .62)): block(m, 0, 2, y - .008, y + .008, z - .018, z + .018, tint=GREEN)
    if not far: block(m, -.02, .02, -.02, .02, 0, .66, tint=GREEN)
    return m
@piece
def bollard(far=False): return turn(Mesh(), [(.042, 0), (.042, .80), (.048, .81), (.048, .84), (.036, .87), (0, .885)] if not far else [(.042, 0), (.042, .85), (0, .88)], 5 if far else 12, tint=BLACK)
@piece
def bin_(far=False):
    m = Mesh(); n = 8 if far else 22; turn(m, [(.19, 0), (.20, .03), (.235, .82), (.24, .86)], n, tint=GREY); turn(m, [(.20, .86), (.20, 1.0)], n, 'dark', (.01, .01, .01)); turn(m, [(.24, 1.0), (.24, 1.04), (.20, 1.10), (.10, 1.14), (0, 1.15)], n, tint=GREY)
    for i in range(4): w = i * tau / 4 + .4; tube(m, [(.225 * math.cos(w), .225 * math.sin(w), .84), (.225 * math.cos(w), .225 * math.sin(w), 1.02)], .014, 'iron', 4, tint=GREY)
    return m
@piece
def signal(far=False):
    """Traffic light: slim post, one head towards -y, one for walkers towards +x."""
    m = Mesh(); turn(m, [(.09, 0), (.09, .25), (.055, .30), (.05, 3.1), (0, 3.14)], 6 if far else 12, tint=(.012, .016, .015))
    for (x, y, z, k, dx, dy) in ((0, -.16, 2.25, 3, 0, -1), (.15, 0, 2.05, 2, 1, 0)):
        h = .30 * k; block(m, x - .14, x + .14, y - .09, y + .09, z, z + h, tint=(.012, .016, .015), b=.02)
        for i in range(k):
            on = i == 0; c = [(.02, .30, .12), (.20, .10, .01), (.24, .012, .012)][i if k == 3 else i * 2]; c = tuple(np.array(c) * (1. if on else .25)); e = z + .15 + .30 * i; w = np.arange(12) * tau / 12; r = .10; f = (lambda a, b, o: (x + b if dx == 0 else x + .145 + o, y - .095 - o if dy else y + b, e + a))
            pts = [f(r * math.sin(a), r * math.cos(a) * (1 if dy else 1), .002) for a in w]; m.add(pts, [list(range(12)), list(range(12))[::-1]], 'glass', False, c)
            if not far: m.add([f(r * 1.08 * math.sin(a), r * 1.08 * math.cos(a), o) for o in (0, .13) for a in np.linspace(.0, pi, 9)], [[j, j + 1, j + 10, j + 9] for j in range(8)] + [[j + 9, j + 10, j + 1, j] for j in range(8)], 'iron', True, (.012, .016, .015))
    return m
def scallop(m, n, r0, r1, z0, z1, drop, mat, tint, waves=0, sides=8):
    """Awning skirt with n points round, from radius r0 at z0 out to r1 at z1, and its hanging rim."""
    k = 1 / math.cos(pi / sides); a = np.arange(n) * tau / n; R = lambda r, w: r * k * math.cos(pi / sides) / math.cos((w + pi / sides) % (tau / sides) - pi / sides); up = [(R(r0, w) * math.cos(w), R(r0, w) * math.sin(w), z0) for w in a]; lo = [(R(r1, w) * math.cos(w), R(r1, w) * math.sin(w), z1) for w in a]; rim = [(p[0], p[1], z1 - drop * (.72 + .28 * abs(math.sin(i * pi * waves / n)) if waves else 1)) for i, p in enumerate(lo)]
    m.add(up + lo + rim, [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in (0, 1) for i in range(n)], mat, False, tint); return m
@piece
def kiosk(far=False):
    """Dark green cafe kiosk, square, 3.3 m, under a wide grey sheet roof, a green box and a pointed copper dome on top, 5.4 m (photo 12). Counter towards -y."""
    m = Mesh(); G = (.008, .040, .024); SHEET = (.15, .15, .14); turn(m, [(1.60, -.3), (1.60, .16)], 4, 'stone', (.62, .60, .55)); turn(m, [(1.65, .16), (1.65, 1.06)], 4, tint=G); turn(m, [(1.56, 1.06), (1.56, 2.95)], 4, tint=G)
    turn(m, [(1.65, 1.06), (1.80, 1.07), (1.80, 1.11), (1.56, 1.12)], 4, tint=(.42, .40, .34)); turn(m, [(1.60, 2.22), (1.64, 2.24), (1.64, 2.92)], 4, tint=G)      # shelf round the counter, name board
    v = lambda r, z: [(x * r, y * r, z) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; ringed = lambda r0, z0, r1, z1, t, inside=False: m.add(v(r0, z0) + v(r1, z1), [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i][::-1 if inside else 1] for i in range(4)], 'iron', False, t)
    ringed(2.86, 2.62, 1.74, 3.22, SHEET); ringed(2.84, 2.60, 1.60, 2.90, tuple(.8 * q for q in SHEET), True); ringed(2.86, 2.50, 2.86, 2.62, tuple(1.2 * q for q in SHEET)); ringed(2.84, 2.50, 2.84, 2.61, SHEET, True)
    turn(m, [(1.76, 3.16), (1.76, 3.50), (1.82, 3.52), (1.82, 3.58), (1.70, 3.60), (.60, 3.92)], 4, tint=(.016, .075, .048)); turn(m, [(.62, 3.88), (.62, 4.04), (.68, 4.07), (.68, 4.12), (.58, 4.14)], 4, tint=(.020, .085, .055))
    dome = [(.57, 4.12), (.59, 4.28), (.57, 4.46), (.50, 4.64), (.37, 4.80), (.20, 4.92), (.09, 5.00), (.06, 5.08), (.085, 5.12), (.03, 5.18), (.02, 5.44), (0, 5.50)]; turn(m, dome[::2] + dome[-1:] if far else dome, 8, tint=(.035, .125, .085))
    if far: return m
    for i in range(8): a = (i + .5) * tau / 8; k = 1 / math.cos(pi / 8); tube(m, [((q + .004) * k * math.cos(a), (q + .004) * k * math.sin(a), z) for q, z in dome[:7]], .014, 'iron', 4, tint=(.022, .09, .06))
    for i in range(4):
        w = i * tau / 4; X, Y = np.array([round(math.cos(w)), round(math.sin(w)), 0]), np.array([-round(math.sin(w)), round(math.cos(w)), 0]); at = lambda o, y, z: tuple(X * o + Y * y + np.array([0, 0, z])); face = lambda o, y0, y1, z0, z1, mat, t: m.add([at(o, y0, z0), at(o, y1, z0), at(o, y1, z1), at(o, y0, z1)], [[0, 1, 2, 3]], mat, False, t)
        bar = lambda o, y, z, z1, r: tube(m, [at(o, y, z), at(o, y, z1)], r, 'iron', 4, tint=G); rs = np.random.default_rng(i)
        for y0, kind in ((-1.44, ('open', 'panes', 'shutter', 'panes')[i - 3]), (.06, ('panes', 'shutter', 'shutter', 'shutter')[i - 3])):
            y1 = y0 + 1.38
            if kind == 'shutter': [m.add([at(1.565, y0, z), at(1.565, y1, z), at(1.59, y1, z + .012), at(1.59, y0, z + .012), at(1.565, y1, z + .07), at(1.565, y0, z + .07)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'iron', False, tuple(1.3 * q for q in G)) for z in np.arange(1.14, 2.16, .075)]
            else:
                face(1.563, y0, y1, 1.14, 2.20, 'glass', (.030, .026, .020)); [face(1.566, y0 + .05, y1 - .05, z, z + .025, 'iron', (.16, .12, .07)) for z in (1.48, 1.84)]
                for z in (1.505, 1.865, 1.14):
                    for y in np.arange(y0 + .08, y1 - .08, .098): h = rs.uniform(.12, .27); c = tuple(np.array(((.02, .05, .02), (.10, .045, .012), (.16, .16, .14), (.05, .02, .02), (.22, .17, .08), (.20, .03, .02))[rs.choice(6, p=(.27, .27, .2, .12, .08, .06))]) * rs.uniform(.5, 1.2)); w_ = rs.uniform(.045, .06); face(1.568, y, y + w_, z, z + h * .68, 'iron', c); face(1.568, y + w_ * .32, y + w_ * .68, z + h * .68, z + h, 'iron', c)      # bottles, glasses, packets
                if kind == 'panes': [bar(1.58, y, 1.14, 2.20, .011) for y in np.linspace(y0, y1, 5)[1:-1]]; [tube(m, [at(1.58, y0, z), at(1.58, y1, z)], .011, 'iron', 4, tint=G) for z in (1.49, 1.85)]
                else: face(1.60, y0 + .1, y0 + .42, 1.55, 2.0, 'iron', (.55, .50, .40)); face(1.602, y0 + .13, y0 + .39, 1.80, 1.97, 'iron', (.45, .12, .06))      # price list
            [bar(1.575, y, 1.10, 2.22, .03) for y in (y0, y1)]
        for y0, y1 in ((-1.5, -.06), (.06, 1.5)): [tube(m, [at(1.655, *p), at(1.655, *q)], .012, 'iron', 4, tint=tuple(1.5 * q_ for q_ in G)) for p, q in zip(((y0, .28), (y1, .28), (y1, .94), (y0, .94)), ((y1, .28), (y1, .94), (y0, .94), (y0, .28)))]
        for y in (-1.5, 0, 1.5): tube(m, [at(1.64, y, 2.80), at(2.80, y * 1.7, 2.59)], .018, 'iron', 4, tint=GREY)
        tube(m, [at(1.66, 0, 2.42), at(1.76, 0, 2.46)], .012, 'iron', 4, tint=BLACK); block(m, *sorted((at(1.72, -.05, 0)[0], at(1.82, .05, 0)[0])), *sorted((at(1.72, -.05, 0)[1], at(1.82, .05, 0)[1])), 2.26, 2.44, 'glass', (.45, .42, .34))      # small lantern
    face_ = lambda x0, x1, z0, z1, c: m.add([(x0, -1.657, z0), (x1, -1.657, z0), (x1, -1.657, z1), (x0, -1.657, z1)], [[0, 1, 2, 3]], 'iron', False, c); [face_(x, x + .22, .62, .90, c) for x, c in ((.35, (.50, .16, .05)), (.62, (.52, .42, .12)))]; return m
@piece
def panel(far=False):
    """Poster panel, 1.36 m wide, 2.55 m high, a lit sheet on both sides (+y and -y); the posters are invented (photos 260, 262)."""
    m = Mesh(); F = (.045, .05, .052); block(m, -.60, .60, -.09, .09, -.1, .42, tint=F); block(m, -.68, .68, -.10, .10, .42, 2.55, tint=F, b=0 if far else .03)
    for s, back, spots in ((-1, (.03, .22, .26), [(0, 1.70, .40, (.60, .50, .28)), (.12, 1.55, .24, (.03, .22, .26)), (-.2, 1.05, .16, (.55, .20, .10))]), (1, (.46, .035, .03), [(.15, 1.75, .30, (.62, .55, .45)), (-.18, 1.35, .34, (.30, .02, .03)), (.2, .95, .12, (.62, .55, .45))])):
        f = lambda pts, o, c: m.add([(s * -x, s * (.101 + o), z) for x, z in pts], [list(range(len(pts)))], 'glass', False, c); f([(-.59, .62), (.59, .62), (.59, 2.42), (-.59, 2.42)], 0, back)
        for i, (x, z, r, c) in enumerate(spots): f([(x + r * math.cos(w), z + r * math.sin(w)) for w in np.arange(8 if far else 24) * tau / (8 if far else 24)], .003 * (i + 1) * (3 if far else 1), c)
        if not far: [f([(-.48, z), (-.48 + L, z), (-.48 + L, z + h), (-.48, z + h)], .002, (.66, .64, .58)) for z, L, h in ((2.22, .62, .09), (2.12, .40, .05), (.72, .30, .04))]
    return m
@piece
def stop(far=False):
    """What hangs on a mast at a bus stop: yellow flag and the blue timetable, both towards the road (+x) (photo 11). Origin: foot of the mast."""
    m = Mesh(); Y = (.68, .36, .012); N = (.012, .018, .13); block(m, .10, .82, -.015, .015, 3.02, 3.46, tint=Y); block(m, .10, .82, -.017, .017, 2.96, 3.02, tint=N)
    block(m, .19, .57, -.05, .05, 1.28, 2.16, tint=N, b=0 if far else .015); block(m, .575, .61, -.045, .045, 1.32, 2.12, tint=Y)
    for z in (1.45, 2.02): tube(m, [(.06, 0, z), (.20, 0, z)], .035, 'iron', 4 if far else 8, tint=Y)
    for s in (-1, 1):
        f = lambda x0, x1, z0, z1, o, c: m.add([(x, s * o, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))][::1 if s < 0 else -1], [[0, 1, 2, 3]], 'iron', False, c); f(.23, .53, 1.72, 2.08, .052, (.55, .56, .55)); f(.23, .53, 1.33, 1.67, .052, (.50, .52, .52))
        if not far: [f(.25, .25 + w, z, z + .008, .053, (.10, .10, .12)) for z, w in zip(np.arange(1.36, 2.05, .035), np.tile([.24, .20, .26, .15], 5))]; f(.34, .54, 3.28, 3.38, .017, (.66, .64, .56)); f(.16, .28, 3.08, 3.26, .017, (.62, .50, .25)); f(.38, .50, 3.31, 3.35, .018, (.02, .02, .03))
    return m
@piece
def sign(far=False):
    """Way sign to a car park: pale plate with a blue P and an arrow, facing -y, on one post (photos 262, 267)."""
    m = Mesh(); W = (.62, .61, .55); B = (.012, .06, .32); turn(m, [(.045, -.1), (.045, 3.30), (0, 3.32)], 5 if far else 10, tint=GREY); block(m, -.55, .55, -.075, -.048, 2.35, 3.25, tint=W); f = lambda x0, x1, z0, z1, o, c: m.add([(x0, o, z0), (x1, o, z0), (x1, o, z1), (x0, o, z1)], [[0, 1, 2, 3]], 'iron', False, c)
    f(-.17, .17, 2.68, 3.02, -.079 if not far else -.09, B)
    if far: return m
    for x0, x1, z0, z1 in ((-.08, -.03, 2.72, 2.97), (-.03, .07, 2.93, 2.97), (-.03, .07, 2.83, 2.87), (.04, .09, 2.85, 2.95)): f(x0, x1, z0, z1, -.082, W)
    f(-.30, .16, 2.49, 2.54, -.079, BLACK); m.add([(.14, -.079, 2.44), (.30, -.079, 2.515), (.14, -.079, 2.59)], [[0, 1, 2]], 'iron', False, BLACK); [f(x, x + w, 3.09, 3.16, -.079, BLACK) for x, w in ((-.42, .10), (-.30, .13), (-.15, .08), (-.05, .16), (.13, .09), (.24, .15))]
    [f(*q, -.078, BLACK) for q in ((-.53, .53, 2.37, 2.385), (-.53, .53, 3.215, 3.23), (-.53, -.515, 2.37, 3.23), (.515, .53, 2.37, 3.23))]; return m
@piece
def litter(far=False):
    """Fallen plane leaves on 2.4 m of paving, flat or a little curled (photos 260, 262)."""
    r = np.random.default_rng(31); m = Mesh(); C = ((.30, .17, .05), (.36, .24, .05), (.17, .085, .035), (.22, .20, .05))
    for i in range(10 if far else 24):
        a, d, t = r.uniform(0, tau), 1.2 * math.sqrt(r.uniform(0, 1)), r.uniform(0, tau); L = r.uniform(.05, .09) * (1.35 if far else 1); c = np.array(C[r.choice(4, p=(.35, .2, .3, .15))]) * r.uniform(.6, 1.2); shape = ((1, 0), (.75, .5), (.85, 1.15), (.45, 1.9), (.8, 2.9), (.8, -2.9), (.45, -1.9), (.85, -1.15), (.75, -.5)) if not far else ((1, 0), (.8, 1.4), (.8, 3.1), (.8, -1.4))
        m.add([(d * math.cos(a) + L * q * math.cos(t + w), d * math.sin(a) + L * q * math.sin(t + w), .008 + (0 if far else r.uniform(0, .022))) for q, w in shape], [list(range(len(shape)))], 'leaf', False, tuple(c))
    return m
@piece
def booth(far=False):
    """Red eight-sided lottery kiosk with a cream awning and white balls, 4.6 m (photo 215)."""
    m = Mesh(); W = (.70, .66, .58); turn(m, [(.80, -.3), (.80, .06)], 8, 'dark', (.02, .02, .02)); turn(m, [(.86, .06), (.86, .10), (.92, .86), (1.02, .92), (1.02, .98), (.80, 1.0), (.74, 1.02), (.74, 2.66)], 8, tint=RED); k = 1 / math.cos(pi / 8)
    scallop(m, 48, .75, 1.95, 2.72, 2.32, .24, 'cloth', CREAM, waves=24); scallop(m, 48, .74, 1.94, 2.70, 2.30, .22, 'cloth', tuple(.6 * q for q in CREAM), waves=24)
    turn(m, [(1.20, 2.70), (1.26, 2.76), (1.22, 2.92), (1.34, 3.02), (1.36, 3.06), (1.0, 3.08), (.80, 3.10)], 8, tint=RED); turn(m, [(.80, 3.08), (.74, 3.30), (.62, 3.52), (.44, 3.68), (.24, 3.74), (.24, 3.86), (.30, 3.90), (.22, 3.96), (.12, 4.12), (.17, 4.18), (.08, 4.24)], 8 if far else 16, tint=RED); ball = lambda x, y, z, r: turn(m, [(r * math.sin(a), z - r * math.cos(a)) for a in np.linspace(.12, pi, 5 if far else 9)], 6 if far else 14, 'glass', (.72, .68, .58), c=(x, y))
    ball(0, 0, 4.44, .20)
    for i in range(8):
        a = (i + .5) * tau / 8; ball(1.30 * math.cos(a), 1.30 * math.sin(a), 2.86, .085)
        if i % 2: ball(.33 * math.cos(a), .33 * math.sin(a), 4.02, .085)
        if far: continue
        w = i * tau / 8; X, Y = np.array([math.cos(w), math.sin(w), 0]), np.array([-math.sin(w), math.cos(w), 0]); at = lambda o, y, z: tuple(X * o + Y * y + np.array([0, 0, z])); H = .74 * math.tan(pi / 8)
        [m.add([at(.745, -H + .05, z), at(.745, H - .05, z), at(.752, H - .05, z + .05), at(.752, -H + .05, z + .05)], [[0, 1, 2, 3]], 'iron', False, tuple(q * .8 for q in RED)) for z in np.arange(1.08, 2.24, .062)]
        o = lambda z: .866 + .054 * (z - .10) / .76; e = .30                                    # white lines round the panels
        for z0, z1 in ((.20, .46), (.58, .76)): [tube(m, [at(o(a_) + .004, y, a_), at(o(b_) + .004, z, b_)], .008, 'iron', 4, tint=W) for y, a_, z, b_ in ((-e, z0, e, z0), (e, z0, e, z1), (e, z1, -e, z1), (-e, z1, -e, z0))]
        tube(m, [(.93 * k * math.cos(a), .93 * k * math.sin(a), .9), (.75 * k * math.cos(a), .75 * k * math.sin(a), 1.05), (.75 * k * math.cos(a), .75 * k * math.sin(a), 2.6)], .022, 'iron', 5, tint=RED)
        for t in np.linspace(-.42, .42, 5): p = at(1.35, t, 3.05); tube(m, [p, tuple(X * 1.42 + Y * t + np.array([0, 0, 3.16])), tuple(X * 1.36 + Y * t + np.array([0, 0, 3.24]))], [.09, .085, .03], 'iron', 6, tint=RED)      # upright leaves
        q = [(.78 * math.cos(w + b) * r, .78 * math.sin(w + b) * r, z) for b, r, z in ((-.28, 1.0, 3.14), (-.24, .92, 3.34), (0, .80, 3.52), (.24, .92, 3.34), (.28, 1.0, 3.14))]; tube(m, q, .010, 'iron', 4, tint=W)
    return m
@piece
def clump(kind=0, seed=0, far=False):
    """Plants of the beds: 0 strap leaves (clivia, photo 282), 1 spider plant, pale edges (405), 2 low leafy cover (264), 3 fern (257)."""
    r = np.random.default_rng([kind, seed]); m = Mesh(); n, L, w, up, col = ((26, .62, .045, .9, (.030, .070, .018)), (30, .34, .018, .7, (.13, .20, .055)), (46, .30, .085, .8, (.055, .125, .018)), (22, .62, .085, .85, (.085, .17, .025)))[kind]
    for i in range(n // 3 if far else n):
        a, e, l = r.uniform(0, tau), r.uniform(.35, 1.25) * up, L * r.uniform(.65, 1.15); d = np.array([math.cos(a), math.sin(a)]); s = np.array([-d[1], d[0]]); k = 3 if far else 4; c = tuple(np.array(col) * r.uniform(.6, 1.35)); b = r.uniform(-.06, .06, 2) + (r.uniform(-.22, .22, 2) if kind == 2 else 0); v = []; ww = w * (2.4 if far else 1)
        for j in range(k + 1): t = j / k; h = l * (math.sin(e) * t - .55 * t * t * math.cos(e)); o = b + d * l * t * math.cos(e * (1 - .3 * t)); q = ww / 2 * (1 - (2 * t - 1) ** 4 if kind != 3 else 1 - .8 * t) + .004; v += [(*(o - s * q), h + .01), (*(o + s * q), h + .01)]
        m.add(v, [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(k)], 'leaf', True, c)
    return m
@piece
def rocks(seed=0, far=False):
    """The rocky seat at the end of a pond, about 5 x 3.4 x 2.7 m, water side towards -x (photos 405, 257)."""
    r = np.random.default_rng(seed + 60); m = Mesh(); L = [(0, 0, .2, 1.95, 1.35, 1.35), (.2, 0, 1.1, 1.35, .95, 1.0)]      # dark core, then rough courses of small stones laid like a dry wall (photo 267)
    for z in np.arange(.10, 2.3, .52 if far else .27):
        o = 1 - .5 * (z / 2.3) ** 1.6; n = round(7.6 * o / (.8 if far else .42)); g = r.uniform(0, tau)
        for i in range(n): a = g + (i + r.uniform(-.2, .2)) * tau / n; d = o * r.uniform(.90, 1.06); L.append((2.1 * d * math.cos(a) + .1, 1.5 * d * math.sin(a), z + r.uniform(-.05, .05), *(r.uniform((.24, .24, .13), (.36, .34, .20)) * (1.9 if far else 1))))
    for _ in range(0 if far else 16): a, d = r.uniform(0, tau), r.uniform(0, .5); L.append((2.1 * d * math.cos(a) + .1, 1.5 * d * math.sin(a), 2.28 + r.uniform(-.08, .10), *r.uniform((.24, .24, .14), (.38, .36, .24))))
    for x, y, z, a, b, c in L:
        n, k = (6, 4) if far else (8, 5); f = r.uniform(0, tau, 6); t = np.linspace(.0, pi, k); w = np.arange(n) * tau / n; q = [np.array([math.sin(e) * math.cos(g), math.sin(e) * math.sin(g), math.cos(e)]) for e in t for g in w]; v = [p * (1 + .20 * math.sin(p[0] * 4 + f[0]) * math.sin(p[1] * 5 + f[1]) + .16 * math.sin(p[2] * 6 + f[2] + p[0] * 3) + .05 * math.sin(p[0] * 13 + f[3]) * math.sin(p[1] * 11 + p[2] * 9)) for p in q]
        cut = r.normal(size=(9, 3)); cut /= np.linalg.norm(cut, axis=1)[:, None]; at = r.uniform(.55, .85, 9)
        for d, o in zip(cut, at): v = [p - d * max(0, p @ d - o) for p in v]      # broken faces
        s = .35 if len(L) and (x, y, z) in ((0, 0, .2), (.2, 0, 1.1)) else r.uniform(.55, 1.25); warm = r.uniform(-.1, .1); g = [np.array([1 + warm, 1, 1 - warm]) * (1 if p[2] > -.2 else .5) for p in q]; m.add([(x + p[0] * a, y + p[1] * b, z + p[2] * c) for p in v], [[j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n] for j in range(k - 1) for i in range(n)], 'rock', True, [tuple(q_ * np.array((.215, .165, .115)) * s) for q_ in g])
    return m
@piece
def memorial(far=False):
    """Monument to the dead of the Great War, front towards +x, 9.5 m to the spear (photos 263, 275; sizes from the laser). shortcut: figures are plain stand-ins, until the statues session delivers its group."""
    m = Mesh(); L = (.93, .91, .86); n = 24 if far else 56; o = pi / 8
    turn(m, [(6.45, -1.3), (6.45, -.72), (5.95, -.69), (5.95, -.29), (5.45, -.26), (5.45, .14), (4.95, .17), (4.95, .57), (4.90, .60)], 8, 'stone', L)      # low wide steps (photos 263, 275)
    for a in range(4):                              # curved steps, open where the coats of arms stand
        for r0, r1, z in ((4.1, 5.0, .86), (2.2, 4.3, 1.12)):
            w = np.linspace(a * pi / 2 + .17, (a + 1) * pi / 2 - .17, 5 if far else 12); p = [(r1 * math.cos(q), r1 * math.sin(q)) for q in w] + [(r0 * math.cos(q), r0 * math.sin(q)) for q in w[::-1]]; k = len(p); m.add([(x, y, .55) for x, y in p] + [(x, y, z) for x, y in p], [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)] + [[k + i, k + i + 1, 2 * k - 2 - i, 2 * k - 1 - i] for i in range(k // 2 - 1)], 'stone', False, L)
    block(m, -1.9, 1.9, -3.1, 3.1, .5, 1.85, 'stone', L, .03); block(m, -2.35, 2.35, -1.35, 1.35, .5, 1.55, 'stone', L, .03)
    block(m, -1.05, 1.05, -1.0, 1.0, 1.8, 4.45, 'stone', L)                # pedestal: a box with a drum in front and behind
    for s in (-1, 1): turn(m, [(1.12, 1.5), (1.0, 2.1), (.92, 3.2), (.90, 4.45)], n, 'stone', L, c=(s * .62, 0))
    block(m, -1.62, 1.62, -1.35, 1.35, 4.42, 5.02, 'stone', L, .05); block(m, -1.45, 1.45, -1.2, 1.2, 5.0, 5.16, 'stone', (.8, .78, .72), .05)
    for s in (-1, 1):
        block(m, s * 1.6 - .30, s * 1.6 + .30, -.42, .42, 3.0, 4.1, 'stone', L, .06)      # shield with the dedication
        block(m, *sorted((s * 1.75, s * 2.3)), -.35, .35, 1.6, 1.62, 'dark', BLACK)
        for i in range(14 if far else 40): a = i * 2.4; q = .62 * math.sqrt((i + .5) / 40); tube(m, [(s * 1.95 + q * math.cos(a) * .55, q * math.sin(a) * 1.1, 1.75 + .25 * (1 - q)), (s * 1.95 + (q + .25) * math.cos(a) * .6, (q + .25) * math.sin(a) * 1.1, 1.95 + .2 * (1 - q))], [.045, .004], 'iron', 4, tint=(.05, .09, .065))      # bronze palms
        if not far:
            t = Mesh(); text(t, 'GRANDE·GUERRA', 0, 0, .30, 0, 'stone', depth=.05, tint=(.70, .67, .60)); m.add([(-s * y, s * (1.35 + x), 4.60 + z) for x, y, z in t.v], t.f, 'stone', False, (.70, .67, .60))
            for i in range(26): a = -.5 + i * (pi + 1) / 25; ball(m, (s * 1.62, .56 * math.cos(-a), 3.35 + .75 * -math.sin(a)), .095, 'stone', 6, 5, L)      # garland
    f = Mesh(); B = lambda *a: ball(f, a[:3], a[3:], 'stone', 14, 10); T = lambda p, r: tube(f, p, r, 'stone', 10, True)
    T([(-.45, -.1, 5.1), (-.42, -.1, 6.0), (-.36, -.08, 7.0), (-.32, -.05, 7.7)], [.72, .55, .40, .36]); B(-.30, -.05, 7.75, .30, .40, .32); T([(-.28, -.05, 7.95), (-.24, -.05, 8.2)], [.13, .11]); B(-.20, -.05, 8.34, .19, .17, .23)      # woman with cloak
    T([(-.72, -.1, 5.1), (-.70, -.1, 6.5), (-.50, -.08, 7.95)], [.55, .42, .22]); T([(-.28, -.42, 7.85), (-.05, -.52, 7.35), (.35, -.25, 7.15)], [.13, .11, .08]); T([(-.28, .34, 7.85), (-.12, .58, 7.5), (.0, .52, 7.95)], [.13, .11, .08])
    T([(.0, .52, 5.1), (.0, .52, 9.15)], .05); T([(.0, .52, 6.6), (-.02, .54, 7.8), (.0, .52, 8.9)], [.20, .17, .06])
    B(.42, -.05, 5.95, .32, .36, .45); B(.50, -.05, 6.52, .17, .16, .20); T([(.50, -.05, 6.60), (.50, -.05, 6.70)], [.30, .16]); T([(.35, -.25, 5.55), (.85, -.28, 5.6), (.80, -.28, 5.1)], [.20, .17, .13]); T([(.35, .22, 5.5), (.55, .30, 5.2), (-.1, .32, 5.15)], [.2, .16, .12]); T([(.45, .32, 6.2), (.78, .30, 5.9), (.62, .05, 6.3)], [.12, .10, .08]); T([(.4, -.40, 6.2), (.45, -.62, 5.8), (.35, -.7, 5.4)], [.12, .10, .08]); B(.1, 0, 5.15, 1.1, .95, .16)      # soldier, kneeling
    for s in (-1, 1):                               # two bent giants that carry the block
        G = lambda *a: ball(f, (a[0], s * a[1], a[2]), a[3:], 'stone', 14, 10); K = lambda p, r: tube(f, [(x, s * y, z) for x, y, z in p], r, 'stone', 10, True)
        K([(.0, 1.75, 2.75), (.0, 1.72, 3.3), (.05, 1.45, 3.85)], [.42, .46, .52]); G(.15, 1.75, 3.95, .24, .24, .28); K([(.2, 1.7, 2.7), (.35, 2.05, 2.25), (.25, 2.75, 1.98), (.25, 2.95, 1.95)], [.30, .24, .15, .12]); K([(-.2, 1.6, 2.7), (-.3, 2.1, 2.9), (-.25, 1.85, 1.95), (-.25, 2.1, 1.92)], [.30, .24, .16, .12])
        K([(.45, 1.5, 3.9), (.75, 1.75, 3.45), (.5, 1.5, 3.05)], [.20, .17, .12]); K([(-.4, 1.5, 3.95), (-.65, 1.35, 4.3), (.0, 1.35, 4.4)], [.20, .17, .13]); K([(.1, 1.5, 3.2), (.1, 1.5, 2.0)], [.45, .62]); G(0, 2.2, 1.88, 1.2, 1.0, .14)
    g = fuse(f, .05, 1500 if far else 9000); g.t = [tuple(np.array(t) * L) for t in g.t]; m.join(g); return m if far else turn(m, [(.05, 9.1), (.13, 9.2), (0, 9.62)], 4, 'stone', L, c=(0, .52))
@piece
def yew(far=False):
    """Clipped egg-shaped yew, 3.1 m (photos 263, 275)."""
    r = np.random.default_rng(4); m = Mesh(); R = lambda z: 1.2 * math.sin(pi * min(1, (z / 3.1)) ** .62) ** .75 if 0 < z < 3.1 else .02; n = 10 if far else 20; Z = np.linspace(.03, 3.08, 6 if far else 14)
    turn(m, [(.93 * R(z), z) for z in Z], n, 'leaf', (.012, .030, .010), smooth=True)
    for i in range(160 if far else 2600):
        z = r.uniform(.1, 3.1); a = r.uniform(0, tau); q = R(z) * r.uniform(.88, .97); e = np.array([math.cos(a), math.sin(a), .55]); s = np.array([-math.sin(a), math.cos(a), 0]) * r.uniform(.02, .035) * (4 if far else 1); o = np.array([q * math.cos(a), q * math.sin(a), z]); m.add([o - s, o + s, o + e * r.uniform(.05, .12) * (1.6 if far else 1) + s * r.uniform(-1, 1)], [[0, 1, 2]], 'leaf', False, tuple(np.array([.030, .072, .020]) * r.uniform(.5, 1.5)))
    return m
@piece
def hedge(far=False):
    """2 m of clipped hedge, .5 wide, .55 high, along x (photos 865, 866)."""
    r = np.random.default_rng(6); m = Mesh(); block(m, -1.02, 1.02, -.22, .22, -.1, .52, 'leaf', (.012, .028, .010))
    for i in range(40 if far else 520):
        x = r.uniform(-1, 1); k = r.integers(0, 3); y = r.uniform(-.22, .22) if k == 0 else (.22 if k == 1 else -.22); z = .52 if k == 0 else r.uniform(.03, .52); e = np.array([0, 0, 1.]) if k == 0 else np.array([0, math.copysign(1, y), .4]); t = r.uniform(0, tau); a = np.array([math.cos(t), 0, math.sin(t)]) if k else np.array([math.cos(t), math.sin(t), 0]); w = a * r.uniform(.025, .045) * (3 if far else 1); o = np.array([x, y, z]); m.add([o - w, o + w, o + e * r.uniform(.02, .07) + w * r.uniform(-1, 1)], [[0, 1, 2]], 'leaf', False, tuple(np.array([.038, .080, .020]) * r.uniform(.5, 1.5)))
    return m
@piece
def bust(far=False):
    """Rosa Araujo: bronze bust on a pale pillar, 3 m (map; no photo). shortcut: outline only."""
    m = Mesh(); L = (.90, .88, .82); block(m, -.75, .75, -.75, .75, -.1, .35, 'stone', L, .03); block(m, -.42, .42, -.42, .42, .3, 1.95, 'stone', L, .03); block(m, -.5, .5, -.5, .5, 1.9, 2.05, 'stone', L, .02)
    f = Mesh(); ball(f, (0, 0, 2.30), (.24, .40, .30), 'iron', 14, 10); tube(f, [(0, 0, 2.4), (.03, 0, 2.66)], [.13, .11], 'iron', 10, True); ball(f, (.04, 0, 2.82), (.15, .125, .19), 'iron', 14, 10); g = fuse(f, .03, 300 if far else 1500); g.t = [(.075, .06, .035)] * len(g.v); m.join(g); return m
ALL = [('memorial', {}), ('yew', {}), ('hedge', {}), ('bust', {}), ('lamp', {}), ('mast', {}), ('bench', {}), ('fence', {}), ('bollard', {}), ('bin_', {}), ('signal', {}), ('kiosk', {}), ('booth', {}), ('panel', {}), ('stop', {}), ('sign', {}), ('litter', {}), *[('clump', dict(kind=k, seed=s)) for k in range(4) for s in range(2)], ('rocks', {}), ('rocks', dict(seed=1))]
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
if __name__ == '__main__':                          # all pieces in a row, for a picture: python3 tools/slot.py blender ... -P parts/avenida/things.py
    bpy.ops.wm.read_factory_settings(use_empty=True); c = bpy.data.collections.new('things'); bpy.context.scene.collection.children.link(c); x = 300.
    for y, far in ((480, False), (492, True)):
        x = 300.
        for n, k in ALL:
            me = globals()[n](**k, **(dict(far=True) if far else {})); o = bpy.data.objects.new(me.name, me); d = max(v.co.x for v in me.vertices), min(v.co.x for v in me.vertices); x += .35 - d[1]; o.location = (x, y, 0); x += d[0]; c.objects.link(o); print(me.name, tris(me))
    bpy.ops.mesh.primitive_plane_add(size=80, location=(320, 480, -.001)); g = bpy.context.object; mt = bpy.data.materials.new('g'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.3, .28, .24, 1); g.data.materials.append(mt); [q.objects.unlink(g) for q in g.users_collection]; c.objects.link(g)
    (HERE / 'things').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'parts/avenida_things/part.blend') if 0 else str(HERE / 'things/part.blend')); print('width', x)
