# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tram rails inside our outline -> data/rails.json (map way, points), and how far line 15 of parts/vehicles/lines.json runs from them.   ../belem_river/run.sh ../belem_palace/rails.py"""
import sys; sys.path.insert(0, 'parts/belem_river')
import json
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from osm import ROOT, W, line
from shapes import HERE
G = Polygon(json.loads((HERE / 'place.json').read_text())['outline']); R = {}
for i, w in W.items():
    if w.get('tags', {}).get('railway') == 'tram' and len(line(i)) > 1:
        q = LineString(line(i)).intersection(G)
        for j, p in enumerate(getattr(q, 'geoms', [q])):
            if p.length > 1: R[f'{i}_{j}'] = [[round(v, 2) for v in c] for c in p.coords]
(HERE / 'data/rails.json').write_text(json.dumps(R) + '\n'); print({k: (round(LineString(v).length), v[0], v[-1]) for k, v in R.items()})
L = json.loads((ROOT / 'parts/vehicles/lines.json').read_text())['lines']; U = unary_union([LineString(v) for v in R.values()])
for n, l in (L.items() if isinstance(L, dict) else enumerate(L)):
    p = l.get('points') or l.get('path') or []; q = [c[:2] for c in p if G.contains(Point(c[:2]))]
    if q: print('line', l.get('name', n), len(q), 'points inside, farthest from a mapped rail', round(max(U.distance(Point(c)) for c in q), 2), 'm; stops', [s for s in l.get('stops', [])][:0])
