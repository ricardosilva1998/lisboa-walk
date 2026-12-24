# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights of our ground on a grid.   $U parts/alfama/cut.py x0 x1 dx y0 y1 dy [folder]     every surface over a point, highest first; one row per y."""
import pathlib, sys
import numpy as np
a = [float(v) for v in sys.argv[1:7]]; D = np.load(pathlib.Path(__file__).resolve().parents[1] / (sys.argv[7] if len(sys.argv) > 7 else 'alfama') / 'cache/floors.npz', allow_pickle=True); T, M = D['T'].astype(float), D['M']
A, B, C = T[:, 0], T[:, 1], T[:, 2]; d = (B[:, 0] - A[:, 0])*(C[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1])*(C[:, 0] - A[:, 0]); L = {k: (k[0] if isinstance(k, str) else str(k)) for k in set(M.tolist())}; print(L); xs = np.arange(a[0], a[1] + 1e-6, a[2]); print(' '*8, *[f'{x:13.2f}' for x in xs])
for y in np.arange(a[4], a[3] - 1e-6, -a[5]):
    row = []
    for x in xs:
        with np.errstate(all='ignore'): v = ((x - A[:, 0])*(C[:, 1] - A[:, 1]) - (y - A[:, 1])*(C[:, 0] - A[:, 0]))/d; w = ((B[:, 0] - A[:, 0])*(y - A[:, 1]) - (B[:, 1] - A[:, 1])*(x - A[:, 0]))/d
        i = np.flatnonzero((abs(d) > 1e-6) & (v >= 0) & (w >= 0) & (v + w <= 1)); z = A[i, 2] + v[i]*(B[i, 2] - A[i, 2]) + w[i]*(C[i, 2] - A[i, 2]); q = {f'{h:.2f}{L[M[j]]}': h for h, j in zip(z, i)}; row.append(' '.join(sorted(q, key=lambda k: -q[k]))[:13])
    print(f'{y:8.2f}', *[f'{s:>13}' for s in row])
