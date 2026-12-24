# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Buildings, courts, walls and ponds of this place from the map, with laser heights -> data/shapes.json; prints a table.   ../belem_river/run.sh ../belem_palace/shapes.py"""
import sys; sys.path.insert(0, 'parts/belem_river')
import json, pathlib, numpy as np, shapely
from shapely.geometry import LineString, MultiLineString, Polygon
from shapely.ops import polygonize, unary_union
from osm import R, W, line
HERE = pathlib.Path(__file__).resolve().parent; BOX = shapely.box(-5790, -260, -5305, 165)
Z = np.load(HERE / 'cache/scan.npz'); X, Y = np.meshgrid(np.arange(-5780, -5299.9), np.arange(-260, 160.1))
KEYS = ('building', 'leisure', 'natural', 'amenity', 'barrier', 'landuse', 'highway', 'historic')
def rings(r, role): return list(polygonize(unary_union([LineString(line(m['ref'])) for m in r['members'] if m['type'] == 'way' and m['role'] == role and m['ref'] in W and len(line(m['ref'])) > 1] or [LineString()])))
def shape(r): o = unary_union(rings(r, 'outer')); i = rings(r, 'inner'); return o.difference(unary_union(i)) if i else o
def heights(p, edge=1.5):
    """ground round the foot (low, middle, high) and top (middle, 95 %) in our metres; the scan calls some roofs ground, so the foot is read just outside."""
    a, b = p.buffer(-edge), p.buffer(3).difference(p.buffer(1)); q = shapely.contains_xy(a if not a.is_empty else p, X, Y); o = shapely.contains_xy(b, X, Y)
    f = lambda v, k: [round(float(t), 1) for t in np.nanpercentile(v, k)] if v.size else None
    return f(Z['ground'][o], (5, 50, 95)), f(Z['top'][q], (10, 50, 95))
def all_shapes():
    out = {}
    for src, D in (('w', W), ('r', R)):
        for i, e in D.items():
            t = e.get('tags', {})
            if not any(k in t for k in KEYS): continue
            if src == 'w':
                p = line(i)
                if len(p) < 2: continue
                g = Polygon(p) if p[0] == p[-1] and len(p) > 3 and not (t.get('barrier') in ('wall', 'fence', 'retaining_wall')) else LineString(p)
            else:
                g = shape(e)
            if g.is_empty: continue
            g = g if g.is_valid else g.buffer(0)
            if BOX.contains(g.centroid) and g.area < 60000: out[f'{src}{i}'] = (t, g)
    return out
if __name__ == '__main__':
    S = all_shapes(); J = {}
    for k, (t, g) in sorted(S.items(), key=lambda s: -s[1][1].area):
        t = {a: b for a, b in t.items() if a in KEYS + ('name', 'height', 'layer', 'location', 'start_date', 'surface')}
        h = heights(g) if g.area > 25 else (None, None); J[k] = dict(tags=t, foot=h[0], top=h[1], rings=[[[round(v, 2) for v in c] for c in q.exterior.coords] for q in (getattr(g, 'geoms', [g]))] if g.area else None, line=None if g.area else [[round(v, 2) for v in c] for c in g.coords], holes=[[[round(v, 2) for v in c] for c in i.coords] for q in getattr(g, 'geoms', [g]) for i in q.interiors] if g.area else [])
        if 'building' in t or t.get('leisure') or (g.area > 300 and 'highway' not in t): print(k, f'{g.area:.0f} m2', [round(v) for v in g.bounds], 'foot', h[0], 'top', h[1], t)
    (HERE / 'data/shapes.json').write_text('{\n' + ',\n'.join(f'"{k}": ' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in J.items()) + '\n}\n'); print(len(J), 'shapes')
