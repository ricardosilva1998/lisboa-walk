# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The house fronts and roofs of jose_d -> data/houses.json (for parts/chiado/rows.js), data/roofs.json (for parts/roofs/roofs.js).   $U parts/jose_d/houses.py  (after floor.py's heights; $U as in floor.py)
Corners, eaves, tops: survey and laser of the brief (plan.py). Seen on photos: R. das Pretas 1-5 yellow, shop, three floors and a low top floor with red eaves (04); T2 pale brown-pink, iron balconies, set-back top floor (01, 03, 04);
86-94 white with dark cornice (02), the row to the crossing three floors, cream to grey, balconies (01); 2-6 dark wide eave (03). No photo shows the other west fronts: colours and shops there are dealt out in the street's manner (shared.md)."""
import json, math
import numpy as np
from plan import H, HOUSES
from floor import HOUSE, pave, built, STEP
from shapely import Polygon, Point, LineString
A = lambda k: list(HOUSE[k].exterior.coords)[:-1]
def corner(k, x, y): return min(A(k), key=lambda q: math.dist(q, (x, y)))
B, G, K, I = 'board', '1f3a2c', '17171a', '3b3d3f'
AW = lambda c, s=None, d=1.0: (s, 'awning', d, c)
# id: house, left and right end seen from the street, and what it looks like. bal: balcony per upper floor from below, '-' none, e one each, c along the front. shops: kind, width, then sign, how, depth, colour
F = {
 'W47': dict(a=(-102.3, 603.4), b=(-106.0, 613.7), band=3.9, n=4, bal='c e ---- -', plaster='efe2c0', joinery='green', rail='bars', shops=[('house', 1.2), ('cafe', 2.0, 'CAFÉ', B, 0, G), ('display', 1.7, 'ELECTRICIDADE', B, 0, '2b3a55'), ('shutter', 1.6)], ac=1, flowers=[1], dish=[[3, 2]]),
 'W53': dict(a=(-106.0, 613.7), b=(-111.2, 625.9), band=4.3, n=5, bal='c ----- e-e-e c', plaster='d99c86', joinery='white', rail='lace', shops=[('shutter', 2.0, '', B, 0, I), ('house', 1.4), ('cakes', 1.8, 'PASTELARIA', B, 0, '5a1f24'), ('souvenir', 1.8, 'PAPELARIA', B, 0, G), ('shutter', 1.5)], ac=2, quoin=1, wash=[[2, 1]]),
 'W61': dict(a=(-111.2, 625.9), b=(-112.9, 629.9), band=3.7, n=2, bal='b b - - -', up=5, plaster='eef1f4', tiles=[2, '7d92b8'], joinery='green', rail='lace', shops=[('house', 1.1), ('shutter', 1.2)], ac=0, flowers=[2]),
 'W67': dict(a=(-112.9, 629.9), b=(-115.6, 636.3), band=3.7, n=3, bal='e -e- -', plaster='f0ede2', joinery='green', rail='lace', shops=[('souvenir', 1.3, 'PAPELARIA', B, 0, '27406b'), ('house', 1.1), ('shutter', 1.4)], ac=1, wash=[[1, 2]], dorm=[(1.7, 'gable'), (4.9, 'gable')]),
 'W73': dict(a=(-115.6, 636.3), b=(-117.6, 641.0), band=3.5, n=2, bal='c -', plaster='e9b75e', joinery='wine', rail='bars', shops=[('cafed', 1.6, 'PETISCOS', B, 0, '5a1f24'), ('house', 1.1)], ac=0, flowers=[0], mansard=1, dorm=[(1.3, 'hip'), (3.7, 'hip')]),
 'P1e': dict(h='P1', a=(-117.6, 641.0), b=(-119.8, 646.1), band=3.3, n=2, bal='e c e -', up=4, plaster='ecd98c', joinery='white', rail='bars', shops=[('house', 1.1), ('cafe', 1.5, None, 'awning', .9, 'd8d2c2')], ac=0, corner=[False, True]),
 'P1n': dict(h='P1', a=(-119.8, 646.1), b=(-129.3, 642.8), band=3.3, n=4, bal='e c e -', up=4, plaster='ecd98c', joinery='white', rail='bars', shops=[('cafe', 1.7, None, 'awning', .9, 'd8d2c2'), ('house', 1.2), ('shutter', 1.6), ('display', 1.6, 'FERRAGENS', B, 0, G)], ac=2, corner=[True, False]),
 'P2s': dict(h='P2', a=(-131.8, 650.9), b=(-121.2, 654.6), band=3.7, n=4, bal='c - -', plaster='cdbf9f', stone='aea28e', joinery='green', rail='lace', shops=[('shutter', 1.7, '', B, 0, G), ('house', 1.2), ('cafe', 1.7, 'CAFÉ', B, 0, K), ('shutter', 1.6)], ac=2, corner=[False, True], wash=[[2, 0], [1, 2]], dish=[[2, 3]]),
 'P2e': dict(h='P2', a=(-121.2, 654.6), b=(-126.0, 669.9), band=3.7, n=6, bal='c - -', plaster='cdbf9f', stone='aea28e', joinery='green', rail='lace', shops=[('display', 1.6), ('cafe', 1.8, 'PASTELARIA', B, 0, '5a1f24'), ('house', 1.3), ('shutter', 1.8, '', B, 0, G), ('shutter', 1.4), ('souvenir', 1.7, 'PAPELARIA', B, 0, '2b3a55')], ac=2, corner=[True, False], flowers=[1]),
 'W93': dict(a=(-126.0, 669.9), b=(-129.1, 679.9), band=4.1, n=4, bal='c e - -', plaster='f1eee6', joinery='white', rail='turned', shops=[('cafe', 1.9, 'RESTAURANTE', B, 0, '5a1f24'), ('house', 1.4), ('cafed', 1.9, 'PETISCOS', B, 0, '7a2a26'), ('shutter', 1.7)], ac=1, strings=[[4.0, 4.2]]),
 'W99': dict(a=(-129.1, 679.9), b=(-132.9, 692.4), band=4.0, n=5, bal='e -', plaster='e8c078', joinery='green', rail='bars', shops=[('cafe', 1.8, 'CERVEJARIA', B, 0, G), ('house', 1.3), ('shutter', 1.9, '', B, 0, I), ('display', 1.8, 'CANDEEIROS', B, 0, K), ('shutter', 1.5)], ac=1, flowers=[0], wash=[[1, 3]]),
 'E86': dict(a=(-125.0, 695.3), b=(-121.5, 682.9), band=3.2, n=5, bal='c -', plaster='f3f1ea', joinery='green', rail='bars', shops=[('cafe', 1.7, 'RESTAURANTE', B, 0, '5a1f24'), ('house', 1.2), ('shutter', 1.5), ('shutter', 1.8, '', B, 0, I), ('cafed', 1.5)], ac=1, dorm=[(3.2, 'gable'), (6.45, 'gable'), (9.7, 'gable')]),
 'E80': dict(a=(-121.5, 682.9), b=(-119.4, 675.5), band=3.7, n=3, bal='e -', plaster='d8cdb8', joinery='wine', rail='lace', shops=[('clothesd', 1.7, 'TECIDOS', B, 0, '2b3a55'), ('house', 1.1), ('shutter', 1.6)], ac=0, flowers=[0], wash=[[1, 1]]),
 'E74': dict(a=(-119.4, 675.5), b=(-118.2, 671.4), band=3.6, n=2, bal='c -', plaster='e8b9a6', joinery='green', rail='bars', shops=[('house', 1.1), ('souvenir', 1.5, 'ARTESANATO', B, 0, G)], ac=0),
 'E68': dict(a=(-118.2, 671.4), b=(-116.7, 666.1), band=3.7, n=2, bal='e e', plaster='eee9da', tiles=[1, '7d92b8'], joinery='green', rail='lace', shops=[('shutter', 1.6), ('house', 1.2)], ac=1, dorm=[(1.4, 'gable'), (4.1, 'gable')]),
 'E64': dict(a=(-116.7, 666.1), b=(-115.5, 661.9), band=3.6, n=2, bal='e - -', plaster='e3c27c', joinery='brown', rail='bars', shops=[('cafed', 1.5, 'CAFÉ', B, 0, '5a1f24'), ('house', 1.1)], ac=0, flowers=[1]),
 'T1w': dict(h='T1', a=(-115.5, 661.9), b=(-114.0, 656.4), band=4.6, n=2, bal='e -', mansard=1, dorm=[(1.5, 'gable'), (4.2, 'gable')], plaster='f0e6cf', joinery='green', rail='bars', shops=[('cafed', 1.5), ('shutter', 1.6, '', B, 0, '24503c')], ac=0, corner=[False, True]),
 'T1s': dict(h='T1', a=(-114.0, 656.4), b=(-97.7, 666.2), band=4.6, n=6, bal='e-ee-e -', dorm=[(2.5, 'gable'), (6.5, 'gable'), (10.5, 'gable'), (14.5, 'gable')], plaster='f0e6cf', joinery='green', rail='bars', shops=[('display', 1.6, 'CANDEEIROS', B, 0, '24503c'), ('house', 1.2), ('cafe', 1.8, 'CERVEJARIA', B, 0, K), ('shutter', 1.8), ('gold', 1.4), ('shutter', 1.4)], ac=2, corner=[True, False], wash=[[1, 3]]),
 'T2n': dict(h='T2', a=(-99.7, 653.5), b=(-111.6, 646.5), band=4.4, n=4, bal='---b ---b ---b', eave=25.5, plaster='d9bfa6', joinery='white', rail='bars', shops=[('shutter', 1.6), ('souvenir', 1.9, 'BORRACHAS', B, 0, '24503c'), ('house', 1.2), ('clothes', 1.8, 'MODAS', B, 0, K)], ac=2, corner=[False, True], flowers=[0]),
 'T2w': dict(h='T2', a=(-111.6, 646.5), b=(-109.3, 638.4), band=4.4, n=3, bal='b-- b-- b--', eave=25.5, plaster='d9bfa6', joinery='white', rail='bars', shops=[('shutter', 1.7, '', B, 0, K), ('house', 1.3), ('cafe', 1.8, 'CAFÉ', B, 0, '5a1f24')], ac=1, corner=[True, False]),
 'E34': dict(a=(-106.0, 627.5), b=(-97.8, 610.3), band=4.4, n=6, bal='c e - e-ee-e c', up=5, plaster='e9dcb0', joinery='white', rail='turned', shops=[('shutter', 2.2, '', B, 0, I), ('cakes', 2.0, 'PADARIA', B, 0, '5a1f24'), ('house', 1.6), ('display', 2.0, 'MALHAS', B, 0, '27406b'), ('cafed', 1.6), ('shutter', 2.0)], ac=2, quoin=1, strings=[[4.3, 4.52]], mansard=1, dorm=[(3.0, 'hip'), (6.4, 'hip'), (9.6, 'hip'), (12.8, 'hip'), (16.0, 'hip')]),
}
NO = dict(P1e=79, P1n=3, P2s=4, P2e=87, T1w=60, T1s=5, T2n=2, T2w=50)      # one street door a front, so no number comes twice
WALL = dict(E86='efece2', E34='d8ccab')      # side walls one sees; near.js closes them with parts/holes in the same colour (02: 86-94 is white)
def main():
    out, front = [], {}
    line = lambda k, f, a, b: pave(np.array(a) + np.outer(np.linspace(0, 1, 9), np.subtract(b, a)) + np.array([b[1] - a[1], a[0] - b[0]]) / math.dist(a, b) * .2).round(3).tolist()
    ALL = {}      # one level line for all fronts of a house
    for k, f in F.items(): h = f.get('h', k); ALL.setdefault(h, []).extend(line(k, f, corner(h, *f['a']), corner(h, *f['b'])))
    for k, f in F.items():
        h = f.get('h', k); a, b = corner(h, *f['a']), corner(h, *f['b']); L = math.dist(a, b); u = np.subtract(b, a) / L; n = np.array([u[1], -u[0]]); z = line(k, f, a, b); zz = ALL[h]; eave = f.get('eave', HOUSES[h]['eave']); front.setdefault(h, []).append((k, a, b, eave))
        assert built.contains(Point(*(np.add(a, b) / 2 - n * .5))) and not built.contains(Point(*(np.add(a, b) / 2 + n * .5))), k + ' faces the wrong way'
        base = round(max((max(zz) + min(zz)) / 2, max(zz) - f['band'] + 2.9), 2); up = f.get('up', len(f['bal'].split())); e = eave - base; step = (e - f['band'] - .65) / up; assert 2.2 < step < 3.7, (k, step); w = L / f['n']; bays = [round((i + .5) * w, 2) for i in range(f['n'])]; floors = []
        for i, row in enumerate(f['bal'].split()[:up]):      # one letter for the floor or one a window: windows with and without a balcony become two entries of one height
            row = row if len(row) == f['n'] else row * f['n']
            for bal in dict.fromkeys(row):
                own = [y for y, v in zip(bays, row) if v == bal]; bal = None if bal == '-' else bal; kind = 'fr' if bal and step > 3.1 else 're' if step > 2.7 or bal and step > 2.3 else 'sg'
                floors.append([round(f['band'] + i * step + ((.25 if step > 2.7 else .16) if bal else .62 if kind == 're' else .7), 2), kind, bal, 'bars' if bal == 'b' else f['rail'], *([None, own] if len(own) < len(bays) else [])])
        shops = [[y, min(s[1], round(w - .5, 2)), round(min(3.0, f['band'] - (.95 if len(s) > 2 else .75)), 2), s[0], *s[2:]] for y, s in zip(bays, f['shops'])]; assert len(shops) == len(bays), k
        q = dict(id=k, a=a, b=b, z=z, top=round(eave, 2), base=base, band=f['band'], bays=bays, upper=up, floors=floors, shops=shops, ground='plaster', head='straight', wear=.2, age='fresh', doors=['iron', 'green', 'iron', 'green', 'brown'], no=NO.get(k) or int(k[1:]))
        q |= {v: f[v] for v in ('plaster', 'joinery', 'stone', 'dish', 'tiles', 'ac', 'flowers', 'wash', 'corner', 'strings', 'quoin') if v in f}; q['rail'] = 'iron'; q['deep'] = 6 if L > 5 else 5; out.append({v: w for v, w in q.items() if w is not None})
    roofs = []
    for h, fr in front.items():
        P = HOUSE[h]; ring = [list(c) for c in (P if P.exterior.is_ccw else P.reverse()).exterior.coords[:-1]]; sides = ''; f0 = F[fr[0][0]]; dorm = []; ns = [np.array([b[1] - a[1], a[0] - b[0]]) / math.dist(a, b) for _, a, b, _ in fr]
        for i, p in enumerate(ring):
            q = ring[(i + 1) % len(ring)]; v = np.subtract(q, p) / (math.dist(p, q) or 1); m = [k for k, a, b, _ in fr if {tuple(p), tuple(q)} == {tuple(a), tuple(b)}]; sides += 'e' if m else 'p' if max(abs(v @ n) for n in ns) > .7 else 'b'
            for at, kind in (F[m[0]].get('dorm') or [] if m else []): dorm.append(dict(side=i, at=at, kind=kind, w=1.5, h=1.6, colour='c9c2b2'))
        eave, top = fr[0][3], HOUSES[h]['top']; run = min(P.minimum_rotated_rectangle.exterior.length / 4, *(P.area / math.dist(a, b) / 2 for _, a, b, _ in fr)); pitch = float(np.clip((top - eave - .3) / run, .3, .55)); foot = round(min(min(o['z']) for o in out if F[o['id']].get('h', o['id']) == h) - .8, 2)
        if h == 'T2':      # terrace; the set-back top floor stands on it, things.py gives it windows
            roofs.append(dict(id='T2', wall='dccbb8', fronts=[k for k, *_ in fr], z=round(eave, 2), ring=ring, sides=sides.replace('e', 'n'), foot=foot, pitch=.02, top=.06, chimney=[]))
            back = P.intersection(P.buffer(-1.5, join_style='mitre').buffer(6, join_style='mitre')); lines_ = [LineString([a, b]).buffer(1.5, cap_style='square') for _, a, b, _ in fr]; back = P.difference(lines_[0]).difference(lines_[1]); back = max(getattr(back, 'geoms', [back]), key=lambda g: g.area).simplify(.02)
            r2 = [[round(c, 2) for c in p] for p in (back if back.exterior.is_ccw else back.reverse()).exterior.coords[:-1]]; roofs.append(dict(id='T2top', fronts=[], z=28.5, ring=r2, sides='b' * len(r2), foot=round(eave, 2), pitch=.3, wall='dccbb8', colour='8a6a5a')); (H / 'data/setback.json').write_text(json.dumps(r2)); continue
        r = dict(id=h, fronts=[k for k, *_ in fr], z=round(eave, 2), ring=[[round(c, 2) for c in p] for p in ring], sides=sides, foot=foot, pitch=round(pitch, 2), dorm=dorm)
        if h in ('W53', 'W93', 'E80', 'P1', 'P2', 'E64'): c = P.representative_point(); r['aerial'] = [[round(c.x, 2), round(c.y, 2), 2.4], [round(c.x + 1.1, 2), round(c.y + .8, 2), 1.8]][:1 + (h in ('W53', 'P1'))]      # aerials all over in 03
        if h in WALL: r['wall'] = WALL[h]
        if f0.get('mansard'): r.update(mansard=[2.2, .95], metal=False, pitch=.3)
        roofs.append(r)
    (H / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False)); (H / 'data/roofs.json').write_text(json.dumps(roofs)); print(len(out), 'fronts', len(roofs), 'roofs', [(r['id'], r['sides'], r['pitch']) for r in roofs])
if __name__ == '__main__': main()
