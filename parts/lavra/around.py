# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city's ground within 14 m outside our ways out, for near.check.mjs: uv run -q --with numpy python parts/lavra/around.py -> cache/around.json"""
import json
import numpy as np
import lav as V
m = np.load(V.ROOT / 'far/cache/mesh.npz'); X, K = m['X'], m['K']; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); c = X.mean(1); up = np.abs(n[:, 2]) > .6 * np.linalg.norm(n, axis=1)
near = np.min([V.apart(list(s), c[:, 0], c[:, 1]) for s in V.SEAMS.values()], 0) < 14; t = X[up & near]; (V.HERE / 'cache/around.json').write_text(json.dumps(np.round(t, 3).tolist())); print(len(t), 'triangles')
for name, (a, b) in V.SEAMS.items():
    a, b = np.array(a), np.array(b); g = (a + b) / 2; print(name, 'ours', round(float(V.z_exit(*g) if name == 'upper stop' else V.z(*g)), 2), 'simple city within 1.5 m', np.round(np.unique(np.round(t[V.apart([tuple(a), tuple(b)], *t.mean(1)[:, :2].T) < 1.5][..., 2], 1)), 1).tolist()[:14])
