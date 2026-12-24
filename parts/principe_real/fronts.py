# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Houses whose front looks at the garden or at the streets beside it: data/fronts.json. uv run -q --with numpy --with shapely python parts/principe_real/fronts.py"""
import json, pathlib, numpy as np, shapely
from shapely import Polygon, LineString, Point
HERE = pathlib.Path(__file__).resolve().parent; S = np.load(HERE / 'data/scan.npz'); G, T, B = S['ground'], S['surface'], S['box']; O = json.loads((HERE / 'data/map.json').read_text())
park = Polygon(next(w for w in O['ways'] if w['id'] == 160122832)['line']).buffer(0); at = lambda A, x, y: A[np.clip((np.asarray(y) - B[2]).round().astype(int), 0, A.shape[0] - 1), np.clip((np.asarray(x) - B[0]).round().astype(int), 0, A.shape[1] - 1)]
houses = [(w, Polygon(w['line']).buffer(0)) for w in O['ways'] if 'building' in w['tags'] and w['tags']['building'] != 'kiosk' and len(w['line']) > 3]; tree = shapely.STRtree([p for _, p in houses]); out = []
X, Y = np.meshgrid(np.arange(B[0], B[1]), np.arange(B[2], B[3]))
for w, p in houses:
    if p.distance(park) > 32 or p.area < 40 or w['tags'].get('building') == 'roof' or w['tags'].get('layer', '0')[0] == '-': continue
    l = list(p.exterior.coords); front = []      # sides that see the park
    for a, b in zip(l, l[1:]):
        m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = LineString([a, b]).length
        if d < 1.5: continue
        see = LineString([m, shapely.ops.nearest_points(m, park)[1]] if hasattr(shapely, 'ops') else [m, park.exterior.interpolate(park.exterior.project(m))]); n = np.array([b[1] - a[1], a[0] - b[0]]) / d; n = n if not p.buffer(.01).contains(Point(m.x + n[0] * .3, m.y + n[1] * .3)) else -n; v = np.array(see.coords[1]) - np.array(see.coords[0]); v = v / (np.hypot(*v) + 1e-9)
        if n @ v > .75 and not any(houses[i][1].intersection(see).length > .8 for i in tree.query(see)): front.append((a, b, n))
    if not front: continue
    inn = shapely.contains_xy(p.buffer(-1.2), X, Y); roof = T[inn]; edge = [float(np.nanmedian([at(T, (a[0] * (1 - t) + b[0] * t) - n[0] * 1.6, (a[1] * (1 - t) + b[1] * t) - n[1] * 1.6) for t in np.linspace(.15, .85, 9)])) for a, b, n in front]; foot = [round(float(at(G, q[0] + n[0] * 2, q[1] + n[1] * 2)), 1) for a, b, n in front for q in (a, b)]; t = w['tags']; mid = np.mean([(np.array(a) + b) / 2 for a, b, n in front], 0)
    out.append(dict(id=w['id'], name=t.get('name', ''), number=t.get('addr:housenumber', ''), street=t.get('addr:street', ''), levels=t.get('building:levels', ''), front=round(sum(LineString([a, b]).length for a, b, _ in front), 1), mid=[round(float(v), 1) for v in mid], foot=[min(foot), max(foot)], eave=round(max(edge), 1), top=round(float(np.nanpercentile(roof, 97)), 1) if roof.size else None, area=round(p.area), lines=[[a, b] for a, b, _ in front], outline=l))
c = park.centroid; out.sort(key=lambda h: np.arctan2(h['mid'][1] - c.y, h['mid'][0] - c.x)); (HERE / 'data/fronts.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
for h in out: print(f"w{h['id']:<11}{h['number']:>8} {h['name'][:30]:30} at {h['mid']} front {h['front']:5} floors {h['levels'] or '?':2} foot {h['foot']} eave {h['eave']} top {h['top']} area {h['area']}")
print('park', [round(v) for v in park.bounds], 'area', round(park.area), 'ground', round(float(at(G, c.x, c.y)), 1), [(n, round(float(at(G, *q)), 1)) for n, q in (('cedar', (-661.6, 499.1)), ('N', (-697, 585)), ('E', (-622, 490)), ('S', (-703, 450)), ('W', (-748, 508)))], 'cedar top', float(np.nanmax(at(T, *np.meshgrid(np.arange(-670, -652), np.arange(490, 508))))))
