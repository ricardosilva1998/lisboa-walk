# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The near version for the browser: python3 tools/slot.py blender -b --factory-startup -P parts/padrao/build.py [-- figures]
Before it: tiles.py (tex/), stand.py and floor.py (cache/), sculpt.py (figures). Writes part.blend and part.glb: stone, metal, paving; with `-- figures` figures.blend and figures.glb; lamps, bollards and chains once each, near.js sets their copies from place.json's list `copies`."""
import json, pathlib, sys
import bpy, numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from shape import CENTRE, TURN, place
FLAT = dict(black=((.012, .012, .012), .9), glass=((.012, .016, .018), .06), flat=(None, .6)); SHARP = dict(clad=32, rough=35, step=30, steel=40, bronze=30)
def material(name):
    m = bpy.data.materials.new('padrao_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; tint = nt.nodes.new('ShaderNodeVertexColor'); tint.layer_name = 'Col'; m.use_backface_culling = name != 'steel'
    if name in FLAT:
        c, r = FLAT[name]; b.inputs['Roughness'].default_value = r
        if c: b.inputs['Base Color'].default_value = (*c, 1)
        else: L(tint.outputs[0], b.inputs['Base Color'])
        return m
    uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    def pic(k, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(HERE / f'tex/{name}_{k}.webp'), check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; L(uv.outputs[0], t.inputs[0]); return t.outputs[0]
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L(pic('c', False), x.inputs[6]); L(tint.outputs[0], x.inputs[7]); L(x.outputs[2], b.inputs['Base Color']); s = nt.nodes.new('ShaderNodeSeparateColor'); L(pic('r', True), s.inputs[0]); L(s.outputs[1], b.inputs['Roughness'])
    if name in ('steel', 'bronze'): L(s.outputs[2], b.inputs['Metallic'])
    n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'UVMap'; L(pic('n', True), n.inputs['Color']); L(n.outputs[0], b.inputs['Normal']); return m
def packed(uv):
    """Picture places near 0 and on a grid of 1/1024 of the picture (about 2 mm): the same look, a third smaller in the delivered file."""
    uv = uv.reshape(-1, 2); return ((uv - np.floor(uv.min(0))) * 1024).round().ravel().astype("f4") / 1024
def mesh(name, p, uv, col, mat, sharp=35, light='pack'):
    """Welds the loose triangle corners by place, keeps UV and tint per corner."""
    key, first, inv = np.unique((p * 4000).round().astype(np.int64), axis=0, return_index=True, return_inverse=True); f = inv.ravel().reshape(-1, 3); ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f = f[ok]; keep = np.repeat(ok, 3); uv, col = uv[keep], col[keep]; me = bpy.data.meshes.new('padrao_' + name); me.from_pydata(p[first], [], f.tolist())
    me.uv_layers.new(name='UVMap').uv.foreach_set('vector', packed(uv)); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color', np.column_stack([col, np.ones(len(col))]).astype('f4').ravel()); me.color_attributes.active_color = a; me.materials.append(mat); o = bpy.data.objects.new('padrao_' + name, me); bpy.context.scene.collection.objects.link(o)
    me.validate(); me.shade_smooth(); sharp and me.set_sharp_from_angle(angle=np.radians(sharp)); q = me.vertices; l = me.uv_layers.new(name='lightmap', do_init=False)
    if light == 'flat': v = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', v); xy = p[first][v][:, :2]; l.uv.foreach_set('vector', (.002 + .996 * (xy - [-6240, -378]) / 218).astype('f4').ravel())
    else:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; me.uv_layers.active = l; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0008); bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True; return o
def write(obs, name):
    print({o.name: len(o.data.polygons) for o in obs}, 'sum', sum(len(o.data.polygons) for o in obs), flush=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'{name}.blend'), compress=True, relative_remap=True); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(HERE / f'{name}.glb'), export_format='GLB', use_selection=True, export_animations=False, export_image_format='AUTO', export_vertex_color='ACTIVE', export_tangents=False); print(f'{name}.glb', round((HERE / f'{name}.glb').stat().st_size / 1e6, 1), 'MB', flush=True)
ARMOUR = ('afonso_v', 'fernando', 'gama', 'zarco', 'alenquer', 'cabral', 'nunes', 'baldaia', 'gil_eanes', 'magalhaes', 'jacome', 'corte_real', 'zurara', 'afonso_sousa', 'camoes', 'nuno_goncalves', 'covilha', 'escobar', 'henrique_coimbra', 'goncalo', 'barros')      # finished figures of fig_*.py that wear no simulated cloth (armour, or cloth modelled by hand)
def stone():
    """The files of all figures: dressed in simulated cloth (fig_ with a drape_ beside it, drape.py), else traced on the photo (rel_, relief.py), else modelled (fig_, sculpt.py)."""
    c = HERE / 'cache'; cloth = {f.stem[6:-4] for f in c.glob('drape_*_out.npz')} | set(ARMOUR); return [r if (r := c / f'rel_{k}.npz').exists() and k not in cloth else c / f'fig_{k}.npz' for k in sorted({f.stem[4:] for f in [*c.glob('fig_*.npz'), *c.glob('rel_*.npz')]}) if not (k[:-2] in cloth and k[-2:] in ('_w', '_e'))]
def figures():
    """Every figure is its own object, so what is out of view is not drawn. The rough stone of the monument, pictured from the side a face looks to; dark in the folds."""
    mat = bpy.data.materials.new('padrao_figure'); obs = []      # no pictures in this file: near.js gives the figures the stone of part.glb
    for f in stone():
        z = np.load(f); v, t, n, ao = z['v'].astype(float), z['f'], z['n'], z['ao']; q = v[t]; fn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ax = np.abs(fn).argmax(1); uv = np.stack([q[..., 1], q[..., 2]], -1); uv[ax == 1] = q[ax == 1][..., [0, 2]]; uv[ax == 2] = q[ax == 2][..., :2]; uv += len(obs) * .37
        a = np.clip(ao, 0, 1) if f.stem.startswith('rel_') else .18 + .82 * np.clip(ao, 0, 1) ** .85; tint = np.stack([.24 + .73 * a, .20 + .725 * a, .155 + .705 * a], 1); rain = np.clip(n[:, 2], 0, 1) ** 2; tint *= (1 - .10 * rain)[:, None]; me = bpy.data.meshes.new('padrao_fig_' + f.stem[4:]); me.from_pydata(place(v) - [*CENTRE, 0], [], t.tolist())
        me.uv_layers.new(name='UVMap').uv.foreach_set('vector', packed(uv / 2.4)); c = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); c.data.foreach_set('color', np.column_stack([tint, np.ones(len(tint))]).astype('f4').ravel()); me.color_attributes.active_color = c; me.materials.append(mat); o = bpy.data.objects.new(me.name, me); o.location = (*CENTRE, 0); bpy.context.scene.collection.objects.link(o); me.shade_smooth()
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; me.uv_layers.new(name='lightmap', do_init=True); me.uv_layers.active = me.uv_layers['lightmap']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.002); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
        c_, s_ = np.cos(TURN), np.sin(TURN); me.normals_split_custom_set_from_vertices((n @ np.array([[c_, s_, 0], [-s_, c_, 0], [0, 0, 1]])).tolist()); obs.append(o)
    assert obs, 'no cache/fig_*.npz yet: run sculpt.py'; write(obs, 'figures')
def sky(p, body, rays=24, far=5.):
    """Share of the space around that is open, per corner of the triangles p, 0 to 1: dark corners where stone meets stone."""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    v, f = [body.reshape(-1, 3)], [np.arange(len(body.reshape(-1, 3))).reshape(-1, 3)]
    for g in stone(): z = np.load(g); f.append(z['f'] + sum(map(len, v))); v.append(z['v'])
    tree = BVHTree.FromPolygons(np.vstack(v).tolist(), np.vstack(f).tolist()); q = p.reshape(-1, 3, 3); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n = np.repeat(n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12), 3, 0); c = q.reshape(-1, 3)
    _, first, inv = np.unique(np.column_stack([(c * 50).round(), (n * 3).round()]).astype(int), axis=0, return_index=True, return_inverse=True); r = np.random.default_rng(1); u, w = (np.arange(rays) + .5) / rays, r.permutation(rays) / rays * 2 * np.pi; loc = np.column_stack([np.sqrt(u) * np.cos(w), np.sqrt(u) * np.sin(w), np.sqrt(1 - u)]); out = np.empty(len(first))
    middle = np.repeat(q.mean(1), 3, 0)
    for i, k in enumerate(first):
        z = n[k]; x = np.cross(z, (0, 0, 1) if abs(z[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); o = Vector(c[k] + (middle[k] - c[k]) * .03 + z * .015); s = 0.
        for d in (loc[:, :1] * x + loc[:, 1:2] * np.cross(z, x) + loc[:, 2:] * z).tolist(): h = tree.ray_cast(o, Vector(d), far)[3]; s += 1. if h is None else h / far
        out[i] = s / rays
    return out[inv.ravel()]
def main():
    mats = {}; get = lambda k: mats.setdefault(k, None) or mats.update({k: material(k)}) or mats[k]; stand, floor = np.load(HERE / 'cache/stand.npz'), np.load(HERE / 'cache/floor.npz'); obs = []
    body = np.concatenate([stand[k] for k in stand.files if k.startswith('body:') and k.endswith(':p')]).astype(float)
    for k in sorted({k.rsplit(':', 1)[0] for k in stand.files}):
        part, m = k.split(':'); p = stand[k + ':p'].astype(float); col = stand[k + ':c']; col = col * (.45 + .55 * sky(p, body))[:, None] if part == 'body' and m in ('clad', 'rough', 'step') else col; p = place(p) - [*CENTRE, 0] if part == 'body' else p; obs.append(mesh(f'{part}_{m}', p, stand[k + ':uv'], col, get(m), SHARP.get(m, 30)))
        if part == 'body': obs[-1].location = (*CENTRE, 0)
    for m in sorted({k.split(':')[0] for k in floor.files}): p = floor[m + ':p']; o = mesh('floor_' + m, p, floor[m + ':uv'], floor[m + ':c'], get(m), 0, 'flat'); o.data.transform(__import__('mathutils').Matrix.Translation((-CENTRE[0], -CENTRE[1], 0))); o.location = (*CENTRE, 0); obs.append(o)
    write(obs, 'part')
if __name__ == '__main__': bpy.ops.wm.read_factory_settings(use_empty=True); figures() if 'figures' in sys.argv else main()
