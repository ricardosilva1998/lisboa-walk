# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes of everything that is not a figure. Local metres: origin at the fountain centre on the paving, Z up (world z = these heights + 0.12).
Heights and radii were measured on photos 230 and 231 with the cameras fitted in REVIEW-1.md; the numbers and how they were read are in NOTES.md."""
import math
import numpy as np
import ornament
from geo import lathe, prism

R_OUT, R_IN, WALL_H, WATER, FLOOR = 7.80, 7.34, .93, .52, .05
FIG_R, BLOCK_TOP = 4.6, .75                              # pool figures: distance from the centre, top of their stone blocks (the bronze plate is part of the figure)
ARM, ARM_W, CHAMFER, PLINTH_TOP, BASE_TOP = 1.83, .475, .64, 1.02, 1.28
RIM, RIM_TOP, UP_RIM, UP_TOP, TIP = 2.065, 3.945, 1.04, 6.485, 7.763
STONES = 38                                               # stones round the basin, about 1.29 m each, joints in line from lip to foot (109, 231)

# basin wall from the outside foot over the lip to the pool floor: plinth, fillet, tall concave sweep, thin bead, short cove, rounded lip (109, 230, 231 at the silhouette ends)
WALL = [(7.80, -.04), (7.80, .225), (7.795, .238), (7.775, .242), (7.775, .30), (7.77, .308), (7.745, .32), (7.715, .345), (7.69, .385), (7.675, .44), (7.667, .50), (7.665, .548),
        (7.675, .555), (7.695, .568), (7.705, .595), (7.695, .622), (7.67, .635), (7.635, .645), (7.612, .68), (7.605, .73), (7.61, .77), (7.63, .793)]
WALL += [(7.728 + .069 * math.cos(math.radians(d)), .868 + .067 * math.sin(math.radians(d))) for d in range(-120, 91, 15)]                                              # the lip is one round roll from its underside over the crown to the inner edge (177, 109)
WALL += [(7.66, .943), (7.56, .948), (7.46, .945)] + [(7.36 + .06 * math.cos(math.radians(d)), .877 + .06 * math.sin(math.radians(d))) for d in range(80, 201, 20)] + [(7.335, .83), (7.34, .81), (7.34, FLOOR)]

def cross(a, b, c=0.):
    """Outline of a cross with arms of half width a reaching b, arms on the diagonals; c cuts a flat face across each inner corner (it faces N, E, S or W)."""
    q = [(b, -a), (b, a), (a + c, a), (a, a + c), (a, b), (-a, b), (-a, a + c), (-a - c, a), (-b, a), (-b, -a), (-a - c, -a), (-a, -a - c), (-a, -b), (a, -b), (a, -a - c), (a + c, -a)]
    k = math.sqrt(.5); return [((x - y) * k, (x + y) * k) for x, y in q]

def square(a): return [(a, -a), (a, a), (-a, a), (-a, -a)]

# central bronze, bottom to top: rows of r (apothem where octagonal), height, octagon weight
SHAFT = [(.40, BASE_TOP, 2), (.40, 1.34, 2), (.385, 1.36, 2), (.37, 1.38, 2), (.355, 1.40, 2), (.355, 2.47, 2), (.365, 2.48, 2), (.375, 2.50, 2), (.37, 2.525, 2), (.355, 2.54, 2), (.355, 2.62, 2), (.375, 2.635, 2), (.38, 2.655, 2), (.37, 2.67, 2),        # squarish pier with pilasters and their caps
         (.375, 2.685, 2), (.385, 2.72, 2), (.41, 2.765, 2), (.445, 2.80, 2), (.452, 2.808, 2), (.455, 2.835, 2), (.445, 2.85, 2), (.41, 2.858, 2), (.36, 2.865, 1.4),                                                                               # flaring moulded cornice
         (.335, 2.885, 1), (.325, 2.93, 1), (.325, 2.98, 1), (.345, 3.0, 1), (.35, 3.02, 1), (.34, 3.035, 1), (.36, 3.05, 1), (.46, 3.082, 1), (.60, 3.135, 1), (.73, 3.195, 1), (.83, 3.25, 1), (.875, 3.283, 1), (.888, 3.297, 1), (.885, 3.307, 1), (.86, 3.31, 1), (.72, 3.30, 1)]      # neck, the lower dish with its sharp edge
BOWL = [(.73, 3.29, 1), (.73, 3.44, 1), (.75, 3.455, 1), (.80, 3.463, 1), (1.1, 3.485, 1), (1.4, 3.515, 1), (1.65, 3.55, 1), (1.79, 3.576, 1), (1.835, 3.58, 1), (1.85, 3.59, 1), (1.86, 3.60, 1), (1.965, 3.705, 1), (1.985, 3.714, 1), (2.0, 3.716, 1),       # dark drum, underside, sloping band of shells
        (2.035, 3.72, 1), (2.058, 3.732, 1), (RIM, 3.755, 1), (2.06, 3.785, 1), (2.043, 3.83, 1), (2.012, 3.885, 1), (1.99, 3.912, 1), (1.978, 3.925, 1), (1.972, 3.934, 1), (1.95, 3.942, 1), (1.91, RIM_TOP, 1), (1.88, 3.93, 1), (1.855, 3.90, 1), (1.6, 3.78, 1), (1.0, 3.70, .6), (.5, 3.68, 0)]   # lip: undercut, widest low down, top sloping inwards (231, 111)
UPPER = [(.50, 3.68), (.50, 3.92), (.47, 3.99), (.41, 4.06), (.35, 4.14), (.32, 4.22), (.31, 4.28), (.32, 4.33), (.355, 4.36), (.36, 4.375), (.385, 4.39), (.405, 4.41), (.41, 4.435), (.405, 4.46), (.385, 4.475), (.36, 4.48), (.2, 4.48), (.14, 4.48), (.135, 4.6), (.13, 5.62),   # bell-shaped pedestal of the children (230, 231)
         (.13, 5.71), (.15, 5.73), (.20, 5.76), (.225, 5.795), (.22, 5.825), (.19, 5.845), (.165, 5.86), (.165, 5.93), (.19, 5.96), (.20, 5.98), (.27, 6.0), (.38, 6.03), (.46, 6.07), (.52, 6.12), (.548, 6.17), (.55, 6.195), (.535, 6.212),                   # collar, wide lower body with its ring of palmettes
         (.545, 6.222), (.56, 6.25), (.60, 6.285), (.67, 6.318), (.76, 6.337), (.835, 6.346), (.848, 6.348), (.86, 6.352), (.955, 6.366), (.967, 6.368), (.98, 6.375), (1.0, 6.395), (1.03, 6.435), (UP_RIM, 6.452), (UP_RIM, 6.47), (1.03, 6.482), (1.0, UP_TOP), (.965, 6.475), (.85, 6.42), (.5, 6.36), (.12, 6.34)]     # hollow ribbed bowl, plain pale ledge, sloping band with the spouts (1292, 171)
FINIAL = [(.09, 6.34), (.085, 6.8), (.092, 6.86), (.098, 6.86), (.08, 6.895), (.06, 6.915), (.058, 6.935), (.075, 6.95), (.11, 6.97), (.12, 7), (.11, 7.03), (.09, 7.045), (.11, 7.06), (.16, 7.095), (.195, 7.15), (.205, 7.22), (.20, 7.28), (.175, 7.325), (.16, 7.34), (.185, 7.35), (.195, 7.365), (.19, 7.385), (.13, 7.4),
          (.075, 7.425), (.068, 7.455), (.10, 7.49), (.15, 7.522), (.172, 7.54), (.165, 7.553), (.12, 7.565), (.105, 7.58), (.085, 7.61), (.05, 7.65), (.032, 7.672), (.03, 7.685), (.044, 7.705), (.046, 7.73), (.032, 7.754), (.008, TIP)]      # baluster, turned knob, vase, ledge, saucer, little dome, ball (231, 298, 230)
PENDANT = [(.004, -.20), (.02, -.195), (.03, -.175), (.02, -.155), (.03, -.145), (.06, -.13), (.07, -.115), (.055, -.10), (.075, -.085), (.115, -.05), (.125, -.03), (.12, -.012), (.09, 0)]      # wide flat cup with a small drop
PENDANT_R, PENDANT_H = 1.74, 3.575                          # eight, at the corners, 0.8 of the bowl's half width out (230, 298), hanging from the underside
SPOUTS, SPOUT0 = 16, math.radians(8)                        # little spouts round the upper bowl's rim, each with its rope of water; number and phase fit the ropes seen in 230 and 231

def dense(P):
    """The big bowl's own scale up the picture: metres along its profile P, and the same with the frieze and lip drawn 3.5 times as high (the frieze had 35 pixels) and the hidden inside smaller."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); m = (s[1:] + s[:-1]) / 2; z = np.interp(m, s, P[:, 1]); top = s[np.argmax(P[:, 1])]
    return s, np.concatenate([[0], np.cumsum(np.diff(s) * np.where(m > top, .3, np.where(z > 3.595, 3.5, 1.3)))])

BOWL_REP = 4                                                # the big bowl's picture goes round four times, so the carving on its lip has enough pixels

def refine(prof, step=.025, fine=()):
    """Round a profile: extra points on a Catmull-Rom curve wherever two rows are further apart than step. fine: (z0, z1, step) bands on the outside that get a closer step."""
    p = np.asarray(prof, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []; top = np.argmax(p[:, 1])
    for i, (a, b, c, d) in enumerate(zip(q, q[1:], q[2:], q[3:])):
        st = min([f[2] for f in fine if i < top and f[0] - .02 < (b[1] + c[1]) / 2 < f[1] + .02] + [step])
        n = max(1, int(round(np.hypot(*(c - b)[:2]) / st))); t = np.linspace(0, 1, n, endpoint=False)[:, None]
        s = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3); s[:, 2:] = b[2:] + (c - b)[2:] * t; out.append(s)
    return np.vstack(out + [p[-1:]])

def relief(name, depth=1.6):
    """Presses the ornament bands marked for it in ornament.ORN into a turned mesh, deeper than the normal map draws them."""
    def d(U, P):
        top = np.argmax(P[:, 1]); outer = (np.arange(len(P)) <= top)[:, None]; return depth * ornament.height(name, U, P[:, 1:2], outer, (P[:, 2:3] if P.shape[1] > 2 else 0 * P[:, :1]) > .5, mesh=True)
    return d

def lobed(P, bands):
    """Radius change for a turned shape: (z0, z1, n, depth, kind) bands on the outside. kind 0: rounded lobes between grooves (ribs, gadroons); kind 1: n small bumps (spouts, scallops); kind 2: the leaf mantle of the vase, four broad lobes on the diagonals."""
    top = np.argmax(P[:, 1]); z = P[:, 1:2]; outer = (np.arange(len(P)) <= top)[:, None]
    def f(th, t, r):
        d = 0 * r
        for z0, z1, n, depth, kind in bands:
            w = np.clip(np.minimum(z - z0, z1 - z) / (.12 * (z1 - z0)), 0, 1) * outer
            if kind == 2: d = d + depth * np.sin(np.pi * np.clip((z - z0) / (z1 - z0), 0, 1)) ** .8 * outer * (.12 * np.abs(np.cos(th * 10)) + np.clip(np.cos((th - np.pi / 4) * n), 0, 1) ** 1.5); continue
            d = d + depth * w * ((np.abs(np.cos(th * n / 2)) ** .6 - .6) if kind == 0 else np.clip(np.cos((th - SPOUT0) * n), 0, 1) ** 6)
        return d
    return f

def frustum(p0, p1, r0, r1, sides=8):
    """Small closed cone between two points (spout heads, nozzles). uv 0..1 round and along."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); t = (p1 - p0) / np.linalg.norm(p1 - p0); a = np.cross(t, [0, 0, 1.] if abs(t[2]) < .9 else [1., 0, 0]); a /= np.linalg.norm(a); b = np.cross(t, a)
    an = np.arange(sides) / sides * 2 * np.pi; ring = lambda c, r: c + r * (np.cos(an)[:, None] * a + np.sin(an)[:, None] * b); V = np.vstack([ring(p0, r0), ring(p1, r1), ring(p1, r1 * .35) + t * r1 * .3])
    i = np.arange(sides); i2 = (i + 1) % sides; F = np.vstack([np.stack([l * sides + i, l * sides + i2, (l + 1) * sides + i2, (l + 1) * sides + i], 1) for l in (0, 1)])
    uv = np.vstack([np.stack([np.column_stack([j / sides, np.full(sides, l + e)]) for j, e in ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1))], 1) for l in (0, 1)]) / [1, 2]
    return dict(v=V, f=F, uv=uv)

SPOUT_HEAD = (.36, 7.085)                                 # where their water leaves: distance from the axis, height

def centre():
    """Pieces of the central bronze with uv in one atlas (u once round, v stacked by length), plus the rows: name -> (v0, v1, metres, refined profile or None).
    The row `plain` has no mesh: it is 1.2 m of upright patina for small parts (pendants, spout heads, nozzles, stand-in figures)."""
    ps = [('base', prism(cross(ARM_W, ARM, CHAMFER), [(.05, PLINTH_TOP), (.05, BASE_TOP - .006), (.056, BASE_TOP)], step=.2), None)]      # plain flat plates (230, 231)
    bands = lambda n: [(z0, z1, .035) for part, z0, z1, fn, geom in ornament.ORN if part == n and geom]
    for name, prof, step, seg, lob in (('shaft', SHAFT, .06, 96, ()), ('bowl', BOWL, .09, 192, ()),
                                       ('upper', UPPER, .08, 128, ()),
                                       ('finial', FINIAL, .035, 64, ((7.05, 7.35, 4, .125, 2), (7.495, 7.56, 12, .014, 0), (6.82, 6.93, 8, .012, 0)))):
        P = refine(prof, step, bands(name)); q = lathe(P, seg, lobed(P, lob) if lob else None, disp=relief(name)); ps.append((name, [q], P))
        if name == 'bowl': q['uv'][..., 1] = np.interp(q['uv'][..., 1], *dense(P))
    P = np.array([(1., z, 0.) for z in np.linspace(0, 1.2, 13)]); ps.append(('plain', [lathe(P, 8)], P))
    hts = [(np.ptp(pc[0]['uv'].reshape(-1, 2)[:, 1])) for _, pc, _ in ps]; tot = sum(hts) + .04 * len(ps); flat, rows, v = [], {}, 0
    for (name, pc, P), h in zip(ps, hts):
        for k, q in enumerate(pc):
            uv = q['uv'].reshape(-1, 2).copy(); lo, hi = uv.min(0), uv.max(0)
            if k: uv = np.column_stack([.5 + (uv[:, 0] - lo[0]) / (hi[0] - lo[0]) * .1, v + .03 + (uv[:, 1] - lo[1]) / (hi[1] - lo[1]) * .1])      # the hidden top of the base: a corner of its own row
            else:
                if name == 'bowl': uv[:, 0] *= BOWL_REP
                elif hi[0] > 1.001: uv[:, 0] = (uv[:, 0] - lo[0]) / (hi[0] - lo[0])
                uv[:, 1] = v + .02 + uv[:, 1] - lo[1]
            uv[:, 1] /= tot
            if name != 'plain': flat.append(dict(v=q['v'], f=q['f'], uv=uv.reshape(q['uv'].shape)))
        rows[name] = ((v + .02) / tot, (v + .02 + h) / tot, h, P); v += h + .04
    return flat, rows

def small(q, rows, u0=.3, du=.12):
    """Maps a small part's own uv (0..1 round, metres or 0..1 along) into the plain patina row."""
    r = rows['plain']; uv = q['uv']; q['uv'] = np.stack([u0 + du * uv[..., 0], r[0] + (r[1] - r[0]) * (.1 + .8 * np.clip(uv[..., 1] / max(uv[..., 1].max(), 1e-6), 0, 1))], -1); return q

def stain(v, seed, base=1.):
    """Per vertex tint for stone: blotches a few decimetres wide, lightness only."""
    rng = np.random.default_rng(seed); c = np.zeros(len(v)); f = 1.
    for _ in range(4):
        k = rng.normal(size=(6, 3)) * f; ph = rng.random(6) * 6.28; c += np.sin(v @ k.T + ph).sum(1) / f**.7; f *= 2.3
    return (base + .04 * c)[:, None] * np.ones(3)

def wall(tile=4.0, seed=3):
    """Basin wall as three courses (plinth, body, lip) of separate stones with their joints in line, as in photos 109 and 231; every joint is a narrow real groove.
    Then the lining inside. uv: u in tiles of `tile` metres with a random start per stone, v 0..1 over the profile from the outer foot to the pool floor."""
    rng = np.random.default_rng(seed); P = refine(WALL, .045)[:, :2]; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); L = s[-1]
    nr = np.stack([np.gradient(P[:, 1], s), -np.gradient(P[:, 0], s)], 1); top = int(np.argmax(P[:, 1])); k0 = int(np.argmax(P[:, 1] >= .24)); k1 = int(np.argmax(P[:, 1] >= .80)); k2 = top + int(np.argmax(P[top:, 1] <= .812))
    V, F, UV, LM, COL = [], [], [], [], []; n = 0; jit = rng.normal(0, .004, STONES)      # joints are not perfectly evenly spaced
    kind = rng.random(STONES); gap = int(round((330 + 1.4) / 360 * STONES)); kind[gap] = 0; jw = np.where(kind < .2, rng.uniform(.005, .007, STONES), rng.uniform(.0025, .006, STONES)); jd = np.where(kind < .2, rng.uniform(.009, .013, STONES), np.where(kind > .6, .0025, rng.uniform(.006, .011, STONES)))      # joints: one in five open about 1 cm, four in ten filled with mortar (109, 298)
    jw[gap], jd[gap] = .010, .028      # the one wide open joint, beside the red mark (109)
    edges = (np.arange(STONES + 1) / STONES * 2 * np.pi) - math.radians(1.4) + np.concatenate([jit, jit[:1]])
    def tint(v, c):
        r = np.hypot(v[:, 0], v[:, 1]); c = c * (1 - .3 * np.clip(1 - v[:, 2] / .10, 0, 1) * (r > 7.5))[:, None]                      # dirt at the foot
        wet = (r < 7.5) & (v[:, 2] < WATER + .03); c[wet] *= np.array([.5, .56, .50]); return c
    for ci, (i0, i1) in enumerate(((0, k0), (k0, k1), (k1, k2))):
        rows = np.arange(i0, i1 + 1); m = len(rows); hj = np.zeros(m); hj[0] = ci > 0; hj[-1] = ci < 2                                    # bed joints between the courses
        for b in range(STONES):
            a0, a1 = edges[b], edges[b + 1]; b2 = (b + 1) % STONES; eL, eR = jw[[b, b2]] / 7.7; dL, dR = jd[[b, b2]]; g = .03 / 7.7
            th = np.concatenate([[a0, a0 + eL, a0 + eL + g], np.linspace(a0 + eL + g, a1 - eR - g, 6)[1:-1], [a1 - eR - g, a1 - eR, a1]]); c = len(th)
            end = np.zeros(c); end[[0, -1]] = 1; dep = np.zeros(c); dep[0], dep[-1] = dL, dR; off = -np.maximum(dep[None], .005 * hj[:, None]) * np.ones((m, c))
            for cols in ((0, 1), (c - 1, c - 2)):          # a chipped arris on about every third stone end: 3 cm wide, two or three rows high
                if rng.random() < .35: j0 = int(rng.integers(1, m - 1)); off[max(j0 - 1, 0):j0 + 2, cols[0]] -= rng.uniform(.004, .01); off[max(j0 - 1, 0):j0 + 2, cols[1]] -= rng.uniform(.004, .01)
            ph = th[None] + np.concatenate([[0, 1, .4], np.zeros(c - 6), [.4, 1, 0]])[None] * rng.normal(0, .0012, (m, 1)) / 7.7                                           # the arris wavers
            r = P[rows, 0][:, None] + rng.normal(0, .0012) + off * nr[rows, 0][:, None]; z = P[rows, 1][:, None] + rng.normal(0, .0008) * (ci == 2) + off * nr[rows, 1][:, None]
            v = np.stack([r * np.cos(ph), r * np.sin(ph), z + 0 * r], -1).reshape(-1, 3); j, i = np.meshgrid(np.arange(m - 1), np.arange(c - 1), indexing='ij')
            f = np.stack([j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i], -1).reshape(-1, 4); u0 = rng.random(); uu = th * 7.7 / tile + u0; vv = s[rows] / L
            q = lambda ii, jj, U: np.stack([U[ii], vv[jj]], -1); corners = lambda U: np.stack([q(i, j, U), q(i + 1, j, U), q(i + 1, j + 1, U), q(i, j + 1, U)], 2).reshape(-1, 4, 2)
            col = stain(v, seed + b + 50 * ci) * (1 + rng.normal(0, .032)) * (np.array([1., .98, .965]) if rng.random() < .2 else 1.)                                                                      # one pale limestone: stones differ in lightness, one in five has a faint pink tone (109)
            fill = np.zeros(c); fill[0], fill[-1] = kind[[b, b2]] > .6; end[[0, -1]] *= 1 - .55 * fill[[0, -1]]                                                                  # mortar is grey, an open joint nearly black
            col = col * (1 - .8 * np.maximum(end[None], hj[:, None] * np.ones((1, c))).reshape(-1, 1))
            V.append(v); F.append(f + n); UV.append(corners(uu)); LM.append(corners(th / (2 * np.pi))); COL.append(tint(v, col)); n += len(v)
    stains = []
    def stain_at(aj, x0, length, z0, z1, pic):
        """A skin 1.5 mm over the wall that carries picture `pic` (0..3) of rim_stain.webp: it starts x0 metres before joint angle aj and runs back from there."""
        rows = np.nonzero((P[:, 1] >= z0) & (P[:, 1] <= z1) & (np.arange(len(P)) <= top) & (P[:, 0] > 7.5))[0]; m = len(rows); c = max(int(length / .04), 6); th = aj - (x0 + np.linspace(0, length, c)) / 7.7
        rr = P[rows, 0][:, None] + .0015 * nr[rows, 0][:, None]; zz = P[rows, 1][:, None] + .0015 * nr[rows, 1][:, None]; v = np.stack([rr * np.cos(th), rr * np.sin(th), zz + 0 * rr * th], -1).reshape(-1, 3)
        j, i = np.meshgrid(np.arange(m - 1), np.arange(c - 1), indexing='ij'); f = np.stack([j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i], -1).reshape(-1, 4)
        uu = np.linspace(0, 1, c); vv = (pic + .01 + .98 * (s[rows] - s[rows[0]]) / (s[rows[-1]] - s[rows[0]])) / 4; q = lambda ii, jj: np.stack([uu[ii], vv[jj]], -1)
        stains.append(dict(v=v, f=f, uv=np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], 2).reshape(-1, 4, 2)))
    # 231, 177 and 109 agree: one red mark on the lip's nose that ends 5 cm short of the joint near -30 degrees, and a red stone panel in the plinth below it
    red = edges[int(np.argmin(np.abs(edges - math.radians(330))))]; stain_at(red, .045, .54, .806, .925, 0); stain_at(red, .02, .76, .035, .225, 1)
    for k in range(STONES):      # grey mortar repairs at some joints of the lip, and patches of dark cracks (109, 177)
        if abs(edges[k] - red) < .1: continue
        if rng.random() < .3: stain_at(edges[k] + rng.uniform(0, .02), 0., rng.uniform(.10, .24), .82, .945, 2)
        if rng.random() < .4: stain_at(edges[k], rng.uniform(.02, .5), rng.uniform(.45, .75), .81, .946, 3)
    q = lathe(P[k2:], 96); v = q['v']; uv = q['uv']; turn = uv[..., 0].copy(); uv[..., 1] = (uv[..., 1] + s[k2]) / L; uv[..., 0] = turn * 2 * np.pi * R_IN / tile
    V.append(v); F.append(q['f'] + n); UV.append(uv); LM.append(np.stack([turn, uv[..., 1]], -1)); COL.append(tint(v, stain(v, seed)))
    return [dict(v=np.vstack(V), f=np.vstack(F), uv=np.vstack(UV), lm=np.vstack(LM), col=np.vstack(COL))], L, stains

def plinth():
    """Stone under the centre (pale lower blocks, a browner projecting cap, a low flat arch at the water in each recess between the arms) and one block for the pool figures.
    Drips, bands and joints are in stone_base.webp: u = metres round / 3.2, v .36 to 1 = the centre's height above WATER - .1, v 0 to .34 = the figure block's."""
    def finish(q, seed, top, v0, v1, z0, z1):
        q['lm'] = q['uv']; v = q['v']; f = v[q['f']]; z = np.clip((f[..., 2] - z0) / (z1 - z0), 0, 1); q['uv'] = np.stack([q['uv'][..., 0] / 3.2 + .37 * seed, v0 + (v1 - v0) * (z if not top else .9 + .05 * np.sin(q['uv'][..., 1] * 5))], -1)
        c = stain(v, seed); face = np.maximum(np.abs(v[:, 0]), np.abs(v[:, 1])) - (ARM_W + CHAMFER / 2) * math.sqrt(2)
        if v0: c = c * np.where((np.abs(face) < .03)[:, None], np.array([.86, .74, .52]), 1.)                      # the recesses stay wet: ochre all over (111)
        c = c * np.where(v[:, 2:3] < WATER, np.array([.5, .56, .5]), 1.); q['col'] = c; return q
    lv = [(0, FLOOR), (0, WATER), (0, .60), (0, .74), (0, .862), (.006, .868), (-.028, .872), (-.03, .88), (-.03, PLINTH_TOP - .012), (-.018, PLINTH_TOP)]
    big = [finish(q, 5 + i, i, .36, 1., WATER - .1, PLINTH_TOP) for i, q in enumerate(prism(cross(ARM_W, ARM, CHAMFER), lv, step=.12))]; rng = np.random.default_rng(12)
    blk = [finish(q, 9 + i, i, 0., .34, WATER - .02, BLOCK_TOP) for i, q in enumerate(prism(square(.37), [(0, FLOOR), (0, WATER), (.001, .58), (-.001, .64), (.001, BLOCK_TOP - .012), (.01, BLOCK_TOP)], step=.09))]
    side = blk[0]['v']; side[:, :2] *= 1 + rng.normal(0, .004, (len(side), 1)) * (side[:, 2:3] > WATER)                                     # faces not quite flat
    rr = (ARM_W + CHAMFER / 2) * math.sqrt(2); uv0 = lambda f, v: np.full((len(f), len(f[0]), 2), v)
    for k in range(4):        # N, E, S, W recess faces: a wide low arch with a stone edge, dark brown inside, a slab lying in its mouth (111, 231)
        t = math.radians(90 * k); d = np.array([math.cos(t), math.sin(t)]); tt = np.array([-d[1], d[0]]); n = 15; a = np.linspace(-1, 1, n); at = lambda w, h, o: np.column_stack([(d * (rr + o))[None] + np.outer(a * w, tt), h])
        low, inn, out = WATER - .1, at(.33, WATER + .035 + .115 * np.sqrt(1 - .93 * a ** 2), .032), at(.385, WATER + .035 + .165 * np.sqrt(1 - .93 * a ** 2), .032); back = inn - [*(d * .028), 0]; foot = out - [*(d * .04), 0]
        v = np.vstack([out, inn, back, foot, back * [1, 1, 0] + [0, 0, low]]); i = np.arange(n - 1); st = lambda p, q: np.stack([p * n + i, p * n + i + 1, q * n + i + 1, q * n + i], 1)
        f = np.vstack([st(1, 0), st(2, 1), st(0, 3)]); flat = lambda rows: np.vstack([np.stack([np.column_stack([i + e, np.full(n - 1, h)]) for e, h in ((0, a), (1, a), (1, b), (0, b))], 1) for a, b in rows])      # unfolded, for the lightmap
        big.append(dict(v=v[:4 * n], f=f, uv=uv0(f, .62), lm=flat(((1, 2), (0, 1), (2, 3))), col=np.vstack([np.full((n, 3), .8), np.full((n, 3), .7), np.full((n, 3), .10), np.full((n, 3), .55)]) * [.62, .50, .32]))
        f = np.stack([n + i, n + i + 1, i + 1, i], 1); big.append(dict(v=np.vstack([back, back * [1, 1, 0] + [0, 0, low]]), f=f, uv=uv0(f, .62), lm=flat(((1, 0),)), col=np.vstack([np.full((n, 3), .02), np.full((n, 3), .10)]) * [1, .72, .42]))      # dark brown, not black
        slab = prism([tuple(d * (rr + e) + tt * x) for x, e in ((.08, .13), (.40, .10), (.40, 0), (.08, 0))], [(0, WATER - .06), (0, WATER + .055), (.008, WATER + .063)], step=.12)
        for q in slab: q['lm'] = q['uv']; q['uv'] = q['uv'] * [.3, 0] + [0, .62]; q['col'] = np.full((len(q['v']), 3), .5) * [1, .82, .6]; big.append(q)
    return big, blk

def floor():
    q = lathe([(R_IN + .01, FLOOR), (5, FLOOR), (2.5, FLOOR), (.02, FLOOR)], 64); v = q['v']; q['uv'] = (v[q['f']][:, :, :2] / (2 * R_IN + .1) + .5); return [q]

def disc(r, z, seg, oct=0, rings=4, scale=3.):
    q = lathe([(r * (1 - i / rings) + .01 * (i == rings), z, oct) for i in range(rings + 1)], seg); q['uv'] = q['v'][q['f']][:, :, :2] / scale; return q

G = 9.81
def water_level():
    """The pool, with large soft darker patches in its vertex colours (292). They cannot be on the floor alone: at eye level the viewer lets almost nothing through."""
    q = disc(R_IN + .005, WATER, 64, rings=16); x, y = q['v'][:, 0], q['v'][:, 1]; rng = np.random.default_rng(23)
    n = sum(np.sin((x * math.cos(a) + y * math.sin(a)) * k + p) for a, k, p in zip(rng.random(9) * 6.28, np.linspace(.9, 3.2, 9), rng.random(9) * 6.28)) / 2.1
    q['col'] = 1 - sm(-.1, 1.3, n)[:, None] * [.42, .30, .27]; return [q]
def water_bowls(): return [disc(1.87, 3.90, 48, 1, 3), disc(.96, 6.455, 32, 0, 2)]
def water_foam(lands, rng):
    """White water in separate patches where the curtain and the jets hit the pool, calm water between. Each patch is a soft picture lying on the surface (water_foam.webp, upper half)
    and short upright cards with crisp little crowns (lower half). lands: x, y, z of the jets."""
    out, tufts = [], []; spots = [(2.12 + .28 * rng.random(), a + rng.normal(0, .06), .30 + .24 * rng.random()) for a in np.arange(26) / 26 * 2 * np.pi if rng.random() < .5]
    spots = [(r * math.cos(a), r * math.sin(a), s) for r, a, s in spots] + [(x, y, .42) for x, y, z in lands if z < WATER + .02]
    for x, y, s in spots:
        a = rng.random() * 6.28; k = int(rng.integers(2)); c, w = np.array([math.cos(a), math.sin(a)]), s * (.9 + .5 * rng.random()); e = np.array([-c[1], c[0]]) * s
        v = [[*(np.array([x, y]) + i * c * w + j * e), WATER + .008 + .004 * rng.random()] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        out.append(dict(v=np.array(v), f=np.array([[0, 1, 2, 3]]), uv=(np.array([[[0, 0], [1, 0], [1, 1], [0, 1]]]) * .98 + .01 + [k, 1]) / 2))
        for _ in range(4): tufts.append((*(np.array([x, y]) + rng.normal(0, .42 * s, 2)), .04 + .09 * rng.random() ** 1.5))
    for a in rng.random(420) * 2 * np.pi:      # a broken ring of small crisp crowns where the curtain lands, close to the stones (111)
        if rng.random() < patchy(a, 8, .1, 1.2): r = 1.93 + .34 * rng.random() ** 1.6; tufts.append((r * math.cos(a), r * math.sin(a), .025 + .065 * rng.random() ** 1.8))
    edge = np.array(cross(ARM_W, ARM, CHAMFER)); nxt = np.roll(edge, -1, 0) - edge; ln = np.linalg.norm(nxt, axis=1)
    for i in rng.choice(len(edge), 230, p=ln / ln.sum()):      # and a line of them along the foot of the stones, where the drops run down and the waves slap (111)
        d = nxt[i] / ln[i]; x, y = edge[i] + nxt[i] * rng.random() + np.array([d[1], -d[0]]) * (.02 + .12 * rng.random() ** 1.5)
        if rng.random() < patchy(math.atan2(y, x), 9, .25, 1.1): tufts.append((x, y, .02 + .05 * rng.random() ** 1.6, 1))
    for x, y, h, *foot in tufts:
        if not foot and max(abs(x - y), abs(x + y)) < ARM * 1.414 and min(abs(x - y), abs(x + y)) < ARM_W * 1.414: continue      # not inside the stone
        q, a, k = np.array([x, y]), rng.random() * 6.28, int(rng.integers(4)); c = np.array([math.cos(a), math.sin(a)]) * h * rng.uniform(.8, 1.3)
        out.append(dict(v=np.array([[*(q - c), WATER], [*(q + c), WATER], [*(q + c), WATER + h], [*(q - c), WATER + h]]), f=np.array([[0, 1, 2, 3]]), uv=(np.array([[[0, 0], [1, 0], [1, 2], [0, 2]]]) * .98 + .01 + [k, 0]) / 4))
    return out

# Falling and flying water is made of cards: narrow crossed strips along the free flight of a bit of water, each showing one column of water_drops.webp.
# v is seconds since the water left, so one flow speed moves everything truly. A drop therefore gets longer the faster its card runs; to keep drops round the
# picture holds each kind of drops three times, drawn for slow, middling and fast water, and a card changes column where its speed does.
COLS, CARD, SPEEDS, STEPS = 16, .12, (1.6, 3.6, 6.5), (2.4, 5.)        # columns; metres a column is wide; the speed each version is drawn for, and where they change
BODY, ROPE, FINE, CLUMP = 0, 1, 2, 5                                   # column of the solid stream, of a thin rope, first column of fine drops and of ragged clumps
BEADS, SHEET, ROPE2, RINGS = 8, 9, 11, 12                              # a rope broken into beads, a torn film of water, a second rope (10 is free); RINGS is four columns wide: ripples and foam running outwards on the pool
def flight(p0, v0, T, n):
    t = np.linspace(0, T, n); return np.asarray(p0, float) + np.outer(t, v0) - np.outer(.5 * G * t * t, [0, 0, 1.]), t

def card(p, t, kind, alpha, rng, half=CARD / 2, planes=2):
    """Crossed strips along a path. half: half width in metres (one number or one per point); alpha: one per point, kept in the vertex colour."""
    n = len(p); d = np.gradient(p, axis=0); sp = np.linalg.norm(np.gradient(p, t, axis=0), axis=1); tg = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    ref = np.array([0, 0, 1.]) if abs(tg[:, 2]).mean() < .9 else np.array([1., 0, 0]); side = np.cross(tg, ref); side /= np.linalg.norm(side, axis=1, keepdims=True); up = np.cross(side, tg)
    ph, tv, al, half = rng.random() * np.pi, t + rng.random(), alpha * np.ones(n), half * np.ones(n); cls = np.searchsorted(STEPS, (sp[1:] + sp[:-1]) / 2) if kind in (FINE, CLUMP) else np.zeros(n - 1, int); out = []; a = 0
    while a < n - 1:
        b = a + 1
        while b < n - 1 and cls[b] == cls[a]: b += 1
        i = np.arange(a, b + 1); m = len(i); u = [(kind + cls[a] + e) / COLS for e in (.01, .99)]; u = u[::-1] if rng.random() < .5 else u; w = half[i] * (np.clip(sp[i] / SPEEDS[cls[a]], .3, 2) ** .5 if kind in (FINE, CLUMP) else 1)
        c = np.column_stack([np.ones((2 * m, 3)), np.tile(al[i], 2)]); j = np.arange(m - 1)
        for k in range(planes):
            g = ph + k * np.pi / planes; e = (np.cos(g) * side[i] + np.sin(g) * up[i]) * w[:, None]
            out.append(dict(v=np.vstack([p[i] - e, p[i] + e]), f=np.stack([j, m + j, m + j + 1, j + 1], 1), uv=np.stack([np.column_stack([np.full(m - 1, uu), tv[i][j + o]]) for uu, o in ((u[0], 0), (u[1], 0), (u[1], 1), (u[0], 1))], 1), col=c))
        a = b
    return out

def veil(P, T, kind, alpha, reps, span=1):
    """One film of water: P rows along the flow x points across x 3, T seconds and alpha per point. The picture's column(s) repeat `reps` times across, every other one mirrored so that no seam shows."""
    m, n = P.shape[:2]; x = np.linspace(0, reps, n); u = (kind + span * (.01 + .98 * (1 - np.abs(1 - x % 2)))) / COLS; uv = np.stack([np.broadcast_to(u, (m, n)), np.broadcast_to(T, (m, n))], -1).reshape(-1, 2)
    j, i = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); f = np.stack([j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i], -1).reshape(-1, 4)
    return dict(v=P.reshape(-1, 3), f=f, uv=uv[f], col=np.column_stack([np.ones((m * n, 3)), np.broadcast_to(alpha, (m, n)).ravel()]))

def patchy(th, seed, lo, hi):
    """Smooth uneven amount round the fountain, lo to hi, closed at the full turn."""
    r = np.random.default_rng(seed); w = sum(np.sin(k * th + r.random() * 6.28) / 2.4 for k in (2, 3, 5, 9, 14)); return lo + (hi - lo) * np.clip(.5 + .5 * w, 0, 1)

sm = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
CRESTS = ((5.90, 2.0), (5.35, 2.9), (6.05, 1.85), (5.55, 2.5))         # height above the paving and distance from the axis of each jet's top; the photos show 5.1 to 6.0 and 1.8 to 3.2 (REVIEW-1)

def jet_launch(start, k):
    """Start point and velocity of jet k, in the space of a figure sitting on +x that faces the centre. start: where the water leaves, in the figure's own (turned) metres."""
    zp, rp = CRESTS[k % 4]; p0 = np.array([FIG_R + start[1], -start[0], BLOCK_TOP + start[2]]); vz = math.sqrt(2 * G * (zp - p0[2])); vx = (p0[0] - rp) * G / vz
    return p0, np.array([-vx, p0[1] * vx / (p0[0] - .2), vz])                                                                                      # aimed a little short of the axis line

def lands(p0, v0):
    """Time and place where a thread from p0 with velocity v0 hits the stem, a bowl or the pool."""
    for t in np.arange(.2, 3, .004):
        q = p0 + v0 * t - [0, 0, .5 * G * t * t]; r = math.hypot(q[0], q[1])
        if r < .2 or (r < 1.95 and q[2] < RIM_TOP - .03 and v0[2] - G * t < 0) or (r < .98 and 6.2 < q[2] < UP_TOP - .03 and v0[2] - G * t < 0) or q[2] < WATER: return t, q
    return 3., q

def water_jets(rng, starts):
    """starts: (direction of the figure in degrees, start point in its own turned metres) per jet. Photos 230, 231, 48, 111: a bright solid body with ragged edges that widens for the
    first metre or more, then clumps, then separate drops, a loose cloud at the crest, drops falling well apart; every jet different. All of it is cards with slightly different speeds
    and directions, so the jet spreads by itself. A little spray jumps up where it lands. Returns the pieces and the landing points (x, y, z)."""
    out, where = [], []
    for k, (deg, st) in enumerate(starts):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); rot = lambda q: np.column_stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c, q[:, 2]]); p0, v0 = jet_launch(st, k)
        speed = np.linalg.norm(v0); T0, hit = lands(p0, v0); where.append(rot(hit[None])[0]); spread = 1 + .35 * rng.random(); parts = []
        for kind, num, wob, dv in ((BODY, 4, .006, .006), (CLUMP, 18, .013, .015), (FINE, 14, .026, .030)):
            for i in range(num):
                e = rng.normal(0, 1, 3) * wob * spread; v = v0 * (1 + rng.normal(0, dv) * spread) + speed * (e - v0 * (e @ v0) / speed ** 2); T, _ = lands(p0, v)
                path, t = flight(p0, v, .38 * T0 if kind == BODY else T, 12 if kind == BODY else 22); x = t / T0
                if kind == BODY: parts += card(path, t, kind, (1 - sm(.08, .36, x)) * (1 if i == 0 else .75), rng, .015 + .17 * x, 3 if i == 0 else 2)
                else:      # no card where its alpha is still 0: all 73 started in the shell's mouth, and Blender turns black past 64 see-through layers
                    a0, a1 = (.02, .16) if kind == CLUMP else (.12, .34); j = max(np.searchsorted(x, a0) - 1, 0); parts += card(path[j:], t[j:], kind, (sm(a0, a1, x) * (1 - sm(.92, 1., t / T)))[j:], rng, .05 if kind == CLUMP else .065)
        for i in range(12):         # splash where it lands
            v = np.array([rng.normal(0, .6), rng.normal(0, .6), 1.0 + 1.1 * rng.random()]); path, t = flight(hit + [0, 0, .02], v, 2 * v[2] / G * .9, 7); parts += card(path, t, CLUMP, .9 * (1 - sm(.6, 1, t / t[-1])), rng, .05)
        for q in parts: q['v'] = rot(q['v']); out.append(q)
    return out, where

def octagon(th): return 1 / np.cos((th + np.pi / 8) % (np.pi / 4) - np.pi / 8)

def water_curtain(rng):
    """Water leaving the bronze and falling freely (231, 111, 39): fine drops all round the big bowl's lip, in uneven groups; ropes from the spouts of the upper bowl that twist and break
    into beads; four short falls from the heads on the finial; the lumpy column on top; and spray where the big bowl's drops hit the pool."""
    out = []; add = lambda path, t, kind, al, half=CARD / 2, planes=2: out.extend(card(path, t, kind, al, rng, half, planes))
    groups = rng.random(22) * 2 * np.pi; wts = rng.random(22) ** 2 + .15
    for i in range(290):            # big bowl: all round, a third of it in groups
        th = rng.random() * 2 * np.pi if i % 3 else groups[rng.choice(22, p=wts / wts.sum())] + rng.normal(0, .06); r = 2.055 * octagon(th); d = np.array([math.cos(th), math.sin(th), 0]); z0 = 3.735      # the water runs over the lip and lets go at its lowest edge
        path, t = flight(d * r + [0, 0, z0], d * (.03 + .55 * rng.random() ** 2.5) + rng.normal(0, .05, 3) * [1, 1, 0] - [0, 0, .5 * rng.random()], math.sqrt(2 * (z0 - WATER) / G) - .04, 9)
        add(path, t, CLUMP if i % 16 == 0 else FINE, 1.)
        if i % 3 == 0:              # where it lands in the pool
            v = np.array([rng.normal(0, .4), rng.normal(0, .4), .8 + 1.0 * rng.random()]); sp, ts = flight(path[-1] * [1, 1, 0] + [0, 0, WATER + .01], v, 2 * v[2] / G * .9, 6); add(sp, ts, CLUMP, .9 * (1 - sm(.5, 1, ts / ts[-1])), .05)
    th = np.linspace(0, 2 * np.pi, 65); ring = lambda r, z, o=1.: np.stack([r * o * np.cos(th), r * o * np.sin(th), z + 0 * th], -1); drift = .23 * np.sin(3 * th + 1) + .17 * np.sin(7 * th)      # drift: no front runs level round the fountain
    t = np.linspace(0, 2.4, 9)[:, None]; out.append(veil(np.stack([ring(1.96 + .56 * q, WATER + .006) for q in t[:, 0]]), t + 1.6 * drift, RINGS, patchy(th, 7, .15, .65) * sm(0, .12, t / 2.4) * (1 - sm(.25, 1, t / 2.4)), 16, 4))      # ripples and foam running outwards from where the curtain lands
    flow_ = np.where(rng.permutation(SPOUTS) < 5, .08 + .2 * rng.random(SPOUTS), .35 + .65 * rng.random(SPOUTS))      # a third of the spouts nearly dry (111, 231)
    for k in range(SPOUTS):         # ropes from the upper bowl's spouts: whole for 0.3 to 0.5 m, then beads on the same line that thin out, and a few drops beside it
        th = 2 * np.pi * k / SPOUTS + SPOUT0; d = np.array([math.cos(th), math.sin(th), 0]); T = math.sqrt(2 * (6.40 - RIM_TOP + .05) / G); b = math.sqrt(2 * (.3 + .2 * rng.random()) / G) / T; end = .75 + .5 * rng.random(); v0 = d * (.06 + .16 * rng.random()) + rng.normal(0, .025, 3)
        for kind, num, wob, half in ((ROPE2 if k % 2 else ROPE, 1, 0, .022), (BEADS, 1, .012, .026), (FINE, 1, .07, .05)):
            for _ in range(num):
                path, t = flight(d * (UP_RIM + .045) + [0, 0, 6.40], v0 + rng.normal(0, 1, 3) * wob, T, 16); x = t / T; al = flow_[k] * (sm(b - .1, b + .05, x) * (1 - .6 * sm(b, .8, x)) * (1 - sm(end - .25, end, x)) if wob else 1 - sm(b - .07, b + .07, x))
                on = np.nonzero(al > .004)[0]; i = slice(max(on[0] - 1, 0), on[-1] + 2); add(path[i], t[i], kind, al[i], half * (.6 + .5 * flow_[k]))
    for k in range(4):              # from the finial's heads into the upper bowl
        th = math.radians(45 + 90 * k); d = np.array([math.cos(th), math.sin(th), 0])
        s = np.array([-d[1], d[0], 0]); x = np.linspace(-1, 1, 5); t = np.linspace(0, .33, 6)[:, None]; mouth = np.array([*(d[:2] * SPOUT_HEAD[0]), SPOUT_HEAD[1]])      # a torn fan of water with a rope along each edge (111)
        out.append(veil(mouth + (.62 * t)[..., None] * d + ((.018 + .30 * t) * x)[..., None] * s - (.3 * t + .5 * G * t * t)[..., None] * [0, 0, 1], t + rng.random(), SHEET, 1., 1))
        for i in range(4):
            v = d * .62 + s * (.30, -.30)[i] - [0, 0, .3] if i < 2 else d * (.45 + .12 * rng.normal()) + rng.normal(0, .07, 3) - [0, 0, .3]; T = (v[2] + math.sqrt(v[2] ** 2 + 2 * G * (SPOUT_HEAD[1] - 6.45))) / G; path, t = flight(d * SPOUT_HEAD[0] + [0, 0, SPOUT_HEAD[1]], v, T, 7)
            add(path, t, ROPE if i < 2 else FINE, .6 if i < 2 else .95, .022 if i < 2 else .05)
    for i in range(16):             # the column on top: 0.35 to 0.5 m of torn, lumpy water, widest near its top, that falls back over the saucers (177, 111, 231)
        top = i < 9; v = np.array([rng.normal(0, .07 if top else .3), rng.normal(0, .07 if top else .3), (2.95 + .16 * rng.normal()) if top else 2.7 + .25 * rng.normal()]); path, t = flight([0, 0, TIP - .01], v, v[2] / G * 1.05 if top else 2 * v[2] / G + .16, 9 if top else 13); x = t / t[-1]
        add(path, t, (BODY, ROPE, CLUMP, CLUMP)[min(i // 2, 3)] if top else CLUMP, ((1 - sm(.35, .8, x)) if i < 4 else sm(.12, .4, x) * (1 - .4 * sm(.8, 1, x))) if top else sm(.15, .4, x), (.03 + .06 * x if i < 4 else .055) if top else .05)
    return out
