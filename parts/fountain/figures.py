# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The bronze figures as signed-distance sculpts. Each function takes the voxel size in metres and returns a Sculpt (mesh() gives vertices and quads).
Bodies are modelled life size (1.75 m standing) in the figure's own space - facing -Y, +X its left, Z up, origin on the middle of its base - and scaled when meshed."""
import math
import numpy as np
from sdf import Field, ell, tube, frame, unit, spline, smooth, V

class Sculpt:
    def __init__(s, lo, hi, h, scale): s.scale = scale; s.f = Field(lo, hi, h / scale); s.marks = {}
    def e(s, c, r, R=None, k=.015, **kw): s.f.add(ell(c, r, R), k, **kw)
    def t(s, p, w, t=None, nrm=None, k=.015, n=6, **kw): s.f.add(tube(p, w, t, nrm, n, info=kw.get('disp') is not None), k, **kw)
    def mesh(s): v, q = s.f.mesh(); return v * s.scale, q

def ik(a, c, l1, l2, pole):
    """Middle joint of a two-bone limb from a to c (c is pulled in if out of reach), bent towards pole."""
    d = c - a; n = np.linalg.norm(d); u = d / n; n = min(n, (l1 + l2) * .995); c = a + u * n
    x = (l1 * l1 - l2 * l2 + n * n) / (2 * n); p = unit(pole - u * (pole @ u)); return a + u * x + p * math.sqrt(max(l1 * l1 - x * x, 0)), c

def strands(n, twist=0., amp=.003): return lambda X, Y, Z, U: amp * np.sin(U[1] * n + U[0] * twist)

def scales(size=.046, amp=.006):
    """Overlapping fish scales on a tube: rows along its length, staggered round it."""
    def d(X, Y, Z, U):
        u = U[0] / size; row = np.floor(u); v = U[1] * U[2] / (size * .9) + .5 * (row % 2); fu = u - row; fv = v - np.floor(v) - .5
        return -amp * (fu ** .7 * np.sqrt(np.clip(1 - (2 * fv) ** 2, 0, 1)) - .35)
    return d

# ---------- anatomy
def head(b, c, R, sex=0, puff=0.):
    """Skull, face, ears and neck stump round the head centre c; columns of R are the head's left, back and up."""
    P = lambda x, y, z: c + R @ (x, y, z); e = lambda p, r, k=.012, **kw: b.e(P(*p), r, R, k, **kw)
    e((0, .012, .028), (.074, .093, .083), .02); e((0, -.028, -.045), (.060 - .004 * sex, .068, .082), .03); e((0, -.066, -.106), (.027 - .004 * sex, .022, .022), .02)
    for sx in (1, -1):
        e((sx * .047, -.058, -.030), (.024, .022, .022 + .01 * puff), .025); e((sx * .05, -.012, -.075), (.022, .03, .028), .03)               # cheekbone, jaw angle
        if puff: e((sx * .042, -.07, -.062), (.022, .022, .022), .02)
        b.t([P(sx * .054, -.074, .014), P(sx * .032, -.093, .021), P(sx * .008, -.096, .014)], .0085, k=.014)                                  # brow
        e((sx * .031, -.092, -.004), (.017, .012, .0105), .008, sub=True); e((sx * .031, -.0795, -.005), .0125, .004)                           # socket, eyeball
        b.t([P(sx * .045, -.085, -.001), P(sx * .031, -.093, .0035), P(sx * .017, -.088, -.003)], .0035, k=.005)                               # upper lid
        e((sx * .0775, .008, -.008), (.008, .017, .029), .008); e((sx * .084, .003, -.004), (.005, .009, .017), .006, sub=True)                 # ear
        e((sx * .014, -.104, -.047), (.010, .010, .008), .008)                                                                                 # nostril wing
    b.t([P(0, -.094, .006), P(0, -.107, -.02), P(0, -.120, -.042)], [.010, .011, .015], k=.012)                                                # nose
    b.t([P(-.024, -.088, -.071), P(0, -.104, -.0665), P(.024, -.088, -.071)], [.004, .0075, .004], k=.008)                                     # lips
    b.t([P(-.021, -.087, -.079), P(0, -.101, -.082), P(.021, -.087, -.079)], [.004, .0085, .004], k=.008)
    b.t([P(-.026, -.091, -.0745), P(0, -.108, -.0745), P(.026, -.091, -.0745)], .0025, k=.004, sub=True)

def torso(b, pc, Rp, cc, Rc, nb, sex=0, muscle=1.):
    """Pelvis at pc, ribcage at cc, neck base nb. Returns the shoulder and hip joints, left then right."""
    w = lambda m, f: m + (f - m) * sex; sh, hp = [], []; mid = (pc + cc) / 2 - .012 * Rc[:, 1]
    b.e(cc, (w(.150, .132), w(.110, .098), .165), Rc, .03); b.e(pc, (w(.158, .170), w(.112, .118), .105), Rp, .03)
    b.t([pc + .03 * Rp[:, 2], mid, cc - .06 * Rc[:, 2]], [w(.14, .15), w(.124, .118), w(.138, .124)], [.10, .09, .10], nrm=Rc[:, 1], k=.06)
    b.t([cc + Rc @ (0, .03, .10), nb, nb + .05 * unit(nb - cc)], [.075, .056 - .006 * sex, .05 - .006 * sex], k=.04)                           # neck root
    for sx in (1, -1):
        s = cc + Rc @ (sx * w(.185, .163), .005, .125); sh.append(s); hp.append(pc + Rp @ (sx * .09, -.02, -.045))
        b.t([nb - .01 * Rc[:, 2], cc + Rc @ (sx * .10, .025, .145), s], [.05, .048, .042], k=.04)                                              # trapezius, collar
        b.e(s, (w(.060, .052), w(.060, .054), w(.068, .062)), Rc, .045)                                                                         # deltoid
        if sex: b.e(cc + Rc @ (sx * .068, -.088, .018), (.054, .044, .056), Rc, .04)
        else: b.e(cc + Rc @ (sx * .076, -.082, .062), (.078, .034 * muscle, .062), Rc, .03)                                                    # pectoral
        b.e(cc + Rc @ (sx * .082, .092, .07), (.058, .022, .075), Rc, .04); b.e(cc + Rc @ (sx * w(.135, .118), .03, -.03), (.03, .06, .10), Rc, .05)   # shoulder blade, flank
        b.e(pc + Rp @ (sx * .082, .08, -.03), (.086, .078, .09), Rp, .04)                                                                      # buttock
        b.t([nb + Rc @ (sx * .035, -.035, -.005), cc + Rc @ (sx * .15, -.05, .125)], .011, k=.02)                                              # collarbone
    b.t([pc + Rp @ (0, .122, .03), mid + .1 * Rc[:, 1], cc + Rc @ (0, .116, .05), nb + .05 * Rc[:, 1]], .012, k=.035, sub=True)                 # spine furrow
    if not sex:
        b.t([cc + Rc @ (0, -.118, -.06), pc + Rp @ (0, -.118, .07)], .007 * muscle, k=.025, sub=True)                                          # belly line
        for sx in (1, -1): b.t([cc + Rc @ (sx * .02, -.112, -.075), cc + Rc @ (sx * .095, -.09, -.11), cc + Rc @ (sx * .14, -.03, -.13)], .007 * muscle, k=.03, sub=True)   # rib arch
    b.e(cc + Rc @ (0, -.1, .09), (.012, .012, .03), Rc, .03, sub=True)                                                                         # breastbone hollow
    return sh, hp

def hand(b, wr, d, pn, curl=.3, sex=0, spread=.0, thumb=1.):
    """Hand from the wrist wr along d; pn is the direction the palm faces; fingers bend by curl radians at each joint."""
    d = unit(d); pn = unit(pn - d * (pn @ d)); ac = np.cross(pn, d); m = 1 - .1 * sex
    b.e(wr + d * .045 * m, (.040 * m, .048 * m, .014 * m), np.stack([ac, d, pn], 1), .012)
    for i, (L, r) in enumerate(((.074, .0085), (.082, .009), (.077, .0085), (.060, .0075))):
        o = (i - 1.5) * .0205 * m; p = [wr + d * (.088 - .006 * abs(i - 1.2)) * m + ac * o]; di = unit(d + ac * (i - 1.5) * spread)
        for j, f in enumerate((.48, .29, .23)):
            a = curl * (j + .6); p.append(p[-1] + (di * math.cos(a) + pn * math.sin(a)) * L * f * m)
        b.t(p, [r * m, r * m * .95, r * m * .88, r * m * .75], k=.006, n=3)
    t0 = wr + d * .03 * m - ac * .034 * m * thumb + pn * .008; td = unit(d * .7 - ac * .5 * thumb + pn * (.3 + curl * .5))
    b.t([wr + d * .015 - ac * .02 * thumb, t0, t0 + td * .038 * m, t0 + td * .038 * m + unit(td + pn * curl) * .03 * m], [.014 * m, .012 * m, .0095 * m, .008 * m], k=.008, n=3)

def arm(b, sh, wr, pole, sex=0, muscle=1.):
    """Upper arm and forearm from the shoulder joint to the wrist target, elbow bent towards pole. Returns elbow and wrist."""
    m = 1 - .07 * sex; el, wr = ik(sh, wr, .30, .255, pole); u = unit(el - sh); v = wr - el; side = unit(np.cross(u, v) if np.linalg.norm(np.cross(u, v)) > 1e-6 else V(1, 0, 0))
    b.t([sh, sh + (el - sh) * .5, el], [.052 * m, .050 * m, .040 * m], k=.04)
    if not sex: b.e(sh + (el - sh) * .5 + unit(v - u * (v @ u)) * .012, (.036 * muscle, .036 * muscle, .085), frame(np.cross(u, side), u), .03)   # biceps towards the forearm
    b.e(el - unit(v - u * (v @ u)) * .012, .033 * m, None, .02)                                                                                # elbow point
    b.t([el, el + v * .28, el + v * .7, wr], [.040 * m, .044 * m, .033 * m, .027 * m], [.036 * m, .038 * m, .027 * m, .019 * m], nrm=side, k=.02)
    return el, wr

def fin(b, p, d, n, size=.17, lobes=7, spread=1.9):
    """Fan-shaped tail fin from p along d in the plane with normal n."""
    d = unit(d); n = unit(n - d * (n @ d)); sd = np.cross(n, d)
    for i in range(lobes):
        a = (i / (lobes - 1) - .5) * spread; L = size * (1 - .35 * abs(i / (lobes - 1) - .5) ** 1.5 * 2) * (1 + .12 * math.sin(i * 2.4)); q = d * math.cos(a) + sd * math.sin(a)
        b.t([p, p + q * L * .55 + n * .012 * math.sin(i * 1.7), p + q * L], [.022, .034, .016], [.012, .008, .004], nrm=n, k=.018, n=4)

def leaves(b, c, R, rx, ry, n=10, L=.11, drop=.75, w=.042, z=0., seed=0):
    """Fringe of pointed leaves hanging round the hips where skin turns to scales."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = (i + .5 * rng.random()) / n * 2 * math.pi; out = R @ (math.cos(a), math.sin(a), 0); p = c + R @ (rx * math.cos(a), ry * math.sin(a), z); l = L * (.8 + .4 * rng.random())
        tip = p + (out * (1 - drop) - R[:, 2] * drop) * l + out * .02; b.t([p, (p + tip) / 2 + out * .022, tip], [w * .8, w, .008], [.014, .011, .005], nrm=out, k=.012, n=4)

# ---------- pool figures
def pool_figure(h, sex):
    """Mermaid (sex 1) or triton (0) kneeling on a coiled double fish tail, head thrown back, blowing a shell horn held in both hands."""
    b = Sculpt((-.56, -.62, -.01), (.56, .50, 1.28), h, 1.3); zb = .077; Z = V(0, 0, zb)
    b.f.add(((-.285, -.285, 0), (.285, .285, zb), lambda X, Y, Z_: np.maximum(np.maximum(abs(X) - .285, abs(Y) - .285), np.maximum(-Z_, Z_ - zb)).astype(np.float32)), .004)   # plate
    pc = V(0, .10, .34) + Z; Rp = frame(V(0, -1, -.08), V(0, .08, 1)); cc = V(0, .095, .63) + Z; Rc = frame(V(.06, -1, .14), V(0, .14, 1)); nb = V(0, .125, .815) + Z
    hc = V(-.005, .155, .945) + Z; Rh = frame(V(-.10, -.80, .58), V(.0, .58, .80)); sh, hp = torso(b, pc, Rp, cc, Rc, nb, sex); head(b, hc, Rh, sex, puff=1)
    b.t([nb, hc + Rh @ (0, .03, -.07)], [.054 - .006 * sex, .05 - .006 * sex], k=.03)
    # horn: from the lips up along the jet
    mouth = hc + Rh @ (0, -.106, -.074); d = unit(V(-.02, -.42, .91)); tip = mouth + d * .33; b.marks['jet'] = tip * b.scale; b.marks['dir'] = d
    b.t([mouth - d * .01, mouth + d * .10, mouth + d * .22, tip], [.012, .022, .04, .062], k=.006, disp=strands(5, 60, .003)); b.e(tip + d * .02, (.05, .05, .05), None, .01, sub=True)
    for i, sx in enumerate((-1, 1)):       # right hand next to the lips with the elbow low, left hand further up the horn with the elbow out (triton: both low)
        g = mouth + d * (.085 + .10 * i); out = unit(V(sx, 0, 0) - d * d[0] * sx); rr = .02 + .012 * i; wr = g + out * (rr + .05) - d * .035 + V(0, .0, -.035)
        pole = V(sx * .35, -.35, -1) if sx < 0 or not sex else V(1, -.35, -.12)
        el, wr = arm(b, sh[0 if sx > 0 else 1], wr, pole, sex); hand(b, wr, unit(g + out * (rr + .012) + d * .02 - wr), -out + V(0, .3, 0), curl=1.0, sex=sex, thumb=sx)
    # scaled thighs and the two tails
    kn = [V(.185, -.235, .12) + Z, V(-.195, -.225, .12) + Z]; sc = scales()
    for i in (0, 1): b.t([hp[i], (hp[i] + kn[i]) / 2 + V(0, 0, .04), kn[i]], [.108, .108, .088], k=.05, disp=sc)
    b.e(V(0, .10, .15) + Z, (.22, .19, .13), None, .06)
    left = np.array([kn[0], (.30, -.08, .09), (.34, .12, .095), (.25, .30, .10), (.03, .36, .095), (-.19, .31, .085), (-.31, .17, .055)]); left[1:] += Z
    b.t(left, [.088, .10, .105, .10, .085, .062, .04], [.085, .09, .095, .09, .075, .055, .03], nrm=V(0, 0, 1), k=.035, disp=sc)
    fin(b, left[-1], V(-.7, -.7, .05), V(0, .1, 1), .19, 6, 1.7)
    right = np.array([kn[1], (-.30, -.06, .085), (-.41, -.13, .09), (-.43, -.31, .13), (-.385, -.40, .27), (-.34, -.385, .41)]); right[1:] += Z
    b.t(right, [.088, .088, .076, .064, .052, .042], k=.035, disp=sc); fin(b, right[-1], V(.15, -.05, 1), V(-.6, -.8, .1), .24, 7, 2.1)
    leaves(b, pc, Rp, .17, .13, 9, .19, .72, w=.062, z=.035, seed=3 + sex); leaves(b, pc, Rp, .165, .125, 8, .12, .6, w=.05, z=.06, seed=13 + sex)
    # hair
    P = lambda x, y, z: hc + Rh @ (x, y, z)
    if sex:       # thick wavy locks down the back, rolled hair round the face
        for i in range(6):
            a = (i - 2.5) / 2.5; x = a * .06; ph = i * 2.1; end = V(a * .12, .15, .60 - .07 * abs(a) + .05 * math.sin(i * 3.1)) + Z; top = P(x * 1.15, .112, -.01); p = [P(x * .5, -.02, .112), P(x, .065, .092), top]
            for t in (.25, .5, .75, 1.): q = top + (end - top) * t; p.append(q + V(.028 * math.sin(ph + t * 7), .03 * math.sin(t * 3.1) + .012 * math.cos(ph + t * 6), 0))
            b.t(p, [.034, .04, .044, .042, .04, .034, .016], [.02, .026, .03, .03, .028, .024, .012], nrm=V(0, 1, .3), k=.01, disp=strands(5, 18 + 5 * math.sin(i), .004))
        for sx in (1, -1): b.t([P(sx * .02, -.075, .085), P(sx * .068, -.04, .06), P(sx * .088, .02, .0), P(sx * .075, .075, -.05)], [.022, .03, .032, .024], k=.012, disp=strands(5, 40, .004))
        b.e(P(0, .075, .075), (.06, .05, .05), Rh, .02)
    else:
        rng = np.random.default_rng(5)
        for i in range(70):
            a, t = rng.random() * 6.283, rng.random() ** .7 * 1.75; x, y, z = .078 * math.sin(t) * math.cos(a), .012 + .097 * math.sin(t) * math.sin(a), .03 + .088 * math.cos(t)
            if y < -.055 and z < .075: continue
            q = P(x, y, z); o = unit(q - hc); s_ = np.cross(o, rng.normal(size=3)); b.t([q - s_ * .012, q + o * .012, q + s_ * .012 + o * .004], [.011, .016, .009], k=.008, n=3, disp=strands(4, 90, .003))
    return b

def mermaid(h=.006): return pool_figure(h, 1)
def triton(h=.006): return pool_figure(h, 0)
