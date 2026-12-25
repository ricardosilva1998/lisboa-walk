# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""terrace_kit.glb: every piece of terrace_kit.SET, nodes <name> and <name>_far at the origin. python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/terrace_kit_build.py [-- module]
Works for any module with SET (beds). Checks: far lighter than near, same outline within 16 cm or a fifth of the size (loose plants .3), file read back with the same triangles."""
import sys, pathlib, importlib; D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); sys.dont_write_bytecode = True
import bpy, numpy as np
name = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'terrace_kit'; bpy.ops.wm.read_factory_settings(use_empty=True); kit = importlib.import_module(name)
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
def ends(me): v = np.array([p.co for p in me.vertices]); return np.r_[v.min(0), v.max(0)]
total = 0
for k, f in kit.SET.items():
    n, a = f(), f(far=True); print('PIECE', k, tris(n), tris(a), 'materials', len(n.materials), len(a.materials), 'size', (ends(n)[3:] - ends(n)[:3]).round(2).tolist()); assert tris(a) < tris(n) and abs(ends(n) - ends(a)).max() < max(.16, (.2 if name == 'terrace_kit' else .3) * max(ends(n)[3:] - ends(n)[:3])), (k, ends(n), ends(a))
    for me, s in ((n, ''), (a, '_far')): o = bpy.data.objects.new(k + s, me); bpy.context.scene.collection.objects.link(o); total += tris(me)
out = D / f'{name}.glb'; bpy.ops.export_scene.gltf(filepath=str(out), export_format='GLB', export_image_format='WEBP', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_extras=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(out)); back = [o for o in bpy.data.objects if o.type == 'MESH']; assert sum(tris(o.data) for o in back) == total and len(back) == 2 * len(kit.SET), 'read back differs'; print('GLB', out.stat().st_size, total)
