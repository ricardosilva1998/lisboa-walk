# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Proof of the kit's young tree on Terreiro do Trigo: their young trees (radius under 2.2) made with street_tree.py, written with their own GLB writer.
PYTHONDONTWRITEBYTECODE=1 parts/terreiro_do_trigo/run.sh "$PWD/parts/trees_lamps/preview_trigo.py"   -> cache/trigo-young.glb"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; T_ = H.parent / 'terreiro_do_trigo'; sys.path[:0] = [str(T_), str(H)]
import kit, street_tree as ST
kit.MATS['kit_leaves'] = ((1, 1, 1), .85, ST.LEAF, None, 1, 'both', .42)
near, far, n = kit.Model(), kit.Model(), 0
for i, (x, y, z, h, r) in enumerate(json.loads((T_ / 'data/trees.json').read_text())):
    if r >= 2.2: continue
    for is_far, m in ((False, near), (True, far)):
        for mat, T, UV, C, N in ST.tree(x, y, z, h, r, seed=i, far=is_far): m.tris('plain' if mat == 'bark' else 'kit_leaves', T, C, UV, N)
    n += 1
(H / 'cache').mkdir(exist_ok=True); kit.write(H / 'cache/trigo-young.glb', {'kit_young': near}); print(n, 'young trees')
