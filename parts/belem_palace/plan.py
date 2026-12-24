# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline against the neighbours -> place.json, data/border.json; plan picture -> shots/01-plan.jpg.   ../belem_river/run.sh ../belem_palace/plan.py
South: exactly the jagged north line of parts/belem_river/place.json (whole triangles of the simple city; footbridge and round stair stay theirs): run again whenever they change it. Elsewhere along house backs and garden walls; no border runs along the middle of a street."""
import sys; sys.path.insert(0, 'parts/belem_river')
import glob, json, re
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from osm import ROOT
from shapes import HERE
sys.path.insert(0, str(ROOT / 'tools')); from height import height
RIVER = [(-5737, -221.4), (-5704, -224.0), (-5671, -227.3), (-5550, -236.9), (-5528, -239.1), (-5495, -243.6), (-5440, -253.5), (-5385, -265.2), (-5350, -273.55)]      # old straight line, NORTH in parts/belem_river/outline.py; we reach 25 m past it and their outline cuts us back
BASE = [(x, y - 25) for x, y in RIVER] + [(-5350, -215), (-5348, -208), (-5345, -198), (-5347, -183), (-5343, -170), (-5350, -156),      # east: car park wall, west side of the earthquake museum, over Rua da Junqueira
    (-5385, -145), (-5432, -130), (-5495, -103), (-5503, -90), (-5501, -75), (-5490, -77), (-5485.7, -67.3), (-5499.9, -63.8), (-5490, -3.5), (-5490, 0), (-5486, 19),      # house fronts; mouth of Rua do Embaixador; over Calcada da Ajuda at y 19 to 26
    (-5504.5, 26), (-5524, 27), (-5532, 28), (-5535, 56), (-5553, 63), (-5552, 94), (-5558, 94.5), (-5620, 103), (-5621, 109.5), (-5676, 73), (-5717, 33), (-5730.5, 20), (-5719, 16),      # palace grounds: north and west wall
    (-5719, -46), (-5727, -66), (-5725.5, -72), (-5732, -98), (-5723, -104)]      # over Rua de Belem to the three houses that close the square in the west
H = json.loads((HERE / 'data/plots.json').read_text()); S = json.loads((HERE / 'data/shapes.json').read_text()); T = json.loads((HERE / 'data/trees.json').read_text())
def number(a): m = re.search(r', (\d+)', a); return int(m[1]) if m else 0
def ours(h):
    a, n = h['address'], number(h['address'])
    if a.startswith('Rua da Junqueira'): return (394 <= n <= 520 and n % 2 == 0 or 317 <= n <= 345 and n % 2) and h['id'] != '3202805058001'
    if a.startswith('Calçada da Ajuda'): return 2 <= n <= 64
    return a.startswith('Rua Embaixador, 210') or a.startswith('Praça Afonso de Albuquerque') or a.startswith('Calçada da Ajuda, Pal')
def outline():
    river = Polygon(json.loads((ROOT / 'parts/belem_river/place.json').read_text())['outline'])
    g = unary_union([Polygon(BASE).buffer(0)] + [Polygon(h['ring']).buffer(.05) for h in H if ours(h)]).buffer(1.2, join_style='mitre').buffer(-1.2, join_style='mitre')
    g = Polygon(max(getattr(g, 'geoms', [g]), key=lambda q: q.area).exterior).simplify(.15)      # simplify first, cut last: the shared line stays exact
    g = g.difference(river.buffer(.002, join_style='mitre')); return Polygon(max(getattr(g, 'geoms', [g]), key=lambda q: q.area).exterior)
def snap(g):
    """Along whole triangles of the simple city, as in parts/belem_river/outline.py: the page takes away those with their middle inside, a straight edge would leave holes. The river side stays exactly theirs."""
    from importlib import util
    s = util.spec_from_file_location('city_tiles', ROOT / 'parts/cais_do_sodre/tiles.py'); t = util.module_from_spec(s); s.loader.exec_module(t); X = t.read(g.buffer(60).bounds)[0]; q = shapely.polygons(X[:, :, :2]); k = shapely.area(q) > 1e-3; X, q = X[k], q[k]; c = X.mean(1); m = shapely.contains_xy(g, c[:, 0], c[:, 1])
    river = Polygon(json.loads((ROOT / 'parts/belem_river/place.json').read_text())['outline']); land = shapely.union_all(q, grid_size=.01); mine = shapely.union_all(q[m], grid_size=.01); keep = g.difference(land.buffer(.02)).union(g.intersection(river.buffer(1.5)))
    g = mine.union(keep).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre').buffer(-.1, join_style='mitre').buffer(.1, join_style='mitre').difference(river.buffer(.002, join_style='mitre')); g = shapely.set_precision(g, .01); return Polygon(max(getattr(g, 'geoms', [g]), key=lambda p: p.area).exterior)      # -.1 +.1: no needles that cross themselves once rounded
def laser(p): return height(np.array([q[0] for q in p]), np.array([q[1] for q in p]))[0]      # all points in one call (it opens the scan each time); not cache/scan.npz, which ends at y -260
def city():
    """z of the simple city's loaded ground at a point"""
    c = np.load(HERE / 'cache/city.npz')['T'].astype(float); a, b, d = c[:, 0], c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]; det = b[:, 0]*d[:, 1] - b[:, 1]*d[:, 0]; ok = np.abs(det) > 1e-9; a, b, d, det = a[ok], b[ok], d[ok], det[ok]
    def at(x, y):
        px, py = x - a[:, 0], y - a[:, 1]; u, v = (px*d[:, 1] - py*d[:, 0])/det, (b[:, 0]*py - b[:, 1]*px)/det; i = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); return float((a[:, 2] + u*b[:, 2] + v*d[:, 2])[i].max()) if i.any() else None
    return at
def draw(g, border):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f, a = plt.subplots(figsize=(19, 17.6)); a.set_facecolor('#efece4')
    def fill(r, c, **k): a.fill(*zip(*r), color=c, lw=k.pop('lw', 0), **k)
    for h in H: fill(h['ring'], '#d9d5cc' if not ours(h) else '#e3b98f', ec='#9a9488', lw=.5)
    fill(list(g.exterior.coords), '#ffffff', alpha=.35)
    for k, s in S.items():
        t = s['tags']; r = s['rings']
        if r and (t.get('landuse') == 'grass' or t.get('leisure') == 'garden'): [fill(q, '#c5d9a8', alpha=.75) for q in r]
    for k, c in (('r15475183', '#d98880'), ('r15475185', '#e8a09a'), ('r15482506', '#d98880'), ('r15482507', '#ecc3bd'), ('r15482569', '#ecc3bd'), ('r15482600', '#ecc3bd'), ('r15482599', '#ecc3bd'), ('r15482423', '#ecc3bd'), ('r15482424', '#ecc3bd'), ('r15482509', '#ecc3bd')): fill(S[k]['rings'][0], c, ec='#7b241c', lw=1)
    for r in S['r5363219']['rings'][:1]: fill(r, '#b8c4ce', ec='#2c3e50', lw=1.4)
    for k, s in S.items():
        t = s['tags']; r = s['rings'] or [s['line']]
        for q in r:
            if t.get('natural') == 'water': fill(q, '#6fa8dc')
            elif t.get('barrier') in ('wall', 'retaining_wall'): a.plot(*zip(*q), color='#7b241c', lw=1.5)
            elif t.get('barrier') == 'hedge': a.plot(*zip(*q), color='#2e7d32', lw=.7)
            elif t.get('barrier') == 'kerb': a.plot(*zip(*q), color='#8a8a8a', lw=.7)
    inside = [t for t in T if g.contains(Point(t['x'], t['y']))]; a.scatter([t['x'] for t in inside], [t['y'] for t in inside], s=[14 + 7*max(t['h'], 1) for t in inside], color='#4c8c3a', alpha=.45, lw=0)
    for x, y in PILLARS: a.add_patch(plt.Circle((x, y), .9, color='#1b2631'))
    river = json.loads((ROOT / 'parts/belem_river/place.json').read_text())['outline']; a.fill(*zip(*river), color='#5dade2', alpha=.28); a.plot(*zip(*(river + river[:1])), color='#2471a3', lw=1.5)
    a.plot(*g.exterior.xy, color='#c0392b', lw=3)
    for x, y, z, c in border:
        a.plot(x, y, 'o', color='#c0392b', ms=5); q = Point(x, y); n = np.array([x, y]) - np.array(g.representative_point().coords[0]); n = n/np.hypot(*n)*11; a.text(x + n[0], y + n[1], f'{z:.1f}', fontsize=11, color='#c0392b', ha='center', va='center', weight='bold')
    for x, y, s, w in LABELS: a.text(x, y, s, fontsize=w, ha='center', va='center', color='#1b2631', weight='bold', bbox=dict(fc='white', ec='none', alpha=.72, pad=1.5))
    for (x, y), (u, v), s in WAYS: a.annotate('', (u, v), (x, y), arrowprops=dict(arrowstyle='<|-|>', color='#6c3483', lw=2.4)); a.text(u, v, s, fontsize=11, color='#6c3483', ha='center', va='center', weight='bold', bbox=dict(fc='white', ec='#6c3483', alpha=.9, pad=2))
    a.plot([-5745, -5695], [-292, -292], 'k', lw=4); a.text(-5720, -287, '50 m', ha='center', fontsize=12)
    a.text(-5688, -292, 'red line: our outline, red numbers: ground height in metres (Rossio = 0)   blue: belem-river   red: palace   grey-blue: coach museum   orange: plain houses   green dots: the city\'s trees', fontsize=9.5, va='center')
    a.set_xlim(-5775, -5310); a.set_ylim(-300, 122); a.set_aspect('equal'); a.set_title('Palácio de Belém, Praça Afonso de Albuquerque and the coach museum: plan (north is up)', fontsize=17); a.tick_params(labelsize=9); f.tight_layout(); f.savefig(HERE / 'shots/01-plan.jpg', dpi=90, pil_kwargs=dict(quality=88))
from plan_pillars import PILLARS, pavilion
LABELS = [(-5600, -5, 'Palácio de Belém\nground 2, ridge 17.8', 12), (-5606, -40, 'Box garden, level 2.2', 11), (-5536, -52, 'Riding school\n(old coach museum)\nridge 8.9', 11), (-5546, 11, 'Wing of 1903\ntop 15.7', 10), (-5620, -166, 'Afonso de Albuquerque\ncolumn', 11), (-5491, -153, 'Annex\ntop 10.9', 11), (-5445, -219, 'New coach museum\n126 x 48 m, underside -1.9, top 10.1', 12), (-5588, 72, 'Garden on the library roof, 5.5', 10), (-5651, 43, 'Cascade\ngarden 5.5', 10), (-5690, -12, 'Palace courts,\nPresidency museum', 10), (-5702, -160, 'Car park', 10), (-5420, -184, 'Museum square, level -6.5', 10), (-5606, -76, 'Wall fountain', 9), (-5600, -98, 'Praça Afonso de Albuquerque: road and tram 15 track', 9)]
WAYS = [((-5722, -62), (-5757, -47), 'Rua de Belém\nto the Jerónimos'), ((-5495, 10), (-5492, 48), 'Calçada da Ajuda'), ((-5352, -164), (-5325, -172), 'Rua da\nJunqueira'), ((-5491, -72), (-5455, -80), 'Rua do Embaixador'), ((-5516, -225), (-5519, -262), 'footbridge to\nstation and river'), ((-5620, -228), (-5622, -258), 'crossings to the riverside'), ((-5730, -140), (-5758, -137), 'gardens of\nBelém')]
if __name__ == '__main__':
    raw = outline(); g = snap(raw); print('snapped: gained', round(g.difference(raw).area), 'lost', round(raw.difference(g).area), 'm2'); assert g.is_valid and g.geom_type == 'Polygon'; ring = [[round(v, 2) for v in p] for p in g.exterior.coords[:-1]]; P = Polygon(ring); assert P.is_valid
    for f in sorted(glob.glob(str(ROOT / 'parts/*/place.json'))):      # no two places on the same ground
        n = f.split('/')[-2]; d = json.loads(open(f).read())
        if n in ('belem_palace', 'vehicles') or not d.get('outline'): continue
        q = Polygon(d['outline']).buffer(0); o = P.intersection(q).area
        if o > .01: print('OVERLAP', n, round(o, 2), 'm2')
        elif P.distance(q) < 60: print('next to', n, 'gap', round(P.distance(q), 3), 'm, shared line', round(P.buffer(.05).intersection(q.exterior).length), 'm')
    (HERE / 'place.json').write_text(json.dumps(dict(name='Palácio de Belém', add='addBelemPalace', outline=ring, hide=[[[x - 5477.9, y - 28.9] for x, y in ((-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3))]], noCars=[], files=[*(f'belem_palace/{f}' for f in ('floor', 'marks_far', 'near', 'things', 'pines', 'oranges')), 'trees_lamps/belem_square', 'props/tram_belem_palace']), ensure_ascii=False) + '\n')
    at = city(); L = P.exterior; B = []
    p = [L.interpolate(s).coords[0] for s in np.arange(0, L.length, 27)]
    for (x, y), z in zip(p, laser(p)): c = at(x, y); B.append([round(x, 1), round(y, 1), round(float(z), 2), None if c is None else round(c, 2)])
    (HERE / 'data/border.json').write_text('[\n' + ',\n'.join(map(json.dumps, B)) + '\n]\n'); d = [abs(b[2] - b[3]) for b in B if b[3] is not None]
    print('area', round(P.area), 'm2', len(ring), 'corners', 'border', round(L.length), 'm; laser against loaded city: middle', round(float(np.median(d)), 2), 'worst', sorted(((round(b[3] - b[2], 1), b[0], b[1]) for b in B if b[3] is not None), key=lambda t: -abs(t[0]))[:8])
    cut = [(h['address'], round(100*Polygon(h['ring']).buffer(0).intersection(P).area/max(h['area'], 1))) for h in H if .05 < Polygon(h['ring']).buffer(0).intersection(P).area/max(h['area'], 1) < .95]; print('houses cut by the border (%, inside):', cut)
    print(sum(ours(h) for h in H), 'own houses,', sum(P.contains(Point(t['x'], t['y'])) for t in T), 'trees'); draw(P, B)
