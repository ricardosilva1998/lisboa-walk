# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test pictures for eden.py and foz.py: builds a house, then photographs it on the real floor with plain blocks where the neighbours stand (glass needs something to mirror)."""
import math, pathlib, runpy, sys
import bpy
import place, work
HERE = pathlib.Path(__file__).resolve().parent
def block(name, a, b, depth, top, col):
    l = math.hypot(b[0] - a[0], b[1] - a[1]); n = ((b[1] - a[1]) / l * depth, -(b[0] - a[0]) / l * depth); q = [a, b, (b[0] - n[0], b[1] - n[1]), (a[0] - n[0], a[1] - n[1])]
    me = bpy.data.meshes.new(name); me.from_pydata([(*p, z) for z in (0, top) for p in q], [], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7]]); ob = bpy.data.objects.new(name, me); m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1); me.materials.append(m); return ob
def run(house, views):
    build = work.K.build; work.K.build = lambda q, name, *a, **k: build(q, name.replace(house.name + '_brand_', 'brand_'), *a, **k)      # names of firms stay separate objects called brand_<what>
    look = '--nolook' not in sys.argv and '--far' not in sys.argv; sys.argv.append('--nolook'); house.main(views)
    if not look: return
    bpy.ops.wm.read_factory_settings(use_empty=True); top = bpy.data.collections.new('rig'); bpy.context.scene.collection.children.link(top)
    if (HERE / 'floor.glb').exists():
        bpy.ops.import_scene.gltf(filepath=str(HERE / 'floor.glb'))
        for o in list(bpy.context.scene.collection.objects): bpy.context.scene.collection.objects.unlink(o); top.objects.link(o)
    for i, (k, f) in enumerate(place.FRONTS.items()):
        if k != house.name and k not in getattr(house, 'own', ()): a, b = f['line']; top.objects.link(block(k, a, b, 14, f['top'], [(.62, .55, .44), (.55, .36, .30), (.66, .62, .55), (.50, .46, .36)][i % 4]))
    d = HERE / 'cache/rig_square'; d.mkdir(parents=True, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(d / 'part.blend')); (HERE / 'cache').mkdir(exist_ok=True)
    sys.argv = ['preview.py', '--', '--out', str(HERE / 'cache') + '/', '--scene', f'{house.name},cache/rig_square', '--views', views]; runpy.run_path(str(HERE / 'preview.py'), run_name='__main__')
