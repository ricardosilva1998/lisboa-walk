# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One piece from its fine shape to a light mesh with a picture sheet, by the tools of the Pombal figures: python3 parts/monument/one.py blender -b --factory-startup -P parts/memorial/sculpt.py -- body giants top -> cache/<piece>.npz"""
import importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('pombal_sculpt', HERE.parent / 'pombal/sculpt.py'); S = importlib.util.module_from_spec(_s); _s.loader.exec_module(S); sys.path.insert(0, str(HERE))
# piece: (module, function, fine cell in metres, triangles, sheet)
S.FROM = dict(top=('patria', 'top', .012, 20000, 2048), giants=('giants', 'giants', .010, 12000, 2048), body=('body', 'body', .010, 8800, 2048)); S.K.HERE = HERE; S.K.PIECES = {k: v[2:] for k, v in S.FROM.items()}; one = S.K.fields
def fields(name, h):
    """The body's sheet also holds one pair of shields, model.DOWN too low; build.py sets it up four times."""
    sys.modules.pop('body', None); sys.path[:] = [str(HERE)] + [x for x in sys.path if x != str(HERE)]      # parts/statues has a body.py too: ours for the body, theirs for the figures (people.py puts its folder in front)
    BODY[:] = [1] if name == 'body' else []
    if name != 'body': return one(name, h)
    import body, model, numpy as np
    LIGHT.append(S.largest(*map(np.asarray, body.body(h, True).mesh()))); v, f = S.largest(*map(np.asarray, body.crest(h).mesh())); return one(name, h) + [(v - (0, 0, model.DOWN), f)]
S.K.fields = fields; LIGHT, _obj, _unwrap = [], S.K.obj, S.K.unwrap
def obj(name, v, f): return _obj(name, *(LIGHT.pop() if name == 'lo' and LIGHT else (v, f)))      # the body's thin mesh comes from the shape without letters
def unwrap(lo, smooth, angle): sharp = bool(BODY); r = _unwrap(lo, 0 if sharp else smooth, angle); sharp and lo.data.set_sharp_from_angle(angle=.6109); return r      # 35 degrees, as build.py
def closer(lo):
    """Called for a piece unwrapped without smoothing, the body (smoothing squeezed its large flat faces to 20 mm a pixel): the faces with letters get twice the pixels."""
    import bpy, numpy as np; S.K.done(); m = lo.data; v, f = S.K.corners(m); uv = S.K.getuv(m); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.abs(n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)); c = v[f].mean(1); x, y, z = np.abs(c[:, 0]), np.abs(c[:, 1]), c[:, 2]
    a = (n[:, 0] > .9) & (x > 1.40) & (x < 1.48) & (y < .42) & (z > 3.3) & (z < 4.5); b = (n[:, 1] > .9) & (y > .93) & (z > 4.7); S.K.say('letters', int(a.sum()), int(b.sum()), 'triangles'); assert a.any() and b.any(); uv[a | b] *= 2; m.uv_layers[0].uv.foreach_set('vector', uv.astype('f4').ravel()); S.K.edit(); bpy.ops.uv.select_all(action='SELECT')
S.K.obj, S.K.unwrap, S.K.closer, BODY = obj, unwrap, closer, []
if __name__ == '__main__': (HERE / 'cache').mkdir(exist_ok=True); [S.K.run(n) for n in sys.argv[sys.argv.index('--') + 1:]]
