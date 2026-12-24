# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Head of the CC0 human base mesh (assets/README.md) as head.npz for the Virgin on the terrace: v (out, y, z; one unit from chin to crown, middle at 0), f. Only when it must change:
python3 tools/slot.py blender -b --factory-startup -P parts/torre_belem/head.py"""
import pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'statues')]; sys.dont_write_bytecode = True
from body import HEAD, Body, co, tris
b = Body(True, 2); chin = b.lips[2] - .045; low = chin - .035
dg = bpy.context.evaluated_depsgraph_get(); ev = bpy.data.meshes.new_from_object(b.ob.evaluated_get(dg)); v, f = co(ev), tris(ev)
for ev_, ef in b.eyes: f = np.r_[f, ef + len(v)]; v = np.r_[v, ev_]
f = f[(v[f][:, :, 2] > low).all(1) & (np.abs(v[f][:, :, 0]) < .14).all(1)]; used, f = np.unique(f, return_inverse=True); v = v[used]; f = f.reshape(-1, 3)
me = bpy.data.meshes.new('h'); me.from_pydata(v.tolist(), [], f.tolist()); ob = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(ob); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, 4200 / len(f))
bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); v, f = co(me), tris(me)
h = b.top - chin; mid = np.array((0, np.median(v[:, 1]), chin + h / 2)); v = (v - mid) / h; v = np.c_[-v[:, 1], v[:, 0], v[:, 2]]
np.savez_compressed(HERE / 'head.npz', v=v.astype('f4'), f=f.astype('i4')); print('HEAD', len(v), len(f), v.min(0), v.max(0))
