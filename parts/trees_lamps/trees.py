# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Branch skeletons by space colonisation (limbs grow towards free space inside lobed crowns), then tubes and leaf cards.
Everything returns plain arrays: verts, faces, uv per corner, material index per face."""
import numpy as np
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

class Mesh:
    def __init__(s): s.v, s.f, s.uv, s.m, s.n, s.lm = [], [], [], [], 0, []
    def add(s, v, f, uv, mat=0):
        """v: Nx3, f: list of index tuples, uv: per-vertex Nx2"""
        v = np.asarray(v, float); s.v.append(v); s.f += [tuple(int(i) + s.n for i in q) for q in f]; s.uv += [tuple(uv[i]) for q in f for i in q]; s.m += [mat] * len(f); s.n += len(v)
    def lightmap(s, n=1024, pad=2):
        """Packs the rectangles that tube() and pods() left in s.lm (width and height in metres, corner coordinates 0..1) into one sheet, tallest first."""
        w, h = np.array([(a, b) for a, b, _ in s.lm]).T; order = np.argsort(-h)
        def fit(k):
            x = y = row = pad; at = np.zeros((len(w), 4)); row = 0
            for i in order:
                a, b = max(3, w[i] * k), max(3, h[i] * k)
                if x + a + pad > n: x, y, row = pad, y + row + pad, 0
                at[i] = x, y, a, b; x += a + pad; row = max(row, b)
            return at if y + row + pad <= n and w.max() * k < n - 2 * pad else None
        k = 400.
        while (at := fit(k)) is None: k *= .97
        return np.concatenate([(at[i, :2] + np.asarray(c) * at[i, 2:]) / n for i, (_, _, c) in enumerate(s.lm)])
    def tris(s): return sum(len(f) - 2 for f in s.f)

def tube(M, P, R, sides, vscale, urep, mat=0, u0=0., flare=None, cap=True, spin=0.):
    """Tube along points P with radii R; parallel-transport frame; texture runs along v."""
    P, R = np.asarray(P, float), np.asarray(R, float); T = unit(np.gradient(P, axis=0)); a = np.array([1., 0, 0]) if abs(T[0][0]) < .8 else np.array([0, 1., 0]); N = unit(np.cross(T[0], a)); N = N * np.cos(7 * u0) + np.cross(T[0], N) * np.sin(7 * u0); V, UV = [], []; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    th = np.linspace(0, 2 * np.pi, sides + 1)                # N: each tube starts turned its own way (7 * u0), or two twigs leaving one point can share a corner
    for i in range(len(P)):
        N = unit(N - T[i] * (N @ T[i])); B = np.cross(T[i], N); r = np.full(sides + 1, float(R[i]))
        if flare is not None: r = r * flare(th, d[i])
        V.append(P[i] + np.outer(np.cos(th) * r, N) + np.outer(np.sin(th) * r, B)); UV.append(np.c_[u0 + th / 2 / np.pi * urep + spin * d[i] / vscale, np.full(sides + 1, d[i] / vscale)])
    k = sides + 1; F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(P) - 1) for j in range(sides)]
    V, UV = np.concatenate(V), np.concatenate(UV)
    c = [(j / sides + (q in (1, 2)) / sides, (i + (q > 1)) / len(P)) for i in range(len(P) - 1) for j in range(sides) for q in range(4)]; thin = 1 if R.max() > .03 else .3    # lightmap: the tube rolled out flat, twigs shorter than life
    if cap and R[-1] > .0125: c += [q for j in range(sides) for q in ((j / sides, 1 - 1 / len(P)), ((j + 1) / sides, 1 - 1 / len(P)), ((j + .5) / sides, 1))]
    M.lm.append((2 * np.pi * R.max(), d[-1] * thin + .01, c))
    if cap and R[-1] > .0125: V = np.r_[V, [P[-1] + T[-1] * R[-1] * .3]]; UV = np.r_[UV, [[u0, d[-1] / vscale]]]; b = (len(P) - 1) * k; F += [(b + j, b + j + 1, len(V) - 1) for j in range(sides)]
    M.add(V, F, UV, mat)

def grow(rng, seeds, parent, pts, step=.24, kill=.42, reach=2.6, wob=.32, up=.06, rounds=90, first=0):
    """Space colonisation from an existing trunk and limb skeleton. Nodes before `first` (the trunk) never get a branch."""
    X = [np.array(p, float) for p in seeds]; par = list(parent); kids = [0] * len(X); D = [np.array([0, 0, 1.])] * len(X)
    for i, p in enumerate(par):
        if p >= 0: kids[p] += 1; D[i] = unit(X[i] - X[p])
    bend = [rng.normal(0, 1, 3) for _ in X]; pts = pts.copy(); dm = np.full(len(pts), 1e9); near = np.zeros(len(pts), int); done = first
    for _ in range(rounds):
        for i in range(done, len(X)):                          # nearest node per point, updated with the new nodes only
            d = np.linalg.norm(pts - X[i], axis=1); m = d < dm; dm[m] = d[m]; near[m] = i
        done = len(X); live = dm > kill; pts, dm, near = pts[live], dm[live], near[live]
        if len(pts) < 5: break
        ok = dm < reach; new = []
        for i in np.unique(near[ok]):
            if kids[i] >= 3: continue
            to = unit(pts[ok & (near == i)] - X[i]); v = to.mean(0)
            if np.linalg.norm(v) < .15: v = to[0]
            bend[i] = .75 * bend[i] + .66 * rng.normal(0, 1, 3) * (2.1 if rng.random() < .10 else 1); new.append((i, unit(unit(v) + .55 * D[i] + wob * bend[i] + np.array([0, 0, up]))))
        if not new: break
        for i, v in new: X.append(X[i] + v * step * rng.uniform(.8, 1.2)); par.append(int(i)); kids.append(0); kids[i] += 1; D.append(v); bend.append(bend[i].copy())
    return np.array(X), np.array(par)

def lobes(rng, n, centre, R, H, size, zpow=1.0, void=5, fill=0, skirt=0):
    """Crown = many overlapping lobes on a dome shell, `fill` more inside it and `skirt` more round its lower rim, minus a few holes. Returns attraction points."""
    a = np.arange(n) * 2.39996 + rng.uniform(0, 6); q = np.sqrt((np.arange(n) + .5) / n); c = np.c_[np.cos(a) * q * R, np.sin(a) * q * R, H * (1 - q ** 2.2) ** zpow] + rng.normal(0, .35, (n, 3)) + centre
    if fill: k = rng.choice(n, fill, replace=False); c = np.r_[c, centre + (c[k] - centre) * np.c_[rng.uniform(.65, 1, (fill, 1)).repeat(2, 1), rng.uniform(.2, .65, fill)]]; n += fill
    if skirt: a = np.arange(skirt) * 6.283 / skirt + rng.uniform(0, 6); q = R * rng.uniform(.62, 1.02, skirt); c = np.r_[c, centre + np.c_[np.cos(a) * q, np.sin(a) * q, rng.uniform(-.1, .7, skirt)]]; n += skirt
    P = []
    for i in range(n): s = size * rng.uniform(.75, 1.25); m = int(95 * s ** 2); P.append(c[i] + unit(rng.normal(0, 1, (m, 3))) * (rng.random((m, 1)) ** .45) * s * [1.15, 1.15, .8])
    P = np.concatenate(P)
    for _ in range(void): h = c[rng.integers(n)] + rng.normal(0, .7, 3); P = P[np.linalg.norm(P - h, axis=1) > rng.uniform(.5, .95)]
    return P

def limb(rng, p, d, n, step, wob, lift=0., knees=2):
    """Points of one limb, and where it was once cut back: there it turns 30 to 60 degrees and a stub keeps the old direction."""
    out, w, K = [], rng.normal(0, 1, 3), {}; at = set(rng.choice(np.arange(2, max(3, n - 1)), min(knees, max(1, n - 3)), replace=False)) if knees and n > 3 else set()
    for i in range(n):
        if i in at: K[i - 1] = d.copy(); s = unit(np.cross(d, rng.normal(0, 1, 3)) + [0, 0, .25]); a = np.radians(rng.uniform(30, 58)); d = unit(d * np.cos(a) + s * np.sin(a)); d[2] = max(d[2], .05)
        w = .6 * w + .8 * rng.normal(0, 1, 3); d = unit(d + wob * w + [0, 0, lift]); p = p + d * step; out.append(p.copy())
    return out, K

def sweep(rng, p, d0, d, n, step, wob=.05, lift=0.):
    """Points of one jacaranda limb, a smooth curve as in photo 023: it leaves in direction d0, turns into d within 0.8 m and has at most one knee
    of 15 to 25 degrees, spread over three steps (0.7 m)."""
    out, w = [], rng.normal(0, 1, 3); at = int(rng.integers(4, n - 2)) if n > 6 else n; s = unit(np.cross(d, rng.normal(0, 1, 3)) + [0, 0, .25]); s = unit(s - d * (s @ d)); a = np.tan(np.radians(rng.uniform(15, 25)) / 3)
    for i in range(n):
        if at <= i < at + 3: d = unit(d + s * a)
        w = .8 * w + .6 * rng.normal(0, 1, 3); t = min(1, (i + 1) / 3.5); p = p + unit(d0 * (1 - t) + unit(d + wob * w + [0, 0, lift]) * t) * step; out.append(p.copy())
    return np.array(out)
def frame(rng, spec, X, par):
    """Limbs of a jacaranda on the trunk X, drawn again until no two of them cross or meet again after they have parted (that left a diamond-shaped hole in round 3)."""
    top = len(X) - 1; T0 = unit(X[-1] - X[-6])
    for _ in range(400):
        L = []
        for az, el, m, off, side in spec['limbs']:
            az, el = az + rng.normal(0, .12), el + rng.normal(0, .05); d = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)]); q = sweep(rng, X[top - 2 * off], T0, d, m, .24, lift=spec['lift']); L.append((None, top - 2 * off, q))
            if side: j = m - 1 - int(m * .45); t = unit(q[j] - q[j - 1]); L.append((len(L) - 1, j, sweep(rng, q[j], t, unit(t * .7 + unit(np.cross(t, [0, 0, 1.])) * side + [0, 0, .25]), int(m * .7), .24, lift=spec['lift'])))        # second fork part-way, like the big limbs in photo 23
        gap = lambda a, b: np.linalg.norm(a[:, None] - b[None], axis=2).min() if len(a) and len(b) else 9.
        if all(gap(L[i][2][4:], L[k][2]) > .36 and gap(L[k][2][4:], L[i][2]) > .36 if L[k][0] != i else gap(L[k][2][3:], L[i][2]) > .30 for k in range(len(L)) for i in range(k)): break
    else: raise SystemExit('no set of limbs without a crossing')
    ids = []
    for on, j, q in L:
        b = j if on is None else ids[on][j]; ids.append(list(range(len(X), len(X) + len(q)))); par += [b, *ids[-1][:-1]]; X += list(q)
def skeleton(rng, spec):
    X, par, knee = [np.zeros(3)], [-1], {}; n = round(spec['fork'] / .1); w = rng.normal(0, 1, 2); lean = np.array(spec['lean']); p = np.zeros(3)
    for i in range(n): w = .9 * w + .36 * rng.normal(0, 1, 2); p = p + np.r_[lean * .1 + w * spec['twist'] * .5, .1]; X.append(p.copy()); par.append(len(X) - 2)
    top = len(X) - 1
    def add(b, d, m, wob):
        q, K = limb(rng, X[b], d, m, .24, wob, spec['lift'], spec['knees']); at = b
        for j, x in enumerate(q):
            X.append(x); par.append(at); at = len(X) - 1
            if j in K: knee[at] = K[j]
        return at
    if 'tier' in spec: frame(rng, spec, X, par)      # no stubs of old cuts: from below the one per tree looked like a trunk sawn off in the middle of the crown
    else:
      for az, el, m, off, side in spec['limbs']:
        d = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)]); at = add(top - 2 * off, d, m, .15)
        if side: add(at - int(m * .45), unit(d * .7 + unit(np.cross(d, [0, 0, 1.])) * side + [0, 0, .25]), int(m * .7), .18)        # second fork part-way, like the big limbs in photo 23
    X, par = grow(rng, X, par, spec['pts'](rng, spec), step=spec.get('step', .24), kill=spec['kill'], wob=spec['wob'], up=spec['up'], first=top + 1); return X, par, knee, top

def capsule(P, a, b):
    """Distance of points P from the line piece a-b."""
    a, b = np.asarray(a, float), np.asarray(b, float); e = b - a; t = np.clip((P - a) @ e / max(e @ e, 1e-9), 0, 1); return np.linalg.norm(P - a - np.outer(t, e), axis=1)
def prune(X, par, r, sites, knee, thin=.004, bad=None):
    """Drop every twig thinner than `thin` that carries no leaf, everything marked bad with all that grows on it, and renumber. sites: (node, ...)."""
    keep = r > thin; keep[[q[0] for q in sites]] = True; bad = np.zeros(len(X), bool) if bad is None else bad.copy()
    for i in range(1, len(X)): bad[i] |= bad[par[i]]
    keep &= ~bad; sites = [q for q in sites if not bad[q[0]]]; keep[[q[0] for q in sites]] = True
    for i in range(len(X) - 1, 0, -1): keep[par[i]] |= keep[i] & ~bad[par[i]]
    new = np.cumsum(keep) - 1; new[~keep] = -1; q = np.r_[-1, new[par[1:]]][keep]; return X[keep], q, r[keep], [(int(new[q[0]]), *q[1:]) for q in sites], {int(new[i]): d for i, d in knee.items() if keep[i]}

def children(par):
    kids = [[] for _ in par]
    for i in range(1, len(par)): kids[par[i]].append(i)
    return kids
def radii(X, par, tip, ex, trunk):
    n = len(X); w = np.zeros(n); kids = children(par)
    for i in range(n - 1, -1, -1): w[i] = 1. if not kids[i] else w[kids[i]].sum() + .035          # small extra: slow taper along unbranched stretches
    r = tip * w ** ex; return r * (1 + (trunk / r[1] - 1) * np.clip((r - tip) / (r[1] - tip), 0, 1)), kids, w

def spline(P, R, tol, fine=6):
    """Smooth curve through the nodes, in steps of 4 cm (2 cm with fine=12); a point is kept where the chord would leave the curve's direction by more than
    tol degrees, so no joint bends more than twice that and straight stretches cost nothing."""
    n = len(P)
    if n < 3: return P, R
    t = np.linspace(0, n - 1, (n - 1) * fine + 1); i = np.minimum(t.astype(int), n - 2); f = (t - i)[:, None]; a, b, c, d = P[np.maximum(i - 1, 0)], P[i], P[i + 1], P[np.minimum(i + 2, n - 1)]
    C = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3); T = unit(np.gradient(C, axis=0)); keep = [0]; lim = np.cos(np.radians(tol))
    for j in range(2, len(C)):
        q = unit(C[j] - C[keep[-1]])
        if min(q @ T[keep[-1]], q @ T[j]) < lim: keep.append(j - 1)
    if keep[-1] != len(C) - 1: keep.append(len(C) - 1)
    return C[keep], np.interp(t[keep], np.arange(n), R)

def wood(M, rng, X, par, r, knee, top, bark_m=1.3, flow=3):
    """One tube per chain, always following the thickest child; stubs at the old cuts, scars on the trunk.
    Returns the middle lines of all wood thinner than 3.5 cm (2.2 cm on lumpy limbs) (segment starts, ends, radius at both, sides): leaves are fixed to these."""
    kids = children(par); starts = [(0, None)]; A, B, RR, SS = [], [], [], []
    lump = lambda ph, k: lambda th, d: 1 + k * (np.sin(2 * th + ph[0] + 2 * d) + .7 * np.sin(3 * th + ph[1] - 5 * d) + .8 * np.sin(4.3 * d + ph[2]) * np.sin(th + ph[0]) + .5 * np.sin(17 * d + ph[1]) * np.cos(2 * th + ph[2]))
    while starts:
        i, frm = starts.pop(); ch = [i]
        while kids[ch[-1]]: ks = sorted(kids[ch[-1]], key=lambda c: -r[c]); starts += [(k, ch[-1]) for k in ks[1:]]; ch.append(ks[0])
        P, R = X[ch], r[ch].copy(); big = R[0] if frm is None else min(R[0], r[frm] * .95)
        for _ in range(flow): R[1:-1] = .5 * R[1:-1] + .25 * (R[:-2] + R[2:])                                                              # no steps where a limb leaves
        if frm is not None: P = np.r_[[X[frm]], P]; R = np.r_[R[0], R]; q = min(len(R), 6); R[:q] = np.maximum(R[:q], R[:q] + (min(.86 * r[frm], 2.2 * R[0]) - R[:q]) * (np.array([1, .78, .48, .24, .1, .03])[:q] if flow == 3 or q > 5 else np.linspace(1, 0, q) ** 1.5))   # start inside the parent and swell into it; a short shoot is back at its own thickness where it ends, or it looks sawn off
        if len(P) < 2: continue
        sides = 22 if frm is None else 11 if big > .07 else 6 if big > .03 else 4 if big > .015 else 3
        if frm is not None: P, R = spline(P, R, 6.5 if flow > 3 else 7. if sides <= 6 else 9., 12 if sides <= 6 or flow > 3 else 6)
        elif flow > 3: a, b = spline(P[6:], R[6:], 6.5, 12); P, R = np.r_[P[:6], a], np.r_[R[:6], b]      # above the flare at the foot
        k = np.maximum(R[:-1], R[1:]) < (.035 if sides <= 4 else .022); A.append(P[:-1][k]); B.append(P[1:][k]); RR.append(np.c_[R[:-1], R[1:]][k]); SS.append(np.full(k.sum(), sides))
        ph = rng.uniform(0, 6, 3); fl = lump(ph, .035) if big > .03 else None
        if frm is None:
            P = np.r_[[[0, 0, 0], [0, 0, .04]], P[1:]]; R = np.r_[[R[1]] * 2, R[1:]]; body = lump(ph, .016)
            fl = lambda th, d: body(th, d) + .25 * np.clip(1 - d / .34, 0, 1) ** 2.2 * (1 + .5 * np.sin(3 * th + ph[0]) + .35 * np.sin(5 * th + ph[1])) + .012 * np.sin(9 * th + 3 * d + ph[2])
        c = 2 * np.pi * big / bark_m; tube(M, P, R, sides, bark_m * 2, max(1, round(c)) if frm is None else max(.12, c * 1.5), 0, rng.random(), fl, spin=.23)   # spin: the bark turns a little round the limb, so where the picture comes again (every 2.6 m) it shows another side
    for i, d in knee.items():                                  # stub of the sawn-off leader, swollen collar, slightly hollow cut
        if r[i] > .02: k, n = r[i], rng.uniform(.5, 1.5); q = .62 * k; tube(M, [X[i], X[i] + d * k * .9, X[i] + d * k * (1.1 + n), X[i] + d * k * (1.2 + n), X[i] + d * k * (1.08 + n)], [q * 1.3, q * 1.18, q, q * .72, 1e-3], 8, bark_m, .18, 0, rng.random(), lump(rng.uniform(0, 6, 3), .05), False)
    for _ in range(rng.integers(3, 5)):                        # healed cuts: a rolled lip round a sunken middle
        z = rng.uniform(.45, .92) * top; i = int(z); a = rng.uniform(0, 6.3); n = np.array([np.cos(a), np.sin(a), rng.uniform(-.05, .15)]); k = rng.uniform(.035, .062); o = X[i] + n * r[i] * .93; tube(M, [o + n * h for h in k * (np.array([0, .2, .34, .28, .1]) if flow > 3 else np.array([0, .35, .6, .5, .18]))], [k * 1.45, k * 1.28, k * .95, k * .62, 1e-3], 10, bark_m, .15, 0, rng.random(), lump(rng.uniform(0, 6, 3), .05), False)
    return np.concatenate(A), np.concatenate(B), np.concatenate(RR), np.concatenate(SS)

def card(M, p, d, side, L, W, cell, droop, cup=.18, mirror=False, lift=.3):
    """Leaf strip: two spans along its length, bent down by gravity and cupped along the rib."""
    u0, v0, du, dv = cell; up = np.cross(side, d); q0, q1, q2 = p, p + d * L * .5 - [0, 0, droop * L * .16], p + d * L * .94 * (1 - .12 * droop) - [0, 0, droop * L * .58]
    e = side * W / 2; c = up * W * cup; m = -1 if mirror else 1
    V = [q0 - e * .5 + c * lift, q0 + e * .5 + c * lift, q1 - e + c * .6, q1 + e + c * .6, q2 - e - c * .3, q2 + e - c * .3]; ue = [.5 - .25 * m, .5 + .25 * m, .5 - .5 * m, .5 + .5 * m, .5 - .5 * m, .5 + .5 * m]
    uv = [(u0 + t * du, 1 - (v0 + min(max(s, .004), .996) * dv)) for t, s in zip((.002, .002, .5, .5, .998, .998), ue)]; M.add(V, [(0, 2, 3, 1), (2, 4, 5, 3)], uv)

def smooth(X, par, r, knee, twigs=False):
    XS = X.copy(); kids = children(par)
    for n in range(10 if twigs else 2):                                        # light smoothing keeps the crooks of an evergreen; jacarandas get more of it: sweeping curves, as in photo 023, and fewer pieces
        for i in range(1, len(X)):
            if kids[i] and (twigs or i not in knee): k = max(kids[i], key=lambda c: r[c]); XS[i] = .5 * XS[i] + .25 * (XS[par[i]] + XS[k])
    return XS

def under(spec, X):
    """Height of the crown's underside at points X: free head room round the trunk, a skirt that comes down at the rim (photos 230, 231)."""
    return np.interp(np.hypot(X[:, 0], X[:, 1]), (1., 2.4), (spec['fork'] + .7, spec['skirt']))
def boughs(rng, spec, X, r, par):
    """Where a jacaranda in full leaf carries its leaves (photos 230, 231, 050): on twigs that lie near one of the tier surfaces, so the
    boughs form layers with dark hollows between; the layers stand at another height on every side of the tree and bend down outwards like
    the shells of a mound. Returns (node, number of fronds, direction, light, share of the way to the rim)."""
    kids = children(par); c = np.array(spec['crown']['centre'], float); gap = spec['tier']; rel = X - [c[0], c[1], 0]; rho = np.hypot(rel[:, 0], rel[:, 1]); th = np.arctan2(rel[:, 1], rel[:, 0]); ph = rng.uniform(0, 6.3, 6)
    twig = (r < spec['leafy']) & (X[:, 2] > under(spec, X)); sec = ((th + np.pi) / (2 * np.pi) * 12).astype(int) % 12; edge = np.array([np.quantile(rho[twig & (sec == k)], .93) if (twig & (sec == k)).sum() > 8 else rho[twig].max() for k in range(12)])
    e = rho / (.5 * edge[sec] + .25 * (edge[(sec + 1) % 12] + edge[sec - 1])); ztop = X[twig, 2].max(); zlow = X[twig, 2].min()
    off = gap * (.35 * np.sin(th + ph[0]) + .30 * np.sin(2 * th + ph[1]) + .22 * np.sin(3 * th + ph[2])) - spec['sag'] * rho ** 2
    tz = (X[:, 2] - off) / gap; k = np.round(tz); near = np.abs(tz - k) * gap; patch = np.sin(X @ [1.9, 1.3, 0] + 2.1 * k + ph[3] + 1.3 * np.sin(X @ [-1.2, 2.0, 0] + k + ph[4]))
    out, P = [], np.zeros((0, 3)); taken = lambda i, d: len(P) and (np.linalg.norm((P - X[i]) * [1, 1, 1.4], axis=1) < d).any()
    def aim(i, spread):
        er = np.r_[rel[i, :2] / max(rho[i], 1e-6), 0] if rho[i] > .9 else np.r_[np.cos(a0 := rng.uniform(0, 6.3)), np.sin(a0), 0]; a = rng.normal(0, spread); ca, sa = np.cos(a), np.sin(a); tw = (X[i] - X[par[i]]) * [1, 1, 0]
        return unit(np.array([er[0] * ca - er[1] * sa, er[0] * sa + er[1] * ca, 0]) + .6 * unit(tw))
    light = lambda i: np.clip(.55 * (X[i, 2] - zlow) / (ztop - zlow) + .45 * min(e[i], 1.1) + rng.normal(0, .15) - .25, 0, .999)
    well = np.sin(X @ [.85, .6, 0] + ph[5] + 1.2 * np.sin(X @ [-.5, .9, 0] + ph[3])) < np.where(e < .7, spec['wells'], -.99)      # light wells: the same holes in every tier but not in the outer shell, so that sky shows from below (photo 050: a fifth) while the side stays closed
    tip = np.array([not q for q in kids]); full = twig & ~well & (near < spec['thick']) & (patch > spec['open'])
    for want, n, d in zip((full & (e >= .55), full & (e < .55), twig & ~well & (e > .8) & (near < spec['thick'] * 1.6), twig & tip & ((e > .85) | (X[:, 2] > ztop - 1.))), spec['n'], (1., 1., .85, .7)):      # outer and inner boughs, the loose rim, twig ends
        for i in rng.permutation(np.flatnonzero(want)):
            if not taken(i, spec['space'] * d): P = np.r_[P, [X[i]]]; out.append((int(i), n, aim(i, .5), light(i), float(min(e[i], 1.2))))
    while True:                                                # a lone tuft on a bare rod outside the leaf mass goes: every tuft has company within 0.7 m
        N = np.array([q[1] for q in out]); keep = [N[np.linalg.norm(P - p, axis=1) < .7].sum() >= spec['company'] for p in P]
        if all(keep): break
        out = [q for q, k in zip(out, keep) if k]; P = P[keep]
    return out
def leafless(X, par, r, sites, per_m):
    """Thin shoots that carry fewer than per_m fronds for each metre of their wood: rods, not boughs."""
    F, L = np.zeros(len(X)), np.zeros(len(X)); bad = np.zeros(len(X), bool)
    for i, n, *_ in sites: F[i] += n
    has = F > 0
    for i in range(len(X) - 1, 0, -1): has[par[i]] |= has[i]
    for i in range(len(X) - 1, 0, -1):
        if has[i] and r[i] < .02: L[i] += np.linalg.norm(X[i] - X[par[i]])
        F[par[i]] += F[i]; L[par[i]] += L[i]
    for i in range(1, len(X)): bad[i] = bad[par[i]] or not has[i] or r[i] < .02 and F[i] < per_m * L[i]
    return bad
def rods(X, par, r, sites, longest):
    """Thin shoots that run dead straight and without a leaf for more than `longest` metres: seen from below they cross the gaps like wires."""
    S = np.array([X[q[0]] for q in sites]); bare = np.array([np.linalg.norm(S - x, axis=1).min() > .34 for x in X]) & (r < .035); kids = children(par); bad = np.zeros(len(X), bool)
    for i in range(1, len(X)):
        if not bare[i] or bare[par[i]] and max(kids[par[i]], key=lambda c: r[c]) == i: continue      # a run starts where the wood goes bare or leaves a bare shoot
        run = [par[i], i]
        while (k := [c for c in kids[run[-1]] if bare[c]]): run.append(max(k, key=lambda c: r[c]))
        P = X[run]; n = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); bad[i] = n > longest and np.linalg.norm(P[-1] - P[0]) > .97 * n
    return bad

FROND = [[(k / 4, v / 4, .25, .25) for k in range(4)] for v in range(4)]      # cells of jacaranda_leaf.webp, see textures.py: rows from deep shade to sunny top, four shapes each: one frond, two on a wider card, and again
def frond(M, p, d, L, W, cell, roll, twist, mirror):
    """One frond, two triangles: 0.3 to 0.45 m long, twisted a little from stalk to tip so that its halves catch different light. The first edge has the stalk in its middle."""
    u0, v0, du, dv = cell; side = unit(np.cross(d, [0, 0, 1.])); up = np.cross(side, d); m = -1 if mirror else 1; e = [side * np.cos(a) + up * np.sin(a) for a in (roll, roll + twist)]
    M.add([p - e[0] * W / 2, p + e[0] * W / 2, p + d * L - e[1] * W / 2, p + d * L + e[1] * W / 2], [(0, 2, 3, 1)], [(u0 + t * du, 1 - (v0 + (.5 + .496 * s * m) * dv)) for t in (.002, .998) for s in (-1, 1)])
def foliage(M, rng, spec, X, sites, axis, blocked=None):
    """Fronds start on the bark of the twigs within 0.34 m of each site, left and right of the twig in turn, 30 to 80 degrees off its direction and nearly level with
    hanging tips: seen from the street they are thin layered dashes, as in photos 230 and 231. (Round 3 had flat sprays of 1 m, and a first try fans of six from one place:
    both read as giant maple leaves.) Fronds that would touch a lamp, the traffic or a neighbour's crown are left out."""
    A, B, RR, SS = axis; E = B - A; ln = np.linalg.norm(E, axis=1); mid = (A + B) / 2; last = np.r_[np.linalg.norm(A[1:] - B[:-1], axis=1) > 1e-6, True]; G = []; turn = 1      # last: the piece that ends a twig
    for i, n, d, lit, rim in sites:
        gap = np.linalg.norm(mid - X[i], axis=1); near = np.flatnonzero(gap < .34); near = near if len(near) else np.argsort(gap)[:1]
        tip = near[last[near] & (np.linalg.norm(B[near] - X[i], axis=1) < .05)]
        for j, k in enumerate(rng.choice(near, n, p=ln[near] / ln[near].sum())):
            t = rng.random(); end = j < 3 and len(tip) > 0      # a shoot ends in three fronds, never in a bare rod
            if end: k, t = tip[0], .98
            e = unit(E[k]); h = e * [1, 1, 0]; f = np.linalg.norm(h); h = unit(h * f + d * (1.1 - f)); turn = -turn; a = turn * np.radians(rng.uniform(30, 80) if rng.random() < .65 else rng.uniform(80, 135)) if not end else (j - 1) * np.radians(rng.uniform(28, 42)); hang = np.radians(rng.uniform(-6, 26) + spec['hang'] * max(rim - .55, 0) / .45)
            q = np.array([h[0] * np.cos(a) - h[1] * np.sin(a), h[0] * np.sin(a) + h[1] * np.cos(a), 0]) * np.cos(hang) - [0, 0, np.sin(hang)]; q = unit(q if not end or j != 1 else e * [1, 1, .75] + .45 * h)      # the middle one of the three carries the shoot on
            o = q - e * (q @ e); o = o if np.linalg.norm(o) > .05 else np.cross(e, [.3, .2, 1.]); p = A[k] + E[k] * t + unit(o) * max(0, (RR[k, 0] + (RR[k, 1] - RR[k, 0]) * t) * np.cos(np.pi / SS[k]) - .003)      # out of the middle towards the bark on the side the frond points to: never more than 1 cm under or over the surface
            L = rng.uniform(*spec['frond']); shape = rng.integers(4); g = Mesh(); frond(g, p, q, L, L * (rng.uniform(.50, .60) if shape % 2 else rng.uniform(.41, .49)), FROND[int(np.clip(lit * 4 + rng.normal(0, .8), 0, 3))][shape], rng.normal(0, .26), rng.uniform(-.45, .45), rng.random() < .5); G.append(g)
    c = np.array([g.v[0] for g in G]); c = np.concatenate([c, (c[:, [0, 0, 0, 2, 1]] + c[:, [1, 2, 3, 3, 3]]) / 2], 1) if blocked else c      # corners, edge middles and centre
    bad = blocked(c.reshape(-1, 3), 0.).reshape(len(G), -1).any(1) if blocked else np.zeros(len(G), bool)
    for g in (g for g, b in zip(G, bad) if not b): M.v += g.v; M.f.append(tuple(k + M.n for k in g.f[0])); M.uv += g.uv; M.m += g.m; M.n += 4
    return int(bad.sum())

def tiers(M, rng, spec, X):
    """Dense evergreen, photos 180 and 187: shingles of deep green make a closed core, flat sprays with hanging tips lie in tiers round every
    lobe, and beyond the lobes loose lighter shoots leave gaps. spec['share']: core, tiers, edge."""
    c, s = spec['lobes']; sq = np.array([1, 1, .85]); base = spec['base']; n = 0; ztop = (c[:, 2] + s * .85).max(); w = s ** 2 / (s ** 2).sum(); k = len(spec['cells'])
    while n < spec['leaves']:
        i = rng.choice(len(c), p=w); q = unit(rng.normal(0, 1, 3)); zone = rng.choice(3, p=spec['share']); f = rng.uniform(*((.40, .80), (.78, 1.0), (1.0, 1.10 + .38 * rng.random()))[zone]); p = c[i] + q * s[i] * sq * f
        if p[2] < base - .25 * rng.random() or (zone and (np.linalg.norm((p - c) / sq, axis=1) / s < .78 + .14 * (zone > 1)).any()): continue
        if zone and np.sin(p @ [2.9, 1.7, 2.3] + 1.3 * np.sin(p @ [-1.9, 3.1, 1.1])) < 2 * spec.get('gaps', .12) - 1: continue     # open pockets between the boughs, where the facade shows through
        if zone == 0: t = unit(rng.normal(0, 1, 3) + [0, 0, -1.1]); t = unit(t - q * (t @ q)); d = unit(q * rng.uniform(.3, .9) + t + [0, 0, -.12]); side = np.cross(d, q) + rng.normal(0, .28, 3); hang = rng.uniform(.15, .7)
        else: d = unit(q * [1, 1, .55 + .3 * (zone > 1)] + rng.normal(0, .38, 3) + [0, 0, .05 + .2 * (zone > 1)]); side = np.cross(d, [0, 0, 1.]) + rng.normal(0, .34, 3); hang = rng.uniform(.25, .95)
        side = unit(side); side = unit(side - d * (side @ d)); L = rng.uniform(*spec['size']) * (.80 if zone > 1 else 1)
        foot = p - d * L * (.45 if zone < 2 else .60)
        if zone > 1:                                           # every loose spray starts on a branch: it is moved the last bit (up to 0.4 m) so its foot sits on the wood
            near = np.linalg.norm(X - foot, axis=1); j = np.argmin(near)
            if near[j] > .40: continue
            foot = X[j]
        lit = .42 * (p[2] - base) / (ztop - base) + .25 * max(q[2], 0) + (-.18, .06, .42)[zone] + rng.normal(0, .15); card(M, foot, d, side, L, L, spec['cells'][int(np.clip(lit * k, 0, k - 1))], hang, .14, rng.random() < .5); n += 1

def build(seed, spec, blocked=None):
    """blocked(points, margin): which points, in the tree's own coordinates, lie within `margin` of something the tree must keep clear of (lamps, traffic, a neighbour's crown)."""
    rng = np.random.default_rng(seed); spec = dict(spec); X, par, knee, top = skeleton(rng, spec); r = radii(X, par, spec['tip'], spec['ex'], spec['trunk'])[0]; W, F = Mesh(), Mesh(); jac = 'tier' in spec
    if jac:
        low = r < .03; bad = low & (X[:, 2] < under(spec, X) - .15)                    # head room
        if blocked:
            hit = blocked(X, .06) & (np.arange(len(X)) > top); bad |= hit & (r < .05)      # 6 cm more than the leaves: the finished twig runs a little beside its nodes
            if (hit & (r >= .05)).any(): print('WARNING: a limb thicker than 10 cm is too near something and stays')
        for i in range(1, len(X)): bad[i] |= bad[par[i]]
        X, par, r, _, knee = prune(X, par, r, [], knee, 0., bad); sites = boughs(rng, spec, X, r, par); X, par, r, sites, knee = prune(X, par, r, sites, knee, 0., leafless(X, par, r, sites, spec['per_m'])); X, par, r, sites, knee = prune(X, par, r, sites, knee, 0., rods(smooth(X, par, r, knee, True), par, r, sites, spec['rod']))
        r = radii(X, par, spec['tip'], spec['ex'], spec['trunk'])[0]      # wood as thick as what it still carries: a limb whose top was cut away ended blunt, 5 cm across
    else: X, par, r, sites, knee = prune(X, par, r, [], knee, spec['thin'])
    r = np.maximum(r, spec.get('rmin', 0)); X = smooth(X, par, r, knee, jac); axis = wood(W, rng, X, par, r, knee, top, flow=12 if jac else 3)
    cut = foliage(F, rng, spec, X, sites, axis, blocked) if jac else tiers(F, rng, spec, X)
    v = np.concatenate(F.v); return W, F, dict(nodes=len(X), lo=v.min(0).round(1).tolist(), hi=v.max(0).round(1).tolist(), wood=W.tris(), leaf=F.tris(), r=round(float(r[1]), 3), knees=len(knee), tufts=len(sites), cut=cut)

def crown_points(rng, spec): P = lobes(rng, **spec['crown']); return P[P[:, 2] > under(spec, P) + .1]      # nothing hangs low enough to pull a lone shoot down
def ball_points(rng, spec):
    """Bumpy dome with a flat, lifted underside; remembers its lobes for the leaves."""
    n, R, H, b = spec['n'], spec['R'], spec['H'], spec['base']; a = np.arange(n) * 2.39996 + rng.uniform(0, 6); q = np.sqrt((np.arange(n) + .5) / n); s = rng.uniform(.62, 1.22, n); k = R - .85; top = H - b - 1.7
    c = np.c_[np.cos(a) * q * k, np.sin(a) * q * k, b + .75 + top * (1 - q ** 2.4) ** .7] + rng.normal(0, .32, (n, 3)); m = c[q > .72]; c = np.r_[c, m * [.95, .95, 0] + [0, 0, 1] * (m[:, 2:] * .45 + (b + .55) * .55 + .25)][:n + 6]; s = np.r_[s, rng.uniform(.8, 1.1, len(c) - n)]; spec['lobes'] = c, s
    P = np.concatenate([c[i] + unit(rng.normal(0, 1, (26, 3))) * rng.random((26, 1)) ** .5 * s[i] * .8 for i in range(len(c))]); return P[P[:, 2] > b]
# full summer leaf, photos 230 and 231 (early October): tiers 0.85 m apart that bend down outwards (`sag`), a twig within `thick` of a tier carries tufts of fronds,
# `open` leaves holes in each tier, `wells` in all of them, tufts stand `space` apart. skirt: how low the leaf hangs at the rim. company: fronds a tuft needs within 0.7 m of it, itself
# included; per_m: fronds per metre of twig, or the twig goes; n: fronds per tuft, see boughs()
J = dict(tip=.0052, ex=.5, trunk=.235, kill=.39, wob=.22, up=.03, twist=.010, lift=.03, leafy=.02, pts=crown_points, rmin=.012, tier=.85, thick=.36, sag=.05, open=-.985, space=.25, wells=-.66, company=32, per_m=7, rod=1.8, frond=(.31, .44), hang=16, n=(11, 6, 6, 5))
# square side, photos 23, 230: fork at 2.7 m, four heavy limbs, a mound about 11 m tall whose rim hangs down to 3 m
SQUARE = {**J, 'fork': 2.7, 'skirt': 3.0, 'lean': (.02, .03), 'limbs': [(2.4, 1.02, 11, 0, .8), (5.3, 1.05, 11, 0, -.8), (.7, .95, 10, 1, .7), (3.9, .62, 9, 2, 0)], 'crown': dict(n=40, centre=(0, 0, 3.7), R=4.0, H=5.5, size=1.1, zpow=.8, void=1, fill=16, skirt=12)}
# kerb row, photos 23 and 187: slimmer leaning trunk, fork at 3.1 m, about 9 m tall; crown leans over the road (+X), clear of the second row
KERB = {**J, 'n': (9, 6, 5, 5), 'wells': -.97, 'frond': (.36, .45), 'trunk': .175, 'fork': 3.1, 'skirt': 3.5, 'lean': (.11, .02), 'twist': .014, 'limbs': [(1.6, .95, 8, 0, .8), (5.0, 1.0, 8, 0, -.8), (3.3, 1.1, 6, 2, 0), (.3, .7, 7, 1, 0)], 'crown': dict(n=30, centre=(1.1, 0, 4.2), R=3.0, H=4.1, size=1.0, zpow=.8, void=1, fill=9, skirt=8)}
# second row, photos 180, 184, 187, 23: round evergreen, straight clear trunk, steep limbs, flat lifted underside. ROUND is the dense one (187, left), LOW the looser one (187, middle)
ROUND = dict(tip=.006, ex=.5, trunk=.14, step=.3, kill=.55, wob=.14, up=.08, twist=.004, lift=.06, knees=1, thin=.005, pts=ball_points, fork=2.8, lean=(.01, -.01), base=3.1, share=(.34, .46, .20), n=25, R=3.4, H=8.0, size=(.52, .74), leaves=3000, cells=[(c % 4 / 4, c // 4 / 2, .25, .5) for c in range(8)], limbs=[(.4, 1.0, 5, 0, .4), (2.0, 1.1, 5, 1, 0), (3.6, 1.0, 5, 0, -.4), (5.2, 1.08, 5, 1, 0)])
LOW = {**ROUND, 'trunk': .12, 'fork': 2.4, 'base': 2.65, 'share': (.04, .36, .60), 'n': 24, 'kill': .42, 'gaps': .36, 'R': 2.8, 'H': 6.2, 'size': (.38, .56), 'leaves': 1350, 'limbs': [(1.0, 1.0, 4, 0, .4), (2.9, 1.15, 5, 1, 0), (4.9, 1.0, 5, 0, -.4)]}
if __name__ == '__main__':
    import time
    for n, s, sp in (('square', 11, SQUARE), ('square', 12, SQUARE), ('square', 13, SQUARE), ('kerb', 21, KERB), ('kerb', 22, KERB), ('kerb', 23, KERB), ('round', 31, ROUND), ('low', 32, LOW)): t = time.time(); print(n, s, build(s, sp)[2], round(time.time() - t, 1))
