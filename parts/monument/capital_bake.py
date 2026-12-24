# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test bake of the capital's normals alone, without touching cache/low.blend or the sheets: light mesh, UVs and bake settings as in sheets.py -> cache/capital_bake.blend, which grey.py --capblend shows.
python3 tools/slot.py blender -b --factory-startup -P parts/monument/capital_bake.py -- [name, default cap] [pixels, default 2048]"""
import fcntl, pathlib, sys
import bpy
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import sheets
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; name = a[0] if a else 'cap'; px = int(a[1]) if len(a) > 1 else 2048
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; up = [0, 0, sheets.FOOT]; z = np.load(sheets.CACHE / f'low_{name}.npz'); y = np.load(sheets.CACHE / f'fine_{name}.npz')
low = sheets.obj('capital_low', z['v'] + up, z['f']); me = low.data; me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=np.radians(50)); me.uv_layers.new(name='UVMap'); me.polygons.foreach_set('select', np.ones(len(me.polygons), bool)); me.update()
def unwrap(): bpy.ops.uv.smart_project(angle_limit=np.radians(78), island_margin=.0005, area_weight=.3); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=3. / px, shape_method='CONCAVE')
sheets.edit([low], unwrap); uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['UVMap'].uv.foreach_get('vector', uv); p = uv.reshape(-1, 3, 2); w = (z['v'][z['f']]).astype(float); a3 = np.linalg.norm(np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]), axis=1).sum() / 2; print(f'{1000 * np.sqrt(a3 / sheets.area(p).sum()) / px:.1f} mm per pixel, {a3:.0f} m2')
fine = sheets.obj('capital_fine', y['v'] + up, y['q']); fine.data.polygons.foreach_set('use_smooth', np.ones(len(fine.data.polygons), bool))
img = bpy.data.images.new('capital_normal', px, px, float_buffer=True, is_data=True); m = bpy.data.materials.new('baked'); m.use_nodes = True; n = m.node_tree.nodes; t = n.new('ShaderNodeTexImage'); t.image = img; n.active = t; low.data.materials.append(m)
q = bpy.context.preferences.addons['cycles'].preferences; q.compute_device_type = 'METAL'; q.get_devices()
for d in q.devices: d.use = d.type == 'METAL'
r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 16; b = r.bake; b.margin = 3; b.normal_space = 'TANGENT'; b.cage_extrusion = .012; b.max_ray_distance = .06; b.use_selected_to_active = True
bpy.ops.object.select_all(action='DESELECT'); fine.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
with open(sheets.ROOT / '.render.lock', 'w') as lock: fcntl.flock(lock, fcntl.LOCK_EX); bpy.ops.object.bake(type='NORMAL')
a = np.empty(px * px * 4, 'f4'); img.pixels.foreach_get(a); a = a.reshape(-1, 4); v = a[:, :3].copy(); a[:, 2] = np.maximum(a[:, 2], .64); img.pixels.foreach_set(a.ravel()); img.update()      # as sheets.bake does
used = np.abs(v).max(1) > 0; print('covered', used.mean().round(2), 'pointing back (blue < .5):', (v[used, 2] < .5).mean().round(4), 'mean', v[used].mean(0).round(3))
bpy.data.objects.remove(fine); nm = n.new('ShaderNodeNormalMap'); l = m.node_tree.links; l.new(t.outputs[0], nm.inputs['Color']); bs = n['Principled BSDF']; l.new(nm.outputs[0], bs.inputs['Normal']); bs.inputs['Base Color'].default_value = (.55, .53, .49, 1); bs.inputs['Roughness'].default_value = .85
img.pack(); bpy.ops.wm.save_as_mainfile(filepath=str(sheets.CACHE / 'capital_bake.blend')); print('SAVED capital_bake.blend', len(me.polygons), 'triangles')
