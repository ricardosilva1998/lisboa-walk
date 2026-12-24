# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the west row in Blender, light of tools/render.py. python3 tools/slot.py blender -b --factory-startup -P parts/carmo_streets/west_look.py -- name,name [width] [ev]"""
import pathlib
HERE = pathlib.Path(__file__).resolve().parent; T = (HERE / 'east_look.py').read_text()      # same light and camera code as the east row, other files and no plain blocks on our side
i, j = T.index("m = bpy.data.materials.new('opp')"), T.index("w = bpy.data.worlds.new('w')"); PARTS = """
for f in ('w3', 'sample', 'east'):
    if not (HERE / f'{f}.blend').exists(): continue
    with bpy.data.libraries.load(str(HERE / f'{f}.blend')) as (src, dst): dst.objects = src.objects
    for o in dst.objects:
        if o and o.type == 'MESH' and o.name != 'sample_upper': s.collection.objects.link(o); o.hide_render = False
"""
exec(compile((T[:i] + PARTS + T[j:]).replace('data/east_cams.json', 'data/west_cams.json').replace("f'{NAME}.blend'", "'west.blend'").replace('cache/east_', 'cache/west/'), 'west_look', 'exec'))
