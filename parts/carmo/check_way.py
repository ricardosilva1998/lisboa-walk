# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Walks from Largo do Carmo to the lift's walkway through part.glb: no step higher than 25 cm, nothing in the way up to 1.9 m.
uv run -q --with numpy python parts/carmo/check_way.py"""
import json, math, pathlib, struct, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from cams import world as W
b = (HERE / 'part.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]
def acc(i, w):
    a = j['accessors'][i]; return np.frombuffer(d, {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']], a['count'] * w, j['bufferViews'][a['bufferView']]['byteOffset']).reshape(-1, w)
T = []
for m in j['meshes']:
    if 'pier' in m['name']: continue          # stand in the nave, not on this way
    for p in m['primitives']: v = acc(p['attributes']['POSITION'], 3); T.append(np.c_[v[:, 0], -v[:, 2], v[:, 1]][acc(p['indices'], 1)[:, 0].astype(int)].reshape(-1, 3, 3))
T = np.concatenate(T); H = lambda p, q: (-96.2 + .949 * p - .316 * q, -167.3 - .316 * p - .949 * q)
way = [W(-4, -25), W(20, -27), W(46, -27.5), W(62, -28), H(-.6, 6.25), H(1., 6.25), H(1., 1.1), H(5.8, 1.07), H(7.6, 2.6), H(8.2, 5.2), (-86.3, -176.7)]
lo, hi = T[:, :, :2].min(1), T[:, :, :2].max(1); near = (lo < np.max(way, 0) + 1).all(1) & (hi > np.min(way, 0) - 1).all(1); T, lo, hi = T[near], lo[near], hi[near]
def heights(x, y):
    t = T[((lo <= (x, y)) & (hi >= (x, y))).all(1)]; a, e, f = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; D = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; k = np.abs(D) > 1e-9; a, e, f, D = a[k], e[k], f[k], D[k]
    u = ((x - a[:, 0]) * f[:, 1] - (y - a[:, 1]) * f[:, 0]) / D; w = (e[:, 0] * (y - a[:, 1]) - e[:, 1] * (x - a[:, 0])) / D; k = (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6); return (a[:, 2] + u * e[:, 2] + w * f[:, 2])[k]
z = 30.1; bad = []; top = []
for p, q in zip(way, way[1:]):
    for t in np.arange(0, 1, .1 / math.dist(p, q)):
        x, y = np.array(p) + (np.array(q) - p) * t; h = heights(x, y); floor = h[h < z + .6].max(initial=-99)
        if abs(floor - z) > .25: bad.append((round(x, 2), round(y, 2), 'step', round(float(z), 2), round(float(floor), 2)))
        if ((h > floor + .3) & (h < floor + 1.9)).any(): bad.append((round(x, 2), round(y, 2), 'blocked at', *np.round(h[(h > floor + .3) & (h < floor + 1.9)], 2)[:3]))
        if floor > -99: z = floor
        top.append(z)
print('end height', round(float(z), 2)); print(*bad[:12], sep='\n'); assert not bad and abs(z - 31.3) < .05; print('the way to the lift is open')
