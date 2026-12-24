# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test pictures of part.blend in the project's own light: python3 tools/slot.py blender -b --factory-startup -P parts/king_jose/preview.py -- --out <prefix> [--photos 19,21] [--views "x,y,z>x,y,z>mm;..."] [--ev 0] [--sun x,y,z]
--photos: through the solved camera of a photo (measure/cams.json); --views: eye > target > lens, in the monument's own frame (south = -y, the street 6.5 m below zero). Sun, sky and colours as tools/render.py. PART=<folder> before the command: another part with the same files."""
import argparse, json, math, os, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
HERE = pathlib.Path(os.environ.get('PART', pathlib.Path(__file__).resolve().parent)).resolve(); sys.path[:0] = [str(HERE), str(HERE / 'measure')]; sys.dont_write_bytecode = True
import model
a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--photos', default=''); a.add_argument('--views', default=''); a.add_argument('--ev', type=float, default=0); a.add_argument('--sun'); a.add_argument('--width', type=int, default=960); a.add_argument('--samples', type=int, default=48); a.add_argument('--res', default='960x640'); a.add_argument('--crop')
o = a.parse_args(sys.argv[sys.argv.index('--') + 1:]); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
with bpy.data.libraries.load(str(HERE / 'part.blend')) as (src, dst): dst.collections = src.collections
s.collection.children.link(dst.collections[0]); WITH = os.environ.get('WITH')
if WITH: ours = {x.name for x in bpy.data.objects}; bpy.ops.import_scene.gltf(filepath=WITH); [bpy.data.objects.remove(x) for x in [x for x in bpy.data.objects if x.name.startswith('fig_') and x.name not in ours]]      # WITH=<glb>: the building around it, without its stand-ins
PLACE = Matrix.Translation((*model.AT, getattr(model, 'Z', 0))) @ Matrix.Rotation(math.radians(model.TURN), 4, 'Z')
bpy.ops.mesh.primitive_plane_add(size=400, location=(*model.AT, getattr(model, 'GROUND', -6.40))); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .39, .33, 1); g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .95; bpy.context.object.data.materials.append(g)
L = json.loads((HERE.parent.parent / 'layout.json').read_text()); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
d = (Vector([float(x) for x in o.sun.split(',')]) if o.sun else Vector(L['sun']['to_sun_xyz'])).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
grey = nt.nodes.new('ShaderNodeRGBToBW'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; K = nt.links.new; K(sky.outputs[0], grey.inputs[0]); K(sky.outputs[0], mix.inputs[6]); K(grey.outputs[0], mix.inputs[7]); K(mix.outputs[2], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
r = s.render; r.engine = 'CYCLES'; s.cycles.samples = o.samples; s.cycles.time_limit = 40; s.cycles.use_denoising = True; r.image_settings.file_format = 'PNG'; p = bpy.context.preferences.addons['cycles'].preferences
try: p.compute_device_type = 'METAL'; p.get_devices(); [setattr(x, 'use', x.type == 'METAL') for x in p.devices]; s.cycles.device = 'GPU'
except TypeError: pass
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05 + o.ev; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.data.sensor_fit = 'HORIZONTAL'; c.data.sensor_width = 36; c.data.clip_end = 1000
if o.crop: x0, y0, x1, y1 = map(float, o.crop.split(',')); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0      # parts of the picture, from its top left corner
def shoot(name): r.filepath = f'{o.out}{name}.png'; bpy.ops.render.render(write_still=True); print('RENDERED', r.filepath, flush=True)
if o.photos: import cam as photo
for n in [int(x) for x in o.photos.split(',') if x]:
    q = photo.CAMS[n]; W, H = photo.SIZE[n]; rt, up, fw = photo.axes(q); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = rt, up, -fw, q[:3]; c.matrix_world = PLACE @ Matrix(m); c.data.lens = math.exp(q[6]) * 36; c.data.shift_x, c.data.shift_y = -q[7], q[8]; r.resolution_x, r.resolution_y = o.width, round(o.width * H / W); shoot(n)
c.data.shift_x = c.data.shift_y = 0; r.resolution_x, r.resolution_y = map(int, o.res.split('x'))
for i, q in enumerate(x for x in o.views.split(';') if x): e, t, mm = q.split('>'); e, t = (PLACE @ Vector([float(x) for x in k.split(',')]) for k in (e, t)); c.location = e; c.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = float(mm); shoot(f'v{i}')
