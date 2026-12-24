# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Puts the king into part.glb as an object of his own, monument_king, without Blender (seconds). Run after every `build.py ... blend`, which writes part.glb without him.
  uv run --with numpy --with pillow python parts/monument/king_put.py [new] [in.glb] [out.glb]
Reads cache/king_release/ (mesh and three pictures, a frozen copy, so that work on the next king never reaches a release half done); `new` first renews that copy from cache/king.npz and
tex/king*.webp: only after he was looked at. The input must hold no king yet. Writes beside the file, checks, then swaps.
shortcut: part.blend does not get him; join him in build.py when the final king is accepted."""
import json, os, pathlib, shutil, struct, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent.parent / 'tools')]; import guard
import numpy as np
DIR, NAME, APRON = HERE / 'cache' / 'king_release', 'monument_king', .23      # model heights are above the foot, part.glb stands on the paving

def freeze():
    DIR.mkdir(exist_ok=True); shutil.copy(HERE / 'cache' / 'king.npz', DIR)
    for n in ('king', 'king_n', 'king_orm'): shutil.copy(HERE / 'tex' / f'{n}.webp', DIR)

def body(mesh, turn=0, at=(0, 0, APRON)):
    z = np.load(mesh); v, f, uv = z['v'].astype('f8'), z['f'].astype(int), z['uv'].reshape(-1, 2).astype('f4'); c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); v = v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + at
    n = np.zeros_like(v); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, i], c) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    key, first, idx = np.unique(np.column_stack([f.ravel(), np.round(uv * 16384).astype(int)]), axis=0, return_index=True, return_inverse=True); i = f.ravel()[first]
    up = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]]).astype('<f4'); P = up(v[i]); U = (uv[first] * [1, -1] + [0, 1]).astype('<f4')
    return P, up(n[i]), U, idx.ravel().astype('<u2' if len(i) < 65536 else '<u4')

def put(src, dst, name=NAME, pics=('king', 'king_n', 'king_orm'), folder=DIR, **place):
    b = src.read_bytes(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + k]); B = bytearray(b[28 + k:])
    if any(x.get('name') == name for x in j['nodes']): sys.exit(f'{src.name} already has a {name}: start from the file `blend` writes, or from cache/part_without_king.glb')
    def view(data, target=None):
        while len(B) % 4: B.append(0)
        j['bufferViews'].append({'buffer': 0, 'byteOffset': len(B), 'byteLength': len(data)} | ({'target': target} if target else {})); B.extend(data); return len(j['bufferViews']) - 1
    def acc(a, kind, target): j['accessors'].append({'bufferView': view(a.tobytes(), target), 'componentType': {'f': 5126, 'u': 5123 if a.itemsize == 2 else 5125}[a.dtype.kind], 'count': len(a), 'type': kind} | ({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if kind == 'VEC3' else {})); return len(j['accessors']) - 1
    def tex(n): j['images'].append({'bufferView': view((folder / f'{n}.webp').read_bytes()), 'mimeType': 'image/webp', 'name': n}); j['textures'].append({'extensions': {'EXT_texture_webp': {'source': len(j['images']) - 1}}, 'sampler': 0}); return {'index': len(j['textures']) - 1}
    P, N, U, I = body(place.pop('mesh', DIR / 'king.npz'), **place); uv = acc(U, 'VEC2', 34962); orm = tex(pics[2])
    j['materials'].append({'doubleSided': True, 'name': name, 'normalTexture': tex(pics[1]), 'occlusionTexture': orm, 'pbrMetallicRoughness': {'baseColorTexture': tex(pics[0]), 'metallicRoughnessTexture': orm}})
    j['meshes'].append({'name': name, 'primitives': [{'attributes': {'POSITION': acc(P, 'VEC3', 34962), 'NORMAL': acc(N, 'VEC3', 34962), 'TEXCOORD_0': uv, 'TEXCOORD_1': uv}, 'indices': acc(I, 'SCALAR', 34963), 'material': len(j['materials']) - 1}]})
    j['nodes'].append({'mesh': len(j['meshes']) - 1, 'name': name}); j['scenes'][0]['nodes'].append(len(j['nodes']) - 1)
    while len(B) % 4: B.append(0)
    j['buffers'][0]['byteLength'] = len(B); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    out = struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)
    tris = sum(j['accessors'][p['indices']]['count'] // 3 for m in j['meshes'] for p in m['primitives']); assert tris <= 250000 and len(out) < 20e6, (tris, len(out))
    new = dst.with_name(dst.name + '.new'); new.write_bytes(out); os.replace(new, dst); print(dst, f'{tris} triangles, {len(out) / 1e6:.2f} MB; {name}', len(I) // 3, 'triangles, from', P.min(0).round(2), 'to', P.max(0).round(2))

if __name__ == '__main__':
    a = sys.argv[1:]
    if 'new' in a: freeze()
    p = [pathlib.Path(x) for x in a if x != 'new'] or [HERE / 'part.glb']; put(p[0], p[-1])
