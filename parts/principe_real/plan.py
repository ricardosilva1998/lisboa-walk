# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""docs/city/principe-real-plan.png: laser heights from above with outlines and trees.  uv run -q --with numpy --with matplotlib --with pillow python parts/principe_real/plan.py"""
import json, pathlib, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.patheffects as pe
HERE = pathlib.Path(__file__).resolve().parent; S = np.load(HERE / 'data/scan.npz'); G, T, B = S['ground'], S['surface'], S['box']; O = json.loads((HERE / 'data/map.json').read_text()); gy, gx = np.gradient(T); sh = np.clip(.75 + (gy - gx) / np.sqrt(1 + gx * gx + gy * gy) * .33, .3, 1.05)
f = plt.figure(figsize=(12, 12 * (B[3] - B[2]) / (B[1] - B[0]))); a = f.add_axes([0, 0, 1, 1]); base = plt.get_cmap('YlGnBu_r')((G - 15) / 60)[..., :3] * .5 + .5; base = np.where((T - G > 2.5)[..., None], base * [1, .86, .76], base); a.imshow(np.clip(base * sh[..., None], 0, 1), origin='lower', extent=(B[0], B[1], B[2], B[3]))
halo = [pe.withStroke(linewidth=2.2, foreground='white')]; t = lambda x, y, s, fs=6, c='k': a.text(x, y, s, fontsize=fs, color=c, ha='center', va='center', path_effects=halo, clip_on=True)
c = a.contour(np.arange(B[0], B[1]), np.arange(B[2], B[3]), G, levels=np.arange(16, 72, 4), colors='#35557a', linewidths=.6); a.clabel(c, fontsize=7, fmt='%d'); seen = set()
for w in O['ways']:
    g, l = w['tags'], np.array(w['line']); n = g.get('name') or g.get('addr:housename'); m = l.mean(0)
    if 'building' in g: a.plot(*l.T, 'k', lw=.5); n and t(*m, n[:28], 5.5, '#922b21')
    elif g.get('leisure') or g.get('landuse') or g.get('natural'): a.plot(*l.T, color='#1e8449', lw=1); n and t(*m, n[:30], 7, '#145a32')
    elif 'highway' in g: a.plot(*l.T, color='#b9770e', lw=.7); n and n not in seen and t(*l[len(l) // 2], n[:34], 6, '#6e2c00'); seen.add(n)
    elif g.get('railway') == 'tram': a.plot(*l.T, 'r', lw=1.2)
for p in O['points']:
    if p['tags'].get('natural') == 'tree': a.plot(*p['at'], '.', color='#1e8449', ms=3)
for x in range(-850, -480, 50): t(x, B[2] + 4, str(x), 7)
for y in range(400, 720, 50): t(B[0] + 9, y, str(y), 7)
a.set_xlim(B[0], B[1]); a.set_ylim(B[2], B[3]); a.axis('off'); t(-670, B[3] - 4, 'Príncipe Real: laser heights (z over Rossio road). Sources: DGT, CC BY 4.0; © OpenStreetMap contributors', 7); f.savefig(HERE.parents[1] / 'docs/city/principe-real-plan.png', dpi=130)
