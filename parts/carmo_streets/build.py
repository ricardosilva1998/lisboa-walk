# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Floor of Rua do Carmo -> part.blend, floor.glb, floor_light.glb. After ground.py and tex.py:
python3 tools/slot.py blender -b --factory-startup -P parts/carmo_streets/build.py      (after setts.py and looks.py too)"""
import json, math, pathlib, sys
import bpy, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from slim import slim
HERE = pathlib.Path(__file__).resolve().parent; T = dict(np.load(HERE / 'cache/floor.npz')); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
rng = np.random.default_rng(9); K = rng.normal(0, 1, (3, 24, 2)); PH = rng.uniform(0, 6.28, (3, 24))
def noise(p, size, i): return np.sin(p @ (K[i] * 2.2 / size).T + PH[i]).mean(-1) * 2.2      # soft patches, about -1..1
def material(name, tex=None, normal=None, rough=.8, metal=0., strength=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; out = v.outputs[0]
    def img(f, data): n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(HERE / 'tex' / f'{f}.webp'), check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return n
    if tex:
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(img(tex + '_color', False).outputs[0], x.inputs[6]); nt.links.new(out, x.inputs[7]); out = x.outputs[2]
        q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(img((normal or tex) + '_orm', True).outputs[0], q.inputs[0]); nt.links.new(q.outputs[1], b.inputs['Roughness'])
        n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = strength; nt.links.new(img((normal or tex) + '_normal', True).outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    nt.links.new(out, b.inputs['Base Color']); return m
def add(name, tri, uv, col, mat, to, smooth=True):
    p, q, c = tri.reshape(-1, 3), uv.reshape(-1, 2), np.broadcast_to(col, tri.shape).reshape(-1, 3); _, first, inv = np.unique(np.round(np.c_[p * 500, q * 2000]).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1, 3)
    inv = inv[(inv[:, 0] != inv[:, 1]) & (inv[:, 1] != inv[:, 2]) & (inv[:, 0] != inv[:, 2])]; me = bpy.data.meshes.new(name); me.from_pydata(p[first].tolist(), [], inv.tolist()); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', q[first][inv.ravel()].astype('f4').ravel())
    a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c[first], np.ones(len(first))].astype('f4').ravel()); me.materials.append(mat); me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth)); me.update(); o = bpy.data.objects.new(name, me); to.objects.link(o); return o
new = lambda n: (c := bpy.data.collections.new(n), s.collection.children.link(c))[0]; real, far = new('floor'), new('floor_light')
def tone(k, base):      # soiled along walls and kerbs, paler where people walk, patches of 9 m and 2 m
    p = T[k][..., :2]; g = 1 + .08 * noise(p, 9, 0) + .06 * noise(p, 2.2, 1); g *= 1 - .28 * np.exp(-T[k + '_wall'] / .16) - (.12 * np.exp(-T[k + '_edge'] / .22) if k != 'sett' else .22 * np.exp(-T[k + '_edge'] / .20))
    return np.clip(g, .4, 1.25)[..., None] * np.array(base) * (1 + noise(p, 6, 2)[..., None] * np.array((.02, 0, -.025)))
turned = lambda k, a: (lambda p: np.stack([p[..., 0] * math.cos(a) - p[..., 1] * math.sin(a), p[..., 0] * math.sin(a) + p[..., 1] * math.cos(a)], -1))(T[k][..., :2])
light, dark, kerb = material('carmo_light', 'light'), material('carmo_dark', 'dark', 'light', strength=.8), material('carmo_kerb', 'kerb2', 'kerbstone')
fan = lambda q: q + np.stack([.10 * np.sin(q[..., 1] * 1.9 + .6 * np.sin(q[..., 0] * .8)), .10 * np.sin(q[..., 0] * 1.7 + .5)], -1)      # rows bend a little
add('floor_light', T['light'], fan(turned('light', .52)) / 6.1, tone('light', (1, 1, 1)), light, real); add('floor_dark', T['dark'], fan(turned('dark', .52)) / 6.1 + .37, tone('dark', (1, 1, 1)), dark, real)
S = np.load(HERE / 'cache/sett_next.npz'); p, e, w, patch = S['sett'][..., :2], S['edge'], S['track'], S['patch'][:, None]; g = 1 + .10 * noise(p, 9, 0) + .07 * noise(p, 2.2, 1); g = g * (1 - .24 * w) * (1 - .22 * np.exp(-e / .16)) * np.where(patch >= 0, 1.10 + .10 * np.sin(patch * 2.4), 1.) * .80; brown = np.clip(np.exp(-e / .30) * .8 + .25 * noise(p, 4, 2), 0, 1)[..., None]
o = add('floor_sett', S['sett'], S['uv'], np.clip(g, .3, 1)[..., None] * (1 + brown * np.array((.06, 0, -.10))), material('carmo_sett', 'sett2'), real); v = np.array([q.co[:2] for q in o.data.vertices]); near = {tuple(np.round(a * 500).astype(int)): b for a, b in zip(p.reshape(-1, 2), (1 - .26 * w + .12 * np.exp(-e / .25)).ravel())}; o.data.attributes.new('_rough', 'FLOAT', 'POINT').data.foreach_set('value', np.array([near.get(tuple(np.round(a * 500).astype(int)), 1.) for a in v], 'f4'))      # app/rossio.js: tyre tracks smoother, gutters duller
m, nt = (d := material('carmo_dirt_decal', rough=.95)), d.node_tree; b = nt.nodes['Principled BSDF']; i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(HERE / 'tex/kerbdirt.webp')); nt.links.new(i.outputs[0], b.inputs['Base Color']); nt.links.new(i.outputs[1], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'; add('floor_dirt_decal', S['dirt'], S['dirt_uv'], np.array((1., 1, 1)), m, real)
p, e = S['kerb'], S['kerb_edge']; add('floor_kerb', p, S['kerb_uv'], S['kerb_tone'] * np.clip(1 + .10 * noise(p[..., :2], 2.2, 1) - .34 * np.exp(-e / .09), .4, 1.15)[..., None], kerb, real); q = T['kerb']; add('floor_kerbbed', q - (0, 0, .022), q[..., :2] / 2.4, np.array((.16, .14, .11)), kerb, real, False)      # dirt in the joints: without it light shows through them
so = T['face_so']; add('floor_kerbface', T['face'], np.stack([so[..., 0], T['face'][..., 2]], -1) / 2.4, np.array((.66, .60, .51)), kerb, real, False)
# ---------- drains and covers: iron frames in the setts, a paved lid in the pavement in front of the jeweller's right pillar (25, 149)
walk = json.loads((HERE / 'data/walk.json').read_text()); iron = material('carmo_iron', rough=.5, metal=.5); pit = material('carmo_pit', rough=1.)
def box(tris, c, u, w, h, z0, z1, sides=True):      # c middle, u direction, half sizes
    v = np.array((-u[1], u[0])); q = [c + u * a * w + v * b * h for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; lo, hi = [(*p, z0(p)) for p in q], [(*p, z1(p)) for p in q]; tris += [[hi[0], hi[1], hi[2]], [hi[0], hi[2], hi[3]]]
    for i in range(4 * sides): j = (i + 1) % 4; tris += [[lo[i], lo[j], hi[j]], [lo[i], hi[j], hi[i]]]
I, P, H, B = [], [], [], []      # frames, pit, lift holes, ribs
for x, y, ux, uy, z, gx, gy, kind in walk['iron']:      # plane of the ground there: z + gradient
    c, u = np.array((x, y)), np.array((ux, uy)); top = lambda d: lambda p: z + (p[0] - x) * gx + (p[1] - y) * gy + d; v = np.array((-uy, ux))
    if kind == 'drain':
        box(P, c, u, .34, .20, top(-.05), top(-.0005 + .002))
        for e in (-1, 1): box(I, c + v * e * .215, u, .375, .022, top(-.05), top(.010)); box(I, c + u * e * .355, u, .022, .20, top(-.05), top(.010))
        for i in range(9): box(B, c + u * (-.30 + .075 * i), u, .017, .20, top(-.05), top(.009), False)      # ribs: only their tops, nobody sees 9 mm of side
    elif kind == 'cover':
        n = 28; ring = lambda r, d: [np.array((*(q := c + np.array((math.cos(a), math.sin(a))) * r), top(d)(q))) for a in np.linspace(0, 2 * math.pi, n + 1)]; a, b, f, g = ring(.36, .002), ring(.36, .009), ring(.30, .009), ring(.295, .004); m = np.array((*c, z + .004))
        for i in range(n):
            for lo, hi in ((a, b), (b, f), (f, g)): I += [[lo[i], lo[i + 1], hi[i + 1]], [lo[i], hi[i + 1], hi[i]]]
            I.append([g[i], g[i + 1], m])
        for i in range(-3, 4):
            for e in (-1, 1): w = math.sqrt(max(0, .27 ** 2 - (i * .08) ** 2)) / 2 - .012; box(B, c + v * i * .08 + u * e * (w + .012), u, w, .022, top(.003), top(.009), False)
    else:      # frame of a paved lid
        for e in (-1, 1): box(I, c + v * e * .44, u, .62, .014, top(-.03), top(.008)); box(I, c + u * e * .606, u, .014, .44, top(-.03), top(.008))
        for e in (-.34, 0, .34): box(I, c + u * e, u, .008, .44, top(-.03), top(.006))
        box(I, c, u, .60, .008, top(-.03), top(.006))      # inner bars (photos 25, 118)
        for e in (-1, 1): box(H, c + u * e * .45, u, .05, .035, top(-.03), top(.010))
for n, t, col, m in (('floor_iron', I, (.026, .025, .024), iron), ('floor_ribs', B, (.062, .058, .053), iron), ('floor_pit', P, (.004, .004, .004), pit), ('floor_lift', H, (.16, .15, .14), iron)): t = np.array(t); add(n, t, t[..., :2], np.array(col), m, real, False)
plain = material('carmo_far', rough=.85)      # one plain material, colour in the corners
for k, col in (('light', (.425, .365, .28)), ('sett', (.094, .091, .088)), ('dark', (.07, .07, .075))): p = T['far_' + k]; add('carmo_far_' + k, p, p[..., :2] * 0, np.array(col) * (1 + .10 * noise(p[..., :2], 9, 0)[..., None]), plain, far)
p = T['face'].copy(); p[0::2, 1, 2] += .015; p[1::2, 1:, 2] += .015; add('carmo_far_kerb', p, p[..., :2] * 0, np.array((.42, .365, .28)), plain, far, False)      # without them one looks under the pavement of the light floor
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True)
for name, c in (('floor', real), ('floor_light', far)):
    for o in s.objects: o.select_set(o.name in c.objects)
    bpy.ops.export_scene.gltf(filepath=str(HERE / f'{name}.glb'), use_selection=True, export_format='GLB', export_yup=True, export_image_format='WEBP', export_image_quality=84, export_vertex_color='MATERIAL', export_tangents=False, export_attributes=True)
    slim(HERE / f'{name}.glb'); print(name, sum(len(o.data.polygons) for o in c.objects), 'triangles', round((HERE / f'{name}.glb').stat().st_size / 1e6, 2), 'MB')
