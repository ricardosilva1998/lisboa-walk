# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""West portal under the gate lobby, with the star vault and the floor of the lobby. Drawn from the straight-on photo 1611: X, Z turn its pixels (at 660 wide) into metres from the axis and above the ground."""
import math
import numpy as np
from kit import *
from portal_near import shaft
import carve as C
from carve import acanthus, band, bracket, bush, canopy, child, coil, curve, foil, on, quills, rosette, strap, strip, tone, twisted
import figure as F
K = .0105; X = lambda x: (x - 332) * K; Z = lambda y: G + (790 - y) * K
AXV, SILL = 5.9, G + .34                                              # middle of the nave, foot of the doors
def curtain(a, zs, h, z0, n=61, dip=0.):
    """Basket arch from right foot to left foot in even steps; dip: the middle rises to a small point."""
    c = np.cos(np.linspace(0, math.pi, 1201)); q = np.c_[a * np.sign(c) * abs(c) ** .62, zs + h * (1 - c * c).clip(0) ** .40 + dip * np.maximum(0, 1 - abs(c) / .35) ** 1.8]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; p = [tuple(float(np.interp(t, s, q[:, i])) for i in (0, 1)) for t in np.linspace(0, s[-1], n)]; return [(a, z0), *p, (-a, z0)]
RINGS = [(.16, 0.), (.16, .10), (-.02, .12), (-.05, .285), (.03, .295), (.03, .335), (-.17, .35), (-.21, .60), (-.12, .61), (-.12, .665), (-.29, .68), (-.33, .81), (-.24, .82), (-.24, .86), (-.43, .875), (-.47, .95), (-.55, .965), (-.62, 1.)]      # from the outer roll inwards: hollow with a tendril, band of figures and cherubs, hollow with a vine, row of flowers
def ring(o, t): return [(o, *q) for q in curtain(2.50 + (1.50 - 2.50) * t, 5.10 + G + (4.10 - 5.10) * t, 1.02 - .32 * t, SILL, 61, .22 * t)]
def hole(): return [q[1:] for q in ring(0, .02)]
def niches():
    """Holes in the church wall behind the niches, whose hollow backs lie deeper than its face."""
    return [rect(s * 3.02 - .47, s * 3.02 + .47, Z(508) - .02, Z(345) + .06) for s in (-1, 1)] + [[(-2.34, Z(203) + .06), (2.34, Z(203) + .06), (2.34, Z(100) - .04), (1.58, Z(62) - .06), (0, Z(38) - .06), (-1.58, Z(62) - .06), (-2.34, Z(100) - .04)]]
def skin(m, P, shade=1., mat='dressed'):
    """Surface over a grid of points, looking out of the wall."""
    P = np.asarray(P, float); r, n = P.shape[:2]; N = np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1])[..., 0].sum(); f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1] for i in range(r - 1) for j in range(n - 1)]; m.add(P.reshape(-1, 3).tolist(), f if N > 0 else [q[::-1] for q in f], mat, True, [tone(x) for x in np.broadcast_to(shade, (r, n)).ravel()])
#       z     front  back  half width
BODY = [(.000, .17, .50, .185), (.030, .18, .49, .190), (.075, .185, .40, .170), (.125, .180, .27, .155), (.19, .150, .170, .142), (.27, .115, .125, .130), (.325, .090, .095, .112), (.340, .078, .082, .100), (.355, .108, .104, .130), (.42, .108, .102, .130), (.49, .098, .095, .138), (.525, .080, .080, .118), (.55, .050, .055, .070), (.572, .037, .038, .040)]
HANDS = dict(pray=((.05, .16, .37), (.175, .016, .440)), hold=((.09, .165, .38), (.285, .055, .375)), cross=((.05, .165, .36), (.125, -.045, .425)), book=((.05, .165, .36), (.150, .055, .375)))
def putto(m, o, y, z, s):
    """Winged child at the corner of the door: curly head, chest with crossed arms, a body of feathers, both wings raised behind (photo 1611)."""
    a = np.linspace(-1.9, 1.9, 19)[None]; R = [(-.215, .020, .02), (-.19, .06, .06), (-.14, .09, .085), (-.08, .105, .10), (-.02, .10, .105), (.025, .095, .10), (.06, .08, .09), (.09, .045, .05)]; k = np.array(R); f = np.abs(np.sin(4.5 * a + np.arange(8)[:, None] * math.pi / 2)) * (np.arange(8)[:, None] < 5); skin(m, np.stack([o + (k[:, 1:2] + .028 * f) * np.cos(a), y + (k[:, 2:] + .02 * f) * np.sin(a), z + k[:, :1] + 0 * a], -1), .55 + .45 * np.where(np.arange(8)[:, None] < 5, f, 1))
    for e in (-1, 1): tube(m, [(o + .03, y + e * .095, z + .05), (o + .09, y + e * .115, z - .02), (o + .135, y + e * .04, z - .035), (o + .13, y - e * .05, z - .01 + .02 * e)], [.030, .032, .027, .018], 'dressed', 7, True); quills(m, on(o - .02), [(y + e * .05, z - .13), (y + e * .07, z - .02), (y + e * .05, z + .10)], [(y + e * .13, z - .20), (y + e * .215, z - .02), (y + e * .13, z + .22)], 9, .035, ((1., 0, 1.), (.62, .03, .7)))
    child(m, o + .06, y, z + .155, .070, s * .12)
def seraph(m, o, y, z, r, a):
    """Winged head in the arch: face, curls and two outspread feathered wings; a: turn in the plane of the wall."""
    c, q = math.cos(a), math.sin(a); at = lambda u, v, h: on(o)(y + r * (c * u - q * v), z + r * (q * u + c * v), h)
    for e in (-1, 1): quills(m, at, [(e * .6, -.75), (e * .85, -.1), (e * .7, .55)], [(e * 1.7, -1.25), (e * 3.1, -.5), (e * 4.2, .95)], 7, .035, ((1., 0, 1.), (.52, .028, .75))); strap(m, at, [(e * .7, .6), (e * 1.8, .95), (e * 3.2, 1.0), (e * 4.3, 1.05)], [r * .20, r * .20, r * .06], .03, 7)
    child(m, o + .03, y, z, r, a)
def pilaster(m, y):
    """Square pillar beside the manger: plinth, two framed shafts with vases, impost, capital of rolled leaves, high abacus."""
    for w, o, a, b in ((.125, .34, 6.50, 6.69), (.115, .32, 6.69, 6.715), (.085, .30, 6.715, 7.07), (.13, .22, 6.715, 7.05), (.145, .33, 7.05, 7.075), (.155, .35, 7.075, 7.11), (.080, .29, 7.11, 7.50), (.10, .31, 7.49, 7.515), (.155, .37, 7.69, 7.73), (.175, .40, 7.73, 7.83)): box(m, .0, o, y - w, y + w, G + a, G + b, 'dressed', 0)
    for o, a, b, w in ((.30, 6.73, 7.05, .085), (.29, 7.12, 7.485, .080)): band(m, [(o + .004, y, G + a), (o + .004, y, G + b)], .115, name='urns', seed=round(a * 3), depth=.24); [box(m, o - .01, o + .022, *sorted((y + e * w, y + e * (w - .022))), G + a - .01, G + b + .01, 'dressed', 0) for e in (-1, 1)]
    C.capital(m, .28, y, G + 7.51, G + 7.70, .075, .13, .34)
    for e in (-1, 1): ball(m, (.37, y + e * .10, G + 7.70), (.03, .035, .03), 'dressed', 7, 5)
HOOD = np.array([(.0, 7.395), (.10, 7.42), (.19, 7.385), (.255, 7.29), (.285, 7.17), (.32, 7.06), (.40, 6.985), (.53, 6.945)])      # half of the bell-shaped opening of a shell niche: from the hinge at 1.63, above G
def hood_niche(m, c):
    """Shell niche of 1611: ribs fan out from the two rosettes, fluted S-shaped gable, moulding and plain hollow below."""
    k, N = 9, 57; A = np.linspace(0, math.pi, N); e = curve(HOOD, k); R = np.linspace(0, 1, k)[:, None]; g = np.abs(np.sin(8 * A)) ** .5; W = (.04 + .96 * R) ** .6; zb = 7.37 - .53 * R ** 1.15; q = np.sin(A) ** .7
    P = np.stack([.13 - (.44 * W + .05 * (g - 1) * (R > .02)) * np.sin(A), c + e[:, :1] * np.cos(A), G + e[:, 1:] * (1 - q) + zb * q], -1); skin(m, P, (.30 + .62 * g) * (.62 + .38 * R)); w = np.linspace(0, math.pi, 15); skin(m, np.stack([P[-1, ::4], P[-1, ::4] * (1, 1, 0) + (0, 0, G + 6.82)]), .6)
    for z0, z1, d in ((6.18, 6.78, 0), (6.78, 6.80, -.05), (6.80, 6.86, -.05), (6.86, 6.85, 0)): skin(m, [[(.13 - (.44 + (d if z0 != 6.78 or z == z1 else 0)) * math.sin(a), c + .53 * math.cos(a), G + z) for a in w] for z in (z0, z1)], .58 if d == 0 else .85)
    line = [(c + y, G + z) for y, z in e]; edge = [(c + .53, G + 6.20), *line[::-1][:-1], *[(2 * c - y, z) for y, z in line[1:]], (c - .53, G + 6.20)]
    for s in (-1, 1):
        r = curve(np.vstack([HOOD[1:] * (s, 1) + (c, G)]), 41); d = np.gradient(r, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]] * -s; n *= np.sign((n * (r - (c, G + 6.9))).sum(1).mean()); w_ = np.interp(np.linspace(0, 1, 41), [0, .3, .8, 1], [.10, .135, .12, .05])[:, None]; f = (np.arange(41) % 4 < 2)[:, None] * 1.; h = lambda x, o, t: (np.c_[0 * w_ + o, r + n * w_ * x], 0 * w_ + t); rows = [h(-.04, .10, .5), h(-.04, .22, .9), h(.18, .245, 1), h(.30, .20, .75), (np.c_[.225 - .045 * f, r + n * w_ * .34], 1 - .62 * f), (np.c_[.225 - .045 * f, r + n * w_ * .86], 1 - .55 * f), h(.90, .25, 1), h(1.02, .24, .95), h(1.02, .12, .6)]; skin(m, np.stack([q for q, _ in rows]), np.stack([t[:, 0] for _, t in rows]))
        rosette(m, .25, c + s * .066, G + 7.42, .064, .05); tube(m, [(-.12, c + s * .066, G + 7.41), (.24, c + s * .066, G + 7.415)], .062, 'dressed', 12, tint=tone(.7)); rosette(m, .20, c + s * .50, G + 7.02, .055, .05)
    return edge
def nativity(m):
    """Top storey (photo 1611): manger under a coffered vault between two square pilasters, a shell niche on each side, baluster columns at the ends on consoles; Annunciation left, the kings right."""
    z0, zm = G + 6.19, G + 6.76; edges = [hood_niche(m, s * 1.63) for s in (-1, 1)]; a = np.linspace(0, math.pi, 28); arc = lambda k=1.: [(.80 * k * math.cos(t), G + 7.04 + (.46 + .80 * (k - 1)) * math.sin(t) ** .85) for t in a]; mid = [(.80, zm - .2), *arc(), (-.80, zm - .2)]
    slab(m, [(-2.44, z0), (2.44, z0), (2.44, Z(100)), (1.6, Z(62)), (0, Z(38)), (-1.6, Z(62)), (-2.44, Z(100))], [mid, *edges], -.02, .13, 'dressed', (.93, .90, .85), back=False)
    o = np.linspace(.13, -.38, 8); q = np.array(arc()); T = lambda i, j, up: (o[j], q[i][0] * (1 + up * .06), G + 7.04 + (q[i][1] - G - 7.04) * (1 + up * .11))      # vault with sunk coffers, back wall, side walls
    for i in range(27):
        for j in range(7):
            v = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; P = [T(*k, 0) for k in v]
            if i % 2 and j % 2 and 2 < i < 24: Q = [T(*k, 1) for k in v]; m.add(P + Q, [[k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4][::-1] for k in range(4)] + [[4, 5, 6, 7]], 'dressed', tint=[tone(.7)] * 4 + [tone(.22)] * 4)
            else: m.add(P, [[0, 1, 2, 3]], 'dressed', tint=tone(.66))
    pane(m, mid, [], -.38, 'dressed', tone(.50))
    for s in (-1, 1): m.add([(.13, s * .80, zm - .2), (-.38, s * .80, zm - .2), (-.38, s * .80, G + 7.04), (.13, s * .80, G + 7.04)], [[0, 1, 2, 3][::s]], 'dressed', tint=tone(.55))
    sweep(m, arc(), [(-.015, .10), (.055, .10), (.055, .19), (.030, .20), (.022, .165), (.010, .165), (.005, .20), (-.015, .19)], 'dressed')
    e = [(y, G + 7.53 - .10 * (y / .85) ** 2) for y in np.linspace(.86, -.86, 19)]; sweep(m, e, [(.235, .10), (.235, .35), (.19, .33), (.165, .26), (.135, .24), (.125, .185), (.045, .185), (.035, .22), (.0, .20), (.0, .10)][::1], 'dressed'); d = curve([(y, z + .085) for y, z in e], 16)      # curved beam with a string of beads
    tube(m, [(.19, y, z) for y, z in d], .009, 'dressed', 4); [ball(m, (.20, y, z), (.028, .030, .030), 'dressed', 7, 5) for y, z in d]
    for s in (-1, 1):
        pilaster(m, s * .96); f = on(.13); acanthus(m, f, [(s * .16, G + 7.77), (s * .30, G + 7.86), (s * .44, G + 7.80), (s * .50, G + 7.745)], .05, .06); acanthus(m, f, [(s * .46, G + 7.74), (s * .60, G + 7.79), (s * .76, G + 7.70)], .04, .05, 3); acanthus(m, f, [(s * 1.10, G + 7.18), (s * 1.17, G + 7.36), (s * 1.24, G + 7.50), (s * 1.36, G + 7.60)], .065, .06, 5); strap(m, f, [(s * 1.10, G + 7.52), (s * 1.18, G + 7.62), *coil((s * 1.25, G + 7.64), .05, .015, math.pi / 2 + s * .6, math.pi / 2 - s * 4.6, 6)], [.018, .022, .012], .05, 13)
        y = s * 2.32; lathe(m, [(.085, 0), (.085, .03), (.065, .05), (.070, .09), (.078, .20), (.070, .28), (.060, .30), (.095, .33), (.105, .38), (.088, .40), (.085, .44), (.070, .47), (.056, .49), (.058, .66), (.066, .68), (.05, .70), (.075, .79), (.02, .79)], (.17, y, z0), 'dressed', 14); [foil(m, (.17 + .10 * math.cos(b), y + .10 * math.sin(b), z0 + .36), (math.cos(b), math.sin(b), -.2), .055, 1.57, WHITE, False, .5) for b in (-1.1, 0, 1.1)]; C.capital(m, .225, y, z0 + .66, z0 + .79, .05, .085, .25, .025); box(m, .05, .27, y - .10, y + .10, z0 + .79, z0 + .82, 'dressed', .015)
        box(m, .0, .32, y - .13, y + .13, z0 - .06, z0, 'dressed', .02); C.capital(m, .12, y, z0 - .34, z0 - .06, .05, .115, .29, .045)      # leafy console under the column
        g = Mesh(); u0, u1 = sorted((s * 1.0, s * 2.44)); run(g, [(.0, 0), (.215, .0), (.215, .10), (.26, .115), (.29, .15), (.29, .185), (.0, .185)], u0, u1, 'dressed'); m.join(g, (0, 0, z0 - .185)); [ball(m, (.215, s * b, z0 - .135), (.022, .034, .027), 'dressed', 7, 4) for b in np.arange(1.50, 2.19, .075)]      # ledge with its string of beads
        cross_top(m, .02, s * 2.26, G + 5.62, .55)
        F.put(m, F.carved('joseph' if s < 0 else 'lady', 2), .22, s * .50, zm, .70, -s * 58)
    F.put(m, F.carved('angel', 2), .12, -1.95, z0, .62, 62); quills(m, on(.04), [(-2.00, z0 + .30), (-2.03, z0 + .42), (-2.00, z0 + .50)], [(-2.10, z0 + .08), (-2.17, z0 + .34), (-2.07, z0 + .60)], 7, .03, ((1., 0, 1.), (.55, .025, .8)))      # angel and Mary of the Annunciation
    F.put(m, F.carved('lady', 2), .12, -1.40, z0, .77, -22); F.put(m, F.carved('lady', 2), .10, 1.30, z0, .71, 25); F.put(m, F.carved('child', 2), .24, 1.36, z0 + .20, .31, -20); F.put(m, F.carved('joseph', 2), .14, 1.72, z0, .73, -42); F.put(m, F.carved('elder', 2), .10, 2.06, z0, .82, -25)      # Mary with the Child, two kings
    zb = zm + .04; n = 24; a = np.linspace(-1.9, 1.9, n); r = np.linspace(0, 1, 9)[:, None]; w = .022 * np.sin(r * 8 * math.pi / 2 + np.arange(n)[None] * math.pi); skin(m, np.stack([.24 + (.13 + .04 * r + w) * np.cos(a), (.24 + .03 * r + w) * np.sin(a), zb + .20 * r + 0 * a], -1), .72 + 9 * w); tube(m, [(.24 + .175 * math.cos(q), .275 * math.sin(q), zb + .20) for q in np.linspace(0, math.tau, 25)], .024, 'dressed', 6); m.add([(.24 + .17 * math.cos(q), .27 * math.sin(q), zb + .19) for q in np.linspace(0, math.tau, 16, False)], [list(range(16))], 'dressed', tint=tone(.6))      # wicker manger
    tube(m, [(.30, .20, zb + .24), (.32, .08, zb + .28), (.32, -.06, zb + .29), (.31, -.12, zb + .28)], [.030, .048, .062, .040], 'dressed', 9, True); ball(m, (.32, -.18, zb + .30), (.046, .050, .046), 'dressed', 12, 9); [tube(m, [(.36, -.07, zb + .30), (.39, -.01 + .05 * e, zb + .34), (.38, -.05 + .10 * e, zb + .37)], [.020, .018, .012], 'dressed', 5, True) for e in (0, 1)]
    for s in (-1, 1): F.put(m, F.carved('angel', 2), .0, s * .15, zb + .12, .385, -s * 35)
    console(m)
def console(m):
    """Boat-shaped console under the manger: double rim with a cusp in the middle, winged head over two coils, sprays of acanthus (photo 1611)."""
    n = 33; y = np.linspace(-.82, .82, n); u = np.abs(y); top = G + np.interp(u, [0, .06, .12, .20, .32, .58, .70, .78, .82], [6.765, 6.785, 6.815, 6.785, 6.765, 6.765, 6.73, 6.66, 6.56]); bot = G + np.interp(u, [0, .15, .40, .65, .82], [6.375, 6.38, 6.42, 6.49, 6.555]); d = np.interp(u, [0, .5, .75, .82], [.50, .46, .34, .20])
    O = lambda t: .16 + (d - .16) * np.interp(t, [0, .35, .8, 1], [.32, .74, .98, 1.]); F_ = [(1., 0.), (.93, .02), (.86, .02), (.84, -.012), (.77, -.012), (.75, .008), (.70, .008), (.68, -.03), (.45, -.03), (.22, -.03), (.08, -.02), (.05, .02), (.0, .02)]
    P = np.stack([np.stack([O(t) + h, y, bot + (top - bot) * t], -1) for t, h in F_]); skin(m, P, np.array([1, 1, .95, .6, .9, 1, .9, .62, .82, .82, .7, 1, .8])[:, None] * np.ones(n)); skin(m, np.stack([np.stack([0 * y - .38, y, top], -1), P[0]]), .8); skin(m, np.stack([P[-1], np.stack([0 * y + .1, y, bot], -1)]), .6)
    S = lambda yy, zz, h: np.stack(np.broadcast_arrays(np.interp(np.abs(yy), u[n // 2:], d[n // 2:]) * (.62 + .38 * np.clip((np.asarray(zz) - G - 6.40) / .22, 0, 1)) - .025 + h, yy, zz), -1)
    for s in (-1, 1):
        at = lambda yy, zz, h: S(yy, G + np.asarray(zz), h); f = lambda q: [(s * a, b) for a, b in q]
        acanthus(m, at, f([(.17, 6.55), (.30, 6.62), (.46, 6.63), (.62, 6.60), (.67, 6.61)]), .080, .06, 6); acanthus(m, at, f([(.18, 6.50), (.30, 6.51), (.44, 6.54), (.58, 6.53)]), .060, .055, 5); acanthus(m, at, f([(.16, 6.45), (.26, 6.43), (.38, 6.46)]), .048, .045, 3)
        strap(m, at, f([(.02, 6.60), (.07, 6.625), *coil((.10, 6.56), .062, .018, 1.3, -4.4, 8)]), [.020, .024, .014], .06, 15); strap(m, at, f([(.02, 6.50), (.06, 6.47), *coil((.105, 6.455), .045, .012, 2.6, 7.6, 7)]), [.018, .020, .012], .055, 13)
        quills(m, at, f([(.04, 6.63), (.055, 6.66), (.045, 6.70)]), f([(.15, 6.635), (.20, 6.68), (.17, 6.735)]), 5, .03)
    child(m, .51, 0, G + 6.685, .060)
HALF = lambda z: np.interp(np.asarray(z) - G, [4.75, 5.02, 6.22, 6.67], [.64, .70, 1.0, 1.16])      # half width of the block with the angels: joints in the photo
_low = [q[1:] for q in ring(0, .95)[1:-1]]
def under(y): return np.interp(np.abs(y), [q[0] for q in _low[::-1] if q[0] >= 0], [q[1] for q in _low[::-1] if q[0] >= 0])
LEDGE = 5.42
def face(y, z, h=0.):
    """Front of that block: leans back like the arch behind it, swells into a bank of clouds under the angels and dives to the edge of the door."""
    y, z, h = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float), h); t = np.clip((z - under(y)) / (G + LEDGE - under(y)), 0, 1); w = np.clip((HALF(z) - np.abs(y)) / .26, 0, 1) ** .6; wall = np.interp(z - G, [5.45, 5.8, 6.2, 6.7], [.04, .13, .24, .30]); bank = -.42 + (.34 + .36 * w + .035 * t ** 3 * np.abs(np.sin(y * 13))) * np.sin(t * math.pi / 2); k = np.clip((z - G - LEDGE) / .035, 0, 1); return np.stack([np.where(t < 1, bank, bank * (1 - k) + wall * k) + h * np.where(t < 1, .75, 1.), y, z - h * np.where(t < 1, .66, 0)], -1)
def cloud(y, t, h): z0 = under(y); return face(y, z0 + (G + LEDGE - z0) * np.asarray(t), h)
def arms(m):
    """Two angels on their knees, one the mirror of the other, holding the crowned shield before a stretched cloth with two horns; under them rolling acanthus that meets on the middle line (photo 1611)."""
    t = Mesh(); a = np.linspace(0, 1, 25)[None]; b = np.r_[np.linspace(0, .93, 11), 1, 1.03, np.linspace(1.12, 2, 9)][:, None]; top = lambda y: G + 6.365 + .30 * (np.abs(y) / 1.16) ** 1.6; zl = G + LEDGE; wl = HALF(zl); y0 = a * np.where(b < 1, HALF(under(.6)) + (wl - HALF(under(.6))) * b, wl); zz = np.where(b < 1, under(y0) + (zl - under(y0)) * b, 0); y1 = a * (wl + (1.16 - wl) * (b - 1)); zz = np.where(b < 1, zz, zl + (top(a * 1.16) - zl) * (b - 1)); yy = np.where(b < 1, y0, a * HALF(zz)); P = face(yy, zz); skin(t, P, np.where(b < .97, .62 + .15 * b, np.where(b < 1.05, .95, .70)) * np.ones_like(a)); E = P[:, -1]; skin(t, np.stack([E, E - (.42, 0, 0)], 1), .75); skin(t, np.stack([P[-1], P[-1] - (.25, 0, 0)]), .85)
    c = [(y, top(y) - .055) for y in np.linspace(0, 1.12, 12)]; strip(t, on(.285), np.array(c), .058, [(-1, 0), (-1, .055), (-.6, .07), (.3, .05), (1, .06), (1, -.04)], [.5, .95, 1, .9, 1, .8])      # rolled hem of the cloth
    H_ = curve([(.31, 1.155, G + 6.68, .010), (.33, 1.09, G + 6.47, .040), (.33, 1.035, G + 6.30, .058), (.31, .985, G + 6.17, .062)], 12); tube(t, H_[:, :3], H_[:, 3], 'dressed', 9, True); tube(t, [(.31, .99, G + 6.185), (.31, .975, G + 6.15)], .078, 'dressed', 10, True)      # horn, its ring, and the fruit that falls out of it
    for y, z, q in ((.72, 5.99, .050), (.77, 5.86, .055), (.90, 5.84, .048)): C_ = curve([(.31, .97, G + 6.15), (.31, (.97 + y) / 2 + .02, G + (6.15 + z) / 2 + .02), (.27, y, G + z)], 9); R = q * np.array([.35, .6, .85, 1, 1, .9, .7, .45, .1]); tube(t, C_, R, 'dressed', 7, True, tone(.92)); [tube(t, C_[2:8] + np.c_[R[2:8] * .75, (R[2:8] * .75) * e, 0 * R[2:8]], .011, 'dressed', 4) for e in (-.75, .1, .9)]
    strap(t, face, [(.82, G + 6.15), (.74, G + 6.13), *coil((.76, G + 6.07), .055, .018, 1.6, 6.4, 6)], [.018, .024, .012], .05, 13)
    quills(t, face, [(.55, G + 5.92), (.56, G + 6.08), (.60, G + 6.24), (.70, G + 6.30)], [(.70, G + 5.70), (.93, G + 5.98), (1.01, G + 6.27), (1.07, G + 6.46)], 9, .034, ((1., 0., 1.), (.66, .024, .95), (.38, .044, 1.1))); strap(t, face, [(.51, G + 6.06), (.545, G + 6.22), (.60, G + 6.31), (.76, G + 6.36), (.98, G + 6.45)], [.020, .026, .024, .010], .05, 13)      # wing in low relief on the cloth
    quills(t, face, [(.50, G + 5.80), (.52, G + 5.70), (.52, G + 5.62)], [(.86, G + 5.78), (.85, G + 5.66), (.80, G + 5.55)], 5, .04)
    f = lambda p, w, h, n=20: strap(t, cloud, p, w, h, n); g = lambda p, w, h, n=4: acanthus(t, cloud, p, w, h, n); roll_ = lambda y, z, *k: [(y + a, z + b / .72) for a, b in coil((0, 0), *k)]      # (y, height between door edge 0 and ledge 1); .72 m from one to the other
    f([(.20, 1.03), (.19, .84), (.23, .62), (.32, .40), (.42, .27), *roll_(.55, .36, .115, .022, -2.0, 6.2, 11)], [.060, .070, .062, .050, .036, .022, .016], .10, 40); f([(.07, 1.02), (.115, .86), (.10, .68), (.045, .54), *roll_(.10, .36, .075, .016, 2.6, 9.6, 9)], [.034, .046, .040, .030, .020, .014], .085, 32); f([(.34, 1.02), (.38, .84), (.47, .70), *roll_(.60, .84, .095, .020, -2.1, 4.8, 9)], [.036, .050, .042, .028, .018], .09, 32)
    g([(.16, .62), (.19, .42), (.26, .22), (.38, .05)], .085, .09, 5); g([(.31, .82), (.36, .62), (.47, .54), (.56, .60)], .060, .08, 4); g([(.70, .62), (.715, .42), (.68, .20), (.62, .05)], .065, .08, 4); g([(.02, .33), (.045, .20), (.12, .07)], .055, .07, 3)
    for y, h, r in ((.045, .93, .045), (.08, 1.03, .040), (.66, 1.05, .045), (.74, 1.0, .040)): ball(t, face(y, G + LEDGE - .03 + .02 * (h > 1), .01), (r, r * 1.1, r), 'dressed', 9, 6)      # puffs of cloud at both ends of the bank
    F.put(t, F.carved('angel', 1), .22, .47, zl, .86, -76); m.join(t, (0, 0, 0)); m.join(t, (0, 0, 0), True)
    g = m; m = Mesh(); k = .165; c = G + 5.80; line = [(.80, 1), *[(.80 * math.cos(a) ** .7, -.30 - .80 * math.sin(a)) for a in np.linspace(0, math.pi / 2 - .01, 9)]]; line = line + [(-a, b) for a, b in line[-2::-1]]; P = lambda q, y=0., z=0.: [(y + a * k * q, c + z + b * k * q) for a, b in line]
    slab(m, ccw(P(1)), [], .20, .42, 'dressed', tone(.70), back=False); sweep(m, ccw(P(1)), [(-.030, .40), (.010, .40), (.007, .45), (-.024, .45)], 'dressed', closed=True); slab(m, ccw(P(.56, 0, .01)), [], .41, .445, 'dressed', back=False); [slab(m, ccw(P(.17, y * k * .27, .01 + z * k * .34)), [], .44, .465, 'dressed', tone(.74), back=False) for y, z in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]; [box(m, .41, .445, y * k - .014, y * k + .014, c + z * k - .017, c + z * k + .017, 'dressed', .004) for y, z in ((-.62, .84), (0, .84), (.62, .84), (-.64, .10), (.64, .10), (-.40, -.72), (.40, -.72))]      # five small shields, castles round them
    lathe(m, [(.085, 0), (.095, .02), (.075, .05), (.105, .09), (.118, .15), (.108, .20), (.075, .245), (.02, .262)], (.30, 0, c + k), 'dressed', 14); [box(m, .385, .425, -.085, .085, c + k + z, c + k + z + .014, 'dressed', 0, False, tone(.22)) for z in (.115, .145)]; box(m, .40, .43, -.008, .008, c + k + .09, c + k + .20, 'dressed', .003)      # helmet with its slits
    zc = c + k + .255; lathe(m, [(.085, 0), (.098, .012), (.098, .04), (.088, .052), (.105, .075), (.088, .075)], (.31, 0, zc), 'dressed', 14); [bud(m, .31 + .092 * math.cos(a), .092 * math.sin(a), zc + .055, .105) for a in np.linspace(-1.7, 1.7, 6)]
    for s in (-1, 1): strap(m, face, [(s * .09, c + k + .22), (s * .17, c + k + .21), (s * .205, c + k + .12), *coil((s * .165, c + k + .05), .04, .012, math.pi / 2 - s * 1.2, math.pi / 2 - s * 5.6, 5)], [.02, .032, .022, .012], .07, 14)
    g.join(m)
def king(m, s):
    """Saint standing in a niche behind the kneeling king or queen, canopy, console, twisted pillar with two small figures."""
    y = s * 3.02; z0, z1 = Z(508), Z(365); a = round_arch(y, .86, z0, z1 - .20, 9); slab(m, rect(y - .50, y + .50, SILL + .2, Z(345) + .10), [a], -.0, .10, 'dressed', (.95, .93, .89), back=False)
    e = np.linspace(0, math.pi, 11); V = [(.10 - .42 * math.sin(q), y + .43 * math.cos(q), z) for z in (z0, z1 + .24) for q in e]; m.add(V, [[i, 11 + i, 12 + i, i + 1] for i in range(10)], 'dressed', True, (.60, .57, .53)); m.add([(-.32 * 0 + .10 - .42 * math.sin(q), y + .43 * math.cos(q), z1 + .24) for q in e], [list(range(11))[::-1]], 'dressed', tint=(.28, .27, .25))
    F.put(m, F.carved('elder' if s < 0 else 'andrew', 1), .06, y + s * .17, z0, z1 - z0); F.put(m, F.carved('king' if s < 0 else 'lady'), .50, y - s * .16, z0, .96, -s * 48)
    canopy(m, .16, y, Z(345), 1.0, Z(135) - Z(345), tiers=2); bracket(m, .25, y, z0, 1.05, .62); twisted(m, .24, y, G + .30, z0 - .50, .085, turns=2.6)
    for e in (-1, 1): F.put(m, F.carved({(-1, -1): 'nun', (-1, 1): 'paul', (1, -1): 'queen', (1, 1): 'james'}[s, e], 2), .16, y + e * .30, Z(662), .74); bracket(m, .14, y + e * .30, Z(662), .30, .26); canopy(m, .13, y + e * .30, Z(590), .34, .42, tiers=1, spire_=False); shaft(m, .14, y + e * .50, G + .2, Z(345), .045, .7); [foil(m, (.12, y + e * (.17 + .13 * i), Z(568)), (1, 0, 0), .10, 1.57) for i in range(3)]
    p = s * 3.92                                                      # corner pier: two figures, block with relief, urn
    column(m, [(-.1, p - .34), (.50, p - .34), (.50, p + .34), (-.1, p + .34)], G, G + .85, 'dressed'); column(m, [(-.1, p - .27), (.40, p - .27), (.40, p + .27), (-.1, p + .27)], G + .8, Z(350), 'dressed', (.96, .94, .90))
    for e in (-1, 0, 1): shaft(m, .42, p + e * .26, G + .85, Z(350), .045, .5, rings=(Z(545), Z(420)))
    for e in (-1, 1): q = p + e * .14; F.put(m, F.carved({(-1, -1): 'bart', (-1, 1): 'peter', (1, -1): 'michael', (1, 1): 'paul'}[s, e], 2), .50, q, Z(545), .80); bracket(m, .46, q, Z(545), .28, .24); canopy(m, .44, q, Z(465), .34, .75, tiers=2, spire_=False)
    box(m, -.1, .50, p - .34, p + .34, Z(350), Z(350) + .10, 'dressed', .03); column(m, [(-.1, p - .23), (.34, p - .23), (.34, p + .23), (-.1, p + .23)], Z(350) + .1, Z(270), 'dressed'); band(m, [(.345, p, Z(350) + .12), (.345, p, Z(270) - .02)], .42, seed=int(2 + s)); box(m, -.1, .44, p - .31, p + .31, Z(270), Z(270) + .11, 'dressed', .03)
    lathe(m, [(.13, 0), (.15, .04), (.08, .10), (.08, .15), (.20, .30), (.25, .46), (.22, .60), (.12, .70), (.09, .76), (.15, .84), (.17, .92), (.10, .96), (.12, 1.04), (.02, 1.10)], (.14, p, Z(270) + .11), 'dressed', 18); [foil(m, (.14 + .215 * math.cos(a), p + .215 * math.sin(a), Z(270) + .11 + .36), (math.cos(a), math.sin(a), -.25), .13, 1.57) for a in np.arange(-2, 3) * .72]; [tube(m, [(.14, p + e * .10, Z(270) + .95), (.14, p + e * .27, Z(270) + .93), (.14, p + e * .22, Z(270) + .66)], .028, 'dressed', 6) for e in (-1, 1)]
def door(m):
    o = -.62; r = ring(o, 1.); pane(m, [q[1:] for q in r], [], o, 'door')
    for s in (-1, 1):
        for z0, z1 in ((.10, 1.38), (1.50, 2.78), (2.92, 3.82)):
            y0, y1 = sorted((s * .10, s * 1.40)); a, b = SILL + z0, SILL + z1
            for i in range(5): e = .085 * i; sweep(m, rect(y0 + e, y1 - e, a + e, b - e), [(-.045, o), (0, o), (-.008, o + .02 + .014 * i), (-.032, o + .035 + .014 * i)], 'door', closed=True)
            e = .44; d = min(e, (b - a) / 2 - .06); yy, zz = (y0 + y1) / 2, (a + b) / 2; m.add([(o + .08, y0 + e, a + d), (o + .08, y1 - e, a + d), (o + .08, y1 - e, b - d), (o + .08, y0 + e, b - d), (o + .16, yy, zz)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'door')
    for y, z in [(s * c, SILL + z) for s in (-1, 1) for c in (.05, 1.45) for z in np.arange(.1, 3.95, .15)] + [(s * y, SILL + z) for s in (-1, 1) for z in (.05, 1.44, 2.85, 3.88) for y in np.arange(.2, 1.4, .15)]: m.add([(o + q, y + r * math.cos(a), z + r * math.sin(a)) for q, r in ((0, .028), (.026, .017)) for a in np.arange(6) * math.tau / 6], [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [list(range(6, 12))], 'iron', True)
def portal(m):
    R_ = [np.array(ring(o, t)) for o, t in RINGS]; n = len(R_[0]); dark = (1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14)
    for j, (a, b) in enumerate(zip(R_, R_[1:])): C.ground(m, a, b, 'dressed', C.tone(.66) if j in dark else (.96, .94, .90))
    for o, t, r in ((.16, .05, .085), (.03, .315, .032), (-.12, .638, .042), (-.24, .84, .030)): tube(m, ring(o, t), r, 'dressed', 7 if r > .05 else 5)
    for s in (-1, 1):
        side = lambda o, t, z=0.: [q for q in (ring(o, t) if s > 0 else ring(o, t)[::-1])[1:31] if q[2] > SILL + z and abs(q[1]) > HALF(q[2]) - .04]; foot = lambda o, t, z: [(o, s * (2.5 - t), SILL + z), *side(o, t, z + .05)]
        band(m, foot(-.035, .203, .72), .155, .15, name='scroll', depth=.34); band(m, foot(-.31, .745, .72), .125, .25, name='vine', depth=.34, rows=4.6)      # tendril and vine run from the foot to the block with the angels
        q = np.array(foot(-.45, .912, .80)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; [foil(m, [np.interp(t, d, q[:, i]) for i in range(3)], (1, -s * .45, 0), .054, .4, WHITE, True, .9) for t in np.arange(.08, d[-1], .17)]
        for i in range(4):                                            # small figures climbing the embrasure, each under its own shell
            o, t, h = -.19, .475, .54; y = s * (2.5 - t); z = SILL + .75 + i * .90; F.put(m, SMALL[i % 3], o + .05, y, z, h, -s * 30, False, 1.15); bracket(m, o, y, z, .21, .17); k = curve([(y + .10 * math.cos(a), z + h + .02 + .13 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], 11); strip(m, on(o), k, .022, [(-1, 0), (-1, .10), (0, .13), (1, .10), (1, 0)], [.5, .9, 1, .9, .5]); [box(m, o, o + .10, q[0] - .024, q[0] + .024, q[1] - .03, q[1] + .004, 'dressed', 0) for q in (k[0], k[-1])]; quills(m, on(o), [(y - .012, z + h + .035), (y, z + h + .04), (y + .012, z + h + .035)][::-1], [(k[0] * .9 + np.array((y, z + h + .02)) * .1).tolist(), (y, z + h + .13), (k[-1] * .9 + np.array((y, z + h + .02)) * .1).tolist()], 7, .03)
        for o, t in ((.10, .13), (-.05, .44), (-.22, .74)): shaft(m, o, s * (2.5 - t), G + .2, G + 1.0, .075, .7)
        box(m, -.5, .34, *sorted((s * 1.62, s * 2.66)), G, G + .34, 'dressed', .04); putto(m, -.30, s * 1.02, SILL + 4.22, s)
        q = np.array(side(-.16, .475)); L_ = np.linalg.norm(np.diff(q, axis=0), axis=1).cumsum()
        for y in (1.27, 1.80): i = int(np.argmin(abs(abs(q[:, 1]) - y) + 9 * (q[:, 2] < SILL + 4.5))); d = q[min(i + 1, len(q) - 1)] - q[i - 1]; seraph(m, -.17, q[i][1], q[i][2], .078, math.atan2(d[2], d[1]) + (math.pi if d[1] < 0 else 0))
    nativity(m); arms(m)
    for s in (-1, 1): king(m, s)
    door(m); box(m, -.9, .95, -4.5, 4.5, G - .3, G + .17, 'dressed', .03); box(m, -.9, .55, -1.92, 1.92, G + .1, SILL, 'dressed', .03)
def height(x, y, zs=-1.95, z1=2.40):
    """Vault: x, y from -1 to 1 across the bay."""
    p = lambda t: max(0, 1 - abs(t) ** 2.3) ** .5; q = max(p(x), p(y)); return zs + (z1 - zs) * q - .22 * (abs(x) * abs(y)) ** 1.5
U0, U1, V0, V1 = 93.45, 104.2, .40, 11.40
def at(x, y, d=0.): return ((U0 + U1) / 2 + x * (U1 - U0) / 2, (V0 + V1) / 2 + y * (V1 - V0) / 2, height(x, y) - d)
def lobby(m):
    """Star vault with ribs and bosses, floor of coloured slabs, side wall; in u, v, z."""
    n = 28; t = np.linspace(-1, 1, n + 1); m.add([at(x, y) for y in t for x in t], [[(j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1, j * (n + 1) + i] for j in range(n) for i in range(n)], 'dressed', True, (.93, .87, .76))
    e = [at(x, 1) for x in t]; m.add(e + [(x, 13.62, z) for x, _, z in e], [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], 'dressed', True, (.93, .87, .76))      # plain barrel from the star vault to the end wall
    def rib(a, b, r=.10, k=16): p = [at(*(np.array(a) * (1 - s) + np.array(b) * s), .06) for s in np.linspace(0, 1, k)]; tube(m, p, r, 'dressed', 7, tint=(.95, .91, .83)); tube(m, [(x, y, z - .09) for x, y, z in p], r * .55, 'dressed', 5, tint=(.97, .93, .86))
    c = .985; boss = [(0, 0)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            rib((sx * c, sy * c), (0, 0), .12, 22); rib((sx * c, sy * c), (sx * .55, 0)); rib((sx * c, sy * c), (0, sy * .55)); lathe(m, [(.02, -.9), (.16, -.6), (.20, -.35), (.34, -.1), (.36, 0)], at(sx * c, sy * c, -.10), 'dressed', 10)
            rib((sx * .55, 0), (sx * .39, sy * .39), .08, 6); rib((0, sy * .55), (sx * .39, sy * .39), .08, 6); boss.append((sx * .39, sy * .39))
        rib((sx * .55, 0), (0, 0)); rib((0, sx * .55), (0, 0)); boss += [(sx * .55, 0), (0, sx * .55)]; rib((sx * c, -c), (sx * c, c), .13, 26); rib((-c, sx * c), (c, sx * c), .13, 26)
    for q in boss: x, y, z = at(*q); lathe(m, [(.02, -.26), (.12, -.25), (.24, -.21), (.27, -.16), (.27, -.02)], (x, y, z - .05), 'dressed', 14, (.98, .92, .82)); [ball(m, (x + .15 * math.cos(a), y + .15 * math.sin(a), z - .28), (.05, .05, .03), 'dressed', 6, 4) for a in np.arange(6) * math.tau / 6]
    r = np.random.default_rng(4); y = V0 - .95; TN = [(.96, .80, .60), (.96, .60, .46), (1., .76, .38), (.88, .74, .58), (.98, .88, .70)]; Z0 = G + .03; m.add([(93.45, y, G - .1), (104.2, y, G - .1), (104.2, y, Z0), (93.45, y, Z0)], [[0, 1, 2, 3]], 'dressed')
    while y < 13.6:                                                   # pink, yellow and cream slabs (photos 1572, 1611)
        d = min(r.uniform(.45, .62), 13.6 - y); x = 93.45
        while x < 104.2: w = min(r.uniform(.7, 1.3), 104.2 - x); m.add([(x, y, Z0), (x + w, y, Z0), (x + w, y + d, Z0), (x, y + d, Z0)], [[0, 1, 2, 3]], 'dressed', tint=TN[r.integers(5)]); x += w
        y += d
SMALL = []
def near(m):
    SMALL[:] = [F.carved(n, 2) for n in ('peter', 'nun', 'andrew')]; t = Mesh(); portal(t); west(m, t, 104.2, AXV); lobby(m)
