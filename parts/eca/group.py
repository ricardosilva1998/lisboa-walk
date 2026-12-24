# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Eça de Queirós and Truth, bronze group on its rough rock: writer(h), truth(h), rock(h) -> Field, h = cell in metres. Frame and cameras: model.py; read by eye from photos 1438, 1403, 1474.
In the original Truth is half bare; here she wears a long, loose, opaque robe closed at the neck. Faces are invented. Heads and hands alone, for looking: head_t(h), head_w(h), hand_r(h), hand_l(h)."""
import pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / q) for q in ('pombal', 'king_jose')]; sys.dont_write_bytecode = True
from east import *      # posed bodies, column, garb, cuff, broken, rough, window, march, cloth ...

def done(F):
    """No loose crumbs and no closed hollows: what hangs together neither with the deepest place inside nor with the open sides of the box changes sides. Far cells hold 1; a ray would step through the shape, so they are cut to .07."""
    F.d = np.minimum(F.d, f4(.07))
    for g in (1, -1):
        d = F.d * g; m = d < 0; on = d < .6 * d.min()
        if g < 0: on[:] = False; on[[0, -1]] = True; on[:, [0, -1]] = True; on &= m
        while True:
            n = on.copy()
            for ax in range(3): a, b = [slice(None)] * 3, [slice(None)] * 3; a[ax], b[ax] = slice(1, None), slice(None, -1); a, b = tuple(a), tuple(b); n[a] |= on[b]; n[b] |= on[a]
            n &= m
            if (n == on).all(): break
            on = n
        F.d[m & ~on] = g * f4(.3 * F.h)
    return F

# ---- rock
LOW = [(.80, .0, .02, 1.00, .94), (.75, .0, .02, 1.06, .99), (.45, .0, .02, 1.10, 1.02), (.10, .0, .02, 1.13, 1.05)]
HIGH = [(1.60, .24, .50, .14, .18), (1.48, .22, .47, .30, .30), (1.25, .12, .36, .50, .46), (1.10, -.06, .14, .74, .66), (.98, -.08, .03, .88, .82), (.86, -.02, .01, .97, .88), (.60, .0, .02, 1.02, .93)]
def mass(F):
    """The rock without its skin; the hem of the robe lies on it."""
    column(F, LOW, [], .02, 9); column(F, HIGH, [], .03, 3.6)
    for c, r, i in (((-.60, .02, 1.16), (.27, .36, .27), 3), ((-.60, -.42, .98), (.32, .36, .22), 5), ((-.50, .55, 1.05), (.45, .42, .42), 8), ((.66, .26, .88), (.42, .52, .32), 11), ((.98, -.55, .55), (.24, .42, .30), 14)): F.add(broken(c, r, i), .05)
def dents(p, size, seed):
    """Distance to the nearest of scattered points, 0 to 1: shallow bowls that meet in sharp crests, as a hammer or a point chisel leaves them."""
    q = p / size; c = np.floor(q).astype(np.int64); out = np.full(len(p), 9., f4)
    for o in np.ndindex(3, 3, 3):
        k = c + np.array(o) - 1; n = (k @ np.array([73856093, 19349663, 83492791]) + seed * 7919) & 0x7fffffff; v = np.stack([((n * m) % 10007) / 10007 for m in (6364, 1597, 5167)], 1); out = np.minimum(out, ((q - k - v) ** 2).sum(1))
    return np.sqrt(out)
def hammer(F):
    """Broken skin of the rock: big facets, small dents; the front of the lower block stays calm for the inscription."""
    for i in range(F.n[0]):
        d = F.d[i]; j, l = np.nonzero(np.abs(d) < .13)
        if len(j): p = np.stack([np.full(len(j), F.ax[0][i]), F.ax[1][j], F.ax[2][l]], 1); calm = smooth(-.86, -.96, p[:, 1]) * smooth(.76, .60, p[:, 2]) * smooth(1.0, .85, np.abs(p[:, 0])); d[j, l] -= ((dents(p * A(1, 1, 1.3), .36, 1) - .5) * .11 * (1 - .9 * calm) + (dents(p, .13, 2) - .5) * .030 * (1 - .65 * calm)).astype(f4)
def rose(F, c, r, n, seed):
    """An open rose: a bud and two rings of cupped petals, two leaves."""
    g = np.random.default_rng(seed); n = unit(n); a = unit(np.cross(n, (.3, .8, .2))); b = np.cross(n, a); c = A(*c); F.add(ell(c, r * .55), .02); F.add(ell(c + n * r * .45, r * .34), .004)
    for m, q, up, w in ((3, .42, .42, .50), (5, .85, .12, .62)):
        for i in range(m): t = 2 * np.pi * (i + g.uniform(-.2, .2)) / m + up; o = a * np.cos(t) + b * np.sin(t); e = np.cross(n, o); F.add(tube([c + o * r * q * .85 - e * r * w + n * r * up * .8, c + o * r * q * 1.15 + n * r * (up + .10), c + o * r * q * .85 + e * r * w + n * r * up * .8], r * np.array([.24, .40, .24]), r * .13, unit(o + n * .4), 4), .003)
    for t in g.uniform(0, 6.28, 2): o = a * np.cos(t) + b * np.sin(t); F.add(tube([c + o * r * .9 - n * r * .2, c + o * r * 1.6 - n * r * .1, c + o * r * 2.2 - n * r * .3], r * np.array([.25, .5, .12]), .014, n, 4), .006)
def rock(h=.025):
    F = Field((-1.35, -1.20, .06), (1.35, 1.25, 1.75), h); mass(F); hammer(F)
    q = A((-.66, -.55), (-.52, -.70), (-.40, -.64), (-.56, -.56), (-.50, -.42)); p = march(F, np.c_[q, np.full(5, 1.7)], (0, 0, -1), .02); g = F.grad(p)
    for i in range(5): rose(F, p[i], (.075, .080, .070, .062, .070)[i], g[i] + A(0, -.5, .3), i)
    return done(F)

# ---- Truth
SKIRT = [(2.58, -.34, -.19, .20, .175), (2.42, -.29, -.23, .245, .205), (2.20, -.25, -.26, .275, .235), (1.90, -.21, -.28, .285, .25), (1.60, -.17, -.30, .31, .27), (1.35, -.10, -.34, .39, .33), (1.10, .04, -.37, .54, .42), (.90, .16, -.33, .60, .46), (.72, .22, -.27, .58, .46)]
BODICE = [(-1.15, -.30, .022, .13, .0), (.95, .24, .026, .12, .05), (-1.5, -.95, .026, .13, -.2), (-.62, -.58, .022, .035, .50), (-.12, -.16, .030, .045, .42), (.10, .06, .018, .03, .62), (.50, .52, .026, .04, .50), (1.35, .95, .03, .12, -.2)]
# the folds of the skirt fan out from her right hip, where the veil is caught, and from under her left arm; a calm plane lies between them over the knee
SWEEP = [(-1.10, -1.35, .035, .15, -.1), (-.86, -.98, .060, .12, -.05), (-.74, -.62, .026, .07, .25), (-.66, -.22, .080, .13, .0), (-.58, .05, .028, .07, .35), (-.48, .62, .070, .11, .08), (.20, .92, .030, .07, .50), (.70, 1.26, .085, .13, -.1), (1.05, 1.45, .035, .08, .2), (1.45, 1.9, .06, .15, 0), (2.4, 2.5, .05, .12, -.1), (3.3, 3.2, .06, .14, -.1), (-2.2, -2.3, .05, .14, 0)]
def she(): return person('female', 1.40, (-.25, -.24, 2.28), *[sq(*u) for u in (((.05, -1, .1), (-.14, .10, 1)), ((.05, -1, .2), (-.22, .22, 1)), ((.08, -1, .3), (-.22, .28, 1)), ((.40, -.8, .35), (-.40, .22, 1)), ((.60, -.38, .70), (-.68, .25, .69)))],
    {-1: dict(wrist=(-1.05, -.42, 2.56), pole=(-.2, .3, -1), hand=unit((-.75, -.35, -.35)), palm=(.0, -.85, .5), curl=[(.02, .16, .12), (.08, .20, .14), (.14, .26, .18), (.16, .30, .20)], spread=-.145, thumb=(.7, .2), girdle=.5), 1: dict(wrist=(.50, .00, 2.97), pole=(.1, .3, -1), hand=unit((.95, -.15, -.12)), palm=(.0, -.65, .75), curl=[(.02, .16, .12), (.08, .20, .14), (.14, .26, .18), (.16, .30, .20)], spread=-.145, thumb=(.7, .2), girdle=.5)},
    {-1: (A(-.34, -.30, 1.10), A(-.05, -1, .05), A(-.25, -1, -.2)), 1: (A(-.12, -.28, 1.08), A(.1, -1, .1), A(.3, -1, -.2))}, SOFT, (), 1., lambda q: q.soften(.8))
def fingers(F, b, W, t):
    """Full round fingers over the thin ones of the body, blunt at the tip, and fuller balls of palm and thumb: at least .022 m thick up to the tip."""
    J = lambda n, e=0: W(b.to(n + t, b.bones[n + t][e])); wr, pn = J('hand'), unit(b.G['hand' + t] @ A(1 if t == 'R' else -1, 0, 0)); L = lambda q, w, k: F.add(tube(q, w, None, None, 4), k)
    for n, r in (('thumb', .0165), ('index', .0140), ('middle', .0144), ('ring', .0140), ('little', .0132)):
        q = np.array([J(n + '1'), J(n + '2'), J(n + '3'), J(n + '3', 1)]); q[3] -= unit(q[3] - q[2]) * r * .45; L(q, r * np.array([1.08, 1.06, .98, .88]), .004)
        if n != 'thumb': L([wr + (q[0] - wr) * .45, q[0], q[0] + (q[1] - q[0]) * .2], [.017, .0180, .015], .010)
    L([wr, (wr + J('thumb1')) / 2, J('thumb2')], [.020, .023, .019], .016)
def headframe(F, b, W, r=.17):
    """Places of the cells round the head, measured in the head at rest (life size, from the point between the eyes: x to its left, y back, z up), and what one metre there is here."""
    o = W(b.to('head', b.eye)); M = np.stack([W(b.to('head', b.eye + e)) - o for e in np.eye(3)], 1); c = o + M @ A(0, .07, .0); s = np.linalg.norm(M[:, 0]); G, sl = window(F, c - r * s, c + r * s); D = F.d[sl]; q = np.pad(np.where(D < .033, D, f4(9)), 1, 'edge')
    for _ in range(int(.045 / F.h) + 1):      # the bodies measure no farther than .034 m, hair lies thicker: count on from cell to cell
        for k in range(3): u, v = np.moveaxis(q, k, 0)[1:], np.moveaxis(q, k, 0)[:-1]; np.minimum(u, v + f4(F.h), out=u); np.minimum(v, u + f4(F.h), out=v)
    D[:] = np.where(D < .033, D, np.minimum(q[1:-1, 1:-1, 1:-1], .09)); i = np.nonzero(np.abs(D) < .07)
    p = np.stack([g[k] for g, k in zip(G.ax, i)], 1) - o; return D, i, (p @ np.linalg.inv(M).T).T, s
def locks(c, n, lo, hi, seed, ex=2.6, soft=.24):
    """Strands side by side along c, all of other width and height: 0 in the gaps, up to 1 on the crests."""
    g = np.random.default_rng(seed); e = np.cumsum(g.uniform(.55, 1.5, n)); e = lo + (hi - lo) * np.r_[0, e] / e[-1]; a = np.r_[0, g.uniform(.62, 1., n), 0]
    def at(c): i = np.searchsorted(e, c); j = np.clip(i, 1, n); u = np.clip((c - e[j - 1]) / (e[j] - e[j - 1]), 0, 1); return (1 - np.abs(2 * u ** 1.25 - 1) ** ex) * a[i]
    return sum(at(c + o * (hi - lo) / n) for o in (-soft, -soft / 3, soft / 3, soft)) / 4      # rounded, or the cells turn sharp gaps into rows of pits
def swept(F, b, W, seed):
    """Hair laid as a skin over the skull: wavy strands from forehead and temples back to a loose knot at the nape; ears free."""
    H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); R = b.rot_of('head'); K = A(0, .182, -.043); s = np.linalg.norm(H((1, 0, 0)) - H((0, 0, 0)))
    F.add(ell(H((0, .090, .030)), A(.076, .092, .084) * s, R), .02)
    D, i, (x, y, z), s = headframe(F, b, W); P = A(0, -.030, .0); ax = unit(K - P); up = A(0, -ax[2], ax[1]); v = y * ax[1] + (z - P[2]) * ax[2] - P[1] * ax[1]; q = np.arctan2(x, (y - P[1]) * up[1] + (z - P[2]) * up[2])      # strands lie in the planes through the line from between the eyes to the knot
    line = np.interp(z, [-.060, -.030, .014, .021, .032, .050, .068, .082, .095], [.112, .108, .098, .050, .045, .034, .020, .010, .004]); on = smooth(-.001, .009, y - line) * np.maximum(smooth(.0, .012, z - np.interp(y, [.098, .120, .150, .180], [-.010, -.034, -.056, -.068])), z > .020)
    w = q + .085 * np.sin(38 * v + 1.6 * np.sin(1.7 * q + 1)) + .05 * np.sin(71 * v + 3 * q); a = locks(w, 21, -2.7, 2.7, seed, 3., .13); c = locks(w + .10 + .10 * np.sin(26 * v), 13, -2.7, 2.7, seed + 1, 3., .10) * smooth(.1, .7, np.sin(30 * v + 5 * np.sin(2.3 * q))); e = locks(w * 1.03, 33, -2.9, 2.9, seed + 2, 2.)
    T = on * (.0012 + .0160 * np.maximum(a, c) * np.clip(np.hypot(x, (y - P[1]) * up[1] + (z - P[2]) * up[2]) / .062, 0, 1) + .0015 * e + .003 * np.exp(-((y - line - .022) / .016) ** 2) * (z > .02)); T *= smooth(3.352, 3.312, (H((0, 0, 0)) + s * (np.stack([x, y, z], 1) @ R.T))[:, 2]); D[i] -= (T * s).astype(f4)      # stays inside the box of truth()
    k = H(K + A(0, .012, -.004)); r = A(.043, .034, .040) * s; u, n, m = R.T; F.add(ell(H((0, .150, -.045)), A(.036, .040, .030) * s, R), .02)
    def coil(X_, Y, Z_, _): d = [X_ - f4(k[0]), Y - f4(k[1]), Z_ - f4(k[2])]; f = lambda t: sum(j * f4(l) for j, l in zip(d, t)); a, o, c = f(u), f(n), f(m); g = np.hypot(a, c) / f4(r[0]); return f4(.0095 * s) * smooth(.12, .5, g) * np.abs(np.sin(2.5 * np.arctan2(c, a) + 2.6 * g + .5 * np.sin(5 * g))) * f4(-1) + f4(.0045 * s)      # a twist of five thick strands
    F.add(ell(k, r, R), .010, disp=coil)
def truth(h=.025, lo=(-1.38, -1.12, .45), hi=(1.10, .62, 3.36)):
    F = Field(lo, hi, h); M, b, W = she(); J = lambda n: W(b.head_of(n)); [F.solid(v, f, .006) for v, f in M]; [fingers(F, b, W, t) for t in 'RL']; nk = J('neck')
    column(F, [(3.02, -.425, -.06, .075, .075), (2.97, -.415, -.08, .135, .11), (2.88, -.40, -.11, .235, .165), (2.74, -.375, -.16, .262, .215), (2.64, -.35, -.185, .240, .205), (2.56, -.335, -.19, .198, .168)], BODICE, .04, 2.2)
    column(F, SKIRT, SWEEP, .025)
    column(F, [(2.62, -.36, .02, .17, .12), (2.35, -.36, .04, .25, .16), (1.9, -.33, .05, .27, .19), (1.4, -.28, .04, .33, .24), (.95, -.22, .02, .42, .34)], [(-1.2, -1.0, .05, .10, -.1), (-1.6, -1.75, .07, .12, -.1), (-2.1, -2.2, .04, .07, .1)], .03)      # the veil behind her: it closes the gap to his coat
    q = np.linspace(0, 2 * np.pi, 25); c = A(-.337, -.19, 2.565) + np.stack([np.sin(q) * .5, -np.cos(q) * .5, .012 * np.sin(q + 1)], 1); T = lambda *a, k=.012, **kw: F.add(tube(*a), k, **kw); T(march(F, c, A(-.337, -.19, 2.565) - c, -.004), .022, .016, None, 3)      # cord under the breast
    # sleeves, wide and hanging
    for d in 'RL':
        s, e, w = J('upper' + d), J('fore' + d), J('hand' + d); q = e + (w - e) * .55; garb(F, [s, (s + e) / 2 - Z * .03, e - Z * .06, q - Z * .07], [(.10, .10), (.105, .12), (.11, .145), (.115, .165)], ((.05, 2.7, .9, 3.0, .035, .07), (.30, 1.0, 1., 2.3, .035, .06), (.25, -1.2, 1., -2.4, .035, .06), (.5, .6, .95, 1.5, .02, .05)), Z, .02, k=.03)
    # the veil: a deep curve from the right forearm to the hip, long falls beside the robe, and a straight fall from the left arm to the rock
    cloth(F, [[(-.90, -.27, 2.67), (-.93, -.25, 2.60), (-.965, -.20, 2.51), (-.97, -.14, 2.42)], [(-.79, -.34, 2.52), (-.83, -.38, 2.41), (-.87, -.33, 2.28), (-.88, -.25, 2.18)], [(-.63, -.39, 2.41), (-.65, -.47, 2.30), (-.68, -.42, 2.15), (-.69, -.33, 2.06)], [(-.47, -.42, 2.38), (-.47, -.46, 2.32), (-.48, -.45, 2.24), (-.50, -.40, 2.16)], [(-.34, -.36, 2.37), (-.34, -.38, 2.33), (-.36, -.38, 2.28), (-.38, -.34, 2.22)]], .018,
          lines=[(.10, .20, .030, .035, -.4), (.30, .27, .070, .050, -.4), (.42, .60, .025, .030, -.1), (.66, .50, .050, .040, -.4), (.90, .78, .060, .060, -.4)], sway=.03, edge=0, crush=.010, creases=8, seed=3)
    cloth(F, [[(-.54, -.18, 2.34), (-.50, -.34, 2.36), (-.42, -.43, 2.37), (-.33, -.45, 2.34)], [(-.56, -.12, 2.0), (-.52, -.34, 1.98), (-.42, -.50, 1.95), (-.29, -.54, 1.9)], [(-.55, -.12, 1.6), (-.52, -.36, 1.6), (-.42, -.54, 1.55), (-.24, -.60, 1.5)], [(-.60, -.12, 1.05), (-.56, -.42, 1.02), (-.44, -.66, .98), (-.18, -.76, .94)]], .018, lines=[(.30, .08, .050, .05, -.1), (.42, .26, .085, .045, -.2), (.50, .42, .025, .03, .2), (.62, .70, .090, .055, -.2), (.70, .90, .035, .035, .1)], seed=5)
    cloth(F, [[(.06, .13, 2.80), (.12, .14, 2.80), (.18, .14, 2.80), (.24, .14, 2.80)], [(.05, .06, 3.03), (.11, .06, 3.05), (.17, .06, 3.05), (.23, .06, 3.03)], [(.04, -.08, 3.02), (.10, -.09, 3.04), (.17, -.09, 3.04), (.24, -.07, 3.01)], [(-.06, -.20, 2.62), (.05, -.23, 2.62), (.19, -.16, 2.62), (.27, .06, 2.62)], [(-.06, -.32, 2.2), (.08, -.32, 2.2), (.23, -.20, 2.2), (.30, .10, 2.2)], [(.0, -.42, 1.7), (.16, -.41, 1.7), (.31, -.26, 1.7), (.37, .12, 1.7)], [(.12, -.56, 1.25), (.32, -.54, 1.25), (.50, -.34, 1.25), (.56, .14, 1.25)], [(.32, -.80, .78), (.56, -.72, .80), (.80, -.40, .86), (.84, .16, .92)]], .020, lines=[(.20, .05, .050, .05, .0), (.30, .20, .090, .045, -.1), (.42, .33, .030, .03, .3), (.52, .62, .110, .060, -.1), (.62, .73, .030, .03, .35), (.78, .92, .080, .055, -.1)], sway=.03, crush=.008, creases=12, seed=8)
    c = nk + np.stack([np.sin(np.linspace(0, 2 * np.pi, 17)), -np.cos(np.linspace(0, 2 * np.pi, 17)), 0 * np.linspace(0, 1, 17)], 1) * .16 + Z * .055; T(march(F, c, nk + Z * .055 - c, .004), .026, .017, None, 3)      # rolled edge round the neck
    quiet(F, b, W); swept(F, b, W, 4)
    return done(F)
def head_t(h=.012): return truth(h, (-.86, -.45, 2.78), (-.10, .32, 3.36))
def hand_r(h=.010): return truth(h, (-1.36, -.72, 2.32), (-.92, -.30, 2.72))
def hand_l(h=.010): return truth(h, (.38, -.24, 2.78), (.80, .12, 3.16))
def far_hand_r(h): return truth(.016, (-1.36, -.72, 2.32), (-.90, -.30, 2.72))      # finer than the rest of the far version, or its hands vanish
def far_hand_l(h): return truth(.016, (.26, -.24, 2.78), (.80, .12, 3.16))

# ---- the writer
def he(): return person('male', 1.42, (-.20, .36, 2.625), *[sq(*u) for u in (((-.05, -1, 0), (-.05, -.02, 1)), ((-.05, -1, 0), (-.06, -.06, 1)), ((-.08, -1, -.05), (-.06, -.14, 1)), ((-.25, -1, -.25), (-.12, -.55, 1)), ((-.42, -.80, -.46), (-.22, -.42, .90)))],
    {-1: dict(wrist=(-.62, .02, 2.64), pole=(-1, .4, 0), hand=unit((.15, -.6, -.75)), palm=(1, .1, .0), curl=(.8, .9, .6), thumb=(.4, .6), girdle=.3), 1: dict(wrist=(.10, .12, 2.64), pole=(1, .4, 0), hand=unit((-.1, -.6, -.6)), palm=(-1, 0, 0), curl=(.6, .6, .5), thumb=(.4, .6), girdle=.3)},
    {-1: (A(-.35, .40, 1.45), A(0, -1, .05), A(-.2, -1, -.2)), 1: (A(.0, .40, 1.45), A(0, -1, .05), A(.2, -1, -.2))}, {**CALM, 'jaww': .92, 'cheekw': .95, 'nose': .85, 'bone': .002, 'fold': .001}, (), 1.04)
COAT = [(3.49, -.27, .27, .09, .09), (3.43, -.27, .28, .20, .12), (3.36, -.27, .28, .285, .16), (3.26, -.265, .28, .315, .19), (3.0, -.24, .29, .325, .225), (2.65, -.19, .33, .305, .25), (2.2, -.15, .35, .335, .295), (1.8, -.08, .35, .38, .30), (1.4, .0, .37, .46, .36), (1.0, .08, .38, .56, .42)]
def parted(F, b, W, seed):
    """Short hair, parted on his right, combed over the top to his left and down the sides: low soft relief on the skull; high forehead, ears free."""
    D, i, (x, y, z), s = headframe(F, b, W); a = np.arctan2(x, z - .015) + .42; t = np.abs(a); line = np.interp(z, [-.080, -.040, .002, .013, .036, .050, .066, .084, .100], [.120, .110, .108, .061, .053, .047, .038, .022, .014])
    on = np.maximum(smooth(-.001, .010, y - line) * smooth(-.100, -.070, z), smooth(.042, .050, y) * smooth(.066, .058, y) * smooth(-.030, -.012, z) * smooth(.036, .024, z)); w = y - .022 * t + .0035 * np.sin(5 * t + 40 * y); n = locks(w, 11, -.06, .20, seed, 2.4, .20) * (1 - .45 * smooth(1.2, 2., t))
    part_ = np.exp(-(a * .09 / .0055) ** 2) * smooth(.135, .10, y) * (z > .03); T = on * (.0030 + .0125 * n + .004 * smooth(.0, .5, a) * smooth(1.6, .8, a)) * (1 - .9 * part_); D[i] -= (T * s).astype(f4)
def lids(F, b, W, look=-.0035):
    """Deep-set eyes that look down: hollow, blank ball, a thick upper lid that overhangs it, a fine lower lid, the brow above. Large enough for a cell of .010."""
    H = lambda p: W(b.to('head', np.asarray(p, float))); R = b.rot_of('head'); s = np.linalg.norm(H((1, 0, 0)) - H((0, 0, 0)))
    o = H(b.eye); Mi = np.linalg.inv(np.stack([H(b.eye + e) - o for e in np.eye(3)], 1))
    def shell(c, r, z0, side):      # part of an egg over the eye: above (side 1) or below (-1) an arched edge
        lo, hi, fn = ell(H(c), A(*r) * s, R); h = H(c)
        def cut(X_, Y, Z_): d = [X_ - f4(h[0]), Y - f4(h[1]), Z_ - f4(h[2])]; x, y, z = (sum(i * f4(j) for i, j in zip(d, m)) for m in Mi); return np.maximum(fn(X_, Y, Z_), f4(s * .9 * side) * (f4(z0) - f4(side * 14.) * x * x - z))
        return lo, hi, cut
    for d, e in zip((-1, 1), b.eyec):
        T = lambda q, w, k, **kw: F.add(tube([H(e + A(d * a, y, z)) for a, y, z in q], np.asarray(w) * s, None, None, 4), k * s, **kw)
        F.add(ell(H(e + A(-d * .001, -.0190, .0010)), A(.0225, .0165, .0155) * s, R), .010 * s, sub=True)
        T([(-.016, -.0150, .0190), (-.004, -.0185, .0220), (.012, -.0150, .0230), (.023, .0050, .0175)], [.0045, .0062, .0052, .0022], .014)      # brow
        F.add(ell(H(e + A(0, .0025, -.0005)), A(.0175, .0155, .0145) * s, R), .001 * s)
        F.add(shell(e + A(0, .0015, 0), (.0220, .0222, .0170), look + .0045, 1), .001 * s); F.add(shell(e + A(0, .0020, 0), (.0200, .0185, .0165), -.0112, -1), .003 * s)      # upper lid, lower lid
def gentleman(F, b, W):
    """His face, hair, full moustache, standing collar and cravat."""
    quiet(F, b, W); lids(F, b, W); parted(F, b, W, 5); s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; H = lambda *p: W(b.to('head', A(*p) + b.eye))
    for d in (1, -1):
        L = lambda q, w, k, **kw: F.add(tube([H(d * x, y, z) for x, y, z in q], np.array(w) * s, None, None, 5), k * s, **kw)
        L([(.0035, -.0320, -.0600), (.015, -.0325, -.0655), (.029, -.0230, -.0730), (.041, -.0110, -.0800), (.047, -.0030, -.0840)], [.0075, .0108, .0100, .0062, .0030], .003)
        for z, w in ((.0045, .0014), (-.0030, .0016)): L([(.006, -.0425, -.0610 + z), (.016, -.0430, -.0660 + z), (.029, -.0325, -.0735 + z * .8), (.040, -.0175, -.0800 + z * .5)], [w * 1.2, w * 1.8, w * 1.8, w], .002, sub=True)      # combed
    L = lambda q, w, k: F.add(tube([H(*p) for p in q], np.array(w) * s, None, None, 4), k * s); L([(0, -.018, .010), (0, -.029, -.012), (0, -.0375, -.034), (0, -.0375, -.042)], [.0045, .0050, .0072, .0076], .012); [F.add(ell(H(d * .0120, -.0240, -.0450), A(.0068, .0100, .0068) * s, b.rot_of('head')), .006 * s) for d in (1, -1)]      # straight nose
def neckwear(F, b, W):
    nk, hd = W(b.head_of('neck')), W(b.head_of('head')); u = unit(hd - nk); c = nk + u * .050 + A(0, -.01, 0); T = lambda *a, k=.005, **kw: F.add(tube(*a), k, **kw); q = np.linspace(0, 2 * np.pi, 21); e = unit(np.cross(u, X)); ring = c + np.outer(np.cos(q), X) * .098 + np.outer(np.sin(q), e) * .108; T(ring, .036, .014, ring - c, 3)
    f = march(F, [c + A(-.02, -.40, -.035)], A(0, 1, 0), .008)[0]; F.add(ell(f, (.022, .022, .026)), .006); [T([f, f + A(d * .040, -.006, .014), f + A(d * .078, .010, .002)], [.012, .028, .018], .014, A(0, -1, .2), 4) for d in (1, -1)]
    [T(march(F, A((x0, -.25, 3.27), ((x0 + x1) / 2, -.25, 3.12), (x1, -.25, 2.90)), A(0, 1, 0)), .008, .010, None, 4) for x0, x1 in ((-.315, -.25), (-.215, -.235))]      # edges of the waistcoat
def writer(h=.025, lo=(-.95, -.35, .95), hi=(.75, 1.00, 3.80)):
    F = Field(lo, hi, h); M, b, W = he(); J = lambda n: W(b.head_of(n)); T = lambda *a, k=.012, **kw: F.add(tube(*a), k, **kw)
    column(F, COAT, [(2.0, 1.9, .05, .16, .3), (2.55, 2.75, .055, .12, .38), (3.12, 3.12, -.045, .06, .42), (3.5, 3.45, .04, .10, .45), (-2.35, -2.2, .06, .16, .34), (1.4, 1.2, .05, .2, .3), (-1.6, -1.4, .05, .14, .35)], .04, 2.6)
    on = lambda q, o=0.: march(F, [(x, -.25, z) for x, z in q], A(0, 1, 0), o); mid = lambda z: -.27 + .03 * (3.46 - z) / .6
    lapels = [(d, [on([(mid(z) + d * a, z) for a in np.linspace(i, o, 4)], .012) for z, i, o in ((3.44, .070, .125), (3.38, .075, .165), (3.305, .080, .200), (3.295, .080, .178), (3.18, .070, .170), (3.02, .045, .130), (2.86, .010, .05))]) for d in (1, -1)]
    T(on([(mid(z), z) for z in (3.50, 3.30, 3.10, 2.86)]), [.085, .080, .062, .03], [.085, .060, .045, .04], A(0, -1, 0), 4, sub=True, k=.01)      # the coat is open over waistcoat and shirt
    for d, q in lapels: cloth(F, q, .014, lines=[], k=.004, n=6, hem=0, flip=d)
    for d in 'RL': s, e, w = J('upper' + d), J('fore' + d), J('hand' + d); garb(F, [s + Z * .04, (s + e) / 2, e, e + (w - e) * .92], [.112, .125, .115, .075], ((.10, .4, .30, 1.9, .030, .05), (.22, -.8, .45, .9, .030, .05), (.35, .5, .62, 2.6, .035, .05), (.42, -.4, .6, -2.4, .035, .05), (.1, 2.2, .5, 2.6, .03, .06)), A(0, -1, 0), .02, False, k=.025)
    neckwear(F, b, W); [F.solid(v, f, .004) for v, f in M]
    gentleman(F, b, W); F = done(F); y, z = F.ax[1][None, :, None], F.ax[2][None, None, :]; F.d = np.maximum(F.d, np.minimum(1.24 - z, y - .60)); return F      # two tips of the coat came out of the rock behind
def head_w(h=.012): return writer(h, (-.80, -.25, 3.02), (.28, .55, 3.80))
