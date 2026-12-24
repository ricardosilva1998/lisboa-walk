# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city's own houses and ground round here (tiles of FAR), read back into arrays: outlines, eaves, roof planes, streets.
Our ground is cut out of the same surface, so it meets the city at the border without a step."""
import gzip, json, struct
import numpy as np
from study import CITY, HERE, ROOT, X0, X1, Y0, Y1
FAR = (CITY / 'far').resolve()      # the frozen city of r33: our houses and ground come from here; another city: change the link, run the whole chain
KINDS = json.loads((FAR / 'data/index.json').read_text())['kinds']
def ground():
    """Triangles (n, 3, 3) and kind name of each."""
    T, K = tiles(FAR.name, True); c = T.mean(1); s = (c[:, 0] > X0) & (c[:, 0] < X1) & (c[:, 1] > Y0) & (c[:, 1] < Y1) & (np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])).sum(1) > 1e-4)      # not far/cache/mesh.npz: that changes with every new build of the city
    return T[s], K[s]
def tiles(build, kinds=False):
    """Ground triangles of one city build, read from its own tiles (far/cache/next/<build>); without kinds. Heights are exact to 4 mm."""
    R = ROOT / 'far/cache/next' / build; out, of = [], []
    for name, x, y in (t[:3] for t in json.loads((R / 'data/index.json').read_text())['tiles']):
        if x + 256 < X0 - 60 or x > X1 or y + 256 < Y0 or y > Y1: continue
        b = gzip.decompress((R / f'tiles/{name}.tile').read_bytes()); h, = struct.unpack_from('<I', b); j = json.loads(b[4:4 + h]); n, m = j['n'], j['m']; o = 4 + h
        q = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :3].astype(float)[np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3)]
        out.append(np.stack([q[..., 0] / 100 - 128 + x, q[..., 1] / 100 - 128 + y, q[..., 2] / 250 - 20], -1)); i = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3); of.append(np.frombuffer(b, 'u1', n, o + 10 * n)[i[:, 0]])
    return (np.concatenate(out), np.array(KINDS)[np.concatenate(of)]) if kinds else np.concatenate(out)
def houses():
    """{map id: (triangles (n, 3, 3), kind per triangle: 0 wall 1 tiles 2 flat 3 plain, floors)}; the city's other walls (3 plain, 4 and 5 painted lanes) become 0, its painted railings and dormer panes (6, 7) are left out"""
    out, tile = {}, 256; info = json.loads((FAR / 'data/houses.json').read_text()); ix = {t[0]: t[1:3] for t in json.loads((FAR / 'data/index.json').read_text())['tiles']}
    import sys; sys.path.insert(0, str(FAR)); from ground import X0 as FX, Y0 as FY
    for t, *_ in info['tiles']:
        x, y = FX + t // 1000 * tile, FY + t % 1000 * tile
        if x + tile < X0 or x > X1 or y + tile < Y0 or y > Y1: continue
        raw = gzip.decompress((FAR / f'tiles/{t}.house').read_bytes()); h, = struct.unpack('<I', raw[:4]); head = json.loads(raw[4:4 + h]); o = 4 + h; n, m, k = head['n'], head['m'], head['trees']
        p = np.frombuffer(raw, '<u2', 4 * n, o).reshape(-1, 4); o += 10 * n + 10 * k; o += 0 if (n + 5 * k) % 2 == 0 else 2; c = np.frombuffer(raw, 'u1', n, o); f = np.frombuffer(raw, 'u1', n, o + n); o += 2 * n + (0 if n % 2 == 0 else 2)
        idx = np.frombuffer(raw, '<u4' if n > 65535 else '<u2', m, o).reshape(-1, 3).astype(int); P = np.c_[p[:, 0] / 125 - 128 + x, p[:, 1] / 125 - 128 + y, p[:, 2] / 250 - 20]
        for key, _, a, q in head['runs']: i = idx[a:a + q]; t, kind = P[i], c[i[:, 0]] // 32; w = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); up = np.abs(w[:, 2]) < .1*np.linalg.norm(w, axis=1) + 1e-9; m = kind < 6; out[key] = t[m], np.where(up & np.isin(kind, (3, 4, 5)), 0, kind)[m], f[i[:, 0]][m]
    return out
if __name__ == '__main__':
    H = houses(); T, K = ground(); print(len(H), 'houses', len(T), 'ground triangles'); a = H['w96319696']; print('Santo António', a[0].reshape(-1, 3).min(0), a[0].reshape(-1, 3).max(0))
    assert abs(a[0][:, :, 0].mean() - 340) < 15 and abs(a[0][:, :, 1].mean() + 555) < 15
