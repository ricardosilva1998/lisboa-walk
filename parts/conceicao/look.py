# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our seven pieces in Blender: python3 tools/slot.py blender -b --factory-startup -P parts/conceicao/look.py -- parts/conceicao/cams.json parts/conceicao/cache/a
First node parts/chiado/rows.mjs parts/<place>/data/houses.json parts/<place>/cache/rows.glb --near=x,y --r 90 for all seven (west also needs its rows, loaded by --rows)."""
import pathlib
here = pathlib.Path(__file__).resolve(); L_ = here.parents[1] / 'chiado/look.py'; src = L_.read_text(); a = src.index("    for f in json.loads("); b = src.index("w = bpy.data.worlds.new")
ours = 'conceicao_east nicolau_west nicolau_east rua_comercio_west rua_comercio_east juliao_middle'.split()
files = [f for f in [here.parents[1] / p / 'cache/rows.glb' for p in ours] + [here.parents[1] / p / 'part.glb' for p in ['conceicao_west', *ours]] + [here.parents[1] / p / 'floor.glb' for p in ('crucifixo', 'aurea_south', 'comercio', 'fanqueiros')] if f.exists()]; files = list(map(str, files))      # the neighbours' floors too: seams are seen only with both sides
src = src[:a] + '    pass\n' + src[b:]; k = src.index("for m in bpy.data.materials:"); src = src[:k] + f"[bpy.ops.import_scene.gltf(filepath=f) for f in {files!r}]\n" + src[k:]
import sys; sys.argv += ['--rows', 'parts/conceicao_west/cache/rows.glb']
exec(compile(src, str(L_), 'exec'), {'__file__': str(L_), '__name__': '__main__'})
