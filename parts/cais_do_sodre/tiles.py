# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city as the walk sees it (far/tiles.js): it hides ground by whole triangles and houses as a whole, each by its middle. Read by plan.py, for an outline without gaps."""
import gzip, json, pathlib, struct
import numpy as np
FAR = pathlib.Path(__file__).resolve().parents[2] / 'far'; INDEX = json.loads((FAR / 'data/index.json').read_text()); S = INDEX['tile']
def _open(f): raw = gzip.decompress(f.read_bytes()); h = struct.unpack('<I', raw[:4])[0]; return raw, json.loads(raw[4:4 + h]), 4 + h
def read(b):
    """b: x0, y0, x1, y1. -> ground triangles (n, 3, 3), their kinds, {house id: [middles]}, {house id: highest z}"""
    X, K, M, top = [], [], {}, {}
    for i, x, y, *_ in INDEX['tiles']:
        if x > b[2] or x + S < b[0] or y > b[3] or y + S < b[1]: continue
        raw, h, o = _open(FAR / f'tiles/{i}.tile'); n = h['n']; p = np.frombuffer(raw, np.uint16, 4 * n, o).reshape(-1, 4).astype(float); k = np.frombuffer(raw, np.uint8, n, o + 10 * n); idx = np.frombuffer(raw, np.uint32 if n > 65535 else np.uint16, offset=o + 12 * n)
        X.append(np.c_[p[:, 0] / 100 - S / 2 + x, p[:, 1] / 100 - S / 2 + y, p[:, 2] * .004 - 20][idx].reshape(-1, 3, 3)); K.append(k[idx][::3])
        f = FAR / f'tiles/{i}.house'
        if not f.exists(): continue
        raw, h, o = _open(f); n = h['n']; p = np.frombuffer(raw, np.uint16, 4 * n, o).reshape(-1, 4).astype(float); o += 10 * n + 10 * h['trees']; o += 2 * (o % 4 > 0); o += 2 * n + 2 * (n % 2); idx = np.frombuffer(raw, np.uint32 if n > 65535 else np.uint16, h['m'], o)
        for way, mid, a, c in h['runs']: M.setdefault(str(way), []).append(tuple(mid)); top[str(way)] = p[idx[3 * a:3 * (a + c)], 2].max() * .004 - 20      # mid: middle of the footprint, by which the page hides a house (far/tiles.js, siftHouses; far/middles.py), not the average of its corners
    return np.concatenate(X), np.concatenate(K), M, top
def houses(ids, b):
    """-> {house id: its triangles (n, 3, 3)} from the tiles that touch b (x0, y0, x1, y1)."""
    M = {}
    for i, x, y, *_ in INDEX['tiles']:
        f = FAR / f'tiles/{i}.house'
        if x > b[2] or x + S < b[0] or y > b[3] or y + S < b[1] or not f.exists(): continue
        raw, h, o = _open(f); n = h['n']; p = np.frombuffer(raw, np.uint16, 4 * n, o).reshape(-1, 4).astype(float); o += 10 * n + 10 * h['trees']; o += 2 * (o % 4 > 0); o += 2 * n + 2 * (n % 2); idx = np.frombuffer(raw, np.uint32 if n > 65535 else np.uint16, h['m'], o)
        for way, _, a, c in h['runs']:
            if str(way) in ids: M.setdefault(str(way), []).append(np.c_[p[:, 0] / 125 - S / 2 + x, p[:, 1] / 125 - S / 2 + y, p[:, 2] * .004 - 20][idx[3 * a:3 * (a + c)]].reshape(-1, 3, 3))
    return {k: np.concatenate(v) for k, v in M.items()}
def heights(T, pts):
    """Height of the highest of the flat triangles T under each point (x, y); nan where there is none."""
    a, u, v = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; d = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; q = np.abs(d) > 1e-6; a, u, v, d = a[q], u[q], v[q], d[q]; r = []
    for p in np.asarray(pts, float):
        w = p[:2] - a[:, :2]; s = (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / d; t = (u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]) / d; m = (s > -1e-6) & (t > -1e-6) & (s + t < 1 + 1e-6); r.append((a[m, 2] + s[m] * u[m, 2] + t[m] * v[m, 2]).max() if m.any() else np.nan)
    return np.array(r)
