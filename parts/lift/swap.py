# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Puts pictures of tex/ into part.glb without a new build: uv run -q python parts/lift/swap.py plaque_c plaque_n plaque_r"""
import json, pathlib, struct, sys
HERE = pathlib.Path(__file__).resolve().parent; F = HERE/'part.glb'; b = F.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); old = b[28 + n:]; new = bytearray()
of = {im['bufferView']: im['name'] for im in J['images']}; assert set(sys.argv[1:]) <= set(of.values()), 'no such picture'
for i, v in enumerate(J['bufferViews']):
    d = old[v.get('byteOffset', 0):][:v['byteLength']]
    if of.get(i) in sys.argv[1:]: d = (HERE/'tex'/(of[i] + '.webp')).read_bytes(); assert d[8:12] == b'WEBP'
    new += b'\0'*(-len(new) % 16); v['byteOffset'], v['byteLength'] = len(new), len(d); new += d
new += b'\0'*(-len(new) % 4); J['buffers'][0]['byteLength'] = len(new); j = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); j += b' '*(-len(j) % 4)
F.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(new), len(j), 0x4E4F534A) + j + struct.pack('<II', len(new), 0x004E4942) + new); print(F.name, F.stat().st_size)
