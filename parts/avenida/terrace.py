# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Marques monument for walking: its terrace and steps as floor triangles, everything a body bumps into as walls. Read from marques.glb, so it follows the model.
floor(): [[[x, y, z] * 3], ...] in project metres; walls(): polygons in project (x, y)"""
import json, pathlib, struct
import numpy as np, shapely
from shapely import unary_union
FILE = pathlib.Path(__file__).resolve().parent / 'marques.glb'; Z = 46.                 # the terrace

def turned(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.get('rotation', (0, 0, 0, 1)); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get('scale', (1, 1, 1))); M[:3, 3] = n.get('translation', (0, 0, 0)); return M
def triangles():
    """{name of the piece: (n, 3, 3) in x, y, z}"""
    b = FILE.read_bytes(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + k]); raw = b[28 + k:]; out = {}
    def read(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; w = {'SCALAR': 1, 'VEC3': 3}[a['type']]; assert v.get('byteStride', 0) in (0, 4 * w)
        return np.frombuffer(raw, t, a['count'] * w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w)
    def walk(i, M):
        n = j['nodes'][i]; M = M @ turned(n)
        for p in j['meshes'][n['mesh']]['primitives'] if 'mesh' in n else []:
            q = read(p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3]; out.setdefault(n['name'], []).append(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)[read(p['indices']).ravel()].reshape(-1, 3, 3))
        for c in n.get('children', []): walk(c, M)
    for i in j['scenes'][0]['nodes']: walk(i, np.eye(4))
    return {n: np.concatenate(v) for n, v in out.items()}
def up(t): n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); return n[:, 2] > .95 * np.linalg.norm(n, axis=1).clip(1e-9)
def floor(T): t = T['mar_terrace']; return t[up(t) & (t[..., 2].max(1) < Z + .02)]       # not the coping under the railing, 7 cm up
def walls(T):
    keep = []
    for n, t in T.items():
        if n in ('mar_terrace', 'mar_runs'): continue
        t = t[(t[..., 2].max(1) > Z + .3) & (t[..., 2].min(1) < Z + 1.7)]                  # what stands in the way of a body
        q = shapely.polygons(t[..., :2]); keep.append(unary_union(q[shapely.is_valid(q) & (shapely.area(q) > 1e-6)].tolist() + [shapely.LineString([a, b]) for a, b in zip(t[:, 0, :2], t[:, 1, :2])]).buffer(.08))
    return [shapely.Polygon(g.exterior).simplify(.08) for g in shapely.get_parts(unary_union(keep).buffer(.12).buffer(-.12))]

if __name__ == '__main__':
    T = triangles(); f, w = floor(T), walls(T); print('floor triangles', len(f), 'heights', np.unique(f[..., 2].round(2)), 'm2', round(float(shapely.area(shapely.polygons(f[..., :2])).sum())), 'obstacles', [(round(g.area, 1), len(g.exterior.coords)) for g in w])
