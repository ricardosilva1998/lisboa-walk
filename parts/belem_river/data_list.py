# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Named or special things of the map in our strip.   ./run.sh data_list.py"""
from osm import W, N, T, line
import numpy as np
def inside(p): return -6240 < p[0] < -4980 and -470 < p[1] < -140
for i, t in T.items():
    if inside(N.get(i, (0, 0))) and not t.keys() & {'crossing'} and any(k in t for k in ('name', 'man_made', 'railway', 'amenity', 'leisure', 'tourism')) and t.get('amenity') not in ('bench',): print('N', i, [round(v) for v in N[i]], {k: v for k, v in t.items() if k in ('name', 'man_made', 'railway', 'amenity', 'leisure', 'tourism', 'height', 'shop')})
for i, w in W.items():
    t = w.get('tags', {}); p = [q for q in line(i) if inside(q)]
    if p and any(k in t for k in ('building', 'man_made', 'leisure', 'natural', 'amenity', 'railway', 'landuse', 'bridge', 'area')): print('W', i, [round(v) for v in np.mean(p, 0)], len(p), {k: v for k, v in t.items() if not k.startswith(('addr', 'contact', 'opening', 'website', 'wiki', 'phone', 'name:', 'source'))})
