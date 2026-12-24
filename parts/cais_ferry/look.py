# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures under the project's sun and sky. python3 tools/slot.py blender -b --factory-startup -P parts/cais_ferry/look.py -- <folder in this part> <view,view|all> [cache/some.blend] [size, 1280] [page: sky light without shade indoors, as in the page; the only way to judge the inside]
Views: views.json {name: [[s, t, z], [s, t, z], mm]} in the terminal frame (fframe.py)."""
import json, math, pathlib, sys
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; a = sys.argv[sys.argv.index('--') + 1:]; V = json.loads((HERE / 'views.json').read_text()); out = HERE / a[0]; out.mkdir(parents=True, exist_ok=True); L = json.loads((HERE.parents[1] / 'layout.json').read_text())
c, k = math.cos(math.radians(5.26)), math.sin(math.radians(5.26)); W = lambda s, t, z: (-741.8 - c * s + k * t, -782.1 + k * s + c * t, z)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
with bpy.data.libraries.load(str(HERE / (a[2] if len(a) > 2 else 'part.blend'))) as (src, dst): dst.collections = src.collections
[s.collection.children.link(c) for c in dst.collections if c]
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .06
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.color = (1, .96, .90); sun.angle = math.radians(.53); o = bpy.data.objects.new('sun', sun); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
for name, z, col, rough, box in (('river', -10., (.035, .055, .05), .12, (-400, 500, -500, -4)), ('town', -7.2, (.20, .19, .175), .9, (-200, 400, 28.2, 300))):      # stand-ins for river and town, only in these pictures
    me = bpy.data.meshes.new(name); me.from_pydata([W(box[i], box[j], z) for i, j in ((0, 2), (1, 2), (1, 3), (0, 3))], [], [[0, 1, 2, 3]]); m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough; me.materials.append(m); s.collection.objects.link(bpy.data.objects.new(name, me))
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; x = int(a[3]) if len(a) > 3 else 1280; s.render.resolution_x, s.render.resolution_y = x, round(x * 2 / 3); s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = .6; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(q, 'use', True) for q in p.devices]; s.cycles.device = 'GPU'
except Exception as e: print('no GPU:', e)
if len(a) > 4 and a[4] == 'page':      # light as in the page: sky light reaches every surface, no shade indoors (app/around.js: 1.15 from above, less and warmer from below), only the sun throws shadows
    B = nt.nodes['Background']; ray = nt.nodes.new('ShaderNodeLightPath'); sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'MULTIPLY_ADD'; sub.inputs[1].default_value = -.06; sub.inputs[2].default_value = .06; nt.links.new(ray.outputs['Is Diffuse Ray'], sub.inputs[0]); nt.links.new(sub.outputs[0], B.inputs[1]); s.cycles.diffuse_bounces = 0; s.view_settings.exposure = .8
    for m in bpy.data.materials:
        t = m.node_tree if m.use_nodes else None; p = t and next((q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'), None)
        if not p or p.inputs['Emission Strength'].default_value > 0 and max(p.inputs['Emission Color'].default_value[:3]) > 0: continue
        if p.inputs['Transmission Weight'].default_value > .1 or p.inputs['Alpha'].default_value < 1: continue
        geo, sep, mix, mul = [t.nodes.new(q) for q in ('ShaderNodeNewGeometry', 'ShaderNodeSeparateXYZ', 'ShaderNodeMix', 'ShaderNodeMix')]; up = t.nodes.new('ShaderNodeMath'); up.operation = 'MULTIPLY_ADD'; up.inputs[1].default_value = up.inputs[2].default_value = .5
        mix.data_type = mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; col = lambda n, i: [q for q in n.inputs if q.type == 'RGBA'][i]; res = lambda n: next(q for q in n.outputs if q.type == 'RGBA')
        t.links.new(geo.outputs['Normal'], sep.inputs[0]); t.links.new(sep.outputs['Z'], up.inputs[0]); t.links.new(up.outputs[0], mix.inputs[0]); col(mix, 0).default_value = (.5, .42, .33, 1); col(mix, 1).default_value = (.66, .8, 1, 1); mul.inputs[0].default_value = 1
        b = p.inputs['Base Color']; t.links.new(res(mix), col(mul, 1))
        if b.links: t.links.new(b.links[0].from_socket, col(mul, 0))
        else: col(mul, 0).default_value = b.default_value
        t.links.new(res(mul), p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.15 / math.pi
for n in list(V) if a[1] == 'all' else a[1].split(','): eye, look, mm = V[n]; eye, look = W(*eye), W(*look); co.location = eye; co.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.lens = mm; cam.clip_end = 3000; s.render.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
