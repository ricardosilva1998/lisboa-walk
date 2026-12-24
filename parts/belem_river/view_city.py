# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What stands there today: the simple city's ground by kind, neighbours' outlines, kerb heights.   ./run.sh view_city.py x0 y0 x1 y1 out.png"""
import sys; sys.path[:0] = ['tools']; import guard
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from study import HERE, outlines
x0, y0, x1, y1 = map(float, sys.argv[1:5]); d = np.load(HERE / 'cache/city.npz'); T, K = d['T'], d['K']
C = '#777777 #998877 #aa7777 #5555aa #8888cc #5555ff #ffaa00 #bbaa88 #ddcc99 #eeddcc #ffeeaa #66bb55 #bbbbbb #cc99cc #3388ff #ffffff'.split()
f, a = plt.subplots(figsize=(22, 22*(y1 - y0)/(x1 - x0))); a.add_collection(PolyCollection(T[:, :, :2], facecolors=[C[k] for k in K], edgecolors='none'))
for (n, g), c in zip(outlines().items(), 'rbmk'): a.plot(*g.exterior.xy, c, lw=1.5)
q = HERE / 'data/outline.json'
if q.exists(): a.plot(*np.array(json.loads(q.read_text()) + [json.loads(q.read_text())[0]]).T, 'g', lw=2.5)
a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_xticks(np.arange(x0, x1, 50)); a.set_yticks(np.arange(y0, y1, 20)); a.grid(alpha=.25); f.tight_layout(); f.savefig(sys.argv[5], dpi=85)
