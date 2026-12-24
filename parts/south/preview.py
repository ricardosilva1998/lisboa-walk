# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""tools/render.py with camera roll, which that script lacks: blender -b --factory-startup -P parts/south/preview.py -- --roll 1.3 <render.py arguments>. Same light, same lock. The grey stand-in for the west row is left out, it covers half of W; --open leaves out the others too."""
import math, pathlib, sys
if '--roll' not in sys.argv: sys.argv += ['--roll', '0']
i = sys.argv.index('--roll'); roll = math.radians(float(sys.argv[i + 1])); del sys.argv[i:i + 2]
cut = '--open' in sys.argv; sys.argv = [x for x in sys.argv if x != '--open']
f = pathlib.Path(__file__).resolve().parents[2] / 'tools/render.py'; src = f.read_text(); mark = '\np = bpy.context.preferences'; assert src.count(mark) == 1, 'tools/render.py changed'
exec(compile(src.replace(mark, "\ncam.rotation_euler.rotate_axis('Z', ROLL)\n[bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x.name.startswith('ctx' if CUT else 'ctx0')]" + mark), str(f), 'exec'), {'__file__': str(f), '__name__': '__main__', 'ROLL': roll, 'CUT': cut})
