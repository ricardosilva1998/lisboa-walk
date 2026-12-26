# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees for every street of the city: London plane, nettle tree, palms, olive, stone pine, coral tree, holm oak, and an olive in a pot.

    import sys; sys.path.insert(0, '<repo>/parts/props'); import trees
    for me in trees.plane(shape=1, level='near'): ob = bpy.data.objects.new('plane_1', me)

shape 0 to 2: three different trees of a kind (SHAPES). level: 'near' (wood and leaves, two meshes), 'mid' (one mesh, from about 35 m), 'far' (one mesh of 50 triangles with a picture of
the near tree, from about 90 m; castShadow off in the browser, its pictures would shade each other). seed: another tree of the same shape. wear 0 to 1: dust, dry leaves, dirt at the foot. Any number of a SHAPES row can be given by name: olive(height=3, spread=2.4).
Metres, foot of the trunk at z 0 (near and mid go on 0.3 m below, for slopes). Same arguments give the same meshes, so copies share them: turn and scale the objects.
Colours (leaf, bark) are linear RGB means and go into the vertex colour `wear`, which multiplies grey pictures. Pictures first: trees_tex.py; after a change of shape or colour also trees_bake.py, then `trees_tex.py far`.
Skeletons, tubes and radii come from parts/trees_lamps/trees.py, which is only imported, never changed."""
import functools, importlib.util, json, math, pathlib, zlib
import bpy, bmesh, numpy as np
from mathutils import Matrix
D = pathlib.Path(__file__).resolve().parent; TEX = D / 'tex'; GREY = .35; Z = np.array([0, 0, 1.])
s_ = importlib.util.spec_from_file_location('lamp_trees', D.parent / 'trees_lamps/trees.py'); T = importlib.util.module_from_spec(s_); s_.loader.exec_module(T); unit = T.unit
SHAPES = {
    'plane': [dict(height=18., spread=12., trunk=.30, clear=4.4), dict(height=21., spread=13.2, trunk=.37, clear=5.2), dict(height=16., spread=10.4, trunk=.24, clear=4.1)],        # clear: free trunk below the crown; trunk: radius
    'nettle': [dict(height=13., spread=9.2, trunk=.17, clear=3.6), dict(height=15., spread=10., trunk=.21, clear=4.1), dict(height=11., spread=7.8, trunk=.125, clear=3.2)],
    'date_palm': [dict(height=7., length=4.3), dict(height=9.5, length=4.4), dict(height=5., length=4.1)],                                                                         # height of the trunk; the head adds about 3 m
    'olive': [dict(height=5.4, spread=5., trunk=.23), dict(height=4.3, spread=4.2, trunk=.18), dict(height=2.8, spread=2.5, trunk=.085)],
    'pine': [dict(height=13., spread=11., trunk=.29), dict(height=10.5, spread=9., trunk=.24), dict(height=15., spread=12.5, trunk=.34)],
    'washingtonia': [dict(height=13., trunk=.19), dict(height=17., trunk=.20), dict(height=9., trunk=.18)],                                                                        # height of the trunk
    'coral': [dict(height=7.5, spread=7.5, trunk=.23, clear=2.3), dict(height=9., spread=9., trunk=.31, clear=2.6), dict(height=5.5, spread=5.4, trunk=.15, clear=2.0)],
    'oak': [dict(height=9., spread=8., trunk=.23, clear=2.5), dict(height=11., spread=9.5, trunk=.29, clear=2.9), dict(height=6.5, spread=5.6, trunk=.15, clear=2.1)]}
KINDS = list(SHAPES)
LEAF = dict(plane=(.120, .200, .030), nettle=(.118, .190, .034), date_palm=(.120, .165, .045), olive=(.180, .215, .112), pine=(.066, .122, .046), washingtonia=(.110, .165, .045), coral=(.112, .185, .036), oak=(.078, .112, .046))
BARK = dict(plane=(.225, .215, .165), nettle=(.150, .138, .122), date_palm=(.115, .092, .070), olive=(.170, .155, .135), pine=(.200, .135, .098), washingtonia=(.190, .165, .140), coral=(.190, .162, .122), oak=(.120, .104, .088))
SHEET = dict(date_palm='palm', washingtonia='palm'); SKIN = dict(date_palm='datepalm', washingtonia='fanpalm')
THROUGH, VALUE = .5, 1.45; LIGHT = [1 - THROUGH, *(round(THROUGH * VALUE * t, 4) for t in (1.2, 1., .6))]; THICK = dict(leaf_oak=[.72, .26, .27, .16], leaf_pine=[.82, .16, .18, .12], leaf_olive=[.75, .26, .27, .18])      # share of light that passes a leaf; read by app/rossio.js, as for the jacarandas
BARK_MID = 1.23      # with STRIP in trees_tex.py: 1.6 x the near bark. 2 x would be exact in Blender's sun, but the browser adds the leaf's through light in shade: a compromise, see NOTES
BRIGHT = 2.5; FAR = dict(plane=(.40, .49, .23), nettle=(.46, .58, .30), date_palm=(.56, .57, .54), olive=(.61, .60, .56), pine=(.44, .57, .41), washingtonia=(.50, .49, .43), coral=(.55, .60, .46), oak=(.68, .71, .61)); ROW_SHADE = dict(plane=(.34, .72, 1.2), nettle=(.55, .95, 1.28)); SIDE, TOP = (170, 256), 85                                                                       # the far sheet, see trees_tex.far

# ---------------------------------------------------------------- materials
def material(kind):
    """'leaf_plane', 'plane' (its bark), 'pot', 'far' and 'far2' (the sheet of the kinds added later; seen from the front only: every picture stands there twice, once for each side. No `leaf` in its name: app/rossio.js would work out crown shade from 52 huge leaves and blacken it; the shade is in the picture)"""
    name = 'trees_' + kind; m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; new = nt.nodes.new; is_leaf = kind.startswith('leaf_')
    def img(f, cs): n = new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(TEX / f'trees_{f}.webp'), check_existing=True); n.image.colorspace_settings.name = cs; n.image.alpha_mode = 'CHANNEL_PACKED'; return n
    if is_leaf or kind.startswith('far'): b.inputs['Specular IOR Level'].default_value = 0.      # seen at a slant the flat cards glinted: grey shards near by, pale see-through trees far off
    vc = new('ShaderNodeVertexColor'); vc.layer_name = 'wear'; out = vc.outputs[0]; b.inputs['Roughness'].default_value = 1. if is_leaf or kind.startswith('far') else .45 if kind == 'pot' else .92
    if kind != 'pot':
        c = img(kind if kind.startswith('far') else f'{kind[5:]}_leaf' if is_leaf else f'{kind}_bark', 'sRGB'); mx = new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; i = [q for q in mx.inputs if q.type == 'RGBA']; nt.links.new(c.outputs[0], i[0]); nt.links.new(out, i[1]); out = [q for q in mx.outputs if q.type == 'RGBA'][0]
        if is_leaf or kind.startswith('far'): g = new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .42; nt.links.new(c.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Alpha'])
        if is_leaf: m['leaf_light'] = THICK.get(kind, LIGHT)
        elif kind.startswith('far'): pass
        else: n = new('ShaderNodeNormalMap'); n.uv_map = 'UVMap'; n.inputs['Strength'].default_value = 1.4; nt.links.new(img(f'{kind}_bark_n', 'Non-Color').outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    nt.links.new(out, b.inputs['Base Color']); m.use_backface_culling = not is_leaf; return m
def let_light_through():
    """For part.blend and test pictures only, after the glb is written: light passes through the leaves as the browser does it"""
    for f in [m for m in bpy.data.materials if m.name in ('trees_far', 'trees_far2') and 'done' not in m]: nt = f.node_tree; a = nt.nodes['Principled BSDF'].inputs['Alpha']; g, w = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; nt.links.new(g.outputs['True Normal'], dot.inputs[0]); nt.links.new(g.outputs['Incoming'], dot.inputs[1]); back = nt.nodes.new('ShaderNodeMath'); back.operation = 'SUBTRACT'; back.inputs[0].default_value = 1; nt.links.new(g.outputs['Backfacing'], back.inputs[1]); fade = nt.nodes.new('ShaderNodeMapRange'); fade.interpolation_type = 'SMOOTHSTEP'; fade.inputs['From Min'].default_value, fade.inputs['From Max'].default_value = .2, .55; nt.links.new(dot.outputs['Value'], fade.inputs['Value']); both = nt.nodes.new('ShaderNodeMath'); both.operation = 'MULTIPLY'; nt.links.new(back.outputs[0], both.inputs[0]); nt.links.new(fade.outputs[0], both.inputs[1]); tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); nt.links.new(tex.outputs['Alpha'], w.inputs[0]); nt.links.new(both.outputs[0], w.inputs[1]); nt.links.new(w.outputs[0], a.links[0].from_node.inputs[0]); f['done'] = 1      # Cycles does not leave out back faces by itself; and the fade of pictures seen edge-on
    for m in [m for m in bpy.data.materials if m.name.startswith('trees_leaf_') and 'done' not in m]:
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); al, col = b.inputs['Alpha'].links[0].from_socket, b.inputs['Base Color'].links[0].from_socket; nt.links.remove(b.inputs['Alpha'].links[0]); m['done'] = 1; N, ln = nt.nodes.new, nt.links.new
        lp, deep, mx0 = N('ShaderNodeLightPath'), N('ShaderNodeMath'), N('ShaderNodeMath'); deep.operation = 'GREATER_THAN'; deep.inputs[1].default_value = 24.5; mx0.operation = 'MAXIMUM'; ln(lp.outputs['Transparent Depth'], deep.inputs[0]); ln(al, mx0.inputs[0]); ln(deep.outputs[0], mx0.inputs[1])
        k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs['Factor'].default_value = 1; i = [q for q in k.inputs if q.type == 'RGBA']; ln(col, i[0]); i[1].default_value = (*(v / (1 - m['leaf_light'][0]) for v in m['leaf_light'][1:]), 1); tr = N('ShaderNodeBsdfTranslucent'); ln([q for q in k.outputs if q.type == 'RGBA'][0], tr.inputs['Color'])
        a, z, hole = N('ShaderNodeMixShader'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfTransparent'); a.inputs[0].default_value = 1 - m['leaf_light'][0]; ln(b.outputs[0], a.inputs[1]); ln(tr.outputs[0], a.inputs[2]); ln(mx0.outputs[0], z.inputs[0]); ln(hole.outputs[0], z.inputs[1]); ln(a.outputs[0], z.inputs[2]); ln(z.outputs[0], out.inputs['Surface'])

# ---------------------------------------------------------------- mesh builders
def rel(c, k=1.): return np.clip(np.asarray(c, float) / GREY * k, 0, 1)
SOLID = [[(.52, .006), (.74, .006), (.74, .056), (.52, .056)]]                       # closed foliage at the foot of the leaf sheets
FLAT = [[(.52, .03), (.521, .03), (.521, .031), (.52, .031)]]                        # one texel of it: a plain colour (planter, soil)
class Quads:
    """Leaves, middle and far versions: four corners each, with normal, uv and colour per corner"""
    def __init__(s): s.v, s.n, s.uv, s.c = [], [], [], []; s.lift = 0.      # lift: trunk normals tipped to the sky, so that a shaded one is not black
    def add(s, v, n, uv, c): v = np.asarray(v, float).reshape(-1, 4, 3); k = len(v); full = lambda a, w: np.broadcast_to(np.asarray(a, float), (k, 4, w)); s.v.append(v); s.n.append(full(n, 3)); s.uv.append(full(uv, 2)); s.c.append(full(c, 3))
    def cards(s, foot, d, n, L, W, cell, col, N, flip):
        """Sprays: the twig enters in the middle of the first edge and runs along d; the front looks along n"""
        d = unit(d); side = unit(np.cross(d, n)); L, W = (np.broadcast_to(np.asarray(k, float), len(d))[:, None] for k in (L, W)); w = side * W / 2; cell = np.asarray(cell); u0, v0 = cell % 2 * .5, 1 - cell // 2 * .46875; e = .003; t = np.array([-1, 1, 1, -1]) * np.where(flip, -1, 1)[:, None]; uv = np.stack([u0[:, None] + e + np.array([0, 0, 1, 1]) * (.5 - 2 * e), v0[:, None] - .234375 - t * (.234375 - e)], -1)
        s.add(np.stack([foot - w, foot + w, foot + d * L + w, foot + d * L - w], 1), N[:, None].repeat(4, 1), uv, col[:, None].repeat(4, 1))
    def grid(s, P, N, uv, col):
        """P: rows x columns x 3"""
        q = lambda a: np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], 2).reshape(-1, 4, a.shape[-1]); s.add(q(P), q(N), q(uv), q(np.broadcast_to(col, P.shape)))
    def trunk(s, P, R, sides, col, v=(.006, .056), step=2.):
        """Trunk or limb of a middle version: the bark strip at the foot of the leaf sheet lies along it, mirrored every `step` metres or less.
        col: the near bark's mean; BARK_MID makes up for light that the leaf material passes through (the strip itself is STRIP brighter)"""
        P, R = np.asarray(P, float), np.asarray(R, float); n = [max(1, int(np.ceil(np.linalg.norm(b - a) / step))) for a, b in zip(P, P[1:])]; at = np.r_[0, np.concatenate([i + np.arange(1, k + 1) / k for i, k in enumerate(n)])]; i = np.arange(len(P)); C = np.broadcast_to(np.asarray(col, float), (len(P), 3))
        P, C = (np.stack([np.interp(at, i, q[:, k]) for k in range(3)], 1) for q in (P, C)); R = np.interp(at, i, R); s.tube(P, R, sides, C * BARK_MID, v=v)
    def tube(s, P, R, sides, col, strip=0, v=None):
        """Plain tube; strip 1: closed foliage (leaf stalks). v: a trunk, see trunk()"""
        P = np.asarray(P, float); t = unit(np.gradient(P, axis=0)); a = np.array([1., 0, 0]) if abs(t[0][0]) < .8 else np.array([0, 1., 0]); x = unit(np.cross(t, a)); y = np.cross(t, x); h = np.linspace(0, 2 * np.pi, sides + 1); n = np.cos(h)[None, :, None] * x[:, None] + np.sin(h)[None, :, None] * y[:, None]; up = 0 if v is None else s.lift
        ring = np.arange(len(P))[:, None] % 2; uv = np.stack(np.broadcast_arrays(.5 * strip + .02 + .46 * h / 6.2832, np.where(ring, .056, .006)) if v is None else np.broadcast_arrays(np.where(ring, .48, .02), v[0] + (v[1] - v[0]) * h / 6.2832), -1); s.grid(P[:, None] + n * np.asarray(R, float)[:, None, None], unit(n + up * Z), uv, np.broadcast_to(np.asarray(col, float), (len(P), 3))[:, None])
    def blob(s, c, r, col):
        """Closed body of 12 triangles inside a cloud of leaves"""
        for ax in range(3):
            for sg in (-1, 1): p = np.zeros((4, 3)); p[:, ax] = sg; p[:, (ax + 1) % 3] = np.array([-1, 1, 1, -1]) * sg; p[:, (ax + 2) % 3] = [-1, -1, 1, 1]; s.add(c + p * .60 * r, unit(p / r), SOLID, col)
    def mesh(s, name, mat):
        v, n, uv, c = (np.concatenate(k) for k in (s.v, s.n, s.uv, s.c)); k = len(v); me = bpy.data.meshes.new('trees_' + name); me.vertices.add(4 * k); me.loops.add(4 * k); me.polygons.add(k); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.foreach_set('vertex_index', np.arange(4 * k, dtype=np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, 4 * k, 4, dtype=np.int32)); me.materials.append(material(mat))
        me.uv_layers.new(name='UVMap').uv.foreach_set('vector', uv.astype(np.float32).ravel()); me.color_attributes.new('wear', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([np.clip(c, 0, 1), np.ones((k, 4, 1))], 2).astype(np.float32).ravel()); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * k); me.normals_split_custom_set_from_vertices(unit(n.reshape(-1, 3)).tolist()); me.calc_loop_triangles(); assert np.isfinite(v).all(); return me
class Wood(T.Mesh):
    """Bark tubes; every point has its colour"""
    def __init__(s): super().__init__(); s.col = []; s.tint = np.ones(3)
    def add(s, v, f, uv, mat=0): super().add(v, f, uv, mat); s.col.append(np.broadcast_to(s.tint, (len(v), 3)))
    def quad(s, P, col, mat): s.tint = np.asarray(col, float); s.lm.append((np.linalg.norm(P[1] - P[0]) + .01, np.linalg.norm(P[2] - P[1]) + .01, [(0, 0), (1, 0), (1, 1), (0, 1)])); s.add(P, [(0, 1, 2, 3)], ((0, 0), (.2, 0), (.2, .2), (0, .2)), mat)
    def mesh(s, name, mats, wear, rng, smooth=60, foot=.5):
        """Darker at the foot (dirt), uneven everywhere; second UV layer `lightmap` as CONTRACT.md asks"""
        v, c = np.concatenate(s.v), np.concatenate(s.col); ph = rng.uniform(0, 6, 3); c = c * (1 - .14 * wear * (1 + np.sin(v @ [2.1, 1.3, 1.7] + ph[0]) * np.sin(v @ [-1.3, 2.9, 1.1] + ph[1])))[:, None] * (1 - wear * .5 * np.exp(-np.maximum(v[:, 2], 0) / foot)[:, None] * np.array([.8, .9, 1.])) * (1 - .35 * np.exp(-np.maximum(v[:, 2], 0) / .12))[:, None]
        me = bpy.data.meshes.new('trees_' + name); me.from_pydata(v.tolist(), [], s.f); me.uv_layers.new(name='UVMap').uv.foreach_set('vector', np.array(s.uv, np.float32).ravel()); me.uv_layers.new(name='lightmap').uv.foreach_set('vector', s.lightmap().astype(np.float32).ravel()); me.polygons.foreach_set('material_index', s.m); [me.materials.append(material(m)) for m in mats]
        me.color_attributes.new('wear', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[np.clip(c, 0, 1), np.ones(len(c))].astype(np.float32).ravel()); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(smooth)); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True; me.calc_loop_triangles(); return me

def far(kind, shape, height, spread, tint):
    """50 triangles: a picture of the near tree on three upright planes, each side for itself (4 cm apart) so that it has its own light, and one view from above inside the crown. A picture seen nearly edge-on is a streak down the middle: the viewer has to fade it, see FADE in NOTES.md; no shape avoids it (tried: folding the pictures)"""
    b = json.loads((TEX / 'trees_far.json').read_text())[f'{kind}-{shape}']; i = KINDS.index(kind) * 3 + shape; fx, fz = spread / b['spread'], height / b['height']; part, tall = b['used']; sheet, H, top0 = 'far', 1024, 768
    if i >= 18: i, sheet, H, top0 = i - 18, 'far2', 512, 256
    w, zlo, zhi = b['half'] * fx * part, 0., b['hi'] * fz * tall; Q = Quads(); col = np.clip(np.asarray(tint) * FAR[kind] / BRIGHT, 0, 1)      # measured beside the middle version in the sun: flat pictures lack the shade that leaves throw on each other, without this they were twice as bright
    um, du, v0 = (i % 6 + .5) * SIDE[0] / 1024, SIDE[0] / 2048 * part, 1 - (i // 6 + 1) * SIDE[1] / H; v1 = v0 + SIDE[1] / H * tall; t = np.array([-1., 0, 1]); mid = zlo + (zhi - zlo) * .55; vm = v0 + (v1 - v0) * .55
    if 'split' in b:                                                                 # thin palm: the crown has 3/4 of the cell, the bare trunk is squeezed into the rest
        z_, f_ = b['split']; mid = z_ * fz; zhi = mid + (b['hi'] - z_) * fz * max(0., tall - f_) / (1 - f_); vm = v0 + (v1 - v0) * min(1., f_ / tall)
    for k in range(3):
        for sg in (-1, 1):
            a = k * np.pi / 3; e = np.array([np.cos(a), np.sin(a), 0]) * sg; n = np.cross(e, Z); z = np.array([zlo, mid, zhi]); P = np.stack([np.stack([e * x * w + n * .02 + Z * q for x in t]) for q in z]); N = np.stack([np.stack([unit(n * .35 + e * x * .5 + Z * q) for x in t]) for q in (.6, .9, 1.5)]); uv = np.stack([np.stack([np.array([um + du * x * sg, v_]) for x in t]) for v_ in (v0, vm, v1)]); Q.grid(P, N, uv, col * np.array(ROW_SHADE.get(kind, (1, 1, 1)))[:, None, None])
    r = b['top'] * fx; x0, y0 = i % 12 * TOP / 1024, 1 - (top0 + i // 12 * TOP) / H; q, qv = TOP / 1024, TOP / H
    z = b['shelf'] * fz; Q.add([(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)], Z, [np.array([(x0, y0 - qv), (x0 + q, y0 - qv), (x0 + q, y0), (x0, y0)]) * .998 + .0005], col)      # seen from above only: from below it was a dark line across the crown
    return Q.mesh(f'{kind}_{shape}_far', sheet)
def species(f):
    """The common call: shape, level, seed, wear, then any number of the SHAPES row, leaf= and bark=. Same arguments, same meshes (as long as they still exist in the open file)"""
    kind = f.__name__; names = {}
    @functools.wraps(f)
    def g(shape=0, level='near', seed=0, wear=.4, leaf=LEAF[kind], bark=BARK[kind], **own):
        assert level in ('near', 'mid', 'far') and shape in (0, 1, 2), (shape, level); key = repr((shape, level, seed, wear, tuple(leaf), tuple(bark), sorted(own.items()))); me = [bpy.data.meshes.get(n) for n in names.get(key, ())]
        if not me or None in me:
            a = {**SHAPES[kind][shape], **own}; dim = lambda q: (q['height'], q.get('spread', q.get('length', q['height'] ** 0 * 3)))
            if level == 'far': h, w = dim(a); me = [far(kind, shape, h, w, np.asarray(leaf) / LEAF[kind])]
            else: me = f(np.random.default_rng([KINDS.index(kind), shape, seed]), level == 'mid', wear, np.asarray(leaf, float), np.asarray(bark, float), **a)
            for m, part in zip(me, ('wood', 'leaves') if len(me) > 1 else (level,)): m.name = f'trees_{kind}_{shape}_{part}'
            names[key] = [m.name for m in me]
        return list(me)
    return g

# ---------------------------------------------------------------- crowns
def crown(q, rng, lobes, per_m2, most, size, col, wood=None, mid=0., up=.1, radial=.35, inside=.12, gaps=.1, holes=1., droop=0., base=None, dry=0., shade=.22, snap=.45, grow=9., cells=4):
    """Clouds of leaves: sprays lie on each lobe like shingles, a share `radial` of them stands out and breaks the outline, `inside` fills the dark middle. At most `most` sprays, then larger ones.
    lobes: centres and radii (k x 3 each). up: how far shoots turn to the light, droop: how far they hang. gaps: share left empty, in holes about 1.5 m x `holes` wide. A spray that stands out starts at the nearest twig (`wood`: points)."""
    c, r = (np.asarray(k, float) for k in lobes); area = 4 * np.pi * (((r[:, 0] * r[:, 1]) ** 1.6 + 2 * (r[:, 0] * r[:, 2]) ** 1.6) / 3) ** .625; n = int(area.sum() * per_m2); i = rng.choice(len(c), n, p=area / area.sum()); o = unit(rng.normal(0, 1, (n, 3))); kind = rng.choice(3, n, p=[1 - radial - inside, radial, inside]); f = np.where(kind == 0, rng.uniform(.84, 1., n), np.where(kind == 1, rng.uniform(.9, 1.08, n), rng.uniform(.35, .8, n))); p = c[i] + o * r[i] * f[:, None]
    for j in range(len(c)): d = np.linalg.norm((p - c[j]) / r[j], axis=1); keep = (i == j) | (d > np.where(kind == 2, .55, .80)); p, i, o, kind = p[keep], i[keep], o[keep], kind[keep]
    w = p / holes; keep = np.sin(w @ [2.9, 1.7, 2.3] + 1.3 * np.sin(w @ [-1.9, 3.1, 1.1])) > 2 * gaps - 1 if gaps else np.ones(len(p), bool)
    if base is not None: keep &= p[:, 2] > base(np.hypot(p[:, 0], p[:, 1])) - rng.uniform(0, .25, len(p))
    keep = np.flatnonzero(keep); size *= min(grow, max(1, len(keep) / most) ** .25); keep = np.sort(rng.permutation(keep)[:most]); p, i, o, kind = p[keep], i[keep], o[keep], kind[keep]; n = len(p); R = lambda s: rng.normal(0, s, (n, 3)); n0 = unit(o / r[i]); L = size * rng.uniform(.8, 1.2, n)
    along = unit(np.cross(np.cross(n0, unit(Z * (up - droop) + R(.45) + n0 * .15)), n0)); d = np.where((kind == 1)[:, None], unit(n0 + (up - .7 * droop) * Z + R(.35)), unit(along + n0 * rng.uniform(.05, .5, n)[:, None] - Z * droop * .5)); face = np.where((kind == 1)[:, None], np.cross(d, unit(R(1.))), unit(n0 + R(.5))); face = unit(face - d * (face * d).sum(1, keepdims=True)); body = unit((p - [0, 0, mid]) * [1, 1, 1.4]); out = .4 * n0 + .8 * body; face *= np.where((face * out).sum(1) < 0, -1, 1)[:, None]
    foot = p - d * L[:, None] * np.where(kind == 1, .55, .5)[:, None]
    if wood is not None and len(wood):
        for a in np.flatnonzero(kind == 1): e = np.linalg.norm(wood - foot[a], axis=1); j = e.argmin(); foot[a] = wood[j] if e[j] < snap else foot[a]
    N = unit(.35 * face + out)
    t = (1 - shade * (kind == 2)) * (1 - shade * .4 * np.clip(-n0[:, 2] + .1, 0, 1)) * (1 + .10 * n0[:, 2]) * rng.uniform(.80, 1.18, n); C = rel(col)[None] * t[:, None] * (1 + rng.normal(0, .05, (n, 3)) * [1, .4, 1]); y = rng.random(n) < dry; C[y] *= rng.uniform([1.15, .92, .8], [1.7, 1., 1.1], (y.sum(), 3))
    q.cards(foot, d, face, L, L * .94, rng.integers(0, cells, n), C, N, rng.random(n) < .5); return n
def mid_crown(q, rng, lobes, cards, size, col, mid=0., droop=0., stand=.35, inside=.26, cells=4):
    """The same clouds for the middle distance: `cards` larger sprays evenly round each cloud, a share `stand` of them standing out, a share `inside` darker in its middle"""
    c, r = lobes; m = np.array([0, 0, mid]); w = (r[:, 0] * r[:, 2]) / (r[:, 0] * r[:, 2]).sum(); k = np.maximum(3, np.round(w * cards)).astype(int); i = np.repeat(np.arange(len(c)), k); j = np.concatenate([np.arange(a) for a in k]); z = 1 - 1.85 * (j + .5) / k[i]; a = j * 2.39996 + rng.uniform(0, 6, len(c))[i]; s = np.sqrt(np.maximum(0, 1 - z * z)); o = np.c_[np.cos(a) * s, np.sin(a) * s, z]; deep = rng.random(len(i)) < inside; p = c[i] + o * r[i] * np.where(deep, .40, .90)[:, None]
    keep = np.ones(len(p), bool)
    for h in range(len(c)): keep &= (i == h) | deep | (np.linalg.norm((p - c[h]) / r[h], axis=1) > .72)
    i, o, p, deep = i[keep], o[keep], p[keep], deep[keep]; n = len(i); n0 = unit(o / r[i]); out = rng.random(n) < stand; R = lambda s: rng.normal(0, s, (n, 3)); d = unit(np.cross(n0, R(1.))); d[:, 2] -= droop; d = np.where(out[:, None], unit(n0 + R(.4) - Z * droop * .5), unit(d + .25 * n0)); f = np.where(out[:, None], np.cross(d, unit(R(1.))), unit(n0 + R(.3))); f = unit(f - d * (f * d).sum(1, keepdims=True)); n1 = .4 * n0 + .8 * unit(p - m); f *= np.where((f * n1).sum(1) < 0, -1, 1)[:, None]; L = size * rng.uniform(.8, 1.15, n); N = unit(.3 * f + n1); t = (.84 + .18 * n0[:, 2]) * rng.uniform(.82, 1.15, n) * np.where(deep, .75, 1); q.cards(p - d * L[:, None] * .5, d, f, L, L, rng.integers(0, cells, n), rel(col)[None] * t[:, None], N, rng.random(n) < .5)
def bow(a, b, lift, n):
    """Limb from a to b that first goes outwards and then bends up (lift > 0)"""
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n + 1)[1:, None]; m = (a + b) / 2 - [0, 0, lift * np.linalg.norm(b - a)]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * m + t * t * b
def crook(rng, a, b, lift, amp, step=.5):
    """Heavy limb with about three bends"""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); q = bow(a, b, lift, max(5, round(L / step))); t = np.linspace(0, 1, len(q) + 1)[1:, None]; u = unit(np.cross(b - a, Z) + 1e-6); w = np.cross(u, unit(b - a)); ph = rng.uniform(0, 6, 2); return q + amp * L * np.minimum(1, 3 * t) * (np.sin(8.5 * t + ph[0]) * u + .8 * np.sin(7 * t + ph[1]) * w)
def stem(rng, top, lean, bend, step=.35):
    """Trunk from the ground to height `top`"""
    n = max(4, round(top / step)); t = np.linspace(0, 1, n + 1); ph = rng.uniform(0, 6, 2); return np.c_[lean[0] * t ** 1.3 + bend * np.sin(t * 4 + ph[0]) - bend * np.sin(ph[0]), lean[1] * t ** 1.3 + bend * np.sin(t * 3.4 + ph[1]) - bend * np.sin(ph[1]), t * top]
def branches(rng, trunk, limbs, pts, radius, tip, ex, thin, step=.4, kill=.6, reach=2.5, wob=.2, up=.05, whole=False):
    """Trunk, main limbs (index on the trunk, points), then growth towards the leaves (space colonisation, trees_lamps). Returns nodes, parents, radii. whole: no main limb is cut off where it gets thinner than `thin`, only what grew on it"""
    X = list(trunk); par = list(range(-1, len(trunk) - 1)); first = len(trunk)
    for at, P in limbs: ids = list(range(len(X), len(X) + len(P))); par += [at, *ids[:-1]]; X += list(P)
    keep = [(i,) for i in range(first, len(X))] if whole else []
    X, par = T.grow(rng, X, par, pts, step=step, kill=kill, reach=reach, wob=wob, up=up, first=first); r = T.radii(X, par, tip, ex, radius)[0]; X, par, r, *_ = T.prune(X, par, r, keep, {}, thin); return T.smooth(X, par, r, {}, True), par, r
def rings(P, R, heights):
    """A trunk with a ring at each of these heights: T.spline leaves none on a straight stretch"""
    for z in heights:
        j = int(np.argmax(P[:, 2] > z))
        if j and np.abs(P[:, 2] - z).min() > .1: f = (z - P[j - 1, 2]) / (P[j, 2] - P[j - 1, 2]); P, R = np.insert(P, j, P[j - 1] + f * (P[j] - P[j - 1]), 0), np.insert(R, j, R[j - 1] + f * (R[j] - R[j - 1]))
    return P, R
def on(Q, p):
    """The point of the line Q nearest to p"""
    d = np.diff(Q, axis=0); q = Q[:-1] + d * np.clip(((p - Q[:-1]) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1)[:, None]; return q[np.linalg.norm(q - p, axis=1).argmin()]
def boughs(M, rng, X, par, r, tile, col, high, knots=.03, foot=.45, flare=.42, sides=((.16, 8), (.075, 6), (.035, 4), (0, 3)), round_=14, tol=9., gnarl=None, knot=0.):
    """One tube per chain, each following its thickest child; col at the foot, high on thin wood; knot: height of the swelling where the limbs leave"""
    kids = T.children(par); starts = [(0, None)]; drawn = {}                         # node -> middle line of its tube as drawn: spline() leaves points out, a slim limb then runs up to 11 cm beside its nodes and what grows on it hung in the air
    while starts:
        i, frm = starts.pop(); ch = [i]
        while kids[ch[-1]]: ks = sorted(kids[ch[-1]], key=lambda c: -r[c]); starts += [(k, ch[-1]) for k in ks[1:]]; ch.append(ks[0])
        P, R = X[ch], r[ch].copy(); ph = rng.uniform(0, 6, 4)
        for _ in range(3): R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])
        n_ = min(3, len(R) - 1); R[len(R) - n_:] *= (.8, .55, .22)[3 - n_:]                  # no limb ends sawn off: the last pieces thin out to a point
        if frm is None: P[0, :2] = P[1, :2] * .3; P = np.r_[[P[0] - [0, 0, .3]], [P[0]], P[1:]]; R = np.r_[R[1], R[1], R[1:]]; P, R = T.spline(P, R, 2.5, 3)
        else: P = np.r_[[on(drawn[frm], X[frm])], P]; R = np.r_[R[0], R]; k = min(len(R), 4); R[:k] = np.maximum(R[:k], R[:k] + (min(.7 * r[frm], 2 * R[0]) - R[:k]) * np.array([1, .6, .2, .05])[:k]); R[:k] = np.minimum(R[:k], r[frm] * np.array([.68, .8, .9, 1.])[:k]); P, R = T.spline(P, R, tol, 4); e = unit(P[1] - P[0]); P = np.r_[[P[0] - e * .5 * R[0]], P]; R = np.r_[R[0] * .35, R]      # the closed end stays inside the parent
        if len(P) < 2: continue
        drawn.update(dict.fromkeys(ch, P)); big = R.max() if frm is not None else r[1]; s = round_ if frm is None else next(n for a, n in sides if big >= a); c = 2 * np.pi * big / tile
        if frm is None:
            P, R = rings(P, R, (.02, .20, .55))                                      # where the roots widen
            body = gnarl or (lambda th, d: 1 + knots * (np.sin(2 * th + ph[0] + 1.3 * d) + .6 * np.sin(3 * th + ph[1] - 2 * d))); fl = lambda th, d: body(th, d) + flare * np.clip(1 - (d - .3) / foot, 0, 1.4) ** 2 * np.maximum(.1, 1 + .7 * np.sin(4 * th + ph[2]) + .5 * np.sin(5 * th + ph[3])) + (.24 * np.exp(-((d - .3 - knot) / .4) ** 2) * (1 + .4 * np.sin(3 * th + ph[1])) if knot else 0)
        else: fl = (lambda th, d: 1 + knots * 1.3 * np.sin(2 * th + ph[0] + 2 * d) * np.sin(3.1 * d + ph[1])) if s > 4 else None
        M.tint = rel(col + (np.asarray(high) - col) * np.clip(1 - big / r[1] * 1.3, 0, 1), rng.uniform(.9, 1.06)); T.tube(M, P, R, s, tile, max(1, round(c)) if s > 4 else max(.12, c), 0, rng.random(), fl)
        if frm is None and gnarl: a, b = np.meshgrid(np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))], np.linspace(0, 2 * np.pi, s + 1), indexing='ij'); dark = np.array([gnarl(y, x) for x, y in zip(a.ravel(), b.ravel())]); M.col[-1] = np.array(M.col[-1]); M.col[-1][:len(dark)] *= np.clip(dark, .3, 1.1)[:, None] ** 2.4      # shade in the folds of an old olive
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
def cloud(rng, c, r, per_m3): return np.concatenate([a + unit(rng.normal(0, 1, (k, 3))) * rng.random((k, 1)) ** .4 * b * .92 for a, b in zip(c, r) for k in [max(6, int(4.2 * np.prod(b) * per_m3))]])
def spiral(rng, n): a = np.arange(n) * 2.39996 + rng.uniform(0, 6); return a, np.sqrt((np.arange(n) + .5) / n)

# ---------------------------------------------------------------- species
AVENUE = dict(plane=dict(big=1.52, lobe=.295, tall=1.0, fat=.55, limbs=(3, 5), out=(.38, .62), rise=(.42, .62), tile=1.6, card=.78, dens=10.5, most=1650, full=82., droop=.55, radial=.34, inside=.17, gaps=.17, dry=.05, hang=.9, tint=(1.45, 1.42, 1.30), mid=(.86, 1.02, 1.25)),
              nettle=dict(big=1.60, lobe=.30, tall=.82, fat=.70, limbs=(3, 5), out=(.35, .62), rise=(.42, .62), tile=1.8, card=.60, dens=17., most=1700, full=46., droop=.55, radial=.28, inside=.18, gaps=.06, dry=.015, hang=.5, tint=(1.08, 1.05, 1.0)))
def join(c, s):
    """No cloud of leaves floats free: from the middle outwards, one that does not reach into the crown is pulled in"""
    done = [int(np.argmin(np.linalg.norm(c[:, :2] - c[:, :2].mean(0), axis=1)))]
    while len(done) < len(c):
        rest = [i for i in range(len(c)) if i not in done]; d = np.linalg.norm(c[rest][:, None] - c[done][None], axis=2); gap = d - .7 * (s[rest][:, None] + s[done][None]); a, b = np.unravel_index(gap.argmin(), gap.shape); i, j = rest[a], done[b]
        if gap[a, b] > 0: c[i] += (c[j] - c[i]) * gap[a, b] / d[a, b]
        done.append(i)
    return c
def avenue(kind, rng, middle, wear, leaf, bark, height, spread, trunk, clear):
    """Free trunk, a fork into a few steep, nearly straight limbs, a tall crown of separate leaf clouds whose lowest sprays hang down to the clear height (photos avenida 262, 263, 264)"""
    k = AVENUE[kind]; R = spread / 2; H = height - clear; lean = rng.normal(0, .015 * height, 2); s0 = np.clip(R * k['lobe'], .7, 1.8); n = max(18, round(1.5 * H * R / s0 ** 2 * k['fat'])); t = (np.arange(n) + .5) / n; s = s0 * rng.uniform(.62, 1.35, n) * (1.08 - .3 * t); a = np.arange(n) * 2.39996 + rng.uniform(0, 6); full = np.sin(np.pi * np.clip(.20 + .74 * t, 0, 1)) ** k['fat']; w = np.maximum(R * full - s * .85, .1) * np.where(rng.random(n) < .22, rng.uniform(.2, .6, n), rng.uniform(.80, 1.05, n))
    r = np.c_[s, s, s * k['tall']]; c = np.c_[lean[0] * t + np.cos(a) * w, lean[1] * t + np.sin(a) * w, clear + r[:, 2] * .9 + (H - r[:, 2] * 1.9) * t ** .9]; join(c, s); mid = clear + H * .42; Q = Quads(); size = np.clip(H * R / k['full'], .5, 1.15); fork = clear * rng.uniform(.78, .95) + .2
    P = stem(rng, fork, lean * .3, .05); m = int(rng.integers(*k['limbs'])); b0 = rng.uniform(0, 6); limbs = []; X = list(P); drop = 0.
    def limb(at, b, out, rise): e = np.array([P[-1][0] + R * out * np.cos(b), P[-1][1] + R * out * np.sin(b), clear + H * rise]); d = np.linalg.norm((e - c) / r, axis=1); j = d.argmin(); e = c[j] + (e - c[j]) * min(1., .5 / d[j]); q = crook(rng, X[at], e, rng.uniform(.03, .10), .07); limbs.append((at, q)); first = len(X); X.extend(q); return first + int(len(q) * rng.uniform(.35, .55))
    for j in range(m):                                                               # heavy limbs leave one below the other, each forks once more
        b = b0 + j * 6.283 / m + rng.normal(0, .25); at = len(P) - 1 - round(drop / .35); drop += rng.uniform(.25, .6); on = limb(at, b, rng.uniform(*k['out']) if j else .25, rng.uniform(*k['rise']) if j else .74); limb(on, b + rng.choice([-1, 1]) * rng.uniform(.6, 1.1), rng.uniform(.5, .78), rng.uniform(.34, .72))
    grade = lambda z: np.interp(z, (0, 1.2, clear), (.76, .94, 1.14) if kind == 'plane' else (1., 1., 1.))      # plane: rough and dark at the foot, clean and pale higher up (photos avenida 262, 12)
    if middle: T_ = np.r_[P[:1] - [0, 0, .3], P[[0, 2, -1]]]; tone = np.array(k.get('mid', (1, 1, 1))); Q.lift = .4 if kind == 'plane' else 0.; Q.trunk(T_, [trunk * 1.4, trunk * 1.35, trunk, trunk * .6], 7, rel(bark) * tone * grade(T_[:, 2])[:, None]); [Q.trunk([X[at], *q[[len(q) // 3, 2 * len(q) // 3, -1]]], np.array([.66, .46, .28, .06]) * trunk * (1 if at < len(P) else .7), 4, rel(bark * k['tint'], .85) * tone, step=9) for at, q in limbs]; mid_crown(Q, rng, (c, r), 520, k['card'] * k['big'] * size ** .5, leaf, mid, droop=k['droop'] * .6); return [Q.mesh('mid', 'leaf_' + kind)]
    X, par, r_ = branches(rng, P, limbs, cloud(rng, c, r, 3.2), trunk, .0075 if kind == 'plane' else .006, .47, .0135 if kind == 'plane' else .0105, step=.5, kill=.7, reach=3., wob=.2, up=.08); M = Wood()
    if kind == 'plane':                                                              # a flowing fork: the trunk thins towards it and the heavy limbs start nearly as thick
        n0 = len(P); low = min(X[par[i], 2] for i in range(n0, len(X)) if par[i] < n0 and r_[i] > .22 * trunk)
        r_[:n0] *= 1 - .18 * np.clip((X[:n0, 2] - .8) / (low - .8), 0, 1) - .3 * np.clip((X[:n0, 2] - low + .5) / max(.5, X[n0 - 1, 2] - low + .5), 0, 1)
        for i in range(n0, len(X)):
            if r_[i] > .22 * trunk: r_[i] = max(r_[i], r_[par[i]] * (.97 if par[i] < n0 else 1.) - .04 * np.linalg.norm(X[i] - X[par[i]]))
        for i in range(1, n0): r_[i] = max([r_[i], *(1.04 * r_[j] for j in range(n0, len(X)) if par[j] == par[i] and r_[i] > .1 * trunk)])      # the tube goes straight on, limbs leave it sideways: no lip
    boughs(M, rng, X, par, r_, k['tile'], bark, bark * k['tint'], knots=.035 if kind == 'plane' else .022, foot=.45, flare=.42, knot=0 if kind == 'plane' else fork - .5 * drop); M.col = [c * grade(v[:, 2])[:, None] for v, c in zip(M.v, M.col)]
    crown(Q, rng, (c, r), k['dens'], round(k['most'] * size ** 1.3), k['card'], leaf, X, mid, up=.15, radial=k['radial'], inside=k['inside'], gaps=k['gaps'], holes=1.45, droop=k['droop'], dry=k['dry'] * (.3 + 1.7 * wear), snap=.7, grow=1., base=lambda h: np.full_like(h, clear - k['hang'])); return [M.mesh('wood', [kind], wear, rng, foot=.8), Q.mesh('leaves', 'leaf_' + kind)]
@species
def plane(*a, **k):
    """London plane (Platanus x hybrida) of an avenue: pale patched trunk, big leaves, photos avenida 260 to 264"""
    return avenue('plane', *a, **k)
@species
def nettle(*a, **k):
    """Nettle tree (Celtis australis), also good for elms: slim smooth grey trunk, fine drooping sprays, photos avenida 262 and restauradores 274"""
    return avenue('nettle', *a, **k)
@species
def pine(rng, middle, wear, leaf, bark, height, spread, trunk, clear=.46):
    """Stone pine, castle photos 734, 743, 444: bare trunk to `clear` of the height, limbs like the ribs of an umbrella, a dome of clumps with bright tops, dark hollow below"""
    R = spread / 2; fork = height * clear; lean = rng.normal(0, .022 * height, 2); n = max(10, round(.75 * R * R)); a, q = spiral(rng, n); s = np.clip(R * .25, .8, 1.5) * rng.uniform(.88, 1.12, n); deep = np.clip(.30 * height, 2.4, 3.9); rim = height - deep
    c = np.c_[lean[0] + np.cos(a) * q * (R - s * .75), lean[1] + np.sin(a) * q * (R - s * .75), rim + s * .66 + (deep - s * 1.35) * (1 - q ** 2) ** .55] + rng.normal(0, .07, (n, 3)); r = np.c_[s, s, s * .72]; mid = height * .62; Q = Quads()
    P = stem(rng, fork, lean * .7, .07); limbs = []; m = max(5, round(n * .24)); b = np.arange(m) * 6.283 / m + rng.uniform(0, 6) + rng.normal(0, .15, m)
    for k in range(m): w = R * rng.uniform(.42, .60) if k else R * .12; e = np.array([P[-1][0] + w * np.cos(b[k]), P[-1][1] + w * np.sin(b[k]), rim + rng.uniform(.50, .75) * deep]); at = len(P) - 1 - int(rng.integers(0, 9)); limbs.append((at, crook(rng, P[at], e, rng.uniform(.02, .16), .05)))
    if middle: Q.trunk(np.r_[P[:1] - [0, 0, .3], P[[0, 2, -1]]], [trunk * 1.3, trunk * 1.25, trunk, trunk * .8], 7, rel(bark)); [Q.trunk([P[at], q[len(q) // 2], q[-1]], [trunk * .5, trunk * .36, trunk * .2], 4, rel(bark, .85), step=9) for at, q in limbs]; mid_crown(Q, rng, (c, r), 590, 1.15, leaf, mid, droop=-.2); return [Q.mesh('mid', 'leaf_pine')]
    n0 = len(P); ids = []
    for at, q in limbs: ids.append(n0); n0 += len(q)
    for i, (at, q) in enumerate(list(limbs)):                                             # every limb forks once or twice on the way up
        for k in range(1 + i % 2): j = int(len(q) * rng.uniform(.25, .6)); b_ = math.atan2(*(q[-1] - q[0])[1::-1]) + rng.choice([-1, 1]) * rng.uniform(.6, 1.2); w = R * rng.uniform(.25, .4); e = q[j] + [w * np.cos(b_), w * np.sin(b_), 0]; e[2] = rim + rng.uniform(.45, .7) * deep; limbs.append((ids[i] + j, crook(rng, q[j], e, rng.uniform(.02, .1), .05)))
    X, par, r_ = branches(rng, P, limbs, cloud(rng, c - [0, 0, .25], r, 6), trunk, .017, .47, .045, step=.45, kill=.62, reach=2.6, wob=.24, up=.02, whole=True); M = Wood(); boughs(M, rng, X, par, r_, 2., bark, bark * [1.12, 1.0, .92], knots=.02, knot=fork - 1.2)
    crown(Q, rng, (c, r), 19, 2900, .54, leaf, X, mid, up=.95, radial=.55, inside=.05, gaps=.10, base=lambda h: rim + .12 * deep * (h < R * .55)); return [M.mesh('wood', ['pine'], wear, rng), Q.mesh('leaves', 'leaf_pine')]
def gnarled(rng, k):
    """Old olive trunk: uneven, three deep folds that wind about 40 degrees round it per metre"""
    p = rng.uniform(0, 6, 5); f = p[4] + np.array([0, 1.8, 4.0]) + rng.normal(0, .25, 3); return lambda th, d: 1.08 + k * (.75 * np.sin(2 * th + p[0] + 2.1 * d) + .4 * np.sin(3 * th + p[1] - 1.7 * d) + .5 * np.sin(5 * d + p[3]) * np.sin(th + p[4])) - sum(w * np.exp(6 * (np.cos(th + .7 * d - a) - 1)) for a, w in zip(f, (.55, .45, .34)))
@species
def olive(rng, middle, wear, leaf, bark, height, spread, trunk, clear=.30):
    """Olive, photos 1471 and castle 734, 754, 454: short knotted trunk, two to four crooked limbs, loose round grey-green crown. Good from 1.8 m (young, Cristo Rei) to 7 m"""
    R = spread / 2; fork = height * clear; lean = rng.normal(0, .035 * height, 2); H = height - fork; n = max(7, round(5 * R ** 1.15 * 1.05)); a, q = spiral(rng, n); s = R * np.clip(.62 - .035 * n ** .8, .26, .5) * rng.uniform(.75, 1.25, n); up = rng.permutation(np.linspace(.0, 1, n)); w = (R - s * .8) * (.35 + .65 * np.sin(np.pi * np.clip(.18 + .72 * up, 0, 1)) ** .7) * (.55 + .45 * q); c = np.c_[lean[0] + np.cos(a) * w, lean[1] + np.sin(a) * w, fork * .95 + s * .8 + (H - s * 1.6) * up] + rng.normal(0, .03 * height, (n, 3)); c[:, 2] = np.minimum(c[:, 2], height - s * .85); r = np.c_[s, s, s * .85]; mid = fork + H * .4; Q = Quads(); size = np.clip(.085 * height, .30, .52)
    P = stem(rng, fork, lean * .6, .02 * height, .2); limbs = []; m = int(rng.integers(2, 5)); b0 = rng.uniform(0, 6)
    for k in range(m): b = b0 + k * 6.283 / m + rng.normal(0, .25); w = R * rng.uniform(.25, .5); e = np.array([P[-1][0] + w * np.cos(b), P[-1][1] + w * np.sin(b), fork + H * rng.uniform(.30, .5)]); at = len(P) - 1 - int(rng.integers(0, 2)); q = bow(P[at], e, rng.uniform(.0, .14), max(4, round(np.linalg.norm(e - P[-1]) / .22))); limbs.append((at, q + rng.normal(0, .012 * height, q.shape)))
    if middle: Q.trunk(np.r_[P[:1] - [0, 0, .3], P[[0, 2, -1]]], [trunk * 1.35, trunk * 1.3, trunk, trunk * .9], 7, rel(bark)); [Q.trunk([P[at], q[len(q) // 2], q[-1]], [trunk * .55, trunk * .4, trunk * .2], 4, rel(bark, .9), step=9) for at, q in limbs]; mid_crown(Q, rng, (c, r), 600, np.interp(height, (2.8, 5.4), (1.15, 1.55)) * size, leaf, mid, droop=.1, stand=.45); return [Q.mesh('mid', 'leaf_olive')]
    X, par, r_ = branches(rng, P, limbs, cloud(rng, c, r, 40 / max(1, height / 4) ** 1.5), trunk, .0055, .5, .0125, step=.05 * height, kill=.07 * height, reach=.5 * height, wob=.35, up=.04); M = Wood(); boughs(M, rng, X, par, r_, 1., bark, bark * [1.05, 1.06, 1.06], knots=.09, foot=.38, flare=.48, gnarl=gnarled(rng, .12), tol=11, round_=20)
    crown(Q, rng, (c, r), 5.6 / size ** 2, 2900, size, leaf, X, mid, up=.35, radial=.75, inside=.05, gaps=.12, droop=.15, snap=.35); return [M.mesh('wood', ['olive'], wear, rng, foot=.3), Q.mesh('leaves', 'leaf_olive')]
def dome(kind, rng, middle, wear, leaf, bark, height, spread, trunk, clear, size, most, cards, flowers=0, lobe=.30):
    """Short trunk that parts into a few crooked limbs under a broad round crown"""
    R = spread / 2; H = height - clear; lean = rng.normal(0, .02 * height, 2); n = max(9, round(.8 * R * R)); a, q = spiral(rng, n); s = np.clip(R * lobe, .7, 1.8) * rng.uniform(.8, 1.2, n); up = rng.permutation(np.linspace(0, 1, n))
    w = np.maximum(R - s * .8, .1) * (.6 + .4 * np.sin(np.pi * np.clip(.2 + .7 * up, 0, 1))) * (.45 + .55 * q); c = np.c_[lean[0] + np.cos(a) * w, lean[1] + np.sin(a) * w, clear + s * .6 + np.maximum(H - s * 1.45, 0) * up * (1 - .35 * q ** 2)]; r = np.c_[s, s, s * .85]; join(c, s); mid = clear + H * .4; Q = Quads(); cells = 3 if flowers else 4
    fork = clear * rng.uniform(.8, .95); P = stem(rng, fork, lean * .5, .04, .25); limbs = []; m = int(rng.integers(3, 6)); b0 = rng.uniform(0, 6)
    for k in range(m): b = b0 + k * 6.283 / m + rng.normal(0, .25); w_ = R * (rng.uniform(.4, .62) if k else .15); e = np.array([P[-1][0] + w_ * np.cos(b), P[-1][1] + w_ * np.sin(b), clear + H * rng.uniform(.35, .65)]); at = len(P) - 1 - int(rng.integers(0, 2)); limbs.append((at, crook(rng, P[at], e, rng.uniform(.0, .12), .07, .35)))
    def bloom(k, L):                                                                 # upright red clusters on the outside of the crown: the sheet's fourth cell
        i = rng.integers(0, n, k); o = unit(rng.normal(0, 1, (k, 3)) + [0, 0, .6]); p = c[i] + o * r[i]; d = unit(o + [0, 0, 1.2]); f = unit(np.cross(d, unit(rng.normal(0, 1, (k, 3))))); f *= np.where((f * o).sum(1) < 0, -1, 1)[:, None]; Q.cards(p - d * L * .3, d, f, L, L * .9, np.full(k, 3), rel((.42, .018, .012))[None] * rng.uniform(.8, 1.2, (k, 1)), unit(f + o), rng.random(k) < .5)
    if middle:
        Q.lift = .4; Q.trunk(np.r_[P[:1] - [0, 0, .3], P[[0, 2, -1]]], [trunk * 1.4, trunk * 1.3, trunk, trunk * .85], 7, rel(bark)); [Q.trunk([P[at], q_[len(q_) // 2], q_[-1]], [trunk * .55, trunk * .4, trunk * .2], 4, rel(bark, .9), step=9) for at, q_ in limbs]; mid_crown(Q, rng, (c, r), cards, size * 1.9, leaf, mid, droop=.1, stand=.4, cells=cells)
        if flowers: bloom(flowers // 3, size * .9)
        return [Q.mesh('mid', 'leaf_' + kind)]
    X, par, r_ = branches(rng, P, limbs, cloud(rng, c, r, 4), trunk, .007, .48, .014, step=.4, kill=.6, reach=2.5, wob=.25, up=.05); M = Wood(); boughs(M, rng, X, par, r_, 1., bark, bark * 1.08, knots=.06, foot=.4, flare=.45)
    crown(Q, rng, (c, r), 4.6 / size ** 2, most, size, leaf, X, mid, up=.3, radial=.5, inside=.14, gaps=.08, droop=.2, snap=.5, grow=1.25, cells=cells)
    if flowers: bloom(flowers, size * .75)
    return [M.mesh('wood', ['olive'], wear, rng, foot=.5), Q.mesh('leaves', 'leaf_' + kind)]      # the olive's grey cracked bark serves both, only the colour differs
@species
def coral(rng, middle, wear, leaf, bark, height, spread, trunk, clear):
    """Cockspur coral tree (Erythrina crista-galli), the city's list for the Marques de Pombal roundabout: broad low crown, big leaves of three leaflets, a few red clusters in summer. No close photo on disk"""
    return dome('coral', rng, middle, wear, leaf, bark, height, spread, trunk, clear, size=.60, most=1500, cards=430, flowers=45)
@species
def oak(rng, middle, wear, leaf, bark, height, spread, trunk, clear):
    """Holm oak (Quercus ilex): the city's list only says Quercus sp. Dense dark dome of small leaves. No close photo on disk"""
    return dome('oak', rng, middle, wear, leaf, bark, height, spread, trunk, clear, size=.44, most=2500, cards=600, lobe=.38)
def olive_pot(shape=0, level='near', seed=0, wear=.3, height=1.6, pot=(.45, .40), pot_colour=(.022, .022, .024), leaf=(.140, .170, .082), bark=BARK['olive']):
    """Young olive in a dark square planter that narrows downwards, photo 1139: thin trunk, loose narrow crown. height is with the planter; origin under the planter. Scale the object by .8 for the small one. 'mid' and 'far' are the same light version"""
    names = [f'trees_olive_pot_{zlib.crc32(repr((shape, level == "near", seed, wear, height, pot, pot_colour, leaf, bark)).encode())}_{k}' for k in (('wood', 'leaves') if level == 'near' else ('light',))]; old = [bpy.data.meshes.get(k) for k in names]
    if None not in old: return old
    rng = np.random.default_rng([9, shape, seed]); W, h = pot[0] / 2, pot[1]; t = height - h; M = Wood(); Q = Quads(); sq = lambda w, z: np.array([(-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z)]); grey = np.asarray(pot_colour, float); dust = grey + [.030, .027, .022]; soil = h - .028; rings = [sq(W * .80, 0), sq(W * .83, .06), sq(W, h - .012), sq(W - .008, h), sq(W - .028, h), sq(W - .032, soil)]
    wide = (.10, .17, .13)[shape]; m = (2, 3, 3)[shape]; n = 9; up = (np.arange(n) + .5) / n; a = np.arange(n) * 2.4 + rng.uniform(0, 6); s = t * .125 * rng.uniform(.8, 1.25, n) * (1.12 - .45 * up); c = np.c_[np.cos(a) * t * wide * (1.2 - .8 * up), np.sin(a) * t * wide * (1.2 - .8 * up), h + t * (.42 + .53 * up)]; r = np.c_[s, s, s * 1.15]
    k = 5; b = rng.uniform(0, 6) + np.arange(k) * 2.4; w = t * rng.uniform(.17, .23, k); c = np.r_[c, np.c_[np.cos(b) * w, np.sin(b) * w, h + t * rng.uniform(.5, .97, k)]]; r = np.r_[r, np.full((k, 3), .045)]; n += k      # single twigs that stick out
    X, par, thick, tops = [np.array([0, 0, soil - .04])], [-1], [.012], []; lean = rng.uniform(0, 6)
    for j in range(m):                                                               # thin stems out of one root, slightly crossing
        e = lean + j * 6.283 / m; f = np.linspace(0, 1, 5)[:, None]; P = np.array([np.cos(e), np.sin(e), 0]) * (.03 + .07 * t * np.sin(f * 2.4)) + Z * (soil - .01 + (t * .52 + .02) * f) + rng.normal(0, .006, (5, 3)); par += [0, *range(len(X), len(X) + 4)]; X += list(P); thick += [.0125, .0115, .0105, .0095, .008]; tops.append(len(X) - 1)
    for i in range(n):                                                               # every tuft hangs on its own side shoot
        j = min((q for o in tops for q in (o, o - 1)), key=lambda q: np.linalg.norm(X[q] - c[i])); e = c[i] - [0, 0, r[i, 2] * .8]; par += [j, len(X)]; X += [(X[j] + e) / 2 - [0, 0, .015], e]; thick += [.006, .0045] if i < n - 5 else [.004, .002]
    if level != 'near':
        [Q.add([rings[0][k], rings[0][(k + 1) % 4], rings[3][(k + 1) % 4], rings[3][k]], unit((rings[0][k] + rings[0][(k + 1) % 4]) * [1, 1, 0]), FLAT, rel(grey * .8 + dust * .2)) for k in range(4)]; Q.add(rings[3], Z, FLAT, rel((.05, .04, .03))); [Q.trunk([X[o - 4], X[o - 1], X[o]], [.017, .015, .011], 3, rel(bark), step=9) for o in tops]; mid_crown(Q, rng, (c, r), 64, .22, leaf, h + t * .6); me = [Q.mesh('x', 'leaf_olive')]
    else:
        for j, (A, B) in enumerate(zip(rings, rings[1:])): [M.quad(np.array([A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]]), np.clip((dust, grey, grey * 1.5, dust * 1.1, (.10, .092, .080))[j], 0, 1), 1) for k in range(4)]      # dust at the foot and on the rim, a pale water line inside
        g = np.linspace(-1, 1, 7) * (W - .032); S = np.stack([*np.meshgrid(g, g, indexing='xy'), np.full((7, 7), soil)], -1); S[1:-1, 1:-1, :2] += rng.uniform(-.012, .012, (5, 5, 2)); S[1:-1, 1:-1, 2] += rng.uniform(-.008, .012, (5, 5))      # soil with gravel: the pot material, no picture
        [M.quad(np.array([S[i, j], S[i, j + 1], S[i + 1, j + 1], S[i + 1, j]]), rel((.042, .030, .022)) * rng.uniform(.45, 1.5) ** 1.5, 1) for i in range(6) for j in range(6)]; X = np.array(X); r_ = np.array(thick); kids = T.children(par); M.tint = rel(bark, .9); starts = [(0, k) for k in kids[0]]
        while starts:
            frm, i = starts.pop(); ch = [frm, i]
            while kids[ch[-1]]: k0, *ks = kids[ch[-1]]; starts += [(ch[-1], k) for k in ks]; ch.append(k0)
            T.tube(M, X[ch], np.minimum(r_[ch], r_[i]), 5 if frm == 0 else 3, .5, .2, 0, rng.random())
        twigs = np.concatenate([X[par[i]] + (X[i] - X[par[i]]) * np.linspace(0, 1, 5)[:, None] for i in range(1 + 5 * m, len(X))]); one = n - 5; d = unit(c[one:] - X[[par[len(X) - 1 - 2 * q] for q in range(4, -1, -1)]] + [0, 0, .1]); g = unit(np.cross(d, rng.normal(0, 1, (5, 3)))); [Q.cards(c[one:] - d * back, d, unit(np.cross(d, rng.normal(0, 1, (5, 3)))), .17, .16, (np.arange(5) + k_) % 4, rel(leaf)[None].repeat(5, 0), g, np.zeros(5, bool)) for k_, back in enumerate((.04, .12, .21))]; crown(Q, rng, (c[:one], r[:one]), 80, 340, .20, leaf, twigs, h + t * .55, up=.5, radial=.75, inside=.08, gaps=0, snap=.3); me = [M.mesh('x', ['olive', 'pot'], wear, rng, smooth=35, foot=.05), Q.mesh('x', 'leaf_olive')]
    for m, k in zip(me, names): m.name = k
    return me

def frond(q, rng, o, d, L, W, sag, col, row, segs, across, roll=0., vee=.55):
    """Feather leaf: midrib from o in direction d that gravity bends down by `sag`; both halves rise from the rib and hang at the ends"""
    t = np.linspace(0, 1, segs + 1); e = np.zeros((segs + 1, 3)); p = np.array(o, float); e[0] = p; v = np.array(d, float)
    for k in range(segs): v = unit(v - Z * sag / segs * (.5 + 1.4 * t[k]) * (v[2] > -.9)); p = p + v * L / segs; e[k + 1] = p
    tan = unit(np.gradient(e, axis=0)); h = unit(np.cross(tan, Z) + 1e-6 * np.array([1, 0, 0])); h = unit(h * np.cos(roll) + np.cross(tan, h) * np.sin(roll)); nrm = np.cross(h, tan)
    for sg in (-1, 1):
        rows = [e]
        for a in ((vee, -.25) if across == 2 else (vee * .55,)): rows.append(rows[-1] + (h * sg * np.cos(a) + nrm * np.sin(a)) * W / across)
        G = np.stack(rows[::sg], 1); g = np.linspace(0, 1, across + 1)[::sg]; uv = np.stack(np.broadcast_arrays(t[:, None], 1 - (row + 1) * .234375 + .003 + g[None] * .228), -1); out = unit(nrm[:, None] + sg * h[:, None] * (.35 - .55 * (1 - g)[None, :, None])); q.grid(G, out, uv, np.asarray(col))
@species
def date_palm(rng, middle, wear, leaf, bark, height, length, trunk=.37, fronds=84, width=.62, low=-.55, sag=1.15, boots=1.8):
    """Canary date palm (Phoenix canariensis): thick dark trunk with leaf scars, dense round head. Only trunks on disk (avenida 260, 262), the head is from general knowledge. A slim true date palm: trunk=.21, fronds=52, width=.5, sag=.85, boots=1.35, leaf=(.10, .135, .056)"""
    Q = Quads(); lean = rng.normal(0, .012 * height, 2); P = stem(rng, height, lean, .02, .7); top = P[-1]; n = 46 if middle else fronds; a, f = np.arange(n) * 2.39996 + rng.uniform(0, 6), (np.arange(n) + .5) / n
    for i in range(n):                                                               # from the spear in the middle to the oldest leaves below
        el = 1.45 - (1.45 - low) * f[i] ** .82 + rng.normal(0, .06); az = a[i] + rng.normal(0, .12); d = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)]); o = top + [np.cos(az) * trunk * .55 * f[i], np.sin(az) * trunk * .55 * f[i], .35 - .55 * f[i]]; old = max(0, f[i] - .55) / .45; c = rel(leaf, (1.12 - .34 * old) * rng.uniform(.88, 1.1)) * np.array([1 + .25 * old * wear, 1, 1 - .1 * old])
        if f[i] > .95 and rng.random() < wear: c = rel((.16, .115, .06))
        frond(Q, rng, o, d, length * (.72 + .28 * min(1, f[i] * 4)) * rng.uniform(.93, 1.05), width * (1.25 if middle else 1), sag * (.45 + .75 * np.cos(el)) * rng.uniform(.85, 1.15), c, i % 2, 5 if middle else 7, 1 if middle else 2, rng.normal(0, .3))
    if middle: Q.trunk(np.r_[P[:1] - [0, 0, .3], P], [trunk * 1.2, trunk * 1.15] + [trunk] * (len(P) - 2) + [trunk * boots * .9], 7, rel(bark), v=(.036, .060), step=9); Q.blob(top + [0, 0, .1], np.array([.6, .6, .7]) * trunk * 2.4, rel(bark, .55)); return [Q.mesh('mid', 'leaf_palm')]
    M = Wood(); z = P[:, 2]; g = trunk * (1 + .06 * np.sin(z * 1.3 + rng.uniform(0, 6)) + .05 * np.sin(z * 3.1)); g = np.where(z > height - .9, g * (1 + (boots - 1) * np.sin(np.clip((z - height + .9) / .9, 0, 1) * 2.4)), g); P, g = T.spline(np.r_[P[:1] - [0, 0, .3], P, [top + [0, 0, .35]]], np.r_[g[0], g, .12], 7, 4); P, g = rings(P, g, (.02, .22, .5, .9)); ph = rng.uniform(0, 6, 2); M.tint = rel(bark); T.tube(M, P, g, 18, 2., 1, 0, rng.random(), lambda th, d: 1 + .02 * np.sin(2 * th + ph[0] + d) + .22 * np.clip(1 - (d - .3) / .5, 0, 1.3) ** 2 * np.maximum(.2, 1 + .5 * np.sin(5 * th + ph[1]))); q = np.clip(M.v[-1][:, 2] / height, 0, 1)[:, None]; M.col[-1] = M.col[-1] * (np.array([1.12, 1.16, 1.22]) * (1 - q) + np.array([.85, .78, .70]) * q)
    b = round(fronds * .93)                                                          # stumps of cut leaves round the head ("pineapple")
    for i in range(b): az = i * 2.39996; h = i / b; el = np.interp(h, (0, 1), (.35, 1.0)); r0 = trunk * np.interp(h, (0, .5, 1), (1.02, boots * .9, boots * .55)); o = top + [np.cos(az) * r0, np.sin(az) * r0, -.95 + 1.1 * h]; d = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)]); l = rng.uniform(.05, .30); M.tint = rel(bark * rng.uniform(.9, 1.7) * [1.05, .98, .85]); T.tube(M, [o - d * .08, o + d * l], [.075, .045], 4, 1., .12, 0, rng.random())
    for az in rng.uniform(0, 6.283) + np.arange(4) * 1.7: frond(Q, rng, top + [np.cos(az) * trunk, np.sin(az) * trunk, .1], np.array([np.cos(az) * .8, np.sin(az) * .8, .6]), rng.uniform(1.2, 1.6), .20, 2.6, rel((.42, .19, .035)), 0, 4, 1)      # orange fruit stalks
    return [M.mesh('wood', ['datepalm'], wear, rng, smooth=50), Q.mesh('leaves', 'leaf_palm')]
def fan(q, o, d, n, size, cell, col, rows, hang):
    """Fan leaf: hub at o, middle ray along d, front along n; stiff, folded along the middle, ends hanging by `hang`"""
    side = unit(np.cross(d, n)); U, S = np.meshgrid(np.linspace(0, 1, rows + 1) ** .8, np.linspace(-1, 1, 3), indexing='ij'); x, y = (U - .293) * size, S * .47 * size; ray = x[..., None] * d + y[..., None] * side; drop = hang * np.maximum(U - .5, 0) ** 1.5 * size; P = o + ray + .42 * np.abs(y)[..., None] * n - drop[..., None] * Z
    N = unit(n - .5 * np.sign(S)[..., None] * side + ray * .5 / size); uv = np.stack([cell * .5 + .003 + U * .494, .53125 - .234375 - S * .2315], -1); q.grid(P, N, uv, np.asarray(col))
@species
def washingtonia(rng, middle, wear, leaf, bark, height, trunk, size=1.35, thatch=1.7):
    """Mexican fan palm (Washingtonia robusta), Alfama photos castle 1177, 1060, 1207: thin tall trunk, wide at the foot, an open star of stiff fans on visible stalks, a straw skirt of dead ones (`thatch` metres long; thatch=0: cut clean)"""
    Q = Quads(); lean = rng.normal(0, .02 * height, 2); P = stem(rng, height, lean, .05, .9); top = P[-1]; n = 26 if middle else 36; a, f = np.arange(n) * 2.39996 + rng.uniform(0, 6), (np.arange(n) + .5) / n; straw = np.array([.36, .285, .185])
    def one(az, el, reach, c, sz, hang, rows, z0):
        d = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)]); o = top + [np.cos(az) * trunk * .7, np.sin(az) * trunk * .7, z0]; e = o + d * reach; s = unit(np.cross(d, Z) + 1e-6)
        if rows > 1 or middle and hang: Q.tube([o, e], [.026, .014], 3, np.clip(np.asarray(c) * [1.35, 1.15, .9], 0, 1), 1)
        fan(Q, e, d, unit(np.cross(s, d) + rng.normal(0, .45, 3)), sz, int(rng.integers(0, 2)), c, rows, hang)
    for i in range(n): el = 1.45 - 1.75 * f[i] ** .8 + rng.normal(0, .09); old = max(0, f[i] - .7) / .3; one(a[i] + rng.normal(0, .2), el, rng.uniform(.6, 1.05) * (.7 + .3 * min(1, 4 * f[i])), rel(leaf, rng.uniform(.75, 1.25)) * [1 + .5 * old * wear, 1, 1], size * rng.uniform(.85, 1.1), .35 + .6 * old, 1 if middle else 2, .25 - .35 * f[i])
    m = round(12 * thatch)
    for i in range(m): g = (i + .5) / m; one(i * 2.39996, -.55 - .95 * g ** .6 + rng.normal(0, .07), .75 - .6 * g + rng.uniform(0, .12), rel(straw, rng.uniform(.5, 1.15)), size * rng.uniform(.75, 1.), 0, 1, .10 - max(0, thatch - .75) * g)
    if middle: Q.trunk(np.r_[P[:1] - [0, 0, .3], P[[0, 1, -1]]], [trunk * 1.95, trunk * 1.75, trunk * 1.15, trunk * .85], 7, rel(bark), v=(.004, .028), step=4); return [Q.mesh('mid', 'leaf_palm')]
    M = Wood(); z = P[:, 2]; g = trunk * (1.06 - .22 * z / height); P, g = T.spline(np.r_[P[:1] - [0, 0, .3], P[:1], P[:1] + [0, 0, .35], P[1:], [top + [0, 0, .3]]], np.r_[g[0], g[0], g[0], g[1:], .05], 6, 4); P, g = rings(P, g, (.02, .25, .6, 1.1, 1.8)); ph = rng.uniform(0, 6, 2); M.tint = rel(bark); T.tube(M, P, g, 12, 1.86, 1, 0, rng.random(), lambda th, d: 1 + .02 * np.sin(2 * th + ph[0] + 2 * d) + .6 * np.clip(1 - (d - .3) / 1.2, 0, 1.2) ** 2.2 * np.maximum(.3, 1 + .35 * np.sin(5 * th + ph[1])))
    for i in range(12): az = i * 2.39996; o = top + [np.cos(az) * trunk * .8, np.sin(az) * trunk * .8, -.6 + .06 * i]; d = np.array([np.cos(az) * .75, np.sin(az) * .75, .66]); M.tint = rel(bark * rng.uniform(.7, 1.3) * [1.15, .95, .8]); T.tube(M, [o - d * .06, o + d * rng.uniform(.10, .22)], [.05, .028], 3, 1., .1, 0, rng.random())
    return [M.mesh('wood', ['fanpalm'], wear, rng, smooth=50), Q.mesh('leaves', 'leaf_palm')]

# ---------------------------------------------------------------- planting
def stand(kind, spots, seed=0, young=.1):
    """A row or grove that does not look planted by machine. spots: (x, y) or (x, y, z). Gives per tree (args, matrix, tint): args for the species call (add level=), matrix for the object or instance, tint an RGB factor for the instance colour.
    Three shapes, never the same twice running, any turn, height .85 to 1.15, width .9 to 1.1, lean up to 6 degrees, .3 m off the line, a share `young` of thin young trees"""
    rng = np.random.default_rng([KINDS.index(kind), seed]); last = -1
    for spot in spots:
        k = int(rng.choice([q for q in range(3) if q != last])); last = k; args = dict(shape=k); row = SHAPES[kind][2]
        if rng.random() < young and 'clear' in row and row['height'] > 8: args = dict(shape=2, height=round(row['height'] * .55, 2), spread=round(row['spread'] * .42, 2), trunk=round(row['trunk'] * .4, 3), clear=round(row['clear'] * .62, 2))
        w = rng.uniform(.9, 1.1); lean, to = np.radians(6 * rng.random() ** 1.5), rng.uniform(0, 6.283); off = rng.uniform(-.3, .3, 2); x, y, z = (*spot, 0.)[:3]
        yield args, Matrix.Translation((x + off[0], y + off[1], z)) @ Matrix.Rotation(lean, 4, (math.cos(to), math.sin(to), 0)) @ Matrix.Rotation(rng.uniform(0, 6.283), 4, 'Z') @ Matrix.Diagonal((w, w, rng.uniform(.85, 1.15), 1)), tuple(np.round(rng.uniform(.88, 1.12) * np.array([rng.uniform(.94, 1.08), 1, rng.uniform(.9, 1.05)]), 3))
