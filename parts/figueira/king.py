# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""King João I on his horse in Praça da Figueira: a stand-in with the right outline; the statues session makes the real one.
python3 tools/slot.py blender -b --factory-startup -P parts/figueira/king.py [-- shape finish look | -- shot 52 --out <x.png> --blend king[,ground]]
shape: the bronze from its fine form to a light mesh with baked shade (cache/king.npz, about 2 minutes); finish: pedestal, pictures, king.blend, king.glb, king_far.glb. look: test pictures in cache/king. Without a word: shape finish.
Reuses parts/king_jose (horse, people, cloth, baking). Measures: photos 52, 53, 89, 20 and 287 solved together, 2 cm off; metres from the middle of the pedestal, -y = south = forwards, +x = his left, z true."""
import os, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True; sys.path.insert(0, str(ROOT / 'parts/king_jose'))
from horse import *
from people import person
from cloth import cloth, feather, smooth
AT = (109.519, -60.371); R, C = 1.585, 2.0      # middle; pedestal wall: radius of the round ends, half the straight side
FLOOR = 6.80      # top of the bronze plate under the hoofs
# cameras of photos 52, 53, 89: x, y, z, heading clockwise from north, pitch, roll, 35 mm focal length, vertical shift in pixels, size
CAMS = {'52': (116.13, -73.36, 1.78, 328.44, -1.08, .54, 30.58, 1015.2, 1920, 2880), '53': (97.21, -73.73, 1.49, 42.26, 16.42, .73, 51.94, 103.4, 1920, 2336), '89': (84.14, -74.94, 1.74, 85.73, 9.11, -.46, 26.07, 21.3, 1920, 909)}
X = A(1, 0, 0); c = -.05      # the horse stands 5 cm west of the middle

# ---- flat pieces that follow what lies under them: straps, plates, small shields
def outline(P, u, z):
    """Distance to a closed outline, negative inside."""
    P = np.asarray(P, float); d = np.full(np.broadcast_shapes(np.shape(u), np.shape(z)), 9., 'f4'); inside = np.zeros(d.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; t = np.clip(((u - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e + 1e-12), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - t * e[0], z - a[1] - t * e[1]))
        if a[1] != b[1]: inside ^= ((a[1] > z) != (b[1] > z)) & (u < a[0] + (z - a[1]) * e[0] / e[1])
    return np.where(inside, -d, d)
def raised(F, lo, hi, place, pieces, k=.006):
    """Pieces lying on the shape as it is now: (outline, height, width of the rim, height of the rim); place(points) -> metres along and up."""
    sl, G_ = F.box(lo, hi, 0); d = F.d[sl]; m = np.abs(d) < .08; q = np.column_stack([np.broadcast_to(g, d.shape)[m] for g in G_]); d0 = d[m]; new = d0.copy(); u, v = place(q)
    for P, t, rim, tr in pieces:
        a = outline(P, u, v); e = np.maximum(a, d0 - t)
        if rim: e = np.minimum(e, np.maximum(np.abs(a + rim / 2) - rim / 2, d0 - tr))
        h = np.maximum(k - np.abs(new - e), 0) / k; new = np.minimum(new, e) - h * h * k / 4
    d[m] = new
def along(line):
    """place for raised(): metres along a line round the body (0 in its middle), metres above it."""
    L_ = spline(A(*line), 12); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L_[:, :2], axis=0), axis=1))]; s_ -= s_[-1] / 2; a, e = L_[:-1], np.diff(L_, axis=0)
    def place(q):
        best = np.full(len(q), 9.); u, v = np.zeros(len(q)), np.zeros(len(q))
        for i in range(len(a)): w = q - a[i]; t = np.clip((w[:, :2] @ e[i, :2]) / (e[i, :2] @ e[i, :2]), 0, 1); d = np.hypot(*(w[:, :2] - t[:, None] * e[i, :2]).T); m = d < best; best[m] = d[m]; u[m] = (s_[i] + t * (s_[i + 1] - s_[i]))[m]; v[m] = (w[:, 2] - t * e[i, 2])[m]
        return u, v
    return place
box_ = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
def shield(u, v, w, h): t = np.linspace(0, np.pi, 11); return [(u + w, v), *[(u + w * np.cos(q), v - .45 * h - (.55 * h) * np.sin(q) * (1 + .04 * np.exp(-((q - np.pi / 2) / .16) ** 2))) for q in t], (u - w, v)]      # hangs from v, half width w, height h, small point below
def badge(F, p, w, h, kind, up=(0, 0, 1)):
    """Small flat shield on a coat: five dots, or a castle with two gaps."""
    p = F.hug([p], 0.)[0]; n = F.grad(p[None])[0]; a = unit(np.cross(up, n)); b = np.cross(n, a); place = lambda q: ((q - p) @ a, (q - p) @ b); pc = [(shield(0, h / 2, w, h), .020, 0, 0)] if kind else [([(x * w, y * h) for x, y in ((-1, -.5), (1, -.5), (.8, .15), (1, .15), (1, .5), (.45, .5), (.45, .28), (.2, .28), (.2, .5), (-.2, .5), (-.2, .28), (-.45, .28), (-.45, .5), (-1, .5), (-1, .15), (-.8, .15))], .022, 0, 0)]
    raised(F, p - .2, p + .2, place, pc, .003)
    if kind: [F.add(ell(p + a * x * w + b * y * h + n * .020, .015), .003) for x, y in ((0, 0), (-.5, .27), (.5, .27), (-.4, -.25), (.4, -.25))]

def hoof(F, f, t, s, g, r, down=(0, 0, -1)):
    """Fetlock with its tuft, narrow pastern, broad hoof: the feet of parts/king_jose are a third narrower. t = toe on the ground, down = where the sole faces."""
    n = unit(np.asarray(down, float)); fw = unit(np.cross(s, n)); fw = fw if fw @ (t - f) > 0 else -fw; F.add(ell(f, np.array((.084, .090, .100)) * r), .05 * r); c_ = t - fw * .180 * r; top = c_ - n * .150 * r - fw * .050 * r
    F.add(tube([f, (f + top) / 2 + fw * .014 * r, top], [.066 * r, .062 * r, .088 * r], [.060 * r, .058 * r, .086 * r], s), .03 * r); F.add(tube([f + g * .055 * r, f + g * .105 * r + n * .045 * r, f + g * .120 * r + n * .105 * r], [.052 * r, .046 * r, .010], [.050 * r, .040 * r, .010], s), .02 * r)      # the tuft hangs free: a notch between it and the heel
    up_ = n[2] > -.5; lo, hi, fn = cone(top, c_ + n * (.0 if up_ else .05) * r, .108 * r, (.168 if up_ else .192) * r, .92, s, (.075 if up_ else .030) * r); F.add((lo, hi, fn) if up_ else (lo, hi, lambda X_, Y_, Z_: np.maximum(fn(X_, Y_, Z_), (X_ - np.float32(c_[0])) * np.float32(n[0]) + (Y_ - np.float32(c_[1])) * np.float32(n[1]) + (Z_ - np.float32(c_[2])) * np.float32(n[2]))), .016 * r)
    F.add(tube([top - n * .004 + (fw * np.cos(q) + s * np.sin(q) * .95) * .102 * r for q in np.linspace(0, 2 * np.pi, 13)], .024 * r), .016 * r)
    if n[2] > -.5:      # the raised one: hollow sole, short grooves on top
        F.add(ell(c_ + n * .02 * r, (.115 * r,) * 3 @ np.eye(3) * (.8, .25, .8), np.stack([s, n, fw], 1)), .02, sub=True); [F.add(tube([top + n * .010 + o * .104 * r, top + n * .075 * r + o * .140 * r], [.013, .009]), .006) for q in np.linspace(-2.2, 2.2, 11) for o in [fw * np.cos(q) + s * np.sin(q) * .95]]
import horse; horse.foot = hoof

# ---- the bronze
def plate(r, l, z0, z1):
    def fn(X, Y, Z): d = np.hypot(X, np.maximum(np.abs(Y) - l, 0)) - (r - .02); e = np.abs(Z - (z0 + z1) / 2) - (z1 - z0) / 2 + .02; return (np.minimum(np.maximum(d, e), 0) + np.hypot(np.maximum(d, 0), np.maximum(e, 0)) - .02).astype('f4')
    return A(-r, -l - r, z0), A(r, l + r, z1), fn

REIN = []      # its two middle lines, for rein()
def steed(F):
    REIN.clear()
    T = lambda p, w, t=None, n=X, k=.10, **kw: F.add(tube(p, w, t, n, 14), k, **kw); E = lambda p, r, k=.10, **kw: F.add(ell(p, r), k, **kw)
    b = A((-2.08, 9.25, .42, .40), (-1.9, 9.30, .62, .52), (-1.5, 9.35, .80, .58), (-.9, 9.28, .79, .60), (-.3, 9.28, .77, .62), (.3, 9.38, .70, .60), (.85, 9.46, .60, .55), (1.2, 9.42, .52, .47), (1.38, 9.38, .40, .34)); T(np.column_stack([np.full(9, c), b[:, :2]]), b[:, 2], b[:, 3], k=.2)
    T([(c, -1.35, 9.45), (c - .02, -1.80, 9.83), (c - .01, -2.14, 10.30), (c + .03, -2.60, 10.53), (.04, -3.02, 10.47), (.06, -3.28, 10.34)], [.80, .81, .72, .50, .38, .30], [.52, .47, .36, .28, .23, .19], k=.25)
    for d in (1, -1):
        s = lambda x, y, z: (c + d * x, y, z)
        E(s(.38, -1.55, 9.30), (.19, .38, .62), .14); E(s(.32 - .03 * d, -1.95, 8.98), (.19, .20, .36), .22); E(s(.40, -1.35, 8.85), (.18, .28, .24), .12); E(s(.34, .95, 9.62), (.22, .34, .28), .12); E(s(.34, 1.20, 9.30), (.24, .42, .52), .14)
        E(s(.62, .35, 9.35), (.07, .22, .34), .16, sub=True); T([s(.42, -1.08, 9.6), s(.52, -1.02, 9.2), s(.48, -1.04, 8.7)], [.035, .05, .04], k=.10, sub=True)
    T([(c, -2.27, 9.35), (c, -2.27, 9.0), (c, -2.12, 8.7)], [.03, .035, .03], k=.07, sub=True)
    foreleg(F, (-.46, -1.42, 8.62), (-.48, -1.20, 7.86), (-.50, -1.03, 7.27), (-.50, -1.37, FLOOR), X, 1.38); T([(-.42, -1.60, 9.10), (-.46, -1.42, 8.62)], [.34, .29], [.20, .19])
    foreleg(F, (.33, -1.62, 8.84), (.38, -2.66, 8.52), (.46, -2.05, 7.95), (.48, -1.72, 7.71), X, 1.4, down=(0, .97, .25)); T([(.40, -2.58, 8.44), (.43, -2.30, 8.18), (.46, -2.08, 7.98)], [.125, .098, .100], [.110, .088, .092], k=.06); T([(.30, -1.45, 9.08), (.33, -1.62, 8.84)], [.34, .27], [.21, .19])
    hindleg(F, (-.44, .55, 8.95), (-.49, 1.31, 8.14), (-.49, .74, 7.50), (-.49, .40, FLOOR), X, 1.40); T([(-.38, 1.05, 9.35), (-.44, .55, 8.95)], [.54, .42], [.22, .21], k=.16)
    hindleg(F, (.33, .85, 8.95), (.33, 2.00, 8.18), (.33, 2.05, 7.44), (.33, 1.67, FLOOR), X, 1.32); T([(.30, 1.12, 9.35), (.33, .85, 8.95)], [.54, .42], [.22, .21], k=.16)
    K = F.like(); P, L = head(K, (.05, -3.40, 10.44), (-.12, -2.74, 9.37), (1, .15, -.05), wide=1.5)
    for d, tip in ((1, (.36, -3.60, 10.52)), (-1, (-.20, -3.70, 10.56))):      # ears where the photos have them: his point outwards
        K.add(ell(P(-.24, .03, d * .13), (.13, .13, .17)), .02, sub=True); q = P(.02, .0, d * .11); tip = A(*tip); e = tip - q; K.add(tube([q, q + e * .35 + (d * .03, .03, 0), q + e * .72 + (d * .02, .02, 0), tip], [.075, .100, .082, .018], [.055, .050, .036, .014], (0, -.9, .3)), .04)
    F.merge(K, .12)
    # short waving mane, forelock
    crest = spline(A((.06, -3.42, 10.64), (.04, -3.05, 10.86), (.0, -2.62, 11.01), (c, -2.2, 11.03), (c, -1.8, 10.92), (c, -1.45, 10.68), (c, -1.2, 10.45)), 6); F.add(tube(crest, .10, .07, X, 1), .06); r = np.random.default_rng(5)
    for i, q in enumerate(crest[2:-3]):      # long locks swept back along the neck, two to his right for each one to his left
        e = 1 if i % 3 == 1 else -1; w = r.uniform(.050, .078); L_ = r.uniform(.12, .30); y = r.uniform(.26, .46); g = -.45 if q[1] > -2.6 else -.12; T([q + (.02 * e, -.03, .07), q + (e * .07, y * .3, .125 + y * .3 * g), q + (e * .15, y * .62 + r.normal(0, .02), y * .62 * g + .05 - L_ * .35), q + (e * (.195 + r.uniform(0, .03)), y * .9, y * .9 * g - L_ * .8), q + (e * .20, y * 1.25, y * 1.25 * g - L_ * .95)], [w * .8, w, w, w * .7, .010], [.034, .046, .042, .030, .008], None, .008)
    q = crest[1:-1]; locks(F, q, q + np.column_stack([r.uniform(.10, .18, len(q)), r.uniform(.10, .24, len(q)), r.uniform(-.16, -.05, len(q))]), .050, 6, wave=.12, sag=-.2)
    E(P(-.02, .13, 0), (.10, .09, .11), .05); [T([P(-.08, .13, s * .5), P(.03, .24, s), P(.15 + q, .255, s * 1.25 + .02), P(.26 + q, .240, s * .9 - .02), P(.38 + q, .20, s * 1.1)], [.038, .048, .044, .036, .008], [.036, .040, .034, .028, .008], None, .004) for s, q in ((-.105, -.02), (-.05, .05), (.0, .01), (.05, .07), (.105, 0))]
    # tail
    t = A((c, 1.50, 9.84), (c, 1.80, 9.66), (c - .01, 1.94, 9.30), (-.07, 2.03, 8.80), (-.10, 2.22, 8.32), (-.13, 2.44, 7.98), (-.14, 2.53, 7.62)); w = [.12, .15, .16, .17, .23, .24, .10]; T(t, np.multiply(w, .82), np.multiply(w, .78), k=.06); ax = spline(np.column_stack([t, w]), 8)
    for i in range(34):
        a0, ph = i * 2.4, r.uniform(0, 6.3); m = np.linspace(r.uniform(.04, .45), r.uniform(.80, 1.0), 9).clip(0, 1); g = np.column_stack([np.interp(m, np.linspace(0, 1, len(ax)), ax[:, j]) for j in range(4)]); u = unit(np.gradient(g[:, :3], axis=0)[4]); s = np.cross(u, X); a = a0 + .5 * np.sin(m * 7 + ph)
        F.add(tube(g[:, :3] + (X * np.cos(a)[:, None] + s * np.sin(a)[:, None]) * (g[:, 3] * r.uniform(.85, 1.02))[:, None], [.02, .046, .054, .058, .060, .060, .052, .034, .008], None, None, 2), .008)
    # breast harness: two riveted straps with plates between them, saddle cloth before and behind his leg, net of straps over the croup
    line = [(x + c, y, z) for x, y, z in ((.60, -.95, 10.00), (.58, -1.5, 9.80), (.44, -2.08, 9.60), (0, -2.42, 9.50), (-.44, -2.08, 9.60), (-.58, -1.5, 9.80), (-.60, -.95, 10.00))]; on = along(line); at = [0, .56, 1.10, -.56, -1.10]
    raised(F, (-.95, -2.75, 8.75), (.85, -.90, 10.2), on, [(box_(-1.75, 1.75, -.27, -.205), .012, 0, 0)] + [(shield(u, .0, .195, .46), .018, .050, .038) for u in at] + [(box_(u - .018, u + .018, -.24, 0), .014, 0, 0) for u in (.28, .83, 1.38, -.28, -.83, -1.38)] + [(box_(-1.75, 1.75, -.040, .040), .032, .014, .038)])
    L_ = spline(A(*line), 12); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L_[:, :2], axis=0), axis=1))]; s_ -= s_[-1] / 2; spot = lambda u, v: A(*[np.interp(u, s_, L_[:, i]) for i in range(3)]) + (0, 0, v)
    q = F.hug([spot(u, 0) for u in np.arange(-1.6, 1.61, .14)] + [spot(u + a, v) for u in at for a, v in ((-.170, -.16), (.170, -.16), (-.115, -.375), (.115, -.375))], 0.); [F.add(ell(p, .019), .004) for p in q]
    for u in (.0, .56, -.56): q = F.hug([spot(u, -.49), spot(u, -.55), spot(u, -.68)], .03); T(q, [.020, .040, .050], None, None, .006); E(q[1], .040, .004)      # tassels
    flank = lambda q: (q[:, 1], -.70 * np.arctan2(np.abs(q[:, 0] - c), q[:, 2] - 9.22)); wavy = lambda y0, y1, v0, v1, n: [(y0, v0)] + [(y0 + (y1 - y0) * (i + (1 + np.cos(q)) / 2 * -1 + 1) / n, v1 - .035 * np.sin(q)) for i in range(n) for q in np.linspace(0, np.pi, 6)] + [(y1, v0)]
    croup = [(box_(.36, 1.62, -.50, -.45), .016, 0, 0), (box_(.36, 1.66, -.80, -.75), .016, 0, 0)] + [(shield(y, -.76, .150, .33), .014, .036, .026) for y in (.56, .92, 1.28)] + [(box_(y - .024, y + .024, -.78, -.12), .016, 0, 0) for y in (.40, .74, 1.10, 1.46)]
    raised(F, (-1.0, -1.25, 8.5), (.9, 1.75, 10.1), flank, croup + [(wavy(-1.30, -.62, -.10, -1.02, 6), .024, .05, .040), (wavy(-1.20, -.69, -.10, -.88, 3), .034, .035, .046), (box_(-1.10, -.76, -.72, -.10), .044, .035, .056), (wavy(-.42, .26, -.10, -.92, 5), .022, .05, .036), (wavy(-.33, .17, -.10, -.78, 3), .034, .035, .046), (box_(-.24, .08, -.64, -.10), .044, .035, .056)])
    q = [(c + d * .75 * np.sin(-v / .70), y, 9.22 + .75 * np.cos(v / .70)) for d in (1, -1) for y in (.40, .74, 1.10, 1.46) for v in (-.475, -.775)]; [F.add(ell(p, .022), .004) for p in F.hug(q, 0.)]
    for d in (1, -1): strap(F, [(c + d * .60, -.88, 9.0), (c + d * .50, -.90, 8.75), (c, -.92, 8.48)], .075, .014)
    # bridle and the scalloped rein to his left hand
    for d in (1, -1):
        strap(F, [P(.02, -.10, d * .14), P(.35, -.02, d * .17), P(.70, .03, d * .13), P(.98, .02, d * .12)], .026, .014); strap(F, [P(.10, .20, 0), P(.12, .10, d * .14), P(.10, -.05, d * .16)], .028, .014); F.add(ell(P(1.02, -.05, d * .13), .055), .01)
        way = ((c + .34, -2.52, 9.60), (c + .50, -2.12, 9.72), (c + .60, -1.65, 9.86), (c + .66, -1.25, 10.18), (.62, -1.13, 10.55), (.55, -1.09, 10.77)) if d > 0 else ((c - .30, -2.52, 9.62), (c - .48, -2.10, 9.76), (c - .54, -1.65, 9.96), (c - .56, -1.34, 10.08), (c - .52, -1.10, 10.02), (c - .44, -.90, 10.04))      # rein: one flat strap from the bit to his left hand, off the skin
        q = spline(A(P(1.02, -.06, d * .15), *way), 8); near = F.at(q) < .05; q[near] = F.hug(q[near], .030); q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4; o = np.tile(unit(A(d, -.15, .25)), (len(q), 1)); m = F.at(q) < .09; o[m] = F.grad(q[m]); q[m] = F.hug(q[m], .022); q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        for _ in range(4): o[1:-1] = (o[:-2] + 2 * o[1:-1] + o[2:]) / 4
        REIN.append(np.hstack([q, o]))

def under(F, g):
    """Height of the highest surface below z 10.7 at points (x, y); nan where there is none."""
    z = np.arange(10.7, 8.9, -.01); d = F.at(np.column_stack([np.repeat(g, len(z), 0), np.tile(z, len(g))])).reshape(len(g), -1) < 0; return np.where(d.any(1), z[d.argmax(1)], np.nan)
class Pressed:
    """Takes the cape from cloth() and lays its last half metre on the croup: folds flatten, the underside sinks in, so no sky shows below it."""
    def __init__(s, F): s.F = F
    def solid(s, v, f, k, band):
        n = len(v) // 2; g = v[:n, :2]; top = under(s.F, g); w = smooth(.30, .72, g[:, 1]) * ~np.isnan(top); top = np.nan_to_num(top); upper = 0 if v[:n, 2].mean() > v[n:, 2].mean() else n; v = v.copy()
        a, b = v[upper:upper + n, 2], v[n - upper:2 * n - upper, 2]; a += w * (top + .022 + .75 * np.clip(a - top - .03, 0, .12) - a); b += w * (top - .030 - b); s.F.solid(v, f, k, band=band)

def rider(F):
    T = lambda p, w, t=None, n=None, k=.02, **kw: F.add(tube(p, w, t, n), k, **kw); E = lambda p, r, k=.02, **kw: F.add(ell(p, r), k, **kw); back = (0, 1, 0)
    M, b, W = person('male', 2.40, (-.02, -.60, 10.62), ((0, -1, .02), (0, .02, 1)), ((0, -1, 0), (0, 0, 1)), ((0, -1, .05), (0, .05, 1)), ((0, -1, 0), (0, .06, 1)), ((-.05, -1, .0), (0, 0, 1)),
        {-1: dict(wrist=(-.73, -1.64, 11.20), pole=(-.5, .3, -.8), hand=(-.02, -1, -.05), palm=(1, 0, 0), curl=(1.3, 1.5, 1.0), thumb=(.9, .7), girdle=.1), 1: dict(wrist=(.62, -.98, 10.80), pole=(.8, .5, -.2), hand=(-.45, -.85, -.15), palm=(-.6, .1, -.7), curl=(1.1, 1.5, .9), thumb=(.8, .6), girdle=.1)},
        {-1: ((-.90, -.64, 8.82), (-1, -.5, .1), (-.15, -1, -.18)), 1: ((.79, -.64, 8.82), (1, -.5, .1), (.12, -1, -.18))}, None, (('upper', 1.12), ('fore', 1.12), ('shin', 1.1)))
    for v, f in M: F.solid(v, f, .006)
    J = lambda n: W(b.head_of(n))
    # stiff short coat: bellied front, a hard lower edge that rises to the sides, no belt; plates over the thighs below it
    K_ = F.like(); K_.add(tube([(-.02, -.53, 11.70), (-.02, -.62, 11.45), (-.02, -.68, 11.10), (-.02, -.67, 10.80), (-.02, -.66, 10.45), (-.02, -.66, 10.15)], [.37, .43, .44, .47, .53, .56], [.23, .31, .36, .39, .42, .43], back), .01)
    low = lambda p: 10.50 + .36 * np.asarray(p)[..., 0] + .10 * np.clip(np.asarray(p)[..., 1] + .66, 0, 1); K_.add((A(-.9, -1.4, 9.6), A(.9, .3, 11.0), lambda X_, Y_, Z_: ((Z_ - 10.50 - .36 * X_ - .10 * np.clip(Y_ + .66, 0, 1)) * .93).astype('f4')), .004, sub=True)
    q = A(*[(.545 * np.sin(o) - .02, -.66 - .43 * np.cos(o), 0) for o in np.linspace(-1.9, 1.9, 25)]); q[:, :2] = (q[:, :2] - (-.02, -.66)) * (.955 + .02 * q[:, :1]) + (-.02, -.66); q[:, 2] = low(q) + .02; K_.add(tube(q, .016), .003); F.merge(K_, .02)
    ring = lambda z, r, y=-.53: [(r * np.sin(a) - .02, y - r * .92 * np.cos(a), z - .05 * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 15)]; T(ring(11.86, .235), .050); cord = spline(A(*ring(11.90, .280)), 3); [E(q, (.036, .036, .030), .004) for q in cord[:-1]]; [T([A(d * .20, -.79, 11.80), A(d * .27, -.77, 11.86), A(d * .33, -.68, 11.85), A(d * .29, -.72, 11.79), A(d * .22, -.80, 11.83)], .022, None, None, .006) for d in (1, -1)]      # cord round the neck with its two knots
    for d, t in ((-1, 'R'), (1, 'L')):
        sh, el, wr = J('upper' + t), J('fore' + t), J('hand' + t); u, w = unit(el - sh), unit(wr - el); E(sh + (d * .01, 0, .01), (.19, .20, .16), .04)
        L = np.linalg.norm(el - sh); m = .74 if d < 0 else .60; F.add(cone(sh - u * .04, sh + u * L * m, .195, .200 if d < 0 else .222, 1., None, .010), .03); q = sh + u * L * m; e1 = unit(np.cross(u, X)); e2 = np.cross(u, e1); T([q + (e1 * np.cos(o) + e2 * np.sin(o)) * (.200 if d < 0 else .222) for o in np.linspace(0, 2 * np.pi, 17)], .013, None, None, .004); o_ = unit(A(d, -.75, .1) - u * (A(d, -.75, .1) @ u)); f_ = np.cross(u, o_); [badge(F, sh + u * L * m * t_ + (o_ * np.cos(g) + f_ * np.sin(g)) * .21, .046, .090, 1, -u) for t_ in (.42, .84) for g in (-.75, 0, .75)]      # shoulder plate with a corded, hard edge and two rows of small shields
        T([sh + u * L * .5, el], [.122, .118]); E(el, (.122,) * 3); T([el - w * .035, el + w * .035], .140, k=.004); F.add(cone(el + w * .07, wr - w * .05, .130, .104, 1., None, .010), .008); T([wr - w * .09, wr - w * .05], .116, k=.004)      # cuff at the elbow, fore-arm in plate
        hp, kn, an = J('thigh' + t), J('shin' + t), J('foot' + t); u, w = unit(kn - hp), unit(an - kn); L = np.linalg.norm(kn - hp); fr = A(0, -1, 0)
        q = hp + u * L * .66; F.add(cone(hp + u * L * .02, q, .235, .262, 1., None, .012), .05); e1 = unit(np.cross(u, X)); e2 = np.cross(u, e1); T([q + (e1 * np.cos(o) + e2 * np.sin(o)) * .260 for o in np.linspace(0, 2 * np.pi, 19)], .013, None, None, .004)
        T([hp + u * L * .5, kn], [.205, .175], k=.06); E(kn + fr * .02, (.175, .19, .19), .02); T([kn - u * .20, kn - u * .16], [.20, .205], k=.01)
        T([kn + w * .1, kn + w * .4, an - w * .1], [.170, .165, .11], k=.06); T([kn + w * .16, kn + w * .20], [.185, .18], k=.01); fd = unit(A(d * .12, -1, -.18)); B = an - A(0, 0, .10)
        T([B - fd * .12, B + fd * .12, B + fd * .36, B + fd * .58], [.12, .14, .15, .09], [.13, .13, .10, .05], (0, 0, 1), .04); T([B - fd * .14, B - fd * .36], .018, k=.01); E(B - fd * .38, .045, .008)      # broad pointed shoe, spur
        q = B + fd * .28; T([q + (-.19, 0, -.14), q + (.19, 0, -.14)], .08, .02, (0, 0, 1), .008); T([q + (-.19, 0, -.14), q + (-.17, .02, .14), q + (0, .04, .34), q + (.17, .02, .14), q + (.19, 0, -.14)], .028, .018, (0, 1, 0), .008); T([q + (0, .04, .34), (d * .72 + c, -.75, 9.7)], .032, .012, (d, 0, 0), .008)
    for x, z, kind in ((-.02, 11.52, 1), (-.02, 11.22, 1), (-.02, 10.92, 1), (-.25, 11.36, 0), (.21, 11.36, 0), (-.27, 11.06, 0), (.23, 11.06, 0), (-.26, 10.76, 1), (.21, 10.80, 1), (-.02, 10.66, 0), (-.40, 10.58, 0)): badge(F, (x, np.interp(z, (10.8, 11.7), (-1.06, -.86)) + .45 * abs(x + .02), z), .074, .155, kind)      # shields and castles on his coat
    # staff in the right hand, sword on the left
    s0, s1 = A(-.632, -1.731, 10.616), A(-1.132, -2.134, 12.281); d = unit(s1 - s0); L = np.linalg.norm(s1 - s0); at = lambda q: s0 + d * q; T([at(0), at(.5), at(.56), at(1.1), at(L - .15)], [.023, .027, .035, .034, .030], k=.004)      # photos 52, 53, 89
    T([at(L - .155), at(L - .14)], .042, k=.004); T([at(L - .14), at(L - .08), at(L - .035), at(L)], [.030, .050, .054, .034], k=.004); e1 = unit(np.cross(d, X)); e2 = np.cross(d, e1)      # its head: a bud of four petals with deep cuts between them, 13 cm thick
    for q in np.arange(4) * np.pi / 2: o = e1 * np.cos(q) + e2 * np.sin(q); T([at(L - .125) + o * .030, at(L - .080) + o * .046, at(L - .035) + o * .050, at(L + .010) + o * .034], [.024, .032, .030, .012], k=.004); o = e1 * np.cos(q + .785) + e2 * np.sin(q + .785); T([at(L - .115) + o * .050, at(L - .02) + o * .068], .017, k=.004, sub=True)
    T([(.70, -.48, 10.46), (.73, .1, 10.05), (.68, .70, 9.64)], [.055, .05, .035], .026, X, .008); T([(.70, -.49, 10.47), (.67, -.70, 10.62)], .034, k=.008); E((.66, -.74, 10.65), .055, .01); T([(.70, -.58, 10.30), (.70, -.40, 10.64)], .026, k=.01)
    # helmet: a steel shell, its rim runs from the pointed brow down and back to a tail at the nape; jaw, neck and collar stay free. Face: brow, sockets, nose, chin
    e = W(b.to('head', b.eye)); H = F.like(); h = lambda x, y, z: e + (x, y, z); H.add(ell(h(0, .145, .055), (.200, .245, .235)), .01); H.add(tube([h(0, .22, .02), h(0, .265, -.09), h(0, .30, -.185)], [.200, .190, .150], [.17, .130, .075], back), .06); H.add(tube([h(0, .12, .205), h(0, -.02, .185), h(0, -.140, .165)], [.17, .160, .060], [.06, .060, .040], (0, -.2, 1)), .03)
    side = [(-.42, .115), (-.15, .115), (-.07, .085), (.015, .020), (.10, -.10), (.18, -.25), (.245, -.40), (.245, -.60), (-.42, -.60)]; H.add((h(-.35, -.42, -.60), h(.35, .25, .13), slab(side, -1, 1, lambda X_, Y_, Z_: (Y_ - e[1], Z_ - e[2], 0 * X_), .004)), .004, sub=True)
    for d in (1, -1): q = A(h(0, -.205, .205), h(d * .100, -.112, .158), h(d * .172, -.015, .095), h(d * .206, .070, .005), h(d * .200, .150, -.125), h(d * .178, .245, -.190), h(d * .10, .335, -.230), h(0, .362, -.238)); H.add(tube(q, [.030, .042, .046, .044, .040, .034, .030, .028], .019, [(d * .75, -.65, .1), (d * .75, -.65, .1), (d * .9, -.4, .1), (d, -.1, 0), (d, .1, 0), (d, .3, 0), (d * .6, .8, 0), (0, 1, 0)]), .006)
    H.add(tube([h(0, .375, .06), h(0, .30, .225), h(0, .14, .278), h(0, -.04, .258), h(0, -.200, .240)], [.014, .014, .014, .013, .007]), .010); E(h(0, .03, .10), (.160, .150, .085), .02)
    at_ = lambda x, z, o: F.hug([h(x, -.10 + .5 * abs(x), z)], o)[0]
    for d in (1, -1): E(at_(d * .066, .002, .010), (.032, .026, .019), .008, sub=True); E(at_(d * .066, .0, -.020), .023, .003); T([at_(d * .034, .014, -.006), at_(d * .066, .024, -.003), at_(d * .098, .010, -.007)], .008, None, None, .006); T([at_(d * .024, .040, .002), at_(d * .066, .048, .002), at_(d * .110, .034, -.004)], .014, None, None, .025); E(at_(d * .086, -.058, -.012), (.032, .026, .026), .05); T([at_(d * .098, -.105, .012), at_(d * .072, -.170, .014)], .020, None, None, .04, sub=True)
    T([h(0, -.076, .032), h(0, -.102, -.020), h(0, -.134, -.074)], [.016, .017, .021], None, None, .018); E(h(0, -.133, -.079), (.023, .023, .019), .010); [E(h(d * .023, -.104, -.086), (.015, .022, .013), .012) for d in (1, -1)]      # long straight nose
    line_ = lambda z, w, o, dz=0: [at_(x * w, z - dz * abs(x), o) for x in (-1, -.5, 0, .5, 1)]; T(line_(-.140, .048, .001, .006), .007, None, None, .005, sub=True); T(line_(-.127, .034, -.003), .009, None, None, .010); T(line_(-.155, .032, -.002), .010, None, None, .010); T(line_(-.180, .034, .008), .012, None, None, .02, sub=True); E(h(0, -.068, -.222), (.046, .034, .036), .04)
    F.merge(H, .004)
    F.add(tube([h(0, .27, .20), h(0, .40, .31), h(-.01, .53, .325), h(-.02, .66, .25), h(-.02, .73, .13), h(-.02, .71, .04)], [.06, .115, .150, .150, .120, .045], [.04, .055, .058, .055, .045, .02], (0, .5, 1), info=True), .010, disp=lambda X_, Y_, Z_, U: .0035 * np.sin(U[0] * 170 - np.abs(np.sin(U[1])) * 6) + (.010 * np.sin(U[0] * 38 + 1) + .008 * np.sin(U[0] * 71)) * np.abs(np.cos(U[1])) ** 8)
    # cape: down his back, breaks on the saddle, lies on the croup in loose folds with an uneven hem
    E((0, .02, 10.02), (.44, .50, .36), .10); T(F.hug([(0, .4, 10.2), (0, .65, 10.2), (0, .92, 10.1)], .01), [.36, .34, .24], .05, (0, 0, 1), .08)
    lie = lambda y, w, o, dy: [tuple(F.hug([(-.02 + x * w, y + q, 10.4 - .45 * abs(x) ** 2)], o)[0]) for x, q in zip((-1, -.5, 0, .5, 1), dy)]
    cloth(Pressed(F), [[(-.40, -.70, 11.86), (-.34, -.40, 11.92), (0, -.28, 11.94), (.34, -.40, 11.92), (.40, -.66, 11.86)], [(-.66, -.62, 11.50), (-.50, -.20, 11.48), (0, -.10, 11.46), (.48, -.20, 11.48), (.62, -.48, 11.48)], [(-.68, -.44, 10.98), (-.48, .02, 10.95), (0, .13, 10.92), (.50, .02, 10.95), (.64, -.34, 10.98)],
        [(-.70, -.26, 10.50), (-.48, .30, 10.46), (0, .42, 10.50), (.50, .30, 10.46), (.66, -.22, 10.48)], lie(.62, .58, .012, (-.66, -.04, .06, -.04, -.62)), lie(.94, .53, -.014, (-.34, .02, 0, .05, -.30)), lie(1.16, .46, -.030, (-.14, .10, -.05, .07, -.18))], .026, lines=[(.06, .09, .046, .040, .02), (.20, .17, .055, .040, .05), (.33, .37, .058, .045, .0), (.49, .52, .070, .034, .08), (.63, .67, .058, .046, .03), (.78, .75, .070, .038, .05), (.93, .90, .060, .040, .02)], sway=.05, crush=.025, creases=34, ripple=.012, edge=.35)
    r = np.random.default_rng(9)
    for x0, x1, y1, w in ((-.44, -.30, 1.00, .060), (-.26, -.36, .92, .050), (-.08, .02, 1.06, .065), (.12, .22, .95, .050), (.32, .20, 1.02, .060), (.46, .38, .88, .045)): q = np.linspace(0, 1, 6); p = np.column_stack([x0 + (x1 - x0) * q + .06 * np.sin(6 * q + 9 * x0), .10 + (y1 - .10) * q, np.fmin(10.5 - .2 * q, under(F, np.column_stack([x0 + (x1 - x0) * q + .06 * np.sin(6 * q + 9 * x0), .10 + (y1 - .10) * q])) + .03)]); T(F.hug(p, .012), w * np.interp(q, [0, .3, .8, 1], [.4, .85, 1, .5]), None, None, .035)

def shape(h=.0125):
    F = Field((-1.45, -3.95, 6.54), (1.30, 3.72, 13.15), h); steed(F); rider(F); F.add(plate(1.02, 2.06, 6.59, FLOOR), .012); return F

# ---- the pedestal: outline (out of the wall, height), from the foot to the plate
Q = R * np.pi / 2; ROUND = 4 * Q + 4 * C      # a quarter of a round end, once round the wall
GROOVE = (2.65, 3.05, 3.45, 3.85, 4.25, 4.65)
PROFILE = [(.640, .18), (.6353, .56), (.625, 1.39), (.615, 1.40), (.565, 1.435), (.527, 1.485), (.508, 1.55), (.505, 1.572), (.468, 1.576), (.466, 1.640), (.455, 1.648), (.372, 1.675), (.296, 1.725), (.231, 1.795), (.170, 1.853), (.094, 1.885), (.03, 1.892), (.03, 1.962), (.065, 1.965), (.098, 1.982), (.114, 2.022), (.098, 2.062), (.065, 2.080), (.03, 2.084), (.03, 2.12), (.010, 2.137), (0, 2.18)]
for g in GROOVE: PROFILE += [(0, g - .014), (-.006, g - .010), (-.045, g - .008), (-.045, g + .010), (-.018, g + .016), (-.005, g + .030), (0, g + .050)]
PROFILE += [(0, 5.02), (.028, 5.025), (.070, 5.050), (.084, 5.090), (.066, 5.130), (.026, 5.150), (.022, 5.168), (0, 5.172), (0, 5.835), (.030, 5.850), (.150, 5.862), (.155, 5.850), (.178, 5.850), (.183, 5.864), (.340, 5.876), (.345, 5.864), (.368, 5.864), (.373, 5.880), (.488, 5.890), (.500, 5.880), (.532, 5.975), (.560, 6.080), (.578, 6.175), (.584, 6.238), (.550, 6.244), (.550, 6.268), (.594, 6.272), (.596, 6.312), (.575, 6.324)] + [(.50 - .77 * q, 6.335 + .265 * q ** 2.3) for q in np.linspace(0, 1, 11)] + [(-.285, 6.618), (-.62, 6.622)]      # cornice: hard lower edge, face leaning out, groove, thin lip; hollow slope up to the bronze plate
PROFILE = np.array(PROFILE); LEN = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PROFILE, axis=0), axis=1))]
def wall(u, z, o):
    """Point on the wall: u metres to the right of the middle of the south front for someone looking at it, height, metres out of the wall."""
    u, z, o = np.broadcast_arrays(np.asarray(u, float), z, o); u = (u + ROUND / 2) % ROUND - ROUND / 2; s = np.abs(u); r = R + o; a, b = np.minimum(s, Q) / R, np.maximum(s - Q - 2 * C, 0) / R
    x = np.where(s < Q, r * np.sin(a), r * np.cos(b)); y = np.where(s < Q, -C - r * np.cos(a), np.where(s < Q + 2 * C, -C + s - Q, C + r * np.sin(b))); return np.stack([np.where(u < 0, -x, x), y, z], -1)
SKIN = .86      # the picture holds the profile up to here, above it the reliefs lie flat on plain stone
EDGE = 25; LOW = .345      # profile point where the wall begins; below it, down to the paving, the picture (up to LOW) shows only the west half, twice as sharp: the other half is the same, turned round, and nobody sees both
UP = lambda l: np.interp(l, LEN[[1, EDGE, -1]], [0, LOW, SKIN])      # metres along the profile -> height in the picture
PATCH = dict(arms=1., medal_e=5., medal_w=8.)      # where each begins, metres from the left
def flat_on(name, p):
    """Relief points (local) -> metres along the strip and up it, metres out of the wall."""
    if name == 'arms': return PATCH[name] + p[:, 2] - 3.92, .73 + R * np.arctan2(p[:, 0], -(p[:, 1] + C)), np.hypot(p[:, 0], p[:, 1] + C) - R
    return PATCH[name] + p[:, 1] + .80, .73 + p[:, 2] - 4.01, np.abs(p[:, 0]) - R
def ring(prof, ends, sides):
    """Skin of the pedestal: vertices, quads, picture coordinates per corner."""
    q = np.linspace(0, Q, ends + 1); half = np.r_[q, np.linspace(Q, Q + 2 * C, sides + 1)[1:], Q + 2 * C + q[1:]]; u = np.r_[-half[:0:-1], half]; n, m = len(u), len(prof); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    v = np.stack([wall(np.clip(u, -ROUND / 2 + 1e-6, ROUND / 2 - 1e-6), z, o) for o, z in prof]).reshape(-1, 3); uv = np.stack(np.broadcast_arrays(u / ROUND + .5, (L / L[-1])[:, None]), -1).reshape(-1, 2); i = np.arange(n * m).reshape(m, n); quads = lambda i: np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); uv = uv[quads(i)]; i[:, -1] = i[:, 0]; return v, quads(i), uv      # both ends share their points, else the light breaks along the north end

# ---- carving on the wall
def slab(poly, h0, h1, place, soft=.006):
    """A flat piece with this outline (u, z) standing from h0 to h1 out of the wall; place(X, Y, Z) -> u, z, h."""
    def fn(X, Y, Z):
        u, z, h = place(X, Y, Z); d = outline(poly, u, z) + soft; g = np.maximum(h0 - h, h - h1) + soft; return (np.minimum(np.maximum(d, g), 0) + np.hypot(np.maximum(d, 0), np.maximum(g, 0)) - soft).astype('f4')
    return fn
mirror = lambda half: [(u, z) for u, z in half] + [(-u, z) for u, z in half[::-1] if u]
FIVE = [(0, 4.765), (0, 4.540), (0, 4.315), (-.180, 4.540), (.180, 4.540)]
def arms(h=.0065, five=True):
    """Arms of the south front: a bat over a crown over the shield with castles, crosses' lilies and the five small shields."""
    F = Field((-.68, -4.0, 3.92), (.68, -3.30, 5.90), h); on = lambda X, Y, Z: (R * np.arctan2(X, -(Y + C)), Z, np.hypot(X, Y + C) - R); f = lambda u, z, h: wall(u, z, h); no = lambda u: wall(u, 0, 1) - wall(u, 0, 0)
    def put(poly, h0, h1, k=.004, sub=False, at=(0, 0), turn=0.):
        a = np.radians(turn); P = np.array(poly) @ np.array([(np.cos(a), np.sin(a)), (-np.sin(a), np.cos(a))]) + at; c = np.array([f(u, z, q) for u, z in P for q in (h0, h1)]); F.add((c.min(0) - .02, c.max(0) + .02, slab(P, h0, h1, on)), k, sub)
    U = lambda w, b, top, tip=0.: [(w, top), *[(w * np.cos(t), 4.50 - b * np.sin(t) - tip * np.exp(-((t - np.pi / 2) / .07) ** 2)) for t in np.linspace(0, np.pi, 41)], (-w, top)]; put(U(.480, .505, 5.16, .03), -.03, .100); put(U(.292, .325, 4.895), .05, .112)      # shield with one clean outline, flat field
    fort = mirror([(.064, -.078), (.064, .040), (.074, .048), (.074, .078), (.050, .078), (.050, .060), (.030, .060), (.030, .078), (.011, .078), (.011, .060)])
    for d in (1, -1):
        for u, z, t in ((.215, 5.02, 0), (.385, 5.02, 0), (.385, 4.835, 0), (.334, 4.300, 28), (.185, 4.145, 58)): put(fort, .08, .130, .002, at=(d * u, z), turn=d * t); put(mirror([(.020, -.085), (.020, -.035), (.011, -.020)]), .100, .2, .002, sub=True, at=(d * u, z), turn=d * t)
    for u, z, t in ((0, 5.015, 0), (.385, 4.600, -90), (-.385, 4.600, 90), (0, 4.090, 180)):
        c_, s_ = np.cos(np.radians(t)), np.sin(np.radians(t)); g = lambda x, y, q=.108: f(u + x * c_ - y * s_, z + x * s_ + y * c_, q); F.add(tube([g(0, -.050), g(0, .005), g(0, .080)], [.010, .024, .003], [.018, .022, .008], no(u)), .004); [F.add(tube([g(d * (.036 + .026 * np.cos(a) * q), -.018 + .026 * np.sin(a) * q) for a, q in zip(np.linspace(np.pi, -2.2 * np.pi, 14), np.linspace(1.1, .30, 14))], .0095, .020, no(u), 2), .002) for d in (1, -1)]
    for u, z in FIVE if five else ():
        put([(u_, v_) for u_, v_ in shield(0, .085, .072, .178)], .10, .130, .002, at=(u, z)); [F.add(ell(f(u + a, z + b, .131), (.0145,) * 3), .002) for a, b in ((0, .005), (-.040, .050), (.040, .050), (-.036, -.040), (.036, -.040))]
    # crown: a band that stands out of the wall in a half circle
    a = np.linspace(-np.pi / 2, np.pi / 2, 17); arc = lambda z, w, dp: [f(w * np.sin(t), z, dp * np.cos(t) - .01) for t in a]; out = [wall(.5 * np.sin(t), 0, 1) - wall(.5 * np.sin(t), 0, 0) for t in a]
    F.add(tube([f(u, 5.31, .0) for u in np.linspace(-.44, .44, 7)], .105, .19, [no(u) for u in np.linspace(-.44, .44, 7)]), .02); F.add(tube(arc(5.31, .50, .22), .025, .105, (0, 0, 1)), .02); F.add(tube(arc(5.225, .515, .235), .036), .012); F.add(tube(arc(5.405, .53, .25), .034), .012); [F.add(ell(p, .024 if i % 2 else (.040, .040, .030)), .004) for i, p in enumerate(arc(5.315, .525, .255))]
    for t, big in ((-1.35, 1), (-.68, 0), (0, 1), (.68, 0), (1.35, 1)):
        p = f(.53 * np.sin(t), 5.43, .235 * np.cos(t)); n = no(.5 * np.sin(t)); s = np.cross((0, 0, 1), n); F.add(tube([p, p + (0, 0, .07), p + (0, 0, .12)], [.07, .030, .022], [.03, .025, .02], n), .01)
        if big: [F.add(tube([p + (0, 0, .09), p + s * d * .055 + (0, 0, .125), p + s * d * .085 + (0, 0, .09), p + s * d * .055 + (0, 0, .065)], .021, .024, n), .008) for d in (1, -1)]; F.add(ell(p + (0, 0, .15), (.034, .034, .045)), .01)
        else: F.add(ell(p + (0, 0, .13), .036), .006)
    # bat with the head of a wolf, just under the cornice
    F.add(tube([f(0, 5.42, .06), f(0, 5.55, .10), f(0, 5.66, .15)], [.105, .100, .065], [.10, .10, .08], no(0)), .02); F.add(ell(f(0, 5.705, .20), (.062, .075, .056)), .02); F.add(tube([f(0, 5.695, .24), f(0, 5.675, .30), f(0, 5.665, .325)], [.040, .030, .020], [.034, .026, .018], (0, 0, 1)), .012)
    for d in (1, -1):
        F.add(tube([f(d * .036, 5.735, .19), f(d * .050, 5.785, .185), f(d * .060, 5.832, .18)], [.030, .022, .003], [.014, .010, .003], no(0)), .006); F.add(ell(f(d * .027, 5.718, .255), (.012, .016, .010)), .004, sub=True); put([(d * u, z) for u, z in ((.05, 5.60), (.16, 5.74), (.30, 5.765), (.47, 5.815), (.44, 5.66), (.36, 5.655), (.31, 5.560), (.21, 5.560), (.13, 5.46), (.05, 5.46))], -.02, .040, .006)
        for e in ((.47, 5.81), (.44, 5.66), (.31, 5.565), (.13, 5.47)): F.add(tube([f(d * .08, 5.68, .05), f(d * (.06 + e[0] / 2), (5.72 + e[1]) / 2, .055), f(d * e[0], e[1], .045)], [.018, .013, .005]), .004)
    return F.mesh()
def five():
    """The five small shields, flat, each with five round studs: too small to survive the thinning of arms()."""
    V, N, n = [], [], 0; q = np.arange(9) * 2 * np.pi / 9; i = np.arange(9); j = (i + 1) % 9
    for u, z in FIVE:
        P = np.array(shield(0, .085, .072, .178)) + (u, z); P = P if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(P, np.roll(P, -1, 0))) > 0 else P[::-1]; k = len(P); e = np.arange(k); g = (e + 1) % k; V.append(np.vstack([wall(*P.T, .130), wall(*P.T, .095)])); N.append(np.vstack([np.column_stack([0 * e[1:-1], e[1:-1], e[2:]]), np.column_stack([e, e + k, g]), np.column_stack([g, e + k, g + k])]) + n); n += 2 * k
        for a, b in ((0, .003), (-.038, .050), (.038, .050), (-.036, -.042), (.036, -.042)): V.append(np.vstack([wall(u + a + r * np.cos(q), z + b + r * np.sin(q), o) for r, o in ((.0175, .128), (.0155, .139), (.009, .1455))] + [wall([u + a], z + b, .147)])); N.append(np.vstack([np.column_stack([s_ + i, s_ + j, s_ + 9 + j]) for s_ in (0, 9)] + [np.column_stack([s_ + i, s_ + 9 + j, s_ + 9 + i]) for s_ in (0, 9)] + [np.column_stack([18 + i, 18 + j, 27 + 0 * i])]) + n); n += 28
    return np.vstack(V), np.vstack(N)
def medal(side, h=.0065):
    """Round portrait on a long side, looking south: side 1 east (cap over curls, collar, buttons: photo 52), -1 west (smooth coif, tail of hair, cloak: photos 53, 89). Points: a towards his face, z up, metres from the middle of the ring; q out of the wall."""
    F = Field((-.62, -.16, -.62), (.62, .04, .62), h); m = -side; flat = lambda X, Y, Z: (m * X, Z, -Y); V = lambda a, z, q: (m * a, -q, z)
    def sheet(P, q, soft=.010, k=.008): P = A(*P); lo, hi = P.min(0) - .03, P.max(0) + .03; x = sorted((m * lo[0], m * hi[0])); F.add((A(x[0], -q - .03, lo[1]), A(x[1], .04, hi[1]), slab(P, -.04, q, flat, soft)), k)
    P = np.array([(0, -.04), (.59, -.04), (.59, .088), (.582, .098), (.562, .098), (.548, .070), (.500, .060), (.482, .012), (0, .012)]); F.add((A(-.61, -.13, -.61), A(.61, .04, .61), slab(P, -1, 1, lambda X, Y, Z: (np.hypot(X, Z), -Y, 0 * X), .004)), .002)      # stepped ring, outside 1.18 m
    sheet([(-.17, -.05), (-.30, -.15), (-.42, -.24), (-.38, -.34), (-.27, -.43), (-.12, -.485), (.04, -.49), (.20, -.45), (.33, -.36), (.41, -.25), (.31, -.16), (.13, -.08)], .050); sheet([(-.13, .14), (-.135, .02), (-.17, -.07), (0, -.14), (.12, -.10), (.08, -.04), (.08, .06)], .040)
    sheet([(.206, .345), (.185, .40), (.12, .432), (.03, .43), (-.06, .395), (-.13, .325), (-.158, .23), (-.145, .15), (-.10, .09), (-.06, .04), (0, -.005), (.07, -.035), (.145, -.035), (.178, 0), (.168, .030), (.188, .045), (.176, .062), (.192, .080), (.184, .104), (.222, .118), (.226, .132), (.198, .210), (.192, .235), (.208, .27)], .052, .008)
    B = [((.02, .24), .020, (.172, .080, .185)), ((.085, .075), .020, (.100, .070, .108)), ((0, -.31), .005, (.38, .085, .24))]; [F.add(ell(V(*c, q), (x[0], x[1], x[2])), .02) for c, q, x in B]
    def S(a, z): return max([.045] + [q + x[1] * np.sqrt(max(0, 1 - ((a - c[0]) / x[0]) ** 2 - ((z - c[1]) / x[2]) ** 2)) for c, q, x in B])
    line = lambda P, w, t, up=0., sub=False: F.add(tube(spline([V(a, z, S(a, z) + up) for a, z in P], 3), w, t, (0, 1, 0)), .004, sub); cutin = lambda P, w=.009, t=.016: line(P, w, t, .002, True); dot = lambda a, z, x, up=0., sub=False: F.add(ell(V(a, z, S(a, z) + up), x), .005, sub)
    dot(.125, .222, (.046, .022, .027), .006, True); dot(.122, .220, (.026, .014, .015), -.010); line([(.055, .255), (.115, .277), (.19, .262)], .013, .012); cutin([(.078, .222), (.105, .242), (.14, .240), (.165, .222)], .006, .010); dot(.180, .132, (.018, .014, .015), .002); cutin([(.160, .165), (.150, .135), (.178, .112)], .007); cutin([(.19, .062), (.155, .061), (.122, .063)], .007, .014); line([(.176, .042), (.142, .043)], .009, .007)      # eye, brow, nose, mouth
    line([(-.045, .175), (-.075, .200), (-.105, .170), (-.095, .125), (-.065, .100)], .011, .014, .004); dot(-.072, .150, (.014, .020, .026), .004, True); cutin([(-.075, .085), (-.03, .015), (.05, -.022), (.13, -.030)], .010, .022)      # ear, under the jaw
    if side < 0: cutin([(.212, .335), (.12, .352), (.03, .315), (-.03, .235), (-.065, .205)], .010, .020); F.add(ell(V(-.170, .105, .020), (.036, .052, .075)), .006); cutin([(-.128, .205), (-.135, .11), (-.150, .025)], .010, .03); cutin([(-.165, -.09), (-.02, -.185), (.13, -.115)], .010); cutin([(.09, -.24), (.075, -.38)], .006, .010); cutin([(-.04, -.27), (-.05, -.36)], .006, .010)
    else:
        for i, (a, z) in enumerate(spline([(.200, .325), (.14, .338), (.06, .315), (-.01, .262), (-.05, .215)], 3)): dot(a, z - .012 * (i % 2), (.021, .020, .024), .002)
        cutin([(.205, .358), (.12, .370), (.03, .342), (-.05, .275), (-.09, .235)], .008); [line([(-.105 - .018 * i, .205 - .01 * i), (-.135 - .014 * i, .12), (-.125 - .022 * i, .03)], .012, .020) for i in range(3)]
        line([(-.165, -.065), (-.03, -.135), (.115, -.095)], .026, .020); cutin([(-.17, -.10), (-.03, -.172), (.12, -.128)], .008); cutin([(-.01, -.10), (.0, -.17)], .008); cutin([(.045, -.18), (.055, -.47)], .006); [dot(.030, z, (.012, .012, .012)) for z in np.arange(-.21, -.46, -.045)]; cutin([(-.27, -.20), (-.25, -.42)], .010)
    F.add(tube([V(.488 * np.cos(q), .488 * np.sin(q), .055) for q in np.radians(np.linspace(212, 328, 21))], [.004] + [.017] * 19 + [.004], .040, (0, 1, 0)), .006, True)      # dark gap under the bust
    v, f = F.mesh(); return np.column_stack([side * (R - v[:, 1] * np.where(v[:, 1] < 0, .72 + .36 * np.clip((.46 - np.hypot(v[:, 0], v[:, 2])) / .05, 0, 1), 1)), -.08 + side * v[:, 0], 4.01 + v[:, 2]]), f

TEXT = [('MCMLXXI', -.05, .69, 2.765, .123), ('A DOM JOÃO I', -.05, 1.90, 3.545, .170), ('A CIDADE DE LISBOA', -.05, 1.97, 3.165, .162), ("REI DE PORTUGAL PELA GRAÇA DE DEUS E FIRMEZA DE NUN' ALVARES, JOÃO DAS REGRAS, POVO DE LISBOA E CORTES DA NAÇÃO", ROUND / 2 - .033, 16.19, 5.36, .155)]      # middle, width, foot, height of the capitals
def letters():
    """Bronze letters standing 12 mm out of the wall."""
    font = bpy.data.fonts.load(next(p for p in ('/System/Library/Fonts/Supplemental/Iowan Old Style.ttc', '/System/Library/Fonts/Supplemental/Times New Roman.ttf') if pathlib.Path(p).exists())); V, N, n = [], [], 0
    for text, mid, width, foot, high in TEXT:
        def flat(gap):
            cu = bpy.data.curves.new('t', 'FONT'); cu.font = font; cu.body = text; cu.resolution_u = 2; cu.space_character = gap; cu.offset = .013 if foot > 5 else .006; cu.space_word = 1.5 if foot > 5 else 1.; cu.extrude = .05; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles()
            v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); t = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('vertices', t); bpy.data.objects.remove(o); return v.reshape(-1, 3), t.reshape(-1, 3)
        cap = np.ptp(flat(1)[0][:, 1]) if text == 'MCMLXXI' else CAP; globals()['CAP'] = cap; k = high / cap; w = [np.ptp(flat(g)[0][:, 0]) * k for g in (1, 2)]; v, t = flat(max(1.04, 1 + (width - w[0]) / (w[1] - w[0]))); kx = width / np.ptp(v[:, 0]); t = t[(v[t][:, :, 2] > .049).all(1) if foot > 5 else ~(v[t][:, :, 2] < -.049).all(1)]      # nobody sees their backs, nor the edges of the small ones up in the frieze; a line that is too long gets narrower letters, never touching ones
        V.append(wall(mid + (v[:, 0] - (v[:, 0].min() + v[:, 0].max()) / 2) * kx, foot + v[:, 1] * k, np.where(v[:, 2] > 0, .004 if foot > 5 else .012, -.004))); N.append(t + n); n += len(v)
    return np.vstack(V), np.vstack(N)

def rein(lines):
    """Flat strap with a scalloped lower edge and a raised upper one, both sides of it. Also, per corner, its place in the picture: patch, along it, across it; and per patch the points and directions along its lower and upper edge."""
    V, N, S, B, n = [], [], [], [], 0; each = lambda a: a / np.linalg.norm(a, axis=1, keepdims=True)
    for q in lines:
        s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :3], axis=0), axis=1))]; k = round(s_[-1] / .10); u = np.linspace(0, s_[-1], 4 * k + 1); p = np.stack([np.interp(u, s_, q[:, i]) for i in range(3)], 1); t = each(np.gradient(p, axis=0)); o = np.stack([np.interp(u, s_, q[:, i]) for i in (3, 4, 5)], 1); o = each(o - t * (o * t).sum(1)[:, None]); up = np.cross(o, t); up *= np.sign(up[:, 2:]); thin_ = np.interp(s_[-1] - u, [0, .06, .22], [.45, .55, 1]) if len(V) == 0 else np.ones(4 * k + 1); up *= thin_[:, None]; low = -.030 - .030 * np.abs(np.sin(np.arange(4 * k + 1) * np.pi / 4)) * (np.arange(4 * k + 1) < 4 * k)
        v = np.stack([p + up * low[:, None], p + up * .022 + o * .006, p + up * .030 + o * .016, p + up * .046 + o * .014, p + up * .046 - o * .008], 1); m, w = v.shape[:2]; i, j = (a.ravel() for a in np.mgrid[:m - 1, :w]); a, b, c_, e = i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j; f = np.vstack([np.stack([a, b, c_], 1), np.stack([a, c_, e], 1)]); x = v.reshape(-1, 3); g = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); f = f if (g * (x[f].mean(1) - p[np.minimum(f[:, 0] // w, m - 1)])).sum() > 0 else f[:, ::-1]; V.append(x); N.append(f + n); n += len(x)
        half = (m + 1) // 2; first = f.min(1) // w; t_ = (first >= half - 1).astype(int); beg, end = np.array([0, half - 1]), np.array([half - 1, m - 1]); S.append(np.stack([np.repeat((len(B) + t_)[:, None], 3, 1), (f // w - beg[t_][:, None]) / (end - beg)[t_][:, None], np.array([0, .72, .80, 1, 1])[f % w]], 2)); B += [(v[a:b + 1, 0], v[a:b + 1, 3], o[a:b + 1]) for a, b in zip(beg, end)]
    return np.vstack(V), np.vstack(N), np.vstack(S), B
STRAP = (400, 60)      # pixels of each of the four pieces of the rein in the picture of the bronze
def rein_spots():
    """Gives the rein four free places on the sheet of the bronze and writes there where it lies, so that it is painted like all the rest."""
    k = HERE / 'cache/king.npz'; z = dict(np.load(k)); w, h = STRAP; m = 8; full = np.linalg.norm(z['nor'].astype('f4'), axis=2) > 0; px = len(full); half = len(z['shade']) / px; at = []
    for lo_, hi_, o in rein(REIN)[3]:
        I = np.pad(np.cumsum(np.cumsum(full.astype('i4'), 0), 1), ((1, 0), (1, 0))); a, b = h + 2 * m, w + 2 * m; free = np.argwhere(I[a:, b:] - I[:-a, b:] - I[a:, :-b] + I[:-a, :-b] == 0); assert len(free), 'no room for the rein on the sheet'; y, x = free[0] + m; at.append((x, y))
        i = np.linspace(0, len(lo_) - 1, w); row = lambda q: np.stack([np.interp(i, np.arange(len(q)), q[:, j]) for j in range(3)], 1); t = np.linspace(0, 1, h)[:, None, None]; z['pos'][y:y + h, x:x + w] = row(lo_) * (1 - t) + row(hi_) * t; z['nor'][y:y + h, x:x + w] = row(o); z['tan'][y:y + h, x:x + w] = (.5, .5, 1); full[y:y + h, x:x + w] = True
        c = np.round((np.arange(int(y * half), int((y + h) * half) + 1) / half - y) / h, 3)[:, None]; z['shade'][int(y * half):int((y + h) * half) + 1, int(x * half):int((x + w) * half) + 1] = np.stack([.92 + 0 * c, 1 - .55 * np.exp(-((c - .66) / .07) ** 2), .62 + .2 * (c > .72)], 2)      # dark line under its raised edge
    np.savez(k, **z); np.savez(HERE / 'cache/king_rein.npz', spots=np.array(at) / px, size=np.array(STRAP) / px, **{f'line{i}': q for i, q in enumerate(REIN)})
def lamps():
    """Four floodlights on the slope before him (photos 52 and 53), eight-sided."""
    V, N = [], []
    for x, y in ((-1.30, -3.20), (.30, -3.50), (1.05, -3.60), (-1.62, -2.75)):      # all four feet meet the stone, whose rounded end is short at the sides
        q = np.arange(8) * np.pi / 4; a = unit(A(-.35 * x, 1., 1.9)); e1 = unit(np.cross(a, X)); e2 = np.cross(a, e1); at = A(x, y, 6.50); ring_ = lambda h, r: at + a * h + r * (np.cos(q)[:, None] * e1 + np.sin(q)[:, None] * e2); v = np.vstack([ring_(-.16, .018), ring_(-.02, .030), ring_(0, .062), ring_(.15, .068), ring_(.13, .055)]); i = np.arange(8); j = (i + 1) % 8
        f = [t for k in range(4) for t in (np.stack([8 * k + i, 8 * k + j, 8 * k + 8 + j], 1), np.stack([8 * k + i, 8 * k + 8 + j, 8 * k + 8 + i], 1))] + [np.stack([0 * i[1:7] + 32, 32 + i[1:7], 33 + i[1:7]], 1)]; N.append(np.vstack(f) + 40 * len(V)); V.append(v)
    return np.vstack(V), np.vstack(N)

# ---- pictures
TEX = HERE / 'tex_king'
def save(name, a, q=84, half=False):
    """Row 0 = bottom, as Blender has it."""
    if half: a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
    TEX.mkdir(exist_ok=True); im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=False); im.pixels.foreach_set(np.dstack([np.clip(a, 0, 1), np.ones(a.shape[:2])]).astype('f4').ravel()); im.file_format = 'WEBP'; im.filepath_raw = str(TEX / f'{name}.webp'); im.save(quality=q); bpy.data.images.remove(im)
G = .0088
def blur(a, k): return np.mean([np.roll(a, (i, j), (0, 1)) for i in range(-k, k + 1) for j in range(-k, k + 1)], 0)
def heights(reliefs):
    """How far the reliefs stand out of the wall, on their strip of the picture, a cell every G metres."""
    a = np.zeros((int(LEN[-1] / SKIN * (1 - SKIN) / G) + 2, int(ROUND / G) + 2), 'f4')
    for name, (v, _) in reliefs.items(): x, y, d = flat_on(name, v); np.maximum.at(a, ((y / G).astype(int), (x / G).astype(int)), d.astype('f4'))
    b = np.max([np.roll(a, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0); return np.where(a > 0, a, b)      # cells that no point fell into
def paint_king():
    import paint; paint.CACHE, paint.TEX, paint.save = HERE / 'cache', TEX, lambda name, a, q, half=False: save(name, a, dict(c=50, n=44, r=30)[name[-1]], half); ss, K, lerp, noise = paint.ss, paint.C, paint.lerp, paint.noise
    def fn(s):      # broad pale green planes with a few dark runs; the dark sits in hollows and below. Strong on purpose: the light of the walk takes much of it away
        p, n = s.p, s.n; up = n[:, 2]; x, y, z = p.T; big, mid, sm, gr = noise(p, .55, 3, 60), noise(p, .16, 3, 61), noise(p, .035, 3, 62), noise(p, .010, 2, 63); side = ss(.38, .62, np.abs(n[:, 0]) / (np.abs(n[:, 0]) + np.abs(n[:, 1]) + 1e-6))
        def runs(size, seed, st):      # upright noise that does not drift sideways where the surface leans: along the horse on its sides, across it in front and behind
            k = np.sign(x) * 3 + 1; a = noise(np.stack([k, y, z], 1), size, 3, seed, st); b = noise(np.stack([x, k, z], 1), size, 3, seed, st); return (a * side + b * (1 - side)) / np.sqrt(side ** 2 + (1 - side) ** 2)
        run, fine, hair = runs(.065, 64, 9.), runs(.026, 65, 18.), runs(.012, 66, 26.); flat = ss(.55, .85, np.abs(up)); streak = lerp((.60 * run + .60 * fine + .45 * hair)[:, None], (.6 * mid + .5 * sm)[:, None], flat)[:, 0]
        on = lambda *q: np.minimum.reduce([ss(a, b, w) for w, a, b in q]); cloth_ = on((z, 9.95, 10.3), (y, .10, -.25)); harness_ = on((z, 8.65, 8.95), (z, 9.95, 9.75), (np.abs(x + .05), .15, .35), (y, 1.75, 1.6)); harness_ = np.maximum(harness_, on((z, 8.95, 9.1), (z, 9.9, 9.8), (y, -1.7, -1.9), (y, -2.62, -2.5))); knee = np.exp(-(np.linalg.norm(p - A(.42, -3.05, 8.75), axis=1) / .55) ** 2)
        ax = np.abs(x + .05); coat = np.maximum(on((z, 10.05, 10.25), (y, -1.19, -1.11)), on((z, 11.08, 11.15), (z, 12.02, 11.95))) * ss(-.10, -.35, y); legs = on((ax, .58, .66), (z, 8.5, 8.7), (z, 10.55, 10.35), (y, -1.55, -1.42), (y, -.25, -.38)); strap_ = on((z, 9.52, 9.62), (z, 10.7, 10.6), (y, -.88, -.95)) * (s.ao == np.float16(.92))      # coat and arm plates, leg plates, rein: lightest of all in photo 52
        trap = np.maximum.reduce([cloth_, harness_, coat, legs, strap_]); broad = runs(.42, 67, 3.); open_ = ss(.38, .72, s.ao) * ss(-.60, -.15, up); calm = 1 - .80 * open_
        wet = 1.0 * (s.sky - .45) + .35 * up + .92 * streak * calm + .28 * broad + .30 * trap + .12 * big + .06 * gr + .14; base = K(.040, .043, .036) * (1 + .15 * mid + .10 * gr)[:, None]; col = lerp(base, K(.120, .172, .152), ss(-.75, .25, wet)); col = lerp(col, K(.375, .505, .455), ss(.05, 1.0, wet))
        green = np.clip(.30 * ss(.2, .9, up) + .65 * cloth_ + .80 * harness_ + .8 * knee, 0, 1) * ss(-1.2, .8, .4 * mid + .5 * streak + .3 * big); col = lerp(col, K(.300, .560, .490) * (1 + .12 * sm + .16 * streak)[:, None], .95 * green * ss(-.10, .30, s.sky + .25 * s.ao)); col = lerp(col, K(.600, .860, .765) * (1 + .07 * sm + .10 * streak + .08 * mid)[:, None], .92 * np.maximum.reduce([coat, legs, strap_, .75 * harness_, .75 * cloth_]) * ss(-1.9, -.1, .5 * streak + .4 * mid + .3 * big))
        hollow = np.maximum(ss(.88, .42, s.small + .03 * sm), .9 * ss(.62, .22, s.ao + .05 * mid)); nape = on((z, 11.95, 11.97), (z, 12.10, 12.07), (y, -.66, -.60), (np.abs(x + .02), .30, .26)); belly = ss(-.15, -.65, up + .10 * mid); low = np.maximum(ss(8.05, 7.35, z + .10 * big + .12 * run) * (y < 1.8), .85 * ss(1.72, 2.0, y) * (z < 9.6)); dark = np.clip(np.maximum.reduce([.85 * nape, (.96 - .45 * trap - .38 * np.maximum(coat, legs)) * hollow, .80 * belly * (1 - .6 * trap), .62 * low]), 0, 1); col = lerp(col, K(.017, .015, .011), dark)
        drip = ss(.9, 1.7, fine + .4 * run + .3 * hair) * (1 - flat); col = lerp(col, K(.030, .034, .029), .85 * drip * ss(.2, .6, s.sky) * (1 - .45 * open_) * (1 - .8 * trap)); ridge = ss(.965, 1., s.small) * ss(.80, .97, s.ao) * ss(-.3, 1., sm + .4 * streak) * (1 - dark); col = lerp(col, K(.42, .52, .43), .35 * ridge); foot = z < FLOOR + .012; col = np.where(foot[:, None], K(.034, .036, .032) * (1 + .16 * mid + .10 * sm)[:, None], col)
        skin = ss(.03, .22, col @ K(.25, .65, .10)); return col, np.clip(.44 + .46 * skin + .03 * sm, .35, .95), .55 * (1 - skin) * (1 - .8 * hollow), .0005 * sm + .0002 * gr
    S = paint.Sheet('king'); S.write(*S.each(fn))
def paint_stone(reliefs, W=4096, H=2048):
    """Nearly white limestone in blocks: each its own tone, dark thin joints, soot under the lip of the cornice, fine grey runs, dirt at the foot."""
    from concurrent.futures import ThreadPoolExecutor
    from paint import noise as cloud, ss, C as K, lerp, srgb
    def noise(p, *a):      # p with a second place and its share: runs over from one into the other where the half picture of the foot meets itself
        if not isinstance(p, tuple): return cloud(p, *a)
        p, q, w = p; v = cloud(p, *a); k = w < 1; v[k] = (v[k] * w[k] + cloud(q[k], *a) * (1 - w[k])) / np.hypot(w[k], 1 - w[k]) if k.any() else 0; return v
    H_ = H; H = round(H * SKIN); r = np.random.default_rng(12); n0 = round(LOW * H_); L = np.r_[LEN[1] + (np.arange(n0) + .5) / n0 * (LEN[EDGE] - LEN[1]), LEN[EDGE] + (np.arange(H - n0) + .5) / (H - n0) * (LEN[-1] - LEN[EDGE])]; o, z = (np.interp(L, LEN, PROFILE[:, i]) for i in (0, 1)); k = np.clip(np.searchsorted(LEN, L) - 1, 0, len(LEN) - 2); d = np.diff(PROFILE, axis=0)[k]; up = -d[:, 0] / np.linalg.norm(d, axis=1); u = ((np.arange(W) + .5) / W - .5) * ROUND
    beds = np.array([0, 1.27, 1.606, 1.93, 2.13, *GROOVE, 5.10, 5.845, 6.256, 9]); course = np.searchsorted(beds, z) - 1; cut = {}
    for i, m in enumerate((22, 20, 20, 22, *[27] * 7, 24, 22, 20)): cut[i] = np.sort((np.arange(m) + .5 * (i % 2) + r.uniform(-.16, .16, m)) / m * ROUND - ROUND / 2)
    for i, m in enumerate((11, 10, 10, 11)): cut[i] = np.sort((np.arange(m) + .25 + .5 * (i % 2) + r.uniform(-.14, .14, m)) / m * ROUND / 2 - ROUND / 2)      # the foot: one half
    for i, w in ((5, .45), (6, 1.08), (7, 1.04)): cut[i] = cut[i][np.abs(cut[i] + .05) > w]      # no joint between the big letters: it reads as one more I
    tone = {i: np.clip(r.normal(0, 1, (len(c) + 1, 2)), -1.6, 1.6) for i, c in cut.items()}; carved = lambda u, z: ((np.abs(u) < .50) & (z > 3.95) & (z < 5.84)) | (np.hypot(np.abs(u) - (Q + C - .08), z - 4.01) < .59)
    def plain(p, a, b): big, mid, sm, gr = (noise(p, *q) for q in ((1.1, 3, 1), (.30, 4, 2), (.06, 3, 3), (.012, 2, 4))); col = K(.700, .675, .620) * (1 + .048 * a + .020 * big + .022 * mid + .015 * sm + .018 * gr)[:, None]; col = lerp(col, K(.69, .60, .49), .20 * ss(-.2, 2., b + .4 * mid)); return lerp(col, K(.52, .52, .51), .22 * ss(.4, 1.8, noise(p, .55, 4, 7))), big, mid, sm, gr
    def rows(a):
        q = slice(*a); a = a[0]; n = q.stop - a; low = a < n0; x_ = u / 2 - ROUND / 4 if low else u; Z, O, U = (np.broadcast_to(x, (n, W)).ravel() for x in (z[q, None], o[q, None], x_[None])); p = wall(U, Z, O).astype('f4'); p = (p, wall(U + ROUND / 2, Z, O).astype('f4'), ss(0, .6, U + ROUND / 2)) if low else p; much = .3 if low else 1.; N = lambda size, oc, seed, st=1.: noise(p, size, oc, seed, st); st, fine, hair = N(.17, 3, 5, 9.), N(.05, 3, 6, 14.), N(.026, 3, 8, 22.); up_ = np.repeat(up[q], W); side = ss(.75, .3, np.abs(up_))
        near_j = np.full(n * W, 9., 'f4'); tn = np.zeros((n * W, 2), 'f4')
        for i in range(n): c = cut[course[a + i]]; j = np.searchsorted(c, x_); c_ = np.r_[c[-1] - ROUND / 2, c, c[0] + ROUND / 2] if low else np.r_[-99, c, 99]; e = np.minimum(c_[j + 1] - x_, x_ - c_[j]); near_j[i * W:(i + 1) * W] = e; tn[i * W:(i + 1) * W] = tone[course[a + i]][np.where(j == len(c), 0, j)]
        free = ~carved(U, Z); near_j *= np.where((np.abs(U) < Q) | (np.abs(U) > Q + 2 * C), 1 + np.maximum(O, 0) / R, 1) if low else 1; col, big, mid, sm, gr = plain(p, *tn.T); v = np.abs(N(.5, 4, 8, .5)); col = lerp(col, K(.42, .37, .32), .16 * much * ss(.05, 0, v) * ss(0, 1, big)); by = ss(.045, .0, near_j + .008 * mid) * free      # beside a joint
        col = lerp(col, K(.40, .39, .37), .42 * much * side * ss(.7, 1.9, hair + .4 * fine) * ss(-.6, .9, st + .4 * big))      # fine grey runs
        for zt, ln, am in [(g, .26, .26) for g in GROOVE] + [(5.03, .45, .34), (5.845, .42, .38), (1.96, .16, .22), (1.60, .14, .18)]: dd = zt - Z; col = lerp(col, K(.27, .235, .185), am * side * (dd > 0) * ss(1, 0, dd / (ln * ss(-.2, 1.9, st + .5 * fine) + .01)) * ss(-.3, .9, fine + .6 * st))
        dd = 6.262 - Z; rim = (Z > 5.89) & (dd > 0); edge = .098 + .011 * mid + .012 * sm + .017 * st + .05 * by; veil = rim * ss(edge + .012, edge - .012, dd); col = lerp(col, K(.300, .285, .250), veil * np.clip(.62 + .06 * mid + .08 * fine + .22 * by, .3, .88)); col = lerp(col, K(.26, .24, .20), .55 * rim * ss(1.0, 1.7, fine + .5 * st) * ss(.30, .06, dd)); speck = ss(1.35, 1.75, N(.017, 2, 13) + .25 * mid) * rim * ss(.27, .03, dd + .05 * sm); col = lerp(col, K(.060, .055, .045), .80 * speck)      # soot: a veil under the lip, ragged below, with specks of 5 to 15 mm
        slope = Z > 6.262; col = lerp(col, K(.42, .40, .35), .34 * slope * ss(-1.6, 1.8, mid + .3 * sm)); col = lerp(col, K(.30, .285, .25), .45 * slope * ss(.9, 1.7, fine + .5 * st)); col = lerp(col, K(.50, .335, .165), .26 * (slope | rim) * ss(1.0, 2.2, N(.20, 4, 14) + .25 * sm)); under = ss(-.6, -.9, up_); col = lerp(col, K(.42, .37, .30), .45 * under * ss(-1.2, 1., mid))
        crack = (ss(.0048, .0022, near_j + .0004 * sm) if low else ss(.0062, .0030, near_j + .0009 * sm)) * free * (1 - .72 * ((Z > 5.17) & (Z < 5.84)));      # faint behind the letters of the frieze
        bed = np.zeros(n * W)
        for b in (1.27, 1.606): bed = np.maximum(bed, ss(.0080, .0030, np.abs(Z - b) + .0004 * sm) * (O > .4))
        groove = ss(-.012, -.040, O) * (Z < 4.8); line = np.maximum(crack, bed) * (.80 + .20 * ss(-1.5, 0, mid)); col = lerp(col, K(.30, .265, .21), .34 * much * by * ss(-.8, 1., fine + .5 * mid)); col = lerp(col, K(.085, .072, .055) if low else K(.050, .044, .035), np.maximum(.93 * line, .90 * groove))
        foot = ss(1.0, .62, Z + .06 * mid); col = lerp(col, K(.36, .335, .29), .20 * foot * ss(-1., 1., mid + .3 * sm)); col = lerp(col, K(.20, .175, .135), .34 * ss(.085, .0, Z - .612 - .010 * mid - .006 * sm))      # the pavement ends at z .62
        pit = ss(2.2, 2.8, N(.013, 2, 9)); h = .0004 * mid + .0005 * sm + .00022 * gr - .0035 * line - .0012 * pit; return srgb(col * (1 - .16 * pit)[:, None]).reshape(n, W, 3).astype('f4'), h.reshape(n, W).astype('f4')
    with ThreadPoolExecutor(5) as T: got = list(T.map(rows, [(a, min(a + 128, e)) for b, e in ((0, n0), (n0, H)) for a in range(b, e, 128)]))
    # the strip: hollows of the reliefs hold dirt, their edges are washed
    n = H_ - H; tall = n * LEN[-1] / H; high = heights(reliefs)
    t, u_ = np.meshgrid((np.arange(n) + .5) / n * tall, (np.arange(W) + .5) / W * ROUND, indexing='ij'); at = (t / G).astype(int), (u_ / G).astype(int); soft = blur(high, 1); hole, edge = (np.clip(q, 0, 1)[at].ravel() for q in ((blur(high, 4) - soft) / .012, (soft - blur(high, 4)) / .03))
    face = u_.ravel() > PATCH['medal_e'] - .3; mid_ = np.where(u_ > PATCH['medal_w'] - .3, PATCH['medal_w'], PATCH['medal_e']) + .80; bust = (np.hypot(u_ - mid_, t - .73) < .47).ravel(); cast = np.clip((blur(np.maximum.reduce([np.roll(high, -k, 0) for k in (3, 6, 9)]), 2) - soft) / .045, 0, 1)[at].ravel()      # portraits: no dirt in ring and field, only a soft shade below chin and bust
    q = np.stack([u_, t, 0 * t + 30], -1).reshape(-1, 3).astype('f4'); col, big, mid, sm, gr = plain(q, 0, 0); col = lerp(col, K(.22, .185, .135), .90 * hole * ~face * ss(-2.4, .3, mid + .5 * sm)); col = lerp(col, K(.30, .26, .21), face * np.clip(.62 * cast * bust + .45 * hole * bust, 0, .75)) * (1 + .06 * edge)[:, None]; got.append((srgb(col).reshape(n, W, 3).astype('f4'), (.0004 * mid + .0005 * sm).reshape(n, W).astype('f4')))
    c, h = (np.concatenate(x) for x in zip(*got)); step = np.ones(H_) * LEN[-1] / H; step[:H] = np.gradient(L); dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * ROUND / W) * np.where(np.arange(H_) < n0, 2, 1)[:, None]; dy = np.gradient(h, axis=0) / step[:, None]; n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); save('stone_c', c, 84); save('stone_n', n * .5 + .5, 76, True); print('stone mean', (c.mean((0, 1)) * 255).round())

# ---- Blender
NEAR = 40000      # triangles of the bronze
def bake():
    """parts/king_jose/sculpt.py does it: fine shape, light mesh, sheet, bumps and shade."""
    import sculpt; sculpt.HERE = HERE; sculpt.PIECES['king'] = (.0115, NEAR, 3072); sculpt.fields = lambda name, h: [shape(h).mesh()]; sculpt.run('king'); rein_spots()
def material(name, rough=None, bumps=True):
    m = bpy.data.materials.new('figueira_king_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    def pic(k, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(TEX / f'{name}_{k}.webp')); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; L(uv.outputs[0], t.inputs[0]); return t.outputs[0]
    L(pic('c', False), b.inputs['Base Color'])
    if bumps: n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'UVMap'; L(pic('n', True), n.inputs['Color']); L(n.outputs[0], b.inputs['Normal'])
    if rough: b.inputs['Roughness'].default_value = rough
    else: s = nt.nodes.new('ShaderNodeSeparateColor'); L(pic('r', True), s.inputs[0]); L(s.outputs[1], b.inputs['Roughness']); L(s.outputs[2], b.inputs['Metallic'])
    return m
def solid(name, v, f, uv=None, mat=None, tris=None, sharp=0):
    """uv: per corner. tris: thinned out to that many triangles."""
    import sculpt; f = np.asarray(f); o = sculpt.obj('figueira_king_' + name, v, f); me = o.data
    if tris: sculpt.modify(o, 'DECIMATE', ratio=min(1, tris / (len(f) * (f.shape[1] - 2))), use_collapse_triangulate=True)
    if uv is not None: me.uv_layers.new(name='UVMap').uv.foreach_set('vector', np.asarray(uv, 'f4').ravel())
    me.shade_smooth(); sharp and me.set_sharp_from_angle(angle=np.radians(sharp)); mat and me.materials.append(mat); return o
def corner(o): m = o.data; v = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', v); i = np.empty(len(m.loops), 'i4'); m.loops.foreach_get('vertex_index', i); return v.reshape(-1, 3)[i]
count = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)

def far_sheet(lo, hi, px=768):
    """Carries the near bronze's pictures over to the far one's own small sheet: tex_king/far_bronze_*.webp."""
    import sculpt; sculpt.unwrap(lo, 12, 72); sculpt.pick(lo)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; k = s.render.bake; k.use_selected_to_active = True; k.cage_extrusion = .05; k.max_ray_distance = .14; k.margin = 8
    m = bpy.data.materials.new('sheet'); m.use_nodes = True; to = m.node_tree.nodes.new('ShaderNodeTexImage'); m.node_tree.nodes.active = to; lo.data.materials.append(m); was = hi.data.materials[0]
    g = bpy.data.materials.new('glow'); g.use_nodes = True; nt = g.node_tree; uv, pic, em = (nt.nodes.new('ShaderNode' + n) for n in ('UVMap', 'TexImage', 'Emission')); uv.uv_map = 'UVMap'; [nt.links.new(a, b) for a, b in ((uv.outputs[0], pic.inputs[0]), (pic.outputs[0], em.inputs[0]), (em.outputs[0], nt.nodes['Material Output'].inputs[0]))]
    hi.select_set(True)
    for key, kind, samples in (('c', 'EMIT', 16), ('r', 'EMIT', 16), ('n', 'NORMAL', 16)):
        im = to.image = bpy.data.images.new(key, px, px, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; s.cycles.samples = samples
        if kind == 'EMIT': pic.image = bpy.data.images.load(str(TEX / f'king_{key}.webp')); pic.image.colorspace_settings.name = 'sRGB' if key == 'c' else 'Non-Color'
        hi.data.materials[0] = g if kind == 'EMIT' else was; bpy.ops.object.bake(type=kind, **({} if kind == 'EMIT' else dict(normal_space='TANGENT')))
        a = np.empty(px * px * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(px, px, 4)[..., :3]; assert a.any(), 'nothing baked'; print('far sheet', key, a.mean((0, 1)).round(3))
        save('far_bronze_' + key, np.where(a < .0031308, a * 12.92, 1.055 * a.clip(1e-6) ** (1 / 2.4) - .055) if key == 'c' else a, dict(c=58, n=38, r=25)[key], key == 'r')
    hi.data.materials[0] = was; lo.data.materials.clear(); lo.data.materials.append(material('far_bronze'))

def finish():
    import sculpt; from mathutils import Matrix; from mathutils.kdtree import KDTree
    bpy.ops.wm.read_factory_settings(use_empty=True); reliefs = dict(arms=arms(), medal_e=medal(1), medal_w=medal(-1)); paint_stone(reliefs); paint_king(); stone, bronze = material('stone', .82), material('king')
    v, f, wide = ring(PROFILE, 12, 2); uv = np.dstack([wide[..., 0], UP(wide[..., 1] * LEN[-1])]); uv[:len(f) // (len(PROFILE) - 1) * EDGE, :, 0] *= 2; body = solid('pedestal', v, f, uv, stone, sharp=38); wide = np.asarray(wide, 'f4').reshape(-1, 2); body.data.uv_layers.new(name='lightmap', do_init=False).uv.foreach_set('vector', (wide * (1, .74) + (0, .26)).astype('f4').ravel())
    carved = []
    for name, (v, f) in {**reliefs, 'arms': arms(five=False)}.items():
        f = f[(flat_on(name, v)[2] > -.012)[f].any(1)]; i, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 4); v = v[i]; o = solid(name, v, f, tris=11600 if name == 'arms' else 3800, sharp=50)      # what lies inside the wall needs no triangles
        near_ = KDTree(len(v)); [near_.insert(q, i) for i, q in enumerate(v)]; near_.balance(); fv = v[f]; fn = np.cross(fv[:, 2] - fv[:, 0], fv[:, 3] - fv[:, 1]); own = np.zeros_like(v, dtype='f8'); [np.add.at(own, f[:, i], fn) for i in range(4)]; own /= np.linalg.norm(own, axis=1, keepdims=True) + 1e-9; me = o.data; n = np.empty(len(me.loops) * 3, 'f4')
        for g in me.polygons:      # light of the fine shape on the thinned one: each corner looks a little way into its own triangle
            m = g.center
            for l in g.loop_indices: q = me.vertices[me.loops[l].vertex_index].co; near_n = own[near_.find(q + (m - q) * min(1, .012 / ((m - q).length + 1e-9)))[1]]; n[3 * l:3 * l + 3] = near_n if near_n @ np.array(g.normal) > .5 else g.normal
        n = n.reshape(-1, 3); same = {}
        for l, k in enumerate(me.loops):      # corners at one point that look much the same way share one normal: half the file
            for g in same.setdefault(k.vertex_index, []):
                if n[l] @ n[g[0]] > .62: g.append(l); break
            else: same[k.vertex_index].append([l])
        for g in (g for q in same.values() for g in q): n[g] = unit(n[g].sum(0))
        me.normals_split_custom_set(n.reshape(-1, 3))
        a, b, _ = flat_on(name, corner(o)); o.data.uv_layers.new(name='UVMap').uv.foreach_set('vector', np.column_stack([a / ROUND, SKIN + b / LEN[-1] * SKIN]).astype('f4').ravel()); o.data.materials.append(stone); carved.append(o); print(name, count(o))
    v, f = five(); o = solid('five', v, f, np.column_stack(flat_on('arms', v[f].reshape(-1, 3))[:2]) / (ROUND, LEN[-1] / SKIN) + (0, SKIN), stone, sharp=50); carved.append(o); print('five', len(f))
    c = sculpt.join(carved); l = c.data.uv_layers.new(name='lightmap', do_init=False); c.data.uv_layers.active = l; sculpt.edit(); bpy.ops.uv.smart_project(angle_limit=1.4, island_margin=.002); sculpt.done(); l = c.data.uv_layers['lightmap']; w = np.empty(len(c.data.loops) * 2, 'f4'); l.uv.foreach_get('vector', w); l.uv.foreach_set('vector', (w.reshape(-1, 2) * (1, .25)).astype('f4').ravel()); c.data.uv_layers.active = c.data.uv_layers['UVMap']
    body = sculpt.join([body, c]); body.data.uv_layers['UVMap'].active_render = True
    z = np.load(HERE / 'cache/king.npz'); once = np.unique(np.sort(z['f'], 1), axis=0, return_index=True)[1]; once = once[z['v'][z['f'][once], 2].max(1) > 6.60]; skin = z['f'][once]      # the thinning leaves some triangles double, and nobody sees the plate from below
    king = solid('bronze', z['v'], skin, z['uv'][once].reshape(-1, 2), bronze)
    PX = len(z['pos']); im = bpy.data.images.load(str(TEX / 'king_c.webp')); a = np.array(im.pixels, 'f4').reshape(PX, PX, 4)[..., :3].mean(2); a[np.linalg.norm(z['nor'].astype('f4'), axis=2) < .5] = 1; g = a.reshape(128, PX // 128, 128, PX // 128); im = bpy.data.images.load(str(TEX / 'king_r.webp')); q = np.array(im.pixels, 'f4').reshape(*im.size[::-1], 4)[..., 2]; k = len(q) // 128; metal = q.reshape(128, k, 128, k).mean((1, 3)); bpy.data.images.remove(im); im = bpy.data.images.load(str(TEX / 'king_c.webp')); spot = lambda x: np.unravel_index((np.abs(g.mean((1, 3)) - x) + metal + 3 * g.std((1, 3))).argmin() if x > .3 else np.abs(g.max((1, 3)) - x).argmin(), (128, 128)); (i, j) = spot(.24); bpy.data.images.remove(im)      # the letters take their colour from one dark spot of the sheet
    v, f = letters(); lv, lf = lamps(); strap_ = np.load(HERE / 'cache/king_rein.npz'); rv, rf, rs, _ = rein([strap_['line0'], strap_['line1']]); f = np.vstack([f, lf + len(v), rf + len(v) + len(lv)]); v = np.vstack([v, lv, rv]); n = len(f); edge_ = 1.5 / PX; names = solid('letters', v, f, np.vstack([np.tile(((j + .5) / 128, (i + .5) / 128), ((n - len(rf)) * 3, 1)), (strap_['spots'][rs[..., 0].astype(int)] + edge_ + rs[..., 1:] * (strap_['size'] - 2 * edge_)).reshape(-1, 2)]), bronze, sharp=30); print('letters', n, 'bronze', len(skin)); king = sculpt.join([king, names])
    # far version: the outline of the near one in three pieces: pedestal with a small copy of the near picture, bronze with a small sheet of its own, reliefs with a small copy of theirs
    def picture(n): im = bpy.data.images.load(str(TEX / f'{n}.webp')); a = np.array(im.pixels, 'f4').reshape(im.size[1], im.size[0], 4)[..., :3]; bpy.data.images.remove(im); return np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    def thin(p, e):      # leaves out points of the profile that lie within e of the line
        d = p[-1] - p[0]; q = np.abs(d[0] * (p[:, 1] - p[0, 1]) - d[1] * (p[:, 0] - p[0, 0])) / np.linalg.norm(d); k = q.argmax(); return np.vstack([thin(p[:k + 1], e)[:-1], thin(p[k:], e)]) if q[k] > e else p[[0, -1]]
    plain = np.array([q for q in PROFILE if not (2.2 < q[1] < 5.0)]); low = plain[:, 1] < 3; P = np.vstack([thin(plain[low], .016), [(0, g + d) for g in GROOVE for d in (-.012, .022)], thin(plain[~low], .016)]); v1, f1, w1 = ring(P, 10, 1); cols = len(f1) // (len(P) - 1); C1 = picture('stone_c'); h, w = C1.shape[:2]; k = round(LOW * h); C1[:k] = np.tile(C1[:k, ::2], (1, 2, 1))
    up = UP(np.array([LEN[np.linalg.norm(PROFILE - q, axis=1).argmin()] if not 2.2 < q[1] < 5 else np.interp(q[1], PROFILE[26:78, 1], LEN[26:78]) for q in P])) / SKIN; w1[..., 1] = up[np.arange(len(f1)) // cols][:, None]; w1[:, 2:, 1] = up[np.arange(len(f1)) // cols + 1][:, None]
    c = C1[:int(SKIN * h)]; c = .955 * c[np.linspace(0, len(c) - 1, 1536).astype(int)][:, :w // 4 * 4].reshape(384, 4, w // 4, 4, 3).mean((1, 3)); save('far_stone_c', np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055), 78)      # .955: measured, near against far in the pictures 'change_*' (small shadows of the near one are missing here)
    ok = np.linalg.norm(z['nor'][4::24, 4::24].astype('f4'), axis=2) > .5; pick = lambda a: a[4::24, 4::24][ok]; spots, way = pick(z['pos']), pick(z['nor'].astype('f4')); tree = KDTree(len(spots)); [tree.insert(q, i) for i, q in enumerate(spots)]; tree.balance()
    base = solid('far_stone', v1, np.vstack([f1[:, :3], f1[:, [0, 2, 3]]]), np.vstack([w1[:, :3], w1[:, [0, 2, 3]]]), material('far_stone', .82, False), sharp=38); horse = solid('far_bronze', z['v'], skin, tris=5300); near = [[t for _, t, _ in tree.find_n(q.co, 12)] for q in horse.data.vertices]
    own = np.array([q.normal for q in horse.data.vertices]); w8 = (way[near] * own[:, None]).sum(2).clip(0) + 1e-4; n = (way[near] * w8[..., None]).sum(1) + .15 * own; me = horse.data; n = (n / np.linalg.norm(n, axis=1, keepdims=True))[[l.vertex_index for l in me.loops]]
    for g in me.polygons:      # the light of the fine shape on the coarse one; the plate is flat, and its long triangles would smear bent normals into stripes
        if max(me.vertices[i].co.z for i in g.vertices) < FLOOR + .03: n[list(g.loop_indices)] = g.normal
    me.normals_split_custom_set(n)
    far_sheet(horse, king)
    # reliefs: shield, crown and the two portraits as blocks; picture and bumps from the near ones
    parts = [('arms', mirror([(0, 3.97), (.25, 4.08), (.45, 4.37), (.48, 5.2), (.45, 5.8), (0, 5.8)]), .11), ('arms', mirror([(0, 5.19), (.40, 5.19), (.58, 5.31), (.40, 5.45), (0, 5.45)]), .27)] + [(n, np.column_stack([d * (Q + C - .08) + .59 * np.cos(turn), 4.01 + .59 * np.sin(turn)]), .068) for n, d in (('medal_e', 1), ('medal_w', -1)) for turn in [np.linspace(0, 2 * np.pi, 17)[:-1]]]
    span = dict(arms=(PATCH['arms'] - .02, 2.14), medal_e=(PATCH['medal_e'] + .08, 1.28), medal_w=(PATCH['medal_w'] + .08, 1.28)); wide = sum(q[1] for q in span.values()); left = dict(zip(span, np.cumsum([0] + [q[1] for q in span.values()]))); tall = LEN[-1] / SKIN * (1 - SKIN); W2, H2 = 1024, 304
    x, y = np.meshgrid((np.arange(W2) + .5) / W2 * wide, (np.arange(H2) + .5) / H2 * tall); x = np.select([x < left['medal_e'], x < left['medal_w']], [x + span['arms'][0], x - left['medal_e'] + span['medal_e'][0]], x - left['medal_w'] + span['medal_w'][0]); high = blur(heights(reliefs), 1); cell = (y / G).astype(int), (x / G).astype(int)
    c = C1[(SKIN * h + y / tall * (1 - SKIN) * h).astype(int).clip(0, h - 1), (x / ROUND * w).astype(int)] * (1 - .30 * np.clip((blur(high, 5) - high) / .03, 0, 1)[cell])[..., None]; b = np.dstack([-np.gradient(high, G, axis=1)[cell], -np.gradient(high, G, axis=0)[cell], np.ones_like(x)]) * (.8, .8, 1); b /= np.linalg.norm(b, axis=2, keepdims=True); save('far_c', np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055), 86); save('far_n', b * .5 + .5, 84)
    V, N, U, k0 = [], [], [], 0
    for name, sh, out in parts:
        sh = np.array(sh); k = len(sh); q = np.arange(k); v = np.vstack([wall(sh[:, 0], sh[:, 1], out), wall(sh[:, 0], sh[:, 1], 0)]); a, b, _ = flat_on(name, v); f = np.vstack([np.column_stack([0 * q[1:-1], q[1:-1], q[2:]]), np.column_stack([q, k + q, (q + 1) % k]), np.column_stack([(q + 1) % k, k + q, k + (q + 1) % k])]); V.append(v); N.append(f + k0); U.append(np.column_stack([(a - span[name][0] + left[name]) / wide, b / tall])[f]); k0 += 2 * k
    reliefs_far = solid('far_reliefs', np.vstack(V), np.vstack(N), np.vstack(U), material('far', .82), sharp=38)
    far = [base, horse, reliefs_far]
    s = bpy.context.scene; top = bpy.data.collections.new('figueira_king'); s.collection.children.link(top)
    for o in (body, king, *far): o.data.transform(Matrix.Translation((*AT, 0))); s.collection.objects.unlink(o)
    top.objects.link(body); top.objects.link(king); t = count(body) + count(king); print('TRIANGLES', count(body), '+', count(king), '=', t, '| far', [count(o) for o in far]); assert t <= 90000 and sum(map(count, far)) <= 9500
    hi = max((v.co for v in king.data.vertices), key=lambda p: p.z); print('highest point (plume)', tuple(round(q, 2) for q in hi)); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'king.blend'), compress=True, relative_remap=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True); k = bpy.data.collections.new('far'); s.collection.children.link(k); [k.objects.link(o) for o in far]; (HERE / 'cache/king').mkdir(parents=True, exist_ok=True); bpy.data.libraries.write(str(HERE / 'cache/king/far.blend'), {k}, path_remap='ABSOLUTE')
    for name, obs in (('king.glb', (body, king)), ('king_far.glb', far)):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.ops.export_scene.gltf(filepath=str(HERE / ('new_' + name)), export_format='GLB', use_selection=True, export_animations=False, export_image_format='AUTO', export_vertex_color='ACTIVE'); mb = (HERE / ('new_' + name)).stat().st_size / 1e6; print(name, round(mb, 2), 'MB'); assert mb <= (.6 if 'far' in name else 5)
    for name in ('king.glb', 'king_far.glb'): os.replace(HERE / ('new_' + name), HERE / name)      # the walk may read them at any moment

SAME = 'change:109.5,-272,1.8:109.5,-60.4,6.5:28;change_tele:109.5,-272,1.8:109.5,-60.4,6.45:345;change_west:-100,-75,1.8:109.5,-60.4,6.45:345'      # where the near version takes over: 150 m outside the square, 210 m from him; 28 mm as walked, 345 mm to see it large
VIEWS = ';'.join((SAME, 'arms:111.2,-68.6,2.2:109.5,-64,4.9:50', '53:97.21,-73.73,1.49:107.66,-62.23,6.07:34.6', 'front:109.6,-78.5,1.75:109.5,-64,6.2:30', 'east:127,-61,1.75:109.5,-60.4,6.3:30', 'back:100.5,-46,1.75:109.5,-60.4,6.4:30', 'medal_w10:98.3,-63,1.75:107.9,-60.45,4.0:60', 'medal_e10:120.7,-63,1.75:111.1,-60.45,4.0:60', 'staff:101,-73,2:108.6,-62.3,11.3:120', 'rider:103,-72,8:109.4,-61.5,10.6:50'))
def shot(photo, rest):
    """Picture through the camera of photo 52, 53 or 89 with the light of tools/render.py; shot.py of this folder does the work."""
    import json; sys.argv = ['king', '--'] + rest + ['--photo', photo]; code = (HERE / 'shot.py').read_text(); J = json.dumps({k: dict(cam=[*c[:7], c[7] / c[9]], size=c[8:]) for k, c in CAMS.items()}); old = "(HERE / 'data/cams.json').read_text()"; assert old in code; code = code.replace(old, 'JSON').replace('\nif photo:', "\nif 'ground' not in names: R['box']('floor', 40, 200, -160, 60, -1, .25, (.30, .29, .27)); R['box']('terrace', 101, 118.3, -69, -51.6, 0, .5, (.50, .46, .41))\nif photo:", 1)
    exec(compile(code, 'shot.py', 'exec'), {'__file__': str(HERE / 'shot.py'), 'JSON': J, '__name__': 'shot'})

if __name__ == '__main__':
    import bpy; a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if a[:1] == ['shot']: shot(a[1], a[2:])
    else: a = a or ['shape', 'finish']; 'shape' in a and bake(); 'finish' in a and finish()
    if 'look' in a: import subprocess; LOOK = HERE / 'cache/king'; subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '-P', __file__, '--', 'shot', '53', '--out', str(LOOK / 'far.png'), '--blend', 'cache/king/far', '--samples', '40', '--views', SAME + ';arms:111.2,-68.6,2.2:109.5,-64,4.9:50'], check=True); shot('52', ['--out', str(LOOK / 's.png'), '--blend', 'king', '--samples', '40', '--views', VIEWS])
