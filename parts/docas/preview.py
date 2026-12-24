# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test pictures of the docks from the solved photo cameras (cameras.json, row frame) or from any place. Light of parts/lift/preview.py; ground and water planes exist only here.
python3 tools/slot.py blender -b --factory-startup -P parts/docas/preview.py -- --out parts/docas/shots/x [--photo 5,11,28] [--views deck_west,front (views.json)] [--pos=x,y,z --look=x,y,z --mm 35] [--w 960] [--h 0] [--samples 48] [--blend far.blend] [--build near|far|both]
Several photos in one run (the queue is long): the number is added to the name. --build: make that version first."""
import argparse, json, math, pathlib, runpy, sys
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; PLACE = Matrix.Translation((-3778.63, -436.114, 0)) @ Matrix.Rotation(math.radians(5.7248), 4, 'Z')          # as in build.py
a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--photo'); a.add_argument('--pos'); a.add_argument('--look'); a.add_argument('--mm', type=float, default=35); a.add_argument('--w', type=int, default=960); a.add_argument('--h', type=int, default=0); a.add_argument('--samples', type=int, default=48); a.add_argument('--blend', default='far.blend'); a.add_argument('--build', choices=('far', 'near', 'both')); a.add_argument('--views', default='')
o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
for kind in dict(both=('far', 'near')).get(o.build, [o.build] if o.build else []):
    sys.path.insert(0, str(HERE)); sys.argv = [q for q in sys.argv if q != '--far'] + ['--far']*(kind == 'far'); o.blend = dict(far='far', near='part')[kind] + '.blend'; runpy.run_path(str(HERE/'build.py'), run_name='__main__')
bpy.ops.wm.open_mainfile(filepath=str(HERE/o.blend)); s = bpy.context.scene
def plane(name, pts, z, c, rough):
    me = bpy.data.meshes.new(name); me.from_pydata([(*p, z) for p in pts], [], [list(range(len(pts)))]); ob = bpy.data.objects.new(name, me); s.collection.objects.link(ob); m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = rough; me.materials.append(m)
plane('water', [(-6000, -2500), (-1500, -2500), (-1500, 100), (-6000, 100)], -10, (.035, .06, .06), .12)
land = lambda u, v: tuple((PLACE @ Vector((u, v, 0))).xy)
plane('north', [land(-400, -10.5), land(249, -10.5), land(285, -10.5), land(700, -10.5), land(700, 500), land(-400, 500)], -6.75, (.27, .25, .22), .9)
plane('west', [(-4200, -570), (-3793, -565), (-3770, -541), (-3761, -448), (-4200, -448)], -6.9, (.27, .25, .22), .9); plane('east', [(-3489, -449), (-3502, -422), (-3100, -380), (-3100, -640), (-3533, -596), (-3545, -541)], -6.8, (.27, .25, .22), .9)
plane('moles', [(-3790, -568), (-3694, -577), (-3684, -571), (-3682, -562), (-3688, -554), (-3757, -543)], -7, (.27, .25, .22), .9); plane('mole2', [(-3638, -582), (-3541, -591), (-3549, -544), (-3560, -553), (-3578, -561), (-3632, -557), (-3642, -565)], -7.1, (.27, .25, .22), .9)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
d = Vector(json.loads((ROOT/'layout.json').read_text())['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06; nt.links.new(sky.outputs[0], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 5000; cam.data.sensor_fit = 'HORIZONTAL'; r = s.render
def shoot(n):
    c = json.loads((HERE/'cameras.json').read_text())['cameras'][n]; x, y, z, yaw, pit, roll, f = c['cam']; pw, ph = c['size']; r.resolution_y = round(o.w*ph/pw); z += 1.04*(n == '37')          # 37 stands on a floating pontoon, the water was about 1 m lower that day
    fw = Vector((math.sin(yaw)*math.cos(pit), math.cos(yaw)*math.cos(pit), math.sin(pit))); rt = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = rt.cross(fw); cam.matrix_world = PLACE @ Matrix.Translation((x, y, z)) @ Matrix((rt*math.cos(roll) + up*math.sin(roll), -rt*math.sin(roll) + up*math.cos(roll), -fw)).transposed().to_4x4(); cam.data.lens = 36*f; save(f'{o.out}{n}.png')
def free(): P, T = (Vector([float(v) for v in q.split(',')]) for q in (o.pos, o.look)); cam.location = P; cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = o.mm
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for dev in pr.devices: dev.use = dev.type == 'METAL'
r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.time_limit = 45; s.cycles.use_denoising = True; r.resolution_x = o.w
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
def save(path): r.image_settings.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; r.image_settings.quality = 92; r.filepath = str(pathlib.Path(path).resolve()); bpy.ops.render.render(write_still=True); print('RENDERED', path)
if o.photo: [shoot(n) for n in o.photo.split(',')]          # names: <out><number>.png
if o.pos: free(); r.resolution_y = o.h or round(o.w/1.5); save(o.out if o.out.endswith('g') else o.out + '-view.png')
for n in filter(None, o.views.split(',')):          # row frame: metres out of the front, along the row, height
    w = json.loads((HERE/'views.json').read_text())[n]; P, T = (PLACE @ Vector((q[1], -q[0], q[2])) for q in (w['eye'], w['look'])); cam.location = P; cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = w['mm']; r.resolution_y = o.h or round(o.w/1.5); save(f'{o.out}{n}.png')
