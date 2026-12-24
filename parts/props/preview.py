# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test picture of the terrace in its place: tools/render.py with the old terrace of parts/buildings taken out. Same options.
python3 tools/slot.py blender -b --factory-startup -P parts/props/preview.py -- --out x.png --parts buildings,calcada,road,trees_lamps,props --pos ... --look ..."""
import pathlib, bpy
OLD = ('table', 'chair', 'parasol', 'menu'); f = pathlib.Path(__file__).resolve().parents[2] / 'tools/render.py'; src = f.read_text(); cut = 'bpy.ops.render.render('; assert src.count(cut) == 1
def clear():
    gone = [o for o in bpy.data.objects if any(k in o.name for k in OLD) and not o.name.startswith('props_')]; print('RENDERED without', len(gone), 'old pieces'); [bpy.data.objects.remove(o) for o in gone]
exec(compile(src.replace(cut, 'clear(); ' + cut), str(f), 'exec'), {**globals(), '__file__': str(f), '__name__': 'render'})
