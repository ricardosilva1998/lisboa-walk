# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The place from 100 m up and more -> above.glb (far/NOTES.md: at most 1 MB, 25,000 triangles). Put together from the light files; rows get roofs over the whole house and windows as dark fields.   ./run.sh above.py, last"""
import json, math, struct
import numpy as np, shapely
from shapely import Polygon
import blocks
from floors import A, D, E, FAR, ME, U, flat, world
from kit import Model, lathe, write
TYPE = {5126: ('<f4', 1), 5121: ('u1', 255), 5123: ('<u2', 65535), 5125: ('<u4', 1), 5120: ('i1', 127), 5122: ('<i2', 32767)}
def read(f):
    """Triangles (n, 3, 3) in project metres and linear colours (n, 3, 3) of a glb."""
    b = f.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); B = 28 + n; T, C = [], []; assert 'KHR_draco_mesh_compression' not in j.get('extensionsRequired', []) and 'EXT_meshopt_compression' not in j.get('extensionsRequired', []), f
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t, k = TYPE[a['componentType']]; m = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; w = np.dtype(t).itemsize * m; s = v.get('byteStride', w); o = B + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        q = np.lib.stride_tricks.as_strided(np.frombuffer(b, 'u1', s * (a['count'] - 1) + w, o), (a['count'], w), (s, 1)).copy().view(t).reshape(a['count'], m); return q / k if a.get('normalized') else q
    def walk(i, M):
        q = j['nodes'][i]; L = np.array(q['matrix'], float).reshape(4, 4).T if 'matrix' in q else np.eye(4)
        if 'matrix' not in q:
            x, y, z, w = q.get('rotation', (0, 0, 0, 1)); L[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * q.get('scale', (1, 1, 1)); L[:3, 3] = q.get('translation', (0, 0, 0))
        M = M @ L
        for p in j['meshes'][q['mesh']]['primitives'] if 'mesh' in q else ():
            k = acc(p['indices']).ravel().astype(int); v = acc(p['attributes']['POSITION']).astype(float) @ M[:3, :3].T + M[:3, 3]; c = np.array(j['materials'][p['material']].get('pbrMetallicRoughness', {}).get('baseColorFactor', (1, 1, 1, 1))[:3]) * (acc(p['attributes']['COLOR_0'])[:, :3] if 'COLOR_0' in p['attributes'] else np.ones((len(v), 3))); T.append(np.c_[v[:, 0], -v[:, 2], v[:, 1]][k].reshape(-1, 3, 3)); C.append(c[k].reshape(-1, 3, 3))
        for c in q.get('children', ()): walk(c, M)
    for i in j['scenes'][0]['nodes']: walk(i, np.eye(4))
    return np.concatenate(T), np.concatenate(C)
if __name__ == '__main__':
    m = Model(True); T, C = read(ME / 'floor.glb'); up = np.abs(flat(T)[0][:, 2]) > .3 * np.linalg.norm(flat(T)[0], axis=1); m.tris('plain', T[up], C[up]); F = np.load(ME / 'cache/floors.npz')
    for f in ('station_far.glb', 'blocks_far.glb', '../museu_militar/museum_far.glb'): m.tris('plain', *read(ME / f))
    T, C = read(ME / 'sides_far.glb'); m.tris('plain', T, C); mid = A + D * E / 2; k = (T[..., :2] - mid) @ D; M = T.copy(); M[..., :2] -= 2 * k[..., None] * D; m.tris('plain', M[:, ::-1], C[:, ::-1])
    rings = {h['id']: Polygon(h['ring']).buffer(0) for h in blocks.CITY}; R = np.random.default_rng(8)
    for i, row in blocks.FRONTS.items():
        p = shapely.geometry.polygon.orient(blocks.big(rings[i].simplify(.6))); e = min(h['top'] for h in row); blocks.hip(m, p, e, e + 2.6)
        for h in row:
            a, b = np.array(h['a']), np.array(h['b']); L = math.dist(a, b); d = (b - a) / L; o = np.array((d[1], -d[0])); P = lambda s, z, k=0.: (*(a + d * s + o * k), z); z0 = min(h['z']) - 1; c = h.get('plaster'); c = [(int(c[q:q + 2], 16) / 255) ** 2.2 for q in (0, 2, 4)] if isinstance(c, str) and len(c) == 6 else (.55, .50, .42); m.quad('plain', P(0, z0), P(L, z0), P(L, h['top']), P(0, h['top']), c); n = max(1, round((h['top'] - max(h['z'])) / 3.3)); g = (h['top'] - max(h['z'])) / n; w = max(1, round(L / h.get('pitch', 3.1)))
            if L > 5: [m.quad('plain', *(P(L * (s + .5) / w + u, max(h['z']) + g * (r + v), .1) for u, v in ((-.5, .2), (.5, .2), (.5, .8), (-.5, .8))), (.03, .035, .04)) for r in range(n) for s in range(w)]
    for t in json.loads((ME / 'data/trees_placed.json').read_text()): H, W = dict(pine=(5.6, 7), broad=(12, 8.7), young=(5.2, 3.2))[t['kind'][:-1]]; lathe(m, 'plain', [(0, H * t['high'] * .3), (W * t['wide'] / 2, H * t['high'] * .62), (0, H * t['high'])], (t['x'], t['y'], t['z']), 5, np.array((.085, .125, .035)) * R.uniform(.8, 1.15))
    for l in m.p.values():
        for i, (T, *r) in enumerate(l): big = (np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1) > .9) & (np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1.1); l[i] = (T[big], *(q[big] for q in r))
    write(ME / 'above.glb', {'santa_apolonia far': m}, pictures=False, prefix='above_'); s = (ME / 'above.glb').stat().st_size; print(m.count(), 'triangles', round(s / 1e6, 2), 'MB'); assert m.count() <= 25000 and s <= 1e6, 'too heavy'
