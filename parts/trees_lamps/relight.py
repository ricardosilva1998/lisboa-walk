# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Second half of the dark crowns' repair (the first is leafside.py) and of the palm's floating tips: the kit's tree files, geometry untouched, written to next/ and never over the delivered ones.
  1. the picture no longer repeats sideways: cards that end at its right edge picked up a line of bark there. 2. more light through the leaves. 3. leaf colour per kind.
  uv run -q --with numpy python parts/trees_lamps/relight.py      -> next/<path as in parts/>, next/SUMS.txt"""
import hashlib, json, pathlib, struct
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; OUT = HERE / 'next'
LIGHT = [.5, .87, .725, .435]; BARK = 1.4      # share reflected, through red, green, blue: as the trees of Avenida (props/trees.py LIGHT). BARK: the trunk uses the same material and reflected .75
# the factors are already in zone_trees.py KINDS (files built after 25 December): run this only over files from before; done twice it stops
CITY = dict(pine=3.8, dark=2.2, cypress=2.6, olive=1.1, silver_lime=1.1, palm=1.); HILL = dict(pine=2.4, celtis=1.45, zbush=1.8, cypress=1.5, olive=1.15); REST = 1.45
TREES = sorted(p.relative_to(PARTS) for p in HERE.glob('trees_*.glb')); FILES = {**{str(f): CITY for f in TREES}, 'graca/trees.glb': HILL, 'monte/trees.glb': HILL}
FILES['trees_lamps/fig_estrela.glb'] = {'*': 1.8}; EDGE = ['trees_lamps/' + f for f in ('river_trees.glb', 'kit_cypress.glb', 'santa_catarina_tree.glb')]      # only the edge
def one(path, lift):
    b = bytearray((PARTS / path).read_bytes()); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); o = 28 + n
    assert len(J['materials']) == len(J['textures']) == len(J['samplers']) == 1 and J['materials'][0]['name'].startswith('kit_leaves') and 'EXT_meshopt_compression' not in J['extensionsUsed'], path
    assert J['materials'][0]['extras']['leaf_light'] != LIGHT, f'{path}: done already'
    def read(i, t, k): A = J['accessors'][i]; v = J['bufferViews'][A['bufferView']]; assert 'byteStride' not in v or v['byteStride'] == k * np.dtype(t).itemsize; return np.frombuffer(b, t, A['count'] * k, o + v.get('byteOffset', 0) + A.get('byteOffset', 0)).reshape(-1, k)
    done = set()
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for p in J['meshes'][nd['mesh']]['primitives']:
            uv = read(p['attributes']['TEXCOORD_0'], '<f4', 2); assert 0 <= uv[:, 0].min() and uv[:, 0].max() <= 1, path; i = p['attributes']['COLOR_0']      # nothing repeats sideways on purpose
            if lift is None or i in done: continue
            done.add(i); c = read(i, 'u1', 4); leaf = uv[:, 0] >= .375; c[leaf, :3] = np.clip(np.round(c[leaf, :3] * lift.get(nd['name'].replace('_far', ''), lift.get('*', REST))), 0, 255); c[~leaf, :3] = np.clip(np.round(c[~leaf, :3] * BARK), 0, 255)
    J['samplers'][0]['wrapS'] = 33071
    if lift is not None: J['materials'][0]['extras']['leaf_light'] = LIGHT
    h = json.dumps(J, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); rest = bytes(b[20 + n:]); out = OUT / path; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 20 + len(h) + len(rest), len(h), 0x4E4F534A) + h + rest); return hashlib.sha256(out.read_bytes()).hexdigest()[:12]
if __name__ == '__main__':
    rows = [f'{one(f, l)}  {f}' for f, l in [*FILES.items(), *((f, None) for f in EDGE)]]; (OUT / 'SUMS.txt').write_text('\n'.join(rows) + '\n'); print('\n'.join(rows))
