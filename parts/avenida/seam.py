# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""data/seam.json: the 3 cm between Restauradores' outline (y 404.97) and ours (405.00), where the simple city's ground stuck out as a yellow and green line. A narrow strip a few millimetres under both floors, [x, y, z] * 3 and 2 as in gaps.py, which adds it and hides the city there.
python seam.py <dump-0> <dump-1> ...   (parts/holes/dump.mjs --places avenida,+restauradores, stations cache/tools/st8.json)"""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).parent; T, W = [], []
for f in sys.argv[1:]:
    J = json.loads(pathlib.Path(f + '.json').read_text())['meshes']; b = pathlib.Path(f + '.bin').read_bytes(); n = len(b) // 40; t = np.frombuffer(b[:n * 36], '<f4').reshape(-1, 3, 3).astype(float); i = np.frombuffer(b[n * 36:], '<u4'); q = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); L = np.linalg.norm(q, axis=1)
    k = (np.abs(q[:, 2]) > .9 * L) & (L > 1e-9) & np.array([J[v]['place'] != 'city' and not any(w in J[v]['name'] + J[v]['material'] for w in ('leaf', 'tree', 'iron', 'lamp', 'cloth', 'litter', 'dark')) for v in i]); T.append(t[k])
T = np.concatenate(T); T = T[(T[:, :, 1].min(1) < 405.4) & (T[:, :, 1].max(1) > 404.6)]
def at(x, y):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); d = np.where(np.abs(d) < 1e-12, np.nan, d); u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d; v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d; m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); z = (u * a[:, 2] + v * b[:, 2] + (1 - u - v) * c[:, 2])[m]; return np.nanmin(z) if len(z) else np.nan      # the lowest: bench feet and kerbs lie above the floor
X = np.arange(-211.1, -115.5, 1.5); S = np.array([[at(x, 404.93), at(x, 405.05)] for x in X]); ok = ~np.isnan(S).any(1); X, S = X[ok], S[ok]; print(len(X), 'stops, side by side differ at most', round(float(np.abs(S[:, 0] - S[:, 1]).max()), 3), 'm at x', X[np.abs(S[:, 0] - S[:, 1]).argmax()].round(1)); out = []
for (x, (a, b)), (u, (c, d)) in zip(zip(X, S - .006), zip(X[1:], S[1:] - .006)):
    if u - x > 3.1: print('left open from', x, 'to', u); continue
    p, q, r, s = (x, 404.93, a), (u, 404.93, c), (u, 405.05, d), (x, 405.05, b); out += [[round(float(v), 3) for w in t for v in w] + [2] for t in ((p, q, r), (p, r, s))]
(HERE / 'data/seam.json').write_text(json.dumps(out)); print('triangles', len(out))
