# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city's own ground round here, cut once -> cache/city.npz (T triangles, K kind). Our floor meets it at the border.
uv run -q --with numpy python parts/restelo/city_cut.py"""
import json, pathlib
import numpy as np
P = pathlib.Path(__file__).resolve().parent; R = P.parents[1]
M = np.load(R/'far/cache/mesh.npz'); X = M['X']; c = X.mean(1); s = (c[:, 0] > -6230) & (c[:, 0] < -5860) & (c[:, 1] > 60) & (c[:, 1] < 900)
np.savez_compressed(P/'cache/city.npz', T=X[s].astype('f4'), K=np.array(json.loads((R/'far/data/index.json').read_text())['kinds'])[M['K'][s]])
print(int(s.sum()), 'triangles')
