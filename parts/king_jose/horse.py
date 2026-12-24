# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Horses as distance fields: head, legs, hoofs, hair and straps, with the anatomy a sculptor shows. Used for the king's bronze horse and the marble horse of the west group.
Every shape takes explicit axes, so one head and one leg serve both horses."""
import numpy as np
from people import sdf
Field, ell, tube, V, unit, spline = sdf.Field, sdf.ell, sdf.tube, sdf.V, sdf.unit, sdf.spline
A = lambda *p: np.array(p, float)

def cone(p, q, r0, r1, flat=1., side=None, edge=.012):
    """Round block with flat ends from p (radius r0) to q (radius r1); flat squeezes it along side."""
    p, q = A(*p), A(*q); L = np.linalg.norm(q - p); d = (q - p) / L; s = unit(np.cross(d, (0, 0, 1.)) if side is None and abs(d[2]) < .95 else np.cross(d, (0, 1., 0)) if side is None else np.asarray(side, float) - d * np.dot(side, d)); n = np.cross(d, s); R = max(r0, r1) + .02
    def fn(X, Y, Z):
        x, y, z = X - p[0], Y - p[1], Z - p[2]; a = x * d[0] + y * d[1] + z * d[2]; b = (x * s[0] + y * s[1] + z * s[2]) / flat; c = x * n[0] + y * n[1] + z * n[2]; r = np.sqrt(b * b + c * c); t = np.clip(a / L, 0, 1); e = (r - (r0 + (r1 - r0) * t)) * min(1, flat) + edge; h = np.maximum(-a, a - L) + edge
        return (np.minimum(np.maximum(e, h), 0) + np.sqrt(np.maximum(e, 0) ** 2 + np.maximum(h, 0) ** 2) - edge).astype(np.float32)
    lo, hi = np.minimum(p, q) - R, np.maximum(p, q) + R; return lo, hi, fn

def strap(F, pts, w, t=.012, off=.004, n=6, toward=None, k=.006, loop=False):
    """Band lying on what is sculpted so far: (x, y, z) guide points are pulled onto the surface. Answers the points and their normals for studs."""
    p = spline(np.array(pts + [pts[0]] if loop else pts, float), n); p = F.hug(p, off, toward); g = F.grad(p); F.add(tube(p, w, t, g, 1), k); return p, g
def studs(F, pg, step, r, lift=.012, k=.005, pair=0.):
    p, g = pg; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for s in np.arange(step / 2, d[-1], step):
        c = A(*[np.interp(s, d, p[:, i]) for i in range(3)]); m = unit(A(*[np.interp(s, d, g[:, i]) for i in range(3)])); i = min(np.searchsorted(d, s), len(p) - 1); q = unit(np.cross(m, p[i] - p[i - 1]))
        for o in ((0,) if not pair else (-pair, pair)): F.add(ell(c + m * lift + q * o, r), k)

def head(F, poll, nose, left, open_=0., k=.05, wide=1.):
    """Horse head from the poll (between the ears) to the tip of the nose; left = towards the horse's left. Lengths are parts of its real 1.32 m. Answers P(a, f, s): along the head, forwards, to the left."""
    poll, nose = A(*poll), A(*nose); L = np.linalg.norm(nose - poll) / 1.32; a = unit(nose - poll); s = unit(np.asarray(left, float) - a * np.dot(left, a)); f = np.cross(a, s); f = f if f @ A(0, -1, .3) > 0 else -f; R = np.stack([a, f, s], 1)
    B = lambda x: 1 + (wide - 1) * np.interp(x, [.5, 1.1], [1, .45])      # broader brow, the muzzle less so
    P = lambda x, y, z: poll + (a * x + f * y + s * z * B(x)) * L; E = lambda c, r, k=k, **kw: F.add(ell(P(*c), np.array(r) * (1, 1, B(c[0])) * L, R), k * L, **kw); T = lambda p, w, t=None, n=None, k=k, **kw: F.add(tube([P(*q) for q in p], np.array(w) * L, None if t is None else np.array(t) * L, None if n is None else R @ np.array(n, float)), k * L, **kw)
    E((.20, .02, 0), (.30, .25, .175)); E((.42, -.02, 0), (.34, .27, .15)); T([(.10, .14, 0), (.35, .185, 0), (.62, .165, 0), (.90, .130, 0), (1.12, .100, 0)], np.array([.13, .115, .080, .072, .075]) * B([.1, .35, .62, .9, 1.12]), [.07, .07, .07, .06, .06], (0, 1, 0))
    T([(.45, .02, 0), (.75, .015, 0), (1.0, .01, 0), (1.18, .02, 0)], [.24, .17, .150, .125], np.array([.125, .098, .100, .100]) * B([.45, .75, 1., 1.18]), (0, 0, 1)); [E((1.165, .040, d * .040), (.105, .110, .078)) for d in (1, -1)]
    for d in (1, -1):
        E((.40, -.10, d * .100), (.25, .20, .075)); T([(.52, .075, d * .135), (.70, .060, d * .108), (.86, .055, d * .095)], [.020, .017, .010], k=.035)      # cheek disc and the bony ridge under the eye
        E((.33, .118, d * .130), (.110, .075, .055), .04); E((.24, .115, d * .165), (.045, .032, .022), .03, sub=True)      # brow, hollow above the eye
        eye = lambda u, v, h: (.360 + u, .120 + .866 * v + .5 * h, d * (.152 - .5 * v + .866 * h)); arc = lambda q, w: T([eye(*x) for x in q], w, k=.007)      # u to the nostril, v to the forehead, h out
        F.add(ell(P(*eye(0, .004, .010)), np.array((.086, .056, .034)) * L, np.stack([R[:, 0], R @ A(0, .866, -.5 * d), R @ A(0, .5, .866 * d)], 1)), .014 * L, sub=True); F.add(ell(P(*eye(0, 0, -.022)), .058 * L), .003 * L)      # socket and ball
        arc([(-.088, -.006, .000), (-.056, .040, .022), (0, .056, .030), (.056, .036, .022), (.094, -.016, .000)], [.012, .019, .022, .018, .010]); arc([(-.080, .044, .004), (-.03, .082, .014), (.04, .076, .010)], [.007, .012, .007])      # upper lid and the fold above it
        arc([(-.088, -.006, .000), (-.05, -.036, .016), (.01, -.046, .018), (.06, -.036, .012), (.094, -.016, .000)], [.010, .014, .015, .013, .010]); F.add(ell(P(*eye(.004, .006, .036)), .021 * L), .003 * L, sub=True)      # lower lid, pupil
        nos = lambda u, v, h: (1.125 + .92 * u + .39 * h, .098 + .72 * v - .27 * u + .64 * h, d * (.090 - .69 * v - .27 * u + .66 * h))      # nostril: a deep comma with a soft rim, open to the front and the side
        T([nos(*x) for x in ((-.070, -.012, .010), (-.040, .034, .022), (.012, .040, .024), (.044, .004, .018), (.020, -.034, .014))], [.016, .021, .021, .019, .014], k=.02); T([nos(*x) for x in ((-.050, .006, .040), (-.012, .008, .016), (.010, .0, -.045))], [.026, .038, .032], k=.006, sub=True)
        T([(1.0, -.050, d * .100), (1.10, -.035, d * .112), (1.21, -.010, d * .100)], [.010, .012 + open_, .014 + open_], k=.012, sub=True); T([(.93, .05, d * .098), (.97, -.02, d * .102), (.97, -.09, d * .085)], [.014, .016, .012], k=.03)      # mouth, cheek muscle
        T([(.62, -.115, d * .070), (.85, -.115, d * .055), (1.05, -.105, d * .045)], [.045, .036, .032], k=.04)      # lower jaw
        e = [(.015, -.02, d * .090), (-.10, .0, d * .120), (-.22, .025, d * .135), (-.335, .050, d * .115)]; n = (0, .75, d * .62); T(e, [.055, .072, .058, .006], [.040, .040, .028, .006], n, k=.03); T([(-.02, .055, d * .112), (-.12, .062, d * .142), (-.22, .068, d * .150), (-.30, .070, d * .130)], [.018, .036, .030, .006], [.018, .032, .024, .006], n, k=.012, sub=True)      # ear, hollow in front
    E((1.12, -.105, 0), (.105, .070, .075), .03); return P, L

def calm(F, s=.018, above=-99.):
    """Blur of s metres over everything sculpted so far above a height: takes the fine rings out of large tubes. Call it before the details."""
    k = int(np.searchsorted(F.ax[2], above)); D = F.d[:, :, k:]
    for _ in range(max(1, round(2 * (s / F.h) ** 2))):
        for ax in range(3):
            w = np.moveaxis(D, ax, 0); o = np.array_split(np.arange(w.shape[1]), 8)
            for q in o: a = w[:, q[0]:q[-1] + 1]; a[1:-1] = .25 * a[:-2] + .5 * a[1:-1] + .25 * a[2:]
    return F
def foreleg(F, elbow, knee, fet, toe, side, r=1., k=.06, down=(0, 0, -1)):
    """Front leg below the elbow; toe = foremost point of the hoof's ground edge. side = unit vector to the left."""
    e, n, f, t = (A(*p) for p in (elbow, knee, fet, toe)); s = unit(side); T = lambda p, w, th, k=k: F.add(tube(p, np.array(w) * r, np.array(th) * r, s, 14), k * r); u = unit(n - e); c = unit(f - n); bk = lambda d: unit(np.cross(d, s)) * (1 if np.cross(d, s)[1] > 0 or abs(d[1]) > .8 else -1)
    g = np.cross(c, s); g = g if g @ (e + (n - e) - (e + f) / 2) < 0 else -g; g = unit(g)      # behind the cannon
    T([e, e + (n - e) * .35, e + (n - e) * .75, n - u * .06], [.235, .185, .125, .112], [.17, .145, .100, .090]); T([n - u * .09, n, n + c * .10], [.108, .112, .092], [.092, .098, .078], .05); F.add(ell(n - g * .036 * r, np.array((.078, .078, .11)) * r), .05 * r); F.add(ell(n + g * .080 * r + c * .02, np.array((.042, .042, .075)) * r), .05 * r)
    T([n + c * .10, n + (f - n) * .5, f - c * .04], [.078, .070, .074], [.066, .060, .064], .04); T([n + g * .085 * r + c * .08, n + (f - n) * .5 + g * .080 * r, f + g * .060 * r - c * .03], [.032, .028, .034], [.030, .026, .034], .02); foot(F, f, t, s, g, r, down)

def foot(F, f, t, s, g, r, down=(0, 0, -1)):
    """Fetlock, pastern and hoof. t is the front of the ground edge (the toe), down the way the sole faces: straight down on a standing leg."""
    n = unit(np.asarray(down, float)); fw = unit(np.cross(s, n)); fw = fw if fw @ (t - f) > 0 else -fw; F.add(ell(f, np.array((.080, .086, .100)) * r), .06 * r); F.add(ell(f + g * .070 * r, np.array((.045, .050, .060)) * r), .04 * r)
    c = t - fw * .150 * r; top = c - n * .165 * r - fw * .055 * r; F.add(tube([f, (f + top) / 2 - fw * .008, top], [.080 * r, .076 * r, .094 * r], [.072 * r, .070 * r, .090 * r], s), .05 * r); lo, hi, fn = cone(top, c + n * .04 * r, .098 * r, .162 * r, .92, s, .010)
    F.add((lo, hi, lambda X, Y, Z: np.maximum(fn(X, Y, Z), ((X - np.float32(c[0])) * np.float32(n[0]) + (Y - np.float32(c[1])) * np.float32(n[1]) + (Z - np.float32(c[2])) * np.float32(n[2])))), .010 * r)
    F.add(tube([top - n * .004 + (fw * np.cos(q) + s * np.sin(q) * .95) * .092 * r for q in np.linspace(0, 2 * np.pi, 13)], .022 * r), .02 * r)

def hindleg(F, stifle, hock, fet, toe, side, r=1., k=.07, down=(0, 0, -1)):
    e, n, f, t = (A(*p) for p in (stifle, hock, fet, toe)); s = unit(side); T = lambda p, w, th, k=k: F.add(tube(p, np.array(w) * r, np.array(th) * r, s, 14), k * r); u, c = unit(n - e), unit(f - n); g = np.cross(c, s); g = unit(g if g[1] > 0 else -g)
    T([e, e + (n - e) * .35, e + (n - e) * .75, n - u * .05], [.30, .235, .140, .115], [.20, .165, .100, .082]); T([n - u * .10, n, n + c * .12], [.110, .118, .092], [.082, .092, .072], .05)
    T([e + (n - e) * .55 + g * .16 * r, n - u * .12 + g * .145 * r, n + g * .125 * r + c * .02], [.045, .034, .052], [.040, .030, .046], .035); T([n + g * .110 * r, n + c * .12 + g * .080 * r], [.050, .036], [.046, .034], .03)      # the cord above the hock and its point
    T([n + c * .10, n + (f - n) * .5, f - c * .04], [.082, .074, .078], [.066, .060, .064], .04); T([n + g * .085 * r + c * .10, n + (f - n) * .5 + g * .085 * r, f + g * .064 * r - c * .03], [.034, .030, .036], [.032, .028, .036], .02); foot(F, f, t, s, g, r, down)

def plait(F, line, w, step, nrm, k=.008):
    """Thick plait lying along line: two rows of fat turns that cross like a rope."""
    p = spline(np.asarray(line, float), 12); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; at = lambda s: A(*[np.interp(s, d, p[:, i]) for i in range(3)]); n0 = unit(nrm); W = lambda s: np.interp(s / d[-1], [0, .5, 1], w)
    for i, s in enumerate(np.arange(step, d[-1] - step * .3, step)):
        t = unit(at(s + .02) - at(s - .02)); n = unit(n0 - t * (n0 @ t)); up = np.cross(t, n); q = (1, -1)[i % 2]; r = W(s); c = at(s); a, b = c + n * q * r * .75 - t * step * .55 + up * r * .1, c - n * q * r * .35 + t * step * .95 + up * r * .35; F.add(tube([a, (a + b) / 2 + up * r * .45, b], [r * .42, r * .62, r * .36], [r * .34, r * .48, r * .3], up), k)
def locks(F, roots, tips, w, seed, wave=.05, k=.012, sag=0., n=5):
    """Loose wavy strands from roots to tips."""
    r = np.random.default_rng(seed)
    for a, b in zip(np.asarray(roots, float), np.asarray(tips, float)):
        d = b - a; L = np.linalg.norm(d); u = unit(d); q = unit(np.cross(u, r.normal(size=3))); ph = r.uniform(0, 6.28); turns = r.uniform(1.1, 1.7); m = np.linspace(0, 1, n * 2 + 1); p = [a + d * t + q * wave * L * np.sin(ph + turns * 6.28 * t) * t ** .6 + np.cross(u, q) * wave * .6 * L * np.cos(ph + turns * 6.28 * t) * t + V(0, 0, -sag * L * np.sin(np.pi * t)) for t in m]
        F.add(tube(p, w * r.uniform(.8, 1.2) * np.interp(m, [0, .15, .7, 1], [.7, 1, .9, .15]), w * .7 * np.interp(m, [0, .15, .7, 1], [.7, 1, .9, .15]), r.normal(size=3), 3), k)
