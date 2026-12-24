# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""part_public.glb: part.glb without the brand_ objects, for the online version. build.py runs it after every export; alone: python3 parts/props/public.py
The brand_ objects and their meshes go here; south's prune() (imported, not changed) drops what only they used and fails on a brand name left. No Blender needed."""
import importlib.util, json, pathlib, struct, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('south_public', HERE.parent / 'south/public.py'); south = importlib.util.module_from_spec(spec); spec.loader.exec_module(south)

def make():
    b = (HERE / 'part.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); data = b[28 + n:]
    keep = [i for i, o in enumerate(j['nodes']) if not o.get('name', '').startswith('brand_')]; assert not any('children' in o for o in j['nodes']), 'only a flat list of nodes is handled'
    def pick(key, used):      # keep the used entries and return old number -> new number
        used = sorted(used); j[key] = [j[key][i] for i in used]; return {o: k for k, o in enumerate(used)}
    N = pick('nodes', keep)
    for s in j['scenes']: s['nodes'] = [N[i] for i in s['nodes'] if i in N]
    M = pick('meshes', {o['mesh'] for o in j['nodes'] if 'mesh' in o})
    for o in j['nodes']:
        if 'mesh' in o: o['mesh'] = M[o['mesh']]
    P = [p for m in j['meshes'] for p in m['primitives']]; A = pick('accessors', {a for p in P for a in (p['indices'], *p['attributes'].values())})
    for p in P: p['indices'] = A[p['indices']]; p['attributes'] = {k: A[a] for k, a in p['attributes'].items()}
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); f = HERE / 'part_public.glb'
    f.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(data)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(data), 0x004E4942) + data)
    south.prune(f)

if __name__ == '__main__': make()
