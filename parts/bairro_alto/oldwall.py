# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Walls of courts, gardens and one-storey houses on a street: until 27 December white boxes. Dull old plaster (material bairro_oldwall, the dirt comes from parts/walls in near.js), a foot of stone, a coping, and a wooden gate where the wall is long and high enough. build.py calls walls() -> {name: (triangles, colour a triangle)}."""
import json, math, pathlib
import numpy as np, shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE = pathlib.Path(__file__).resolve().parent
PAINT = [(.56, .50, .39), (.60, .56, .48), (.50, .47, .41), (.58, .45, .36), (.61, .53, .36), (.52, .52, .49)]      # linear: cream, pale grey, grey, faded pink, ochre, cement. None of them white
STONE, WOOD = (.74, .70, .62), [(.030, .055, .040), (.075, .045, .028), (.045, .05, .055)]
def ours(d):
    """Which triangles of cache/ground.npz become old walls: the street side of courts and the parapets of stairs (floors.py calls them coping and parapet); of the walls between a yard and its surroundings those over a metre high with a street at their foot."""
    names, K = d['names'][d['N']], d['mats'][d['M']]; T = d['V'][d['F']].astype(float); hit = np.isin(names, ('coping side', 'parapet side')) & (K == 'rubble'); i = np.flatnonzero(np.isin(names, ('yard side', 'court side', 'bank side')) & (K == 'rubble'))[::2]
    assert np.allclose(T[i, 0], T[i + 1, 0]) and np.allclose(T[i, 2], T[i + 1, 1]), 'floors.py no longer writes a wall as pairs'
    a, b, c = T[i, 0], T[i, 1], T[i, 2]; l = np.linalg.norm((b - a)[:, :2], axis=1); high = (c[:, 2] - b[:, 2] + T[i + 1, 2, 2] - a[:, 2]) / 2; q = (l > .02) & (high > 1); i, a, b, l = i[q], a[q], b[q], l[q]; m = (a + b) / 2; m[:, 0] += (b - a)[:, 1] / l * .3; m[:, 1] -= (b - a)[:, 0] / l * .3
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); S = T[(n[:, 2] > 1e-6) & np.isin(K, ('calcada', 'sett', 'asphalt', 'kerb', 'tread'))]; p, t = shapely.STRtree(shapely.polygons(S[:, :, :2])).query(shapely.points(m[:, :2]), 'within'); good = np.unique(p[np.abs(S[t][:, :, 2].mean(1) - m[p, 2]) < .5]); hit[i[good]] = hit[i[good] + 1] = True
    return hit
def courts():      # ends, ground and top of every piece, left to right seen from outside
    d = np.load(HERE / 'cache/ground.npz'); T = d['V'][d['F'][ours(d)]].astype(float); return [(p[0], p[1], q[2], p[2]) for p, q in zip(T[::2], T[1::2])]      # foot left, foot right, top left, top right
def low():
    """Street sides under 3.5 m, which houses.py leaves out: too low for a front with a door and windows."""
    built = {f['id'] for f in json.loads((HERE / 'data/houses.json').read_text())}; out = []
    for f in json.loads((HERE / 'data/fronts.json').read_text()):
        top = f['eave'][3] + .2; a, b = np.array(f['a'], float), np.array(f['b'], float)
        if f['id'] in built or not 0 < top - max(f['z']) < 3.5: continue
        u = (b - a) / np.linalg.norm(b - a); o = np.array([u[1], -u[0]]) * .06; p = [(*(a + (b - a) * t / 8 + o), z) for t, z in enumerate(f['z'])]; out += [(np.array([*q[:2], q[2] - .3]), np.array([*r[:2], r[2] - .3]), np.array([*q[:2], top]), np.array([*r[:2], top])) for q, r in zip(p, p[1:])]
    return out
def pieces():
    """All pieces with their joints closed. floors.py rounds to a centimetre and leaves splinters, so ends stood up to 5 cm apart and the sky showed through (27 December): such ends become one point. A wider gap, up to 40 cm, between the end of one piece and the start of the next gets a piece of its own."""
    Q = [[np.array(p, float) for p in q] for q in courts() + low()]; E = np.array([q[k] for q in Q for k in (0, 1)]); top = np.array([q[k][2] for q in Q for k in (2, 3)]); i, j = shapely.STRtree(shapely.points(E[:, :2])).query(shapely.points(E[:, :2]), 'dwithin', distance=.05); beside = np.minimum(top[i], top[j]) - np.maximum(E[i, 2], E[j, 2]) > .3; g = connected_components(coo_matrix((beside, (i, j)), (len(E),) * 2), False)[1]; at = np.array([np.bincount(g, E[:, k]) / np.bincount(g) for k in (0, 1)]).T
    for n, q in enumerate(Q):
        for k in (0, 1): q[k][:2] = q[k + 2][:2] = at[g[2 * n + k]]
    Q = [q for q in Q if np.linalg.norm((q[1] - q[0])[:2]) > 1e-6]; starts, ends = np.array([q[0] for q in Q]), np.array([q[1] for q in Q]); many = lambda p: np.linalg.norm(np.concatenate([starts, ends])[:, :2] - p[:2], axis=1) < 1e-6; more = []
    for n, q in enumerate(Q):
        if many(q[1]).sum() > 1: continue
        d = np.linalg.norm(starts[:, :2] - q[1][:2], axis=1); d[n] = 9
        for m in np.argsort(d)[:4]:
            if d[m] < .4 and many(starts[m]).sum() == 1 and min(q[3][2], Q[m][2][2]) - max(q[1][2], starts[m][2]) > .3: more.append([q[1], Q[m][0], q[3], Q[m][2]]); break
    return Q + more
def runs(Q):
    """Pieces that go on from each other without a corner of more than 25 degrees."""
    key = lambda p: (round(p[0], 1), round(p[1], 1)); way = lambda q: (q[1] - q[0])[:2] / max(1e-9, np.linalg.norm((q[1] - q[0])[:2])); start = {}; [start.setdefault(key(q[0]), []).append(i) for i, q in enumerate(Q)]; after = {}
    for i, q in enumerate(Q):
        n = [j for j in start.get(key(q[1]), []) if j != i and way(q) @ way(Q[j]) > .9 and j not in after.values()]
        if n: after[i] = max(n, key=lambda j: way(q) @ way(Q[j]))
    first, seen = [i for i in range(len(Q)) if i not in after.values()], set()
    for i in first + list(range(len(Q))):
        r = []
        while i is not None and i not in seen: seen.add(i); r.append(Q[i]); i = after.get(i)
        if r: yield r
def walls():
    out = dict(wall=([], []), stone=([], []), wood=([], []))
    def quad(kind, p, c, look):      # look: the side it is seen from
        p = [np.array(q, float) for q in p]; n = np.cross(p[1] - p[0], p[2] - p[0]) + np.cross(p[2] - p[0], p[3] - p[0]); p = p if n @ np.array(look, float) > 0 else p[::-1]
        for t in ((0, 1, 2), (0, 2, 3)): out[kind][0].append([p[i] for i in t]); out[kind][1].append(c)
    def box(kind, a, b, z0, z1, o, c, deep=0., top=True, ends=True):      # a strip along a piece of wall, o metres before it; z0, z1: at a and at b
        d = (b - a)[:2] / np.linalg.norm((b - a)[:2]); n = np.array([d[1], -d[0]]); at = lambda q, x, z: (*(q[:2] + n * x), z)
        quad(kind, [at(a, o, z0[0]), at(b, o, z0[1]), at(b, o, z1[1]), at(a, o, z1[0])], c, (*n, 0))
        if top: quad(kind, [at(a, o, z1[0]), at(b, o, z1[1]), at(b, -deep, z1[1]), at(a, -deep, z1[0])], c, (0, 0, 1))
        if deep: quad(kind, [at(a, o, z0[0]), at(b, o, z0[1]), at(b, 0, z0[1]), at(a, 0, z0[0])], c, (0, 0, -1))
        if ends:
            for q, k, s in ((a, 0, -1), (b, 1, 1)): quad(kind, [at(q, 0, z0[k]), at(q, o, z0[k]), at(q, o, z1[k]), at(q, 0, z1[k])], c, (*(d * s), 0))
    metres = gates = 0
    for r in runs(pieces()):
        L = np.array([np.linalg.norm((q[1] - q[0])[:2]) for q in r]); r_ = np.random.default_rng(int(abs(r[0][0][0]) * 97 + abs(r[0][0][1]) * 31)); paint = tuple(np.array(PAINT[r_.integers(len(PAINT))]) * r_.uniform(.9, 1.08)); high = np.array([(q[2][2] + q[3][2] - q[0][2] - q[1][2]) / 2 for q in r]); stone = tuple(np.array(STONE) * r_.uniform(.85, 1.1)); foot = r_.uniform(.38, .62)
        for q, h in zip(r, high):
            a, b, c, d = q; quad('wall', [a, b, d, c], paint, (b[1] - a[1], a[0] - b[0], 0)); metres += np.linalg.norm((b - a)[:2])
            if h > 1.1: box('stone', a, b, (a[2] - .1, b[2] - .1), (a[2] + min(foot, h / 3), b[2] + min(foot, h / 3)), .045, stone, top=True, ends=q is r[0] or q is r[-1])
            if h > .5: box('stone', a, b, (c[2] - .05, d[2] - .05), (c[2] + .09, d[2] + .09), .075, stone, deep=.3, ends=q is r[0] or q is r[-1])
        s = np.cumsum(L); mid = s[-1] * r_.uniform(.35, .65)
        if s[-1] < 6.5: continue
        def at(t): i = min(int(np.searchsorted(s, t)), len(r) - 1); f = (t - (s[i] - L[i])) / L[i]; return [r[i][0] + (r[i][1] - r[i][0]) * f, r[i][2] + (r[i][3] - r[i][2]) * f]
        W = .62 if s[-1] < 12 else 1.15; (a, at_), (b, bt) = at(mid - W), at(mid + W); (m, mt) = at(mid); H = 2.15 if W < 1 else 2.45
        if min(at_[2], bt[2], mt[2]) - max(a[2], b[2]) < H + .3 or abs(a[2] - b[2]) > .45 or np.linalg.norm(((a + b) / 2 - m)[:2]) > .02: continue      # too low, too steep, or bent here
        gates += 1; z, u = max(a[2], b[2]), (b - a)[:2] / (2 * W); cut = lambda x: np.array([*(a[:2] + u * x), 0]); w = tuple(np.array(WOOD[r_.integers(3)])); lo = min(a[2], b[2]) - .1
        box('wood', cut(.16), cut(2 * W - .16), (lo, lo), (z + H - .16,) * 2, .05, w, top=False, ends=False)
        for x in np.arange(.16, 2 * W - .17, .165): box('wood', cut(x + .012), cut(min(x + .153, 2 * W - .16)), (z + .05,) * 2, (z + H - .16,) * 2, .062, w, top=False)      # boards
        for x0, x1 in ((0, .16), (2 * W - .16, 2 * W)): box('stone', cut(x0), cut(x1), (lo, lo), (z + H,) * 2, .10, STONE)
        box('stone', cut(.16), cut(2 * W - .16), (z + H - .16,) * 2, (z + H,) * 2, .10, STONE, deep=.001, ends=False); box('stone', cut(.1), cut(2 * W - .1), (lo, lo), (z + .04,) * 2, .16, STONE)
    print('old walls:', round(metres), 'm,', gates, 'gates,', {k: len(v[0]) for k, v in out.items()}, 'triangles'); return {k: (np.array(t), np.repeat(np.array(c)[:, None], 3, 1)) for k, (t, c) in out.items()}
if __name__ == '__main__': walls()
