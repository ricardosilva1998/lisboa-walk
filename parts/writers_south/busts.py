# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Three bronze busts of the Avenida: chagas(h), ohiggins(h), chopin(h) -> Field, h = cell in metres. Frames: model.py; read by eye from photos 274, 203 and 180, 251 (front only: sides and backs are invented, and so are the faces: only age, hair and beard).
One kit for all: trunk() = a body of rounded sections with coat, bands or cloth as relief seen from the front, man() + face() = the head, stump() = a sleeve cut off. Heads alone, for looking in cells of .010 to .014: chagas_head(h), ohiggins_head(h), chopin_head(h)."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'eca') if str(P_ / k) not in sys.path]
import model      # first: other folders on the path have a model.py too
from group import *      # posed bodies, march, cloth, headframe, locks, visage, blur, done ...
def north():
    """Carved folds, outlines and eyes of the northern writers, whose files want the model.py of their own folder."""
    old = sys.modules.pop('model'); sys.path.insert(0, str(P_ / 'writers'))
    try: import garrett as g, herculano as e
    finally: sys.path.remove(str(P_ / 'writers')); sys.modules['model'] = old
    return g.fold, g.poly, e.eyeset
fold, poly, eyeset = north(); pi, Y = np.pi, A(0, 1, 0); tri = lambda q: np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
on = lambda d, e=.004: smooth(e, -e, d)      # 1 inside an outline

# ---- the kit
def axes(F): return (g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(F.ax))
def trunk(F0, prof, front, back=None, m=2.3, more=None, chin=9.):
    """Body of rounded sections prof = (z, half width, front y, back y); front, back(X, Z) = how far the dress stands out there. chin = height at y -.10 above which the throat stays free for the head's own neck. more(F) works on it before it joins F0. Twice as fine as F0, so that edges stay straight."""
    lo, hi = F0.lo, F0.lo + (F0.n - 1) * F0.h; z1 = prof[-1][0]; F = Field(lo, (hi[0], hi[1], min(hi[2], z1 + .12)), min(max(F0.h * .6, .0050), .012)); X_, Y_, Z_ = axes(F); p = spline(np.array(prof), 8); g = lambda j: np.interp(Z_, p[:, 0], p[:, j]).astype(f4); rx, y0, y1 = g(1), g(2), g(3); c, ry = (y0 + y1) / 2, (y1 - y0) / 2
    x, y = X_ / rx, (Y_ - c) / ry; d = ((np.abs(x) ** m + np.abs(y) ** m) ** f4(1 / m) - 1) * np.minimum(rx, ry); n = np.sqrt(sum(i * i for i in np.gradient(d, F.h))); d = np.minimum(d / np.maximum(n, .3), .3); F.d = np.maximum(d, np.maximum(Z_ - f4(z1), f4(prof[0][0]) - Z_)).astype(f4)      # true distance also where the shoulders are flat
    F.d -= (front(X_, Z_) * smooth(-.02, .30, -y)).astype(f4)
    if back: F.d -= (back(X_, Z_) * smooth(-.02, .30, y)).astype(f4)
    F.d = np.maximum(F.d, (Z_ - f4(chin) - f4(.60) * (Y_ + f4(.10))) * f4(.86))
    if more: more(F)
    v, q = F.mesh(); F0.solid(v, tri(q), .004)
def block(F, x, y, z, r=.006, k=.004):
    """Box from x[0] to x[1] and so on, edges rounded by r."""
    X_, Y_, Z_ = axes(F); q = np.stack(np.broadcast_arrays(*[np.abs(g - f4((a + b) / 2)) - f4((b - a) / 2 - r) for g, (a, b) in zip((X_, Y_, Z_), (x, y, z))])); d = np.sqrt((np.maximum(q, 0) ** 2).sum(0)) + np.minimum(q.max(0), 0) - f4(r); e = np.maximum(f4(k) - np.abs(F.d - d), 0); F.d = (np.minimum(F.d, d) - e * e / f4(4 * k)).astype(f4)
def stump(F, pts, w, t, at, n, k=.02):
    """Sleeve through pts, cut off by the plane through `at` with outer side n; a rim round the cut and a shallow hollow in it."""
    G = F.like(); G.add(tube(pts, w, t, Y, 6), .001); X_, Y_, Z_ = axes(G); n = unit(n); e = sum((g - f4(a)) * f4(b) for g, a, b in zip((X_, Y_, Z_), at, n)); c = G.d; q = np.maximum(c - f4(.006) * smooth(-.030, -.024, e), e); G.d = np.maximum(q, -np.maximum(c + f4(.022), -e - f4(.010))).astype(f4); F.merge(G, k)
def man(S, eye, turn=0., tilt=0., face=None, neck=1.3, long=1., wide=1.):
    """The posed head on its neck, eyes at `eye`; turned to photo right by `turn` (radians), long and wide stretch it. Answers mesh, person, to_world."""
    f = (np.sin(turn), -np.cos(turn), tilt); a = [sq(*u) for u in (((0, -1, 0), (0, 0, 1)),) * 3 + (((0, -1, 0), (0, -.10, 1)), (f, (0, tilt, 1)))]; do = lambda hip: person('male', S, hip, *a, {}, {}, face, (('neck', neck),), 1.); M, b, W = do(A(0, 0, 0)); M, b, W = do(np.asarray(eye) - W(b.to('head', b.eye))); st = lambda q: eye + (np.asarray(q) - eye) * A(wide, 1, long); return st(M[0][0]), M[0][1], b, lambda q: st(W(q))
class Head:
    """Tools in the head at rest: metres of a living man from the point between the eyes, x to its left, y back, z up."""
    def __init__(s, F, b, W):
        s.F, s.b, s.W = F, b, W; s.o = W(b.to('head', b.eye)); s.M = np.stack([W(b.to('head', b.eye + e)) - s.o for e in np.eye(3)], 1); s.s = np.linalg.norm(s.M[:, 0]); s.R = b.rot_of('head'); s.fy = np.linspace(-.075, .09, 170)
    def H(s, q): return s.o + np.asarray(q, float) @ s.M.T
    def E(s, c, r, k=.012, **kw): s.F.add(ell(s.H(c), A(*r) * s.s, s.R), k * s.s, **kw)
    def T(s, q, w, k=.006, t=None, n=None, m=5, **kw): s.F.add(tube(s.H([tuple(p) for p in q]), np.asarray(w) * s.s, None if t is None else np.asarray(t) * s.s, n, m), k * s.s, **kw)
    def sk(s, x, z, o=0.): return x, s.fy[np.argmax(s.F.at(s.H([(x, y, z) for y in s.fy])) < 0)] - o, z      # a place on the skin, o in front of it
def face(P, old=.2, full=0., nose=1., mouth=True, brow=1.):
    """Calm face over the body's own: full = heavy cheeks and chin (0 to 1), nose = its size, mouth = closed lips (else a moustache follows)."""
    F, E, T, sk = P.F, P.E, P.T, P.sk; visage(F, P.b, P.W, old); E((0, .078, .036), (.078, .097, .086), .03)
    if full: E((0, .036, -.108), (.062, .056, .034), .025); [E((d * .046, .020, -.060), (.032, .044, .042), .03) for d in (1, -1)]
    E((0, -.007 - .005 * full, -.1035), (.027, .023, .018), .015)
    [E((d * .0325, -.0240, .0), (.0235, .0170, .0190), .006, sub=True) for d in (1, -1)]; fw = A(0, -.0028, 0); eyeset(lambda c, r, k, **kw: E(A(*c) + fw, r, k, **kw), lambda q, w, k, **kw: T([A(*p) + fw for p in q], w, k, **kw))
    T([(0, -.013, .013), (0, -.026, -.011), (0, -.0365 * nose, -.032), (0, -.0368 * nose, -.040)], A(.0060, .0066, .0092, .0096) * nose, .010); [E((d * .0120 * nose, -.0245, -.0442), (.0076, .0104, .0070), .004) for d in (1, -1)]      # nose and its wings
    if brow > 1: [T([(d * .008, -.0195, .0190), (d * .024, -.0225, .0225), (d * .043, -.0135, .0265), (d * .057, .004, .0215)], A(.0062, .0082, .0074, .0040), .007) for d in (1, -1)]      # heavy brows, drawn down
    [T([sk(d * .0200, -.044), sk(d * .0290, -.056), sk(d * .0345, -.072)], A(.0018, .0036, .0018) * (.4 + old), .010, sub=True) for d in (1, -1)]
    if not mouth: return
    zm = -.0735; E((0, -.066, zm), (.036, .040, .026), .010, sub=True); E((0, .004, zm + .002), (.034, .0255, .028), .016); xs = A(-.0245, -.018, -.009, 0, .009, .018, .0245); ys = A(*[sk(x, zm)[1] for x in xs]); ys = (ys + ys[::-1]) / 2; e_ = A(.15, .62, .95, 1, .95, .62, .15)      # the lips follow the skin and end in it
    for z, w, m_ in ((.0058, .0060, -.16), (-.0076, .0074, .20)): T(np.stack([xs, ys + .0008, zm + z + m_ * np.abs(xs)], 1), e_ * w, .006)
    T(np.stack([xs, ys - .0064 * e_ - .0004, zm - .0002 + 2 * xs ** 2], 1), .0014 + .0014 * e_, .003, sub=True, t=.0020 + .0034 * e_, n=P.R @ -Y); T([sk(-.013, zm - .0205), sk(0, zm - .0215), sk(.013, zm - .0205)], (.0026,) * 3, .012, sub=True)
def skull(P, rows, m=2.35):
    """The bare head from level sections rows = (z, half width, front y, y of the widest place, back y), in the head at rest: every width and depth is set here, not by the body's own face."""
    F, s = P.F, P.s; c = P.H((0, .06, 0)); G, sl = window(F, c - .185 * s, c + .185 * s); X = np.stack(np.broadcast_arrays(*axes(G)), -1) - P.o.astype(f4); x, y, z = np.moveaxis(X @ np.linalg.inv(P.M).T.astype(f4), -1, 0); r = np.array(rows)[::-1]; q = spline(r, 8); g = lambda j: np.interp(z, q[:, 0], q[:, j]).astype(f4); w, a, c, b = (g(j) for j in (1, 2, 3, 4)); v = y - c; v = np.where(v < 0, v / (c - a), v / (b - c)); d = ((np.abs(x) / w) ** m + np.abs(v) ** m) ** f4(1 / m) - 1
    d = np.maximum(d, np.maximum(z - f4(r[-1, 0]), f4(r[0, 0]) - z) * 20); n = np.sqrt(sum(i * i for i in np.gradient(d, F.h))); F.d[sl] = np.minimum(F.d[sl], np.clip(d / np.maximum(n, 3.), -.08, .08)).astype(f4)
def eyes(P, up=.0092, low=.0070, x0=.0330, y0=-.0056, lid=.0038, iris=.0052):
    """Open eyes that survive the thinning: ball set back in its hollow, a crisp upper lid that stands over it, a thinner lower one, drilled iris. up, low = how far the opening reaches over and under the middle."""
    E, T = P.E, P.T; u = np.linspace(-1, 1, 11); e = A(.6, .85, 1, 1, 1, 1, 1, 1, 1, .85, .6); dep = lambda x: .0130 * np.abs(x / .0195) ** 2.2      # how far the ball falls back towards its corners
    for d in (1, -1):
        E((d * x0, y0 - .0190, .0012), (.0250, .0205, .0190), .005, sub=True); E((d * x0, y0 + .0200, .0008), (.0240, .0200, .0260), .002)
        arc = lambda h, o, w=.0195: np.stack([d * (x0 + w * u), y0 + dep(w * u) - o, h * (1 - np.abs(u) ** 2.4) - .0010 * u], 1)
        T(arc(up + 2.4 * lid, .0008), .0066 * e, .005); T(arc(up + lid, .0036), lid * e, .0006, t=.0054 * e, n=P.R @ -Y); T(arc(-low - .0030, .0008), .0032 * e, .0015, t=.0036 * e, n=P.R @ -Y)      # the fullness above, upper lid, lower lid
        E((d * (x0 - .0008), y0 + .0010, .0014), (iris, .0048, iris), .0004, sub=True)
def lips(P, zm=-.0735, w=.0240, full=1., smile=0., out=0.):
    """Two closed lips on a softly rounded mouth, thin at the corners, the upper one with its bow; a hollow under each."""
    T, sk = P.T, P.sk; x = np.linspace(-1, 1, 11); y = A(*[sk(i * w, zm)[1] for i in x]); y = (y + y[::-1]) / 2; e = np.sqrt(np.maximum(1 - x ** 2, 0)); L = lambda z, o: np.stack([x * w, y + o - out * e, zm + z + smile * x * x], 1)
    T(L(-.0150 * e ** .7, -.0004), .0012 + .0044 * e ** 2, .010, sub=True); T([(0, sk(0, zm + .020)[1] - .0004, zm + .020), (0, sk(0, zm + .011)[1] - .0004, zm + .0115)], (.0010, .0016), .006, sub=True)
    T(L(.0054 * e + .0012 * np.exp(-((np.abs(x) - .28) / .16) ** 2), .0030 * (1 - e) - .0014), (.0014 + .0040 * e) * full, .0020); T(L(-.0066 * e, .0030 * (1 - e) + .0030), (.0012 + .0052 * e ** 1.5) * full, .0030)
    T(L(-.0008 * np.cos(x * 6) * e - .0004, -.0040 * e - .0014), .0019 + .0004 * e, .0008, sub=True, t=.0032 + .0056 * e, n=P.R @ -Y)
def nose(P, k=1., tip=-.0420, out=-.0400):
    """Straight nose; k = its breadth, tip = height, out = how far it stands forward."""
    P.T([(0, -.0150, .0170), (0, -.0205, -.0040), (0, out + .0085, tip + .0140), (0, out + .0080 * k, tip)], A(.0070, .0072, .0084, .0082) * k, .016); [P.E((d * .0102 * k, -.0180, tip + .0005), (.0062 * k, .0105, .0062), .007) for d in (1, -1)]
def neck(P, a, b, w, k=.02): P.F.add(tube([P.H(a), (P.H(a) + A(*b)) / 2, b], A(*w), None, None, 4), k)      # from the head at rest down into the body
def brows(P, w=.0058, z=.0, y=0., stern=0.): [P.T([(d * .009, -.0165 + y, .0165 + z - stern), (d * .024, -.0165 + y, .0215 + z), (d * .041, -.0085 + y, .0225 + z), (d * .054, .0040 + y, .0165 + z)], A(.7, 1, .9, .5) * w, .009) for d in (1, -1)]
def curl(P, c, out, r, w, turn, seed):
    """One curl: a thick strand that lies on the hair and rolls up; c = its place (head at rest), out = away from the head there."""
    F, s = P.F, P.s; o = unit(P.R @ unit(out)); q = P.H(c)
    for _ in range(12): q = q - o * np.clip(F.at(q[None])[0], -.02, .02) * .8
    g = np.random.default_rng(seed); t = unit(np.cross(o, (.3, .1, 1.))); e = np.cross(o, t); a = g.uniform(0, 6.3) + turn * np.linspace(0, 3.5, 8); u = np.linspace(1.15, .5, 8); p = q + (np.outer(np.cos(a) * u, t) + np.outer(np.sin(a) * u, e)) * r * s
    for _ in range(4): p = p - F.grad(p) * np.clip(F.at(p), -.02, .02)[:, None]
    return p + o * w * s * .50, w * s * A(.6, .9, 1, 1, 1, .95, .85, .7), o
def neckcut(Q, c, r, z0, z1, slope=.35):
    """Only head and neck: below z1 a round neck of radius r about c, nothing below z0."""
    x, y, z = axes(Q); Q.d = np.maximum(Q.d, np.maximum(f4(z0) - z, np.hypot(x - f4(c[0]), y - f4(c[1])) - f4(r) - f4(2.) * np.maximum(z - f4(z1) - f4(slope) * (y - f4(c[1])), 0))).astype(f4)
def ring(F, c, z, w, t, lift, drop=.10, off=.006, gap=0., flare=.6):
    """A band laid round the neck: z = height at the back, drop = how much lower in front, lift = how far its lower edge stands off."""
    q = np.linspace(gap, 2 * pi - gap, 25); o = np.stack([np.sin(q), -np.cos(q), 0 * q], 1); g = march(F, A(*c, 0) + np.stack([np.sin(q) * .34, -np.cos(q) * .34, z - .02 * np.cos(q) - drop * np.maximum(np.cos(q), 0) ** 2], 1), -o, off); F.add(tube(g + o * lift, w, t, o * .8 + Z * flare, 2), .006); return g

# ---- Manuel Pinheiro Chagas: x and z as in the photo, his middle at x 0; put on the column at the end
CX, CY = .22, .05
C_TRUNK = [(3.455, .150, -.130, .095), (3.49, .245, -.180, .125), (3.53, .305, -.208, .145), (3.59, .345, -.218, .165), (3.66, .352, -.210, .180), (3.73, .335, -.188, .185), (3.785, .290, -.164, .180), (3.835, .225, -.144, .170), (3.885, .165, -.128, .158), (3.94, .138, -.112, .146), (4.02, .126, -.095, .136)]
C_RIGHT = [(.065, 3.960), (.150, 3.900), (.225, 3.845), (.196, 3.812), (.285, 3.775), (.215, 3.685), (.090, 3.585), (-.085, 3.510), (-.110, 3.535), (-.050, 3.630), (.015, 3.745)]      # the coat's left front with its lapel lies over the other
C_LEFT = [(-.075, 3.960), (-.150, 3.900), (-.220, 3.845), (-.192, 3.812), (-.275, 3.772), (-.205, 3.680), (-.105, 3.580), (-.030, 3.580), (-.010, 3.745)]
def c_front(X_, Z_):
    h = .016 * smooth(-.004, .004, np.abs(X_) - np.interp(Z_, [3.57, 3.72, 3.95], [.0, .035, .085]))      # coat over the shirt in its V
    for P, a in ((C_LEFT, .012), (C_RIGHT, .020)): q = poly(P, X_, Z_); k = on(q, .006); h = h * (1 - k) + (.016 + a + .012 * smooth(-.070, -.004, q)) * k - .006 * np.exp(-((q - .014) / .008) ** 2)      # thickest at the free edge, a dark line beside it
    for p, a, w in (([(.31, 3.80), (.27, 3.70), (.19, 3.60)], .014, .030), ([(-.31, 3.80), (-.27, 3.69), (-.20, 3.60)], .014, -.030), ([(.20, 3.64), (.12, 3.565), (.02, 3.530)], .010, .022)): h = h + fold(X_, Z_, p, a, w)
    return h
def c_back(X_, Z_): return sum(fold(X_, Z_, p, a, w) for p, a, w in (([(.24, 3.80), (.20, 3.68), (.12, 3.55)], .014, .035), ([(-.22, 3.81), (-.17, 3.70), (-.12, 3.57)], .014, -.035))) - .007 * np.exp(-(X_ / .008) ** 2) * smooth(3.88, 3.84, Z_)
def c_more(F):
    for s in (1, -1): stump(F, [(s * .20, .02, 3.785), (s * .290, .030, 3.750), (s * .365, .035, 3.705), (s * .430, .035, 3.665)], [.070, .090, .092, .090], [.110, .130, .128, .120], (s * .405, .03, 3.675), (s * 1, .0, -.55), .03); F.add(tube([(s * .285, -.150, 3.76), (s * .305, -.140, 3.69), (s * .290, -.125, 3.61)], [.005, .010, .006]), .020, sub=True)
    X_, Y_, Z_ = axes(F); a = np.abs(X_); low = np.interp(a, [0, .12, .22, .32, .43], [3.458, 3.464, 3.500, 3.560, 3.635]).astype(f4) + f4(.10) * np.maximum(Y_, 0); F.d = np.maximum(F.d, (low - Z_) * f4(.9)).astype(f4)      # the boat: one sweep from arm to arm
def c_head(P):
    """About 50, broad and full: hair brushed up and back in thick waves, big moustache, tuft under the lip."""
    F, E, T, sk = P.F, P.E, P.T, P.sk; face(P, .5, .55, 1.02, False, 1.2); E((0, .070, .066), (.076, .086, .072), .02); [E((d * .070, .078, .018), (.022, .048, .052), .02) for d in (1, -1)]; E((0, .124, -.030), (.062, .052, .060), .02)
    E((0, -.0290, -.0865), (.0190, .0100, .0066), .003); L = {}
    for d in (1, -1):      # moustache: one full mass a side, ends turned up a little
        L[d] = [(d * .002, -.0325, -.0565), (d * .017, -.0370, -.0620), (d * .034, -.0275, -.0700), (d * .049, -.0110, -.0730), (d * .060, .0020, -.0665)]; T(L[d], [.0098, .0150, .0145, .0105, .0045], .004)
        for z, w in ((.0050, .0024), (-.0045, .0028)): T([A(*q) + A(0, -r * .98, z) for q, r in zip(L[d][:4], (.0098, .0150, .0145, .0105))], [w * .7, w, w, w * .6], .003, sub=True)
    T([(0, -.0260, -.0925), (0, -.0330, -.1010), (0, -.0320, -.1120), (0, -.0250, -.1200)], [.0070, .0110, .0100, .0050], .003)
    D, i, (x, y, z), s = headframe(F, P.b, P.W); ax = np.abs(x); line = np.interp(z, [-.055, -.030, .000, .020, .040, .056, .070, .084, .110], [.075, .066, .056, .046, .042, .030, .014, .002, -.004]) + .010 * np.exp(-((ax - .034) / .012) ** 2) * (z > .04); low = np.interp(y, [.05, .08, .11, .14, .17], [-.020, -.024, -.056, -.084, -.090]); hair = smooth(-.002, .016, y - line) * smooth(-.004, .012, z - low)
    a = np.arctan2(x, z + .010); w = a + .16 * np.sin(36 * y + 2. * np.sin(1.5 * a)) + .05 * np.sin(70 * y + 5 * a); n = np.maximum(locks(w, 13, -2.6, 2.6, 4, 3., .10), .7 * locks(w + .1, 21, -2.7, 2.7, 9, 3., .10)); top = smooth(1.3, .5, np.abs(a)); D[i] -= (hair * (.004 + .021 * n + .008 * np.exp(-((y - line - .024) / .017) ** 2) * top) * s).astype(f4)
def build(h, lo, hi, make):
    F = Field(lo, hi, h); make(F); return done(F)
def c_make(F):
    trunk(F, C_TRUNK, c_front, c_back, 2.3, c_more, 3.850); Q = F.like(); v, f, b, W = man(1.80, A(.0, -.150, 4.108), .06, -.02, dict(nose=.9, big=1.06, bridge=.02, jaww=1.14, cheekw=1.03, socket=.002, brow=.003, chin=.001, cheek=.001), 1.6, 1.08, .97); Q.solid(v, f, .004); c_head(Head(Q, b, W)); neckcut(Q, (0, .03), .150, 3.72, 3.83); F.merge(Q, .010)
    ring(F, (0, .03), 3.955, .030, .012, .004, .105, .004, .16); g = ring(F, (0, .03), 3.900, .044, .013, .010, .055, .002, .40)      # shirt collar, coat collar
    p = march(F, [(0, -.45, 3.800)], Y, .002)[0]; [F.add(tube([p, p + A(d * .035, .002, .008), p + A(d * .066, .018, .004)], [.014, .025, .014], .013, A(d * .3, -1, .1)), .005) for d in (1, -1)]; F.add(ell(p - Y * .004, (.018, .015, .020)), .004)
    F.add(tube([(0, 0, 3.41), (0, 0, 3.435), (0, 0, 3.455), (0, 0, 3.49), (0, -.01, 3.53)], [.150, .148, .116, .105, .115]), .012)      # round foot
    X_, Y_, Z_ = axes(F); F.d = np.maximum(F.d, f4(3.414) - Z_).astype(f4)
def shift(F): F.lo = F.lo + A(CX, CY, 0); F.ax = [g + f4(o) for g, o in zip(F.ax, (CX, CY, 0))]; return F
def chagas(h=.03): return shift(build(h, (-.50, -.32, 3.38), (.50, .29, 4.46), c_make))
def chagas_head(h=.012): return shift(build(h, (-.27, -.32, 3.80), (.27, .29, 4.46), c_make))

# ---- Bernardo O'Higgins
O_TRUNK = [(1.915, .165, -.120, .100), (1.945, .185, -.150, .118), (1.985, .220, -.176, .135), (2.03, .262, -.192, .152), (2.09, .305, -.198, .170), (2.15, .330, -.190, .182), (2.21, .328, -.170, .186), (2.255, .315, -.152, .180), (2.29, .250, -.136, .165), (2.32, .165, -.120, .145), (2.35, .118, -.105, .128)]
O_BAND = {1: [(.115, 2.36), (.195, 2.300), (.180, 2.205), (.125, 2.080), (.105, 1.90), (.020, 1.90), (.038, 2.080), (.090, 2.205), (.118, 2.285)]}; O_BAND[-1] = [(-x, z) for x, z in O_BAND[1]]
def sprig(u, v):
    """Embroidery that a small mesh can carry: a wavy stem with a leaf at every bend; u along, v across the band (-1 to 1)."""
    return .0105 * np.maximum(np.exp(-((v - .28 * np.sin(u * 48)) / .22) ** 2), smooth(.15, .75, np.sin(u * 96 + 2.2 * np.sign(v) * (np.abs(v) > .2))) * smooth(.95, .6, np.abs(v)) * smooth(.25, .45, np.abs(v)))
def o_front(X_, Z_):
    h = 0 * X_ * Z_
    for d in (1, -1): q = poly(O_BAND[d], X_, Z_); mid = np.interp(Z_, [1.90, 2.08, 2.205, 2.30], [.063, .082, .135, .155]) * d; h = h + on(q) * (.007 + .006 * smooth(-.015, -.008, q) + sprig(Z_, (X_ - mid) / .042) * smooth(-.012, -.020, q))      # broad bands with a raised edge
    c = np.interp(Z_, [1.90, 2.00, 2.12, 2.24, 2.36], [.050, .026, -.022, -.072, -.105]); w = np.interp(Z_, [1.90, 2.05, 2.30], [.036, .046, .048]); v = (X_ - c) / w; k = smooth(1.04, .92, np.abs(v)); h = h * (1 - k) + k * (.018 + .009 * np.abs(np.sin(2.25 * v + .35)) - .003)      # the sash over his right shoulder, in four long folds
    for d in (1, -1): h = h + fold(X_, Z_, [(d * .285, 2.20), (d * .265, 2.10), (d * .205, 2.00)], .010, d * .026)
    return h
def o_back(X_, Z_): return .012 * smooth(1.04, .92, np.abs(X_ - np.interp(Z_, [1.9, 2.36], [.11, -.10])) / .046) - .006 * np.exp(-(X_ / .008) ** 2) + fold(X_, Z_, [(.22, 2.26), (.19, 2.12), (.12, 1.98)], .012, .03) + fold(X_, Z_, [(-.23, 2.26), (-.18, 2.12), (-.13, 1.98)], .012, -.03)
def o_more(F):
    for s in (1, -1): stump(F, [(s * .24, .015, 2.225), (s * .305, .015, 2.205), (s * .345, .010, 2.150), (s * .360, .0, 2.075), (s * .368, .0, 2.0)], [.055, .072, .078, .074, .070], [.098, .116, .110, .104, .10], (s * .385, .0, 2.060), (s * .30, -.1, -1), .022)
    X_, Y_, Z_ = axes(F); a = np.abs(X_); low = np.interp(a, [0, .15, .20, .27, .32], [1.925, 1.930, 1.950, 2.010, 2.055]).astype(f4) + f4(.08) * np.maximum(Y_, 0); d = (low - Z_) * f4(.85); F.d = np.where(a < .335, np.maximum(F.d, d), F.d).astype(f4)
def epaulette(F, s):
    """Domed end grown into the shoulder, thick rounded cords hanging over the sleeve; strap and crescent are the shoulder itself, raised, so nothing can lie loose."""
    X_, Y_, Z_ = axes(F); x = X_ * f4(s); u, v = (x - f4(.335)) / f4(.088), (Y_ - f4(.010)) / f4(.128); r = np.hypot(u, v); a = np.arctan2(v, u); lean = f4(.10) * (x - f4(.335))      # hangs outwards
    low = smooth(2.262, 2.250, Z_); wall = (r - f4(1) - f4(.05) * smooth(2.27, 2.19, Z_)) * f4(.098) - (f4(.013) * np.abs(np.sin(10 * a)) - f4(.004)) * low; d = np.maximum(np.maximum(wall, Z_ - f4(2.300) + f4(.030) * r ** 2 + lean), f4(2.178) - f4(.006) * np.abs(np.sin(10 * a)) - lean - Z_)
    d = np.maximum(d, f4(-.05)); k = f4(.024) * smooth(2.25, 2.28, Z_) + f4(.002); e = np.maximum(k - np.abs(F.d - d), 0); c = np.minimum(F.d, d) - e * e / (4 * k)
    strap = np.maximum(np.abs(Y_ - f4(.012)) - f4(.046) - f4(.05) * np.maximum(x - f4(.12), 0), np.maximum(f4(.09) - x, x - f4(.33))); oval = (r - f4(1.0)) * f4(.098); moon = np.abs(r - f4(.86)) * f4(.098) - f4(.013); up = f4(.008) * on(np.minimum(strap, oval)) + f4(.008) * on(moon)
    F.d = np.where((Z_ > 2.225) & (x > .08), c - up * smooth(2.236, 2.262, Z_), c).astype(f4)
def o_foot(F):
    """Square shaft that widens into a moulding, on the plate; shield and a smooth band where the letters stood."""
    block(F, (-.240, .240), (-.215, .215), (1.546, 1.672), .007); block(F, (-.214, .214), (-.190, .190), (1.664, 1.735), .012); X_, Y_, Z_ = axes(F); w = np.interp(Z_, [1.72, 1.75, 1.78, 1.82, 1.87, 1.96], [.206, .182, .160, .144, .137, .137]).astype(f4); q = np.maximum(np.maximum(np.abs(X_) - w, np.abs(Y_ + f4(.005)) - w + f4(.018)) * f4(.85), np.maximum(f4(1.72) - Z_, Z_ - f4(1.965))); F.d = np.minimum(F.d, q).astype(f4)
    block(F, (-.180, .180), (-.223, -.20), (1.580, 1.640), .005); q = poly([(-.050, 1.895), (.050, 1.895), (.052, 1.845), (.034, 1.818), (0, 1.800), (-.034, 1.818), (-.052, 1.845)], X_, Z_); d = np.maximum(q, np.maximum(f4(-.148) + f4(.008) * on(q + .012) - Y_, Y_ + f4(.10))); F.d = np.minimum(F.d, d).astype(f4); F.add(ell((0, -.142, 1.852), (.017, .012, .017)), .002); [F.add(tube([(d * .070, -.132, 1.806), (d * .076, -.128, 1.850), (d * .066, -.126, 1.894), (d * .030, -.126, 1.910)], [.012, .015, .012, .010], .016, Y), .004) for d in (1, -1)]      # shield between two beasts, only their mass
def o_collar(F):
    """Very high stiff collar, closed and filled: raised edge, a calm branch of big leaves, a shallow seam in front; it climbs from under the chin to the nape."""
    X_, Y_, Z_ = axes(F); y = Y_ + f4(.008); r = np.hypot(X_, y / (f4(1.07) + f4(.12) * smooth(.0, .10, y))); a = np.abs(np.arctan2(X_, -y)); top = f4(2.423) + f4(.20) * (Y_ + f4(.12)); z = Z_ - top; R_ = f4(.106) + f4(.17) * np.maximum(-z - f4(.03), 0)
    u = a * f4(.115); m = z + f4(.050); q = np.clip(np.round((u - f4(.030)) / f4(.047)), 0, 7); side = 1 - 2 * (q % 2); u_ = u - f4(.030) - q * f4(.047); m_ = m * side; leaf = np.hypot((u_ * f4(.85) + m_ * f4(.53)) / f4(.029), (m_ * f4(.85) - u_ * f4(.53)) / f4(.0125))      # leaves lean up and down in turn
    h = f4(.008) * smooth(1.08, .72, leaf) + f4(.004) * smooth(-.021, -.016, z) + f4(.004) * smooth(-.084, -.089, z) - f4(.004) * np.exp(-(X_ / f4(.005)) ** 2) * (y < 0)
    d = np.maximum(np.maximum(r - R_ - h, z + f4(.010) * smooth(-.014, -.022, r - R_)), f4(2.27) - Z_); d = np.maximum(d, f4(-.05)); k = f4(.006) + f4(.022) * smooth(-.076, -.100, z); e = np.maximum(k - np.abs(F.d - d), 0); F.d = (np.minimum(F.d, d) - e * e / (4 * k)).astype(f4)
def star(F, x, z, r, rays=8):
    p = march(F, [(x, -.40, z)], Y, .0)[0]; n = -F.grad(p[None])[0]; n = unit(-n); t = unit(np.cross(Z, n)); e = np.cross(n, t)
    for i in range(rays): a = i * 2 * pi / rays; o = t * np.cos(a) + e * np.sin(a); F.add(tube([p + n * .006, p + o * r * .55 + n * .007, p + o * r + n * .004], [r * .34, r * .24, r * .07], .009, n, 3), .001)
    F.add(ell(p + n * .010, A(.44 * r, .44 * r, .013), np.stack([t, e, n], 1)), .001)
O_SKULL = [(.123, .006, .062, .080, .098), (.117, .034, .030, .080, .125), (.100, .056, .004, .080, .152), (.075, .067, -.012, .080, .168), (.045, .0715, -.0170, .080, .174), (.018, .0715, -.0185, .078, .174), (-.005, .0705, -.0140, .074, .170), (-.028, .0705, -.0130, .068, .160), (-.050, .0670, -.0150, .060, .145), (-.075, .0600, -.0170, .050, .120), (-.095, .0480, -.0180, .038, .098), (-.110, .0330, -.0165, .026, .070), (-.119, .0150, -.0060, .018, .042), (-.123, .0040, .0060, .014, .022)]
def o_head(P):
    """About 40, stern: oval face with cheeks and a firm chin; big curls over the brow, curly sideburns to the jaw."""
    F, E, T, sk = P.F, P.E, P.T, P.sk; skull(P, O_SKULL); neck(P, (0, .062, -.060), (0, .012, 2.32), (.078, .082, .098)); [E((d * .040, .014, -.034), (.022, .024, .020), .02) for d in (1, -1)]; E((0, -.0060, -.1040), (.0230, .0180, .0150), .014); E((0, .0000, -.0720), (.0330, .0165, .0240), .020)
    brows(P, .0074, .0008, -.0002, .0050); nose(P, 1.02, -.0395, -.0375); eyes(P); lips(P, w=.0265, full=.84, smile=-.0004); [T([sk(d * .0190, -.044), sk(d * .0275, -.056), sk(d * .0330, -.072)], (.0014, .0022, .0012), .012, sub=True) for d in (1, -1)]; T([sk(-.0055, .021), sk(-.0050, .032)], (.0016, .0010), .006, sub=True); T([sk(.0055, .021), sk(.0050, .032)], (.0016, .0010), .006, sub=True)
    E((0, .084, .050), (.078, .098, .075), .01); E((0, .062, .078), (.066, .074, .036), .01); E((0, .120, -.025), (.066, .058, .062), .02); L = []; g = np.random.default_rng(6); c = A(0, .084, .040); N_ = 125
    for k in range(N_):
        z = 1 - 2 * (k + .5) / N_; q = k * 2.39996; o = A(np.sqrt(1 - z * z) * np.sin(q), -np.sqrt(1 - z * z) * np.cos(q), z); a = abs(np.degrees(np.arctan2(o[0], -o[1]))); th = np.degrees(np.arccos(z))
        if th < np.interp(a, [0, 40, 62, 80, 100, 140, 180], [30, 38, 58, 88, 104, 124, 126]): L.append((c + o * A(.093, .103, .083), o, .0175, .0140, k))
    for d in (1, -1):
        E((d * .071, .080, -.012), (.007, .016, .026), .006)      # ear
        for j, (x, y, z) in enumerate([(.080, .042, .030), (.084, .040, .004), (.085, .034, -.022), (.081, .028, -.046), (.069, .021, -.068), (.062, .044, -.086), (.074, .054, -.066), (.080, .060, -.040)]): L.append(((d * x, y, z), (d, -.5, 0), .0125, .0112, 400 + j + (d > 0) * 20))
    C = [curl(P, q, o, r, w, 1 if g.random() < .5 else -1, sd) for q, o, r, w, sd in L]
    nape = [((np.sin(t) * .10, .085 - np.cos(t) * .10, z), (np.sin(t), -np.cos(t), -.15), .0150, .0138, 500 + 20 * i + j) for i, (z, t0, n) in enumerate([(-.016, 112, 5), (-.046, 96, 6), (-.074, 86, 7), (-.099, 100, 5)]) for j, t in enumerate(np.radians(np.linspace(t0, 360 - t0, n)))]      # flatter rows from behind the ears down to the collar
    E((0, .100, -.092), (.052, .038, .034), .012)      # fullness of the nape under the lowest rows
    low = [curl(P, q, o, r, w, 1 if sd % 2 else -1, sd) for q, o, r, w, sd in nape]
    for p, w, o in C: F.add(tube(p - o * .002, w, w * .95, o, 2), .003)
    for p, w, o in low: F.add(tube(p - o * .003, w, w * .8, o, 2), .002)
    for q in ([(.034, .026, .114), (.008, .004, .122), (-.022, -.004, .112), (-.050, .004, .088), (-.066, .016, .062), (-.078, .024, .050)], [(.034, .008, .110), (.012, -.010, .114), (-.014, -.018, .102), (-.040, -.012, .080), (-.056, .000, .060), (-.066, .006, .062)], [(.032, -.002, .104), (.012, -.018, .102), (-.010, -.024, .086), (-.030, -.021, .068), (-.040, -.015, .056), (-.048, -.010, .062)], [(.028, -.006, .098), (.012, -.022, .092), (-.002, -.026, .076), (-.006, -.027, .060), (.004, -.027, .053), (.012, -.026, .060)], [(.026, -.004, .102), (.034, -.016, .092), (.034, -.021, .076), (.030, -.023, .062), (.038, -.020, .054), (.046, -.015, .060)], [(.026, .004, .108), (.046, -.004, .096), (.054, -.002, .078), (.054, .000, .062), (.062, .008, .054), (.070, .014, .060)], [(.026, .020, .114), (.054, .014, .100), (.068, .020, .078), (.070, .022, .056), (.078, .032, .046)]): q = [(x, y, z - .10 * max(z - .06, 0)) for x, y, z in q]; T(q, np.interp(np.linspace(0, 1, len(q)), [0, .3, .7, 1], [.0085, .0100, .0085, .0050]), .0020)      # long locks from the parting, their ends curl on the forehead

def o_make(F):
    low, high = F.lo[2], F.lo[2] + F.n[2] * F.h; trunk(F, O_TRUNK, o_front, o_back, 2.5, o_more, 2.36)
    if low < 1.8: o_foot(F)
    [epaulette(F, s) for s in (1, -1)]; o_collar(F); star(F, .135, 2.170, .052); [star(F, x, z, .021, 5) for x, z in ((-.018, 2.272), (.034, 2.276))]
    Q = F.like(); v, f, b, W = man(1.42, A(.0, -.122, 2.612), 0., -.02, dict(big=1.04), 1.45, 1.06, 1.09); o_head(Head(Q, b, W)); F.merge(Q, .004)
def ohiggins(h=.03): return build(h, (-.49, -.28, 1.52), (.49, .29, 2.86), o_make)
def ohiggins_head(h=.012): return build(h, (-.24, -.28, 2.28), (.24, .29, 2.86), o_make)

# ---- Fryderyk Chopin
P_TRUNK = [(1.272, .155, -.128, .120), (1.30, .170, -.140, .128), (1.34, .225, -.172, .148), (1.40, .300, -.205, .172), (1.46, .352, -.224, .190), (1.52, .378, -.226, .200), (1.58, .380, -.212, .202), (1.64, .358, -.188, .196), (1.69, .318, -.164, .186), (1.735, .255, -.144, .172), (1.775, .185, -.126, .156), (1.82, .135, -.108, .140), (1.88, .112, -.090, .126)]
EDGE = [(-.50, 1.80), (-.235, 1.775), (-.222, 1.690), (-.165, 1.600), (-.085, 1.535), (.0, 1.505), (.090, 1.495), (.190, 1.520), (.280, 1.580), (.345, 1.660), (.50, 1.75)]      # upper edge of the cloth across the breast
P_LAPEL = {1: [(.085, 1.850), (.150, 1.780), (.170, 1.690), (.120, 1.682), (.196, 1.650), (.160, 1.570), (.120, 1.480), (-.030, 1.480), (-.010, 1.560), (.040, 1.670), (.060, 1.760)], -1: [(-.105, 1.850), (-.165, 1.780), (-.200, 1.690), (-.240, 1.600), (-.160, 1.480), (-.090, 1.480), (-.112, 1.570), (-.140, 1.670), (-.110, 1.760)]}
P_FOLDS = [([(-.29, 1.76), (-.255, 1.64), (-.165, 1.52), (-.02, 1.455), (.13, 1.445), (.27, 1.50), (.36, 1.60)], .030, .040), ([(-.33, 1.70), (-.29, 1.56), (-.19, 1.445), (-.03, 1.385), (.13, 1.385), (.28, 1.44), (.37, 1.53)], .026, .034), ([(-.21, 1.46), (-.08, 1.375), (.06, 1.335), (.20, 1.36)], .020, .026), ([(-.34, 1.50), (-.27, 1.40), (-.17, 1.32)], .020, .030), ([(.02, 1.49), (.14, 1.475), (.25, 1.525), (.33, 1.62)], .016, .020), ([(.35, 1.47), (.28, 1.39), (.19, 1.33)], .016, -.026), ([(-.23, 1.70), (-.19, 1.60), (-.10, 1.525)], .014, .018)]
def p_front(X_, Z_):
    x0 = X_ + f4(.028); h = -.004 * smooth(.008, .0, np.abs(np.abs(x0) - f4(.030))) * (Z_ < 1.72) - .004 * smooth(.008, .0, np.abs(np.abs(x0) - f4(.048))) * (Z_ < 1.72)      # pleats of the shirt
    for d in (-1, 1): q = poly(P_LAPEL[d], X_, Z_); k = on(q, .005); h = h * (1 - k) + k * (.020 + .010 * smooth(-.050, -.004, q)); h = h + .010 * smooth(-.004, .004, q) * (X_ * d > .09)
    e = Z_ - np.interp(X_, *np.array(EDGE).T).astype(f4); k = smooth(.007, -.007, e); c = .034 + .012 * np.exp(-((e + .018) / .016) ** 2) + sum(fold(X_, Z_, p, H, w) for p, H, w in P_FOLDS); return h * (1 - k) + k * c * smooth(1.27, 1.33, Z_)
def p_back(X_, Z_):
    return .028 * smooth(1.79, 1.76, Z_ + .10 * np.abs(X_)) * smooth(1.27, 1.33, Z_) + sum(fold(X_, Z_, p, H, w) for p, H, w in (([(.30, 1.71), (.20, 1.60), (.03, 1.51), (-.16, 1.47), (-.32, 1.52)], .020, .040), ([(-.27, 1.72), (-.20, 1.58), (-.06, 1.44), (.10, 1.36)], .018, -.034), ([(.34, 1.58), (.25, 1.46), (.12, 1.37)], .018, .034)))
P_SKULL = [(.123, .006, .062, .080, .098), (.117, .034, .030, .080, .125), (.100, .056, .004, .080, .152), (.075, .067, -.011, .080, .168), (.045, .0700, -.0160, .080, .174), (.018, .0690, -.0175, .078, .174), (-.005, .0670, -.0135, .074, .170), (-.028, .0655, -.0125, .066, .160), (-.050, .0625, -.0145, .058, .145), (-.075, .0555, -.0165, .048, .120), (-.095, .0450, -.0170, .036, .098), (-.110, .0310, -.0150, .025, .070), (-.119, .0145, -.0050, .018, .042), (-.123, .0040, .0060, .014, .022)]
def p_head(P):
    """About 35 and gentle: smooth long oval, large straight nose, soft lips; hair parted at the side, swept over in broad locks that fall in waves over the ears to the jaw."""
    F, E, T = P.F, P.E, P.T; skull(P, P_SKULL); neck(P, (0, .060, -.060), (-.020, .020, 1.80), (.084, .086, .096)); [E((d * .036, .014, -.040), (.022, .024, .026), .02) for d in (1, -1)]; E((0, -.0040, -.1030), (.0220, .0170, .0155), .016); E((0, -.0030, -.0700), (.0260, .0185, .0210), .016)
    brows(P, .0056, .0020, .0008); nose(P, 1., -.0410, -.0395); eyes(P); lips(P, w=.0235, full=.88, smile=.0010)
    E((0, .088, .044), (.081, .094, .079), .008); E((0, .064, .074), (.071, .076, .042), .008); E((0, .116, -.030), (.066, .058, .068), .02)
    def S(a, y): r = np.sqrt(max(1 - ((y - .086) / .110) ** 2, .02)); return np.sin(a) * .087 * r, y, .044 + np.cos(a) * .087 * r      # place on the hair: a round the head from the crown, y back
    W_ = {1: [(.026, -.012, .094), (.042, .000, .083), (.058, .018, .068), (.071, .030, .044)], -1: [(.018, -.014, .096), (-.012, -.017, .087), (-.038, -.004, .080), (-.058, .015, .067), (-.071, .030, .044)]}      # the front lock on each side is the hairline
    for d in (1, -1):
        E((d * .066, .070, -.024), (.017, .046, .054), .010); E((d * .060, .056, -.048), (.018, .032, .040), .010)      # the mass beside the cheek
        for q in ([[(.012, -.008, .080), (.000, -.014, .093), (-.026, -.002, .099), (-.056, .024, .080), (-.074, .040, .044)], [(-.014, -.010, .077), (-.026, -.011, .087), (-.048, .008, .084), (-.068, .032, .056), (-.077, .040, .026)], [(-.037, -.001, .072), (-.048, .002, .079), (-.062, .020, .066), (-.073, .034, .038), (-.079, .038, .010)]] if d < 0 else [[(.022, -.004, .082), (.032, -.004, .094), (.052, .012, .086), (.070, .034, .054), (.078, .042, .020)], [(.042, .002, .074), (.050, .006, .080), (.064, .022, .064), (.074, .036, .034), (.080, .038, .008)]]): T(q, (.0050, .0095, .0110, .0105, .0070), .0015, t=(.0050, .0075, .0085, .0080, .0060), n=[unit(P.R @ (A(*p) - A(0, .086, .03))) for p in q])      # strands that rise from the forehead and sweep to the side
        for j in range(6):
            q = W_[d][2:] if j == 0 else [S(np.arctan2(p[0], p[2] - .044), p[1] + .0265 * j - .004 * j * (p[2] < .06)) for p in W_[d]]; y1 = .024 + .0245 * j; r = (.95, 1.03, 1.07, 1.03, .96, .86)[j]; b = .006 * np.sin(2.1 * j)
            q = q + [(d * .086 * r, y1 + .010, .014 + b), (d * .097 * r, y1 + .006, -.010 + b), (d * .087 * r, y1 - .006, -.031 + b), (d * .089 * r, y1 - .002, -.052 + b), (d * .061 * r, y1 + .010, -.072)]; m_ = len(q) - 5; e = A(*[.0080] + [.0110] * (m_ - 1) + [.0130, .0135, .0115, .0125, .0070]); n = [unit(P.R @ (A(*p) - A(0, .086, min(p[2], .03)))) for p in q]; T(q, e, .0015, t=e * .78, n=n)
            if j < 4: T(np.array(q) + np.array([(np.asarray(k) @ P.R) for k in n]) * e[:, None] * .86, A(*[.0015] + [.0028] * (len(q) - 2) + [.0015]), .003, sub=True)      # one furrow in every lock
    for a in (-.80, -.40, 0., .40, .80): T([(np.sin(a) * .035 + .010, .112, .127), (np.sin(a) * .062, .100 + np.cos(a) * .062, .096), (np.sin(a) * .082, .092 + np.cos(a) * .092, .045), (np.sin(a) * .084 + .005, .092 + np.cos(a) * .092, .000), (np.sin(a) * .078 - .005, .088 + np.cos(a) * .086, -.042), (np.sin(a) * .066, .082 + np.cos(a) * .066, -.082)], (.0080, .0140, .0165, .0165, .0150, .0080), .0015, t=(.006, .010, .012, .012, .012, .007), n=P.R @ A(np.sin(a), np.cos(a), .1))      # and down behind

def p_bow(F):
    """Shirt collar standing high with its points turned out, soft bow with two hanging ends."""
    def flap(c, rows, th, gap): q = np.linspace(gap, 2 * pi - gap, 23); k = np.maximum(np.cos(q), 0) ** 1.5; cloth(F, [np.stack([c[0] + np.sin(q) * r_, c[1] - np.cos(q) * r_ * (1 + .14 * k), z - drop * k], 1) for r_, z, drop in rows], th, lines=[], n=3, hem=.003, k=.005, edge=0)
    flap((-.020, .012), [(.112, 1.915, .135), (.120, 1.880, .115), (.134, 1.835, .085)], .016, .14); flap((-.005, .015), [(.122, 1.880, .080), (.136, 1.865, .090), (.168, 1.790, .080)], .018, .80); F.add(ell((-.008, .030, 1.825), (.128, .112, .052)), .006)      # shirt; collar of the coat
    on_ = lambda x, z, o: march(F, [(x, -.45, z)], Y, o)[0]; p = on_(-.035, 1.768, .006); T = lambda q, w, t, n=(0, -1, .1), k=.004, **kw: F.add(tube(q, w, t, A(*n), 5), k, **kw); B = [[on_(-.035 + x, 1.768 + z, .008) for x, z in L] for L in ([(.012, .002), (.042, .006), (.074, -.010), (.100, -.045), (.112, -.082)], [(-.010, .002), (-.036, .002), (-.060, -.020), (-.072, -.052), (-.080, -.080)])]
    T(B[0], [.012, .026, .031, .031, .026], [.014, .018, .015, .013, .010], (.3, -1, .1)); T(B[1], [.012, .024, .027, .024, .020], [.014, .017, .015, .013, .010], (-.3, -1, .1))
    for L in B: T([q + A(0, -.015, 0) for q in L[1:]], [.004, .008, .008, .005], None, k=.004, sub=True)
    F.add(ell(p + A(0, -.012, 0), (.024, .024, .028)), .003); F.add(ell(march(F, [(-.030, -.45, 1.655)], Y, .0)[0], (.011, .009, .011)), .002)
    F.add(tube([(-.290, -.110, 1.745), (-.318, -.150, 1.660), (-.318, -.178, 1.575), (-.300, -.200, 1.500)], [.030, .048, .046, .020], [.014, .016, .014, .010], A(-.55, -1, .15), 6), .006); F.add(tube([(-.300, -.160, 1.690), (-.308, -.196, 1.600), (-.305, -.214, 1.530)], [.006, .009, .005]), .006, sub=True)      # the end of the cloth hangs over his right shoulder
def p_make(F):
    trunk(F, [(z, w * .945, a, b) for z, w, a, b in P_TRUNK], p_front, p_back, 2.25, None, 1.80); Q = F.like(); v, f, b, W = man(1.45, A(-.030, -.130, 2.042), -.16, .02, dict(big=1.02), 1.30, 1.03); p_head(Head(Q, b, W)); F.merge(Q, .008); p_bow(F)
    X_, Y_, Z_ = axes(F); F.d = np.maximum(F.d, f4(1.274) - Z_).astype(f4)      # stands 6 mm in the stone
def chopin(h=.03): return build(h, (-.47, -.32, 1.24), (.47, .30, 2.33), p_make)
def chopin_head(h=.012): return build(h, (-.28, -.32, 1.70), (.24, .30, 2.33), p_make)
