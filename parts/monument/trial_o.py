# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trial of the carving (step C4, O): python3 tools/slot.py blender -b --factory-startup -P parts/monument/trial_o.py -- uv check bake
All light meshes laid out anew and the normals of sheet `low` baked, into cache/trial_o/ only (low.blend and bakes of the build stay). look.blend there: every light mesh in plain grey, pedestal and
carving with their baked normals; see it with grey.py --lookblend parts/monument/cache/trial_o/look.blend --only none"""
import pathlib, sys
import bpy, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import sheets
T = sheets.CACHE / 'trial_o'; T.mkdir(exist_ok=True); sheets.LOW = T / 'low.blend'
for st in sys.argv[sys.argv.index('--') + 1:]:
    if st == 'uv': sheets.step_uv()
    if st == 'check': sheets.step_check()
    if st == 'bake':
        save = np.save; np.save = lambda f, a: save(T / pathlib.Path(f).name, a)
        try: sheets.bake('low', 'normal')
        finally: np.save = save
        a = np.load(T / 'bake_low_normal.npy').astype('f4'); n = len(a); hole = a[..., 2] < -.5; print('normals pointing back into the stone', float(((a[..., 2] < .5) & ~hole).mean()) / float((~hole).mean())); a[hole] = (.5, .5, 1); bpy.ops.wm.open_mainfile(filepath=str(sheets.LOW))
        img = bpy.data.images.new('low_normal', n, n, float_buffer=False, is_data=True); img.pixels.foreach_set(np.concatenate([a[::-1].clip(0, 1), np.ones((n, n, 1), 'f4')], -1).ravel()); img.pack()
        for o in bpy.data.objects:
            m = bpy.data.materials.new(o.name); m.use_nodes = True; k = m.node_tree; b = k.nodes['Principled BSDF']; c = .33 if o.name in ('monument_marble', 'monument_apron') else .05 if o.name in ('monument_dome', 'monument_wreath', 'monument_letters') else .53; b.inputs['Base Color'].default_value = (c, c * .97, c * .92, 1); b.inputs['Roughness'].default_value = .85; o.data.materials.clear(); o.data.materials.append(m)
            if o.name in ('monument_pedestal', 'monument_carving'): t = k.nodes.new('ShaderNodeTexImage'); t.image = img; q = k.nodes.new('ShaderNodeNormalMap'); k.links.new(t.outputs[0], q.inputs['Color']); k.links.new(q.outputs[0], b.inputs['Normal'])
        bpy.ops.wm.save_as_mainfile(filepath=str(T / 'look.blend'))
