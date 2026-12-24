# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures in Blender without the browser queue: rows with the real floor.   node parts/chiado/rows.mjs parts/fanqueiros/data/houses.json parts/fanqueiros/cache/rows.glb --near=178,-200 --r 90
python3 tools/slot.py blender -b --factory-startup -P parts/fanqueiros/look.py -- parts/fanqueiros/cams.json parts/fanqueiros/cache/b --rows parts/fanqueiros/cache/rows.glb"""
import pathlib
here = pathlib.Path(__file__).resolve(); src = (here.parents[1] / 'chiado/look.py').read_text(); a = src.index("    for f in json.loads("); b = src.index("w = bpy.data.worlds.new")
exec(compile(src[:a] + f"    bpy.ops.import_scene.gltf(filepath={str(here.parent / 'floor.glb')!r})\n    bpy.ops.import_scene.gltf(filepath={str(here.parent / 'wires.glb')!r})\n" + src[b:], str(here.parents[1] / 'chiado/look.py'), 'exec'), {'__file__': str(here.parents[1] / 'chiado/look.py'), '__name__': '__main__'})
