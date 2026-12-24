# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the scene that is open, with the light of tools/render.py: shoot([names in cams.json]) -> cache/b/<name>.png. cams: [eye], [look], mm, shift up."""
import json, math, pathlib, bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
def light():
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.cycles.use_denoising = True; s.cycles.max_bounces = 5
    try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; s.cycles.device = 'GPU'
    except Exception as e: print('no GPU', e)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
    d = Vector(json.loads((ROOT / 'layout.json').read_text())['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
    g = nt.nodes.new('ShaderNodeRGBToBW'); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], g.inputs[0]); nt.links.new(sky.outputs[0], x.inputs[6]); nt.links.new(g.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], bg.inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
    if 'municipio_pave' not in bpy.data.objects: bpy.ops.mesh.primitive_plane_add(size=900, location=(-180, -610, -6.12)); o = bpy.context.object; m = bpy.data.materials.new('floor'); m.diffuse_color = (.3, .28, .25, 1); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.3, .28, .25, 1); o.data.materials.append(m)
def shoot(names):
    light(); s = bpy.context.scene; C = json.loads((HERE / 'cams.json').read_text()); (HERE / 'cache/b').mkdir(parents=True, exist_ok=True); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 3000
    s.render.resolution_x, s.render.resolution_y = 1500, 1000
    for n in (C if names == ['all'] else names):
        e, l, mm, *sh = C[n]; cam.location = e; cam.rotation_euler = (Vector(l) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm; cam.data.shift_y = sh[0] if sh else 0; s.render.filepath = str(HERE / f'cache/b/{n}.png'); bpy.ops.render.render(write_still=True); print('SHOT', n, flush=True)
