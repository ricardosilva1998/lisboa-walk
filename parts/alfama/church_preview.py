# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test render of the two churches with the light of tools/render.py.
python3 tools/slot.py blender -b --factory-startup -P parts/alfama/church_preview.py -- --out <x.png> [--photo 1757 --width 960 | --pos=u,v,z --look=u,v,z --mm 35 --frame A] [--ev 1] [--samples 48] [--far] [--quick] [--with part,part]
--photo: exact camera of a photo (church_cams.json), or several with commas: x-1757.png, x-1744.png. --quick: flat shapes in a second. --with: other parts beside it. --pos and --look take several views with semicolons: x-v0.png, x-v1.png. Positions are in the frame of the church (church_cams.py)."""
import json, math, pathlib, sys, time
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parents[1] / 'tools/render.py'; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from church_cams import FRAME, world
def take(flag, default=None):
    for i, a in enumerate(sys.argv):
        if a.startswith(flag + '='): del sys.argv[i]; return a[len(flag) + 1:]
        if a == flag: v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
    return default
def flag(n): k = n in sys.argv; k and sys.argv.remove(n); return k
photo, width, far, quick, fr, pos, look, mm, others = take('--photo'), int(take('--width', 960)), flag('--far'), flag('--quick'), take('--frame', 'A'), take('--pos'), take('--look'), float(take('--mm', 35)), take('--with', '')
blend = HERE / ('church_far.blend' if far else 'church.blend'); V = lambda t: Vector((*world(fr, *map(float, t.split(',')[:2])), float(t.split(',')[2])))
def place(cam, s, shot):
    photo, pos, look = shot
    cam.data.clip_end = 2000; cam.data.shift_x = cam.data.shift_y = 0
    if not photo: cam.location = V(pos); cam.rotation_euler = (V(look) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm; s.render.resolution_x, s.render.resolution_y = width, width * 2 // 3; return
    c = json.loads((HERE / 'church_cams.json').read_text())[photo]; u, v, z, h, p, r, f, dx, dy = c['cam'][:9]; (x0, y0), a = FRAME[c['frame']]; h, p, r = (math.radians(a) for a in (h, p, r)); F = Vector((math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p))); S = Vector((math.sin(h), -math.cos(h), 0)); D = F.cross(S); right, down = S * math.cos(r) + D * math.sin(r), D * math.cos(r) - S * math.sin(r)
    cam.matrix_world = Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Translation((u, v, z)) @ Matrix((right, -down, -F)).transposed().to_4x4(); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = 36 * f / c['w']; cam.data.shift_x, cam.data.shift_y = -dx / c['w'], dy / c['w']; s.render.resolution_x, s.render.resolution_y = width, round(width * c['h'] / c['w'])
def ground(s):
    """Stand-in for the streets: heights read from the laser (NOTES-churches.md), not part of the model."""
    m = bpy.data.materials.new('ground'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.27, .25, .22, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9
    G = {'A': ([-60, -10.5, -4, 0, 6, 12, 18, 24, 30, 33, 36, 39, 42, 60, 90], [8.2, 8.75, 8.95, 9.6, 10.2, 10.7, 11.2, 11.8, 12.4, 12.8, 13.3, 13.6, 13.9, 14.6, 15.5], -60, 40), 'B': ([-60, 26, 28.5, 40, 90], [44.7, 44.7, 41.5, 40.5, 39.5], -60, 60)}
    for f, (us, zs, v0, v1) in G.items(): me = bpy.data.meshes.new('ground'); me.from_pydata([(*world(f, u, v), z) for v in (v0, v1) for u, z in zip(us, zs)], [], [[i, i + 1, len(us) + i + 1, len(us) + i] for i in range(len(us) - 1)]); me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('ground', me))
def shots(): return [(p, (p, 0, 0)) for p in (photo or '').split(',') if p] + [(f'v{i}', (None, a, b)) for i, (a, b) in enumerate(zip((pos or '').split(';'), (look or '').split(';'))) if a]
if quick:
    out = take('--out'); bpy.ops.wm.open_mainfile(filepath=str(blend)); s = bpy.context.scene; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; place(cam, s, shots()[0][1])
    if not photo: s.render.resolution_y = width * 2 // 3
    s.render.engine = 'BLENDER_WORKBENCH'; d = s.display.shading; d.light = 'STUDIO'; d.color_type = 'VERTEX' if far else 'TEXTURE'; d.show_cavity = True; d.show_backface_culling = True; d.background_type = 'VIEWPORT'; d.background_color = (.3, .5, .9); s.render.filepath = out; bpy.ops.render.render(write_still=True); sys.exit()
sys.argv += ['--parts', others]
code, _ = TOOL.read_text().split('bpy.ops.render.render(write_still=True)'); R = {'__file__': str(TOOL)}; exec(compile(code, 'render.py', 'exec'), R); s = R['s']      # takes .render.lock itself
for ob in [o for o in bpy.data.objects if o.name.startswith(('ctx', 'ground', 'square', 'pavement'))]: bpy.data.objects.remove(ob)
with bpy.data.libraries.load(str(blend)) as (src, dst): dst.collections = [c for c in src.collections if c in ('antonio', 'luzia')]
for c in dst.collections: s.collection.children.link(c)
ground(s); out = pathlib.Path(R['o'].out).resolve()
for name, shot in shots():
    place(s.camera, s, shot); s.render.filepath = str(out.with_stem(f'{out.stem}-{name}') if len(shots()) > 1 else out)
    for i in range(6):                                          # other jobs can fill the graphics memory for a while
        try: bpy.ops.render.render(write_still=True); print('RENDERED', s.render.filepath, flush=True); break
        except RuntimeError as e: print('no graphics memory, waiting', str(e)[:60], flush=True); time.sleep(25)
