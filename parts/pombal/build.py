# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The figures of the Pombal monument from cache/ and tex/: python3 tools/slot.py blender -b --factory-startup -P parts/pombal/build.py -> part.blend, top.glb (project metres); then pack.py"""
import importlib.util, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE)); import model as M
_s = importlib.util.spec_from_file_location('king_build', HERE.parent / 'king_jose/build.py'); sys.path.insert(0, str(HERE.parent / 'king_jose')); mine = sys.modules.pop('model'); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K); K.HERE = HERE; M = mine
FILES = dict(top=dict(marques='fig_marques'), groups=dict(men='fig_group_west', horse='fig_group_west', cart='fig_group_west', woman='fig_woman', hull='fig_ship', gods='fig_ship', ruin='fig_ship', ox='fig_group_east', reapers='fig_group_east', north_end='fig_group_east', minerva='fig_minerva')); TRUE = ('woman', 'hull', 'gods', 'ruin', 'ox', 'reapers', 'north_end')      # these are modelled in true height
bpy.ops.wm.read_factory_settings(use_empty=True); K.TOP = bpy.data.collections.new('pombal'); bpy.context.scene.collection.children.link(K.TOP); made = {}
for g, pieces in FILES.items():
    for k, name in pieces.items():
        if not (HERE / f'cache/{k}.npz').exists(): print('MISSING', k); continue
        z = np.load(HERE / f'cache/{k}.npz'); o = K.mesh(k, z['v'], z['f'], z['uv'].reshape(-1, 2), K.material(k), None, 0); o.name = o.data.name = name; o.data.transform(Matrix.Translation(M.at(k == 'minerva' and M.MINERVA or (0, 0, 0 if k in TRUE else M.ZERO[g]))) @ Matrix.Rotation(np.radians(M.TURN), 4, 'Z')); made.setdefault(g, []).append(o); print(name, len(z['f']), 'triangles')
for g, obs in made.items():      # one object a name, as the avenue expects
    for name in dict.fromkeys(FILES[g].values()):
        q = [o for o in obs if o.name.split('.')[0] == name]
        if len(q) > 1: bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in q]; bpy.context.view_layer.objects.active = q[0]; bpy.ops.object.join(); obs[:] = [o for o in obs if o not in q[1:]]
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile(compress=True)
for g, obs in made.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; f = HERE / f'{g}.glb'
    bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_animations=False, export_image_format='AUTO'); print('GLB', g, round(f.stat().st_size / 1e6, 2), 'MB', flush=True)
