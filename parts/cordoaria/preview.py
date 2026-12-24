# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test pictures of the Cordoaria, from the solved cameras of real photos (cameras.json) or from any place. Light of tools/render.py.
python3 tools/slot.py blender -b --factory-startup -P parts/cordoaria/preview.py -- --out parts/cordoaria/shots/x.png (--photo 21,17 | --pos=x,y,z --look=x,y,z --mm 35) [--blend part.blend] [--w 960] [--h 0] [--samples 48] [--sun=x,y,z]
--sun: other direction to the sun, only to compare with a photo taken at another hour. With more than one photo the number goes behind the name: x-21.png."""
import argparse, json, math, pathlib, sys
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
PLACE = Matrix.Translation((-4759.98, -359.66, 0)) @ Matrix.Rotation(math.radians(-6.45), 4, 'Z')             # as in build.py
a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--photo'); a.add_argument('--pos'); a.add_argument('--look'); a.add_argument('--mm', type=float, default=35); a.add_argument('--sun')
a.add_argument('--w', type=int, default=960); a.add_argument('--h', type=int, default=0); a.add_argument('--samples', type=int, default=48); a.add_argument('--blend', default='far.blend'); a.add_argument('--ev', type=float, default=0)
o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.open_mainfile(filepath=str(HERE/o.blend)); s = bpy.context.scene
if o.blend == 'part.blend':      # as in the walk (near.js): the light version stays wherever no section takes its place (roofs, yards)
    import bmesh
    with bpy.data.libraries.load(str(HERE/'far.blend')) as (src, dst): dst.objects = ['cordoaria_far']
    far = dst.objects[0]; s.collection.objects.link(far); boxes = json.loads((HERE/'sections.json').read_text()); back = PLACE.inverted(); bm = bmesh.new(); bm.from_mesh(far.data)
    def taken(f):
        p = back @ f.calc_center_median(); return any(u0 - e < p.x < u1 + e and v0 < p.y < v1 for n, (u0, u1, v0, v1) in boxes.items() for e in [.75 if p.z > 1 and n in ('west', 'east', 'middle') else 0])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if taken(f)], context='FACES'); bm.to_mesh(far.data); bm.free()
g = json.loads((HERE/'ground.json').read_text()); nu, nv = len(g['u']), len(g['v']); me = bpy.data.meshes.new('ground')                  # real street heights from the laser scan, measure in ground.py
me.from_pydata([(u if 0 < i < nu - 1 else u*3, v if 0 < j < nv - 1 else (v - 30)*5, g['z'][j][i]) for j, v in enumerate(g['v']) for i, u in enumerate(g['u'])], [], [(j*nu + i, j*nu + i + 1, (j + 1)*nu + i + 1, (j + 1)*nu + i) for j in range(nv - 1) for i in range(nu - 1)]); me.transform(PLACE); ob = bpy.data.objects.new('ground', me); s.collection.objects.link(ob); m = bpy.data.materials.new('ground'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.33, .31, .28, 1); p.inputs['Roughness'].default_value = .9; me.materials.append(m)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
d = Vector([float(v) for v in o.sun.split(',')] if o.sun else json.loads((ROOT/'layout.json').read_text())['sun']['to_sun_xyz']).normalized()
sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06; nt.links.new(sky.outputs[0], bg.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 5000; cam.data.sensor_fit = 'HORIZONTAL'; r = s.render; H = o.h or round(o.w/1.5)
def stand(n):
    global H
    x, y, z, yaw, pit, roll, f, k1 = CAMS[n]['cam']; pw, ph = CAMS[n]['size']; H = round(o.w*ph/pw)      # shortcut: k1, the bend of the lens (up to 30 px at the corners), is left out; bend the picture when details at the edges matter
    fw = Vector((math.sin(yaw)*math.cos(pit), math.cos(yaw)*math.cos(pit), math.sin(pit))); rt = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = rt.cross(fw); r2 = rt*math.cos(roll) + up*math.sin(roll); u2 = -rt*math.sin(roll) + up*math.cos(roll)
    cam.matrix_world = PLACE @ Matrix.Translation((x, y, z)) @ Matrix((r2, u2, -fw)).transposed().to_4x4(); cam.data.lens = 36*f
CAMS = json.loads((HERE/'cameras.json').read_text())['cameras']
if not o.photo: P, T = (Vector([float(v) for v in q.split(',')]) for q in (o.pos, o.look)); cam.location = P; cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = o.mm
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for dev in pr.devices: dev.use = dev.type == 'METAL'
r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.time_limit = 45; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 24
v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05 + o.ev; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
r.image_settings.file_format = 'PNG'; out = pathlib.Path(o.out).resolve(); shots = (o.photo or '').split(',')
for n in shots:
    if n: stand(n)
    r.resolution_x, r.resolution_y = o.w, H; r.filepath = str(out if len(shots) == 1 else out.with_stem(f'{out.stem}-{n}')); bpy.ops.render.render(write_still=True); print('RENDERED', r.filepath)
