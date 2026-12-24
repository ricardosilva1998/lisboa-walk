# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Overlap check on the finished terrace: python3 tools/slot.py blender -b --factory-startup -P parts/props/check.py"""
import pathlib, sys
import bpy
D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D))
import terrace
bpy.ops.wm.open_mainfile(filepath=str(D / 'part.blend')); terrace.check([o for o in bpy.data.objects if o.name.startswith('props_')])
# the check must also find an overlap when there is one: put one chair on its neighbour
a, b = [o for o in bpy.data.objects if '_chair_' in o.name][:2]; a.location = b.location; a.rotation_euler = b.rotation_euler; bpy.context.view_layer.update()
try: terrace.check([o for o in bpy.data.objects if o.name.startswith('props_')])
except AssertionError: print('and it finds a chair put on another one')
else: raise SystemExit('the check is blind')
