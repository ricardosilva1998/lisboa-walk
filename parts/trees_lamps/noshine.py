# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Leaf cards without specular: seen at a slant against the sun they turned white (Sao Carlos, Restauradores, Ajuda, 23 December).
Patches the material in every GLB here, geometry untouched; the builders call main() after writing.
  python3 parts/trees_lamps/noshine.py"""
import json, pathlib, re, struct
EXT = 'KHR_materials_specular'

def patch(path):
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); rest = b[20 + n:]
    todo = [m for m in J.get('materials', []) if re.search('leaf|leaves', m.get('name', ''), re.I) and m.get('extensions', {}).get(EXT, {}).get('specularFactor') != 0]
    if not todo: return []
    for m in todo: m.setdefault('extensions', {})[EXT] = dict(specularFactor=0)
    if EXT not in J.setdefault('extensionsUsed', []): J['extensionsUsed'].append(EXT)
    h = json.dumps(J, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    tmp = path.with_suffix('.tmp'); tmp.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 20 + len(h) + len(rest), len(h), 0x4E4F534A) + h + rest)
    c = tmp.read_bytes(); assert c.endswith(rest) and len(c) == struct.unpack('<I', c[8:12])[0] and json.loads(c[20:20 + len(h)]) == J, path
    tmp.replace(path); return [m['name'] for m in todo]

def main():
    done = {p.name: names for p in sorted(pathlib.Path(__file__).resolve().parent.glob('*.glb')) if (names := patch(p))}
    print('no specular on leaves in', len(done), 'files:', ' '.join(done))

if __name__ == '__main__': main()
