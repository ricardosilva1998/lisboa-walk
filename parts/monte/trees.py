# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees of the city's list (18 December copy in far/cache/city-trees.json) with heights from the laser -> data/tree_tops.json [x, y, ground, height, kind]; kinds as in parts/trees_lamps/zone_trees.py. run.sh ../monte/trees.py"""
import json, pathlib, sys
import numpy as np
from shapely.geometry import Point, Polygon
D = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(D.parent / 'alcantara'), str(D.parents[1] / 'tools')]
from osm import xy
O = Polygon(json.loads((D / 'place.json').read_text())['outline']); s = np.load(D / 'cache/scan.npz'); KIND = {'Pinus pinea': 'pine', 'Cupressus sempervirens': 'cypress', 'Phytolacca dioica': 'dark'}; out = []
for t in json.loads((D.parents[1] / 'far/cache/city-trees.json').read_text()):
    g = t.get('geometry') or {}
    if 'x' not in g: continue
    x, y = xy(g['y'], g['x']); n = t['attributes']['ESPECIE_VA'] or ''
    if not O.contains(Point(x, y)): continue
    i, j = round(y - 330), round(x - 650); z = float(s['ground'][i, j]); top = float(np.nanpercentile(s['top'][i - 1:i + 2, j - 1:j + 2], 80)); k = KIND.get(n, 'olive' if n.startswith('Olea') else 'judas'); out.append([round(x, 1), round(y, 1), round(z, 1), round(max(top - z, 3.), 1), k])
(D / 'data/tree_tops.json').write_text(json.dumps(out)); print(len(out), out)
