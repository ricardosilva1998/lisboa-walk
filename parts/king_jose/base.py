# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Once: the two CC0 base bodies (assets/, through parts/statues/body.py) as plain arrays, so that figures can be posed without Blender.
python3 tools/slot.py blender -b --factory-startup -P parts/king_jose/base.py -> cache/body_male.npz, cache/body_female.npz"""
import pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'statues')); sys.dont_write_bytecode = True
import body
for sex, name in ((0, 'male'), (1, 'female')):
    bpy.ops.wm.read_factory_settings(use_empty=True); b = body.Body(sex, 2)
    b.md.show_viewport = b.md.show_render = False; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = b.ob.evaluated_get(dg); me = ev.to_mesh(); v = body.co(me); f = body.tris(me); gi = {g.index: b.names.index(g.name) for g in b.ob.vertex_groups if g.name in b.bones}
    W = np.zeros((len(v), len(b.names)), np.float32)
    for vt in me.vertices:
        for g in vt.groups:
            if g.group in gi: W[vt.index, gi[g.group]] = g.weight
    if (W.sum(1) > 0).mean() < .99:      # the evaluated mesh came without groups: take them from the nearest points of the base mesh
        from mathutils.kdtree import KDTree
        t = KDTree(len(b.v0)); [t.insert(p, i) for i, p in enumerate(b.v0)]; t.balance()
        for i, p in enumerate(v): n = t.find_n(p, 3); w = np.array([1 / (d + 1e-4) for _, _, d in n]); W[i] = (b.W[[j for _, j, _ in n]] * (w / w.sum())[:, None]).sum(0)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6)
    B = b.bones; np.savez_compressed(HERE / f'cache/body_{name}.npz', v=v.astype('f4'), f=f, W=W.astype('f2'), names=b.names, head=[B[k][0] for k in b.names], tail=[B[k][1] for k in b.names], parent=[B[k][2] or '' for k in b.names],
        eyec=np.array(b.eyec), nose=b.nose, lips=b.lips, top=b.top, eye0v=b.eyes[0][0], eye0f=b.eyes[0][1], eye1v=b.eyes[1][0], eye1f=b.eyes[1][1]); print('BODY', name, len(v), len(f), 'weights', W.sum(1).min(), flush=True)
