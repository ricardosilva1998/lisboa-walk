# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Both cross streets in Blender, houses by rule and the real ground: python3 tools/slot.py blender -b --factory-startup -P parts/baixa_cross/look.py -- parts/baixa_cross/cams.json parts/baixa_cross/cache/a
First node parts/chiado/rows.mjs parts/<place>/data/houses.json parts/<place>/cache/rows.glb --near=x,y --r 90 for both places."""
import pathlib
here = pathlib.Path(__file__).resolve(); L_ = here.parents[1] / 'chiado/look.py'; src = L_.read_text(); a = src.index("    for f in json.loads("); b = src.index("w = bpy.data.worlds.new")
files = [str(here.parents[1] / p) for p in ('cross_vitoria/cache/rows.glb', 'cross_justa/part.glb', 'cross_vitoria/part.glb', 'cross_assuncao/part.glb', 'cross_assuncao_east/part.glb')]
src = src[:a] + '    pass\n' + src[b:]; k = src.index("for m in bpy.data.materials:"); src = src[:k] + f"[bpy.ops.import_scene.gltf(filepath=f) for f in {files!r}]\nfurnish()\n" + src[k:]
def furnish():      # lanterns and terraces of data/things.json, as cross.js places them
    import bpy, json; bpy.ops.import_scene.gltf(filepath=str(here.parents[1] / 'props/cafe_baixa.glb')); J = json.loads((here.parent / 'cache/lamp.json').read_text()); me = bpy.data.meshes.new('lamp'); v = J['pos']; i = J['idx']
    me.from_pydata([v[n:n + 3] for n in range(0, len(v), 3)], [], [i[n:n + 3] for n in range(0, len(i), 3)]); m = bpy.data.materials.new('lamp_iron'); m.diffuse_color = (.02, .02, .02, 1); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .02, 1); me.materials.append(m)
    kinds = {}
    for place in ('cross_vitoria', 'cross_justa'):
        for kind, x, y, z, turn in json.loads((here.parents[1] / place / 'data/things.json').read_text()):
            if kind == 'lamp': mesh = me
            else: o = bpy.data.objects[kind]; mesh = (o if o.type == 'MESH' else o.children[0]).data
            c = bpy.data.objects.new(kind, mesh); c.location = (x, y, z); c.rotation_euler = (0, 0, turn); bpy.context.scene.collection.objects.link(c)
    for kind in ('table_checked', 'chair_dark_red', 'parasol_blue', 'table_black', 'chair_black', 'parasol_white'): bpy.data.objects[kind].hide_render = True
import sys; sys.argv += ['--rows', 'parts/cross_justa/cache/rows.glb']
exec(compile(src, str(L_), 'exec'), {'__file__': str(L_), '__name__': '__main__', 'furnish': furnish})
