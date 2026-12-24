# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser profiles in the palace's own axes (origin main door, u along the front to the north-east, v into the building) -> printed tables for STUDY.md.
uv run -q --with rasterio --with pyproj --with numpy python parts/sao_bento/measure.py"""
import pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools'))
D = np.array([-1215.7, 235.9]); A = np.array([-1264.7, 193.3]); C = np.array([-1173.8, 286.0]); U = (C - A) / np.linalg.norm(C - A); V = np.array([-U[1], U[0]])
def xy(u, v): return D + np.multiply.outer(np.asarray(u, float), U) + np.multiply.outer(np.asarray(v, float), V)
if __name__ == '__main__':
    from height import height
    Q = {}      # name -> (points, shape); one call for all, a call opens every tile
    def ask(n, p): Q[n] = np.asarray(p, float).reshape(-1, 2), np.shape(p)[:-1]
    vs = np.arange(-48, 13, 1.); ask('stair', [xy(np.arange(-3, 3.1, 1), v) for v in vs]); ask('cheek', [xy(np.arange(-19, 20, 1.), v) for v in (-40, -36, -32, -28, -24, -21)])
    us = np.arange(-68, 70, 2.); ask('front', [xy(us, v) for v in np.arange(4, 24, 1.)]); ask('north-east side', [[xy(u, v) for v in np.arange(6, 118, 4.)] for u in (57, 60, 62, 63.5, 66)]); ask('ridge', [xy(np.arange(-14, 15, 2.), v) for v in (0, 2, 4, 8, 12)])
    t = np.linspace(0, 1, 19); w0, w1 = np.array([-1269, 189.2]), np.array([-1412.2, 317.2]); W = w1 - w0; n = np.array([W[1], -W[0]]) / np.linalg.norm(W); ask('wall', [[w0 + a * W + b * n for a in t] for b in (-4, -1.5, 0, 1.5, 4)])
    P = np.concatenate([p for p, _ in Q.values()]); g, s = height(P[:, 0], P[:, 1]); i = 0; R = {}
    for k, (p, sh) in Q.items(): R[k] = g[i:i + len(p)].reshape(sh), s[i:i + len(p)].reshape(sh); i += len(p)
    f = lambda a: ' '.join(f'{v:5.1f}' for v in a)
    print('STAIR middle, v: ground'); m = np.median(R['stair'][0], 1); print('  '.join(f'{v:.0f}:{z:.2f}' for v, z in zip(vs, m)))
    print('CHEEKS surface, u -19..19, v -40 -36 -32 -28 -24 -21'); [print(f(r)) for r in R['cheek'][1]]
    print('FRONT ROOF surface, highest over v 4..23 and over v 5..9, u:'); print(f(us)); print(f(np.nanmax(R['front'][1], 0))); print(f(np.nanmedian(R['front'][1][1:6], 0)))
    print('NORTH-EAST SIDE u 57 60 62 63.5 66, v 6..114 step 4: top, then ground'); [print(f(r)) for r in R['north-east side'][1]]; print(f(R['north-east side'][0][-1]))
    print('PEDIMENT u -14..14, v 0 2 4 8 12'); [print(f(r)) for r in R['ridge'][1]]
    print('WALL on Calçada da Estrela, uphill; offsets -4 -1.5 0 1.5 4 m (plus = garden side): top, ground'); [print(f(a), '|', f(b)) for a, b in zip(R['wall'][1], R['wall'][0])]
