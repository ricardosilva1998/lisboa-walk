# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Puts the four victories into a monument glb as an object of their own, monument_victories, and takes the stand-ins out of monument_figures, without Blender (seconds). A test of the joining: never writes part.glb.
  uv run --with numpy python parts/monument/victory_put.py [new] [in.glb] [out.glb]      (default: part.glb -> cache/part_victories_test.glb)
Reads cache/victory_release/ (mesh and three pictures, a frozen copy); `new` first renews that copy from cache/victory_low.npz and tex/victory*.webp.
A file that was built without stand-ins (VICTORIES.md, "Joining") works too: then nothing is taken out."""
import json, os, pathlib, shutil, struct, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent.parent / 'tools')); import guard
import numpy as np
DIR, NAME, APRON, PICS = HERE / 'cache' / 'victory_release', 'monument_victories', .23, ('victory', 'victory_n', 'victory_orm')      # model heights are above the foot, the glb stands on the paving
DRUM = 9.68 + APRON, 11.99 + APRON      # model.VIC: between ledge and fillet; nothing else is carved there

def freeze():
    DIR.mkdir(exist_ok=True); shutil.copy(HERE / 'cache' / 'victory_low.npz', DIR); [shutil.copy(HERE / 'tex' / f'{n}.webp', DIR) for n in PICS]

def body():
    z = np.load(DIR / 'victory_low.npz'); v, f, uv, n = z['v'].astype('f8'), z['f'].astype(int), z['uv'].reshape(-1, 2).astype('f4'), z['n'].reshape(-1, 3)      # n: the corner normals the pictures were baked with
    _, first, idx = np.unique(np.column_stack([f.ravel(), np.round(uv * 16384).astype(int), np.round(n * 200).astype(int)]), axis=0, return_index=True, return_inverse=True)
    up = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]]).astype('<f4'); return up(v[f.ravel()[first]] + [0, 0, APRON]), up(n[first]), (uv[first] * [1, -1] + [0, 1]).astype('<f4'), idx.ravel().astype('<u2' if len(first) < 65536 else '<u4')

def without_standins(P, I):
    """Triangles of monument_figures that stay: every connected piece but those that lie wholly on the drum."""
    _, w = np.unique(np.round(P, 5), axis=0, return_inverse=True); F = w.ravel()[I]; lab = np.arange(F.max() + 1)
    while True:
        new = lab.copy(); np.minimum.at(new, F.ravel(), np.repeat(lab[F].min(1), 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    y = P[I][..., 1]; piece = lab[F[:, 0]]; lo = np.full(len(lab), np.inf); hi = -lo; np.minimum.at(lo, piece, y.min(1)); np.maximum.at(hi, piece, y.max(1)); return ~((lo > DRUM[0] - .02) & (hi < DRUM[1] + .02))[piece]

def put(src, dst):
    b = src.read_bytes(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + k]); old = b[28 + k:]
    kind = {5126: '<f4', 5123: '<u2', 5125: '<u4'}; blobs = [old[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in j['bufferViews']]      # every view apart, so one can change its length
    def read(i): a = j['accessors'][i]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; assert 'byteStride' not in j['bufferViews'][a['bufferView']]; return np.frombuffer(blobs[a['bufferView']], kind[a['componentType']], a['count'] * w, a.get('byteOffset', 0)).reshape(-1, w)
    def view(data, target=None): j['bufferViews'].append({'buffer': 0, 'byteLength': len(data)} | ({'target': target} if target else {})); blobs.append(data); return len(blobs) - 1
    def acc(a, kind, target): j['accessors'].append({'bufferView': view(a.tobytes(), target), 'componentType': {'f': 5126, 'u': 5123 if a.itemsize == 2 else 5125}[a.dtype.kind], 'count': len(a), 'type': kind} | ({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if kind == 'VEC3' else {})); return len(j['accessors']) - 1
    def tex(name): j['images'].append({'bufferView': view((DIR / f'{name}.webp').read_bytes()), 'mimeType': 'image/webp', 'name': name}); j['textures'].append({'extensions': {'EXT_texture_webp': {'source': len(j['images']) - 1}}, 'sampler': 0}); return {'index': len(j['textures']) - 1}
    for i in [i for i, x in enumerate(j['nodes']) if x.get('name') == NAME]:      # an earlier set of victories: out of the scene, its points and pictures emptied
        m = j['meshes'][j['nodes'][i]['mesh']]; j['scenes'][0]['nodes'].remove(i); j['nodes'][i] = {'name': NAME + '_old'}; m['name'] += '_old'      # shortcut: the empty entries stay listed in the file, unused; pack.sh builds from a file without them
        mat = j['materials'][m['primitives'][0]['material']]; pics = [mat['normalTexture'], mat['occlusionTexture']] + [v for v in mat['pbrMetallicRoughness'].values() if isinstance(v, dict)]
        for v in {j['images'][j['textures'][t['index']]['extensions']['EXT_texture_webp']['source']]['bufferView'] for t in pics}: blobs[v] = b''
        for a in {*m['primitives'][0]['attributes'].values(), m['primitives'][0]['indices']}: blobs[j['accessors'][a]['bufferView']] = b''; j['accessors'][a]['count'] = 0
    gone = 0
    for p in next(m for m in j['meshes'] if m['name'] == 'monument_figures')['primitives']:      # their points stay in the file (0.2 MB); a real build leaves them out
        P, I = read(p['attributes']['POSITION']), read(p['indices']).reshape(-1, 3); keep = without_standins(P, I.astype(int)); a = j['accessors'][p['indices']]; gone += int((~keep).sum()); blobs[a['bufferView']] = I[keep].tobytes(); a['count'] = int(keep.sum()) * 3; assert not a.get('byteOffset') and keep.sum() > 14000
    P, N, U, I = body(); n0 = sum(map(len, blobs)); uv = acc(U, 'VEC2', 34962); orm = tex('victory_orm')
    j['materials'].append({'doubleSided': True, 'name': NAME, 'normalTexture': tex('victory_n'), 'occlusionTexture': orm, 'pbrMetallicRoughness': {'baseColorTexture': tex('victory'), 'metallicFactor': 0, 'metallicRoughnessTexture': orm}})
    j['meshes'].append({'name': NAME, 'primitives': [{'attributes': {'POSITION': acc(P, 'VEC3', 34962), 'NORMAL': acc(N, 'VEC3', 34962), 'TEXCOORD_0': uv, 'TEXCOORD_1': uv}, 'indices': acc(I, 'SCALAR', 34963), 'material': len(j['materials']) - 1}]})      # TEXCOORD_1 = the layer `lightmap`: every seen face has its own place already
    j['nodes'].append({'mesh': len(j['meshes']) - 1, 'name': NAME}); j['scenes'][0]['nodes'].append(len(j['nodes']) - 1); own = sum(map(len, blobs)) - n0; B = bytearray()
    for v, d in zip(j['bufferViews'], blobs): B.extend(b'\0' * (-len(B) % 4)); v['byteOffset'] = len(B); v['byteLength'] = len(d); B.extend(d)
    B.extend(b'\0' * (-len(B) % 4)); j['buffers'][0]['byteLength'] = len(B); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    out = struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)
    tris = sum(j['accessors'][p['indices']]['count'] // 3 for m in j['meshes'] for p in m['primitives']); assert len(I) // 3 <= 28000 and own <= 1.8e6 and tris <= 250000 and len(out) < 20e6, (len(I) // 3, own, tris, len(out))
    new = dst.with_name(dst.name + '.new'); new.write_bytes(out); os.replace(new, dst); print(dst, f'{tris} triangles, {len(out) / 1e6:.2f} MB; victories {len(I) // 3} triangles, {len(P)} points, {own / 1e6:.2f} MB with pictures, from', P.min(0).round(2), 'to', P.max(0).round(2), f'; {gone} stand-in triangles taken out')

if __name__ == '__main__':
    a = sys.argv[1:]
    for x in a:
        if x.startswith('dir='): DIR = HERE / 'cache' / x[4:]      # a trial set, e.g. dir=victory_new (made by victory.py -- ... out=victory_new)
    if 'new' in a: freeze()
    p = [pathlib.Path(x) for x in a if x != 'new' and not x.startswith('dir=')] or [HERE / 'part.glb']; out = p[1] if len(p) > 1 else HERE / 'cache' / 'part_victories_test.glb'
    if out.name == 'part.glb': sys.exit('not onto part.glb: this is a test (VICTORIES.md, "Joining")')
    put(p[0], out)
