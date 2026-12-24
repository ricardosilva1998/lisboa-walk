# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain house rows opposite the station and below Rua do Paraíso: parts/saldanha/fronts.py with our ground. Writes data/houses.json.
uv run -q --with numpy --with shapely python parts/santa_apolonia/fronts.py [-v]     then: node parts/chiado/rows.check.mjs parts/santa_apolonia/data/houses.json"""
import pathlib, sys
import shapely
from shapely import Polygon
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'saldanha')); sys.dont_write_bytecode = True
import fronts
fronts.HERE, fronts.X0, fronts.Y0 = HERE, 1040, -760
AREA = Polygon([(1083, -560), (1110, -524), (1129, -492), (1190, -404), (1218, -389), (1246, -378), (1276, -364), (1312, -345), (1378, -275), (1412, -300), (1440, -318), (1512, -308), (1470, -350), (1300, -440), (1262, -462), (1140, -650), (1096, -640)]); fronts.OURS = lambda g: AREA.contains(g.representative_point())      # Terreiro do Trigo's border, Rua do Museu da Artilharia (Alfama's lanes lie west of it), Rua do Paraíso (simple city, no neighbour builds it), Rua dos Caminhos de Ferro
fronts.HAND = {'3600903001001': 'museum', '2901704023001': 'station'}
NARROW = {'5100704014001_1': 2.9, '5100703044002_2': 6.5, '5100703008001_1': 5.5, '3600902003001_1': 6.9}      # houses that get narrower: with their middle depth the body stood on the street or in the yard (parts/holes/deep.py)
def depths():
    """A house less deep than the 11 m of rows.js ends at its own back wall (blocks.py builds that wall)."""
    import json, numpy as np
    from shapely import LineString
    f = HERE / 'data/houses.json'; H = json.loads(f.read_text()); C = {h['id']: Polygon(h['ring']).buffer(0) for h in json.loads((HERE / 'data/city.json').read_text())['houses']}; n = 0
    for h in H:
        a, b = np.array(h['a']), np.array(h['b']); L = np.hypot(*(b - a)); v = np.array((a[1] - b[1], b[0] - a[0])) / L; ring = C[h['id'].split('_')[0]].exterior; d = []
        for t in (.2, .5, .8):
            q = a + (b - a) * t; x = LineString([q + v * .8, q + v * 11]).intersection(ring); d.append(11 if x.is_empty else x.distance(shapely.Point(q)))
        h.pop('deep', None)
        if min(d) < 10.9: h['deep'] = NARROW.get(h['id']) or round(max(1.5, float(np.median(d)) - .12), 2)
    f.write_text('[' + ',\n'.join(json.dumps(h, ensure_ascii=False) for h in H) + ']'); print(n, 'of', len(H), 'fronts less than 11 m deep')
if __name__ == '__main__':
    '--depths' in sys.argv or fronts.main(); depths()
