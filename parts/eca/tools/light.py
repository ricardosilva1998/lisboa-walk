# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light mesh of a piece outside Blender, whose own thinning lost whole blocks of a carved stone (24 December 2026, Eduardo Coelho: up to 70 cm off; this one within 5 cm).
uv run -q --offline --python 3.13 --with fast-simplification --with scipy --with pillow python parts/eca/tools/light.py <part> <piece> [check] -> cache/light_<piece>.npz, used by sculpt.py for pieces in model.LIGHT = {piece: cell of the shape it starts from}. check: only how far the finished cache/<piece>.npz lies from its shape."""
import importlib, pathlib, sys
sys.path.append('/Applications/Blender.app/Contents/Resources/5.3/python/lib/python3.13/site-packages'); ROOT = pathlib.Path(__file__).resolve().parents[3]; part, piece = sys.argv[1:3]; HERE = ROOT / 'parts' / part; sys.path[:0] = [str(HERE), str(ROOT / 'parts/king_jose'), str(ROOT)]; sys.dont_write_bytecode = True
import numpy as np
from scipy.spatial import cKDTree
import model; mod, fn, h, n = model.PIECES[piece][:4]
def shape(h): p, f = map(np.asarray, getattr(importlib.import_module(mod), fn)(h).mesh()); f = f.astype('i4'); return p.astype('f4'), f if f.shape[1] == 3 else np.vstack([f[:, :3], f[:, [0, 2, 3]]])
def sample(v, f, n):
    a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); r = np.random.default_rng(1); i = r.choice(len(f), n, p=a / a.sum()); s = np.sqrt(r.random(n)); t = r.random(n); return (v[f[i, 0]].T * (1 - s) + v[f[i, 1]].T * s * (1 - t) + v[f[i, 2]].T * s * t).T
def off(A, B):
    """99th part in a hundred and largest distance from A's surface to B's, in mm (dense points on B, so a few mm are the spacing of the points)."""
    d = np.r_[cKDTree(sample(*B, 400000)).query(sample(*A, 40000))[0], cKDTree(sample(*A, 400000)).query(sample(*B, 40000))[0]] * 1e3; return round(float(np.percentile(d, 99)), 1), round(float(d.max()))
F = shape(max(h, .010))
if 'check' in sys.argv:
    z = np.load(HERE / f'cache/{piece}.npz')
    if piece in getattr(model, 'FLAT', {}): v, f = F; n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); F = v, f[~((n[:, 2] < -.6 * np.linalg.norm(n, axis=1)) & (v[f][..., 2].mean(1) < v[:, 2].min() + .11))]      # sculpt.py takes its underside away
    print(piece, len(z['f']), 'triangles, p99 and max mm', off(F, (z['v'], z['f'])))
else:
    import fast_simplification as fs; p, f = shape(model.LIGHT[piece]); q, g = fs.simplify(p, f, 1 - n / len(f), agg=7); d = off(F, (q, g)); print(piece, len(g), 'triangles, p99 and max mm', d); assert d[0] < 40, d; np.savez(HERE / f'cache/light_{piece}.npz', v=q, f=g)
