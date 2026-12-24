# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights, the simple city's loaded ground and the neighbours' floors round here -> cache/scan.npz, cache/city.npz.   ./run.sh study.py"""
import sys; sys.path[:0] = ['tools']; import guard
import gzip, json, pathlib, struct
import numpy as np, shapely
from shapely.geometry import Polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
X0, X1, Y0, Y1, STEP = -6260, -4900, -560, -120, 1.
def scan(kind='ground'): return np.load(HERE / 'cache/scan.npz')[kind]
def at(a, x, y):      # bilinear
    i, j = np.clip((np.asarray(y, float) - Y0)/STEP, 0, a.shape[0] - 1.001), np.clip((np.asarray(x, float) - X0)/STEP, 0, a.shape[1] - 1.001); k, l = i.astype(int), j.astype(int); u, v = i - k, j - l
    return a[k, l]*(1-u)*(1-v) + a[k+1, l]*u*(1-v) + a[k, l+1]*(1-u)*v + a[k+1, l+1]*u*v
def tiles():
    """Ground the page really loads (far/tiles/*.tile, not mesh.npz): triangles (n, 3, 3) and kind of each."""
    D = json.loads((ROOT / 'far/data/index.json').read_text()); S = D['tile']; T, K = [], []
    for t in D['tiles']:
        if t[1] + S < X0 or t[1] > X1 or t[2] + S < Y0 or t[2] > Y1: continue
        b = gzip.decompress((ROOT / f'far/tiles/{t[0]}.tile').read_bytes()); h = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4 + h]); n, m = j['n'], j['m']; o = 4 + h
        p = np.frombuffer(b, '<u2', 4*n, o).reshape(-1, 4); i = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12*n).reshape(-1, 3); k = np.frombuffer(b, 'u1', n, o + 10*n)
        q = p[i].astype(float); T.append(np.stack([q[..., 0]/100 - 128 + t[1], q[..., 1]/100 - 128 + t[2], q[..., 2]/250 - 20], -1)); K.append(k[i[:, 0]])
    return np.concatenate(T), np.concatenate(K), D
def outlines(names=('maat', 'padrao', 'ccb', 'cordoaria')): return {k: Polygon(json.loads((ROOT / f'parts/{k}/place.json').read_text())['outline']).buffer(0) for k in names}
if __name__ == '__main__':
    from height import height
    x, y = np.meshgrid(np.arange(X0, X1 + .1, STEP), np.arange(Y0, Y1 + .1, STEP)); g, s = height(x.ravel(), y.ravel()); np.savez_compressed(HERE / 'cache/scan.npz', ground=g.reshape(x.shape).astype('f4'), top=s.reshape(x.shape).astype('f4'))
    T, K, D = tiles(); np.savez_compressed(HERE / 'cache/city.npz', T=T.astype('f4'), K=K); print(len(T), 'triangles', np.unique(K, return_counts=True), {k: v for k, v in D.items() if k != 'tiles'}.__repr__()[:900])
