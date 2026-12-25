# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""First piece of Saldanha: the square, Avenida da República to behind Duque d'Ávila, Fontes Pereira de Melo to behind FPM41. Whole houses of OWN, the free ground between the houses inside AREA.
Writes data/plan.json (outline, own houses with ring and laser heights, neighbours) and shots/03-outline.jpg. uv run -q --with numpy --with shapely --with pillow python parts/saldanha/outline.py"""
import json, math, pathlib, sys
import numpy as np, shapely
from shapely import Point, Polygon
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; B = math.radians(341.9)
def xy(p):
    e, n = (p[1] + 9.13937) * 111320 * math.cos(math.radians(38.713798)), (p[0] - 38.713798) * 111000
    return e * math.cos(B) - n * math.sin(B), e * math.sin(B) + n * math.cos(B)
# number in the map -> name used here
OWN = {96884728: 'monumental', 96884771: 'fontes49', 96884731: 'fontes47', 96884768: 'fontes45', 551527646: 'fpm41', 97280706: 'atrium', 97277801: 'residence', 97277791: 'residence_b', 97277799: 'residence_c', 304357960: 'hotel', 97280708: 'no11',
       97280699: 'no12', 97280711: 'no13', 97280715: 'no20', 97280705: 'no21', 97280701: 'rep2', 97280709: 'rep4', 97280717: 'rep6', 97280719: 'rep8', 96884776: 'no32', 96884745: 'no31', 96884735: 'no28', 479748843: 'rep3', 844278963: 'rep5', 96884764: 'rep9', 96884788: 'rep11',
       96884739: 'rep13', 99808909: 'rep10'}
# free ground is taken inside this line only: mouths of the streets are straight cuts
AREA = [(24, 2096), (62, 2050), (112, 2084), (150, 2122), (176, 2118), (196, 2130), (292, 2163), (322, 2196), (345, 2228), (345, 2262), (322, 2290), (322, 2398), (333, 2402), (322, 2436), (300, 2453), (200, 2453), (186, 2440), (192, 2412), (196, 2380), (196, 2336), (150, 2322), (118, 2290), (116, 2262), (150, 2256), (118, 2212), (76, 2172), (62, 2160), (44, 2152)]
def houses():
    out = {}
    for f in sorted((ROOT / 'far/cache').glob('osm-*.json')) + sorted((ROOT / 'far/cache/small/saldanha/far/cache').glob('osm-*.json')):
        d = json.loads(f.read_text())['elements']; N = {e['id']: (e['lat'], e['lon']) for e in d if e['type'] == 'node'}
        for e in d:
            if e['type'] == 'way' and ('building' in e.get('tags', {}) or e['id'] in OWN):
                g = [(p['lat'], p['lon']) for p in e.get('geometry', [])] or [N[n] for n in e['nodes'] if n in N]
                if len(g) > 3:
                    q = Polygon([xy(p) for p in g]).buffer(0)
                    if q.area > 4 and q.distance(Point(200, 2250)) < 330: out[e['id']] = (q, e.get('tags', {}))
    return out
def main():
    H = houses(); own = {OWN[k]: H[k][0] for k in OWN}; other = [q for k, (q, t) in H.items() if k not in OWN and t.get('name') not in ('Quiosque Lisboa', 'Dejavu Plaza', 'Duque de Saldanha')]      # kiosks and the monument stand on our ground
    free = Polygon(AREA).buffer(0) - shapely.union_all([q.buffer(.02) for q in other] + list(own.values())); free = max(getattr(free, 'geoms', [free]), key=lambda g: g.area)
    whole = shapely.union_all([free.buffer(.05)] + [q.buffer(.05) for q in own.values()]).buffer(-.05) - shapely.union_all([q.buffer(.02) for q in other]); whole = max(getattr(whole, 'geoms', [whole]), key=lambda g: g.area)
    whole = Polygon(whole.exterior).buffer(-1).buffer(1).simplify(.05); whole = max(getattr(whole, 'geoms', [whole]), key=lambda g: g.area)
    ring = [[round(x, 2), round(y, 2)] for x, y in shapely.geometry.polygon.orient(whole, 1).exterior.coords[:-1]]; assert Polygon(ring).is_valid
    d = np.load(HERE / 'cache/grid.npz'); G, S = d['g'], d['s']; rows = {}
    for n, q in own.items():
        x0, y0, x1, y1 = map(int, q.bounds); P = np.array([(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]); P = P[shapely.contains_xy(q.buffer(-1.5), P[:, 0], P[:, 1])]
        r = q.buffer(3).exterior; E = np.array([r.interpolate(t).coords[0] for t in np.arange(0, r.length, 1)]); E = E[~shapely.contains_xy(shapely.union_all([o.buffer(.5) for k, o in own.items()] + other), E[:, 0], E[:, 1])]
        z = lambda g, p: g[np.rint(p[:, 1] - 1420).astype(int), np.rint(p[:, 0] + 420).astype(int)]
        s = z(S, P); g = z(G, E); rows[n] = dict(ring=[[round(a, 2), round(b, 2)] for a, b in shapely.geometry.polygon.orient(q, 1).exterior.coords[:-1]], m2=round(q.area), foot=[round(float(np.percentile(g, p)), 1) for p in (5, 50, 95)], roof=[round(float(np.percentile(s, p)), 1) for p in (10, 50, 90, 99)])
        print(n, rows[n]['m2'], 'foot', rows[n]['foot'], 'roof 10/50/90/99', rows[n]['roof'], 'over the foot', round(rows[n]['roof'][2] - rows[n]['foot'][1], 1))
    (HERE / 'data/plan.json').write_text(json.dumps(dict(outline=ring, own=rows, ids=OWN, free=round(free.area)), indent=0)); print('outline', len(ring), 'points', round(whole.area), 'm2, free ground', round(free.area))
    K = 4; X0, Y0, X1, Y1 = 0, 2030, 380, 2490; im = Image.new('RGB', ((X1 - X0) * K, (Y1 - Y0) * K), (30, 30, 34)); D = ImageDraw.Draw(im); px = lambda p: ((p[0] - X0) * K, (Y1 - p[1]) * K)
    sh = S[Y0 - 1420:Y1 - 1420, X0 + 420:X1 + 420]; sh = np.clip((sh - 60) * 3.4, 0, 255).astype('uint8')[::-1]; im.paste(Image.fromarray(sh).resize(im.size).convert('RGB'))
    for q in other: D.polygon([px(p) for p in q.exterior.coords], outline=(150, 90, 40))
    for n, q in own.items(): D.polygon([px(p) for p in q.exterior.coords], outline=(255, 170, 40), width=3); c = q.representative_point(); D.text(px((c.x - 8, c.y)), n, fill=(255, 80, 80), font_size=20, stroke_width=2, stroke_fill=(0, 0, 0))
    for i in json.loads((ROOT / 'parts/roads_plan/saldanha.json').read_text())['islands']: D.line([px(p) for p in i + i[:1]], fill=(80, 220, 120), width=2)
    for t in json.loads((HERE / 'data/city.json').read_text())['trees']: x, y = px(t); D.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(60, 255, 60))
    D.line([px(p) for p in ring + ring[:1]], fill=(80, 200, 255), width=5); im.save(HERE / 'shots/03-outline.jpg', quality=88)
if __name__ == '__main__': main()
