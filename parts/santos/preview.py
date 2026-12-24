# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the place with the light of tools/render.py and the simple city round it (adapted from parts/terreiro_do_trigo/preview.py).
./run.sh context.py first, then
python3 tools/slot.py blender -b --factory-startup -P parts/santos/preview.py -- [camera ...] [--models near,cache/rows] [--trees data/trees.json] [--samples 40] [--width 1280] [--tag v]   -> shots/<tag>-<camera>.jpg"""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opt(k, d):
    if k in a: i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
    return d
W, S = int(opt('--width', 1280)), int(opt('--samples', 40)); MODELS, TREES, TAG = opt('--models', 'floor,near'), opt('--trees', 'data/trees.json'), opt('--tag', 'v'); CAMS = json.loads((HERE / 'cams.json').read_text()); names = a or list(CAMS)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
for f in MODELS.split(','): bpy.ops.import_scene.gltf(filepath=str(HERE / f'{f}.glb')); print('with', f)
for o in list(bpy.data.objects):
    if o.name == 'far' and 'near' in MODELS: bpy.data.objects.remove(o)
for m in bpy.data.materials:      # colours sit on the vertices
    if not m.node_tree or 'glass' in m.name: continue
    t = m.node_tree; p = t.nodes.get('Principled BSDF')
    if p and not p.inputs['Base Color'].links: k = t.nodes.new('ShaderNodeVertexColor'); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = p.inputs['Base Color'].default_value; t.links.new(k.outputs['Color'], x.inputs[6]); t.links.new(x.outputs[2], p.inputs['Base Color'])
if TREES:      # copies of the shared trees
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(HERE.parent / 'cais_do_sodre/trees_near.glb')); new = [o for o in bpy.data.objects if o not in old]; J = json.loads((HERE / TREES).read_text())
    for q in new:
        if q.type == 'MESH' and '_near_' in q.name:
            for x, y, z, a, f in J.get(q.name.split('_')[0], ()): o = q.copy(); o.parent = None; o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Scale(f, 4) @ q.matrix_world; s.collection.objects.link(o)
        q.hide_render = True
D = np.load(HERE / 'cache/context.npz'); T, C = D['T'], D['C']; me = bpy.data.meshes.new('context'); me.from_pydata(T.reshape(-1, 3).tolist(), [], np.arange(len(T)*3).reshape(-1, 3).tolist()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.c_[np.repeat(C, 3, 0), np.ones(len(T)*3)].ravel())
m = bpy.data.materials.new('context'); m.use_nodes = True; n = m.node_tree.nodes; v = n.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; m.node_tree.links.new(v.outputs[0], n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('context', me))
me = bpy.data.meshes.new('river'); me.from_pydata([(-5000, -6000, -10.0), (6000, -6000, -10.0), (6000, -540, -10.0), (-5000, -300, -10.0)], [], [[0, 1, 2, 3]]); m = bpy.data.materials.new('river'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = (.035, .07, .085, 1); b['Roughness'].default_value = .22; me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('river', me))
src = (HERE.parents[1] / 'tools/render.py').read_text(); g = {'L': json.loads((HERE.parents[1] / 'layout.json').read_text())}      # sky and sun exactly as in tools/render.py
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; block = src[src.index("bg = nt.nodes['Background']"):src.index('sun.rotation_euler = ')] + 'sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()'; exec(compile(block, 'light', 'exec'), dict(globals(), **g, math=math, Vector=Vector, bpy=bpy))
r = s.render; r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; s.cycles.device = 'GPU'; s.cycles.samples = S; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 24
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 5000; cam.data.clip_start = .05
for k in names:
    c = CAMS[k]; cam.location = c['pos']; cam.rotation_euler = (Vector(c['look']) - Vector(c['pos'])).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = c.get('mm', 28); r.resolution_x, r.resolution_y = W, round(W*c.get('ratio', .667)); r.filepath = str(HERE / f"shots/{TAG}-{k}.jpg"); bpy.ops.render.render(write_still=True); print('SHOT', r.filepath)
