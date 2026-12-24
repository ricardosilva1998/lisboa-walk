# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 65 and 67, the yellow house with the pointed windows, as in 2022. Measures, sources, guesses: no65.md. Shared tools and options: houses.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no65.py -- --shot photo,front,avenue        no65.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = -40 + o), y = s - 33.7 (northwards, to the right seen from the avenue), z up."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses import *
from houses3 import weather, wear
start('no65', 'west', 33.7, 39.95)
E, FOOT, MID = 19.85, 8.4, 9.93
C = [1.75 + 2.71 * i for i in range(7)]                                      # middles of the seven windows
YEL, BASE, LIME, GRN, FRAME, SASH = (.67, .505, .145), (.335, .32, .295), (.60, .585, .55), (.012, .045, .028), (.020, .022, .020), (.74, .74, .72); S = dict(tint=LIME); TILE = (.36, .13, .07)
# storey: ledge under the stone band, top of the band, sill, impost, tip of the opening, tip of the frame; windows on one balcony; balcony ends; its brackets
FL = [(13.27, 13.86, 13.45, 15.70, 16.66, 17.06, (2, 3, 4), [(5.95, 13.60)], (6.35, 8.40, 11.25, 13.25)), (17.60, 18.16, 17.76, 19.98, 20.92, 21.36, (2, 3, 4), [(5.95, 13.60)], (6.35, 8.40, 11.25, 13.25)), (21.86, 22.42, 22.04, 24.18, 25.12, 25.52, (0, 1, 5, 6), [(.40, 5.38), (14.42, 19.40)], (.75, 2.95, 5.12, 14.70, 16.80, 19.10))]
IN = [(1, 0), (.97, .07), (.87, .22), (.71, .40), (.51, .61), (.28, .83), (.11, .95), (0, 1)] if not FAR else [(1, 0), (.78, .33), (0, 1)]
OUT = [(1, 0), (1, .07), (.94, .16), (.80, .30), (.60, .50), (.38, .71), (.19, .88), (.09, .985), (0, 1)] if not FAR else [(1, 0), (.82, .29), (0, 1)]
def moor(c, w, z0, zs, za, k=IN): r = [(c + w / 2 * a, zs + (za - zs) * b) for a, b in k]; return [(c + w / 2, z0)] + r + [(2 * c - y, z) for y, z in r[-2::-1]] + [(c - w / 2, z0)]
def pointed(m, c, w, z0, zs, za, zf, o=0., wide=.27, low=None, deep=.20):
    """Stone frame round a pointed opening; returns the opening."""
    a, b = moor(c, w, z0, zs, za), moor(c, w + 2 * wide, z0 if low is None else low, zs, zf, OUT)
    if FAR: pane(m, b, [], o + .05, 'stone', LIME); return a
    if low is None: ring(m, a, b, o - .02, o + .05, **S)
    else: slab(m, b, [a], o - .02, o + .05, 'stone', LIME, back=False)
    hole(m, a, o + .05, o - deep, 'stone', LIME); w += 2 * wide; [bar(m, o, o + .075, c + s * (w / 2 - wide / 2) - wide / 2 - .02, c + s * (w / 2 - wide / 2) + wide / 2 + .02, zs - .07, zs + .05, b=.015, **S) for s in (-1, 1)]; return a
def filling(m, a, c, w, z0, zs, za, o, frame=FRAME, rows=(.31, .60), door=False):
    """Dark outer frame, white casements with three panes each, crossed bars in the point."""
    if FAR: pane(m, a, [], .06, 'paint', SASH); [face(m, .07, c + s * w / 4 - .19, c + s * w / 4 + .19, z0 + .9, zs - .08, 'glass', ONE) for s in (-1, 1)]; m.add([(.07, c - .42, zs + .06), (.07, c + .42, zs + .06), (.07, c, za - .2)], [[0, 1, 2]], 'glass'); return
    q = o - .03; glass(m, rect(c, w, z0, zs), q); pane(m, moor(c, w, zs, zs, za)[1:-1], [], q, 'glass', (.55,) * 3); border(m, a, q, .06, .08, frame); bar(m, q, q + .08, c - w / 2, c + w / 2, zs - .06, zs, 'paint', frame); leaves(m, c, w - .12, z0 + .03, zs - .06, q, SASH, rows, .05, .10, .20, .05)
    h = za - zs; t = moor(c, w - .14, zs + .02, zs + .03, za - .10); border(m, t[1:-1], q, .035, .05, SASH); P = lambda y, z: (q + .035, c + y * w, zs + z * h); [tube(m, [P(0, .06), P(s * .22, .52)], .012, 'paint', 4, tint=SASH, up=(1, 0, 0)) for s in (-1, 1)]; [tube(m, [P(s * .34, .05), P(0, .52), P(s * -.10, .70)], .010, 'paint', 4, tint=SASH, up=(1, 0, 0)) for s in (-1, 1)]
def front(m):
    B = [moor(c, 1.14, f[2], f[3], f[4]) for f in FL for c in C]; G = [moor(C[2], 1.12, 10.48, 11.86, 12.74), moor(C[3], 1.46, 9.40, 11.92, 12.80), moor(C[4], 1.16, 10.38, 11.84, 12.72), moor(C[5], 1.16, 10.38, 11.84, 12.72), moor(18.0, 2.30, 9.40, 11.82, 12.86)]
    if FAR: face(m, 0, 0, E, 13.2, 26., 'plain', YEL); face(m, 0, 5.72, E, FOOT, 13.2, 'plain', YEL)
    else:
        for z0, z1, h in ((FOOT, 13.5, G), (13.4, 17.7, B[:7]), (17.6, 21.95, B[7:14]), (21.86, 26., B[14:])):
            h = [[(y, max(z, z0 + .001) if z < z0 + .06 else z) for y, z in q] for q in h]; pane(m, [(5.9 if z0 == FOOT else .0, z0), (E, z0), (E, z1), (5.9 if z0 == FOOT else 0, z1)], h, 0, 'plain', YEL)
    for k, f in enumerate(FL):
        for i, c in enumerate(C): a = pointed(m, c, 1.14, f[2], f[3], f[4], f[5]); filling(m, a, c, 1.14, f[2], f[3], f[4], -.17, FRAME if (i + k) % 3 else (.045, .026, .020))
        e = [.40, *[c + s * .84 for c in C for s in (-1, 1)], E - .40]; [bar(m, 0, .03, p, q, f[3] - .055, f[3] + .035, **S) for p, q in zip(e[::2], e[1::2])] if not FAR else bar(m, 0, .03, 0, E, f[3] - .05, f[3] + .04, **S)
        d = [.40, *[c + s * .57 for c in C for s in (-1, 1)], E - .40]; [bar(m, 0, .045, p, q, f[0] + .10, f[1], **S) for p, q in zip(d[::2], d[1::2])] if not FAR else bar(m, 0, .045, 0, E, f[0] + .1, f[1], **S)
        moulding(m, [(0, 0), (0, E)], [(0, f[0] - .06), (.05, f[0] - .04), (.05, f[0]), (.11, f[0] + .05), (.11, f[0] + .11), (0, f[0] + .14)] if not FAR else [(0, f[0] - .05), (.1, f[0] + .05), (0, f[0] + .14)], **S)
    for y0, y1 in ((0, .40), (E - .40, E)): ashlar(m, .06, y0, y1, 13.2 if y0 == 0 else FOOT, 25.7, .62, LIME)
    wear(m, YEL, WORN, .8)
def ground(m):
    for c, w, z0, zs, za, zf, low in ((C[2], 1.12, 10.48, 11.86, 12.74, 13.14, 10.26), (C[3], 1.46, 9.40, 11.92, 12.80, 13.20, None), (C[4], 1.16, 10.38, 11.84, 12.72, 13.12, 10.16), (C[5], 1.16, 10.38, 11.84, 12.72, 13.12, 10.16), (18.0, 2.30, 9.40, 11.82, 12.86, 13.22, None)):
        a = pointed(m, c, w, z0, zs, za, zf, 0., .25, low, .28); q = -.24
        if FAR:
            pane(m, a, [], .06, 'glass', (1.6, 1.4, 1.1) if c != C[3] else (.4, 1.2, .8))
            if low is None: bar(m, 0, .16, c - w / 2 - .27, c + w / 2 + .27, FOOT, z0 + .1, tint=BASE)      # the stone step under a door
            continue
        if c == C[2]: filling(m, a, c, w, z0, zs, za, q, GRN, (.36, .66)); continue
        if c == C[3]:
            pane(m, rect(c, w, 9.4, zs), [], q - .06, 'matt', DARK)
            for s in (-1, 1):
                l = c + s * w / 4; bar(m, q - .05, q, l - w / 4 + .01, l + w / 4 - .01, 9.52, zs - .05, 'paint', GRN); [(slab(m, rect(l, .54, u, v), [rect(l, .44, u + .05, v - .05)], q, q + .03, 'paint', mul(GRN, 1.3), back=False), bar(m, q, q + .02, l - .17, l + .17, u + .1, v - .1, 'paint', GRN, b=.015)) for u, v in ((9.68, 10.24), (10.34, 10.62), (10.72, 11.72))]
                bar(m, q, q + .02, l - .12, l + .12, 10.45, 10.50, 'metal', BRASS); ball(m, (q + .05, c + s * .09, 10.60), .035, 'metal', 8, 6, BRASS)
            pane(m, moor(c, w, zs - .05, zs, za), [], q - .04, 'glass', (.4,) * 3); bar(m, q - .04, q + .05, c - w / 2, c + w / 2, zs - .06, zs + .04, 'paint', GRN); border(m, moor(c, w, zs, zs, za)[1:-1], q - .04, .05, .06, GRN)
            for t in np.linspace(.12, PI - .12, 11): r = .62 * (1 if abs(t - PI / 2) < .5 else .82); tube(m, [(q, c + .12 * math.cos(t), zs + .06 + .12 * math.sin(t)), (q, c + r * math.cos(t), zs + .05 + r * math.sin(t))], .013, 'paint', 4, tint=GRN, up=(1, 0, 0))
            bar(m, -.35, .16, c - w / 2 - .27, c + w / 2 + .27, FOOT, 9.50, tint=BASE); continue
        glass(m, rect(c, w, z0, zs), q - .05, (2, 3) if c != C[4] else (0, 3), 1.25); pane(m, moor(c, w, zs, zs, za)[1:-1], [], q - .05, 'glass', (.7, .65, .6)); BR = (.055, .040, .032); border(m, a, q - .05, .05, .07, BR); bar(m, q - .05, q + .02, c - w / 2, c + w / 2, zs - .05, zs + .01, 'paint', BR)
        if w < 2: [bar(m, q - .04, q - .025, y - .005, y + .005, z0 + .05, zs - .05, 'paint', (.16, .13, .10)) for y in np.arange(c - .45, c + .5, .15)]; [bar(m, q - .04, q - .025, c - w / 2, c + w / 2, z, z + .01, 'paint', (.16, .13, .10)) for z in np.arange(z0 + .15, zs, .15)]; lathe(m, [(0, -.03), (.035, -.02), (.05, .03), (.02, .06)], (.02, c, za - .06), 'bulb', 10)
        else: [bar(m, q - .05, q + .03, y - .035, y + .035, 9.4, zs, 'paint', BR) for y in (17.42, 18.58)]; bar(m, q - .05, q + .0, 17.42, 18.58, 9.4, 9.72, 'paint', BR); bar(m, -.32, .12, c - w / 2 - .27, c + w / 2 + .27, FOOT, 9.52, tint=BASE)
    e = (5.9, C[2] - .81, C[2] + .81, C[3] - .98, C[3] + .98, C[4] - .83, C[4] + .83, C[5] - .83, C[5] + .83, 16.60, 19.40, E); [bar(m, 0, .03, p, q, 11.80, 11.89, **S) for p, q in zip(e[::2], e[1::2])]
    for a, b in ((5.9, C[3] - .98), (C[3] + .98, 16.60), (19.40, E)): bar(m, 0, .07, a, b, FOOT, 10.08, b=.02, tint=BASE)
    ashlar(m, .10, 5.66, 6.02, FOOT, 13.22, .7, LIME); ashlar(m, .08, 0, .36, FOOT, 13.22, .7, LIME)
    if not FAR: bar(m, 0, .03, 11.02, 11.52, 10.78, 11.54, b=.008, tint=(.62, .60, .56)); slab(m, rect(11.27, .42, 10.84, 11.48), [rect(11.27, .39, 10.855, 11.465)], .03, .034, 'matt', (.20, .19, .18), back=False); [bar(m, .04, .075, y - .11, y + .11, 12.93, 13.07, 'paint', (.02, .03, .07)) for y in (C[3], 18.0)]
def shop(m):
    """Shop of the two left bays: dark frame, three panes, stone lintel."""
    BL = (.018, .020, .026); face(m, -.02, .3, 5.72, 12.5, 13.25, 'paint', BL); glass(m, rect(2.98, 5.2, 9.62, 12.5), -.55, (1, 3), 1.6)
    hole(m, rect(3.01, 5.3, 9.55, 12.5), 0, -.55, 'paint', BL); bar(m, -.55, .05, .36, 5.66, FOOT, 9.58, tint=mul(LIME, .7))
    if FAR: return
    [bar(m, -.55, -.42, y - .05, y + .05, 9.55, 12.5, 'paint', BL) for y in (.42, 2.05, 3.75, 5.6)]; bar(m, -.55, -.4, .4, 5.6, 9.55, 9.82, 'paint', BL)
    for y, t in ((1.2, (.62, .58, .52)), (4.7, (.55, .42, .38)), (2.6, (.60, .55, .50))): lathe(m, [(.05, 0), (.34, .02), (.26, .45), (.15, .92), (.17, 1.18), (.19, 1.32), (.06, 1.46), (.05, 1.54), (.09, 1.62), (.08, 1.74), (0, 1.80)], (-.48, y, 9.82), 'matt', 14, t)
def balconies(m):
    for k, f in enumerate(FL):
        z = f[2]; o = .62
        for a, b in f[7]:
            p = [(0, a), (o, a), (o, b), (0, b)]; moulding(m, p, [(-.12, z - .20), (-.05, z - .17), (-.02, z - .09), (0, z - .07), (0, z)] if not FAR else [(-.05, z - .2), (0, z - .1), (0, z)], **S, caps=False); plate(m, p, z, **S); q = .12 if not FAR else .05; plate(m, [(0, a + q), (o - q, a + q), (o - q, b - q), (0, b - q)], z - .2, tint=mul(LIME, .75), down=True)
            railing(m, [(0, a + .06), (o - .06, a + .06), (o - .06, b - .06), (0, b - .06)], z + .06, .93, 0, YEL, [(o - .06, a + .06), (o - .06, b - .06)]); FAR or [tube(m, [(o - .06, y, z), (o - .06, y, z + 1.0)], .016, 'paint', 4, tint=IRON) for y in np.linspace(a + .06, b - .06, max(3, round((b - a) / 1.27)) + 1)[1:-1]]
        for y in f[8]: console(m, y, .20, z - .66, z - .18, .02, .44, LIME, False); FAR or lathe(m, [(0, -.10), (.05, -.05), (.07, 0)], (.10, y, z - .63), 'stone', 8, LIME)
        for i, c in enumerate(C):
            if i not in f[6]: railing(m, [(.02, c - .56), (.02, c + .56)] if not FAR else [(.08, c - .56), (.08, c + .56)], z + .04, .92, 0, (.12, .12, .12))
def crown(m):
    moulding(m, [(0, 0), (0, E)], [(0, 25.62), (.04, 25.64), (.04, 25.76), (.10, 25.84), (.14, 25.98), (.30, 26.10), (.36, 26.14), (.36, 26.30), (.42, 26.36), (.42, 26.44), (0, 26.48)] if not FAR else [(0, 25.62), (.12, 25.95), (.36, 26.12), (.42, 26.44), (0, 26.48)], tint=(.66, .655, .63)); W = (.66, .655, .63)
    for a, b in ((0, 5.76), (14.10, E)):
        face(m, -.02, a, b, 26.4, 27.2, 'plain', YEL); bar(m, -.30, .05, a, b, 27.18, 27.30, tint=W, back=True); on(m, (-.25, b), (-.25, a), lambda t, n: face(t, 0, 0, n, 26.4, 27.2, 'plain', YEL)); L_ = b - a
        if FAR: continue
        [slab(m, rect(a + (p + q) / 2 * L_, (q - p) * L_, 26.58, 27.08), [rect(a + (p + q) / 2 * L_, (q - p) * L_ - .12, 26.64, 27.02)], -.02, .0, 'paint', W, back=False) for p, q in ((.05, .42), (.45, .535), (.565, .95))]; bar(m, -.02, .02, a + (0 if a == 0 else L_ - .4), a + (.4 if a == 0 else L_), 26.4, 27.2, **S)
    a, b = 5.76, 14.10; w = [moor(c, 1.02, 26.55, 28.08, 28.62, RO) for c in (7.28, MID, 12.58)]; top = lambda y: 32.1 - abs(y - MID) * .505; line = [(a, 26.4), (b, 26.4), (b, top(b)), (MID, 32.1), (a, top(a))]
    pane(m, line, [] if FAR else w, .0, 'plain', YEL)
    for q, c in zip(w, (7.28, MID, 12.58)):
        g = moor(c, 1.52, 26.55, 28.08, 29.02, RI)
        if FAR: pane(m, g, [], .03, 'stone', LIME); pane(m, q, [], .04, 'glass', (2.6, 2.6, 2.4)); continue
        ring(m, q, g, -.02, .05, **S); hole(m, q, .05, -.18, **S); glass(m, rect(c, 1.02, 26.55, 28.08), -.18); pane(m, moor(c, 1.02, 28.08, 28.08, 28.62, RO)[1:-1], [], -.18, 'glass', (.55,) * 3); border(m, q, -.18, .05, .07, (.35, .37, .38)); leaves(m, c, .92, 26.6, 28.04, -.18, SASH, (.36, .66), .05, .10, .2, .05); bar(m, -.18, -.11, c - .5, c + .5, 28.03, 28.10, 'paint', SASH)
        [tube(m, [(-.14, c, 28.1), (-.14, c + .44 * math.cos(t), 28.1 + .44 * math.sin(t))], .012, 'paint', 4, tint=SASH, up=(1, 0, 0)) for t in (.7, PI / 2, PI - .7)]; bar(m, 0, .04, c - .09, c + .09, 28.98, 29.62, **S)
    for y0, y1 in ((a, a + .42), (b - .42, b)): bar(m, 0, .07, y0, y1, 26.45, 29.5, b=.02, **S); FAR or bar(m, 0, .11, y0 - .03, y1 + .03, 29.24, 29.36, b=.02, **S)
    e = (a + .42, 7.28 - .76, 7.28 + .76, MID - .76, MID + .76, 12.58 - .76, 12.58 + .76, b - .42); FAR or [bar(m, 0, .03, p, q, 28.04, 28.13, **S) for p, q in zip(e[::2], e[1::2])]; bar(m, 0, .035, a + .42, b - .42, 29.02, 29.12, tint=W)
    h = [(0, 29.52), (.04, 29.54), (.04, 29.64), (.14, 29.72), (.14, 29.80), (.24, 29.86), (.24, 29.94), (0, 29.98)]; moulding(m, [(0, a), (0, b)], h if not FAR else [h[0], h[-3], h[-1]], tint=W); x0, x1 = a - .36, b + .36
    for s, y in ((-1, x0), (1, x1)):                                          # raking mouldings of the gable
        d = np.array([MID - y, 32.24 - top(y) - .14]); d = d / np.hypot(*d); q = [(y, top(y) + .12), (MID, 32.24)]
        for g0, g1, o in ((-.12, .0, .34), (-.26, -.12, .24), (-.50, -.26, .10)):
            g = lambda t, k: (q[k][0], q[k][1] + t * 1.12); poly = ccw([g(g0, 0), g(g0, 1), g(g1, 1), g(g1, 0)]); slab(m, poly, (), -9. if g1 == 0 else -.05, o, 'stone', W, back=False)
        p = [(-9., y), (.34, y), (.34, MID), (-11., MID)]; z = [top(y) + .12, top(y) + .12, 32.24, 32.24]; m.add([(*u, v + .005) for u, v in zip(p, z)], [[0, 1, 2, 3] if s < 0 else [3, 2, 1, 0]], 'plain', tint=TILE)
        on(m, *(((-9., a), (0, a)) if s < 0 else ((0, b), (-9., b))), lambda t, n: face(t, 0, 0, n, 26.4, top(a) + .1, 'plain', YEL))
    if not FAR:
        for r, w_, o in ((.56, .10, .08), (.40, .07, .06), (.24, .06, .05)): A = bow(MID, 2 * r, 30.62, 30.62, 14)[:-1] + [(MID - r * math.cos(t), 30.62 - r * math.sin(t)) for t in np.linspace(0, PI, 15)[:-1]]; slab(m, A, [[(MID + (y - MID) * (r - w_) / r, 30.62 + (z - 30.62) * (r - w_) / r) for y, z in A]], 0, o, 'paint', W, back=False)
        [ball(m, (.02, MID + .10 * math.cos(t), 30.62 + .10 * math.sin(t)), .028, 'matt', 6, 5, (.03, .025, .02)) for t in np.linspace(0, math.tau, 7)[:-1]]
        for s in (-1, 1): T = ccw([(MID + s * .76, 30.12), (MID + s * 2.35, 30.12), (MID + s * .70, 30.98)]); slab(m, T, [[tuple(p) for p in K.inset(T, .06)]], 0, .04, 'paint', W, back=False)
    o = .42; A, B = 6.10, 13.76; z = 26.56; p = [(0, A), (o, A), (o, B), (0, B)]; moulding(m, p, [(-.02, z - .1), (0, z - .08), (0, z)], **S, caps=False); plate(m, p, z, **S); railing(m, [(0, A + .05), (o - .05, A + .05), (o - .05, B - .05), (0, B - .05)], z + .05, .93, 0, YEL, [(o - .05, A + .05), (o - .05, B - .05)]); FAR or [tube(m, [(o - .05, y, z), (o - .05, y, z + 1.0)], .016, 'paint', 4, tint=IRON) for y in np.linspace(A, B, 7)[1:-1]]
    if not FAR:
        for y in np.arange(A + .55, MID + .6, .62):
            bar(m, o - .02, o + .16, y - .27, y + .27, 27.36, 27.54, 'matt', (.02, .022, .02), True)
            for i in range(9): t = RND.uniform(-.25, .25); tube(m, [(o + .06, y + t * .7, 27.5), (o + .06 + RND.uniform(-.05, .08), y + t, 27.62 + RND.uniform(0, .10))], [.05, .015], 'matt', 4, tint=(.05, .13 + .05 * RND.uniform(), .025))
    wear(m, YEL, WORN, .8)
WORN = weather(65, YEL, (.70, .61, .36), (.27, .225, .15), 10.0, [f[0] - .06 for f in FL] + [25.6, 29.5])
RO = [(1, 0), (.97, .22), (.86, .47), (.68, .66), (.45, .78), (.22, .86), (.08, .94), (0, 1)] if not FAR else [(1, 0), (.7, .65), (0, 1)]; RI = [(1, 0), (1, .14), (.93, .34), (.78, .50), (.56, .62), (.32, .70), (.16, .80), (.06, .97), (0, 1)] if not FAR else [(1, 0), (.7, .55), (0, 1)]
def roof(m):
    r, z = -11.7, 32.1; m.add([(-.3, -.05, 26.9), (-.3, E, 26.9), (r, E + .78, z), (r, -.82, z), (-23.5, E + 1.5, 27.0), (-23.5, -1.6, 27.0)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'plain', tint=TILE)
    gable = [(0, FOOT + 3), (23.5, FOOT + 3), (23.5, 27.0), (11.8, z), (0, 27.0)]; on(m, (-23.5, -1.6), (0, 0), lambda t, n: pane(t, [(n - y, q) for y, q in gable][::-1], [], 0, 'plain', mul(YEL, .95))); on(m, (0, E), (-23.5, E + 1.5), lambda t, n: pane(t, [(y, q) for y, q in gable], [], 0, 'plain', (.55, .52, .46)))
    m.add([(-23.5, -1.6, FOOT), (-23.5, E + 1.5, FOOT), (-23.5, E + 1.5, 27.), (-23.5, -1.6, 27.)], [[3, 2, 1, 0]], 'plain', tint=(.55, .52, .46))
def pipes(m):
    if FAR: return
    for y in (5.68, 14.0): tube(m, [(.10, y, 25.45), (.10, y, 14.2), (.02, y, 14.0)], .055, 'plain', 10, tint=YEL); bar(m, 0, .22, y - .11, y + .11, 25.42, 25.66, 'plain', YEL, b=.03); [bar(m, 0, .17, y - .07, y + .07, z, z + .05, 'plain', mul(YEL, .85)) for z in (15.2, 17.2, 19.4, 21.5, 23.6)]
    tube(m, [(.12, 5.62, 14.0), (.12, 5.62, 9.5)], .05, 'paint', 8, tint=(.42, .43, .43)); tube(m, [(.03, .4, 13.19), (.05, 3., 13.15), (.03, 6., 13.19), (.05, 9., 13.14), (.03, 14., 13.18), (.03, E, 13.17)], .012, 'paint', 4, tint=DARK)
def stains(m):
    """Rain runs: under every ledge, longer ones under both ends of each sill and frame, dirt on the stone base."""
    for k, f in enumerate(FL):
        runs(m, .008, .5, E - .5, f[0] - .06, .7); runs(m, .118, .5, E - .5, f[0] + .10, .12); runs(m, .048, .4, E - .4, f[1], .5)
        for c in C:
            if k or c > 5.9: [runs(m, .012, c + s * .62 - .28, c + s * .62 + .28, f[0] - .05, 1.2) for s in (-1, 1)]
            runs(m, .047, c - .57, c + .57, f[2] - .01, .3)
    for c, z in ((C[2], 10.24), (C[4], 10.14), (C[5], 10.14)): runs(m, .012, c - .8, c + .8, z, .16); runs(m, .076, c - .8, c + .8, 10.06, .9)
    for a, b in ((5.9, C[3] - .98), (C[3] + .98, 16.60)): runs(m, .073, a, b, 10.06, .7); runs(m, .075, a, b, 10.06, .4)
    for f in FL:                                                                   # long streaks below the sills and the ends of the balconies
        for y in [*[c + s * .60 for c in C for s in (-1, 1)], *f[8]]: w = RND.uniform(.16, .34); (f is not FL[0] or y > 5.9) and runs(m, .014 + .001 * RND.integers(3), y - w, y + w, f[0] - .05, RND.uniform(1.3, 2.4))
    for a, b in ((5.9, C[3] - .98), (C[3] + .98, 16.60), (19.40, E)): runs(m, .077, a, b, 9.95, .9)
    runs(m, .008, .5, E - .5, 25.6, .9); runs(m, .064, 0, .4, 21., 1.6); runs(m, .064, E - .4, E, 24., 1.8); runs(m, .425, 0, E, 26.42, .1)
def awning(m):
    """Blank awning of the left shop; its name is an object of its own (name)."""
    N_ = (.014, .018, .034); m.add([(.04, .15, 13.10), (.04, 5.75, 13.10), (1.25, 5.75, 12.15), (1.25, .15, 12.15), (1.25, 5.75, 11.86), (1.25, .15, 11.86)], [[3, 2, 1, 0], [5, 4, 2, 3]], 'matt', tint=N_); m.add([(.04, .15, 13.09), (.04, 5.75, 13.09), (1.24, 5.75, 12.14), (1.24, .15, 12.14), (1.24, 5.75, 11.86), (1.24, .15, 11.86)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'matt', tint=mul(N_, .7)); [m.add([(.04, y + d, 13.10), (1.25, y + d, 12.15), (1.25, y + d, 11.86), (.04, y + d, 12.9)], [q], 'matt', tint=N_) for y in (.15, 5.75) for d, q in ((-.004, [3, 2, 1, 0]), (.004, [0, 1, 2, 3]))]
def name(m):
    if FAR: return
    n = math.hypot(1.21, .95); lettering(m, 'ROSA CLARÁ', 2.95, 11.94, .95, 1.256, tint=SASH, space=1.2); t = Mesh(); lettering(t, 'ROSA CLARÁ', 2.95, -.1, 2.1, 0, tint=SASH, space=1.2); t.v = [(.66 - z * 1.21 / n + .95 / n * .012, y, 12.613 + z * .95 / n + 1.21 / n * .012) for _, y, z in t.v]; m.join(t)

PARTS = dict(front=[front], ground=[ground, shop, awning], balconies=[balconies], crown=[crown], roof=[roof, pipes], runs=[stains]); FARPARTS = dict(far=[front, ground, shop, awning, balconies, crown, roof]); BRANDS = dict(rosa_clara=[name])
CAMS = dict(front=((30., 9.9, 11.2), (0, 9.9, 19.8), 29), avenue=((9., -8., 11.2), (0, 9., 18.), 24), close=((6.5, 12.2, 11.2), (0, 9.6, 13.6), 22), roof=((44., 34., 13.), (0, 9., 21.), 45))
PHOTOS = dict(photo=(18.154, 13.395, 10.415, -.1064, .3606, .0375, 1676.6, 1280, 1920), wide=(27.04, 13.674, 9.897, -.022, .128, -.005, 758.2, 1280, 856)); BLOCKS = [(-17, -.1, -11.6, -.1, 6, 23.6, (.62, .58, .48)), (-17, -.15, E + .05, E + 13, 6, 34.6, (.25, .02, .03))]
EYES = ((3., 3., 11.), (3., 15., 11.), (12., 10., 11.2), (20., 30., 11.), (18., -12., 11.), (50., 10., 11.), (34., -24., 30.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(.1, 19.7, 9.8, 32.))
