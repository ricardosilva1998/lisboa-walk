# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? Flood fill with a walker of 30 cm over our floor, walls and posts. uv run -q --with numpy --with scipy --with shapely --with pillow python parts/sul_sueste/walk_check.py -> cache/walk.png"""
import json, pathlib, sys
import numpy as np, shapely
from scipy.ndimage import label
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; P = lambda n: json.loads((HERE / n).read_text()); w = P('data/walk.json'); ring = shapely.Polygon(P('place.json')['outline']); q = .1; x0, y0, x1, y1 = 100, -930, 362, -800
X, Y = np.meshgrid(np.arange(x0, x1, q), np.arange(y0, y1, q)); W, H = X.shape[1], X.shape[0]; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); at = lambda x, y: ((x - x0) / q, (y - y0) / q)
d.polygon([at(*p) for p in ring.exterior.coords], fill=1)
for ax, ay, bx, by, *_ in w['walls']: d.polygon([at(*p) for p in shapely.LineString([(ax, ay), (bx, by)]).buffer(.3).exterior.coords], fill=0)
for x, y, r, *_ in w['posts']: r += .3; d.ellipse([*at(x - r, y - r), *at(x + r, y + r)], fill=0)
free = np.array(im) > 0; lab, n = label(free); L = lambda x, y: lab[int((y - y0) / q), int((x - x0) / q)]; home = L(191, -850)
must = dict(forecourt=(170, -855), hall=(197, -889), hall_west=(188, -880), hall_east=(206, -905), quay=(197, -912), quay_west=(130, -912), quay_east=(222, -918.5), deck=(218, -912), west_gate_plaza=(150, -880), terminal=(240, -866), east=(342, -865), metro_east=(255, -860), cebolas=(329, -830), comercio=(112, -830), north=(200, -808))
bad = [k for k, p in must.items() if L(*p) != home]; no = dict(court_west=(175, -885), court_east=(218, -885), terminal_in=(240, -880), yard=(342, -890), yard_west=(320, -890), lift=(198, -845)); leak = [k for k, p in no.items() if L(*p) == home]
c = np.zeros((H, W, 3), np.uint8); c[lab == home] = (120, 200, 120); c[free & (lab != home)] = (220, 120, 60); g = Image.fromarray(c); d = ImageDraw.Draw(g); [d.ellipse([*at(x - .6, y - .6), *at(x + .6, y + .6)], fill=(255, 0, 0) if k in bad or k in leak else (255, 255, 255)) for k, (x, y) in {**must, **no}.items()]; g.transpose(Image.FLIP_TOP_BOTTOM).resize((W * 5 // 8, H * 5 // 8)).save(HERE / 'cache/walk.png')
print('cannot reach:', bad or 'nothing', '| gets in but should not:', leak or 'nowhere'); sys.exit(bool(bad or leak))
