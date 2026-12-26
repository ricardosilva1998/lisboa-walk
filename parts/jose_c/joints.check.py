# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# The joints between the kerb stones lie on the kerb: uv run --with numpy python parts/jose_c/joints.check.py
import json, pathlib, numpy as np
mesh = json.loads((pathlib.Path(__file__).parent / 'data/floor.json').read_text())['mesh']
tris = lambda k: np.array(mesh[k]['v'], float).reshape(-1, 3)[np.array(mesh[k]['f']).reshape(-1, 3)]
kerb, clear = tris('kerb'), []
def top(x, y):
    a, e, f = kerb[:, 0], kerb[:, 1] - kerb[:, 0], kerb[:, 2] - kerb[:, 0]; D = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; ok = abs(D) > 1; D = np.where(ok, D, 1); dx, dy = x - a[:, 0], y - a[:, 1]
    u, v = (dx * f[:, 1] - dy * f[:, 0]) / D, (dy * e[:, 0] - dx * e[:, 1]) / D; hit = ok & (u >= -.01) & (v >= -.01) & (u + v <= 1.01); return (a[:, 2] + u * e[:, 2] + v * f[:, 2])[hit]
for t in tris('joint'):
    if np.cross(t[1] - t[0], t[2] - t[0])[2] < 1: continue
    m = t.mean(0); z = top(*m[:2]); clear += [m[2] - z.max()] if len(z) else []
clear = np.array(clear); print(len(clear), 'joint pieces, clear of the kerb', clear.min().round(1), 'to', clear.max().round(1), 'cm'); assert len(clear) > 300 and clear.min() > .25 and clear.max() < 1.5
