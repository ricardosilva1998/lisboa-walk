# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""No crown floats: in every place that shows near trees of trees.py, every limb ends in leaves. Reads the finished .glb files, no Blender, no browser, one second.
uv run -q --offline --with numpy --with scipy python parts/props/trees.check.py [file.glb ...]      (no names: all of parts/)
Found 26 December: the pines of Campo das Cebolas had lost their limbs, the crowns hung 2.4 to 2.6 m from the last wood. Copies are only stretched, so one look at each shape is enough; Cebolas and Santa Apolónia are also counted tree by tree.
shortcut: files packed with meshopt (*_public.glb of avenida, lavra, restauradores) are left out, their unpacked twin is read; upgrade when a place keeps only the packed one."""
import json, pathlib, re, struct, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
PARTS = pathlib.Path(__file__).resolve().parent.parent; MOST = 1.2      # metres from the end of a limb to the next leaf; the fine twigs between are left out on purpose, sound trees reach 1.1
def shapes(f):
    """name -> [(is leaf, corners with z up, triangles)] of every tree of the kit in a file"""
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; mat = [m.get('name', '') for m in J.get('materials', [])]; out = {}
    if not any('trees_leaf_' in m for m in mat): return out
    def read(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = dict(SCALAR=1, VEC3=3)[a['type']]; t = np.dtype({5126: '<f4', 5125: '<u4', 5123: '<u2', 5122: '<i2', 5121: 'u1', 5120: 'i1'}[a['componentType']]); q = np.ndarray((a['count'], k), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or k * t.itemsize, t.itemsize)); return q.astype(float) / (np.iinfo(t).max if a.get('normalized') else 1)
    up = {c: d.get('name', '') for d in J['nodes'] for c in d.get('children', [])}
    for i, d in enumerate(J['nodes']):
        for p in J['meshes'][d['mesh']]['primitives'] if 'mesh' in d else []:
            m = mat[p['material']] if 'material' in p else ''
            if not re.match('(avenida_)?trees_', m) or 'extensions' in J['bufferViews'][J['accessors'][p['indices']]['bufferView']]: continue
            assert 'matrix' not in d, f'{f}: {d["name"]} has a matrix'      # a turn is left out: wood and leaves of a tree share it
            name = up.get(i) or re.sub(r'(_near)?_(0|1|leaf|bark|wood|leaves)$', '', re.sub(r'_{1,2}(avenida_)?trees_.*$', '', d['name'])); v = read(p['attributes']['POSITION']) * d.get('scale', [1, 1, 1]) + d.get('translation', [0, 0, 0]); out.setdefault(name, []).append(('leaf' in m, v[:, [0, 2, 1]] * [1, -1, 1], read(p['indices']).reshape(-1, 3).astype(int)))
    return {k: l for k, l in out.items() if {q[0] for q in l} == {True, False}}      # only near versions have wood and leaves apart
def limbs(v, t):
    """The highest point of every tube of wood that does not end at another tube"""
    i = np.unique(np.round(v, 4), axis=0, return_inverse=True)[1].ravel(); q = i[t]; c = connected_components(coo_matrix((np.ones(2 * len(q)), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), shape=(i.max() + 1,) * 2), False)[1][i]; ends = [(k, v[c == k][v[c == k][:, 2].argmax()]) for k in np.unique(c)]
    return np.array([e for k, e in ends if (c == k).all() or np.linalg.norm(v[c != k] - e, axis=1).min() > .5 or e[2] == v[:, 2].max()] or [v[v[:, 2].argmax()]])
def gap(l):
    leaf = np.concatenate([v[t].mean(1) for is_leaf, v, t in l if is_leaf]); tips = np.concatenate([limbs(v, t) for is_leaf, v, t in l if not is_leaf]); return cKDTree(leaf).query(tips)[0].max(), max(v[:, 2].max() for is_leaf, v, _ in l if not is_leaf), np.percentile(np.concatenate([v[:, 2] for is_leaf, v, _ in l if is_leaf]), 5)
if __name__ == '__main__':
    bad, n = [], 0
    for f in [pathlib.Path(a).resolve() for a in sys.argv[1:]] or sorted(PARTS.glob('*/*.glb')):
        G = {k: gap(l) for k, l in shapes(f).items()}; n += len(G)
        for k, (g, wood, low) in G.items(): print(f'{f.parent.name}/{f.name} {k}: limb to leaf at most {g:.2f} m, wood up to {wood:.2f}, crown from {low:.2f}', '  <- FLOATS' if g > MOST or wood < low else ''); bad += [k] if g > MOST or wood < low else []
        for place in ('cebolas', 'santa_apolonia') if 'pine0' in G else ():      # both stand on this one file
            T = json.loads((PARTS / place / 'data/trees_placed.json').read_text()); far = [G[t['kind']][0] * max(t['wide'], t['high']) for t in T]; low = [(G[t['kind']][1] - G[t['kind']][2]) * t['high'] for t in T]; print(f'   {place}, {len(T)} trees: limb to leaf at most {max(far):.2f} m, wood reaches {min(low):.2f} m or more into the crown, floating: {sum(a > MOST or b < 0 for a, b in zip(far, low))}')
    assert n, 'no tree found'; assert not bad, f'floating crowns: {bad}'; print(n, 'trees, none floats')
