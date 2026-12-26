# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees: six shapes in three levels -> trees_near.glb, trees_mid.glb, trees_far.glb (one empty per shape, same names in all three), and where they stand -> data/trees_placed.json.
python3 tools/slot.py blender -b --factory-startup -P parts/cebolas/woods.py      (first crowns.py and floors.py). The trees themselves: parts/props/trees.py."""
import json, math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'props')]; sys.dont_write_bytecode = True
import trees
KINDS = dict(pine0=(trees.pine, dict(shape=0, height=5.4, spread=7.2, trunk=.15, seed=3), 5.4, 7.2), pine1=(trees.pine, dict(shape=1, height=4.9, spread=6.2, trunk=.13, seed=7), 4.9, 6.2), pine2=(trees.pine, dict(shape=2, height=5.9, spread=7.6, trunk=.16, seed=9), 5.9, 7.6),
    broad0=(trees.nettle, dict(shape=0, seed=4), 13, 9), broad1=(trees.nettle, dict(shape=2, seed=5), 11, 8.5), young0=(trees.nettle, dict(shape=2, seed=6, height=5.2, spread=3.2, trunk=.07, clear=2.1), 5.2, 3.2))
F = np.load(HERE / 'cache/floors.npz'); T = F['T'][~np.isin(F['M'], ['wallstone'])].astype(float); A, B, D = T[:, 0], T[:, 1], T[:, 2]; det = (B[:, 0] - A[:, 0])*(D[:, 1] - A[:, 1]) - (D[:, 0] - A[:, 0])*(B[:, 1] - A[:, 1]); T, A, B, D, det = (q[np.abs(det) > 1e-6] for q in (T, A, B, D, det))
def ground(x, y):
    u = ((x - A[:, 0])*(D[:, 1] - A[:, 1]) - (D[:, 0] - A[:, 0])*(y - A[:, 1]))/det; v = ((B[:, 0] - A[:, 0])*(y - A[:, 1]) - (x - A[:, 0])*(B[:, 1] - A[:, 1]))/det; m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); z = A[:, 2] + u*(B[:, 2] - A[:, 2]) + v*(D[:, 2] - A[:, 2]); return float(z[m].max()) if m.any() else None
out = []; r = np.random.default_rng(8)
for i, (kind, x, y, h, w) in enumerate(json.loads((HERE / 'data/trees.json').read_text())):
    k = f'pine{i % 3}' if kind == 'pine' else 'young0' if h < 6 else f'broad{i % 2}'; z = ground(x, y)
    if z is None: print('no floor under tree', kind, x, y); continue
    H, W = KINDS[k][2:]; high = h/H*(1 if kind == 'pine' else r.uniform(.94, 1.06)); wide = float(np.clip(w/W, .72*high, 1.35*high)); out.append(dict(kind=k, x=x, y=y, z=round(z, 2), turn=round(float(r.uniform(0, 6.28)), 2), high=round(high, 3), wide=round(wide, 3)))
(HERE / 'data/trees_placed.json').write_text(json.dumps(out).replace('}, ', '},\n')); print(len(out), 'trees placed')
for level in ('near', 'mid', 'far'):
    bpy.ops.object.select_all(action='DESELECT') if bpy.context.object else None; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; n = {}
    for name, (make, args, *_) in KINDS.items():
        e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); n[name] = 0
        for k, me in enumerate(make(**args, level=level)): o = bpy.data.objects.new(f'{name}_{level}_{k}', me); o.parent = e; bpy.context.scene.collection.objects.link(o); me.calc_loop_triangles(); n[name] += len(me.loop_triangles)
    for m in bpy.data.materials: m.node_tree and setattr(m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'], 'default_value', .5)      # shortcut: the kit's 0 (no glint on leaves) makes another kind of surface, whose shader is not in app/first-data.js; take this line out when that file is recorded anew
    bpy.ops.export_scene.gltf(filepath=str(HERE / f'trees_{level}.glb'), export_format='GLB', export_yup=True, export_extras=True, export_image_format='WEBP', export_image_quality=80, export_tangents=False); print('GLB', level, round((HERE / f'trees_{level}.glb').stat().st_size/1e6, 2), 'MB', n)
