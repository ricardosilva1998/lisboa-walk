# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""No house wall may stand across a street of the map. uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/ways.check.py"""
import json, pathlib, sys
import shapely
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import place, tiles
from osm import load
A = load(); F = json.loads((HERE / 'data/houses.json').read_text()); bad = []
for i, t in A[3].items():
    if 'highway' not in t or i not in A[4] or t.get('tunnel') or t.get('covered') or t.get('indoor') or t.get('area') == 'yes': continue
    for f in F:
        w = shapely.LineString([f['a'], f['b']])
        if A[4][i].intersects(w): p = A[4][i].intersection(w).centroid; bad.append((i, t['highway'], t.get('name'), f['id'], round(p.x, 1), round(p.y, 1)))
print(len(bad), 'streets cut by a wall', *bad, sep='\n  '); sys.exit(bool(bad))
