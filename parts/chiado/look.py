# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the place in Blender under the project's sun and sky: python3 tools/slot.py blender -b --factory-startup -P parts/chiado/look.py -- <cams.json> <out folder> [name,name] [--rows parts/<place>/tex/rows.glb]
Rows come from rows.mjs (no dirt, no signs), everything else from parts/chiado/part.blend when it is there. cams.json as for view.mjs."""
import json, math, pathlib, sys
import bpy
from mathutils import Vector
ROOT = pathlib.Path(__file__).resolve().parents[2]; a = sys.argv[sys.argv.index('--') + 1:]; rows = ROOT / (a[a.index('--rows') + 1] if '--rows' in a else 'parts/chiado/tex/rows.glb')
cams = json.loads((ROOT / a[0]).read_text()); out = ROOT / a[1]; out.mkdir(parents=True, exist_ok=True); names = a[2].split(',') if len(a) > 2 and a[2][:2] != '--' else list(cams); L = json.loads((ROOT / 'layout.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=str(rows))
for m in bpy.data.materials:      # vertex colours are the colour, a little grain over it
    if not m.name.startswith('rows_') or not m.node_tree or 'glass' in m.name: continue
    t = m.node_tree; b = t.nodes['Principled BSDF']; c = t.nodes.new('ShaderNodeVertexColor'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 8; r = t.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .75; r.inputs['To Max'].default_value = 1.2; g = t.nodes.new('ShaderNodeNewGeometry'); k = t.nodes.new('ShaderNodeVectorMath'); k.operation = 'SCALE'
    t.links.new(g.outputs['Position'], n.inputs['Vector']); t.links.new(n.outputs['Fac'], r.inputs['Value']); t.links.new(c.outputs['Color'], k.inputs[0]); t.links.new(r.outputs['Result'], k.inputs['Scale']); t.links.new(k.outputs[0], b.inputs['Base Color'])
blend = ROOT / 'parts/chiado/part.blend'
if blend.exists() and 'chiado' in str(rows):
    with bpy.data.libraries.load(str(blend)) as (src, dst): dst.collections = [c for c in src.collections if c != 'light']
    for c in dst.collections: s.collection.children.link(c)
else:      # a plain strip of pavement along every front
    for f in json.loads((rows.parent.parent / 'data/houses.json').read_text()) if (rows.parent.parent / 'data/houses.json').exists() else []:
        z = f['z']; dx, dy = f['b'][0] - f['a'][0], f['b'][1] - f['a'][1]; l = math.hypot(dx, dy); v = []
        for i, h in enumerate(z): u = i / (len(z) - 1); x, y = f['a'][0] + dx * u, f['a'][1] + dy * u; v += [(x - dy / l * .3, y + dx / l * .3, h), (x + dy / l * 9, y - dx / l * 9, h - .02)]
        me = bpy.data.meshes.new('floor'); me.from_pydata(v, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(z) - 1)]); s.collection.objects.link(bpy.data.objects.new('floor', me))
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .06
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.color = (1, .96, .90); sun.angle = math.radians(.53); o = bpy.data.objects.new('sun', sun); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.resolution_x, s.render.resolution_y = 1280, 853; s.view_settings.view_transform = 'AgX'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(q, 'use', True) for q in p.devices]; s.cycles.device = 'GPU'
except Exception as e: print('no GPU:', e)
for n in names: eye, look, mm = cams[n]; co.location = eye; co.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = mm; cam.clip_end = 2000; s.render.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
