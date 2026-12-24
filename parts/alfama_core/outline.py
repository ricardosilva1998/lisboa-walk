# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which ground and which houses are ours -> data/outline.json, place.json, shots/02-outline.png.   $U parts/alfama_core/outline.py
First stage: from the viewpoint Portas do Sol down Rua Norberto de Araujo to Largo de Sao Miguel, Rua de Sao Miguel, Rua de Sao Pedro, Largo do Chafariz de Dentro, Rua da Regueira and the lower Rua dos Remedios."""
import json, os, pathlib, sys
os.environ['PLACE'] = 'alfama_core'; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'alfama')); sys.dont_write_bytecode = True
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from study import HERE, ROOT
WAYS = {      # names on the map, half width that belongs to us at least; the houses on both sides come with it
    'Rua Norberto de Araújo': 3, 'Beco de São Miguel': 2, 'Escadinhas de São Miguel': 2, 'Calçadinha de São Miguel': 3, 'Largo de São Miguel': 5, 'Rua de São Miguel': 3, 'Rua de São Pedro': 3, 'Largo do Chafariz de Dentro': 5, 'Beco do Mexias': 2, 'Travessa de São Miguel': 1.5, 'Beco da Cardosa': 4, 'Beco das Canas': 2, 'Rua da Galé': 1.5, 'Largo da Cantina Escolar': 2, 'Beco da Corvinha': 2}
SEAM = Polygon([(600, -640), (735, -640), (735, -618), (762, -608), (810, -592), (841, -590), (882, -577), (905, -566), (905, -380), (600, -380)])      # south of it: river front (parts/terreiro_do_trigo), proposal of 23 December 11:03
def main():
    from simple import houses
    F = {k: (unary_union([p for p in map(Polygon, T[:, :, :2]) if p.area > .01]).buffer(.02), T) for k, (T, *_) in houses().items()}; D = json.loads((HERE / 'data/osm.json').read_text()); above = unary_union([Polygon(json.loads((ROOT / f'parts/{n}/data/outline.json').read_text())['outline']).buffer(0) for n in ('alfama', 'terreiro_do_trigo')])      # the neighbours up and down the hill keep theirs
    up = Polygon(json.loads((ROOT / 'parts/alfama/data/outline.json').read_text())['outline']).buffer(0)      # the narrow strip left below its terrace wall is ours
    L = [(LineString(w['p']).buffer(WAYS[w['tags']['name']]) if not w['closed'] else Polygon(w['p']).buffer(.5)) for w in D['ways'] if w['tags'].get('highway') and w['tags'].get('name') in WAYS and len(w['p']) > 1]
    street = unary_union(L).intersection(SEAM).difference(above); near = street.buffer(4); mine = {k for k, (g, *_) in F.items() if not g.is_empty and SEAM.contains(g.representative_point()) and not above.contains(g.representative_point()) and g.intersection(near).area > min(12, .25*g.area)} | {'w1280073512'}      # the last one: between us and the river front, handed over 11:55
    for _ in range(3):
        o = unary_union([street] + [F[k][0].buffer(.6, join_style='mitre') for k in mine]).buffer(6, join_style="mitre").buffer(-6, join_style="mitre").difference(above.buffer(.02)); o = max(getattr(o, 'geoms', [o]), key=lambda g: g.area); o = Polygon(o.exterior).simplify(.3); both = o.union(up); o = o.union(both.buffer(2.5, join_style='mitre').buffer(-2.5, join_style='mitre').difference(both).buffer(.02)).difference(above); o = max(getattr(o, 'geoms', [o]), key=lambda g: g.area)
        mid = {k: v[1].reshape(-1, 3)[:, :2].mean(0) for k, v in F.items()}; more = {k for k in F if o.contains(Point(mid[k]))}
        if more <= mine: break
        mine |= more
    o = o.buffer(0).union(street.buffer(.3, join_style='mitre')).difference(above.buffer(.02)); o = max(getattr(o, 'geoms', [o]), key=lambda g: g.area); o = shapely.set_precision(Polygon(o.exterior).simplify(.05), .01); o = max(getattr(o, 'geoms', [o]), key=lambda g: g.area); o = Polygon(o.exterior); q = street.difference(o); left = [(round(g.area, 1), round(g.centroid.x), round(g.centroid.y)) for g in getattr(q, 'geoms', [q]) if g.area > .3]; print('street left to others', left); assert o.is_valid      # simplify(.3) above can fold a corner into a spike right across a lane
    odd = sorted(k for k in mine if not o.contains(Point(mid[k]))); print('outline', round(o.area), 'm2', len(o.exterior.coords), 'corners,', len(mine), 'houses, middle outside:', odd)
    assert Polygon([(round(x, 2), round(y, 2)) for x, y in o.exterior.coords]).is_valid
    d = {'outline': [[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]], 'houses': sorted(mine), 'hide': [[[round(x, 1), round(y, 1)] for x, y in F[k][0].convex_hull.exterior.coords[:-1]] for k in odd]}; (HERE / 'data/outline.json').write_text(json.dumps(d)); (HERE / 'place.json').write_text(json.dumps({'name': 'Alfama lanes', 'add': 'addAlfamaCore', 'outline': d['outline'], 'hide': d['hide']}) + '\n')
    from PIL import Image, ImageDraw
    im = Image.open(HERE / 'shots/01-plan.png').convert('RGB'); q = ImageDraw.Draw(im, 'RGBA'); P = lambda c: [((x - 590)*4, (-360 - y)*4) for x, y in c]
    for k in mine:
        for g in getattr(F[k][0], 'geoms', [F[k][0]]): q.polygon(P(g.exterior.coords), fill=(255, 200, 0, 90))
    q.line(P(o.exterior.coords), fill=(255, 0, 0, 255), width=5); im.crop((200, 200, 1300, 1120)).save(HERE / 'shots/02-outline.png')
if __name__ == '__main__': main()
