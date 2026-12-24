# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Surface directions (normals) of a .glb as whole numbers of one byte instead of three floats: a third less to read and to send to the graphics card. Positions stay as they are: near.js and the floors read them.
python3 parts/lift/pack.py parts/lift/part.glb      (build.py does it after every export of the near version; a packed file stays as it is)"""
import json, pathlib, struct, sys

def pack(path):
    import numpy as np
    path = pathlib.Path(path); b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); D = b[28 + n:]; A, V = J['accessors'], J['bufferViews']
    todo = {p['attributes']['NORMAL'] for m in J['meshes'] for p in m['primitives'] if 'NORMAL' in p['attributes']}; todo = {i for i in todo if A[i]['componentType'] == 5126}; data = {}
    if not todo: return
    for i in todo:
        a = A[i]; v = V[a['bufferView']]; assert not v.get('byteStride') and not a.get('byteOffset') and sum(x.get('bufferView') == a['bufferView'] for x in A) == 1, 'the exporter gives every list a view of its own'
        x = np.frombuffer(D, np.float32, a['count'] * 3, v['byteOffset']).reshape(-1, 3); x = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9)
        data[a['bufferView']] = np.c_[np.rint(x * 127), np.zeros(len(x))].astype(np.int8).tobytes(); a.update(componentType=5120, normalized=True); a.pop('min', 0); a.pop('max', 0); v.update(byteStride=4, target=34962)
    out = bytearray()
    for i, v in enumerate(V):
        d = data.get(i) or D[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]; out += bytes(-len(out) % 4); v['byteOffset'], v['byteLength'] = len(out), len(d); out += d
    out += bytes(-len(out) % 4); J['buffers'][0]['byteLength'] = len(out)
    for k in ('extensionsUsed', 'extensionsRequired'): J[k] = sorted({*J.get(k, []), 'KHR_mesh_quantization'})
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(out)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(out), b'BIN\0') + out)

if __name__ == '__main__':
    for f in sys.argv[1:]: pack(f); print(f, round(pathlib.Path(f).stat().st_size / 1e6, 2), 'MB')
