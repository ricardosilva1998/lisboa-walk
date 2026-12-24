# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city's ground within 14 m outside our ways out, for near.check.mjs -> cache/around.json.      parts/sao_carlos/run.sh around.py"""
import json
import numpy as np, shapely
from field import HERE
import skirt
X = skirt.tiles();      # what the page shows, not far/cache/mesh.npz, which can be from another build
n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); c = X.mean(1); up = np.abs(n[:, 2]) > .6*np.linalg.norm(n, axis=1)
gates = shapely.multilinestrings([shapely.linestrings([g[:2], g[2:]]) for g in json.loads((HERE/'walk.json').read_text())['open']]); t = X[up & (shapely.distance(shapely.points(c[:, :2]), gates) < 14)]
(HERE/'cache/around.json').write_text(json.dumps(np.round(t, 3).tolist())); print(len(t), 'triangles')
