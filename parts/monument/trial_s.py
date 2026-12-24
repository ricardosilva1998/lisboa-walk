# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trial of the marble alone, beside the last finished build: python3 tools/slot.py blender -b --factory-startup -P parts/monument/trial_s.py -- uv|bake|blend ...
Light marble and apron new, all else and its pictures as they were (cache/trial_s/low_old.blend, tex/). Writes only cache/trial_s/ and the two bakes marble and apron."""
import pathlib, sys
import bpy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import build, sheets
T = sheets.CACHE / 'trial_s'; sheets.LOW = T / 'low.blend'; build.OUT = T; sheets.TEX = T / 'tex'
for st in sys.argv[sys.argv.index('--') + 1:]:
    if st == 'uv':
        sheets.step_uv(('marble', 'apron'))
        with bpy.data.libraries.load(str(T / 'low_old.blend')) as (src, dst): dst.objects = [o for o in src.objects if o not in ('monument_marble', 'monument_apron')]
        [bpy.context.scene.collection.objects.link(o) for o in dst.objects]; bpy.ops.wm.save_as_mainfile(filepath=str(sheets.LOW))
    if st == 'check': sheets.step_check()
    if st == 'bake': sheets.bake('marble', 'colour'); [sheets.bake('apron', w) for w in ('colour', 'normal', 'rough')]
    if st == 'tex': keep = sheets.SHEETS; sheets.SHEETS = dict(marble=2048, apron=2048); sheets.step_tex(); sheets.SHEETS = keep
    if st == 'blend': build.step_blend()
