# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map of the strip with laser heights behind it, for deciding outlines.
uv run -q --with numpy --with rasterio --with pyproj --with matplotlib python parts/belem_river/mapview.py x0 y0 x1 y1 out.png [ids]"""
import sys; sys.path.insert(0, 'tools'); import guard
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from height import height
from osm import W, N
x0, y0, x1, y1 = map(float, sys.argv[1:5]); ids = len(sys.argv) > 6
x, y = np.meshgrid(np.arange(x0, x1, 1.), np.arange(y0, y1, 1.)); g, s = height(x.ravel(), y.ravel()); s = s.reshape(x.shape)
f, a = plt.subplots(figsize=(20, 20 * (y1 - y0) / (x1 - x0))); a.imshow(np.clip(s, -11, 12), extent=(x0, x1, y0, y1), origin='lower', cmap='gray')
C = dict(building='#ff5030', railway='#00e0ff', highway='#ffe000', barrier='#ff00ff', man_made='#00ff60', natural='#20c020', landuse='#408040', leisure='#30ff30', amenity='#8888ff')
for i, w in W.items():
    p = [N[n] for n in w['nodes'] if n in N]; t = w.get('tags', {})
    if not any(x0 < q[0] < x1 and y0 < q[1] < y1 for q in p): continue
    k = next((k for k in C if k in t), None)
    if not k: continue
    a.plot(*zip(*p), color=C[k], lw=1.1, ls='--' if t.get('highway') in ('footway', 'cycleway', 'steps') else '-')
    if ids:
        q = [q for q in p if x0 < q[0] < x1 and y0 < q[1] < y1]; m = np.mean(q, 0); a.text(*m, f"{t[k][:9]} {t.get('name','')[:18]}\n{i}", color=C[k], fontsize=6, ha='center', clip_on=True)
a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_xticks(np.arange(x0, x1, 50)); a.set_yticks(np.arange(y0, y1, 50)); a.grid(alpha=.25); f.tight_layout(); f.savefig(sys.argv[5], dpi=95)
