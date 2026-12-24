# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua dos Sapateiros from Santa Justa to Conceição: one place in four stretches; the crossings between them belong to cross_justa, cross_assuncao, cross_vitoria, nicolau_west and conceicao_west. No Blender, half a minute; first houses.py:
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/sapateiros_south/build.py
The way of parts/baixa_cross/build.py and the joined stretches of parts/aurea_south, used as they are. Our outline follows the neighbours' place.json: run again after they change."""
import json, pathlib, sys; import numpy as np, shapely; from shapely.geometry import box; from shapely.ops import unary_union
W = pathlib.Path(__file__).resolve().parent; R = W.parents[1]; sys.dont_write_bytecode = True; sys.path.insert(0, str(R / 'parts/baixa_cross')); import build as X
C, simple = X.C, X.simple; simple.FAR = R / 'far/cache/next/far-2200'; simple.X0, simple.X1, simple.Y0, simple.Y1 = -60, 60, -625, -165; KEY = 'sapateiros_south'
ids = sorted({int(f['id'].split('_')[0]) for f in json.loads((W / 'data/list.json').read_text())})
P = dict(name='Rua dos Sapateiros', add='addSapateirosSouth', edge=(-1e3, 1e3), others=['sapateiros', 'aurea_south', 'cross_justa', 'cross_vitoria', 'cross_assuncao', 'nicolau_west', 'conceicao_west'], houses=ids,
         ground=[(-6.1, -254.3, 2.6, -196.2), (-7.6, -322, 1.1, -263), (-9.1, -402.8, -.8, -359.7), (-10.6, -480.4, -2.4, -439.8)])
one = X.largest; MID = lambda y: -1.2 + (y + 196) * .0195
def joined(g):      # our stretches: every piece over 60 m2, from north to south, joined by slits 2 cm wide (an outline is one polygon)
    G = sorted((q for q in getattr(g, 'geoms', [g]) if q.area > 60), key=lambda q: -q.centroid.y)
    if len(G) < 3: return one(g)
    print('stretches', [[round(v, 1) for v in q.bounds] for q in G]); cut = []
    for a, b in zip(G, G[1:]): x = MID((a.bounds[1] + b.bounds[3]) / 2); y0 = a.intersection(box(x, -1e3, x + .02, 0)).bounds[1]; y1 = b.intersection(box(x, -1e3, x + .02, 0)).bounds[3]; cut.append(box(x, y1 - .3, x + .02, y0 + .3))
    return one(unary_union(G + cut))
X.largest = joined
if __name__ == '__main__':
    F, G, rows = C.feet(), simple.ground(), json.loads((W / 'data/list.json').read_text())
    g, T, c = F['w97475344']; half = box(-10, -230, 15.7, -190); F['w97475344'] = (g.intersection(half), *C.clip(half, T, c))      # reaches through to Rua Augusta: from there on it is the house in city/
    o, foot, S, K = X.make(KEY, P, F, G, rows)
    (W / 'near.js').write_text("// made by parts/sapateiros_south/build.py\nexport { addSapateirosSouth } from './street.js';\n")
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = o.bounds; s = 6; im = Image.new('RGB', (int((x1 - x0 + 4) * s), int((y1 - y0 + 4) * s)), 'white'); d = ImageDraw.Draw(im); q = lambda p: [((x - x0 + 2) * s, (y1 + 2 - y) * s) for x, y, *_ in p]
    for t, m in zip(S, K): d.polygon(q(t), fill=dict(asphalt='#5a5a60', sett='#8a8078', cubes='#d8d0c0').get(m, '#c04030'))
    [d.polygon(q(one(g).exterior.coords), fill='#ead0a8', outline='#604020') for g in foot.values() if not g.is_empty]; d.line(q(o.exterior.coords), fill='red', width=2); im.save(W / 'cache/plan.png'); print({str(k): int((K == k).sum()) for k in np.unique(K)}, im.size)
