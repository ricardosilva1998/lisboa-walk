# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the part alone in the light of tools/render.py, several cameras in one go:
python3 tools/slot.py blender -b --factory-startup -P parts/martim_moniz/preview.py -- --cams plaza,hotel [--width 960] [--samples 24] [--ev 0] -> cache/v-<name>.jpg
A camera is x,y,z (metres over the project's zero) to look at x,y,z with a lens in mm; CAMS lists them, the photo beside each."""
import json, math, os, pathlib, re, subprocess, sys
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parents[1] / 'tools/render.py'
CAMS = json.loads((HERE / 'cams.json').read_text())
def take(f, d): return sys.argv[sys.argv.index(f) + 1] if f in sys.argv else d
def mem(t):      # memory of this Blender, graphics card included; the goal is under 4 GB
    a = re.search(r'Footprint: *([\d.]+ \w+)', subprocess.run(['footprint', str(os.getpid())], capture_output=True, text=True).stdout); print('MEMORY', a and a[1], 'after', t, flush=True)
names, width = take('--cams', 'plaza').split(','), int(take('--width', '960')); KEEP = '--keep' in sys.argv; NOROWS = '--norows' in sys.argv; ev, smp = take('--ev', '0'), take('--samples', '24'); sys.argv = [*sys.argv[:sys.argv.index('--')], '--', '--out', str(HERE / 'cache/v.png'), '--parts', 'martim_moniz', '--cam', 'fountain', '--samples', smp, '--ev', ev]
code, rest = TOOL.read_text().split('bpy.ops.render.render(write_still=True)'); R = {'__file__': str(TOOL)}; exec(compile(code, 'render.py', 'exec'), R); s = R['s']
for o in [o for o in bpy.data.objects if o.name.startswith(('ctx', 'ground', 'square', 'pavement'))]: bpy.data.objects.remove(o)
mem('the scene'); rows = HERE / 'tex/rows.glb'      # plain houses: node parts/chiado/rows.mjs parts/martim_moniz/data/houses.json parts/martim_moniz/tex/rows.glb
if rows.exists() and not NOROWS: bpy.ops.import_scene.gltf(filepath=str(rows)); mem('the house rows')
s.render.resolution_x, s.render.resolution_y = width, width*2//3; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90; s.render.use_persistent_data = KEEP      # --keep: faster, holds everything between pictures
for n in names: p, q, mm = CAMS[n]; c = s.camera; c.location = p; c.data.lens = mm; c.data.clip_end = 2000; c.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = str(HERE / f'cache/v-{n}.jpg'); bpy.ops.render.render(write_still=True); print('RENDERED', n, flush=True); mem(n)
