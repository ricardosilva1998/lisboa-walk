# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Steps beside a lane that should have a low wall: found in a place's own floor model. -> data/<name>.json like edge.py, for edge() in shapes.js.
uv run -q --with numpy --with pillow python parts/stairs/ledges.py <name> <file.glb> <floor names, regex> <picture.png or -> "x,y" "x,y" ...      looks 4 m round every point; seconds, small"""
import json, pathlib, re, struct, sys
import numpy as np
T = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
def floors(path, pattern):
    """triangles of every mesh whose material fits, (n, 3, 3) in city metres"""
    b = pathlib.Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); b = b[28 + n:]; out = []
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; w = v.get('byteStride') or t.itemsize * k; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        d = np.ndarray((a['count'], k), t, b, o, (w, t.itemsize)).astype(float); return np.maximum(d / np.iinfo(t).max, -1) if a.get('normalized') else d
    def local(d):
        if 'matrix' in d: return np.array(d['matrix'], float).reshape(4, 4).T
        x, y, z, w = d.get('rotation', (0, 0, 0, 1)); M = np.eye(4); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(d.get('scale', (1, 1, 1))); M[:3, 3] = d.get('translation', (0, 0, 0)); return M
    def go(i, M):
        d = j['nodes'][i]; M = M @ local(d)
        for p in j['meshes'][d['mesh']]['primitives'] if 'mesh' in d else []:
            if not re.search(pattern, j['materials'][p['material']]['name']): continue
            P = acc(p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3]; I = acc(p['indices']).astype(int).ravel() if 'indices' in p else np.arange(len(P)); out.append(np.c_[P[:, 0], -P[:, 2], P[:, 1]][I].reshape(-1, 3, 3))
        for c in d.get('children', []): go(c, M)
    for i in j['scenes'][j.get('scene', 0)]['nodes']: go(i, np.eye(4))
    return np.concatenate(out)
def heights(tri, x0, y0, n, step):
    Z = np.full((n, n), np.nan); x1, y1 = x0 + n * step, y0 + n * step; lo, hi = tri[..., :2].min(1), tri[..., :2].max(1)
    for t in tri[(hi[:, 0] > x0) & (lo[:, 0] < x1) & (hi[:, 1] > y0) & (lo[:, 1] < y1)]:
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t; d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(d) < 1e-9: continue
        i0, i1 = (int(np.clip(v, 0, n)) for v in ((min(ax, bx, cx) - x0) / step, (max(ax, bx, cx) - x0) / step + 1)); j0, j1 = (int(np.clip(v, 0, n)) for v in ((min(ay, by, cy) - y0) / step, (max(ay, by, cy) - y0) / step + 1)); X, Y = np.meshgrid(x0 + (np.arange(i0, i1) + .5) * step, y0 + (np.arange(j0, j1) + .5) * step)
        u = ((X - ax) * (cy - ay) - (cx - ax) * (Y - ay)) / d; v = ((bx - ax) * (Y - ay) - (X - ax) * (by - ay)) / d; q = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); S = Z[j0:j1, i0:i1]; z = az + u * (bz - az) + v * (cz - az); S[q] = np.fmax(S[q], z[q])
    return Z
def trace(big, tri, least=1.):
    """cells with a step -> lines with the height on both sides every 30 cm"""
    left = {(round(a * 20), round(b * 20)) for _, a, b in big}; out = []; near = lambda c: sorted((q for q in left if max(abs(q[0] - c[0]), abs(q[1] - c[1])) <= 5), key=lambda q: (q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2)
    while left:
        L = [left.pop()]
        for end in (-1, 0):
            while (q := near(L[end])): left.discard(q[0]); L.insert(0, q[0]) if end == 0 else L.append(q[0])
        P = np.array(L) / 20; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        if np.hypot(*(P[-1] - P[0])) < least: continue
        P = np.stack([np.convolve(np.pad(P[:, k], 4, 'edge'), np.ones(9) / 9, 'valid') for k in (0, 1)], 1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; D = np.linspace(0, s[-1], max(2, round(s[-1] / .3)) + 1); C = np.c_[np.interp(D, s, P[:, 0]), np.interp(D, s, P[:, 1])]
        u = np.gradient(C, axis=0); u /= np.hypot(*u.T)[:, None]; N = np.c_[-u[:, 1], u[:, 0]]; x0, y0 = C.min(0) - 1; n = int((C.max(0) - C.min(0)).max() / .05) + 41; Z = heights(tri, x0, y0, n, .05)
        def at(d): q = ((C + N * d - (x0, y0)) / .05).astype(int); return Z[q[:, 1], q[:, 0]]
        sides = [np.nanmedian([at(s_ * d) for d in (.2, .25, .3)], 0) for s_ in (1, -1)]; ok = np.isfinite(sides[0]) & np.isfinite(sides[1])
        if ok.sum() < 3: continue
        sides = [np.interp(D, D[ok], v[ok]) for v in sides]; left_high = np.median(sides[0] - sides[1]) > 0; hi, lo = sides if left_high else sides[::-1]
        out.append(dict(line=C.round(2).tolist(), top=np.maximum(hi, lo).round(2).tolist(), foot=np.minimum(hi, lo).round(2).tolist(), high='l' if left_high else 'r'))
    return out
if __name__ == '__main__':
    name, path, pattern, pic = sys.argv[1:5]; pts = [tuple(float(v) for v in p.split(',')) for p in sys.argv[5:]]; tri = floors(path, pattern); S, R = .1, 4.; n = int(2 * R / S); tiles = []
    for x, y in pts:
        Z = heights(tri, x - R, y - R, n, S); dx, dy = np.abs(np.diff(Z, axis=1)), np.abs(np.diff(Z, axis=0)); big = [(float(d), x - R + (i + .5) * S, y - R + (j + .5) * S) for d_, a in ((dx, 1), (dy, 0)) for j, i in np.argwhere((d_ > .18) & (d_ < 1.6)) for d in [d_[j, i]]]
        print((x, y), f'z {np.nanmin(Z):.2f} to {np.nanmax(Z):.2f}, bare {np.isnan(Z).mean():.0%},', len(big), 'cells with a step', f'{min(b[0] for b in big):.2f} to {max(b[0] for b in big):.2f}' if big else ''); tiles.append((x, y, Z, big))
    every = {(round(b * 20), round(c * 20)): (a, b, c) for *_, big in tiles for a, b, c in big}; walls = trace(list(every.values()), tri); (pathlib.Path(__file__).parent / 'data' / f'{name}.json').write_text(json.dumps(walls))
    for e in walls: h = np.subtract(e['top'], e['foot']); print('edge from', e['line'][0], 'to', e['line'][-1], f'high side {e["high"]}, {h.min():.2f} to {h.max():.2f} m')
    if pic != '-':
        from PIL import Image, ImageDraw
        k = 5; W = Image.new('RGB', (4 * (n * k + 10), -(-len(tiles) // 4) * (n * k + 30)), 'white')
        for m, (x, y, Z, big) in enumerate(tiles):
            lo, hi = np.nanmin(Z), np.nanmax(Z); g = np.where(np.isnan(Z), 0, 60 + 195 * (Z - lo) / max(hi - lo, .01)).astype(np.uint8); c = np.stack([g, g, np.where(np.isnan(Z), 120, g)], 2); im = Image.fromarray(c[::-1]).resize((n * k, n * k), 0); d = ImageDraw.Draw(im)
            for h, a, b in big: u, v = (a - x + R) / S * k, n * k - (b - y + R) / S * k; d.ellipse((u - 2, v - 2, u + 2, v + 2), fill=(255, int(255 * max(0, 1 - h)), 0))
            for q in range(-3, 4):
                for w in range(-3, 4):
                    z = Z[int((R + w) / S), int((R + q) / S)]
                    if z == z: d.text(((R + q) / S * k - 10, n * k - (R + w) / S * k - 5), f'{z:.1f}', fill=(0, 90, 255))
            o = (m % 4 * (n * k + 10), m // 4 * (n * k + 30)); W.paste(im, (o[0], o[1] + 18)); ImageDraw.Draw(W).text((o[0] + 4, o[1] + 2), f'({x}, {y})', fill='black')
        W.save(pic)
