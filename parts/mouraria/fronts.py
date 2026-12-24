# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain house fronts -> data/houses.json (parts/chiado/rows.js builds them), their backs and roofs -> cache/shell.npz, what the walker bumps into -> data/solid.json. After floors.py and floors.py light:
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/mouraria/fronts.py;  check: node parts/chiado/rows.check.mjs parts/mouraria/data/houses.json
Bays, floors and shells by the rules of parts/alfama/rows.py, washing and dirt by lived() of parts/martim_moniz/houses.py. FACTS: what the photos show; numbers = docs/city/photos/martim-moniz.json."""
import sys; sys.path.insert(0, 'tools'); import guard
import json, math, pathlib, random
import numpy as np, shapely
from shapely import LineString, Point, Polygon
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'alfama')]
from outline import footprints; from simple import houses; import rows as R
from borrow import borrow
FACTS = {
    'w245163101': dict(plaster='efece2', joinery='green', upper=1, pitch=2.9, trades='xhx', wear=.45, age='damp'),      # Casa da Severa, Largo da Severa (501)
    'w245171717': dict(plaster='e6b3bd', joinery='brown', upper=1, dorm=[0, 2], roof='tile', trades='hxh', wear=.85, age='patches'),      # pink, dormers behind a parapet, corner of Rua da Amendoeira (405, 407)
    'w245171697': dict(plaster='dba0a4', tiles=[1, 'c8a23c'], joinery='green', upper=2, trades='hx', wear=.8, age='patches'),      # ochre tiles over a pink ground floor (406)
    'w244954525': dict(plaster='b9b7b0', joinery='white', wear=.9, age='soot'),      # the grey house with the washing line (407)
    'w244954513': dict(plaster='dfe2e4', tiles=[0, '6d86b8'], joinery='white', upper=4, wear=.5, age='streaks'),      # all blue tiles, foot of the long stairs (408)
    'w244954503': dict(plaster='e9e7e0', joinery='green', wear=.45, age='streaks'), 'w244954523': dict(plaster='e2dfd4', joinery='green', wear=.6, age='damp'),      # white with green doors, other side of the stairs (408)
    'w102022569': dict(plaster='e8d084', joinery='white', roof='mansard', upper=2, dorm=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], trades='xhx', wear=.45, age='streaks'),      # yellow, mansard (blue in the photo, rows.js has one colour of slate), top of the stairs (409, 448)
    'w244954509': dict(plaster='ece2c8', joinery='wine', wear=.4, age='streaks'), 'w244954506': dict(plaster='e4d6b4', joinery='brown', wear=.5),      # cream with an orange door and long balconies (409)
    'w245163072': dict(plaster='d9907a', joinery='white', wear=.5, age='streaks'), 'w245163038': dict(plaster='86cfb4', joinery='white', wear=.4, age='streaks'), 'w245163053': dict(plaster='f0efe9', joinery='brown', upper=1, wear=.3, age='fresh'),      # salmon, mint, white seen from Beco dos Tres Engenhos (500); which is which: a guess
    'w98307919': dict(plaster='d2b184', joinery='white', wear=.5, age='streaks'), 'w98307922': dict(plaster='d9dcd6', tiles=[1, '7f9f94'], joinery='white', wear=.5),      # ochre beside green tiles, Rua Joao do Outeiro (502)
    'w157075771': dict(plaster='dd9288', joinery='white', wear=.5, age='patches'), 'w245163134': dict(plaster='c9a24e', joinery='brown', wear=.8, age='damp'), 'w245163092': dict(plaster='cfa95a', joinery='green', wear=.8, age='streaks'),      # pink with a grey base (510); mustard lane walls (436)
    'w245163039': dict(plaster='e9e6dc', joinery='brown', wear=.95, age='patches', trades='xhxx'), 'w245163104': dict(plaster='e6d794', joinery='green', wear=.9, age='patches', trades='xhx'),      # worn white and yellow walls of Beco do Jasmim (403, 404)
    'r3311872': dict(plaster='ebe5d3', joinery='green', upper=1, pitch=4.4, trades='xxxhxx', wear=.45, age='damp', wash=[]),      # Coleginho: church and cloister, long plain walls
}
COLOURS = ['ebe8de', 'e8dcb8', 'e6cf8e', 'dfa58c', 'e4bcae', 'd8b27c', 'c9d3d2', 'e9e4d2', 'd2c9b4', 'dcc27a', 'c98d74', 'e7e5de', 'b9c6c2', 'e2d2a4']; TILES = ['5b7fae', '6f9a86', 'c0a34e', '8fa9bd', '9a6f5a']      # colours of the lanes in 403 to 409, 500 to 510
SPLIT, BUILT = {}, (); borrow('martim_moniz/houses.py', globals(), 'TRADES', 'lived')
def runs_of(ring, free):
    """Edges in a row that look onto a street, straight ones joined: [a, b, direction]."""
    out = []
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        d = (b - a)/np.hypot(*(b - a))
        if not free(a, b, np.array([d[1], -d[0]])): out.append(None)
        elif out and out[-1] and abs(out[-1][2][0]*d[1] - out[-1][2][1]*d[0]) < .10: out[-1][1] = b
        else: out.append([a, b, d])
    if len(out) > 1 and out[0] and out[-1] and abs(out[-1][2][0]*out[0][2][1] - out[-1][2][1]*out[0][2][0]) < .10: out[0][0] = out.pop()[0]
    return [r for r in out if r]
def quiet(f):
    """A back: no shop, small windows of two sizes, some left out, now and then a balcony door."""
    r = random.Random(f['id'] + 'back'); f.pop('dorm', 0); band = f.get('band', 4.12); f['shops'] = [[q[0], min(q[1], 1.0), 2.3, 'house' if i == len(f['shops'])//2 else 'shutter'] for i, q in enumerate(f['shops']) if i == len(f['shops'])//2 or r.random() < .35]
    if not f['floors']: return
    n = max(1, round((f['top'] - f.get('base', max(max(f['z']) - band + 2.9, (max(f['z']) + min(f['z']))/2)) - band - .6)/3.2)); step = (f['top'] - f.get('base', max(max(f['z']) - band + 2.9, (max(f['z']) + min(f['z']))/2)) - band - .75)/n; floors = []
    for i in range(n):
        some = [b for b in f['bays'] if r.random() < .8] or f['bays'][:1]; door = [b for b in some if step > 3.2 and r.random() < .15]; some = [b for b in some if b not in door]
        if some: floors.append([round(band + i*step + (.95 if step > 2.9 else .6), 2), 'sg', None, 'bars', None, some])
        if door: floors.append([round(band + i*step + .28, 2), 'fr', 'e', 'bars', None, door])
    f['floors'] = floors
def main():
    H, F, out = {k: (t, np.where(np.isin(c, (3, 4, 5)), 0, c), n) for k, (t, c, n) in houses().items()}, footprints(), [];      # the simple city has several kinds of wall by now (0, 3, 4, 5: far/houses.py KIND); the helpers know only 0
    R.FACTS, R.SPECIAL = FACTS, set(); ours = R.PLACE['houses']; names = list(F); solid = shapely.STRtree([F[k][0] for k in names]); poly = {k: shapely.geometry.polygon.orient(max(getattr(F[k][0], 'geoms', [F[k][0]]), key=lambda g: g.area).simplify(.12)) for k in ours}
    behind, rear = [], set()
    for k in ours:
        _, _, _, g, eave, floors = F[k]; walls = H[k][0][H[k][1] == 0].reshape(-1, 3)
        if eave - g < 1.7: continue      # sheds and terraces: the plain shell is enough; what stands high over a lane is sorted out below
        def free(a, b, o):
            q = [(a + (b - a)*t) for t in (.15, .5, .85)]; z = [R.ground(*(p + o*1.2)) for p in q]; paved = sum(len(R.PAVED.query(Point(*(p + o*2.)).buffer(.6), 'intersects')) > 0 for p in q)
            if any(names[j] != k for j in solid.query(Point(*(q[1] + o*1.2)), 'intersects')) or sum(v is not None for v in z) < 2: return False
            if paved > 1: return True
            look = [LineString([p + o*.3, p + o*9]) for p in q]; air = [min((l.intersection(F[names[j]][0]).distance(Point(*p)) for j in solid.query(l, 'intersects') if names[j] != k), default=9) for l, p in zip(look, q)]      # a back wall one sees from a lane over a strip of grass: 5 m of air, paving within 9 m
            if min(air) < 5 or sum(len(R.PAVED.query(LineString([p + o*.3, p + o*min(9, w)]), 'intersects')) > 0 for p, w in zip(q, air)) < 2: return False
            behind.append((k, a, b)); return True
        for j, (a, b, d) in enumerate(runs_of(np.array(poly[k].exterior.coords)[:-1], free)):
            L = float(np.hypot(*(b - a))); d = (b - a)/L; o = np.array([d[1], -d[0]])
            if L < 2.2: continue
            z = [R.ground(*(a + (b - a)*np.clip(t, .02, .98) + o*.35)) for t in np.linspace(0, 1, 9)]; good = [i for i, v in enumerate(z) if v is not None]; z = np.interp(range(9), good, [z[i] for i in good]); z[1:-1] = np.where(z[1:-1] > np.maximum(z[:-2], z[2:]) + .6, np.maximum(z[:-2], z[2:]), z[1:-1])
            for _ in range(2): z = np.convolve(np.pad(z, 1, mode='edge'), (.25, .5, .25), 'valid')      # stair treads and laser noise: rows.js puts its foot at few points only
            near = walls[np.abs((walls[:, :2] - a) @ o) < 1.]; top = float(np.percentile((near if len(near) > 3 else walls)[:, 2], 85)); hi, lo = float(z.max()), float(z.min())
            if top - hi < 1.: continue      # the street behind runs at the height of the roof
            f = dict(id=f'{k}_{j}', a=a.round(2).tolist(), b=b.round(2).tolist(), z=z.round(2).tolist(), top=round(top + .2, 2)); back = LineString([(a + b)/2 - o*.2, (a + b)/2 - o*40]).intersection(poly[k])
            if min((g_.length for g_ in getattr(back, 'geoms', [back]) if g_.distance(Point(*((a + b)/2 - o*.2))) < .1), default=0) < 7.5: f['lane'] = True      # no back wall 11 m behind the front: the shell closes the house
            base = max((hi + lo)/2, hi - 1.22)
            if f['top'] - base < 4.9:      # one storey
                base = max((hi + lo)/2, hi - .3)
                if f['top'] - base < 2.3: continue
                f |= dict(base=round(base, 2), band=round((f['top'] - base)*.86, 2), floors=[], lane=True)
            if any(w == k and math.dist(p, (np.array(f['a']) + f['b'])/2) < L/2 + .1 and math.dist(q, (np.array(f['a']) + f['b'])/2) < L/2 + .1 for w, p, q in behind): rear.add(f['id'])
            f |= FACTS.get(k, {}) | FACTS.get(f['id'], {}); out.append(f)
    for f in out:      # right-angled corners of one house
        for g in out:
            if f is g or f['id'].rsplit('_', 1)[0] != g['id'].rsplit('_', 1)[0] or math.dist(f['b'], g['a']) > .3: continue
            u, v = (np.subtract(q['b'], q['a'])/math.dist(q['a'], q['b']) for q in (f, g))
            if u[0]*v[1] - u[1]*v[0] > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
    given = {}      # one colour a house, never the neighbour's
    for f in out:
        k = f['id'].rsplit('_', 1)[0]
        if k in given or 'plaster' in f: given.setdefault(k, {a: f[a] for a in ('plaster', 'tiles', 'joinery') if a in f}); f |= given[k]; continue
        r = random.Random(k); close = {given[n]['plaster'] for n in given if poly[n].distance(poly[k]) < 9}; c = [c for c in COLOURS if c not in close]; given[k] = dict(plaster=r.choice(c), joinery=r.choice(['white', 'white', 'green', 'brown', 'wine']))
        if r.random() < .16 and F[k][4] - F[k][3] > 8: given[k]['tiles'] = [r.choice([0, 1, 1, 2]), r.choice(TILES)]
        f |= given[k]
    for f in out:
        one = f.get('floors') == []; R.fill(f)
        if one: f['floors'] = []; f['shops'] = [[s[0], min(s[1], 1.2), min(2.45, round(f['band'] - .35, 2)), s[3]] for s in f['shops']]
        if f['id'] in rear: quiet(f)
        f['z'] = [round(v - .05, 2) for v in f['z']]
    lived(out)
    for f in out:      # Casa da Severa: barred windows beside green doors instead of shutters (ORDERS.md, windows; no photo of the front). washing counts places in floors, so it moves up with the new row
        if f['id'].rsplit('_', 1)[0] != 'w245163101': continue
        low = [s[0] for s in f['shops'] if s[3] == 'shutter']; f['shops'] = [s for s in f['shops'] if s[3] != 'shutter']; f['floors'].insert(0, [1.2, 'lo', 'grid', 'bars', '', low]); f['wash'] = [[k + 1, i] for k, i in f.get('wash', [])]; f['doors'] = ['green']
    for f in out:      # a front of another house less than 11 m behind this one: no deeper than that (parts/alfama/rows.py, same rule)
        a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); hits = []
        for g in out:
            if g is f or min(math.dist(f['a'], g['b']), math.dist(f['b'], g['a'])) < .1 or math.dist(f['a'], g['a']) > L + 60: continue
            (s0, q0), (s1, q1) = [((np.array(g[c]) - a) @ d, -(np.array(g[c]) - a) @ o) for c in 'ab']
            hits += [q0 + (q1 - q0)*(y - s0)/(s1 - s0) for y in (*np.linspace(.01, .99, 25)*L, s0, s1) if 0 < y < L and abs(s1 - s0) > 1e-6 and 0 <= (y - s0)/(s1 - s0) <= 1]
        if 4 < (deep := min((q for q in hits if q > .5), default=99)) < 11.6: f['deep'] = round(deep - .6, 2)
    for f in out:      # nor out of its own house into a yard, a lane or above a lower neighbour (parts/martim_moniz/houses.py, within)
        mapped = F[f['id'].rsplit('_', 1)[0]][0].buffer(.3); a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/math.dist(a, b); i = np.array([-d[1], d[0]]); D = D0 = f.get('deep', 11)
        while D > 3 and shapely.Polygon([a, b, b + i*D, a + i*D]).difference(mapped).area > 1.5: D = max(3., D - .25)
        if D < D0: f['deep'] = round(D, 2)
    W = []; r2 = lambda *v: [round(float(q), 2) for q in v]      # free side on the left
    for k in ours: q = H[k][0][:, :, 2]; c = poly[k].exterior.coords; W += [r2(*b, *a, q.min() - 1, max(q.max(), q.min() + 3)) for a, b in zip(c, c[1:])]
    n = len(W); inside = shapely.union_all([g_.buffer(0) for g_, *_ in F.values()]).buffer(.12); shapely.prepare(inside); D = [w[:6] for w in json.loads((HERE / 'cache/walls.json').read_text()) if not inside.contains(Point((w[0] + w[2])/2, (w[1] + w[3])/2))]; at = {}      # drops of the ground; under a house nobody walks
    for w in D: at.setdefault((round(w[0], 2), round(w[1], 2)), []).append(w)
    used = set()
    for w in D:      # short edges in one line become one wall, up to 6 m (parts/martim_moniz/solid.py)
        if id(w) in used: continue
        used.add(id(w)); a, b, z0, z1 = w[:2], w[2:4], w[4], w[5]
        while math.dist(a, b) < 6:
            v = np.subtract(b, a); g = next((g for g in at.get((round(b[0], 2), round(b[1], 2)), []) if id(g) not in used and abs(v[0]*(g[3] - g[1]) - v[1]*(g[2] - g[0])) < .03*math.hypot(*v)*math.dist(g[:2], g[2:4]) and v @ np.subtract(g[2:4], g[:2]) > 0 and abs(g[5] - z1) < .4), None)
            if not g: break
            used.add(id(g)); b, z0, z1 = g[2:4], min(z0, g[4]), max(z1, g[5])
        if math.dist(a, b) > .05: W.append(r2(*b, *a, z0, z1))
    (HERE / 'data/solid.json').write_text(json.dumps(dict(walls=W, posts=[]), separators=(',', ':'))); (HERE / 'data/houses.json').write_text(json.dumps(out, separators=(',', ':')))
    spots = []      # wall lanterns on iron arms, one about every 14 m of lane (406, 407, 409, 446); same rule as parts/martim_moniz/houses.py
    for f in sorted(out, key=lambda f: f['id'] != 'w245163101_0'):      # first the one on Casa da Severa
        d = np.subtract(f['b'], f['a']); L = np.hypot(*d); d /= L; p = np.array(f['a']) + d*min(.7, L/2)
        if L > 3 and f['top'] - max(f['z']) > 5.6 and all(math.dist(p, s[1:3]) > 14 for s in spots): spots.append(['lamp', *r2(*p), round(f['z'][0] + 4.3, 2), round(math.atan2(-d[0], d[1]), 3), 1, [1, 1, 1]])
    lines, hung = [], []      # tinsel left over from the June feast and black cables from house to house across the lanes (403, 404, 406, 407, 449)
    for f in out:
        a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); r = random.Random(f['id'] + 'line')
        for t in np.arange(1.2, L - .8, 5.5):
            p = a + d*t; i = int(t/L*8); z = f['z'][i] + r.uniform(4.3, 5.4); hit = min(((LineString([p + o*.3, p + o*11]).intersection(poly[k]).distance(Point(p)), k) for k in ours if poly[k].distance(Point(p)) < 11 and LineString([p + o*.3, p + o*11]).intersects(poly[k])), default=None)
            if not hit or not 2.2 < hit[0] < 9 or z > min(f['top'], F[hit[1]][4]) - .8 or any(math.dist(p, q) < 6 for q in hung): continue
            hung.append(p); q = p + o*(hit[0] - .05) + d*r.uniform(-1.2, 1.2); kind = r.choice(['red', 'yellow', 'green', 'wire', 'wire']); lines.append([kind, *r2(*(p + o*.05), z), *r2(*q, z + r.uniform(-.3, .5)), round(hit[0]*r.uniform(.05, .11), 2)])
    (HERE / 'data/lines.json').write_text(json.dumps(lines)); print(len(lines), 'lines over the lanes:', {k: sum(l[0] == k for l in lines) for k in ('red', 'yellow', 'green', 'wire')})
    (HERE / 'data/spots.json').write_text(json.dumps(dict(spots=spots, posts=[]))); print(len(spots), 'lanterns'); R.shell(H, None, out); print(len([f for f in out if f['id'] in rear]), 'of them backs seen from a lane;', len(out), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in out}), 'of', len(ours), 'houses;', n, 'house walls,', len(W) - n, 'drops;', len({f['plaster'] for f in out}), 'colours,', sum('tiles' in f for f in out), 'tiled,', sum(bool(f.get('wash')) for f in out), 'with washing')
if __name__ == '__main__': main()
