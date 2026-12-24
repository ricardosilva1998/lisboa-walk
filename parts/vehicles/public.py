# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""<file>_public.glb beside every file the walk loads: the same without the company signs (objects brand_*) and their pictures; publish/build.py takes it by itself. Run after every new build:
    python3 parts/vehicles/public.py        all files below, only those that changed"""
import json, pathlib, struct
HERE = pathlib.Path(__file__).resolve().parent; FILES = ['tram_walk', 'out/articulado', 'out/train', 'out/ferry', 'out/bus12', 'out/bus18', 'out/train2', 'out/alfa', 'out/intercidades', 'out/regional']
def read(f): b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def keep(J, key, used):
    """Only the used entries of a list; -> old place to new place"""
    used = sorted(used); J[key] = [J[key][i] for i in used]; return {o: n for n, o in enumerate(used)}
def textures(m):      # every texture a material names, also those in extensions
    if isinstance(m, dict): yield from ([m] if 'index' in m else []); yield from (t for v in m.values() for t in textures(v))
    elif isinstance(m, list): yield from (t for v in m for t in textures(v))
def public(src, dst):
    J, data = read(src); at = keep(J, 'nodes', [i for i, o in enumerate(J['nodes']) if not o.get('name', '').startswith('brand_')])
    for o in J['nodes'] + J['scenes']:
        k = 'nodes' if 'nodes' in o else 'children'
        if k in o:
            o[k] = [at[c] for c in o[k] if c in at]
            if not o[k]: del o[k]
    at = keep(J, 'meshes', {o['mesh'] for o in J['nodes'] if 'mesh' in o}); [o.update(mesh=at[o['mesh']]) for o in J['nodes'] if 'mesh' in o]; P = [p for m in J['meshes'] for p in m['primitives']]
    at = keep(J, 'materials', {p['material'] for p in P}); [p.update(material=at[p['material']]) for p in P]
    T = [t for m in J['materials'] for t in textures(m)]; at = keep(J, 'textures', {t['index'] for t in T}); [t.update(index=at[t['index']]) for t in T]
    S = [s for t in J['textures'] for s in (t, *t.get('extensions', {}).values()) if 'source' in s]; at = keep(J, 'images', {s['source'] for s in S}); [s.update(source=at[s['source']]) for s in S]
    at = keep(J, 'accessors', {i for p in P for i in (*p['attributes'].values(), p['indices'])}); [(p.update(indices=at[p['indices']]), p['attributes'].update({k: at[i] for k, i in p['attributes'].items()})) for p in P]
    U = J['images'] + J['accessors']; views = J['bufferViews']; at = keep(J, 'bufferViews', {u['bufferView'] for u in U}); [u.update(bufferView=at[u['bufferView']]) for u in U]; out = b''
    for v in J['bufferViews']: a = v.get('byteOffset', 0); v['byteOffset'] = len(out); out += data[a:a + v['byteLength']]; out += b'\0' * (-len(out) % 4)
    J['buffers'] = [dict(byteLength=len(out))]; t = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4); assert b'brand' not in t.lower(), f'{src.name}: a sign is left'
    new = dst.with_suffix('.tmp'); new.write_bytes(b'glTF' + struct.pack('<II', 2, 28 + len(t) + len(out)) + struct.pack('<I', len(t)) + b'JSON' + t + struct.pack('<I', len(out)) + b'BIN\0' + out); new.replace(dst)
def corners(f): J, _ = read(f); return {o['name']: sum(J['accessors'][p['indices']]['count'] for p in J['meshes'][o['mesh']]['primitives']) for o in J['nodes'] if 'mesh' in o and not o.get('name', '').startswith('brand_')}
if __name__ == '__main__':
    for n in FILES:
        src, dst = HERE / f'{n}.glb', HERE / f'{n}_public.glb'
        if not src.exists(): print(n, 'is not there yet'); continue
        if dst.exists() and dst.stat().st_mtime > max(src.stat().st_mtime, pathlib.Path(__file__).stat().st_mtime): continue
        public(src, dst); assert corners(src) == corners(dst), n; print(n, round(src.stat().st_size / 1e6, 2), '->', round(dst.stat().st_size / 1e6, 2), 'MB')
