# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The memorial from cache/ and tex/: python3 parts/monument/one.py blender -b --factory-startup -P parts/memorial/build.py -> part.blend, memorial.glb (project metres); then pack.py, far.py"""
import importlib.util, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE)); import model as M, body
_s = importlib.util.spec_from_file_location('king_build', HERE.parent / 'king_jose/build.py'); sys.path.insert(0, str(HERE.parent / 'king_jose')); mine = sys.modules.pop('model'); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K); K.HERE = HERE; M = mine
bpy.ops.wm.read_factory_settings(use_empty=True); K.TOP = bpy.data.collections.new('memorial'); bpy.context.scene.collection.children.link(K.TOP); made, total = [], 0
def put(name, v, f, uv, mat, **kw):
    global total; o = K.mesh(name, M.world(v), f, uv, mat, **kw); o.name = o.data.name = 'memorial_' + name; made.append(o); n = sum(len(q) - 2 for q in f); total += n; print(name, n, 'triangles')
for k in ('body', 'giants', 'top'):
    if not (HERE / f'cache/{k}.npz').exists(): print('MISSING', k); continue
    z = np.load(HERE / f'cache/{k}.npz'); v, f, uv = z['v'].astype(float), z['f'], z['uv'].reshape(-1, 3, 2)
    if k == 'body':      # one pair of shields becomes four
        low = v[f][..., 2].max(1) < -1.; assert low.any() and (v[f[~low]][..., 2].min() > .4); q = v[f[low]].reshape(-1, 3) + (0, 0, M.DOWN); t = [(i + .5) * np.pi / 2 for i in range(4)]; c = [np.column_stack([q[:, 0] * np.cos(a) - q[:, 1] * np.sin(a), q[:, 0] * np.sin(a) + q[:, 1] * np.cos(a), q[:, 2]]) for a in t]
        n = low.sum(); w, i = np.unique(np.round(np.concatenate(c), 5), axis=0, return_inverse=True); f = np.concatenate([f[~low], i.reshape(-1, 3) + len(v)]); uv = np.concatenate([uv[~low], *[uv[low]] * 4]); v = np.concatenate([v, w]); print('shields', n, 'triangles, four times')
        used, i = np.unique(f, return_inverse=True); v, f = v[used], i.reshape(-1, 3)
    put(k, v, f, uv.reshape(-1, 2), K.material(k), light=k != 'body', sharp=35 if k == 'body' else 0)      # as in the bake (sculpt.py), or flat stone gets diagonal shades
v, f = body.steps().mesh(); put('steps', v, f, K.boxuv(v, f, 2.4), K.material('steps'), sharp=30, light=False); assert total <= 46500, total
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile(compress=True)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in made]; g = HERE / 'memorial.glb'; bpy.ops.export_scene.gltf(filepath=str(g), export_format='GLB', use_selection=True, export_animations=False, export_image_format='AUTO'); print('GLB', total, 'triangles', round(g.stat().st_size / 1e6, 2), 'MB', flush=True)
