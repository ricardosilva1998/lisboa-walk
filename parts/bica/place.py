# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bica street: which ground and houses are ours, and the floor -> place.json, data/outline.json, cache/floors.npz, cache/place.png.   $U parts/bica/place.py
$U = uv run -q --with numpy --with shapely --with scipy --with pillow python.   Recipe of parts/madalena/place.py: the floor is the simple city's own surface, so the border has no step; tools in parts/alfama (simple, lines)."""
import json, pathlib, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path[:0] = [str(H), str(R / 'parts/alfama')]; sys.dont_write_bytecode = True
import study, simple, tiles
TOP, FOOT = (-637.5, -149.), (-776., -330.5)      # the mouth at Calhariz (border with chiado) and the mouth of the station
STREET = [(-637.5, -149), (-670, -195), (-690, -221), (-709, -248), (-730, -274), (-764, -316), (-776, -330.5)]
LANES = {'sequeiro': [(-706, -171.5), (-670, -195), (-623, -227.5)], 'laranjeira': [(-737, -193.5), (-726, -200), (-690, -221), (-676, -230), (-630, -257.5)], 'portuguesa': [(-746, -226), (-740, -229), (-709, -248), (-667, -275), (-660, -280), (-640, -291.5)],
         'cabral': [(-765, -251.5), (-730, -274), (-706, -290)], 'grande': [(-706, -291), (-725, -314), (-727, -317), (-769, -366)], 'square': [(-764, -316), (-786, -322)]}
AREA = Polygon([(-641, -145.5), (-618, -146), (-600, -165), (-618, -226), (-625, -262), (-637, -294), (-700, -297), (-735, -330), (-765, -371), (-780, -363), (-806, -352), (-800, -318), (-770, -312), (-748, -254), (-749, -224), (-741, -190), (-707, -168), (-680, -150), (-672, -127), (-655, -128)])
SEEN = unary_union([LineString(STREET).buffer(6.5)] + [LineString(p).buffer(6) for p in LANES.values()] + [LineString([(-672, -122), (-600, -160)]).buffer(9), LineString([(-812, -345), (-760, -376)]).buffer(6)] + [LineString(p).buffer(2.4) for p in (((-734.5, -177.8), (-747, -184.5)), ((-728.9, -195.4), (-722., -186.1)), ((-709.9, -171.1), (-719., -184.)))])      # from where fronts are looked at; the last three: sides on the lanes of parts/santa_catarina
def CX(y): p = np.array(STREET)[::-1]; return np.interp(y, p[:, 1], p[:, 0])      # middle of the street
PAULO = [(-808, -342.9), (-802.1, -346.6), (-791.7, -353.2), (-786.28, -356.62), (-782.04, -359.29), (-771.31, -366.07), (-763, -371.3)]          # fronts on Rua de Sao Paulo; the ground there lies at -6.1 to -6.25 (laser)
def feet(): return {k: (unary_union([p for p in map(Polygon, T[:, :, :2]) if p.area > .01]).buffer(.02), T, c) for k, (T, c, f) in simple.houses().items()}
def choose(F):
    way = unary_union([LineString(STREET).buffer(6, cap_style='flat')] + [LineString(p).buffer(3.5, cap_style='flat') for p in LANES.values()]); near = unary_union([LineString(STREET).buffer(15)] + [LineString(p).buffer(6.5) for p in LANES.values()]).intersection(AREA)
    mid = {k: v[1].reshape(-1, 3)[:, :2].mean(0) for k, v in F.items()}; mine = {k for k, (g, *_) in F.items() if not g.is_empty and AREA.contains(Point(mid[k])) and g.intersection(near).area > min(12, .25*g.area)}
    for _ in range(3):
        o = unary_union([way.intersection(AREA)] + [F[k][0].buffer(.6, join_style='mitre') for k in mine]).buffer(3, join_style='mitre').buffer(-3, join_style='mitre'); o = Polygon(max(getattr(o, 'geoms', [o]), key=lambda g: g.area).exterior).simplify(.25)
        more = {k for k in F if o.contains(Point(mid[k]))}
        if more <= mine: break
        mine |= more
    return o, mine, [k for k in sorted(mine) if not o.contains(Point(mid[k]))]
def main():
    F = feet(); o, mine, odd = choose(F); o = max(shapely.get_parts(o.difference(Polygon([(x + dx, y + dy) for x, y, dx, dy in [(*q, 0, 0) for q in PAULO] + [(*q, -14, -22) for q in PAULO[::-1]]]))), key=lambda g: g.area)          # the ground of Rua de Sao Paulo is parts/alecrim's, up to the fronts
    print('outline', round(o.area), 'm2,', len(o.exterior.coords), 'corners,', len(mine), 'houses, middle outside:', odd)
    o = o.union(Polygon([(-636.86, -144.1), (-638.71, -154.09), (-631.74, -146.87)]).buffer(.01)).buffer(0)          # a notch on Calhariz with a pit of the simple city in it (paving.py, PIT)
    d = dict(outline=[[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]], houses=sorted(mine)); (H / 'data/outline.json').write_text(json.dumps(d))
    from PIL import Image, ImageDraw
    s = 7; X0, Y1 = -860, -130; im = Image.new('RGB', (250*s, 255*s), 'white'); dr = ImageDraw.Draw(im); P = lambda q: [((x - X0)*s, (Y1 - y)*s) for x, y in q]; T, K = tiles.ground(); kinds = sorted(set(K)); print(kinds)
    col = dict(asphalt='#5a5a60', sett='#8a8078', lane='#9a8a70', pavement='#d8d0c0', stone='#b04040', tram='#6060a0', tram_up='#7070c0', square='#e0e0a0', block='#b0c0a0', steps='#e0a060', path='#c0e0f0', green='#80b070')
    for t, k in zip(T, K): dr.polygon(P(t[:, :2]), fill=col.get(k, '#ff00ff'))
    for k, (g, *_) in F.items():
        for q in getattr(g, 'geoms', [g]):
            if not q.is_empty: dr.polygon(P(q.exterior.coords), fill='#ead0a8' if k in mine else '#f4ece0', outline='#604020')
    dr.line(P(o.exterior.coords), fill='red', width=3); im.save(H / 'cache/place.png')
if __name__ == '__main__': main()
