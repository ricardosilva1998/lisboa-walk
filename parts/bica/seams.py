# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Check: no jump over 10 cm down the middle of the street and into the side lanes, none over 20 cm in the flight beside the ramp.   $U parts/bica/seams.py   (after paving.py)"""
import numpy as np
import paving as G, place, lines
F = np.load(place.H / 'cache/floors.npz'); T, M = F['T'].astype(float), F['M']; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); H = lines.Height(T[(np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9) & ~np.isin(M, ['steel', 'groove'])]); bad = 0
def jumps(name, p, most):
    global bad; z = np.array([H(q[None])[0] for q in p]); ok = np.isfinite(z); d = np.abs(np.diff(z)); d = np.where(ok[1:] & ok[:-1], d - np.hypot(*np.diff(p, axis=0).T)*.45, 0); w = np.flatnonzero(d > most); bad += len(w); print(f'{name:28s} open {int((~ok).sum()):3d}  highest {np.nanmax(d):.2f}', [(round(float(p[i][0]), 1), round(float(p[i][1]), 1), round(float(z[i]), 2), round(float(z[i + 1]), 2)) for i in w[:4]])
for u in (0, .7, -.7): jumps(f'middle {u}', G.pt(np.arange(1, G.END + G.HALL - .5, .05), u)[:, :2], .10)
for k, v in place.LANES.items():
    v = np.array(v, float); p = np.concatenate([a + (b - a)*np.linspace(0, 1, max(2, int(np.hypot(*(b - a))/.05)))[:, None] for a, b in zip(v, v[1:])]); jumps('lane ' + k, p, .10)
for g in (1, -1):          # off the setts at right angles, wherever a lane opens
    for s in np.arange(2, 200, 1.):
        p = G.pt(np.full(9, s), g*(float(G.bed(s)) + np.linspace(-.2, .6, 9)))[:, :2]; z = np.array([H(q[None])[0] for q in p])
        if np.isfinite(z).all() and abs(z[-1] - z[0]) > .14 + .1: jumps(f'across s {s:.0f} side {g}', p, .22)
for u in (-13, -9, -5, -2.2, 2.6): jumps(f'terrace u {u}', G.pt(np.arange(212, G.END, .05), u)[:, :2], .20)
print('jumps', bad)
