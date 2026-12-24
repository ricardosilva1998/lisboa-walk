# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The trees round Cristo Rei, every kind once near and light: woods.glb, planted as copies by near.js.
python3 tools/slot.py blender -b --factory-startup -P parts/cristo_rei/woods.py
Shapes, leaves and barks: parts/props/trees.py. near.js knows the sizes below (SIZE) and stretches the copies to the heights of the laser scan."""
import os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent/'props')]; sys.dont_write_bytecode = True
# name in near.js: species, shape, changed sizes. Olives pruned round on short thick trunks, photos 21, 63 and 302
KINDS = {'olive_0': ('olive', 1, dict(height=3.4, spread=3.3, trunk=.17)), 'olive_1': ('olive', 0, dict(height=3.9, spread=3.7, trunk=.21)), 'broad_0': ('nettle', 2, dict(height=9., spread=7.5, trunk=.15, clear=1.9)), 'pine_0': ('pine', 1, {}), 'palm_0': ('date_palm', 2, dict(height=3.2, length=3.6))}
def main():
    import bpy, trees as T
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; top = bpy.data.collections.new('cristo_woods'); bpy.context.scene.collection.children.link(top)
    for name, (species, shape, own) in KINDS.items():
        for level in ('near', 'mid'):
            n = 0; hi = wide = 0
            for i, me in enumerate(getattr(T, species)(shape=shape, level=level, seed=int(name[-1]), wear=.4, **own)):
                o = bpy.data.objects.new(f'{name}_{level}_{i}', me); top.objects.link(o); me.calc_loop_triangles(); n += len(me.loop_triangles); hi = max([hi, *(v.co.z for v in me.vertices)]); wide = max([wide, *(v.co.xy.length for v in me.vertices)])
            print('WOODS', name, level, n, 'triangles, height', round(hi, 2), 'radius', round(wide, 2))
    bpy.context.view_layer.update(); [o.select_set(True) for o in top.objects]; new = HERE/'woods.new.glb'
    bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', use_selection=True, export_yup=True, export_image_format='AUTO', export_vertex_color='MATERIAL', export_extras=True); mb = new.stat().st_size/1e6; print('WOODS', round(mb, 2), 'MB'); assert mb < 7; os.replace(new, HERE/'woods.glb')
if __name__ == '__main__': main()
