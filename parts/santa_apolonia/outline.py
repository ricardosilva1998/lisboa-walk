# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground -> place.json (outline, houses replaced whose middle lies outside), shots/03-outline.jpg. Checks it against every neighbour's outline.
uv run -q --with numpy --with shapely --with pillow python parts/santa_apolonia/outline.py"""
import json, pathlib
import numpy as np
from PIL import Image, ImageDraw
from shapely import LineString, Polygon
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; J = lambda p: json.loads((ROOT / p).read_text())
E = J('parts/river/quay/edge.json'); EAST = (1695.8, -348.5)
WEST = [(1122, -734.5), (1096, -640), (1083, -560), (1076.3, -533.7)]      # Terreiro do Trigo's line, from the quay up to their last house
HILL = [(1092, -533), (1110, -524), (1129, -492), (1187, -409.5), (1193.3, -406.9), (1196.6, -403.2), (1201.2, -401.6), (1257.4, -380.7), (1279.9, -368.5), (1309, -351.4), (1316.4, -347.7), (1337.3, -336.9), (1343.6, -331), (1370.5, -304.6), (1389, -294.2), (1386, -287.7), (1396.8, -281.9), (1399.6, -287.4), (1411, -281.8), (1425.6, -311.3), (1428, -319), (1440, -321.5), (1512, -308)]      # Rua do Museu da Artilharia, 1.5 m in front of our houses in Rua do Paraíso (the street stays simple city), the new block in Calçada do Cardeal, Rua dos Caminhos de Ferro
YARD = [(1600, -258), (1636, -238), (1650, -271), (1660, -286)]      # north side of the tracks; the line back to EAST crosses platforms and avenue square to them
QUAY = [tuple(p[:2]) for p in E['cruise']['border'] if 1122 < p[0]] + [tuple(E['santa_apolonia']['border'][0][:2])]
ring = WEST + HILL + YARD + [EAST] + QUAY[::-1]; O = Polygon(ring); assert O.is_valid
if __name__ == '__main__':
    plan = J('far/cache/plan-east.json'); H = {h['id']: Polygon(h['outline']).buffer(0) for h in plan['houses'] if len(h.get('outline') or []) > 3}; near = {}
    for f in sorted(ROOT.glob('parts/*/place.json')):
        if f.parent == HERE: continue
        o = json.loads(f.read_text()).get('outline') or []; p = Polygon(o).buffer(0) if len(o) > 2 else None
        if p and p.intersects(O.buffer(60)): near[f.parent.name] = p
    over = {k: round(p.intersection(O).area) for k, p in near.items()}; print('outline', round(O.area), 'm2; neighbours, shared m2:', over)
    mine = {k for k, g in H.items() if O.contains(g.centroid)}; cut = {k: round(g.intersection(O).area / g.area, 2) for k, g in H.items() if g.area > 20 and .03 < g.intersection(O).area / g.area < .97}; print(len(mine), 'houses inside; cut by the line (share inside):', cut)
    assert max(over.values(), default=0) < 30, 'overlaps a neighbour'
    (HERE / 'place.json').write_text(json.dumps(dict(name='Santa Apolónia', add='addApolonia', outline=[[round(float(x), 2), round(float(y), 2)] for x, y in ring], hide=json.loads((HERE / 'place.json').read_text())['hide'], files=json.loads((HERE / 'place.json').read_text())['files']), ensure_ascii=False) + '\n')
    X0, Y1, S = 1040, -180, 2.6; im = Image.new('RGB', (int(720 * S), int(620 * S)), (28, 30, 34)); d = ImageDraw.Draw(im); P = lambda c: [((x - X0) * S, (Y1 - y) * S) for x, y in c]
    for k, p in near.items(): [d.polygon(P(g.exterior.coords), fill=(40, 58, 84)) for g in getattr(p, 'geoms', [p])]
    d.polygon(P(ring), fill=(58, 48, 34))
    for k, g in H.items(): [d.polygon(P(q.exterior.coords), fill=(200, 120, 60) if k in mine else (120, 120, 120), outline=(20, 20, 20)) for q in getattr(g, 'geoms', [g])]
    for s in plan['streets']: c = s.get('line') or s.get('outline') or []; len(c) > 1 and d.line(P([q[:2] for q in c]), fill=(200, 70, 200) if 'railway' in s['tags'] else (110, 200, 240))
    d.line(P(ring + ring[:1]), fill=(255, 40, 40), width=4)
    for x in range(1100, 1760, 100): d.text((P([(x, 0)])[0][0], 4), str(x), fill='yellow', font_size=18)
    for y in range(-750, -200, 100): d.text((4, P([(0, y)])[0][1]), str(y), fill='yellow', font_size=18)
    im.save(HERE / 'shots/03-outline.jpg', quality=85)
