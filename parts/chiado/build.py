# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Chiado's own ground -> part.blend, glb/floor.glb, glb/floor_light.glb. After floor.py and tex.py:
python3 tools/slot.py blender -b --factory-startup -P parts/chiado/build.py"""
import math, pathlib
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; T = dict(np.load(HERE / 'cache/floor.npz')); (HERE / 'glb').mkdir(exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
for k, q in np.load(HERE / 'cache/border.npz').items():      # strip along the border, from walk.py
    T[k] = np.concatenate([T[k], q]); T['far_' + k] = np.concatenate([T['far_' + k], q]); far_off = np.full((len(q), 3), 9., np.float32)
    for e in ('_wall', '_edge'): T[k + e] = np.concatenate([T[k + e], far_off])
    if k == 'sett': T['sett_turn'] = np.concatenate([T['sett_turn'], np.zeros(len(q))])
def skirts():      # the strip's pavement is higher than its roadway and had no upright face: where the two meet one of 25 cm, turned to the roadway
    t = np.load(HERE / 'cache/border.npz')['light']; e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); road = np.concatenate([T['sett'], T['asphalt']])[..., :2]; L = np.linalg.norm(e[:, 1, :2] - e[:, 0, :2], axis=1); a, b = [], []
    for (p, q), l in zip(e[L > .02], L[L > .02]): c = np.linspace(p, q, int(np.ceil(l)) + 1); a.append(c[:-1]); b.append(c[1:])
    a, b = np.concatenate(a), np.concatenate(b); u = (b - a)[:, :2]; u /= np.linalg.norm(u, axis=1)[:, None]; m = (a + b)[:, :2] / 2 + np.c_[u[:, 1], -u[:, 0]] * .04; lo, hi = road.min(1), road.max(1)
    def on(x): v = road[((lo <= x) & (hi >= x)).all(1)]; w = np.roll(v, -1, 1) - v; c = w[..., 0] * (x[1] - v[..., 1]) - w[..., 1] * (x[0] - v[..., 0]); return ((c > 0).all(1) | (c < 0).all(1)).any()
    k = np.array([on(x) for x in m]); a, b, d = a[k], b[k], np.array([0, 0, .25]); return np.concatenate([np.stack([a - d, b - d, b], 1), np.stack([a - d, b, a], 1)])
q = skirts(); T['kerb'], T['far_light'] = np.concatenate([T['kerb'], q]), np.concatenate([T['far_light'], q])
for e in ('_wall', '_edge'): T['kerb' + e] = np.concatenate([T['kerb' + e], np.full((len(q), 3), 9., np.float32)])
rng = np.random.default_rng(4); K = rng.normal(0, 1, (3, 24, 2)); PH = rng.uniform(0, 6.28, (3, 24))
def noise(p, size, i): k = K[i] * 2.2 / size; return np.sin(p @ k.T + PH[i]).mean(-1) * 2.2      # soft patches, about -1..1
def material(name, tex=None, normal=None, colour=(1, 1, 1), rough=.8, metal=0., strength=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = .4
    v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; out = v.outputs[0]
    def img(f, data): n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(HERE / 'tex' / f'{f}.webp'), check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return n
    if tex:
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(img(tex + '_color', False).outputs[0], x.inputs[6]); nt.links.new(out, x.inputs[7]); out = x.outputs[2]
        r = img((normal or tex) + '_orm', True); q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0], q.inputs[0]); nt.links.new(q.outputs[1], b.inputs['Roughness'])
        n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = strength; nt.links.new(img((normal or tex) + '_normal', True).outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    nt.links.new(out, b.inputs['Base Color']); return m
def add(name, tri, uv, col, mat, col_to, flat=True):
    p = tri.reshape(-1, 3); q = uv.reshape(-1, 2); c = col.reshape(-1, 3); key = np.round(np.c_[p * 500, q * 2000], 0).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1, 3)
    inv = inv[(inv[:, 0] != inv[:, 1]) & (inv[:, 1] != inv[:, 2]) & (inv[:, 0] != inv[:, 2])]; me = bpy.data.meshes.new(name); me.from_pydata(p[first].tolist(), [], inv.tolist()); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', q[first][inv.ravel()].astype(np.float32).ravel())
    a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c[first], np.ones(len(first))].astype(np.float32).ravel()); me.materials.append(mat); me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), flat)); me.update(); o = bpy.data.objects.new(name, me); col_to.objects.link(o); return o
new = lambda n: (c := bpy.data.collections.new(n), s.collection.children.link(c))[0]; real, far = new('real'), new('light')
def tone(k, base):      # soiled along walls and kerbs, polished and paler where people walk, patches of 9 m and 2 m
    p = T[k][..., :2]; wall, edge = T[k + '_wall'], T[k + '_edge']; g = 1 + .07 * noise(p, 9, 0) + .05 * noise(p, 2.2, 1); g += (.11 * np.clip(noise(p + 40, 5, 1), -1, 1.6) if k == 'sett' else 0); g *= 1 - .22 * np.exp(-wall / .18) - (.13 * np.exp(-edge / .25) if k not in ('sett', 'asphalt') else .20 * np.exp(-edge / .16)); return np.clip(g, .4, 1.25)[..., None] * np.array(base) * (1 + noise(p, 6, 2)[..., None] * np.array((.02, 0, -.025)))
xy = lambda k, size: T[k][..., :2] / size
light, dark, sett = material('chiado_light', 'light'), material('chiado_dark', 'dark', 'light', strength=.8), material('chiado_sett', 'sett'); kerb = material('chiado_kerb', 'kerb'); add('floor_asphalt', T['asphalt'], xy('asphalt', 2.4), tone('asphalt', (1, 1, 1)), material('chiado_asphalt', 'asphalt'), real)
steel = material('chiado_rail', rough=.55, metal=.4)      # worn steel, but no white lines in the low sun
black, white = material('chiado_groove', rough=1.), material('chiado_zebra', 'light')
add('floor_light', T['light'], xy('light', 7.2), tone('light', (1, 1, 1)), light, real); add('floor_dark', T['dark'], xy('dark', 7.2) + .37, tone('dark', (1, 1, 1)), dark, real)
c, w = np.cos(T['sett_turn'])[:, None], np.sin(T['sett_turn'])[:, None]; p = T['sett'][..., :2]; add('floor_sett', T['sett'], np.stack([(-p[..., 0] * w + p[..., 1] * c) / 7.496, (p[..., 0] * c + p[..., 1] * w) / 2.811], -1), tone('sett', (.60, .58, .56)), sett, real)
t = T['kerb']; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); up = np.abs(n[:, 2]) > .5 * np.linalg.norm(n, axis=1); uv = np.where(up[:, None, None], t[..., :2], np.stack([t[..., 0] + t[..., 1], t[..., 2]], -1)) / 2.4; add('floor_kerb', t, uv, tone('kerb', (.64, .625, .60)) * np.where(up, 1., .72)[:, None, None], kerb, real, False)
t = T['wall']; add('ramp_wall', t, np.stack([t[..., 0], t[..., 2]], -1) / 2.4, np.where((t[..., 0] < -452)[..., None] & (np.abs(t[:, 1, :1, None] - t[:, 0, :1, None]) < .9), .03, .55) * np.ones(t.shape), kerb, real, False); t = T['wall2']; add('terrace_wall', t, T['wall2_uv'] / 2.4, (T['wall2_shade'] * (.97 + .10 * noise(t[..., :2], 1.6, 1)))[..., None] * np.array((1, .985, .95)), material('chiado_wall', 'wall'), real, False); one = lambda k, c: np.broadcast_to(np.array(c, float), T[k].shape)
add('floor_rail', T['rail'], xy('rail', 1), one('rail', (.34, .33, .31)), steel, real); add('floor_groove', T['groove'], xy('groove', 1), one('groove', (.02, .019, .018)), black, real); add('floor_zebra', T['zebra'], xy('zebra', 7.2), one('zebra', (1.1, 1.1, 1.1)), white, real)
plain = material('chiado_far', rough=.85)      # colour in the corners
for k, col in (('light', (.44, .40, .33)), ('sett', (.14, .14, .14)), ('asphalt', (.09, .09, .092)), ('dark', (.035, .035, .04)), ('wall', (.40, .38, .33))): p = T['far_' + k]; add('far_' + k, p, p[..., :2] * 0, np.broadcast_to(np.array(col), p.shape) * (1 + .08 * noise(p[..., :2], 9, 0)[..., None]), plain if k == 'wall' else material('far_' + k, rough=.85), far, False)      # near.js finds the kinds of ground by these names
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True)
for name, c in (('floor', real), ('floor_light', far)):
    for o in s.objects: o.select_set(False)
    for o in c.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(HERE / 'glb' / f'{name}.glb'), use_selection=True, export_format='GLB', export_yup=True, export_image_format='WEBP', export_image_quality=84, export_vertex_color='MATERIAL', export_tangents=False)
    print(name, sum(len(o.data.polygons) for o in c.objects), 'triangles', round((HERE / 'glb' / f'{name}.glb').stat().st_size / 1e6, 2), 'MB')
