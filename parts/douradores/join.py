# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One place of the three pieces: uv run -q --with shapely python parts/douradores/join.py (build.py calls it at the end)
Why one: the page shows only the 2 nearest places in full, and every crossing is a place of its own. As three, the first houses past a crossing stayed raw for 25 m (review, 23 December)."""
import json, pathlib, shutil
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
H = pathlib.Path(__file__).parent; NAMES = 'north', 'mid', 'south'
P = {n: json.loads((H.parent / f'douradores_{n}/place.json').read_text()) for n in NAMES}
for n in NAMES:
    (H / n / 'data').mkdir(parents=True, exist_ok=True)
    for f in ['floor.glb', 'part.glb', 'place.json', *(f'data/{d.name}' for d in (H.parent / f'douradores_{n}/data').glob('*.json'))]: shutil.copy2(H.parent / f'douradores_{n}' / f, H / n / f)
# the outline has to be one piece: a strip of 1 cm through the crossings of Assuncao and Sao Nicolau, whose floor stays theirs
o = unary_union([*(Polygon(p['outline']).buffer(0) for p in P.values()), box(143.3, -266.5, 143.31, -255), box(140.5, -449.5, 140.51, -399.5)]).buffer(0); assert o.geom_type == 'Polygon' and not o.interiors, o.geom_type
wing = [[124.2, -370.4], [124.6, -370.4], [124.4, -370.0]]; assert Polygon(wing).contains(Point(124.4, -370.2))      # w97476164, the church's simple house: the city cuts it off at x 138.2, a thin slice of it stood before our front
(H / 'place.json').write_text(json.dumps({'name': 'Rua dos Douradores', 'add': 'addDouradores', 'outline': [[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]], 'hide': [h for p in P.values() for h in p['hide']] + [wing], 'noCars': [], 'files': ['props/douradores', *(f'douradores/{n}/{g}' for g in ('floor', 'part') for n in NAMES)]}, ensure_ascii=False))
print('douradores: outline', len(o.exterior.coords) - 1, 'corners,', round(o.area), 'm2')
