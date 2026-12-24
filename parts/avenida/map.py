# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Everything the map and the city's lists know about the avenue, once, into cache/map.json, in metres of layout.json and as (s, u): s along the avenue from (-192, 480) towards bearing 326, u to the right of its middle.
uv run -q --with numpy --with shapely python parts/avenida/map.py"""
import json, math, pathlib, sys
import numpy as np                               # shapely only where needed: Blender has none
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
O = np.array([-192., 480.]); W = math.radians(341.9 - 326); A = np.array([-math.sin(W), math.cos(W)]); R = np.array([A[1], -A[0]])   # along, right
def su(x, y): d = np.stack([np.asarray(x, float) - O[0], np.asarray(y, float) - O[1]], -1); return d @ A, d @ R
def xy(s, u): return O[0] + np.asarray(s, float) * A[0] + np.asarray(u, float) * R[0], O[1] + np.asarray(s, float) * A[1] + np.asarray(u, float) * R[1]
def box(s0, s1, u0, u1): from shapely import Polygon; return Polygon([tuple(map(float, xy(s, u))) for s, u in ((s0, u0), (s0, u1), (s1, u1), (s1, u0))])
if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'far')); import osm, shapely; from shapely import Polygon
    nodes, P, wn, T, L, AR = osm.load(); area = box(-120, 1260, -230, 230); r2 = lambda g: [[round(float(v), 2) for v in p] for p in np.c_[su(*np.asarray(g.coords).T[:2])]]
    out = dict(houses={}, areas={}, lines={}, nodes=[])
    for k, (t, g) in AR.items():
        if not g.intersects(area) or g.area > 60000: continue
        for i, p in enumerate(shapely.get_parts(g)):
            if p.geom_type != 'Polygon': continue
            out['houses' if 'building' in t or 'building:part' in t else 'areas'][k if i == 0 else f'{k}_{i}'] = dict(tags=t, ring=r2(p.exterior), holes=[r2(h) for h in p.interiors])
    for i, g in L.items():
        if g.intersects(area) and f'w{i}' not in AR: out['lines'][str(i)] = dict(tags=T[i], pts=r2(g)) if i in T else None
    out['lines'] = {k: v for k, v in out['lines'].items() if v}
    for i, n in nodes.items():
        if n.get('tags') and area.contains(shapely.Point(P[i])): s, u = su(*P[i]); out['nodes'].append([round(float(s), 1), round(float(u), 1), n['tags']])
    trees = json.loads((ROOT / 'far/cache/city-trees.json').read_text()); f = trees.get('features', trees) if isinstance(trees, dict) else trees; print('tree row', json.dumps(f[0], ensure_ascii=False)[:600]); out['trees'] = []
    for q in f:
        g = q.get('geometry') or {}; a = q.get('attributes') or q.get('properties') or {}
        c = (g['x'], g['y']) if 'x' in g else tuple(g['coordinates'][:2]) if 'coordinates' in g else None
        if c is None: continue
        x, y = osm.xy(c[1], c[0]); 
        if area.contains(shapely.Point(x, y)): s, u = su(x, y); out['trees'].append([round(float(s), 1), round(float(u), 1), a])
    (HERE / 'cache/map.json').write_text(json.dumps(out, ensure_ascii=False)); print({k: len(v) for k, v in out.items()})
