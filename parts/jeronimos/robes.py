# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone saints for the portals: CC0 base bodies (parts/statues/body.py), posed, dressed in cloth that hangs, hair and beard carved as locks, then one closed stone skin.
python3 tools/slot.py blender -b --factory-startup -P parts/jeronimos/robes.py -- [peter,paul]       poses the bodies (cache/robes/<name>_body.npz), all without names; needed again only when a pose or a face changes
R="uv run -q --python 3.13 --with numpy==2.3.4 --with scipy --with fast-simplification --with pillow python parts/jeronimos/robes.py"      no queue, about a minute and under 2 GB each
$R peter      cloth, stone, hair -> figs/<name>.npz (v, f, shade in three levels, 0 the finest; 1 unit tall, o out of the wall, y right, z up) and a picture in cache/robes/
$R peter --keep      with the cloth of the last run (cache/robes/<name>_cloth.npz), for work on heads, hands and things
Life size while working: metres, facing -Y, +X the figure's own left (the viewer's right), soles at z 0. Faces are invented."""
import sys; sys.path.insert(0, __file__.rsplit('/', 3)[0] + '/tools')
import math, pathlib
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE), str(HERE.parent / 'statues')]
try: import bpy
except ImportError: bpy = None; import guard; sys.path.append('/Applications/Blender.app/Contents/Resources/5.3/python/lib/python3.13/site-packages')      # openvdb
import numpy as np
from body import Body, Frozen, body, ik, rot, basis, SIDE
from sdf import Field, V, unit, smooth, spline, tube, ell
from robes_list import FIGS
OUT, WORK = HERE / 'figs', HERE / 'cache/robes'

# --- meshes
def tri(q): q = np.asarray(q); return q if q.shape[1] == 3 else np.vstack([q[:, :3], q[:, [0, 2, 3]]])
def compact(v, f): u, i = np.unique(f, return_inverse=True); return v[u], i.reshape(np.shape(f))
def rims(f):
    """Open edges of a mesh, in the direction their face runs."""
    f = np.asarray(f); e = np.vstack([np.stack([f[:, i], f[:, (i + 1) % f.shape[1]]], 1) for i in range(f.shape[1])]); k = np.sort(e, 1); _, i, n = np.unique(k[:, 0].astype(np.int64) << 32 | k[:, 1], return_index=True, return_counts=True); return e[i[n == 1]]
def without(v, f, gone):
    """A closed skin with some points taken away, the holes closed again round their middle."""
    f = f[~gone[f].any(1)]; e = rims(f); nxt = dict(map(tuple, e)); v = list(v); more = []
    while nxt:
        a, b = nxt.popitem(); ring = [a, b]
        while ring[-1] in nxt: ring.append(nxt.pop(ring[-1]))
        c = len(v); v.append(np.mean([v[i] for i in ring], 0)); more += [(ring[(i + 1) % len(ring)], ring[i], c) for i in range(len(ring))]
    return np.array(v), np.vstack([f, more]) if more else f
def biggest(v, f):
    p = np.arange(len(v))
    while True:
        m = p[f].min(1); q = p.copy(); [np.minimum.at(q, f[:, i], m) for i in range(f.shape[1])]; q = q[q]
        if (q == p).all(): break
        p = q
    l = p[f[:, 0]]; u, n = np.unique(l, return_counts=True); return compact(v, f[l == u[n.argmax()]])
def normals(v, f):
    t = tri(f); c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = np.zeros_like(v); [np.add.at(n, t[:, i], c) for i in range(3)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def thick(v, f, th):
    n = normals(v, f); N = len(v); t = tri(f); e = rims(f); return np.vstack([v + n * th, v - n * th]), np.vstack([t, t[:, ::-1] + N, np.stack([e[:, 1], e[:, 0], e[:, 0] + N], 1), np.stack([e[:, 1], e[:, 0] + N, e[:, 1] + N], 1)])
def blur(d, n=1):
    for _ in range(n):
        for a in range(3): p = np.pad(d, [(1, 1) if i == a else (0, 0) for i in range(3)], 'edge'); s = lambda k: p[tuple(slice(k, k + d.shape[a]) if i == a else slice(None) for i in range(3))]; d = (s(0) + 2 * s(1) + s(2)) / 4
    return d
def iso(f, r):
    """The surface r outside the field, as a mesh."""
    g = f.like(); g.d = f.d - np.float32(r); return g.mesh()

def around(n, e): from scipy.sparse import coo_matrix; return coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr()
def edges(f): e = np.sort(np.vstack([f[:, [i, (i + 1) % f.shape[1]]] for i in range(f.shape[1])]), 1); return np.unique(e, axis=0)
def clean(f, n=3):
    """Takes off the corner squares that stick out of a rim, or the hem would be a staircase."""
    for k in range(9): e = np.sort(np.stack([f[:, [i, (i + 1) % 4]] for i in range(4)], 1), 2); key = e[..., 0] * (f.max() + 1) + e[..., 1]; _, i, c = np.unique(key, return_inverse=True, return_counts=True); f = f[(c[i.reshape(key.shape)] == 1).sum(1) < (2 if k < n else 3)]
    return f

# --- cloth
def fall(name, x, f, form, pin, wide, time=1.1, sub=14, sharp=2.6, floor=0.):
    """Cloth hung on a distance field: every thread keeps its length, threads that run level are `wide` longer than what they cover, upright ones hardly: folds that hang. Then ridges and valleys a little sharper than cloth, as a chisel leaves them."""
    n = len(x); e = edges(f); d = np.vstack([f[:, [0, 2]], f[:, [1, 3]]]); A = around(n, e); q = []      # bending: a point and the one after the next in the same row
    side = {}; [side.setdefault((min(a, b), max(a, b)), []).append(i) for i, g in enumerate(f) for a, b in zip(g, np.roll(g, -1))]
    for (a, b), g in side.items():
        if len(g) == 2: P, Q = f[g[0]], f[g[1]]; i, j = list(P).index(a), list(Q).index(a); o = lambda R, k, z: R[(k - 1) % 4] if R[(k + 1) % 4] == z else R[(k + 1) % 4]; q.append((o(P, i, b), o(Q, j, b)))
    b = np.array(q); P = np.vstack([e, d, b]); K = np.r_[np.full(len(e), 1.), np.full(len(d), .30), np.full(len(b), .22)]; t = x[P[:, 0]] - x[P[:, 1]]; L = np.linalg.norm(t, axis=1) + 1e-9; med = np.median(L[:len(e)]); L[:len(e)] = np.maximum(L[:len(e)], .5 * med); L *= 1 + (wide[P].mean(1) if np.ndim(wide) else wide) * (1 - np.abs(t[:, 2]) / L) ** .7 * (1 - pin[P].mean(1)) + .02
    from scipy.sparse import coo_matrix
    free = 1 - pin; w = free[P]; tot = np.maximum(w.sum(1), 1e-3); m = len(P); I = np.arange(m); up = coo_matrix((np.r_[w[:, 0] / tot, -w[:, 1] / tot], (np.r_[P[:, 0], P[:, 1]], np.r_[I, I])), shape=(n, m)).tocsr(); cnt = np.maximum(abs(up) @ K, .3)[:, None]; free = free[:, None]
    r = np.random.default_rng(len(name)); v = np.zeros_like(x); x0 = x.copy(); x = x + r.normal(0, .002, x.shape) * free; h = 1 / 60 / sub; g = V(0, 0, -9.8); steps = int(time * 60 * sub)
    for k in range(steps):
        o = x; x = x + free * (h * v + h * h * g); grow = min(1., k / steps * 4)      # the extra comes in during the first quarter, or it crumples
        for _ in range(2): t = x[P[:, 0]] - x[P[:, 1]]; l = np.linalg.norm(t, axis=1); Lk = L * (.80 + .20 * grow); x = x + up @ (t / (l[:, None] + 1e-9) * (K * (Lk - l) * np.where((I >= len(e)) & (l > Lk), .3, 1))[:, None]) / cnt * 1.3
        if k % 2 == 0:
            c = form.at(x); i = np.flatnonzero((c < .012) & (free[:, 0] > 0))
            if len(i): N = form.grad(x[i]); x[i] += N * (.012 - c[i])[:, None]; t = x[i] - o[i]; x[i] -= .35 * (t - (t * N).sum(1)[:, None] * N)
            i = x[:, 2] < floor + .010; x[i, 2] = floor + .010; x[i, :2] = o[i, :2]
        v = (x - o) / h * (1 - 2.5 * h); sp = np.linalg.norm(v, axis=1, keepdims=True); v *= np.minimum(1, 4 / np.maximum(sp, 1e-9))
    l = np.linalg.norm(x[e[:, 0]] - x[e[:, 1]], axis=1) / L[:len(e)]; print(f'{name}: {n} points, stretch {np.median(l):.2f} (95 %: {np.quantile(l, .95):.2f}), moved {np.linalg.norm(x - x0, axis=1).max():.2f} m at most', flush=True); deg = np.maximum(A.sum(1).A1 if hasattr(A.sum(1), 'A1') else np.asarray(A.sum(1)).ravel(), 1)[:, None]
    def soft(p, c):
        for _ in range(c): p = .5 * p + .5 * (A @ p) / deg
        return p
    x = soft(x, 1); off = x - soft(x, 12); x = x + off * np.minimum(sharp - 1, .022 / np.maximum(np.linalg.norm(off, axis=1, keepdims=True), 1e-9)); x = soft(x, 1); R = around(n, np.sort(rims(f), 1)); dr = np.asarray(R.sum(1)).ravel(); on = dr > 0
    for _ in range(10): x[on] = (.4 * x + .6 * (R @ x) / np.maximum(dr, 1)[:, None])[on]      # hems as one clean line
    return x

# --- the figure
def pose(b, F):
    b.fat('spine', 1.12, 1.08); b.fat('neck', *((.90, .92) if F.get('sex') else (1.12, 1.08))); b.fat('hand', 1.12); b.fat('fore', 1.10); b.soften(.8) if F.get('sex') else None; b.face(**(dict(nose=.9, big=1.25, bone=.006, hollow=.006, socket=.007, brow=.006, fold=.005, chin=.003, cord=.005) if F.get('beard') else dict(nose=.6, big=1.05, bone=.002, hollow=.002, socket=.004, brow=.002, cord=.002)))      # hard faces only behind beards: the furrows make a snout of a bare mouth; b.grow(F.get('grow', 1.10))
    k = F.get('knee', 1); kneel = F.get('kneel'); hips = F.get('hips', (.47 if kneel else .835)); b.at = V(-.03 * k, 0, hips) + V(*F.get('at', (0, 0, 0)))
    up = lambda tilt, side, turn: rot((0, 0, 1), math.radians(turn)) @ rot((0, 1, 0), math.radians(side)) @ rot((1, 0, 0), math.radians(tilt))
    T = F.get('trunk', (3, 3 * k, 0)); b.set('pelvis', up(0, 4 * k, F.get('hipturn', 0))); b.set('spine', up(T[0] * .5, -T[1] * .3, T[2] * .5)); b.set('chest', up(T[0], -T[1], T[2])); h = F.get('head', (4, 0, 0)); b.set('neck', up((T[0] + h[0]) * .5, h[1] * .5, (T[2] + h[2]) * .5)); b.set('head', up(*h))
    for d, t in SIDE.items():
        bent = d == k
        if kneel: hip = b.head_of('thigh' + t); one = kneel == 'one' and bent; knee = hip + V(d * .02, -.40, .04) if one else V(hip[0] + d * .03, hip[1] - .15, .06); ankle = V(knee[0], knee[1] + .02, .09) if one else V(knee[0], knee[1] + .40, .08); toe = V(0, -1, -.2) if one else V(0, 1, -.30)      # the back of the foot on the ground
        else: ankle = V(d * .10 + (.05 * d if bent else 0), -.10 if bent else .03, .072); knee, ankle = ik(b.head_of('thigh' + t), ankle, b.len('thigh' + t), b.len('shin' + t), V(d * .25, -1, 0)); toe = V(d * .35, -1, -.25)
        up_ = V(0, -1, .3) if kneel else V(0, -1, 0); hip = b.head_of('thigh' + t); b.long['thigh' + t] = np.linalg.norm(knee - hip) / b.len('thigh' + t); b.aim('thigh' + t, unit(knee - hip), V(0, -1, 0), up_, 1.); b.long['shin' + t] = np.linalg.norm(ankle - knee) / b.len('shin' + t); b.aim('shin' + t, unit(ankle - knee), V(0, -1, 0), V(0, -.3, 1) if kneel and not bent else up_, 1.); b.G['foot' + t] = basis(unit(toe), V(0, -.3, -1) if kneel and toe[1] > 0 else V(0, .3, 1)) @ basis(V(0, -1, 0), V(0, 0, 1)).T
        a = dict(F['arms'][d]); b.arm(d, a.pop('wrist'), a.pop('pole', (d * .8, .5, -1)), **{**dict(hand=(-d, -.4, .2), palm=(0, 1, .1), curl=(.35, .5, .4), thumb=(.4, .3), girdle=.3), **a})
def dress(b, F, skin):
    """Gown and cloak: hulls round the body, cut open and dropped."""
    v, f = skin; W = b.W3; hand, fore, upper, skull, foot = (W[:, i] for i in range(5)); nk = b.head_of('neck'); up = unit(b.head_of('head') - nk); hip = b.head_of('pelvis'); chest = b.head_of('chest'); hemz = F.get('hem', .10); lo, hi = v.min(0) - .22, v.max(0) + .2; lo[2] = b.floor - .05; g = .017; sheets = []
    off = lambda P: np.linalg.norm(P - nk - ((P - nk) @ up)[:, None] * up, axis=1); high = lambda P: (P - nk) @ up; pt = lambda k: b.head_of(k)
    from scipy.spatial import cKDTree
    far = lambda P, m, r: cKDTree(v[m]).query(P, distance_upper_bound=r)[0] > r * .999
    trunk = without(v, f, (skull > .6) | (hand > .3) | (upper + fore > .5) | (foot > .5)); leg = v[(hand + fore + upper + skull < .1) & (v[:, 2] < hip[2] + .02)]
    def skirt(q, more, flare):      # one bell round both legs, never narrower further down
        z = np.linspace(hip[2] - .02, -.04, 9); C, X, Y = [], [], []; back = F.get('kneel')
        for a in z: p = leg[np.abs(leg[:, 2] - a) < .06]; p = p if len(p) else leg; lo_, hi_ = np.quantile(p[:, :2], .02, 0), np.quantile(p[:, :2], .98, 0); C.append([*(lo_ + hi_) / 2, a]); X.append((hi_ - lo_)[0] / 2); Y.append((hi_ - lo_)[1] / 2)
        s = (hip[2] - z) * flare + more; C = np.array(C); q.add(tube(C, np.maximum.accumulate(X) + s, np.maximum.accumulate(Y) + s, (0, -1, 0), 4), .07, m=.12)
    def tubes(q, r, ks=('L', 'R')): [q.add(tube([pt('upper' + t), pt('upper2' + t), pt('fore' + t), pt('fore2' + t), pt('hand' + t)], r), .03, m=.10) for t in ks]
    q = Field(lo, hi, g); q.solid(*trunk, band=.12); q.d = blur(q.d - np.float32(.020), 3); skirt(q, .025, F.get('flare', .07)); tubes(q, F.get('sleeve', [.075, .074, .076, .080, .092])); q.d = blur(q.d); P, Q = q.mesh()
    keep = ~((high(P) > .005) & (off(P) < .14)) & (P[:, 2] > hemz + .05) & far(P, hand > .5, F.get('cuff', .060)); Q = clean(Q[keep[Q].all(1)]); P, Q = biggest(P, Q); form = Field(lo, hi, .014); form.solid(v, f, band=.08); pin = np.clip((high(P) + .055) / .03, 0, 1) * (off(P) < .17)
    r = np.hypot(P[:, 0] - hip[0], P[:, 1] - hip[1]); wide = np.where((P[:, 2] < hip[2] + .12) & (r < .45), F.get('full', .32), .16)
    if F.get('belt'): c = np.hypot(P[:, 0] - hip[0], (P[:, 1] - hip[1])) + 1e-9; k = np.exp(-((P[:, 2] - F['belt']) / .05) ** 2) * (r < .26); P[:, :2] = P[:, :2] + (hip[:2] + (P[:, :2] - hip[:2]) * (.165 / c)[:, None] - P[:, :2]) * (k * (c > .165))[:, None]; pin = np.maximum(pin, (np.abs(P[:, 2] - F['belt']) < .012) & (r < .26))
    S = fall('gown', P, Q, form, pin.astype(float), wide, floor=b.floor); sheets.append((S, Q))
    if F.get('mantle'):
        M = F['mantle']; form = Field(lo, hi, .012); form.solid(v, f, band=.08); form.solid(*thick(S, Q, .010), k=.006, band=.08); q = Field(lo, hi, g); q.solid(*trunk, band=.12); q.d = blur(q.d - np.float32(.055), 3); skirt(q, .065, F.get('flare', .07) + .02); arms = q.like(); [arms.add(tube([pt('upper' + t), pt('upper2' + t), pt('fore' + t)], [.105, .108, .112]), .03, m=.12) for t in 'LR']; q.merge(arms, .06); z = q.ax[2]; run = q.d.copy(); [np.minimum(run[:, :, i], run[:, :, i + 1] + np.float32(.10 * g), out=run[:, :, i]) for i in range(len(z) - 2, -1, -1)]; w = smooth(chest[2] + .10, chest[2] - .15, z).astype('f4'); q.d = blur(np.minimum(q.d, run + (1 - w) * .3), 3); P, Q = q.mesh()
        a = np.arctan2(P[:, 0] - nk[0], -(P[:, 1] - hip[1])); k = M.get('side', 1); x = P[:, 0] * k; line = np.interp(x, [-.30, .28], M['line']) if M.get('across') else np.full(len(P), -1.); zz = [hemz, hip[2] + .1, chest[2] + .25, nk[2]]
        gap = np.interp(P[:, 2], zz, M.get('open', (.75, .55, .35, .45))); keep = ((np.abs(a) > gap) | (P[:, 2] < line)) & ~((high(P) > .0) & (off(P) < .13)) & (P[:, 2] > M.get('hem', .14) + .05 + M.get('slant', 0) * x) & far(P, (fore > .5) | (hand > .5), .085); Q = clean(Q[keep[Q].all(1)]); P, Q = biggest(P, Q)
        pin = np.clip((high(P) + .075) / .03, 0, 1) * (off(P) < .21)
        for p, r in M.get('held', []): pin = np.maximum(pin, np.linalg.norm(P - V(*p), axis=1) < r)
        S = fall('mantle', P, Q, form, pin.astype(float), M.get('full', .26), floor=b.floor); sheets.append((S, Q))
    return sheets
def stone(b, F, skin, eyes, sheets):
    """Everything as one closed skin, narrow gaps filled as a mason leaves them."""
    v, f = skin; allv = np.vstack([v] + [s for s, _ in sheets]); lo, hi = allv.min(0) - .06, allv.max(0) + .06; lo[2] = b.floor - .03; q = Field(lo, hi, .0062); q.solid(*without(v, f, (b.W3[:, 3] > .6) | (b.W3[:, 0] > .6)), .004); th = F.get('thick', .011)
    for s, e in sheets: q.solid(*thick(s, e, th), k=.010, band=.03)
    r = .011; w = iso(q, r); c = Field(lo, hi, .0062); c.solid(w[0], tri(w[1]), band=.04); c.d += np.float32(r); c.d = blur(np.minimum(c.d, q.d)); c.d = np.maximum(c.d, np.float32(b.floor) - c.ax[2][None, None]); return c
def head(b, F, skin, eyes):
    """The head on a finer grid, with hair and beard as locks."""
    R = b.rot_of('head') ; e = b.to('head', b.eye); k = b.big; H = lambda x, y, z: e + R @ V(x, y, z) * k; c = H(0, .06, -.03); w = max(k / 1.1, 1); q = Field(c - V(.17, .19, .29) * w, c + V(.17, .20, .32 if F.get('hat') == 'mitre' else .22) * w, .0029 * w); v, f = skin; q.solid(v, f, .002)
    for a, g in eyes:      # the ball and two carved lids, heavier than life or they vanish in the shadow of the brow
        q.solid(a, g, .002); m = (a.min(0) + a.max(0)) / 2; o = np.ptp(a, 0).min() / 2
        for up, w in ((.55, .0030), (-.42, .0022)): q.add(tube([m + R @ V(math.sin(t) * math.cos(u), -math.cos(t) * math.cos(u), math.sin(u)) * o * 1.10 for t in np.linspace(-.95, .95, 7) for u in [up * math.cos(t / .95 * math.pi / 2) - .05]], [w * k * j for j in (.5, .9, 1, 1, 1, .9, .5)]), .001)
    r = np.random.default_rng(F.get('seed', 1)); hair, beard, hat = F.get('hair', 'long'), F.get('beard'), F.get('hat'); lock = lambda pts, w, t=None, kk=.004: q.add(tube([H(*p) for p in pts], np.asarray(w) * k, np.asarray(t if t is not None else np.asarray(w) * .75) * k, R @ V(0, -1, 0)), kk)
    cap = lambda s=1.: q.add(ell(H(0, .088, .040), V(.083, .108, .090) * k * s, R), .008)
    side = lambda s, w: (s * w)
    if hair in ('long', 'bob'):
        cap(); L = .20 if hair == 'long' else .085
        for s in (-1, 1):
            q.add(ell(H(s * .078, .070, -.32 * L + .035), V(.017, .058, .035 + L * .42) * k, R), .012)
            for i in range(12):      # from the parting over the temple, past the ear, down to the shoulder
                t = i / 11; ph = r.uniform(0, 6); am = r.uniform(.006, .011); y0 = .012 + .130 * t; yd = .012 + .130 * t; L_ = L * r.uniform(.85, 1.1); pts = [(s * .006, y0 + .010, .132 - .09 * (t - .45) ** 2), (s * .054, y0 + .002, .115 - .08 * (t - .45) ** 2), (s * .080, yd - .006, .055), (s * .089, yd + .004, .0)]
                n = 5; pts += [(s * (.089 - .010 * j / n) + am * math.sin(ph + 2.1 * j), yd + .010 + am * math.cos(ph + 2.1 * j), -L_ * j / n) for j in range(1, n + 1)]; w = np.interp(np.linspace(0, 1, len(pts)), [0, .3, .8, 1], [.007, .0118, .0112, .004]); lock(pts, w * r.uniform(.85, 1.2), None, .003)
        if hair == 'long': q.add(ell(H(0, .130, -.09), V(.066, .032, .10) * k, R), .012)
    elif hair == 'curls':
        cap(1.035); n = 230; g = math.pi * (3 - 5 ** .5)
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; a = g * i; p = V(math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z) * V(.084, .108, .092) + V(0, .088, .040)
            if (p[1] < .012 and p[2] < .082 - .25 * abs(p[0])) or p[2] < -.045 or (p[1] < .05 and p[2] < .0): continue
            u = unit((p - V(0, .088, .04)) / V(.084, .108, .092) ** 1); t1 = unit(np.cross(u, r.normal(size=3))); t2 = np.cross(u, t1); A = r.uniform(0, 6); rr = r.uniform(.010, .0155); lock([p + (t1 * math.cos(A + j * 1.25) + t2 * math.sin(A + j * 1.25)) * rr * (1 - j * .13) + u * (.003 + .0025 * j) for j in range(6)], np.linspace(.0075, .0045, 6), None, .0015)
    elif hair == 'bald':      # a wreath of short waves from temple to temple round the back
        for row in (0, 1, 2):
            for x in np.linspace(-1.95, 1.95, 21): u = x + r.uniform(-.05, .05) + .05 * row; h = .040 - .026 * row - .012 * (abs(x) > 1.6); g = lambda d, z, e=0.: (( .078 + e) * math.sin(u + d), .088 + (.098 + e) * math.cos(u + d), z); lock([g(0, h + .012, -.006), g(.05, h, .004), g(.0, h - .014, .006), g(-.09, h - .024, .002)], [.005, .0105, .0105, .004], None, .005)
    if beard:
        L = dict(short=.045, long=.13, forked=.12)[beard]; q.add(ell(H(0, .004, -.095), V(.052, .036, .040 + .2 * L) * k, R), .010)
        for row, (n, z0, y0, l) in enumerate(((13, -.062, .000, .75), (11, -.085, -.012, .9), (7, -.098, -.021, 1.))):
            for a in np.linspace(-1, 1, n):
                ph = r.uniform(0, 6); am = r.uniform(.003, .007) * (1 + L * 5); ex = .025 * np.sign(a) if beard == 'forked' else 0; p0 = V(.070 * math.sin(a * 1.35), y0 + .062 * (1 - math.cos(a * 1.35)) - .016, z0 + .022 * a * a); p1 = V(.030 * a + ex, -.020 - .006 * row + .015 * abs(a), -.112 - L * l * (1 - .45 * a * a) * r.uniform(.9, 1.1)); m = 6
                lock([p0 + (p1 - p0) * j / m + V(am * math.sin(ph + 1.9 * j), -.012 * math.sin(math.pi * j / m), 0) * min(j, 2) / 2 for j in range(m + 1)], np.interp(np.linspace(0, 1, m + 1), [0, .3, .75, 1], [.006, .0095, .0085, .003]) * r.uniform(.9, 1.2), None, .0025)
        for s in (-1, 1): [lock([(s * .003, -.032 - .001 * i, -.058 - .004 * i), (s * .016, -.032, -.062 - .005 * i), (s * .031, -.024, -.074 - .006 * i), (s * .040, -.016, -.096 - .008 * i)], [.003, .0056, .0052, .0025], None, .002) for i in range(2)]
    if hat == 'veil':      # wimple: cloth under the chin and down to the breast
        for i, (y, z, a, b_) in enumerate(((.050, -.098, .066, .060), (.052, -.120, .066, .062), (.056, -.150, .078, .072), (.050, -.185, .100, .086))): q.add(ell(H(0, y, z), V(a, b_, .020) * k, R), .014); q.add(tube([H((a + .002) * math.sin(x), y - (b_ + .002) * math.cos(x), z + .010 * math.cos(x) - .004 * i) for x in np.linspace(-1.6, 1.6, 13)], .006 * k), .005)
    if hat == 'veil' or hat == 'hood':
        w = .011 if hat == 'veil' else .017; n, m = 60, 34; ph = r.uniform(0, 6); rows = []
        for t in np.linspace(0, 1, m):      # over the crown, close at the temples, wider on the shoulders, folds growing downwards
            z = .146 - .34 * t ** 1.15; R_ = .003 + .099 * math.sqrt(1 - (1 - min(t / .38, 1)) ** 2) + .050 * smooth(.55, 1, t); g = smooth(.25, .8, t); rows.append([H(q_ * math.sin(x), .090 + q_ * 1.10 * math.cos(x) - .012 * t, z + .006 * math.cos(x)) for x in np.linspace(-1, 1, n) * np.interp(t, [0, .20, .28, .5, 1], [3.14, 3.14, 2.62, 2.25, 2.35]) for q_ in [R_ + g * (.010 * math.sin(6 * x + 2.5 * t + ph) + .005 * math.sin(13 * x + ph)) - .008 * (abs(x) > 2.1) * g]])
        P = np.array(rows).reshape(-1, 3); i = np.arange(m * n).reshape(m, n); Q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); q.solid(*thick(P, Q, w * k / 2 + .002), k=.006, band=.02); e = [x for x, t in zip(rows, np.linspace(0, 1, m)) if t > .22]; q.add(tube([x[0] for x in e[::-1]] + [x[-1] for x in e], .0085 * k), .004)      # turned hem round the face
    if hat == 'crown':
        a = np.linspace(0, math.tau, 25); ring = lambda z, rr, w: q.add(tube([H(rr * math.sin(x), .088 + rr * 1.2 * math.cos(x), z + .010 * math.cos(x)) for x in a], w * k), .002); ring(.080, .095, .006); ring(.094, .095, .0095); ring(.108, .095, .005)
        for x in np.arange(8) * math.tau / 8: p = lambda dx, z, rr=.097: H(rr * math.sin(x + dx), .088 + rr * 1.2 * math.cos(x + dx), z); lock_ = lambda A, w: q.add(tube(A, np.asarray(w) * k), .002); lock_([p(0, .106), p(0, .135), p(0, .158)], [.007, .008, .004]); [lock_([p(0, .128), p(s * .13, .140), p(s * .20, .132)], [.006, .006, .004]) for s in (-1, 1)]
    if hat == 'mitre':
        for s in (-1, 1):      # two stiff pointed plates, bent round the head
            P = np.array([H(x * .088 * (1 if t < .42 else 1 - (t - .42) / .58 * .97), .088 + s * (.110 * math.sqrt(1 - (.80 * x) ** 2) * (1 - .45 * t)), .070 + .185 * t) for t in np.linspace(0, 1, 18) for x in np.linspace(-1, 1, 15)]); i = np.arange(18 * 15).reshape(18, 15); Q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); q.solid(*thick(P, Q, .0055), k=.004, band=.02)
            q.add(tube([H(0, .088 + s * .110 * (1 - .45 * t) + s * .004, .070 + .18 * t) for t in np.linspace(0, .95, 6)], .006 * k), .003)
        q.add(ell(H(0, .088, .10), V(.080, .095, .09) * k, R), .01); a = np.linspace(0, math.tau, 25); [q.add(tube([H(.090 * math.sin(x), .088 + .108 * math.cos(x), z) for x in a], w * k), .003) for z, w in ((.078, .007), (.100, .006))]
    return q
def things(b, F):
    """What they hold, each on a fine grid of its own: board (book), rods, blade."""
    out = []
    for kind, a in F.get('things', []):
        if kind == 'book':
            c, x, y = V(*a[0]), unit(V(*a[1])), V(*a[2]); w, h, t = a[3] if len(a) > 3 else (.085, .115, .026); y = unit(y - x * (y @ x)); n = np.cross(x, y); M = np.stack([x, y, n], 1)
            def slab(c, r, e=.004):
                r = np.array(r) - e; ext = (np.abs(M) * r).sum(1) + e
                def fn(X, Y, Z): q = [np.abs((X - c[0]) * M[0, i] + (Y - c[1]) * M[1, i] + (Z - c[2]) * M[2, i]) - r[i] for i in range(3)]; return np.sqrt(sum(np.maximum(p, 0) ** 2 for p in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - e
                return c - ext, c + ext, fn
            q = Field(c - .19, c + .19, .0036); q.add(slab(c, (w - .007, h - .008, t - .006)), .001); [q.add(slab(c + n * s * (t - .003), (w, h, .006)), .001) for s in (-1, 1)]; q.add(slab(c - x * (w - .004), (.007, h, t)), .002); [q.add(slab(c + n * s * (t + .003), (.022, .030, .005)), .002) for s in (-1, 1)]; [q.add(slab(c + n * s * (t + .003) + x * i * w * .72 + y * j * h * .76, (.012, .012, .005)), .002) for s in (-1, 1) for i in (-1, 1) for j in (-1, 1)]; out.append(q.mesh())
        else:
            P, w = np.array(a[0], float), a[1]; t = a[2] if len(a) > 2 else w; nrm = a[3] if len(a) > 3 else (0, -1, .1); lo, hi = P.min(0) - .07, P.max(0) + .07; q = Field(lo, hi, .0045); q.add(tube(P, w, t, nrm), .002); out.append(q.mesh())
    return out
def lean(v, f, n, face=None):
    """Fewer triangles; around `face` everything is blown up meanwhile, so that eyes and mouth keep theirs and the curls pay."""
    import fast_simplification as fs; f = tri(f)
    if len(f) <= n: return v, f
    if face is not None: r = np.linspace(0, .6, 2000); g = np.cumsum(np.interp(r, [.05, .09], [5., .6])) * r[1]; d = v - face; l = np.linalg.norm(d, axis=1); v = face + d * (np.interp(l, r, g) / (l + 1e-9))[:, None]
    v, f = fs.simplify(v.astype('f4'), f.astype('i4'), target_reduction=1 - n / len(f), agg=4); v = v.astype(float)
    if face is not None: d = v - face; l = np.linalg.norm(d, axis=1); v = face + d * (np.interp(l, g, r) / (l + 1e-9))[:, None]
    return v, f
def splat(v, f, R, c, S, n, k=1):
    """Depth picture of a fine mesh from its points and face middles, for what can be seen and for pictures."""
    p = (v - c) @ R.T; t = p[tri(f)]; P = np.vstack([p, t.mean(1)] + ([] if k < 2 else [t[:, 0] * a + t[:, 1] * b + t[:, 2] * (1 - a - b) for a in np.linspace(0, 1, k + 1) for b in np.linspace(0, 1 - a, max(1, round((k + 1) * (1 - a))))])); i = ((P[:, 0] / S + .5) * n).astype(int).clip(0, n - 1), ((.5 - P[:, 2] / S) * n).astype(int).clip(0, n - 1); z = np.full(n * n, 9., 'f4'); np.minimum.at(z, i[1] * n + i[0], P[:, 1].astype('f4')); return z.reshape(n, n), p
def seen(parts):
    """Faces of the fine meshes that nobody in front, at the sides or below can see go away: a third of the triangles."""
    v = np.vstack([a for a, _ in parts]); N = np.cumsum([0] + [len(a) for a, _ in parts]); f = np.vstack([tri(b) + i for (_, b), i in zip(parts, N)]); c = (v.min(0) + v.max(0)) / 2; S = np.linalg.norm(v.max(0) - v.min(0)) * 1.02; n = int(S / .009); ok = np.zeros(len(v), bool); nn = normals(v, f)
    for az in np.radians(np.arange(-115, 116, 23)):
        for el in np.radians((-50, -20, 10, 40)):
            R = rot((1, 0, 0), el) @ rot((0, 0, 1), az); z, p = splat(v, f, R, c, S, n); i = ((p[:, 0] / S + .5) * n).astype(int).clip(0, n - 1), ((.5 - p[:, 2] / S) * n).astype(int).clip(0, n - 1); ok |= (p[:, 1] < z[i[1], i[0]] + .014) & ((nn @ R.T)[:, 1] < .15)
    return [compact(a, tri(b)[ok[tri(b) + i].any(1)]) for (a, b), i in zip(parts, N)]
def shade(v, f, fields):
    """How open a point lies: the share of stone in the air before it, near (3 cm) and wider (9 cm)."""
    n = normals(v, f); out = np.ones(len(v))
    for r in (.012, .03, .07):
        d = np.full(len(v), r)
        for q in fields: p = v + n * r; i = ((p > q.lo + q.h) & (p < q.lo + (q.n - 2) * q.h)).all(1); d[i] = np.minimum(d[i], q.at(p[i]))
        out *= 1 - .36 * (1 - np.clip(d / r, -.3, 1))
    return out
def picture(name, v, f, s, close, low):
    """Three views of the whole figure and three of the head, lit like the south front at noon."""
    from PIL import Image
    rows = []; N0 = normals(v, f)
    for c, S, n in ((V(0, -.02, (v[:, 2].max() + low) / 2), (v[:, 2].max() - low) * 1.06, 760), (close, .46, 760)):
        q = []
        for w in (-50, 0, 50):
            R = rot((0, 0, 1), math.radians(w)); p = (v - c) @ R.T; p = np.c_[(p[:, 0] / S + .5) * n, (.5 - p[:, 2] / S) * n, p[:, 1]]; M = N0 @ R.T; l = ((np.clip(M @ unit(V(-.62, -.45, .64)), 0, 1) * .72 + .16 + .10 * M[:, 2] - .10 * M[:, 1]) * s).clip(0, 1) ** .75; t = p[f]; ok = (t[..., :2].max(1) > 0).all(1) & (t[..., :2].min(1) < n).all(1); size = np.ceil((t[..., :2].max(1) - t[..., :2].min(1)).max(1) * 1.3).clip(1, 400).astype(int); z = np.full(n * n, 9., 'f4'); im = np.full(n * n, .27, 'f4')
            for k in np.unique(k2 := 2 ** np.ceil(np.log2(size)).astype(int)):
                g = f[ok & (k2 == k)]; a, b = np.array([(a, b) for a in range(k + 1) for b in range(k + 1 - a)]).T / k
                for h in np.array_split(g, max(1, len(g) * len(a) // 700000)):
                    P = p[h[:, 0], None] * (1 - a - b)[:, None] + p[h[:, 1], None] * a[:, None] + p[h[:, 2], None] * b[:, None]; L = (l[h[:, 0], None] * (1 - a - b) + l[h[:, 1], None] * a + l[h[:, 2], None] * b).ravel(); P = P.reshape(-1, 3); x, y = P[:, :2].astype(int).T; m = (P[:, 0] >= 0) & (x < n) & (P[:, 1] >= 0) & (y < n); i = (y * n + x)[m]; d = P[m, 2].astype('f4'); L = L[m]; np.minimum.at(z, i, d); m = d <= z[i] + 1e-6; im[i[m]] = L[m]
            q.append((im.reshape(n, n, 1) * V(250, 244, 230)).astype(np.uint8))
        rows.append(np.hstack(q))
    Image.fromarray(np.vstack(rows)).save(WORK / f'{name}.jpg', quality=88)
def make(name, keep):
    F = FIGS[name]; b = Frozen(WORK / f'{name}_body.npz'); d = np.load(WORK / f'{name}_body.npz', allow_pickle=True); b.W3 = d['w'].astype(float); pose(b, F); skin, *eyes = b.skin(); b.floor = skin[0][:, 2].min() + .006; c = WORK / f'{name}_cloth.npz'
    if keep and c.exists(): d = np.load(c); sheets = [(d[f'v{i}'], d[f'f{i}']) for i in range(len(d.files) // 2)]
    else: sheets = dress(b, F, skin); np.savez_compressed(c, **{f'{k}{i}': a for i, s in enumerate(sheets) for k, a in zip('vf', s)})
    n = F.get('n', 12000); q = stone(b, F, skin, eyes, sheets); h = head(b, F, skin, eyes); parts = [q.mesh(), biggest(*h.mesh())]; v, f = skin; share = [.50, .36]; fine = [h]
    for t in 'LR':      # hands once more on a fine grid
        B = b.bones['hand' + t]; c_ = b.head_of('hand' + t) + b.rot_of('hand' + t) @ (B[1] - B[0]) * .85; g = Field(c_ - .125, c_ + .125, .0036); near = np.linalg.norm(v - c_, axis=1) > .17; g.solid(*without(v, f, near), .002); parts.append(g.mesh()); share.append(.07); fine.append(g)
    a, g = parts[0]; g = tri(g); inside = np.zeros(len(a), bool)      # one skin only: the coarse one goes where a fine one lies
    for k in fine: i = ((a > k.lo + 3 * k.h) & (a < k.lo + (k.n - 4) * k.h)).all(1); inside[i] |= k.at(a[i]) < .0035
    parts[0] = compact(a, g[~inside[g].all(1)]); T = things(b, F); parts += T; share += [.035] * len(T); parts = [p for p in seen(parts)]; c = b.to('head', b.eye) + b.rot_of('head') @ V(0, .02, -.02); low = [lean(*p, int(n * a), c if i == 1 else None) for i, (p, a) in enumerate(zip(parts, share)) if len(p[1])]; top = b.to('head', b.eye + V(0, .07, .125))[2]; size = F.get('size', top - b.floor); D = {}; W = lambda v: (np.stack([-v[:, 1], v[:, 0], v[:, 2] - b.floor], 1) / size).astype('f4'); up = lambda L: (np.vstack([a for a, _ in L]), np.vstack([tri(g) + i for (_, g), i in zip(L, np.cumsum([0] + [len(a) for a, _ in L]))]))
    for i, k in enumerate((1, .36, .11)): v, f = up([lean(a, g, max(int(len(g) * k), 60)) for a, g in low]); s = shade(v, f, [q, h]); D |= {f'v{i}': W(v), f'f{i}': f.astype('i4'), f's{i}': s.astype('f4')}; i == 0 and picture(name, v, f, s, b.to('head', b.eye) + V(0, .05, -.05), b.floor); print('LEVEL', i, len(f), 'triangles', flush=True)
    OUT.mkdir(exist_ok=True); np.savez_compressed(OUT / f'{name}.npz', **D); print('FIGURE', name, 'head top', round(top, 3), flush=True)
def bodies(names):
    """Blender: poses the bodies and leaves skin, joints and a few weights for make()."""
    from mathutils.kdtree import KDTree
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; near = {}
    for n in names:
        F = FIGS[n]; sex = F.get('sex', 0); b = body(sex)
        if sex not in near: r = b._eval(); K = KDTree(len(b.v0)); [K.insert(p, i) for i, p in enumerate(b.v0)]; K.balance(); fing = ('index', 'middle', 'ring', 'little', 'thumb'); near[sex] = np.stack([b.W[:, [i for i, k in enumerate(b.names) if k.startswith(a)]].sum(1) for a in (('hand',) + fing, 'fore', 'upper', 'head', 'foot')], 1)[[K.find(p)[1] for p in r]]
        pose(b, F); s = b.skin(); p = WORK / f'{n}_body.npz'; b.freeze(p, s); d = dict(np.load(p, allow_pickle=True)); np.savez_compressed(p, w=near[sex].astype('f2'), **d); print('BODY', n, 'soles', round(s[0][0][:, 2].min(), 3), 'top', round(s[0][0][:, 2].max(), 3), flush=True)
if __name__ == '__main__':
    WORK.mkdir(parents=True, exist_ok=True); A = sys.argv[sys.argv.index('--') + 1:] if bpy and '--' in sys.argv else [] if bpy else sys.argv[1:]; names = A[0].split(',') if A and A[0] != 'all' else list(FIGS)
    if bpy: bodies(names)
    else:
        import time
        for n in names: t = time.time(); make(n, '--keep' in A); print('TIME', n, round(time.time() - t), flush=True)
