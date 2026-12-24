# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""part_public.glb: part.glb without the brand_ objects (the house lettering), for the online version. Run after build.py: python3 parts/ccb/public.py
Our plants hang under one parent node, so the simple "flat list" removers of other parts do not fit: the node stays, empty and without its name; south's prune() (imported) drops what only it used."""
import importlib.util, json, pathlib, struct, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'east')); sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('south_public', HERE.parent / 'south/public.py'); south = importlib.util.module_from_spec(spec); spec.loader.exec_module(south)

def make():
    j, data = south.read(HERE / 'part.glb'); gone = [n for n in j['nodes'] if n.get('name', '').startswith('brand_')]; assert gone, 'no brand_ object found'
    for n in gone: n.pop('mesh', None); n.pop('name')
    def pick(key, used): used = sorted(used); j[key] = [j[key][i] for i in used]; return {o: k for k, o in enumerate(used)}
    M = pick('meshes', {n['mesh'] for n in j['nodes'] if 'mesh' in n})
    for n in j['nodes']:
        if 'mesh' in n: n['mesh'] = M[n['mesh']]
    P = [p for m in j['meshes'] for p in m['primitives']]; extra = [n['extensions']['EXT_mesh_gpu_instancing']['attributes'] for n in j['nodes'] if 'EXT_mesh_gpu_instancing' in n.get('extensions', {})]
    A = pick('accessors', {a for p in P for a in (p['indices'], *p['attributes'].values())} | {a for x in extra for a in x.values()})
    for p in P: p['indices'] = A[p['indices']]; p['attributes'] = {k: A[a] for k, a in p['attributes'].items()}
    for x in extra: x.update({k: A[a] for k, a in x.items()})
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); f = HERE / 'part_public.glb'
    f.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(data)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(data), 0x004E4942) + data)
    south.prune(f); assert b'"name":"brand_' not in f.read_bytes()

if __name__ == '__main__': make()
