# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test render of this part with the light of tools/render.py.
python3 tools/slot.py blender -b --factory-startup -P parts/carmo/preview.py -- --out <x.png> --parts carmo[,west] [--photo 104 --width 1280 | --pos=.. --look=.. --mm ..] [--ev 1] [--samples 48]
--photo: the exact camera of a photo (cams.json).  --far: far.blend instead of part.blend.  --from dir: the blend of a trial build (build.py --out dir).  --quick: flat grey shapes in a second, nothing but this part (outline check, no slot needed)."""
import json, math, pathlib, sys
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parents[1] / 'tools/render.py'; sys.dont_write_bytecode = True
def take(flag, default=None):
    if flag not in sys.argv: return default
    i = sys.argv.index(flag); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
def flag(n): k = n in sys.argv; k and sys.argv.remove(n); return k
photo, width, far, quick = take('--photo'), int(take('--width', 1280)), flag('--far'), flag('--quick'); blend = pathlib.Path(take('--from', HERE)).resolve() / ('far.blend' if far else 'part.blend')
def place(cam, s):
    c = json.loads((HERE / 'cams.json').read_text())[photo]; u, v, z, h, p, r, f = c['cam']; h, p, r = (math.radians(a) for a in (h, p, r)); F = Vector((math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p))); S = Vector((math.sin(h), -math.cos(h), 0)); D = F.cross(S); right, down = S * math.cos(r) + D * math.sin(r), D * math.cos(r) - S * math.sin(r)
    P = Matrix.Translation((-168.05, -153.0, 0)) @ Matrix.Rotation(math.radians(7.85), 4, 'Z'); cam.matrix_world = P @ Matrix.Translation((u, v, z)) @ Matrix((right, -down, -F)).transposed().to_4x4(); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = 36 * f / c['w']; cam.data.clip_end = 1000; s.render.resolution_x, s.render.resolution_y = width, round(width * c['h'] / c['w'])
if quick:
    out = take('--out'); bpy.ops.wm.open_mainfile(filepath=str(blend)); s = bpy.context.scene; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam
    if photo: place(cam, s)
    else: cam.location = Vector([float(a) for a in take('--pos').split(',')]); cam.rotation_euler = (Vector([float(a) for a in take('--look').split(',')]) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = float(take('--mm', 35)); cam.data.clip_end = 1000; s.render.resolution_x, s.render.resolution_y = width, width * 2 // 3
    s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'STUDIO'; s.display.shading.color_type = 'VERTEX' if far else 'SINGLE'; s.display.shading.show_cavity = True; s.display.shading.show_backface_culling = True; s.render.film_transparent = False; s.display.shading.background_type = 'VIEWPORT'; s.display.shading.background_color = (.3, .5, .9); s.render.filepath = out; bpy.ops.render.render(write_still=True); sys.exit()
code, _ = TOOL.read_text().split('bpy.ops.render.render(write_still=True)'); code = code.replace("    with bpy.data.libraries.load(str(b))", "    b = FAR if FAR and b.parent.name == 'carmo' else b\n    with bpy.data.libraries.load(str(b))")
R = {'__file__': str(TOOL), 'FAR': blend if far or blend.parent != HERE else None}; exec(compile(code, 'render.py', 'exec'), R); s = R['s']      # takes .render.lock itself
for ob in [o for o in bpy.data.objects if o.name.startswith('ctx0')]: bpy.data.objects.remove(ob)                          # the plain block of the west row would hide us
if photo: place(s.camera, s)
bpy.ops.render.render(write_still=True); print('RENDERED', R['o'].out)
