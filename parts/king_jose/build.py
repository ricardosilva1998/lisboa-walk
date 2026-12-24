# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The near version of the King José monument: blender -b --factory-startup -P parts/king_jose/build.py
First sculpt.py for each piece (shapes and masks into cache/) and paint.py (pictures into tex/). -> part.blend (all), part.glb (stone and fence) and figures.glb (king, groups, carving); then python3 parts/king_jose/pack.py here (half the size); near.js loads both. Farther away far.bin is enough."""
import pathlib, sys
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import model as M, stones
SHEETS = [k for k in ('pedestal', 'steed', 'rider', 'east', 'west', 'front', 'north') if (HERE / f'tex/{k}_c.webp').exists() or print('MISSING', k)]; PLACE = Matrix.Translation((*M.AT, 0)) @ Matrix.Rotation(np.radians(M.TURN), 4, 'Z')

def material(name, tinted=False):
    m = bpy.data.materials.new('king_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    def pic(k, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(HERE / f'tex/{name}_{k}.webp'), check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; L(uv.outputs[0], t.inputs[0]); return t.outputs[0]
    c = pic('c', False)
    if tinted: a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L(c, x.inputs[6]); L(a.outputs[0], x.inputs[7]); c = x.outputs[2]
    L(c, b.inputs['Base Color']); s = nt.nodes.new('ShaderNodeSeparateColor'); L(pic('r', True), s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic']); n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'UVMap'; L(pic('n', True), n.inputs['Color']); L(n.outputs[0], b.inputs['Normal']); return m

def mesh(name, v, f, uv, mat, tint=None, sharp=35, light=True):
    me = bpy.data.meshes.new('king_' + name); n = np.array([len(q) for q in f]); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); me.loops.add(int(n.sum())); me.loops.foreach_set('vertex_index', np.concatenate([np.asarray(q) for q in f]).astype('i4') if len(set(n)) > 1 else np.asarray(f, 'i4').ravel())
    me.polygons.add(len(n)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(n)[:-1]].astype('i4')); me.update(calc_edges=True); me.uv_layers.new(name='UVMap').uv.foreach_set('vector', np.asarray(uv, 'f4').ravel())
    if tint is not None: a = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color', np.column_stack([tint, np.ones(len(tint))]).astype('f4').ravel()); me.color_attributes.active_color = a
    me.materials.append(mat); o = bpy.data.objects.new('king_' + name, me); TOP.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    if tint is not None: bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.object.mode_set(mode='OBJECT')
    me.shade_smooth(); sharp and me.set_sharp_from_angle(angle=np.radians(sharp))
    if light and tint is None: me.uv_layers.new(name='lightmap').uv.foreach_set('vector', np.asarray(uv, 'f4').ravel())      # a picture sheet has no overlaps: it serves for the light too
    elif light:
        l = me.uv_layers.new(name='lightmap', do_init=False); me.uv_layers.active = l; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.001); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers.active = me.uv_layers['UVMap']
    me.uv_layers['UVMap'].active_render = True; return o

def fence_tint(v, f):
    """Paint worn paler on top of the rails, dust and dark in the joints."""
    out = []
    for q in f: p = v[list(q)]; n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(q) - 1)); n = n / (np.linalg.norm(n) + 1e-12); k = 1 + .45 * max(n[2], 0) - .25 * max(-n[2], 0); out += [(k, k * .98, k * .95)] * len(q)
    return np.array(out) * .68      # room for the pale places: the picture is painted that much lighter
def boxuv(v, f, tile):
    out = []
    for q in f: p = v[list(q)]; n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(q) - 1)); k = int(np.abs(n).argmax()); out.append((p[:, [1, 2]] if k == 0 else p[:, [0, 2]] if k == 1 else p[:, :2]) / tile)
    return np.concatenate(out)

def main():
    global TOP; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; TOP = bpy.data.collections.new('king_jose'); s.collection.children.link(TOP); mats = {k: material(k) for k in SHEETS}; stone, iron = material('stone', True), material('iron', True); steps = material('steps', True); one, many, fig = [], [], []
    for k, (v, f, uv, c) in stones.masonry().items(): one.append(mesh(k, v, f, uv, steps if k == 'steps' else stone, c))
    v, f = M.join([(v, q) for n, m, v, q in M.bodies(True) if m == 'iron']); one.append(mesh('rails', v, f, boxuv(v, f, .5), iron, fence_tint(v, f)))
    for k in SHEETS: z = np.load(HERE / f'cache/{k}.npz'); (one if k == 'pedestal' else fig).append(mesh(k, z['v'], z['f'], z['uv'].reshape(-1, 2), mats[k], None, 35 if k == 'pedestal' else 0))
    for o in one + fig: o.data.transform(PLACE)
    p = mesh('pillar', *stones.tinted([(v, f) for _, _, v, f in M.pillar(True)])[:3], stone, stones.tinted([(v, f) for _, _, v, f in M.pillar(True)])[3]); v, f = M.bar(True); b = mesh('bar', v, f, boxuv(v, f, .5), iron, fence_tint(v, f), light=False)
    for o, places in ((p, [(x, y, a, 1) for x, y, a in M.pillar_places()]), (b, [(x, y, a, w / M.PITCH) for x, y, a, w in M.bars()])):
        for i, (x, y, a, w) in enumerate(places):
            q = o if i == 0 else bpy.data.objects.new(o.name.split('.')[0], o.data)
            if i: TOP.objects.link(q)
            q.matrix_world = PLACE @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((w, 1, 1, 1)); many.append(q)
    bpy.context.view_layer.update(); tri = lambda o: sum(len(q.vertices) - 2 for q in o.data.polygons)
    for o in one + fig + [p, b]: print(o.name, tri(o), 'triangles')
    print('TRIANGLES drawn', sum(map(tri, one + fig + many)), 'stored', sum(map(tri, one + fig + [p, b])), flush=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.file.make_paths_relative() if bpy.data.filepath else None; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True, relative_remap=True); total = 0
    for name, obs in (('part.glb', one + many), ('figures.glb', fig)):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.ops.export_scene.gltf(filepath=str(HERE / name), export_format='GLB', use_selection=True, export_animations=False, export_image_format='AUTO', export_vertex_color='ACTIVE')
        mb = (HERE / name).stat().st_size / 1e6; total += mb; print(name, round(mb, 1), 'MB', flush=True)
if __name__ == '__main__': main()
