# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The lion beside the Marquês de Pombal: lion(h) on the grid of top.py (same LO, HI; frame there).
Order matters: body, mass of the mane, head, then the locks from the back to the face, each cutting a dark gap round itself, last the ears."""
import pathlib, sys
sys.path.insert(1, str(pathlib.Path(__file__).resolve().parents[1] / 'king_jose'))
import numpy as np
from horse import *
from people import person, sdf
from cloth import *
LO, HI = (-1.98, -3.05, -1.05), (1.98, 3.15, 8.32)
tools = lambda F: (lambda p, w, t=None, n=None, k=.03, **kw: F.add(tube(p, w, t, n), k, **kw), lambda c, r, k=.03, R=None, **kw: F.add(ell(c, r, R), k, **kw))
CX = .87      # middle of the body
E0, R = A(.41, -2.30, 3.86), sdf.frame((-.38, -.90, -.16), (0, 0, 1))      # head: L(to its left, forwards, up)
L = lambda x, f, z: E0 + R @ A(x, -f, z)
local = lambda p: (p - E0) @ R * (1, -1, 1)
rows = lambda v: v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9)

def comb(F, G, p, flow, ln, w, r, lift=.075, swing=.42, gap=.018, tip=.02):
    """Heavy S-locks: each starts at a row of p and walks over the surface G along flow(points); three strands, thin at the tip. Later locks lie on earlier ones."""
    n, st = len(p), 11; m = np.linspace(0, 1, st); ln = ln * r.uniform(.8, 1.2, n); w = w * r.uniform(.8, 1.2, n); up = lift * r.uniform(.6, 1.35, n); ph = r.uniform(-.5, .5, n); hand = np.where(p[:, 0] > CX, 1, -1) * np.where(r.random(n) < .2, -1, 1)
    q = G.hug(p, 0.); P, N, C = [], [], []
    for s in m:
        g = G.grad(q); t = flow(q); t = rows(t - g * (t * g).sum(1)[:, None]); c = np.cross(g, t); P.append(q); N.append(g); C.append(c); a = (swing * hand * np.cos(s * 4.7 + ph))[:, None]
        q = q + (t * np.cos(a) + c * np.sin(a)) * (ln / (st - 1))[:, None]; q = q - G.grad(q) * np.clip(G.at(q), -.04, .04)[:, None]
    P, N, C = (np.stack(v, 1) for v in (P, N, C)); high = np.interp(m, [0, .3, .7, 1], [-.02, 1, .8, 0]); body = np.interp(m, [0, .2, .45, .75, 1], [.65, .9, 1, .78, .10])
    for i in range(n):
        o = (up[i] * high + tip * m ** 3)[:, None]; c = np.cross(N[i], np.gradient(P[i], axis=0)); c = rows(c); b = P[i] + N[i] * o; wd = w[i] * body
        F.add(tube(b[1:] + N[i][1:] * .02, wd[1:] * 1.0 + gap, wd[1:] * .32 + gap, N[i][1:], 2), .008, sub=True); F.add(tube(b - N[i] * .02, wd * .95, wd * .34, N[i], 2), .008)
        for j, u in ((-1.2, .32), (1.2, .30), (0, .36)): F.add(tube(b + c * (wd * (.50 * j + .10 * hand[i] * np.sin(m * 5 + j)))[:, None] + N[i] * (wd * (.24 - .09 * abs(j)))[:, None], wd * u, wd * u, N[i], 2), .006)

def paw(F, c, fwd, s=1., k=.02):
    """Four toes with knuckle, pad and claw, planted on z = c[2]."""
    f = unit(A(*fwd, 0)); l = A(-f[1], f[0], 0); P = lambda a, b, z: A(*c) + (l * a + f * b + A(0, 0, z)) * s; Q = np.stack([l, f, A(0, 0, 1)], 1); e = lambda a, b, z, r, k=k, **kw: F.add(ell(P(a, b, z), np.array(r) * s, Q), k, **kw)
    e(0, -.02, .13, (.23, .24, .15), .06)
    for a, b in ((-.185, .10), (-.065, .19), (.065, .19), (.185, .10)):
        e(a, b, .135, (.068, .125, .105)); e(a * 1.08, b + .115, .070, (.066, .085, .075)); F.add(tube([P(a * 1.10, b + .165, .10), P(a * 1.12, b + .215, .07), P(a * 1.12, b + .235, .015)], np.array([.024, .020, .006]) * s), .008)
    for a in (-.125, 0, .125): F.add(tube([P(a, .06, .265), P(a, .22 - abs(a) * .5, .215), P(a * 1.05, .33 - abs(a) * .6, .07)], [.008, .018, .022], [.02, .05, .06], l @ A(1, 0, 0) * f + A(0, 0, .3), 3), .015, sub=True)

def torso(F):
    T, E = tools(F)
    T([(CX, -.95, 2.88), (.88, -.35, 2.70), (.90, .45, 2.66), (.88, 1.1, 2.80), (.85, 1.62, 2.84)], [.48, .55, .56, .45, .44], [.68, .80, .75, .60, .62], (0, .1, 1), .08); T([(CX, 0, 3.38), (.86, .9, 3.36), (.85, 1.7, 3.42)], .09, k=.14)
    for d in (1, -1):
        X = lambda x, y, z: (CX + d * x, y, z); x = 1.34 if d > 0 else .48; o = d * .04; pz = .92 if d > 0 else .46
        # shoulder blade, point of the shoulder, the three heads of the upper arm
        T([X(.34, -.10, 3.30), X(.50, -.38, 2.95), X(.52, -.66, 2.58)], [.17, .23, .20], [.10, .15, .15], (d, 0, .2), .08); E(X(.54, -.20, 2.48), (.20, .33, .44), .06); T([X(.50, .02, 2.92), X(.60, .02, 2.52), X(.54, -.10, 2.12)], [.10, .15, .08], k=.05); T([X(.50, -.70, 2.62), X(.55, -.62, 2.30), (x, -.50, 2.0)], [.17, .15, .11], k=.05)
        T([(x, -.36, 2.35), (x + o, -.34, 1.95), (x + o * .6, -.58, pz + .62), (x, -.74, pz + .30), (x, -.84, pz + .12)], [.28, .245, .185, .170, .185], [.33, .28, .19, .165, .16], (0, 1, 0), .05)
        E((x + o, -.06, 2.0), (.10, .12, .15), .05); T([(x + d * .15, -.42, 2.05), (x + d * .17, -.56, 1.72), (x + d * .08, -.72, pz + .36)], [.085, .100, .045], k=.03); T([(x - d * .13, -.46, 1.98), (x - d * .13, -.60, 1.66), (x - d * .06, -.74, pz + .34)], [.08, .09, .04], k=.03); T([(x, -.18, 1.78), (x, -.46, pz + .55), (x, -.60, pz + .28)], [.05, .035, .05], k=.03); E((x, -.60, pz + .25), (.07, .07, .08), .04)
        paw(F, (x, -.98, pz - .10), (-.05, -1), 1.12)
        # haunch, thigh, knee, hock, long sinew
        x = 1.20 if d > 0 else .50; E(X(.33, 1.80, 2.62), (.27, .56, .78), .08); T([X(.30, 1.32, 3.22), X(.42, 1.40, 2.75), X(.44, 1.52, 2.25), (x + d * .06, 1.58, 1.90)], [.13, .17, .19, .14], k=.06); T([X(.24, 2.08, 3.00), X(.38, 2.16, 2.60), (x + d * .10, 2.22, 2.12), (x + d * .06, 2.38, 1.66)], [.17, .20, .19, .13], k=.05); E(X(.28, 1.40, 3.24), (.12, .24, .12), .14)
        T([(x, 1.75, 2.25), (x, 1.78, 1.82), (x, 2.18, 1.42), (x, 2.58, 1.14)], [.32, .27, .21, .155], [.50, .43, .33, .22], (0, 1, 0), .06); E((x, 1.55, 1.84), (.17, .15, .19), .05); T([(x + d * .10, 1.80, 1.70), (x + d * .10, 2.10, 1.42), (x + d * .05, 2.40, 1.18)], [.08, .085, .04], k=.03)
        T([(x, 2.58, 1.16), (x, 2.52, .72), (x, 2.46, .30), (x, 2.36, .16)], [.165, .145, .155, .18], [.22, .195, .19, .16], (0, 1, 0), .04); T([(x, 2.44, 1.92), (x, 2.64, 1.50), (x, 2.79, 1.20)], [.12, .075, .06], k=.07); E((x, 2.77, 1.15), (.085, .085, .13), .03); T([(x, 2.74, 1.05), (x, 2.68, .70), (x, 2.58, .32)], .045, k=.025)
        T([(x + d * .15, 2.24, 1.72), (x + d * .13, 2.48, 1.46), (x + d * .11, 2.64, 1.28)], [.03, .05, .03], [.05, .10, .05], (0, 1, 1), k=.05, sub=True); paw(F, (x, 2.22, -.03), (-.03, -1), 1.05)
        E(X(.66, 1.02, 2.62), (.20, .25, .50), .16, sub=True)      # hollow flank
    E((CX, 1.05, 1.98), (.55, .50, .20), .2, sub=True); calm(F, .016)
    hug = lambda q, off=0.: (lambda p: F.hug(p, off, p * (0, 1, 0) + (CX, 0, 2.66)))(spline(np.array(q, float), 4)); cut = lambda q, w, k=.06, off=0.: T(hug(q, off), w, k=k, sub=True)
    for d in (1, -1):      # edges between the muscles: blade, arm, haunch, thigh, spine, ribs, fold of the flank
        X = lambda y, z, x=.95: (CX + d * x, y, z); cut([X(.12, 3.20), X(.20, 2.75), X(.12, 2.25)], .042); cut([X(-.46, 2.95), X(-.44, 2.62), X(-.40, 2.25)], .028, .04); cut([X(1.20, 3.10), X(1.22, 2.70), X(1.34, 2.20), X(1.46, 1.95)], .045); cut([X(1.90, 2.85), X(1.94, 2.50), X(2.04, 2.15)], .026, .10); cut([X(y, 3.8, .12) for y in (.2, .6, 1., 1.4, 1.9)], .038, .08)
        for i in range(5): y = .36 + .165 * i; cut([X(y + .10, 2.98), X(y + .03, 2.72), X(y - .10, 2.40)], .011 + .003 * (i % 2), .14)
        cut([X(.95, 2.45), X(1.18, 2.28), X(1.40, 2.22)], .026, .06)
    T([(.83, 1.80, 3.24), (.80, 2.22, 3.27), (.75, 2.50, 3.15), (.72, 2.63, 2.90), (.70, 2.59, 2.66)], [.17, .12, .09, .08, .08], k=.05)

def tail_tuft(F, r):
    for i in range(11): a = i * 2.4; o = A(np.cos(a), .5 * np.sin(a), 0) * (.075 if i else 0); m = np.linspace(0, 1, 7)[:, None]; p = A(.71, 2.61, 2.86) + (o + A(0, -.02, 0)) * np.sin(m * 2.6) ** .7 + A(0, -.20, -.36) * m ** (1, 2.2, .8) + A(.03 * np.sin(i), 0, 0) * np.sin(m * 6); F.add(tube(p, .072 * np.interp(m[:, 0], [0, .3, .7, 1], [.5, 1, .85, .12]), None, None, 3), .010)

def slab(pts, w, t, up, r=.03):
    """Chiselled bar with flat faces along pts (its top line): w half widths, t thickness below the top, up = the way the top looks, r = worn edge."""
    p, up = np.asarray(pts, float), unit(up); w, t = (np.broadcast_to(np.asarray(q, float), len(p)) for q in (w, t))
    def fn(X, Y, Z):
        D = 9.
        for a, b, wa, wb, ta, tb in zip(p, p[1:], w, w[1:], t, t[1:]):
            e = b - a; l = np.linalg.norm(e); e = e / l; n = unit(up - e * (up @ e)); s = np.cross(e, n); q = (X - a[0], Y - a[1], Z - a[2]); u, v, z = (q[0] * c[0] + q[1] * c[1] + q[2] * c[2] for c in (e, s, n)); f = np.clip(u / l, 0, 1); g = ta + (tb - ta) * f
            x, y, z = np.abs(u - l / 2) - l / 2 + r, np.abs(v) - (wa + (wb - wa) * f) + r, np.abs(z + g / 2) - g / 2 + r; D = np.minimum(D, np.sqrt(np.maximum(x, 0) ** 2 + np.maximum(y, 0) ** 2 + np.maximum(z, 0) ** 2) + np.minimum(np.maximum(np.maximum(x, y), z), 0) - r)
        return D
    m = max(w.max(), t.max()) + .02; return p.min(0) - m, p.max(0) + m, fn

def face(F):
    """An old, grave lion in planes: flat nose, brows down over the inner eye corners, slits, hanging lips, cheeks in three straps. Coordinates L(to its left, forwards, up)."""
    I = lambda c, rr, k=.05, **kw: F.add(ell(L(*c), rr, R), k, **kw); S = lambda p, w, t=None, n=None, k=.05, **kw: F.add(tube([L(*q) for q in p], w, t, None if n is None else R @ A(n[0], -n[1], n[2])), k, **kw)
    B = lambda p, w, t, n, k=.03, r=.03, **kw: F.add(slab([L(*q) for q in p], w, t, R @ A(n[0], -n[1], n[2]), r), k, **kw)
    # skull, muzzle under the nose, jaw
    I((0, -.42, .0), (.48, .50, .47), .08); I((0, -.08, .06), (.33, .24, .20), .12); I((0, .10, -.40), (.285, .32, .24), .08); S([(0, -.02, -.02), (0, .20, -.14), (0, .44, -.34)], [.20, .17, .14], [.12, .11, .10], (0, .5, .87), .06)
    S([(0, -.35, -.84), (0, .05, -.93), (0, .33, -.935)], [.34, .27, .20], [.20, .16, .135], (0, 0, 1), .06)
    for d in (1, -1): I((d * .28, -.22, -.52), (.19, .28, .40), .12)
    calm(F, .01)
    I((0, .46, -.735), (.27, .36, .088), .035, sub=True); I((0, .14, -.745), (.17, .28, .08), .04, sub=True)      # the open mouth, seen into from the side too
    I((0, .20, -.865), (.115, .24, .05), .02); S([(0, .30, -.823), (0, .10, -.827)], .010, k=.03, sub=True); I((0, -.02, -.75), (.29, .19, .16), .05)      # tongue; back of the mouth: no light through the cheeks
    # nose: flat top with edges from the forehead to the leather
    B([(0, .06, .16), (0, .24, -.010), (0, .42, -.145), (0, .580, -.268)], [.115, .104, .120, .152], [.14, .15, .15, .10], (0, .5, .87), .035, .022)
    for d in (1, -1):
        # upper lip: pad, and its fold hanging over the corner
        I((d * .132, .405, -.475), (.152, .190, .148), .08); S([(d * .06, .48, -.580), (d * .190, .41, -.625), (d * .258, .27, -.665), (d * .288, .14, -.715), (d * .290, .06, -.78)], [.045, .055, .050, .044, .03], [.05, .06, .06, .05, .03], (d, .3, 0), .06); I((d * .265, .14, -.47), (.115, .165, .185), .04)
        # cheeks: bone under the eye, two straps down to the corner of the mouth
        B([(d * .150, .235, -.215), (d * .285, .075, -.180), (d * .385, -.14, -.115)], [.070, .080, .070], .16, (d * .75, .45, .30), .035, .03)
        S([(d * .310, .03, -.14), (d * .325, .075, -.30), (d * .300, .125, -.46), (d * .255, .19, -.58)], [.06, .095, .100, .05], [.03, .070, .085, .05], (d * .88, .47, .05), .06)
        B([(d * .415, -.17, -.22), (d * .385, -.07, -.47), (d * .310, .05, -.72)], [.075, .080, .050], .20, (d * .92, .38, 0), .035, .03)
        I((d * .275, .02, -.80), (.090, .22, .17), .08)
        # brow ridge: low at the inner corner, high in the middle, falling outside
        B([(d * .075, .262, -.010), (d * .165, .245, .062), (d * .275, .150, .100), (d * .375, -.04, .065)], [.050, .058, .054, .030], [.10, .105, .10, .08], (d * .15, .75, .65), .045, .035)
        B([(d * .150, .215, .100), (d * .165, .07, .225), (d * .170, -.12, .335)], [.075, .100, .09], .16, (d * .25, .70, .65), .06, .045)      # plane of the forehead above it
    S([(0, .245, -.01), (0, .188, .07), (0, .135, .15), (0, .075, .23), (0, .0, .31)], [.012, .026, .030, .022, .008], k=.08, sub=True)      # furrow between the brows
    for d in (1, -1):
        S([(d * .058, .200, .06), (d * .085, .150, .14), (d * .070, .090, .215)], .009, k=.045, sub=True)
        S([(d * .115, .47, -.215), (d * .150, .36, -.225), (d * .170, .25, -.190), (d * .165, .20, -.11)], [.014, .030, .038, .030], k=.05, sub=True)      # hollow beside the nose, up to the eye
        S([(d * .150, .56, -.33), (d * .220, .42, -.37), (d * .285, .285, -.47), (d * .292, .26, -.52)], [.014, .030, .028, .008], k=.03, sub=True)      # from the nose wing round the pad
        S([(d * .42, -.05, -.24), (d * .400, .02, -.42), (d * .345, .10, -.60)], [.018, .032, .026], k=.03, sub=True)      # between the straps
        for i in range(3): S([(d * (.108 + .004 * i), .43 - .055 * i, -.20 + .032 * i), (d * (.155 + .006 * i), .36 - .055 * i, -.255 + .035 * i), (d * (.20 + .012 * i), .28 - .05 * i, -.265 + .03 * i)], .010, k=.022, sub=True)      # wrinkles nose to eye
        for z in (-.41, -.47, -.53): S([(d * .13, .57, z + .01), (d * .19, .47, z), (d * .23, .36, z - .015)], .008, k=.018, sub=True)      # whisker rows
    # nose leather with sharp edge, wings, line to the lip
    B([(0, .592, -.268), (0, .578, -.360), (0, .556, -.465)], [.154, .136, .050], .17, (0, 1, -.20), .010, .012); S([(-.176, .495, -.325), (-.118, .550, -.410), (0, .565, -.480), (.118, .550, -.410), (.176, .495, -.325)], .010, k=.030, sub=True); S([(0, .60, -.34), (0, .59, -.44), (0, .555, -.60)], [.010, .016, .022], k=.02, sub=True)
    for d in (1, -1): S([(d * .040, .580, -.390), (d * .085, .575, -.358), (d * .150, .510, -.322)], [.010, .026, .020], k=.010, sub=True)
    for d in (1, -1): I((d * .285, .240, -.425), (.05, .05, .07), .06); I((d * .225, .260, -.590), (.055, .055, .05), .05); I((d * .235, .190, -.880), (.06, .07, .05), .06)      # no pits between the folds
    # lower lip, soft, rising to the corner; chin that runs back into the throat
    S([(x, f, z) for x, f, z in ((-.275, .06, -.735), (-.245, .17, -.785), (-.16, .37, -.838), (0, .455, -.852), (.16, .37, -.838), (.245, .17, -.785), (.275, .06, -.735))], [.024, .036, .042, .046, .042, .036, .024], k=.05)
    I((0, .325, -.995), (.215, .180, .130), .06); S([(0, .30, -1.0), (0, .08, -1.06), (0, -.15, -1.12)], [.14, .15, .15], [.07, .09, .10], (0, 0, 1), .08); S([(d * .16, .39 - abs(d) * .15, -.905) for d in (-1, -.5, 0, .5, 1)], .010, k=.035, sub=True)
    for d in (1, -1):      # eye: deep pocket under the brow, ball far back, heavy lid down over it, soft bag below
        q = np.stack([A(d * .90, -.36, .24), A(d * .36, .90, 0), A(0, 0, 1)]); q = np.stack([unit(q[0]), unit(np.cross(np.cross(q[0], q[1]), q[0])), unit(np.cross(q[0], q[1])) * d], 1); at = lambda a, f, z: tuple(A(d * .235, .095, -.045) + q @ A(a, f, z)); Q = R @ (q * A(1, -1, 1)[:, None])      # along the slit, outwards, up
        F.add(ell(L(*at(-.01, .085, .0)), (.165, .135, .082), Q), .025, sub=True); F.add(ell(L(*at(-.115, .11, -.02)), (.060, .09, .050), Q), .03, sub=True); F.add(ell(L(*at(.01, -.072, -.004)), (.108, .100, .088), Q), .010); F.add(ell(L(*at(-.015, .034, -.006)), (.036, .036, .038), Q), .010, sub=True)      # drilled pupil
        S([at(-.13, .030, .022), at(-.045, .064, .050), at(.05, .057, .052), at(.14, .008, .018)], [.014, .026, .026, .012], k=.010); S([at(-.135, .055, -.055), at(-.04, .060, -.066), at(.06, .045, -.058), at(.13, .012, -.012)], [.008, .012, .012, .008], k=.020); S([at(-.10, .10, -.105), at(.0, .10, -.12), at(.09, .06, -.10)], [.008, .012, .008], k=.03, sub=True)

def stroke(F, H, q, flow, step=.034, n=9):
    """Chisel strokes from the points q over the surface H along flow."""
    P = [q]
    for _ in range(n): g = H.grad(q); t = flow(q); q = H.hug(q + rows(t - g * (t * g).sum(1)[:, None]) * step, 0.); P.append(q)
    for p in np.stack(P, 1): F.add(tube(p, np.interp(np.linspace(0, 1, len(p)), [0, .25, .7, 1], [.003, .015, .017, .003]), None, None, 2), .014, sub=True)

def fur(F, G, r):
    """Short fur: from the cheeks back into the mane, and combed back over the forehead."""
    to = lambda p, c: G.hug(p, 0., np.broadcast_to(c, p.shape), 90); back, side, up = R @ A(0, 1, 0), R @ A(1, 0, 0), R @ A(0, 0, 1)
    for d in (1, -1):
        for f, zz, ln in ((-.20, (.14, -.82, 9), .50),):
            p = np.array([L(d * .8, f + r.uniform(-.04, .04), z) for z in np.linspace(*zz)]); comb(F, G, to(p, L(0, f - .1, -.3)), lambda p: back - up * np.clip(.35 - local(p)[:, 2:] * .9, 0, 1), ln, .066, r, .036, .16, .012, .02)
        H = F.like(); H.d = F.d.copy()
        for f in (.14, .05, -.10):      # chisel strokes where the fur is still short
            stroke(F, H, to(np.array([L(d * .8, f + r.uniform(-.045, .045), z) for z in np.linspace(.02 if f < .1 else -.80, -.90, 15 if f < .1 else 4)]), L(0, f - .1, -.4)), lambda p: back - up * np.clip(.35 - local(p)[:, 2:] * .9, 0, 1))
    for f, x, n, w in ((-.30, .48, 13, .066), (-.10, .46, 15, .058), (.02, .40, 14, .046)):
        p = np.array([L(q, f - .9 * q * q, .9) for q in np.linspace(-x, x, n) + r.uniform(-.015, .015, n)]); comb(F, G, to(p, L(0, f - .25, 0)), lambda p: back + up * .3 + side * local(p)[:, :1] * 1.3, .62, w, r, .055, .24, .007, .02)
    for f, x, n in ((-.14, .34, 9), (.02, .30, 9), (.15, .22, 7)):      # beard, from the chin into the throat
        p = np.array([L(q, f, -1.5) for q in np.linspace(-x, x, n) + r.uniform(-.015, .015, n)]); comb(F, G, to(p, L(0, f, -.9)), lambda p: back * .7 - up, .42, .060, r, .06, .30, .012, .04)
    H = F.like(); H.d = F.d.copy()
    for z, n in ((-.945, 13),): stroke(F, H, to(np.array([L(q, .75 - 1.2 * abs(q), z + r.uniform(-.035, .035)) for q in np.linspace(-.21, .21, n)]), L(0, .1, z)), lambda p: back * .5 - up + side * local(p)[:, :1], .030, 8)
    for d in (1, -1):      # tufts hanging from the edge of the jaw
        for f, z in ((-.02, -.86), (.10, -.93)): p = np.array([L(d * .8, f - .05 * i + r.uniform(-.02, .02), z + .035 * i) for i in range(4)]); comb(F, G, to(p, L(0, f, z)), lambda p: back * .5 - up, .40, .060, r, .05, .25, .012, .04)

def ear(F, d):
    c = L(d * .455, -.60, .26); u = R @ unit(A(d * .95, .10, .28)); n = R @ A(d * .10, -.75, -.60); n = unit(n - u * (n @ u)); Q = np.stack([np.cross(n, u), n, u], 1); at = lambda a, f, s: c + Q @ A(a, f, s)
    F.add(ell(at(0, -.02, -.02), (.140, .080, .165), Q), .05); F.add(ell(at(0, -.01, .12), (.075, .05, .10), Q), .05); F.add(ell(at(0, .085, .02), (.082, .070, .115), Q), .012, sub=True)
    for a in (-.06, 0., .06): F.add(tube([at(a * 1.3, .02, -.16), at(a, .055, -.05), at(a * .6, .03, .07)], [.03, .032, .008]), .01)

def lion(h=.03):
    F = Field(LO, HI, h); T, E = tools(F); r = np.random.default_rng(4); torso(F); tail_tuft(F, r); B = F.like(); B.d = F.d.copy()
    # mass of the mane, then the head, then locks
    E((.88, -1.38, 3.60), (.58, .60, .74), .1); T([(.86, -1.1, 4.0), (.86, -.5, 3.40), (.88, .15, 3.0)], [.46, .52, .48], k=.15); E((.84, -1.25, 2.86), (.54, .46, .62), .12); E((.68, -1.66, 2.86), (.44, .40, .40), .12); E(L(0, -.40, .44), (.38, .26, .17), .14, R); face(F); calm(F, .008); G = F.like(); G.d = F.d.copy()
    down, back = A(0, 0, -1), R @ A(0, 1, 0)
    for x in (-.16, 0, .16): p = np.array([(CX + x, y, 1.2) for y in (.05, .30, .55, .80)]); comb(F, G, G.hug(p, 0., p + (0, 0, 1.4), 60), lambda p: A(-.3 * x, 1, -.1), .42, .055, r, .035)      # belly and elbows: short fur
    for x in (1.34, .48): p = np.array([(x + q, .5, z) for q, z in ((-.09, 1.98), (.09, 1.98), (0, 2.12))]); comb(F, G, G.hug(p, 0., A(x, -.3, 0) + p * (0, 0, 1), 60), lambda p: A(0, .3, -1), .34, .050, r, .03)
    def neck(p): s = np.sign(p[:, :1] - CX) * np.clip(np.abs(p[:, :1] - CX) * 3, 0, 1); return A(0, .9, -.35) + A(0, 0, -1) * np.abs(s) * .45 + A(.12, 0, 0) * s
    def hair(p): q = local(p); u = smooth(-.10, .35, q[:, 2])[:, None]; return back * (.35 + .8 * u) + down * (1 - .75 * u) + (R @ A(1, 0, 0)) * np.sign(q[:, :1]) * (.15 + .35 * u * smooth(-.9, -.3, q[:, 1:2]))
    def bib(p): return A(0, .10, -1) + A(-1, 0, 0) * (p[:, :1] - CX) * .7
    ring = lambda y, n, a0, a1: np.array([(CX + .95 * np.sin(a), y + r.uniform(-.07, .07), 2.9 + .95 * np.cos(a)) for a in np.linspace(a0, a1, n) + r.uniform(-.07, .07, n)])
    to = lambda p, c: G.hug(p, 0., np.broadcast_to(c, p.shape), 90)
    for y, n in ((.05, 11), (-.22, 12), (-.50, 13), (-.78, 13), (-1.05, 11)): comb(F, G, to(ring(y, n, *((-1.3, 1.3) if y < -.7 else (-1.5, 1.5))), A(CX, y, 2.9)), neck, 1.0, .110, r)
    for z, n, s in ((2.28, 5, .34), (2.44, 7, .34), (2.62, 9, .44), (2.84, 10, .52), (2.98, 9, .55)):      # chest, the upper rows over the lower ones
        w = np.interp(z, [2.28, 2.7], [.55, 1.45]); a = np.linspace(-w, w, n) + r.uniform(-.08, .08, n); c = A(.80, -1.25, z); comb(F, G, to(c + np.stack([np.sin(a), -np.cos(a), 0 * a], 1) * (.85 if z < 2.7 else .58), c), bib, .80, .110, r, .06)
    for f in (-1.45, -1.15): comb(F, G, to(np.array([L(q, f, 1.) for q in np.linspace(-.40, .40, 6)]), L(0, f, -.2)), hair, .85, .115, r, .06)      # crest of the neck
    for f, n, ln in ((-1.25, 13, .85), (-.95, 15, .85), (-.68, 16, .80), (-.38, 18, .70)):      # round the head from the back to the face
        a = np.linspace(-2.7, 2.7, n) + r.uniform(-.08, .08, n); a = a[np.abs(a) < (2.75 if f < -.5 else 2.35)]; c = L(0, f, -.25); comb(F, G, to(np.array([L(np.sin(q), f, -.25 + np.cos(q)) for q in a]), c), hair, ln * 1.4, .115, r, .085, tip=.05)
    fur(F, G, np.random.default_rng(9))
    for f, x, n in ((-.22, .36, 7), (.02, .27, 6)): comb(F, G, to(np.array([L(q, f, -1.5) for q in np.linspace(-x, x, n)]), L(0, f, -.9)), lambda p: down * .6 + back, .60, .095, r, .06)      # throat
    for d in (1, -1): ear(F, d); comb(F, G, to(np.array([L(d * x, f, z) for x, f, z in ((.80, -.42, .06), (.72, -.44, .20), (.50, -.42, .50), (.30, -.42, .55))]), L(0, -.45, -.1)), hair, .62, .095, r, .10, .24, .014, .06); comb(F, G, to(np.array([L(d * .75, -.30 + .05 * i, z) for i, z in enumerate((-.52, -.34, .22, .10, -.02))]), L(0, -.35, -.3)), lambda p: down * .95 + back * .35, .95, .100, r, .095, .26, .014, .06)      # long locks past the cheek
    return F
