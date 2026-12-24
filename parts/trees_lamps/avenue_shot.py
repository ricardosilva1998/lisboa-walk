# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenue plane (and nettle) near, middle and far side by side -> shots/avenue-<tag>.jpg, with triangle counts.
  python3 tools/slot.py blender -b --factory-startup -P parts/trees_lamps/avenue_shot.py -- <tag>"""
import bpy, math, pathlib, sys
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'props')); sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene
import trees
tag = sys.argv[sys.argv.index('--') + 1]
def put(me, x, y):
    o = bpy.data.objects.new(me.name, me); o.location = (x, y, 0); scene.collection.objects.link(o)
for row, kind in enumerate(('plane', 'nettle')):
    for i, level in enumerate(('near', 'mid', 'far')):
        total = 0
        for me in getattr(trees, kind)(shape=0, level=level, spread=trees.SHAPES[kind][0]['spread'] * .85):
            put(me, -13 + 13 * i, row * 16); me.calc_loop_triangles(); total += len(me.loop_triangles)
        print('TRIS', kind, level, total)
trees.let_light_through()
g = bpy.data.meshes.new('g'); g.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); scene.collection.objects.link(bpy.data.objects.new('g', g))
m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.25, .23, .2, 1); g.materials.append(m)
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 4; sun.color = (1, .92, .8); so = bpy.data.objects.new('s', sun); so.rotation_euler = (math.radians(48), 0, math.radians(25)); scene.collection.objects.link(so)
w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.36, .52, .80, 1); bg.inputs['Strength'].default_value = 1.
cam = bpy.data.cameras.new('c'); cam.lens = 30; c = bpy.data.objects.new('c', cam); scene.collection.objects.link(c); scene.camera = c
c.location = (0, -30, 1.65); c.rotation_euler = (Vector((0, 0, 7)) - c.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.engine = 'CYCLES'; scene.cycles.samples = 24; scene.cycles.transparent_max_bounces = 48; scene.view_settings.view_transform = 'AgX'
scene.render.resolution_x, scene.render.resolution_y = 1500, 800
scene.render.image_settings.file_format = 'JPEG'; scene.render.filepath = str(HERE / f'shots/avenue-{tag}.jpg'); bpy.ops.render.render(write_still=True)
