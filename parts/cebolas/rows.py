# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fronts of our plain houses -> data/houses.json (built by parts/chiado/rows.js), cache/shell.npz (backs, side walls and roofs behind them), data/solid_houses.json (walls to bump into).   $U parts/cebolas/rows.py [--list]
Every edge of a house outline that looks onto our streets, with the ground at its foot from floors.py and the eave from the laser (simple city). FACTS: what the photos show (numbers = photos.py). Bays and doors are dealt out as Alfama's are (its rows.py: fill, mix)."""
import importlib.util, json, math, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from study import HERE, ROOT
from simple import houses
import passages
_s = importlib.util.spec_from_file_location('alfama_rows', ROOT / 'parts/alfama/rows.py'); A = importlib.util.module_from_spec(_s); _s.loader.exec_module(A)      # reads our floors and outline: study.py here comes first on the path
PLACE = A.PLACE; HAND = {}
exec((HERE / 'facts.py').read_text()) if (HERE / 'facts.py').exists() else None      # SPECIAL (own models), FACTS, SPLIT
SPECIAL = globals().get('SPECIAL', {'w96628628', 'r1388356'}); FACTS = globals().get('FACTS', {}); SPLIT = globals().get('SPLIT', {})
A.KIND.update(k='cakes', l='clothes', g='gold'); OUT = Polygon(PLACE['outline'])
def dress(f):      # awnings and boards; the ministry has no empty shops
    n, cloth = AWNINGS.get(f['id'], ('', ''))
    for i, e in enumerate(f['shops']):
        if e[3] == 'empty': e[3] = 'house' if i % 2 else 'shutter'; e[1] = min(e[1], 1.25)
        if str(i) in n: e += [None, 'awning', 1.3, cloth]
        elif i in BOARDS.get(f['id'], {}): e += [BOARDS[f['id']][i], 'board', 0, ('27402f', '3a211c', '1f2a3c')[i % 3]]
    return f
def cutfront(f, cuts):
    """One front as several houses: cuts = [(from, to, id end, facts)] as parts of its length."""
    a, b = np.array(f['a']), np.array(f['b']); at = lambda t0, t1: [round(float(v), 2) for v in np.interp(np.linspace(t0, t1, 9), np.linspace(0, 1, 9), f['z'])]; p = lambda t: [round(float(v), 2) for v in a + (b - a)*t]
    return [{**f, 'id': f['id'] + e, 'a': p(t0), 'b': p(t1), 'z': at(t0, t1), **facts} for t0, t1, e, facts in cuts]
def shallow(f):
    """Shop rooms are 7 m deep: where that comes out at the back of the building or into a passage, the shop gets a shallow window."""
    import floors
    inside = floors.BUILT.buffer(.05).difference(shapely.union_all([Polygon(p['c']) for p in passages.PASS.values()])); a, b = np.array(f['a'], float), np.array(f['b'], float); d = (b - a)/np.hypot(*(b - a)); n = np.array([d[1], -d[0]]); n = n if inside.contains(Point(*((a + b)/2 + n*.4))) else -n
    for s in f.get('shops', []):
        if s[3] in ('house', 'shutter', 'display'): continue
        c, w = a + d*s[0], 1.6; room = Polygon([c - d*w + n*.15, c + d*w + n*.15, c + d*w + n*7, c - d*w + n*7])
        if room.difference(inside).area > .3: print('shallow window:', f['id'], s[0], s[3]); s[3] = 'display'
def main(show=False):
    H, P, out = houses(), A.outlines(), []; solid = shapely.STRtree([p for p, _ in P.values()]); names = list(P)
    for k in PLACE['houses']:
        if k in SPECIAL or k not in P: k in SPECIAL or print('no outline on the map:', k); continue
        p, tags = P[k]; ring = shapely.geometry.polygon.orient(p.simplify(.12)).exterior.coords[:-1]; tri, kind, _ = H[k]; w = tri[kind == 0].reshape(-1, 3); w = w if len(w) else tri.reshape(-1, 3); n = len(ring); runs = []
        for i in range(n):
            a, b = np.array(ring[i]), np.array(ring[(i + 1) % n]); L = np.hypot(*(b - a)); d = (b - a)/L; o = np.array([d[1], -d[0]]); ok = 0
            for t in (.15, .5, .85):
                q = Point(*(a + (b - a)*t + o*2.)); ok += OUT.contains(q) and len(A.PAVED.query(q.buffer(.6), 'intersects')) > 0 and not any(names[j] != k for j in solid.query(Point(*(a + (b - a)*t + o*1.2)), 'intersects'))
            if ok < 2: runs.append(None); continue
            if runs and runs[-1] and abs(np.cross([*runs[-1][2], 0], [*d, 0])[2]) < .10: runs[-1][1] = b; continue
            runs.append([a, b, d])
        if len(runs) > 1 and runs[0] and runs[-1] and abs(np.cross([*runs[-1][2], 0], [*runs[0][2], 0])[2]) < .10: runs[0][0] = runs.pop()[0]
        fr = []
        for j, (a, b, d) in enumerate([r for r in runs if r]):
            a, b = (np.array(q, float) for q in ENDS.get(f'{k}_{j}', (a, b))); L = float(np.hypot(*(b - a))); d = (b - a)/L; o = np.array([d[1], -d[0]])
            if L < 2.2: continue
            z = [A.ground(*(a + (b - a)*np.clip(t, .03, .97) + o*.5)) for t in np.linspace(0, 1, 9)]; good = [i for i, v in enumerate(z) if v is not None]
            if len(good) < 2: continue
            z = np.interp(range(9), good, [z[i] for i in good]); near = w[np.abs((w[:, :2] - a) @ o) < 1.]; near = near if len(near) > 3 else w; back = shapely.intersection(LineString([(a + b)/2 - o*.2, (a + b)/2 - o*40]), p); depth = min((g.length for g in getattr(back, 'geoms', [back]) if g.distance(Point(*((a + b)/2 - o*.2))) < .1), default=0)
            fr.append({**dict(id=f'{k}_{j}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(float(v), 2) for v in z], top=round(float(np.percentile(near[:, 2], 85)), 2), depth=round(depth, 1)), **FACTS.get(k, {}), **FACTS.get(f'{k}_{j}', {})})
        fr = [g for f in fr if not f.get('skip') for g in (cutfront(f, SPLIT[f['id']]) if f['id'] in SPLIT else [f])]
        for f in fr:
            for g in fr:
                if f is not g and np.hypot(*(np.array(f['b']) - g['a'])) < .4:
                    u, v = (np.array(q['b']) - q['a'] for q in (f, g)); c = (u[0]*v[1] - u[1]*v[0])/np.hypot(*u)/np.hypot(*v)
                    if c > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
        zs = [v for f in fr for v in f['z']]
        for f in fr:
            if max(zs) - min(zs) < 2.4: f.setdefault('base', round(max((max(zs) + min(zs))/2, max(zs) - 1.22), 2))
            f['top'] = max(f['top'], round(max(f['z']) + 3.6, 2))
            if f['depth'] < 7.5: f['lane'] = True
            if show: print(f['id'], round(math.dist(f['a'], f['b']), 1), f['a'], f['b'], 'z', f['z'][0], f['z'][-1], 'top', f['top'], 'high', round(f['top'] - max(f['z']), 1), 'deep', f['depth'], tags.get('building:levels', ''), tags.get('name', ''))
            out.append(dress(A.fill({**{q: v for q, v in f.items() if q not in ('depth', 'skip')}, **({'trades': TRADES[f['id']]} if f['id'] in TRADES else {})})))
    for q in passages.PASS.values():
        if 'front' in q:
            for f in out:
                if f['id'] == q['front'][0]: _, u0, u1 = q['front']; f['open'] = [u0, u1, round(q['z'][0] + q['spring'] + .95, 2)]; f['shops'] = [e for e in f['shops'] if not u0 - .8 < e[0] < u1 + .8]; beside = [g for g in out if math.dist(g['b'], f['a']) < .5]; [g['shops'][-1].__setitem__(3, 'shutter') for g in beside if g['shops']]      # no shop room behind the passage's wall
    W = []
    for k in PLACE['houses']:
        if k in P and True: q = H[k][0].reshape(-1, 3); r = shapely.geometry.polygon.orient(P[k][0].simplify(.12)).exterior.coords; W += [[*(round(v, 2) for v in (*b, *a)), round(float(q[:, 2].min()) - 1, 1), round(float(q[:, 2].max()), 1)] for a, b in zip(r, r[1:]) if not (k == 'r1388352' and a[0] < 169.4 and max(a[1], b[1]) > -656.9 and min(a[1], b[1]) > -657)]
    W.append([159.7, -653.77, 169.27, -656.59, -8., 10.])      # the ministry's front as far as comercio's house
    (HERE / 'data/solid_houses.json').write_text(json.dumps(passages.walls(W))); S = [k for k in PLACE['houses'] if k not in SPECIAL]; T, C = [], []
    for k in S:      # backs and roofs: the simple city's own, a little lower than ours, without the fronts
        t, kind, _ = H[k]; mine = [(np.array(f['a']), np.array(f['b'])) for f in out if f['id'].startswith(k + '_')]; keep = np.ones(len(t), bool)
        for a, b in mine: L = np.hypot(*(b - a)); d = (b - a)/L; o = np.array([d[1], -d[0]]); q, s = (t[:, :, :2] - a) @ o, (t[:, :, :2] - a) @ d; keep &= ~((np.abs(q) < .7).all(1) & (kind == 0) & (s.mean(1) > -.5) & (s.mean(1) < L + .5))
        if k == 'r1388352': m = t.mean(1); keep &= ~((m[:, 0] < 169.4) & (m[:, 1] > -656.9))      # a stub of 2 m before its own front
        t = t.copy(); t[:, :, 2] -= .9 if mine else 0; c = FACTS.get(k, {}).get('plaster', 'ddd5c2'); c = [(int(c[i:i + 2], 16)/255)**2.2*.9 for i in (0, 2, 4)]; T.append(t[keep]); C.append(np.where((kind == 1)[:, None], (.33, .125, .07), np.where((kind == 2)[:, None], (.38, .36, .33), c))[keep])
    def put(q, c): q = np.array(q, float); T.append(np.stack([q[[0, i, i + 1]] for i in range(1, len(q) - 1)])); C.append(np.tile(c, (len(q) - 2, 1)))
    put([(159.7, -655, 9.3), (159.7, -785, 9.3), (166.4, -785, 9.3), (168.5, -657, 9.3)], (.33, .125, .07))      # roof of the ministry over the piece between comercio's house and ours
    slate, by = (.045, .048, .053), {f['id']: f for f in out}; one, two = by['w96628611_0'], by['w96628666_0']      # attic of the yellow house: the shared piece leaves a slit where two fronts meet at an angle, and its ends face inwards
    def at(f, y, o, z): a, b = np.array(f['a']), np.array(f['b']); d = (b - a)/np.hypot(*(b - a)); return [*(a + d*(y if y >= 0 else math.dist(a, b)) + np.array([d[1], -d[0]])*o), f['top'] + z]
    put([at(one, -1, -.34, 0), at(two, 0, -.34, 0), at(two, 0, -.69, 2.5), at(one, -1, -.69, 2.5)], slate); put([at(one, -1, -.5, 2.4), at(two, 0, -.5, 2.4), at(two, 0, -.5, 2.6), at(one, -1, -.5, 2.6)], (.5, .5, .47)); put([at(one, -1, -.5, 2.6), at(two, 0, -.5, 2.6), at(two, 0, -6, 2.9), at(one, -1, -6, 2.9)], (.08, .08, .08))
    side = [(0, -1.), (0, 0), (-.35, 0), (-.7, 2.5), (-6, 2.9), (-11, 2.5), (-11, -1.)]; wall_ = [(int(one['plaster'][i:i + 2], 16)/255)**2.2*.9 for i in (0, 2, 4)]; put([at(one, 0, *q) for q in side], wall_); put([at(two, -1, *q) for q in side][::-1], wall_)
    for f in out:      # self-check: no flat wall may be left over a front
        a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); t = np.concatenate(T); q, s = (t[:, :, :2] - a) @ o, (t[:, :, :2] - a) @ d; left = (np.abs(q) < .5).all(1) & (s.min(1) < L*.4) & (s.max(1) > L*.6) & (np.ptp(t[:, :, 2], 1) > 2.5); assert not left.any(), (f['id'], 'flat wall left over the front')
    T, C = passages.pierce(np.concatenate(T).astype(float), np.concatenate(C).astype(float)); ways = [Polygon(q['c']).buffer(-.12) for q in passages.PASS.values()]; g = [shapely.MultiPoint(t[:, :2]).convex_hull for t in T]; keep = np.array([not (q.length < .4 and q.area < 1e-3 and any(q.intersects(w) for w in ways)) for q in g]); T, C = T[keep], C[keep]      # jogs of the outline a hand wide would stand in the passage like a post
    [shallow(f) for f in out]
    V, VC = passages.vaults({f['id']: f.get('plaster', 'ddd5c2') for f in out}); T, C = np.concatenate([T, V]), np.concatenate([C, VC]); np.savez_compressed(HERE / 'cache/shell.npz', T=T.astype('f4'), C=C.astype('f4')); (HERE / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); return out
if __name__ == '__main__': o = main('--list' in sys.argv); print(len(o), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in o}), 'houses')
