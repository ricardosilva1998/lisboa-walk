# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline of the ground this part brings itself (church, churchyard, terraces, house with the roof terrace), for the simple city to cut out. Writes area.json, our metres.
uv run -q --with numpy --with shapely python parts/carmo/area.py"""
import json, pathlib, sys
from shapely import Polygon, union_all
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import cams
church = Polygon(json.loads((HERE / 'outline.json').read_text())).buffer(0)
yard = Polygon([cams.world(*q) for q in ((-.2, -33.4), (58.6, -33.4), (64, -31), (64, -16), (-.2, -13))])
roof_house = Polygon([(-87.4, -178.9), (-98.8, -175.1), (-98.4, -173.8), (-96.2, -167.3), (-92.6, -168.5), (-84.8, -171.1)])      # map way 96321694
gap = Polygon([(-106, -165), (-106, -178), (-100, -178.7), (-98.8, -175.1), (-96, -167), (-98, -165)])      # between churchyard and house
terraces = Polygon([(-105.5, -166), (-98, -166.7), (-92.6, -168.5), (-79.7, -130.3), (-80.4, -124.6), (-79.2, -117.8), (-79.2, -109.5), (-86.2, -108.2), (-92.6, -109.6), (-98.1, -110.7), (-104.7, -112.1), (-103.5, -126), (-96, -145)])      # retaining walls 1225126336, 1225126345 and the lawn 1225126351
a = union_all([church, yard, roof_house, gap, terraces]).buffer(.3, join_style=2).buffer(-.3, join_style=2); assert a.geom_type == 'Polygon', a.geom_type
out = [[round(x, 1), round(y, 1)] for x, y in a.simplify(.15).exterior.coords[:-1]]
(HERE / 'area.json').write_text(json.dumps(dict(name='Convento do Carmo (parts/carmo)', outline=out, houses=['w96301719', 'w96321694', 'w1225126338', 'w1225126349'])) + '\n'); print(len(out), round(a.area), out)
