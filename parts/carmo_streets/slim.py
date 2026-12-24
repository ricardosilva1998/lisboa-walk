# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Makes the finished glb files smaller without a visible change; every build script calls it after its export, and a second run changes nothing.
uv run -q --with numpy python parts/carmo_streets/slim.py [name ...]      ( without names: all files)
- pictures that several files hold (SHARED) go out; material.extras.shared says which goes where, near.js hands out one copy of tex/<name>.webp
- normals as signed bytes, corner colours as bytes (dark ones as 16 bit); positions and picture places stay as they are, near.js and the walk read those
- meshes and faces nobody can see go out: DROP, and in the shop rooms everything that turns its back to the street or lies face down below eye height
Kept as ordinary glTF (KHR_mesh_quantization), so the page needs no decoder."""
import json, pathlib, struct, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
FILES = 'floor', 'floor_light', 'sample', 'east', 'east2', 'w3', 'west', 'w5'
SHARED = {'stone2_normal', 'plaster_normal', 'stone2_color', 'plaster_color', 'light_color', 'light_normal', 'east_clay', 'paint_color', 'paint_orm', 'gold_color', 'gold_orm', 'grime'}
KEEP = {'floor'}      # the floor brings its own paving pictures
DROP = {'sample_upper'}      # w3.glb carries the whole wall above the arcade
LEND = {'sample_capital_2'}      # only its place stays: near.js puts the capital of w3.glb there, half the triangles
OUT = np.array((.94699, 0, .3213))      # out of the west fronts of W3 and W2, in the axes of the file (x east, y up, z south)
KIND = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}; TOP = {'i1': 127, 'u1': 255, 'u2': 65535}

def slots(m):      # (where the reference stands, name of the slot in three.js)
    p = m.get('pbrMetallicRoughness', {}); q = [(p, 'baseColorTexture', 'map'), (p, 'metallicRoughnessTexture', 'roughnessMap'), (m, 'normalTexture', 'normalMap'), (m, 'occlusionTexture', 'aoMap'), (m, 'emissiveTexture', 'emissiveMap')]
    return [(a, k, n) for a, k, n in q if k in a]
def slim(path):
    path = pathlib.Path(path); d = path.read_bytes(); n = struct.unpack('<I', d[12:16])[0]; j, raw = json.loads(d[20:20 + n]), d[28 + n:]; views = j['bufferViews']; name = path.stem
    def read(i):
        a = j['accessors'][i]; v = views[a['bufferView']]; t = np.dtype(KIND[a['componentType']]); k = SIZE[a['type']]; o, step = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride') or t.itemsize * k
        q = np.lib.stride_tricks.as_strided(np.frombuffer(raw, 'u1', offset=o, count=step * (a['count'] - 1) + t.itemsize * k), (a['count'], t.itemsize * k), (step, 1)).copy().view(t).reshape(a['count'], k); return q / np.float32(TOP[KIND[a['componentType']]]) if a.get('normalized') else q
    blob, nv, na = bytearray(), [], []
    def view(b, **k): blob.extend(b'\0' * (-len(blob) % 4)); nv.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **k)); blob.extend(b); return len(nv) - 1
    def put(q, code, norm=False, target=34962):
        t = np.dtype(KIND[code]); q = np.asarray(q); w = q.shape[1]; a = dict(componentType=code, count=len(q), type={1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[w])
        if norm: s = TOP[KIND[code]]; q = np.clip(np.round(q * s), -s if t.kind == 'i' else 0, s); a['normalized'] = True
        q = q.astype(t); pad = -(w * t.itemsize) % 4 // t.itemsize if target == 34962 else 0
        if target == 34962 and code == 5126 and w == 3: a.update(min=q.min(0).tolist(), max=q.max(0).tolist())
        if pad: q = np.c_[q, np.zeros((len(q), pad), t)]
        a['bufferView'] = view(q.tobytes(), target=target, **({'byteStride': q.shape[1] * t.itemsize} if pad else {})); na.append(a); return len(na) - 1
    # ---------- pictures
    tex, img = j.get('textures', []), j.get('images', []); src = lambda t: tex[t].get('extensions', {}).get('EXT_texture_webp', {}).get('source', tex[t].get('source')); refs = [set() for _ in j.get('materials', [])]
    for i, m in enumerate(j.get('materials', [])):
        q = {k: (a, a[k]) for a, k, _ in slots(m)}
        if 'goods' in m['name'] and {'baseColorTexture', 'emissiveTexture'} <= set(q): q['baseColorTexture'][1]['index'] = q['emissiveTexture'][1]['index']; m['pbrMetallicRoughness']['baseColorFactor'] = [0, 0, 0, 1]      # the same picture once for its colour, once for its see-through ground
        for v in m.get('extras', {}).get('shared', {}).values(): refs[i].add(v['channel'])
        for a, k, slot in slots(m):
            t = a[k]; tr = t.get('extensions', {}).get('KHR_texture_transform', {}); refs[i].add(tr.get('texCoord', t.get('texCoord', 0))); f = img[src(t['index'])]['name']
            if f in SHARED and name not in KEEP: m.setdefault('extras', {}).setdefault('shared', {})[slot] = dict(name=f, channel=tr.get('texCoord', t.get('texCoord', 0)), repeat=tr.get('scale', [1, 1]), offset=tr.get('offset', [0, 0]), **({'scale': t.get('scale', 1)} if slot == 'normalMap' else {})); del a[k]
    used = sorted({a[k]['index'] for m in j.get('materials', []) for a, k, _ in slots(m)}); pics = sorted({src(t) for t in used})
    for m in j.get('materials', []):
        for a, k, _ in slots(m): a[k]['index'] = used.index(a[k]['index'])
    old = [tex[t] for t in used]
    for t in old:
        s = pics.index(t.get('extensions', {}).get('EXT_texture_webp', {}).get('source', t.get('source')))
        if 'EXT_texture_webp' in t.get('extensions', {}): t['extensions']['EXT_texture_webp']['source'] = s
        if 'source' in t: t['source'] = s
    keep = [img[i] for i in pics]
    for q in keep: v = views[q['bufferView']]; q['bufferView'] = view(raw[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
    # ---------- things
    scene = j['scenes'][j.get('scene', 0)]; live = []; gone = {i for i, q in enumerate(j['nodes']) if q.get('name') in DROP}; assert not any(q.get('children') for q in j['nodes']), 'nested nodes are not foreseen'
    for q in j['nodes']: q.get('name') in LEND and q.pop('mesh', None)
    stay = [i for i in scene['nodes'] if i not in gone]; nodes = [j['nodes'][i] for i in stay]; live = sorted({q['mesh'] for q in nodes if 'mesh' in q}); before = sum(j['accessors'][p['indices']]['count'] // 3 for q in j['nodes'] if 'mesh' in q for p in j['meshes'][q['mesh']]['primitives']); after = 0; seen = {}
    for i in live:
        room = any(q.get('mesh') == i and q['name'] in ('w3_rooms', 'sample_rooms') for q in nodes)
        for p in j['meshes'][i]['primitives']:
            A = p['attributes']; ix = read(p['indices']).ravel().astype('u4'); q = refs[p['material']] if 'material' in p else {0}
            for k in [k for k in A if k in ('COLOR_1', 'TANGENT') or k.startswith('TEXCOORD_') and int(k[9:]) not in q]: del A[k]
            V = {k: read(a) for k, a in A.items()}; t = V['POSITION'][ix.reshape(-1, 3)]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); l = np.linalg.norm(c, axis=1); ok = l > 1e-9
            if room: m = c / np.maximum(l, 1e-12)[:, None]; mid = t.mean(1); u = mid[:, 0] * -.3213 + mid[:, 2] * .94699; ok &= (m @ OUT > -.55) & ~((m[:, 1] < -.7) & (mid[:, 1] < np.interp(u, *FOOT) + 1.1))
            ix = ix.reshape(-1, 3)[ok].ravel(); u, ix = np.unique(ix, return_inverse=True); after += len(ix) // 3 * sum(q.get('mesh') == i for q in nodes); key = lambda v, *a: seen.setdefault((v.tobytes(), a), None) or seen.__setitem__((v.tobytes(), a), put(v, *a)) or seen[(v.tobytes(), a)]
            for k, v in V.items():
                v = v[u]
                if k == 'NORMAL': A[k] = key(v, 5120, True)
                elif k == 'COLOR_0': v = v[:, :3] if v.shape[1] == 4 and v[:, 3].min() > .999 else v; A[k] = key(v, 5123 if np.percentile(v[:, :3].max(1), 20) < .12 else 5121, True)
                else: A[k] = key(v, 5126)
            p['indices'] = put(ix.reshape(-1, 1), 5123 if len(u) < 65535 else 5125, False, 34963)
    for q in nodes:
        if 'mesh' in q: q['mesh'] = live.index(q['mesh'])
    scene['nodes'] = list(range(len(nodes))); j.update(nodes=nodes, meshes=[j['meshes'][i] for i in live], accessors=na, bufferViews=nv, buffers=[dict(byteLength=len(blob) + -len(blob) % 4)], scenes=[scene], scene=0)
    for k, v in (('images', keep), ('textures', old)): j.pop(k, None); v and j.__setitem__(k, v)
    ext = {'KHR_mesh_quantization'} | ({'EXT_texture_webp'} if keep else set()) | {e for m in j.get('materials', []) for e in m.get('extensions', {})} | {e for m in j.get('materials', []) for a, k, _ in slots(m) for e in a[k].get('extensions', {})}; j['extensionsUsed'] = sorted(ext); j['extensionsRequired'] = sorted(set(j.get('extensionsRequired', [])) & ext | {'KHR_mesh_quantization'})
    blob.extend(b'\0' * (-len(blob) % 4)); s = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); s += b' ' * (-len(s) % 4); path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(s) + len(blob)) + struct.pack('<I4s', len(s), b'JSON') + s + struct.pack('<I4s', len(blob), b'BIN\0') + blob); print(f'slim {name}: {len(d) / 1e6:.2f} -> {path.stat().st_size / 1e6:.2f} MB, {before} -> {after} triangles'); return after
FOOT = tuple(zip(*((s + 108.55, z) for s, z in json.loads((HERE / 'layout.json').read_text())['rua_do_carmo']['ground'])))      # height of the street along the west fronts, by metres uphill
def public(path):      # <name>_public.glb goes online: publish/build.py refuses files with brand_ objects
    sys.path.insert(0, str(HERE.parent / 'east')); import east_public; path = pathlib.Path(path); b'"name":"brand_' in path.read_bytes() and east_public.public(path, path.with_name(f'{path.stem}_public.glb'))
if __name__ == '__main__': [(slim(HERE / f'{n}.glb'), public(HERE / f'{n}.glb')) for n in sys.argv[1:] or FILES]
