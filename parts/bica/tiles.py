# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground triangles the page really loads (far/tiles), with their kind of surface. Not far/cache/mesh.npz: that belongs to whatever build of the simple city ran last, up to 2 m off and cut into other triangles."""
import functools, gzip, json, os, struct
import numpy as np
from study import ROOT, X0, X1, Y0, Y1
ALECRIM = ROOT / os.environ.get('ALECRIM', 'parts/alecrim/place.json')          # ALECRIM=parts/alecrim/cache/r33set/place.json: against the neighbour's outline to come
@functools.cache
def ground():
    """Triangles (n, 3, 3) and kind name of each."""
    far = ROOT / os.environ.get('CITY', 'far')          # CITY=far/cache/next/far: fitted to the build to come
    ix = json.loads((far / 'data/index.json').read_text()); S = ix['tile']; T, K = [], []
    for t, x, y, *_ in ix['tiles']:
        if x + S < X0 - 20 or x > X1 + 20 or y + S < Y0 - 20 or y > Y1 + 20: continue          # x, y: the lower corner
        raw = gzip.decompress((far / f'tiles/{t}.tile').read_bytes()); h, = struct.unpack('<I', raw[:4]); n = json.loads(raw[4:4 + h])['n']; o = 4 + h          # as groundOf() in far/tiles.js
        p = np.frombuffer(raw, '<u2', 4*n, o).reshape(-1, 4); kind = np.frombuffer(raw, 'u1', n, o + 10*n); i = np.frombuffer(raw, '<u4' if n > 65535 else '<u2', offset=o + 12*n).reshape(-1, 3).astype(int)
        T.append(np.c_[p[:, 0]*.01 + x - S/2, p[:, 1]*.01 + y - S/2, p[:, 2]*.004 - 20][i]); K.append(kind[i[:, 0]])
    T, K = np.concatenate(T), np.concatenate(K); c = T.mean(1); m = (c[:, 0] > X0) & (c[:, 0] < X1) & (c[:, 1] > Y0) & (c[:, 1] < Y1); return T[m], np.array(ix['kinds'])[K[m]]
