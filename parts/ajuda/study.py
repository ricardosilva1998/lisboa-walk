# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights round the palace (2 m grid) -> cache/scan.npz, relief picture cache/relief.png.   ../belem_river/run.sh ../ajuda/study.py"""
import sys; sys.path[:0] = ['tools', 'far', 'parts/ajuda']; import guard
import pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; X0, X1, Y0, Y1, STEP = -5460, -4800, 600, 1260, 1.
def scan(kind='ground'): return np.load(HERE / 'cache/scan.npz')[kind]
def at(a, x, y): return a[np.clip(np.rint((np.asarray(y, float) - Y0)/STEP).astype(int), 0, a.shape[0]-1), np.clip(np.rint((np.asarray(x, float) - X0)/STEP).astype(int), 0, a.shape[1]-1)]
if __name__ == '__main__':
    from height import height
    if not (HERE / 'cache/scan.npz').exists():
        x, y = np.meshgrid(np.arange(X0, X1 + .1, STEP), np.arange(Y0, Y1 + .1, STEP)); g, s = height(x.ravel(), y.ravel())
        np.savez_compressed(HERE / 'cache/scan.npz', ground=g.reshape(x.shape).astype('f4'), top=s.reshape(x.shape).astype('f4'))
    g, s = scan(), scan('top'); print('ground', np.nanmin(g), np.nanmax(g), 'empty', np.isnan(g).mean(), np.isnan(s).mean())
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, osm
    A = osm.load('west')[5]; B = [q for t, q in A.values() if 'building' in t]
    for name, (x0, x1, y0, y1) in {'relief': (X0, X1, Y0, Y1), 'relief-palace': (-5180, -4880, 850, 1080)}.items():
        f, a = plt.subplots(1, 2, figsize=(26, 12)); w = (slice(int(y0-Y0), int(y1-Y0)+1), slice(int(x0-X0), int(x1-X0)+1))
        for q, h, t in ((a[0], (s - g)[w], 'top - ground'), (a[1], (g if name == 'relief' else s)[w], 'ground' if name == 'relief' else 'top')):
            i = q.imshow(h, origin='lower', extent=(x0, x1, y0, y1), vmin=np.nanpercentile(h, 1), vmax=np.nanpercentile(h, 99), cmap='turbo'); f.colorbar(i, ax=q, shrink=.7); q.set_title(t); q.grid(alpha=.3)
            for p in B:
                for r in getattr(p, 'geoms', [p]):
                    if r.geom_type == 'Polygon':
                        for e in (r.exterior, *r.interiors): q.plot(*e.xy, 'w', lw=.7)
            q.set_xlim(x0, x1); q.set_ylim(y0, y1)
        f.tight_layout(); f.savefig(HERE / f'cache/{name}.png', dpi=70); plt.close(f)
