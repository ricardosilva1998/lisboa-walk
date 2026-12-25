# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which ground and which houses are ours -> data/outline.json, shots/02-outline.png.   $U parts/alfama/outline.py
The page drops the simple city's triangles, houses and trees by their middle point, so ours are chosen by the same rule: no gap at the border."""
import json, sys
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
from study import HERE, ROOT
import zones
from place import SE, world
# middle lines with the half width that belongs to us
WAYS = {
    'tram': ([(303, -551), (331, -578), (343, -583), (356, -578), (377, -565), (448, -577), (500, -574.5), (548, -569.6), (590, -554.7), (609, -544.7), (627, -529), (634, -511), (637, -494), (642, -482), (662, -453), (670, -442.6), (690, -430), (693, -421), (683, -396), (675.5, -370), (684, -353)], 9),
    'santa luzia': ([(664, -444), (645, -434), (629, -432), (617, -421), (598, -407), (588, -402)], 6),
    'chao da feira': ([(588, -402), (578, -378), (566, -352)], 6),
    'gate': ([(566, -352), (540, -351), (505, -351), (486, -349)], 6),
}
TERRACES = unary_union([Polygon(p).buffer(.05) for p in (zones.POOL_GARDEN, zones.GARDEN, zones.CAFE_ROOF, zones.PORTAS, zones.MIRADOURO, zones.LOWER, zones.RAMP, zones.CAFE_LOW, zones.HELENA, zones.YARD)] + [LineString(zones.PASSAGE_STEPS['line']).buffer(zones.PASSAGE_STEPS['width']/2, cap_style='flat'), Polygon([(708, -410), (713.5, -410), (714.5, -398), (709, -397)]), Polygon([(689.5, -352), (696, -341.5), (698.5, -343), (694, -352)]), Polygon([(659.5, -349), (660, -346.2), (664, -347), (663.5, -349.5)])]).union(Polygon([(642, -495), (650, -477), (655, -470), (664, -457), (670, -458), (661, -470), (650, -482)])).union(LineString([(693.7, -430.2), (696.8, -437.7), (706.9, -457.9)]).buffer(1.6))
WEST = Polygon([(646, -354), (650, -363), (666, -409), (673, -412.6), (686, -404), (684, -380), (680, -350), (664, -350)])          # cafe pavement before the long red palace of Portas do Sol
LARGO = unary_union([Polygon(zones.FORECOURT), Polygon([(303, -545), (320, -540), (360, -556), (366, -565), (353, -609), (345.4, -604.4), *zones.WALL[::-1], (306, -560), (303, -556)]), LineString(zones.WALL).buffer(.35, cap_style='flat', join_style='mitre')])
CHURCH = Polygon([world(*p) for p in ((-9, -19), (40, -21), (88, -24), (91, 16), (40, 24), (-9, 20))])
NOT = {'r19072287', 'w244607010', 'w96319668', 'w96319715', 'w1409787154'}          # castle gate and the house behind its wall (castle), houses west of x 300 and below the cathedral (simple city)
def feet():
    """Footprint of every house of the simple city: union of its triangles seen from above."""
    from simple import houses
    return {k: (unary_union([p for p in map(Polygon, T[:, :, :2]) if p.area > .01]).buffer(.02), T, c, f) for k, (T, c, f) in houses().items()}
def choose(F):
    street = unary_union([LineString(p).buffer(w, cap_style='flat') for p, w in WAYS.values()] + [LARGO, TERRACES, CHURCH, WEST]); near = unary_union([LineString(p).buffer(w + 4) for p, w in WAYS.values()] + [LARGO, TERRACES])
    mine = {'w98550176', 'w169236801', 'w187314198'} | {k for k, (g, *_) in F.items() if k not in NOT and not g.is_empty and g.intersection(near).area > min(12, .25*g.area)}
    for _ in range(3):
        o = unary_union([street] + [F[k][0].buffer(.6, join_style='mitre') for k in mine]).buffer(3, join_style='mitre').buffer(-3, join_style='mitre'); o = max(getattr(o, 'geoms', [o]), key=lambda g: g.area); o = Polygon(o.exterior).simplify(.4)
        mid = {k: v[1].reshape(-1, 3)[:, :2].mean(0) for k, v in F.items()}; more = {k for k in F if k not in NOT and o.contains(Point(mid[k]))}
        if more <= mine: break
        mine |= more
    return o, mine, sorted(k for k in mine if not o.contains(Point(mid[k])))
if __name__ == '__main__':
    F = feet(); o, mine, odd = choose(F); print('outline', round(o.area), 'm2', len(o.exterior.coords), 'corners,', len(mine), 'houses, middle outside:', odd)
    json.dump({'outline': [[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]], 'houses': sorted(mine), 'hide': [[[round(x, 1), round(y, 1)] for x, y in F[k][0].convex_hull.exterior.coords[:-1]] for k in odd]}, open(HERE / 'data/outline.json', 'w'))
    d = json.loads((HERE / 'data/outline.json').read_text()); f = HERE / 'place.json'; f.write_text(json.dumps({**json.loads(f.read_text()), 'outline': d['outline'], 'hide': d['hide']}) + '\n')      # what the shared walk reads
    from PIL import Image, ImageDraw
    im = Image.open(HERE / 'shots/01-plan.png').convert('RGB'); d = ImageDraw.Draw(im, 'RGBA'); P = lambda c: [((x - 300)*4, (-320 - y)*4) for x, y in c]
    for k in mine:
        for g in getattr(F[k][0], 'geoms', [F[k][0]]): d.polygon(P(g.exterior.coords), fill=(255, 200, 0, 90))
    d.line(P(o.exterior.coords), fill=(255, 0, 0, 255), width=5); im.save(HERE / 'shots/02-outline.png')
