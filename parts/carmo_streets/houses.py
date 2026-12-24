# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The plain houses of Rua do Carmo -> data/houses.json, the list parts/chiado/rows.js builds.
uv run -q --with numpy --with shapely python parts/carmo_streets/houses.py; then node parts/chiado/rows.check.mjs parts/carmo_streets/data/houses.json
Facts: docs/city/carmo-streets.md (photos 1, 0, 24, 43, 46, 147, 148, 149). Windows from bottom to top: fr French, re tall, lo lower, sg small segmental."""
import json, math, pathlib
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from ground import HERE, ROOT, L, pave, road, sp
PALE, WHITE = 'd6d1c4', 'e9e7e0'
# floors: window, balcony, railing. up: heights of the sills above the first floor's, else evenly spread
H = {
    # E1 is the same house as W of parts/south: its cornice, its three floors at z 4.80, 9.50, 13.15 and its mansard run round the corner (BORDERS.md)
    'E1': dict(plaster='dccb9c', stone='bfb3a4', wear=.75, age='streaks', joinery='green', roof='mansard', dorm=[1, 3, 5], base=.6, top=15.9, sills=[4.2, 8.9, 12.55], corner=[True, False], floors=[('fr', [0, 2, 4, 6], 'bars'), ('re',), ('sg',)], shops=['display', 'house', 'clothes', 'souvenir', 'shutter', 'display', 'souvenir'], pipe=1),
    'E2': dict(plaster='bdb5a4', wear=1., age='soot', joinery='green', roof='tile', dorm=[1, 2], floors=[('fr', 'e', 'lace'), ('re',), ('sg',), ('fr', 'c', 'bars')], shops=['souvenir', 'souvenir', 'gold', 'display'], pipe=2),
    'E3': dict(plaster='eceae4', wear=.05, age='fresh', joinery='green', roof='parapet', dorm=[], floors=[('fr', 'e', 'bars'), ('re',), ('sg',), ('fr', 'c', 'bars')], shops=['clothes', 'house', 'display'], pipe=1),
    'E4': dict(plaster='d5d8dc', tiles=[1, '5f7390'], wear=.35, age='streaks', joinery='white', rail='green', roof='tile', dorm=[1, 3], floors=[('fr', 'e', 'lace'), ('re',), ('sg',), ('fr', 'c', 'lace')], shops=['clothes', 'display', 'house', 'clothes', 'display'], ground='granite', pipe=1),
    'E5': dict(plaster='dbb768', wear=.4, age='patches', joinery='white', roof='tile', dorm=[1], quoin=1, floors=[('fr', 'e', 'bars'), ('sg',), ('re', 'c', 'lace')], shops=['souvenir', 'souvenir', 'house', 'display'], corner=[False, True], pipe=1),
    'E6': dict(plaster='e6e0cd', wear=.3, age='streaks', joinery='green', rail='green', roof='tile', dorm=[2, 4], quoin=1, floors=[('fr', 'c', 'bars'), ('re',), ('re',), ('fr', 'c', 'bars')], corner=[True, False], pipe=1),
    'W1': dict(plaster='dfba60', wear=.45, age='streaks', joinery='green', roof='tile', dorm=[1], base=.12, sills=[4.66, 9.3, 13.0, 16.75], floors=[('fr', 'e', 'lace'), ('re',), ('sg',), ('lo',)], shops=['house', 'shutter', 'display'], top=19.05, bays=3, pipe=1),
    'W2': dict(plaster='d9dccf', wear=.4, age='streaks', joinery='white', roof='tile', dorm=[0, 2], floors=[('fr', 'e', 'lace'), ('re',), ('sg',), ('fr', 'c', 'bars')], shops=['clothes', 'display', 'house', 'clothes'], pipe=2),
    'W6': dict(plaster='eeece6', wear=.35, age='streaks', joinery='white', roof='tile', dorm=[], floors=[('fr', 'e', 'bars'), ('re',), ('re',), ('re',), ('sg',), ('fr', 'c', 'lace')], pipe=1),
    'W7': dict(plaster='d9c49c', wear=.35, age='patches', joinery='white', roof='tile', quoin=1, dorm=[], floors=[('fr', 'e', 'bars'), ('re',), ('re',), ('sg',), ('fr', 'c', 'bars')], pipe=1),
    'W8': dict(plaster='e0e5e8', stone='d3d0c8', wear=.12, age='fresh', joinery='green', roof='parapet', dorm=[], floors=[('fr', 'e', 'bars'), ('re',), ('re',), ('re',), ('lo',), ('fr', 'c', 'bars')], shops=['gold', 'clothesd', 'souvenir', 'house', 'display', 'clothes', 'house'], open=[9.24, 11.76, 14.95], pipe=1),      # open: passage no. 29 (passage.js)
    'W9': dict(plaster='dcc6a6', stone='d6b9ab', wear=.3, age='damp', joinery='white', roof='tile', dorm=[], floors=[('fr',), ('re',), ('re',), ('re',), ('lo',), ('fr', 'c', 'bars')], shops=['clothes', 'display', 'clothes'], pipe=1),
    'W10': None,      # Chiado's entry 96321728_7, id and all (BORDERS.md)
}
# Houses built by hand later (packages 3 to 7): until then these stand-ins, which never get the row tool's near version. W3 in three pieces, the middle one is where the sample stands (s 47 to 55.96)
W3 = lambda q, sh: dict(plaster='dfd0a2', wear=.35, age='streaks', joinery='green', roof='parapet', dorm=[], quoin=0, floors=[('arch',)], sills=[6.6], top=17.7, bays=q, shops=sh, pipe=0, pieces=1)
S = {
    'W3a': dict(W3(2, ['clothes', 'clothes']), cut=(35.0, 47.0)), 'W3s': dict(W3(2, ['gold', 'display']), cut=(47.0, 55.96)), 'W3b': dict(W3(5, ['shutter', 'house', 'clothes', 'souvenir', 'display']), cut=(55.96, 80.8)),
    # W4 has no stand-in: the simple city's house 96321694 stays there until our real front is ready (package 4), then it goes live together with parts/carmo (BORDERS.md)
    'W5': dict(plaster=WHITE, wear=.2, age='streaks', joinery='white', roof='parapet', dorm=[], floors=[('fr', 'e', 'bars'), ('re',), ('re',), ('fr', 'c', 'bars'), ('fr', 'c', 'bars'), ('re',)], bays=5, top=32.4, pipe=1),
    'E7': dict(plaster='d9cfc4', stone='c9aca0', wear=.2, age='streaks', joinery='green', roof='mansard', dorm=[0, 1, 2, 3, 4, 5], quoin=1, floors=[('arch',), ('fr', 'e', 'lace'), ('hb', 'e', 'lace'), ('re',)], bays=6, top=29.0, pipe=0, ground='granite'),
    'E8': dict(plaster='dfe3d8', stone='d2cbb8', wear=.1, age='fresh', joinery='green', rail='green', roof='parapet', dorm=[], floors=[('re',), ('fr', 'e', 'bars'), ('re',), ('sg',)], bays=11, top=28.1, pipe=0),
}
S['E8a'] = dict(S['E8'], bays=3)
def lines():
    """name, layout entry, left end and right end seen from the street"""
    for h in L['east'] + L['west']:
        k = h['name'].split()[0]; a, b = h['front'] if k[0] == 'E' else h['front'][::-1]
        if k == 'E8': yield 'E8a', S['E8a'], h, a, h['via']; a = h['via']            # the short piece before the bend belongs to it as well
        if k == 'W1': b = [-63.75, -108.75]                                         # the rest of the house is Y of parts/west
        if k in H: yield k, H[k] or {}, h, a, b
        elif k == 'W3':
            f = np.array(b, float); g = np.array(a, float); s0, s1 = h['s']
            for n in ('W3a', 'W3s', 'W3b'): c0, c1 = S[n]['cut']; yield n, S[n], h, (f + (g - f) * (c1 - s0) / (s1 - s0)).tolist(), (f + (g - f) * (c0 - s0) / (s1 - s0)).tolist()
        elif k in S: yield k, S[k], h, a, b
# Edges of the map outlines where a modelled wall stands (REVIEW4, 1 and 2; test: hidden.py): the plain body keeps this many metres behind it.
# ALWAYS: Chiado's painted and real fronts of W10. FULL: only while our own detailed version stands, from afar the body is the wall
ALWAYS = {'96321728': [((-148.9, -280.6), (-122.9, -283.9), .45), ((-148.9, -280.6), (-122.9, -283.9), 1., (-3, 24.7)), ((-130.2, -269.7), (-138.0, -268.8), 1.), ((-151.4, -262.5), (-148.9, -280.6), 1.), ((-129.3, -257.7), (-131.6, -264.5), 1.), ((-131.6, -264.5), (-128.7, -265.5), 1.), ((-128.7, -265.5), (-130.2, -269.7), 1.), ((-138.0, -268.8), (-136.2, -260.8), 1.)]}
FULL = {'902148178': [((-75.1, -172.3), (-57.9, -172.5), .45), ((-75.1, -172.3), (-57.9, -172.5), 1., (1.5, 20))], '96321724': [((-78.2, -181.4), (-57.5, -181.8), .45), ((-78.2, -181.4), (-57.5, -181.8), 1., (1.5, 24))], '96321689': [((-85.2, -202.1), (-98.9, -242.4), 1.6)]}
# Grandella's other sides, in Rua Áurea and Rua da Assunção: our outline takes the simple city's house away there too. Left end, right end, windows across, corners, ground along it (far/tiles). _aurea and _corner make room for parts/aurea_south (near.js)
SIDES = {'96321689_aurea': ((-44.8, -253.5), (-44.4, -232.4), 7, [True, False], [-1.902, -1.888, -1.874, -1.86, -1.846, -1.832, -1.817, -1.803, -1.783]),
         '96321689_corner': ((-57.5, -253.31), (-44.8, -253.5), 4, [False, True], [-1.29, -1.42, -1.56, -1.7, -1.873]),
         '96321689_assuncao': ((-78.6, -253.0), (-57.5, -253.31), 7, [False, False], [-.019, -.017, -.182, -.212, -.265, -.418, -.696, -.905, -1.066, -1.29])}
def bare(b):
    """Edges of a body where a row of SIDES or passage.js stands: no wall of its own."""
    lines = [LineString([a, c]).buffer(.35, cap_style='square') for i, (a, c, *_) in SIDES.items() if i.startswith(b['id'])] + [LineString([(-118.8, -226.7), (-122.3, -237.0), (-125.3, -246.6)]).buffer(.05)] * (b['id'] == '96321681')
    whole = shapely.union_all(lines)
    for v in (b, b.get('full')):
        if v and lines: p = v['p']; v['front'] = sorted({*v['front'], *(k for k in range(len(p)) if whole.contains(LineString([p[k], p[(k + 1) % len(p)]])))})
def drawn_back(p, cuts):
    q = Polygon(p)
    for a, b, d, *part in cuts: a, b = np.array(a), np.array(b); u = (b - a) / math.dist(a, b); s0, s1 = part[0] if part else (-3, math.dist(a, b) + 3); q = q.difference(LineString([a + u * s0, a + u * s1]).buffer(d, cap_style='flat'))      # part: only this stretch, in metres from a. Beside a street corner .45 m, or the wall runs through the corner's shop window
    q = max(q.geoms, key=lambda g: g.area) if hasattr(q, 'geoms') else q; return [(round(x, 2), round(y, 2)) for x, y in shapely.geometry.polygon.orient(q).exterior.coords[:-1]]
# foot of the bodies whose back stands downhill: half a metre under the lowest ground round them (cache/foot.py lists any that end in the air). 1.5 m under the street in front was too high: once Rua Áurea takes the simple houses away, one looks out of the city underneath
FOOT = {'96295426': -1.3, '96295449': -1.4, '96321689': -2.5, '96321724': -1.8, '902148178': -1.8}      # the last two: under the passage below the lift's terrace
def bodies():
    """What the rows leave open: side and back walls and a flat roof on every map outline, as parts/sao_domingos/near.js bodies() wants it."""
    tops = {h['id'][1:]: (h['eave_z'], h['front']) for h in L['east'] + L['west']}; out = []
    for i, f in json.loads((HERE / 'data/footprints.json').read_text()).items():
        if i not in tops or i in ('96295432', '96321694', '96321698'): continue     # parts/south W, parts/carmo W4, Chiado's Armazéns
        p = f['p'][:-1]; e = tops[i][1]
        if i == '96295414': p = [(round(x, 2), round(y, 2)) for x, y in Polygon(p).intersection(box(-99, -199, 0, -108.76)).exterior.coords[:-1]]      # north of it stands house Y of parts/west
        p = p if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else p[::-1]; line = LineString(e)
        fronts = lambda p: [k for k in range(len(p)) if max(line.distance(Point(p[k])), line.distance(Point(p[(k + 1) % len(p)]))) < .6]
        p = drawn_back(p, ALWAYS[i]) if i in ALWAYS else p; front = fronts(p)
        out.append(dict(p=p, front=front, z=FOOT.get(i, round(float(road(sp([e[0]])[0, 0])) - 1.5, 2)), top=tops[i][0] - {'96301759': .1, '96295426': 1.8}.get(i, .35), id=i))
        if i in FULL: q = drawn_back(p, FULL[i]); out[-1]['full'] = dict(p=q, front=[k for k in range(len(q)) if max(line.distance(Point(q[k])), line.distance(Point(q[(k + 1) % len(q)]))) < (1.9 if i == '96321689' else .6)])      # E2: below its parapet (east.py)
    c = np.array((-84.8, -171.15)); u = np.array((-2.4, -7.1)) / math.hypot(2.4, 7.1); n = np.array((u[1], -u[0])); q = [(c + u * e + n * d).round(3).tolist() for e, d in ((-.45, .13), (-.45, .05), (.45, .05), (.45, .13))]; q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]
    out.append(dict(p=q, front=[], z=round(float(road(sp([c])[0, 0])) - 1.5, 2), top=17.55, id='joint W3 W4'))      # a strip behind the 10 cm slit between W3 and the simple city's house; goes with our real W4
    for b in out: bare(b)
    return out
def main():
    out, special = [], []
    for k, d, h, a, b in lines():
        if k == 'W10':
            d = next(q for q in json.loads((ROOT / 'parts/chiado/data/houses.json').read_text()) if q['id'] == '96321728_7'); a, b = np.array(d['a']), np.array(d['b']); n = (b - a) / math.dist(a, b); n = np.array([n[1], -n[0]])
            out.append(dict(d, z=pave(a + (b - a) * np.linspace(0, 1, 10)[:, None] + n * .15).round(3).tolist())); continue
        d = dict(d); d.pop('cut', None); d.pop('pieces', None)
        a, b = np.array(a), np.array(b); ln = math.dist(a, b); u = (b - a) / ln; n = np.array([u[1], -u[0]]); t = np.linspace(0, 1, max(3, round(ln / 2.5) + 1)); z = pave(a + (b - a) * t[:, None] + n * .15).round(3).tolist()
        band = 4.12; base = d.pop('base', max((max(z) + min(z)) / 2, max(z) - band + 2.9)); top = d.pop('top', h['eave_z']); f = d.pop('floors'); m = d.pop('bays', h['bays_per_floor']); bays = [round((i + .5) * ln / m, 2) for i in range(m)]
        s = d.pop('sills', None) or [band + (.28 if q[0] == 'fr' else .8) + i * (top - base - band - .75) / len(f) for i, q in enumerate(f)]
        fl = [[round(v, 2), q[0], None if len(q) < 2 else q[1] if isinstance(q[1], str) else 'e', q[2] if len(q) > 2 else 'bars'] + ([None, [bays[i] for i in q[1]] + [[bays[i], 're'] for i in range(m) if i not in q[1]]] if len(q) > 1 and isinstance(q[1], list) else []) for v, q in zip(s, f)]
        trade = d.pop('shops', None); w = min(2.3, ln / m - .8)
        if trade: d['shops'] = [[y, 1.35 if q == 'house' else round(w, 2), 3.0, q] for y, q in zip(bays, trade)]
        (special if k in S else out).append(dict(id=k, a=a.tolist(), b=b.tolist(), z=z, top=top, base=round(base, 2), floors=fl, bays=bays, **d))
    for k, (a, b, m, corner, z) in SIDES.items():
        ln = math.dist(a, b); bays = [round((i + .5) * ln / m, 2) for i in range(m)]
        out.append(dict(id=k, a=a, b=b, z=z, top=29.0, base=-.94, plaster='d9cfc4', stone='c9bfb0', upper=7, corner=corner, age='streaks', wear=.2, joinery='white', pipe=0, bays=bays, shops=[[y, 1.35, 3.0, 'house'] if i == 3 and m > 4 else [y, 2.0, 3.0, 'display'] for i, y in enumerate(bays)]))
    for n, q in (('houses', out), ('special', special), ('bodies', bodies())): (HERE / f'data/{n}.json').write_text(json.dumps(q, separators=(',', ':')))
    return out + special
if __name__ == '__main__':
    for h in main(): print(h['id'], h.get('base'), h['z'][0], h['z'][-1], h['top'], [q[0] for q in h.get('floors', [])])
