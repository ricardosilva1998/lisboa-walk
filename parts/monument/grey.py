# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The THINNED meshes in plain grey stone, straight from cache/ (no uv, no bake), beside the same crop of a photo with a solved camera.
python3 tools/slot.py blender -b --factory-startup -P parts/monument/grey.py -- --out x.jpg --photo 288 --box 540,2160,1920,2880 [--k .7]
                                                                               -- --out x.jpg --pos x,y,z --look x,y,z --mm 150 --res 960x1280   (as tools/render.py)
--fine shows the full relief instead, --only arch,cap,relief limits what is loaded, --cap capnew takes a capital on trial from cache/fine_capnew.npz and low_capnew.npz, --capblend parts/monument/cache/capital_bake.blend shows it with its baked normals (capital_bake.py), --lookblend parts/monument/cache/trial_o/look.blend --only none shows the light meshes of trial_o.py, --samples 48, --ev 0, --alone leaves the photo out, --sun x,y,z = direction to the sun (default: layout.json)."""
import argparse, fcntl, json, math, pathlib, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; sys.path[:0] = [str(HERE), str(HERE / 'measure')]; sys.dont_write_bytecode = True
import build
a = argparse.ArgumentParser()
for n, d in (('out', None), ('photo', None), ('box', None), ('pos', None), ('look', None), ('res', '960x1280'), ('only', 'arch,cap,relief,rest'), ('sun', None), ('cap', 'cap'), ('capblend', None), ('lookblend', None)): a.add_argument('--' + n, default=d)
for n, d in (('k', 1.), ('mm', 50.), ('ev', 0.)): a.add_argument('--' + n, type=float, default=d)
a.add_argument('--samples', type=int, default=48); a.add_argument('--fine', action='store_true'); a.add_argument('--alone', action='store_true')
o = a.parse_args(sys.argv[sys.argv.index('--') + 1:]); only = o.only.split(',')
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; FOOT = build.FOOT
def mat(name, c, r): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
M = dict(stone=mat('stone', (.55, .53, .49), .85), bronze=mat('bronze', (.06, .045, .035), .5), marble=mat('marble', (.32, .33, .34), .7))
def ob(name, me, m, angle): me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(angle)); me.materials.append(M[m]); x = bpy.data.objects.new(name, me); x.location.z = FOOT; s.collection.objects.link(x)
def poly(name, v, f, m, angle): me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], [tuple(q) for q in f]); ob(name, me, m, angle)
def bodies(file, angle):
    g = {}
    for n, m, v, f in build.load(file): g.setdefault(m, []).append((v, f))
    for m, p in g.items(): poly(file + m, *build.geo.join(p), m if m in M else 'stone', angle)
C = build.CACHE
if 'arch' in only: bodies('arch', 35)
if 'figs' in only: bodies('figs', 60)      # plain masses of king and women, for scale
for nm, m, key in ((o.cap, 'stone', 'cap'), ('wreath', 'bronze', 'rest')):
    if key in only and not (nm == o.cap and o.capblend):
        if o.fine: z = np.load(C / f'fine_{nm}.npz'); ob(nm, build.fast_mesh(nm, z['v'], z['q']), m, 180)
        else: z = np.load(C / f'low_{nm}.npz'); poly(nm, z['v'], z['f'].tolist(), m, 50)
if o.capblend:
    with bpy.data.libraries.load(o.capblend) as (src, dst): dst.objects = ['capital_low']
    s.collection.objects.link(dst.objects[0])
if o.lookblend:      # all light meshes with the baked normals of trial_o.py
    with bpy.data.libraries.load(o.lookblend) as (src, dst): dst.objects = src.objects
    [s.collection.objects.link(x) for x in dst.objects]
if 'relief' in only:
    z = np.load(C / 'relief.npz'); low = np.load(C / 'low_relief.npz')
    for k in z.files:
        if not k.endswith('|v'): continue
        if o.fine or k not in low.files: ob(k, build.fast_mesh(k, z[k], z[k[:-1] + 'q']), 'stone', 180)      # bands that live in the normal map only are shown fine
        else: poly(k, low[k], low[k[:-1] + 'f'].tolist(), 'stone', 50)      # the same angles as in sheets.step_uv
print('triangles loaded', sum(len(p.vertices) - 2 for x in s.objects for p in x.data.polygons))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cd = cam.data; cd.clip_end = 1000; cd.sensor_fit = 'HORIZONTAL'; photo = None
if o.photo:
    from camfit import cam as solved
    photo = bpy.data.images.load(str(ROOT / 'reference/refs' / f'{o.photo}.jpg')); W, H = photo.size; c, rt, up, fw, f, cx, cy, fy = solved(np.array(json.loads((HERE / 'measure/cams.json').read_text())[o.photo]), dict(W=W, H=H))
    x0, y0, x1, y1 = [int(v) for v in o.box.split(',')] if o.box else (0, 0, W, H); w = x1 - x0; m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = rt, up, -fw, c + [0, 0, FOOT]; cam.matrix_world = Matrix(m.tolist())
    cd.lens = cd.sensor_width * f / w; cd.shift_x = ((x0 + x1) / 2 - cx) / w; cd.shift_y = -((y0 + y1) / 2 - cy) / w; rx, ry = int(w * o.k), int((y1 - y0) * o.k)
else:
    V = lambda t: Vector([float(v) for v in t.split(',')]); cam.location = V(o.pos); cd.lens = o.mm; cam.rotation_euler = (V(o.look) - cam.location).to_track_quat('-Z', 'Y').to_euler(); rx, ry = map(int, o.res.split('x')); cd.sensor_fit = 'AUTO'
d = Vector([float(v) for v in o.sun.split(',')] if o.sun else json.loads((ROOT / 'layout.json').read_text())['sun']['to_sun_xyz']).normalized()
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
w_ = bpy.data.worlds.new('w'); s.world = w_; w_.use_nodes = True; w_.node_tree.nodes['Background'].inputs[0].default_value = (.36, .46, .62, 1); w_.node_tree.nodes['Background'].inputs[1].default_value = 1.
g = bpy.data.meshes.new('ground'); g.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); g.materials.append(mat('ground', (.35, .34, .31), .9)); s.collection.objects.link(bpy.data.objects.new('ground', g))
r = s.render; r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dev in p.devices: dev.use = dev.type == 'METAL'
s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.use_denoising = True; r.resolution_x, r.resolution_y = rx, ry; r.resolution_percentage = 100
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.05 + o.ev
tmp = str(pathlib.Path(o.out).with_suffix('.png').resolve()); r.filepath = tmp; r.image_settings.file_format = 'PNG'
with open(ROOT / '.render.lock', 'w') as lock: fcntl.flock(lock, fcntl.LOCK_EX); bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(tmp); px = np.empty(rx * ry * 4, 'f4'); im.pixels.foreach_get(px); px = px.reshape(ry, rx, 4)
if photo and not o.alone:
    ph = np.empty(W * H * 4, 'f4'); photo.pixels.foreach_get(ph); ph = ph.reshape(H, W, 4); ix = np.clip(x0 + ((np.arange(rx) + .5) / o.k).astype(int), 0, W - 1); iy = np.clip(H - y1 + ((np.arange(ry) + .5) / o.k).astype(int), 0, H - 1); px = np.concatenate([ph[iy][:, ix], np.ones((ry, 6, 4), 'f4'), px], 1)
out = bpy.data.images.new('out', px.shape[1], px.shape[0]); out.pixels.foreach_set(px.ravel()); out.filepath_raw = str(pathlib.Path(o.out).resolve()); out.file_format = 'JPEG'; out.save(quality=90); pathlib.Path(tmp).unlink(); print('SAVED', o.out, px.shape)
