# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground triangles of one frozen build of the simple city, from its own tiles (far/cache/mesh.npz changes with every new build). Exact to 1 cm across, 4 mm in height."""
import gzip, json, os, pathlib, struct
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]; CITY = os.environ.get('CITY', 'far/cache/next/far-2200')      # the city of r34 (City withdrew far-2350): another one, change this line, then run.sh and above.py
def tiles(bounds, build=CITY):
    """(n, 3, 3) corners in project metres and the kind of each triangle, for the tiles that touch bounds."""
    F = ROOT / build; I = json.loads((F / 'data/index.json').read_text()); s = I['tile']; x0, y0, x1, y1 = bounds; T, K = [], []
    for name, x, y in (t[:3] for t in I['tiles']):
        if not (x0 - 5 <= x + s and x <= x1 + 5 and y0 - 5 <= y + s and y <= y1 + 5): continue
        b = gzip.decompress((F / f'tiles/{name}.tile').read_bytes()); h, = struct.unpack_from('<I', b); j = json.loads(b[4:4 + h]); n, m = j['n'], j['m']; o = 4 + h
        i = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3); q = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :3].astype(float)[i]
        T.append(np.stack([q[..., 0] / 100 - 128 + x, q[..., 1] / 100 - 128 + y, q[..., 2] / 250 - 20], -1)); K.append(np.frombuffer(b, 'u1', n, o + 10 * n)[i[:, 0]])
    return np.concatenate(T), np.array(I['kinds'])[np.concatenate(K)]
