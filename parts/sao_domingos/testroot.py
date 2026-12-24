# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test copy of the walk without the east side's stand-ins (until `replaces` is live): python3 parts/sao_domingos/testroot.py <new empty folder>, then walkview.mjs --root <folder>."""
import json, os, struct, sys
R, HIDE = os.path.abspath(sys.argv[1]), {'ginjinha_standin', 'far_church', 'far_cream', 'N2_back'}
os.makedirs(R + '/parts/east')
for d, skip in (('.', 'parts'), ('parts', 'east'), ('parts/east', None)):
    for n in os.listdir(d):
        if n != skip: os.symlink(os.path.abspath(f'{d}/{n}'), f'{R}/{d}/{n}')
for f in ('part.glb', 'part_far.glb'):
    b = open('parts/east/' + f, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + L]); n = 0
    for x in j['nodes']:
        if x.get('name') in HIDE and 'mesh' in x: del x['mesh']; n += 1
    assert n, f'no stand-in in {f}: replaces is probably live, drop this script'
    s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); rest = b[20 + L:]; p = f'{R}/parts/east/{f}'; os.remove(p)
    open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(s) + len(rest)) + struct.pack('<I4s', len(s), b'JSON') + s + rest)
