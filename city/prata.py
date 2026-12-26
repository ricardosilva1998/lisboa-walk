# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua da Prata, Praça da Figueira to beyond Rua da Conceição, with the side streets that lead to Rua Augusta: python3 city/prata.py  ->  city/data/rua-da-prata.json
Houses, tracks and side streets from the map, looks from the photos named at each house. Same rules as street.py; what is measured and what is assumed stands in docs/city/rua-da-prata.md.
Everything is flat like Rua Augusta: z 0 = pavement, the page tilts it. True height = z + slope * (y + 101.4)."""
import json, math, pathlib, random, sys, zlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import map as M, street as T
from street import F1, F2, F3, F4, up, g
OVER = 72.25; AXIS = [[x + OVER, y] for x, y in T.AXIS]; HALF = 6.62      # parallel to Rua Augusta, 72.25 m east of it: walls on the map agree within 5 cm
ax = lambda y: AXIS[0][0] + (AXIS[1][0] - AXIS[0][0]) * (y - AXIS[0][1]) / (AXIS[1][1] - AXIS[0][1])
SIDES = [[-175.0, -184.3, 'Rua de Santa Justa'], [-255.8, -264.8, 'Rua da Assunção'], [-336.1, -345.3, 'Rua da Vitória'], [-416.6, -425.8, 'Rua de São Nicolau'], [-497.2, -506.2, 'Rua da Conceição']]      # west side
EAST = [[-175.3, -184.5, 'Rua de Santa Justa'], [-256.0, -265.0, 'Rua da Assunção'], [-331.6, -354.0, 'Rua da Vitória'], [-416.8, -426.0, 'Rua de São Nicolau'], [-497.5, -506.4, 'Rua da Conceição']]      # Rua da Vitória widens to a small square before the church
KERB_W, KERB_E, DROP, TRACK, GAUGE, WIRE = -2.60, 4.35, .12, 2.30, .90, 5.80      # metres east of the street's middle; the wire's height over the rail. Rails as a ruler in photos 000 and 155: kerb 2.05 m east of the track's middle, 4.90 m west of it
CON = [-498.2, -504.9]      # kerbs of Rua da Conceição: ASSUMED from the room the trams need beside the tracks of the map (1.0 and 1.4 m pavement)
el = json.loads(M.OUT.read_text())['elements']; N = {e['id']: M.xy(e['lat'], e['lon']) for e in el if e['type'] == 'node'}; W = {e['id']: e for e in el if e['type'] == 'way'}
built = [(e, [N[n] for n in e['nodes'] if n in N]) for e in el if e['type'] == 'way' and 'building' in e.get('tags', {})]
ridge = lambda e: (lambda h: h[4] - h[2])(T.RIDGE.get(f"w{e['id']}", [0, 0, 0, 0, 20.5]))

# Photo 155: the street is faded ochre, cream and grey, with washed-out tiles between. Only here, Rua Augusta keeps its own shares
T.FAMILY = {**T.FAMILY, 'grey': ['c6c0b2', 'b9b2a2', 'aba493']}; T.SHARE = dict(white=2, cream=6, yellow=4, ochre=6, grey=5, pink=1, green=1, tiles=2)
FRESH = {'W-184.3', 'W-205.5', 'W-264.8'}      # painted lately, seen on photos 146, 096, 141
def faded(c, k, dark=1):
    """a colour after years of sun and dust: k of the way to a dusty ochre of the same lightness, then darker"""
    v = [int(c[i:i + 2], 16) for i in (0, 2, 4)]; l = .3 * v[0] + .59 * v[1] + .11 * v[2]; return ''.join(f'{min(255, max(0, round((a + (l * d - a) * k) * dark))):02x}' for a, d in zip(v, (1.07, 1.0, .78)))
def lived(H, fresh, seen):
    """what years of use do to the houses: faded paint, dirt, air conditioners, washing, awnings. seen: tiled houses with a photo; glazed tiles do not bleach, they keep nearly all of their colour (061, 028)"""
    for h in H:
        r = random.Random(zlib.crc32((h['id'] + 'lived').encode())); new = any(abs(h['y'][0] - y) < .1 and h['side'] == s for s, y in fresh); k = .22 if new else .65
        photo = (h['side'], h['y'][0]) in seen; k = min(k, .08) if photo else k
        h['plaster'] = faded(h['plaster'], k if h.get('tiles') or new else .45, 1 if new or photo else .86)
        if h.get('tiles'): h['tiles'] = [h['tiles'][0], faded(h['tiles'][1], k)]
        if new: continue
        h['wear'] = round(min(1, h['wear'] + .3), 2); h['ac'] = r.randint(2, 5); n = len(h['bays'])
        if h['age'] == 'fresh': h['age'] = 'streaks'
        if 'wash' not in h and r.random() < .4: h['wash'] = [[r.randrange(1, len(h['floors'])), r.randrange(n)]]
        for q in h['shops']:
            if q[3] not in ('house', 'shutter') and len(q) < 7 and r.random() < .35: q += [''] * (6 - len(q)) + [round(r.uniform(.9, 1.3), 2), r.choice(['d9cfb4', 'd9cfb4', '7a1f1c', '2c4a3a', '8a8478'])]
# The pavement before the side fronts, 9 heights from the left end to the right, measured in the walk (26 December 2026, city.town.under .35 m before the wall). Level fronts are left out. Measure again when the ground there changes
CLIMB = {"PE154s": [0, 0.01, 0.097, 0.184, 0.271, 0.358, 0.445, 0.484, 0.518], "PE184n": [0.555, 0.498, 0.448, 0.362, 0.275, 0.188, 0.101, 0.014, 0], "PE241s": [0, 0.028, 0.2, 0.372, 0.544, 0.716, 0.888, 0.978, 1.065], "PE265n": [1.109, 0.996, 0.884, 0.712, 0.54, 0.368, 0.196, 0.024, 0], "PE312s": [0, 0.024, 0.188, 0.352, 0.515, 0.679, 0.843, 0.926, 0.993], "PE400s": [0, 0.017, 0.111, 0.205, 0.299, 0.393, 0.488, 0.536, 0.585], "PE426n": [0.606, 0.544, 0.485, 0.391, 0.297, 0.203, 0.109, 0.015, 0], "PE485s": [0, 0.007, 0.048, 0.089, 0.13, 0.171, 0.212, 0.233, 0.252], "PE506n": [0.275, 0.244, 0.211, 0.17, 0.129, 0.088, 0.047, 0.006, 0]}
HAND = {
 'W-184.3': dict(no=253, **up(4, 'mansard', 'e', 'bars'), plaster='e3e5ea', joinery='green', dorm='all', quoin=1, wear=.2, age='fresh', ground='smooth', pipe=0),      # 146: Villa Baixa
 'W-196.7': dict(no=247, **up(4, 'mansard', 'e', 'turned'), plaster='a9c0de', tiles=[1, '2f5ea6'], joinery='brown', rail='', dorm=[1], wear=.85, age='soot', ground='granite'),      # 098, 046
 'W-205.5': dict(no=241, **up(4, 'mansard', 'e', 'turned', 'c'), plaster='5d9a80', tiles=[3, '3d7d62'], joinery='green', dorm='all', flowers=[0, 3], wear=.15, age='fresh', ground='smooth', pipe=0),      # 096: Hotel da Baixa, finished
 'W-237.0': dict(no=219, **up(4, 'tile', 'e', 'turned'), plaster='c08c96', tiles=[3, 'a06a78'], joinery='green', dorm=[1, 4], wear=.6, age='streaks', ground=''),      # 092
 'W-264.8': dict(no=199, **up(4, 'mansard', 'e', 'bars'), plaster='86303a', joinery='white', dorm='all', wear=.12, age='fresh', ground='smooth', pipe=0),      # 141: the red house
 'W-289.0': dict(**up(4, 'mansard', 'c', 'bars', 'c'), plaster='e2cd8c', joinery='green', dorm='odd', wear=.55, age='patches'), 'W-308.8': dict(**up(4, 'tile', 'c', 'bars'), plaster='e6d6a2', joinery='green', dorm=[1, 3], wear=.5, age='streaks'),      # 141, 000
 'W-326.1': dict(**up(4, 'mansard', 'c', 'bars', 'c'), plaster='e9deb6', joinery='green', dorm='all', quoin=1, wear=.6, age='damp'),      # 000
 'W-345.3': dict(no=157, **up(4, 'mansard', 'e', 'turned', 'c'), plaster='d8dcc8', tiles=[1, '8fa88e'], joinery='green', dorm='odd', quoin=1, wear=.5, age='streaks', ground=''),      # 084, 167
 'W-363.8': dict(no=147, **up(3, 'mansard', 'e', 'turned', eave=16.0), plaster='dfe3dc', tiles=[1, '6a93a8'], joinery='brown', dorm=[], wear=.95, age='soot', ground='granite'),      # 043
 'W-375.0': dict(no=141, **up(4, 'tile', 'e', 'bars'), plaster='b9a2b0', tiles=[2, '96788e'], joinery='white', dorm=[], wear=.7, age='damp', ground='granite'),      # 043, its left edge
 'W-381.0': dict(**up(4, 'tile', 'c', 'bars', 'c'), plaster='b9ae98', joinery='green', dorm=[], wear=.95, age='soot', ground='granite'),      # 000: the dark one
 'W-397.9': dict(no=125, **up(4, 'tile', 'c', 'bars'), plaster='e6d9aa', joinery='green', dorm=[], quoin=1, wear=.7, age='patches', shops=g([-399.3, 1.9, 3.2, 'cafe'], [-402.1, 1.9, 3.2, 'clothes'], [-405.0, 1.35, 3.2, 'house'], [-407.6, 1.9, 3.2, 'clothesd'], [-410.6, 1.9, 3.2, 'display'], [-413.9, 2.1, 3.2, 'cafed', 'FARMÁCIA', 'stone'])),      # 000
 'W-425.8': dict(no=115, **up(4, 'parapet', 'e', 'turned', 'c'), plaster='e9e0cf', tiles=[3, '9a7238'], joinery='green', dorm=[], quoin=1, flowers=[0], wear=.4, age='streaks', ground=''),      # 039, 038
 'W-441.8': dict(**up(3, 'tile', 'e', 'bars'), plaster='efece2', joinery='green', dorm=[1], wear=.4), 'W-450.4': dict(**up(3, 'tile', 'e', 'bars'), plaster='e9e3d2', joinery='white', dorm=[], wear=.5), 'W-459.5': dict(**up(3, 'tile', 'c', 'bars'), plaster='f0ede6', joinery='green', dorm=[1], wear=.35),      # 028, 061 from the side
 'W-468.2': dict(**up(4, 'tile', 'e', 'bars', 'c', eave=15.9), plaster='62a0a8', tiles=[3, '34808b'], joinery='white', dorm=[], wear=.45, age='streaks', ground=''),      # 061, 028
 'W-485.5': dict(**up(4, 'tile', 'e', 'bars', 'c', eave=15.9), plaster='c9bda2', joinery='white', dorm=[], quoin=1, wear=.9, age='soot', ground='smooth', shops=g([-487.6, 2.1, 3.2, 'souvenird', 'LEMBRANÇAS', 'board', 1.2, '7a1f1c'], [-490.7, 1.6, 3.2, 'shutter'], [-494.0, 2.2, 3.2, 'souvenir', '', 'stone', 1.2, 'a89878'])),      # 061, 028, 033
 'E-128.1': dict(no=272, **up(4, 'mansard', 'e', 'turned', 'c'), plaster='c9a48e', tiles=[1, '3d5a80'], joinery='green', dorm='all', wear=.6, age='streaks'),      # 048, 047
 'E-153.5': dict(no=254, **up(4, 'mansard', 'e', 'bars', 'c'), plaster='c39a80', tiles=[2, '9a6248'], joinery='green', dorm='all', quoin=1, wear=.5, age='streaks', ground='smooth'),      # 097, 127, 045
 'E-184.5': dict(**up(4, 'mansard', 'c', 'turned', 'c'), plaster='e2cd8e', joinery='green', dorm='all', quoin=1, wear=.6, age='patches', ground='smooth', shops=g([-186.3, 2.1, 3.3, 'clothesd', 'MODAS', 'stone', 1.3, '8a7358'], [-189.3, 2.1, 3.3, 'clothes', '', 'stone', 1.3, '8a7358'], [-192.3, 1.4, 3.3, 'house'], [-195.3, 2.1, 3.3, 'clothesd', '', 'stone', 1.2, '8a7358'], [-198.3, 2.1, 3.3, 'gold'], [-201.0, 1.6, 3.3, 'display'])),      # 130, 146
 'E-202.7': dict(**up(4, 'mansard', 'e', 'turned', 'c'), plaster='ece2bc', joinery='green', dorm='all', wear=.5, age='streaks'),      # 091, left edge
 'E-215.3': dict(no=220, **up(4, 'mansard', 'e', 'turned', 'c'), plaster='4f9fbc', tiles=[3, '2c7f9f'], joinery='white', dorm=[1, 4], bays=[-216.75, -219.6, -222.5, -225.4, -228.3, -231.15], wear=.4, age='streaks', ground='smooth'),      # 091, 090
 'E-232.6': dict(no=208, **up(4, 'mansard', 'e', 'turned', 'c'), plaster='cfd6bf', tiles=[1, '7f9a78'], joinery='green', dorm=[1], bays=[-234.0, -236.85, -239.7], wear=.4, age='streaks', pipe=1),      # 089, 088
 'E-241.1': dict(no=202, **up(4, 'mansard', 'e', 'turned', 'c'), plaster='eebfba', joinery='white', dorm='all', quoin=1, wear=.35, age='fresh', shops=g([-242.6, 2.0, 3.2, 'souvenird', 'LEMBRANÇAS', 'board', 0, 'a02a22'], [-245.6, 2.0, 3.2, 'souvenir'], [-248.6, 1.35, 3.2, 'house'], [-251.5, 2.0, 3.2, 'clothes'], [-254.2, 1.6, 3.2, 'display'])),      # 089
 'E-295.2': dict(**up(4, 'mansard', 'e', 'bars', 'c'), plaster='e8cf8c', joinery='white', dorm='all', wear=.35, age='streaks'),      # 087, left edge
 'E-312.2': dict(no=160, floors=[[4.6, 'mz', '', ''], [8.0, 'fr', 'e', 'bars'], [12.3, 're'], [15.5, 're']], eave=18.7, roof='mansard', plaster='6d819e', tiles=[1, '2c4164'], joinery='green', dorm='all', quoin=1, bays=[-314.0, -317.0, -320.2, -323.5, -326.6, -329.7], wear=.45, age='streaks', ground='smooth', pipe=0),      # 087, 214, 172
 'E-354.0': dict(floors=[[4.55, 'fr'], [10.2, 're']], eave=13.2, roof='parapet', plaster='e9e4d6', joinery='green', dorm=[], quoin=1, wear=.4, age='streaks', ground='smooth', pipe=0, bays=[-356.8], shops=g([-356.8, 1.3, 3.2, 'house'])),      # 176: the stone corner of the church's side wing
 'E-359.6': dict(no=148, floors=[[4.95, 're'], [8.45, 're'], [12.1, 'sg']], eave=14.7, roof='tile', plaster='d6dad8', tiles=[1, '8797a2'], joinery='white', dorm=[], strings=[[11.35, 11.7]], wear=.45, age='damp', ground='smooth', pipe=1),      # 041, 030, 200: long tiled wing of the church with shops below
 'E-400.0': dict(**up(4, 'mansard', 'e', 'bars', 'c'), plaster='c9b2a6', tiles=[2, 'a88a7c'], joinery='white', dorm='all', quoin=1, wear=.5, age='streaks'),      # 041, right edge
}
def houses():
    out = []
    for e, p in built:
        for s, k in ((-1, 'W'), (1, 'E')):
            f = sorted({q for q in p if abs((q[0] - ax(q[1])) * s - HALF) < .9 and -541 < q[1] < -98}, key=lambda q: -q[1])
            if len(f) > 1 and f[0][1] - f[-1][1] > 3: out.append((k, f[0][1], f[-1][1], ridge(e), [f[0][0], f[-1][0]]))
    out.remove(c := next(h for h in out if h[1] == -354.0 and h[2] == -400.0)); x = lambda y: round(ax(y) + HALF, 2)
    out += [('E', -354.0, -359.6, 15.0, [x(-354), x(-359.6)]), ('E', -359.6, -400.0, 17.4, [x(-359.6), x(-400)])]      # the church's side wing: a stone corner, then 40 m of tiles
    return sorted(out, key=lambda h: (-h[1], h[0]))

# ---------- houses along the side streets between the two streets, and along Rua dos Correeiros, which crosses them
CORR = [32.9, 39.75]      # its walls, metres east of Rua Augusta's middle
def along(sel, at, lo, hi):
    """map houses with a wall on a line: [from, to, ridge], gaps longer than 3 m filled with a house of the usual height"""
    f = []
    for e, p in built:
        q = [at(*v) for v in p if sel(*v)]
        if len(q) > 1 and max(q) - min(q) > 2.5: f.append([max(lo, min(q)), min(hi, max(q)), ridge(e)])
    out, pos = [], lo
    for a, b, h in sorted(f):
        if b <= pos + .3: continue
        a = max(a, pos); n = max(1, round((a - pos) / 12)) if a - pos > 3 else 0; out += [[pos + (a - pos) * i / n, pos + (a - pos) * (i + 1) / n, 20.5] for i in range(n)]; out.append([a if n or a - pos < .05 else pos, b, h]); pos = b
    if hi - pos > 3: out.append([pos, hi, 20.5])
    elif out: out[-1][1] = hi
    return out
def lanes(corner):
    """fronts [id, left end, right end, ridge]. corner: how far the corner houses of the two streets reach into the side streets, filled in here"""
    out, tilt = [], .0187; a0 = lambda y: ax(y) - OVER
    for i, (a, b, _) in enumerate(SIDES):
        for north, y0 in ((True, a), (False, b)):
            Y = lambda x, y0=y0: y0 + tilt * (SX - x); SX = ax(y0) - HALF; lo, hi = ax(y0) - OVER + T.HALF, SX; mid = [a0(y0) + v for v in CORR]      # the wall's y at x
            if i == 4 and not north: mid[0] = mid[1]      # building 97035323 closes Rua dos Correeiros here
            closed = mid[0] == mid[1]
            for part, (p, q) in enumerate(((lo, mid[0]), (mid[1], hi))):
                row = along(lambda x, y: abs(y - Y(x)) < .7 and p - 1 < x < q + 1, lambda x, y: x, p, q)
                if part == 0: corner[f"E{'n' if not north else 's'}{i}"] = round(row[0][1] - p, 2)
                else: corner[f"W{'n' if not north else 's'}{i}"] = round(q - row[-1][0], 2)
                own = row[1:] if part == 0 else row[:-1]
                for j, (x0, x1, h) in enumerate(own): l, r = ([x0, Y(x0)], [x1, Y(x1)]); end = j == (len(own) - 1 if part == 0 else 0); out.append([f"L{i}{'n' if north else 's'}{part}{j}", *((l, r) if north else (r, l)), h, 'lane', [end and (part == 1) == north, end and (part == 0) == north] if not closed else [False, False]])      # last: is its left, its right end the corner of Rua dos Correeiros?
    for w, s in ((True, CORR[0]), (False, CORR[1])):
        for i, ((_, top, _), (bot, _, _)) in enumerate(zip([[0, -167, '']] + SIDES, SIDES), -1):      # north of -167 the simple city goes on (app/town.js)
            X = lambda y: a0(y) + s; top, bot = [v + tilt * (OVER - HALF - s) for v in (top, bot)]
            row = along(lambda x, y: abs(x - X(y)) < .7 and bot - 1 < y < top + 1, lambda x, y: -y, -top, -bot)
            for j, (d0, d1, h) in enumerate(row): first, last = j == 0 and i >= 0, j == len(row) - 1; n, z = [X(-d0), -d0], [X(-d1), -d1]; out.append([f"C{i}{'w' if w else 'e'}{j}", *((z, n) if w else (n, z)), h, 'cross', [last, first] if w else [first, last]])
    return out
def dressed(rows):
    out = []
    for id, a, b, h, kind, *corner in rows:
        r = random.Random(zlib.crc32(id.encode())); L = math.dist(a, b); n = max(1, round(L / 3.05)); bays = [round((i + .5) * L / n, 2) for i in range(n)]; fam = r.choices(list(T.SHARE), list(T.SHARE.values()))[0]; u = T.usual(h, r)
        f = dict(id=id, a=[round(v, 2) for v in a], b=[round(v, 2) for v in b], bays=bays, joinery=r.choice(['green', 'green', 'white', 'wine']), ground=r.choice(['', 'plaster', 'plaster', 'smooth']), head=r.choice(['cut', 'straight']), wear=round(r.uniform(.3, .85), 2), age=r.choice(T.AGES), plaster=r.choice(T.FAMILY[fam]), pipe=1, **u, kind=kind)
        f['dorm'] = [i for i in range(n) if i % 2] if f['dorm'] else []
        if fam == 'tiles': f['tiles'] = [r.choice([1, 2, 3]), r.choice(T.PATTERN)]; f['ground'] = r.choice(['', 'smooth'])
        f['shops'] = [[y, round(min(1.9, L / n - .8), 2), 3.2, r.choice(['cafe', 'shutter', 'clothes', 'display', 'souvenir', 'shutter']) if i % 3 != 2 else 'house'] for i, y in enumerate(bays)]
        if corner and any(corner[0]):
            f['corner'] = corner[0]
            for end, at in zip(corner[0], (0, -1)):
                if end: f['shops'][at][3] = 'shutter' if n < 2 else 'display'      # no deep room behind a corner: it would stick out into the other street
        out.append(f)
    return out

def furnished(F):
    """The first side street, east of Rua Augusta: wall lamps between the windows and awnings over the shops (photo 318)"""
    for f in F:
        if f['id'][:2] != 'L0': continue
        b = f['bays']; f['things'] = [['lamp', round((b[1] + b[2]) / 2, 2), 0, 6.95]]
        for i, q in enumerate(f['shops']):
            if q[3] in ('cafe', 'clothes', 'souvenir'): q += ['', 'stone', 1.1, ('d9cfb4', '2c4a3a', '7a1f1c')[(i + len(f['id'] + f['joinery'])) % 3]]
    return F
def far():
    """rows only ever seen from a distance: round Praça da Figueira (not in the map extract: ASSUMED places) and the street south of Rua de São Julião"""
    out = []; w, e = (lambda y: ax(y) - HALF), (lambda y: ax(y) + HALF)
    def row(name, a, b, n, h): out.extend([f'F{name}{i}', [a[k] + (b[k] - a[k]) * i / n for k in (0, 1)], [a[k] + (b[k] - a[k]) * (i + 1) / n for k in (0, 1)], h, 'far'] for i in range(n))
    row('n', [71, -8], [165, -8], 7, 21.5); row('e', [165, -8], [165, -103.7], 7, 20.5); row('w', [71, -90], [71, -8], 6, 20.1); row('s', [165, -103.9], [e(-103.9) + 12.6, -103.9], 3, 20.5); row('t', [w(-103.5) - 12.6, -103.5], [71, -103.0], 2, 20.5)
    for y0, y1, n in ((-549, -580, 3), (-594, -640, 4)): row(f'W{-y0}', [w(y1), y1], [w(y0), y0], n, 20.5); row(f'E{-y0}', [e(y0), y0], [e(y1), y1], n, 20.5)
    row('k', [140, -352.8], [140, -366], 2, 20.5)      # closes the gap between São Nicolau and its neighbour
    return out

# ---------- road, rails, wire
def frame(s, y): return [round(ax(y) + s, 3), round(y - s * .01947, 3)]      # s metres east of the middle, square to the street
def smooth(p, step=.5):
    """a line through the map's points, evenly spaced, corners taken off"""
    L = [0]; [L.append(L[-1] + math.dist(a, b)) for a, b in zip(p, p[1:])]; n = round(L[-1] / step); q = []
    for i in range(n + 1): d = L[-1] * i / n; k = next(j for j in range(1, len(L)) if d <= L[j] + 1e-9); t = (d - L[k - 1]) / (L[k] - L[k - 1]); q.append([p[k - 1][c] + t * (p[k][c] - p[k - 1][c]) for c in (0, 1)])
    for _ in range(30): q = [q[0]] + [[(a[c] + 2 * b[c] + d[c]) / 4 for c in (0, 1)] for a, b, d in zip(q, q[1:], q[2:])] + [q[-1]]
    return q
def track(points):
    out = []
    for i, p in enumerate(points): a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]; out.append([round(p[0], 3), round(p[1], 3), -DROP, round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360, 2)])
    keep = [out[0]]      # every half metre in curves, every five on the straight
    for p in out[1:-1]:
        if math.dist(p[:2], keep[-1][:2]) >= 5 or abs((p[3] - keep[-1][3] + 180) % 360 - 180) > 1.2: keep.append(p)
    return keep + [out[-1]]
nodes = lambda id: [N[n] for n in W[id]['nodes'] if n in N]
def rails():
    cut = lambda p, f: [q for q in p if f(*q)]; north, branch = nodes(24221008), nodes(440221927)
    main = [*frame(TRACK, -467.5)], *[frame(TRACK, y) for y in range(-460, -115, 5)]; tail = cut(north, lambda x, y: y > -112 and x < 150)
    west = sorted(cut(nodes(460588087), lambda x, y: 30 < x < 112), key=lambda q: -q[0]); east = sorted(cut(nodes(480306591), lambda x, y: 90 < x < 112), key=lambda q: q[0])
    to = lambda p, x: [x, p[1] - (x - p[0]) * .0165]
    into = [(150.0, -501.1), (139.4, -500.9), *branch]
    return dict(prata_from_conceicao=track(smooth([*into, *[frame(TRACK, y) for y in range(-460, -115, 5)], *tail])), prata_from_south=track(smooth([frame(TRACK, y) for y in range(-635, -460, 5)])),
        conceicao_west=track(smooth([(150.0, -501.1), (139.4, -500.9), *west, to(west[-1], 8.0)])), conceicao_east=track(smooth([to(east[0], 8.0), *east, to(east[-1], 150.0)])))
def outline(tracks):
    """the carriageway as one closed line, anticlockwise: Rua da Prata, the crossing, Rua da Conceição"""
    arc = lambda cx, cy, r, a0, a1, n=8: [[cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))] for i in range(n + 1)]
    pt = lambda s, y: frame(s, y); R = 3.0; cy = lambda x, k: CON[k] - .0187 * (x - ax(CON[k]))
    # the western kerb gives way where the track from Rua da Conceição swings out (photo 037): 1.0 m beside the outer rail
    swing = [p for p in tracks['prata_from_conceicao'] if -494.5 < p[1] < -470 and p[0] - 1.5 < ax(p[1]) + KERB_W]; bulge = [[p[0] - 1.5, p[1]] for p in reversed(swing)]      # the track's points run north, the kerb's south
    N_ = -101.5; w = [pt(KERB_W, y) for y in [N_ - R, *range(-107, -463, -5)]] + bulge; e = [pt(KERB_E, y) for y in [*range(-492, -106, 5), N_ - R]]
    xw, xe = w[-1][0], ax(CON[0]) + KERB_E; up_, dn = CON
    nw = arc(xw - R, cy(xw, 0) + R, R, 0, -90); sw = arc(ax(dn) + KERB_W - R, cy(ax(dn) + KERB_W, 1) - R, R, 90, 0); se = arc(ax(dn) + KERB_E + R, cy(ax(dn) + KERB_E, 1) - R, R, 180, 90); ne = arc(xe + R, cy(xe, 0) + R, R, 270, 180)
    south = [pt(KERB_W, -636), pt(KERB_E, -636)]; fig = [*arc(e[-1][0] + R, e[-1][1], R, 180, 90), [150.0, e[-1][1] + R], [150.0, -72.0], [88.0, -72.0], [88.0, w[0][1] + R], *arc(w[0][0] - R, w[0][1], R, 90, 0)]      # the roadway of Praça da Figueira: ASSUMED edges, only seen
    O = [[round(a, 2), round(b, 2)] for a, b in [*w, *nw, [8.0, cy(8, 0)], [8.0, cy(8, 1)], *sw, *south, *se, [150.0, cy(150, 1)], [150.0, cy(150, 0)], *ne, *e, *fig]]; return [p for p, q in zip(O, O[1:] + O[:1]) if math.dist(p, q) > .02]

def main():
    corner = {}; rows = lanes(corner) + far(); H = T.dress(houses(), dict(HAND), lambda y: 257 + .585 * (y + 170)); lived(H, {(q[0], float(q[1:])) for q in FRESH}, {(q[0], float(q[1:])) for q, o in HAND.items() if 'tiles' in o}); T.ledges(H); T_ = rails(); O = outline(T_)
    for h in H:      # how far a corner house reaches round the corner
        for i, sides in enumerate(zip(SIDES, EAST)):
            a, b, _ = sides[h['side'] == 'E']
            if h['side'] == 'W': h['deep'] = [corner[f'Wn{i}'] if abs(h['y'][0] - b) < .9 else h.get('deep', [None] * 2)[0], corner[f'Ws{i}'] if abs(h['y'][1] - a) < .9 else h.get('deep', [None] * 2)[1]]
        if h.get('deep') == [None, None]: del h['deep']
        h['id'] = 'P' + h['id']
        if h['id'] == 'PE354': h['church'] = 1
    lamps = [[('W', 'E')[i % 2], round(-112 - 11.5 * i, 1)] for i in range(38)]; inside = lambda y, S: any(b - 1 < y < a + 1 for a, b, _ in S); lamps = T.piers([l for l in lamps if not inside(l[1], SIDES if l[0] == 'W' else EAST)], H)
    zebra = [round((a + b) / 2, 1) for a, b, _ in SIDES[:4]] + [-494.2, -509.4]
    D = dict(name='Rua da Prata', source='OpenStreetMap contributors, ODbL; heights: Direção-Geral do Território, CC BY 4.0; photos listed in docs/city/rua-da-prata.md', axis=AXIS, half=HALF, sides=SIDES, east=EAST, open=['W'], north=-104, houses=H, lanes=T.ledges(furnished(dressed(rows))), augusta=corner, lamps=lamps, terraces=[], bands=[], rider=[110.5, -60], church=[[138.2, -354.4], [round(ax(-354) + HALF, 2), -354.0]],
        road=dict(outline=O, drop=DROP, kerbs=[KERB_W, KERB_E], crossings=zebra, middle=1.0, ends=[8.0, -636, 150.0]), gauge=GAUGE, wire=WIRE, tracks=T_, track=TRACK, swing=[-471.0, -479.0, -487.0, -493.5], crosswires=[12, 20, 38, 57, 72, 86, 108.5, 126, 144], south=[[-540.4, -548], [-580, -594]], square=[124.0, 138.0], masts=[frame(KERB_W - .45, -409.0), [124.0, -71.0], [138.0, -71.0]], stop=frame(KERB_E + .5, -513.5), climb=CLIMB)
    p = pathlib.Path(__file__).parent / 'data/rua-da-prata.json'; s = json.dumps(D, ensure_ascii=False, separators=(',', ':')); p.write_text(s.replace('{"id"', '\n{"id"')); print(p, len(H), 'houses', len(rows), 'side-street fronts', {k: len(v) for k, v in T_.items()}, round(p.stat().st_size / 1e3, 1), 'kB')
    for a, b, c in zip(O, O[1:] + O[:1], O[2:] + O[:2]): assert (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) > -.1 * math.dist(a, b) * math.dist(b, c), (a, b, c, 'the kerb doubles back')
    for h in H:      # no kerb runs into a house
        x = min(h['x']) if h['side'] == 'E' else max(h['x'])
        for a, b in zip(O, O[1:] + O[:1]):
            if (a[0] - x) * (b[0] - x) < 0: y = a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); assert not h['y'][1] - .3 < y < h['y'][0] + .3, (h['id'], a, b, 'the kerb meets a house')
    # checks: rails stay on the road with 0.9 m beside them, no jumps, no curve tighter than the tram can take
    def inside_(p): return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(O, O[1:] + O[:1])) % 2
    for k, t in T_.items():
        for a, b in zip(t, t[1:]):
            d = math.dist(a[:2], b[:2]); turn = math.radians(abs((b[3] - a[3] + 180) % 360 - 180)); assert d < 5.6 and (turn < .01 or d / turn > 8.5), (k, a, b, 'curve radius', d / max(turn, 1e-6))
            q = math.radians(a[3]); assert all(inside_([a[0] + e * 1.24 * math.cos(q), a[1] - e * 1.24 * math.sin(q)]) for e in (-1, 1)) or a[0] < 9 or a[0] > 149 or a[1] < -634 or a[1] > -104, (k, a, 'too near the kerb')
if __name__ == '__main__': main()
