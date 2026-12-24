# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline and plan picture: place.json, shots/01-plan.jpg, data/border.json. Small (data/map.json, laser), no queue, about 10 s.
uv run -q --python 3.13 --with shapely --with pillow --with numpy --with rasterio --with pyproj python parts/estrela/plan.py"""
import sys; sys.path[:0] = ['tools']
import guard, json, pathlib, numpy as np, shapely
from shapely import Polygon, LineString
from PIL import Image, ImageDraw, ImageFont
from height import height
HERE = pathlib.Path(__file__).resolve().parent; M = json.loads((HERE / 'data/map.json').read_text()); L = lambda i: M['lines'][str(i)]['xy']
PARK, BURRA = Polygon(L(23697561)), Polygon(L(412107418)); BLOCK = Polygon(M['areas']['r3241455']['rings'][0][0]); CHURCH = Polygon(L(96359439))
# the kerb of the garden on Rua da Estrela and Rua de Sao Jorge; the south and west edges of the square by hand from map and laser
kerb = [p for p in L(1286594751) if p[1] > 588]
square = Polygon([(-1819.03, 571.75), (-1812.8, 598.6), (-1799.6, 605.1), (-1792.8, 602.8), (-1785.7, 605.4), (-1760.2, 620.8), (-1752.9, 611.6), (-1756, 589.2), (-1729, 572.9), (-1709.5, 560.1), (-1693.2, 546.8), (-1681.3, 535.1), (-1668.8, 520), (-1660.5, 508.5), (-1649.5, 495.5), (-1657.8, 488.7), (-1661.2, 488.4), (-1669.6, 484), (-1694.1, 471.3), (-1706.6, 464.8), (-1741.7, 446.7), (-1743.9, 441.7), (-1750.4, 438.4), (-1755, 439.4), (-1786.7, 423.3), (-1793.3, 430.4), (-1778.8, 437.8), (-1786.8, 447)])
south = LineString([(-1786.7, 423.3), (-1755, 439.4), (-1741.7, 446.7), (-1706.6, 464.8), (-1657.8, 488.7)]).buffer(2.6, cap_style='flat')     # pavement of the houses opposite
garden = shapely.unary_union([PARK.buffer(3, join_style='mitre') - Polygon([(-1666, 521), (-1571, 585.6), (-1535, 517), (-1519, 505), (-1500, 440), (-1700, 440)]), PARK, Polygon(kerb + [(-1600, 650)]).buffer(0)])
# Calcada da Estrela down to Sao Bento (main, 23 December): the street between the house fronts and the first row of houses on both sides
ROAD = LineString(L(47183750)); BENTO = shapely.make_valid(Polygon(json.loads((HERE.parent / 'sao_bento/place.json').read_text())['outline']))
HOUSES = {k: Polygon(a['rings'][0][0]) for k, a in M['areas'].items() if 'building' in a['tags']}
street = ROAD.buffer(9, cap_style='flat') - shapely.unary_union(list(HOUSES.values())); street = max(shapely.get_parts(street), key=lambda g: g.area)
ROWS = {k: h for k, h in HOUSES.items() if h.distance(street) < .6 and h.intersection(ROAD.buffer(12, cap_style='flat')).area > 12 and h.intersection(BENTO).area < 5}
ROWS['w476388074'] = HOUSES['w476388074']; YARD = (HOUSES['w476388074'].buffer(7) & ROAD.buffer(20, cap_style='flat')) - shapely.unary_union(list(HOUSES.values()))     # one house stands back 5 m behind a yard
YARD = max(shapely.get_parts(YARD), key=lambda g: g.intersection(street).area)
mouth = Polygon([(-1432.23, 315.32), (-1426, 325), (-1415.55, 325.41), (-1412.2, 317.2), (-1420, 308.55), (-1421.09, 308.61), (-1432.8, 304.37)])     # crossing at the end: meets Sao Bento's line and the corner of their first house
calcada = (shapely.unary_union([street, mouth, YARD, *ROWS.values()]).buffer(1.2, join_style='mitre').buffer(-1.2, join_style='mitre') - BENTO.buffer(.02)).buffer(0)
zone = shapely.unary_union([square.buffer(0), garden, BLOCK, south, calcada]).buffer(.4, join_style='mitre').buffer(-.4, join_style='mitre'); zone = max(shapely.get_parts(zone), key=lambda g: g.area)
OUT = [[round(x, 2), round(y, 2)] for x, y in Polygon(zone.exterior).simplify(.25).exterior.coords[:-1]]; Z = Polygon(OUT)
if __name__ == '__main__':
    assert Z.is_valid
    for f in sorted(HERE.parent.glob('*/place.json')):
        if f.parent == HERE or f.parent.name == 'vehicles': continue
        o = shapely.make_valid(Polygon(json.loads(f.read_text())['outline'])); a = o.intersection(Z).area
        assert a < .5, (f, a)
    # houses of the simple city that we replace although their middle may lie outside: only the block with the church
    (HERE / 'place.json').write_text(json.dumps({'name': 'Basílica da Estrela', 'add': 'addEstrela', 'outline': OUT, 'hide': [[[round(x, 1), round(y, 1)] for x, y in g.exterior.coords[:-1]] for g in [BLOCK, *ROWS.values()]], 'noCars': [[[round(x, 1), round(y, 1)] for x, y in PARK.exterior.coords[:-1]]]}))
    ring = Z.exterior; ds = np.arange(0, ring.length, 15); pts = [ring.interpolate(d) for d in ds]; g, _ = height([p.x for p in pts], [p.y for p in pts]); (HERE / 'data/border.json').write_text(json.dumps([[round(p.x, 1), round(p.y, 1), round(float(z), 2)] for p, z in zip(pts, g)]))
    x0, x1, y0, y1, S = -1900, -1385, 285, 775, 4; W, H = int((x1 - x0) * S), int((y1 - y0) * S); P = lambda q: [((x - x0) * S, (y1 - y) * S) for x, y in q]
    X, Y = np.meshgrid(np.arange(x0, x1, 2), np.arange(y1, y0, -2)); gr, su = [a.reshape(X.shape) for a in height(X.ravel(), Y.ravel())]; dy, dx = np.gradient(su, 2); sh = np.clip(.95 + .2 * (dx * -.7 + dy * -.7) / np.sqrt(1 + dx ** 2 + dy ** 2), .55, 1.1)
    im = Image.fromarray((np.stack([np.full(X.shape, c) for c in (232, 228, 218)], -1) * sh[..., None]).clip(0, 255).astype(np.uint8)).resize((W, H), 1); d = ImageDraw.Draw(im, 'RGBA')
    F = lambda s: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', s)
    for p in shapely.get_parts(shapely.make_valid(PARK)): d.polygon(P(p.exterior.coords), fill=(120, 165, 90, 120))
    d.polygon(P(BURRA.exterior.coords), fill=(120, 165, 90, 120))
    for i, l in M['lines'].items():
        t = l['tags']; h = t.get('highway'); q = P(l['xy'])
        if len(q) < 2: continue
        if h in ('primary', 'secondary', 'tertiary', 'residential', 'service', 'primary_link', 'secondary_link', 'tertiary_link'): d.line(q, fill=(95, 95, 100, 110), width=int(5.5 * S), joint='curve')
        elif h in ('footway', 'steps') and Z.intersects(LineString(l['xy'])): d.line(q, fill=(200, 150, 80, 230), width=S * 2)
    for i, l in M['lines'].items():
        t = l['tags']; q = P(l['xy'])
        if len(q) < 2: continue
        if t.get('railway') == 'tram': d.line(q, fill=(200, 60, 30, 255), width=3)
        elif t.get('barrier') == 'kerb': d.line(q, fill=(60, 60, 60, 160), width=2)
        elif t.get('natural') == 'water': d.polygon(q, fill=(70, 140, 200, 220))
    for k, a in M['areas'].items():
        if 'building' in a['tags']:
            for r in a['rings']:
                own = Z.contains(Polygon(r[0]).representative_point()); d.polygon(P(r[0]), fill=(205, 140, 105, 230) if own else (150, 140, 130, 150), outline=(80, 50, 40, 255))
                for h in r[1:]: d.polygon(P(h), fill=(232, 228, 218, 255))
    d.polygon(P(CHURCH.exterior.coords), fill=(250, 245, 235, 255), outline=(60, 40, 30, 255))
    a, b = P([(-1776.7, 496.2)])[0]; d.ellipse([a - 9.5 * S, b - 9.5 * S, a + 9.5 * S, b + 9.5 * S], fill=(255, 255, 255, 255), outline=(60, 40, 30, 255), width=3)
    for at, g_ in M['city-trees']:
        (x, y), = P(g_[:1])
        if Z.contains(shapely.Point(g_[0])): d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(30, 100, 40, 200))
    d.line(P(OUT + OUT[:1]), fill=(215, 0, 90, 255), width=7)
    for p, z in list(zip(pts, g))[::3]:
        (x, y), = P([(p.x, p.y)]); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(215, 0, 90, 255)); d.text((x + 9, y - 12), f'{z:.1f}', fill=(130, 0, 60, 255), font=F(27), stroke_width=3, stroke_fill=(255, 255, 255, 230))
    for x, y, s, t in [(-1850, 522, 30, 'CONVENT\n(closed)'), (-1776, 520, 24, 'BASILICA'), (-1752, 545, 26, 'forecourt'), (-1737, 484, 26, 'Jardim da\nBurra'), (-1735, 520, 24, 'tram loop'), (-1762, 578, 32, 'Praça da Estrela'), (-1640, 655, 44, 'JARDIM DA ESTRELA'), (-1600, 696, 30, 'BANDSTAND'), (-1706, 532, 30, 'MAIN GATE'), (-1672, 700, 26, 'library'), (-1682, 722, 26, 'lake'), (-1700, 613, 26, 'lake, café'), (-1533, 552, 26, 'hill 74.5'),
                       (-1605, 520, 28, 'old hospital\n(simple city)'), (-1758, 680, 28, 'Rua da Estrela  ->'), (-1640, 762, 28, 'Rua de São Jorge'), (-1562, 757, 26, 'Av. Pedro Álvares Cabral ->'), (-1520, 676, 26, 'Rua João A. Rosa'), (-1890, 610, 28, '<- Av. Infante Santo,\nRua Domingos Sequeira'), (-1880, 435, 28, 'Rua de João de Deus\n<- tram 28 to Prazeres'), (-1640, 415, 28, 'CALÇADA\nDA ESTRELA'), (-1560, 312, 28, 'São Bento, own session ->'), (-1500, 545, 26, 'side gate ->')]:
        d.multiline_text(P([(x, y)])[0], t, fill=(20, 20, 30, 255), font=F(s), stroke_width=4, stroke_fill=(255, 255, 255, 220))
    d.line(P([(-1890, 300), (-1840, 300)]), fill=(0, 0, 0, 255), width=6); d.text(P([(-1878, 309)])[0], '50 m', fill=(0, 0, 0, 255), font=F(30))
    d.text((20, 15), 'Basílica da Estrela, plan: pink = our outline with ground heights (m, project level), dots = trees of the city list', fill=(0, 0, 0, 255), font=F(32), stroke_width=4, stroke_fill=(255, 255, 255, 230))
    im.convert('RGB').save(HERE / 'shots/01-plan.jpg', quality=88); json.dump({'road': L(47183750), 'houses': {k: [[round(x, 2), round(y, 2)] for x, y in h.exterior.coords] for k, h in ROWS.items()}}, open(HERE / 'data/calcada.json', 'w')); print('street', round(street.area), 'houses', len(ROWS), 'rows', round(sum(h.area for h in ROWS.values())), 'end', [q for q in OUT if q[1] < 335])
    print('area', round(Z.area), 'points', len(OUT), 'overlaps none', im.size)
