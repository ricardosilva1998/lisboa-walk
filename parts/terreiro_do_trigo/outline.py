# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which ground and houses are ours -> data/outline.json, place.json, shots/02-outline.png.
uv run -q --with numpy --with pillow --with shapely --with rasterio --with pyproj --with scipy python parts/terreiro_do_trigo/outline.py
The page drops the simple city's triangles and houses by their middle point, so ours are chosen by the same rule: no gap at the border."""
import json
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from simple import HERE, X0, Y1, ground, houses
WEST, EAST = 500., [(1060, -470), (1083, -560), (1096, -640), (1140, -800), (1150, -960)]      # seams agreed 23 December: Campo das Cebolas (parts/cebolas), Santa Apolonia (parts/santa_apolonia)
FRONT = [(490, -721), (513, -719.5), (537, -715.5), (541, -720.5), (575, -727.2), (606, -727), (640, -716), (672, -703), (696, -676), (704, -664), (722, -650), (745, -640), (772, -626), (806, -609), (838, -592), (841, -590), (882, -577), (930, -566), (1000, -549), (1090, -531)]      # foot of the houses on the hill side: Cais de Santarem, Terreiro do Trigo, straight across the mouth of the Largo do Chafariz de Dentro (north of it is parts/alfama_core), Jardim do Tabaco
ALWAYS, NEVER = {'w98618250', 'w469378483'}, {'w98550159', 'w98550219', 'w1280073512'}      # little palace above the fountain, fountain; houses of the Largo
def land():
    """North of the river session's quay line (parts/river/quay/edge.json, their border = where our paving ends); from the dock straight to the east mole, m[0] is theirs."""
    e = json.loads((HERE.parents[1] / 'parts/river/quay/edge.json').read_text()); p = lambda k: [tuple(q[:2]) for q in e[k]['border']]; w, m, c = p('dock'), p('mole_east'), p('cruise'); i = next(i for i, q in enumerate(w) if q[0] > 460); j = next(i for i, q in enumerate(m) if q[0] > 670)
    corner = LineString(m[-2:]).intersection(LineString([c[0], c[1]])); return Polygon([(w[i][0], -440), *w[i:], *m[j:-1], corner.coords[0], *c[1:3], (c[2][0], -440)])
def feet(): return {k: unary_union([p for p in map(Polygon, T[:, :, :2]) if p.area > .01]).buffer(.02) for k, (T, c, f) in houses().items()}
def choose(F):
    river = Polygon(FRONT + [(1330, -531), (1330, -960), (490, -960)]).intersection(land()); lim = box(WEST, -960, 1330, -440).intersection(Polygon([(500, -440), *EAST, (500, -960)])); near = LineString(FRONT).buffer(8)
    mine = {k for k, g in F.items() if not g.is_empty and k not in NEVER and lim.contains(g.centroid) and (k in ALWAYS or river.contains(g.centroid) or g.intersection(near).area > min(25, .2*g.area))}
    o = unary_union([river.intersection(lim)] + [F[k].buffer(.6, join_style='mitre') for k in mine]).buffer(2, join_style='mitre').buffer(-2, join_style='mitre').intersection(lim).intersection(land()); o = max(getattr(o, 'geoms', [o]), key=lambda g: g.area); o = Polygon(o.exterior).simplify(.02)
    c = Polygon(json.loads((HERE.parents[0] / 'cebolas/place.json').read_text())['outline']); a, b = np.array([497.71, -721.77]), np.array([514.09, -717.23]); n = np.array([.267, -.964])      # the pavement before the corner of house 96595169 lay in neither place
    gap = Polygon([a - n*5, b - n*5, b + n*7, a - (b - a)*.5 + n*7, a - (b - a)*.5, a]).intersection(box(488, -728, 500.05, -715)).difference(c); o = unary_union([o, max(getattr(gap, 'geoms', [gap]), key=lambda g: g.area)]).buffer(.01, join_style='mitre').buffer(-.01, join_style='mitre'); o = Polygon(max(getattr(o, 'geoms', [o]), key=lambda g: g.area).exterior)
    return o, mine
if __name__ == '__main__':
    F = feet(); o, mine = choose(F); H = houses(); mid = {k: H[k][0].reshape(-1, 3)[:, :2].mean(0) for k in F}; mine |= {k for k in F if k not in NEVER and o.contains(Point(mid[k]))}; odd = sorted(k for k in mine if not o.contains(Point(mid[k])))
    ring = [[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]]; hide = [[[round(x, 1), round(y, 1)] for x, y in F[k].convex_hull.simplify(.1).exterior.coords[:-1]] for k in odd]
    (HERE / 'data/outline.json').write_text(json.dumps(dict(outline=ring, houses=sorted(mine), hide=hide))); (HERE / 'place.json').write_text(json.dumps(dict(name='Terreiro do Trigo', add='addTrigo', outline=ring, hide=hide)) + '\n')
    print('outline', round(o.area), 'm2', len(ring), 'corners', len(mine), 'houses, middle outside:', odd)
    from PIL import Image, ImageDraw, ImageFont
    S = 2.5; im = Image.open(HERE / 'shots/01-plan.png').convert('RGB'); d = ImageDraw.Draw(im, 'RGBA'); P = lambda c: [((x - 520)*S, (-460 - y)*S) for x, y in c]; f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 13)
    for k in mine:
        for g in getattr(F[k], 'geoms', [F[k]]): d.polygon(P(g.exterior.coords), fill=(0, 90, 255, 110))
        z = H[k][0].reshape(-1, 3)[:, 2]; d.text(P([F[k].centroid.coords[0]])[0], f'{k[-4:]}\n{z.max():.0f}', fill=(255, 255, 0), font=f, anchor='mm')
    d.line(P(o.exterior.coords), fill=(255, 0, 0), width=3); im.save(HERE / 'shots/02-outline.png')
