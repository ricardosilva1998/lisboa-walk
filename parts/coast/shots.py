# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Several pictures in one Blender run, light and colours from tools/render.py: the scene loads once.
python3 tools/slot.py blender -b --factory-startup -P parts/coast/shots.py -- <folder> <size> <samples> [view ...]"""
import pathlib, sys
VIEWS = {      # eye 1.65 m over the ground: position, look at, lens
    'castle': ((-21768, 5776, -6.2), (-21716, 5792, 1.2), 26), 'promenade': ((-21792, 5858, -3.95), (-21722, 5797, .5), 26), 'villa': ((-21835, 5822, -6.1), (-21918, 5905, -1), 30), 'road': ((-21700, 5896, .6), (-21840, 5956, 1.4), 26), 'garden': ((-21752, 5962, 1.), (-21580, 6200, 8), 28),
    'rock': ((-21931, 5881, -6.7), (-21962, 5861, -9.3), 26), 'surf': ((-21923, 5846, -7.7), (-21958, 5868, -8.9), 28), 'station': ((-21736, 5868, .55), (-21812, 5903, .9), 26), 'west': ((-22030, 5979, -3.95), (-22180, 6070, -4), 26), 'air': ((-21960, 5640, 75), (-21790, 5930, -10), 24)}
folder, size, samples, *names = sys.argv[sys.argv.index('--') + 1:]; names = names or list(VIEWS); ROOT = pathlib.Path(__file__).resolve().parents[2]; (ROOT / folder).mkdir(parents=True, exist_ok=True)
t = lambda v: ','.join(map(str, v)); P, L_, mm = VIEWS[names[0]]
sys.argv = ['x', '--', '--parts', 'coast', '--res', size, '--samples', samples, '--seconds', '30', '--out', f'{ROOT / folder}/{names[0]}.png', f'--pos={t(P)}', f'--look={t(L_)}', '--mm', str(mm)]
src = ROOT / 'tools/render.py'; exec(compile(src.read_text(), str(src), 'exec'), {'__file__': str(src), '__name__': '__main__'})
import bpy; from mathutils import Vector
s = bpy.context.scene; cam = s.camera
for n in names[1:]:
    P, L_, mm = VIEWS[n]; cam.location = P; cam.data.lens = mm; cam.rotation_euler = (Vector(L_) - Vector(P)).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f'{ROOT / folder}/{n}.png'; bpy.ops.render.render(write_still=True); print('RENDERED', n, flush=True)
