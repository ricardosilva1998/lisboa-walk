# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The courtyard behind Rua Garrett and Rua do Carmo (Terraços do Carmo): the simple city draws bare earth there. Writes data/court.json, its ground 2 cm higher, which near.js paves with the pale stones of our own pavements. After new tiles in far/:
  echo '[{"name":"c","at":[-133,-267],"box":[-147,-283,-105,-212]}]' > parts/chiado/cache/court-at.json; node parts/holes/dump.mjs --places chiado,carmo_streets --rossio --stations parts/chiado/cache/court-at.json --out parts/chiado/cache/court
  uv run -q --with numpy python parts/chiado/court.py"""
import json, numpy as np
from pathlib import Path
HERE = Path(__file__).parent; j = json.loads((HERE / 'cache/court-0.json').read_text()); b = (HERE / 'cache/court-0.bin').read_bytes(); n = len(b) // 40
T = np.frombuffer(b, 'f4', 9 * n).reshape(-1, 3, 3).astype(float); m = np.frombuffer(b, 'u4', n, 36 * n); city = np.array([q['place'] == 'city' for q in j['meshes']])[m]
N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); C = T.mean(1); q = city & (N[:, 2] > .5 * np.linalg.norm(N, axis=1)) & (np.linalg.norm(N, axis=1) > 1e-6) & (T[:, :, 2].max(1) < 21.5) & (C[:, 1] > -272) & (C[:, 0] < -112)
P, F = np.unique((T[q] + [0, 0, .02]).round(2).reshape(-1, 3), axis=0, return_inverse=True); F = F.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
area = np.linalg.norm(N[q], axis=1).sum() / 2; assert 500 < area < 1500, area
(HERE / 'data/court.json').write_text(json.dumps(dict(points=P.ravel().round(2).tolist(), triangles=F.ravel().tolist()), separators=(',', ':'))); print(round(area), 'm2,', len(F), 'triangles', P.min(0), P.max(0))
