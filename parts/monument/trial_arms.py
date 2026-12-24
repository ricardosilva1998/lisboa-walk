# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test bake of the coats of arms in a small sheet of their own, as a glb for the browser (mip levels blur what Blender shows crisp): python3 tools/slot.py blender -b --factory-startup -P parts/monument/trial_arms.py
-> cache/trial_arms/arms.glb: plain pedestal and the sixteen arms, colour and normal as WebP in the quality of the real sheet. Look: GLB=parts/monument/cache/trial_arms/arms.glb node glbtest.mjs ... 2 arguments: kinds, e.g. `-- arms,gable`"""
import pathlib, sys
import bpy, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import build, sheets
T = sheets.CACHE / 'trial_arms'; T.mkdir(exist_ok=True); sheets.LOW = T / 'low.blend'; sheets.TEX = T; bodies = sheets.bodies; ALL = sheets.OBJ; kinds = (sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'arms').split(',')
R = np.load(sheets.CACHE / 'low_relief.npz'); mine = [R[k] for k in R.files if k.endswith('|v') and k.split('|')[1].split('_')[0] in kinds]
def few(): small, sheets.OBJ = sheets.OBJ, ALL; B = bodies(); sheets.OBJ = small; return dict(carving=[b for b in B['carving'] if any(len(b[0]) == len(v) and np.allclose(b[0], v) for v in mine)], pedestal=[(*b[:3], .16 if b[3] > .1 else b[3]) for b in B['pedestal']])
sheets.bodies = few; sheets.OBJ = dict(carving='low', pedestal='low'); sheets.SHEETS = dict(low=2048); sheets.FINE = dict(carving=sheets.FINE['carving'], figures=sheets.FINE['figures'])
save = np.save; np.save = lambda f, a: save(T / pathlib.Path(f).name, a)      # the bakes of the build stay
sheets.step_uv(); [sheets.bake('low', w) for w in ('colour', 'normal')]
for w in ('colour', 'normal'): a = np.load(T / f'bake_low_{w}.npy').astype('f4'); k = (a.min(-1, keepdims=True) >= -.5).astype('f4'); sheets.save_tex('low_' + w, sheets.fill(np.where(k > 0, a, 0), k), sheets.QUALITY['low'][w == 'normal'], w == 'colour')
bpy.ops.wm.open_mainfile(filepath=str(sheets.LOW)); m = bpy.data.materials.new('low'); m.use_nodes = True; k = m.node_tree; b = k.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85
for w in ('colour', 'normal'):
    t = k.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(T / f'low_{w}.webp'))
    if w == 'colour': k.links.new(t.outputs[0], b.inputs['Base Color'])
    else: t.image.colorspace_settings.name = 'Non-Color'; q = k.nodes.new('ShaderNodeNormalMap'); k.links.new(t.outputs[0], q.inputs['Color']); k.links.new(q.outputs[0], b.inputs['Normal'])
for o in bpy.data.objects: o.data.materials.clear(); o.data.materials.append(m)
bpy.ops.export_scene.gltf(filepath=str(T / 'arms.glb'), export_format='GLB', export_image_format='AUTO', export_yup=True); print('ARMS', T / 'arms.glb')
