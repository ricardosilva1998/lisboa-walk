# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fronts of the plain houses -> data/houses.json (parts/chiado/rows.js builds them in the page), cache/shell.npz (their backs and roofs) and data/solid.json (walls).   ./run.sh rows.py [--list]
Pattern: parts/alfama/rows.py. An outline edge becomes a front when paved ground of ours lies before it."""
import json, math, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from study import HERE
from simple import houses
from floors import height
import marks
from study import at, scan
TOP = scan('top')
from floors import STAIRS
O = json.loads((HERE / 'data/osm.json').read_text()); PLACE = json.loads((HERE / 'data/outline.json').read_text()); F = np.load(HERE / 'cache/floors.npz'); OUT = Polygon(PLACE['outline'])
OWN = {'w98618250', 'w469378483', 'w1101604733', 'w97780022', 'w96595183', 'w96758892', 'w481570880', 'w702182575', 'w702182589', 'w383232814'}; SKIP = {'w1101604732'}      # modelled in marks.py; the museum's glass link
PAVE = shapely.STRtree([Polygon(t[:, :2]) for t, m in zip(F['T'].astype(float), F['M']) if m not in ('yard', 'kerb', 'water', 'lawn')])
BAR = dict(plaster='ebe8df', joinery='white', wear=.3, pitch=4.2, trades='xhxxx', age='streaks')      # the long white barracks (photo 39)
FACTS = {'5169': dict(plaster='d9bd85', joinery='white', wear=.45), '0205': dict(plaster='d6d3c6', tiles=[1, '8c9a92'], joinery='white', wear=.5, age='streaks'), '8484': dict(plaster='d8d2bd', tiles=[1, '9a9c78'], joinery='white', wear=.55, age='damp', pitch=3.0), '8483': dict(plaster='ddd5c2'), '0196': dict(plaster='e6e2d8', joinery='green'), '1112': dict(plaster='e3cfa4', joinery='white', wear=.4), '5230': dict(plaster='eceae4', joinery='white', wear=.12, age='fresh', pitch=3.3),
    '2262': dict(plaster='b4c6d8', joinery='white', wear=.2, age='fresh', pitch=3.0), '1180': dict(plaster='b9c9d6', tiles=[1, '5f7fae'], joinery='white', wear=.25, pitch=2.9), '1172': dict(plaster='ece8dc', joinery='white', wear=.3, pitch=2.9), '1211': dict(plaster='d9a07e', joinery='white', wear=.45), '1214': dict(plaster='e8dfc4', joinery='green', wear=.4), '1210': dict(plaster='e7e4db', tiles=[1, '86977c'], joinery='green', wear=.35),      # photos 199 201 185
    '0214': dict(plaster='ead9a0', joinery='white', wear=.35), '0218': dict(plaster='b5483c', joinery='white', wear=.4, age='patches'), '3508': dict(plaster='ebe8df', joinery='green', wear=.4), '3510': dict(plaster='d79f88', joinery='green', wear=.5), '3511': dict(plaster='e6e2d6', joinery='white', wear=.45), '0180': dict(plaster='ebd48c', joinery='white', wear=.35), '1188': dict(plaster='e9e6de', joinery='white', wear=.3),      # round the fountain square, photos 158 166 180: white, red, pink, yellow
    **{k: BAR for k in ('8908', '8884', '8907', '8885', '8878', '8918', '8913')}, '8910': dict(plaster='e4d6b4', joinery='white', wear=.4), '8911': dict(plaster='e9e6de', joinery='white', wear=.3), '8900': dict(plaster='dcb999', joinery='white', wear=.45), '8919': dict(plaster='e6e2d6', wear=.4), '8869': dict(plaster='cfd6d2', joinery='green', wear=.4)}
STEP_FREE = 5.0      # no front lower than this
def outlines():
    out = {f"w{w['id']}": Polygon(w['p']).buffer(0) for w in O['ways'] if 'building' in w['tags'] and len(w['p']) > 3 and w['p'][0] == w['p'][-1]}
    for w in O['areas']:
        if 'building' in w['tags']: out[w['id'] if str(w['id'])[0] == 'r' else f"r{w['id']}"] = max((Polygon(r).buffer(0) for r in w['p']), key=lambda q: q.area)
    return out
YARD = {'w96758885', 'w96758878', 'w96758918'}      # white barracks: the strip before their river side counts as street (photos 39, 67)
def ground(x, y, yard=False):
    for r in (0, .4, .9, 1.6, 2.5):
        z = [h[0] for a in ([0] if not r else np.arange(8)*math.pi/4) if (h := height(x + r*math.cos(a), y + r*math.sin(a))) and (yard or h[1] != 'yard')]
        if z: return float(np.median(z))
def mix(f):
    """Upper floors that differ: C balcony along the front, E one each, R L S windows of 2.1, 1.8, 1.75 m (as in Alfama)."""
    z, band = f['z'], 4.12; base = f.get('base', max((max(z) + min(z))/2, max(z) - band + 2.9)); room = f['top'] - base - band; n = max(1, round((room - .6)/3.3)) if room > 2.2 else 0; step = (room - .75)/max(n, 1); r = np.random.default_rng(sum(map(ord, f['id']))*131 + 7); style = str(r.choice(['bars', 'lace'])); out = []
    for k in range(n):
        q = str(r.choice(list('CEER' if k == 0 else 'ERLL' if k < n - 1 else 'LLS'))); q = 'L' if step < 3.25 and q in 'CE' or step < 3 and q == 'R' else q; z0 = band + k*step
        out.append([round(z0 + .28, 2), 'fr', q.lower(), style] if q in 'CE' else [round(z0 + (.85 if step > 2.9 else .6), 2), {'R': 're', 'L': 'lo' if step > 2.75 else 'sg', 'S': 'sg'}[q], None, style])
    return out
def fill(f):
    L = math.dist(f['a'], f['b']); r = np.random.default_rng(sum(map(ord, f['id']))*31); n = max(1, round(L/f.pop('pitch', 3.1))); bays = [round((i + .5)*L/n, 2) for i in range(n)]; KIND = dict(x='shutter', h='house', c='cafe', a='display', s='souvenir', e='empty')
    tr = f.pop('trades', None) or ''.join(r.choice(list('xhxcahxe'), n)); tr = tr if n < 2 or 'h' in tr[:n] else 'h' + tr[1:]; w = min(2.0, L/n - .85); f['bays'] = bays; f.setdefault('ground', 'plaster'); f.setdefault('head', 'straight')
    f['shops'] = [[b, round(min(w, 1.25 if tr[i % len(tr)] in 'hx' else 9), 2), 2.75, KIND[tr[i % len(tr)]]] for i, b in enumerate(bays)]; f['floors'] = mix(f)
    if not f['floors']: f['ac'] = 0      # the house tool hangs air conditioners below upper windows
    return f
def lining():
    """Inner side of the stone rings of the arch, 5 cm before the wall to 5 cm behind it: without it one sees past the vault."""
    T = []; P_ = STAIRS.P
    for p in P_.PASS.values():
        for t, s in ((0, 1), (1, -1)):
            a, b = P_.section(p, t); w = np.hypot(*(b - a)); u = (b - a)/w; o = np.array([u[1], -u[0], 0])*s*.05; z = P_.height(p, t); r = [np.array([*(a + u*k), z + h]) for k, h in [(0, -.6), *P_.arch(w, p['spring']), (w, -.6)]]
            for q, e in zip(r, r[1:]): T += [[q - o, q + o, e + o], [q - o, e + o, e - o], [q - o, e + o, q + o], [q - o, e - o, e + o]]
    return np.array(T), np.full((len(T), 3), (.42, .39, .34))
def main(show=False):
    H, P, out, low = houses(), outlines(), [], []; solid = shapely.STRtree(list(P.values())); names = list(P); T, C, W = [], [], []
    for k in PLACE['houses']:
        if k in OWN: continue
        tri, kind, _ = H[k]; p = P.get(k); fr = []
        if p is None: print('no outline on the map:', k)
        elif k not in SKIP:
            ring = shapely.geometry.polygon.orient(p.simplify(.12)).exterior.coords[:-1]; w = tri[kind == 0].reshape(-1, 3); n = len(ring); runs = []
            for i in range(n):
                a, b = np.array(ring[i]), np.array(ring[(i + 1) % n]); L = np.hypot(*(b - a)); d = (b - a)/L; o = np.array([d[1], -d[0]]); mid = Point(*((a + b)/2 + o*1.2)); paved = sum(len(PAVE.query(Point(*(a + (b - a)*t + o*1.8)).buffer(.7), 'intersects')) > 0 for t in (.15, .5, .85)); river = k in YARD and o[1] < -.9
                if paved < 2 and not river or any(names[j] != k for j in solid.query(mid, 'intersects')): runs.append(None); continue
                if runs and runs[-1] and abs(np.cross([*runs[-1][2], 0], [*d, 0])[2]) < .10: runs[-1][1] = b; continue
                runs.append([a, b, d])
            if len(runs) > 1 and runs[0] and runs[-1] and abs(np.cross([*runs[-1][2], 0], [*runs[0][2], 0])[2]) < .10: runs[0][0] = runs.pop()[0]
            for j, (a, b, _) in enumerate([r for r in runs if r]):
                L = float(np.hypot(*(b - a))); d = (b - a)/L; o = np.array([d[1], -d[0]])
                if L < 2.2: continue
                z = [ground(*(a + (b - a)*np.clip(t, .02, .98) + o*.5), k in YARD) for t in np.linspace(0, 1, 9)]; good = [i for i, v in enumerate(z) if v is not None]
                if len(good) < 3: continue
                z = np.interp(range(9), good, [z[i] for i in good]); near = w[np.abs((w[:, :2] - a) @ o) < 1.]; near = near if len(near) > 3 else w if len(w) else tri.reshape(-1, 3); top = float(np.percentile(near[:, 2], 85)); roof = np.percentile([float(at(TOP, *(a + d*q - o))) for q in np.arange(.5, L - .4, .5)], 90) + .6; top = min(top, float(roof)) if roof > z.max() + STEP_FREE else top; back = shapely.intersection(LineString([(a + b)/2 - o*.2, (a + b)/2 - o*40]), p); depth = min((g.length for g in getattr(back, 'geoms', [back]) if g.distance(Point(*((a + b)/2 - o*.2))) < .1), default=0)
                if top < z.max() + STEP_FREE: low.append((k, round(top - z.max(), 1))); continue      # a shed or yard wall: the plain shell shows it
                fr.append({**dict(id=f'{k}_{j}', a=[round(float(v), 2) for v in a], b=[round(float(v), 2) for v in b], z=[round(float(v), 2) for v in z], top=round(top, 2), depth=round(depth, 1)), **FACTS.get(k[-4:], {})})
            for f in fr:
                for g in fr:
                    if f is not g and math.dist(f['b'], g['a']) < .4:
                        u, v = (np.array(q['b']) - q['a'] for q in (f, g)); c = (u[0]*v[1] - u[1]*v[0])/np.hypot(*u)/np.hypot(*v)
                        if c > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
            for f in fr:
                if (dp := f.pop('depth')) < 7.5: f['lane'] = True
                elif dp < 11.6: f['deep'] = round(dp - .3, 2)
                if show: print(f['id'], round(math.dist(f['a'], f['b']), 1), 'z', f['z'][0], f['z'][-1], 'top', f['top'], 'deep', dp)
                out.append(fill(dict(f)))
            z0, z1 = tri[..., 2].min(), tri[..., 2].max(); marks.stop(p.exterior.coords, float(z0) - 1, float(z1))
        keep = np.ones(len(tri), bool)      # the simple city's walls and roofs close backs and roofs, 0.9 m lower behind a front
        for f in fr: a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); q = (tri[:, :, :2] - a) @ o; s = (tri[:, :, :2] - a) @ d; keep &= ~((np.abs(q) < .7).all(1) & (kind == 0) & (s.mean(1) > -.5) & (s.mean(1) < L + .5))
        t = tri.copy(); t[:, :, 2] -= .9 if fr else 0; c = FACTS.get(k[-4:], {}).get('plaster', 'ddd5c2'); wall = [(int(c[i:i + 2], 16)/255)**2.2*.9 for i in (0, 2, 4)]; T.append(t[keep]); C.append(np.where((kind == 1)[:, None], (.33, .125, .07), np.where((kind == 2)[:, None], (.38, .36, .33), wall))[keep])
    S = np.concatenate(T).astype(float); covered = []      # no wall of the shell may stand in a front
    for f in out:
        a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); m = S.mean(1); q = (S[:, :, :2] - a) @ o; e = (m[:, :2] - a) @ d; n = np.cross(S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]); area = np.linalg.norm(n, axis=1)/2; hit = (np.abs(q) < .5).all(1) & (e > 0) & (e < L) & (np.abs(n[:, 2]) < .3*2*area)
        if hit.any(): S[hit, :, :2] -= o*.6; covered.append((f['id'], round(float(area[hit].sum()))))      # a neighbour that overlaps on the map: its wall steps back behind the front
    print('walls moved behind a front (m2):', covered)
    STAIRS.front(out); arch = next(f for f in out if 'open' in f); arch['shops'] = [[*s[:3], 'display' if s[3] == 'cafe' else s[3], *s[4:]] for s in arch['shops']];      # a cafe's menu board would hang over the arch
    V, VC = STAIRS.P.vaults({f['id']: f.get('plaster', 'ddd5c2') for f in out}); wall = np.abs(VC - np.array([(int(arch['plaster'][i:i + 2], 16)/255)**2.2*.9 for i in (0, 2, 4)])).max(1) < 1e-6; arch['open'][2] = round(float(V[wall][..., 2].max()) - .02, 2)      # the opening ends where the wall piece over the arch ends
    S, C = STAIRS.P.pierce(S, np.concatenate(C).astype(float)); T_, C_ = lining(); S, C = np.concatenate([S, V, T_]), np.concatenate([C, VC, C_])
    np.savez_compressed(HERE / 'cache/shell.npz', T=S.astype('f4'), C=C.astype('f4')); (HERE / 'data/houses.json').write_text(json.dumps(out, separators=(',', ':'))); (HERE / 'data/rowwalls.json').write_text(json.dumps(STAIRS.P.walls(marks.WALLS))); print(len(out), 'fronts of', len({f['id'].rsplit('_', 1)[0] for f in out}), 'houses; low walls left to the shell:', low, 'shell triangles', sum(map(len, T)))
if __name__ == '__main__': main('--list' in sys.argv)
