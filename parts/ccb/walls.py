# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What a walker bumps into, and which places can be reached on foot, from the blocks alone. No Blender.
uv run -q --with numpy python parts/ccb/walls.py -> floor.json {walls: [[ax, ay, bx, by, z0, z1]] free side on the left, posts: [[x, y, r, z0, z1]]}, seam.json (heights along the border every 10 m)"""
import collections, json, math, pathlib, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import garden, heights, plan, planting
UP, DOWN, HEAD = .42, .60, 1.95; NOT = {'roof', 'white', 'lantern', 'tent', 'hedge', 'roses', 'water', 'pool', 'bed', 'deckroof'}
def line(k, lo, hi):
    a = sorted({round(v, 3) for L in (plan.B, plan.D) for q in L for v in q[k:k + 2]} | {round(lo + 2.5 * i, 3) for i in range(int((hi - lo) / 2.5) + 1)}); return np.array([v for i, v in enumerate(a) if lo <= v <= hi and (i == 0 or v - a[i - 1] > .004)])
X, Y = line(0, garden.X0, garden.X1), line(2, -234, 33.); mx, my = (X[1:] + X[:-1]) / 2, (Y[1:] + Y[:-1]) / 2; N, M = len(mx), len(my)
def number(L):
    a = np.full((N, M), -1)
    for k, q in enumerate(L): a[np.ix_((mx > q[0]) & (mx < q[1]), (my > q[2]) & (my < q[3]))] = k
    return a
top, deck = number(plan.B), number(plan.D)
B = np.array([(*q[:5], q[6], dict(x=0, y=1, c=2)[q[7]]) for q in plan.B], float); KIND = np.array([q[5] for q in plan.B] + ['ground'])
def height(k, x, y):
    x0, x1, y0, y1, a, c, ax = np.moveaxis(B[k], -1, 0); t = np.where(ax == 0, (x - x0) / (x1 - x0), np.where(ax == 1, (y - y0) / (y1 - y0), np.clip((np.maximum(abs(x - garden.CX), abs(y - garden.CY)) - garden.R0) / (garden.R1 - garden.R0), 0, 1))); return a + (c - a) * t
gx, gy = np.meshgrid(mx, my, indexing='ij'); out = np.vectorize(garden.ground)(gx, gy); low = np.where(np.isin(out, ['asphalt', 'ballast']), .12, 0.)
def fan(x, y): t = np.min([abs(y - a) / 4. for _, _, a, _ in plan.SPLAY], 0); return (-5.1 + .9 * (plan.SPLAY[0][0] - x) / (plan.SPLAY[0][1] - plan.SPLAY[0][0])) * (1 - t) - 5.1 * t      # the splayed steps of the inner square
def levels(x, y): return np.where(KIND[top] == 'steps', fan(x, y), np.where(top >= 0, height(np.maximum(top, 0), x, y), heights.level(x, y) - low))
D = np.array([(q[4], q[5]) for q in plan.D] + [(99., 99.)]); under, over = D[deck, 0], D[deck, 1]; dk = np.array([q[6] for q in plan.D] + ['none'])[deck]; mid = levels(gx, gy)
ok = np.stack([~np.isin(KIND[top], list(NOT)) & (under - mid > HEAD), (deck >= 0) & ~np.isin(dk, list(NOT))])
# height of both floors of a cell at the middle of its four sides
E = {}
for s, x, y in (('e', X[1:, None] + 0 * gy, gy), ('w', X[:-1, None] + 0 * gy, gy), ('n', gx, Y[None, 1:] + 0 * gx), ('s', gx, Y[None, :-1] + 0 * gx)): E[s] = np.stack([levels(x, y), over])
def shift(a, s, fill): r = np.full_like(a, fill); {'e': lambda: r.__setitem__(np.s_[..., :-1, :], a[..., 1:, :]), 'w': lambda: r.__setitem__(np.s_[..., 1:, :], a[..., :-1, :]), 'n': lambda: r.__setitem__(np.s_[..., :-1], a[..., 1:]), 's': lambda: r.__setitem__(np.s_[..., 1:], a[..., :-1])}[s](); return r
OPP = dict(e='w', w='e', n='s', s='n')
block = {s: np.zeros((N, M), bool) for s in 'ewns'}; extra = []       # standing glass and gates: (axis, plane, a0, a1, z0, z1)
for ax, p, a0, a1, z0, z1, _, _, _, o0, o1 in plan.S:
    z0 = np.min(z0)
    for u, v in ((a0, min(a1, max(a0, o0))), (max(a0, min(a1, o1)), a1)) if a0 < o0 < a1 or a0 < o1 < a1 else ((a0, a1),):
        if v - u > .05: extra.append((ax, p, u, v, z0, z1))
go = {}
for s in 'ewns':
    him, his = shift(E[OPP[s]], s, np.nan), shift(ok, s, False); go[s] = np.stack([[his[b] & ok[a] & (him[b] - E[s][a] <= UP) & (E[s][a] - him[b] <= DOWN) for b in (0, 1)] for a in (0, 1)])
    for ax, p, u, v, z0, z1 in extra:      # a glass wall inside a cell counts for the whole cell side nearest to it
        A, C, m_, l = (X, my, 'ew', 0) if ax == 'y' else (Y, mx, 'ns', 1)
        if s not in m_: continue
        i = int(abs(A - p).argmin()); c = np.nonzero((C > u) & (C < v))[0]; i = i - 1 if s in 'en' else i
        if 0 <= i < (N, M)[l]:
            for b in (0, 1):
                z = E[s][b][i, c] if l == 0 else E[s][b][c, i]; h = (z + .3 > z0 - .5) & (z < z1)
                if l == 0: go[s][b][:, i, c[h]] = False
                else: go[s][b][:, c[h], i] = False
got = np.zeros_like(ok); start = (int(abs(mx + 6235).argmin()), int(abs(my + 60).argmin())); got[0][start] = True
for _ in range(4000):
    new = got.copy()
    for s in 'ewns':
        for a in (0, 1):
            for b in (0, 1): new[b] |= shift(got[a] & go[s][a][b], OPP[s], False)
    if (new == got).all(): break
    got = new
def reached(x, y, b=0): i, j = int(abs(mx - x).argmin()), int(abs(my - y).argmin()); return bool(got[b, i, j]), round(float((mid if b == 0 else over)[i, j]), 2)
W = []
for s in 'ewns':
    stop = got & ~go[s].any(1); him = shift(np.stack([np.where(top >= 0, mid, mid), over]), s, np.nan); A = X if s in 'ew' else Y
    if s in 'ns': stop[..., :, -1 if s == 'n' else 0] = False
    else: stop[..., -1 if s == 'e' else 0, :] = False
    for b in (0, 1):
        z = E[s][b]; run = None; st = stop[b] if s in 'ew' else stop[b].T; zz = z if s in 'ew' else z.T; L = Y if s in 'ew' else X
        for i in range(st.shape[0]):
            p = A[i + 1] if s in 'en' else A[i]
            for j in [*np.nonzero(st[i])[0], None]:
                if run and j is not None and j == run[1] and abs(zz[i, j] - run[2]) < .5: run[1] = j + 1; run[2] = zz[i, j]; run[3] = min(run[3], zz[i, j]); run[4] = max(run[4], zz[i, j]); continue
                if run:
                    a, c = L[run[0]], L[run[1]]; q = {'e': (p, c, p, a), 'w': (p, a, p, c), 'n': (a, p, c, p), 's': (c, p, a, p)}[s]
                    q = (q[2], q[3], q[0], q[1]); W.append([round(float(v), 2) for v in (*q, run[3] - .3, run[4] + 1.6)])
                run = [j, j + 1, zz[i, j], zz[i, j], zz[i, j]] if j is not None else None
mouths = [(garden.TUNNEL[0], -181.7), (garden.TUNNEL[1], -224.9)]; (n0, n1, yn), (s0, s1, ys), fl, ce = garden.TUNNEL
W = [w for w in W if not any(abs(w[1] - w[3]) < .01 and min(w[0], w[2]) > m[0] - .1 and max(w[0], w[2]) < m[1] + .1 and abs(w[1] - m[2]) < .1 and w[4] < -9 for m, _ in mouths)]      # the tunnel goes on here
W += [[s0, ys, n0, yn, fl - .3, ce], [n1, yn, s1, ys, fl - .3, ce]]
W[-2:] = [[w[2], w[3], w[0], w[1], *w[4:]] for w in W[-2:]]
xs = np.linspace(garden.X0, garden.X1, 16)
for v in (-191.05, -201.55):      # fences of the railway, both sides
    P = [(float(x), garden.road(float(x), v)) for x in xs]
    for (a, c), (e, f) in zip(P, P[1:]): z = float(heights.level((a + e) / 2, (c + f) / 2)); W += [[round(q, 2) for q in (a, c, e, f, z - .6, z + 1.4)], [round(q, 2) for q in (e, f, a, c, z - .6, z + 1.4)]]
posts = [[garden.CX, garden.CY, 15.5, -8, -4.4]] + [[x, y, .12, h - .2, h + 4.6] for x, y, h in plan.LAMPS] + [[x, y, .5, h - .5, h + 2] for x, y, h in plan.POLES] + [[x, y, .25, h - .3, h + 1] for x, y, h in plan.BINS] + [[x, y, .16, h - .3, h + .5] for x, y, h in garden.bollards()] + [[x, y, .14, h - .3, h + 3] for x, y, h in garden.masts()]
def floor(x, y): i, j = min(N - 1, max(0, int(np.searchsorted(X, x)) - 1)), min(M - 1, max(0, int(np.searchsorted(Y, y)) - 1)); return float(mid[i, j])
for kind, x, y, along in json.loads((HERE / 'study/things.json').read_text()):
    z = floor(x, y)
    if kind in ('mast', 'lamp'): posts.append([x, y, .22, round(z - .3, 2), round(z + 12, 2)])
    elif kind in ('bin', 'bin2'): posts.append([x, y, .24, round(z - .3, 2), round(z + .9, 2)])
    elif kind != 'tap': posts += [[round(x + e * .5 * along, 2), round(y + e * .5 * (1 - along), 2), .42, round(z - .3, 2), round(z + .5, 2)] for e in (-1, 1)]
for kind, x, y, _, _ in planting.places():
    if kind not in ('rose', 'shrub'): z = floor(x, y); posts.append([round(x, 2), round(y, 2), dict(young=.12, laurel=.25, umbrella=.16, olive=.25, cypress=.5, cedar=.6, cycas=.4, cone=.35, broad=.5, palm=.25, shrub=.5)[kind], round(z - .3, 2), round(z + 2.5, 2)])
if __name__ == '__main__':
    TEST = {'garden west plaza': (-6190, -73), 'garden rose path': (-6115, -25), 'sunken floor': (-6150, -73), 'south plaza': (-6115, -135), 'tunnel north landing': (-6143.6, -179.5), 'tunnel stairs': (-6148, -179.5), 'south promenade': (-6115, -157), 'avenue north pavement': (-6115, -184), 'north pavement': (-6100, 12), 'west of the CCB': (-6457, -60), 'south of the CCB': (-6350, -165), 'under block 1': (-6262, -69), 'inner square': (-6300, -69), 'theatre foyer': (-6330, -69), 'theatre forecourt': (-6340, -69), 'theatre hall': (-6320, -69), 'big court': (-6390, -69), 'olive terrace': (-6390, -118), 'loggia west': (-6435, -69), 'terrace SE': (-6262, -120)}
    miss = []
    for k, (x, y) in TEST.items():
        r = [reached(x, y, b) for b in (0, 1)]; print(f'{k:24}', 'yes' if r[0][0] or r[1][0] else 'NO ', *(q[1] for q in r)); r[0][0] or r[1][0] or miss.append(k)
    area = (X[1:] - X[:-1])[:, None] * (Y[1:] - Y[:-1])[None]; tot = collections.Counter(); have = collections.Counter()
    for k in range(len(plan.B)):
        if KIND[k] not in NOT: q = (top == k) & ok[0]; tot[KIND[k]] += (area * q).sum(); have[KIND[k]] += (area * (q & got[0])).sum()
    print({k: f'{have[k]:.0f} of {tot[k]:.0f} m2' for k in tot}); print('decks', f'{(area * got[1]).sum():.0f} of {(area * ok[1]).sum():.0f} m2'); print(N, 'x', M, 'cells;', len(W), 'walls', len(posts), 'posts'); assert not miss, miss
    (HERE / 'floor.json').write_text(json.dumps(dict(walls=W, posts=posts), separators=(',', ':')))
    o = garden.OUTLINE; seam = []
    for a, b in zip(o, o[1:] + o[:1]):
        n = max(1, math.ceil(math.dist(a, b) / 10)); seam += [[round(a[0] + (b[0] - a[0]) * i / n, 2), round(a[1] + (b[1] - a[1]) * i / n, 2)] for i in range(n)]
    for edge, _ in garden.ISLES:      # both sides of each kerb that crosses the border, or the 12 cm step would be smeared over 10 m
        for i in np.flatnonzero(np.diff(edge[:, 1] > garden.NORTH)):
            (x0, y0), (x1, y1) = edge[i:i + 2]; x = float(x0 + (x1 - x0) * (garden.NORTH - y0) / (y1 - y0)); seam += [[round(x + d, 2), garden.NORTH] for d in (-.02, .02)]
    seam = sorted((q for q in seam if q[1] == garden.NORTH), key=lambda q: q[0]) + [q for q in seam if q[1] != garden.NORTH]
    seam = [[x, y, round(float(heights.level(x, y)) - (.12 if garden.ground(x + (.4 if x < -6461 else -.4 if x > -6013 else 0), y - .01 if y > 0 else y + .5) in ('asphalt', 'ballast', 'sett') else 0), 2)] for x, y in seam]; (HERE / 'seam.json').write_text(json.dumps(seam)); assert len(W) > 100
