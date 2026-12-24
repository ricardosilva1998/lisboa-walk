# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground and the plan picture -> data/outline.json, shots/01-plan.jpg.   uv run -q --with numpy --with shapely --with pillow python parts/nova_do_almada/plan.py
The street corridor minus the houses of the map and minus what neighbours already have (their place.json): what a neighbour has built wins."""
import json, pathlib
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]
LINE = [(-121.6, -544.5), (-119, -498), (-117, -462), (-117, -418), (-121, -367), (-122, -347), (-120.6, -320)]
ROW = ['96321663', '96321729', '96321664', '96321706', '96321692']                                   # west side, the test row
EAST = ['97035221', '97035274', '97035286', '97035276', '97035337', '97032437', '97032416', '97032429']
NEIGHBOURS = dict(chiado=(214, 122, 40), sao_carlos=(140, 80, 170), conceicao_west=(40, 130, 90), crucifixo=(40, 110, 190), municipio=(150, 120, 60))
O = json.loads((H / 'data/osm.json').read_text())
B = {str(w['id']).lstrip('r'): Polygon(w['p']).buffer(0) for w in O['ways'] if 'building' in w['tags'] and len(w['p']) > 3}
B.update({str(w['id']).lstrip('r'): Polygon(w['p'][0]).buffer(0) for w in O['areas'] if 'building' in w['tags']})
N = {k: Polygon(json.loads((R / f'parts/{k}/place.json').read_text())['outline']).buffer(0) for k in NEIGHBOURS}
ours = LineString(LINE).buffer(9, cap_style='flat', join_style='mitre').difference(unary_union([*B.values(), *N.values()]))
ours = max(getattr(ours, 'geoms', [ours]), key=lambda g: g.area).simplify(.3)
assert ours.area > 1500 and not ours.intersects(unary_union([g.buffer(-.5) for g in N.values()])), ours.area
S = np.load(H / 'cache/scan.npz')['ground']
z = lambda x, y: float(S[int(round((y + 560) / .5)), int(round((x + 170) / .5))])
(H / 'data/outline.json').write_text(json.dumps(dict(outline=[[round(x, 2), round(y, 2)] for x, y in ours.exterior.coords[:-1]])))
K, X0, X1, Y0, Y1 = 6, -190, -40, -575, -275
P = lambda p: ((p[0] - X0) * K, (Y1 - p[1]) * K)
im = Image.new('RGB', ((X1 - X0) * K, (Y1 - Y0) * K), (244, 241, 232)); d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.load_default(13)
for k, g in N.items(): d.polygon([P(p) for p in g.exterior.coords], fill=NEIGHBOURS[k] + (50,), outline=NEIGHBOURS[k])
for k, g in B.items():
    if g.intersects(box(X0, Y0, X1, Y1)): d.polygon([P(p) for p in g.exterior.coords], fill=(200, 80, 60, 150) if k in ROW else (220, 160, 90, 140) if k in EAST else (120, 120, 120, 60), outline=(90, 90, 90))
d.polygon([P(p) for p in ours.exterior.coords], fill=(240, 200, 40, 110), outline=(200, 30, 30), width=2)
d.line([P(p) for p in LINE], fill=(60, 60, 60), width=1)
for k, g in N.items():
    q = g.intersection(box(X0 + 4, Y0 + 4, X1 - 22, Y1 - 4))
    if not q.is_empty: d.text(P(q.representative_point().coords[0]), k, fill=NEIGHBOURS[k], font=f)
for y in (-540, -498, -462, -418, -390, -367, -347, -322):
    x = float(np.interp(y, [p[1] for p in LINE], [p[0] for p in LINE])); d.ellipse([*P((x - .8, y + .8)), *P((x + .8, y - .8))], fill=(0, 0, 0)); d.text(P((x - 27, y + 2)), f'y {y}  z {z(x, y):.1f}', fill=(0, 0, 0), font=f)
for i, k in enumerate(ROW): d.text(P((B[k].centroid.x - 4, B[k].centroid.y)), f'W{i + 1}', fill=(0, 0, 0), font=f)
for i, k in enumerate(EAST):
    if k in B: d.text(P((B[k].centroid.x - 3, B[k].centroid.y)), f'E{i + 1}', fill=(0, 0, 0), font=f)
for t, at in (('Calc. Nova de S. Francisco (steps, stay open)', (-188, -365)), ('steps to Crucifixo (theirs)', (-108, -343)), ('Rua de S. Nicolau', (-97, -417)), ('tram 28 crosses', (-112, -498)), ('Largo de S. Juliao', (-118, -560))): d.text(P(at), t, fill=(0, 0, 0), font=f)
d.text((10, 8), 'Rua Nova do Almada: yellow our ground, red row W (test), orange row E, north up', fill=(0, 0, 0), font=f)
(H / 'shots').mkdir(exist_ok=True); im.save(H / 'shots/01-plan.jpg', quality=88); print('area', round(ours.area), 'corners', len(ours.exterior.coords) - 1, 'bounds', [round(v, 1) for v in ours.bounds])
