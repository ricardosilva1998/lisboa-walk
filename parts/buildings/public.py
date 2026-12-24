# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""part_public.glb: part.glb without the real names (objects brand_<shop>), for the online version. build.py calls make() after every export; the work is done by the scripts of east and south (imported, not changed)."""
import importlib.util, json, pathlib, re, struct, sys
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent
def load(name, f): s = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def hide(f):
    """Takes public_ objects (CAFÉ on the arch, where the full file has the real name) out of the scene of the full file."""
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); names = [x.get('name', '') for x in j['nodes']]; assert any(x.startswith('public_') for x in names), 'no public_ object'
    for s in j['scenes']: s['nodes'] = [i for i in s['nodes'] if not names[i].startswith('public_')]
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); rest = b[20 + n:]; f.write_bytes(struct.pack('<III', 0x46546C67, 2, 20 + len(t) + len(rest)) + struct.pack('<II', len(t), 0x4E4F534A) + t + rest)
def make(folder=HERE):
    south = load('south_public', HERE.parent / 'south/public.py'); south.NAMES = re.compile('brand|metropole|luso', re.I); dst = folder / 'part_public.glb'      # nicola_... stays in the names of our own objects: nobody sees those
    south.public(folder / 'part.glb', dst); south.prune(dst); hide(folder / 'part.glb'); return dst
if __name__ == '__main__': make(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
