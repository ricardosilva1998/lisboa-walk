# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the place with the light of tools/render.py, the simple city's houses round it.
python3 tools/slot.py blender -b --factory-startup -P parts/alfama/preview.py -- [camera ...] [--hide w96758903,...] [--samples 48] [--width 1280]   -> shots/v-<camera>.jpg"""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opt(k, d):
    if k in a: i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
    return d
opt('--place', ''); ROWS = opt('--rows', ''); W, S, HIDE, EV = int(opt('--width', 1280)), int(opt('--samples', 40)), set(opt('--hide', '').split(',')), float(opt('--ev', 0)); CAMS = json.loads((HERE / 'cams.json').read_text()); names = a or list(CAMS)
bpy.ops.wm.open_mainfile(filepath=str(HERE / 'part.blend')); s = bpy.context.scene
for f in ('se', 'antonio', 'luzia', *([f'tex/rows_{ROWS}'] if ROWS else []), 'things'):
    p = HERE / f'{f}.glb'
    if not p.exists() and (HERE / f'{f}_far.glb').exists(): p = HERE / f'{f}_far.glb'
    if p.exists(): bpy.ops.import_scene.gltf(filepath=str(p)); HIDE |= {'se': {'r19372558'}, 'antonio': {'w96319696', 'w96322149'}, 'luzia': {'w96758903', 'w187314197'}}.get(f, set()); print('with', f)
for m in bpy.data.materials:                                                            # as parts/chiado/look.py: vertex colours with a little grain
    if not m.name.startswith('rows_') or not m.node_tree or 'glass' in m.name: continue
    t = m.node_tree; k = t.nodes.new('ShaderNodeVertexColor'); t.links.new(k.outputs['Color'], t.nodes['Principled BSDF'].inputs['Base Color'])
if ROWS: HIDE |= set(json.loads((HERE / 'data/outline.json').read_text())['houses'])
elif 'shell' in bpy.data.objects: bpy.data.objects['shell'].hide_render = True
for f in ('part', 'floor') if 'st_hill' in names else ():      # the castle's terrace wall stands behind the houses of this street
    p = HERE.parent / f'castle/{f}.glb'
    if p.exists(): bpy.ops.import_scene.gltf(filepath=str(p)); print('with castle', f)
P_ = json.loads((HERE / 'data/things.json').read_text())['instances']
for i in P_:
    src = bpy.data.objects.get(i['node'])
    if src is None: continue
    for c_ in src.children_recursive:
        if c_.type == 'MESH': o_ = bpy.data.objects.new('copy', c_.data); s.collection.objects.link(o_); o_.location = (i['x'], i['y'], i['z']); o_.rotation_euler = (0, 0, math.radians(i['rot']))
for n_ in {i['node'] for i in P_}:
    if n_ in bpy.data.objects: [setattr(c_, 'hide_render', True) for c_ in bpy.data.objects[n_].children_recursive]
D = np.load(HERE / 'cache/context.npz'); keep = ~np.isin(np.char.lstrip(D['S'], 'xo'), list(HIDE)); T, C = D['T'][keep], D['C'][keep]; me = bpy.data.meshes.new('context'); me.from_pydata(T.reshape(-1, 3).tolist(), [], np.arange(len(T)*3).reshape(-1, 3).tolist()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.c_[np.repeat(C, 3, 0), np.ones(len(T)*3)].ravel())
m = bpy.data.materials.new('context'); m.use_nodes = True; n = m.node_tree.nodes; v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; m.node_tree.links.new(v.outputs[0], n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('context', me))
src = (HERE.parents[1] / 'tools/render.py').read_text(); g = {'L': json.loads((HERE.parents[1] / 'layout.json').read_text())}                          # sky and sun exactly as in tools/render.py
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; block = src[src.index("bg = nt.nodes['Background']"):src.index('sun.rotation_euler = ')] + 'sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()'; exec(compile(block, 'light', 'exec'), dict(globals(), **g, math=math, Vector=Vector, bpy=bpy))
r = s.render; r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; s.cycles.device = 'GPU'; s.cycles.samples = S; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 24
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05 + EV; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 5000; cam.data.clip_start = .05
for k in names:
    c = CAMS[k]; cam.location = c['pos']; cam.rotation_euler = (Vector(c['look']) - Vector(c['pos'])).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = c.get('mm', 28); v.exposure = -.05 + EV + c.get('ev', 0); r.resolution_x, r.resolution_y = W, round(W*c.get('ratio', .667)); r.filepath = str(HERE / f'shots/v-{k}.jpg'); bpy.ops.render.render(write_still=True); print('SHOT', r.filepath)
