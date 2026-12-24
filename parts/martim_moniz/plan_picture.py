# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan picture of the place: far/'s ground kinds, heights from the laser, houses with map ids, map ways and points -> cache/plan-<n>.png
uv run -q --with numpy --with matplotlib python parts/martim_moniz/plan_picture.py x0 x1 y0 y1 name"""
import json, pathlib, sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
HERE = pathlib.Path(__file__).resolve().parent; R = HERE.parents[1]
x0, x1, y0, y1 = map(float, sys.argv[1:5]); name = sys.argv[5]
M = np.load(R/'far/cache/mesh.npz'); X, K = M['X'], M['K']; kinds = json.loads((R/'far/data/index.json').read_text())['kinds']
c = X[:, :, :2].mean(1); m = (c[:, 0] > x0-9) & (c[:, 0] < x1+9) & (c[:, 1] > y0-9) & (c[:, 1] < y1+9); X, K = X[m], K[m]
H = json.loads((R/'far/data/houses.json').read_text()); O = json.loads((HERE/'data/osm.json').read_text())
fig, a = plt.subplots(figsize=(20, 20*(y1-y0)/(x1-x0))); cm = plt.get_cmap('tab20')
for k in np.unique(K): a.add_collection(PolyCollection(X[K == k][:, :, :2], facecolor=cm(k % 20), alpha=.45, edgecolor='none', label=kinds[k]))
inb = lambda p: x0 < p[0] < x1 and y0 < p[1] < y1
for w in O['ways']:
    t = w['tags']; p = np.array(w['p']); q = p.mean(0)
    if 'building' in t:
        a.plot(*p.T, 'k', lw=.7)
        h = H.get('w%d' % w['id']) if isinstance(H, dict) else None
        if inb(q): a.text(*q, f"{w['id']}\n{t.get('name','')[:18]} {t.get('building:levels','')}" + (f"\n{h}" if h else ''), fontsize=5, ha='center')
    elif 'highway' in t: a.plot(*p.T, 'r', lw=.6); inb(q) and a.text(*q, t.get('name', t['highway']) + (' '+str(w['id'])), fontsize=5, color='r')
    elif 'railway' in t: a.plot(*p.T, 'b', lw=1)
    elif not w['closed'] or t.get('natural') or t.get('amenity') or t.get('leisure') or t.get('barrier'): a.plot(*p.T, 'g', lw=.7); inb(q) and a.text(*q, str({k: v for k, v in t.items() if k not in ('name:en',)})[:50], fontsize=4.5, color='g')
for n in O['nodes']:
    t = n['tags']
    if inb(n['p']) and not t.get('entrance') and not t.get('shop'): a.plot(*n['p'], 'm.', ms=3); a.text(*n['p'], next((str(t[k]) for k in ('natural','highway','amenity','man_made','historic','tourism','barrier','railway','emergency') if k in t), str(t)[:20])[:22], fontsize=4, color='m')
a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect('equal'); a.legend(fontsize=7, loc='upper left'); a.grid(alpha=.3); fig.tight_layout(); fig.savefig(HERE/f'cache/plan-{name}.png', dpi=100)
