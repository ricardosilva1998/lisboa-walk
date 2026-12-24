# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights of our floor against the neighbours' floors along each border, metres (ours minus theirs), before near.js bends our edge to them.   uv run -q --with numpy python parts/fanqueiros/seams.py"""
import json, pathlib, struct, sys
import numpy as np
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import lay
KIND = {5121: ('u1', 1), 5123: ('<u2', 2), 5125: ('<u4', 4), 5126: ('<f4', 4), 5120: ('i1', 1), 5122: ('<i2', 2)}
def tris(p, skip=()):
    b = (H.parents[1] / p).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; out = []
    assert 'EXT_meshopt_compression' not in j.get('extensionsUsed', []), p + ' is compressed'
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t, s = KIND[a['componentType']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; st = v.get('byteStride', s * w); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        q = np.ndarray((a['count'], w), t, B, o, (st, s)); q = q.astype(float); return q / {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}[a['componentType']] if a.get('normalized') else q
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
        M = np.eye(4); x, y, z, w = n.get('rotation', [0, 0, 0, 1]); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get('scale', [1, 1, 1])); M[:3, 3] = n.get('translation', [0, 0, 0]); return M
    def go(i, M):
        n = j['nodes'][i]; M = M @ mat(n)
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                P = acc(p['attributes']['POSITION']); P = (np.c_[P, np.ones(len(P))] @ M.T)[:, :3]; F = acc(p['indices']).astype(int).reshape(-1, 3); T = P[F]; out.append(np.stack([T[..., 0], -T[..., 2], T[..., 1]], -1))
        for c in n.get('children', []): go(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: go(r, np.eye(4))
    return np.concatenate(out)
def top(T, x, y):      # highest surface of a floor over a point
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); ok = abs(d) > 1e-9; d = np.where(ok, d, 1)
    u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d; v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d; k = ok & (u >= 0) & (v >= 0) & (u + v <= 1); return (u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2])[k].max() if k.any() else np.nan
ours = tris('parts/fanqueiros/floor.glb')
def line(name, file, pts, n):      # n: small step from our side to theirs
    try: T = tris(file)
    except (OSError, AssertionError) as e: return print(name, 'not readable:', e)
    D = [(p, top(ours, p[0] - n[0], p[1] - n[1]), top(T, p[0] + n[0], p[1] + n[1])) for p in pts]; v = np.array([a - b for _, a, b in D]); ok = ~np.isnan(v); at = lambda k: [tuple(round(float(q), 1) for q in D[i][0]) for i in np.flatnonzero(np.isnan([d[k] for d in D]))]
    if not ok.any(): return print(f'{name:22} no point on both | no floor of ours at', at(1)[:8], '| none of theirs at', at(2)[:8])
    print(f'{name:22} {ok.sum()} of {len(v)} points on both,', f'mean {v[ok].mean():+.3f}, worst {abs(v[ok]).max():.3f} at', [tuple(round(float(q), 1) for q in D[i][0]) for i in np.flatnonzero(ok & (abs(v) > .05))][:8] if ok.any() else '', '| no floor of ours at', at(1)[:8], '| none of theirs at', at(2)[:8])
    if '-v' in sys.argv: print('   ', [(round(float(p[0]), 1), round(float(a), 2), round(float(b), 2)) for p, a, b in D])
along = lambda a, b, k: [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(.02, .98, k)]
line('Figueira', 'parts/figueira/ground.glb', along((174.7, lay.NORTH), (185, lay.NORTH), 25), (0, .06))
line('Cebolas', 'parts/cebolas/floor.glb', along(lay.END[0], lay.END[1], 20) + along(lay.END[1], (183, -649.27), 12), (-.02, -.08))
for m in lay.MOUTHS:
    if m[1] == 'E': line('Madalena ' + m[0], 'parts/madalena/floor.glb', along((m[4], m[2]), (m[4], m[3]), 15), (.06, 0))
