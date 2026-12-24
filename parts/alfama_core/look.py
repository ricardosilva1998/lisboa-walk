# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the lanes without a browser: parts/alfama/preview.py with our files -> cache/look/<camera>.jpg.   python3 tools/slot.py blender -b --factory-startup -P parts/alfama_core/look.py -- [camera ...] --rows core   (first: node parts/chiado/rows.mjs parts/alfama_core/data/houses.json parts/alfama_core/tex/rows_core.glb)"""
import pathlib
here = pathlib.Path(__file__).resolve().parent; __file__ = str(here.parent / 'alfama/preview.py'); new = pathlib.Path(__file__).read_text()
for a, b in (("HERE = pathlib.Path(__file__).resolve().parent;", f"HERE = pathlib.Path({str(here)!r});"), ("for f in ('se', 'antonio', 'luzia',", "for f in ('miguel', 'lanes', 'cache/street_raw',"), ("{'se': {'r19372558'},", "{'miguel': {'w96758905'},"), ("shots/v-{k}.jpg", "cache/look/{k}.jpg"), ("s = bpy.context.scene\n", """s = bpy.context.scene      # part.blend only lends its light and materials: the ground is near.glb of today
for o in [o for o in bpy.data.objects if o.type == 'MESH']: bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=str(HERE / 'near.glb'))
for o in bpy.data.objects:
    for q in o.material_slots:
        if q.material and q.material.name[-4:-3] == '.' and q.material.name[:-4] in bpy.data.materials: q.material = bpy.data.materials[q.material.name[:-4]]
""")): assert a in new, 'preview.py changed: ' + a; new = new.replace(a, b, 1 if 'scene' in a else -1)
exec(compile(new, __file__, 'exec'))
