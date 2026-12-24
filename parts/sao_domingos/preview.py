# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test pictures of modules with the sun of layout.json, several in one run (after parts/comercio/preview.py).
python3 tools/slot.py blender -b --factory-startup -P parts/sao_domingos/preview.py -- --parts church,floor --out parts/sao_domingos/cache/x.png --view="x,y,z:x,y,z:mm[:ev]" (with =, or a minus sign in front stops the job) [--view ...] [--res 960x640] [--samples 48] [--clay] [--noshade]     -> cache/x0.png, x1.png ...
Shaded views need ev 1 to 2. Grey blocks stand for the houses round it that throw shade (theatre, block N)."""
import argparse, json, math, pathlib, sys, bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; L = json.loads((HERE.parents[1] / 'layout.json').read_text())
a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--view', action='append', required=True); a.add_argument('--sun'); a.add_argument('--res', default='960x640'); a.add_argument('--samples', type=int, default=48); a.add_argument('--clay', action='store_true'); a.add_argument('--parts', required=True); a.add_argument('--noshade', action='store_true'); o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
for part in o.parts.split(','):
    if part == 'rows':                                       # plain houses: node parts/chiado/rows.mjs parts/sao_domingos/data/houses.json parts/sao_domingos/cache/rows.glb --near=x,y --r 70
        bpy.ops.import_scene.gltf(filepath=str(HERE / 'cache/rows.glb'))
        for m in [m for m in bpy.data.materials if m.name.startswith('rows_') and m.node_tree and 'glass' not in m.name]: c = m.node_tree.nodes.new('ShaderNodeVertexColor'); m.node_tree.links.new(c.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
        continue
    with bpy.data.libraries.load(str(HERE / 'cache' / f'{part}.blend')) as (src, dst): dst.collections = [part]
    s.collection.children.link(dst.collections[0])
def mat(n, c): m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF'].inputs; p['Base Color'].default_value = (*c, 1); p['Roughness'].default_value = .9; return m
grey = mat('grey', (.42, .39, .35))
if 'floor' not in o.parts: bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -.9)); bpy.context.object.data.materials.append(grey)
for x0, x1, y0, y1, h in [] if o.noshade else [(-30, 31.3, 99.6, 129, 24), (31.3, 35.9, 105.3, 123.4, 6), (49, 61.5, 3, 88.4, 20), (61.6, 72.3, 40, 66.3, 19)]: bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, h / 2 - .5)); bpy.context.object.scale = (x1 - x0, y1 - y0, h + 1); bpy.context.object.data.materials.append(grey)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
d = Vector([float(v) for v in o.sun.split(',')] if o.sun else L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06          # light, camera and colour as in tools/render.py and parts/arch/preview.py
g = nt.nodes.new('ShaderNodeRGBToBW'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], g.inputs[0]); nt.links.new(sky.outputs[0], mx.inputs[6]); nt.links.new(g.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 1500; r = s.render; r.resolution_x, r.resolution_y = map(int, o.res.split('x'))
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dev in p.devices: dev.use = dev.type == 'METAL'
if o.clay: s.view_layers[0].material_override = mat('clay', (.55, .53, .5))
r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.use_denoising = True; r.use_simplify = True; s.cycles.texture_limit_render = '1024' if len(o.parts.split(',')) > 2 else 'OFF'; r.image_settings.file_format = 'PNG'; r.use_persistent_data = True; v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
for i, t in enumerate(o.view):
    P, Q, mm, *ev = t.split(':'); P, Q = (Vector([float(x) for x in q.split(',')]) for q in (P, Q)); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = float(mm); v.exposure = -.05 + (float(ev[0]) if ev else 0); r.filepath = str(pathlib.Path(o.out).resolve().with_suffix('')) + f'{i}.png'; bpy.ops.render.render(write_still=True); print('RENDERED', r.filepath, flush=True)
