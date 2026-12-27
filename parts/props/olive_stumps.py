# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Middle olives in a finished glb: the trunk ended .9 thick, the limbs began .55 thick, so it stood there like a sawn-off stump (27 December 2026).
trees.py olive() builds them right now; this gives the same radii to a file that is not built anew (far/data/trees.glb is an old copy). Only positions change, the file keeps its length. A second run changes nothing.
    uv run --with numpy python parts/props/olive_stumps.py <file.glb> olive small"""
import json, pathlib, struct, sys
import numpy as np

path, kinds = pathlib.Path(sys.argv[1]), sys.argv[2:]
raw = bytearray(path.read_bytes()); n = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20 + n]); base = 28 + n
def view(i, count, kind):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; size = np.dtype(kind).itemsize * count
    assert v.get('byteStride', size) == size and 'extensions' not in v, 'packed file: run this on the source'
    return np.frombuffer(raw, kind, a['count'] * count, base + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, count)
for node in doc['nodes']:
    if 'mesh' not in node or 'near' in node['name'] or not any(f'_{k}_' in '_' + node['name'] for k in kinds): continue      # near ones have forks of their own
    prim = doc['meshes'][node['mesh']]['primitives'][0]; at = prim['attributes']; P = view(at['POSITION'], 3, '<f4'); uv = view(at['TEXCOORD_0'], 2, '<f4')
    bark = (uv[:, 1] > .938) | (uv[:, 1] < .0601); index = {5123: '<u2', 5125: '<u4'}[doc['accessors'][prim['indices']]['componentType']]; tris = view(prim['indices'], 1, index).reshape(-1, 3); tris = tris[bark[tris].all(1)]
    spot, same = np.unique(P.round(4), axis=0, return_inverse=True); same = same.ravel(); root = np.arange(len(spot))
    def top(i):
        while root[i] != i: i = root[i]
        return i
    for a, b, c in same[tris]: root[top(a)] = top(b); root[top(c)] = top(b)
    limbs = {}
    for i in np.unique(same[tris]): limbs.setdefault(top(i), []).append(i)
    sides = lambda ring: (ring.mean(0), np.linalg.norm(ring - ring.mean(0), axis=1).mean())
    def scale(ring, k):
        mid = spot[ring].mean(0)
        for i in ring: P[same == i] = mid + (P[same == i] - mid) * k
    trunk = next((l for l in limbs.values() if len(l) == 28), None)      # four rings of seven
    if not trunk: print(node['name'], 'has no trunk in one piece with its leaves'); continue
    order = sorted(trunk, key=lambda i: spot[i][1]); end = order[-7:]; mid, r = sides(spot[end]); thick = sides(spot[order[-14:-7]])[1]      # its last ring; the one before it is `trunk` in trees.py
    if r < .8 * thick: print(node['name'], 'already right'); continue
    scale(end, .7 / .9)
    for l in limbs.values():
        if l is not trunk: scale(sorted(l, key=lambda i: spot[i][1])[:4], .85 / .55)
    print(node['name'], f'trunk ends {r:.3f} -> {r * .7 / .9:.3f} m,', len(limbs) - 1, 'limbs thicker at the foot')
path.write_bytes(raw)
