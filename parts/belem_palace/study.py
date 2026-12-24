# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights and the city's loaded ground round the palace -> cache/scan.npz, cache/city.npz; relief picture cache/relief.png.   ../belem_river/run.sh ../belem_palace/study.py"""
import sys; sys.path[:0] = ['tools', 'parts/belem_river']; import guard
import pathlib, numpy as np, study as S
HERE = pathlib.Path(__file__).resolve().parent; X0, X1, Y0, Y1, STEP = -5780, -5300, -260, 160, 1.
S.X0, S.X1, S.Y0, S.Y1 = X0, X1, Y0, Y1      # its functions look at our window
def scan(kind='ground'): return np.load(HERE / 'cache/scan.npz')[kind]
def at(kind, x, y): return S.at(scan(kind), x, y)
if __name__ == '__main__':
    from height import height
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    x, y = np.meshgrid(np.arange(X0, X1 + .1, STEP), np.arange(Y0, Y1 + .1, STEP)); g, s = height(x.ravel(), y.ravel()); g, s = g.reshape(x.shape).astype('f4'), s.reshape(x.shape).astype('f4'); np.savez_compressed(HERE / 'cache/scan.npz', ground=g, top=s)
    T, K, D = S.tiles(); np.savez_compressed(HERE / 'cache/city.npz', T=T.astype('f4'), K=K); print(len(T), 'triangles', np.nanmin(g), np.nanmax(g))
    from osm import W, line
    f, a = plt.subplots(1, 2, figsize=(26, 12))
    for q, h, v, t in ((a[0], s - g, (0, 25), 'top - ground'), (a[1], g, (-9, 22), 'ground')):
        i = q.imshow(h, origin='lower', extent=(X0, X1, Y0, Y1), vmin=v[0], vmax=v[1], cmap='turbo'); f.colorbar(i, ax=q, shrink=.7); q.set_title(t)
        for w in W.values():
            if 'building' in w.get('tags', {}) or 'height' in w.get('tags', {}):
                p = line(w['id'])
                if p and X0 < p[0][0] < X1 and Y0 < p[0][1] < Y1: q.plot(*zip(*p), 'w' if q is a[0] else 'k', lw=.7)
        q.set_xlim(X0, X1); q.set_ylim(Y0, Y1)
    f.tight_layout(); f.savefig(HERE / 'cache/relief.png', dpi=70)
