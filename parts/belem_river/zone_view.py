# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Close plan of the loaded ground by kind with map lines and laser contours.   ./run.sh zone_view.py x0 y0 x1 y1 out.png"""
import sys, json
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from study import HERE, scan, X0, Y0, STEP
import osm
x0, y0, x1, y1 = map(float, sys.argv[1:5]); d = np.load(HERE / 'cache/city.npz'); T, K = d['T'], d['K']
COL = ['#666', '#a98', '#c66', '#55c', '#88b', '#b77', '#ddd', '#998', '#f0d890', '#eee', '#f5e6c8', '#8c6', '#ccc', '#fb8', '#8cf', '#fff']
c = T.mean(1); s = (c[:, 0] > x0 - 20) & (c[:, 0] < x1 + 20) & (c[:, 1] > y0 - 20) & (c[:, 1] < y1 + 20)
f = plt.figure(figsize=(19, 19*(y1 - y0)/(x1 - x0))); a = f.add_axes([.03, .03, .96, .96]); a.add_collection(PolyCollection(T[s][:, :, :2], facecolors=[COL[k] for k in K[s]], edgecolors='none'))
g = scan('ground'); a.contour(X0 + STEP*np.arange(g.shape[1]), Y0 + STEP*np.arange(g.shape[0]), g, np.arange(-10.5, 0, .5), colors='k', linewidths=.4)
for i, w in osm.W.items():
    p = np.array(osm.line(i)); t = w.get('tags', {})
    if len(p) < 2 or p[:, 0].max() < x0 or p[:, 0].min() > x1 or p[:, 1].max() < y0 or p[:, 1].min() > y1: continue
    k = 'r' if 'building' in t else 'm' if 'highway' in t else 'b' if 'natural' in t or 'man_made' in t else 'g'; a.plot(*p.T, color=k, lw=.8)
    m = p[len(p)//2]; name = next((f'{q}={t[q]}' for q in ('building', 'highway', 'man_made', 'leisure', 'amenity', 'natural', 'landuse', 'barrier', 'railway') if q in t), '')
    if x0 < m[0] < x1 and y0 < m[1] < y1: a.text(*m, f'{str(i)[-5:]} {name}', fontsize=6, color=k)
o = np.array(json.loads((HERE / 'data/outline.json').read_text())); a.plot(*np.r_[o, o[:1]].T, 'r', lw=1.6); a.set(xlim=(x0, x1), ylim=(y0, y1), aspect='equal'); a.grid(alpha=.25); f.savefig(HERE / sys.argv[5], dpi=100)
