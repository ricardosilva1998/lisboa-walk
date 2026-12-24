# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carving for the large fronts of Rua das Portas de Santo Antao: garlands, shell, scrolls and window crests of the Politeama, oak branches of the Ateneu, capitals and friezes of the Associacao Comercial.
Measured on photos 333 and 375 (Politeama; scale: name panel 7.6 m, side panel 4.64 m, door 2.54 m), 335 (Ateneu), 363 (Associacao; arches 4.5 m apart). Plain numpy, frame as in carved.py: o out of the wall, y right, z up.
POLITEAMA lists every place as (piece, y from the middle of its axis, z, mirrored); masks and arms belong to parts/statues and are not here."""
import math
import numpy as np
import carved as C
from carved import Piece, PI, TAU, unit

PALE, OAK, LIOZ = (.584, .511, .397), (.546, .491, .411), (.508, .441, .343)          # stone colours of the three fronts in parts/sao_domingos/street.py
_k = lambda tint: dict(mat='matte', tint=tint)


def husks(m, P, D, r, lod):
    """Bell flowers pushed into each other along the points P (o, y, z), each opening the way the garland runs."""
    n = 9 if lod == 0 else 6; a = np.linspace(-PI / 2 - .25, PI / 2 + .25, n); rows, tone = [], []
    for i in range(len(P) - 1):
        for t, k, g in ((0., .62, .45), (.35, .84, .85), (.85, 1.05, 1.), (.98, .98, .7)) if lod == 0 else ((0., .65, .5), (.9, 1.05, 1.)):
            c = P[i] + (P[i + 1] - P[i]) * t; s = np.array([0, -D[i][2], D[i][1]]); f = r * (.75 + .25 * i / max(1, len(P) - 2)) * k; rows.append([c + s * f * math.sin(q) + np.array([1., 0, 0]) * f * math.cos(q) for q in a]); tone.append(g)
    return C.grid(m, rows, (1, 0, 0), np.array(tone)[:, None])
def swag(m, pts, r, lod=0, seed=1, husk=(.22, .22), end=(.55, .55), o=.02):
    """Hanging rope of bell flowers, leaves, blossoms and berries along pts (y, z). husk: share of the length at either end that is bell flowers; end: thickness there, 0 = runs out in a point."""
    g = np.random.default_rng(seed); L = C.curve(pts, 6); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; S = s[-1]; at = lambda u: np.array([np.interp(u * S, s, L[:, i]) for i in (0, 1)])
    def fat(u): k = math.sin(PI * min(1, max(0, u))) ** .6; e = end[0] * (1 - u) + end[1] * u; return r * (e + (1 - e) * k)
    way = lambda u: unit(at(min(1, u + .02)) - at(max(0, u - .02)))
    for a, b in ((0, husk[0]), (1, 1 - husk[1])):
        if a != b:
            n = max(2, round(abs(b - a) * S / (r * .75))); U = np.linspace(a, b, n + 1); P = np.array([(o + .25 * fat(u), *at(u)) for u in U]); D = [np.r_[0, way(u)] * (1 if b > a else -1) for u in U]; husks(m, P, D, r * .55, min(lod, 1))
    u0, u1 = husk[0] * .9, 1 - husk[1] * .9; n = max(3, round((u1 - u0) * S / (r * (.72 if lod == 0 else 1.15)))); U = np.linspace(u0, u1, n + 1); b = np.linspace(-PI / 2, PI / 2, 5); Q = []
    for u in U: c, d, f = at(u), way(u), fat(u) * .62; Q.append([(o + f * math.cos(w), c[0] - d[1] * f * math.sin(w), c[1] + d[0] * f * math.sin(w)) for w in b])
    C.grid(m, Q, (1, 0, 0), .38 if lod < 2 else .8)
    if lod == 2: return m
    for i, u in enumerate(U):
        c, d, f = at(u), way(u), fat(u); q = np.array([-d[1], d[0]]); k = 1 if u < .5 or end[1] == 0 else -1
        for j in (-1, 1):                                                 # leaves that stick out at both sides and throw the shadow
            v = unit(d * k * g.uniform(.3, .9) + q * j); l = f * g.uniform(.75, 1.15); p = c + q * j * f * .38; C.leaf(m, [(o + f * .35, *p), (o + f * .62, *(p + v * l * .5)), (o + f * g.uniform(.10, .45), *(p + v * l))], (1, *(q * j * .3)), f * g.uniform(.62, .85), 1, tip=False, tone=g.uniform(.82, 1.))
        p = c + q * g.uniform(-.35, .35) * f; kind = (i + seed) % 3
        if kind == 0 and lod == 0: C.rosette(m, o + f * .62, *p, f * .66, 5)
        elif kind == 1 or lod: v = unit(d * k + q * g.uniform(-.8, .8)); C.leaf(m, [(o + f * .55, *p), (o + f * 1.0, *(p + v * f * .5)), (o + f * .75, *(p + v * f * 1.05))], (1, 0, 0), f * .8, 1, tip=False)
        if lod == 0 and kind != 0:
            for _ in range(3): w = p + q * g.uniform(-.6, .6) * f + d * g.uniform(-.35, .35) * f; C.knob(m, (o + f * g.uniform(.62, .85), *w), f * g.uniform(.20, .29), 5, 3)
    return m
def hang(y0, z0, y1, z1, sag, n=5): return [(y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, n)]
def knot(m, y, z, r, o=.02):
    """Where two garlands hang from one nail."""
    C.knob(m, (o + r * .55, y, z), (r * .75, r * .62, r * .70), 8, 5); return C.knob(m, (o + r * .9, y, z + r * .2), (r * .45, r * .42, r * .45), 7, 4)


# --- Teatro Politeama ---
def garland(lod=0, drop=0.):
    """One of the six garlands under the name panel: nails .90 m apart at z 0, the outer one lower by drop."""
    m = Piece(**_k(PALE)); swag(m, hang(-.45, 0, .45, -drop, .40), .20, lod, 4, (.20, .20)); return knot(m, .45, -drop, .13) if lod < 2 else m
def tail(lod=0):
    """Long end that falls beside the great arch and along its shoulder, from (0, 0) down to the left, 2.5 m."""
    m = Piece(**_k(PALE)); swag(m, [(0, 0), (-.14, -.70), (-.40, -1.28), (-.80, -1.70), (-1.18, -2.08), (-1.42, -2.50)], .24, lod, 7, (.13, 0), (.6, .30)); return knot(m, 0, 0, .14) if lod < 2 else m
def shell(lod=0):
    """Flat fluted bowl over the crown of the arch between two scrolls, pearls in the flutes; 1.45 m wide, from z -.12 to .56, .22 m out: from close below it must stay under the letters of the theatre (photos 333, 375)."""
    m = Piece(**_k(PALE)); ribs = 7; n = (ribs * 4 if lod == 0 else ribs * 2 if lod == 1 else 6) + 1; t = np.linspace(-1, 1, n); w = np.abs(np.cos(np.linspace(0, ribs * PI, n) + PI / 2)) if lod < 2 else np.ones(n); rows, tone = [], []
    for z, half, out in ((-.12, .20, .08), (-.07, .27, .14), (.12, .32, .15), (.32, .42, .16), (.43, .50, .18), (.48, .49, .16), (.46, .42, .08)): rows.append([(.01 + (out + .03 * k) * math.sqrt(max(0, 1 - .98 * q * q)), half * q, z + .04 * k * (z > .4)) for q, k in zip(t, w)]); tone.append(.4 + .6 * w if z < .45 else .5 + .2 * w)
    C.grid(m, rows, (1, 0, .02), np.array(tone)); m.add([(0, y, z) for y, z in ((-.42, .46), (.42, .46), (.38, .56), (-.38, .56))], [[0, 1, 2, 3]], .45)
    if lod == 0:
        for i in range(ribs): q = -1 + (2 * i + 1) / ribs; [C.knob(m, (.01 + o * math.sqrt(1 - .98 * q * q), h * q, z), .028, 5, 4) for z, h, o in ((.06, .305, .165), (.19, .355, .17), (.31, .415, .175))]
    for s in (-1, 1):
        m.join(C.volute(.20, hand=-s, back=.12, lod=lod, arm=.09, **_k(PALE)), (.13, s * .54, .33)); m.join(C.volute(.11, 1.8, hand=s, back=.10, arm=.05, lod=lod, **_k(PALE)), (.11, s * .35, -.02))
        if lod < 2: C.leaf(m, [(.07, s * .48, .22), (.18, s * .56, .06), (.09, s * .48, -.12)], (1, s * .3, 0), .28, lod, 3, tip=False); C.leaf(m, [(.08, s * .60, .46), (.15, s * .72, .53), (.07, s * .80, .43)], (1, 0, .2), .18, 1, tip=False)
    return m
def crest(lod=0):
    """Round the little window of a side bay: two great scrolls on leaves, fluted shell above, garlands to both sides; 4.1 m wide, foot at z 0 (the hood), 2.5 m high. The opening is .60 x 1.60 m from z .30."""
    m = Piece(**_k(PALE))
    for s in (-1, 1):
        m.join(_six([(s * .42, 1.52), (s * .56, 1.70), (s * .82, 1.62), (s * 1.08, 1.32), (s * 1.12, 1.0)], s * .62, .96, .42, -s, 0 if lod < 2 else 2), (.02, 0, 0))
        m.join(C.volute(.14, 1.9, hand=s, back=.24, lod=2 if lod == 2 else 0, **_k(PALE)), (.24, s * .46, 1.50))
        if lod == 2: C.grid(m, [[(0, s * .34, .02), (0, s * 1.24, .02)], [(.26, s * .40, .28), (.26, s * 1.16, .30)], [(0, s * .44, .52), (0, s * 1.1, .55)]], (1, 0, 0), np.array([[.6], [1], [.6]]))
        else:
            for k, (a, b, c, wd) in enumerate((((.45, .10), (.72, .22), (1.02, .12), .30), ((.62, .16), (.94, .34), (1.22, .36), .30), ((.92, .30), (1.18, .56), (1.20, .84), .26), ((.70, .06), (.52, .24), (.38, .20), .26), ((.86, 1.62), (.70, 1.36), (.52, 1.28), .22))): C.leaf(m, [(.05, s * a[0], a[1]), (.30 - .03 * k, s * b[0], b[1]), (.10, s * c[0], c[1])], (1, 0, 0), wd, lod, 3, tip=False)
            C.rosette(m, .20, s * .44, .30, .16, 6); C.rosette(m, .16, s * 1.10, .22, .12, 5)
        swag(m, hang(s * .22, 2.18, s * 1.12, 2.32, .30), .17, lod, 11, (.12, .22)); swag(m, hang(s * 1.12, 2.32, s * 2.00, 2.22, .34), .20, lod, 12, (.24, .12)); swag(m, [(s * 1.12, 2.30), (s * 1.24, 1.85), (s * 1.38, 1.35), (s * 1.44, .98)], .17, lod, 13, (.22, 0), (.6, .1))
        if lod < 2: knot(m, s * 1.12, 2.34, .13); knot(m, s * 2.0, 2.24, .11)
    top = C.shell(.42, 5, lod, **_k(PALE)); m.join(top, (.12, 0, 1.96)); m.join(C.keystone(.34, .42, .30, .26, lod=lod, **_k(PALE)), (0, 0, 1.68)); return m
def _six(pts, y, z, R, hand, lod):
    """Band along pts that runs under a scroll of radius R at (y, z) and curls up into it."""
    q = C.scroll([(a, -b) for a, b in pts] + [(y, -z)], R, .20, .24, hand, lod, **_k(PALE)); q.v = [(o, a, -b) for o, a, b in q.v]; q.f = [f[::-1] for f in q.f]; return q
def panel_end(lod=0):
    """Curled left end of the name panel: a rolled rim, open to the panel, leaves on its back, a blossom on top; 1.05 m wide, 1.75 m high, foot at z 0. Right end: mirror()."""
    m = Piece(**_k(PALE)); L = C.curve([(.46, .10), (.16, .04), (-.16, .22), (-.32, .58), (-.34, .96), (-.20, 1.34), (.08, 1.52), (.40, 1.46)], (5, 3, 1)[lod])[::-1]; C.sweep(m, L, [(-.20, .10, .5), (-.18, .18, .8), (-.08, .20, .6), (-.04, .32), (.06, .38), (.14, .30), (.17, .16, .6), (.17, 0, .45)] if lod < 2 else [(-.2, .1, .5), (0, .34), (.17, 0, .5)])
    m.add([(.12, y, z) for y, z in L], [list(range(len(L)))], .85)          # the panel runs on behind the rim
    m.join(C.volute(.17, 1.9, hand=1, back=.3, arm=.08, lod=lod, **_k(PALE)), (.28, .42, 1.36)); m.join(C.volute(.15, 1.9, hand=-1, back=.26, arm=.08, lod=lod, **_k(PALE)), (.24, .44, .20))
    if lod < 2:
        for a, b, c, w in (((-.02, .08), (-.36, .26), (-.56, .12), .40), ((-.22, .30), (-.52, .54), (-.58, .90), .44), ((-.26, .76), (-.54, 1.02), (-.48, 1.36), .42), ((-.18, 1.20), (-.34, 1.50), (-.14, 1.72), .40), ((.10, .10), (-.02, -.10), (-.22, -.16), .24)): C.leaf(m, [(.14, *a), (.34, *b), (.12, *c)], (1, 0, 0), w, lod, 3, tip=False)
        for y, z, r in ((.02, 1.62, .15), (-.24, 1.56, .10), (.24, 1.60, .10)): C.rosette(m, .22, y, z, r, 6)
    return m
def arch_knot(lod=0):
    """Small cartouche on the white tracery of the great window: .86 m wide, .78 m high, foot at z 0."""
    m = Piece(**_k(PALE)); m.join(C.cartouche(.52, .62, min(2, lod + 1), **_k(PALE)), (.03, 0, .32))
    if lod < 2:
        for s in (-1, 1): [C.leaf(m, [(.05, s * .14, a), (.15, s * .30, b), (.05, s * c, d)], (1, 0, 0), .20, 1, tip=False) for a, b, c, d in ((.12, .10, .44, -.02), (.30, .32, .40, .26))]
        C.rosette(m, .12, 0, .64, .11, 6); [C.rosette(m, .09, s * .14, .60, .08, 5) for s in (-1, 1)]
    return m
def spring(lod=0):
    """Scroll with a hanging end where the great arch begins: .7 m wide, middle of the scroll at (0, 0), 1.0 m down. For the left side: its band comes from the opening (photo 333); right side: mirror()."""
    m = Piece(**_k(PALE)); m.join(C.volute(.28, hand=-1, back=.18, lod=lod, arm=.12, **_k(PALE)), (.18, 0, 0)); swag(m, [(.05, -.20), (.03, -.5), (0, -.95)], .13, lod, 5, (.2, 0), (.7, .1)); return m
def door_garland(lod=0):
    """Over a side door: two garlands between three nails 1.0 m apart, a hanging end at each; 2.5 m wide, nails at z 0, .75 m down."""
    m = Piece(**_k(PALE))
    for s in (-1, 1): swag(m, hang(0, 0, s * .98, -.02, .40), .155, lod, 21, (.22, .22)); swag(m, [(s * .98, 0), (s * 1.08, -.28), (s * 1.24, -.70)], .135, lod, 22, (.32, 0), (.65, .1))
    swag(m, [(0, 0), (0, -.35), (.02, -.68)], .135, lod, 23, (.36, 0), (.65, .1)); [knot(m, y, 0, .10) for y in ((-.98, 0, .98) if lod < 2 else ())]; return m
POLITEAMA = [('garland', s * y, 16.62 - d, s < 0) for s in (-1, 1) for y, d in ((1.20, 0), (2.10, 0))] + [('garland_low', s * 3.0, 16.62, s < 0) for s in (-1, 1)] + [('tail', s * 3.45, 16.44, s > 0) for s in (-1, 1)] + [('panel_end', s * 4.0, 16.35, s > 0) for s in (-1, 1)] + [('shell', 0, 15.80, False)]          # y from the middle of the great arch (C = 24.0), z in metres of street.py


# --- Ateneu ---
def branch(lod=0):
    """Oak branch that fills the right half of the broken gable, from the shield (0, 0) outwards: 1.55 m wide, 1.15 m high. Left half: mirror()."""
    m = Piece(**_k(OAK)); g = np.random.default_rng(3)
    if lod == 2: return C.grid(m, [[(0, 0, .02), (0, 1.5, .02)], [(.22, .05, .45), (.20, 1.0, .30)], [(0, .05, 1.1), (0, .6, 1.0)]], (1, 0, 0), np.array([[.4], [.8], [.5]]))
    for pts in ([(0, .10), (.5, .14), (1.0, .16), (1.50, .10)], [(0, .18), (.42, .38), (.82, .50), (1.08, .46)], [(0, .30), (.24, .62), (.46, .88), (.50, 1.08)]):
        L = C.curve(pts, 4); C.sweep(m, L, [(-.03, 0, .4), (-.025, .10), (.025, .10), (.03, 0, .4)]); D = unit(np.gradient(L, axis=0))
        for i in range(1, len(L)):
            for j in (-1, 1) if lod == 0 else (1 if i % 2 else -1,): v = unit(D[i] + np.array([-D[i][1], D[i][0]]) * j * g.uniform(.7, 1.3)); l = g.uniform(.20, .27); o = g.uniform(.08, .15); C.leaf(m, [(o, *L[i]), (o + .09, *(L[i] + v * l * .5)), (o + g.uniform(-.04, .05), *(L[i] + v * l))], (1, 0, 0), .15, 0 if lod == 0 and i % 2 else 1, 2, tip=False, tone=g.uniform(.8, 1))
            if lod == 0 and i % 3 == 0: C.knob(m, (.17, *(L[i] + g.uniform(-.05, .05, 2))), (.035, .03, .045), 6, 4)
    return m


# --- Associacao Comercial ---
def pier_capital(lod=0):
    """Two leaf capitals with great scrolls and an oval medallion between them, for a pilaster with a column on either side; 1.36 m wide, foot at z 0 (.02 in front of the wall), .72 m high. The medallion is blank: its head comes from parts/statues."""
    m = Piece(**_k(LIOZ)); c = C.capital('composite', .185, .56, lod=max(lod, 1) if lod else 0, half=True, **_k(LIOZ)); [m.join(c, (.22, s * .42, 0)) for s in (-1, 1)]; C.block(m, 0, .50, -.74, .74, .56, .72)
    [m.add([(.22 + .235 * math.cos(q), s * .42 + .235 * math.sin(q), .002) for q in np.arange(12) * TAU / 12], [list(range(12))[::-1]], .5) for s in (-1, 1)]
    n = (24, 14, 8)[lod]; a = np.arange(n + 1) * TAU / n; O = lambda k: np.c_[.19 * k * np.cos(a), .29 * k * np.sin(a) + .36]; C.grid(m, [np.c_[np.full(n + 1, o), O(k)] for k, o in ((1.12, 0), (1.12, .36), (1.02, .42), (.90, .42), (.84, .36), (.45, .40), (.01, .41))], (1, 0, .001), np.array([.45, .8, 1, 1, .5, .9, 1])[:, None])
    if lod < 2: C.block(m, 0, .32, -.16, .16, 0, .10); [C.leaf(m, [(.36, s * .02, .66), (.46, s * .10, .74), (.38, s * .20, .64)], (1, 0, .2), .13, 1, tip=False) for s in (-1, 1)]; C.rosette(m, .40, 0, .68, .08, 5)
    return m
def pearl_frieze(w=1.5, h=.50, lod=0):
    """Low panel between the little windows: a wavy stalk with a round fruit in every bend; middle at (0, 0)."""
    m = Piece(**_k(LIOZ)); C.block(m, 0, .02, -w / 2, w / 2, -h / 2, h / 2); n = max(3, round(w / .36)); y = np.linspace(-w / 2 + .06, w / 2 - .06, n * (8, 4, 2)[lod] + 1); z = h * .22 * np.cos((y + w / 2) / w * n * PI)
    if lod == 2: return m
    C.sweep(m, list(zip(y, z)), [(-.018, .02, .5), (-.012, .05), (.012, .05), (.018, .02, .5)])
    for i in range(n): c = -w / 2 + (i + .5) * w / n; k = 1 if i % 2 else -1; C.knob(m, (.03, c, k * h * .10), (.06, .085, .085), 10 if lod == 0 else 6, 5 if lod == 0 else 4); [C.leaf(m, [(.03, c + q * .10, -k * h * .16), (.06, c + q * .06, -k * h * .30), (.03, c - q * .02, -k * h * .40)], (1, 0, 0), .07, 1, tip=False) for q in (-1, 1)]
    return m
def shell_band(w=.90, lod=0):
    """Band beside the outer capitals: open shells between round leaves over a string of pearls; with a plain course on top; from y 0 to w, foot at z 0, .69 m high, to where the arch mouldings begin."""
    m = Piece(**_k(LIOZ)); (C.ledge if lod == 2 else C.capped)(m, [(0, 0), (0, w)], [(0, 0), (.06, 0), (.10, .04), (.10, .08, .6), (.05, .09, .4), (.07, .42, .5), (.20, .46), (.20, .52), (.30, .54), (.30, .69), (0, .69)]); n = max(2, round(w / .30))
    if lod == 2: return m
    for i in range(n): y = (i + .5) * w / n; m.join(C.shell(.13, 5, 1, **_k(LIOZ)), (.06, y, .16)); C.leaf(m, [(.07, y, .27), (.13, y, .35), (.21, y, .43)], (1, 0, -.4), .24, 1, tip=False); C.knob(m, (.11, i * w / n + .02, .36), .045, 6, 4)
    if lod == 0: k = round(w / .065); [C.knob(m, (.10, (i + .5) * w / k, .07), .026, 6, 4) for i in range(k)]
    return m
def end_pier(lod=0):
    """Head of a pier at the end of the front: shell band on the outer .45 m, a leaf capital on the round shaft at y .67, the plain course over both; .90 m wide, foot at z 0 = 8.36. Other end: mirror()."""
    m = Piece(**_k(LIOZ)); m.join(shell_band(.45, lod)); m.join(C.capital('composite', .185, .56, lod=lod, half=True, **_k(LIOZ)), (.24, .67, 0)); m.add([(.24 + .235 * math.cos(q), .67 + .235 * math.sin(q), .002) for q in np.arange(12) * TAU / 12], [list(range(12))[::-1]], .5); return C.block(m, 0, .50, .44, .92, .56, .69)
PIECES = dict(end_pier=end_pier, garland=garland, garland_low=lambda lod=0: garland(lod, .18), tail=tail, shell=shell, crest=crest, panel_end=panel_end, arch_knot=arch_knot, spring=spring, door_garland=door_garland, branch=branch, pier_capital=pier_capital, pearl_frieze=lambda lod=0: pearl_frieze(lod=lod), shell_band=lambda lod=0: shell_band(lod=lod))
def politeama(lod=0):
    """The middle of the Politeama put together, for looking at: y from C, z as in street.py."""
    m = Piece(**_k(PALE)); C.block(m, 0, .16, -3.8, 3.8, 16.45, 17.95)
    for n, y, z, flip in POLITEAMA: p = PIECES[n](lod); m.join(p.mirror() if flip else p, (.14 if n[:7] == 'garland' or n == 'shell' else .06, y, z))
    return m
MOST = dict(end_pier=(5660, 1530, 80), garland=(1130, 360, 90), garland_low=(1130, 400, 100), tail=(2040, 600, 110), shell=(2660, 650, 230), crest=(10750, 5070, 820), panel_end=(2140, 960, 120), arch_knot=(1110, 420, 60), spring=(1390, 360, 110), door_garland=(5010, 1530, 370), branch=(3870, 700, 10), pier_capital=(10480, 2630, 210), pearl_frieze=(660, 370, 20), shell_band=(1070, 540, 20))          # triangles allowed near, middle, far: look.py --check
