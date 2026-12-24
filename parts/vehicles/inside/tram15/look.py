# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures from the seats in Blender, with the old body round it and a plain street: python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/inside/tram15/look.py -- <out dir> [view,view] [samples]
The finished inside.glb as the walk's sky shows it (picture times baked light, no shine). It is tram 28's look.py with other files; needs cache/inside/tram15/split.glb (split.py)"""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; t = (HERE.parent / 'tram28/look.py').read_text(); a = sys.argv.index('--'); sys.argv = [*sys.argv[:a + 1], *(sys.argv[a + 1:] + ['', '40'][len(sys.argv) - a - 2:])[:3], 'baked']
def cut(x, y): global t; assert t.count(x) == 1, (t.count(x), x); t = t.replace(x, y)
cut("C / 'shell.glb'", "C / 'split.glb'"); cut("('wood', 'vinyl', 'floor', 'gloss', 'matt', 'metal', 'note')", "('skin',)")
cut("for m in bpy.data.materials:\n", "for o in list(bpy.data.objects):\n    if '_inside_' in o.name: bpy.data.objects.remove(o)\n    elif not o.parent and o.name[:14] == 'articulado_LOD': o.location.y += 9.28      # to the middle of the car, like inside.glb\nfor m in bpy.data.materials:\n")
cut("m.name == 'lamp_inside'", "m.name.split('.')[0] == 'lamp_inside'"); cut("(yup(v['look']) - yup(v['eye']))", "yup([-math.sin(math.radians(v['turn'])) * math.cos(math.radians(v['pitch'])), math.sin(math.radians(v['pitch'])), -math.cos(math.radians(v['turn'])) * math.cos(math.radians(v['pitch']))])"); cut("v.get('mm', 20)", "v.get('mm', 19.4)")
exec(compile(t, str(HERE / 'look.py'), 'exec'), {'__name__': '__main__', '__file__': str(HERE / 'look.py'), 'math': math})
