# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After the builds: makes the hand-built houses' GLBs lighter and ready for the release, in place.   python3 slim.py [names]
Drops the second UV (it is for baked light, a place in the shared walk has none), puts brand_ first in every logo's name (publish/build.py takes those out), and has pack.mjs write <name>_public.glb (publish/build.py takes that one). Running it twice changes nothing."""
import json, pathlib, re, struct, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; NAMES = 'eden foz avenida backs boulevard condes pavers obelisk station north east largo'.split()
def read(f): b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def write(f, J, B):
    """Only what is still used, in a new order."""
    def used():
        for m in J.get('meshes', []):
            for p in m['primitives']: yield from (*p['attributes'].values(), p['indices'])
    keep = sorted(set(used())); to = {a: i for i, a in enumerate(keep)}; J['accessors'] = [J['accessors'][a] for a in keep]
    for m in J['meshes']:
        for p in m['primitives']: p['attributes'] = {k: to[v] for k, v in p['attributes'].items()}; p['indices'] = to[p['indices']]
    views, out, new = {}, bytearray(), []
    for o in (*J['accessors'], *J.get('images', [])):
        v = o['bufferView']
        if v not in views: q = dict(J['bufferViews'][v]); a = q.get('byteOffset', 0); out.extend(b'\0' * (-len(out) % 4)); q['byteOffset'] = len(out); out.extend(B[a:a + q['byteLength']]); views[v] = len(new); new.append(q)
        o['bufferView'] = views[v]
    out.extend(b'\0' * (-len(out) % 4)); J['bufferViews'] = new; J['buffers'] = [dict(byteLength=len(out))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    t = f.with_suffix('.part'); t.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(out), len(j), 0x4E4F534A) + j + struct.pack('<II', len(out), 0x004E4942) + out); t.replace(f)
def slim(f, uv):
    J, B = read(f); assert not J.get('animations') and not J.get('skins')
    if uv:
        for m in J['meshes']: [p['attributes'].pop('TEXCOORD_1', None) for p in m['primitives']]
    for o in (*J['nodes'], *J['meshes']):
        if (k := re.match(r'\w+?_(brand_\w+)$', o.get('name', ''))) and not o['name'].startswith('brand_'): o['name'] = k[1]
    write(f, J, B); return J
def release(f):
    """<name>_public.glb, the file visitors get: without logos, packed."""
    subprocess.run(['node', str(H / 'pack.mjs'), f.stem], check=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or NAMES:
        for f in (H / f'{n}.glb', H / f'{n}_far.glb'):
            a = f.stat().st_size; J = slim(f, n != 'station'); bad = [x['name'] for x in J['nodes'] if 'brand' in x['name'] and not x['name'].startswith('brand_')]; assert not bad, bad; print(f.name, round(a / 1e6, 2), '->', round(f.stat().st_size / 1e6, 2), 'MB', [x['name'] for x in J['nodes'] if 'brand' in x['name']]); release(f)
