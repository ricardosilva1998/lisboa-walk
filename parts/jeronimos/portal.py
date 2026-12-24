# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""South portal, drawn from the straight-on photo 1542 (px gives metres from the axis and height)."""
import math
import numpy as np
from kit import *
from church import px, AX, WALL
def far(m):
    """Light version, seen from 70 m on: the same silhouette, figures and canopies as plain turned shapes, hollows in dark tones."""
    from portal_near import P
    from carve import tone, ground, sheet
    t = Mesh(); W = (.95, .93, .90); D, H = tone(.42), tone(.62)
    if not FAR: import figure as F; folk = [F.saint(i, hold=None, knee=1 - 2 * (i % 2), nr=12, na=16) for i in range(5)]
    def saint(o, y, z, h):
        if not FAR: F.put(t, folk[int(abs(y * 7 + z * 3)) % 5], o, y, z, h, 0, y > 0, 1.2); return
        loft(t, o, y, [(h * .20, 0), (h * .20, h * .72), (h * .08, h * .83), (h * .06, h)], z, 4, .1, 'dressed', (1, .98, .95))
    def strip(name, pts, w, tint=W, k=6.4):                           # flat strip with the sculpted sheet on it; the far file has no such picture
        p = np.asarray(pts, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; b = np.c_[0 * d[:, 0], d[:, 2], -d[:, 1]] * w / 2; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))] / (w * k); FAR or sheet(t, name, np.stack([p - b, p + b], 1), s_, [0, 1], 0, (1, 0, 0), tint, edge=False)
    def block_(o, y, z0, z1, w):                                      # carved block: canopies and consoles seen from afar
        if FAR: loft(t, o, y, [(w * .5, 0), (w * .5, z1 - z0)], z0, 4, 0, 'carved', H); return
        a = np.linspace(-1.9, 1.9, 7); sheet(t, 'leafy', [[(o + w * .5 * math.cos(q), y + w * .5 * math.sin(q), z) for z in (z0, z1)] for q in a], a / math.tau + .5, [0, 1], 0, (1, 0, 0), (.95, .92, .88), edge=False); t.add([(o + w * .5 * math.cos(q), y + w * .5 * math.sin(q), z0) for q in a], [list(range(7))[::-1]], 'dressed', tint=D)
    def hood_(o, y, z, w, h, c=(.86, .84, .80)): FAR or block_(o, y, z, z + h * .5, w); loft(t, o, y, L([(w * .40, 0), (w * .56, h * .08), (w * .50, h * .42), (w * .28, h * .50), (w * .30, h * .72), (.02, h)], [(w * .52, 0), (w * .50, h * .42), (w * .28, h * .52), (.02, h)]), z, 4, 0, 'carved', c)
    def desk(o, y, z, w, h): loft(t, o, y, L([(.03, -h), (w * .42, -h * .55), (w * .40, -h * .3), (w * .55, -h * .15), (w * .55, 0)], [(.03, -h), (w * .55, -h * .2), (w * .55, 0)]), z, L(5, 4), .1, 'dressed', W)
    def post(o, y, z0, z1, r, tip=.0): loft(t, o, y, [*L([(r * 1.5, 0), (r * 1.5, (z1 - z0) * .22), (r, (z1 - z0) * .25)], [(r * 1.2, 0)]), (r, z1 - z0), *([(r * 1.4, z1 - z0 + .1), (.02, z1 - z0 + tip)] if tip else [])], z0, 4, .5, 'dressed', W)
    g = G + .9
    for s in (-1, 1):
        c = s * 4.83; top = P(0, 1212, 1.95)[1]; column(t, [(0, c - .95), (1.45, c - .95), (1.45, c + .95), (0, c + .95)], g, top, 'dressed', H); column(t, [(-.1, c - 1.1), (1.95, c - 1.1), (1.95, c + 1.1), (-.1, c + 1.1)], top, top + .16, 'dressed', W)
        for e in (-1, 1): post(1.75, c + e * .84, g, top, .20, 0); hood_(1.75, c + e * .84, top + .1, .34, 1.5, W)
        zf = P(0, 1503, 1.95)[1]; post(1.8, c, g, zf - .5, .14); desk(1.8, c, zf, .82, .7); saint(1.8, c, zf, 1.55); hood_(1.8, c, zf + 1.62, .95, 2.9); yo = c + s * 1.12; post(.6, yo, g, zf - .5, .12); desk(.6, yo, zf, .62, .6); saint(.6, yo, zf, 1.42); hood_(.6, yo, zf + 1.5, .7, 2.2)      # the niche on the outer flank, as in the near version: the side seen from the east (171 view)
        column(t, [(0, c - .6), (.75, c - .6), (.75, c + .6), (0, c + .6)], top, P(0, 830, 1.)[1], 'dressed', H); post(1.2, c, top, P(0, 830, 1.)[1], .17); loft(t, .7, c, [(.62, 0), (.62, .2), (.36, .3), (.36, 1.0), (.44, 1.2), (.24, 1.9), (.34, 2.1), (.02, 3.0)], P(0, 835, 1.)[1], 6, 0, 'dressed', W)
        for e in (-1, 1): zf = P(0, 1092, 1.05)[1]; y = c + e * .47; desk(1.05, y, zf, .56, .6); saint(1.05, y, zf, 1.4); hood_(1.05, y, zf + 1.45, .6, 3.4)
        a, b = sorted((s * 1.68, s * 4.2)); column(t, [(-.1, a), (.05, a), (.05, b), (-.1, b)], P(0, 1200, .6)[1], P(0, 720, .6)[1], 'dressed', D)
        T = lambda q: P(0, q, .6)[1]
        for x, w, z0, z1, tp in ((847, .40, 1180, 742, 624), (782, .34, 1168, 775, 692)): y = s * abs(P(x, 0, .6)[0]); column(t, [(-.1, y - w / 2), (.72, y - w / 2), (.72, y + w / 2), (-.1, y + w / 2)], T(z0), T(z1), 'dressed', W); strip('urns', [(.73, y, T(1050)), (.73, y, T(z1 + 20))], w * .92, W, 8); loft(t, .5, y, L([(w * .5, 0), (w * .7, (T(tp) - T(z1)) * .3), (w * .3, (T(tp) - T(z1)) * .5), (w * .45, (T(tp) - T(z1)) * .7), (.02, T(tp) - T(z1))], [(w * .6, 0), (.02, T(tp) - T(z1))]), T(z1), L(6, 4), .5, 'dressed', W)
        for x, w, ups, end in ((743, .84, ((785, 883), (957, 1050)), 690), (815, .62, ((796, 891), (972, 1062)), 655)):      # two rows of figures, one carved mass between them
            y = s * abs(P(x, 0, .6)[0]); (a0, b0), (a1, b1) = ups; block_(.5, y, T(a1 - 4), T(b0) - .06, w * .9); desk(.5, y, T(b0), w, .2); desk(.5, y, T(b1), w, .62); hood_(.5, y, T(a0 - 4), w, T(end) - T(a0 - 4))
            for a, b_ in ups: saint(.5, y, T(b_), (T(a) - T(b_)) * 1.02)
        column(t, [(0, s * 5.0 - 1.9), (2.45, s * 5.0 - 1.9), (2.45, s * 5.0 + 1.6), (0, s * 5.0 + 1.6)], G + .4, g + .7, 'dressed', W)
        door = round_arch(s * 1.46, 2.04, g, P(0, 1465, -.2)[1] - 1.02, 4); pane(t, door, [], -.33, 'door', (.10, .05, .035) if FAR else WHITE)
    line = [(-4.4, g), (4.4, g), (4.4, 3.2), (2.1, 4.95), (.75, 5.1), (0, 6.35), (-.75, 5.1), (-2.1, 4.95), (-4.4, 3.2)]; flat = lambda e: ogive(0, 6.62, g, .30, 3.62, 8, e); slab(t, line, [flat(.86)], -.3, .85, 'carved', tone(.80), back=False)
    R = [[(o, *q) for q in flat(e)] for o, e in ((.85, .90), (1.2, .92), (1.12, .76), (.88, .74), (.86, .46), (1.08, .40), (1.0, .30), (.76, .28), (.66, .04), (.80, 0), (-.35, 0))]
    for a, b, c in zip(R, R[1:], (W, W, D, H, D, W, D, H, D, tone(.7))): ground(t, a, b, 'carved' if c is H else 'dressed', c)
    [strip(n_, [(o_, *q) for q in flat(e)[1:-1]], w_, W) for n_, o_, e, w_ in (('scroll', 1.11, .60, .34), ('vine', 1.02, .16, .28))]
    pane(t, flat(0), [round_arch(s * 1.46, 2.04, g, P(0, 1465, -.2)[1] - 1.02, 4) for s in (-1, 1)], -.35, 'carved', tone(.80)); z = P(0, 1428, -.2)[1]; column(t, [(-.35, -3.1), (-.2, -3.1), (-.2, 3.1), (-.35, 3.1)], z, z + .42, 'dressed', W); strip('medal', [(-.19, -3.1, z + .21), (-.19, 3.1, z + .21)], .36, W, 16)
    for s, n_ in ((-1, 'jerome'), (1, 'cross')): FAR or sheet(t, n_, [[(-.33, s * 1.62 + e * 1.4 * q, z + .44 + 1.6 * f * max(.02, 1 - e * e) ** .5) for f in (0, .5, 1)] for q in [1] for e in np.linspace(-1, 1, 11)], np.linspace(0, 1, 11), [0, .5, 1], 0, (1, 0, 0), W, edge=False)
    for s in (-1, 1): FAR and saint(-.2, s * 1.6, z + .45, 1.3)
    zf = P(0, 1528, .2)[1]; post(.1, 0, g, zf - .4, .22); desk(.15, 0, zf, .56, .5); saint(.15, 0, zf, 1.36); hood_(.1, 0, zf + 1.45, .66, 2.6)
    y0 = -P(900, 0, 0)[0]; z0, z1 = P(0, 1072, 0)[1], P(0, 835, 0)[1]; hw = lambda e: ogive(0, 2 * y0, z0, z1 - y0 * .95, z1, 6, e); R = [[(o, *q) for q in hw(e)] for o, e in ((-.1, 1.12), (.36, 1.10), (.34, .84), (.05, .76), (-.12, .40), (-.65, 0))]
    for a, b, c in zip(R, R[1:], (W, W, D, H, tone(.75))): ground(t, a, b, 'dressed', c)
    pane(t, hw(0), [], -.65, 'glass', (.045, .045, .05) if FAR else WHITE); zf = P(0, 1042, 1.15)[1]; desk(1.05, 0, zf, .85, 1.0); saint(1.05, 0, zf, 1.85)
    T = lambda q: P(0, q, .6)[1]; loft(t, .1, 0, [(.02, 0), (.9, .15), (1.15, T(655) - T(742))], T(742), 6, 0, 'carved', tone(.7)); column(t, [(0, -.95), (.55, -.95), (.55, .95), (0, .95)], T(660), T(520), 'carved', tone(.66)); hood_(.75, 0, T(660), .8, 2.6, W)
    for s in (-1, 1): [post(q, s * abs(P(x, 0, q)[0]), T(650), T(e + 40), .10, .95) for x, q, e in ((886, .52, 520), (936, 1.0, 485))]
    k = .72; column(t, [(-.45, -k), (-.05, -k), (-.05, k), (-.45, k)], T(505), T(205), 'dressed', tone(.6)); [column(t, [(-.45, s * k - .10), (.78, s * k - .10), (.78, s * k + .10), (-.45, s * k + .10)], T(425), T(205), 'dressed', W) for s in (-1, 1)]; loft(t, .45, 0, [(.2, 0), (.28, .2), (.28, T(425) - T(505)), (.44, T(418) - T(505))], T(505), 6, .5, 'dressed', W); saint(.5, 0, T(415), T(292) - T(415))
    column(t, [(-.55, -k - .2), (.97, -k - .2), (.97, k + .2), (-.55, k + .2)], T(290) + .2, T(203), 'dressed', W); [hood_(q, s * k, T(205), .3, 1.1, W) for q in (-.35, .8) for s in (-1, 1)]; loft(t, .02, 0, [(.56, 0), (.16, T(64) - T(204)), (.28, T(60) - T(204)), (.26, T(44) - T(204)), (.05, T(30) - T(204))], T(204), 6, .5, 'dressed', W); cross_top(t, .02, 0, T(36), 1.5)
    for i in range(3): column(t, [(0, -7.9 + .35 * i), (3.6 - .4 * i, -7.9 + .35 * i), (3.6 - .4 * i, 7.9 - .35 * i), (0, 7.9 - .35 * i)], G + .3 * i, G + .3 * (i + 1), 'dressed', (.88, .87, .85))
    south(m, t, WALL, AX)
def near(m): import portal_near; portal_near.near(m)
