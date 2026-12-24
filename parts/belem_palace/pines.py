# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tall trees in the palace grounds (not in the city's list) from the laser: highest points at least 9 m apart -> data/palace_trees.json.   ../belem_river/run.sh ../belem_palace/pines.py"""
import json, numpy as np, shapely
from scipy.ndimage import gaussian_filter, maximum_filter
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapes import HERE, X, Y, Z
S = json.loads((HERE / 'data/shapes.json').read_text()); G = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); north = shapely.box(-5735, -92, -5506, 112)
roofs = unary_union([Polygon(r).buffer(2) for s in S.values() if 'building' in s['tags'] and s['tags'].get('location') != 'underground' for r in s['rings'] or []])
h = np.where(shapely.contains_xy(G.intersection(north).difference(roofs), X, Y), Z['top'] - Z['ground'], 0); f = gaussian_filter(h, 1.2); p = (f == maximum_filter(f, 9)) & (f > 5)
T = [dict(x=float(X[i, j]), y=float(Y[i, j]), z=round(float(Z['ground'][i, j]), 1), h=round(float(h[max(i-2, 0):i+3, max(j-2, 0):j+3].max()), 1), wide=round(2*float(((np.hypot(X - X[i, j], Y - Y[i, j]) < 11) & (h > .5*f[i, j])).sum()/np.pi)**.5, 1)) for i, j in zip(*np.where(p))]
T.sort(key=lambda t: -t['h']); (HERE / 'data/palace_trees.json').write_text('[\n' + ',\n'.join(map(json.dumps, T)) + '\n]\n'); print(len(T)); [print(t) for t in T[:26]]
