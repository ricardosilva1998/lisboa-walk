# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Clay preview of one figure: blender -b --factory-startup -P preview.py -- <figure> <out.png> [voxel mm] [az,az,...] [zoom x,y,z,size]"""
import importlib, math, pathlib, sys, time
import bpy, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.dont_write_bytecode = True
import figures
a = sys.argv[sys.argv.index('--') + 1:]; h = float(a[2]) / 1000 if len(a) > 2 else .008; az = [float(x) for x in a[3].split(',')] if len(a) > 3 else [0, 60, 120, 180, 240, 300]
t = time.time(); v, q = getattr(figures, a[0])(h).mesh(); print('MESH', len(q), v.min(0).round(2), v.max(0).round(2), round(time.time() - t, 1), 's')
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
me = bpy.data.meshes.new('f'); me.from_pydata([], [], []); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype(np.int32).ravel())
me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
c, size = (v.min(0) + v.max(0)) / 2, (v.max(0) - v.min(0)).max() * 1.05
if len(a) > 4: *c, size = [float(x) for x in a[4].split(',')]
W = math.ceil(len(az) ** .5 * 1.2) if len(az) > 3 else len(az); H = math.ceil(len(az) / W); piv = bpy.data.objects
for i, z in enumerate(az):
    o = piv.new('o', me); s.collection.objects.link(o); r = math.radians(-z); R = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    o.rotation_euler.z = r; o.location = np.array([(i % W - (W - 1) / 2) * size, 0, ((H - 1) / 2 - i // W) * size]) - R @ np.asarray(c)
cam = piv.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * max(W, H); cam.location = (0, -20, 0); cam.rotation_euler = (math.pi / 2, 0, 0)
s.render.engine = 'BLENDER_WORKBENCH'; px = 1500 // max(W, H) if len(az) > 1 else 1000; s.render.resolution_x, s.render.resolution_y = W * px, H * px; d = s.display.shading; d.light = 'STUDIO'; d.show_cavity = True; d.cavity_type = 'BOTH'; d.show_shadows = True; s.display.light_direction = (-.5, .5, .7)
s.world = bpy.data.worlds.new('w'); s.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
