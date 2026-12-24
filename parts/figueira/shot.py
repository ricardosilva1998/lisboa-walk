# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test picture of this place's own blends with the light of tools/render.py.
python3 tools/slot.py blender -b --factory-startup -P parts/figueira/shot.py -- --out <x.png> --blend front[,ground,king] [--photo 62 | --pos=x,y,z --look=x,y,z --mm 24] [--stage] [--res 1280x853] [--samples 48] [--ev 1] [--views "name:x,y,z:x,y,z:mm;..."]
--views: more pictures from the same start, <out>-<name>.png.
--photo: the solved camera of a photo (data/cams.json, from cams.py save). --stage: plain neighbours and pavement for the sample front."""
import json, math, pathlib, sys
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parents[1] / 'tools/render.py'; sys.dont_write_bytecode = True
def take(f, d=None):
    if f not in sys.argv: return d
    i = sys.argv.index(f); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
photo, names, stage = take('--photo'), take('--blend', 'front').split(','), '--stage' in sys.argv; stage and sys.argv.remove('--stage'); views = take('--views', ''); sys.argv += ['--parts', '']
code = TOOL.read_text().split('bpy.ops.render.render(write_still=True)')[0]; old = "blends = sorted(ROOT.glob('parts/*/part.blend')) if"; assert old in code
code = code.replace(old, 'blends = MINE if True else sorted([]) if').replace("loaded = {b.parent.name for b in blends}", "loaded = {b.stem for b in blends}")
R = {'__file__': str(TOOL), 'MINE': [HERE / f'{n}.blend' for n in names]}; exec(compile(code, 'render.py', 'exec'), R); s = R['s']
for o in [o for o in bpy.data.objects if o.name.startswith(('ctx', 'square', 'pavement', 'ground')) and o.type == 'MESH' and len(o.data.vertices) == 8]: bpy.data.objects.remove(o)
if stage:
    for x0, x1, h, c in ((111.2, 130.98, 17.8, (.55, .50, .38)), (150.62, 173, 17.6, (.60, .48, .26))):
        b = R['box']('stage', 0, 1, 0, 1, 0, 1, c); o = bpy.context.object; o.location = ((x0 + x1) / 2, 5 - (x0 - 131) * .051, h / 2); o.scale = (x1 - x0, 12, h); o.rotation_euler[2] = -.051
    R['box']('stage_g', 60, 200, -120, 10, -.2, .81, (.36, .34, .30))
if photo:
    c = json.loads((HERE / 'data/cams.json').read_text())[photo]; cam = s.camera; h, p, r = (math.radians(a) for a in c['cam'][3:6]); f = Vector((math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), math.sin(p))); q = Vector((math.cos(h), -math.sin(h), 0)); u = q.cross(f); X, U = q * math.cos(r) + u * math.sin(r), u * math.cos(r) - q * math.sin(r)
    cam.matrix_world = Matrix.Translation(c['cam'][:3]) @ Matrix((X, U, -f)).transposed().to_4x4(); cam.data.lens = c['cam'][6]; w, hh = c['size']; k = 1280 / max(w, hh); cam.data.shift_y = c['cam'][7] * hh / max(w, hh) if len(c['cam']) > 7 else 0; s.render.resolution_x, s.render.resolution_y = round(w * k), round(hh * k)
bpy.ops.render.render(write_still=True); print('RENDERED', R['o'].out)
base = pathlib.Path(s.render.filepath); s.camera.data.shift_y = 0; s.render.resolution_x, s.render.resolution_y = map(int, R['o'].res.split('x'))
for v in filter(None, views.split(';')):
    n, a, b, mm = v.split(':'); a, b = (Vector([float(q) for q in k.split(',')]) for k in (a, b)); s.camera.matrix_world = Matrix.Translation(a) @ (b - a).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); s.camera.data.lens = float(mm); s.render.filepath = str(base.with_name(f'{base.stem}-{n}.png')); bpy.ops.render.render(write_still=True); print('RENDERED', n)
