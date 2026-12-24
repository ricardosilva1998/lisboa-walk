# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our three pieces in Blender, with the ground of the crossings between them: python3 tools/slot.py blender -b --factory-startup -P parts/douradores/look.py -- parts/douradores/cams.json parts/douradores/cache/a [names]
First node parts/chiado/rows.mjs parts/douradores_<x>/data/houses.json parts/douradores/cache/<x>.glb --near=x,y --r 95 for north, mid, south. After parts/conceicao/look.py."""
import pathlib, sys
here = pathlib.Path(__file__).resolve(); P = here.parents[1]; L_ = P / 'chiado/look.py'; src = L_.read_text(); a = src.index("    for f in json.loads("); b = src.index("w = bpy.data.worlds.new")
files = [str(P / p) for p in ('douradores/cache/mid.glb', 'douradores/cache/south.glb', 'douradores/cache/fan.glb', *(f'{n}/part.glb' for n in ('douradores_north', 'douradores_mid', 'douradores_south', 'cross_assuncao_east', 'nicolau_east')), 'fanqueiros/floor.glb') if (P / p).exists()]
THINGS = f"""
old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath={str(P / 'props/douradores.glb')!r}); from mathutils import Matrix
kinds = {{o.name.split('.')[0]: o for o in bpy.data.objects if o not in old and o.type == 'MESH'}}
for n, x, y, z, turn, lean in json.loads(open({str(P / 'douradores_north/data/things.json')!r}).read()): o = kinds[n].copy(); s.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(lean, 4, 'X')
"""
src = src[:a] + '    pass\n' + src[b:]; k = src.index("for m in bpy.data.materials:"); src = src[:k] + f"[bpy.ops.import_scene.gltf(filepath=f) for f in {files!r}]\n" + THINGS + src[k:]
sys.argv += ['--rows', 'parts/douradores/cache/north.glb']
exec(compile(src, str(L_), 'exec'), {'__file__': str(L_), '__name__': '__main__'})
