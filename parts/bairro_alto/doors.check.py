# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does any wall of the ground stand in front of the house fronts? (22 December: white boards in every door.) After floors.py. uv run -q --with numpy --with "shapely>=2.1" python parts/bairro_alto/doors.check.py"""
import json, pathlib, numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; d = np.load(HERE / 'cache/ground.npz'); T = d['V'][d['F']].astype(float); A = json.loads((HERE / 'data/houses.json').read_text()); K = d['mats'][d['M']].astype(str)
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1) / 2; q = (np.abs(n[:, 2]) < .6 * a) & (np.ptp(T[:, :, 2], 1) > .25) & (K != 'riser'); T, a = T[q], a[q]; C = T.mean(1); bad = []
for f in A:
    A0, u = np.array(f['a']), np.subtract(f['b'], f['a']); L = np.linalg.norm(u); u = u / L; r = C[:, :2] - A0; y, x = r @ u, r @ [u[1], -u[0]]      # x: metres before the front
    z = np.interp(np.clip(y, 0, L), np.linspace(0, L, len(f['z'])), f['z']); k = (y > .3) & (y < L - .3) & (x > -.45) & (x < .5) & (T[:, :, 2].max(1) > z + .3)
    if a[k].sum() > .5: bad.append((round(a[k].sum(), 1), f['id'], [round(v) for v in f['a']], [round(v) for v in f['b']], round(float((T[k][:, :, 2].max(1) - z[k]).max()), 1), round(float(x[k].mean()), 2)))
bad.sort(reverse=True); print(len(bad), 'of', len(A), 'fronts with a wall before them, m2:', round(sum(b[0] for b in bad))); print(*bad[:int(__import__('sys').argv[1]) if len(__import__('sys').argv) > 1 else 14], sep='\n')
