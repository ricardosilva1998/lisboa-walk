# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Do the plain walls of backs.py or the outlines of other places' houses stand in our fronts? Lists front, metres. uv run -q --with numpy --with "shapely>=2.1" python parts/bairro_alto/cover.check.py"""
import json, math, pathlib, numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; D = np.load(HERE / 'cache/backs.npz'); T = D['V'][D['F']].astype(float); T = T[D['M'] == D['mats'].tolist().index('back')]; bad = []
lo, hi = T[:, :, :2].min(1), T[:, :, :2].max(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = n[:, :2] / np.linalg.norm(n[:, :2], axis=1)[:, None]
for f in json.loads((HERE / 'data/houses.json').read_text()):
    a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); u = (b - a) / L; o = np.array([u[1], -u[0]]); s = (T[:, :, :2] - a) @ u; x = (T[:, :, :2] - a) @ o
    q = (np.abs(n @ o) > .95) & (x.max(1) < .3) & (x.min(1) > -.8) & (s.max(1) > .4) & (s.min(1) < L - .4) & (T[:, :, 2].max(1) > max(f['z']) + 1)      # rooms and frames are up to .8 m deep
    if q.any(): w = np.clip(s[q].max(1), 0, L).max() - np.clip(s[q].min(1), 0, L).min(); bad.append((round(float(w), 1), f['id'], round(L, 1), round(float(x[q].mean()), 2)))
bad.sort(reverse=True); print(len(bad), 'fronts with a plain wall in them'); print(*bad[:20], sep='\n'); raise SystemExit(bool(bad))
