# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Posed people from the dumped CC0 bodies (base.py), without Blender: the posing functions of parts/statues/body.py on plain arrays.
p = person('male', scale, hip centre in metres, ...) -> [(vertices, triangles)] of skin and eyes in the monument's frame."""
import importlib.util, pathlib, sys, types
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent
def _load(name, path): s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
sdf = _load('statue_sdf', HERE.parent / 'statues/sdf.py'); _keep = {k: sys.modules.get(k) for k in ('bpy', 'mathutils', 'sdf')}
for k in ('bpy', 'mathutils'): sys.modules.setdefault(k, types.ModuleType(k))
if not hasattr(sys.modules['mathutils'], 'Matrix'): sys.modules['mathutils'].Matrix = None
sys.modules['sdf'] = sdf; body = _load('statue_body', HERE.parent / 'statues/body.py')      # only its arithmetic is used here
for k, m in _keep.items():
    if m is None: sys.modules.pop(k, None)
    else: sys.modules[k] = m
rot, unit, V = body.rot, sdf.unit, sdf.V

class Person(body.Body):
    def __init__(s, sex):
        d = np.load(HERE / f'cache/body_{sex}.npz'); s.v0, s.f, s.W = d['v'].astype(float), d['f'], d['W'].astype(float); s.names = [str(k) for k in d['names']]
        s.bones = {k: (d['head'][i], d['tail'][i], str(d['parent'][i]) or None) for i, k in enumerate(s.names)}; s.eyec = list(d['eyec']); s.eye = np.mean(s.eyec, 0); s.nose, s.lips, s.top = d['nose'], d['lips'], float(d['top']); s.eyes = [(d['eye0v'], d['eye0f']), (d['eye1v'], d['eye1f'])]; s.reset()
    def has(s, part): return s.W[:, [i for i, k in enumerate(s.names) if k in ('chest', 'spine', 'clavL', 'clavR', 'scapL', 'scapR')]].sum(1) > .5      # only the chest is ever asked for
    def skin(s):
        v = np.zeros_like(s.v)
        for i, k in enumerate(s.names):
            w = s.W[:, i]; m = w > 1e-4
            if m.any(): h = s.bones[k][0]; v[m] += w[m, None] * (s.head_of(k) + (s.v[m] - h) @ s.rot_of(k).T)
        return [(v, s.f)] + [(s.to('head', e), f) for e, f in s.eyes]
    def leg(s, d, ankle, pole, toe, turn=.6):
        """Ankle of side d to a target with the knee towards pole; toe = direction of the foot. A leg too short for its target is lengthened."""
        t = body.SIDE[d]; B = s.bones; h = s.head_of('thigh' + t); a = np.asarray(ankle, float); l1, l2 = s.len('thigh' + t), s.len('shin' + t); far = np.linalg.norm(a - h) / ((l1 + l2) * .985)
        if far > 1: s.long['thigh' + t] = s.long['shin' + t] = far; l1 *= far; l2 *= far
        k, a = body.ik(h, a, l1, l2, np.asarray(pole, float)); toe = unit(toe); fr = unit(np.asarray(pole, float)); s.aim('thigh' + t, unit(k - h), V(0, -1, 0), fr, turn); s.aim('shin' + t, unit(a - k), V(0, -1, 0), fr, turn)
        d0 = unit(B['foot' + t][1] - B['foot' + t][0]); up = unit(k - a); s.G['foot' + t] = body.basis(toe, up) @ body.basis(V(0, -1, -.0), V(0, 0, 1)).T; return k, a
_made = {}
def base(sex): p = _made.get(sex) or _made.setdefault(sex, Person(sex)); p.reset(); return p

def person(sex, scale, hip, pelvis, spine, chest, neck, head, arms, legs, face=None, fat=(), grow=1., edit=None):
    """pelvis ... head: (front, up) directions. arms: {side: dict(wrist, pole, hand, palm, curl, thumb, girdle)}, legs: {side: (ankle, pole, toe)}; positions in metres of the monument; side 1 = the figure's left.
    Answers (meshes, the posed Person, to_world)."""
    b = base(sex); hip = np.asarray(hip, float); loc = lambda p: (np.asarray(p, float) - hip) / scale + b.bones['pelvis'][0]
    if face: b.face(**face)
    for f in fat: b.fat(*f)
    if sex == 'female': pass
    if edit: edit(b)
    b.grow(grow)
    for k, fu in zip(('pelvis', 'spine', 'chest', 'neck', 'head'), (pelvis, spine, chest, neck, head)): b.set(k, sdf.frame(np.asarray(fu[0], float), np.asarray(fu[1], float)))
    for d, a in arms.items(): b.arm(d, loc(a['wrist']), **{k: v for k, v in a.items() if k != 'wrist'})
    for d, (an, pole, toe) in legs.items(): b.leg(d, loc(an), pole, toe)
    w = lambda v: (np.asarray(v, float) - b.bones['pelvis'][0]) * scale + hip; return [(w(v), f) for v, f in b.skin()], b, w
