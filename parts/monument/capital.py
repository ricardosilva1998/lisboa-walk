# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Capital of the column (step C4), built from single solid pieces that overlap: no height field, no blur, no thinning. Heights are metres above the foot of the marble base, as in model.py.
Every piece is one formula sampled twice: closely for the bake (fine), coarsely for part.glb (light), so both surfaces lie on each other and the light one keeps every hollow.
Side coordinates (u along the side, o distance from the axis, z). half = pieces that also come mirrored (8 times), side = pieces that come 4 times; a corner piece is a side piece on the diagonal.
Places were triangulated from photos 288 and 236 with their solved cameras (NOTES.md, C4)."""
import numpy as np
import ornament

FINE = True
def n_(light, fine): return fine if FINE else light
A = lambda *p: np.array(p, float)
unit = lambda v: np.asarray(v, float) / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
lerp = lambda x, *pts: np.interp(x, *zip(*pts))
def spl(P, s):
    """Smooth curve through the rows of P (Catmull-Rom), s = 0..1."""
    P = np.asarray(P, float); n = len(P); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); x = np.clip(np.asarray(s, float), 0, 1) * (n - 1); i = np.minimum(x.astype(int), n - 2); f = (x - i)[..., None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)

def grid(P, out):
    """Rows x columns of points -> (verts, triangles) facing `out` (one direction, or one per point)."""
    P = np.asarray(P, float); n, m, _ = P.shape; v = P.reshape(-1, 3); i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); t = np.vstack([np.column_stack([i, i + 1, i + m + 1]), np.column_stack([i, i + m + 1, i + m])])
    c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); t, c = t[np.linalg.norm(c, axis=1) > 1e-9], c[np.linalg.norm(c, axis=1) > 1e-9]; o = np.broadcast_to(out, P.shape).reshape(-1, 3)
    return v, t if np.sum(c * o[t].mean(1)) > 0 else t[:, ::-1]

def tube(P, r, ns, steps, flat=None):
    """Round bar along P; r = radius or one per control point; flat = (direction, factor) squashes it."""
    s = np.linspace(0, 1, steps + 1); C = spl(P, s); R = np.interp(s, np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)); T = unit(np.gradient(C, axis=0)); a = np.cross(T[0], [0, 0, 1.]); a = np.cross(T[0], [1., 0, 0]) if np.linalg.norm(a) < .3 else a; N = [unit(a)]
    for t in T[1:]: N.append(unit(N[-1] - t * (N[-1] @ t)))
    N = np.array(N); B = np.cross(T, N); th = np.linspace(0, 2 * np.pi, ns + 1); d = N[:, None] * np.cos(th)[:, None] + B[:, None] * np.sin(th)[:, None]
    if flat: e = unit(flat[0]); d = d - e * (d @ e)[..., None] * (1 - flat[1])
    return grid(C[:, None] + d * R[:, None, None], d)

def turned(c, ax, prof, na, e1=None, a0=0., a1=2 * np.pi, mod=None, stretch=1.):
    """Turned body: prof = [(radius, height along ax)]; mod(angle, row) -> extra radius."""
    ax = unit(ax); e1 = unit(np.cross(ax, [0, 0, 1.]) if e1 is None else e1); e2 = np.cross(ax, e1); th = np.linspace(a0, a1, na + 1); r, h = np.array(prof, float).T; d = e1 * np.cos(th)[:, None] + e2 * np.sin(th)[:, None] * stretch
    R = r[:, None] + (0 if mod is None else mod(th, np.arange(len(r))[:, None])); P = np.asarray(c, float) + d[None] * R[..., None] + ax * h[:, None, None]
    g = np.gradient(np.column_stack([r, h]), axis=0); nr = d[None] * g[:, 1][:, None, None] - ax * g[:, 0][:, None, None]; return grid(P, nr if h[-1] >= h[0] else -nr)
def rounded(prof, k):
    """Finer profile for the bake: every corner of the line gets a small round edge."""
    p = np.asarray(prof, float)
    if not FINE: return p
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        q = min(k, .4 * np.linalg.norm(b - a), .4 * np.linalg.norm(c - b)); s, e = b + unit(a - b) * q, b + unit(c - b) * q; out += [(1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e for t in np.linspace(0, 1, 5)]
    out.append(p[-1]); return np.array(out)
ball = lambda c, r: turned(c, (0, 1, 0), [(r * np.sin(a), -r * np.cos(a)) for a in np.linspace(0, np.pi, n_(3, 13) + 1)], n_(5, 20))

# ---------------------------------------------------------------- the pieces
K, MID = 1.27, 1.17; side_out = ornament.side_out; diag = lambda r, t, z: np.stack(np.broadcast_arrays((r - t) / 2 ** .5, (r + t) / 2 ** .5, z), -1)      # diag: r along the diagonal, t across it
PLANE0 = A(0, 1.117, 20.616); PV = unit(A(0, .261, .652)); PN = A(0, PV[2], -PV[1])      # the arms lean out: middle of the shield's face, its up and its outward direction
plane = lambda x, y, w: PLANE0 + np.asarray(x, float)[..., None] * A(1, 0, 0) + np.asarray(y, float)[..., None] * PV + np.asarray(w, float)[..., None] * PN

def wave(t):
    """Top line of the plate along a side, t = 0 middle .. 1 corner: rises from the middle to the corner fan (read from 288 and 236)."""
    return np.interp(t, *zip(*[(q, float(spl(np.array(TOPLINE)[:, 1:], (q_ + f) / (len(TOPLINE) - 1))[0])) for q_ in range(len(TOPLINE) - 1) for f in (0, .25, .5, .75) for q in (TOPLINE[q_][0] + (TOPLINE[q_ + 1][0] - TOPLINE[q_][0]) * f,)] + [TOPLINE[-1]]))
TOPLINE = [(0, 21.385), (.14, 21.41), (.28, 21.47), (.42, 21.545), (.56, 21.59), (.68, 21.60), (.78, 21.56), (.88, 21.48), (1.05, 21.47)]
def plate():
    """Abacus: hollow block, row of tongues, dark groove, upright face with its wavy top line, sloping top."""
    PROF = [(20.60, -.17), (20.80, -.155), (20.95, -.150), (21.04, -.125), (21.11, -.085), (21.165, -.042), (21.196, -.012), (21.246, -.010), (21.249, -.055), (21.262, -.055), (21.264, 0)]
    if not FINE: PROF = [PROF[i] for i in (0, 2, 4, 6, 7, 8, 9, 10)]
    if FINE: z = np.concatenate([np.linspace(20.6, 21.19, 40), np.linspace(21.196, 21.246, 14), [21.249, 21.262, 21.264]]); PROF = list(zip(z, np.interp(z, *zip(*PROF))))
    s = np.linspace(0, 1, n_(8, 700) + 1); rows = []
    def corner(d, x=K):      # where the two hollow sides meet
        for _ in range(12): x = side_out(x) + d
        return x
    for z, d in PROF:
        u = s * corner(d); tong = -(.019 + .004 * np.sin(u * 31)) * np.exp(-(np.cos((u + .004 * np.sin(u * 23)) * np.pi / .092) / .24) ** 2) * (21.196 <= z <= 21.246) * (1 - .45 * (z - 21.196) / .05) if FINE else 0; rows.append(np.column_stack([u, side_out(u) + d + tong, np.full(len(u), z)]))
    c = corner(0); u = s * c; top = wave(u / K)
    face = [np.column_stack([u, side_out(u) + dd, 21.264 + (top - 21.264) * k - dz]) for k, dd, dz in ((0, 0, 0), (.33, 0, 0), (.66, 0, 0), (1, .0, .034), (1, .011, .028), (1, .011, .006), (1, .004, 0)) if FINE or k == 0 or (k == 1 and dd != .0 and dz != .028) or dz == .034]; up = [face[-1], np.column_stack([u * .93, side_out(u) * .93, top - .005]), np.column_stack([u * .55, side_out(u) * .55, np.full(len(u), 21.40)])]
    return [grid(rows, A(0, 1, -.3)), grid(np.array(face), A(0, 1, 0)), grid(np.array(up), A(0, 0, 1))]

LIP = [diag(*p) for p in ((1.330, 0, 20.395), (1.345, .06, 20.402), (1.355, .12, 20.440), (1.355, .18, 20.500), (1.325, .25, 20.535))] + [A(.655, 1.075, 20.455), A(.565, 1.015, 20.34), A(.45, .945, 20.20), A(.36, .870, 20.07), A(.335, .80, 19.95)]      # wavy front edge of the big leaf over the shell, from the corner to the foot
RIM = [diag(*p) for p in ((1.150, 0, 20.470), (1.140, .08, 20.462), (1.105, .17, 20.425), (1.055, .25, 20.345), (1.005, .315, 20.23), (.965, .36, 20.10), (.79, .33, 19.94))]      # outer edge of the shell
def both(P, s):
    """Curve over the whole corner, s = -1..1, from its half with t > 0."""
    s = np.asarray(s, float); c = spl(P, np.abs(s)); return np.where((s < 0)[..., None], c[..., [1, 0, 2]], c)
def corner_leaf():
    """The leaf over the shell: its hollow underside, its rolled edge and the pillow that swells out under the two volutes."""
    s = np.linspace(-1, 1, n_(16, 160) + 1); e, r = both(LIP, s), both(RIM, s); k = np.linspace(0, 1, n_(2, 24) + 1)[:, None, None]; inn = diag(.75, 0, 20.1); under = e * (1 - k) + r * k + A(0, 0, .035) * np.sin(np.pi * k); out = [grid(under, inn - (e + r) / 2 + A(0, 0, -.6))]
    out.append(tube(both(LIP, np.linspace(-1, 1, 41)), .013, n_(4, 12), n_(14, 160)))
    q = np.linspace(-.72, .72, n_(6, 60) + 1); e = both(LIP, q); out.append(grid(np.array([e, e * [.93, .93, 0] + [0, 0, 20.80]]), A(1, 1, 0)))      # stone between the leaf and the discs
    P = [diag(r, t, z) for r, t, z in ((1.30, -.235, 20.570), (1.345, -.175, 20.540), (1.380, -.10, 20.500), (1.392, 0, 20.476), (1.380, .10, 20.500), (1.345, .175, 20.540), (1.30, .235, 20.570))]; out.append(tube(P, [.0, .050, .088, .100, .088, .050, .0], n_(8, 60), n_(8, 100)))
    return out

def shell():
    """Shell in the niche: nine round ribs that fan up from the foot of the corner to a smooth standing rim; deep and hollow."""
    NR = 9; q = np.linspace(-1, 1, NR * n_(4, 26) + 1); a = np.sign(q) * np.abs(q) ** .92; s = np.linspace(0, 1, 61)[::n_(12, 1)]; rim = both(RIM, a * .97); foot = both([diag(.885, 0, 19.90), diag(.88, .10, 19.90), diag(.875, .20, 19.90)], a)
    deep = (rim * [.72, .72, 0] + [0, 0, .985]) * 1.; deep[:, 2] = 19.90 + (rim[:, 2] - 19.90) * 1.02; L = np.hypot(deep[:, 0], deep[:, 1]); deep[:, :2] *= (np.maximum(L, .84) / L)[:, None]
    k = s[:, None, None]; P = foot * (1 - k) ** 2 + 2 * deep * k * (1 - k) + rim * k * k; du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = unit(np.cross(du, dv)); N *= np.sign(np.sum(N * (diag(1.3, 0, 19.9) - P), -1).sum())
    x = 2 * ((q + 1) / 2 * NR % 1.) - 1; x[-1] = 1; x[np.abs(np.abs(x) - 1) < 1e-6] = 1; rib = 1 - np.abs(x) ** 2.6; S = s[:, None]; end = .955 - .06 * x ** 2; prof = np.clip(S / .35, .25, 1) * np.clip((end - S) / .06 + 1, 0, 1) ** .5
    out = [grid(P + N * (.052 * rib * prof - .014)[..., None], N)]
    m = n_(16, 140); s_ = np.linspace(-1, 1, m + 1); r = both(RIM, s_); c = both(RIM, s_ * .97) * [.955, .955, 1] - A(0, 0, .045); d = unit(r - diag(.93, 0, 20.05)); f = unit(A(1, 1, 0)); lip = np.array([r + d * .030 - f * .06, r + d * .034 + f * .020, r + d * .016 + f * .046, r - d * .010 + f * .042, r - d * .022 + f * .012, r - d * .016 - f * .07])      # a rim of its own, 5 cm thick, free of the leaf over it
    if FINE: lip = np.stack([spl(lip[:, j], np.linspace(0, 1, 16)) for j in range(m + 1)], 1)
    return out + [grid(lip, A(1, 1, -.3))]

def spiral(c, n, R, turns, prof, depth, eye, seg, right=1, wide=.93, start=100., seg_eye=7):
    """Rolled band seen from its end: R(turn) = outer edge of the band, prof = cross section [(share of its width, height)] from the outer edge in, depth = how far its side goes back, eye = profile of the button."""
    n = unit(n); e1 = unit(np.cross(n, [0, 0, 1.])); e1 = e1 if e1[0] > 0 else -e1; e2 = unit(np.cross(e1, n)); e2 = e2 if e2[2] > 0 else -e2
    if not FINE: prof = np.asarray(prof)
    else: prof = rounded(np.asarray(prof) * [.05, 1], .005) / [.05, 1]
    T = np.linspace(0, turns, int(seg * turns) + 1); a = np.radians(start) - right * 2 * np.pi * T; d = e1 * wide * np.cos(a)[:, None] + e2 * np.sin(a)[:, None]; ro, ri = R(T), R(T + 1)
    P = np.array([c + d * (ro + (ri - ro) * w)[:, None] + n * h for w, h in prof]); out = [grid(P, n + .3 * d)]
    w = T <= 1.0001; back = np.array([c + d[w] * (ro[w] + dr)[:, None] + n * h for dr, h in (rounded([(0, -.006), (0, -.03), (-.014, -.045), (-.008, -depth)], .006) if FINE else [(0, prof[1][1]), (-.010, -.050), (-.008, -depth)])]); out.append(grid(back, d[w])); out.append(turned(c, n, rounded(eye, .004), n_(seg_eye, 72), e1)); return out

BAND = [A(1.00, 1.146, 20.955), A(.905, 1.146, 20.990), A(.785, 1.142, 20.985), A(.705, 1.11, 20.925), (A(.645, 1.08, 20.80)), A(.60, 1.045, 20.65), A(.535, 1.00, 20.48), A(.45, .95, 20.30), A(.36, .92, 20.14), A(.31, .815, 19.98)]      # outer edge of the volute's band, from the top of the disc to the foot of the arms
def volutes():
    """Corner volute: flat rim, two turns, stepped collar and pointed button; its band comes up beside the arms from the foot of the capital."""
    R = lambda t: lerp(t, (0, .238), (.35, .240), (.6, .236), (.85, .212), (1.0, .176), (1.35, .162), (1.7, .144), (2.0, .126), (2.4, .106), (2.8, .100), (3.4, .096)); c = A(.895, 1.134, 20.762)
    if FINE: r0 = R; R = lambda t: np.mean([r0(np.maximum(t + d, 0)) for d in np.linspace(-.09, .09, 13)], 0)
    out = spiral(c, A(-.06, 1, -.10), R, 2.0, [(0, -.018), (0, 0), (.70, .004), (.80, -.016), (1, -.018)], .24, [(.120, -.022), (.104, -.018), (.095, .004), (.074, .006), (.070, .026), (.052, .030), (.046, .042), (.022, .088), (.011, .099), (0, .102)] if FINE else [(.110, -.020), (.095, .004), (.072, .010), (.068, .028), (.044, .042), (.014, .094), (0, .102)], n_(19, 200), wide=.86, seg_eye=11)
    G = BAND; I = [A(1.00, 1.130, 20.80), A(.900, 1.130, 20.80), A(.84, 1.135, 20.78), A(.77, 1.11, 20.72), A(.735, 1.10, 20.62), A(.69, 1.085, 20.51), A(.60, 1.035, 20.385), A(.50, .975, 20.265), A(.385, .925, 20.115), A(.33, .80, 19.96)]
    s = np.linspace(0, 1, n_(9, 160) + 1); g, i = spl(G, s), spl(I, s); d = unit(g - i); o = A(0, 1, 0)[None]; f = lambda k, h: g + (i - g) * k + o * h
    rows = [g - o * .20 - d * .01, g - o * .02, f(.03, .010), f(.24, .012), f(.36, -.012), f(.62, -.016), f(.9, -.002), f(1.02, -.004)]
    if not FINE: rows = [rows[i] for i in (0, 2, 3, 5, 7)]
    if FINE: rows = [rows[0]] + [np.array([spl(np.array([r[j] for r in rows[1:]]), k) for j in range(len(s))]) for k in np.linspace(0, 1, 40)]
    def turn(p):      # each volute looks 21 degrees more away from the corner (288): a shear round its middle, so disc, band and both meshes stay together
        w = np.clip((.46 - np.hypot(p[:, 0] - c[0], p[:, 2] - c[2])) / .20, 0, 1); q = p.copy(); q[:, 1] += .38 * (p[:, 0] - c[0]) * w * w * (3 - 2 * w); return q
    return [(turn(p), t) for p, t in out + [grid(np.array(rows), o + .3 * d[None])]]

def leaf(c, nr, w, curl=0.):
    """Free laurel leaf along the curve c (3 points): two swelling halves, a midrib, closed at the back."""
    s = np.linspace(0, 1, n_(4, 26) + 1); C = (1 - s)[:, None] ** 2 * c[0] + 2 * (s * (1 - s))[:, None] * c[1] + (s ** 2)[:, None] * c[2]; T = unit(np.gradient(C, axis=0)); nr = unit(nr); S = unit(np.cross(T, nr)); N = np.cross(S, T); W = w * np.clip(np.sin(np.pi * s ** .82), 0, 1) ** .85 + .004 * (1 - s)
    x = np.linspace(-1, 1, n_(2, 24) + 1); X = np.abs(x); h = (.24 * (1 - X ** 1.7) - (.10 * np.exp(-((X - .16) / .10) ** 2) if FINE else 0) + (.07 * np.exp(-(X / .07) ** 2) if FINE else 0) + (.022 * np.sin(X * 26) * X * (1 - X) * 4 if FINE else 0)); wav = 1 + (.05 * np.sin(s * 23 + c[0][0] * 50) if FINE else 0 * s)
    P = C[:, None] + S[:, None] * (x * (W * wav)[:, None])[..., None] + N[:, None] * (h * W[:, None] - .10 * W[:, None] * X ** 2)[..., None]; back = C[:, None] + S[:, None] * (x * (W * wav)[:, None])[..., None] - N[:, None] * (.10 * W[:, None] + .006 * (X < .99))[..., None]; return [grid(P, N[:, None]), grid(back, -N[:, None])]
STEM = [(.05, -.515), (.24, -.475), (.40, -.315), (.475, -.10), (.505, .10), (.515, .27)]
LAUREL = [(.17, -.60, .41, -.555, .046), (.15, -.54, .35, -.49, .034), (.22, -.47, .44, -.37, .040), (.33, -.39, .54, -.29, .043), (.30, -.42, .41, -.28, .030), (.41, -.30, .49, -.12, .034), (.46, -.23, .64, -.04, .048), (.48, -.06, .60, .08, .042), (.47, -.13, .485, .06, .033),
          (.53, -.03, .66, .13, .046), (.55, .13, .80, .32, .060), (.54, .14, .705, .39, .052), (.52, .14, .57, .43, .046), (.49, .15, .455, .40, .042), (.47, .13, .325, .46, .046), (.45, .09, .285, .36, .060)]      # foot, tip on the plane of the arms, half width (read by casting pixels of 236 and 288 onto that plane)
def ground():
    """Stone behind the leaves, from the edge of the volute's band to the back of the arms."""
    s = np.linspace(0, 1, n_(5, 60) + 1); g = spl(BAND, s) - A(0, .10, 0); y = (g - PLANE0) @ PV; x = .40 * np.sqrt(np.clip(1 - (np.clip(y, -.5, .3) / .52) ** 2, .02, 1)); return [tube(np.array([A(.325, .780, 19.95), A(.345, .860, 20.06), A(.415, .935, 20.20), A(.48, .955, 20.34)]), [.045, .052, .046, .02], n_(5, 24), n_(3, 40)), grid(np.array([g, plane(x, y, np.full(len(y), -.135))]), PN)]
def laurel():
    ground = lambda x, y: lerp(y, (-.55, -.045), (-.3, -.055), (0, -.075), (.25, -.095), (.5, -.12)); out = [tube(np.array([plane(x, y, ground(x, y) + .010) for x, y in STEM]), [.014, .015, .014, .012, .010], n_(4, 10), n_(6, 60))]
    for i, (x0, y0, x1, y1, w) in enumerate(LAUREL):
        L = np.hypot(x1 - x0, y1 - y0); side = 1 if x1 - x0 > (y1 - y0) * .25 else -1; g0, g1 = ground(x0, y0) + .008, ground(x1, y1); bow = side * (.20 if i % 3 else .10); mx, my = (x0 + x1) / 2 - bow * (y1 - y0), (y0 + y1) / 2 + bow * (x1 - x0)
        c = [plane(x0, y0, g0), plane(mx, my, (g0 + g1) / 2 + .045 + .012 * (i % 3)), plane(x1, y1, g1 + .035 + .02 * (i % 2))]; out += leaf(c, PN + A(.35 * side, 0, 0), w * 1.12)
    for x, y in ((.475, .02), (.535, .035), (.50, .085), (.455, -.17), (.27, -.45), (.36, -.36))[:n_(4, 6)]: out.append(ball(plane(x, y, ground(x, y) + .035), .017)); FINE and out.append(ball(plane(x + .020, y + .018, ground(x, y) + .025), .013))
    return out

def cartouche():
    """The sheet behind the shield: an oval whose sides curl forward and end in a scroll at each shoulder; between curl and shield it is deep and dark. Two small scrolls below."""
    th = np.linspace(-np.pi / 2, np.radians(33), n_(10, 160) + 1); ex, ey = .430 * np.cos(th), .490 * np.sin(th); fade = np.clip((np.radians(33) - th) / .35, 0, 1) ** .5; prof = [(1.0, -.17), (1.0, -.062), (.985, -.038), (.93, -.018), (.82, -.016), (.725, .004), (.690, -.010), (.70, -.075), (.60, -.090), (0, -.090)]
    prof = np.vstack([spl(np.array(prof[:8]), np.linspace(0, 1, 50)), prof[8:]]) if FINE else np.array([prof[i] for i in (0, 2, 3, 4, 5, 6, 7, 9)]); low = np.clip((np.sin(-th) - .55) / .45, 0, 1)
    P = np.array([plane(ex * (k + (.12 * low * np.clip((.98 - k) / .2, 0, 1) if k > .65 else 0)), ey * (k + (.12 * low * np.clip((.98 - k) / .2, 0, 1) if k > .65 else 0)), h - .03 * low * (h > -.05)) for k, h in prof]); out = [grid(P, PN + (P - PLANE0) * .8)]; c = plane(.302, .232, .0)
    out += spiral(c, PN + A(.1, 0, 0), lambda t: .058 - .020 * t, 1.0, [(0, -.012), (0, .008), (.55, .008), (.7, -.004), (1, -.004)] if FINE else [(0, .008), (.6, .008), (1, -.004)], .12, [(.040, -.004), (.024, .0), (.016, .012), (0, .014)][n_(1, 0):], n_(8, 80), wide=1.)
    out += spiral(plane(.088, -.490, -.012), PN, lambda t: .052 - .020 * t, 1.0, [(0, -.012), (0, .008), (.55, .008), (.7, -.004), (1, -.004)] if FINE else [(0, .008), (.6, .008), (1, -.004)], .10, [(.034, -.004), (.020, .0), (.014, .010), (0, .012)][n_(1, 0):], n_(8, 80), right=-1, wide=1.)
    out.append(tube(np.array([plane(.12, -.45, -.02), plane(.075, -.425, .0), plane(.03, -.44, -.005), plane(0, -.455, -.01)]), [.012, .022, .022, .018], n_(5, 14), n_(4, 40))); return out

def board(x0, x1, y0, y1, w0, w1, bottom, nx, ny, hatch=0., bev=.004):
    """Upright board on the plane of the arms: front, sides, bottom, top; bottom(x) moves its lower edge."""
    x = np.linspace(x0, x1, nx + 1); y = np.linspace(0, 1, ny + 1)[:, None]; b = y0 + bottom(x); X = np.broadcast_to(x, (ny + 1, nx + 1)); Y = b + (y1 - b) * y; H = w1 + (hatch * np.cos(2 * np.pi * X / .0165) if FINE else 0) - (0 if not FINE else bev * (np.exp(-np.minimum(X - x0, x1 - X) / .004) + np.exp(-np.minimum(Y - b, y1 - Y) / .004))); H = np.broadcast_to(H, X.shape); out = [grid(plane(X, Y, H), PN)]
    w = lambda h: np.stack([h, np.full(len(h), w0)]); r2 = lambda q: np.stack([q, q])
    for xe, i, s in ((x0, 0, -1), (x1, -1, 1)): out.append(grid(plane(r2(X[:, i]), r2(Y[:, i]), w(H[:, i])), A(s, 0, 0)))
    for i, s in ((0, -1), (-1, 1)): out.append(grid(plane(r2(X[i]), r2(Y[i]), w(H[i])), s * PV))
    return out

def castle(x, y, k=1.):
    """Little round tower standing out of the shield: foot, wide drum with a gate, ledge, narrower tower with two slits, wide battlements."""
    prof = [(.030, -.098), (.046, -.094), (.052, -.084), (.052, -.076), (.047, -.070), (.046, -.026), (.050, -.020), (.050, -.012), (.036, -.006), (.034, .040), (.040, .050), (.041, .068), (.030, .069)] if FINE else [(.030, -.098), (.052, -.082), (.046, -.026), (.036, -.006), (.035, .040), (.042, .052), (.042, .068)]
    if FINE: p = rounded(np.array(prof) * k, .003); h = np.linspace(p[0, 1], p[-1, 1], 90); p = np.column_stack([np.interp(h, np.maximum.accumulate(p[:, 1] + np.arange(len(p)) * 1e-7), p[:, 0]), h])
    else: p = np.array(prof) * k
    def mod(th, i):
        h = p[i[:, 0], 1][:, None] / k; a = th[None] - np.pi / 2; arc = a * .042; gate = (np.abs(arc) < .014) & (h > -.070) & (h < -.048 + np.sqrt(np.clip(.014 ** 2 - arc ** 2, 0, 1))); slit = (np.abs(np.abs(arc) - .019) < .0045) & (h > .010) & (h < .032); return -.026 * gate - .012 * slit
    c = plane(x, y, -.004); out = [turned(c, PV, p, n_(5, 90), A(1, 0, 0) if np.cross(PV, A(1, 0, 0)) @ PN > 0 else A(-1, 0, 0), 0 - .15, np.pi + .15, mod if FINE else None, .95)]
    for q in (30, 90, 150):      # three merlons of the battlement, real in both meshes
        th = np.radians(np.linspace(q - 17, q + 17, n_(1, 8) + 1)); d = A(1, 0, 0) * np.cos(th)[:, None] + PN * np.sin(th)[:, None] * .95; ring = lambda r, h: c + d * r * k + PV * h * k
        out += [grid(np.array([ring(.043, .066), ring(.043, .092)]), d), grid(np.array([ring(.043, .092), ring(.027, .092)]), PV)] + [grid(np.array([[ring(r, h)[j] for r in (.043, .027)] for h in (.066, .092)]), sg * (d[-1] - d[0])) for j, sg in ((0, -1), (-1, 1))]
    e = p[-1]; out.append(turned(c, PV, [e, (0, e[1])], n_(4, 40), A(1, 0, 0), 0, 2 * np.pi, None, .95)); out.append(turned(c, -PV, [(p[0, 0], -p[0, 1]), (0, .004 - p[0, 1])], n_(4, 40), A(1, 0, 0), 0, 2 * np.pi, None, .95)); return out

def arms():
    bot = lambda x: -.030 * np.exp(-(x / .05) ** 2) + .030 * np.exp(-((np.abs(x) - .11) / .05) ** 2) + .0 * x; out = board(-.240, .240, -.345, .36, -.075, 0., bot, n_(8, 480), n_(1, 60), .0045); rnd = lambda x: .075 * (1 - np.sqrt(np.clip(1 - (np.abs(x) / .122) ** 4, 0, 1)))
    out += board(-.120, .120, -.135, .165, -.01, .020, rnd, n_(4, 60), n_(1, 60))
    for dx, dy in ((0, .105), (0, .02), (0, -.065), (-.077, .02), (.077, .02)):
        out += board(dx - .033, dx + .033, dy - .036, dy + .036, .01, .034, lambda x: .012 * ((x - dx) / .033) ** 2, n_(1, 14), n_(1, 14), bev=.004)
        if FINE: out += [ball(plane(dx + a, dy + b, .033), .0085) for a, b in ((0, 0), (-.017, .018), (.017, .018), (-.017, -.016), (.017, -.016))]
    for s in (-1, 1):
        for y in (.215, .000, -.215): out += castle(s * .186, y, .95)
    return out + castle(0, .270, .92)

def crown():
    """Royal crown, open: a circlet, hollow and dark from below, eight curled leaves with pearls between them, eight beaded arches up to an orb."""
    c = A(0, 1.215, 20.962); a, b = .222, .152; out = []; E = lambda th, k, z: c + np.stack(np.broadcast_arrays(a * k * np.cos(th), b * k * np.sin(th), z), -1); th = np.linspace(0, 2 * np.pi, n_(16, 220) + 1)
    prof = [(.80, .12), (.93, .010), (.95, -.004), (1.00, -.006), (1.02, .008), (.98, .018), (.99, .056), (1.03, .064), (1.04, .078), (.98, .086), (.88, .08)] if FINE else [(.70, .11), (.94, .0), (1.01, -.005), (.99, .054), (1.04, .072), (.90, .084)]; P = np.array([E(th, k, z) for k, z in (spl(np.array(prof), np.linspace(0, 1, 60)) if FINE else prof)])
    g = np.gradient(P, axis=0); q = np.gradient(P, axis=1); N = np.cross(q, g); out.append(grid(P, N * np.sign(np.sum(N[len(N) // 2] * (P[len(N) // 2] - c))))); out.append(grid(np.array([E(th, .70, .11), E(th, .0, .16)]), A(0, 0, -1)))
    if FINE: out += [turned(E(t, .98, .036) , A(np.cos(t) / a, np.sin(t) / b, 0), [(.013 if i % 2 else .009, 0), (.008, .007), (0, .009)], 14) for i, t in enumerate(np.linspace(0, 2 * np.pi, 25)[:-1])]
    for i in range(8):
        t = np.radians(90 + 45 * i); d = unit(A(np.cos(t) / a, np.sin(t) / b, 0)); s = np.cross(A(0, 0, 1), d); p = E(t, .99, .070)
        out += leaf([p, p + A(0, 0, .085) + d * .010, p + A(0, 0, .092) + d * .070], d, .047); [out.append(ball(p + s * q * .040 + A(0, 0, .040) + d * .016, .023)) for q in (-1, 1)]
        FINE and [out.append(tube([p + s * q * .010 + A(0, 0, .01), p + s * q * .034 + A(0, 0, .035) + d * .02, p + s * q * .040 + A(0, 0, .062) + d * .032, p + s * q * .024 + A(0, 0, .066) + d * .036], [.010, .011, .009, .006], 10, 20)) for q in (-1, 1)]
        t2 = t + np.pi / 8; out.append(ball(E(t2, 1.04, .108), .024)); arch = [E(t, 1.0, .11), E(t, 1.02, .18), E(t, .88, .240), E(t, .52, .278), E(t, .06, .292)]; out.append(tube(arch, [.022, .021, .018, .016, .015], n_(4, 12), n_(4, 60)))
        if FINE: out += [ball(q, .0150) for q in spl(np.array(arch) + d * .014 + A(0, 0, .008), np.linspace(.04, .94, 17))]
    out.append(ball(c + A(0, 0, .335), .046)); out.append(turned(c, A(0, 0, 1), [(.052, .270), (.052, .290), (.02, .305)], n_(6, 40))); return out

def on_plate(u, z, d):
    """Points d in front of the hollow upright face of the plate; at the corner both sides meet."""
    u, z, d = np.broadcast_arrays(*(np.asarray(q, float) for q in (u, z, d))); o = side_out(np.minimum(u, K)) + d; return np.stack([np.where(u >= K - 1e-6, np.maximum(u, o), u), o, z], -1)
def ribbon(path, w, h, n):
    """Flat raised band along a line on the plate (u, z): half width w and height h along it."""
    s = np.linspace(0, 1, n + 1); q = spl(np.array(path), s); t = unit(np.gradient(q, axis=0)); m = np.column_stack([-t[:, 1], t[:, 0]]); w, h = np.interp(s, np.linspace(0, 1, len(w)), w), np.interp(s, np.linspace(0, 1, len(h)), h)
    prof = rounded([(-1, -.4), (-.85, 1), (.85, 1), (1, -.4)], .25); P = np.array([on_plate(q[:, 0] + m[:, 0] * a * w, q[:, 1] + m[:, 1] * a * w, .008 + b * h) for a, b in prof]); return grid(P, A(0, 1, 0))
def fan():
    """Corner of the plate (288, 236): on a raised ground two round lobes, each a flat band that hooks round a button and runs down to the corner; above them a scroll that rolls round the corner, below them a shelf like a wavy leaf edge."""
    s = np.linspace(0, 1, n_(8, 90) + 1); lo = spl(A((.862, 21.40), (.890, 21.33), (.945, 21.285), (1.055, 21.335), (1.14, 21.40), (1.22, 21.45), (1.27, 21.465)), s); up = spl(A((.868, 21.47), (.885, 21.565), (.93, 21.615), (.99, 21.660), (1.086, 21.700), (1.17, 21.730), (1.27, 21.735)), s)
    out = [grid(np.array([on_plate(lo[:, 0], lo[:, 1], -.02), on_plate(lo[:, 0], lo[:, 1], .008), on_plate(up[:, 0], up[:, 1], .010), on_plate(up[:, 0], up[:, 1] - .01, -.10)]), A(0, 1, .2))]
    for u, z, r, end, w in ((.950, 21.398, .078, ((1.075, 21.385), (1.145, 21.415)), .0145), (1.043, 21.538, .090, ((1.165, 21.500), (1.215, 21.465)), .0165)):
        a = np.radians(np.linspace(-70, -335, 9)); out.append(ribbon([(u + r * np.cos(t), z + r * np.sin(t)) for t in a] + list(end), [.004, w, w, w * 1.1, w, w * .6, .003], [.012, .024, .026, .026, .024, .018, .006], n_(11, 130)))
        out.append(turned(on_plate(u, z, .004), A(0, 1, 0), rounded([(.034, -.004), (.032, .012), (.020, .026), (0, .031)], .006), n_(6, 60)))
    out += spiral(A(1.212, 1.305, 21.648), A(-.02, 1, -.03), lambda t: lerp(t, (0, .122), (.5, .118), (.8, .108), (1, .086), (1.5, .078), (2, .070), (3, .06)), 1.0, [(0, -.030), (0, 0), (.86, 0), (1, -.034)] if FINE else [(0, 0), (.92, 0), (1, -.032)], .20, [(.092, -.034), (.042, -.030), (.038, -.004), (.024, .014), (0, .020)] if FINE else [(.092, -.034), (.042, -.028), (.028, .010), (0, .020)], n_(14, 160), right=1, wide=1., start=200.)
    e = spl(A((.935, 21.305), (1.055, 21.345), (1.14, 21.405), (1.22, 21.452), (1.27, 21.462), (1.30, 21.446)), s); p = spl(np.array([(.004,), (.034,), (.044,), (.052,), (.056,), (.058,)]), s)[:, 0]; last = np.minimum(e[:, 0] / K, 1); e[:, 0] = np.minimum(e[:, 0], K)
    out.append(grid(np.array([on_plate(e[:, 0], e[:, 1] + b, np.where(last >= 1, 0, 0) + p * a) for a, b in rounded([(-.3, .016), (.85, .012), (1, -.002), (.8, -.016), (-.3, -.026)], .004)]), A(0, 1, 0))); return out

def middle():
    """Two small volutes back to back behind the crown, with a stalk between them."""
    out = spiral(A(.097, 1.196, 21.432), A(0, 1, -.05), lambda t: lerp(t, (0, .082), (.5, .078), (1, .050), (1.5, .038), (3, .03)), 1.0, [(0, -.008), (0, 0), (.72, 0), (.80, -.008), (1, -.008)] if FINE else [(0, 0), (.70, 0), (1, -.008)], .13, [(.056, -.009), (.026, -.008), (.022, .006), (.010, .014), (0, .016)][n_(1, 0):], n_(10, 130), right=1, wide=1., start=200.)
    return out + [tube([A(.032, 1.19, 21.44), A(.022, 1.20, 21.36), A(.0, 1.20, 21.28)], [.016, .014, .010], n_(4, 12), n_(2, 30))]

def collar():
    """Ring of 24 upright leaves whose tips curl over outwards like small hoods. Six of them make a quarter."""
    out = []; m, k = n_(4, 120), n_(3, 40); S = np.linspace(0, 1, k + 1); path = spl(np.array([(.872, 19.79), (.884, 19.88), (.899, 19.955), (.938, 20.030)]), S); g = np.gradient(path, axis=0); nn = unit(np.column_stack([g[:, 1], -g[:, 0]])); wd = lerp(S, (0, .121), (.55, .121), (.75, .116), (1, .108)); x = np.linspace(-1, 1, m + 1)
    for i in range(6):
        a = np.radians(i * 15); X = np.abs(x)[None]; up = np.clip(1.4 - S * 1.4, 0, 1)[:, None]; ca, sa = np.cos(a), np.sin(a)
        h = .022 * (1 - X ** 2) + ((-.008 * np.exp(-((X - .13) / .06) ** 2) + .006 * np.exp(-(X / .06) ** 2) + up * .0050 * (np.abs(np.cos(X * np.pi * 4.5)) ** .6 - .6) * (X > .11)) if FINE else 0)
        h = h * np.clip(.15 + 3.4 * S, 0, 1)[:, None]; r = path[:, 0][:, None] + nn[:, 0][:, None] * h; z = path[:, 1][:, None] + nn[:, 1][:, None] * h; t = x[None] * wd[:, None]; out.append(grid(np.stack([r * sa + t * ca, r * ca - t * sa, z + 0 * t], -1), A(sa, ca, 0)))
        th = np.linspace(0, 2 * np.pi, n_(8, 60) + 1); la = np.linspace(-np.pi / 2, np.pi / 2, n_(4, 30) + 1)[:, None]; c, q = np.cos(la) ** .75, np.sin(la); tt, rr, zz = n_(.114, .112) * c * np.cos(th), .062 * c * np.sin(th), .030 * q + 0 * th      # cap: the tip of the leaf curled over, as wide as the leaf, ribbed, its point bent down in front
        zz = zz - .62 * rr - 3.4 * tt ** 2 - (.004 * np.abs(np.cos(tt * 82)) * c if FINE else 0); rr = .944 + .012 * (i % 2) + rr; zz = 20.035 + zz; out.append(grid(np.stack([rr * sa + tt * ca, rr * ca - tt * sa, zz], -1), np.stack([sa * c * np.sin(th) / .052 + ca * c * np.cos(th) / .086, ca * c * np.sin(th) / .052 - sa * c * np.cos(th) / .086, q / .036 + 0 * th], -1)))
    return out

def core():
    """Bell behind everything and the cushion under the king's drum (a quarter of each)."""
    q = lambda prof, n: turned(A(0, 0, 0), A(0, 0, 1), prof, n, A(1, 0, 0), 0, np.pi / 2); return [q([(.85, 19.76), (.86, 19.95), (.872, 20.10), (.875, 20.40), (.90, 20.70)], n_(5, 90)), q(ornament.CAP['cushion'], n_(7, 120))]

HALF = (plate, volutes, ground, laurel, cartouche, fan, middle); SIDE = (corner_leaf, shell, arms, crown, collar, core)
def hand(v):
    """The unevenness of handwork: a slow wobble of up to 4 mm that differs on every side; the same field moves the fine and the light mesh."""
    w = np.zeros_like(v); r = np.random.RandomState(8)
    for L, amp in ((.45, .0016), (.21, .0012), (.10, .0007)):
        for _ in range(4): w += amp * unit(r.normal(size=3)) * np.sin(v @ (unit(r.normal(size=3)) * 2 * np.pi / L) + r.uniform(0, 6.3))[:, None]
    return v + w * np.clip((v[:, 2:] - 19.80) / .06, 0, 1) * np.clip((21.80 - v[:, 2:]) / .06, 0, 1)
def capital(fine):
    """(verts, triangles) of the whole capital, and the number of triangles per piece."""
    global FINE
    FINE = fine; V, T, n0, count = [], [], 0, {}
    for fs, mirror in ((HALF, (1, -1)), (SIDE, (1,))):
        for f in fs:
            ps = f(); assert all(np.isfinite(v).all() for v, _ in ps), f.__name__; count[f.__name__] = sum(len(t) for _, t in ps) * len(mirror) * 4
            v = np.vstack([p[0] for p in ps]); t = np.vstack([p[1] + k for p, k in zip(ps, np.cumsum([0] + [len(p[0]) for p in ps]))])
            for s in mirror:
                for k in range(4): c, sn = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]; w = v * [s, -1, 1]; V.append(np.column_stack([w[:, 0] * c - w[:, 1] * sn, w[:, 0] * sn + w[:, 1] * c, w[:, 2]])); T.append((t if s < 0 else t[:, ::-1]) + n0); n0 += len(v)
    return hand(np.vstack(V)).astype('f4'), np.vstack(T).astype('i4'), count

def open_faces(v, t, res=.007, views=260, above=.75):
    """Triangles of the light mesh that show from anywhere outside but steeply above (the pieces overlap, so much of them is buried): point clouds in a depth picture per direction. The four quarters keep the same faces."""
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; n = np.cross(b - a, c - a); area = np.linalg.norm(n, axis=1); n = (n / np.maximum(area, 1e-9)[:, None]).astype('f4'); m = np.maximum((area / 2 / (res * .5) ** 2).astype(int), 0) + 6; who = np.repeat(np.arange(len(t)), m); r = np.random.RandomState(0).rand(2, len(who)).astype('f4'); q = np.sqrt(r[0])[:, None]; r = r[1][:, None]
    P = a[who] * (1 - q) + b[who] * (q * (1 - r)) + c[who] * (q * r); mid = v.mean(0); seen = np.zeros(len(t), int); k = np.arange(views) + .5; el = -1 + (1 + above) * k / views; az = k * 2.39996; W = int(4.4 / res)
    for e, z in zip(az, el):
        d = np.array([np.cos(e) * np.sqrt(1 - z * z), np.sin(e) * np.sqrt(1 - z * z), z], 'f4'); s = unit(np.cross(d, [0, 0, 1.])).astype('f4'); u = np.cross(s, d); face = (n @ d)[who]; Q = P - mid; i = ((Q @ s) / res + W / 2).astype(int) * W + ((Q @ u) / res + W / 2).astype(int); h = Q @ d; top = np.full(W * W, -9, 'f4'); np.maximum.at(top, i, h); top = np.max([top] + [np.roll(top, o) for o in (1, -1, W, -W, W + 1, W - 1, 1 - W, -W - 1)], 0)      # neighbours too: no peeping between the points
        ok = face > .4; ok[ok] = h[ok] > top[i[ok]] - .002 - 1.5 * res * np.sqrt(1 / face[ok] ** 2 - 1); seen += np.bincount(who[ok], minlength=len(t))
    return seen >= 2

def pruned(v, t, count):
    """Drops buried triangles; a face stays if it shows on any side of the capital."""
    keep = open_faces(v, t); lens = [count[f.__name__] // (4 * len(m)) for fs, m in ((HALF, (1, -1)), (SIDE, (1,))) for f in fs]; at = 0
    for f, k in zip(HALF + SIDE, lens):
        copies = 8 if f in HALF else 4; block = keep[at:at + k * copies].reshape(copies, k); block[:] = block.any(0); count[f.__name__] = int(block.sum()); at += k * copies
    assert at == len(t); return t[keep]

def save(name='cap'):
    """Both meshes into cache/, where grey.py and sheets.py read them."""
    import pathlib
    C = pathlib.Path(__file__).resolve().parent / 'cache'
    for kind, fine, key in (('low', False, 'f'), ('fine', True, 'q')): v, t, n = capital(fine); t = t if fine else pruned(v, t, n); np.savez_compressed(C / f'{kind}_{name}.npz', **{'v': v, key: t}); print(kind, len(t), n, v.min(0), v.max(0), flush=True)

if __name__ == '__main__':      # seconds, no Blender needed: capital.py <name>, e.g. capnew for grey.py --cap capnew
    import sys
    save(sys.argv[1])
