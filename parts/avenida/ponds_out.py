# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Takes this part's own rim, water and weirs out of light.glb and ground_0.glb, for the ponds of parts/avenida_water (ponds.glb): bed, fence and bridges stay. Same rule as cleared() in parts/avenida_water/trial.py.
Last step after build.py: python ponds_out.py <folder to write to> [folder to read from]. Only the lists of triangles get shorter, light map and corners stay."""
import json, pathlib, struct, sys
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; OUT = pathlib.Path(sys.argv[1]); FROM = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE
PLAN = shapely.unary_union([shapely.Polygon(p['outline']).buffer(0) for p in json.loads((HERE.parent / 'avenida_water/data/ponds.json').read_text())]); shapely.prepare(PLAN)
O, A = np.array([-192., 480.]), np.array([-.27395921869243206, .9617413095492114]); BRIDGE = (65.9, 68.1); TYPE = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
def matrix(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    x, y, z, w = n.get('rotation', (0, 0, 0, 1)); M = np.eye(4); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get('scale', (1, 1, 1))); M[:3, 3] = n.get('translation', (0, 0, 0)); return M
def cut(name, only):
    b = bytearray((FROM / name).read_bytes()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); body = bytearray(b[28 + n:]); gone = {}
    def view(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; assert 'extensions' not in v and v.get('byteStride') in (None, 12 if k == 3 else None) and not a.get('normalized'), 'give the unpacked file'; return np.frombuffer(body, TYPE[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k), a, v
    def walk(i, M):
        q = j['nodes'][i]; M = M @ matrix(q)
        if 'mesh' in q and only in q.get('name', '') + j['meshes'][q['mesh']]['name']:
            keep = []
            for p in j['meshes'][q['mesh']]['primitives']:
                P = view(p['attributes']['POSITION'])[0] @ M[:3, :3].T + M[:3, 3]; I, a, v = view(p['indices']); I = I.reshape(-1, 3).copy(); m = j['materials'][p['material']]['name'] if 'material' in p else '?'; c = P[I].mean(1)[:, [0, 2]] * [1, -1]; s = (c - O) @ A
                out = np.ones(len(I), bool) if 'rim' in m else np.zeros(len(I), bool) if any(k in m for k in ('soil', 'asphalt', 'sett')) else shapely.contains_xy(PLAN, *c.T) & ~((s > BRIDGE[0]) & (s < BRIDGE[1])); gone[m] = (int(out.sum()), len(I)); I = I[~out]
                if not len(I): continue
                at = v.get('byteOffset', 0) + a.get('byteOffset', 0); raw = I.astype(TYPE[a['componentType']]).tobytes(); body[at:at + len(raw)] = raw; a['count'] = 3 * len(I); a.pop('min', None); a.pop('max', None); keep.append(p)
            j['meshes'][q['mesh']]['primitives'] = keep
        for c in q.get('children', []): walk(c, M)
    for i in j['scenes'][j.get('scene', 0)]['nodes']: walk(i, np.eye(4))
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); (OUT / name).write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(body)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(body), b'BIN\0') + body); print(name, 'gone', sum(g for g, _ in gone.values()), {k: f'{g} of {n}' for k, (g, n) in gone.items() if g}); return gone
if __name__ == '__main__': a, b = cut('light.glb', 'light_0'), cut('ground_0.glb', 'floor_0'); assert b['av_rim'][0] == b['av_rim'][1] and b['av_water'][0] and sum(g for g, _ in a.values()), 'nothing taken out: names or places have changed'
