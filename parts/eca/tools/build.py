# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The near version from cache/ and tex/: python3 tools/slot.py blender -b --factory-startup -P parts/eca/tools/build.py -- <part> -> parts/<part>/part.blend and part.glb, origin in the middle of its foot; then pack.py. A part with a stone.py also gets its stone and the inscription."""
import importlib.util, pathlib, sys
import bpy, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.dont_write_bytecode = True; part = sys.argv[sys.argv.index('--') + 1]; HERE = ROOT / 'parts' / part; sys.path.insert(0, str(ROOT / 'parts/king_jose'))
_s = importlib.util.spec_from_file_location('king_build', ROOT / 'parts/king_jose/build.py'); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K); K.HERE = HERE; tinted = K.stones.tinted; sys.modules.pop('model'); sys.path.insert(0, str(HERE)); import model
bpy.ops.wm.read_factory_settings(use_empty=True); K.TOP = bpy.data.collections.new(part); bpy.context.scene.collection.children.link(K.TOP); made = []
SHEET = getattr(model, 'SHEET', {}); sys.path.insert(0, str(pathlib.Path(__file__).parent)); from atlas import place
for s, q in SHEET.items():      # several pieces on one picture sheet: one mesh, one draw
    V, F, U = [], [], []; n = 0
    for k in q[2]: z = np.load(HERE / f'cache/{k}.npz'); V.append(z['v']); F.append(z['f'] + n); U.append(place(z['uv'].reshape(-1, 2), q, k)); n += len(z['v'])
    made.append(K.mesh(s, np.concatenate(V), np.concatenate(F), np.concatenate(U), K.material(s), None, 0, light=False)); made[-1].name = f'{part}_{s}'
for k in [k for k in model.PIECES if not any(k in q[2] for q in SHEET.values())]:
    f = HERE / f'cache/{k}.npz'
    if not f.exists(): print('MISSING', k); continue
    z = np.load(f); made.append(K.mesh(k, z['v'], z['f'], z['uv'].reshape(-1, 2), K.material(k), None, 40 if k in ('slab', 'plate') else 0, light=False)); made[-1].name = f'{part}_{k}'
if (HERE / 'panel.py').exists():      # Sá da Bandeira: stone from blocks, letters on a panel
    import stone; v, f, uv, c = tinted(stone.bodies()); made.append(K.mesh('stone', v, f, uv, K.material('stone', True), c, 35, light=False)); made[-1].name = part + '_stone'
    w, a, b, t = stone.PANEL; y = -.92 - .002; made.append(K.mesh('panel', np.array([(-w, y, a), (w, y, a), (w, y, b), (-w, y, b)]), [(0, 1, 2, 3)], np.array([(0, 0), (1, 0), (1, 1), (0, 1)]), K.material('panel'), None, 0, light=False)); made[-1].name = part + '_panel'
n = [sum(len(q.vertices) - 2 for q in o.data.polygons) for o in made]; print('triangles', dict(zip([o.name for o in made], n)), 'total', sum(n), flush=True); assert sum(n) <= 40000
P = np.concatenate([np.array([v.co for v in o.data.vertices]) for o in made]); print('from', P.min(0).round(2), 'to', P.max(0).round(2)); assert np.abs(P[:, :2]).max() < 4 and P[:, 2].min() > -1      # at its own origin, not at its place in the city
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in made]; f = HERE / 'part.glb'; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_animations=False, export_image_format='AUTO', export_vertex_color='ACTIVE'); print('GLB', round(f.stat().st_size / 1e6, 2), 'MB', flush=True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
