# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The basilica in its own axes, from map and laser (2 m grid here) -> data/church.json. u = across the front, + towards the tram loop; v = along the axis, 0 = porch front, minus = inwards.
uv run -q --python 3.13 --with rasterio --with pyproj --with shapely --with numpy python parts/estrela/heights.py"""
import sys; sys.path[:0] = ['tools']
import guard, json, pathlib, numpy as np
from height import height
HERE = pathlib.Path(__file__).resolve().parent; M = json.loads((HERE / 'data/map.json').read_text()); C = np.array(M['lines']['96359439']['xy'][:-1])
porch, back = (C[5] + C[6]) / 2, (C[15] + C[16]) / 2; V = (porch - back) / np.linalg.norm(porch - back); U = np.array([V[1], -V[0]]); O = porch                # C[5], C[6]: ends of the porch front; C[15], C[16]: ends of the choir
loc = lambda p: np.stack([(np.asarray(p) - O) @ U, (np.asarray(p) - O) @ V], -1); W = lambda u, v: (O[0] + u * U[0] + v * V[0], O[1] + u * U[1] + v * V[1])
if __name__ == '__main__':
    print('origin', O, 'inwards angle', round(np.degrees(np.arctan2(*V[::-1])), 1), 'outline u v'); print(np.round(loc(C), 1).tolist())
    q = loc(C); xs, ys = np.meshgrid(np.arange(-1800, -1750, 1.), np.arange(468, 522, 1.)); vs = np.arange(12, -70, -2.); us = (-13, -8, -4, 0, 4, 8, 13); BOX = {'left tower': (-20, -8), 'right tower': (8, 20)}
    p = np.stack([xs.ravel(), ys.ravel()], 1); ax = np.array([W(u, v) for v in vs for u in us]); T = {n: np.array([[u, v] for u in np.arange(*b, 1.) for v in np.arange(-12, 3, 1.)]) for n, b in BOX.items()}
    every = [p, ax] + [np.stack(W(t[:, 0], t[:, 1]), 1) for t in T.values()]; s, top, *tz = np.split(height(*np.concatenate(every).T)[1], np.cumsum([len(e) for e in every])[:-1])      # one call: height() opens all tiles each time
    best = min((sum(np.std(s[(R >= r) & (R < r + 1)]) for r in range(3, 11)), cx, cy) for cx in np.arange(-1779, -1773, .5) for cy in np.arange(492, 499, .5) for R in [np.hypot(p[:, 0] - cx, p[:, 1] - cy)])
    c = np.array(best[1:]); R = np.hypot(*(p - c).T); print('dome middle (roundest)', c, 'u v', np.round(loc(c), 1)); prof = [[r, round(float(np.median(s[(R >= r - .5) & (R < r + .5)])), 1)] for r in range(0, 17)]; print('radius, median top', prof)
    rows = np.round(top.reshape(len(vs), -1), 1).tolist(); print('along the axis, top at u', us); [print(f'{v:5.0f}', r) for v, r in zip(vs, rows)]; tw = {}
    for (n, t), z in zip(T.items(), tz): k = z > 90; tw[n] = dict(top=round(float(z.max()), 1), middle=np.round(t[k].mean(0), 1).tolist()); print(n, tw[n], 'm2 over 90:', int(k.sum()), 'over 97:', int((z > 97).sum()))
    (HERE / 'data/church.json').write_text(json.dumps(dict(origin=O.tolist(), U=U.tolist(), V=V.tolist(), outline=np.round(q, 2).tolist(), dome=dict(uv=np.round(loc(c), 2).tolist(), xy=c.tolist(), profile=prof), towers=tw, axis=[[float(v), r] for v, r in zip(vs, rows)])))
