# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city's own houses and ground round here (far/tiles, far/cache/mesh.npz), read back into arrays: outlines, eaves, roof planes, streets.
Our ground is cut out of the same surface, so it meets the city at the border without a step."""
import gzip, json, struct
import numpy as np
from study import HERE, ROOT, X0, X1, Y0, Y1
KINDS = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']
def ground():
    """Triangles (n, 3, 3) and kind name of each."""
    M = np.load(ROOT / 'far/cache/mesh.npz'); X = M['X']; c = X.mean(1); s = (c[:, 0] > X0) & (c[:, 0] < X1 + 30) & (c[:, 1] > Y0) & (c[:, 1] < Y1)
    return X[s].astype(float), np.array(KINDS)[M['K'][s]]
def houses():
    """{map id: (triangles (n, 3, 3), kind per triangle: 0 wall 1 tiles 2 flat 3 plain, floors)}"""
    out, tile = {}, 256; info = json.loads((ROOT / 'far/data/houses.json').read_text()); ix = {t[0]: t[1:3] for t in json.loads((ROOT / 'far/data/index.json').read_text())['tiles']}
    import sys; sys.path.insert(0, str(ROOT / 'far')); from ground import X0 as FX, Y0 as FY
    for t, *_ in info['tiles']:
        x, y = FX + t // 1000 * tile, FY + t % 1000 * tile
        if x + tile < X0 or x > X1 or y + tile < Y0 or y > Y1: continue
        raw = gzip.decompress((ROOT / f'far/tiles/{t}.house').read_bytes()); h, = struct.unpack('<I', raw[:4]); head = json.loads(raw[4:4 + h]); o = 4 + h; n, m, k = head['n'], head['m'], head['trees']
        p = np.frombuffer(raw, '<u2', 4 * n, o).reshape(-1, 4); o += 10 * n + 10 * k; o += 0 if (n + 5 * k) % 2 == 0 else 2; c = np.frombuffer(raw, 'u1', n, o); f = np.frombuffer(raw, 'u1', n, o + n); o += 2 * n + (0 if n % 2 == 0 else 2)
        idx = np.frombuffer(raw, '<u4' if n > 65535 else '<u2', m, o).reshape(-1, 3).astype(int); P = np.c_[p[:, 0] / 125 - 128 + x, p[:, 1] / 125 - 128 + y, p[:, 2] / 250 - 20]
        kind = c // 32; kind[np.isin(kind, (4, 5))] = 0      # walls with painted windows (far/houses.py KIND) are walls: without this they stay standing in front of our own fronts
        for key, _, a, q in head['runs']: i = idx[a:a + q]; out[key] = P[i], kind[i[:, 0]], f[i[:, 0]]
    return out
if __name__ == '__main__':
    H = houses(); T, K = ground(); print(len(H), 'houses', len(T), 'ground triangles'); a = H['w96319696']; print('Santo António', a[0].reshape(-1, 3).min(0), a[0].reshape(-1, 3).max(0))
    assert abs(a[0][:, :, 0].mean() - 340) < 15 and abs(a[0][:, :, 1].mean() + 555) < 15
