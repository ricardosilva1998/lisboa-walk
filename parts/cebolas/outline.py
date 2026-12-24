# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which ground and houses are ours -> data/outline.json, place.json, cache/outline.png.   $U parts/cebolas/outline.py     ($U = uv run -q --with numpy --with shapely --with scipy --with pillow python)
The page drops the simple city's triangles, houses and trees by their middle point, so ours are chosen by the same rule: no gap at the border."""
import json
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
from study import HERE, ROOT
from simple import houses, ground
# streets and square; neighbours: comercio x 161, madalena (its own line), terreiro_do_trigo x 500, river (its dock line) and sul_sueste in the south
OPEN = unary_union([Polygon([(161, -648), (164, -643.6), (177, -647.6), (213, -657.6), (218, -652.2), (240, -652.2), (244, -636), (256, -630), (300, -652), (312, -645), (420, -698), (440, -707), (500, -727.5), (500, -778.5), (330, -812), (161, -806), (138, -806), (138, -783.7), (161, -783.7)]),
    Polygon([(247, -609.5), (246, -616), (259, -628), (300, -652), (314, -648), (300, -630), (262, -611)])])
ROWS = [(248, -603), (252, -595), (266, -603), (281, -607), (300, -616), (330, -632), (353, -645), (364, -649.5), (385, -658), (405, -669), (425, -684), (437, -690), (466, -697), (481, -700), (500, -703), (500, -727), (440, -709), (415, -699), (350, -664), (310, -645), (262, -622), (249, -612)]
DOCK = [tuple(q[:2]) for q in json.loads((ROOT / 'parts/river/quay/edge.json').read_text())['dock']['border']]; e = LineString(DOCK).intersection(LineString([(500, -700), (500, -900)])); i = LineString(DOCK).intersection(LineString([(343.1, -859), (357.9, -871.4)]))
# avenue and dock front down to the river team's line (parts/river/quay/edge.json), sul_sueste's corner points; and the pavement up to the wall of 96315906, a house of fanqueiros
STRIP = Polygon([(500, -778.5), (500, e.y), *[q for q in reversed(DOCK) if q[0] < 500 and q[1] > i.y], (i.x, i.y), (343.1, -859), (330, -855), (330, -812)]); WALK = Polygon([(183, -649.27), (183, -647.37), (212.8, -656.2), (213, -657.6)]).buffer(0)
taken = [Polygon(json.loads((ROOT / f'parts/{p}/place.json').read_text())['outline']).buffer(0) for p in ('comercio', 'madalena', 'alfama')] + [Polygon([(224., -651.98), (234.95, -652.), (235.4, -646.4), (223.2, -645.9)])]      # last: north part of w96319747, given up by madalena on 23 December; it stays out, for the simple city is cut along our outline as it was
H = houses(); mid = lambda t: Point(*((t.reshape(-1, 3)[:, :2].min(0) + t.reshape(-1, 3)[:, :2].max(0))/2)); area = OPEN.union(Polygon(ROWS).buffer(0)); ours = {}
O = json.loads((HERE / 'data/osm.json').read_text()); P = {f"w{w['id']}": Polygon(w['p']).buffer(0) for w in O['ways'] if 'building' in w['tags'] and w['closed'] and len(w['p']) > 3}; P.update({str(w['id']): Polygon(w['p'][0]).buffer(0) for w in O['areas'] if 'building' in w['tags']})
for k, (t, *_ ) in H.items():
    if k in P and area.union(STRIP).contains(P[k].representative_point()) and not any(a.contains(mid(t)) for a in taken) and mid(t).x < 500 or k == 'w96319747': ours[k] = P[k]
out = unary_union([OPEN] + [p.buffer(.4, join_style=2) for p in ours.values() if not STRIP.contains(p.centroid)]).buffer(.5, join_style=2).buffer(-.5, join_style=2)
for a in taken: out = out.difference(a.buffer(.02))
for k, (t, *_) in H.items():      # a stranger whose middle fell inside is cut out
    if k not in ours and out.contains(mid(t)): out = out.difference(P[k].buffer(.1) if k in P else mid(t).buffer(1.5)); print('cut out', k, mid(t))
out = max(getattr(out, 'geoms', [out]), key=lambda g: g.area); out = Polygon(out.exterior).simplify(.25); out = out.union(STRIP).union(WALK.difference(unary_union(taken[:2]))); assert out.geom_type == 'Polygon'
bad = [k for k, (t, *_) in H.items() if (k in ours) != bool(out.contains(mid(t)))]; print(len(ours), 'houses; middle on the wrong side:', bad); hide = [[[round(v, 1) for v in q] for q in mid(H[k][0]).buffer(1, 1).exterior.coords[:-1]] for k in bad if k in ours] + [[[223.7, -646.4], [223.5, -659.0], [232.4, -662.3], [234.8, -654.9], [234.9, -649.0], [235.0, -646.9]]]      # w96319747: its middle lies north of our outline
ring = [[round(v, 2) for v in q] for q in out.exterior.coords[:-1]]; (HERE / 'data/outline.json').write_text(json.dumps(dict(outline=ring, houses=sorted(ours), hide=hide)))
(HERE / 'place.json').write_text(json.dumps(dict(name='Campo das Cebolas', add='addCebolas', outline=ring, hide=hide, noCars=[])))
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    im = Image.open(HERE / 'cache/ground.png').convert('RGB'); d = ImageDraw.Draw(im); f = lambda q: ((q[0] - 140)*5, (-560 - q[1])*5); d.line([f(q) for q in ring + ring[:1]], fill=(0, 255, 255), width=4)
    for a in taken:
        for g in getattr(a, 'geoms', [a]): d.line([f(q) for q in g.exterior.coords], fill=(255, 0, 0), width=2)
    for k in ours: q = mid(H[k][0]).coords[0]; d.ellipse([f(q)[0] - 5, f(q)[1] - 5, f(q)[0] + 5, f(q)[1] + 5], fill=(0, 255, 0))
    im.save(HERE / 'cache/outline.png'); print(len(ring), 'corners', round(out.area), 'm2')
