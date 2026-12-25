# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Did a rebuild move anything? python3 parts/props/glb_copies.py before.glb after.glb: per node triangles and copies, largest shift of a copy in metres."""
import json, struct, sys
def read(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; out = {}
    for o in J['nodes']:
        at = o.get('extensions', {}).get('EXT_mesh_gpu_instancing', {}).get('attributes'); P = [(0, 0, 0)]
        if at: a = J['accessors'][at['TRANSLATION']]; v = J['bufferViews'][a['bufferView']]; q = struct.unpack_from(f"<{a['count'] * 3}f", B, v.get('byteOffset', 0) + a.get('byteOffset', 0)); P = list(zip(q[::3], q[1::3], q[2::3]))
        if 'mesh' in o: out[o['name']] = (sum(J['accessors'][p['indices']]['count'] // 3 for p in J['meshes'][o['mesh']]['primitives']), P)
    return out
a, b = read(sys.argv[1]), read(sys.argv[2])
for k in sorted(a.keys() | b.keys()):
    if k not in a or k not in b: print(k, 'only', 'before' if k in a else 'after', (a.get(k) or b.get(k))[0]); continue
    (t0, p0), (t1, p1) = a[k], b[k]; print(k, 'tris', t0, '->', t1, 'copies', len(p0), '->', len(p1), 'shift', round(max((max(abs(x - y) for x, y in zip(m, n)) for m, n in zip(p0, p1)), default=0), 3))
