# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone of Igreja de Sao Paulo from the kit: hoods, frames, portal, beams, gable, clock storey, belfry, lantern and dome (photos 626 near, 662 whole). Remarks R21, R22, P-f and Sa in docs/polish/alecrim.md.
Same frame as parts/alecrim/church.py: o out of the side walls, y to the right from the left end of the front, z of the church; the middle part of the front stands OC further out.
    sys.path.insert(0, '<root>/parts/carved'); import sao_paulo as S
    m.join(S.front(lod))                              # everything on the front with its gable
    [m.join(S.tower(lod, t), (-2.72, y, 0)) for y, t in S.TOWERS]          # zero point: middle of the tower
Holes of the wall are those of church.py, but the middle window is two holes: HOLE['middle'] and HOLE['arch'], with the white stone bar between them. The relief in the oval and the two saints stay as they are (statues).
    uv run -q --with numpy --with pillow python parts/carved/sao_paulo.py       -> cache/look/sao_paulo-*.png and triangles"""
import math
import numpy as np
import carved as C
STONE = dict(mat='plaster', tint=(.70, .65, .575)); M, OC, Y0, Y1, P0, P1 = 14.0, .48, 3.75, 24.22, 7.79, 20.25; G0, BEAM = -7.2, 7.35
Y, Z = lambda px: M + (px - 643) / 44.5, lambda py: -6.75 + (1425 - py) / 44.5          # points of photo 662
at = lambda L, y, z: [(a + y, b + z) for a, b in L]
W0, W1 = Z(1013), Z(885); HOLE = dict(middle=at(C.rect(1.62, W1 - W0), M, W0), arch=at(C.arched(1.0, .08, .48, 14), M, W1 + .24))
TOWERS = ((Y(298), (4, 52)), (Y(982), None))          # only the left clock still has its hands
WINDOWS, NICHES, DOORS = (Y(480), Y(805)), (Y(481), Y(803)), (Y(481), Y(805))
arc = lambda y, z, r, a, b, n: [(y + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(a, b, n + 1)]


def _field(m, half, z0, z1, o, lod):
    """Wall under a hood: light below, deep shade above."""
    C.grid(m, [[(o, -half, z), (o, half, z)] for z in (z0, z0 + (z1 - z0) * .45, z1)], (1, 0, 0), np.array([[1.], [.80], [.45]]), False)
    if lod < 2: [C.grid(m, [[(0, s * half, z), (o, s * half, z)] for z in (z0, z1)], (0, s, 0), .7, False) for s in (1, -1)]
def _arch_field(m, half, z0, z1, w, spring, rise, o):
    """The same wall with a round opening w wide in it."""
    y = np.r_[-half, -w / 2, np.linspace(-w / 2, w / 2, 11), w / 2, half]; low = np.where(np.abs(y) > w / 2 - 1e-9, z0, 0); i = slice(2, 13); low[i] = spring + rise * np.sqrt(np.clip(1 - (2 * y[i] / w) ** 2, 0, 1)); g = lambda z: 1 - .55 * ((z - z0) / (z1 - z0)) ** 1.3
    C.grid(m, [[(o, a, b) for a, b in zip(y, low)], [(o, a, z1) for a in y]], (1, 0, 0), np.array([g(low), np.full(len(y), .45)]), False); C.block(m, 0, o, -w / 2, w / 2, z0, spring - .08)
def _peak(m, z, o, r, lod):
    """Small shell with a drop, under the point of a hood."""
    if lod < 2: m.join(C.shell(r, 5, lod, **STONE), (o, 0, z)); C.knob(m, (o + r * .3, 0, z - r * .35), (r * .3, r * .32, r * .42), 8 if lod == 0 else 5, 5 if lod == 0 else 4)
def window(kind='ogee', lod=0):
    """Tall window with its hood. ogee: the two outer ones; straight: the middle one with the small round arch. Zero point: middle of the opening's foot, back in the wall."""
    m = C.Piece(**STONE); K = dict(lod=lod, **STONE); h = W1 - W0; f = lod < 2; mid = kind == 'straight'; top = h + .83
    m.join(C.frame(C.rect(1.62, h), .17, .11, **K)); [C.block(m, 0, .05, *sorted((s * .98, s * 1.10)), 0, h + .17) for s in (1, -1)]; (_arch_field(m, 1.10, h + .17, top, 1.0, h + .32, .48, .05) if mid else _field(m, 1.10, h + .17, top, .05, lod))
    m.join(C.gable(kind, 2.45 if mid else 2.34, .74, .46, .20, .05, **K), (0, 0, top)); m.join(C.shelf(2.24, .24, .15, lod, .98, .20, .18, **STONE))
    if mid:
        z = h + .32; n = (12, 7, 3)[lod]; m.join(C.frame(C.arched(1.0, .08, .48, (14, 8, 6)[lod]), .11, .13, **K), (0, 0, h + .24)); L = [(.98, z + .05), (.78, z + .05), *arc(0, z, .68, .10, math.pi - .10, n), (-.78, z + .05), (-.98, z + .05)]; C.sweep(m, L, C.sec('hood' if f else 'fillet', .14, .24)); m.join(C.keystone(.34, .30, .18, .24, .05, **K), (0, 0, z + .66)); _peak(m, z + 1.0, .10, .13, lod)
        for s in (1, -1):
            if f: m.join(C.scroll([(s * 1.02, h - .62), (s * 1.07, h - .30), (s * 1.24, h + .06), (s * 1.14, h + .26)], .14, .09, .12, hand=-s, lod=lod, **STONE))
    else:
        _peak(m, top + .32, .06, .15, lod)
        if f:
            m.join(C.gable('ogee', 1.14, .30, .20, .10, None, **K), (0, 0, h + .36))          # the small hood under the big one, on two blocks
            for s in (1, -1): C.block(m, .05, .17, *sorted((s * .42, s * .64)), h + .20, h + .37, .8); C.sweep(m, C.curve([(s * 1.08, top - .02), (s * .93, top - .12), (s * .88, h + .46), (s * 1.02, h + .24)][::s], 4 if lod == 0 else 2), [(-.025, .04, .5), (-.02, .09), (.02, .09), (.025, .04, .5)])
    return m
def niche(lod=0):
    """Frame of a saint's niche with its small hood, shelf and scrolls. Zero point: middle of the opening's foot; 1.12 wide, 2.42 high."""
    m = C.Piece(**STONE); K = dict(lod=lod, **STONE); h = Z(1085) - Z(1168); m.join(C.frame(C.arched(1.12, h, .56, (14, 8, 6)[lod]), .13, .10, **K)); m.join(C.gable('ogee', 1.42, .44, .30, .13, None, **K), (0, 0, h + .66)); m.join(C.shelf(1.95, .28, .20, lod, **STONE)); C.block(m, 0, .06, -.86, .86, -.62, -.20, .9)
    if lod < 2:
        C.grid(m, [[(.03, y, h + .56 * math.sqrt(max(0, 1 - (y / .69) ** 2)) + .10), (.03, y, h + .72 + .44 * (1 - abs(y) / .69) ** 1.6)] for y in np.linspace(-.68, .68, 9)], (1, 0, 0), (.8, .5), False); _peak(m, h + .82, .05, .12, lod)
        for s in (1, -1): m.join(C.volute(.10, 1.8, hand=-s, back=.10, lod=lod, arm=.05, **STONE), (.10, s * .66, h + .55)); m.join(C.volute(.09, 1.7, hand=s, back=.08, lod=1, **STONE), (.08, s * .74, h + .10))
    return m
def side_door(lod=0):
    """Frame of a side door with the low swinging hood. Zero point: middle of the threshold; 1.72 wide, 3.64 high."""
    m = C.Piece(**STONE); K = dict(lod=lod, **STONE); h = Z(1258) - Z(1420); m.join(C.frame(C.rect(1.72, h), .19, .11, **K)); [C.block(m, 0, .05, *sorted((s * 1.05, s * 1.14)), 0, h + .19) for s in (1, -1)]; _field(m, 1.14, h + .19, h + .81, .05, lod); m.join(C.gable('bow', 2.36, .50, .44, .20, .05, **K), (0, 0, h + .81))
    if lod < 2:
        L = [(.62, h + .30), (.60, h + .42), (.44, h + .50), (.26, h + .74), (0, h + .80)]; L = C.curve(L, 3 if lod == 0 else 1).tolist(); L += [(-y, z) for y, z in L[-2::-1]]; C.sweep(m, L, [(-.05, .04, .5), (-.05, .15), (.04, .17), (.07, .13), (.07, .04, .5)]); C.grid(m, [[(.11, y, h + .28), (.11, y, z - .04)] for y, z in L], (1, 0, 0), .95, False); _peak(m, h + .92, .06, .14, lod)
        for s in (1, -1): m.join(C.volute(.09, 1.7, hand=-s, back=.10, lod=1, **STONE), (.09, s * 1.04, h + .30))
    return m
def leaves(w=2.7, h=3.9, lod=0, tint=(.27, .135, .05)):
    """Carved double door: sunk fields with leaves at head and foot and a boss in the middle. Zero point: middle of the threshold, back of the wood; .06 thick."""
    m = C.Piece('paint', tint); C.block(m, 0, .06, -w / 2, w / 2, 0, h, .8)
    if lod == 2: return m
    C.block(m, .06, .10, -.05, .05, 0, h); b = w / 4; e = w / 2 - .24
    for s in (1, -1):
        for z0, z1 in ((.36, h - .16),):
            C.sweep(m, at([(y, z + z0) for y, z in C.rect(e, z1 - z0)], s * b, 0), [(-.07, .06, .5), (-.05, .095), (0, .11), (.05, .095), (.06, .06, .5)], True); C.block(m, .06, .078, s * b - e / 2 + .16, s * b + e / 2 - .16, z0 + .20, z1 - .20, 1.15)
            if lod == 0:
                zc = (z0 + z1) / 2; C.knob(m, (.085, s * b, zc), (.05, .10, .13), 10, 6, 1.2)
                for z, d, k in ((z0 + .30, 1, 1.), (z1 - .30, -1, 1.), (zc + .14, 1, .75), (zc - .14, -1, .75)): [C.leaf(m, [(.08, s * b, z), (.12, s * b + g * .16 * k, z + d * .13 * k), (.085, s * b + g * .26 * k, z + d * (.20 - .10 * abs(g)) * k)], (1, 0, 0), .15 * k, 1, tip=False, tone=1.2) for g in (-1, 0, 1)]
    return m
def portal(lod=0):
    """Two columns, entablature that steps forward over them, broken round gable, attic with the oval frame under its own hood. Zero point: (o 0 = front of the middle part, middle of the door, z of the church)."""
    m = C.Piece(**STONE); K = dict(lod=lod, **STONE); f = lod < 2; T, E = -1.20, -.34; main = Z(1195) - Z(1420)
    m.join(C.frame(C.rect(2.7, main), .26, .13, **K), (0, 0, Z(1420))); col = C.column('composite', .25, T + 6.0, lod=lod, **STONE)
    for s in (1, -1):
        y = s * 2.02; C.block(m, 0, .86, y - .44, y + .44, G0, -6.0); f and C.ledge(m, [(0, y - .44), (.86, y - .44), (.86, y + .44), (0, y + .44)], [(0, -6.14, .7), (.03, -6.10), (.03, -6.02), (0, -6.0)]); m.join(col, (.44, y, -6.0)); C.block(m, 0, .10, y - .36, y + .36, -6.0, T, .75); C.block(m, 0, .85, y - .42, y + .42, T, T + .02, .45)
    a, b, c, d = 2.44, 1.60, .86, .20; plan = [(0, -a), (c, -a), (c, -b), (d, -b), (d, b), (c, b), (c, a), (0, a)]; low = [(0, T, .6), (0, T + .13, .95), (.025, T + .135), (.025, T + .25), (.05, T + .26), (.05, T + .30), (.08, T + .33), (.08, T + .37), (0, T + .39, .6)] if f else [(0, T, .7), (.06, T + .37)]
    C.ledge(m, plan, [*low, (0, E - .26, .5), *C.cornice(.26, .26, E - .26, lod)[1:-1], (-.86, E + .02, .9)] if lod < 2 else [*low, (0, E - .2, .5), (.24, E - .1), (.24, E), (-.2, E + .02)])
    C.block(m, 0, d, -b, b, E - .1, E, .9); [C.block(m, 0, c + .1, *sorted((s * (b - .1), s * (a + .1))), E - .06, E + .005) for s in (1, -1)]
    for s in (1, -1):          # halves of the broken gable, cut off towards the middle, dark underneath
        L = C.curve([(2.62, E), (2.50, .06), (2.14, .58), (1.60, .96)], (5, 3, 1)[lod]); L = [(s * y, z) for y, z in L][::s]; C.sweep(m, L, [(-.16, .06, .35), (-.16, .62, .45), (-.10, .70, .55), (0, .74, .5), (.02, .98, .5), (.05, 1.0), (.14, 1.0), (.18, 1.06), (.24, 1.10), (.27, 1.10), (.27, 0, .9)] if f else [(-.16, .06, .35), (-.10, .95, .5), (.26, 1.08), (.26, 0)])
        C.grid(m, [[(.10, y, E), (.10, y, z - .10)] for y, z in L], (1, 0, 0), (.85, .42), False)
    S = [(E, 1.52), (.20, 1.50), (.42, 1.44), (.62, 1.30), (.82, 1.16), (1.10, 1.09), (1.46, 1.08)] if f else [(E, 1.52), (.42, 1.44), (.82, 1.16), (1.46, 1.08)]; g = np.interp([z for z, w in S], [E, 1.0, 1.46], [1, .95, .55])
    C.grid(m, [[(.24, -w, z), (.24, w, z)] for z, w in S], (1, 0, 0), g[:, None], False); [C.grid(m, [[(0, s * w, z), (.24, s * w, z)] for z, w in S], (0, s, .4), .65, False) for s in (1, -1)]
    m.join(C.gable('ogee', 2.66, .62, .66, .22, .24, **K), (0, 0, 1.46)); n = (32, 16, 8)[lod]; C.sweep(m, [(.60 * math.cos(t), .73 + .74 * math.sin(t)) for t in np.arange(n) * math.tau / n], [(0, .24, .5), (0, .30), (.06, .36), (.12, .32), (.14, .24, .5)] if f else [(0, .24, .5), (.02, .34), (.14, .24)], True)
    if f:
        m.join(C.keystone(.30, .30, .20, .20, .24, **K), (0, 0, 1.40)); _peak(m, 1.72, .26, .19, lod)
        for s in (1, -1): C.sweep(m, [(s * w - s * .10, z) for z, w in S[1:]][::s], [(-.03, .24, .5), (-.02, .28), (.02, .28), (.03, .24, .5)]); C.sweep(m, [(s * 1.42, .16), (s * .78, .16), (s * .70, .06), (s * .40, -.12), (s * .34, -.26)][::-s], [(-.02, .24, .5), (-.02, .27), (.02, .27), (.02, .24, .5)])
    return m
def pillar_cap(w=1.2, d=.13, lod=0):
    """Mouldings at the head of the broad flat pillars, .75 high. Zero point: middle of the top edge, back in the wall."""
    p = [(0, -.75, .8), (.05, -.70, .6), (.05, -.62), (.006, -.58, .55), (.006, -.40, .7), (.05, -.34, .55), (.09, -.30, .6), (.09, -.18), (.14, -.10, .7), (.17, -.05), (.17, 0)]; return C.ledge(C.Piece(**STONE), [(0, -w / 2), (d, -w / 2), (d, w / 2), (0, w / 2)], p if lod < 2 else [p[i] for i in (0, 4, 8, 10)])
def beams(lod=0):
    """The two long mouldings round the front, both with deep shade below their edge, along the plan of the church."""
    m = C.Piece(**STONE); plan = [(-6.2, Y0), (0, Y0), (0, P0), (OC, P0), (OC, P1), (0, P1), (0, Y1), (-6.2, Y1)]; q = BEAM
    C.ledge(m, plan, [(0, q - .02, .55), (.06, q, .6), (.06, q + .10), (.10, q + .13, .7), (.10, q + .20), (.16, q + .23, .7), (.16, q + .30), (0, q + .36)] if lod < 2 else [(0, q, .6), (.16, q + .28), (0, q + .36)])
    return C.ledge(m, plan, [(.006, 8.52, .75), *C.cornice(.62, .86, 8.64, lod)[:-1], (-.6, 9.62)] if lod < 2 else [(0, 8.6, .55), (.45, 9.05, .55), (.62, 9.5), (-.6, 9.62)])
def gable(lod=0):
    """Mouldings of the big gable, its oval, side fields, scrolls on the slopes and the two tall flame vases."""
    m = C.Piece(**STONE); a, b, z0, za = Y(362), Y(924), 9.55, 13.75; f = lod < 2; C.sweep(m, [(b, z0), (M, za), (a, z0)], [(r, OC + o, *c) for r, o, *c in (C.sec('hood', .46, .60) if f else [(0, 0, .5), (.1, .52, .6), (.46, .60)])] + [(.46, -1.6, .9)])
    n = (36, 20, 10)[lod]; C.sweep(m, [(M + 1.30 * math.cos(t), Z(637) + .90 * math.sin(t)) for t in np.arange(n) * math.tau / n], [(0, OC - .06, .5), (0, OC + .02), (.08, OC + .07), (.17, OC + .03), (.20, OC - .06, .5)] if f else [(0, OC - .05, .6), (.02, OC + .05), (.18, OC - .05)], True)
    for s in (1, -1):
        if f: C.sweep(m, [(M + s * y, z) for y, z in ((1.75, z0 + .42), (3.75, z0 + .42), (1.75, z0 + 1.80))][::s], [(0, OC - .06, .5), (0, OC - .01), (.05, OC - .01), (.06, OC - .06, .5)], True); m.join(C.scroll([(s * 2.45, za - .98), (s * 2.0, za - .62), (s * 1.66, za - .12), (s * 1.12, za + .22)], .42, .22, .34, hand=-s, lod=lod, **STONE), (-.10, M, 0)); m.join(C.bud(.42, .10, 8, False, lod, **STONE), (.06, M + s * 1.62, za + .52))
        m.join(C.torch(2.9, lod or 1, **STONE), (-.15, M + s * 5.42, 9.95), 45)
    return m
def front(lod=0, doors=False):
    """Everything carved on the front at its place."""
    m = beams(lod); j = lambda p, y, z, o=OC: m.join(p, (o, y, z)); [j(w, y, W0) for w in (window('ogee', lod),) for y in WINDOWS]; j(window('straight', lod), M, W0); n, d = niche(lod), side_door(lod); [j(n, y, Z(1168)) for y in NICHES]; [j(d, y, Z(1420)) for y in DOORS]; j(portal(lod), M, 0); c = pillar_cap(lod=lod)
    for y, o in ((Y0 + .65, 0), (Y1 - .65, 0), (P0 + .63, OC), (P1 - .63, OC)): j(c, y, BEAM, o)
    if doors: j(leaves(2.7, Z(1245) - Z(1420), lod), M, Z(1420), OC - .42); [j(leaves(1.72, Z(1258) - Z(1420), lod, (.17, .08, .035)), y, Z(1420), OC - .42) for y in DOORS]
    return m.join(gable(lod))
def _arched_ring(m, q, half, z, prof, line, lod):
    """Moulding round a square of half width q that bends up over something in the middle: line is the bend (y, z) on every given side; prof (up, out, tone)."""
    P = [(o, z + r, *c) for r, o, *c in prof]
    for a, L in enumerate(line):
        p = C.Piece(**STONE); C.ledge(p, [(q, half), (q, q), (half, q)], P)
        if L: C.sweep(p, L, [(r, q + o, *c) for r, o, *c in prof], ends=False)
        else: C.ledge(p, [(q, -half), (q, half)], P)
        m.join(p, turn=90 * a)
def _core(p):
    """For pictures and the test: the plain walls of the tower inside its stone."""
    C.block(p, -2.33, 2.33, -2.33, 2.33, 10.6, Z(588)); C.block(p, -2.23, 2.23, -2.23, 2.23, Z(588), Z(345) + .1); return p
def tower(lod=0, time=(4, 52), sides=(0, 90, 180, 270)):
    """Clock storey, belfry mouldings with their eight columns, lantern, dome and point of one tower. Zero point: middle of the tower, z of the church. The plain walls of the clock storey and belfry (half widths 2.33 and 2.23), bell and rooms stay as in church.py; the lantern is complete."""
    m = C.Piece(**STONE); K = dict(lod=lod, **STONE); f = lod < 2; h, b, z1, z2, zc = 2.33, 2.23, Z(588), Z(345), Z(612)
    r, R = .76, .93; prof = [(0, 0, .5), (.03, .06, .55), (.06, .12, .55), (.13, .14), (.17, .10), (.17, -.11)] if f else [(0, 0, .5), (.05, .13), (.17, .13), (.17, -.11)]; zl = zc + .45; a = math.asin(.45 / R); n = (14, 8, 4)[lod]
    m.join(C.clock(r, time, lod=lod, **STONE), (h, 0, zc)); _arched_ring(m, h, 1.2, zl, prof, [[(1.2, zl), *arc(0, zc, R, a, math.pi - a, n), (-1.2, zl)], None, None, None], lod)
    L = arc(0, zc, R + .06, a, math.pi - a, n); m.add([(h, y, z) for y, z in L], [list(range(len(L)))])          # stone behind the upper half of the dial
    F = C.Piece(**STONE); w, zs = 1.08, Z(440); F.join(C.frame(C.arched(w, zs - Z(543), .54, (14, 8, 6)[lod]), .18, .08, **K), (0, 0, Z(543)))
    for s in (1, -1): f and C.ledge(F, [(0, s * .72 - .19), (.12, s * .72 - .19), (.12, s * .72 + .19), (0, s * .72 + .19)], [(0, zs - .26, .6), (.02, zs - .22), (.02, zs - .14), (.05, zs - .10, .7), (.05, zs), (-.12, zs + .01)]); F.join(C.column('ionic', .205, z2 - .12 - z1 - .62, lod=1, **STONE) if f else C.turned(C.Piece(**STONE), [(.21, -.57), (.19, z2 - .74 - z1)], 6, cap=False), (-.02, s * (b - .30), z1 + .62)); f and C.block(F, -.3, .30, s * (b - .30) - .30, s * (b - .30) + .30, z1 + .05, z1 + .62)
    if f: F.join(C.shell(.13, 5, 1, **STONE), (.04, 0, zs + .54 + .42)); C.sweep(F, [(1.12, z1 + .7), (1.12, z2 - .55), (-1.12, z2 - .55), (-1.12, z1 + .7)], [(-.04, 0, .5), (-.02, .04), (.02, .04), (.04, 0, .5)])
    for t in sides: m.join(C.Piece(**STONE).join(F, (b, 0, 0)), turn=t)
    q = b; e = .30; k = q + .12; plan = [(k, -b - .10), (k, -b + .62), (q, -b + .62), (q, b - .62), (k, b - .62), (k, b + .10)]; C.ledge(m, sum(([(c * o - s * y, s * o + c * y) for o, y in (plan[1:-1] if f else [])] + [(c * k - s * k, s * k + c * k)] for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))), []), [(-.02, z2 - .16, .45), (0, z2 - .12, .6), (0, z2 + .02), *C.cornice(.32, .32, z2 + .04, lod)[1:-1], (-.12, z2 + .365)], True); m.add([(x * k, y * k, z2 + .36) for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))], [[0, 1, 2, 3]], .9)
    # lantern: swept foot, an oval on every side, cornice that bends over it
    zt, zk, zo, q1 = z2 + .34, 19.93, 19.50, 1.0; width = lambda z: q1 + .50 * np.clip((19.45 - z) / (19.45 - zt), 0, 1) ** 2.3; n = (28, 16, 8)[lod]; t = np.arange(n + 1) * math.tau / n + math.pi / n; O = np.c_[.50 * np.cos(t), zo + .62 * np.sin(t)]; S = C.Piece(**STONE); U = []
    for y, z in O:          # from the oval straight out to the edge of the side
        d = np.array([y, (z - zo)]); s = np.linspace(1, 5, 400); p = np.c_[d[0] * s, zo + d[1] * s]; ok = (np.abs(p[:, 0]) <= width(np.clip(p[:, 1], zt, 21))) & (p[:, 1] >= zt) & (p[:, 1] <= 20.36); U.append(p[ok][-1])
    U = np.array(U); corners = [(width(zt), zt), (-width(zt), zt), (width(20.36), 20.36), (-width(20.36), 20.36)]
    for c in corners: i = int(np.argmin(np.abs(U[:-1] - c).sum(1))); U[i] = c; i in (0,) and U.__setitem__(n, c)
    rows = np.linspace(0, 1, (7, 4, 2)[lod]); P = np.array([[(width(z), y, z) for y, z in O + (U - O) * v] for v in rows]); P[-1, :, 1] = np.where(np.abs(np.abs(P[-1, :, 1]) - P[-1, :, 0]) < .12, np.sign(P[-1, :, 1]) * P[-1, :, 0], P[-1, :, 1]); C.grid(S, P, (1, 0, .1), 1.)
    C.grid(S, [[(width(z), y, z) for y, z in O], [(.55, y, z) for y, z in O]], lambda c: (0, 0, zo) - c * (0, 1, 1), (np.array([[.85], [.45]]))); S.add([(.55, y, z) for y, z in O[:-1]], [list(range(n))], tint=(.40, .33, .22))
    if f: C.sweep(S, [(.50 * math.cos(a_), zo + .62 * math.sin(a_)) for a_ in np.arange(n) * math.tau / n], [(0, q1 - .02, .6), (0, q1 + .06), (.05, q1 + .08), (.09, q1 + .05), (.10, q1 - .02, .6)], True); S.join(C.keystone(.26, .22, .15, .16, .0, **K), (q1 + .08, 0, zo + .60))
    [m.join(S, turn=x) for x in sides]
    prof = [(0, 0, .5), (.08, .06, .55), (.10, .20, .5), (.13, .24, .55), (.24, .25), (.30, .30), (.33, .30), (.33, -.06), (.05, -.06, .5)] if f else [(0, 0, .5), (.12, .26), (.33, .30), (.33, -.06), (.05, -.06, .5)]; a = math.asin((zk - zo) / .78); L = [(.72, zk), *arc(0, zo, .78, a, math.pi - a, (10, 6, 2)[lod]), (-.72, zk)]; _arched_ring(m, q1, .72, zk, prof, [L] * 4, lod); m.add([(s * (q1 + .02), u * (q1 + .02), zk + .325) for s, u in ((1, -1), (1, 1), (-1, 1), (-1, -1))], [[0, 1, 2, 3]], .9)
    D = [(.98, 20.22, .6), (1.10, 20.42, .7), (1.19, 20.66, .95), (1.21, 20.88), (1.18, 21.08), (1.07, 21.30), (.87, 21.48), (.60, 21.61), (.38, 21.72), (.33, 21.86), (.31, 21.88), (.31, 22.14)] if f else [(.98, 20.22, .6), (1.20, 20.75), (1.02, 21.34), (.33, 21.8), (.31, 22.14)]; n = (32, 16, 8)[lod]; w = np.arange(n + 1) * math.tau / n + (math.pi / 8 if lod == 2 else 0); u = (np.abs(np.cos(w)) ** 4.5 + np.abs(np.sin(w)) ** 4.5) ** (-1 / 4.5)          # cushion on a rounded square
    C.grid(m, [[(r_ * k_ * math.cos(x), r_ * k_ * math.sin(x), z) for x, k_ in zip(w, u)] for r_, z, *c in D], lambda c: c - (0, 0, 20.6), np.array([[c[0] if c else 1.] for r_, z, *c in D])); C.block(m, -.30, .30, -.30, .30, 22.10, 22.15)
    p = [(.20, 22.14), (.15, 22.22), (.14, 22.52), (.19, 22.58), (.19, 22.64), (.24, 22.74), (.34, 22.90), (.35, 22.98), (.27, 23.08), (.17, 23.16), (.15, 23.22), (.17, 23.26), (.09, 23.36), (.05, 23.55), (.01, 24.0)]; p = p if lod == 0 else [p[i] for i in ((0, 1, 2, 4, 6, 7, 9, 12, 14) if f else (1, 2, 6, 9, 14))]; C.turned(m, p, (14, 8, 5)[lod], [.65 if x < .16 and z < 22.6 else 1. for x, z in p], cap=False)
    v = C.urn(1.5, .28, lod=lod or 1, **STONE); [(m.join(v, (s * 2.02, x * 2.02, z2 + .48)), C.block(m, s * 2.02 - .24, s * 2.02 + .24, x * 2.02 - .24, x * 2.02 + .24, z2 + .30, z2 + .48)) for s in (1, -1) for x in (1, -1)]; return m


if __name__ == '__main__':
    import pathlib, look, sys; from PIL import Image
    out = pathlib.Path(__file__).resolve().parent / 'cache/look'; out.mkdir(parents=True, exist_ok=True)
    for lod in (0, 1, 2): print('lod', lod, *(f'{k} {p.count()}' for k, p in dict(window=window('ogee', lod), middle=window('straight', lod), niche=niche(lod), side_door=side_door(lod), portal=portal(lod), beams=beams(lod), gable=gable(lod), leaves=leaves(lod=lod), front=front(lod), tower=tower(lod)).items()))
    lod = int(sys.argv[1]) if len(sys.argv) > 1 else 0; W = C.Piece('stone', (.58, .55, .51)); d = (.05, .055, .06)          # plain walls and dark holes behind the pieces
    C.block(W, -2, 0, Y0, Y1, G0, 9.5); C.block(W, -2, OC, P0, P1, G0, 9.5); [C.block(W, -2, o + .13, a, a + 1.2, G0, BEAM) for a, o in ((Y0 + .05, 0), (Y1 - 1.25, 0), (P0 + .03, OC), (P1 - 1.23, OC))]; W.add([(OC - .05, Y(924), 9.55), (OC - .05, M, 13.75), (OC - .05, Y(362), 9.55)], [[0, 1, 2]])
    hole = lambda L, o=OC + .012, t=d: W.add([(o, y, z) for y, z in L], [list(range(len(L)))], tint=t); [hole(HOLE[k]) for k in HOLE]; [hole(at(C.rect(1.62, W1 - W0), y, W0)) for y in WINDOWS]; [hole(at(C.arched(1.12, Z(1085) - Z(1168), .56), y, Z(1168)), t=(.2, .19, .17)) for y in NICHES]; [hole(at(C.rect(1.72, Z(1258) - Z(1420)), y, Z(1420)), t=(.1, .05, .02)) for y in DOORS]; hole(at(C.rect(2.7, Z(1195) - Z(1420)), M, Z(1420)), t=(.1, .05, .02))
    for y, t in TOWERS: C.block(W, -5.05, -.39, y - 2.33, y + 2.33, 9.4, Z(588)); C.block(W, -4.95, -.49, y - 2.23, y + 2.23, Z(588), Z(345)); hole(at(C.arched(1.08, Z(440) - Z(543), .54), y, Z(543)), -.478); W.join(tower(lod, t), (-2.72, y, 0))
    W.join(front(lod)); q = leaves(2.7, Z(1245) - Z(1420), lod); W.join(q, (OC + .02, M, Z(1420)))
    for name, w_, az, el, box in (('whole', 1100, 0, -14, None), ('side', 1100, -32, -20, None), ('near', 1300, -14, -14, (-8, 8, -7, 7))):
        P = W
        if box: v, tr, c = W.tris(); ce = v[tr].mean(1); keep = (np.abs(ce[:, 1] - M) < 6) & (ce[:, 2] < 7.6); P = C.Piece(); P.v = [tuple(x) for x in v.tolist()]; P.f = tr[keep].tolist(); P.t = [tuple(x) for x in c.tolist()]; P.s = np.repeat(W.s, [len(x) - 2 for x in W.f])[keep].tolist(); P.m = ['x'] * len(P.f); u = sorted({i for t_ in P.f for i in t_}); ix = {i: j for j, i in enumerate(u)}; P.v = [P.v[i] for i in u]; P.t = [P.t[i] for i in u]; P.f = [[ix[i] for i in t_] for t_ in P.f]
        im = look.draw(P, w_, az, el, True, sun=(.62, -.35, .70))[0]; f = out / f'sao_paulo-{name}.png'; Image.fromarray((im * 255).astype('uint8')).save(f); print(f, im.shape)
