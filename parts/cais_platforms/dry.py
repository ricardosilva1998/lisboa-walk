# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Runs the modules without Blender, in seconds: finds mistakes and counts triangles before a build waits in the queue.
[uv run -q --with numpy] python parts/cais_platforms/dry.py [--far] [module,module]"""
import importlib, math, pathlib, sys, types
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from unittest.mock import MagicMock
class V(tuple):
    def __new__(c, q): return super().__new__(c, q)
bpy, mu = MagicMock(), types.ModuleType('mathutils'); mu.Vector = V; mu.Matrix = MagicMock(); mu.noise = types.SimpleNamespace(noise=lambda v: math.sin(1.7 * v[0]) * math.sin(1.3 * v[1])); sys.modules.update({'bpy': bpy, 'mathutils.geometry': MagicMock(), 'mathutils': mu, 'bmesh': MagicMock()})
a = [q for q in sys.argv[1:] if not q.startswith('--')]
import frame as F
class Dry:
    def __init__(s): s.M, s.n, s.box = {}, {}, {}; s.top = types.SimpleNamespace(objects=[])
    def piece(s, name, *fns, far='plain', **k):
        m = F.Mesh(); [f(m) for f in fns]; bad = set(m.m) - set(F.PICTURES) - set(F.FLAT) - {'clearglass'}; assert not bad, f'{name}: {bad}'
        if not m.f: return None
        v = np.array(m.v, float); assert np.isfinite(v).all(), name; assert max(max(f) for f in m.f) < len(v), name; assert len(m.t) == len(v), (name, len(m.t), len(v)); s.n[name] = [sum(len(f) - 2 for f in m.f), 1]; s.box[name] = v
        if F.FAR: F.simple(m, far)
        return MagicMock()
    def copies(s, name, fn, places, **k): s.piece(name, fn); s.n[name][1] = len(places); assert np.isfinite(np.array([p[:4] for p in places], float)).all(), name
if __name__ == '__main__':
    import build; b = Dry(); F.own(b); names = a[0].split(',') if a else [n for n in build.ALL if (HERE / f'{n}.py').exists()]
    for n in names: m = importlib.import_module(n); m.pieces(b); print(n, 'walls', len(m.WALLS), 'posts', len(m.POSTS))
    b.piece('pf_strip', build.strip); b.piece('pf_feet', F.lay(build.feet)); b.n.pop('pf_feet'); s = sum(x * y for x, y in b.n.values()); print('TRIS', s, {k: v for k, v in sorted(b.n.items(), key=lambda q: -q[1][0] * q[1][1])})
