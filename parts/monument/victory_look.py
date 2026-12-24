# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the victories' LIGHT mesh (cache/victory_low.npz with tex/victory*.webp) on the real column foot from cache/ (drum, ledge, leaf band, garland band; those in one plain stone colour).
  python3 tools/slot.py blender -b --factory-startup -P parts/monument/victory_look.py -- [01 02 03 04] [--dir <folder>] [--flat] [--samples 64]
01 = through the solved camera of photo 246, 02 = of 237 enlarged, 03 = from the ground 12 m off at eye height, 04 = face and hands close up. Default: all four into shots/victory-0N-*.jpg.
--flat leaves the baked pictures out (the bare triangles)."""
import fcntl, json, math, pathlib, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; sys.path[:0] = [str(HERE), str(HERE / 'measure'), str(ROOT / 'tools')]; sys.dont_write_bytecode = True      # tools: measure/camfit.py imports guard by a path that only exists on the Mac Mini
C = HERE / 'cache'; FOOT = .23      # build.FOOT: paving 0.12 + apron 0.11
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = {a[i][2:]: (a[i + 1] if i + 1 < len(a) and not a[i + 1].startswith('--') else '1') for i in range(len(a)) if a[i].startswith('--')}
which = [x for i, x in enumerate(a) if not x.startswith('--') and not (i and a[i - 1].startswith('--') and a[i - 1] != '--flat')] or ['01', '02', '03', '04']; out = pathlib.Path(opt.get('dir', HERE / 'shots')); flat = 'flat' in opt
SHOTS = {      # name, photo and box and zoom, or pos / look / mm / size; direction to the sun (None = layout.json)
    '01': dict(name='like-photo246-east', photo='246', box=(464, 452, 1576, 2050), k=1.15, sun=(.55, -.45, .7), turn=0),
    '02': dict(name='like-photo237-south', photo='237', box=(787, 1445, 1128, 1856), k=3.75, sun=None),
    '03': dict(name='from-the-ground-12m', pos=(-3.2, -12.6, 1.82), look=(0, 0, 11.0), mm=125, res=(1280, 1280), sun=None),
    '04': dict(name='face-and-hands', pos=(-1.6, -7.2, 11.25), look=(0, -.98, 11.52), mm=165, res=(1280, 1400), sun=None),
    '08': dict(name='hem-and-hands-south', pos=(-1.5, -8.5, 4.0), look=(0, -.96, 10.58), mm=200, res=(1280, 1400), sun=None)}
for new, old in (('05', '01'), ('06', '02'), ('07', '03')): SHOTS[new] = SHOTS[old]      # second sculpture: the same views under new numbers
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
def mat(name, c, r): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
GREY = (.53, .51, .49); stone = mat('stone', GREY, .85)
def add(name, v, f, m, angle=35):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], [tuple(int(i) for i in q if i >= 0) for q in f]); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(angle)); me.materials.append(m)
    o = bpy.data.objects.new(name, me); o.location.z = FOOT; s.collection.objects.link(o); return o
z = np.load(C / 'arch.npz')
for k in z.files:
    if k.endswith('|v') and k.split('|')[1].startswith(('col_', 'shaft')): add(k, z[k], z[k[:-1] + 'f'], stone)
z = np.load(C / 'low_relief.npz')
for k in z.files:
    if k.endswith('|v') and k.split('|')[1] in ('garlands', 'leafband', 'leafstring'): add(k, z[k], z[k[:-1] + 'f'], stone, 50)
D = C / opt['from'] if 'from' in opt else C      # --from victory_new: mesh and pictures of a trial set in cache/victory_new/
L = np.load(D / 'victory_low.npz'); vm = mat('victory', GREY, .85); vic = add('victories', L['v'], L['f'], vm, float(L['sharp'])); vic.data.uv_layers.new(name='UVMap').data.foreach_set('uv', L['uv'].ravel()); vic.data.normals_split_custom_set(L['n'].reshape(-1, 3).tolist()); print('victories', len(L['f']), 'triangles', flush=True)
if not flat:
    nt = vm.node_tree; b = nt.nodes['Principled BSDF']; tex = lambda n: next(p for p in ((D / n,) if 'from' in opt else ()) + (HERE / 'tex' / n, C / n) if p.exists())
    def img(n): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(tex(n))); t.image.colorspace_settings.name = 'Non-Color'; return t
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(img('victory_n.webp').outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    c = img('victory.webp'); c.image.colorspace_settings.name = 'sRGB'; nt.links.new(c.outputs['Color'], b.inputs['Base Color']); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(img('victory_orm.webp').outputs['Color'], sp.inputs[0]); nt.links.new(sp.outputs['Green'], b.inputs['Roughness'])
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cd = cam.data; cd.clip_end = 1000
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53)
w_ = bpy.data.worlds.new('w'); s.world = w_; w_.use_nodes = True; w_.node_tree.nodes['Background'].inputs[0].default_value = (.36, .46, .62, 1); w_.node_tree.nodes['Background'].inputs[1].default_value = 1.
g = bpy.data.meshes.new('ground'); g.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); g.materials.append(mat('ground', (.35, .34, .31), .9)); s.collection.objects.link(bpy.data.objects.new('ground', g))
r = s.render; r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dev in p.devices: dev.use = dev.type == 'METAL'
s.cycles.device = 'GPU'; s.cycles.samples = int(opt.get('samples', 64)); s.cycles.use_denoising = True; r.resolution_percentage = 100; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.05; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
out.mkdir(exist_ok=True)
for n in which:
    S = SHOTS[n]; d = Vector(S['sun'] or json.loads((ROOT / 'layout.json').read_text())['sun']['to_sun_xyz']).normalized(); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    if 'photo' in S:
        from camfit import cam as solved
        W, H = bpy.data.images.load(str(ROOT / 'reference/refs' / f"{S['photo']}.jpg")).size; c, rt, up, fw, f, cx, cy, fy = solved(np.array(json.loads((HERE / 'measure/cams.json').read_text())[S['photo']]), dict(W=W, H=H))
        x0, y0, x1, y1 = S['box']; w = x1 - x0; m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = rt, up, -fw, c + [0, 0, FOOT]; cam.matrix_world = Matrix(m.tolist()); cd.sensor_fit = 'HORIZONTAL'
        cd.lens = cd.sensor_width * f / w; cd.shift_x = ((x0 + x1) / 2 - cx) / w; cd.shift_y = -((y0 + y1) / 2 - cy) / w; r.resolution_x, r.resolution_y = int(w * S['k']), int((y1 - y0) * S['k'])
    else: cam.location = S['pos']; cd.lens = S['mm']; cd.shift_x = cd.shift_y = 0; cd.sensor_fit = 'AUTO'; cam.rotation_euler = (Vector(S['look']) - cam.location).to_track_quat('-Z', 'Y').to_euler(); r.resolution_x, r.resolution_y = S['res']
    r.filepath = str(out / f"victory-{n}-{S['name']}{'-flat' if flat else ''}.jpg")
    with open(ROOT / '.render.lock', 'w') as lock: fcntl.flock(lock, fcntl.LOCK_EX); bpy.ops.render.render(write_still=True)
    print('SAVED', r.filepath, flush=True)
