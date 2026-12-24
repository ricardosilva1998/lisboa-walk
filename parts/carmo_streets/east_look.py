# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the east row in Blender, light of tools/render.py. python3 tools/slot.py blender -b --factory-startup -P parts/carmo_streets/east_look.py -- name,name [width] [ev]"""
import json, math, pathlib, sys
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; L = json.loads((HERE.parents[1] / 'layout.json').read_text()); a = sys.argv[sys.argv.index('--') + 1:]
NAME = 'east2' if 'east2' in a else 'east'; a = [v for v in a if v != 'east2']
CAMS = json.loads((HERE / 'data/east_cams.json').read_text())
bpy.ops.wm.open_mainfile(filepath=str(HERE / f'{NAME}.blend')); s = bpy.context.scene
for m in bpy.data.materials:      # Cycles draws faces from behind, the browser does not: leave them out here too, or wrong ones go unseen
    if m.use_nodes and m.use_backface_culling:
        t = m.node_tree; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); x = t.nodes.new('ShaderNodeMixShader'); t.links.new(t.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'], x.inputs[0]); t.links.new(out.inputs[0].links[0].from_socket, x.inputs[1]); t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0], x.inputs[2]); t.links.new(x.outputs[0], out.inputs[0])
with bpy.data.libraries.load(str(HERE / 'part.blend')) as (src, dst): dst.collections = ['floor']
s.collection.children.link(dst.collections[0])
m = bpy.data.materials.new('opp'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .48, .34, 1)
for h in json.loads((HERE / 'layout.json').read_text())['rua_do_carmo']['west'] if 'west' in json.loads((HERE / 'layout.json').read_text())['rua_do_carmo'] else []:
    if h['name'].split()[0] not in ('W1', 'W2', 'W3', 'W6', 'W7', 'W8', 'W9'): continue      # plain blocks across the street
    (x0, y0), (x1, y1) = h['front'][0], h['front'][-1]; l = math.hypot(x1 - x0, y1 - y0); n = Vector((-(y1 - y0) / l, (x1 - x0) / l)); n = n if n.x < 0 else -n; me = bpy.data.meshes.new('w'); q = [(x0, y0), (x1, y1), (x1 + n.x * 12, y1 + n.y * 12), (x0 + n.x * 12, y0 + n.y * 12)]; me.from_pydata([(x, y, z) for z in (-3, h.get('eave_z') or 17.7) for x, y in q], [], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('w', me))
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
grey = nt.nodes.new('ShaderNodeRGBToBW'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], grey.inputs[0]); nt.links.new(sky.outputs[0], mix.inputs[6]); nt.links.new(grey.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = .00925; sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(q, 'use', q.type == 'METAL') for q in p.devices]
r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 64; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 32; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90; r.film_transparent = False
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05 + float(a[2] if len(a) > 2 else 1.5); v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20; W = int(a[1]) if len(a) > 1 else 900
for n in a[0].split(','):
    c = CAMS[n]; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.location = c['pos']; cam.data.lens = c['mm']; cam.data.clip_end = 900; cam.rotation_euler = (Vector(c['look']) - cam.location).to_track_quat('-Z', 'Y').to_euler(); r.resolution_x, r.resolution_y = W, int(W * c.get('ratio', 2 / 3)); v.exposure = -.05 + c.get('ev', float(a[2] if len(a) > 2 else 1.5)); r.filepath = str(HERE / f'cache/east_{n}.jpg'); bpy.ops.render.render(write_still=True)
