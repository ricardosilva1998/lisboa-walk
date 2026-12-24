# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Marquês de Pombal and his lion, bronze of 1934 on top of the column, as distance fields at real scale (NOTES.md "Place"): x east, y north, he looks south, z 0 = top of the block.
marques(h) = the whole group, man(h) and lion(h) = its halves on the same grid. Points measured with measure/cam.py in photos 692 and 854; no shape is computed from a photo."""
import pathlib, sys, types
sys.path.insert(1, str(pathlib.Path(__file__).resolve().parents[1] / 'king_jose'))
import numpy as np
from horse import *
from people import person, sdf
from cloth import *
from lion import lion
LO, HI = (-1.98, -3.05, -1.05), (1.98, 3.15, 8.32)
FACE = dict(nose=.75, big=1.25, bridge=.0, long=.010, low=-.022, cheekw=1.0, jaww=.93, socket=.007, brow=.002, chin=.003, cheek=.006, puff=.003, fold=.0)
def portrait(b):
    """The body's own head moved gently towards his measured proportions: nose longer with a full tip and broad wings, soft jowls and a second chin. Rest pose, metres; nothing is added."""
    v0 = b.v0; hd = b.W[:, b.names.index('head')]; M = b.land(); tip, men = M['tip'], M['men']; g = lambda c, r: hd * np.exp(-(((v0 - c) / A(*r)) ** 2).sum(1))
    w = g(tip + A(0, .008, .002), (.022, .022, .013)); b.v[:, 2] -= .0075 * w; b.v[:, 1] -= .003 * w; b.v[:, 0] -= .22 * w * v0[:, 0]; x = v0[:, 0]; b.v[:, 0] -= hd * np.sign(x) * .40 * np.maximum(abs(x) - .040, 0) * (v0[:, 1] < b.eye[1] + .05)      # long face: what lies beside the eyes goes in under the wig
    for d in (1, -1): b.v[:, 2] -= .003 * g(men + A(d * .030, .020, .012), (.020, .026, .014))      # jowls
    r_ = hd * np.exp(-((v0[:, 2] - b.eye[2] + .012) / .024) ** 2) * (v0[:, 1] < b.eye[1] + .012); b.v[:, 0] -= .30 * r_ * v0[:, 0] * np.exp(-(v0[:, 0] / .014) ** 2)      # narrow bridge
    b.v[:, 0] -= .17 * hd * smooth(.045, .105, b.eye[2] - v0[:, 2]) * v0[:, 0] * (v0[:, 1] < b.eye[1] + .06) * (v0[:, 2] > men[2] - .03)      # long oval: narrower towards the chin
    w = g(men + A(0, .030, -.004), (.034, .024, .012)); b.v[:, 2] -= .007 * w; b.v[:, 1] -= .004 * w      # soft double chin
tools = lambda F: (lambda p, w, t=None, n=None, k=.03, **kw: F.add(tube(p, w, t, n), k, **kw), lambda c, r, k=.03, R=None, **kw: F.add(ell(c, r, R), k, **kw))

crest = lambda x, hollow=.8: np.where(x < 0, np.exp(-x * x), np.exp(-(x / .7) ** 2)) - hollow * np.exp(-((x - 1.25) / .6) ** 2)      # one crisp fold: soft on one side, steep on the other, a sharp hollow beside it

def wound(F, axis, r, lines, H, w, k=.03, t=None):
    """Sleeve or trouser leg with folds winding round it: lines = (u, angle) at both ends, sag, strength (and own width); u runs along the axis, angle 0 is the front, positive to his left."""
    ax = spline(np.asarray(axis, float), 8); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ax, axis=0), axis=1))]; L = l[-1]; D = unit(ax[-1] - ax[0]); g = np.maximum.accumulate(ax @ D) + 1e-6 * np.arange(len(ax))
    def disp(X, Y, Z, U):      # the length comes from the chord: the tube's own length jumps where it tapers and cuts folds into steps
        o = 0; U = (np.interp(X * D[0] + Y * D[1] + Z * D[2], g, l), U[1])
        for u0, a0, u1, a1, sag, f, *own in lines: b = (-U[1] - min(a0, a1)) % (2 * np.pi) + min(a0, a1); t = np.clip((b - a0) / (a1 - a0), 0, 1); c = 1 / np.hypot(1, (u1 - u0) * L / (abs(a1 - a0) * np.mean(r))); o = o - H * f * np.clip(np.sin(np.pi * t), 0, 1) ** .7 * crest((U[0] - L * (u0 + (u1 - u0) * t + sag * np.sin(np.pi * t))) * c / (own[0] if own else w))
        return o + .07      # the tube knows its distance only 5 cm far, so it is built wider and drawn in again
    F.add(tube(axis, np.asarray(r) + .07, None if t is None else np.asarray(t) + .07, (0, -1, 0), 8, info=True), k, disp=disp, m=.14)

def sheet(F, rows, folds, th=.036, n=12, flip=1, hem=.02, k=.02):
    """Cloth through rows of guide points with folds drawn on it: folds = [(points (u, v) from the held edge to the hem, height, width in metres)]; the hollow lies on the side of growing v (negative width: the other side). Answers its outer surface."""
    g = np.asarray(rows, float); g = np.stack([spline(g[:, j], n) for j in range(g.shape[1])], 1); g = np.stack([spline(r, n) for r in g]); m, l = g.shape[:2]; u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, l), indexing='ij'); Lu = np.linalg.norm(np.diff(g, axis=0), axis=2).sum(0).mean(); Lv = np.linalg.norm(np.diff(g, axis=1), axis=2).sum(1).mean(); h = np.zeros((m, l)); P = np.stack([u * Lu, v * Lv], 2)
    for pts, H, w in folds:
        q = spline(np.asarray(pts, float), 6) * (Lu, Lv); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; best = np.full((m, l), 9.); x = np.zeros((m, l)); e = np.zeros((m, l))
        for i in range(len(q) - 1):
            a, b = q[i], q[i + 1] - q[i]; t = np.clip(((P - a) @ b) / (b @ b + 1e-12), 0, 1); o = P - a - t[..., None] * b; d = np.hypot(o[..., 0], o[..., 1]); c = d < best; best[c] = d[c]; x[c] = (d * np.sign(b[0] * o[..., 1] - b[1] * o[..., 0]))[c]; e[c] = ((s_[i] + t * np.linalg.norm(b)) / s_[-1])[c]
        run = lambda z, open_: 1 if open_ else smooth(0, .3, z); h += H * run(e, pts[0][0] <= 0) * run(1 - e, pts[-1][0] >= 1) * crest(x / w)
    def normal(p): nr = np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)); return nr / (np.linalg.norm(nr, axis=2, keepdims=True) + 1e-9) * flip
    q = g + normal(g) * h[..., None]; cloth(F, q, th=th, lines=[], hem=hem, k=k, n=1, flip=flip); return q + normal(q) * th
def scroll(F, c, up, r, w=.016, flip=1):
    """One embroidered leaf scroll lying on the surface near c."""
    c = F.hug([c], .004)[0]; g = F.grad(c[None])[0]; u = unit(np.asarray(up, float) - g * (g @ up)); s = np.cross(g, u) * flip; t = np.linspace(0, 5.2, 9)
    F.add(tube(F.hug(c + (u * np.cos(t)[:, None] + s * np.sin(t)[:, None]) * (r * (1 - t / 7))[:, None], .006, it=6), w, None, None, 2), .006); F.add(tube(F.hug([c - u * r * .4 - s * r * .7, c - u * r * 1.2, c - u * r * 1.7 + s * r * .6], .006, it=6), [w * .7, w * 1.9, w * .6], None, None, 2), .006); F.add(ell(c, w * 1.6), .006)

def trim(F, E, inner, w=.17, leaf=.052):
    """Embroidered border: a wide raised band on the surface along the edge E, w metres wide towards the points inner, a cord on both edges, between them a wavy stem with small leaves in low relief."""
    E = F.hug(E, 0., it=8); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; m = max(int(l[-1] / .05), 4); E = np.stack([np.interp(np.linspace(0, l[-1], m), l, E[:, j]) for j in range(3)], 1)
    N = F.grad(E); N = np.stack([np.convolve(np.pad(N[:, j], 2, 'edge'), np.ones(5) / 5, 'valid') for j in range(3)], 1); t = np.gradient(E, axis=0); I = np.cross(t, N); I /= np.linalg.norm(I, axis=1)[:, None]; I = I * np.sign(((np.mean(inner, 0) - E) * I).sum()); E = E + I * .03; G = F.like(); G.d = F.d.copy(); on = lambda i, a, o=0.: G.hug(E[i] + I[i] * np.reshape(a, (-1, 1)), o, it=8); al = np.arange(m)
    F.add(tube(on(al, np.full(m, w * .5)), w * .5, .024, N, 1), .006)
    for a in (.0, w): F.add(tube(on(al, np.full(m, a), .020), .024, None, None, 1), .006)
    L = l[-1]; at = lambda x, a: np.stack([np.interp(x, np.linspace(0, L, m), (E + I * 0)[:, j]) for j in range(3)], 1) + np.stack([np.interp(x, np.linspace(0, L, m), I[:, j]) for j in range(3)], 1) * np.reshape(a, (-1, 1)); put = lambda x, a, o: G.hug(at(np.asarray(x, float), np.asarray(a, float)), o, it=10); wave = lambda x: w * (.5 + .13 * np.sin(x * 2 * np.pi / .42)); x = np.arange(.03, L - .02, .05); F.add(tube(put(x, wave(x), .026), .012, None, None, 1), .004)
    for i, x in enumerate(np.arange(.05, L - .10, .085)):      # leaves in turn left and right of the stem, pointing along it
        d = 1 if i % 2 else -1; a0 = wave(x); a1 = w * (.5 + d * .36); c = put([x, x + .045, x + .105], [a0, a0 * .45 + a1 * .55, a1], .032); F.add(tube(c, [leaf * .25, leaf * .55, leaf * .12], [.018, .026, .010], F.grad(c), 3), .004)
def ringlet(F, P, r, w, pitch, way=1, ph=0.):
    """Corkscrew curl hanging along P: one thick strand wound round its axis."""
    q = spline(np.asarray(P, float), 24); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = max(int(l[-1] / pitch * 9), 8); x = np.linspace(0, l[-1], m); c = np.stack([np.interp(x, l, q[:, j]) for j in range(3)], 1); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; a = np.cross(t, (0, 1., 0)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(t, a)
    f = np.interp(x / l[-1], [0, .15, .8, 1], [.35, .9, 1.1, .75]); u = way * 2 * np.pi * x / pitch + ph; F.add(tube(c + (a * np.cos(u)[:, None] + b * np.sin(u)[:, None]) * (r * f)[:, None], w * f, None, None, 1), .006)

def man(h=.03, box=None):      # box: only the head inside these corners, for close looks
    F = Field(*(box or (LO, HI)), h); T, E = tools(F)
    M, b, W = person('male', 4.6, (-.24, -.05, 4.02), ((0, -1, 0), (0, 0, 1)), ((0, -1, .0), (.05, 0, 1)), ((0, -1, 0), (.05, 0, 1)), ((0, -1, 0), (-.02, 0, 1)), ((-.02, -1, 0), (-.02, 0, 1)),
        {-1: dict(wrist=(-1.17, -.66, 4.98), pole=(-.6, .7, -.9), hand=(.05, -.80, -.60), palm=(.35, .55, -.75), curl=((.35, .5, .35), (.55, .7, .45), (.7, .85, .5), (.9, 1.0, .6)), spread=.30, thumb=(.35, .4), girdle=.1), 1: dict(wrist=(.30, -1.16, 5.06), pole=(1, .35, .05), hand=(-.86, -.42, .02), palm=(-.25, .75, -.55), curl=(1.2, 1.5, .9), thumb=(.8, .6), girdle=.2)},
        {-1: ((-.38, .18, .52), (-.12, -1, .1), (-.18, -1, -.12)), 1: ((-.05, -1.24, .56), (-.2, -1, .4), (-.08, -1, -.14))}, FACE, (('thigh', .72), ('upper', .72), ('shinL', 1.14, .98), ('shinR', .95), ('fore', 1.1), ('hand', 1.22), ('thumb', 1.15), ('index', 1.15), ('middle', 1.15), ('ring', 1.15), ('little', 1.15)), 1.07, portrait)
    for v, f in M: F.solid(v, f, .01)
    J = lambda n: W(b.head_of(n)); Rh = b.rot_of('head'); s = 4.6 * b.big; H = lambda *p: W(b.to('head', A(*p) + b.eye)); D = lambda *p: Rh @ A(*p)
    # face: the body's own head (FACE, portrait) with its real nose, lips and ears; over it only what the coarse grid loses: soft brow, lids over round eyeballs, lips, the fold beside the mouth (measured in 854 and 692: nose tip -.049, mouth -.072, chin -.10 from the eye line)
    e3 = lambda c, r, k=.012, **kw: E(H(*c), A(*r) * s, k * s, Rh, **kw); fy = np.linspace(-.075, .07, 146); sk = lambda x, z, o=0.: H(x, fy[np.argmax(F.at(np.array([H(x, y, z) for y in fy])) < 0)] - o, z); C = lambda p, w, k=.014: T(p, w, k=k, sub=True); back = Rh @ A(0, 1, 0)
    for d in (1, -1):
        T([sk(d * .009, .0212, .001), sk(d * .024, .0220, .002), sk(d * .040, .0210, .002), sk(d * .054, .0150)], [.024, .034, .032, .018], k=.03); C([sk(d * .017, .0085), sk(d * .032, .0125), sk(d * .047, .0060)], [.022, .030, .020], .02)      # brow ridge almost level, hollow under it
        e = A(d * .0315, .0045, -.002); q = np.linspace(-1, 1, 9); arc = lambda z0, z1, o=0.: [H(*(e + A(.0165 * x, -(.0118 + o) * np.cos(.95 * x), z0 + z1 * (1 - x * x)))) for x in q]; ends = np.array([.5, .85, 1, 1, 1, 1, 1, .85, .5])
        E(H(d * .0320, -.0150, .0005), (.105, .070, .066), .03, Rh, sub=True); E(H(*e), .068, .004); T(arc(.0008, .0082, .0012), .024 * ends, .017, back, .004); T(arc(-.0030, -.0052, .0002), .014 * ends, .014, back, .004)      # round eyeball, heavy upper lid, lower lid
        E(H(*(e + A(0, -.0125, .0003))), (.028, .030, .028), .006, Rh, sub=True); C(arc(.0004, .0048, .0010), .008 * ends, .003); C(arc(.0050, .0120, -.0002), .012 * ends, .006); e3((d * .0140, -.009, -.0005), (.0040, .008, .0070), .006, sub=True)      # shadow line under the upper lid, crease above it, the inner corner
        C([sk(d * .0185, -.052), sk(d * .0240, -.061), sk(d * .0265, -.070)], [.006, .008, .004], .030)      # soft fold from the nose wing to beside the mouth
    zm = -.0735; T([sk(-.0165, zm + .0015), sk(-.007, zm + .0048, .001), sk(0, zm + .0038, .001), sk(.007, zm + .0048, .001), sk(.0165, zm + .0015)], [.007, .017, .016, .017, .007], k=.012); T([sk(-.0105, zm - .0058), sk(0, zm - .0064), sk(.0105, zm - .0058)], [.008, .018, .008], k=.012)      # thin upper lip, full lower lip
    C([sk(-.0165, zm + .0004), sk(-.009, zm - .0006), sk(0, zm - .0010), sk(.009, zm - .0006), sk(.0165, zm + .0004)], [.008, .008, .008, .008, .008], .005); C([sk(-.009, zm - .0150), sk(0, zm - .0148), sk(.009, zm - .0150)], .008, .016); e3((0, -.024, -.0930), (.017, .014, .0120), .012)      # closed straight mouth, shadow under the lower lip
    for z_, l_ in ((.040, .030), (.053, .026)): C([sk(-l_, z_ - .002), sk(-l_ * .4, z_ + .001), sk(0, z_ - .0005), sk(l_ * .4, z_ + .001), sk(l_, z_ - .002)], .008, .016)      # two faint lines on the forehead
    # wig: a smooth close cap over a high dome, one even roll round the forehead from temple to temple, below the temples a compact mass of small tight curls straight down to the shoulders and round the back
    cap = A(.073, .080, .087); cd = A(0, .094, .030); loc = lambda X, Y, Z: [((X - H(*cd)[0]) * Rh[0, i] + (Y - H(*cd)[1]) * Rh[1, i] + (Z - H(*cd)[2]) * Rh[2, i]) / (cap[i] * s) for i in range(3)]
    def combed(X, Y, Z, U): q = loc(X, Y, Z); return -.038 * np.abs(np.sin(10 * np.arctan2(q[0], q[2]) + 1.0 * np.sin(4 * q[1]) + 1.5 * q[1] * np.sign(q[0]))) ** .6 * smooth(-.7, -.2, q[2])      # locks swept back over the crown
    F.add(ell(H(*cd), cap * s, Rh), .02, disp=combed); r = np.random.default_rng(9)
    line = [(-.058, -.004), (-.0565, .016), (-.053, .038), (-.041, .060), (-.021, .072), (0, .0745), (.021, .072), (.041, .060), (.053, .038), (.0565, .016), (.058, -.004)]; hug_ = np.array([H(x, max(fy[np.argmax(F.at(np.array([H(x, y, z) for y in fy])) < 0)], -.002) if abs(x) < .05 else .016, z) for x, z in line])
    for j_, w_ in ((0, .044), (1, .066), (2, .070), (3.2, .066)):      # the hair starts flat at the hairline: one thin combed strand on the skin, the next ones each behind and above it, so the forehead stays open to the light
        m_ = 1 - (np.array([x for x, z in line]) / .062) ** 2; F.add(tube(hug_ + (Rh @ np.stack([np.sign([x for x, z in line]) * (1 - m_) * .0045 * j_, .003 + .010 * j_ + 0 * m_, .0085 * j_ * (.25 + .75 * m_)])).T * s, w_, None, None, 6, True), .010, disp=lambda X, Y, Z, U, j_=j_: -.010 * np.abs(np.sin(U[0] / .052 * np.pi + 1.6 * U[1] + j_)) ** 1.5)
    T([H(0, .095, .02), H(0, .102, -.07), H(0, .106, -.150)], [.30, .36, .40], [.10, .12, .13], back, .04)      # what lies behind the curls at the back
    for d in (1, -1):
        T([H(d * .060, .062, .03), H(d * .066, .064, -.06), H(d * .072, .066, -.150)], [.10, .12, .13], [.20, .24, .26], back, .04)      # and at the sides
        for i, (x, y) in enumerate(((.072, .020), (.084, .039), (.090, .062), (.087, .084), (.076, .103), (.058, .117), (.036, .126), (.012, .130), (.066, .033), (.075, .052), (.076, .074), (.069, .094), (.054, .108), (.034, .116))):      # columns of tight coils, touching, each with its own pitch, length and sway
            z = np.linspace(.074 + r.uniform(-.008, .006), -.146 - r.uniform(0, .034), 7); u = np.linspace(0, 1, 7); g = .69 + (.425 if i < 8 else .505) * u ** .75; pitch, ph, way = r.uniform(.080, .110), r.uniform(0, 6.3, 3), d * r.choice((1, 1, -1))
            F.add(tube([H(d * x * gg + .005 * np.sin(5 * v + ph[1]), .066 + (y - .066) * (.92 + .20 * v) + .004 * np.sin(6 * v + ph[2]), zz) for gg, v, zz in zip(g, u, z)], .066 * np.interp(u, [0, .12, 1], [.8, 1, 1.05]) * (1 + .10 * np.sin(9 * u + ph[2])), None, None, 6, True), .006,
                disp=lambda X, Y, Z, U, pitch=pitch, ph=ph, way=way: -.022 * (1 - np.abs(np.sin((U[1] - way * 2 * np.pi * U[0] / pitch + ph[0] + 1.3 * np.sin(U[0] / .19 + ph[1])) / 2)) ** .5))
            n_ = int((z[0] - z[-1]) / .021); v = .06 + .94 * (np.arange(n_) + r.uniform(.2, .8)) / n_; c = np.array([H(d * x * np.interp(q_, u, g), .066 + (y - .066) * (.92 + .20 * q_), np.interp(q_, u, z)) for q_ in v]); o = np.array([unit(c_ - H(0, .066, 0) - Rh @ A(0, 0, 1) * ((c_ - H(0, .066, 0)) @ (Rh @ A(0, 0, 1)))) for c_ in c])
            curls(F, c + o * .050, r.uniform(.044, .066), 20 + i + 20 * (d > 0), 1.7, .42, .008, o)      # the small snail curls, one above the other
    if box: return F
    # body of the clothes: waistcoat
    wound(F, [(-.10, -.06, 6.42), (-.12, -.22, 6.0), (-.14, -.27, 5.4), (-.16, -.22, 4.8), (-.18, -.12, 4.35)], [.62, .78, .80, .74, .72], [(.62, -1.3, .74, .5, .03, 1.), (.76, -1.4, .84, .4, .02, .9), (.42, 1.3, .60, -.4, .03, .8), (.88, -1.2, .92, .7, .02, .8)], .040, .055, .06, [.36, .56, .60, .56, .52]); T([(-.1, .05, 6.62), (-.1, .0, 6.42)], [.45, .80], [.30, .40], (0, 1, 0), .08)
    # breeches: loose, wrinkled across the knee, gathered into a band under it; the stocking below is smooth
    for t, d in (('L', 1), ('R', -1)):
        hp, kn, an = J('thigh' + t), J('shin' + t), J('foot' + t); u, w = unit(kn - hp), unit(an - kn); L = np.linalg.norm(kn - hp); R_ = [.47, .45, .41, .375, .345, .335, .30, .235]; ax = [hp + u * L * .05, hp + u * L * .3, hp + u * L * .55, hp + u * L * .78, kn - u * .10, kn + w * .06, kn + w * .20, kn + w * .31]
        T([kn + w * .20, kn + w * .42, kn + w * .72, kn + w * 1.05, kn + w * 1.4], [.205, .205, .216, .183, .14], k=.03)      # smooth stocking
        wound(F, ax, R_, [(.10, d * 1.6, .74, d * .3, .02, 1.), (.22, d * 1.0, .80, -d * .2, .02, .9), (.05, d * .6, .58, -d * .6, .02, .8), (.40, d * 2.2, .86, d * 1.2, .01, .7),
            (.48, -d * 1.5, .68, d * .8, .04, .8, .070), (.60, d * 1.9, .78, -d * .7, .04, .9, .065), (.79, -d * 1.7, .69, d * .2, .04, .8, .055), (.72, d * 2.0, .88, -d * .5, .04, 1., .065), (.91, -d * 1.6, .82, d * .9, .03, .9, .050), (.86, d * 1.9, .95, -d * .2, .02, .8, .045), (.58, d * 2.4, .72, d * 4.0, .04, .8, .060), (.84, d * 4.1, .90, d * 2.3, .03, .8, .055)], .055, .070)
        # shoe: sole, heel, tongue, strap and buckle
        R = b.rot_of('foot' + t); fd = unit((R @ A(0, -1, 0)) * A(1, 1, 0)); sd = np.cross(fd, A(0, 0, -1)); z0 = .24 if d > 0 else .22; B = A(an[0], an[1], z0)
        T([B - fd * .22 + A(0, 0, .20), B + fd * .15 + A(0, 0, .22), B + fd * .62 + A(0, 0, .13), B + fd * .93 + A(0, 0, .09)], [.17, .20, .235, .15], [.20, .24, .15, .09], (0, 0, 1), .04); T([B - fd * .30 + A(0, 0, .02), B + fd * .3 + A(0, 0, .02), B + fd * .72 + A(0, 0, .02), B + fd * 1.02 + A(0, 0, .02)], [.15, .17, .245, .12], .032, (0, 0, 1), .008)
        T([B - fd * .22 + A(0, 0, -.10), B - fd * .20 + A(0, 0, .04)], [.16, .17], k=.01); c = B + fd * .30; T([c - sd * .22 + A(0, 0, .16), c - sd * .13 + A(0, 0, .34), c + A(0, 0, .40), c + sd * .13 + A(0, 0, .34), c + sd * .22 + A(0, 0, .16)], .055, .022, fd, .008); E(c + fd * .05 + A(0, 0, .37), (.12, .08, .035), .01)
        T([c + fd * .02 + A(0, 0, .34), c - fd * .06 + A(0, 0, .56)], [.13, .17], .03, fd, .015)
    calm(types.SimpleNamespace(d=F.d[:, :, :int((4.1 - F.lo[2]) / F.h)], ax=F.ax, h=F.h), .014)      # takes the fine rings out of the legs
    for t, d in (('L', 1), ('R', -1)):      # band under the knee with its buckle, after calm so its edges stay crisp
        kn = J('shin' + t); w = unit(J('foot' + t) - kn); a_ = unit(np.cross(w, (1, 0, 0))); q = np.linspace(0, 2 * np.pi, 17); o = np.cos(q)[:, None] * a_ + np.sin(q)[:, None] * np.cross(w, a_); T(kn + w * .375 + o * .212, .062, .030, o, .004); c = kn + w * .375 + unit(A(d * .8, -.6, 0)) * .245; T([c - w * .05, c + w * .05], .055, .020, unit(A(d * .8, -.6, 0)), .004)
    # waistcoat skirts: two flaps, cut away from the last button, with a round corner and a wide border along edge and hem
    for d, rows in ((-1, ([(-.98, -.28, 5.20), (-.78, -.56, 5.20), (-.58, -.72, 5.20), (-.40, -.78, 5.20)], [(-1.06, -.42, 4.62), (-.86, -.68, 4.60), (-.67, -.84, 4.58), (-.47, -.94, 4.57)], [(-1.08, -.46, 4.25), (-.90, -.73, 4.22), (-.74, -.88, 4.20), (-.56, -.98, 4.20)], [(-1.09, -.48, 3.90), (-.96, -.72, 3.86), (-.84, -.86, 3.88), (-.70, -.95, 3.98)])),
                    (1, ([(-.42, -.78, 5.20), (-.18, -.81, 5.20), (.12, -.77, 5.20), (.48, -.52, 5.20)], [(-.43, -.95, 4.57), (-.16, -.99, 4.58), (.18, -.95, 4.60), (.56, -.68, 4.62)], [(-.35, -.99, 4.20), (-.08, -1.02, 4.20), (.24, -.98, 4.22), (.60, -.73, 4.25)], [(-.21, -.99, 3.98), (-.02, -1.01, 3.88), (.28, -.98, 3.86), (.63, -.74, 3.90)]))):
        P = sheet(F, [[A(*q) for q in r_] for r_ in rows], [(((.1, .30), (.5, .36), (.9, .34)), .035, .08), (((.1, .70), (.6, .66), (1, .68)), .035, .08)], th=.030, n=12, hem=.0, flip=-1); e = P[2:-1, -2 if d < 0 else 1]; hm = P[-2, 1:-1]; trim(F, np.vstack([e, hm[::-1][3:] if d < 0 else hm[3:]]), P[len(P) // 2], .17)
    T([(-.19, -.83, 5.5), (-.19, -.83, 5.0), (-.19, -.80, 4.5)], .02, k=.02); [E(F.hug([(-.22, -.9, z)], .01)[0], (.045, .03, .045), .006) for z in np.arange(4.55, 5.5, .19)]
    # coat: one sheet from the right front edge round the back to the left front edge
    rows = []
    for z, cx, cy, rx, ry, eR, eL in ((6.52, -.10, .0, .62, .40, (-.52, -.30), (.12, -.40)), (6.15, -.10, -.08, .84, .56, (-.64, -.66), (.12, -.74)), (5.6, -.11, -.10, .90, .64, (-.78, -.80), (.20, -.90)), (5.0, -.12, -.12, .84, .56, (-.84, -.74), (.42, -.80)), (4.4, -.14, -.05, .92, .60, (-.92, -.74), (.55, -.75)), (3.5, -.14, .05, 1.00, .72, (-1.06, -.68), (.66, -.75)), (2.68, -.15, .10, 1.05, .80, (-1.12, -.60), (.75, -.70))):
        t = np.radians(np.linspace(-82, -285, 8)); rows.append([A(*eR, z)] + [A(cx + rx * np.sin(a), cy - ry * np.cos(a), z) for a in t] + [A(*eL, z)])
    V_ = lambda *a: [(x, y) for x, y in a]; P = sheet(F, rows, [(V_((.40, .16), (.7, .15), (1, .14)), .13, .08), (V_((.55, .19), (.8, .19), (1, .185)), .11, -.07), (V_((.48, .28), (.75, .25), (1, .23)), .17, .10), (V_((.44, .37), (.7, .37), (1, .33)), .14, .09), (V_((.46, .46), (.75, .47), (1, .45)), .12, .09), (V_((.5, .57), (.75, .58), (1, .57)), .08, .1), (V_((.5, .70), (.75, .70), (1, .72)), .08, .1),
        (V_((.03, .16), (.15, .19), (.33, .15)), .050, .060), (V_((.04, .10), (.2, .125), (.42, .09)), .040, .055), (V_((.04, .88), (.15, .84), (.30, .87)), .055, .060), (V_((.05, .93), (.2, .90), (.40, .93)), .045, .055), (V_((.10, .80), (.2, .82), (.38, .90)), .050, -.060)], th=.034, n=10)
    trim(F, P[2:-2, 1], P[:, 9], .19); trim(F, P[2:-2, -2], P[:, -10], .19)      # embroidered edges
    T([(-.25, .45, 4.7), (-.3, .66, 3.4), (-.40, 1.02, 2.0), (-.45, 1.2, .5)], [.55, .62, .60, .60], [.35, .36, .38, .40], (0, 1, 0), .05); sheet(F, [[(-1.02, .52, z), (-.65, y, z), (-.25, y + .05, z), (.12, y + .20, z)] for z, y in ((3.1, .34), (2.2, .44), (1.2, .58), (.10, .66))], [(((0, .2), (.5, .26), (1, .16)), .11, .09), (((0, .5), (.5, .42), (1, .48)), .13, .10), (((.1, .72), (.5, .70), (1, .80)), .12, -.09)], n=9); T([(.42, -.30, 4.9), (.48, -.42, 4.0), (.50, -.45, 3.1)], .36, k=.05)      # no light between coat, cloak and lion
    pi = np.pi; wound(F, [(-.12, .16, 6.52), (-.12, .15, 6.25), (-.12, .13, 5.7), (-.12, .10, 5.2), (-.12, .12, 4.7)], [.50, .74, .80, .74, .72], [(.02, pi - .15, .55, pi - 1.5, .02, .9), (.02, pi + .15, .55, pi + 1.5, .02, .9), (.20, pi - .5, .74, pi - 1.4, 0, 1.), (.20, pi + .5, .74, pi + 1.4, 0, 1.), (.98, pi - 1.3, .62, pi - .1, .04, 1.), (.98, pi + 1.3, .62, pi + .1, .04, 1.)], .060, .075, .06, [.32, .43, .48, .46, .46]); T(F.hug([(-.12, .9, z) for z in np.linspace(6.35, 4.9, 9)], 0., [(-.12, 0, z) for z in np.linspace(6.35, 4.9, 9)], 70), .028, k=.03, sub=True)      # back of the coat: folds from the armpits, seam in the middle
    for x in (-1, 1): T([(-.12 + .22 * x, .02, 6.66), (-.12 + .50 * x, .04, 6.50), (-.12 + .80 * x, .04, 6.28)], [.16, .22, .24], k=.08)
    fy_ = np.linspace(-.30, .16, 7); fx = np.linspace(-1.5, -.6, 91); fl = np.array([(fx[np.argmax(F.at(np.array([(x, y, 4.3) for x in fx])) < 0)], y, 4.34 - .5 * (y + .07) ** 2) for y in fy_]); T(fl, .15, .030, (-1, 0, 0), .012); T(fl - A(0, 0, .15), .022, k=.008); [E(q_ + A(-.035, 0, -.07), (.035, .055, .055), .006) for q_ in fl[1::2]]      # pocket flap with three buttons on the right hip
    # sleeves: loose cloth with slanting folds and elbow creases, one great turned-back cuff open towards the elbow, lace at the wrist
    for t, d in (('R', -1), ('L', 1)):
        sh, el, wr = J('upper' + t), J('fore' + t), J('hand' + t); u, f = unit(el - sh), unit(wr - el); Lf = np.linalg.norm(wr - el); ax = [sh + A(-d * .12, 0, .06), sh + u * .18, (sh + el) / 2, el - u * .12, el + f * .12, el + f * Lf * .55]; R_ = [.25, .30, .285, .285, .285, .25]
        wound(F, ax, R_ if d > 0 else [.25, .31, .29, .28, .22, .18], [(.04, d * 2.4, .44, -d * .3, -.04, .9), (.20, d * 3.2, .58, d * .3, -.03, 1.1), (.34, d * .9, .62, -d * 1.4, .04, 1.), (.62, d * 2.2, .44, d * .2, .03, .9), (.54, d * 2.9, .72, -d * .2, .02, 1.1), (.66, d * 2.3, .72, -d * .9, 0, .9)], .066, .070, .04)
        if d < 0:
            up = unit(A(0, 0, 1) - f * f[2]); sd = np.cross(f, up); ang = np.linspace(0, 2 * np.pi, 13) + np.pi; ring = lambda x, r0, ru, rd, dx=0.: [el + f * (Lf * x + dx * max(np.cos(q - 1.1), 0)) + (np.cos(q) * up + np.sin(q) * sd) * (r0 + ru * max(np.cos(q + .6), 0) + rd * max(-np.cos(q), 0)) for q in ang]      # its rim stands up on the inner side
            p = cloth(F, [ring(.92, .235, .0, .02), ring(.72, .30, .03, .08), ring(.45, .33, .16, .10, .14), ring(.08, .32, .40, .10, .44)], th=.022, lines=[(.2, .16, .05, .035, .2), (.36, .42, .06, .03, .3), (.62, .56, .05, .03, .25), (.8, .84, .05, .035, .2)], hem=.022, k=.012, n=8, flip=-1)
            for q in range(4, p.shape[1] - 3, 9): scroll(F, p[int(len(p) * .80), q], f, .075, .019, 1 if q % 2 else -1)
            T(F.hug(p[int(len(p) * .62)][::3], .004, it=8), .016, k=.006); lace = [ring(.80, .19, 0, 0), ring(.95, .25, 0, .03), ring(1.05, .27, 0, .16)]; cloth(F, lace, th=.016, folds=8, amp=.06, width=.035, start=.1, seed=8, hem=.01, k=.008, n=8, ripple=.02)
    # lace at the throat: a band and three tiers of ruffles
    T([H(-.040, .025, -.132), H(0, .010, -.140), H(.040, .025, -.132)], [.07, .08, .07], k=.02)
    for i, (z, w, y, dx) in enumerate(((6.70, .20, -.50, .02), (6.60, .25, -.60, -.05), (6.49, .27, -.68, .03), (6.38, .26, -.75, -.06), (6.27, .28, -.80, .02), (6.15, .25, -.85, -.05), (6.03, .20, -.89, .02))):      # thin ruffled tiers, each hem waving in and out over the next
        x = np.linspace(-1, 1, 25); q = 9.5 * x + 1.9 * i + .7 * np.sin(3 * x + i); r_ = lambda a_, y0, z0, e: [A(-.13 + dx + w * a_ * v, y + y0 + .16 * v * v + e * .050 * np.sin(c_), z + z0 + e * (.030 * np.sin(c_ + 1.3) + .05 * (-1) ** i * v)) for v, c_ in zip(x, q)]
        cloth(F, [r_(.60, .10, .10, .1), r_(.92, -.03, .06, .5), r_(1.05, -.05, -.10, 1.)], th=.015, lines=[], hem=.008, k=.008, n=3)
    # order cross on a ribbon
    c = A(-.36, -.93, 5.72); g = unit(A(-.12, -1, .02)); z_ = unit(A(.03, 0, 1) - g * g[2]); x_ = np.cross(z_, g)
    for e in (z_, -z_ * 1.25, x_, -x_): T([c, c + e * .20], .030, .028, g, .004); q = np.cross(g, unit(e)); T([c + e * .21 - q * .085, c + e * .21 + q * .085], .030, .028, g, .004)
    # the plan of Lisbon: roll in the fist, open sheet below it
    fist = sum(W(b.to(k, sum(b.bones[k][:2]) / 2)) for k in ('middle1L', 'middle2L', 'handL', 'index2L')) / 4; ax = unit(A(-.50, -.12, .62)); T([fist - ax * .80, fist + ax * .34], .135, k=.008); E(fist + ax * .36, .085, .006, sub=True)
    q = [A(-.64, -1.04, 5.22), A(-.10, -1.17, 5.38), A(.52, -1.20, 4.55), A(.02, -1.08, 4.10)]
    for i, (o, tn) in enumerate(((0, .022), (.055, .020), (.11, .020))):      # three sheets, each a little out of line with the next so their edges show
        a = [q[0] + A(.04, 0, -.03) * i, q[1] + A(.02, 0, -.05) * i]; e = [q[3] + A(.05, 0, .02) * i, q[2] + A(-.02, 0, .04) * i]; rw = [[a[0] * (1 - t) + e[0] * t + A(0, .03 - o, 0), (a[0] + a[1]) / 2 * (1 - t) + (e[0] + e[1]) / 2 * t + A(0, .10 - o, 0), a[1] * (1 - t) + e[1] * t + A(0, .02 - o, 0)] for t in (0, .35, .7, 1)]; cloth(F, rw, th=tn, folds=0, lines=[], k=.004, n=8, hem=0)
    # cloak over the left forearm: hangs from the belly over the arm; folds run over it and end in a loose hem
    el, wr = J('foreL'), J('handL'); Lf = np.linalg.norm(el - wr); ex = (el - wr) / Lf; out = unit(A(ex[1], -ex[0], 0)); fan = np.radians([165, 120, 80, 40, 0, -38]); arc = lambda s_, a, b_, dz=0.: [wr + ex * s_ * Lf + out * np.cos(q) * a + A(0, 0, np.sin(q) * b_ + dz * np.interp(q, [-.7, 1.4, 2.9], [1, .75, .6])) for q in fan]
    p = sheet(F, [arc(.16, .25, .24), arc(.38, .34, .33), arc(.62, .41, .39, -.03), arc(.88, .44, .40, -.12), arc(1.10, .42, .36, -.50), arc(1.17, .42, .34, -1.05), arc(1.17, .40, .32, -1.7)], [(V_((0, .10), (.4, .05), (1, .08)), .06, .075), (V_((0, .22), (.35, .20), (.7, .16), (1, .22)), .085, .085), (V_((.08, .38), (.35, .36), (.6, .30)), .07, .07), (V_((0, .46), (.35, .50), (.7, .42), (1, .40)), .095, .09), (V_((0, .64), (.3, .66), (.6, .62), (1, .60)), .08, .08), (V_((.12, .78), (.4, .80), (.8, .74), (1, .78)), .085, .085), (V_((.35, .56), (.5, .50), (.62, .62)), .05, .055)], th=.036, n=20, flip=-1)
    T(p[::8, -1], .045, k=.02); T(p[0, ::6], .05, k=.02)
    cloak(F); return F

def cloak(F):
    """The heavy cloak behind him, from the left elbow round his back and down over the west rear edge of the block."""
    sheet(F, [[(-.60, .16, 4.95), (-.28, .30, 5.05), (.25, .32, 5.15), (.75, .20, 5.25), (1.12, -.15, 5.25)], [(-.82, .52, 4.1), (-.55, .86, 4.15), (.15, 1.0, 4.25), (.85, .78, 4.35), (1.26, .10, 4.4)], [(-1.02, .60, 3.3), (-.88, 1.18, 3.2), (-.1, 1.36, 3.2), (.6, 1.2, 3.3), (1.0, .8, 3.3)],
        [(-1.10, .36, 2.2), (-1.12, 1.0, 2.2), (-.6, 1.55, 2.2), (0, 1.55, 2.3), (.4, 1.3, 2.3)], [(-1.22, .30, 1.2), (-1.32, .98, 1.2), (-.95, 1.60, 1.2), (-.3, 1.70, 1.2), (.1, 1.5, 1.2)], [(-1.27, .14, .36), (-1.34, .75, .36), (-1.24, 1.50, .30), (-.5, 1.80, .25), (0, 1.6, .25)], [(-1.20, .10, .02), (-1.25, .56, .02), (-1.22, 1.25, .0), (-.9, 1.95, .05), (-.1, 1.8, .05)]],
        [(((.20, .10), (.40, .03), (.60, .09), (.78, .02)), .16, .12), (((.06, .12), (.32, .20), (.52, .135), (.72, .21), (1, .17)), .17, -.14), (((.30, .345), (.50, .27), (.72, .31), (1, .24)), .17, .14), (((0, .46), (.4, .42), (.7, .48), (1, .40)), .16, .13), (((0, .62), (.3, .60), (.6, .56), (1, .56)), .14, .13), (((0, .80), (.3, .75), (.6, .72), (1, .7)), .12, .13), (((.22, .02), (.45, .16), (.68, .30), (.90, .40)), .12, .12), (((.74, .03), (.84, .12), (.88, .26)), .14, .10)], th=.042, n=26)
    sheet(F, [[(-1.05, 1.45, .75), (-1.22, .98, 1.02), (-1.27, .52, 1.00), (-1.26, .10, .55), (-1.20, -.30, .08)], [(-1.42, 1.35, .18), (-1.60, .95, .36), (-1.66, .50, .36), (-1.54, .10, .14), (-1.36, -.34, .0)], [(-1.47, 1.20, -.10), (-1.55, .92, -.34), (-1.57, .55, -.76), (-1.50, .22, -.42), (-1.38, -.26, -.10)]],
        [(((.12, 0), (.30, .30), (.38, .62), (.55, 1)), .14, .10), (((.38, 0), (.60, .22), (.72, .50), (.66, .86)), .14, .10), (((.62, .02), (.84, .24), (1, .50)), .14, .085), (((.02, .46), (.18, .62), (.28, .92)), .13, .08)], th=.040, n=30)

def block(c, r, turn=0., edge=.03):
    """Squared stone, turned about the upright."""
    c, r = A(*c), A(*r); co_, si = np.cos(turn), np.sin(turn)
    def fn(X, Y, Z): x, y, z = X - c[0], Y - c[1], Z - c[2]; q = [np.abs(x * co_ + y * si) - r[0] + edge, np.abs(y * co_ - x * si) - r[1] + edge, np.abs(z) - r[2] + edge]; return (np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - edge).astype('f4')
    e = np.hypot(r[0], r[1]) * A(1, 1, 0) + A(0, 0, r[2]); return c - e, c + e, fn

def rock(F):
    """Low bronze ground with the tools of the builders of Lisbon."""
    T, E = tools(F); g = np.random.default_rng(6); w = [(unit(g.normal(size=3)) * f, g.uniform(0, 6.3), .10 / f) for f in np.geomspace(5, 30, 14)]; rough = lambda X, Y, Z, U: sum(a * np.sin(X * k[0] + Y * k[1] + Z * k[2] + p) for k, p, a in w) * .7
    def slab(X, Y, Z):      # a low mound with an even edge that lies on the stone; its closed underside is let 6 cm into it
        n = rough(X, Y, 0 * Z, None); m = np.minimum(1.27 - np.abs(X), 2.17 - np.abs(Y)); top = .05 + .21 * np.clip(1.12 - np.abs(X + .05) / 1.15, 0, 1) * smooth(.0, .22, m) + .4 * n * smooth(.05, .30, m); return np.maximum(np.maximum(-m, Z - top), -Z - .06).astype('f4')
    F.add(((-1.3, -2.2, -.07), (1.3, 2.2, .35), slab), .01); F.add(tube([(-.95, -.35, .22), (-.35, -.5, .26), (.25, -.55, .26)], [.26, .30, .24], [.14, .17, .15], (0, 0, 1), info=True), .03, disp=rough)
    F.add(block((.83, -.88, .34), (.43, .40, .39), .08), .02, disp=lambda *q: .6 * rough(*q)); F.add(block((1.08, .45, .08), (.17, .60, .14), -.04, .06), .02, disp=lambda *q: .6 * rough(*q)); F.add(cone((1.28, -1.12, .62), (1.36, -.70, .62), .15, .15), .02)
    for z in (1.02, 1.17): T([A(1.16 + .36 * np.cos(q), -.95 + .28 * np.sin(q), z) for q in np.linspace(0, 6.28, 13)], .075, k=.01)      # coil
    T([(.42, -1.25, .30), (.56, -1.28, .75), (.72, -1.22, 1.22)], [.10, .085, .12], k=.02); T([(.60, -1.2, 1.22), (.86, -1.22, 1.16)], [.09, .06], k=.02); T([(-.45, -.9, .30), (.35, -.55, .42)], .06, k=.02)
    return F

def marques(h=.03): F = man(h); F.merge(lion(h), .02); return rock(F)
head = lambda h=.012: man(h, ((-1.05, -.95, 6.25), (.55, .75, 8.2)))
