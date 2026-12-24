# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reads the triangles of a GLB in project metres (x east, y north, z up), for measuring only: tris('parts/x/part.glb', box=(x0, y0, x1, y1)) -> [(node name, material name, n x 3 x 3)]"""
import json, pathlib, struct
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
KIND = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def tris(path, box=None, want=None):
    d = (ROOT / path).read_bytes()
    n = struct.unpack('<I', d[12:16])[0]
    j, raw = json.loads(d[20:20 + n]), d[28 + n:]
    def read(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(KIND[a['componentType']]); k = SIZE[a['type']]
        o, step = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride') or t.itemsize * k
        q = np.lib.stride_tricks.as_strided(np.frombuffer(raw, 'u1', offset=o, count=step * (a['count'] - 1) + t.itemsize * k), (a['count'], t.itemsize * k), (step, 1))
        return q.copy().view(t).reshape(a['count'], k)
    out = []
    def walk(i, M):
        q = j['nodes'][i]
        if 'matrix' in q: L = np.array(q['matrix']).reshape(4, 4).T
        else:
            x, y, z, w = q.get('rotation', (0, 0, 0, 1)); L = np.eye(4)
            L[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(q.get('scale', (1, 1, 1)))
            L[:3, 3] = q.get('translation', (0, 0, 0))
        M = M @ L
        if 'mesh' in q and (want is None or want(q.get('name', ''))):
            for p in j['meshes'][q['mesh']]['primitives']:
                v = read(p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3]
                v = np.c_[v[:, 0], -v[:, 2], v[:, 1]]; t = v[read(p['indices']).ravel().astype(int)].reshape(-1, 3, 3) if 'indices' in p else v.reshape(-1, 3, 3)
                if box:
                    lo, hi = t[..., :2].min(1), t[..., :2].max(1); t = t[(hi[:, 0] > box[0]) & (lo[:, 0] < box[2]) & (hi[:, 1] > box[1]) & (lo[:, 1] < box[3])]
                if len(t): out.append((q.get('name', ''), j['materials'][p['material']]['name'] if 'material' in p else '', t))
        for c in q.get('children', []): walk(c, M)
    for i in j['scenes'][j.get('scene', 0)]['nodes']: walk(i, np.eye(4))
    return out

def height(t, p, top=np.inf):
    """Highest triangle under each point of p (n x 2), nan where there is none. t: n x 3 x 3"""
    a, b, c = t[:, 0], t[:, 1], t[:, 2]; det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); ok = np.abs(det) > 1e-9; a, b, c, det = a[ok], b[ok], c[ok], det[ok]; out = []
    for x, y in p:
        u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (y - a[:, 1])) / det; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / det
        h = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); z = a[h, 2] + u[h] * (b[h, 2] - a[h, 2]) + v[h] * (c[h, 2] - a[h, 2]); z = z[z <= top]; out.append(z.max() if len(z) else np.nan)
    return np.array(out)
