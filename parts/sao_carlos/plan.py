# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline of the place -> place.json, borders with heights -> data/borders.json, plan picture -> shots/01-plan.jpg.
study.py and laser.py first, then:  uv run -q --with numpy --with 'shapely>=2.1' --with pillow python parts/sao_carlos/plan.py"""
import json, pathlib, sys
if __name__ != '__main__': raise ImportError('plan.py writes place.json as it runs: read the outline from place.json or field.py instead')
ROOT = pathlib.Path(__file__).resolve().parents[2]; HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'tools')); import guard
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from PIL import Image, ImageDraw, ImageFont
from laser import at
m = json.loads((HERE/'cache/map.json').read_text()); valid = shapely.make_valid
H = {h['id']: valid(shapely.unary_union([valid(Polygon(r)) for r in h['rings']])) for h in m['houses']}
NAME = {h['id']: h['tags'].get('name', '') for h in m['houses']}
# the ground we take, by hand along streets and backs of houses; neighbours are cut out below
ZONE = Polygon([(-392, -284), (-397, -303), (-409.5, -331), (-430, -375), (-452, -409), (-446, -424), (-455, -450), (-466, -478), (-478, -503), (-481, -541), (-428, -561), (-412, -553), (-372, -565), (-362, -579), (-346, -575),
                (-338, -584), (-330, -578), (-292, -589), (-256, -599), (-246, -597), (-245, -585), (-241.5, -566.5), (-228, -556), (-213, -535), (-206, -515), (-203, -497), (-201, -470), (-192, -400), (-192, -362), (-189, -318), (-194, -300), (-250, -285), (-300, -285), (-340, -300)])
ZONE = ZONE.union(LineString(next(w['line'] for w in m['ways'] if w['id'] == 23658617)).buffer(8).intersection(shapely.box(-260, -600, -126, -480))).union(shapely.box(-247, -601, -205, -545))      # Calçada de São Francisco down to Rua Nova do Almada (main, 23 December)
CALCADA_ROW = ['w97030531', 'w97030535', 'w96319799', 'w96319734', 'r1388436', 'w96319704']
SOUTH_ROW = ['w96321726', 'w96321678', 'w96321685', 'w96321679', 'w95417208', 'w96319743', 'w96319733', 'w96319664', 'w96319671', 'w96322603', 'w96322606', 'r7084698']      # Rua Vitor Cordon, south side; two of António Maria Cardoso
EAST_ROW = ['w97032413', 'w97032427', 'w97032418', 'w96321701', 'w96321709', 'w96321710', 'w97030536', 'w97032410']      # Rua Ivens, east side
SKIP = {'w96322622', 'w96322608', 'w96322587', 'w96322591', 'w96321714', 'w96319691', 'w96319677', 'w96319754', 'w97032436', 'w97032417', 'w97032425', 'w97032412', 'w96321674', 'w96319729', 'w708582967'}
others = {}
for f in sorted(ROOT.glob('parts/*/place.json')):
    d = json.loads(f.read_text())
    if f.parent.name not in ('sao_carlos', 'vehicles') and len(d['outline']) > 3 and (g := valid(Polygon(d['outline']))).intersects(ZONE.buffer(60)): others[f.parent.name] = g
taken = shapely.unary_union(list(others.values()))
mine = {k: g for k, g in H.items() if k not in SKIP and (g.intersection(ZONE).area > .6*g.area or k in EAST_ROW + SOUTH_ROW + CALCADA_ROW) and g.intersection(taken).area < .3*g.area}
lost = {k: g for k, g in H.items() if k not in mine and g.intersects(ZONE)}
area = ZONE.union(shapely.unary_union(list(mine.values()))).difference(shapely.unary_union([g.buffer(.02) for g in lost.values()])).difference(taken.buffer(.01, join_style='mitre'))
area = area.buffer(-.6, join_style='mitre').buffer(.6, join_style='mitre').difference(taken.buffer(.01, join_style='mitre'))      # no slivers
area = max(shapely.get_parts(area), key=lambda g: g.area)
mine = {k: g for k, g in H.items() if area.intersection(g).area > .6*g.area}      # also a house in a court that no list names
def one_ring(g):      # an outline is one ring: a hole is joined to the outside by a 2 cm slit (as parts/chiado/walk.py)
    while g.interiors:
        a, b = shapely.shortest_line(Polygon(g.interiors[0]), g.exterior).coords; g = max(shapely.get_parts(g.difference(LineString([a, b]).buffer(.01))), key=lambda q: q.area)
    return g
area = valid(shapely.set_precision(one_ring(area.simplify(.03)).buffer(-.01), .001))
area = max(shapely.get_parts(area), key=lambda g: g.area) if area.geom_type != 'Polygon' else area
area = area.simplify(.004); assert area.is_valid and not area.interiors, 'outline'      # rounded joins leave hundreds of 1 mm corners
for n, g in others.items(): assert area.intersection(g).area < .5, (n, area.intersection(g).area)
ring = lambda g: [[round(a, 3), round(b, 3)] for a, b in g.exterior.coords[:-1]]
hide = [[[round(a, 1), round(b, 1)] for a, b in q.exterior.coords[:-1]] for g in mine.values() for q in shapely.get_parts(g) if q.geom_type == 'Polygon']
(HERE/'place.json').write_text(json.dumps({'name': 'Teatro São Carlos', 'add': 'addSaoCarlos', 'outline': ring(area), 'hide': hide, 'noCars': [ring(area)]}, ensure_ascii=False))
# every street that crosses the outline: where, how high (laser), whose ground lies behind
def behind(p): return next((n for n, g in others.items() if g.distance(p) < 1.5), 'simple city')
gates = []
for w in m['ways']:
    t = w['tags']; k = t.get('highway')
    if k not in ('residential', 'tertiary', 'pedestrian', 'steps', 'unclassified', 'service') or 'level' in t: continue
    x = LineString(w['line']).intersection(area.exterior)
    for p in shapely.get_parts(x):
        if p.geom_type == 'Point' and not any(Point(q['at']).distance(p) < 9 for q in gates): gates.append({'name': t.get('name', k), 'at': [round(p.x, 1), round(p.y, 1)], 'z': round(at(p.x, p.y, 1), 2), 'to': behind(p)})
(HERE/'data/borders.json').write_text('[\n' + ',\n'.join(json.dumps(g, ensure_ascii=False) for g in gates) + '\n]\n')
print('area m2', round(area.area), 'houses', len(mine), 'corners', len(ring(area)))
for g in gates: print(g)
print('left out inside the zone:', {k: NAME[k] or round(g.area) for k, g in lost.items() if g.intersection(ZONE).area > 40 and g.intersection(taken).area < .5*g.area})
(HERE/'data/houses-in.json').write_text(json.dumps(sorted(mine)))

S, X0, X1, Y0, Y1 = 4, -520, -100, -640, -262; F = lambda n: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', n)
im = Image.new('RGB', ((X1 - X0)*S, (Y1 - Y0)*S), '#f4f1ea'); d = ImageDraw.Draw(im); q = lambda p: ((p[0] - X0)*S, (Y1 - p[1])*S)
def fill(g, c, o=None, w=1):
    for p in shapely.get_parts(g):
        if p.geom_type != 'Polygon': continue
        d.polygon([q(a) for a in p.exterior.coords], fill=c)
        for i in p.interiors: d.polygon([q(a) for a in i.coords], fill='#f4f1ea')
        if o: d.line([q(a) for a in p.exterior.coords], fill=o, width=w)
COL = dict(zip(others, ('#cfe3f5', '#e4d4ef', '#ffe0ad', '#f7cfcf', '#d5edcb', '#cdeeea', '#eee6b0', '#e8d8c8')))
fill(area, '#ffffff')
for n, g in others.items(): fill(g, COL[n])
for k, g in H.items(): fill(g, '#d9b58c' if k in mine else '#d8d5cf', '#6b6459')
BIG = {'w96321688': '#c0392b', 'w146784835': '#2e6da4', 'w96321716': '#3b8f5a', 'r3264274': '#b8860b', 'w96319775': '#8e6bb0', 'w96636855': '#8a7a66', 'w426369217': '#e07b6d'}
for k, c in BIG.items(): fill(H[k], c, 'black')
for w in m['ways']:
    if w['tags'].get('railway') == 'tram': d.line([q(p) for p in w['line']], fill='#c2185b', width=3)
    if w['tags'].get('highway') == 'steps' and 'level' not in w['tags']: d.line([q(p) for p in w['line']], fill='#7a4a12', width=7)
d.line([q(p) for p in area.exterior.coords], fill='#d81b1b', width=5)
def text(p, s, n=20, c='black', b='white'):
    x, y = q(p); box = d.textbbox((x, y), s, font=F(n), anchor='mm'); box = [box[0] - 4, box[1] - 3, box[2] + 4, box[3] + 3]
    dx = max(0, 4 - box[0]) - max(0, box[2] - im.width + 4); d.rectangle([box[0] + dx, box[1], box[2] + dx, box[3]], fill=b); d.text((x + dx, y), s, font=F(n), fill=c, anchor='mm')
for g in gates: x, y = q(g['at']); d.ellipse([x - 8, y - 8, x + 8, y + 8], fill='#d81b1b'); text((g['at'][0], g['at'][1] + 5), f"{g['z']:.1f}", 19, '#a00000')
for p, s in {(-345, -400): '1 Teatro São Carlos', (-331, -349): '2 Largo de São Carlos', (-397, -397): '3 São Luiz', (-330, -468): '4 Museu do Chiado', (-262, -462): '5 Belas-Artes', (-263, -556): '6 Palácio Iglésias', (-226, -500): '7 Largo da Academia', (-377, -450): 'Picadeiro', (-354, -492): 'Hospital'}.items(): text(p, s, 21, 'white', '#333333')
for p, s in {(-398, -338): 'R. António Maria Cardoso', (-336, -520): 'R. Serpa Pinto', (-250, -393): 'R. Capelo', (-199, -400): 'R. Ivens', (-275, -345): 'R. Anchieta', (-340, -318): 'Paiva de Andrada', (-398, -505): 'Duques de Bragança', (-310, -575): 'R. Vítor Cordon (tram 28)', (-378, -352): 'Trav. dos Teatros', (-190, -527): 'Calçada de São Francisco'}.items(): text(p, s, 17, '#222222', '#ffffff')
for n, g in others.items():
    v = g.intersection(shapely.box(X0 + 12, Y0 + 12, X1 - 12, Y1 - 6))
    if v.area > 300: r = max(shapely.get_parts(v), key=lambda a: a.area).representative_point(); text((r.x, r.y), n, 19, '#1a1a1a', COL[n])
d.rectangle([20, im.height - 92, 640, im.height - 14], fill='white'); d.text((32, im.height - 84), 'red line: our outline, red numbers: ground at the border (m)', font=F(19), fill='black'); d.text((32, im.height - 56), 'brown: our houses, pink: tram, north is 18 degrees right of up', font=F(19), fill='black')
d.line([(40, im.height - 22), (40 + 50*S, im.height - 22)], fill='black', width=4); d.text((250, im.height - 34), '50 m', font=F(16), fill='black')
im.thumbnail((1400, 1400)); im.save(HERE/'shots/01-plan.jpg', quality=88)
