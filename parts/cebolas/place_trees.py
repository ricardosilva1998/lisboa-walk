# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the trees stand -> data/trees_placed.json, without Blender.   $U parts/cebolas/place_trees.py      (after crowns.py and floors.py). Only woods.py, which makes the six shapes, needs Blender; its KINDS must say the same heights and widths."""
import json, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
KINDS = dict(pine0=(5.4, 7.2), pine1=(4.9, 6.2), pine2=(5.9, 7.6), broad0=(13, 9), broad1=(11, 8.5), young0=(5.2, 3.2))      # height, spread in metres
F = np.load(HERE / 'cache/floors.npz'); T = F['T'][~np.isin(F['M'], ['wallstone'])].astype(float); A, B, D = T[:, 0], T[:, 1], T[:, 2]; det = (B[:, 0] - A[:, 0])*(D[:, 1] - A[:, 1]) - (D[:, 0] - A[:, 0])*(B[:, 1] - A[:, 1]); T, A, B, D, det = (q[np.abs(det) > 1e-6] for q in (T, A, B, D, det))
def ground(x, y):
    u = ((x - A[:, 0])*(D[:, 1] - A[:, 1]) - (D[:, 0] - A[:, 0])*(y - A[:, 1]))/det; v = ((B[:, 0] - A[:, 0])*(y - A[:, 1]) - (x - A[:, 0])*(B[:, 1] - A[:, 1]))/det; m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); z = A[:, 2] + u*(B[:, 2] - A[:, 2]) + v*(D[:, 2] - A[:, 2]); return float(z[m].max()) if m.any() else None
out = []; r = np.random.default_rng(8)
for i, (kind, x, y, h, w) in enumerate(json.loads((HERE / 'data/trees.json').read_text())):
    k = f'pine{i % 3}' if kind == 'pine' else 'young0' if h < 6 else f'broad{i % 2}'; z = ground(x, y)
    if z is None: print('no floor under tree', kind, x, y); continue
    H, W = KINDS[k]; high = h/H*(1 if kind == 'pine' else r.uniform(.94, 1.06)); wide = float(np.clip(w/W, .72*high, 1.35*high)); out.append(dict(kind=k, x=x, y=y, z=round(z, 2), turn=round(float(r.uniform(0, 6.28)), 2), high=round(high, 3), wide=round(wide, 3)))
(HERE / 'data/trees_placed.json').write_text(json.dumps(out).replace('}, ', '},\n')); print(len(out), 'trees placed')
