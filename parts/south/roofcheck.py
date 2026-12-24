# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our roofs from above against the laser scan (tools/height.py), without Blender.
uv run -q --with rasterio --with pyproj --with numpy --with pillow python parts/south/roofcheck.py
The real pavement at the row lies at about z -0.47, ours at 0.12: LIFT adds that difference to the scan, so both are heights above the pavement. Scan edges are ragged by 1 to 2 m, judge the middle."""
import pathlib, sys
sys.dont_write_bytecode = True; sys.path.append(str(pathlib.Path(__file__).resolve().parents[2] / 'tools'))
import overlay, kit, arch, houses, numpy as np
from height import height
LIFT = dict(W=.5, H=.64, L=.65); ST = .25
x, y = np.arange(-53, 72, ST) + .13, np.arange(-126, -98, ST) + .13; X, Y = np.meshgrid(x, y); Z = np.full(X.shape, -9.); U = np.full(X.shape, '', object)
for u in ('W', 'S4', 'S3', 'A', 'S2', 'S1', 'H', 'L'):
    for m in arch.build_arch().values() if u == 'A' else [houses.hotel() if u == 'H' else houses.house(u)]:
        v = (np.c_[np.array(m.v, float), np.ones(len(m.v))] @ kit.FRONT.m.T)[:, :3]
        for f, mat in zip(m.f, m.m):
            P = v[f]; i0, i1 = np.searchsorted(x, [P[:, 0].min(), P[:, 0].max()]); j0, j1 = np.searchsorted(y, [P[:, 1].min(), P[:, 1].max()])
            if mat == 'far' or i0 == i1 or j0 == j1: continue
            S = np.s_[j0:j1, i0:i1]; inside = np.zeros((j1 - j0, i1 - i0), bool)
            for a, b in zip(P, np.roll(P, -1, 0)):
                if a[1] != b[1]: inside ^= ((a[1] > Y[S]) != (b[1] > Y[S])) & (X[S] < (b[0] - a[0]) * (Y[S] - a[1]) / (b[1] - a[1]) + a[0])
            c = np.linalg.lstsq(np.c_[P[:, :2], np.ones(len(P))], P[:, 2], rcond=None)[0]; z = c[0] * X[S] + c[1] * Y[S] + c[2]; w = inside & (z > Z[S]); Z[S][w] = z[w]; U[S][w] = u
R = height(X.ravel(), Y.ravel())[1].reshape(X.shape)
print('height above our pavement line; M model, S scan + LIFT; columns every 1.5 m; d = metres behind the front')
for u in ('W', 'S4', 'S3', 'A', 'S2', 'S1', 'H', 'L'):
    print(u)
    for d in (2, 3, 4, 5, 6, 8, 10, 14):
        j = np.abs(y - (-101.9 - d)).argmin(); r = np.flatnonzero(U[j] == u)[::6]
        if len(r): print(f' d{d:3} x', ' '.join(f'{v:5.1f}' for v in x[r])); print('      M', ' '.join(f'{v:5.1f}' for v in Z[j][r])); print('      S', ' '.join(f'{v:5.1f}' for v in R[j][r] + LIFT.get(u, .59)))
