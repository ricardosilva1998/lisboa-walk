# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city's ground as it is online (far/tiles), for the heights at our border. After parts/castle/city.py tiles().
T, K = tiles(x0, y0, x1, y1): upward triangles (n, 3, 3) in metres, kind names. Picture: uv run -q --with numpy --with pillow python parts/jose_c/cityground.py"""
import gzip, json, pathlib, struct
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
def tiles(x0, y0, x1, y1):
    index = json.loads((ROOT / 'far/data/index.json').read_text()); S = index['tile']; T, K = [], []
    for t, x, y, *_ in index['tiles']:
        if x + S < x0 or x > x1 or y + S < y0 or y > y1: continue
        raw = gzip.decompress((ROOT / f'far/tiles/{t}.tile').read_bytes()); h, = struct.unpack('<I', raw[:4]); head = json.loads(raw[4:4 + h]); n, m, o = head['n'], head['m'], 4 + h
        p = np.frombuffer(raw, '<u2', 4 * n, o).reshape(-1, 4); kind = np.frombuffer(raw, np.uint8, n, o + 10 * n); idx = np.frombuffer(raw, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3).astype(int)
        P = np.c_[p[:, 0] * .01 - S / 2 + x, p[:, 1] * .01 - S / 2 + y, p[:, 2] * .004 - 20.][idx]; ok = (P[:, :, 0].max(1) > x0) & (P[:, :, 0].min(1) < x1) & (P[:, :, 1].max(1) > y0) & (P[:, :, 1].min(1) < y1); T.append(P[ok]); K.append(kind[idx[:, 0]][ok])
    T = np.concatenate(T); K = np.array(index['kinds'])[np.concatenate(K)]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = n[:, 2] > 1e-4
    return T[up], K[up]
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    import collections, re
    O = json.loads(re.search(r'`(\[\[.*?\]\])`', (ROOT / 'docs/study/test/jose_one.md').read_text()).group(1)); X0, X1, Y0, Y1 = -160, -70, 592, 708; s = 14
    T, K = tiles(X0, Y0, X1, Y1); print(collections.Counter(K)); im = Image.new('RGB', ((X1 - X0) * s, (Y1 - Y0) * s), 'white'); d = ImageDraw.Draw(im); at = lambda p: ((p[0] - X0) * s, (Y1 - p[1]) * s)
    C = dict(asphalt='#777', sett='#a98', lane='#cb9', square='#ddb', pavement='#eec', path='#fda', green='#8b6', block='#ccd', stone='#f88', steps='#f0f')
    for t, k in zip(T, K): d.polygon([at(p) for p in t], fill=C.get(k, '#00f'), outline='#0002')
    d.line([at(p) for p in O + O[:1]], fill='#f0f', width=3)
    for i, p in enumerate(O): d.text(at(p), str(i), fill='#00c')
    im.save(ROOT / 'parts/jose_c/cache/city.png')
