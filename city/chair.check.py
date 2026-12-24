# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The terrace chair is closed from every side, near and far version, and the far eave tile faces the street, not the roof: uv run -q --with numpy python city/chair.check.py [folder of an older shared/ to compare the other pieces with]"""
import gzip, json, pathlib, sys, numpy as np
def read(d):
    d = pathlib.Path(d); return json.loads((d / 'pieces.json').read_text()), gzip.decompress((d / 'pieces.bin.gz').read_bytes())
def mesh(e, b):
    n, at = e['n'], e['at']; p = np.frombuffer(b, '<u2', n * 3, at).reshape(-1, 3) / 65535 * e['size'] + e['lo']
    c = np.frombuffer(b, 'u1', n * 4, at + n * 8).reshape(-1, 4); k = at + n * 20; k += -k % 4
    return p, c, np.frombuffer(b, '<u4' if n > 65535 else '<u2', e['i'], k).reshape(-1, 3)
J, B = read(pathlib.Path(__file__).parent / 'shared')
for lod, e in enumerate(J['chair']):
    p, _, i = mesh(e['solid'], B); a = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]) / 2
    side = {w: (float(a[a[:, x] * s > 0][:, x].sum() * s)) for w, x, s in (('front', 1, 1), ('back', 1, -1), ('up', 2, 1), ('down', 2, -1))}
    print('near far'.split()[lod], len(i), 'triangles', {k: round(v, 3) for k, v in side.items()}); assert side['front'] > .6 * side['back'] and side['up'] > .6 * side['down'], 'one looks through the chair'
p, _, i = mesh(J['eave'][1]['solid'], B); a = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]); tile = p[i].max(1)[:, 0] > .4      # the cornice ends at .34
assert tile.any() and (a[tile][:, [0, 2]].sum(1) > 0).all(), 'far eave tile is inside out'
if len(sys.argv) > 1:
    J0, B0 = read(sys.argv[1]); size = lambda e: e['n'] * 20 + -(e['n'] * 20) % 4 + e['i'] * (4 if e['n'] > 65535 else 2)
    diff = [k for k in J if k not in ('chair', 'eave', 'advance') and not (k in J0 and len(J[k]) == len(J0[k]) and all(a.keys() == b.keys() and all(a[p]['n'] == b[p]['n'] and a[p]['i'] == b[p]['i'] and B[a[p]['at']:a[p]['at'] + size(a[p])] == B0[b[p]['at']:b[p]['at'] + size(b[p])] for p in a) for a, b in zip(J[k], J0[k])))]
    print('other pieces changed:', diff or 'none'); assert not diff and J.keys() == J0.keys()
print('ok')
