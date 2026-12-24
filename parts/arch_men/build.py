# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The four men from cache/ and tex/: python3 tools/slot.py blender -b --factory-startup -P parts/arch_men/build.py -> part.blend (standing in their places, for preview.py) and men.glb (each with its origin at the middle of its base); then pack.py"""
import importlib.util, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE)); import model as M
_s = importlib.util.spec_from_file_location('king_build', HERE.parent / 'king_jose/build.py'); sys.path.insert(0, str(HERE.parent / 'king_jose')); mine = sys.modules.pop('model'); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K); K.HERE = HERE; M = mine
bpy.ops.wm.read_factory_settings(use_empty=True); K.TOP = bpy.data.collections.new('arch_men'); bpy.context.scene.collection.children.link(K.TOP); made = {}
for k in M.PLACE:
    z = np.load(HERE / f'cache/{k}.npz'); o = made[k] = K.mesh(k, z['v'], z['f'], z['uv'].reshape(-1, 2), K.material(k), None, 0); o.name = o.data.name = 'arch_man_' + k; print(o.name, len(z['f']), 'triangles, from', z['v'].min(0).round(2), 'to', z['v'].max(0).round(2))
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in made.values()]; f = HERE / 'men.glb'
bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_animations=False, export_image_format='AUTO'); M.own_origin(f.read_bytes()); print('GLB', round(f.stat().st_size / 1e6, 2), 'MB', flush=True)
PLACE = Matrix.Translation((*M.AT, M.Z)) @ Matrix.Rotation(np.radians(M.TURN), 4, 'Z')
for k, o in made.items(): o.matrix_world = PLACE @ Matrix.Translation(M.PLACE[k])
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile(compress=True)
