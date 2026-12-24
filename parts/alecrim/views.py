# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Views for pics.mjs: the Blender cameras of pictures.py plus the borders, eyes 1.65 m over our ground.   uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/views.py  -> views.json"""
import ast, json, pathlib, re, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import place, tiles      # place.py knows where tiles lies
T = np.load(HERE / 'cache/ground.npz')['T']; s = (HERE / 'pictures.py').read_text(); cams = ast.literal_eval(re.search(r'CAMS = (\{.*?\n?.*?\})\nUP', s, re.S)[1])
z = lambda p: float(tiles.heights(T, [p])[0]); BORDER = dict(edge_cais=((-534, -515), (-550, -553), 0), edge_chiado=((-456, -338), (-428, -276), 5), edge_bica=((-788, -368), (-803, -346), -4.5), edge_west=((-762, -384), (-806, -362), -4.5), edge_wall=((-469, -354), (-459.5, -366), 21.5), flores_down=((-516, -388), (-544, -452), 8))
for n, (e, l, h) in BORDER.items(): assert np.isfinite(z(e)), (n, 'no ground'); cams[n] = ((*e, z(e) + 1.65), (*l, h), 24)
(HERE / 'views.json').write_text(json.dumps({n: [[round(v, 2) for v in e], list(l), mm] for n, (e, l, mm) in cams.items()}, indent=0)); print(len(cams), 'views', {n: round(cams[n][0][2], 2) for n in BORDER})
