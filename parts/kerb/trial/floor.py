# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Road edges of a finished floor from above, to draw kerb lines by: uv run -q --with numpy --with "shapely>=2.1" --with pillow python parts/kerb/trial/floor.py <place> <road regex> <out.png>   x right, y up, 10 px a metre is printed"""
import json, re, struct, sys
import numpy as np, shapely
from PIL import Image, ImageDraw
def floor(place):
    b = open(f'parts/{place}/floor.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; T = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; s = np.dtype(T).itemsize * c; st = v.get('byteStride', s); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        r = np.ndarray((a['count'], c), T, B, o, (st, np.dtype(T).itemsize)).astype(float); return r / np.iinfo(np.dtype(T)).max if a.get('normalized') else r
    out = {}; up = {c: i for i, q in enumerate(j['nodes']) for c in q.get('children', [])}
    def world(i):
        q = j['nodes'][i]; m = np.array(q['matrix']).reshape(4, 4).T if 'matrix' in q else np.eye(4)
        if 'matrix' not in q:
            x, y, z, w = q.get('rotation', [0, 0, 0, 1]); m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(q.get('scale', [1, 1, 1])); m[:3, 3] = q.get('translation', [0, 0, 0])
        return world(up[i]) @ m if i in up else m
    for i, q in enumerate(j['nodes']):
        if 'mesh' not in q: continue
        m = world(i)
        for p in j['meshes'][q['mesh']]['primitives']:
            P = acc(p['attributes']['POSITION']) @ m[:3, :3].T + m[:3, 3]; P = np.c_[P[:, 0], -P[:, 2], P[:, 1]]; out.setdefault(j['materials'][p['material']]['name'], []).append(P[acc(p['indices']).astype(int).reshape(-1, 3)])
    return {k: np.concatenate(v) for k, v in out.items()}
if __name__ == '__main__':
    place, road, png = sys.argv[1:4]; F = floor(place); A = np.concatenate(list(F.values())); lo, hi = A[..., :2].min((0, 1)), A[..., :2].max((0, 1)); k = 1500 / max(hi - lo); im = Image.new('RGB', tuple(int(v) for v in (hi - lo) * k + 1), 'black'); d = ImageDraw.Draw(im)
    for name, T in F.items():
        c = (90, 90, 95) if re.search(road, name) else (200, 190, 165); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[n[:, 2] > .7 * np.linalg.norm(n, axis=1)]
        for t in T: d.polygon([tuple(((q[0] - lo[0]) * k, (hi[1] - q[1]) * k)) for q in t], fill=c)
    im.save(png); print(lo, hi, 'px a metre', k)
