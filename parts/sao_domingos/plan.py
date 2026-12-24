# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan picture: laser surface as grey, map outlines with ids, metres grid. uv run -q --with numpy --with pillow --with matplotlib python parts/sao_domingos/plan.py x0,x1,y0,y1 out.png"""
import json, pathlib, sys
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import study as S
x0, x1, y0, y1 = map(float, sys.argv[1].split(',')); d = json.loads((S.HERE / 'data/osm.json').read_text()); T, G = S.read('top'), S.read('ground')
f, ax = plt.subplots(figsize=(14, 14 * (y1 - y0) / (x1 - x0))); ax.imshow(T, extent=(S.X0, S.X1, S.Y0, S.Y1), origin='lower', cmap='gray', vmin=-5, vmax=45)
X, Y = np.meshgrid(np.arange(S.X0, S.X1 + .1, .5), np.arange(S.Y0, S.Y1 + .1, .5)); 
for w in d['ways']:
    t, p = w['tags'], np.array(w['p']); b = 'building' in t; 
    if not (b or 'highway' in t or t.get('barrier') or not t): continue
    ax.plot(*p.T, color='cyan' if b else 'yellow' if 'highway' in t else 'magenta', lw=.9)
    c = p.mean(0)
    if x0 < c[0] < x1 and y0 < c[1] < y1 and (b or 'highway' in t): ax.text(*c, str(w['id']) + ('\n' + t.get('name', '')[:18]) + (' ' + t.get('building:levels', '') if b else ''), color='cyan' if b else 'yellow', fontsize=6, ha='center')
for n in d['nodes']:
    if x0 < n['p'][0] < x1 and y0 < n['p'][1] < y1: ax.plot(*n['p'], 'r.', ms=3); ax.text(*n['p'], n['tags'].get('name', n['tags'].get('amenity', n['tags'].get('highway', n['tags'].get('natural', ''))))[:16], color='orange', fontsize=5)
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_xticks(np.arange(x0, x1 + 1, 10)); ax.set_yticks(np.arange(y0, y1 + 1, 10)); ax.grid(alpha=.25); plt.tight_layout(); plt.savefig(sys.argv[2], dpi=100)
