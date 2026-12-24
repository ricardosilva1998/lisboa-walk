# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Moves a body 60 cm wide between the walls and posts of floor.json (25 cm steps): every place on foot from every other, on both sides of the railway.
uv run -q --with numpy --with scipy python parts/ccb/walk_test.py"""
import json, pathlib, sys
import numpy as np
from scipy.ndimage import label
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import garden
F = json.loads((HERE / 'floor.json').read_text()); S, R = .25, .30; x0, x1, y0, y1 = garden.X0, garden.X1, -234., 33.; X, Y = np.arange(x0, x1, S), np.arange(y0, y1, S); hit = np.zeros((len(X), len(Y)), bool)
def box(a, b, c, d): return slice(max(0, int((a - R - .5 - x0) / S)), int((b + R + .5 - x0) / S) + 1), slice(max(0, int((c - R - .5 - y0) / S)), int((d + R + .5 - y0) / S) + 1)
for ax, ay, bx, by, *_ in F['walls']:
    q = box(min(ax, bx), max(ax, bx), min(ay, by), max(ay, by)); gx, gy = np.meshgrid(X[q[0]], Y[q[1]], indexing='ij'); dx, dy = bx - ax, by - ay; t = np.clip(((gx - ax) * dx + (gy - ay) * dy) / max(1e-9, dx * dx + dy * dy), 0, 1); hit[q] |= np.hypot(gx - ax - t * dx, gy - ay - t * dy) < R
for px, py, r, *_ in F['posts']: q = box(px - r, px + r, py - r, py + r); gx, gy = np.meshgrid(X[q[0]], Y[q[1]], indexing='ij'); hit[q] |= np.hypot(gx - px, gy - py) < R + r
lab, n = label(~hit); at = lambda x, y: int(lab[int((x - x0) / S), int((y - y0) / S)])
NORTH = {'CCB pavement': (-6235, -60), 'garden west plaza': (-6190, -74), 'garden east plaza': (-6040, -72.3), 'path between lawns west': (-6182, -30), 'rose path': (-6123.3, -13), 'sunken floor': (-6139, -73), 'south plaza': (-6115, -127), 'promenade': (-6120, -157), 'tunnel, north landing': (-6143.6, -179.5), 'avenue pavement': (-6100, -186), 'north pavement': (-6100, 12), 'west lane': (-6457, -60), 'south of the CCB': (-6350, -160), 'gate of block 1': (-6262, -69), 'inner square': (-6300, -69), 'foyer': (-6330, -68.7), 'hall of the foyer': (-6320, -68.7), 'big court': (-6390, -69), 'olive terrace': (-6390, -119.5), 'loggia': (-6442, -69), 'ramp street': (-6346, -20), 'garden bank, south-east path': (-6047, -40)}
SOUTH = {'tunnel, south landing': (-6147.9, -227), 'river pavement': (-6190, -218.0)}
a = {k: at(*p) for k, p in NORTH.items()}; b = {k: at(*p) for k, p in SOUTH.items()}; main = at(-6235, -60); print('parts', n, a, b)
size = np.bincount(lab.ravel()); print('closed pockets over 20 m2:', [(round(float(X[np.nonzero(lab == k)[0]].mean())), round(float(Y[np.nonzero(lab == k)[1]].mean())), round(size[k] * S * S)) for k in np.nonzero(size * S * S > 20)[0] if k and k != main][:40])
assert main and all(v == main for v in a.values()), {k for k, v in a.items() if v != main}
# ---- the same walk on the real floor: triangles of far.glb with their heights, from the CCB through the tunnel to the river side ----
import re, struct
from collections import deque
raw = (HERE / 'far.glb').read_bytes(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); D = raw[28 + n:]; FLOOR = re.compile(re.search(r'FLOOR = /(.*)/', (HERE / 'near.js').read_text())[1]); T = []
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = dict(SCALAR=1, VEC2=2, VEC3=3)[a['type']]; t = {5123: 'u2', 5125: 'u4', 5126: 'f4'}[a['componentType']]; assert 'byteStride' not in v; return np.frombuffer(D, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
for nd in J['nodes']:
    if 'mesh' not in nd or 'EXT_mesh_gpu_instancing' in nd.get('extensions', {}): continue
    assert not {'rotation', 'matrix', 'scale'} & set(nd); off = np.array(nd.get('translation', [0, 0, 0]))
    for p in J['meshes'][nd['mesh']]['primitives']:
        if FLOOR.match(J['materials'][p['material']]['name']): q = acc(p['attributes']['POSITION']).astype(float) + off; T.append(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)[acc(p['indices']).ravel().astype(int)].reshape(-1, 3, 3))
T = np.concatenate(T); s = .5; nx, ny = int((x1 - x0) / s), int((y1 - y0) / s); cells = [[] for _ in range(nx * ny)]
for t in T:      # heights of the floor at the middle of every half-metre cell
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t; det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(det) < 1e-9: continue
    i = np.arange(max(0, int((t[:, 0].min() - x0) / s - .5)), min(nx, int((t[:, 0].max() - x0) / s + .5) + 1)); j = np.arange(max(0, int((t[:, 1].min() - y0) / s - .5)), min(ny, int((t[:, 1].max() - y0) / s + .5) + 1)); gx, gy = np.meshgrid(x0 + (i + .5) * s, y0 + (j + .5) * s, indexing='ij'); l = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / det; m = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / det; ok = (l > -1e-6) & (m > -1e-6) & (l + m < 1 + 1e-6); z = l * az + m * bz + (1 - l - m) * cz
    for a_, b_ in zip(*np.nonzero(ok)): cells[int(i[a_]) * ny + int(j[b_])].append(float(z[a_, b_]))
block = {}      # walls near a cell, with their heights
for ax, ay, bx, by, *zz in F['walls']:
    k = max(1, int(np.hypot(bx - ax, by - ay) / .2))
    for t in np.linspace(0, 1, k + 1): block.setdefault((int((ax + (bx - ax) * t - x0) / s), int((ay + (by - ay) * t - y0) / s)), set()).add(tuple(zz))
def stand(i, j, z):
    """Where the feet come to stand in this cell, coming from height z."""
    h = [q for q in cells[i * ny + j] if z - .9 < q <= z + .5]
    if not h: return None
    q = max(h); return None if any(lo < q + 1.7 and hi > q + .1 for lo, hi in block.get((i, j), ())) else q
start = (int((-6235 - x0) / s), int((-60 - y0) / s)); seen = {}; todo = deque([(*start, stand(*start, -5.6))]); assert todo[0][2] is not None
while todo:
    i, j, z = todo.popleft(); key = (i, j, round(z))
    if key in seen: continue
    seen[key] = z
    for a_, b_ in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
        if 0 <= a_ < nx and 0 <= b_ < ny:
            q = stand(a_, b_, z)
            if q is not None and (a_, b_, round(q)) not in seen: todo.append((a_, b_, q))
got = {}
for i, j, _ in seen: got.setdefault((i, j), []).append(seen[i, j, _])
near = lambda x, y: [h for a_ in (-1, 0, 1) for b_ in (-1, 0, 1) for h in got.get((int((x - x0) / s) + a_, int((y - y0) / s) + b_), [])]
where = {k: [round(min(h), 2), round(max(h), 2)] if (h := near(*p)) else None for k, p in (NORTH | {'tunnel, south landing': SOUTH['tunnel, south landing'], 'top of the southern stairs': (-6153.8, -227)}).items()}; print('floor', len(T), 'triangles, stood on', len(got), 'cells'); print(where); assert abs(where['top of the southern stairs'][1] + 6.5) < .25; assert all(where.values()), [k for k, v in where.items() if not v]
