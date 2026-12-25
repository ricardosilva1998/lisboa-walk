# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fronts of our plain houses -> data/houses.json, the list parts/chiado/rows.js builds.   $U parts/alfama/rows.py [--list]
Every edge of a house outline that looks onto our streets, with the ground at its foot from floors.py and the eave from the laser (simple city). FACTS: what photos 31 33 35 39 91 96 111 112 325 show; the rest is dealt out by rows.js."""
import json, math, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely import affinity
from study import HERE
from simple import houses
O = json.loads((HERE / 'data/osm.json').read_text()); PLACE = json.loads((HERE / 'data/outline.json').read_text()); F = np.load(HERE / 'cache/floors.npz')
SPECIAL = {'r19372558', 'w96319696', 'w96322149', 'w96758903', 'w187314197', 'c4700504010001', 'c4700504011001', 'w1567237101', 'w98550247', 'w1034302238', 'w1415310185', 'c5200302001001'}      # own models and terraces; the last does not stand (zones.SAUDADE_WALL)
T, M = F['T'].astype(float), F['M']; flat = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); up = flat[:, 2] > .5*np.linalg.norm(flat, axis=1) + 1e-9; T = T[up & ~np.isin(M, ('steel', 'groove'))]
M = M[up & ~np.isin(M, ('steel', 'groove'))]; PAVED = shapely.STRtree([Polygon(t[:, :2]) for t in T[~np.isin(M, ('yard', 'soil'))]])
TREE = shapely.STRtree([Polygon(t[:, :2]) for t in T])
def ground(x, y):
    """Highest of our floors at a point, else the nearest one within 3 m, else None."""
    p = Point(x, y); hit = TREE.query(p, 'intersects'); hit = hit if len(hit) else [i for i in [TREE.nearest(p)] if TREE.geometries[i].distance(p) < 3]; z = []
    for i in hit:
        a, b, c = T[i]; k = np.linalg.solve(np.array([[b[0]-a[0], c[0]-a[0]], [b[1]-a[1], c[1]-a[1]]]), [x - a[0], y - a[1]]) if TREE.geometries[i].area > 1e-6 else (0, 0); k = np.clip(k, 0, 1); z.append(a[2] + k[0]*(b[2]-a[2]) + k[1]*(c[2]-a[2]))
    return max(z) if z else None
def outside(a, b):
    """Nine heights along the foot of a front that may stand beyond our floors: ours, else the simple city's."""
    import lines, place; sys.path.insert(1, str(HERE.parent / 'castle')); from city import tiles; from study import CITY; sys.path.pop(1)      # our own place.py first: castle has one too
    up = lambda q: q[np.abs((n := np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]))[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9]; a, b = np.array(a), np.array(b); d = (b - a)/np.hypot(*(b - a)); p = a + (b - a)*np.linspace(.02, .98, 9)[:, None] + np.array([d[1], -d[0]])*.35
    ours, city = lines.Height(up(T.astype(float)))(p), lines.Height(up(tiles(CITY, *p.min(0) - 3, *p.max(0) + 3)[0].astype(float)))(p); return [round(float(v), 2) for v in np.where(np.isfinite(ours), ours, city)]
def outlines():
    out = {}
    for w in O['ways']:
        if 'building' in w['tags'] and len(w['p']) > 3 and w['p'][0] == w['p'][-1]: out[f"w{w['id']}"] = Polygon(w['p']).buffer(0), w['tags']
    for w in O['areas']:
        if 'building' in w['tags']: out[w['id'] if str(w['id'])[0] == 'r' else f"r{w['id']}"] = max((Polygon(r).buffer(0) for r in w['p']), key=lambda q: q.area), w['tags']
    return out
SHOW = {'w98550211', 'w96633762', 'w98618192', 'w98618203', 'w98618262'}      # stand behind a yard or garden, but in full view of the street
RED = '924340'      # wine red, both palaces alike (photo 31, soft light; 33)
EXTRA = {'w211288159_5': ((543.31, -358.64), (546.99, -368.27)), 'w211288159_6': ((546.99, -368.27), (560.19, -366.55)), 'w211288192_5': ((560.76, -369.53), (566.35, -379.79)), 'w96322157_5': ((525.17, -561.56), (509.02, -553.67)), 'r3310878_5': ((591.55, -356.6), (577.52, -360.16)), 'r3310878_6': ((589.4, -348.95), (591.5, -355.9))}      # Travessa do Chao da Feira and Rua da Saudade: sides of slanted houses. Without a front there the tool's square box stood up to 3 m out in the lane, its blank back in the air
DEEP = {'w169236801_0': 8.6, 'w211288161_1': 7.2, 'r1391113_2': 8.4, 'w96595233_1': 5.4}      # real depth, for the same reason
FACTS = {      # by house or by front; heights of floors above the base
    'w98550176': dict(plaster=RED, joinery='white', roof='tile', pitch=4.1, floors=[[4.35, 'lo'], [7.25, 'fr', 'e', 'bars']], dorm=[1, 3, 5, 7, 9, 11], strings=[[6.7, 6.95]], wear=.35, age='patches', trades='cCcaCccaCcCc'),      # photos 31, 111, 112
    'w98550235': dict(plaster=RED, joinery='white', roof='tile', pitch=3.14, floors=[[5.2, 'lo'], [7.9, 'fr', 'e', 'bars']], strings=[[7.55, 7.75]], quoin=1, wear=.5, age='patches', trades='xhxhx'),      # Azurara palace, photos 31, 33
    'w98550235_3': dict(shops=[[1.57, 1.8, 2.7, 'house'], [14.13, 1.7, 2.7, 'house']], dorm=[], floors=[[7.9, 'fr', 'e', 'bars']], quoin=0, corner=[True, True], band=3.0),      # its portal, small windows, cornices, pipes and dormer are ours, view.py
    'w98550235_5': dict(corner=[True, False], plaster='cdb684', upper=3, ground='granite', joinery='white', wear=.7, age='streaks', dorm=[], floors=[[5.6, 'lo'], [8.0, 'fr', 'e', 'bars'], [12.2, 'lo']], strings=[], pitch=9, trades='h', up=2.4, a=[673.8, -412.58], b=[665.87, -409.48]),      # stone tower house (both ends: the map outline moves)
    'w169236801_0': dict(plaster='cfc4a6', joinery='green', roof='mansard', wear=.55, age='soot', ground='granite', pitch=2.92, top=56.7, dorm=[0, 1, 3, 4], floors=[[4.72, 'lo', None, 'bars', None, [1.46, 4.38, 10.22, 13.14]], [4.35, 'br', 'e', 'bars', None, [7.3]], [7.52, 're'], [10.0, 'fr', 'c', 'bars']],
                         shops=[[1.46, 1.9, 3.0, 'cafe', '', 'awning', 1.2, '1f5a3a'], [4.38, 1.9, 3.0, 'cafe', '', 'awning', 1.2, '1f5a3a'], [7.3, 1.3, 3.0, 'house'], [10.22, 1.9, 3.0, 'display', '', 'awning', 1.2, '1f5a3a'], [13.14, 1.9, 3.0, 'display']]),      # the broad cream house at the north end (photos 111, 120)
    'w169236801_y': dict(plaster='d9a13c', joinery='wine', roof='tile', wear=.4, age='streaks', top=55.9, dorm=[], floors=[[4.55, 'lo'], [6.45, 'br', 'e', 'bars'], [9.4, 'tri']], shops=[[2.0, 1.4, 3.0, 'house']], pitch=4.0),      # its narrow yellow neighbour (same outline on the map)
    'w98550211': dict(plaster='ecebe4', joinery='white', wear=.2, age='fresh', pitch=2.8),      # the white house that closes the street (photo 111)
    'w98550187': dict(plaster='ebe9e2', upper=3, joinery='white', wear=.15, age='fresh', pitch=3.8, floors=[[4.9, 'lo'], [7.5, 'br', 'e', 'bars'], [11.2, 'sg']], dorm=[1], top=56.9),      # photo 96
    'w98618263': dict(plaster='b8684a', ground='plaster', upper=4, pitch=2.45, joinery='white', rail='iron', wear=.4), 'w98618208': dict(plaster='d6945a', ground='plaster', upper=3, pitch=2.3, floors=[[4.7, 'lo'], [7.5, 'lo'], [10.3, 'lo']], dorm=[1, 2, 3, 4], joinery='white', wear=.45, age='patches'), 'w98618198': dict(plaster='e8e6df', upper=3), 'w98618186': dict(plaster='e6d7a8'),      # photo 1111 (2017) and 325 (March 2022): orange, brown-red; photo 39 (2025) shows them painted pink and salmon later
    'w98618174': dict(plaster='e7e5de', wear=.55, age='damp'), 'w98618180': dict(plaster='e7e5de', wear=.12, age='damp'), 'w96322165': dict(plaster='d9d6c6', upper=3, tiles=[2, '4f8069'], wear=.4, age='streaks'), 'w98618249': dict(plaster='e3d9c0', wear=.6, age='patches'), 'w98618262': dict(plaster='d8b48c', wear=.55, age='patches'), 'w98618217': dict(plaster='e6e2d6', wear=.6, age='damp'), 'w98618199': dict(plaster='dfd3b6', wear=.6, age='patches'), 'w98550184': dict(plaster='e6e4dc', upper=2, wear=.5, age='patches'), 'w98550212': dict(plaster='ece9e0', upper=2, joinery='green', age='fresh'),      # photos 35, 91: white
    'r1391113': dict(plaster='e9e6de', upper=2, joinery='white', pitch=3.6, trades='xhxxx', age='fresh', wear=.15), 'w98618192': dict(plaster='e0cd9c', upper=4, joinery='white', pitch=3.7, trades='xxhxx', wear=.35), 'w98618203': dict(plaster='e4ddc9', upper=1, pitch=3.8, trades='xhx'),
    'r3310878_6': dict(lane=True, shops=[[2.46, 2.6, 3.0, 'shutter'], [5.45, 1.25, 2.75, 'house']]), 'r3310878': dict(plaster='d9b98a', upper=3, pitch=3.5, trades='xhx', wear=.4), 'w96322148': dict(plaster='e3d3a2', upper=5), 'w96322144': dict(plaster='e7e3d8', upper=4), 'w96322157': dict(plaster='ebe8df', joinery='brown', upper=3), 'w96633772': dict(plaster='ecd9a0', upper=5), 'w98618222': dict(plaster='d7b07c', upper=4),      # 325: yellow house
    'w96322164': dict(plaster='e9e0c6', upper=5), 'w96322167': dict(plaster='dfb9a0', upper=3), 'w96322179': dict(plaster='e8e6df', upper=4, tiles=[2, '3c5aa8']), 'w96322146': dict(plaster='d9c08a', upper=5), 'w96322175': dict(plaster='dfa58c', joinery='green', upper=5), 'w96322155': dict(plaster='a9c0cf', upper=4, tiles=[1, '6d86b8']), 'w96595233': dict(plaster='e6dcc0', upper=4), 'w96595233_0': dict(z=[25.15, 25.15, 25.1, 24.6, 22.95, 22.62, 22.3, 22.15, 22.05]),      # its side lane: the simple city's step there is one spike, 2 m too high
   
    # Chao da Feira up to the castle gate: kinds and colours of 01 Rua do Chao da Feira.jpg and Lisbon, the Rua do Chao da Feira.JPG (Commons; ochre low house with green doors under a mansard, orange house, blue tiles, white); which house is which is a guess
    'w211288159': dict(plaster='e8e6df', tiles=[2, '4a6a9c'], joinery='white', wear=.35, age='streaks'), 'w211288161': dict(plaster='d9bd72', joinery='green', roof='mansard', upper=1, dorm=[0, 1, 2], pitch=2.6, wear=.6, age='patches'), 'w98661517_0': dict(top=71.16), 'w98661517_1': dict(top=71.16), 'w98661517': dict(plaster='e6cf96', joinery='green', upper=1, wear=.55, age='damp'), 'w98661506': dict(plaster='d8984c', joinery='green', wear=.5, age='patches'), 'w98661523': dict(plaster='ead98e', joinery='white', wear=.35, age='streaks'), 'w98661509': dict(plaster='e9e6de', wear=.45, age='damp'),
    # the way up from Largo de Santa Luzia: no photo, Alfama's usual colours, no two neighbours alike
    'w1435675124': dict(plaster='d79f88', joinery='white', wear=.5, age='patches'), 'w98550242': dict(plaster='b9cad0', joinery='white', wear=.4, age='streaks'), 'w98550215': dict(plaster='e4c878', joinery='green', wear=.45, age='patches'), 'w244882169': dict(plaster='ece9e0', joinery='green', wear=.55, age='damp'), 'w98550223': dict(plaster='dcae7c', joinery='brown', wear=.5, age='streaks'), 'w211288168': dict(plaster='ebe8de', joinery='green', wear=.6, age='damp'), 'w211288192': dict(plaster='c88a70', joinery='white', wear=.45, age='patches'), 'w96633762': dict(plaster='c9cdb8', joinery='brown', wear=.45, age='streaks'),
}
SPLIT = {'w98618203_0': ('_8', .56, dict(plaster='d6b273', joinery='green', wear=.55, age='patches', z=[34.05]*8 + [38.06]*9)), 'w96322148_0': ('_8', .52, dict(plaster='ece9df', joinery='green', upper=4, wear=.5, age='damp')), 'w98618192_1': ('_9', .5, dict(plaster='c3cdc9', joinery='white', wear=.5, age='damp', pitch=3.2))}      # one front of 30 to 45 m reads as a copy: two houses. The right part gets the new id, all others stay
STONE = {'w96595233', 'w96322164', 'w96322146', 'w98550235', 'w98550176', 'w169236801'}      # ground floor faced with stone; all others are plastered down to a low stone base (photos 35, 91, 325)
OWN = ('w98550235', 'w98550176', 'w169236801', 'w98550211')      # palaces and the north end: their eye level comes from photos in view.py, street.py leaves them alone
FIN = {'w211288168_1', 'w98550211_0', 'w98550211_1', 'w98618186_0', 'w98618199_1', 'w98618199_3', 'w98618203_1', 'w98618262_4'}      # city/build.js draws a black fin, up to 1 m out of the wall, where one of its extra cables hangs straight down; under .125 wear it lays no extra cables
KIND = dict(x='shutter', h='house', c='cafe', C='cafed', a='display', s='souvenir', S='souvenird', e='empty')
def mix(f):
    """Upper floors that differ from each other and from the neighbour's: C balcony along the front, E a balcony each, M balcony doors and windows in turn, R L S windows of 2.1, 1.8 and 1.75 m."""
    z, band = f['z'], f.get('band', 4.12); base = f.get('base', max((max(z) + min(z))/2, max(z) - band + 2.9)); room = f['top'] - base - band; n = max(1, f.get('upper', round((room - .6)/3.3))); step = (room - .75)/n; r = np.random.default_rng(sum(map(ord, f['id']))*131 + 7); style = str(r.choice(['bars', 'lace'])); out, b = [], f['bays']
    for k in range(n):
        q = str(r.choice(list('CEEMR' if k == 0 else 'EMRLL' if k < n - 1 else 'LLSM' if n > 2 else 'LRM'))); z0 = band + k*step
        if step < 3.25 and q in 'CEM': q = 'L'
        if step < 3.0 and q == 'R': q = 'L'
        if q == 'M' and len(b) < 3: q = 'E'
        if q in 'CE': out.append([round(z0 + .28, 2), 'fr', q.lower(), style])
        elif q == 'M': odd = int(r.integers(2)); out += [[round(z0 + .28, 2), 'fr', 'e', style, None, b[odd::2]], [round(z0 + 1.23, 2), 'lo', None, style, None, b[1 - odd::2]]]      # heads in one line
        else: out.append([round(z0 + (.85 if step > 2.9 else .6), 2), {'R': 're', 'L': 'lo' if step > 2.75 else 'sg', 'S': 'sg'}[q], None, style])
    return out
def fill(f):
    """Bays and ground floor: Alfama has house doors and closed shutters, shops only along Rua Augusto Rosa and at the squares."""
    L = math.dist(f['a'], f['b']); r = np.random.default_rng(sum(map(ord, f['id']))*31); n = max(1, round(L/f.pop('pitch', 3.1))); bays = [round((i + .5)*L/n, 2) for i in range(n)]; busy = 372 < f['a'][0] < 512 and f['a'][1] < -540 or f['a'][0] > 640 and f['a'][1] > -470
    slope = max(abs(p - q) for p, q in zip(f['z'], f['z'][1:]))/(L/8)
    tr = f.pop('trades', None) or ''.join(r.choice(list('sSaCehx' if busy else 'xhxhxxhae'), n)); tr = tr if n < 2 or 'h' in tr[:n] or 'c' in tr.lower() else 'h' + tr[1:]; steep = slope; tr = tr.replace('s', 'h').replace('S', 'x') if steep > .06 else tr;      # souvenir racks would float on a slope
    w = min(2.0, L/n - .85) if steep < .09 else 1.2 if steep < .16 else .95
    if f['id'].rsplit('_', 1)[0] not in STONE: f.setdefault('ground', 'plaster'); f.setdefault('head', 'straight')
    wide = [float(v) for v in r.choice([1.1, 1.2, 1.3, 9], n, p=[.4, .25, .2, .15])]      # a closed opening: mostly as wide as a window or door, now and then a store
    f['bays'] = bays; f.setdefault('shops', [[b, round(min(w, 1.25 if tr[i % len(tr)] == 'h' else wide[i] if tr[i % len(tr)] == 'x' else 9), 2), 2.45 if steep >= .09 else 2.75, KIND[tr[i % len(tr)] if steep < .16 or tr[i % len(tr)] in 'xh' else 'x']] for i, b in enumerate(bays)]); f['top'] = round(f['top'] + f.pop('up', 0), 2)
    if f['id'].startswith(OWN) and f.get('floors', 1) is None: del f['floors']
    if not f.get('floors') and not f['id'].startswith(OWN): f['floors'] = mix(f)
    if 'dorm' in f: f['dorm'] = [d for d in f['dorm'] if d < n]
    return f
def shell(H, P, out):
    """The simple city's own walls and roofs of our houses, without the street fronts and 0.9 m lower: closes backs and roofs behind the rows -> cache/shell.npz"""
    T, C = [], []
    for k in PLACE['houses']:
        if k in SPECIAL: continue
        t, kind, _ = H[k]; mine = [(np.array(f['a']), np.array(f['b'])) for f in out if f['id'].rsplit('_', 1)[0] == k]; keep = np.ones(len(t), bool)
        for a, b in mine: d = (b - a)/np.hypot(*(b - a)); o = np.array([d[1], -d[0]]); q = (t[:, :, :2] - a) @ o; s = (t[:, :, :2] - a) @ d; keep &= ~((np.abs(q) < .7).all(1) & (kind == 0) & (s.mean(1) > -.5) & (s.mean(1) < np.hypot(*(b - a)) + .5))
        if k == 'r3310878':      # behind the portal of view.py fradique(): the house's own bare face stood in the covered way
            import zones; q = zones.FRADIQUE; e = np.array(q['east']); d = e - q['west']; d /= np.hypot(*d); s = (t[:, :, :2] - e) @ d; keep &= ~((s > -1.6).all(1) & (np.abs((t[:, :, :2] - e) @ np.array([-d[1], d[0]])) < 9).all(1) & (kind == 0))
        t = t.copy(); lift = .9 if mine else 0; t[:, :, 2] -= lift; c = FACTS.get(k, {}).get('plaster', 'ddd5c2'); wall = [(int(c[i:i + 2], 16)/255)**2.2*.9 for i in (0, 2, 4)]; T.append(t[keep]); C.append(np.where((kind == 1)[:, None], (.33, .125, .07), np.where((kind == 2)[:, None], (.38, .36, .33), wall))[keep])
    np.savez_compressed(HERE / 'cache/shell.npz', T=np.concatenate(T).astype('f4'), C=np.concatenate(C).astype('f4'))
def fronts(show=False):
    """All fronts of the place's houses, for rows.js; parts/alfama_core/fronts.py uses it too."""
    H, P, out = houses(), outlines(), []; outline = Polygon(PLACE['outline']); solid = shapely.STRtree([p for p, _ in P.values()]); names = list(P)
    for k in PLACE['houses']:
        if k in SPECIAL: continue
        if k not in P: print('no outline on the map:', k); continue
        p, tags = P[k]; ring = shapely.geometry.polygon.orient(p.simplify(.12)).exterior.coords[:-1]; tri, kind, _ = H[k]; w = tri[kind == 0].reshape(-1, 3); n = len(ring); runs = []
        for i in range(n):
            a, b = np.array(ring[i]), np.array(ring[(i + 1) % n]); L = np.hypot(*(b - a)); d = (b - a)/L; o = np.array([d[1], -d[0]]); z = [ground(*(a + (b - a)*t + o*1.2)) for t in (.15, .5, .85)]; mid = Point(*((a + b)/2 + o*1.2))
            if any(names[j] != k for j in solid.query(mid, 'intersects')) or sum(v is not None for v in z) < 2 or k not in SHOW and sum(len(PAVED.query(Point(*(a + (b - a)*t + o*2.)).buffer(.6), 'intersects')) > 0 for t in (.15, .5, .85)) < 2 or not outline.buffer(1).contains(mid): runs.append(None); continue
            if runs and runs[-1] and abs(np.cross([*runs[-1][2], 0], [*d, 0])[2]) < .10: runs[-1][1] = b; continue
            runs.append([a, b, d])
        if len(runs) > 1 and runs[0] and runs[-1] and abs(np.cross([*runs[-1][2], 0], [*runs[0][2], 0])[2]) < .10: runs[0][0] = runs.pop()[0]
        fr = []
        for j, (a, b, d) in enumerate([r for r in runs if r]):
            L = float(np.hypot(*(b - a))); d = (b - a)/L; o = np.array([d[1], -d[0]])
            if L < 2.2: continue
            z = [ground(*(a + (b - a)*np.clip(t, .02, .98) + o*.35)) for t in np.linspace(0, 1, 9)]; good = [i for i, v in enumerate(z) if v is not None]; z = np.interp(range(9), good, [z[i] for i in good]); z[1:-1] = np.where(z[1:-1] > np.maximum(z[:-2], z[2:]) + .6, np.maximum(z[:-2], z[2:]), z[1:-1]); near = w[np.abs((w[:, :2] - a) @ o) < 1.0]; near = near if len(near) > 3 else w
            top = float(np.percentile(near[:, 2], 85)); back = shapely.intersection(LineString([(a + b)/2 - o*.2, (a + b)/2 - o*40]), p); depth = min((g.length for g in getattr(back, 'geoms', [back]) if g.distance(Point(*((a + b)/2 - o*.2))) < .1), default=0)
            fr.append({**dict(id=f'{k}_{j}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(float(v), 2) for v in z], top=round(top, 2), depth=round(depth, 1)), **FACTS.get(k, {}), **FACTS.get(f'{k}_{j}', {})})
        if k == 'w98618208': fr = [{**f, 'id': k + '_0'} for f in fr if math.dist(f['a'], (639.07, -461.51)) > .5]; z0 = fr[0]['z'][0]; fr.append({**fr[0], 'id': k + '_9', 'a': [639.07, -461.51], 'b': [644.0, -465.46], 'z': [z0]*9, 'pitch': 3.1, 'dorm': [], 'trades': 'hx'})      # its narrow end looks onto a side street of the simple city (photo 1111)
        if k == 'w169236801':      # two houses behind one outline: the first 4 m from the left are the yellow one
            f = next(q for q in fr if q['id'] == k + '_0'); a, b = np.array(f['a']), np.array(f['b']); cut = 4./math.dist(a, b); m = [round(float(v), 2) for v in a + (b - a)*cut]; at = lambda t0, t1: [round(float(v), 2) for v in np.interp(np.linspace(t0, t1, 9), np.linspace(0, 1, 9), f['z'])]
            fr = [q for q in fr if q is not f] + [{**{i: f[i] for i in ('a', 'depth')}, 'id': k + '_8', 'b': m, 'z': at(0, cut), **FACTS[k + '_y']}, {**f, 'a': m, 'z': at(cut, 1)}]
        if k == 'w98618192':      # 48 m of one yellow front reads as a copy: two houses, as neighbours are here
            f = next(q for q in fr if math.dist(q['b'], (567.95, -570.06)) < 3); a, b = np.array(f['a']), np.array(f['b']); cut = .55; m = [round(float(v), 2) for v in a + (b - a)*cut]; at = lambda t0, t1: [round(float(v), 2) for v in np.interp(np.linspace(t0, t1, 9), np.linspace(0, 1, 9), f['z'])]
            fr = [q for q in fr if q is not f] + [{**f, 'b': m, 'z': at(0, cut)}, {**f, 'id': k + '_8', 'a': m, 'z': at(cut, 1), 'plaster': 'dcae98', 'joinery': 'green', 'upper': 3, 'pitch': 3.0, 'top': round(f['top'] - 2.4, 2), 'trades': 'hxxhx', 'wear': .5}]
        for f in [f for f in fr if f['id'] in SPLIT]:
            new, cut, facts = SPLIT[f['id']]; a, b = np.array(f['a']), np.array(f['b']); m = [round(float(v), 2) for v in a + (b - a)*cut]; at = lambda t0, t1: [round(float(v), 2) for v in np.interp(np.linspace(t0, t1, 9), np.linspace(0, 1, 9), f['z'])]; assert math.dist(a, b) > 25, f['id'] + ': no longer the long front'
            fr = [q for q in fr if q is not f] + [{**f, 'b': m, 'z': at(0, cut)}, {**f, 'id': k + new, 'a': m, 'z': at(cut, 1), **facts}]
        for i, (a, b) in EXTRA.items():
            if i.rsplit('_', 1)[0] == k: fr.append({**{q: v for q, v in fr[0].items() if q not in ('corner', 'deep')}, 'id': i, 'a': list(a), 'b': list(b), 'z': outside(a, b), 'depth': 9., **FACTS.get(i, {})})
        for f in fr:
            for g in fr:
                if f is not g and np.hypot(*(np.array(f['b']) - g['a'])) < .4:
                    u, v = (np.array(q['b']) - q['a'] for q in (f, g)); c = (u[0]*v[1] - u[1]*v[0])/np.hypot(*u)/np.hypot(*v)
                    if c > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
        zs = [v for f in fr if f['id'] not in EXTRA for v in f['z']]
        for f in fr:
            if max(zs) - min(zs) < 2.4 and f['id'] not in EXTRA: f['base'] = round(max((max(zs) + min(zs))/2, max(zs) - 1.22), 2)
            f['top'] = max(f['top'], round(max(f['z']) + 5.4, 2))
            if f['id'] in DEEP: f['deep'] = DEEP[f['id']]
            if f['depth'] < 7.5: f['lane'] = True                    # no back wall 11 m behind the front: the plain shell closes the house
            if show: print(f['id'], round(math.dist(f['a'], f['b']), 1), f['a'], f['b'], 'z', f['z'][0], f['z'][-1], 'top', f['top'], 'deep', f['depth'], tags.get('name', ''))
            if f['id'] in FIN: f['wear'] = .12
            out.append(fill({q: v for q, v in f.items() if q != 'depth'}))
    for f in out:                                                                       # rows.js looks for fronts behind a house at three places only: a corner of its back came out of w98661517_2 as a pale board in door and window
        a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); hits = []
        for g in out:
            if g is f or min(math.dist(f['a'], g['b']), math.dist(f['b'], g['a'])) < .1 or math.dist(f['a'], g['a']) > L + 60: continue
            (s0, q0), (s1, q1) = [((np.array(g[k]) - a) @ d, -(np.array(g[k]) - a) @ o) for k in 'ab']
            for y in (*np.linspace(.01, .99, 25)*L, s0, s1):
                if 0 < y < L and abs(s1 - s0) > 1e-6 and 0 <= (y - s0)/(s1 - s0) <= 1: hits.append(q0 + (q1 - q0)*(y - s0)/(s1 - s0))
        if 4 < (deep := min((q for q in hits if q > .5), default=99)) < 11.6: f['deep'] = round(deep - .6, 2)      # .6: the recess of a door. Under 4 m the house would lose its roof: left as it is
    return H, P, out
def main(show=False):
    H, P, out = fronts(show)
    W = []                                                                              # what the walker bumps into: every edge of every house and church
    for k in PLACE['houses']:
        if k in P and k not in {'w98550247', 'w1567237101', 'c4700504010001', 'c4700504011001'}:
            q = H[k][0].reshape(-1, 3); r = shapely.geometry.polygon.orient(P[k][0].simplify(.12)).exterior.coords; W += [[*(round(v, 2) for v in (*b, *a)), round(float(q[:, 2].min()) - 1, 1), round(float(q[:, 2].max()), 1)] for a, b in zip(r, r[1:])]
    import zones; q = zones.FRADIQUE; way = LineString([q['west'], q['east']]); way = affinity.scale(way, 1.15, 1.15).buffer(q['half'], cap_style='flat'); n = len(W)      # the covered way to Patio de Dom Fradique is open at both ends
    W = [w if not LineString([w[:2], w[2:4]]).intersects(way) else [*(round(v, 2) for v in (*g.coords[0], *g.coords[-1])), *w[4:]] for w in W for g in (lambda r: getattr(r, 'geoms', [r]))(LineString([w[:2], w[2:4]]).difference(way)) if not g.is_empty]; assert len(W) >= n
    from place import world, local
    n = len(W); W = [w for w in W if not all(.8 < u < 1.2 and -2.3 < v < 6.6 for u, v in (local(*w[:2]), local(*w[2:4])))]; assert len(W) < n, 'the Se no longer closes its porch: look at the outline'      # the porch of the Se is open: arch, side walls, funnel to the door (se.py)
    c = 2.18; q = [world(*v) for v in ((.98, -2.14), (.98, c - 3.45), (6.95, c - 3.45), (9.2, c - 1.8), (9.2, c + 1.8), (6.95, c + 3.45), (.98, c + 3.45), (.98, 6.46))]; W += [[*(round(v, 2) for v in (*e, *f)), 5.5, 34.7] for e, f in zip(q, q[1:])]
    (HERE / 'data/churches.json').write_text(json.dumps(dict(walls=W, posts=[])))
    from outline import WAYS
    line = LineString(WAYS['tram'][0]); mid = lambda f: LineString([f['a'], f['b']]); near = {f['id']: round(line.project(mid(f).centroid), 1) for f in out if not f['id'].startswith(OWN)}; assert sum(line.distance(mid(f)) < 9 for f in out) > 30, 'the tram line has moved away from its houses'
    (HERE / 'data/street_near.json').write_text(json.dumps(near))      # all plain fronts, with their place along the tram line: street.py dresses them
    shell(H, P, out); (HERE / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); return out
if __name__ == '__main__': o = main('--list' in sys.argv); print(len(o), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in o}), 'houses')
