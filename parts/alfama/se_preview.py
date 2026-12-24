# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test renders of the Sé with the light of tools/render.py. --shots a,b,c --dir <folder in the project, else cache/se>: several named views (SHOTS below, or photo numbers) in one Blender run.
python3 tools/slot.py blender -b --factory-startup -P parts/alfama/se_preview.py -- --out <x.png> --parts '' [--photo 974 --width 1280 | --pos=.. --look=.. --mm ..] [--local] [--ev 1] [--samples 48] [--crop x0,x1,y0,y1]
--photo: the exact camera of a photo (se_cams.json). --local: --pos and --look are in the church frame. --far: se_far.blend. --quick: flat shapes in a second. --crop: part of the picture, 0..1 from the lower left."""
import json, math, pathlib, sys
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parents[1] / 'tools/render.py'; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import place as where
def take(flag, default=None):
    for i, a in enumerate(sys.argv):
        if a == flag: v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
        if a.startswith(flag + '='): del sys.argv[i]; return a.split('=', 1)[1]
    return default
def flag(n): k = n in sys.argv; k and sys.argv.remove(n); return k
SHOTS = dict(air_ne=((140, 60, 95), (45, 0, 28), 40), air_sw=((-40, -75, 70), (45, 0, 25), 30), air_se=((130, -95, 80), (55, 0, 22), 36), west=((-34, 2.2, 16.2), (0, 2.2, 30), 20), corner=((-13, -13, 15.4), (3, 1, 31), 18), door=((-7, 3.5, 16.7), (8, 1.9, 20.5), 24), close=((-6.5, 11.5, 16.8), (0, 11, 18.2), 35), street=((-9, 33, 17), (9, 17, 24), 22), nside=((14, 26.5, 19), (34, 21, 25), 22), nside2=((80, 27, 25), (45, 20, 27), 26), south=((8, -45, 32), (28, -10, 28), 26), rose=((-16, 2.2, 30), (3, 2.2, 31), 60), bells=((-14, 14, 36), (1, 10, 41.5), 50))      # church frame: from, to, mm
shots, folder = [a for a in (take('--shots') or '').split(',') if a], take('--dir', str(HERE / 'cache/se'))
if shots: sys.argv += ['--out', 'x.png'] + ([] if '--pos' in ' '.join(sys.argv) else ['--pos=0,0,0', '--look=1,0,0'])
photo, width, far, quick, crop = take('--photo'), int(take('--width', 1280)), flag('--far'), flag('--quick'), take('--crop'); blend = HERE / ('se_far.blend' if far else 'se.blend')
if flag('--local'):
    for f in ('--pos', '--look'): u, v, z = map(float, take(f).split(',')); x, y = where.world(u, v); sys.argv += [f'{f}={x},{y},{z}']
def every(cam, s, out):
    global photo
    if not shots: bpy.ops.render.render(write_still=True); print('RENDERED', out); return
    for photo in shots: set_camera(cam, s); s.render.filepath = str(pathlib.Path(folder) / f'{photo}.png'); bpy.ops.render.render(write_still=True); print('RENDERED', s.render.filepath, flush=True)
P = Matrix.Translation((*where.SE, 0)) @ Matrix.Rotation(where.SE_TURN, 4, 'Z')
def set_camera(cam, s):
    cam.data.shift_x = cam.data.shift_y = 0
    if photo in SHOTS: a, b, mm = SHOTS[photo]; cam.location = P @ Vector(a); cam.rotation_euler = (P @ Vector(b) - P @ Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.clip_end = 2000; s.render.resolution_x, s.render.resolution_y = width, width * 2 // 3; return
    if photo:
        c = json.loads((HERE / 'se_cams.json').read_text())[photo]; u, v, z, h, p, r, f, dx, dy, st = c['cam']; h, p, r = (math.radians(a) for a in (h, p, r)); F = Vector((math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p))); S = Vector((math.sin(h), -math.cos(h), 0)); D = F.cross(S); right, down = S * math.cos(r) + D * math.sin(r), D * math.cos(r) - S * math.sin(r)
        cam.matrix_world = P @ Matrix.Translation((u, v, z)) @ Matrix((right, -down, -F)).transposed().to_4x4(); d = cam.data; d.sensor_fit = 'HORIZONTAL'; d.lens = 36 * f / c['w']; d.shift_x, d.shift_y = -dx / c['w'], dy / st / c['w']; d.clip_end = 2000; s.render.resolution_x, s.render.resolution_y = width, round(width * c['h'] / st / c['w'])      # stretched photos come out in their true height: squeeze by st to compare
    if crop: x0, x1, y0, y1 = map(float, crop.split(',')); r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
if quick:
    out = take('--out'); bpy.ops.wm.open_mainfile(filepath=str(blend)); s = bpy.context.scene; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam
    if not photo: cam.location = Vector([float(a) for a in take('--pos').split(',')]); cam.rotation_euler = (Vector([float(a) for a in take('--look').split(',')]) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = float(take('--mm', 35)); cam.data.clip_end = 2000; s.render.resolution_x, s.render.resolution_y = width, width * 2 // 3
    set_camera(cam, s); s.render.engine = 'BLENDER_WORKBENCH'; d = s.display.shading; d.light = 'STUDIO'; d.color_type = 'VERTEX'; d.show_cavity = True; d.show_backface_culling = True; d.background_type = 'VIEWPORT'; d.background_color = (.3, .5, .9); s.render.filepath = out; every(cam, s, out); sys.exit()
code, _ = TOOL.read_text().split('bpy.ops.render.render(write_still=True)'); old = "blends = sorted(ROOT.glob('parts/*/part.blend')) if o.parts == 'all' else [ROOT / 'parts' / p / 'part.blend' for p in o.parts.split(',') if p]"; assert old in code, 'tools/render.py changed'
code = code.replace(old, old.replace("for p in o.parts.split(',') if p]", "for p in o.parts.split(',') if p] + [BLEND]")); R = {'__file__': str(TOOL), 'BLEND': blend}; exec(compile(code, 'render.py', 'exec'), R); s = R['s']
for ob in [o for o in bpy.data.objects if o.name.startswith(('ctx', 'square', 'pavement', 'ground'))]: bpy.data.objects.remove(ob)
g = bpy.data.materials.new('street'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.20, .19, .17, 1)
import numpy as np, se as _se; edge = lambda v: float(np.interp(v, [q[1] for q in _se.T0[2:]], [q[0] for q in _se.T0[2:]])) + .3
gz = lambda u, v: 15.12 if edge(v) < u < 24 and -9.3 < v < 14 else (14.0 if u < 0 else 13.3) if v < 5 else 14.3 + max(0, u + 8) * .125 if u < 78 else 23.4       # rough ground so that nothing floats
US, VS = [-90, -40, -20, -11, -6, -4.1, -3.9, 0, 6, 14, 24, 40, 60, 78, 120], [-60, -22, -13, -9.4, -9.2, 0, 4.9, 5.1, 13.9, 14.1, 22, 60]; me = bpy.data.meshes.new('street'); me.from_pydata([(u, v, (gz(u, v) if not 0 <= u <= 60 or not -9 < v < 13 else 13) - .03) for u in US for v in VS], [], [[i * len(VS) + j, (i + 1) * len(VS) + j, (i + 1) * len(VS) + j + 1, i * len(VS) + j + 1] for i in range(len(US) - 1) for j in range(len(VS) - 1)]); me.materials.append(g); ob = bpy.data.objects.new('street', me); ob.matrix_world = P; s.collection.objects.link(ob)
set_camera(s.camera, s); s.camera.data.clip_end = 2000
every(s.camera, s, R['o'].out)
