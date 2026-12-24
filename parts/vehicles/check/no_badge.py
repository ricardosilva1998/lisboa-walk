# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Wipes the shapes of brand_ meshes that no node shows any more (publish/build.py takes away only the link). python3 no_badge.py in.glb out.glb"""
import json, struct, sys

def wipe(b):
    n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); at = 28 + n; b = bytearray(b)
    used = {x['mesh'] for x in j['nodes'] if 'mesh' in x}
    views = lambda ks: {j['accessors'][a]['bufferView'] for k in ks for p in j['meshes'][k]['primitives'] for a in [*p['attributes'].values(), *([p['indices']] if 'indices' in p else [])] if 'bufferView' in j['accessors'][a]}
    dead = [k for k, m in enumerate(j['meshes']) if m.get('name', '').startswith('brand_') and k not in used]
    gone = views(dead) - views(used)
    for v in (j['bufferViews'][i] for i in gone): o = at + v.get('byteOffset', 0); b[o:o + v['byteLength']] = bytes(v['byteLength'])
    return bytes(b), len(dead), len(gone), len(views(dead) & views(used))

if __name__ == '__main__':
    out, *n = wipe(open(sys.argv[1], 'rb').read()); open(sys.argv[2], 'wb').write(out); print('meshes, pieces wiped, pieces shared with visible ones:', *n)
