# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version for views from far: memorial_far.glb, one mesh with colours on the corners, about 1,600 triangles. After paint.py: python3 parts/monument/one.py uv run -q --python 3.13 --with fast-simplification --with pillow --with shapely python parts/memorial/far.py"""
import importlib.util, json, pathlib, struct, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; _s = importlib.util.spec_from_file_location('pombal_far', HERE.parent / 'pombal/far.py'); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q)
import fast_simplification as fs
sys.modules.pop('model', None); sys.path.insert(0, str(HERE)); import model as M, body; sys.path[:] = [str(HERE)] + [x for x in sys.path if x != str(HERE)]; import patria, giants      # now, by our path: parts/statues has a body.py and a patria.py too
Q.HERE = HERE; Q.FROM = dict(top=('patria', 'top'), giants=('giants', 'giants'), body=('body', 'body')); KEEP = dict(top=700, giants=400); V, N, C, T = [], [], [], []
def add(p, f, c):
    p = M.world(p); q = p[f]; e = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n = np.zeros_like(p); [np.add.at(n, f[:, i], e) for i in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; T.append(f + sum(map(len, V))); V.append(p); N.append(n); C.append(np.broadcast_to(c, p.shape))
for k, n in KEEP.items():
    if (HERE / f'cache/{k}.npz').exists(): p, f, c = Q.light(k, n); print(k, len(f)); add(p, f, c)
    else: print('MISSING', k)
def flat(v, f, c):
    """Flat faces: every triangle its own corners; empty ones go."""
    v = np.asarray(v, float); t = np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)]); q = v[t]; k = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) > 1e-4; q = q[k].reshape(-1, 3); add(q, np.arange(len(q)).reshape(-1, 3), c); print('flat', len(q) // 3)
def prism(rings):
    """Rings of equal length (counter-clockwise from above, x, y) at heights z, closed on top."""
    m = len(rings[0][0]); v = [(x, y, z) for r, z in rings for x, y in r]; n = len(rings) - 1; return v, [[i * m + k, i * m + (k + 1) % m, i * m + m + (k + 1) % m, i * m + m + k] for i in range(n) for k in range(m)] + [[n * m + k for k in range(m)]]
box = lambda x0, x1, y0, y1, z0, z1: prism([([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z) for z in (z0, z1)]); LIOZ = (.60, .55, .46)
flat(*body.steps(arc=3, n=1, q=0).mesh(), LIOZ)
# the stone body by its measures in body.py: thinned like the figures it falls into wedges
die = lambda a, b, y: [(a, -y), (b, -y * .5), (b, y * .5), (a, y), (-a, y), (-b, y * .5), (-b, -y * .5), (-a, -y)]
for q in (prism([(die(1.23, 1.66, .84), 1.8), (die(1.18, 1.49, .80), 2.7), (die(1.17, 1.42, .79), 4.0), (die(1.32, 1.52, .93), 4.35), (die(1.32, 1.52, .93), 4.69)]), box(-1.40, 1.40, -.97, .97, 4.68, 5.23), box(-1.92, 1.92, -.96, .96, .6, 1.88), box(-2.57, 2.57, -.88, .88, .6, 1.385)): flat(*q, LIOZ)
for s in (1, -1): w = np.arange(8) * np.pi / 4; flat(*prism([([(s * 1.94 + .46 * r * np.cos(a), .72 * r * np.sin(a)) for a in w], z) for r, z in ((1, 1.39), (.85, 1.62), (.4, 1.80))]), (.025, .040, .033))      # bronze palms
for i in range(4):      # shields
    a = (i + .5) * np.pi / 2; v, f = box(body.HANG - .22, body.HANG - .04, -.68, .68, .30, 1.06); v = np.array(v); flat(np.column_stack([v[:, 0] * np.cos(a) - v[:, 1] * np.sin(a), v[:, 0] * np.sin(a) + v[:, 1] * np.cos(a), v[:, 2]]), f, LIOZ)
p, n, c, t = np.concatenate(V), np.concatenate(N), np.concatenate(C), np.concatenate(T); y = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]]).astype('<f4'); p, n = y(p), y(n); B = [p.tobytes(), n.tobytes(), (np.clip(np.column_stack([c, np.ones(len(c))]), 0, 1) * 65535).round().astype('<u2').tobytes(), t.astype('<u4').tobytes()]; o = np.cumsum([0] + [len(b) for b in B]); A = lambda i, ct, k, ty, **kw: dict(bufferView=i, componentType=ct, count=k, type=ty, **kw)
J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='memorial_far', mesh=0)], meshes=[dict(name='memorial_far', primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=2), indices=3, material=0)])], materials=[dict(name='memorial_far', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.85))],
    accessors=[A(0, 5126, len(p), 'VEC3', min=p.min(0).tolist(), max=p.max(0).tolist()), A(1, 5126, len(p), 'VEC3'), A(2, 5123, len(p), 'VEC4', normalized=True), A(3, 5125, t.size, 'SCALAR')], bufferViews=[dict(buffer=0, byteOffset=int(a), byteLength=len(b)) for a, b in zip(o, B)], buffers=[dict(byteLength=int(o[-1]))])
s = json.dumps(J, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); B = b''.join(B); (HERE / 'memorial_far.glb').write_bytes(struct.pack('<3I', 0x46546C67, 2, 28 + len(s) + len(B)) + struct.pack('<2I', len(s), 0x4E4F534A) + s + struct.pack('<2I', len(B), 0x004E4942) + B); print('memorial_far.glb', len(t), 'triangles'); assert len(t) <= 1700, len(t)
