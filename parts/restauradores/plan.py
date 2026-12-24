# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The floor of the place as polygons by kind, from the simple city's surface (far/cache/mesh.npz), so the borders meet it; heights from the same model.
from plan import plan, z     or: uv run -q --with numpy --with shapely --with pillow python parts/restauradores/plan.py     draws cache/plan.png"""
import json, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box, unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
KINDS = list(json.loads((ROOT / 'far/data/index.json').read_text())['kinds']) if 'kinds' in json.loads((ROOT / 'far/data/index.json').read_text()) else 'asphalt sett tram rail ballast tram_up steps lane square pavement path green block quay pool stone'.split()
BOX = (-215, 60, 45, 410)
def far():
    """The simple city's flat surfaces near us, as polygons by kind."""
    m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'], m['K']; c = X.mean(1); e = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); up = np.abs(e[:, 2]) > .3 * np.linalg.norm(e, axis=1)
    ok = (c[:, 0] > BOX[0] - 9) & (c[:, 0] < BOX[2] + 9) & (c[:, 1] > BOX[1] - 9) & (c[:, 1] < BOX[3] + 9) & up; T, K = X[ok][..., :2], K[ok]
    return {k: unary_union(shapely.buffer(shapely.polygons(T[K == i]), .004, join_style='mitre')).buffer(-.004, join_style='mitre') for i, k in enumerate(KINDS) if (K == i).any()}, X[ok], K
ROOM = Polygon([(-92, 82), (-70.5, 82), (-70.5, 89.2), (-58, 89.2), (-58, 105.02), (-34.17, 105.02), (-34.17, 123.35), (-30.1, 123.35), (-30.1, 129.25), (31.3, 129.0), (30.9, 130.47), (30.5, 131.95), (30.1, 133.43), (29.7, 134.9), (20, 160), (12.2, 203), (11.82, 203.93), (11.45, 204.85), (11.07, 205.77), (10.7, 206.7), (3.8, 230.4), (2.85, 232.2), (1.9, 234), (.95, 235.8), (0, 237.6),
    (-9, 260.3), (-8.35, 262.9), (-7.7, 265.5), (-7.05, 268.1), (-6.4, 270.7), (-41, 370), (-42.08, 373.38), (-43.15, 376.75), (-44.22, 380.12), (-45.3, 383.5), (-98, 360), (-112, 405), (-214, 405), (-214, 372), (-198, 352), (-198, 300), (-150, 160), (-120, 120)])      # what this part brings; the points towards Sao Domingos are theirs (parts/sao_domingos/data/seams.json)
UP = 'w694602933 w695738805 w696272480 w696272479 w694602937 w697653321 w762688198 w762688199'.split()      # raised surfaces the map draws with their true kerbs
MIDDLE = 'w694602933'                                                                                         # the island of the obelisk
YARDS = [[(-70, 352), (-20, 352), (-20, 268.5), (-32, 263.5), (-38, 266), (-41.5, 273.6), (-70, 300)], [(-70, 150), (-36, 150), (-36, 176), (-34, 180.5), (-41.5, 189), (-62, 188), (-70, 185)], [(-20.5, 175), (-8, 175), (-8, 186), (-19, 182)]]      # closed courts, not ours
RAISED = [[(-86.6, 176), (-87.2, 193), (-75, 197), (-76.5, 199.5), (-71, 202), (-59.5, 206), (-58, 200), (-70, 180)], [(-172, 252), (-164.6, 252), (-166.5, 262), (-172, 262)], [(-78.3, 108.75), (-78.19, 108.5), (-77.38, 106.06), (-77.24, 106.06), (-77.16, 106.24), (-77.52, 108.38), (-77.55, 108.75)]]                                                         # pavement that the simple city takes for road
SETT = [[(-125, 70), (45, 70), (45, 150), (-78, 150), (-86, 181), (-110, 174)], [(-103.5, 352.6), (-100.6, 346), (-30, 372), (-30, 392)], [(-220, 320), (-193, 320), (-186.5, 341.5), (-192, 360), (-220, 360)]]       # setts south of the square, in Rua dos Condes and the side lanes; the square itself is asphalt
# The pavement round Rossio's north-west corner: the map's footway, on to the west houses' fronts (y 86.75, x -69.28) and over the end of parts/calcada_square's pavement; its edge there runs from the house's corner to where both kerbs meet
CORNER = 'w762688199'; ROUND = Polygon([(-70.5, 82), (-70.5, 89.4), (-70, 90), (-46.9, 91.4), (-45.6, 91.3), (-44.98, 90.94), (-44.15, 90.1), (-43.4, 89.15), (-46.9, 86.65), (-69.25, 86.65), (-69.25, 82)])
def parts(g): return [p for p in shapely.get_parts(g) if p.geom_type == 'Polygon' and p.area > .05]
def plan():
    """region (all floor), up (raised), road, sett (part of road), middle (obelisk's island), stairs (openings), walls."""
    M = json.loads((HERE / 'data/map.json').read_text()); F, _, _ = far(); A = {k: Polygon(v['ring'], v['holes']).buffer(0) for k, v in M['areas'].items()}
    houses = unary_union([g for k, g in A.items() if 'building' in M['areas'][k]['tags'] and M['areas'][k]['tags'].get('building') != 'roof' and g.area > 30])
    region = ROOM.difference(unary_union([houses, *map(Polygon, YARDS)])); region = max(parts(region.buffer(-.4).buffer(.4)), key=lambda g: g.area)
    turn = max(parts(unary_union([A[CORNER], ROUND]).buffer(.05).buffer(-.05)), key=lambda g: g.area); region = unary_union([region, turn]).buffer(.01, join_style='mitre').buffer(-.01, join_style='mitre'); houses = houses.difference(turn)
    known = unary_union([turn, *[A[k] for k in UP], *map(Polygon, RAISED)]).buffer(.02); zone = unary_union([A['w694602937'], A['w697653321'], A[MIDDLE], Polygon([(-141, 167), (-193, 343), (-150, 352), (-103, 352), (-101, 344), (-60, 204), (-84, 182), (-105.6, 177)])]).buffer(.1)      # in here the map's kerbs count, elsewhere the simple city's
    low = unary_union([F[k] for k in ('asphalt', 'sett')]).difference(zone).union(zone).difference(known); up = region.difference(low).buffer(-.12).buffer(.12); up = unary_union([up, known.intersection(region)]); up = unary_union([g for g in parts(up) if g.area > 1.5]); road = region.difference(up)
    road = unary_union([g for g in parts(road) if g.area > 3]); up = region.difference(road)
    chip = unary_union([g for g in parts(up) if g.area < 5 and g.boundary.intersection(road.buffer(.15)).length > .5 * g.length]).buffer(.12); up, road = up.difference(chip), unary_union([road, chip.intersection(region)])      # splinters the map leaves in the roadway
    mouth = LineString([(-191., 339.), (-200., 335.6)]).buffer(2.7, cap_style='flat'); up, road = up.difference(mouth), unary_union([road, up.intersection(mouth)])      # the Glória's tracks come down to the roadway (gloria.py)
    green = F['green'].intersection(up).intersection(box(-215, 353, -110, 405)).buffer(-.3).buffer(.3).simplify(.05); green = unary_union([g for g in parts(green) if g.area > 5])      # not the cut end of the Avenida's lawn at (-189.6, 404)
    return dict(turn=turn, beside=box(-58.05, 89.2, -36, 105).difference(turn), green=green, M=M, A=A, F=F, houses=houses, region=region, up=up, road=road, sett=road.intersection(unary_union([*map(Polygon, SETT)])), middle=A[MIDDLE].intersection(region))
def draw(p, s=6, name='plan.png', box_=None):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = box_ or p['region'].buffer(6).bounds; im = Image.new('RGB', (int((x1 - x0) * s), int((y1 - y0) * s)), 'white'); d = ImageDraw.Draw(im); q = lambda c: [((x - x0) * s, (y1 - y) * s) for x, y in c]
    def fill(g, c):
        for a in parts(g): d.polygon(q(a.exterior.coords), fill=c); [d.polygon(q(i.coords), fill='white') for i in a.interiors]
    for g, c in ((p['up'], '#ecd9a6'), (p['road'], '#777'), (p['sett'], '#a98f80'), (p['middle'], '#c9a')): fill(g, c)
    fill(p['houses'], '#e4e4e4')
    for a in p['M']['areas'].values():
        if 'barrier' in a['tags']: d.line(q(a['ring']), fill='#06c', width=1)
    for l in p['M']['lines'].values():
        t = l['tags']; c = '#d00' if t.get('highway') == 'steps' else '#06c' if t.get('barrier') == 'kerb' else '#080' if 'barrier' in t else None
        if c: d.line(q(l['pts']), fill=c, width=2)
    for x, y, t in p['M']['nodes']:
        c = {'street_lamp': 'orange', 'traffic_signals': 'red', 'kerb': '#00f'}.get(t.get('highway') or t.get('barrier'), 'green' if 'natural' in t else None)
        if c: a, b = q([(x, y)])[0]; d.ellipse([a - 4, b - 4, a + 4, b + 4], fill=c)
    for x in range(int(x0 // 20 * 20 + 20), int(x1), 20): d.line(q([(x, y0), (x, y1)]), fill='#bbb'); d.text(q([(x, y0 + 4)])[0], str(x), fill='#000')
    for y in range(int(y0 // 20 * 20 + 20), int(y1), 20): d.line(q([(x0, y), (x1, y)]), fill='#bbb'); d.text(q([(x0, y)])[0], str(y), fill='#000')
    im.save(HERE / 'cache' / name)
if __name__ == '__main__':
    p = plan(); draw(p); print({k: round(p[k].area) for k in ('region', 'up', 'road', 'sett', 'middle')}, len(parts(p['road'])), len(parts(p['up'])))
