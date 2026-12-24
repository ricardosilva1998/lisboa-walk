# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Real cloth for the figures of fig_*.py, in plain numpy. In a figure's function: dress(G, hem=.., slit=.., fall=dict(..)) right after G.body(...), then head, hair, belt, boots and what it holds.
python3 tools/slot.py uv run -q --python 3.13 --with scipy --with fast-simplification --with pillow python parts/padrao/drape.py <name> [--h .027] [--only cut | fall | wear]
cut = a loose garment round the bare posed body, fall = gravity (ten seconds), wear = back into the figure's fields, then the finished figure in cache/fig_<name>.npz. Files between: cache/drape_<name>_in.npz, _out.npz. build.py takes a dressed figure before a traced one."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import json, pathlib, subprocess
sys.dont_write_bytecode = True; sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent / 'measure')]; sys.path.append('/Applications/Blender.app/Contents/Resources/5.3/python/lib/python3.13/site-packages')
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import ConvexHull
from sculpt import A, Field, tri, unit
HERE = pathlib.Path(__file__).resolve().parent

def near(P, a, b):      # distance to a segment, and how far along it
    t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(P - a - t[:, None] * (b - a), axis=1), t
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4

def cut(G, name, hem=.06, ease=.03, flare=.10, sleeves=1., slit=None, waist=True, grow=.08, h=.018, front=0):
    """hem = its height above the ramp under the hips, flare = metres wider per metre below the hips, sleeves = how far down the forearm, slit = 'L' or 'R': the shin of that leg stays bare, the cloth falls from its knee; grow = share of extra cloth, the source of the folds."""
    v, f = G.M[0]; J = G.J; F = Field(v.min(0) - .3, v.max(0) + .3, h); F.solid(v, f, .001, .2); X = np.stack(np.meshgrid(*F.ax, indexing='ij'), -1).reshape(-1, 3).astype(float); d = F.d.reshape(-1) - ease
    N = J('neck'); up = unit(J('head') - N); sh = F.d.shape; body = F.d.reshape(-1) < 0; ways = {}      # which limb a piece of the body belongs to
    for t in 'LR': ways['u' + t] = near(X, J('upper' + t), J('fore' + t))[0]; ways['f' + t] = near(X, J('fore' + t), J('hand' + t))[0]; ways['h' + t] = near(X, J('hand' + t) + .25 * (G.tip(t) - J('hand' + t)), G.tip(t))[0] - .02
    rest = np.min([near(X, J('pelvis'), J('spine'))[0], near(X, J('spine'), J('chest'))[0], near(X, J('chest'), N)[0]] , 0) - .07; low = np.min([near(X, J('thigh' + t), J('shin' + t))[0] for t in 'LR'], 0) - .03; W_ = np.stack([np.minimum(rest, low)] + list(ways.values())); k0 = W_.argmin(0); names = [''] + list(ways)
    def skin(mask): m = (body & mask).reshape(sh); return ((nd.distance_transform_edt(~m) - nd.distance_transform_edt(m)) * h - ease).reshape(-1)
    axis = X - N; along = axis @ up; ring = np.linalg.norm(axis - along[:, None] * up, axis=1); torso = skin(k0 == 0); torso = np.where(ring < .12, np.maximum(torso, along - .035), torso); torso = np.where((along > .035) & (ring < .25) & (np.linalg.norm(X - J('head'), axis=1) < .22 * max(1, getattr(G.b, 'big', 1.08) / 1.08)), 1, torso); arms = np.full(len(X), 1.); ends = []
    for t in 'LR':
        el, wr = J('fore' + t), J('hand' + t); a = unit(wr - el); en = el + sleeves * (wr - el); own_ = skin(np.isin(k0, [names.index('u' + t), names.index('f' + t)])); arms = np.minimum(arms, np.where(np.linalg.norm(X - en, axis=1) < .16, np.maximum(own_, (X - en) @ a), own_)); ends.append((en, a))
    d = smin(torso, arms, .02)
    hips = (J('thighL') + J('thighR')) / 2; z1 = hips[2] + .06; legs = np.zeros(len(X), bool)
    for t in 'LR':
        a, b, c = J('thigh' + t), J('shin' + t), J('foot' + t); legs |= near(X, a, b)[0] < .13
        if t != slit: legs |= near(X, b, c)[0] < .10
    legs |= (np.linalg.norm(X - J('pelvis'), axis=1) < .2); legs &= body & (k0 == 0); Z = F.ax[2]; d = d.reshape(sh); L = legs.reshape(sh); XY = np.stack(np.meshgrid(F.ax[0], F.ax[1], indexing='ij'), -1).reshape(-1, 2).astype(float); skirt = np.full(sh, 1., np.float32); keep = None
    for k in range(len(Z) - 1, -1, -1):
        p = np.argwhere(L[:, :, k]); p = np.stack([F.ax[0][p[:, 0]], F.ax[1][p[:, 1]]], 1) if len(p) else np.zeros((0, 2))
        if keep is not None: c = keep.mean(0); p = np.vstack([p, c + (keep - c) * .994])      # what the cloth has once spread over, it does not pull in again at once
        if len(p) < 4: continue
        H = ConvexHull(p); keep = p[H.vertices]; skirt[:, :, k] = (XY @ H.equations[:, :2].T + H.equations[:, 2]).max(1).reshape(sh[:2]) - ease - flare * max(z1 - Z[k], 0)
    lo = Z < z1 - .04; d[:, :, lo] = arms.reshape(sh)[:, :, lo]      # below the hips the legs' own skin is not cloth
    F.d = smin(d, skirt, .05).astype(np.float32); gx, gy = np.meshgrid(np.linspace(v[:, 0].min() - .5, v[:, 0].max() + .5, 24), np.linspace(v[:, 1].min() - .5, v[:, 1].max() + .5, 24), indexing='ij'); gz = np.vectorize(lambda a, b: G.ground(a, b))(gx, gy); low_ = RegularGridInterpolator((gx[:, 0], gy[0]), gz, bounds_error=False, fill_value=None)
    F.d[:, :, Z < gz.min() - .1] = 1; S_ = F.like(); S_.d = (arms.reshape(sh) - np.minimum(torso.reshape(sh), skirt)).astype(np.float32); gv, gq = F.mesh(); x, z = gv, gv[:, 2]
    along = (x - N) @ up; ring = np.linalg.norm(x - N - along[:, None] * up, axis=1); drop = z < low_(x[:, :2]) + hem; drop |= (along > .02) & (ring < .10) & (along < .2); arm = S_.at(x) < .005
    for en, a in ends: e = (x - en) @ a; drop |= arm & (e > -.012) & (np.linalg.norm(x - en, axis=1) < .16)
    if slit: b, c = J('shin' + slit), J('foot' + slit); r = np.linalg.norm((x - b)[:, :2] - np.clip((b[2] - z) / (b[2] - c[2]), 0, 1)[:, None] * (c - b)[:2], axis=1); drop |= (z < b[2] - .10) & (r < .20)
    if front: fw = unit(np.cross(up, J('upperL') - J('upperR'))); fw = fw if fw @ A(0, -1, 0) > 0 else -fw; sd = unit(np.cross(fw, up)); drop |= ((x - J('chest')) @ fw > 0) & (np.abs((x - N) @ sd) < front) & ~arm      # a coat, open in front
    q = clip(gq[~drop[gq].any(1)]); u, i = np.unique(q, return_inverse=True); gv, gq = gv[u], i.reshape(-1, 4)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components      # only the largest piece is the garment
    e = np.vstack([gq[:, [0, 1]], gq[:, [1, 2]], gq[:, [2, 3]]]); _, lab = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(len(gv),) * 2)); gq = gq[lab[gq[:, 0]] == np.bincount(lab).argmax()]; u, i = np.unique(gq, return_inverse=True); gv, gq = gv[u], i.reshape(-1, 4)
    gv = trim(gv, tri(gq)); along = (gv - N) @ up; ring = np.linalg.norm(gv - N - along[:, None] * up, axis=1); pin = (along > -.05) & (ring < .115); wz = J('spine')[2]; tight = np.exp(-((gv[:, 2] - wz) / .035) ** 2) * (waist and 1.)
    print(f'{name}: garment {len(gv)} points, {pin.sum()} pinned'); np.savez_compressed(HERE / f'cache/drape_{name}_in.npz', v=gv, q=gq, pin=pin, tight=tight, bv=v, bf=f, floor=np.stack([gx, gy, gz], -1), grow=grow)

def links(q, n):
    """Pairs of points of a quad net: its edges, the diagonals, and the points two steps apart in a straight line (against bending)."""
    e = np.unique(np.sort(np.vstack([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]]), 1), axis=0); d = np.vstack([q[:, [0, 2]], q[:, [1, 3]]]); own = {}; two = []
    for f in q:
        for a, b, c, g in ((f[0], f[1], f[2], f[3]), (f[1], f[2], f[3], f[0])):      # across the edge b-c lies the pair a-b, g-c
            for x, y, z in ((a, b, c), (g, c, b), (b, a, g), (c, g, a)): own.setdefault((y, z) if y < z else (z, y), {}).setdefault(y, []).append(x)
    for ends in own.values():
        for v in ends.values():
            if len(v) == 2 and v[0] != v[1]: two.append(v)
    return e, d, np.unique(np.sort(np.array(two), 1), axis=0)

def fall(name, time=1.3, sub=16, stiff=1., bend=.3, rub=.5, gap=.012, seed=0, sharp=3.5, chisel=14, plane=.35, thick=.03, wind=(0, 0, 0)):
    """The garment falls, in plain numpy (seconds, no queue): points held at their distances step by step, pushed out of the body by its distance field. Then ridges and valleys sharper than cloth, and a thickness."""
    D = np.load(HERE / f'cache/drape_{name}_in.npz'); x = D['v'].astype(float); q = D['q']; n = len(x); F = Field(D['bv'].min(0) - .3, D['bv'].max(0) + .3, .018); F.solid(D['bv'], D['bf'], .001, .1); fl = D['floor']; low = RegularGridInterpolator((fl[:, 0, 0], fl[0, :, 1]), fl[..., 2], bounds_error=False, fill_value=None)
    e, d, b = links(q, n); P = np.vstack([e, d, b]); K = np.r_[np.full(len(e), stiff), np.full(len(d), .35 * stiff), np.full(len(b), bend)]; tight = D['tight'][P].mean(1); L = np.linalg.norm(x[P[:, 0]] - x[P[:, 1]], axis=1) + 1e-9; med = np.median(L[:len(e)]); L[:len(e)] = np.maximum(L[:len(e)], .5 * med); rise = np.abs(x[P[:, 0], 2] - x[P[:, 1], 2]) / L; L[:] = L * (1 + float(D['grow']) * (1 - tight) * (1 - .8 * rise) - .12 * tight)      # wider, hardly longer
    free = ~D['pin']; w = free[P].astype(float); tot = np.maximum(w.sum(1), 1); from scipy.sparse import coo_matrix; m = len(P); I = np.arange(m); up = coo_matrix((np.r_[w[:, 0] / tot, -w[:, 1] / tot], (np.r_[P[:, 0], P[:, 1]], np.r_[I, I])), shape=(n, m)).tocsr(); cnt = np.maximum(np.asarray(abs(up) @ (K / K.max())), .3)[:, None]
    r = np.random.default_rng(seed); v = np.zeros_like(x); x = x + r.normal(0, .002, x.shape) * free[:, None]; h = 1 / 60 / sub; g = np.array([0, 0, -9.8]) + np.asarray(wind, float); steps = int(time * 60 * sub)
    for k in range(steps):
        o = x; x = x + free[:, None] * (h * v + h * h * g)
        for _ in range(2): t = x[P[:, 0]] - x[P[:, 1]]; l = np.linalg.norm(t, axis=1); s_ = K * (L - l) * np.where((np.arange(m) >= len(e)) & (l > L), .3, 1); x = x + up @ (t / (l[:, None] + 1e-9) * s_[:, None]) / cnt * 1.3
        if k % 2 == 0:
            c = F.at(x); i = np.nonzero((c < gap) & (c > -.09) & free)[0]
            if len(i): nrm = F.grad(x[i]); x[i] += nrm * (gap - c[i])[:, None]; t = x[i] - o[i]; x[i] -= rub * (t - (t * nrm).sum(1)[:, None] * nrm)
            z = low(x[:, :2]) + .008; i = (x[:, 2] < z) & free; x[i, 2] = z[i]; x[i, :2] = o[i, :2]
        v = (x - o) / h * (1 - 2.5 * h); sp = np.linalg.norm(v, axis=1, keepdims=True); v *= np.minimum(1, 4 / np.maximum(sp, 1e-9))
    y = np.linalg.norm(x[e[:, 0]] - x[e[:, 1]], axis=1) / L[:len(e)]; print(f'{name}: {steps} steps, stretch {np.median(y):.2f} (95 %: {np.quantile(y, .95):.2f}), moved {np.abs(x - D["v"]).max():.2f} m at most'); assert np.isfinite(x).all() and np.quantile(y, .95) < 1.6, 'the cloth tore'
    E = np.vstack([e, e[:, ::-1]]); A_ = coo_matrix((np.ones(len(E)), E.T), shape=(n, n)).tocsr(); deg = np.asarray(A_.sum(1))
    def soft(p, c):
        for _ in range(c): p = .5 * p + .5 * (A_ @ p) / deg
        return p
    x = soft(x, 2); off = x - soft(x, 14); x = x + off * np.minimum(sharp, .03 / np.maximum(np.linalg.norm(off, axis=1, keepdims=True), 1e-9)); q = clip(q[~(x[:, 2] < low(x[:, :2]) + .035)[q].all(1)]); u, i = np.unique(q, return_inverse=True); x, q = x[u], i.reshape(-1, 4); x = trim(planes(x, tri(q), chisel, plane), tri(q)); shut(name, x, q, thick)      # what lies flat on the ground goes

def clip(q, n=2):
    """Takes off the corner squares that stick out of a rim: three free sides always, two free sides n times (that straightens a staircase)."""
    for k in range(9):
        e = np.sort(np.stack([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]], q[:, [3, 0]]], 1), 2); key = e[..., 0] * (q.max() + 1) + e[..., 1]; _, i, c = np.unique(key, return_inverse=True, return_counts=True); q = q[(c[i.reshape(key.shape)] == 1).sum(1) < (2 if k < n else 3)]
    return q

def trim(x, t, n=12):
    """Hems, cuffs and slits as clean cut edges: each rim point moves to the middle of its two neighbours along the rim, n times; the row inside follows a little."""
    from scipy.sparse import coo_matrix
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); key = e[:, 0] * len(x) + e[:, 1]; rim = e[~np.isin(key, e[:, 1] * len(x) + e[:, 0])]
    M = lambda p: coo_matrix((np.ones(2 * len(p)), (np.r_[p[:, 0], p[:, 1]], np.r_[p[:, 1], p[:, 0]])), shape=(len(x),) * 2).tocsr(); R, A_ = M(rim), M(e); on = np.asarray(R.sum(1)).ravel() > 0; by = (np.asarray((A_ @ on.astype(float))).ravel() > 0) & ~on; dr = np.maximum(np.asarray(R.sum(1)), 1); da = np.maximum(np.asarray(A_.sum(1)), 1); x = x.copy()
    for _ in range(n): x[on] = (.4 * x + .6 * (R @ x) / dr)[on]; x[by] = (.6 * x + .4 * (A_ @ x) / da)[by]
    return x

def planes(x, t, n, s):
    """Soft cloth into carved stone: the normals are averaged only with neighbours that look nearly the same way (s), so the surface becomes planes that meet in crisp ridges; the points follow. n = rounds, 0 = leave it as cloth."""
    if not n: return x
    from scipy.sparse import coo_matrix
    m = len(t); V = coo_matrix((np.ones(3 * m), (np.tile(np.arange(m), 3), t.T.reshape(-1))), shape=(m, len(x))).tocsr(); W = (V @ V.T).tocoo(); i, j = W.row, W.col; deg = np.maximum(np.asarray(V.sum(0)).T, 1); x0 = x
    for _ in range(n):
        N = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); ar = np.linalg.norm(N, axis=1) + 1e-12; N = N / ar[:, None]
        for _ in range(4): w = ar[j] * np.exp(-((N[i] - N[j]) ** 2).sum(1) / (2 * s * s)); N = coo_matrix((w, (i, j)), shape=(m, m)).tocsr() @ N; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        for _ in range(6): c = x[t].mean(1); D = np.stack([((c - x[t[:, k]]) * N).sum(1)[:, None] * N for k in range(3)], 1); up = np.zeros_like(x); np.add.at(up, t.reshape(-1), D.reshape(-1, 3)); x = x + up / deg
    o = x - x0; return x0 + o * np.minimum(1, .05 / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9))

def shut(name, x, q, thick):
    """The cloth as a closed skin: a second sheet `thick` inside, joined along the rims."""
    t = tri(q); n = len(x); c = np.cross(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]]); N = np.zeros_like(x); [np.add.at(N, t[:, j], c) for j in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    for _ in range(4): B = N.copy(); [np.add.at(B, t[:, j], N[t[:, j - 1]]) for j in range(3)]; N = B / (np.linalg.norm(B, axis=1, keepdims=True) + 1e-12)
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); key = e[:, 0] * n + e[:, 1]; rim = e[~np.isin(key, e[:, 1] * n + e[:, 0])]
    f = np.vstack([t, t[:, ::-1] + n, np.c_[rim[:, 1], rim[:, 0], rim[:, 0] + n], np.c_[rim[:, 1], rim[:, 0] + n, rim[:, 1] + n]]); np.savez_compressed(HERE / f'cache/drape_{name}_out.npz', v=np.vstack([x, x - N * thick]), f=f, q=q, raw=x)

def wear(G, name, k=.008):
    d = np.load(HERE / f'cache/drape_{name}_out.npz'); G.solid(d['v'].astype(float), d['f'], k); return G

def dress(G, *coats, fall=None, **kw):
    """In a figure's function, right after G.body(): cuts the garment (and ends there) or puts the fallen one on. fall = arguments for the falling, the rest for the cut; coats = a dict like that for each garment worn over it (ease=.06, front=.10 for one open in front)."""
    for k, g in enumerate((dict(kw, fall=fall), *coats)):
        n = G.name + '_' * bool(k) + str(k or ''); g = dict(g); f = g.pop('fall', None) or {}
        if STEP == 'cut': cut(G, n, **g); (HERE / f'cache/drape_{n}.json').write_text(json.dumps(f))
        else: wear(G, n)
    if STEP == 'cut': raise SystemExit
    return G
STEP = 'wear'

if __name__ == '__main__':
    import drape, sculpt      # the module the figures import, not this script
    a = sys.argv[1:]; name = a[0]; opt = {a[i][2:]: a[i + 1] for i in range(1, len(a) - 1, 2)}
    if 'only' not in opt:
        [p.unlink() for p in (HERE / 'cache').glob(f'drape_{name}_[0-9].json')]
        for step in ('cut', 'fall', 'wear'): subprocess.run([sys.executable, *sys.argv, '--only', step], check=True)
    elif opt['only'] == 'fall': [drape.fall(p.stem[6:], **json.loads(p.read_text())) for p in sorted((HERE / 'cache').glob(f'drape_{name}*.json')) if p.stem[6:] == name or p.stem[6 + len(name) + 1:].isdigit()]
    else:
        import importlib
        drape.STEP = opt['only']; f = next(getattr(m, name) for m in map(importlib.import_module, ('fig_drape', 'fig_east_front', 'fig_west_front', 'fig_east_back', 'fig_west_back')) if hasattr(m, name)); G = sculpt.Fig(name, float(opt.get('h', .027)) if opt['only'] == 'wear' else .03); f(G); assert opt['only'] == 'wear', f'{name} has no dress() after G.body()'; k, _ = G.finish(getattr(f, 'tris', 14000)); print(f'{name}: {k} triangles, {guard.taken():.2f} GB | {G.report()}')
