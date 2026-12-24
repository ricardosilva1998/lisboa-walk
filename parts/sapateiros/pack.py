# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""pack(file): vertex colours and light map coordinates of a .glb as 16 bit whole numbers instead of floats (plain glTF, no extension): saves 0.7 MB here. Run by build.py after the export; needs numpy only."""
import json, struct, numpy as np
def pack(f):
    d = f.read_bytes(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); B = d[28 + n:]; A, V = j['accessors'], j['bufferViews']; do = {}
    for m in j['meshes']:
        for p in m['primitives']: do.update({p['attributes'][k]: k for k in ('COLOR_0', 'TEXCOORD_1') if k in p['attributes']})
    new = {}
    for i, k in do.items():
        a = A[i]
        if a['componentType'] != 5126: continue
        c = 2 if k == 'TEXCOORD_1' else {'VEC3': 3, 'VEC4': 4}[a['type']]; v = V[a['bufferView']]; assert 'byteStride' not in v and 'byteOffset' not in a and v['byteLength'] == a['count'] * c * 4
        x = np.frombuffer(B, '<f4', a['count'] * c, v.get('byteOffset', 0)).reshape(-1, c); assert x.min() >= -1e-4 and x.max() <= 1.0001, (k, x.min(), x.max()); x = np.c_[x, np.ones(len(x))] if c == 3 else x
        new[a['bufferView']] = np.round(np.clip(x, 0, 1) * 65535).astype('<u2').tobytes(); a.update(componentType=5123, normalized=True, type='VEC2' if c == 2 else 'VEC4'); a.pop('min', 0); a.pop('max', 0)
    out = bytearray()
    for i, v in enumerate(V): b = new.get(i) or B[v.get('byteOffset', 0):][:v['byteLength']]; out += b'\0' * (-len(out) % 4); v.update(byteOffset=len(out), byteLength=len(b)); out += b
    out += b'\0' * (-len(out) % 4); j['buffers'][0]['byteLength'] = len(out); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); f.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(out)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out))
