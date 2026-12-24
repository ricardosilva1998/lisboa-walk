# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Working map: laser ground and top minus ground with map lines and ids.   run.sh ../arte_antiga/relief.py <place> [x0 y0 x1 y1]  -> <place>/cache/relief.png"""
import sys; from area import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
p = sys.argv[1]; (W, T, R), g, s = load(p); b = BOX[p]; v = tuple(map(float, sys.argv[2:6])) or b
C = dict(building='w', railway='#00e0ff', highway='#ffe000', barrier='#ff00ff', leisure='#30ff30', amenity='#8888ff', historic='#ff8800')
f, A = plt.subplots(1, 2, figsize=(26, 26 * (v[3] - v[1]) / (v[2] - v[0]) / 2 + 1)); sub = sample(p, g, *[q.ravel() for q in np.meshgrid(np.linspace(v[0], v[2], 80), np.linspace(v[1], v[3], 80))])
for a, h, lim, name in ((A[0], g, np.nanpercentile(sub, (1, 99)), 'ground z'), (A[1], s - g, (0, 25), 'top minus ground')):
    i = a.imshow(h, origin='lower', extent=(b[0], b[2], b[1], b[3]), vmin=lim[0], vmax=lim[1], cmap='turbo'); f.colorbar(i, ax=a, shrink=.7); a.set_title(name)
    for n, w in W.items():
        k = next((k for k in C if k in w['tags']), None)
        if k: a.plot(*zip(*w['pts']), color=C[k] if a is A[1] else 'k', lw=.7)
        if k in ('building', 'leisure', 'historic') and a is A[1]:
            c = np.mean(w['pts'], 0)
            if v[0] < c[0] < v[2] and v[1] < c[1] < v[3]: a.text(*c, n, fontsize=6, color='w', ha='center')
    a.set_xlim(v[0], v[2]); a.set_ylim(v[1], v[3]); a.grid(alpha=.3)
f.tight_layout(); f.savefig(ROOT / 'parts' / p / 'cache/relief.png', dpi=75)
