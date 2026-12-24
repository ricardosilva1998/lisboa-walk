# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Kit for the 33 stone figures: a posed body, carved clothes on it, then a light mesh with normals and shade.
uv run -q --python 3.13 --with fast-simplification --with scipy --with pillow python parts/padrao/sculpt.py <name> [<name> ...] [--h .05] [--tris 14000]
Each figure is a function of its own name in fig_west_front.py, fig_west_back.py, fig_east_front.py or fig_east_back.py: def zarco(G), G = Fig.
Figure frame: a person 1.68 units tall, faces -y, +x is its left, z up, 0 0 0 = the ramp under the middle of the head. G.k units -> metres.
Writes cache/fig_<name>.npz: v, f, n, ao as the brief says, and hv, hf = a closed light hull for the neighbours. How-to at the end of figures-brief.md."""
import importlib, pathlib, sys, time
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent
sys.path.append('/Applications/Blender.app/Contents/Resources/5.3/python/lib/python3.13/site-packages'); sys.path[:0] = [str(HERE), str(HERE / 'measure'), str(HERE.parent / 'king_jose'), str(HERE.parent / 'statues')]
import cap, guard      # the project's memory guard; a figure must stay under 1 GB (two run side by side)
import numpy as np
import figs
from shape import deck, half, EDGE, WALL, RAMP_END
from model import edge, volume
from fit import SIZE, project
from people import person, sdf
from cloth import cloth, skirt, wrap, curls, A
Field, tube, ell, unit, smooth, spline = sdf.Field, sdf.tube, sdf.ell, sdf.unit, sdf.smooth, sdf.spline
TALL = 1.684; FILES = ('fig_west_front', 'fig_west_back', 'fig_east_front', 'fig_east_back'); ORDER = ['henrique'] + [r[0] for r in figs.W + figs.E]; UP = A(0, 0, 1)
FACE = dict(nose=.9, big=1.08, bridge=.05, jaww=1.07, bone=.003, socket=.003, brow=.004, fold=.0012, chin=.003)      # strong planes: straight nose, deep sockets, square jaw
def note(what):      # FIG_MEM=1 prints the memory after each step
    import os
    if os.environ.get('FIG_MEM'): print(f'  {what}: {guard.taken() * 1e3:.0f} MB', flush=True)
def cam(n):
    import json
    return np.array(json.loads((HERE / 'measure/cams.json').read_text())[str(n)])      # a solved photo camera
def air(P):
    """Metres of free air at own-frame points: above the ramp or platform and outside the sail wall. Negative = inside the stone."""
    P = np.asarray(P, float); u, v, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; d = np.maximum((z - deck(v)) * .907, u - np.where(v < RAMP_END, edge(v), 99.))
    for n in (1, 2, 3): d = np.minimum(d, np.where(v > EDGE[n][-1][0], u - half(n, np.clip(z, -3.4, 24)), 9.))
    return d
def tri(q): return np.vstack([q[:, :3], q[:, [0, 2, 3]]])
def tidy(v, t): u, i = np.unique(t, return_inverse=True); return v[u], i.reshape(-1, 3)
def slim(v, t, n):
    import fast_simplification as fs
    v, t = tidy(v, t)
    if len(t) <= n: return v, t
    v, t = fs.simplify(v.astype(np.float32), t.astype(np.int32), 1 - n / len(t), agg=4); return np.asarray(v, float), np.asarray(t, int)
def thin(v, t, n, w):
    """Make a mesh of some ten thousand triangles lighter, down to n, by edge collapses (quadrics, as slim does) with a weight per corner: where w is high the form counts more and is given up last,
    so the triangles gather along the valleys and panel edges and those stay sharp lines. Open borders stay where they are."""
    import heapq
    v, t = tidy(v, t); v = v.copy(); nv = len(v); P = v[t]; nr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(nr, axis=1); nr /= ar[:, None] + 1e-20; pl = np.column_stack([nr, -(nr * P[:, 0]).sum(1)])
    K = pl[:, :, None] * pl[:, None, :] * (ar * w[t].mean(1))[:, None, None]; Q = np.zeros((nv, 4, 4))
    for i in range(3): np.add.at(Q, t[:, i], K)
    e = t[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2); _, inv, cnt = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); bd = np.nonzero(cnt[inv.ravel()] == 1)[0]; a, b = e[bd].T; d = v[b] - v[a]; m = np.cross(d, nr[bd // 3]); pb = np.column_stack([m, -(m * v[a]).sum(1)]); Kb = pb[:, :, None] * pb[:, None, :] * 30
    np.add.at(Q, a, Kb); np.add.at(Q, b, Kb); edge_ = np.zeros(nv, bool); edge_[a] = edge_[b] = True; T = t.tolist(); vt = [set() for _ in range(nv)]; left = len(T)      # a plane through every border edge keeps the border in place
    for f, c in enumerate(T):
        for i in c: vt[i].add(f)
    stamp = [0] * nv; heap = []
    def ring(i): return {j for f in vt[i] for j in T[f]} - {i}
    def push(a, b):
        ea, eb = edge_[a], edge_[b]; q = Q[a] + Q[b]; A_, B_ = v[a], v[b]
        if ea and eb and len(vt[a] & vt[b]) != 1: return
        if ea != eb: c = [A_ if ea else B_]
        else:
            c = [A_, B_, (A_ + B_) / 2]
            try: x = np.linalg.solve(q[:3, :3], -q[:3, 3]); c = [x] if np.abs(x - c[2]).sum() < 1.5 * np.abs(A_ - B_).sum() else c
            except np.linalg.LinAlgError: pass
        k = [x @ q[:3, :3] @ x + 2 * q[:3, 3] @ x + q[3, 3] for x in c]; i = int(np.argmin(k)); heapq.heappush(heap, (k[i], a, b, stamp[a], stamp[b], tuple(c[i])))
    for a, b in np.unique(np.sort(e, 1), axis=0).tolist(): push(a, b)
    while left > n and heap:
        k, a, b, sa, sb, x = heapq.heappop(heap)
        if stamp[a] != sa or stamp[b] != sb: continue
        two = vt[a] & vt[b]; ra, rb = ring(a), ring(b)
        if len(ra & rb) != len(two) or not two: continue      # the mesh would pinch
        fs_ = list((vt[a] | vt[b]) - two); x = np.array(x)
        if fs_:
            I = np.array([T[f] for f in fs_]); p = v[I]; n0 = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); p[(I == a) | (I == b)] = x; n1 = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            if ((n0 * n1).sum(1) < .2 * np.linalg.norm(n0, axis=1) * np.linalg.norm(n1, axis=1)).any(): continue      # a triangle would turn over
        for f in two:
            for i in T[f]: vt[i].discard(f)
            T[f] = None; left -= 1
        for f in vt[b]: T[f] = [a if i == b else i for i in T[f]]; vt[a].add(f)
        vt[b] = set(); v[a] = x; Q[a] += Q[b]; edge_[a] |= edge_[b]; stamp[a] += 1; stamp[b] = -1
        for c in ring(a): push(a, c)
    return tidy(v, np.array([c for c in T if c is not None]))
def crisp(v, t, F, rounds=6):
    """A light mesh keeps its valleys and edges: every corner is put on the true surface, then an edge that runs across a valley or a step is turned to run along it
    (the edge is swapped for the other diagonal of its two triangles when the middle of that one lies nearer the surface)."""
    for _ in range(3): v = v - F.grad(v) * np.clip(F.at(v), -.01, .01)[:, None]
    t = t.copy(); n = len(v)
    for _ in range(rounds):
        e = t[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2); key = e.min(1) * n + e.max(1); o = np.argsort(key, kind='stable'); ks = key[o]; i = np.nonzero(ks[1:] == ks[:-1])[0]; i = i[np.r_[True, i[1:] != i[:-1] + 1] & np.r_[i[:-1] + 1 != i[1:], True]]      # edges with just two triangles
        h1, h2 = o[i], o[i + 1]; t1, t2 = h1 // 3, h2 // 3; p, q, c, d = t[t1, h1 % 3], t[t1, (h1 + 1) % 3], t[t1, (h1 + 2) % 3], t[t2, (h2 + 2) % 3]; P, Q, C, D = v[p], v[q], v[c], v[d]
        cur, alt = np.abs(F.at((P + Q) / 2)), np.abs(F.at((C + D) / 2)); n1, n2 = np.cross(D - P, C - P), np.cross(Q - D, C - D); m = np.linalg.norm(np.cross(Q - P, C - P), axis=1) + np.linalg.norm(np.cross(P - Q, D - Q), axis=1)
        ok = (cur - alt > .0015) & (alt < .6 * cur) & (c != d) & ~np.isin(np.minimum(c, d) * n + np.maximum(c, d), ks)
        for nn, X in ((n1, (P + D + C) / 3), (n2, (D + Q + C) / 3)): l = np.linalg.norm(nn, axis=1); ok &= (l > .08 * m) & ((nn * F.grad(X)).sum(1) > .25 * l)      # the new triangles are no slivers and face outwards
        used = np.zeros(len(t), bool); k = 0
        for j in np.nonzero(ok)[0][np.argsort(-(cur - alt)[ok])]:
            if used[t1[j]] or used[t2[j]]: continue
            used[t1[j]] = used[t2[j]] = True; t[t1[j]] = (p[j], d[j], c[j]); t[t2[j]] = (d[j], q[j], c[j]); k += 1
        if not k: break
    return v, t

class Fig:
    def __init__(s, name, h=.025, spot=None):
        f = spot or figs.spots()[name]; s.name, s.spot, s.h = name, f, h; s.k = f['h'] / TALL; a = f['side'] * np.radians(f['turn']); c, n = np.cos(a), np.sin(a); s.R = np.array([[c, -n, 0], [n, c, 0], [0, 0, 1]])
        s.O = np.array([f['head'][0], f['head'][1], f['base']]); s.F = None; s.fine = []; s.marks = {}; s.skin = s.W_ = None; s.photo = 33 if f['side'] < 0 or name == 'henrique' else 1      # the solved photo the pose is read from: 33 west, 1 east
    def size(s, k, turn=None):
        """Units -> metres, and how far it is turned outwards (degrees), before body()."""
        s.k = k
        if turn is not None: a = s.spot['side'] * np.radians(turn); c, n = np.cos(a), np.sin(a); s.R = np.array([[c, -n, 0], [n, c, 0], [0, 0, 1]])
        return s
    @property
    def top(s): return (s.spot['head'][2] - s.spot['base']) / s.k      # where the middle of the head has to be, above 0 0 0
    def world(s, p): return s.O + s.k * np.asarray(p, float) @ s.R.T
    def way(s, d): return unit(np.asarray(d, float) @ s.R)      # a direction of the monument (u east, v north, z up) in the figure frame
    def local(s, P): return (np.asarray(P, float) - s.O) @ s.R / s.k
    def ground(s, x, y): P = s.world((x, y, 0)); return float(deck(P[1]) - s.O[2]) / s.k      # height of the ramp under a point
    def px(s, p): return project(cam(s.photo), s.world(p), SIZE[s.photo])[0]      # where a point falls on its photo
    def see(s, px, u):
        """The point on the ray of a pixel of the figure's photo (33 west, 1 east) that is u metres from the monument's axis (west is negative): to read hands and knees off the photo."""
        from curves import on
        return s.local(on(s.photo, px, 'u', u))
    def reach(s, px, c, L, near=True):
        """The point on the ray of a pixel of the figure's photo (33 west, 1 east) that is L away from point c (a knee one thigh from the hip, an elbow one upper arm from the shoulder): the one nearer the camera, or the farther one."""
        from curves import ray
        o, d = ray(s.photo, px); o, d = s.local(o), unit(np.asarray(d) @ s.R); t = (np.asarray(c, float) - o) @ d; h = L * L - ((o + t * d - c) ** 2).sum(); return o + (t + (-1 if near else 1) * np.sqrt(max(h, 0))) * d
    def mark(s, name, px, p): s.marks[name] = (px, np.asarray(p, float))      # pixel on photo 33 (1608 wide) and the point that should be there

    def body(s, hip, dirs, arms, legs, face=FACE, fat=(), sex='male', grow=1.08, pad=.13, reach=(), balls=()):
        """Pose the body (see people.person) and start the fields. dirs = (front, up) for pelvis, spine, chest, neck, head; arms {side: dict(wrist, pole, hand, palm, curl, thumb, girdle)}, legs {side: (ankle, pole, toe)}; side 1 = its left.
        reach = extra points the field has to hold (sword tip, flag); balls = [(centre, radius)] of finer fields besides the head's, for hands that must be crisp: body(..., balls=[(hand place, .12)])."""
        M, s.b, s.W = person(sex, 1., hip, *dirs, arms, legs, face, fat, grow); v = np.vstack([m[0] for m in M] + [np.reshape(reach, (-1, 3))]); s.F = Field(v.min(0) - pad, v.max(0) + pad, s.h / s.k); s.M = M
        s.ball(s.H((0, .085, .0)), .20); [s.ball(c, r) for c, r in balls]      # the head gets a finer field, and so does each of `balls`
        note('fields')
        s.solid(*M[0], .004); note('solid'); s.c = A(*hip); s.skin = [g.d.copy() for g in [s.F] + [q[2] for q in s.fine]]; s.W_ = s.F.like(); s.W_.d[:] = 0      # carve never cuts into the bare body
        for v, f in M[1:]: c = (v.min(0) + v.max(0)) / 2; s.E(c, np.ptp(v, axis=0).max() / 2, .002)      # eyeballs as plain balls: their meshes cost 200 MB as level sets
        return s
    def ball(s, c, r): c = np.asarray(c, float); s.fine.append((c, r, Field(c - r, c + r, s.F.h / 2)))      # a finer field round a head or a hand
    def J(s, n): return s.W(s.b.head_of(n))      # where a bone starts: upperL shoulder, foreL elbow, handL wrist, thighL hip, shinL knee, footL ankle
    def Q(s, n, p): return s.W(s.b.to(n, np.asarray(p, float)))      # a rest-pose point riding on a bone
    def H(s, p): return s.Q('head', s.b.eye + np.asarray(p, float))      # from between the eyes: x to its left, y back, z up
    def tip(s, t): return s.Q('middle3' + t, s.b.bones['middle3' + t][1])
    def fist(s, t): return (s.J('hand' + t) + s.J('middle1' + t)) / 2      # the middle of the back of a hand
    def toe(s, t): return s.Q('foot' + t, s.b.bones['foot' + t][1])
    @property
    def Rh(s): return s.b.rot_of('head')
    # what the cloth helpers of king_jose ask of a field
    def add(s, prim, k=.01, sub=False, disp=None, off=0, m=.05, cells=250000):
        """Field.add on the main and the fine fields, worked in slabs of `cells` voxels: the same result with a tenth of the memory."""
        lo, hi, fn = prim; f4 = np.float32
        for g in [s.F] + [q[2] for q in s.fine]:
            sl, X = g.box(lo, hi, max(m, k * 1.3) + abs(off)); a = g.d[sl]
            if 0 in a.shape: continue
            n = max(1, cells // (a.shape[1] * a.shape[2]))
            for i in range(0, a.shape[0], n):
                x = X[0][i:i + n]; d = fn(x, X[1], X[2]); d, info = d if isinstance(d, tuple) else (d, None); d = d - f4(off)
                if disp: d = d + disp(x, X[1], X[2], info)
                d = d.astype(f4); b = -a[i:i + n] if sub else a[i:i + n]; h = np.maximum(f4(k) - np.abs(b - d), 0) / f4(k); r = np.minimum(b, d) - h * h * f4(k / 4); a[i:i + n] = -r if sub else r
        return s
    def solid(s, v, f, k=.01, band=.05):
        s.F.solid(v, f, k, band)
        for q in s.fine: q[2].solid(v, f, k, min(band, 4 * q[2].h))      # a thin band on the fine fields: a whole body at their voxel size costs hundreds of MB
        return s
    def at(s, p): return s.F.at(p)
    def grad(s, p): return s.F.grad(p)
    def hug(s, p, off=0., toward=None, it=30): return s.F.hug(p, off, toward, it)
    def T(s, p, w, t=None, n=None, k=.015, **kw): return s.add(tube(p, w, t, n), k, **kw)
    def E(s, c, r, k=.015, R=None, **kw): return s.add(ell(c, r, R), k, **kw)
    def layer(s, lo=None, hi=None):
        """An empty copy to shape a thing on its own (cut it, groove it) before it joins the figure with merge. lo, hi = the box it needs: a small one saves memory."""
        L = object.__new__(Fig); L.__dict__.update(s.__dict__); L.skin = L.W_ = None; F = s.F; a = np.zeros(3, int) if lo is None else np.clip(np.floor((np.asarray(lo) - F.lo) / F.h).astype(int), 0, F.n); b = F.n if hi is None else np.clip(np.ceil((np.asarray(hi) - F.lo) / F.h).astype(int) + 1, 0, F.n)
        g = object.__new__(Field); g.lo, g.h, g.n = F.lo + a * F.h, F.h, b - a; g.ax = [x[i:j] for x, i, j in zip(F.ax, a, b)]; g.d = np.full(g.n, 1, np.float32); L.F = g; L.sl = tuple(slice(i, j) for i, j in zip(a, b)); L.fine = [(c, r, q.like()) for c, r, q in s.fine]; return L
    def merge(s, L, k=.008):
        for a, d in zip([s.F.d[L.sl]] + [q[2].d for q in s.fine], [L.F.d] + [q[2].d for q in L.fine]): h = np.abs(a - d); np.subtract(np.float32(k), h, out=h); np.maximum(h, 0, out=h); h *= h; h *= np.float32(.25 / k); np.minimum(a, d, out=a); a -= h      # smooth union, in place
        return s

    # ---- carving from the photo: fold valleys and cloth panels drawn as pixels of the figure's solved photo (or as points of the figure frame) ----
    def ray(s, px):
        """Start and direction, in the figure frame, of the ray of a pixel of the figure's photo."""
        from curves import ray
        o, d = ray(s.photo, px); return s.local(o), unit(np.asarray(d) @ s.R)
    def shoot(s, o, d, far=None):
        """How far along rays (start o, unit direction d, n x 3 each) the stone begins; nan for a miss."""
        o, d = np.atleast_2d(np.asarray(o, float)), np.atleast_2d(np.asarray(d, float)); o, d = np.broadcast_arrays(o, d); F = s.F; lo, hi = F.lo, F.lo + F.h * (F.n - 1)
        with np.errstate(divide='ignore', invalid='ignore'): a, b = (lo - o) / d, (hi - o) / d
        t0 = np.maximum(np.nanmax(np.minimum(a, b), 1), 0); t1 = np.nanmin(np.maximum(a, b), 1); t1 = t1 if far is None else np.minimum(t1, far); out = np.full(len(o), np.nan); ok = np.nonzero(t1 > t0)[0]
        if not len(ok): return out
        m = int((t1[ok] - t0[ok]).max() / (F.h * .8)) + 2
        for j in np.array_split(ok, max(1, len(ok) * m // 400000)):
            t = t0[j, None] + (t1[j] - t0[j])[:, None] * np.linspace(0, 1, m); v = F.at((o[j, None] + t[..., None] * d[j, None]).reshape(-1, 3)).reshape(len(j), m); i = np.argmax(v < 0, 1); has = (v < 0).any(1); r = np.arange(len(j)); p = np.maximum(i - 1, 0)
            f = np.where(i > 0, v[r, p] / np.maximum(v[r, p] - v[r, i], 1e-9), 0); out[j] = np.where(has, t[r, p] + f * (t[r, i] - t[r, p]), np.nan)
        return out
    def polar(s, deg, z, r=.9):
        """A point r from the figure's axis at height z, for hit, carve and lay on sides the photo does not show: 0 = its front, 90 = its left, 180 = its back."""
        a = np.radians(deg); return (s.c[0] + r * np.sin(a), s.c[1] - r * np.cos(a), z)
    def hit(s, p):
        """A point on the present surface. p = a pixel (x, y) of the figure's photo: shot along its ray. p = (x, y, z) in the figure frame: pulled on to the surface when it is close (3 cm), else moved level towards the figure's axis until it meets the stone (see polar)."""
        if len(p) == 2: o, d = s.ray(p); t = s.shoot(o, d)[0]; assert np.isfinite(t), f'{s.name}: pixel {tuple(p)} misses the figure'; return o + t * d
        p = A(*p[:3]); v = s.F.at(p[None])[0]
        if abs(v) < .007: return s.F.hug(p[None], it=8)[0]
        c = A(s.c[0], s.c[1], p[2]); d = unit(c - p); o = p if v > 0 else c - d * 1.5; t = s.shoot(o, d, np.linalg.norm(c - o))[0]; assert np.isfinite(t), f'{s.name}: nothing between {tuple(p.round(2))} and the axis'; return o + t * d
    def shift(s, lo, hi, fn, cells=250000):
        """Add fn(X, Y, Z) to the distances inside a box, in slabs: positive takes stone away (never from the bare body), negative puts stone on."""
        f4 = np.float32
        for j, g in enumerate([s.F] + [q[2] for q in s.fine]):
            sl, X = g.box(lo, hi, 0); a = g.d[sl]
            if 0 in a.shape: continue
            n = max(1, cells // (a.shape[1] * a.shape[2]))
            for i in range(0, a.shape[0], n):
                d = fn(X[0][i:i + n], X[1], X[2]).astype(f4); b = a[i:i + n]; b += d
                if s.skin is not None: k = d > 0; b[k] = np.minimum(b[k], s.skin[j][sl][i:i + n][k])
                if j == 0 and s.W_ is not None: s.W_.d[sl][i:i + n] += d      # what carve and lay moved: finish() gives its slopes more triangles
        return s
    def carve(s, pts, width=.06, depth=.022, taper=.25, bulge=.25, n=4):
        """A fold valley along a line on the present surface: sharp bottom, broad round flanks (a wedge, not a round tube), dying out at both ends. The stone beside it swells by bulge x depth: two valleys leave a taut ridge between them.
        pts = pixels (x, y) of the figure's photo and/or points (x, y, z) of the figure frame (see hit, polar), in order along the valley. width (flank to flank) and depth in figure units, one number or one per point:
        .03 to .095 wide and .014 to .033 deep (12 to 40 cm, 6 to 14 cm on the monument); smaller does not survive the grid and the light mesh. taper = share of the length over which it dies out, or (start, end): 0 lets it run out over a hem."""
        P = []; ok = []
        for p in pts:
            try: P.append(s.hit(p)); ok.append(True)
            except AssertionError as e: print('  carve leaves out:', e, flush=True); ok.append(False)      # a point beside the figure is left out, the rest is carved
        if sum(ok) < 2: return s
        m = len(pts); pick = lambda v: np.broadcast_to(np.asarray(v, float), m)[ok]; P = np.array(P); S = np.column_stack([P, pick(width) / 2, pick(depth)]); m = len(P); S = spline(S, n) if m > 2 else np.linspace(S[0], S[1], 2 * n + 1); P = S[:, :3]
        for _ in range(3): P = P - s.F.grad(P) * np.clip(s.F.at(P), -.012, .012)[:, None]      # the points between lie on the surface too
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); ta, tb = np.broadcast_to(taper, 2); D = S[:, 4] * (smooth(0, ta * L[-1], L) if ta else 1) * (smooth(0, tb * L[-1], L[-1] - L) if tb else 1); lo, hi, fn = tube(P, 2.3 * S[:, 3], None, None, 1, info=True)
        def cut(X, Y, Z):
            d, U = fn(X, Y, Z); hw = np.maximum(U[2], 1e-4) / 2.3; t = (d + U[2]) / hw; return np.interp(U[0], L, D) * (np.clip(1 - t, 0, 1) ** 2 - bulge * np.sin(np.pi * np.clip((t - .7) / 1.6, 0, 1)) ** 2) * (d < .5)
        return s.shift(lo, hi, cut)
    def lay(s, poly, th=.018, fade=(), soft=.06, reach=.08):
        """A panel of cloth (coat front, collar, hem over a knee, cape): the surface inside a polygon is raised by th (.012 to .024: 5 to 10 cm), with a crisp step at its border. A negative th sinks it.
        poly = corners as pixels of the figure's photo (they may lie beyond the outline) or as points of the figure frame (then seen from where the surface faces). fade = numbers of the sides (side i runs from corner i to corner i + 1) that die away softly over `soft` instead of a step: where the panel is one cloth with what lies beside it. reach = how deep behind the surface it works. It dies away where the surface turns away from the viewer (more than about 65 degrees)."""
        if len(poly[0]) == 2: o, d = zip(*[s.ray(p) for p in poly]); o, d = np.array(o), np.array(d); t = s.shoot(o, d); assert np.isfinite(t).any(), f'{s.name}: the whole panel misses the figure'; H = o + np.where(np.isfinite(t), t, np.nanmedian(t))[:, None] * d; w = unit(d.mean(0))
        else: H = np.array([s.hit(p) for p in poly]); w = -unit(s.F.grad(H).mean(0))
        c = H.mean(0); e1 = unit(np.cross(w, UP if abs(w[2]) < .9 else A(1, 0, 0))); e2 = np.cross(w, e1); Q = (H - c) @ np.stack([e1, e2], 1); h = s.F.h; a0, b0 = Q.min(0) - soft * .2 - 2 * h; na, nb = (np.ceil((Q.max(0) + soft * .2 + 2 * h - (a0, b0)) / h) + 1).astype(int)
        ga, gb = np.meshgrid(a0 + h * np.arange(na), b0 + h * np.arange(nb), indexing='ij'); D = s.shoot(c + ga.reshape(-1, 1) * e1 + gb.reshape(-1, 1) * e2 - w * .7, w, 1.4).reshape(na, nb) - .7; D = np.where(np.isfinite(D), D, -9.).astype(np.float32)      # how deep the surface lies, seen along w
        ga, gb = np.gradient(D, h); Wm = smooth(.2, .45, 1 / np.sqrt(1 + ga * ga + gb * gb)).astype(np.float32)      # a surface that turns away from the viewer gets less and less: no ragged steps on the flanks
        zs = D[D > -9]; cs = np.array([c + a * e1 + b * e2 + z * w for a in (a0, a0 + h * na) for b in (b0, b0 + h * nb) for z in (zs.min() - abs(th) - .03, zs.max() + reach)]); f4 = np.float32; e = h; n = len(Q)
        def put(X, Y, Z):
            g = lambda v: (X - f4(c[0])) * f4(v[0]) + (Y - f4(c[1])) * f4(v[1]) + (Z - f4(c[2])) * f4(v[2]); a, b, z = g(e1), g(e2), g(w); ins = np.zeros(a.shape, bool); dc = np.full(a.shape, 9, f4); df = np.full(a.shape, 9, f4)
            for i in range(n):
                (x1, y1), (x2, y2) = Q[i], Q[(i + 1) % n]; ins ^= ((y1 > b) != (y2 > b)) & (a < (x2 - x1) * (b - y1) / (y2 - y1 + 1e-12) + x1); ex, ey = x2 - x1, y2 - y1; q = np.clip(((a - x1) * ex + (b - y1) * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); r = np.hypot(a - x1 - q * ex, b - y1 - q * ey); k = df if i in fade else dc; np.minimum(k, r, out=k)
            wt = np.clip(.5 + np.where(ins, dc, -dc) / e, 0, 1) * (smooth(0, soft, df) if len(fade) else 1); ia = np.clip(np.rint((a - a0) / h).astype(int), 0, na - 1); ib = np.clip(np.rint((b - b0) / h).astype(int), 0, nb - 1); return -th * wt * Wm[ia, ib] * (z < D[ia, ib] + reach)
        return s.shift(cs.min(0), cs.max(0), put)
    def tread(s, px, inset=.45, lift=.15, u=None):
        """Where a foot stands, as an ankle for body(): at the pixel's place along the ramp, `inset` metres inside the ramp's edge (or at u metres from the axis), `lift` units above the ramp (the statues wear big boots with thick soles: the ankle is about 65 cm up; give boot() sole=.07 to fill that). Soles flat on the ramp, no blocks under feet; the ankle mark of the photo should agree within 15 cm."""
        from curves import on
        v = s.O[1]
        for _ in range(4): q = s.spot['side'] * (float(edge(v)) - inset) if u is None else u; v = on(s.photo, px, 'u', q)[1]
        return s.local((q, v, float(deck(v)))) + UP * lift

    def finish(s, tris=14000, share=.28):
        """Mesh, leave out what is hidden, make it light (share of the triangles for head and hands), normals from the fields, shade from the space around."""
        F, hl = s.F, s.F.h; note('before finish'); v, q = F.mesh(); t = tri(q); assert volume(v, t) > 0, 'faces point inwards'; note('mesh')
        inb = lambda p: np.any([np.linalg.norm(p - c, axis=1) < r - 6 * hl for c, r, _ in s.fine], 0); parts = [[v, t, F, tris * (1 - share) / max(1 - inb(v)[t].all(1).mean(), .5)]]; n = []      # head and hands leave the main mesh after it is made light: a border must not fray
        for c, r, g in s.fine: fv, fq = g.mesh(); ft = tri(fq); ft = ft[(np.linalg.norm(fv - c, axis=1) < r - hl / 2)[ft].all(1)]; n.append(len(ft)); parts.append([fv, ft, g, 0])
        for p, m in zip(parts[1:], n): p[3] = tris * share * m / max(sum(n), 1)
        # the stone and the neighbours made before this one, as fields twice as coarse
        E = Field(F.lo - .16, F.lo + F.h * F.n + .16, 2 * hl); N = E.like(); note('fine meshes'); E.solid(v, t, .001, .16); note('E'); X, Y, Z = np.meshgrid(*E.ax[:2], E.ax[2][:1], indexing='ij')
        for i in range(E.n[2]): E.d[:, :, i:i + 1] = np.minimum(E.d[:, :, i:i + 1], air(s.world(np.stack([X, Y, Z + E.ax[2][i]], -1))) / s.k)      # one level at a time: little memory
        lo, hi = s.world(v).min(0) - .7, s.world(v).max(0) + .7
        for f in sorted((HERE / 'cache').glob('fig_*.npz')):
            o = f.stem[4:]
            if o == s.name: continue
            d = np.load(f); hv = d['hv']
            if (hv.max(0) < lo).any() or (hv.min(0) > hi).any(): continue
            E.solid(s.local(hv), d['hf'], .001, .16)
            if o in ORDER and s.name in ORDER and ORDER.index(o) < ORDER.index(s.name): N.solid(s.local(hv), d['hf'], .001, .16)
        # shade: free space at .25, .4 and .6 m along the normal (no shorter reach: the coarse field would draw rings on a sloping cloth)
        V, T_, Nn, off = [], [], [], 0; note('air and neighbours')
        for pv, pt, g, m in parts:
            pt = pt[~((air(s.world(pv)) < -.08) | (N.at(pv) < -.08 / s.k))[pt].all(1)]
            if not len(pt): continue
            if g is F and s.W_ is not None and s.W_.d.any():      # valleys and panel edges: first to three times the triangles, then the weighted collapse
                pv, pt = slim(pv, pt, int(3 * m)); e = 2 * hl; w = 1 + 25 * np.clip(np.linalg.norm([s.W_.at(pv + e * a) - s.W_.at(pv - e * a) for a in np.eye(3)], axis=0) / (2 * e) / .6, 0, 1); pv, pt = thin(pv, pt, int(m), w)
            else: pv, pt = slim(pv, pt, int(m))
            pv, pt = crisp(pv, pt, g)
            note(f'part {len(pv)} corners {len(pt)} triangles of {int(m)}')
            if g is F and s.fine: pv, pt = tidy(pv, pt[~inb(pv)[pt].all(1)]); d = np.min([np.linalg.norm(pv - c, axis=1) - r for c, r, _ in s.fine], 0); pv = pv - F.grad(pv) * (2.5 * hl * smooth(hl, -3 * hl, d))[:, None]      # the coarse skin dives under the fine one where they overlap
            V.append(pv); T_.append(pt + off); Nn.append(g.grad(pv)); off += len(pv)
        v2, t2, nr = np.vstack(V), np.vstack(T_), np.vstack(Nn); ts = np.array([.25, .4, .6]) / s.k; w = np.array([.35, .35, .3]); ao = 1 - sum(wi * np.clip(1 - E.at(v2 + nr * ti) / ti, 0, 1) for wi, ti in zip(w, ts)); tc = .09 / s.k; ao = ao * (.5 + .5 * np.clip(F.at(v2 + nr * tc) / tc, 0, 1))      # and the bottom of a fold is darker: free space 9 cm along the normal, from the fine field
        note('slim'); hv, hf = slim(v, t, 2500); assert np.isfinite(v2).all() and len(t2) <= tris * 1.25, len(t2)
        np.savez_compressed(HERE / f'cache/fig_{s.name}.npz', v=s.world(v2).astype(np.float32), f=t2.astype(np.uint32), n=(nr @ s.R.T).astype(np.float32), ao=np.clip(ao, 0, 1).astype(np.float32), hv=s.world(hv).astype(np.float32), hf=hf.astype(np.uint32))
        return len(t2), len(tri(q))
    def report(s):
        """How far the marked points are from their pixels on photo 33, in cm at the figure."""
        c = cam(s.photo); out = []
        for n, (px, p) in s.marks.items(): P = s.world(p); d = project(c, P, SIZE[s.photo])[0] - px; cm = 100 * np.linalg.norm(P - c[:3]) / (np.exp(c[6]) * SIZE[s.photo][0]); out.append(f'{n} {np.hypot(*d) * cm:.0f} cm ({d[0] * cm:+.0f} right, {-d[1] * cm:+.0f} up)')
        return '; '.join(out)

# ---- helpers: all sizes in units of the figure frame (a person 1.68 tall) ----
def stance(lean=0., head=(0, -1, 0), nod=0., twist=0.):
    """The five (front, up) pairs for Fig.body: the trunk leans forward by `lean` radians (a third at the pelvis, all of it at the chest) and turns by `twist` to its left; the head looks along `head` and nods down by `nod`."""
    def d(a, t): c, n = np.cos(a), np.sin(a); return (np.sin(t) * c, -np.cos(t) * c, -n), (-np.sin(t) * n, -n * np.cos(t), c)
    h = unit(head); return d(lean * .35, 0), d(lean * .7, twist * .5), d(lean, twist), ((h + d(lean, twist)[0]) / 2, d(lean * .8 + nod * .4, twist)[1]), (h - A(0, 0, np.sin(nod)), d(lean * .5 + nod, twist)[1])
def arm(wrist, pole, hand, palm, curl=(.5, .6, .4), thumb=(.5, .5), girdle=.25): return dict(wrist=A(*wrist), pole=pole, hand=hand, palm=palm, curl=curl, thumb=thumb, girdle=girdle)      # one arm for Fig.body
def ring(G, c, axis, r, w, t=None, k=.004, n=12, squash=1.):
    """A closed band round an axis: belt, standing collar, hat brim, wheel. r = its radius, w = half height along the axis, t = half thickness; squash = depth / width of an oval one (its long side lies across the figure)."""
    ax = unit(axis); x = unit(np.cross(ax, (0, 1, .01))); y = np.cross(ax, x); a = np.linspace(0, 2 * np.pi, n + 1); p = A(*c) + r * (np.cos(a)[:, None] * x + squash * np.sin(a)[:, None] * y); return G.add(tube(p, w if t is None else t, w, ax, 3), k)
def eyes(G):
    """Carved eyes: a lid line and a drilled pupil, so they read from below."""
    for e in G.b.eyec: G.T([G.Q('head', e + A(q * .0165, -.0085 - .005 * (1 - q * q), .0015 + .0085 * (1 - q * q))) for q in (-1, -.5, 0, .5, 1)], .0024, None, None, .004); G.E(G.Q('head', e + A(0, -.0150, .0005)), .0034, .003, sub=True)
def hair(G, length=.06, fringe=.03, out=.012, flare=.012, strands=22, depth=.005, front=.05, back=0., seed=0, k=.006):
    """Page cut: thick combed hair that ends `length` below the eye line (.04 at the ears, .10 at the jaw) with a straight fringe `fringe` above it. out = how far it stands off the skull, flare = thicker towards the hem, front = how far behind the eyes the side hair begins (cheek and neck stay free), back = longer at the nape."""
    L = G.layer(G.H((0, .08, 0)) - .3, G.H((0, .08, 0)) + .3); R = G.Rh; B = G.b.big; z = np.array([.07, .055, .02, -.02, -length * .6, -length - back * .5, -length - back]); f = flare * smooth(.04, -length, z); wx = (np.array([.045, .066, .079, .081, .082, .083, .078]) + out + f) * B; wy = (np.array([.04, .08, .098, .100, .098, .094, .086]) + out + f) * B
    yc = .092 + .02 * smooth(-.02, -length - back, z) * (back > 0); L.add(tube([G.H((0, y, q)) for y, q in zip(yc, z)], wx, wy, R[:, 1], 5, info=True), .01, disp=lambda X, Y, Z, U: depth * (.65 + .35 * np.sin(3 * U[1] + seed)) * np.sin(strands * U[1] + 1.3 * np.sin(2 * U[1] + seed)) * smooth(.01, .05, U[0]))
    zc = (fringe - .2) / 2; L.add(tube([G.H((-.25, front - .16, zc)), G.H((.25, front - .16, zc))], (fringe + .2) / 2 * B, .16 * B, R[:, 1]), .004, sub=True); L.add(tube([G.H((0, .06, -length - back - .21)), G.H((0, .06, -.6))], .2, .2), .003, sub=True); return G.merge(L, k)      # the face stays free; the hem is cut straight
def beard(G, length=.05, full=.012, strands=9, depth=.004, k=.008):
    """Short full beard with a moustache, combed down."""
    L = G.layer(G.H((0, 0, -.1)) - .25, G.H((0, 0, -.1)) + .25); R = G.Rh; g = lambda X, Y, Z, U: depth * np.sin(strands * 2 * U[1]); c = G.H((0, .0, -.125 - length * .4)); L.add(tube([G.H((0, -.002, -.10)), G.H((0, -.004, -.13 - length))], .044 + full, .034 + full, R[:, 1], info=True), .01, disp=g)
    for d in (1, -1): L.add(tube([G.H((d * .074, .075, -.045)), G.H((d * .066, .045, -.095)), G.H((d * .04, .008, -.128)), G.H((0, -.004, -.135))], .02 + full, .016 + full, R[:, 0] * d, info=True), .012, disp=g); L.add(tube([G.H((d * .004, -.028, -.072)), G.H((d * .026, -.02, -.082)), G.H((d * .04, -.006, -.10))], [.011, .011, .007], None, None), .006)
    L.add(ell(G.H((0, -.03, -.088)), (.02, .012, .0045), R), .004, sub=True); return G.merge(L, k)      # the mouth stays open in the beard
def trunk(G, hem=.30, grow=.02, flare=(.27, .21), folds=8, depth=.03, belt=True, lean=0., k=.015, top=1., L=None, over=1., flat=False):
    """Tunic body: from the shoulders to `hem` below the hip joints, widening to flare (half width, half depth) at the hem, with a few deep folds below the belt; lean moves the hem forward; over = how much of that length lies on the thighs (0: the legs come out of it). Returns the path. L = a layer to shape it in. flat = the hem is cut straight (a short tunic: without it the hem ends in a round bag, which only a hem in the ramp hides)."""
    if flat and L is None: c = G.J('spine'); L = G.layer(c - (.7, .7, hem + .5), c + (.7, .7, .6)); p = trunk(G, hem, grow, flare, folds, depth, belt, lean, k, top, L, over); L.add(tube([p[-1] - UP * 1.5, p[-1] - UP * 3], 1.5, 1.5), .003, sub=True); G.merge(L, k); return p
    N, C, S, P = G.J('neck'), G.J('chest'), G.J('spine'), G.J('pelvis'); fr = -G.b.rot_of('pelvis')[:, 1]; hp = (G.J('thighL') + G.J('thighR')) / 2; p = [N + (C - N) * (.12 + (1 - top) * .5), (N + C) / 2, C, S, hp, hp - UP * hem * .5 + fr * lean * .5, hp - UP * hem + fr * lean]; g = grow
    w = [.165 + g, .19 + g, .165 + g, .16 + g, .185 + g, (flare[0] + .185 + g) / 2, flare[0]]; t = [.10 + g, .125 + g, .115 + g, .11 + g, .125 + g, (flare[1] + .125 + g) / 2, flare[1]]; s0 = np.linalg.norm(np.diff(p[:5], axis=0), axis=1).sum()
    (L or G).add(tube(p, w, t, fr, 14, info=True), k, disp=lambda X, Y, Z, U: depth * smooth(s0 - .06, s0 + .3, U[0]) * (1 - 2 * np.abs(np.sin(folds / 2 * U[1] + 1.1 * np.sin(U[1] + 1) + .5)) ** .6))      # a few long folds: sharp ridges, broad hollows, deeper towards the hem
    for q in 'LR' if over else '': a, b = G.J('thigh' + q), G.J('shin' + q); u = unit(b - a); n = min(hem, np.linalg.norm(b - a) * .95) * over; (L or G).add(tube([a - u * .05, a + u * n * .5, a + u * n], [.088 + g, .076 + g, .068 + g]), k)      # the cloth lies on a lifted thigh: slim, with a small blend, so that the thigh stays a limb
    for q in 'LR': (L or G).add(tube([(N + C) / 2 + (C - N) * .0, G.J('upper' + q)], [.10 + g, .058 + g]), k)
    if belt: (L or G).add(tube([S + (C - S) * .05 + UP * .022, S + (C - S) * .05 - UP * .022], .172 + g, .126 + g, fr), .003)
    return p
def sleeve(G, t, r=(.064, .056, .044), to=1., cuff=0., hang=0., k=.01, L=None):
    """Sleeve of arm t ('L' or 'R') from the shoulder to the fraction `to` of the forearm; r = radius at shoulder, elbow and end (keep forearm and wrist slim); cuff = a crisp turned band that much thicker; hang = how far the cloth hangs in folds below the elbow."""
    a, b, c = G.J('upper' + t), G.J('fore' + t), G.J('hand' + t); e = b + (c - b) * to; u = unit(e - b); F = L or G; F.add(tube([a, (a + b) / 2, b, (b + e) / 2, e], [r[0], (r[0] + r[1]) / 2, r[1], (r[1] + r[2]) / 2, r[2]]), k)
    if hang: m = b + (e - b) * .35; h = unit(u - UP * (u @ UP) + A(0, 0, 1e-3)); F.add(tube([m + UP * .02, m - UP * hang * .5, m - UP * hang], [.06, .052, .035], [.024, .02, .014], np.cross(h, UP), info=True), k * .6, disp=lambda X, Y, Z, U: .012 * smooth(0, hang * .5, U[0]) * (1 - 2 * np.abs(np.sin(2.5 * U[1] + .4)) ** .6))
    if cuff: F.add(tube([e - u * .04, e], r[2] + cuff), .003)
    return e
def coat(G, hem=.62, gap=(.035, .11), grow=.045, collar=.05, flare=(.30, .24), folds=8, depth=.036, lean=0., sleeves=(.068, .064, .058), to=.9, hang=.09, cuff=.014, k=.006):
    """Long open coat over what is there: hangs to `hem` below the hips, open at the front by gap (half width at the chest, at the hem), with a broad flat collar running down both edges, and wide sleeves."""
    c = G.J('spine'); L = G.layer(c - (.6, .6, hem + .35), c + (.6, .6, .5)); p = trunk(G, hem, grow, flare, folds, depth, False, lean, .015, L=L, over=0); [sleeve(G, t, sleeves, to, cuff, hang, L=L) for t in 'LR']; fr = -G.b.rot_of('pelvis')[:, 1]; cf = -G.b.rot_of('chest')[:, 1]; sd = G.b.rot_of('chest')[:, 0]
    L.add(tube([p[0] + cf * .16 + UP * .05, p[2] + cf * .19, p[4] + fr * .22, p[6] + fr * .30 - UP * .05], [gap[0], gap[0] * 1.3, (gap[0] + gap[1]) / 2, gap[1]], .14, fr), .004, sub=True); G.merge(L, k)
    if collar:
        for d in (1, -1): q = [G.J('neck') - cf * .075 + UP * .035, G.J('neck') + sd * d * .085 + UP * .01, p[1] + sd * d * (gap[0] + collar * .9) + cf * .12, p[2] + sd * d * (gap[0] * 1.3 + collar * .6) + cf * .14]; q = G.hug(q, .012, p[1]); G.add(tube(q, [collar * .8, collar, collar, collar * .45], .013, [G.grad(q[i:i + 1])[0] for i in range(4)]), .003)
    return p
def boot(G, t, top=.85, r=(.078, .068, .058), cuff=.018, band=.09, k=.012, sole=0.):
    """Boot of leg t up to the fraction `top` of the shin, with a turned band at its top and a thick sole; sole = that much more stone under the foot (with G.tread: .07)."""
    kn, an, to = G.J('shin' + t), G.J('foot' + t), G.toe(t); a = an + (kn - an) * top; u = unit(kn - an); G.T([a, (a + an) / 2, an + u * .03], r, k=k); d = unit(to - an); G.T([an - UP * (.012 + sole / 2) + d * -.045, an - UP * (.03 + sole / 2) + d * .07, to - UP * (.004 + sole / 2) + d * .025], [.055, .06, .052], np.array([.06, .05, .036]) + sole / 2, np.cross(d, np.cross(UP, d)), k=k)
    if cuff: G.T([a, a - u * band], r[0] + cuff, k=.003)
def trace(G, panels=(), folds=()):
    """Lay the panels, then carve the valleys, of a figure's lists: panels [(polygon, thickness, fade sides)], folds [(points, width, depth, taper)]; missing numbers take the defaults of G.lay and G.carve."""
    for p in panels: G.lay(*p)
    for f in folds: G.carve(*f)
def falls(G, degs, top, bottom, width=.06, depth=.024, sway=5.):
    """Fold valleys falling down sides the photo does not show: one at each angle of degs (0 = the figure's front, 90 = its left, 180 = its back), from height `top` down to `bottom`, where they run out; sway = how far they swing, in degrees."""
    for i, a in enumerate(degs): G.carve([G.polar(a, top), G.polar(a + sway * (-1) ** i, (top + bottom) / 2), G.polar(a, bottom)], width, depth, (.3, 0))
def stand(G, t, r=.09, k=.01):
    """Not used any more (feet stand on the ramp with G.tread). A low block of stone under a foot above the ramp."""
    a, b = G.J('foot' + t), G.toe(t); m = (a + b) / 2; g = G.ground(m[0], m[1])
    if m[2] - g > .06: G.T([m - UP * .045, (m[0], m[1], g - .03)], [r * 1.1, r * 1.5], [r * .75, r * 1.1], unit(b - a), k=k * 2)
def cloak(G, hem=.9, wide=(.2, .30), folds=6, depth=.018, off=.06, k=.02):
    """Cloak from the shoulders down the back to `hem` below the neck."""
    N = G.J('neck'); bk = G.b.rot_of('chest')[:, 1]; p = [N + bk * (off * .6) - UP * .03, N + bk * off - UP * hem * .35, N + bk * (off + .03) - UP * hem * .7, N + bk * (off + .05) - UP * hem]
    return G.add(tube(p, [wide[0], (wide[0] + wide[1]) / 2, wide[1], wide[1]], [.05, .06, .06, .05], bk, info=True), k, disp=lambda X, Y, Z, U: depth * smooth(.1, .4, U[0]) * np.sin(folds * U[1]) * (np.cos(U[1]) > -.2))
def sword(G, top, tip, across, w=.026, guard=.10, grip=.10, t=.008, k=.004):
    """Straight sword from the top of its pommel to the point; across = the direction of the cross guard."""
    top, tip = A(*top), A(*tip); d = unit(tip - top); x = unit(np.asarray(across, float) - d * (np.asarray(across, float) @ d)); g = top + d * (grip + .03); G.E(top + d * .02, .024, k); G.T([top + d * .03, g], .015, k=k); G.T([g - x * guard, g, g + x * guard], [.011, .016, .011], k=k); G.T([g, g + (tip - g) * .9, tip], [w, w * .85, .006], [t, t, .004], np.cross(d, x), k=k)
def scroll(G, a, b, r=.03, k=.006):
    """A rolled sheet from a to b."""
    a, b = A(*a), A(*b); d = unit(b - a); G.T([a, b], r, k=k); [G.E(e, r * .55, .003, sub=True) for e in (a - d * r * .2, b + d * r * .2)]
def flag(G, foot, top, out, drop=.5, r=.016, th=.012, seed=0, k=.006):
    """A pole from foot to top with a flag hanging from the top: out = where its far upper corner is, drop = its height."""
    foot, top, out = A(*foot), A(*top), A(*out); G.T([foot, top], r, k=k); G.E(top, r * 1.6, k); n = 4; rows = [[top - UP * drop * i / 3 + (out - top) * j / (n - 1) - UP * .03 * j * i / 3 for j in range(n)] for i in range(4)]; return cloth(G, rows, th, folds=4, amp=.03, width=.08, seed=seed, k=k)
def lames(G, p, r, step=.05, depth=.012, k=.008):
    """Armour of overlapping plates along a path (shoulder, arm, skirt of plates): r = radius or (half width, half depth, normal)."""
    w, t, n = r if isinstance(r, tuple) else (r, None, None); return G.add(tube(p, w, t, n, info=True), k, disp=lambda X, Y, Z, U: -depth * ((U[0] / step) % 1))
def mail(G, p, w, t=None, n=None, ring=.022, depth=.004, k=.01):
    """Chain mail along a path: rows of small waves."""
    return G.add(tube(p, w, t, n, info=True), k, disp=lambda X, Y, Z, U: depth * np.sin(U[0] * 2 * np.pi / ring) * np.sin(U[1] * np.round(2 * np.pi * np.maximum(U[2], .02) / ring) + np.pi * np.round(U[0] / ring)))
def plate(G, grow=.022, k=.02):
    """Breast and back plate with a ridge down the middle, and a waist band."""
    N, C, S = G.J('neck'), G.J('chest'), G.J('spine'); fr = -G.b.rot_of('chest')[:, 1]; g = grow; G.T([N + (C - N) * .22, (N + C) / 2, C + (N - C) * .1, S], [.15 + g, .185 + g, .165 + g, .14 + g], [.10 + g, .13 + g, .125 + g, .105 + g], fr, k); G.T([N + (C - N) * .3 + fr * (.105 + g), (N + C) / 2 + fr * (.135 + g), C + fr * (.12 + g), S + fr * (.10 + g)], .012, k=.02); G.T([S + UP * .02, S - UP * .02], .15 + g, .115 + g, fr, .004)
    for q in 'LR': G.E(G.J('upper' + q) + UP * .01, (.085 + g, .085 + g, .075 + g), k)

def main():
    a = sys.argv[1:]; opt = {a[i][2:]: float(a[i + 1]) for i in range(len(a) - 1) if a[i].startswith('--')}; names = [n for i, n in enumerate(a) if not n.startswith('--') and not (i and a[i - 1].startswith('--'))]; mods = []
    for m in FILES:
        if (HERE / f'{m}.py').exists(): mods.append(importlib.import_module(m))
    for n in names[:1]:
        t0 = time.time(); fn = next(getattr(m, n) for m in mods if hasattr(m, n)); G = Fig(n, opt.get('h', .025)); fn(G); k, raw = G.finish(int(opt.get('tris', 24000 if n == 'henrique' else getattr(fn, 'tris', 14000))))
        assert guard.taken() < 1, 'over 1 GB: smaller layers, or --h .03'
        print(f'{n}: {k} triangles (from {raw}), scale {G.k:.2f}, {time.time() - t0:.0f} s, {guard.taken() * 1e3:.0f} MB | {G.report()}', flush=True)
    if len(names) > 1: import os; os.execv(sys.executable, [sys.executable, __file__] + names[1:] + [x for x in a if x not in names])      # the next figure in a fresh process: one at a time, memory given back
if __name__ == '__main__': main()
