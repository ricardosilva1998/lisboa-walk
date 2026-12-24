# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""walk.json's posts for parts/props/sapateiros_details.glb without a build (build.py's things(), same rule). Run after Props changes that file; --write saves."""
import json, struct, sys, pathlib, numpy as np
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import street as S
CT = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; NORM = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}
b = (H.parent / 'props/sapateiros_details.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; dt = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or dt.itemsize * 3
    r = np.stack([np.ndarray((a['count'],), dt, B, o + c * dt.itemsize, (st,)) for c in range(3)], -1).astype(float); return r / NORM[a['componentType']] if a.get('normalized') else r
def mat(q):
    if 'matrix' in q: return np.array(q['matrix']).reshape(4, 4).T
    x, y, z, w = q.get('rotation', (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); M = np.eye(4); M[:3, :3] = R * q.get('scale', (1, 1, 1)); M[:3, 3] = q.get('translation', (0, 0, 0)); return M
X = lambda y: S.wx(y) + (.26 if y >= -125.2 else .20); Y = lambda y: S.ex(y) - .20; cells = {}
def go(i, M):
    q = J['nodes'][i]; M = M @ mat(q)
    if 'mesh' in q:
        for p in J['meshes'][q['mesh']]['primitives']:
            v = acc(p['attributes']['POSITION']); v = (np.c_[v, np.ones(len(v))] @ M.T)[:, :3]
            for x, y, z in np.c_[v[:, 0], -v[:, 2], v[:, 1]]:
                if .25 < z - S.road(y) < 1.5 and X(y) < x < Y(y): cells.setdefault((x // .3, y // .3), []).append((x, y))
    for c in q.get('children', []): go(c, M)
for i in J['scenes'][J.get('scene', 0)]['nodes']: go(i, np.eye(4))
new = [dict(x=round(float(np.mean([p[0] for p in c])), 2), y=round(float(np.mean([p[1] for p in c])), 2), r=.16, z0=-2, z1=round(S.pave(c[0][1]) + 1.2, 2)) for c in cells.values() if len(c) > 3]
f = H / 'walk.json'; W = json.loads(f.read_text()); keep = [p for p in W['posts'] if p['r'] != .16]; old = [p for p in W['posts'] if p['r'] == .16]; far = lambda a, b: min((np.hypot(a['x'] - q['x'], a['y'] - q['y']) for q in b), default=9)
print('posts old', len(old), 'new', len(new)); print('gone', [(p['x'], p['y']) for p in old if far(p, new) > .1]); print('added', [(p['x'], p['y']) for p in new if far(p, old) > .1])
if '--write' in sys.argv: W['posts'] = keep + new; f.write_text(json.dumps(W)); print('written')
