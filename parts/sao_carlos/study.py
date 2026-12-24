# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Study of the place: map (far/cache, no download) around the opera house -> cache/map.json, printed as a list.
uv run -q --with numpy --with shapely python parts/sao_carlos/study.py"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'tools')); import guard
sys.path.insert(0, str(ROOT/'far')); import osm
from shapely import box
BOX = box(-500, -640, -110, -230)
nodes, P, N, T, L, A = osm.load('osm')
out = {'houses': [], 'ways': [], 'areas': [], 'points': []}
for k, (t, g) in A.items():
    if not g.intersects(BOX) or g.area > 60000: continue
    rec = {'id': k, 'tags': t, 'c': [round(v, 1) for v in g.representative_point().coords[0]], 'm2': round(g.area), 'rings': [[[round(a, 2), round(b, 2)] for a, b in p.exterior.coords] for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon']}
    out['houses' if 'building' in t else 'areas'].append(rec)
for i, t in T.items():
    if L[i].intersects(BOX) and ('highway' in t or 'railway' in t or 'barrier' in t) and f'w{i}' not in A: out['ways'].append({'id': i, 'tags': t, 'line': [[round(a, 2), round(b, 2)] for a, b in L[i].coords]})
for i, n in nodes.items():
    if 'tags' in n and i in P and BOX.contains(__import__('shapely').Point(P[i])): out['points'].append({'id': i, 'tags': n['tags'], 'at': [round(float(v), 1) for v in P[i]]})
(HERE/'cache/map.json').write_text(json.dumps(out, ensure_ascii=False))
print({k: len(v) for k, v in out.items()})
