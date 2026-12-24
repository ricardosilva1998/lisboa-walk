# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One piece from its fine shape to a light mesh with a picture sheet, for eca and bandeira: python3 tools/slot.py blender -b --factory-startup -P parts/eca/tools/sculpt.py -- <part> <piece> -> parts/<part>/cache/<piece>.npz"""
import importlib.util, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.dont_write_bytecode = True; part, piece = sys.argv[sys.argv.index('--') + 1:][:2]; HERE = ROOT / 'parts' / part
_s = importlib.util.spec_from_file_location('pombal_sculpt', ROOT / 'parts/pombal/sculpt.py'); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q); sys.path.insert(0, str(HERE)); sys.modules.pop('model', None); import model
Q.FROM = model.PIECES; Q.K.HERE = HERE; Q.K.PIECES = {k: v[2:5] for k, v in model.PIECES.items()}
sys.path.insert(0, str(ROOT / 'parts/eca/tools')); import zones; plain = Q.K.modify
Q.K.modify = lambda o, kind, **k: zones.thin(o, model.PIECES[piece][3], model.FINE[piece]) if kind == 'DECIMATE' and piece in getattr(model, 'FINE', {}) else plain(o, kind, **k)      # hands and heads keep more triangles
if piece in getattr(model, 'LIGHT', {}):      # light.py has thinned it already
    import numpy as np; other = Q.K.modify
    def modify(o, kind, **k):
        if kind != 'DECIMATE': return other(o, kind, **k)
        z = np.load(HERE / f'cache/light_{piece}.npz'); t = Q.K.obj('light', z['v'], z['f']); o.data = t.data; Q.K.bpy.data.objects.remove(t)
    Q.K.modify = modify
if piece in getattr(model, 'CLOSE', {}):      # [((x, y, z), radius, factor)]: faces get more room on the picture sheet
    import bpy, numpy as np; first = Q.K.unwrap
    def unwrap(lo, smooth, angle):
        first(lo, smooth, angle); m = lo.data; v, f = Q.K.corners(m); uv = Q.K.getuv(m); c = v[f].mean(1)
        for at, r, k in model.CLOSE[piece]: uv[np.linalg.norm(c - np.array(at), axis=1) < r] *= k
        m.uv_layers[0].uv.foreach_set('vector', uv.astype('f4').ravel()); Q.K.pick(lo); Q.K.edit(); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(shape_method='CONCAVE', rotate=True, scale=True, margin_method='FRACTION', margin=.002); Q.K.done()
    Q.K.unwrap = unwrap
if piece in getattr(model, 'FLAT', {}):      # carved stone: unwrapped as it is (the smoothed copy squeezes large flat faces); FLAT[piece]: [(test(centres, normals), factor)] = places with more pixels; the underside goes
    import bpy, numpy as np; done_first = Q.K.unwrap
    def closer(lo):
        Q.K.done(); m = lo.data; v, f = Q.K.corners(m); uv = Q.K.getuv(m); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        for test, k in model.FLAT[piece]:
            q = test(v[f].mean(1), n); assert q.any(); w = v[f[q]]; at = (w.reshape(-1, 3).min(0) + w.reshape(-1, 3).max(0)) / 2; size = np.sqrt(np.abs(np.cross(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0])).sum() / np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum())
            uv[q] = np.stack([(at[0] - w[..., 0]) * np.sign(n[q][:, 1].mean()), w[..., 2] - at[2]], -1) * size * k + 9      # one flat island, seen from its front (+y or -y), away from the rest
        m.uv_layers[0].uv.foreach_set('vector', uv.astype('f4').ravel()); Q.K.pick(lo); Q.K.edit(); bpy.ops.uv.select_all(action='SELECT')
    def unwrap(lo, smooth, angle):
        low = min(q.co.z for q in lo.data.vertices); Q.K.pick(lo); Q.K.edit('DESELECT'); Q.K.done(); [setattr(q, 'select', q.normal.z < -.7 and q.center.z < low + .1) for q in lo.data.polygons]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); Q.K.done(); Q.K.closer = closer; done_first(lo, 0, 45)
    Q.K.unwrap = unwrap
if __name__ == '__main__': Q.K.run(piece)
