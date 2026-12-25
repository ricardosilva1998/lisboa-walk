# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan of the place: laser ground (colour, heights every 5 m) with the map's lines and their numbers. run.sh ../monte/plan.py out.png [x0 y0 x1 y1]"""
import json, pathlib, sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D = pathlib.Path(__file__).resolve().parent; b = (650, 330, 860, 500); v = list(map(float, sys.argv[2:6])) or [695, 335, 800, 425]; s = np.load(D / 'cache/scan.npz'); m = json.loads((D / 'cache/map.json').read_text())
f, a = plt.subplots(figsize=(22, 22 * (v[3] - v[1]) / (v[2] - v[0]))); g = s['ground']; a.imshow(g, extent=(b[0] - .5, b[2] + .5, b[1] - .5, b[3] + .5), origin='lower', cmap='terrain', vmin=66, vmax=100)
for y in np.arange(v[1], v[3], 4):
    for x in np.arange(v[0], v[2], 4): i, j = round(y - b[1]), round(x - b[0]); h, t = g[i, j], s['top'][i, j]; a.text(x, y, f'{h:.1f}' + (f'\n{t:.0f}' if t - h > 1.5 else ''), fontsize=6, ha='center', va='center', color='#222')
for k, w in m['W'].items():
    t = w['tags']; p = np.array(w['pts']); c = 'red' if 'barrier' in t else 'blue' if t.get('highway') == 'steps' else 'magenta' if 'highway' in t else 'black'; a.plot(*p.T, color=c, lw=1.6); q = p[len(p) // 2]
    if v[0] < q[0] < v[2] and v[1] < q[1] < v[3]: a.text(*q, k[-5:], color=c, fontsize=8, weight='bold')
for k, n in m['T'].items():
    t = n['tags']; q = n['p']
    if v[0] < q[0] < v[2] and v[1] < q[1] < v[3] and t: a.plot(*q[:2], 'k.', ms=4); a.text(q[0], q[1], next(iter(f'{i}={j}' for i, j in t.items() if i in ('natural', 'amenity', 'highway', 'tourism', 'historic', 'barrier', 'man_made', 'leisure')), '')[:22], fontsize=6)
a.set_xlim(v[0], v[2]); a.set_ylim(v[1], v[3]); a.set_aspect('equal'); f.tight_layout(); f.savefig(sys.argv[1], dpi=80)
