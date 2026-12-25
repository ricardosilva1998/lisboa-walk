# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What both stadiums have besides the rows: gates with stairs, the players' tunnel, the ground outside, roof made from the laser table. Used by the two build.py."""
from kit import *
WAYS = []          # every way in as a line of points (own frame) -> data/ways.json; check.mjs walks each one
HEADS, PITS = [], []          # where the way up breaks through the rows, and where its two flights lie: nothing of the stand may run through
def gate(ring, low, up, s, first, front, ground, z0, lobby=23.5, hull=16.9, c=(.44, .43, .41), tidy=False):          # tidy: side walls end under the ceiling, frame set on the curved front, no lamp under the sloping ceiling
    """One way in: door in the front -> steps -> walkway behind the lower tier (z0); beside it two flights to the mouth in the upper tier. front(s): depth of the front, ground(s): level outside. returns the two openings (s ranges) of walkway wall and front."""
    d2 = up.rows[first][1]; f, d1, z1 = vomitory(up, s, first, light=True, open_=True); mid = (z0 + z1)/2; run = np.ceil((z1 - z0)/2/.17)*.29; a = d1 + .9; b = a + run; A0, A1, B0, B1, C0, C1 = -8.6, -5.2, -5., -1.75, -1.5, 1.5; H = 2.7; door = ring_s(f, (A0 + A1)/2, 32)          # the door stands 7 m beside s: its own depth and its own ground
    df, zc = float(front(door)), float(ground(door)); w = np.ceil(abs(z0 - zc)/.165)*.3; m = max(lobby + 3.4, df - 2.5 - w); inner = low.rows[-1][1]
    # A: from outside to the walkway
    st = steps(m, z0, m + w, zc, .165); path = [(inner - .45, z0 - .01), *st, (df + .3, zc)]; f.floor('fn', A0, A1, path, c); ln = [(inner, z0), (m, z0), (m + w, zc), (df, zc)]; hi = [(d, z + H) for d, z in ln]
    over = [(d, z + H + 3.6) for d, z in ln]
    if tidy: sleeve(f, (A0, A1), [float(front(ring_s(f, t, 32))) for t in (A0, A1)], ln, [(inner, z0 + 2.4), (m, z0 + 2.4), (max(df, m + w), zc + H + .3)], lobby + 2.6, c)
    else: f.roof('n', A0, A1, [(inner, z0 + 2.4), (m, z0 + 2.4), (m + w, max(zc, z0 - 2) + H), (df, zc + H + .3)], c); f.side('n', A0, 1, ln, over, c)
    cut = [(d, z) for d, z in ln if d > lobby + 2.7]; f.side('n', A1, -1, [(inner, z0), (lobby, z0)], [(inner, z0 + H), (lobby, z0 + H)], c)
    if not tidy: f.side('n', A1, -1, [(lobby + 2.6, z0), *cut], [(lobby + 2.6, z0 + H + 3.6), *[(d, z + H + 3.6) for d, z in cut]], c)
    # lobby, flight out, landing, flight in
    a = max(a, lobby + 2.6); b = a + run; f.floor('fn', A1 - .05, B1, [(lobby, z0), (a, z0)], c); f.roof('n', A1, B1, [(lobby, z0 + H), (a + 1.5, z0 + H)], c); f.cross('n', lobby, 1, A1, B1, z0, z0 + H, c)
    f.floor('fn', B0, B1, steps(a, z0, b, mid), c); f.floor('fn', B0, C1, [(b, mid), (b + 2.8, mid)], c); f.floor('fn', C0, C1, steps(b, mid, a, z1)[0:], c); f.floor('fn', C0, C1, [(d1 - .05, z1), (a, z1)], c)
    f.side('n', B0, 1, [(a, z0), (b, mid), (b + 2.8, mid)], [(a, z0 + H), (b, mid + H), (b + 2.8, mid + H)], c); f.side('n', B1, -1, [(lobby, z0), (a, z0), (b, mid)], [(lobby, z0 + H), (a, z0 + H), (b, mid + H)], c)
    f.side('n', C0, 1, [(d1, z1), (a, z1), (b, mid)], [(d1, z1 + H), (a, z1 + H), (b, mid + H)], c); f.side('n', C1, -1, [(d1, z1), (a, z1), (b, mid), (b + 2.8, mid)], [(d1, z1 + H), (a, z1 + H), (b, mid + H), (b + 2.8, mid + H)], c)
    f.cross('n', b + 2.8, -1, B0, C1, mid, mid + H, c); f.roof('n', B0, B1, [(a + 1.5, z0 + H + .4), (b, mid + H)], c); f.roof('n', B0, C1, [(b, mid + H), (b + 2.8, mid + H)], c); f.roof('n', C0, C1, [(d1, z1 + H), (a, z1 + H), (b, mid + H)], c)
    for d, t, z in ((lobby + 1.6, -3.4, z0 + H), (b + 1.4, 0, mid + H), (inner + 4, -6.9, z0 + 2.4), *([] if tidy else [(m + w + 1, -6.9, zc + H + .2)])): add('n', 'lamp', box(f.pt(t, d, 0), f.t, 1.4, .25, z - .08, z - .02), (1, 1, .95))
    e = [f.pt(t_, d_, 0) for t_, d_ in ((B0 - .2, d1 + 3.7), (B0 - .2, b + 3), (C1 + .2, b + 3), (C1 + .2, d1 + 3.7))]; hz = z1 + 1.9; add('fn', 'concrete', np.concatenate([face(quad(*[np.r_[p[:2], h] for p, h in ((q0, hull), (q1, hull), (q1, hz), (q0, hz))]), np.r_[w_, 0]) for q0, q1, w_ in ((e[0], e[1], -f.t), (e[1], e[2], f.n), (e[2], e[3], f.t))] + [face(quad(*[np.r_[p[:2], hz] for p in e]), (0, 0, 1))]), np.array(c)*.42)          # the grey box over the flights
    assert b + 2.8 < df - .3, f'stairs at {s} reach through the front: {b + 2.8:.1f} > {df:.1f}'
    jambs(f, -1.2, 1.2, d1, z1 - .1, z1 + 2.3, c, .4, .5); jambs(f, A0, A1, df, zc - .3, zc + H + .3, c) if not tidy else frame_on(ring, f, A0, A1, df, front, zc - .3, zc + H + .3, c); jambs(f, A0, A1, inner, z0 - .1, z0 + 2.4, c)
    A, B, C = (A0 + A1)/2, (B0 + B1)/2, 0.; HEADS.append(f.span(C0 - .1, C1 + .1, d1 + 1.5)); PITS.append(f.span(B0 - .1, C1 + .1, d1 + 3)); WAYS.append([[*f.pt(t, d, z).round(3).tolist()] for t, d, z in ((A, df + 2.5, zc), (A, df, zc), (A, m + w, zc), (A, m, z0), (A, lobby + 1.3, z0), (A, inner - 1., z0))]); WAYS.append([[*f.pt(t, d, z).round(3).tolist()] for t, d, z in ((A, lobby + 1.3, z0), (B, lobby + 1.3, z0), (B, a, z0), (B, b, mid), (B, b + 1.4, mid), (C, b + 1.4, mid), (C, b, mid), (C, a, z1), (C, d1, z1), (C, up.rows[first][0] + .2, z1))])
    return f.span(A0, A1, inner), f.span(A0, A1, df)
def sleeve(f, ts, ends, ln, top, open_, c):          # side walls and ceiling of a passage that end on the curved front (its depth at both sides: ends); the right wall begins at open_
    at = lambda line, d: float(np.interp(d, *np.array(line).T)); near = min(ends); cut = lambda line, a, b: [(a, at(line, a)), *[q for q in line if a < q[0] < b], (b, at(line, b))]
    for t, e, a, g in zip(ts, ends, (ln[0][0], open_), (1, -1)): d = sorted({q[0] for q in cut(ln, a, e) + cut(top, a, e)}); f.side('n', t, g, [(v, at(ln, v)) for v in d], [(v, at(top, v) + .1) for v in d], c)
    f.roof('n', *ts, cut(top, top[0][0], near), c); add('n', 'concrete', face(quad(*[f.pt(t, d, at(top, d)) for t, d in ((ts[0], near), (ts[1], near), (ts[1], ends[1]), (ts[0], ends[0]))]), (0, 0, -1)), c)
def jambs(f, a, b, d, z0, z1, c, w=.6, deep=.9):          # frame of a door: hides the slit where the straight passage meets the curved wall
    for t in (a - w/2, b + w/2): add('n', 'concrete', box(f.pt(t, d, 0), f.t, w, deep, z0, z1), c)
    add('n', 'concrete', box(f.pt((a + b)/2, d, 0), f.t, b - a + 2*w, deep, z1 - .02, z1 + .45), c)
def frame_on(ring, f, a, b, d, front, z0, z1, c, w=.6, deep=.9):          # the same, but each post stands on the front where the front really is, 10 cm into the opening: that hides the edge of the front wall
    q = [ring.pt(v, float(front(v)), 0)[:2] for v in (ring_s(f, t, d) for t in (a - w/2 + .1, b + w/2 - .1))]; t = q[1] - q[0]; l = float(np.hypot(*t)); t = t/l
    for p in q: add('n', 'concrete', box(p, t, w, deep, z0, z1), c)
    add('n', 'concrete', box((q[0] + q[1])/2, t, l + w, deep, z1 - .02, z1 + .45), c)
def boards(x, y, tint, back=(.012, .013, .015)):          # low boards on three sides of the pitch, switched off, no word on them; the side of the benches stays open
    for a, b in ([((x, q), (x, q + 14.6)) for q in np.arange(-46.5, 40, 15.7)] + [((q, g*y), (q + 12.6, g*y)) for g in (-1, 1) for q in (-28., -14., 1.4, 15.4)]):
        a, b = np.array(a), np.array(b); u = (b - a)/np.hypot(*(b - a)); add('n', 'dark', box((a + b)/2, u, np.hypot(*(b - a)), .14, .04, .92), back); add('n', 'paint', box((a + b)/2, u, np.hypot(*(b - a)) + .04, .2, .92, .98), tint); wall(a, b, -.5, 1.2)
def ring_s(f, t, d): a, b = f.span(t - .01, t + .01, d); return (a + b)/2
def tunnel(ring, low, s, front, ground, rim, w=2.2, head=2.7, c=(.44, .43, .41)):
    """The players' way: open cut through the first rows, covered passage, steps up to the front. returns the opening in the front."""
    f = ring.frame(s); k = next(i for i, r in enumerate(low.rows) if r[2] > head + .25); a, b = f.span(-w, w, low.rows[k][0]/2); low.cut(a, b, 0, k); d0 = low.rows[k][0]; zc = ground(s); df = float(front(s)); n = np.ceil(zc/.165)*.3; m = df - 3 - n
    f.floor('fn', -w, w, [(-.3, 0), (m, 0), *steps(m, 0, m + n, zc, .165)[1:], (df + .3, zc)], c, 'floor_concrete'); ln = [(d0, 0), (m, 0), (m + n, zc), (df, zc)]
    for g in (-1, 1): f.side('n', g*w, -g, ln, [(d, z + head + .6) for d, z in ln], c); f.side('n', g*w, -g, [(0, 0), (d0, 0)], [(0, low.rows[0][2] + .9), (d0, low.rows[k][2] + .9)], c); f.side('n', g*(w + .15), g, [(0, 0), (d0, 0)], [(0, low.rows[0][2] + .9), (d0, low.rows[k][2] + .9)], c, solid=False); add('n', 'concrete', face(quad(*[f.pt(t, d, z) for t, d, z in ((g*w, 0, low.rows[0][2] + .9), (g*(w + .15), 0, low.rows[0][2] + .9), (g*(w + .15), d0, low.rows[k][2] + .9), (g*w, d0, low.rows[k][2] + .9))]), (0, 0, 1)), c)
    jambs(f, -w, w, df, zc - .3, zc + head, c)
    f.roof('n', -w, w, [(d0, head), (m, head), (m + n, zc + head), (df, zc + head)], c); f.cross('n', d0, -1, -w, w, head, low.rows[k][2] + .9, c, solid=False); f.cross('n', d0 + .15, 1, -w, w, low.rows[k][2] - .1, low.rows[k][2] + .9, c); f.cross('n', d0 - .02, -1, -w - .15, w + .15, low.rows[k][2] + .45, low.rows[k][2] + .9, rim, 'paint', False)
    for g in (-1, 1): f.side('n', g*(w - .015), -g, [(d0 + .2, .95), (m, .95), (m + n, zc + .95), (df - .5, zc + .95)], [(d0 + .2, 1.35), (m, 1.35), (m + n, zc + 1.35), (df - .5, zc + 1.35)], rim, 'paint', False)          # band in the club's colour
    for d in np.arange(d0 + 1.5, m, 4.): add('n', 'lamp', box(f.pt(0, d, 0), f.t, 1.6, .25, head - .08, head - .02), (1, 1, .95))
    WAYS.append([[*f.pt(0, d, z).round(3).tolist()] for d, z in ((df + 2.5, zc), (df, zc), (m + n, zc), (m, 0), (-2., 0))])
    return f.span(-w, w, df)
def level(z, k):          # paved ground: no bump or peak shorter than about k steps (parked lorries, walls and stairs in the laser), then even
    n = len(z); w = np.stack([np.roll(z, i) for i in range(-k, k + 1)]); return smooth(np.percentile(w, 40, axis=0), 3*k)
def inner(Z, t, i):          # the inner strip lets the laser through to the stands: its first i heights continue the line of the ones behind
    x = np.array(t); A = np.c_[x[i:-1], np.ones(len(x) - 1 - i)]; k = np.linalg.lstsq(A, Z[:, i:-1].T, rcond=None)[0]; Z = Z.copy(); Z[:, :i] = x[:i]*k[0][:, None] + k[1][:, None] + (Z[:, i] - x[i]*k[0] - k[1])[:, None]; return Z
def hangers(p, t, half, z, roof_z, tint):          # what a screen hangs from
    for x in (-half*.8, -half*.27, half*.27, half*.8): q = p[:2] + t*x; h = float(roof_z(q)); add('n', 'metal', np.concatenate([tube([np.r_[q, z - .2], np.r_[q, h - .3]], .11, 6), beam(np.r_[q, z], np.r_[q + t*(half*.5 if x < 0 else -half*.5), h - .3], .1)]), tint)
def ground_ring(ring, L, inner, outer, z_in, m=4, c=(.30, .29, .27), mat='floor_plaza', steep=None, lay=None):
    """Ground from the front to our border, heights from the laser; under the roof it carries the level of the street before it."""
    s = ring.grid(m); e = ring.edge(s); D = [inner(s), e + 1, e + (outer(s) - e)*.33, e + (outer(s) - e)*.66, outer(s)]; q = [ring.pt(s, d, 0) for d in D]; z = [z_in(s), z_in(s)] + [level(L.at(p, 'low')[:-1], 3*m) for p in q[2:]]; z = [np.r_[v, v[:1]] if len(v) < len(s) else v for v in z]
    if steep:          # one straight slope from the wall to the border, never steeper than this
        way = np.maximum(outer(s) - e - 1, .1); b = level(z[-1][:-1], 4*m); b = np.r_[b, b[:1]]; b = z[0] + np.clip(b - z[0], -steep*way, steep*way); b = smooth(b[:-1], 4*m); b = np.r_[b, b[:1]]; z = [z[0], z[0]] + [z[0] + (b - z[0])*(d - D[1])/way for d in D[2:]]
    A_ = ring.pt(s, 0*s, 0)[:, :2]; B_ = ring.pt(s, 0*s + 1, 0)[:, :2] - A_; D[-1] = np.array(D[-1], float); z[-1] = np.array(z[-1], float)
    for i in range(1, len(s) - 1, 2):          # place.json keeps every second point: between them our edge must run straight, or city's ground leaves a slit of up to 24 cm
        p, r = q[-1][i - 1, :2], q[-1][i + 1, :2]; D[-1][i], v = np.linalg.solve(np.c_[B_[i], p - r], p - A_[i]); z[-1][i] = z[-1][i - 1]*(1 - v) + z[-1][i + 1]*v
    q[-1] = ring.pt(s, D[-1], 0)
    T = np.concatenate([ring.sweep(s, [(d0, z0), (d1, z1)]) for d0, z0, d1, z1 in zip(D, z, D[1:], z[1:])]); n = len(T); w = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); w = np.hypot(*w[:, :2].T)/np.maximum(np.abs(w[:, 2]), 1e-6); print('ground outside: steepest', round(float(w.max()), 3), 'over 1 in 10:', int((w > .1).sum()), 'of', n); k = 1 + .10*glb.noise(T.reshape(-1, 3)[:, :2], 9, 3) + .05*glb.noise(T.reshape(-1, 3)[:, :2], 2.7, 4); add('f' if lay else 'fn', mat, T, np.clip(np.array(c)*k.reshape(-1, 3, 1), 0, 1)); Q = np.stack([np.c_[p[:, :2], h] for p, h in zip(q, z)]); on = lambda s_, v_: (lambda v_, i: (lambda A: A[i, np.arange(len(v_))]*(1 - v_ + i)[:, None] + A[i + 1, np.arange(len(v_))]*(v_ - i)[:, None])(np.stack([np.stack([np.interp(np.mod(s_, ring.N), s, b[:, a]) for a in range(3)], -1) for b in Q])))(np.asarray(v_, float), np.minimum(np.asarray(v_, float).astype(int), len(Q) - 2))
    def spot(s_, d_):          # point on this ground at ring position s_, d_ metres outside the roof's edge
        r = np.array([float(np.interp(np.mod(s_, ring.N), s, d)) for d in D]) - float(ring.edge(s_)); return on(np.array([s_]), np.array([np.interp(d_, r, np.arange(len(r)))]))[0]
    ring.spot = spot
    if lay:          # the near view: same surface, finer, one material and colour per field. lay(s, v, metres outside the edge) -> [(material, colour, which)]
        cuts, belts = lay['cuts'], np.unique(np.r_[np.arange(5), lay['belts']]); g = ring.grid(m, cuts); g[-1] = ring.N; P = np.stack([on(np.r_[g[:-1], ring.N - 1e-9], np.full(len(g), v)) for v in belts]); sm, vm = np.meshgrid((g[1:] + g[:-1])/2, (belts[1:] + belts[:-1])/2); T = quad(P[:-1, :-1].reshape(-1, 3), P[1:, :-1].reshape(-1, 3), P[1:, 1:].reshape(-1, 3), P[:-1, 1:].reshape(-1, 3)); sm, vm = np.tile(sm.ravel(), 2), np.tile(vm.ravel(), 2); left = np.ones(len(T), bool)
        for mat_, c_, which in lay['fields']:
            w = which(sm, vm) & left; left &= ~w
            if w.any(): X = T[w].reshape(-1, 3)[:, :2]; k = 1 + .10*glb.noise(X, 9, 3) + .06*glb.noise(X, 2.7, 4); add('n', mat_, T[w], np.clip(np.array(c_)*k.reshape(-1, 3, 1), 0, 1))
        assert not left.any()
    q[-1][:, 2] = z[-1]; return q[-1][:-1]
def lamp_post(p, u, h=9., c=(.42, .43, .43)):          # tall street lamp with two arms along u; 'fine' casts no shadow: the page's shadow picture breaks thin poles into blobs
    p = np.asarray(p, float); u = np.r_[np.asarray(u, float)[:2]/np.hypot(*u[:2]), 0]; add('n', 'fine', np.concatenate([tube([p - (0, 0, .3), p + (0, 0, h)], [.11, .06], 8), box(p[:2], u, .34, .34, p[2] - .2, p[2] + .22)] + [tube([p + (0, 0, h - .15), p + u*g*1.5 + (0, 0, h + .2)], .04, 5) for g in (-1, 1)] + [box(p[:2] + u[:2]*g*1.75, u, .75, .28, p[2] + h + .14, p[2] + h + .26) for g in (-1, 1)]), c); add('n', 'lamp', np.concatenate([box(p[:2] + u[:2]*g*1.75, u, .6, .2, p[2] + h + .11, p[2] + h + .135) for g in (-1, 1)]), (.9, .9, .85)); posts.append([*p[:2].tolist(), .2, p[2] - 1, p[2] + 3])
def hurdle(a, b, c=(.50, .51, .52)):          # steel crowd barrier from a to b (photo 42)
    a, b = np.asarray(a, float), np.asarray(b, float); u = (b - a)/np.linalg.norm(b - a); n = np.array([-u[1], u[0], 0]); up = np.array((0, 0, 1.)); T = [beam(a + up*.2, a + up*1.1, .045), beam(b + up*.2, b + up*1.1, .045), beam(a + up*1.1, b + up*1.1, .045), beam(a + up*.22, b + up*.22, .035)] + [beam(a + (b - a)*v + up*.22, a + (b - a)*v + up*1.1, .02) for v in np.linspace(0, 1, 13)[1:-1]] + [beam(e - n*.3 + up*.03, e + n*.3 + up*.03, .045) for e in (a + u*.25, b - u*.25)] + [beam(e + up*.03, e + up*.22, .045) for e in (a + u*.25, b - u*.25)]; add('n', 'fine', np.concatenate(T), c); wall(a, b, a[2] - .5, a[2] + 1.2)
def bollard(p, c=(.30, .31, .32)): p = np.asarray(p, float); add('n', 'metal', tube([p - (0, 0, .2), p + (0, 0, .95), p + (0, 0, 1.)], [.09, .09, .05], 8), c); posts.append([*p[:2].tolist(), .12, p[2] - 1, p[2] + 1.2])
def bars(c, t, w, z0, z1, tint, back=(.012, .018, .016), gap=.2):          # barred opening in a wall: darkness, upright bars, frame. c on the wall, t along it, outside to the right of t
    t = np.asarray(t, float)[:2]/np.hypot(*t[:2]); n = np.array([t[1], -t[0]]); add('n', 'dark', box(c + n*.03, t, w, .06, z0, z1), back); add('n', 'fine', np.concatenate([box(c + n*.1 + t*x, t, .045, .045, z0, z1)[:8] for x in np.arange(-w/2 + gap/2, w/2, gap)] + [box(c + n*.1, t, w, .07, v, v + .08) for v in (z0 + .05, (z0 + z1)/2, z1 - .1)] + [box(c + n*.08 + t*g*w/2, t, .12, .16, z0, z1)[:8] for g in (-1, 1)]), tint)
def slats(c, t, w, z0, z1, tint, back=(.02, .022, .024), gap=.3):          # louvres or a roller shutter
    t = np.asarray(t, float)[:2]/np.hypot(*t[:2]); n = np.array([t[1], -t[0]]); add('n', 'dark', box(c + n*.02, t, w, .05, z0, z1), back); add('n', 'fine', np.concatenate([box(c + n*.09, t, w, .14, v, v + gap*.45, w, .04) for v in np.arange(z0, z1 - gap*.4, gap)] + [box(c + n*.09 + t*g*w/2, t, .12, .2, z0 - .05, z1 + .05)[:8] for g in (-1, 1)] + [box(c + n*.09, t, w + .12, .2, v, v + .1) for v in (z0 - .1, z1)]), tint)
def board_back(p, u, half, z0, z1, tint):          # what a screen shows from behind: steel grid, two service walks with rails, cabinets. u: to the pitch
    u = np.asarray(u, float)[:2]; t = np.array([-u[1], u[0]]); q = lambda x, o, z: np.r_[p[:2] - u*(.45 + o) + t*x, z]; X = np.linspace(-half, half, int(half*2/1.6) + 1); Z = np.linspace(z0, z1, 5); T = [beam(q(x, .1, z0), q(x, .1, z1), .12) for x in X] + [beam(q(-half, .1, z), q(half, .1, z), .12) for z in Z] + [beam(q(X[i], .1, Z[j]), q(X[i + 1], .1, Z[j + 1]), .07) for i in range(len(X) - 1) for j in (0, 2)]
    for z in (Z[0] + .1, Z[2]): T += [box(q(0, .55, 0)[:2], t, half*2, .9, z, z + .06)] + [beam(q(-half, 1., z + v), q(half, 1., z + v), .05) for v in (.55, 1.05)] + [beam(q(x, 1., z), q(x, 1., z + 1.05), .05) for x in X]
    add('n', 'metal', np.concatenate(T), tint); add('n', 'metal', np.concatenate([box(q(x, .3, 0)[:2], t, w, .4, z + .1, z + h) for x, w, h, z in ((-half*.7, 1.1, 1.5, Z[2]), (-half*.1, .8, 1.2, Z[2]), (half*.55, 1.3, 1.5, Z[2]), (half*.2, .9, 1.4, Z[0] + .1))]), (.30, .31, .32))
def roof_table(L, edge, hole, n, t, near=2.5, lines=()):
    """Points and heights of the roof over n directions and the shares t between opening and edge. Four mirrored values are averaged: that takes the noise out."""
    w = (np.arange(n) + .5)*2*np.pi/n; far = oval_at(edge, w); near_ = oval_at(hole, w); P = near_[:, None] + (far - near_)[:, None]*np.array(t)[None, :, None]; r = np.hypot(*(far - near_).T); lo = np.array([max(x, near*1.6/60) for x in t])
    Z = np.stack([L.at(near_ + (far - near_)*np.clip(x, (near + 2)/r, 1 - 3/r)[:, None], how=lambda a, axis: np.percentile(a, 35, axis=axis)) for x in lo], 1); m = lambda A, i: A[i]; j = np.arange(n); Z = (Z + Z[(n - 1 - j) % n] + Z[(n//2 - 1 - j) % n] + Z[(j + n//2) % n])/4; return P, smooth(Z, 2)
def oval_at(poly, w):          # the point of a closed line in the directions w
    a = np.unwrap(np.arctan2(poly[:, 1], poly[:, 0])); a = a if a[-1] > a[0] else -a; o = np.argsort(np.mod(np.arctan2(poly[:, 1], poly[:, 0]), 2*np.pi)); p = poly[o]; b = np.mod(np.arctan2(p[:, 1], p[:, 0]), 2*np.pi); r = np.interp(np.mod(w, 2*np.pi), np.r_[b[-1] - 2*np.pi, b, b[0] + 2*np.pi], np.hypot(*np.r_[p[-1:], p, p[:1]].T)); return np.c_[np.cos(w), np.sin(w)]*r[:, None]
def shell(P, Z, layers, m, colour, up=True, thick=0):          # roof skin over the table; colour (n, k-1, 3)
    n, k = Z.shape; Q = np.concatenate([P, (Z - thick)[..., None]], -1); Q = np.concatenate([Q, Q[:1]])
    for i in range(k - 1): T = quad(Q[:-1, i], Q[:-1, i + 1], Q[1:, i + 1], Q[1:, i]); add(layers, m, T if up else T[:, ::-1], np.tile(np.broadcast_to(colour(i), (n, 3)), (2, 1)))
def truss(points, high, n, w=.12, web=True):          # flat girder below a line of points: two chords and a zigzag
    P = np.asarray(points, float); t = np.linspace(0, 1, n + 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda x: np.stack([np.interp(x*l[-1], l, P[:, i]) for i in range(3)], -1); a = at(t); b = a - np.c_[np.zeros((n + 1, 2)), np.interp(t, np.linspace(0, 1, len(high)), high)]; T = [tube(a, w*.7, 4), tube(b, w*.7, 4)]
    if web: T += [beam(a[i], b[i + 1], w*.7) if i % 2 else beam(b[i], a[i + 1], w*.7) for i in range(n)]
    return np.concatenate(T)
def parking(P, R, L, room, houses, where, save, seed=12, free=.22, along=()):          # cars in a row along the outer rim, as on the road beside both walls (photos Luz 42, 47, 73, Alvalade 47, 65); only where nothing else stands and no street or way in crosses -> data/cars.json
    way = shapely.union_all([LineString(L.own(np.array(w['pts']))).buffer(3.4) for w in json.loads((P/'data/osm.json').read_text())['ways'] if w['id'] not in along and w['tags'].get('highway') and len(w['pts']) > 1 and w['tags'].get('tunnel', 'no') == 'no'] + [LineString([q[:2] for q in w]).buffer(4) for w in WAYS]); big = houses.buffer(1.); cars, lines = [], []; r = np.random.default_rng(seed)
    for s in np.concatenate([np.arange(a, b, .01) for a, b in where]):
        far = room(s); p = R.spot(s, far - 2.6); u = R.out(s); d = np.array([-u[1], u[0]]); foot = Polygon([p[:2] + d*a*2.6 + u*b*1.25 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        if cars and np.hypot(*(p[:2] - cars[-1][0][:2])) < 5.6 or far < 8 or foot.intersects(way) or foot.intersects(big) or any(foot.distance(Point(q[0], q[1])) < q[2] + .3 for q in posts): continue
        a, b = (R.spot(s + e*1.6/R.speed(s, float(R.edge(s))), far - 2.6)[2] for e in (-1, 1)); cars.append((p, d, (b - a)/3.2)); lines += [box(p[:2] + d*e, u, 2.2, .1, p[2] - .05, p[2] + .012 + abs(b - a)*.45)[-4:] for e in (-2.75, 2.75)]
    add('n', 'paint', np.concatenate(lines), (.62, .62, .59)); cars = [c for c in cars if r.random() >= free]; hue = r.choice(['silver', 'white', 'black', 'grey', 'blue', 'red'], len(cars), p=[.24, .26, .18, .2, .07, .05]); turn = lambda v: v/np.hypot(*v)
    if save: (P/'data/cars.json').write_text(json.dumps([[*np.round(L.world(p), 3).tolist(), *np.round(turn((d[0]*L.v + d[1]*L.u)*g), 4).tolist(), round(float(k*g), 4), str(h)] for (p, d, k), h, g in zip(cars, hue, r.choice([-1, 1], len(cars), p=[.15, .85]))])); print(len(cars), 'cars')
def border(P, outline, L, name, add_):          # place.json
    o = L.world(outline[:, :2]); f = P/'place.json'; f.write_text(json.dumps(dict(name=name, add=add_, outline=np.round(o[::2], 2).tolist(), height=np.round(outline[::2, 2] + L.z, 2).tolist(), hide=[], noCars=[]), ensure_ascii=False, indent=1) + '\n')
