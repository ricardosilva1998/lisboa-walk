# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The accepted corner's own functions (parts/calcada/build.py), run without building it: same stones, waves, colours and relief, and one source for both."""
import ast, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; CORNER = HERE.parent / 'calcada'


def load():
    text = (CORNER / 'build.py').read_text()
    for a, b in (("p = rng.random() ** 1.3;", "p = HUE(rng.random() ** 1.3);"), ("(.74, 1.12) if side", "SPREAD if side")): assert text.count(a) == 1, a; text = text.replace(a, b)      # how much one slab may differ from the next; the corner's own values unless a belt sets others
    tree = ast.parse(text).body; name = lambda n: {t.id for a in n.targets for t in ast.walk(a) if isinstance(t, ast.Name)} if isinstance(n, ast.Assign) else set()
    cut = next(i for i, n in enumerate(tree) if 'LIOZ' in name(n))          # from here on it builds; only the functions and the strip table are wanted
    G = dict(__file__=str(CORNER / 'build.py'), __name__='corner', HUE=lambda p: p, SPREAD=(.74, 1.12)); argv, sys.argv = sys.argv, ['blender']
    exec(compile(ast.Module(tree[:cut] + [n for n in tree[cut:] if isinstance(n, ast.FunctionDef) or 'XS' in name(n)], []), 'calcada', 'exec'), G)
    sys.argv = argv; bpy.data.collections.remove(G['coll']); return G


def pieces(co, vi, f):                          # number of the loose piece every vertex belongs to; vi: vertex of every face corner, f: its face
    lab = np.arange(len(co))
    while True:
        lo = np.full(f.max() + 1, len(lab)); np.minimum.at(lo, f, lab[vi]); new = lab.copy(); np.minimum.at(new, vi, lo[f])
        if (new == lab).all(): return np.unique(lab, return_inverse=True)[1]
        lab = new
