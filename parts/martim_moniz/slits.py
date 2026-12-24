# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Gives simple houses back that stand inside our outline but that we do not draw: a slit 4 cm wide from the outline to the middle of the house, because the page hides a house by its middle (far/data/houses.json). Run after snap.py --write. `ground` in place.json keeps the outline without slits for ground.py.
uv run -q --with numpy --with "shapely>=2.1" python parts/martim_moniz/slits.py"""
import json, pathlib, numpy as np, shapely
from shapely import LineString, Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; f = HERE / 'place.json'; P = json.loads(f.read_text()); H = json.loads((ROOT / 'far/data/houses.json').read_text())['houses']; whole = P['ground']; O = Polygon(whole)
BACK = ('c5300803031001', 'c5300803019001')
for k in BACK:
    m = Point(H[k][:2]); e = O.exterior; q = e.interpolate(e.project(m)); u = np.array([q.x - m.x, q.y - m.y]); u /= np.linalg.norm(u); O = O.difference(LineString([(m.x - u[0]*.05, m.y - u[1]*.05), (q.x + u[0]*.3, q.y + u[1]*.3)]).buffer(.02, cap_style='flat'))
assert O.geom_type == 'Polygon' and O.is_valid and not O.interiors, 'a slit cuts the outline in two'
P['outline'] = [[round(x, 2), round(y, 2)] for x, y in O.exterior.coords[:-1]]; O = Polygon(P['outline']); assert O.is_valid
c = shapely.points(np.load(ROOT / 'far/cache/mesh.npz')['X'].astype(float)[:, :, :2].mean(1)); a, b = shapely.contains(O, c), shapely.contains(Polygon(whole), c); assert (a == b).all(), 'a slit changes which ground triangles the page hides'
assert not any(shapely.contains(O, Point(H[k][:2])) for k in BACK); lost = [k for k, v in H.items() if shapely.contains_xy(Polygon(whole), *v[:2]) and not shapely.contains_xy(O, *v[:2]) and k not in BACK]; assert not lost, lost
f.write_text(json.dumps(P) + '\n'); print(len(whole), '->', len(P['outline']), 'points; given back:', *BACK)
