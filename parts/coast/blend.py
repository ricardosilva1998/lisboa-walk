# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""part.blend for pictures: part.glb, the trees of parts/props, the sea of sea.py.   python3 tools/slot.py blender -b --factory-startup -P parts/coast/blend.py       then tools/render.py --parts coast"""
import json, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'props')); import trees
bpy.ops.wm.read_factory_settings(use_empty=True); col = bpy.data.collections.new('coast'); bpy.context.scene.collection.children.link(col)
bpy.ops.import_scene.gltf(filepath=str(HERE / 'part.glb'))
for o in list(bpy.context.scene.collection.objects): col.objects.link(o); bpy.context.scene.collection.objects.unlink(o)
for m in bpy.data.materials:      # the browser multiplies the picture by the colour of the corner; Blender's reader leaves that out
    if not m.name.startswith('coast_'): continue
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs['Base Color']; vc = nt.nodes.new('ShaderNodeVertexColor')
    old = i.links[0].from_socket if i.links else None
    if old is not None and any(n.type in ('VERTEX_COLOR', 'ATTRIBUTE') for n in nt.nodes if n is not vc): nt.nodes.remove(vc); continue
    if old is None: nt.links.new(vc.outputs[0], i); continue
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; s = [q for q in x.inputs if q.type == 'RGBA']; nt.links.new(old, s[0]); nt.links.new(vc.outputs[0], s[1]); nt.links.new([q for q in x.outputs if q.type == 'RGBA'][0], i)
T = json.loads((HERE / 'data/trees.json').read_text()); eye = [(-21880, 5880), (-21760, 5880), (-22040, 5990), (-21720, 5960)]
for kind, at in T.items():
    for j, (x, y, z, turn, size) in enumerate(at):
        near = min(np.hypot(x - a, y - b) for a, b in eye) < 70
        for me in getattr(trees, kind)(shape=j % 3, level='near' if near else 'mid'): o = bpy.data.objects.new(f'{kind}_{j}', me); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(size, 4); col.objects.link(o)
trees.let_light_through()
d = np.load(HERE / 'cache/sea.npz'); x, y, z = d['x'], d['y'], d['z']; h, w = x.shape; X0, X1, Y0, Y1 = d['box']; i = np.arange(h * w).reshape(h, w); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
me = bpy.data.meshes.new('sea'); me.from_pydata((np.stack([x, y, z], -1).reshape(-1, 3) - (-21850, 5850, 0)).tolist(), [], q.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(q)); uv = me.uv_layers.new(name='UVMap'); v = np.stack([(x - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0)], -1).reshape(-1, 2)[q.ravel()]; uv.data.foreach_set('uv', v.astype('f4').ravel()); sea = bpy.data.objects.new('sea', me); sea.location = (-21850, 5850, 0); col.objects.link(sea)
def water(name, img):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; b.inputs['Roughness'].default_value = .12; b.inputs['IOR'].default_value = 1.33; g = N('ShaderNodeNewGeometry'); a, c = N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise'); mp = N('ShaderNodeVectorMath'); mp.operation = 'SUBTRACT'; mp.inputs[1].default_value = (-21850, 5850, 0); nt.links.new(g.outputs['Position'], mp.inputs[0])
    for n, s in ((a, .55), (c, 2.6)): n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = 4; nt.links.new(mp.outputs[0], n.inputs['Vector'])
    ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .3; nt.links.new(c.outputs[0], ad.inputs[0]); nt.links.new(a.outputs[0], ad.inputs[2]); bu = N('ShaderNodeBump'); bu.inputs['Distance'].default_value = .35; bu.inputs['Strength'].default_value = .7; nt.links.new(ad.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal'])
    if img: t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(img)); t.image.alpha_mode = 'CHANNEL_PACKED'; t.extension = 'EXTEND'; nt.links.new(t.outputs[0], b.inputs['Base Color']); r = N('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .12; r.inputs['To Max'].default_value = .9; nt.links.new(t.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    else: b.inputs['Base Color'].default_value = (.030, .125, .165, 1)
    return m
me.materials.append(water('sea', HERE / 'cache/sea.png'))
far = bpy.data.meshes.new('ocean'); far.from_pydata([(-6000, -9000, -.35), (6000, -9000, -.35), (6000, -390, -.35), (-6000, -390, -.35), (-6000, -390, -.35), (-640, -390, -.35), (-640, 300, -.35), (-6000, 300, -.35)], [], [(0, 1, 2, 3), (4, 5, 6, 7)]); far.materials.append(water('ocean', None)); o = bpy.data.objects.new('ocean', far); o.location = (-21850, 5850, -10); col.objects.link(o)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True); print('objects', len(col.objects))
