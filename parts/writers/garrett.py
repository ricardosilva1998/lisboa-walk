# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Almeida Garrett, marble, Avenida da Liberdade: garrett(h) -> Field, h = cell in metres. Frame and cameras: model.py; read by eye from photo 255 (front only: sides and back are invented). The face is invented: only age, hair and beard.
The cloak is one height field round the figure's axis, R(angle, z), cut by outlines (x, z) seen from the front; angle 0 = front, +90 = his left (photo right).
Small fields for looking: garrett_head(h), garrett_hands(h), garrett_shoes(h)."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; sys.dont_write_bytecode = True; [sys.path.append(str(P_ / k)) for k in ('king_jose', 'pombal', 'eca') if str(P_ / k) not in sys.path]
import model      # first: other folders on the path have a model.py too
from group import *      # posed bodies, march, cloth, garb, headframe, locks, visage, fingers, done ...
from herculano import eyeset
TOP = model.TOP; Y = A(0, 1, 0); S = 1.235; BOX = ((-.645, -.49, 1.06), (.525, .445, 3.21))      # close round him: small cells need the memory

# ---- the cloak
ANG = np.arange(-180, 180, 30)
ROWS = A((2.84, .10, .11, .12, .13, .12, .11, .10, .11, .13, .15, .13, .11),
         (2.76, .16, .17, .20, .27, .21, .17, .16, .18, .22, .27, .21, .17),
         (2.68, .19, .20, .25, .325, .27, .21, .19, .21, .27, .335, .27, .21),
         (2.55, .21, .23, .29, .355, .31, .25, .23, .27, .35, .40, .31, .24),
         (2.40, .22, .25, .33, .405, .36, .29, .28, .34, .41, .450, .35, .26),
         (2.25, .22, .26, .35, .435, .39, .32, .31, .36, .42, .450, .36, .27),
         (2.05, .24, .28, .37, .46, .41, .345, .33, .36, .41, .43, .36, .28),
         (1.80, .28, .32, .41, .49, .44, .375, .36, .375, .40, .405, .36, .31),
         (1.50, .33, .36, .46, .54, .47, .39, .37, .375, .385, .385, .36, .34),
         (1.25, .37, .40, .50, .59, .48, .39, .37, .37, .38, .37, .36, .37),
         (1.06, .36, .38, .44, .465, .42, .38, .36, .36, .37, .36, .35, .37))
BACK = [((-172, 2.6), (-168, 2.0), (-175, 1.1), .055, .06), ((-140, 2.5), (-146, 1.9), (-138, 1.1), .065, .07), ((-112, 2.3), (-116, 1.8), (-110, 1.1), .055, .06), ((-92, 2.0), (-88, 1.6), (-90, 1.2), .025, .05), ((165, 2.5), (158, 1.9), (163, 1.1), .065, -.07), ((132, 2.4), (138, 1.8), (130, 1.1), .055, .06), ((104, 2.3), (112, 1.7), (106, 1.1), .030, -.05)]
def poly(P, X_, Z_):
    """Distance to a closed outline (x, z) seen from the front, minus = inside."""
    P = np.asarray(P, float); d = np.full(np.broadcast_shapes(X_.shape, Z_.shape), 9., f4); s = np.zeros(d.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; x, z = X_ - f4(a[0]), Z_ - f4(a[1]); t = np.clip((x * f4(e[0]) + z * f4(e[1])) / f4(e @ e + 1e-12), 0, 1); d = np.minimum(d, np.hypot(x - t * f4(e[0]), z - t * f4(e[1])))
        if a[1] != b[1]: s ^= ((a[1] > Z_) != (b[1] > Z_)) & (X_ < (b[0] - a[0]) * (Z_ - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(s, -d, d).astype(f4)
def fold(x, z, pts, H, w):
    """A carved fold along pts (x, z): a crest, soft on one side, steep with a hollow on the other (minus w = other side); it is born and dies at nothing."""
    p = spline(np.asarray(pts, float), 8) if len(pts) > 2 else np.linspace(*np.asarray(pts, float), 9); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; sh = np.broadcast_shapes(x.shape, z.shape); best = np.full(sh, 9., f4); q = np.zeros(sh, f4); e = np.zeros(sh, f4)
    for i, (a, b) in enumerate(zip(p, p[1:])): d = b - a; ox, oz = x - f4(a[0]), z - f4(a[1]); t = np.clip((ox * f4(d[0]) + oz * f4(d[1])) / f4(d @ d), 0, 1); ox, oz = ox - t * f4(d[0]), oz - t * f4(d[1]); r = np.hypot(ox, oz); m = r < best; best[m] = r[m]; q[m] = (r * np.sign(d[1] * ox - d[0] * oz))[m]; e[m] = (l[i] + t * f4(l[i + 1] - l[i]))[m] / l[-1]
    q = q / w; q = q * (1.175 + .425 * np.tanh(2.5 * q)); return (H * smooth(0, .3, e) * smooth(0, .25, 1 - e) * (np.exp(-q * q) - .55 * np.exp(-((q - 1.7) / .7) ** 2))).astype(f4)
class Cloak:
    def __init__(s, F):
        s.F = F; s.X, s.Y, s.Z = (g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(F.ax)); a = np.degrees(np.arctan2(s.X, -s.Y)) + 0 * s.Z; r = np.hypot(s.X, s.Y)
        za = np.linspace(1.0, 2.9, 191); aa = np.linspace(-180, 180, 361); q = ROWS[::-1]; t = np.stack([np.interp(za, *spline(np.c_[q[:, 0], q[:, j]], 8).T) for j in range(1, 13)], 1); g = np.concatenate([t[:, -2:], t, t[:, :3]], 1); T = spline(g.T, 30)[60:60 + 361].T      # za by whole degrees
        x, z = (np.radians(aa) * .40)[None], za[:, None]
        for *p, H, w in BACK: T = T + sum(fold(x + o, z, np.asarray(p) * A(np.pi / 180 * .40, 1), H, w) for o in (0, .8 * np.pi, -.8 * np.pi))
        i, j = np.clip((s.Z - 1.0) / .01, 0, 189.99), np.clip(a + 180, 0, 359.99); i0, j0 = i.astype(int) + 0 * j.astype(int), j.astype(int); u, v = i - i0, j - j0; s.R = ((T[i0, j0] * (1 - v) + T[i0, j0 + 1] * v) * (1 - u) + (T[i0 + 1, j0] * (1 - v) + T[i0 + 1, j0 + 1] * v) * u).astype(f4); s.r = r
    def dist(s, off):
        """Signed distance to the cloth's face, off metres outside R."""
        d = s.r - s.R - off; n = np.sqrt(sum(g * g for g in np.gradient(d, s.F.h))); d = (d / np.maximum(n, .8)).astype(f4); m = d.shape[2] // 2; return np.concatenate([blur(d[..., :m + 4], 1)[..., :m], blur(d[..., m - 4:], 1)[..., 4:]], 2)      # in two halves, for the memory; evened: sharp furrows would run in beads from cell to cell
    def lay(s, off, cut, th, k=.006):
        """One layer of cloth: its face off metres outside R (number or field), kept where cut < 0, th thick (None = solid to the axis)."""
        d = s.dist(off); q = d if th is None else np.maximum(d, -d - f4(th)); e = np.maximum(f4(.016) - np.abs(q - cut), 0); q = np.maximum(q, cut) + e * e / f4(.064); e = np.maximum(f4(k) - np.abs(s.F.d - q), 0); s.F.d = (np.minimum(s.F.d, q) - e * e / f4(4 * k)).astype(f4)
WRAP = [(-.202, 1.646), (-.205, 1.99), (-.200, 2.20), (-.165, 2.31), (-.10, 2.39), (-.025, 2.435), (.045, 2.425), (.115, 2.48), (.138, 2.55), (.120, 2.66), (.130, 2.77), (.20, 2.90), (.70, 2.90), (.70, 1.05), (.53, 1.10), (.445, 1.205), (.355, 1.33), (.268, 1.405), (.18, 1.46), (.099, 1.505), (.02, 1.57), (-.064, 1.602), (-.15, 1.612)]
SHOULDER = [(-.70, 2.9), (-.20, 2.90), (-.20, 2.69), (-.10, 2.60), (.0, 2.52), (.08, 2.40), (.0, 2.20), (-.16, 2.20), (-.245, 2.14), (-.285, 2.055), (-.315, 2.035), (-.38, 2.07), (-.45, 2.11), (-.70, 2.13)]
FALL_A = [(-.80, 1.80), (-.488, 1.79), (-.40, 1.63), (-.30, 1.53), (-.240, 1.457), (-.222, 1.60), (-.215, 2.30), (-.80, 2.30)]
FALL_B = [(-.232, 1.458), (-.30, 1.43), (-.40, 1.442), (-.465, 1.425), (-.480, 1.39), (-.42, 1.32), (-.345, 1.27), (-.328, 1.245), (-.36, 1.215), (-.45, 1.235), (-.60, 1.215), (-.80, 1.20), (-.80, 1.95), (-.225, 1.95)]
BASE = [(-.80, 1.0), (-.225, 1.0), (-.212, 1.18), (-.226, 1.36), (-.205, 1.60), (-.205, 1.9), (-.225, 2.2), (-.80, 2.2)]
# folds in the photo's plane (x, z): points, height, half width; a negative height is a furrow
F_WRAP = [([(.035, 2.365), (.07, 2.31), (.125, 2.245), (.22, 2.12)], -.060, .060), ([(-.05, 2.42), (-.02, 2.33), (.06, 2.22), (.13, 2.10)], .018, -.05), ([(.12, 2.44), (.20, 2.355), (.31, 2.325), (.52, 2.42)], .034, .070), ([(.05, 2.40), (.10, 2.31), (.135, 2.245)], .020, .03), ([(-.07, 2.245), (.0, 2.262), (.09, 2.235)], .009, .018), ([(-.05, 2.12), (.02, 2.065), (.11, 2.02)], .013, .020), ([(-.02, 2.09), (.05, 2.03)], .008, .016),
          ([(.22, 1.95), (.262, 1.72), (.272, 1.42)], .018, .055), ([(.325, 1.72), (.338, 1.56), (.350, 1.32)], .016, -.028), ([(.10, 1.98), (.14, 1.75), (.15, 1.52)], .012, .08), ([(.24, 2.60), (.29, 2.54), (.33, 2.47)], .016, .022), ([(.27, 2.67), (.33, 2.60), (.37, 2.52)], .014, .020)]
F_SHOULDER = [([(-.23, 2.66), (-.245, 2.54), (-.20, 2.44), (-.13, 2.38)], .016, .035), ([(-.40, 2.34), (-.34, 2.27), (-.27, 2.20)], .018, .025), ([(-.42, 2.27), (-.38, 2.19), (-.33, 2.10)], .015, .025), ([(-.31, 2.42), (-.25, 2.35), (-.17, 2.33)], .014, .025)]
F_BASE = [([(-.29, 1.42), (-.30, 1.28), (-.27, 1.14)], .016, .035), ([(-.44, 1.24), (-.40, 1.18), (-.41, 1.12)], .014, .03)]
F_FALL = [([(-.40, 2.02), (-.36, 1.86), (-.32, 1.62)], .020, -.045), ([(-.27, 2.0), (-.275, 1.75), (-.27, 1.52)], .012, .04), ([(-.50, 1.70), (-.47, 1.52), (-.53, 1.28)], .020, .05), ([(-.36, 1.52), (-.42, 1.40), (-.50, 1.27)], .014, .04)]
# the great collar: inner edge, crest, outer edge, from the breast on his left round the neck to the breast on his right
COLLAR = [((.02, -.305, 2.43), (.05, -.335, 2.415), (.08, -.335, 2.37)), ((.085, -.285, 2.465), (.13, -.325, 2.455), (.17, -.325, 2.39)), ((.145, -.25, 2.54), (.200, -.290, 2.545), (.26, -.27, 2.47)), ((.125, -.19, 2.66), (.185, -.240, 2.685), (.27, -.205, 2.60)), ((.125, -.125, 2.765), (.165, -.155, 2.795), (.275, -.125, 2.675)), ((.165, -.055, 2.835), (.190, -.055, 2.865), (.285, -.035, 2.725)),
          ((.13, .10, 2.80), (.17, .14, 2.795), (.26, .20, 2.65)), ((.0, .16, 2.82), (.0, .20, 2.81), (.0, .285, 2.62)), ((-.13, .10, 2.81), (-.17, .15, 2.80), (-.26, .20, 2.65)), ((-.20, .0, 2.775), (-.27, .02, 2.768), (-.345, .03, 2.64)), ((-.17, -.09, 2.715), (-.220, -.115, 2.72), (-.265, -.15, 2.66)), ((-.09, -.17, 2.62), (-.115, -.21, 2.615), (-.145, -.235, 2.565)), ((.0, -.225, 2.53), (-.01, -.255, 2.515), (-.02, -.265, 2.485))]
def cloak(F):
    C = Cloak(F); X_, Y_, Z_ = C.X, C.Y, C.Z; f = lambda L: sum(fold(X_, Z_, *a) for a in L); w = smooth(.06, -.10, Y_)      # relief drawn from the front fades at the sides
    ground = f4(TOP - .02) - Z_; back = np.maximum(-Y_ + f4(.10) + f4(.02) * np.sin(23 * X_) - f4(.13) * np.exp(-((X_ - .06) / .075) ** 2) * smooth(1.75, 1.45, Z_), ground); front = lambda P, y=.12: np.where(Y_ < f4(y), poly(P, X_, Z_), f4(9)); top = Z_ - f4(2.80); Xr = X_ + np.maximum(Y_ + f4(.15), 0) * f4(.5); wrap = lambda y, o=0.: np.where(Y_ < f4(y), poly(WRAP, Xr, Z_) + f4(o), f4(9))      # Xr: the hem runs on round his side
    C.lay(0, np.maximum(back, top), None)      # solid behind the legs, down to the plinth
    fa = f(F_FALL); C.lay((-.075 + f(F_BASE)) * w, np.maximum(front(BASE, .15), ground), .06); C.lay((-.015 + fa) * w, front(FALL_B, .15), .045); C.lay((.022 + fa) * w, front(FALL_A), .05)
    C.lay((.055 * smooth(2.42, 2.12, Z_) + f(F_SHOULDER)) * w, np.maximum(front(SHOULDER, .15), top), .07); C.lay(0, np.maximum(front(SHOULDER), np.maximum(top, f4(2.33) - Z_)), None)
    up = f4(.025) * w + f(F_WRAP) * w; C.lay(up, np.maximum(np.maximum(wrap(.15), ground), top), .07)
    C.lay(up - .01, np.maximum(np.maximum(wrap(.12, .03), f4(1.72) - Z_), top), None)      # solid where nobody can look in
    F.add(ell((.02, -.19, 2.47), (.08, .06, .08)), .02); cloth(F, np.array(COLLAR).transpose(1, 0, 2), .019, lines=[], k=.02, n=6, hem=0, edge=0, flip=1); F.add(tube([(.215, -.16, 2.775), (.235, -.265, 2.665), (.255, -.325, 2.56), (.31, -.33, 2.48)], [.008, .020, .020, .008]), .04, sub=True)      # hollow behind its front edge

# ---- the man
def pose(F):
    def edit(b): b.long.update(upperR=1.12, upper2R=1.12, neck=1.12)
    M, b, W = person('male', S, (-.015, .03, 2.140), sq((-.05, -1, 0), (.0, 0, 1)), sq((0, -1, 0), (-.06, .02, 1)), sq((.05, -1, 0), (-.06, .03, 1)), sq((.30, -1, .05), (.0, -.06, 1)), sq((.62, -.77, .26), (-.05, .17, 1)),
        {-1: dict(wrist=(-.235, -.27, 2.235), pole=(-.5, .7, -1), hand=(.22, -1, -.28), palm=(1, .1, -.15), curl=((1.0, 1.2, .7), (1.15, 1.25, .7), (1.25, 1.25, .7), (1.3, 1.3, .7)), thumb=(.7, .4), girdle=.2),
         1: dict(wrist=(.075, -.255, 2.475), pole=(1, .3, -.6), hand=(.02, -.12, 1), palm=(-.85, .55, .0), curl=((1.0, .7, .3), (1.3, .6, .3), (1.45, .6, .3), (1.6, .6, .3)), thumb=(.4, .3), girdle=.2)},
        {-1: (A(-.085, -.13, 1.200), A(-.05, -1, .05), A(-.10, -1, -.10)), 1: (A(.205, .02, 1.200), A(.35, -1, 0), A(.62, -.80, -.10))},
        dict(nose=.85, big=.98, bridge=.05, jaww=.96, cheekw=.97, socket=.003, brow=.003, bone=.002, fold=.001), (('hand', 1.18), ('neck', .95)), 1.90 / 2.11, edit)
    for v, f in M: F.solid(v, f, .005)
    F.d[:, :, F.ax[2] < 1.30] = 1      # shoes instead of bare feet
    return b, W, lambda n: W(b.head_of(n))
def legs(F, b, W, J):
    """Narrow trousers with a crease in front, fine pointed shoes."""
    T = lambda p, w, t=None, n=None, k=.015, m=6, **kw: F.add(tube(p, w, t, n, m), k, **kw)
    for d in 'RL':
        hp, kn, an = J('thigh' + d), J('shin' + d), J('foot' + d); R = b.rot_of('foot' + d); f = unit((R @ -Y) * A(1, 1, 0)); g = A(an[0], an[1], TOP)
        T([hp, kn, kn + (an - kn) * .4, kn + (an - kn) * .8, an - Z * .02], [.125, .100, .090, .076, .078], [.125, .100, .092, .080, .084], f, .02); T([hp + f * .10, kn + f * .084, kn + (an - kn) * .5 + f * .074, an + f * .070 + Z * .03], [.014, .012, .010, .010], k=.012)
        T([g - f * .085 + Z * .05, g + f * .05 + Z * .05, g + f * .14 + Z * .038, g + f * .235 + Z * .026], [.050, .056, .054, .026], [.050, .062, .040, .024], Z, .012); T([g - f * .10 + Z * .010, g + f * .04 + Z * .010, g + f * .15 + Z * .010, g + f * .238 + Z * .010], [.050, .050, .058, .028], .013, Z, .004)      # shoe and sole
        for q, o in ((.80, .012), (.89, -.010)): c = kn + (an - kn) * q; t = np.linspace(-1.5, 1.5, 9); e = np.cross(Z, f); T(c + np.outer(np.cos(t), f) * .074 + np.outer(np.sin(t), e) * .070 + np.outer(o * np.sin(2 * t), Z), [.003, .008, .011, .012, .012, .012, .011, .008, .003], k=.012)      # the trouser rests on the shoe
def coat(F, J):
    """Frock coat, its soft collar, pleated shirt; standing collar and bow tie."""
    column(F, [(2.84, -.01, .03, .085, .085), (2.78, -.01, .02, .15, .12), (2.70, -.01, .01, .215, .155), (2.55, .0, -.01, .225, .185), (2.35, .02, .0, .21, .18), (2.1, .02, .02, .22, .18), (1.8, .02, .03, .22, .18)], [], .02, 2.3)
    T = lambda p, w, t=None, n=None, k=.004, m=5, **kw: F.add(tube(p, w, t, n, m), k, **kw); on = lambda x, z, o=.0: march(F, [(x, -.50, z)], Y, o)[0]
    for i, x in enumerate((-.022, .000, .022, .044, .066)): T([on(x, 2.755), on(x + .004, 2.66), on(x + .008, 2.56)], [.010, .012, .009], .012, -Y, .003)      # pleats of the shirt
    for d, L in ((-1, [((.01, .125, 2.855), (.01, .165, 2.79)), ((-.06, .10, 2.855), (-.09, .14, 2.79)), ((-.105, .03, 2.86), (-.165, .04, 2.785)), ((-.105, -.055, 2.825), (-.160, -.075, 2.745)), ((-.065, -.130, 2.74), (-.115, -.165, 2.655)), ((-.022, -.175, 2.65), (-.060, -.205, 2.575)), ((.015, -.200, 2.57), (-.010, -.220, 2.515))]), (1, [((-.01, .125, 2.855), (-.01, .165, 2.79)), ((.05, .10, 2.855), (.08, .14, 2.79)), ((.095, .03, 2.85), (.14, .03, 2.79)), ((.100, -.06, 2.81), (.145, -.075, 2.74)), ((.090, -.135, 2.72), (.130, -.165, 2.65)), ((.085, -.18, 2.60), (.12, -.20, 2.55))])): cloth(F, np.array(L).transpose(1, 0, 2), .016, lines=[], k=.012, n=6, hem=.004, edge=0, flip=1)
    nk, hd = J('neck'), J('head'); c = A(.0, -.02, 2.815); q = np.linspace(.30, 2 * np.pi - .30, 23); ring = lambda z, r: np.stack([c[0] + np.sin(q) * r, c[1] + .015 - np.cos(q) * r * 1.02, z + .012 * np.cos(q) ** 2 - .004 * np.sin(q)], 1); cloth(F, [ring(2.755, .098), ring(2.80, .096), ring(2.838, .104)], .014, lines=[], n=3, hem=.004, k=.004)
    c = A(.004, -.172, 2.762); u = unit(A(.95, .12, .26)); v = unit(A(-.25, -.1, .95)); F.add(ell(c + A(0, .03, 0), (.05, .035, .022)), .02); F.add(ell((.005, -.075, 2.735), (.075, .070, .06)), .02)      # bow, rising to photo right
    for d in (1, -1):
        T([c + u * d * .006, c + u * d * .030 - Y * .006, c + u * d * .056 - Y * .002, c + u * d * .078 + Y * .008], [.012, .021, .030, .033], [.012, .016, .013, .010], A(0, -1, .1), .003)
    F.add(ell(c - Y * .012, (.017, .016, .023)), .003)
def hands(F, b, W, J):
    """Rounder fingers; the gloves in his right fist, their fingers to photo left, the cuff with its button to photo right; both sleeves."""
    for t in 'RL':
        fingers(F, b, W, t); K = [[W(b.to(n + t, b.bones[n + t][0])) for n in (f + '1', f + '2', f + '3')] for f in ('index', 'middle', 'ring', 'little')]; pn = b.G['hand' + t] @ A(1 if t == 'R' else -1, 0, 0); hd = unit(K[1][0] - J('hand' + t))
        for p, q in zip(K, K[1:]): m = [(i + j) / 2 for i, j in zip(p, q)]; F.add(tube([m[0] - pn * .016, m[1] - pn * .008 + hd * .015, m[2] + hd * .015], [.004, .0075, .006], None, None, 4), .003, sub=True)      # shadow between the fingers
    T = lambda p, w, t=None, n=None, k=.004, m=5, **kw: F.add(tube(p, w, t, n, m), k, **kw)
    T([(-.06, -.235, 2.560), (-.01, -.250, 2.548), (.025, -.252, 2.535), (.045, -.235, 2.50)], [.026, .027, .024, .016], k=.012)      # the cloak's edge in his left hand
    w, m, i, l = J('handR'), J('middle1R'), J('index2R'), J('little2R'); c = (i + l) / 2 + A(.035, .0, .0); c = (J('index3R') + J('middle3R')) / 2
    T([c + A(.02, .0, -.01), i + A(-.015, -.012, .030), i + A(-.075, -.005, .052), i + A(-.125, .0, .062)], [.018, .018, .018, .010], .011, A(0, -.5, 1), .004); T([c + A(.02, .02, 0), i + A(-.02, -.002, .012), i + A(-.080, .006, .028)], [.016, .018, .010], .011, A(0, -.3, 1), .004)
    T([c, c + A(.05, -.006, -.012), c + A(.095, -.004, -.004), c + A(.135, .002, .012)], [.024, .034, .044, .050], [.018, .018, .017, .015], A(0, -1, .1), .006); F.add(ell(c + A(.088, -.022, -.030), (.012, .010, .012)), .002)
    e = J('foreR'); T([e, e + (w - e) * .55, e + (w - e) * .93], [.100, .085, .070], [.100, .080, .062], k=.02); e, w = J('foreL'), J('handL'); T([e, e + (w - e) * .85], [.09, .062], k=.02)
# ---- the head, measured in the head at rest from the middle of the eyes: x to its left, y back, z up
def head(F, b, W):
    """About 50: straight nose, thick wavy hair combed back and forward at the temples, moustache, short full beard along the jaw."""
    visage(F, b, W, .35); s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; R = b.rot_of('head'); H = lambda *p: W(b.to('head', A(*p) + b.eye)); E = lambda c, r, k, **kw: F.add(ell(H(*c), A(*r) * s, R), k * s, **kw); [E((d * .0325, -.0240, .0), (.0235, .0170, .0190), .006, sub=True) for d in (1, -1)]; eyeset(E, lambda q, w, k, **kw: F.add(tube([H(*p) for p in q], np.asarray(w) * s, None, None, 5), k * s, **kw)); E((0, -.017, -.0785), (.026, .0175, .011), .008); [E((d * .072, .082, -.012), (.016, .032, .042), .014) for d in (1, -1)]; [E((d * .063, .056, -.046), (.014, .024, .030), .014) for d in (1, -1)]      # the lips closed under the moustache, the ears under the hair
    F.add(ell(H(0, .092, .034), A(.074, .095, .082) * s, R), .02); F.add(ell(H(0, .118, -.045), A(.060, .054, .080) * s, R), .02); F.add(ell(H(0, .100, -.105), A(.052, .050, .060) * s, R), .02)
    D, i, (x, y, z), s_ = headframe(F, b, W); ax = np.abs(x)
    line = np.interp(z, [-.060, -.035, -.010, .008, .020, .034, .046, .062, .080, .100], [.060, .060, .050, .036, .030, .040, .036, .022, .010, .000]); low = np.interp(y, [.05, .075, .10, .13, .17], [-.040, -.050, -.085, -.120, -.130]); on = smooth(-.002, .008, y - line) * smooth(-.004, .012, z - low)
    a = np.arctan2(x, z + .015); t = np.abs(a); q = a + np.sign(a) * (.10 * np.sin(42 * y + 2.2 * t) + 5.0 * np.maximum(.075 - y, 0) * smooth(.9, 1.5, t)) + .05 * np.sin(75 * y + 4 * a); v = np.maximum(locks(q, 21, -2.6, 2.6, 3, 3., .13), .9 * locks(q + .12 * np.sin(33 * y + 1), 15, -2.7, 2.7, 6, 3., .12)); wave = .5 + .5 * np.sin(58 * y - 2.5 * t + 1.2 * np.sin(3 * a))
    hair_ = on * (.003 + .011 * v + .005 * v * wave + .005 * np.exp(-((y - line - .024) / .018) ** 2) * (z > .03) + .004 * smooth(.6, 1.4, t))
    g = np.arctan2(x, -(y - .050)); up = np.interp(ax, [0, .012, .022, .030, .042, .055, .070, .085], [-.0865, -.0865, -.0855, -.0825, -.0770, -.0690, -.0520, -.0150]); be = smooth(.008, -.012, z - up) * smooth(.085, .070, y) * smooth(-.010, .004, z - np.interp(y, [-.01, .02, .045, .08], [-.140, -.124, -.102, -.076])); n = locks(g + 3.0 * (z + .08) * np.sign(g) + .06 * np.sin(120 * z + 2 * g), 19, -2.2, 2.2, 8, 2.6, .16)
    beard = be * (.0085 + .007 * n * smooth(.004, -.022, z - up) + .003 * np.exp(-(ax / .03) ** 2)); D[i] -= (np.maximum(hair_, beard) * s_).astype(f4)
    for d in (1, -1): F.add(tube([H(d * x, y, z) for x, y, z in ((-.002, -.0335, -.0635), (.012, -.0335, -.0665), (.026, -.0265, -.0715), (.037, -.0145, -.0780), (.044, -.0030, -.0850))], A(.0075, .0095, .0095, .0080, .0060) * s, None, None, 5), .004 * s)      # moustache, one full mass down into the beard
def garrett(h=.03, box=BOX):
    F = Field(*box, h); b, W, J = pose(F); low, high = box[0][2], box[1][2]
    if low < 1.7: legs(F, b, W, J)
    if high > 2.9: head(F, b, W)      # before the clothes: its relief must not touch the collars
    coat(F, J); hands(F, b, W, J); cloak(F); return done(F) if box is BOX else F      # a cut-out holds loose pieces of the whole
def garrett_head(h=.012): return garrett(h, ((-.42, -.46, 2.40), (.42, .34, 3.28)))
def garrett_hands(h=.012): return garrett(h, ((-.56, -.54, 1.95), (.30, .10, 2.75)))
def garrett_shoes(h=.012): return garrett(h, ((-.40, -.54, 1.04), (.50, .20, 1.72)))
if __name__ == '__main__':
    v = garrett(.03).mesh()[0]; print(v.min(0).round(3), v.max(0).round(3)); assert v[:, 2].min() < TOP and 3.12 < v[:, 2].max() < 3.22 and np.abs(v[:, :2]).max() < .62      # stands on the pedestal, right height, in its place
