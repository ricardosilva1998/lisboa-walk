# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All four statues at their places in project metres, two draws: python3 tools/slot.py blender -b --factory-startup -P parts/writers_south/build.py -> statues_south.glb (project metres) and part.blend (in a row). Before: sculpt.py and paint.py of parts/eca/tools for each piece, footings.py, sheet.py."""
import importlib.util, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True; sys.path.insert(0, str(ROOT / 'parts/king_jose'))
_s = importlib.util.spec_from_file_location('king_build', ROOT / 'parts/king_jose/build.py'); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K); K.HERE = HERE; sys.modules.pop('model'); sys.path.insert(0, str(HERE)); import model as M, footings
def make(where):
    bpy.ops.wm.read_factory_settings(use_empty=True); K.TOP = bpy.data.collections.new('writers_south'); bpy.context.scene.collection.children.link(K.TOP); stone = [], [], []; bronze = [], [], []; count = {}
    def add(to, who, v, f, uv): f = np.asarray(f); f = f + sum(map(len, to[0])); [a.append(b) for a, b in zip(to, (where(v, who), f, uv))]; count[who] = count.get(who, 0) + len(f)
    for k in M.PIECES:
        f = HERE / f'cache/{k}.npz'
        if not f.exists(): print('MISSING', k); continue
        z = np.load(f); x, y, w = M.CELLS[k]; q = z['uv'].reshape(-1, 2); add(bronze, M.OF[k], M.fit(z['v'], k), z['f'], np.column_stack([(x + q[:, 0] * w) / 2048, 1 - (y + (1 - q[:, 1]) * w) / 2048]))
    F = footings.packed()[0]
    for who in M.STANDS: v, f, uv = footings.solid(who, F); add(stone, who, v, f, uv.reshape(-1, 2))
    made = []
    for name, sheet, (v, f, uv) in (('fig_south_stone', 'stone', stone), ('fig_south_bronze', 'bronze', bronze)):
        if not v: continue
        v = np.concatenate(v); o = K.mesh(name, v - v[0].round(), np.concatenate(f), np.concatenate(uv), K.material(sheet), None, 40 if sheet == 'stone' else 0, light=False); o.location = v[0].round(); o.name = name; made.append(o)      # vertices near their own origin keep their millimetres
    print('triangles', count, 'total', sum(count.values()), 'draws', len(made), flush=True); assert sum(count.values()) <= 32000
    return made
made = make(M.city)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in made]; f = HERE / 'new_south.glb'; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_animations=False, export_image_format='AUTO'); print('GLB', round(f.stat().st_size / 1e6, 2), 'MB', flush=True)
make(M.row)      # part.blend: side by side on one ground, for the still pictures
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
