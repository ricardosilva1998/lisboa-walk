# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground at named spots, median of 3 x 3 m, and tree tops of the place.   run.sh ../arte_antiga/spots.py"""
from area import *; from scipy.ndimage import maximum_filter; import shapely; from shapely.geometry import Polygon, Point
Q = dict(arte_antiga={'garden terrace middle': (-2100, -375), 'garden terrace west': (-2140, -376), 'street at palace door': (-2104, -326), 'street at museum west end': (-2190, -342), 'forecourt west front': (-2212, -365), 'forecourt lower': (-2212, -378), 'Jardim 9 Abril middle': (-2262, -362), 'garden parapet': (-2260, -386), 'top of stairs': (-2298, -390), 'landing middle': (-2299, -400), 'foot of stairs': (-2299, -415), 'avenue north pavement': (-2200, -424), 'avenue middle': (-2200, -433), 'chafariz foot': (-2107, -296), 'Largo top': (-2105, -266), 'Largo bottom': (-2100, -326)},
 necessidades={'fountain': (-2913, 103), 'terrace west rail': (-2935, 125), 'chapel door': (-2872, 118), 'palace main door side': (-2848, 82), 'square south end': (-2835, 35), 'street east side up': (-2760, 80), 'Largo do Rilvas': (-2745, 60), 'parterre upper': (-2697, 153), 'parterre lower': (-2724, 198), 'Tapada gate side': (-2850, 185), 'court honour': (-2832, 100), 'street S': (-2790, -40), 'fountain garden S': (-2814, 58)},
 congressos={'forecourt E of hall': (-4155, -400), 'parking': (-4095, -390), 'avenue N pavement': (-4250, -427), 'avenue': (-4250, -435), 'inner yard W': (-4320, -390), 'Junqueira street': (-4250, -278), 'street W': (-4330, -295), 'foot of footbridge stair': (-4154, -421)})
for p, q in Q.items():
    (W, T, R), g, s = load(p); print('==', p)
    for n, (x, y) in q.items(): print(f"{n:28s} {float(np.nanmedian(sample(p, g, *[v.ravel() for v in np.meshgrid([x-1, x, x+1], [y-1, y, y+1])]))):6.1f}")
    O = Polygon(json.loads((ROOT / 'parts' / p / 'place.json').read_text())['outline']); B = shapely.unary_union([Polygon(h['ring']) for h in json.loads((ROOT / 'parts' / p / 'data/bodies.json').read_text())]).buffer(1.5)
    h = np.nan_to_num(s - g); t = (h == maximum_filter(h, 9)) & (h > 4) & (h < 30); Y, X = np.nonzero(t); b = BOX[p]; out = []
    for x, y in zip(X + b[0], Y + b[1]):
        if O.contains(Point(x, y)) and not B.contains(Point(x, y)): out.append([int(x), int(y), round(float(g[y - b[1], x - b[0]]), 1), round(float(h[y - b[1], x - b[0]]), 1)])
    keep = []
    for a in sorted(out, key=lambda a: -a[3]):      # the 2 m laser cells give every top four times
        if all((a[0] - k[0]) ** 2 + (a[1] - k[1]) ** 2 > 12 for k in keep): keep.append(a)
    out = keep
    (ROOT / 'parts' / p / 'data/tree_tops.json').write_text(json.dumps(out)); print('tops over 4 m outside houses (trees, lamps, masts):', len(out), sorted(out, key=lambda a: -a[3])[:12])
