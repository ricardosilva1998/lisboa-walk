# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One piece from its fine shape to a light mesh with a picture sheet, by the tool of the King José: python3 tools/slot.py blender -b --factory-startup -P parts/pombal/sculpt.py -- marques -> cache/marques.npz"""
import importlib, importlib.util, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('king_sculpt', HERE.parent / 'king_jose/sculpt.py'); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K); sys.path.insert(0, str(HERE))
# piece: (module, function, fine cell in metres, triangles, sheet)
FROM = dict(marques=('top', 'marques', .016, 48000, 2048),
            men=('west', 'front', .010, 22000, 2048), horse=('west', 'horse', .010, 14000, 1024), cart=('west', 'cart', .011, 20000, 1024),
            woman=('woman', 'woman', .010, 10000, 1024), hull=('south', 'hull', .010, 14000, 2048), gods=('south', 'gods', .011, 14000, 2048), ruin=('south', 'ruin', .010, 10000, 1024),
            ox=('east', 'ox', .010, 12000, 1024), reapers=('east', 'reapers', .010, 14000, 2048), north_end=('east', 'north_end', .010, 13000, 1024), minerva=('east', 'minerva', .009, 9000, 1024)); K.HERE = HERE; K.PIECES = {k: v[2:] for k, v in FROM.items()}

def largest(v, f):
    """Only bodies with at least .4 % of the faces: loose crumbs of the distance field go."""
    lab = np.arange(len(v)); e = np.concatenate([f[:, [i, (i + 1) % f.shape[1]]] for i in range(f.shape[1])])
    while True:      # smallest number wins along every edge, then short cuts
        a, b = lab[e[:, 0]], lab[e[:, 1]]; k = a != b
        if not k.any(): break
        e = e[k]; a, b = a[k], b[k]; np.minimum.at(lab, np.maximum(a, b), np.minimum(a, b))
        while (lab[lab] != lab).any(): lab = lab[lab]
    n = np.bincount(lab[f[:, 0]]); g = n[lab[f[:, 0]]] >= .004 * len(f); u, i = np.unique(f[g], return_inverse=True); print('loose bodies dropped:', int((n > 0).sum()) - int((n >= .004 * len(f)).sum()), 'faces', int((~g).sum())); return v[u], i.reshape(-1, f.shape[1])
def fields(name, h): m, fn = FROM[name][:2]; return [largest(*map(np.asarray, getattr(importlib.import_module(m), fn)(h).mesh()))]
K.fields = fields
if __name__ == '__main__':
    v, f = largest(np.zeros((7, 3)), np.array([[0, 1, 2], [2, 3, 1]] * 150 + [[4, 5, 6]])); assert len(v) == 4 and len(f) == 300
    K.run(sys.argv[sys.argv.index('--') + 1])
