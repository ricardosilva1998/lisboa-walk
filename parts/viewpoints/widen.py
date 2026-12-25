# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After `make.py plan`: keeps the largest piece of a place's outline and moves it 5 cm out, once. An outline exactly along a wall of the city leaves half of each wall face standing (one triangle counts as inside, its twin as outside).
uv run -q --with shapely python parts/viewpoints/widen.py <place> ..."""
import json, pathlib, sys
from shapely import Polygon
for n in sys.argv[1:]:
    f = pathlib.Path(__file__).resolve().parents[1] / n / 'place.json'; d = json.loads(f.read_text())
    if d.get('wide'): print(n, 'is wide already'); continue
    p = Polygon(d['outline']).buffer(0); p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area); q = p.buffer(.05, join_style='mitre', mitre_limit=2); assert q.geom_type == 'Polygon' and q.contains(p)
    d['outline'] = [[round(x, 3), round(y, 3)] for x, y in q.exterior.coords[:-1]]; d['wide'] = .05; f.write_text(json.dumps(d)); print(n, len(d['outline']), 'corners,', round(q.area - p.area, 1), 'm2 more')
