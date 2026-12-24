# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of this part under the project's sun and sky, several views in one job, with the plain house rows.
python3 tools/slot.py blender -b --factory-startup -P parts/cais_do_sodre/look.py -- <folder for pictures> <view,view|all> [modules, e.g. ground,pink] [--far]
Views: cams.json {name: [eye, look, mm]}. Modules come from cache/<module>/part.blend; without a list part.blend; --far takes far.blend."""
import json, math, pathlib, sys
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; a = [q for q in sys.argv[sys.argv.index('--') + 1:] if q != '--far']; far = '--far' in sys.argv; V = json.loads((HERE / 'cams.json').read_text()); V['rafts'] = [[-177, -802, -4.2], [-135, -750, -6], 22]; out = HERE / a[0]; out.mkdir(parents=True, exist_ok=True)
names = list(V) if a[1] == 'all' else a[1].split(','); blends = [HERE / f'cache/{m}/part.blend' for m in a[2].split(',')] if len(a) > 2 else [HERE / ('far.blend' if far else 'part.blend')]; L = json.loads((HERE.parents[1] / 'layout.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
if (rows := HERE / 'tex/rows.glb').exists():
    bpy.ops.import_scene.gltf(filepath=str(rows))
    for m in bpy.data.materials:                                     # vertex colours are the colour of the rows, a little grain over it
        if not m.name.startswith('rows_') or not m.node_tree or 'glass' in m.name: continue
        t = m.node_tree; c = t.nodes.new('ShaderNodeVertexColor'); t.links.new(c.outputs['Color'], t.nodes['Principled BSDF'].inputs['Base Color'])
for b in blends:
    if not b.exists(): print('missing', b); continue
    with bpy.data.libraries.load(str(b)) as (src, dst): dst.collections = src.collections
    top = {c for c in dst.collections if c} - {k for c in dst.collections if c for k in c.children}; [s.collection.children.link(c) for c in top]
if (HERE / 'trees.blend').exists():
    with bpy.data.libraries.load(str(HERE / 'trees.blend')) as (src, dst): dst.objects = [n for n in src.objects if '_near_' in n]
    S = json.loads((HERE / 'data/places.json').read_text())
    for t in dst.objects:
        for i, (x, y, z, w, k) in enumerate(S.get(t.name.split('_')[0], [])): ob = bpy.data.objects.new(f'{t.name}_{i}', t.data); s.collection.objects.link(ob); ob.location = (x, y, z); ob.rotation_euler[2] = math.radians(w); ob.scale = (k,) * 3
me = bpy.data.meshes.new('river'); me.from_pydata([(x, y, -10) for x, y in ((-1500, -2500), (900, -2500), (900, -700), (-1500, -700))], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('river'); m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.03, .06, .08, 1); q.inputs['Roughness'].default_value = .12; me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('river', me))      # stands in for the river session's water
sys.path.insert(0, str(HERE)); import tiles, numpy as np      # the simple city's houses round the docks, as bare walls
for k, T in tiles.houses({'w249076538', 'w96315931', 'w96315915', 'w96315896'}, (-460, -820, -60, -600)).items():
    me = bpy.data.meshes.new(k); me.from_pydata(T.reshape(-1, 3).tolist(), [], np.arange(len(T) * 3).reshape(-1, 3).tolist()); s.collection.objects.link(bpy.data.objects.new(k, me))
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .06
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.color = (1, .96, .90); sun.angle = math.radians(.53); o = bpy.data.objects.new('sun', sun); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.resolution_x, s.render.resolution_y = 1280, 800; s.view_settings.view_transform = 'AgX'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(q, 'use', True) for q in p.devices]; s.cycles.device = 'GPU'
except Exception as e: print('no GPU:', e)
for n in names: eye, look, mm = V[n]; co.location = eye; co.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = mm; cam.clip_end = 3000; s.render.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
