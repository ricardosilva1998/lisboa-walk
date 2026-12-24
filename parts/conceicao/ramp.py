# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The last 6 m of our floor towards Praça do Comércio run onto the height their edge has in the page, like a lowered crossing (picture parts/sky/shots/109: 13 cm of open edge across Rua da Prata).
Their near.js has corners only every few metres on that line, so their road climbs there where ours follows the kerb. Later near.js with dense() lays its edge onto ours: then this changes nothing.
Works on the finished files, triangle by triangle, so nothing else moves: uv run -q --with numpy python parts/conceicao/ramp.py        ONCE after build.py (a second time is refused)"""
import json, pathlib, struct, numpy as np
R = pathlib.Path(__file__).resolve().parents[2]; LONG = 6.; TYPE = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
LIFT = dict(steel=.008, groove=.0048, white=.004)      # what lies on the road keeps its distance to it
# place: edge y, west and east end, then (x, height) of their edge in the page with near.js of 23 December 16:40 on far-2200 (borders.mjs, 6 cm beyond the line)
ZONES = dict(rua_comercio_east=(-608., 95.9, 107.05, [(95.9, -6.068), (96.4, -6.065), (97, -6.051), (98, -6.028), (99, -6.005), (100, -5.982), (101, -5.959), (102, -5.936), (102.5, -5.924), (104, -5.916), (105.5, -5.908), (106.5, -5.903), (106.6, -5.885), (107.05, -5.830)]),
             rua_comercio_west=(-607., -52.45, -37.7, [(-52.45, -5.946), (-50, -5.944), (-48.75, -5.946), (-48.5, -5.99), (-48.2, -6.077), (-42.2, -6.077), (-42, -6.070), (-41, -6.035), (-40, -6.001), (-39, -5.966), (-38.5, -5.949), (-37.7, -5.952)]))
def moved(p, zone):      # p: x, y, z; the same rule for every kind of face, so kerb, road and rails stay together. East of x 106 it fades out: there our strip of pavement goes on south to y -618. West of x 95.9 it does nothing: borders.mjs gives their corner at (95.7, -607.9) the road's height, the page the pavement's (seen in a picture: lowering ours opened a gap)
    y0, a, b, edge = zone; x, y, z = p[..., 0], p[..., 1], p[..., 2]; w = np.where((x >= a - .01) & (x <= b + .01), np.clip(1 - (y - y0) / LONG, 0, 1) * np.where(y0 == -608, np.clip(107 - x, 0, 1) * np.clip((x - 95.9) / .5, 0, 1), 1), 0); return z + w * (np.interp(x, *np.array(edge).T) - z)
def cut(poly, k, at):      # a polygon into its two sides of the line [k] = at
    out = []
    for s in (1, -1):
        q = []
        for i in range(len(poly)):
            p, n = poly[i], poly[(i + 1) % len(poly)]; d, e = s * (p[k] - at), s * (n[k] - at)
            if d >= 0: q.append(p)
            if d * e < 0: q.append(p + (n - p) * d / (d - e))
        if len(q) > 2: out.append(q)
    return out
def under(V, wide, zone):      # a sheet of road 3 cm below the road and 30 cm beyond both kerbs and the border: through hairline cracks one sees road, not the bright sky. Only in part.glb, nobody walks on it
    y0, _, _, edge = zone; a, b = (95.6, 102.6) if y0 == -608 else (-48.8, -41.8); X = np.linspace(a, b, 15); Y = y0 - .3 + np.linspace(0, 6.3, 13); near = (abs(V[:, 2] - y0) < 12) & (V[:, 0] > a - 3) & (V[:, 0] < b + 3); uv = slice(wide[-2], wide[-1]); M = np.c_[V[near][:, [0, 2]], np.ones(near.sum())]
    fit, *_ = np.linalg.lstsq(M, V[near][:, uv], rcond=None); assert abs(M @ fit - V[near][:, uv]).max() < .02, 'the road picture does not lie flat'
    def at(x, y): v = np.median(V[near], 0); k = np.argmin(np.hypot(V[near][:, 0] - x, V[near][:, 2] - max(y, y0))); v[0], v[1], v[2] = x, moved(np.array((x, y, V[near][k, 1])), zone) - .03, y; v[uv] = np.array((x, y, 1)) @ fit; return v
    G = [[at(x, y) for x in X] for y in Y]; return [c for i in range(12) for k in range(14) for c in (G[i][k], G[i][k + 1], G[i + 1][k + 1], G[i][k], G[i + 1][k + 1], G[i + 1][k])]
def ramp(file, zone):
    b = file.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; y0, xa, xb, _ = zone; sheet = file.name == 'part.glb'
    assert not j['asset'].get('extras', {}).get('ramp'), f'{file} has its ramp already'; j['asset'].setdefault('extras', {})['ramp'] = True
    raw = lambda v: B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]; new = {}
    def read(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(TYPE[a['componentType']]); c = WIDE[a['type']]; return np.ndarray((a['count'], c), t, raw(v), a.get('byteOffset', 0), (v.get('byteStride') or c * t.itemsize, t.itemsize)).copy()
    was = made = 0
    for p in (p for m in j['meshes'] for p in m['primitives']):
        if j['materials'][p['material']]['name'].endswith('shell'): continue
        names = list(p['attributes']); A = [read(p['attributes'][k]) for k in names]; at = names.index('POSITION'); assert at == 0; I = read(p['indices']).reshape(-1, 3); P = A[0]; x, y = P[:, 0], -P[:, 2]
        near = ((x[I].max(1) > xa) & (x[I].min(1) < xb) & (y[I].min(1) < y0 + LONG - 1e-4)); 
        if not near.any(): continue
        wide = np.cumsum([0] + [a.shape[1] for a in A]); V = np.concatenate([a.astype(float) for a in A], 1); V[:, 2] *= -1; out = []      # column 1 height, column 2 y
        for t in I[near]:
            polys = [list(V[t])]
            for k, lines in ((2, y0 + np.arange(.5, LONG + .1, .5)), (0, np.arange(np.ceil(xa), xb, .5))):      # every 50 cm, or the rails sink into the road
                for at_ in lines: polys = [r for q in polys for r in (cut(q, k, at_) if min(v[k] for v in q) < at_ - 1e-4 and max(v[k] for v in q) > at_ + 1e-4 else [q])]
            out += [c for q in polys for i in range(1, len(q) - 1) for c in (q[0], q[i], q[i + 1])]
        out = np.array(out); tri = out.reshape(-1, 3, out.shape[1]); flat = lambda: np.linalg.norm(np.cross(tri[:, 1, :3] - tri[:, 0, :3], tri[:, 2, :3] - tri[:, 0, :3]), axis=1); tri = tri[flat() > 1e-7]; out = tri.reshape(-1, out.shape[1])
        lift = next((v for k, v in LIFT.items() if j['materials'][p['material']]['name'].endswith(k)), 0); out[:, 1] = moved(out[:, [0, 2, 1]] - (0, 0, lift), zone) + lift
        if sheet and j['materials'][p['material']]['name'].endswith('floor_asphalt'): out = np.concatenate([out, under(V, wide, zone)])
        out[:, 2] *= -1; was += int(near.sum()); made += len(tri); N = len(P); used = I[~near]
        for k, i, a, lo, hi in zip(names, p['attributes'].values(), A, wide, wide[1:]):
            q = out[:, lo:hi]; new[i] = np.concatenate([a, (q if a.dtype == np.float32 else np.round(q)).astype(a.dtype)])
        new[p['indices']] = np.concatenate([used, N + np.arange(len(out)).reshape(-1, 3)]).astype(np.uint32).reshape(-1, 1)
    views, data = [], bytearray(); keep = lambda v, d: (data.extend(b'\0' * (-len(data) % 4)), views.append({**v, 'byteOffset': len(data), 'byteLength': len(d)}), data.extend(d), len(views) - 1)[-1]; done = {}
    for i, a in enumerate(j['accessors']):
        v = dict(j['bufferViews'][a['bufferView']])
        if i in new:
            q = new[i]; pad = -q.shape[1] * q.itemsize % 4; d = np.concatenate([np.frombuffer(q.tobytes(), np.uint8).reshape(len(q), -1), np.zeros((len(q), pad), np.uint8)], 1).tobytes()
            if 'POSITION' in a or 'min' in a: a['min'], a['max'] = q.min(0).tolist(), q.max(0).tolist()
            a['count'] = len(q); a.pop('byteOffset', None); v.pop('byteStride', None); v |= {'byteStride': q.shape[1] * q.itemsize + pad} if a['type'] != 'SCALAR' else {}; a['bufferView'] = keep(v, d)
        else: k = a['bufferView']; done[k] = done.get(k) if k in done else keep(v, raw(v)); a['bufferView'] = done[k]
    for im in j.get('images', []): v = dict(j['bufferViews'][im['bufferView']]); im['bufferView'] = keep(v, raw(v))
    j['bufferViews'] = views; data += b'\0' * (-len(data) % 4); j['buffers'] = [{'byteLength': len(data)}]; t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' ' * (-len(t) % 4)
    file.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(data)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(data), b'BIN\0') + data); print(file.relative_to(R), was, 'faces became', made)
def feet(file, zone):      # the fronts beside it stand on the new floor
    L = json.loads(file.read_text())
    for f in L:
        a, b = np.array(f['a']), np.array(f['b']); u = (b - a) / np.linalg.norm(b - a); q = np.array((u[1], -u[0])) * .4; old = list(f['z'])
        for i, t in enumerate((.03, .27, .5, .73, .97)): x, y = a + (b - a) * t + q; f['z'][i] = round(float(moved(np.array((x, y, f['z'][i])), zone)), 2) if y >= zone[0] else f['z'][i]
        if old != f['z']: print(' ', f['id'], old, '->', f['z'])
    file.write_text(json.dumps(L, ensure_ascii=False, separators=(',', ':')))
if __name__ == '__main__':
    for q, zone in ZONES.items():
        for f in ('floor.glb', 'part.glb'): ramp(R / 'parts' / q / f, zone)
        feet(R / 'parts' / q / 'data/houses.json', zone)
