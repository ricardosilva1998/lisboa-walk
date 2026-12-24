# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two river gods on the half pediments of the Arco da Rua Augusta (ARCH.md), numpy signed distances, no Blender needed but its python:
<Blender python> parts/statues/arch_river.py w|e|both [save|saved] [views, see VIEWS]   the pictures go to $OUT/river_<w|e>.jpg. Photos 445, 488, 407 for looking only.
Points are written as (a, y, z) in metres: a = out from the arch along the scroll (x = -a west, +a east), y back, z up, in the figure's frame of FIGURES.md.
The sculpting runs at 1 / K, about life size: the blend and tube margins of sdf.py are made for people. Head and hands are finer fields of their own that stand in the body."""
import cap, sys, os, math, json, pathlib, numpy as np
from sdf import Field, ell, tube, spline, smooth, unit, V
K = 3.4
LINE = np.array([(-.3, 1.69), (0, 1.73), (.3, 1.67), (.6, 1.51), (.9, 1.27), (1.2, 1.03), (1.6, .72), (2.0, .48), (2.3, .35), (2.6, .28)]) - (.35, 1.53)      # top of the scroll (a, z) as the arch has it, measured in 488; front at y -.5
ROLL = (2.89, -.86, .47)                                                                                                              # the small roll: a, z, radius

def turn(yaw, pitch=0, roll=0):
    """Columns: the part's own left, back, up. yaw > 0 looks to +x, pitch > 0 looks down, roll > 0 leans to +x."""
    y, p, r = np.radians([yaw, pitch, roll]); c, s = math.cos, math.sin
    return np.array([[c(y), -s(y), 0], [s(y), c(y), 0], [0, 0, 1]]) @ np.array([[c(r), 0, s(r)], [0, 1, 0], [-s(r), 0, c(r)]]) @ np.array([[1, 0, 0], [0, c(p), -s(p)], [0, s(p), c(p)]])
rows = lambda n: n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)

class God:
    def __init__(s, g, h): s.g, s.h = g, h; lo, hi = sorted((g * -1.6, g * 3.6)); s.f = Field(V(lo, -1.2, -1.45) / K, V(hi, 1.0, 2.3) / K, h / K); s.body = s.f; s.parts = [(s.f, 0, 1)]
    def part(s, lo, hi, h, C=0, z=1): s.f = Field(np.asarray(lo) / K, np.asarray(hi) / K, h * s.h / K); s.parts.append((s.f, C, z))      # what follows goes into a finer field of its own, h x the body's cells, and is made z times as big round C at the end
    def pieces(s): import arch_out as o; return [o.main_pieces(C + (v * K - C) * z, o.tris(q)) for (v, q), C, z in ((f.mesh(), C, z) for f, C, z in s.parts)]
    def mask(s, C, R, z):
        """The face as a closed piece of its own, cut out of the head by an egg to the hairline and into the beard: it keeps its own share of triangles, the hair cannot eat it."""
        f = s.f; q = (C + R @ V(0, -.30, -.045)) / K; cut = lambda e: f.like().add(ell(q, (V(.262, .26, .305) - e) / K, R), 1e-4, m=.2).d; s.head = f.like(), C, z; s.head[0].d = f.d.copy(); a = f.like(); a.d = np.maximum(f.d, cut(0)); s.parts.append((a, C, z)); f.d = np.maximum(f.d, -cut(.02))
    def p(s, *q): return np.asarray(q if len(q) == 3 else q[0], float) * (s.g, 1, 1)
    def L(s, *q): return [s.p(v) for v in q]
    def ball(s, c, r, R=None, k=.1, sub=False): s.f.add(ell(np.asarray(c, float) / K, np.asarray(r, float) / K, R), k=k / K, sub=sub)
    def bar(s, P, w, t=None, nrm=None, k=.1, sub=False, n=8): s.f.add(tube(np.asarray(P, float) / K, np.asarray(w, float) / K, None if t is None else np.asarray(t, float) / K, nrm, n=n), k=k / K, sub=sub)
    def fold(s, pts, w=.06, up=.07, k=.03, steep=.7, sink=.25, ends=(.3, .22)):
        """A raised ridge: pts (a, z) as seen from the front, laid on what is there; or (a, y, z) pushed onto the nearest surface. steep leans it to one side."""
        pts = np.asarray(pts, float); f = s.f
        if pts.shape[1] == 2:
            q = spline(np.column_stack([pts, pts[:, :1] * 0]), 5)[:, :2]; ys = f.ax[1]; out = []
            for a, z in q:
                c = np.column_stack([np.full(len(ys), s.g * a / K), ys, np.full(len(ys), z / K)]); i = np.nonzero(f.at(c) < 0)[0]; out.append(ys[i[0]] if len(i) else np.nan)
            y = np.array(out, float); ok = np.isfinite(y)
            if not ok.any(): return
            y = np.interp(np.arange(len(y)), np.nonzero(ok)[0], y[ok]); n0 = max(1, len(y) // 12); y = np.convolve(np.pad(y, n0, mode='edge'), np.ones(2 * n0 + 1) / (2 * n0 + 1), 'valid'); q = np.column_stack([s.g * q[:, 0] / K, y, q[:, 1] / K])
        else: q = f.hug(spline(pts * (s.g, 1, 1) / K, 5))
        n = f.grad(q); t = np.gradient(q, axis=0); side = np.cross(rows(t), n); u = np.linspace(0, 1, len(q)); e = np.sqrt(np.clip(np.minimum(u / ends[0], (1 - u) / ends[1]), .02, 1)); W, H = w * e / K, up * e / K
        f.add(tube(q + n * (H * (1 - sink) * .4)[:, None], W, H, rows(n + side * steep), n=1), k=k / K)
    def seat(s, deep=.07):
        """Cut the underside along the scroll, a little inside it: what lies in the scroll costs no triangles."""
        f = s.f; X, Z = f.ax[0][:, None] * K * s.g, f.ax[2][None, :] * K; d = (np.interp(X, LINE[:, 0], LINE[:, 1]) - deep - Z) * .85; r = ROLL[2] - deep - np.hypot(X - ROLL[0], Z - ROLL[1]); d = np.maximum(np.where(X < 2.4, d, -9), r)[:, None, :] / K
        d = np.where(f.ax[1][None, :, None] * K > -.52, d, -1); f.d = np.maximum(f.d, d.astype(np.float32))

# ---- body -------------------------------------------------------------------------------------------------------------------------------------
def trunk(s, B, R, sh=(0, 0), w=.62):
    """Strong old man from the hip centre B along the axes R: chest, belly with its folds, collar bones. sh: how far each shoulder (right, left) is lifted. Gives the shoulder joints."""
    q = lambda l, b, u: B + R @ V(l, b, u); m = lambda *P: [q(*v) for v in P]
    s.ball(q(0, .04, 0), (.54, .40, .36), R); s.ball(q(0, .0, .36), (.47, .36, .36), R, .2); s.ball(q(0, .05, .78), (.57, .39, .50), R, .2)
    s.bar(m((-w * .9, .06, 1.10 + sh[0] * .8), (0, .06, 1.10), (w * .9, .06, 1.10 + sh[1] * .8)), [.23, .27, .23], [.21, .23, .21], R @ V(0, -1, 0), k=.2)
    s.ball(q(0, -.10, 1.20), (.44, .20, .17), R, .16)
    for i, l in enumerate((-1, 1)):
        s.ball(q(l * .56, -.02, .64), (.16, .26, .34), R, .15)                                                                          # broad back muscle beside the ribs
        s.ball(q(l * .27, -.215, .93 + sh[i] * .4), (.33, .150, .215), R @ turn(0, 0, l * 16), .07); s.bar(m((l * .10, -.305, .79), (l * .28, -.315, .755), (l * .46, -.23, .84)), [.045, .06, .05], k=.13)                                                                 # chest muscle, clear lower edge
        s.ball(q(l * (w + .04), .04, 1.08 + sh[i]), (.235, .27, .30), R, .16)                                                                                    # shoulder
        s.bar(m((l * .10, .16, 1.55), (l * .34, .13, 1.36 + sh[i] * .5), (l * w, .10, 1.24 + sh[i])), [.17, .185, .12], k=.2)
        s.bar(m((l * .06, -.245, 1.23), (l * .24, -.235, 1.27 + sh[i] * .4), (l * .42, -.14, 1.31 + sh[i] * .7), (l * .60, -.02, 1.33 + sh[i])), [.035, .036, .036, .03], k=.07)     # collar bone
        s.bar(m((l * .08, -.325, .62), (l * .22, -.325, .50), (l * .37, -.27, .36)), [.02, .038, .035], k=.18)                                                     # edge of the ribs
        s.ball(q(l * .14, -.325, .47), (.13, .055, .10), R, .07)
    s.bar(m((-.36, -.24, .285), (0, -.325, .255), (.36, -.24, .285)), [.05, .085, .05], k=.06); s.bar(m((-.40, -.22, .11), (0, -.34, .09), (.40, -.22, .11)), [.07, .115, .07], k=.05)      # two soft rolls where he bends
    s.ball(q(0, -.415, .185), (.03, .05, .026), R, .025, True); s.bar(m((0, -.385, .95), (0, -.375, .70)), [.018, .018], k=.06, sub=True)
    return q(-w - .02, .04, 1.08 + sh[0]), q(w + .02, .04, 1.08 + sh[1])

def arm(s, S, E, W, up=V(0, -1, 0)):
    """Upper arm and forearm; up: the side of the biceps."""
    S, E, W = map(np.asarray, (S, E, W)); d = unit(E - S); b = unit(up - d * (up @ d)); at = lambda u, o=0: S + (E - S) * u + b * o
    s.bar([at(0), at(.35), at(.7), at(1)], [.215, .195, .165, .145], k=.12); s.bar([at(.22, .05), at(.52, .075), at(.86, .03)], [.10, .135, .07], k=.10); s.bar([at(.12, -.04), at(.45, -.08), at(.85, -.04)], [.11, .125, .08], k=.10)
    s.ball(E - b * .05, (.125, .125, .125), k=.08); s.bar([E, E * .68 + W * .32, E * .3 + W * .7, W], [.145, .155, .115, .088], [.14, .15, .10, .072], b, k=.08)

def leg(s, H, N, A):
    """Bare leg from hip H over knee N to ankle A."""
    H, N, A = map(np.asarray, (H, N, A)); b = unit((H + A) / 2 - N); t, c = unit(N - H), unit(A - N); th = lambda u, o=0: H + (N - H) * u + b * o; sn = lambda u, o=0: N + (A - N) * u + b * o; R = np.stack([np.cross(b, c), b, c], 1); x = R[:, 0]
    s.bar([th(0), th(.35), th(.72), th(.93, .02)], [.36, .32, .235, .20], k=.15); s.bar([th(.40, -.10), th(.70, -.09), th(.90, -.055)], [.17, .15, .10], k=.12)
    for l in (-1, 1): s.ball(th(.86, -.02) + x * l * .12, (.075, .08, .14), np.stack([x, np.cross(t, x), t], 1), .06)                          # muscle ends above the knee
    s.ball(N - b * .085, (.095, .070, .110), R, .035); s.ball(N + b * .02, (.175, .16, .17), R, .10); s.ball(sn(.19, -.095), (.06, .05, .08), R, .05)      # knee cap, knee, shin head
    s.bar([sn(0, .02), sn(.25, .035), sn(.55, .03), sn(.85, .0), sn(1)], [.16, .165, .135, .095, .10], k=.10); s.ball(sn(.33, .10) + x * .05, (.115, .11, .25), R, .06); s.ball(sn(.37, .10) - x * .06, (.105, .10, .27), R, .06)
    s.bar([sn(.18, -.09), sn(.5, -.075), sn(.88, -.065)], [.035, .035, .03], k=.09)
    for l in (-1, 1): s.ball(A + x * l * .085 - c * .01, (.045, .06, .06), R, .05)

def foot(s, heel, toe, side, l=.86):
    """Foot from the heel's end to the tips of the toes, sole down; side = direction of the big toe. Give the ankle about .28 over the heel."""
    heel, toe = np.asarray(heel, float), np.asarray(toe, float); d = unit(toe - heel); l = np.linalg.norm(toe - heel); x = unit(np.asarray(side, float) - d * (np.asarray(side, float) @ d)); n = np.cross(d, x); n = n * np.sign(n[2]); q = lambda a, w, u: heel + d * a * l + x * w + n * u; R = np.stack([x, d, n], 1)
    s.ball(q(.13, 0, .13), (.115, .13, .13), R, .06); s.bar([q(.20, 0, .27), q(.38, .015, .20), q(.58, .02, .135), q(.74, .01, .10)], [.105, .115, .135, .15], [.13, .11, .085, .065], n, k=.08); s.ball(q(.72, .09, .085), (.085, .13, .075), R, .05); s.ball(q(.70, -.10, .07), (.07, .14, .06), R, .05)
    for i, (w, e, r) in enumerate(((.105, 1.0, .052), (.035, .98, .038), (-.025, .95, .036), (-.08, .90, .034), (-.128, .85, .033))): s.bar([q(.70, w * .9, .085), q(e - .10, w, .085), q(e - .02, w * 1.02, .048)], [r, r * 1.05, r], k=.018)

def hand(s, W, d, n, thumb, bend=(.3, .6, .5), spread=.05, fist=False, h=.5, size=1.):
    """Hand in a field of its own, from the wrist W along d, n = out of its back, thumb = the side (+1 or -1 along d x n) of the thumb; bend: turn of the three finger joints."""
    W = np.asarray(W, float); d = unit(d); n = np.asarray(n, float); n = unit(n - d * (n @ d)); x = np.cross(d, n) * thumb; R = np.stack([x, d, n], 1); s.part(W - .75, W + .75, h); z = size; q = lambda a, w, u: W + (d * a + x * w + n * u) * z; bar = lambda P, w, t=None, k=.02: s.bar(P, np.asarray(w) * z, None if t is None else np.asarray(t) * z, n, k * z)
    bar([q(-.16, 0, 0), q(0, 0, 0), q(.10, .0, .0), q(.24, 0, .0), q(.32, .0, -.005)], [.055, .085, .115, .145, .14], [.05, .068, .068, .062, .055], .03); s.ball(q(.13, .10, -.05), V(.06, .12, .055) * z, R, .05 * z)
    for i, (l, r) in enumerate(((.33, .038), (.37, .040), (.345, .038), (.28, .033))):
        o = (1.5 - i) * .073; b = bend if not fist else (1.45, 1.55, .9); P = [q(.24, o * .85, .012), q(.325, o, .012 if not fist else .0)]; a = 0; e = (1.5 - i) * spread; s.ball(P[1] + n * .012 * z, V(.040, .05, .034) * z, R, .02 * z)
        for part, turn_ in zip((.46, .30, .24), b): a += turn_ * (1 + .10 * (i - 1)); P.append(P[-1] + (d * math.cos(a) - n * math.sin(a) + x * e * math.cos(a)) * l * part * z)
        bar(P, [r * .8, r * 1.1, r * 1.12, r, r * .82], None, .010)
    if fist: bar([q(.06, .10, -.03), q(.17, .18, -.03), q(.30, .205, -.045), q(.42, .20, -.05), q(.485, .235, -.05)], [.05, .056, .050, .048, .036], None, .015)
    else: bar([q(.06, .10, -.03), q(.17, .19, -.06), q(.27, .225, -.11), q(.37, .215, -.17)], [.05, .05, .044, .034], None, .025)

def urn(s, C, A, r=.34, water=()):
    """Round jar lying on its side: mouth with a thick rolled rim at C, opening along A, belly behind it; the water that runs out as raised strands."""
    A = unit(A); x = unit(np.cross(A, (0, 0, 1))); z = np.cross(x, A); R = np.stack([x, -A, z], 1); C = np.asarray(C, float); s.ball(C - A * .50, (.42, .46, .44), R, .02); s.bar([C - A * .35, C - A * .10], [r * .92, r * .86], k=.06); t = np.linspace(0, math.tau, 25)
    s.bar([C + (x * math.cos(i) + z * math.sin(i)) * r for i in t], [.115] * 25, k=.02, n=2); s.ball(C + A * .06, (r * .80, .34, r * .80), R, .02, True)
    for P, w in water: s.bar(s.L(*P), w, k=.03)

# ---- heads ------------------------------------------------------------------------------------------------------------------------------------
def face(s, C, R, mouth=.0):
    """Head without hair, .82 m from chin to crown, eye line at C: brow, lids, long straight nose, cheekbones, lower lip."""
    q = lambda *v: C + R @ V(*v); m = lambda *P: [q(*v) for v in P]
    s.ball(q(0, .09, .10), (.285, .36, .33), R, .05); s.ball(q(0, -.05, -.12), (.235, .26, .33), R, .10); s.ball(q(0, -.155, .17), (.225, .165, .17), R, .08); s.bar(m((-.12, -.285, .16), (0, -.318, .17), (.12, -.285, .16)), [.05, .055, .05], k=.08)
    for l in (-1, 1):
        s.ball(q(l * .112, -.350, -.012), (.082, .080, .052), R, .035, True)                                                                  # socket
        s.ball(q(l * .108, -.240, -.012), (.066, .060, .060), R, .008)                                                                         # eye
        lid = lambda z0, z1, dy=0: m(*[(l * (.108 + .074 * u), -.240 - .062 * math.sqrt(max(0, 1 - .78 * u * u)) + .012 * max(0, u) + dy, -.012 + z0 + (z1 - z0) * (1 - u * u) - .008 * u) for u in np.linspace(-1, 1, 7)])
        s.bar(lid(-.002, .032, -.006), [.008, .012, .014, .015, .014, .012, .009], k=.006, n=2); s.bar(lid(-.004, -.034), [.007, .009, .010, .010, .010, .009, .007], k=.012, n=2)
        s.bar(m((l * .035, -.322, .050), (l * .105, -.325, .078), (l * .18, -.285, .070), (l * .235, -.205, .025)), [.030, .032, .030, .024], k=.045)            # brow, falling at the outer end
        s.bar(m((l * .10, -.245, -.105), (l * .175, -.205, -.090), (l * .24, -.11, -.055)), [.040, .046, .032], k=.10)            # cheekbone
        s.bar(m((l * .050, -.335, -.145), (l * .095, -.285, -.215)), [.022, .026], k=.05); s.ball(q(l * .043, -.350, -.150), (.032, .042, .028), R, .02)
    s.bar(m((0, -.325, .075), (0, -.352, .02), (0, -.385, -.055), (0, -.425, -.125), (0, -.425, -.155)), [.040, .032, .035, .042, .036], k=.03)
    s.ball(q(0, -.305, -.262), (.075, .045, .024), R, .02); s.ball(q(0, -.29, -.36), (.10, .08, .07), R, .05)
    if mouth: s.ball(q(0, -.345, -.232), (.070, .055, mouth), R, .012, True)

def tress(s, C, R, P, w, lam=.26, amp=.03, ph=0., k=.006, mid=V(0, .1, .0), n=3, rng=None, flat=.85):
    """One lock of n strands that wave together: P its middle line in head axes (left, back, up), w its half width along it."""
    P = spline(np.asarray(P, float), 10); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(8, int(L[-1] / .028)); u = np.linspace(0, 1, m); P = np.stack([np.interp(u * L[-1], L, P[:, i]) for i in range(3)], 1); w = np.interp(u, np.linspace(0, 1, len(w)), w)
    T = rows(np.gradient(P, axis=0)); out = P - mid; out[:, 2] *= .35; N = rows(out - T * (out * T).sum(1, keepdims=True)); S = np.cross(T, N); a = u * L[-1] / lam * math.tau + ph; g = smooth(0, .25, u) * amp
    for j in range(n):
        o = 0 if n == 1 else (j / (n - 1) * 2 - 1); f = .40 + .22 * (rng.random() if rng is not None else .5); b = a + .6 * o; W = w * (f if n > 1 else 1) * (1 + .10 * np.cos(b))
        X = P + S * (np.sin(b) * g + o * w * .78 * (1 - .45 * u))[:, None] + N * (np.cos(b) * g * .30 - abs(o) * w * .30 + (rng.uniform(-.016, .020) if rng is not None else 0))[:, None]
        s.bar(C + X @ R.T, W, W * flat, N @ R.T, k, n=1)

def beard(s, C, R, rng, tips, amp=.026, lam=.20, width=.044, wide=0.):
    """Moustache, and three layers of waved locks from the cheeks, the jaw and the chin that gather in the two tips (x, y, z)."""
    s.ball(C + R @ V(0, -.17, -.40), (.195 + wide, .15, .19), R, .06)
    for l in (-1, 1): s.ball(C + R @ V(l * (.185 + wide * .5), -.09, -.24), (.075, .15, .17), R, .06); s.ball(C + R @ V(l * .125, -.205, -.27), (.09, .10, .12), R, .05)
    for (tx, ty, tz) in tips: s.bar([C + R @ V(tx * .6, -.20, -.42), C + R @ V(tx, ty + .03, tz * .55 - .20), C + R @ V(tx, ty + .03, tz + .10)], [.13, .11, .045], k=.05)
    for l, (tx, ty, tz) in zip((-1, 1), tips):
        for i, (x, y, z, e, dx, dy, k) in enumerate(((.265, .00, -.10, .60, .10, .10, 5), (.255, -.09, -.16, .72, .09, .04, 6), (.225, -.17, -.17, .84, .065, .0, 5), (.18, -.235, -.20, .93, .035, -.03, 4), (.12, -.275, -.34, 1.0, .005, -.05, 3), (.235, -.14, -.24, .76, .06, -.02, 3), (.16, -.25, -.30, .88, .06, -.055, 3), (.085, -.29, -.36, .80, .0, -.07, 3), *([] if wide else [(.028, -.315, -.325, .92, -.055, -.065, 3)]), (.055, -.30, -.355, .97, -.035, -.045, 3))):
            z1 = tz * e; x1 = tx + l * dx; y1 = ty + dy; zm = (z + z1) / 2; bulge = .055 if i > 1 else .03
            x += wide; dx += wide * 1.4; tress(s, C, R, [(l * x, y, z), (l * (x + .012), y - bulge * .8, z * .65 + z1 * .35), ((l * x + x1) / 2 + l * .02, (y + y1) / 2 - bulge, zm * .75 + z1 * .25), (x1, y1, z1)], [width * .55, width * 1.0, width * 1.0, width * .62, width * .16], lam * rng.uniform(1.0, 1.45), amp * (1.2 + .6 * rng.random()), rng.uniform(0, 6.3), rng=rng)
        tress(s, C, R, [(l * .012, -.375, -.205), (l * .07, -.365, -.222), (l * .125, -.325, -.285), (l * .155, -.30, -.38), (l * .13, -.32, -.47)], [.026, .036, .036, .030, .010], .3, .012, .5, rng=rng, n=2)      # moustache
        tress(s, C, R, [(l * .25, -.10, -.03), (l * .262, -.12, -.14), (l * .24, -.17, -.26), (l * .20, -.22, -.38)], [.02, .036, .036, .015], .17, .02, l + 1., rng=rng, n=2)

def west(h):
    s = God(-1, h); p, L = s.p, s.L
    # mass: trunk by the arch, the far (right) leg bare and bent high, its foot over the small roll; the near one under the cloth on the scroll
    B = p(-.02, .12, .52); SR, SL = trunk(s, B, turn(-4, -3, 6), (-.03, .03)); s.bar([p(-.20, .16, 1.72), p(-.20, .05, 2.10)], [.22, .20], k=.15)
    leg(s, p(.42, .16, .46), p(1.90, -.08, .60), p(2.41, -.27, -.36)); foot(s, p(2.39, -.24, -.64), p(3.18, -.36, -.34), V(0, -1, 0))
    s.bar(L((.10, -.10, .36), (.72, -.28, .28), (1.24, -.38, .00)), [.38, .33, .27], k=.15); s.bar(L((1.24, -.38, .0), (1.32, -.34, -.40), (1.42, -.28, -.85)), [.25, .22, .20], k=.08)
    urn(s, p(-.62, -.42, .47), p(.30, -.94, -.08), water=[(((-.70, -.10, .50), (-.60 + .06 * i, -.42, .56), (-.52 + .11 * i, -.60 + .02 * i, .44 - .03 * abs(i)), (-.48 + .12 * i, -.60 + .02 * i, .12)), (.09, .065, .055, .06)) for i in (-1.3, -.4, .5, 1.3, 2.1)])
    # cloth: over the hips and the near leg to the scroll, and between the legs
    s.bar(L((-.42, -.16, .42), (-.05, -.26, .50), (.45, -.10, .60), (.80, .10, .62)), [.14, .17, .20, .16], k=.12); s.ball(p(.80, -.02, .10), (.62, .40, .30), turn(0, 0, -22), .12)
    s.bar(L((1.25, -.20, -.20), (1.46, -.18, -.75), (1.66, -.16, -1.0)), [.26, .30, .20], [.24, .20, .12], V(0, -1, 0), k=.10)
    s.bar(L((.45, -.26, -.10), (.80, -.28, -.42), (1.15, -.28, -.70), (1.50, -.26, -.98)), [.16, .18, .18, .16], [.14, .15, .15, .13], V(0, -1, 0), k=.10)      # what lies along the scroll: no sky between cloth and stone
    # arms: his left over the jar, his right forward with the cloth round it
    E = p(-1.10, .08, .88); W = p(-.84, -.32, .81); arm(s, SL, E, W, V(.2, -1, 0)); F = p(.98, .30, 1.00); W2 = p(1.56, .06, 1.15); arm(s, SR, F, W2, p(1, -.4, .3))
    s.bar(L((.86, .26, 1.08), (.98, .27, 1.02), (1.30, .16, 1.05), (1.50, .08, 1.13)), [.22, .23, .18, .145], k=.04); s.bar(L((.88, .22, .84), (1.12, .18, .82), (1.42, .08, .95)), [.17, .17, .10], k=.08)
    s.seat(); s.body = s.f
    for i, (a, l, w) in enumerate(((.80, .10, .034), (.92, .05, .040), (1.02, -.05, .030), (1.13, .09, .038), (1.27, -.03, .028), (1.36, .05, .034), (1.47, .02, .026))): s.fold([(a + l, 1.24 - .06 * abs(a - .9)), (a + .02, 1.05), (a + .02 - l * .5, .88), (a + .06 - l, .70 + .16 * (a - .66))], w, .06, .025, ends=(.12, .25))
    for P, w, u in WEST: s.fold(P, w, u)
    hand(s, W, p(.38, -.90, -.10), V(0, -.2, 1), 1, (1.15, .40, .2), .015, size=1.12); hand(s, W2, p(1, -.05, .12), V(0, 1, .12), -1, fist=True, size=1.0)
    # head: turned to the west and a little down; long waves from a middle parting to the shoulder, long beard in two tips
    C = p(-.19, -.10, 2.36); R = turn(-22, 21, 2); s.part(C - (.68, .85, 1.0), C + (.68, .75, .66), .5, C, .88); rng = np.random.default_rng(7); s.bar([C + V(.03, .22, -.72), C + V(.01, .14, -.30)], [.19, .22], k=.12); face(s, C, R, mouth=.020)
    s.ball(C + R @ V(0, .13, .12), (.300, .355, .325), R, .04)
    for l in (-1, 1):
        s.bar([C + R @ V(l * .05, -.17, .385), C + R @ V(l * .19, -.15, .33), C + R @ V(l * .265, -.05, .15)], [.06, .07, .06], k=.04); s.ball(C + R @ V(l * .125, -.165, .345), (.135, .125, .10), R, .04); s.bar([C + R @ V(l * .12, .26, -.10), C + R @ V(l * .19, .24, -.34), C + R @ V(l * .18, .24, -.50)], [.15, .14, .08], k=.05)
        s.bar([C + R @ V(l * .27, .14, .05), C + R @ V(l * .28, .16, -.20), C + R @ V(l * .23, .20, -.40)], [.075, .10, .07], k=.06)
        for j, (az, y0, z1, w) in enumerate(((48, -.23, -.02, .050), (62, -.20, -.36, .055), (76, -.14, -.46, .058), (92, -.07, -.50, .056), (108, .0, -.52, .060), (124, .08, -.50, .058), (140, .16, -.54, .060), (157, .24, -.52, .060), (173, .30, -.54, .055))):
            c, d = math.sin(math.radians(az)), -math.cos(math.radians(az)); r = lambda th, f=1.: (l * c * math.cos(math.radians(th)) * .345 * f, .11 + d * math.cos(math.radians(th)) * .385 * f, .12 + math.sin(math.radians(th)) * .345 * f)
            top = (l * .02, y0, .455 - 1.1 * max(0, -y0 - .1) ** 1.5 - .5 * max(0, y0 - .1) ** 1.5); P = [top, r(58, 1.13), r(30, 1.12), r(2, 1.13), (l * c * .39, .12 + d * .41, z1 * .45), (l * c * .35, .15 + d * .35, z1)]
            if j == 0: P = [top, (l * .12, -.285, .42), (l * .225, -.225, .30), (l * .285, -.13, .14), (l * .30, -.08, -.02), (l * .29, -.05, -.16)]
            tress(s, C, R, P, [w * .6, w * 1.05, w, w, w * .95, w * .35], .32 + .06 * rng.random(), .038, .6 * j + (l > 0) * 1.7, rng=rng)
        for y0, a0 in ((-.24, .5), (-.12, 2.)): tress(s, C, R, [(l * .015, y0, .43 if y0 < -.2 else .47), (l * .07, y0 - .07, .475 if y0 < -.2 else .50), (l * .17, y0 - .03, .42), (l * .26, y0 + .06, .28)], [.035, .055, .05, .02], .22, .020, a0, rng=rng)      # the wave that stands up beside the parting
    beard(s, C, R, rng, ((-.085, -.30, -.93), (.10, -.30, -.95))); s.mask(C, R, .88)
    return s
WEST = [([(-.45, .36), (-.15, .47), (.20, .60), (.60, .72)], .06, .07), ([(-.42, .28), (-.05, .36), (.35, .50), (.75, .58), (1.0, .48)], .055, .07), ([(-.30, .24), (.10, .27), (.45, .36), (.80, .34)], .05, .06),
        ([(.30, .40), (.62, .42), (.95, .30), (1.18, .24)], .05, .055), ([(.62, .44), (.80, .32), (.90, .16)], .045, .05), ([(1.02, .32), (1.12, .16), (1.12, -.02)], .04, .05),
        ([(.30, .14), (.62, -.05), (.95, -.30), (1.30, -.60), (1.62, -.86)], .05, .07), ([(.55, .06), (.90, -.16), (1.18, -.42), (1.45, -.70)], .045, .06), ([(1.40, .10), (1.46, -.15), (1.34, -.42), (1.42, -.72), (1.66, -.92)], .05, .07), ([(1.50, -.0), (1.60, -.30), (1.58, -.62), (1.78, -.98)], .05, .07), ([(1.24, .02), (1.18, -.24), (1.00, -.44)], .04, .045)]

def east(h):
    s = God(1, h); p, L = s.p, s.L
    # thighs almost level, both knees by the shield, shins under the cloth into the dip, feet before the small roll
    B = p(-.27, .12, .56); SR, SL = trunk(s, B, turn(5, -2, -8), (.06, .04), .54); s.bar([p(-.47, .18, 1.80), p(-.45, .06, 2.18)], [.22, .20], k=.15)
    s.bar(L((-.10, .20, .50), (.75, .14, .48), (1.62, .02, .30)), [.38, .32, .245], k=.15); s.bar(L((1.62, .02, .28), (1.88, .0, -.24), (2.01, -.05, -.80)), [.235, .20, .13], k=.08)
    s.bar(L((-.20, -.10, .42), (.60, -.22, .34), (1.36, -.28, .18)), [.38, .34, .255], k=.15); s.bar(L((1.36, -.28, .16), (1.62, -.28, -.34), (1.84, -.27, -.88)), [.245, .205, .14], k=.08)
    s.bar(L((1.35, -.12, .0), (1.65, -.12, -.44), (1.95, -.14, -.90)), [.30, .30, .22], [.22, .20, .16], V(0, -1, 0), k=.10); s.ball(p(.70, -.05, .16), (.75, .42, .26), turn(0, 0, 14), .12)
    foot(s, p(1.74, -.22, -1.04), p(2.12, -.54, -1.16), V(-.3, -1, 0)); foot(s, p(1.92, .0, -1.02), p(2.22, -.36, -1.08), V(-.3, -1, 0))
    s.bar(L((.45, -.26, -.12), (.80, -.28, -.42), (1.20, -.28, -.74), (1.66, -.26, -1.04), (2.0, -.24, -1.18)), [.16, .18, .18, .16, .10], [.14, .15, .15, .13, .09], V(0, -1, 0), k=.08)      # cloth along the scroll
    urn(s, p(-.72, -.42, .50), p(.34, -.94, -.06), water=[(((-.80, -.10, .52), (-.70 + .06 * i, -.42, .56), (-.62 + .11 * i, -.60 + .02 * i, .42 - .03 * abs(i)), (-.58 + .12 * i, -.60 + .02 * i, .12)), (.09, .065, .055, .06)) for i in (-1.2, -.2, .8, 1.6)])
    # the shield behind his knees: border, inner line, a ship in low relief
    c = p(1.42, .30, .30); T = turn(0, -10, -6); at = lambda x, z, o=0: c + T @ V(x, -.05 - o, z); s.ball(c, (.74, .10, 1.0), T, .03); t = np.linspace(0, math.tau, 33); s.bar([at(.68 * math.cos(x), .94 * math.sin(x), .02) for x in t], [.075] * 33, k=.02, n=2); s.bar([at(.52 * math.cos(x), .72 * math.sin(x), .03) for x in t], [.022] * 33, k=.02, n=2)
    s.bar([at(-.14, .36, .06), at(.12, .27, .08), at(.38, .38, .06)], [.06, .10, .05], k=.03); s.bar([at(.12, .30, .08), at(.12, .74, .05)], [.03, .025], k=.02); nf = T @ V(0, -1, 0)
    for x, z0, z1, w in ((-.02, .66, .47, .10), (.27, .72, .47, .12)): s.bar([at(x, z0, .06), at(x + .02, (z0 + z1) / 2, .09), at(x, z1, .07)], [w * .7, w, w * 1.1], [.04, .05, .04], nf, k=.012); s.bar([at(x - w * .8, z0 + .02, .07), at(x + w * .8, z0 + .02, .07)], [.02, .02], k=.01)
    for z in (.16, .06, -.04): s.bar([at(-.35 + .1 * i, z + .025 * (-1) ** i, .05) for i in range(8)], [.022] * 8, k=.015)
    # arms: his right over the jar; his left, under the cloak, on top of the shield
    E = p(-1.04, .02, 1.00); W = p(-.78, -.32, .94); arm(s, SR, E, W, V(.2, -1, 0)); F = p(.66, .22, 1.02); W2 = p(1.34, .20, 1.20); arm(s, SL, F, W2, V(0, -.6, 1))
    s.bar([SL + V(-.48, .12, .26), SL + V(-.18, .02, .18), SL + V(.16, .02, -.10), SL + V(.40, .06, -.42), F], [.13, .24, .28, .27, .24], k=.10); s.bar([SL + V(-.44, .0, .26), SL + V(-.40, -.26, .0), SL + V(-.30, -.33, -.45), p(.12, -.28, .95), p(.32, -.22, .72)], [.10, .16, .20, .20, .16], [.07, .08, .09, .09, .08], V(0, -1, .1), k=.06)
    s.bar([F, p(1.0, .18, 1.06), p(1.34, .18, 1.15)], [.23, .20, .15], k=.06); s.bar(L((.50, .06, .84), (.80, .10, .80), (1.10, .14, .92)), [.22, .20, .14], k=.10)
    s.seat(); s.body = s.f
    for i, (a, l, w) in enumerate(((.56, .10, .05), (.72, .04, .045), (.86, -.05, .05), (.98, .03, .04), (1.10, -.02, .042), (1.21, .0, .036))): s.fold([(a + l, 1.30 - .06 * i % .1), (a + .02, 1.08), (a - l * .5, .88), (a + .03 - l, .68 + .05 * i)], w, .06, .025, ends=(.12, .25))
    for P, w, u in EAST: s.fold(P, w, u)
    hand(s, W, p(.50, -.85, -.12), V(0, -.2, 1), -1, (1.0, .4, .2), .015, size=1.12); hand(s, W2, p(1, -.12, .18), V(0, -.15, 1), -1, (.55, .55, .3), .02, size=1.05)
    # head: straight, a little down; short thick curls like a cap, long square beard in upright waves
    C = p(-.45, -.10, 2.43); R = turn(-4, 22, -1); s.part(C - (.62, .85, .97), C + (.62, .75, .62), .5, C, .88); rng = np.random.default_rng(3); s.bar([C + V(-.01, .22, -.72), C + V(0, .14, -.30)], [.20, .22], k=.12); face(s, C, R)
    s.ball(C + R @ V(0, .12, .12), (.300, .365, .335), R, .04); n = 92
    for i in range(n):      # curls: short hooks spread evenly over the skull, the lowest row in front over the brow
        z = 1 - (i + .5) / n * 1.35; az = i * 2.39996; e = V(math.sin(az) * math.sqrt(max(0, 1 - z * z)), -math.cos(az) * math.sqrt(max(0, 1 - z * z)), z)
        if (e[1] < -.35 and z < .20) or (abs(e[0]) > .6 and e[1] < .05 and z < .0): continue
        front = e[1] < -.3 and z < .55; c = V(0, .12, .12) + e * (.312, .378 + .055 * front, .345); a = unit(np.cross(e, (0, 0, 1)) + 1e-6); b = np.cross(e, a); a0 = rng.uniform(0, 6.3) if z > .55 else rng.normal(2.6, .5); r = rng.uniform(.050, .066) + .012 * front; q = np.linspace(0, 4.2, 9) + a0; rad = r * np.linspace(1.25, .45, 9)
        s.bar(C + (c + np.outer(np.cos(q) * rad, a) + np.outer(np.sin(q) * rad, b) + np.outer(np.linspace(0, .022, 9), e)) @ R.T, np.linspace(.022, .034, 9), k=.010, n=2)
    for l in (-1, 1): s.ball(C + R @ V(l * .285, .10, -.07), (.03, .055, .085), R, .02)      # ears
    beard(s, C, R, rng, ((-.12, -.27, -.90), (.12, -.27, -.88)), .024, .17, .048, .022); s.mask(C, R, .88)
    return s
EAST = [([(-.42, .46), (.0, .52), (.45, .60), (.95, .62)], .06, .07), ([(-.30, .34), (.15, .36), (.65, .44), (1.10, .44)], .05, .06), ([(.05, .20), (.45, .16), (.90, .12), (1.25, .18)], .05, .065),
        ([(-.17, 1.98), (-.06, 1.62), (.00, 1.25), (.06, .95), (.28, .70)], .05, .085), ([(.06, 1.98), (.20, 1.62), (.28, 1.25), (.34, .92)], .045, .055), ([(.22, 1.86), (.40, 1.52), (.52, 1.22), (.52, .95)], .045, .055),
        ([(1.42, .22), (1.52, -.06), (1.66, -.38), (1.88, -.72)], .05, .065), ([(1.25, .08), (1.34, -.20), (1.52, -.50), (1.74, -.82)], .05, .07), ([(1.64, .30), (1.80, .0), (1.92, -.30), (2.12, -.62)], .05, .06), ([(1.06, .02), (1.22, -.22), (1.44, -.54), (1.62, -.80)], .045, .06), ([(1.45, -.50), (1.75, -.47), (2.06, -.34)], .04, .04), ([(1.66, -.80), (1.92, -.72), (2.14, -.56)], .04, .04)]

# ---- pictures ---------------------------------------------------------------------------------------------------------------------------------
def ledge(g):
    """The arch's scroll, flat sides, only for the pictures."""
    P = np.vstack([(-1.32, -.70), (-1.20, -.25), (-.95, .03), LINE]); P = np.vstack([P, [(ROLL[0] - ROLL[2] * math.cos(t), ROLL[1] - ROLL[2] * math.sin(t)) for t in (.9, .5)]]); n = len(P); row = lambda y, z: np.column_stack([g * P[:, 0], np.full(n, y), z]); v = np.vstack([row(-.5, P[:, 1] * 0 - 1.53), row(-.5, P[:, 1]), row(.6, P[:, 1])]); q = [(i + k * n, i + 1 + k * n, i + 1 + (k + 1) * n, i + (k + 1) * n) for k in (0, 1) for i in range(n - 1)]
    for c, z, r in ((-.45, -.70, .60), ROLL):
        t = np.arange(32) * math.tau / 32; o = len(v); C = np.column_stack([g * (c + r * np.cos(t)), t * 0 - .56, z + r * np.sin(t)]); v = np.vstack([v, C, C + (0, 1.16, 0), [(g * c, -.56, z)]]); q += [(o + i, o + (i + 1) % 32, o + 32 + (i + 1) % 32, o + 32 + i) for i in range(32)] + [(o + 64, o + i, o + (i + 1) % 32, o + 64) for i in range(32)]
    q = np.array(q); return v, q if g > 0 else q[:, ::-1]

CAMS = json.loads((pathlib.Path(__file__).resolve().parents[1] / 'arch/cams.json').read_text()); CAMS['445'] = dict(size=[1920, 1272], cam=[-4.437, -35.140, 1.7, -.2863, .5598, .1143, 14958.8, 0.])      # 445 fitted to points of 488 and the scroll, about 8 cm
VIEWS = {'488': ('488', (400, 640, 220, 170), (1228, 640, 220, 170)), '445': ('445', (0, 0, 1920, 1272), None), 'head': ('407', (-25, 1107, 160, 160), (1789, 1110, 160, 160)), 'head445': ('445', (1360, 10, 420, 560), None), 'hand445': ('445', (1220, 350, 700, 700), None), 'fist445': ('445', (700, 560, 560, 280), None),
         'plaza': (None, (-9, -30), 5.0), 'face': (None, (0, -26), 1.7), 'out': (None, (14, -20), 5.0), 'in': (None, (-12, -18), 5.0)}      # camera of a photo and its crop west, east (407 is about 70 px off out there); or the walker's place (a, y) and the picture's height
def look(name, g, v, f, n=None, col=None, px=700):
    """The figure on the scroll through the camera of a photo (same crop), or as a walker sees it: eye 1.7 m over the ground, 20.95 under the figure's foot line."""
    import arch_out as o; a, b = ledge(g); b = o.tris(b); nv = o.normals(a, b); n = o.normals(v, f) if n is None else n; col = np.full((len(v), 3), 205.) * (1, .97, .91) if col is None else col
    T = np.vstack([v, a]), np.vstack([f, b + len(v)]); more = dict(n=np.vstack([n, nv]), col=np.vstack([col, nv * 0 + (188, 181, 168)]), sun=(-.55, -.55, .63) if '445' in name else (.40, -.62, .67)); cam, *q = VIEWS[name]; q = q[g > 0] if cam else q
    if not cam: return o.picture(None, *T, (g * q[0][0], q[0][1], 1.7 - 20.95), (g * -.3, 0, 2.2) if name == 'face' else (g * 1.0, 0, .9), q[1], px, **more)
    (W, H), (u, w, e, h, t, r, F, sy) = CAMS[cam]['size'], CAMS[cam]['cam']; x0, y0, w0, h0 = q; X, Y = np.meshgrid(x0 + (np.arange(round(px * w0 / h0)) + .5) * h0 / px, y0 + (np.arange(px) + .5) * h0 / px); fw = V(math.sin(h) * math.cos(t), math.cos(h) * math.cos(t), math.sin(t)); rt = V(math.cos(h), -math.sin(h), 0); up = np.cross(rt, fw)
    A, B = X - W / 2, Y - H / 2 - sy; D = fw + ((A * math.cos(r) + B * math.sin(r)) / F)[..., None] * rt + ((A * math.sin(r) - B * math.cos(r)) / F)[..., None] * up; m = unit(D[px // 2, D.shape[1] // 2]); eye = V(u, w, e) - (g * 12.35, -3.85, 20.95); dist = np.linalg.norm(eye - (g * .5, 0, .8)); rt = unit(np.cross(m, (0, 0, 1))); up = np.cross(rt, m); z = D @ m; a, b = D @ rt / z, D @ up / z
    size = 2.04 * max(np.abs(b).max(), np.abs(a).max()) * dist; N = round(px * 1.3); im = o.picture(None, *T, eye, eye + m * dist, size, N, **more); return im[np.clip((N / 2 - N / size * dist * b).astype(int), 0, N - 1), np.clip((N / 2 + N / size * dist * a).astype(int), 0, N - 1)]

def heal(name, s, P):
    """Hair and face are two pieces of one head: normals and shade of both, in the saved file, from the uncut head, so that no seam shows."""
    import arch_out as o; v, f, col, n = o.read(name); fld, C, z = s.head; q = (C + (v - C) / z) / K; on = (np.abs(fld.at(q)) * K < .02) & np.all((q > fld.lo + .02) & (q < fld.lo + (fld.n - 1) * fld.h - .02), 1) & (v[:, 2] > C[2] - .85); w = v[on]; m = fld.grad(q[on])
    h, g = fld.mesh(); h = C + (h * K - C) * z; g = o.tris(g); parts = P[:3] + [(h, g)]; k = np.cumsum([0] + [len(a) for a, _ in parts]); V_, F_ = np.vstack([a for a, _ in parts] + [w]), np.vstack([b + i for (_, b), i in zip(parts, k)])
    dark = np.maximum(o.shade(V_, F_, np.vstack([o.normals(*a) for a in parts] + [m]))[k[-1]:], .9 * o.shade(np.vstack([h, w]), g, np.vstack([o.normals(h, g), m]), .013)[len(h):])
    n[on], col = m, col.astype(float); col[on] = o.stone(w, m, dark); o.write(name, v, f, col, n)
back = lambda v, y=.12, k=.3: np.column_stack([v[:, 0], np.where(v[:, 1] > y, y + (v[:, 1] - y) * k, v[:, 1]), v[:, 2]])      # for the thinning: nobody sees the back, it is pressed flat and gets few triangles
if __name__ == '__main__':      # sculpt w, e or both; `save` writes the game files and shows them (near, far) instead of the fine shape, `saved` only shows them
    import arch_out as o, OpenImageIO as oi; A = sys.argv[1:]; H = float(os.environ.get('CELL', .03)); views = [a for a in A if a in VIEWS] or ['488']; px = int(os.environ.get('PX', 700))
    for n, g, make in (('w', -1, west), ('e', 1, east)):
        if A[0] not in (n, 'both'): continue
        if 'saved' not in A:
            s = make(H); P = s.pieces(); print(n, [len(f) for _, f in P], P[0][0].min(0).round(2), P[0][0].max(0).round(2), flush=True); k = np.cumsum([0] + [len(v) for v, _ in P]); got = [(np.vstack([v for v, _ in P]), np.vstack([f + i for (_, f), i in zip(P, k)]))]
            if 'save' in A: o.save_parts(f'arch_river_{n}', [(*q, *c) for q, c in zip(P, ((4200, 980), (500, 110), (500, 110), (4000, 900), (1800, 400)))], warp={0: back, 3: back}); [heal(f'arch_river_{n}{e}', s, P) for e in ('', '_far')]
        if 'save' in A or 'saved' in A: got = [(r[0], r[1], r[3], r[2]) for r in (o.read(f'arch_river_{n}'), o.read(f'arch_river_{n}_far'))]
        im = np.vstack([np.hstack([look(k, g, *m, px=px) for k in views if not (g > 0 and '445' in k)]) for m in got]); w = oi.ImageOutput.create(p := os.environ.get('OUT', '/tmp') + f'/river_{n}.jpg'); w.open(p, oi.ImageSpec(im.shape[1], im.shape[0], 3, 'uint8')); w.write_image(np.ascontiguousarray(im)); w.close()
