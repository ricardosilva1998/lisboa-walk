# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""tools/render.py with the cameras of the photos: blender -b --factory-startup -P parts/sapateiros/preview.py -- --photo 1016 [--flat] --out parts/sapateiros/cache/x.png [render.py arguments]
Same light. --photo: position, roll and shifted picture centre of a solved photo (cameras.py, cache/front.json). --flat: cache/flat.blend, the level street the photos were solved in, for comparing; else the real ramp, the camera at the same height above the pavement.
Only our own part stands there: render.py's ground and stand-in blocks would cover the ramp. A plain floor stands in for the passage floor of parts/south."""
import json, math, pathlib, sys
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import street as S
A = sys.argv; take = lambda k: A.pop(A.index(k) + 1) if k in A and (A.__setitem__(slice(None), A) or True) else None
n = take('--photo'); flat = '--flat' in A; A[:] = [a for a in A if a not in ('--photo', '--flat')]; X = dict(roll=0., sx=0., sy=0.)
if n:
    C = {**json.loads((HERE / 'cache/solved.json').read_text())['cameras'], **json.loads((HERE / 'cache/front.json').read_text())['cams']}[n]; W, H = {'1016': (1920, 2872), '1025': (3840, 2880), '1949': (1920, 1920), '1029': (1920, 2868), '1961': (1920, 1440), '1959': (1920, 1080)}[n]; x, y, z, h, p, r, f, sx, sy = C
    if not flat: up = S.pave(y) - .0 if y < -112.5 else 0; d = 45 if y > -112.5 else abs(y + 112.5); ty = y + d * math.cos(h); p += math.atan(((S.lift(ty, ty) if ty > -170 and ty < -112.5 else 0) - up) / d); z += up
    m = max(W, H); X = dict(roll=r, sx=-sx * W / m, sy=sy * H / m); q = (x + 20 * math.sin(h) * math.cos(p), y + 20 * math.cos(h) * math.cos(p), z + 20 * math.sin(p)); A += [f'--pos={x},{y},{z}', '--look=' + ','.join(map(str, q)), '--mm', str(f / m * 36)]
    if '--res' not in A: A += ['--res', f'1280x{round(1280 * H / W)}']
OUT = pathlib.Path(A[A.index('--out') + 1]).resolve(); assert HERE.name == 'sapateiros' and OUT.is_relative_to(HERE), f'would write to {OUT}'
if '--parts' not in A: A += ['--parts', 'sapateiros']
f = HERE.parents[1] / 'tools/render.py'; src = f.read_text(); mark = '\np = bpy.context.preferences'; assert src.count(mark) == 1, 'tools/render.py changed'
if flat: k = "/ 'part.blend' for p in"; assert k in src; src = src.replace(k, "/ 'cache/flat.blend' for p in").replace('loaded = {b.parent.name for b in blends}', 'loaded = {b.parent.name for b in blends} | {"sapateiros"}')
extra = """
cam.rotation_euler.rotate_axis('Z', X['roll']); cam.data.shift_x, cam.data.shift_y = X['sx'], X['sy']
[bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name.startswith(('ctx', 'ground', 'square', 'pavement'))]
box('passage_floor', -2.4, 3.1, -112.5, -92, -.5, .12, (.36, .34, .30))"""
exec(compile(src.replace(mark, extra + mark), str(f), 'exec'), {'__file__': str(f), '__name__': '__main__', 'X': X})
