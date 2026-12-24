# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Every street and footway of the map in our outline, 15 m further than our edge: cache/routes.json for walk.near.mjs. uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/routes.py"""
import json, pathlib, sys
import shapely
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import place
from osm import load
A = load(); R = shapely.Polygon(json.loads((HERE / 'place.json').read_text())['outline']); out = {}
for i, t in A[3].items():
    if 'highway' not in t or i not in A[4] or A[4][i].geom_type != 'LineString' or t.get('area') == 'yes' or t.get('tunnel') or not A[4][i].intersects(R): continue
    for k, g in enumerate(shapely.get_parts(A[4][i].intersection(R.buffer(15)))):
        if g.geom_type == 'LineString' and g.length > 4 and g.intersects(R): out[f"{t.get('name', t['highway'])} {i}.{k}"] = [[round(v, 2) for v in p] for p in g.coords]
(HERE / 'cache/routes.json').write_text(json.dumps(out, ensure_ascii=False)); print(len(out), 'ways')
