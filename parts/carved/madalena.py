# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Whole front of Igreja da Madalena from the kit: wall with its holes, portals, windows, beams, gable with scrolls, bell tower (photos: list in data/photos-madalena.json, no 31 straight on, 4 and 6 near, 10 tower; heights: laser).
Frame: o out of the wall, y to the right from the left corner (point a of house w96319771_1 in parts/madalena/data/houses.json), z of the project. The front is END = 21.3 m long: the bay under the bell tower lies beyond the end of the church on the map (18.56). Laser along the line: gable's middle 9.9, tower 17.3 to 21.4.
    sys.path.insert(0, '<root>/parts/carved'); import madalena as F
    for mat, (tris, uv, colours) in F.world(F.whole(lod), a, b).items(): ...          # a, b: ends of the front on the map
    m.join(F.whole(lod))                                                              # or into a Mesh that already stands on the front
    uv run -q --with numpy --with pillow python parts/carved/madalena.py [lod]        -> cache/look/madalena-*.png and triangles"""
import math
import numpy as np
import carved as C
import sao_paulo as S
STONE = dict(mat='plaster', tint=(.66, .63, .56)); GLASS, WOOD, IRON, BRONZE, SASH = ('glass', (.045, .055, .065)), ('paint', (.075, .045, .03)), ('paint', (.03, .035, .035)), ('paint', (.16, .17, .12)), ('paint', (.62, .61, .57))
MID, BAY, END, SILL, G0 = 9.9, 5.93, 21.3, 2.95, 1.6; SIDES = (MID - BAY, MID + BAY); PIL = (2.56, 3.68); W0 = 10.09          # PIL: flat pillars, from .. to, from the middle; W0: foot of the windows
TOP, ROOF = 17.95, 19.95; TOWER = (-2.65, 19.65); T = 1.42                                                                      # lower edge of the beams, top of the parapet; middle and half width of the belfry
arc = lambda y, z, r, a, b, n: [(y + r * math.cos(t), z + r * math.sin(t)) for t in np.radians(np.linspace(a, b, n + 1))]
piece = lambda: C.Piece(**STONE)


def skin(m, o, y0, y1, z0, z1, tone=1.): return m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], tone)
def pierced(m, o, y0, y1, z0, z1, c, w, foot, spring, rise=0., deep=.3, n=12, tone=1.):
    """Wall field with one opening (flat or arched head) and the sides of the opening, darker inwards."""
    a, b = c - w / 2, c + w / 2; skin(m, o, y0, a, z0, z1, tone); skin(m, o, b, y1, z0, z1, tone); foot > z0 and skin(m, o, a, b, z0, foot, tone)
    L = [(a, spring), (b, spring)] if not rise else [(c - w / 2 * math.cos(t), spring + rise * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; C.grid(m, [[(o, y, z) for y, z in L], [(o, y, z1) for y, _ in L]], (1, 0, 0), tone, False)
    E = [(a, foot), *L, (b, foot), (a, foot)]; mid = np.array([0, c, (foot + spring) / 2]); [C.grid(m, [[(o, *p), (o, *q)], [(o - deep, *p), (o - deep, *q)]], lambda k: (mid - k) * (0, 1, 1), np.array([[.8], [.45]]), False) for p, q in zip(E, E[1:]) if math.dist(p, q) > 1e-6]; return m
def panes(w, foot, spring, rise, cols, rows, o=-.24, lod=0):
    """Glass, dark frame and white bars of a window; middle at y 0. cols, rows: places of the bars as shares."""
    m = piece(); L = [(w / 2, foot)] + ([(w / 2 * math.cos(t), spring + rise * math.sin(t)) for t in np.linspace(0, math.pi, 9)] if rise else [(w / 2, spring), (-w / 2, spring)]) + [(-w / 2, foot)]; m.add([(o, y, z) for y, z in L], [list(range(len(L)))], mat=GLASS[0], tint=GLASS[1])
    if lod == 2: return m
    q = C.Piece(*WOOD); C.sweep(q, [(y, z) for y, z in L], [(-.07, o, .8), (-.07, o + .07), (0, o + .07)], True); m.join(q); q = C.Piece(*SASH); h = spring - foot
    for x in cols: C.block(q, o + .005, o + .05, w * (x - .5) - .03, w * (x - .5) + .03, foot + .07, spring)
    for x, t in rows: C.block(q, o + .005, o + (.08 if t > .05 else .045), -w / 2 + .07, w / 2 - .07, foot + h * x - t / 2, foot + h * x + t / 2)
    return m.join(q)


# --- windows ---
def side_window(lod=0):
    """Outer window with its bow-shaped hood. Zero point: middle of the opening's foot, face of the wall; opening 1.72 x 3.28."""
    m = piece(); K = dict(lod=lod, **STONE); w, h = 1.72, 3.28; top = h + .66; f = lod < 2; m.join(C.frame(C.rect(w, h), .17, .09, **K)); skin(m, .045, -1.12, 1.12, h + .1, top + .1, .85); m.join(C.gable('arc', 2.5, .52, .34, .13, .045, **K), (0, 0, top)); C.block(m, 0, .09, -1.03, 1.03, -.17, 0, .95)
    for s in (1, -1):
        C.block(m, 0, .06, *sorted((s * 1.02, s * 1.17)), -.40, .28); C.block(m, 0, .05, *sorted((s * 1.02, s * 1.14)), h - .85, h + .24)
        if f: C.sweep(m, C.curve([(s * 1.12, h + .16), (s * 1.00, h + .34), (s * 1.05, h + .52), (s * 1.20, h + .68)][::s], 3 if lod == 0 else 1), [(-.04, .0, .5), (-.04, .11), (.04, .11), (.04, 0, .5)]); C.sweep(m, C.curve([(s * .42, h + .30), (s * .52, h + .52), (s * .80, h + .78)][::s], 3 if lod == 0 else 1), [(-.02, .045, .5), (-.02, .075), (.02, .075), (.02, .045, .5)])
    if f: C.sweep(m, [(.44, h + .30), (-.44, h + .30)], [(-.02, .045, .5), (-.02, .075), (.02, .075), (.02, .045, .5)])
    return m
def middle_window(lod=0):
    """Tall window with the round head under a straight hood, wedge at its top. Same zero point; opening 2.0 wide, 3.82 to the arch, 4.52 high."""
    m = piece(); K = dict(lod=lod, **STONE); w, h, r = 2.0, 3.82, .70; f = lod < 2; n = (14, 8, 6)[lod]; m.join(C.frame(C.arched(w, h, r, n), .16, .10, **K)); L = [(1.30, h)] + [(1.16 * math.cos(t), h + .86 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)] + [(-1.30, h)]; hood = lambda y: h + .82 + .90 * (1 - abs(y) / 1.38)
    C.grid(m, [[(.05, y, z) for y, z in L], [(.05, y, max(hood(y) + .05, z)) for y, z in L]], (1, 0, 0), np.array([[.9], [.6]]), False); m.join(C.gable('straight', 2.76, .90, .36, .14, None, **K), (0, 0, h + .78)); C.block(m, 0, .09, -1.17, 1.17, -.17, 0, .95)
    for s in (1, -1):
        C.block(m, 0, .06, *sorted((s * 1.16, s * 1.31)), -.40, .28); C.block(m, 0, .05, *sorted((s * 1.16, s * 1.30)), h - .75, h + .10)
        if f: C.sweep(m, C.curve([(s * 1.27, h + .04), (s * 1.15, h + .28), (s * 1.17, h + .52), (s * 1.33, h + .74)][::s], 3 if lod == 0 else 1), [(-.05, .0, .5), (-.05, .12), (.05, .12), (.05, 0, .5)])
    return m.join(C.keystone(.46, .36, .22, .20, .05, **K), (0, 0, h + r + .10)) if f else m


# --- doors ---
def impost(m, half, wide, deep, z, lod):
    """Moulded head of the two pillars that carry an arch; runs round into the recess."""
    p = [(0, z - .40, .7), (.03, z - .36), (.03, z - .29), (.004, z - .27, .6), (.004, z - .15, .8), (.05, z - .10, .7), (.08, z - .06), (.08, z), (-.01, z + .005)] if lod < 2 else [(0, z - .4), (.08, z - .05), (0, z)]
    C.ledge(m, [(0, -half - wide), (0, -half), (-deep, -half)], p); return C.ledge(m, [(-deep, half), (0, half), (0, half + wide)], p)
def bay(half, wide, spring, rise, lod, wedge=.32, deep=.55):
    """Wall of the ground floor round one deep arch: arch band, wedge, imposts and the ledge above. Middle at y 0, z of the project."""
    m = piece(); K = dict(lod=lod, **STONE); n = (20, 12, 6)[lod]; b = half + wide; pierced(m, 0, -b, b, G0, 8.40, 0, 2 * half, G0, spring, rise, deep, n); impost(m, half, wide - .02, deep, spring, lod); r = wide - .04
    C.sweep(m, [((half + r) * math.cos(t), spring + (rise + r * .9) * math.sin(t)) for t in np.linspace(.02, math.pi - .02, n + 1)], [(-.05, 0, .5), (-.04, .035), (0, .04), (.01, 0, .5)] if lod < 2 else [(-.05, 0, .6), (0, .04)])
    C.capped(m, [(0, -b), (0, b)], [(0, 8.38, .6), (.05, 8.42), (.05, 8.50), (.09, 8.54, .7), (.09, 8.62), (.17, 8.68, .6), (.19, 8.74), (.19, 8.80), (-.1, 8.84)] if lod < 2 else [(0, 8.38, .6), (.19, 8.75), (-.1, 8.84)]); m.join(C.keystone(.36, wedge, wedge * .8, .13, 0, **K), (0, 0, spring + rise - .02))
    if lod == 0:
        for s in (1, -1): y0, y1 = s * (b - .10), s * (half * .42); C.sweep(m, [(y0, 8.26), (y1, 8.26), (y0, spring + rise * .72)][::s], [(-.02, .0, .4), (-.02, .012, .6), (0, .02), (.02, .012), (.02, 0, .5)], True)
    return m
def side_door(lod=0):
    """What stands in the recess of a side door: eared frame, shelf, two scrolls with a ribbed vase between them, wood. Zero point: middle, back of the recess's mouth (face of the wall); z of the project."""
    m = piece(); K = dict(lod=lod, **STONE); f = lod < 2; w, h, o = 1.74, 6.0 - SILL, -.50; n = (20, 12, 6)[lod]; z = 6.62; q = piece(); pierced(q, o, -1.42, 1.42, G0, z, 0, w, SILL, SILL + h, 0, .25, tone=.85); m.join(q)
    C.grid(m, [[(o, 1.42 * math.cos(t), z), (o, 1.42 * math.cos(t), z + 1.55 * math.sin(t))] for t in np.linspace(0, math.pi, n + 1)], (1, 0, 0), (.80, .45), False); j = lambda p, y, zz, d=0.: m.join(p, (o + d, y, zz)); j(C.frame(C.rect(w, h), .24, .12, **K), 0, SILL)
    for s in (1, -1): C.block(m, o, o + .08, *sorted((s * 1.10, s * 1.20)), SILL + h - .75, SILL + h + .24)
    C.ledge(m, [(o, -1.41), (o, 1.41)], [(.05, z - .36, .6), (.05, z - .16, .7), (.10, z - .12, .6), (.20, z - .08, .6), (.24, z - .04), (.24, z + .01), (0, z + .03, .8)] if f else [(.05, z - .3, .6), (.24, z), (0, z + .02)])
    for s in (1, -1): j(C.scroll([(s * 1.36, z + .08), (s * 1.08, z + .17), (s * .84, z + .44), (s * .50, z + .60)], .18, .13, .20, hand=-s, lod=lod, **STONE), 0, 0); f and j(C.volute(.075, 1.6, hand=s, back=.12, lod=1, **STONE), s * .38, z + .11, .12); C.grid(m, [[(o + .06, s * y, z), (o + .06, s * y, t)] for y, t in ((.25, z + .42), (.50, z + .46), (.84, z + .36), (1.08, z + .10), (1.36, z + .03))], (1, 0, 0), (.9, .6), False)
    P = [(.30, z), (.27, z + .20), (.17, z + .38), (.17, z + .56)]; C.grid(m, [[(o + .20, -y, t), (o + .20, y, t)] for y, t in P], (1, 0, 0), np.array([[1], [1], [.9], [.7]]), False); [C.grid(m, [[(o, s * y, t), (o + .20, s * y, t)] for y, t in P], (0, s, .3), .6, False) for s in (1, -1)]; C.block(m, o, o + .27, -.25, .25, z + .56, z + .64); j(C.bud(.72, .20, 14, True, lod, **STONE), 0, z + .64, .16)
    return m.join(S.leaves(w, h, lod, WOOD[1]), (o - .20, 0, SILL))
def trefoil(d, z0, n=8):
    """Outline of the portal's three-lobed arch, d outside the opening: right foot, over the top, left foot."""
    R, r, c, zs, zc = .63 + d, .42 + d, .94, 6.20, 6.48; D = math.hypot(c, zc - zs); u = (D * D + R * R - r * r) / 2 / D; k = math.sqrt(R * R - u * u); e = np.array([c, zs - zc]) / D; p = e * u + np.array([-e[1], e[0]]) * k; a = math.degrees(math.atan2(p[1] + zc - zs, p[0] - c)); b = math.degrees(math.atan2(p[1], p[0]))
    half = [(c + r, z0), *arc(c, zs, r, 0, a, n)]; return half + arc(0, zc, R, b, 180 - b, n + 4)[1:-1] + [(-y, z) for y, z in half[::-1]]
def portal(lod=0):
    """The late-Gothic main door: four rods that run up the sides and over three lobes, a band of leaves between them, the crest with two medallions. Zero point as side_door."""
    m = piece(); f = lod < 2; n = (9, 5, 2)[lod]; k = dict(lod=lod, **STONE); o = -.50; A = [(2.17, SILL)] + [(2.17 * math.cos(t), 6.78 + 1.38 * math.sin(t)) for t in np.linspace(0, math.pi, (20, 12, 6)[lod] + 1)] + [(-2.17, SILL)]; tre = lambda d, z=SILL: trefoil(d, z, n)
    q = C.plate([tre(.3)], [A], o, o - .1, **k); q.t = [tuple(c * np.interp(v[2], (6.2, 8.1), (.9, .45)) for c in t) for v, t in zip(q.v, q.t)]; m.join(q); [m.join(C.plate([tre(a)], [tre(b)], o + e, o + e - g, **k)) for a, b, e, g in ((0, .20, .06, .42), (.17, .43, .14, .12), (.40, .62, .30, .32))]
    rod = lambda r, e: C.sec('roll', 2 * r, r * 1.7, e) if lod == 0 else [(0, e - .02, .6), (r * .5, e + r * 1.4), (r * 1.5, e + r * 1.4), (2 * r, e - .02, .6)] if f else [(0, e, .5), (r, e + r * 1.5), (2 * r, e, .5)]
    for d, r, e in ((.0, .05, .06), (.13, .035, .07), (.40, .05, .30), (.53, .045, .29)) if f else ((.0, .08, .06), (.42, .10, .30)): C.sweep(m, tre(d), rod(r, o + e))
    C.block(m, o - .3, o + .46, 1.30, 2.10, SILL - .35, SILL + .165); C.block(m, o - .3, o + .46, -2.10, -1.30, SILL - .35, SILL + .165); C.block(m, o - .6, 0, -2.17, 2.17, G0, SILL)
    if f:
        L = np.array(tre(.30, SILL + .75)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; g = .15 if lod == 0 else .24; q = np.arange(g / 2, s[-1], g); at = lambda x: np.array([np.interp(x, s, L[:, i]) for i in (0, 1)])          # leaves that swing left and right along the hollow
        for i, x in enumerate(q):
            c, d = at(x), C.unit(at(min(x + .05, s[-1])) - at(max(x - .05, 0))); u = np.array([d[1], -d[0]]) * (1 if i % 2 else -1); d = d if x < s[-1] / 2 else -d; C.leaf(m, [(o + .15, *(c - u * .07 - d * .05)), (o + .24, *(c + u * .01 + d * .04)), (o + .17, *(c + u * .085 + d * .03))], (1, 0, 0), .16 if lod == 0 else .22, 1, tip=False); lod == 0 and C.knob(m, (o + .19, *(c + u * .06 - d * .05)), .03, 5, 4)
        ring = [(.055, 5.93, .7), (.075, 5.96), (.06, 6.0, .5), (.085, 6.06), (.075, 6.10, .5), (.10, 6.15), (.10, 6.20), (.05, 6.21)]; foot = [(.11, SILL + .16), (.11, SILL + .30), (.08, SILL + .33, .6), (.10, SILL + .40), (.075, SILL + .46, .6), (.075, SILL + .62), (.095, SILL + .66), (.05, SILL + .72, .6)]
        for s_ in (1, -1):
            for d, e in ((.05, .08), (.165, .09), (.45, .33), (.575, .31)):
                for p in (ring, foot): C.turned(q_ := piece(), [(a, b) for a, b, *c in (p if lod == 0 else p[::2] + p[-1:])], 8 if lod == 0 else 6, [c[0] if c else 1. for a, b, *c in (p if lod == 0 else p[::2] + p[-1:])], cap=False); m.join(q_, (o + e, s_ * (1.36 + d), 0))
            y, z, r = s_ * .80, 7.80, .30; T_ = [(s_ * 1.27, 7.20), (s_ * 1.18, 7.42), (s_ * 1.20, 7.66)], [(s_ * 1.20, 7.66), *[(y + s_ * (r + .03) * math.cos(t), z + (r + .03) * math.sin(t)) for t in np.radians(np.linspace(-25, -185, 9 if lod == 0 else 5))]], [(s_ * .40, 7.62), (s_ * .37, 7.88), (s_ * .20, 7.90), (0, 8.04)]
            for L in T_: C.sweep(m, (C.curve(L, 3) if len(L) < 5 and lod == 0 else np.array(L))[::s_], [(-.035, o, .5), (-.03, o + .24), (0, o + .28), (.03, o + .24), (.035, o, .5)])
            a = np.arange(11) * math.tau / 10; C.grid(m, [[(o + e, y + r * g_ * math.cos(t), z + r * g_ * math.sin(t)) for t in a] for g_, e in ((1, .16), (.8, .06), (.01, .04))], (1, 0, 0), np.array([[.8], [.45], [.5]])); C.knob(m, (o + .10, y, z + .06), (.10, .085, .11), 8, 6); C.knob(m, (o + .06, y, z - .14), (.10, .17, .11), 8, 5, .9)          # head and shoulders in a dish
        C.sweep(m, [(1.05, 7.30), (.66, 7.62), (.28, 7.86)], [(-.03, o, .5), (0, o + .26), (.03, o, .5)]); C.sweep(m, [(-.28, 7.86), (-.66, 7.62), (-1.05, 7.30)], [(-.03, o, .5), (0, o + .26), (.03, o, .5)])
    q = C.Piece(*WOOD); C.block(q, o - .5, o - .42, -1.45, 1.45, SILL, 7.2, .7); f and C.block(q, o - .42, o - .34, -1.42, 1.42, 6.10, 6.24); m.join(q); return m.join(S.leaves(2.76, 6.12 - SILL, lod, WOOD[1]), (o - .42, 0, SILL))


# --- beams, gable, tower ---
def beams(lod=0, side=.8):
    """Moulding, frieze and cornice, stepping forward over the flat pillars. side: how far they run back round the left corner."""
    a, b = PIL; e = .06; pil = lambda s: [(0, MID - b), (.14, MID - b), (.14, MID - a), (e, MID - a), (e, MID + a), (.14, MID + a), (.14, MID + b), (0, MID + b)]; plan = [(-side, 0), (0, 0), *pil(1), (0, END), (-3.9, END)]; m = piece(); m.add([(o, y, ROOF - .85) for o, y in ((-1, 0), (0, 0), (0, END), (-1, END))], [[0, 1, 2, 3]])
    return C.ledge(m, plan, [(0, TOP, .7), (.04, TOP + .03), (.04, TOP + .10), (.09, TOP + .14, .7), (.10, TOP + .20), (0, TOP + .22, .7), (0, 18.52, .65), *C.cornice(.68, .56, 18.54, lod)[:-1], (-.5, 19.14)] if lod < 2 else [(0, TOP, .7), (.09, TOP + .18), (0, 18.5, .6), (.52, 18.78, .5), (.68, 19.08), (-.5, 19.12)])
def flat(m, o, y0, y1, z0, z1, lod, foot=.0, head=.0):
    """Flat pillar o out of the wall, with a plain moulded foot and head."""
    C.block(m, 0, o, y0, y1, z0, z1); P = [(0, y0), (o, y0), (o, y1), (0, y1)]
    if foot: C.ledge(m, P, [(.12, z0), (.12, z0 + foot - .14), (.16, z0 + foot - .10, .8), (.16, z0 + foot - .03), (0, z0 + foot + .05, .8)] if lod < 2 else [(.12, z0), (.14, z0 + foot), (0, z0 + foot + .05)])
    if head and lod < 2: C.ledge(m, P, [(0, z1 - head, .7), (.05, z1 - head + .05), (.05, z1 - .02), (0, z1)])
    return m
def gable(lod=0):
    """Everything above the beams but the tower: parapet, upper storey with the round window, straight gable, side walls that end in scrolls, block for the cross."""
    m = piece(); K = dict(lod=lod, **STONE); f = lod < 2; z0, z1, g0, apex = ROOF - .9, 23.30, 23.86, 25.62; h = 4.35; zc, r = 21.42, 1.04; n = (32, 18, 10)[lod]
    C.block(m, -.5, .0, .15, MID - h, z0, ROOF); C.block(m, -.5, .0, MID + h, END - 3.6, z0, ROOF); C.block(m, -.5, .03, .05, .85, ROOF - .02, ROOF + .10); t = np.arange(n + 1) * math.tau / n; ring = lambda R: [(MID + R * math.cos(q), zc + R * math.sin(q)) for q in t]
    e = np.c_[np.cos(t), np.sin(t)]; sq = np.array([(MID + 1.62 * math.cos(q), zc + 1.42 * math.sin(q)) for q in t]); y0, y1 = MID - h, MID + h; C.grid(m, [[(0, *p) for p in ring(r)], [(0, *p) for p in sq]], (1, 0, 0), 1., False)          # wall round the window: ring, then out to the edges of the storey
    up = [(MID + 1.62 * math.cos(q), zc + 1.42 * math.sin(q)) for q in np.linspace(0, math.pi, n // 2 + 1)]; [C.grid(m, [[(0, y, zc + s * (z - zc)) for y, z in up], [(0, y, zb) for y, z in up]], (1, 0, 0), 1., False) for s, zb in ((1, g0), (-1, z0))]; skin(m, 0, y0, MID - 1.62, z0, g0); skin(m, 0, MID + 1.62, y1, z0, g0)
    C.grid(m, [[(0, *p) for p in ring(r)], [(-.3, *p) for p in ring(r)]], lambda c: (0, MID, zc) - c * (0, 1, 1), np.array([[.8], [.45]])); m.add([(-.25, *p) for p in ring(r)[:-1]], [list(range(n))], mat=GLASS[0], tint=GLASS[1])
    if f:
        C.sweep(m, ring(r)[:-1], C.sec('architrave', .17, .10), True); C.sweep(m, ring(1.60)[:-1], [(-.05, 0, .5), (-.03, .03), (0, .03), (.01, 0, .5)], True); C.sweep(m, [(MID + s * y, z) for s, y, z in ((1, 2.30, 20.15), (1, 2.30, 22.88), (-1, 2.30, 22.88), (-1, 2.30, 20.15))], [(-.02, 0, .5), (-.02, .035), (.05, .035), (.06, 0, .5)]); q = C.Piece(*SASH)
        for x in (-1 / 3, 1 / 3): l = r * math.sqrt(1 - x * x); C.block(q, -.245, -.21, MID + x * r - .025, MID + x * r + .025, zc - l, zc + l); C.block(q, -.245, -.21, MID - l, MID + l, zc + x * r - .025, zc + x * r + .025)
        m.join(q)
    [C.grid(m, [[(0, MID + s * h, z), (-.9, MID + s * h, z)] for z in (z0, g0)], (0, s, 0), .85, False) for s in (1, -1)]
    for s in (1, -1): a, b = sorted((MID + s * 2.52, MID + s * 3.42)); flat(m, .10, a, b, z0, z1, lod, 1.25, .0); c, d = sorted((MID + s * 3.42, MID + s * 4.0)); flat(m, .04, c, d, z0, z1, lod, 1.10 if f else 0)
    P = [(-.9, y0), (0, y0), (0, MID - 3.42), (.10, MID - 3.42), (.10, MID - 2.52), (0, MID - 2.52), (0, MID + 2.52), (.10, MID + 2.52), (.10, MID + 3.42), (0, MID + 3.42), (0, y1), (-.9, y1)]
    C.ledge(m, P, [(.012, z1 - .05, .7), (.05, z1), (.05, z1 + .09), (.012, z1 + .12, .6), (.012, z1 + .22, .65), *C.cornice(.34, .34, z1 + .22, lod)[1:-1], (-.3, g0 + .02)] if f else [(0, z1, .7), (.34, g0 - .06), (-.3, g0)])
    b = 3.62; C.grid(m, [[(.04, MID + y, g0), (.04, MID + y, g0 + (apex - g0) * (1 - abs(y) / b))] for y in (-b, 0, b)], (1, 0, 0), (1., .7), False); th = .26; C.sweep(m, [(MID + b + .22, g0 - .10), (MID, apex - th), (MID - b - .22, g0 - .10)], [*(C.sec('hood', th, .42) if f else [(0, 0, .5), (.05, .38, .6), (th, .42)]), (th, -.9, .9)])
    if lod == 0: C.sweep(m, [(MID + s * y, z) for s, y, z in ((1, 2.35, g0 + .26), (1, 0, apex - .60), (-1, 2.35, g0 + .26))], [(-.02, .04, .5), (-.02, .06), (.02, .06), (.02, .04, .5)], True)
    k = piece(); C.ledge(k, [(.36, -.36), (.36, .36), (-.36, .36), (-.36, -.36)], [(.08, 25.2), (.08, 25.95), (0, 26.0, .7), (-.06, 26.40), (0, 26.52, .7), (.10, 26.60), (.10, 26.74)] if f else [(.04, 25.2), (-.04, 26.4), (.1, 26.74)], True); k.add([(o * .46, y * .46, 26.74) for o, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))], [[0, 1, 2, 3]]); m.join(k, (-.32, MID, 0))
    for s in (1, -1):          # hollow side walls, a scroll at the foot
        L = C.curve([(4.36, 23.05), (4.42, 22.30), (4.80, 21.38), (5.50, 20.68), (6.25, 20.24), (6.97, 19.86)], (4, 2, 1)[lod]); C.grid(m, [[(-.10, MID + s * y, ROOF - .05), (-.10, MID + s * y, z)] for y, z in L], (1, 0, 0), (.85, 1.), False); C.grid(m, [[(-.55, MID + s * y, ROOF - .05), (-.55, MID + s * y, z)] for y, z in L], (-1, 0, 0), .8, False)
        C.sweep(m, [(MID + s * y, z) for y, z in L][::-s], [(-.02, -.55), (-.02, -.02), (.04, .0), (.14, .0), (.18, -.04), (.19, -.10, .5)] if f else [(-.02, -.55), (-.02, .0), (.18, -.10, .6)]); v = C.volute(.41, 2.0, hand=-s, back=.52, lod=lod, **STONE); v.v = [(o, -y, -z) for o, y, z in v.v]; m.join(v, (.0, MID + s * 6.97, ROOF + .43))          # upside down: the band comes in from below; C.block(m, -.5, -.02, *sorted((MID + s * 6.62, MID + s * 7.3)), ROOF - .1, ROOF + .08)
    return m
def cross(h, lod=0, fine=True):
    """Iron cross with lily ends, h high, foot at z 0. fine: with the small scrolls at its foot."""
    m = C.Piece(*IRON); a, zb = h * .27, h * .74; r = .022; C.block(m, -r, r, -r, r, 0, h); C.block(m, -r, r, -a, a, zb - r, zb + r)
    if lod == 2: return m
    for y, z, u, v in ((a, zb, 1, 0), (-a, zb, -1, 0), (0, h, 0, 1)): C.sweep(m, [(y, z), (y - u * .10 + v * .09, z + u * .09 - v * .10), (y - u * .20, z - v * .20), (y - u * .10 - v * .09, z - u * .09 - v * .10)][::-1], [(0, -.012), (0, .012), (.03, .012), (.03, -.012)], True)
    if fine:
        for s in (1, -1): C.sweep(m, [(s * y, z) for y, z in C.curve([(.34, .0), (.30, .12), (.08, .26), (.05, .52), (.16, .66), (.24, .58)], 2)][::s], [(-.014, -.012), (-.014, .012), (.014, .012), (.014, -.012)]); C.sweep(m, [(s * a * k_, zb + a * j) for k_, j in ((.12, .12), (.5, .5))][::s], [(-.012, -.01), (-.012, .01), (.012, .01), (.012, -.01)])
    return m
def bell(lod=0):
    """Bell with its wooden yoke, .95 high; mouth at z 0."""
    m = C.Piece(*BRONZE); C.turned(m, [(.42, 0), (.40, .05), (.31, .20), (.25, .42), (.23, .58), (.16, .66), (.02, .68)], (16, 10, 6)[lod], cap=False); k = (16, 10, 6)[lod]; m.add([(.42 * math.cos(t), .42 * math.sin(t), 0) for t in np.arange(k) * math.tau / k], [list(range(k))[::-1]], .25); q = C.Piece('paint', (.10, .06, .035)); C.block(q, -.08, .08, -.52, .52, .74, .88); C.block(q, -.07, .07, -.20, .20, .66, 1.05); return m.join(q)
def tower(lod=0):
    """Belfry with its foot, small vaulted head and cross. Zero point: middle of the tower, z of the project."""
    m = piece(); K = dict(lod=lod, **STONE); f = lod < 2; sq = lambda q: [(q, -q), (q, q), (-q, q), (-q, -q)]; n = (12, 8, 4)[lod]; w, zf, zs, rise = 1.12, 21.45, 23.45, .42; z1, z2 = 20.80, 24.95; lid = lambda q, z, d=1: m.add([(o, y, z) for o, y in sq(q)], [[0, 1, 2, 3][::d]], .9)
    C.ledge(m, sq(T + .20), [(0, 19.0), (0, 20.42), (.05, 20.46, .7), (.05, 20.54), (.14, 20.62, .6), (.16, 20.72), (.16, 20.78), (-.3, 20.84)] if f else [(0, 19.0), (0, 20.45), (.16, 20.75), (-.3, 20.84)], True); F = piece(); pierced(F, T, -T, T, z1, z2, 0, w, zf, zs, rise, .45, n)
    F.join(C.frame(C.arched(w, zs - zf, rise, n), .17, .07, **K), (T, 0, zf)); f and [C.block(F, T, T + .05, *sorted((s * .70, s * .84)), zs - .45, zs + .30) for s in (1, -1)]; F.join(C.gable('straight', 1.74, .36, .24, .12, .04, **K), (T, 0, zs + .55)); C.block(F, T, T + .10, -.72, .72, zf - .42, zf - .02, .95)
    for s in (1, -1):
        a, b = sorted((s * 1.0, s * T)); C.block(F, T, T + .08, a, b, z1, z2)
        if f: C.ledge(F, [(T, a), (T + .08, a), (T + .08, b), (T, b)], [(0, z2 - .42, .7), (.05, z2 - .37), (.05, z2 - .30), (0, z2 - .27, .6)]); C.ledge(F, [(T, a), (T + .08, a), (T + .08, b), (T, b)], [(.06, z1), (.06, z1 + .22), (0, z1 + .30, .7)]); lod == 0 and [C.block(F, T + .08, T + .11, s * 1.21 + y - .035, s * 1.21 + y + .035, z2 - .98 + abs(y) * .9, z2 - .48) for y in (-.10, 0, .10)]
    if f: F.join(C.keystone(.30, .28, .18, .16, .03, **K), (T, 0, zs + rise + .06))
    for t in (0, 90, 180, 270): m.join(F, turn=t)
    B = piece(); pierced(B, 0, -T, T, z1, z2, 0, w, zf, zs, rise, 0, n, .4); B.f = [x[::-1] for x in B.f]; [m.join(piece().join(B, (T - .45, 0, 0)), turn=t) for t in (0, 90, 180, 270)]; m.join(bell(lod), (T - .42, 0, zf + .45)); m.join(bell(lod), (0, -T + .42, zf + .45), 90)
    m.add([(o, y, zf - .02) for o, y in sq(T - .02)], [[0, 1, 2, 3]], .35); m.add([(o, y, z2 - .5) for o, y in sq(T - .02)], [[3, 2, 1, 0]], .3)
    q = T + .08; P = [(q, -T - .08), (q, -.98), (T, -.98), (T, .98), (q, .98)] if f else [(q, -q)]; ring = [(c * o - s * y, s * o + c * y) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)) for o, y in P]; C.ledge(m, ring, [(0, z2 - .02, .6), *C.cornice(.34, .46, z2, lod)[1:-1], (-.2, z2 + .50)], True); lid(T + .05, z2 + .485)
    # head: swept foot, blind round window on every side, cornice that bends over it, cushion vault
    zt, h, zc, zk = z2 + .48, 1.02, 26.42, 26.62; m0 = piece(); C.ledge(m0, sq(h), [(.44, zt), (.24, zt + .10, .9), (.08, zt + .28), (0, zt + .50), (0, zk + .1)] if f else [(.44, zt), (.05, zt + .3), (0, zk + .1)], True); m.join(m0); A = piece(); c = np.arange(n * 2) * math.tau / (n * 2); r = .34
    A.add([(h + .012, r * math.cos(t), zc + r * math.sin(t)) for t in c], [list(range(len(c)))], .5); C.sweep(A, [(r * math.cos(t), zc + r * math.sin(t)) for t in c], [(0, h, .5), (.0, h + .09), (.06, h + .11), (.14, h + .09), (.15, h, .5)] if f else [(0, h, .5), (.02, h + .1), (.15, h, .5)], True)
    a = math.degrees(math.asin((zk - zc) / .60)); L = [(.66, zk), *arc(0, zc, .60, a, 180 - a, (10, 6, 2)[lod]), (-.66, zk)]; S._arched_ring(m, h, .66, zk, [(0, 0, .5), (.05, .06, .6), (.09, .08), (.15, .18, .7), (.20, .20), (.24, .20), (.25, -.1)] if f else [(0, 0, .5), (.18, .20), (.24, .20), (.25, -.1)], [L] * 4, lod)
    g = arc(0, zc, .62, a, 180 - a, (10, 6, 2)[lod]); A.add([(h, y, z) for y, z in g], [list(range(len(g)))], .8); C.grid(A, [[(h, y, z) for y, z in g], [(.5, y, z + .1) for y, z in g]], (0, 0, 1), .9, False)          # wall and roof under the bent ledge
    for t in (0, 90, 180, 270): m.join(A, turn=t)
    D = [(.96, zk + .22, .7), (1.0, zk + .34), (.98, zk + .50), (.88, zk + .72), (.70, zk + .92), (.46, zk + 1.06), (.24, zk + 1.12)] if f else [(.96, zk + .22), (.98, zk + .5), (.70, zk + .92), (.24, zk + 1.12)]; w_ = np.arange((28, 16, 8)[lod] + 1) * math.tau / (28, 16, 8)[lod]; u = (np.abs(np.cos(w_)) ** 4 + np.abs(np.sin(w_)) ** 4) ** -.25
    C.grid(m, [[(R * k_ * math.cos(x), R * k_ * math.sin(x), z) for x, k_ in zip(w_, u)] for R, z, *_ in D], lambda p: p - (0, 0, 26.4), np.array([[d[2] if len(d) > 2 else 1.] for d in D])); m.add([(o, y, zk + .24) for o, y in sq(h - .05)], [[0, 1, 2, 3]], .9); C.block(m, -.24, .24, -.24, .24, zk + 1.05, zk + 1.24); C.block(m, -.15, .15, -.15, .15, zk + 1.24, zk + 1.46); return m.join(cross(1.15, lod, False), (0, 0, zk + 1.44))


def front(lod=0, glass=True):
    """Wall with all holes, pillars, foot course, windows, the three doors and the beams at their places."""
    m = piece(); a, b = PIL; f = lod < 2; dn = -.10; side, mid, ew, mw = side_window(lod), middle_window(lod), 1.67, 1.97; n = (14, 8, 6)[lod]
    spans = [(c - ew, c + ew, c, 1.72, W0 + 3.28, 0, 1.68) for c in SIDES] + [(MID - mw, MID + mw, MID, 2.0, W0 + 3.82, .70, 2.56)]
    for y0, y1, c, w, spring, rise, half in spans:
        pierced(m, dn, y0, y1, 8.7, 17.33, c, w, W0, spring, rise, .22, n); [skin(m, 0, p, q, 8.4, TOP + .02) for p, q in ((c - half, y0), (y1, c + half)) if q > p]; skin(m, 0, y0, y1, 17.33, TOP + .02)
        C.grid(m, [[(0, y0, 8.7), (dn, y0, 8.7)], [(0, y0, 17.33), (dn, y0, 17.33)]], (0, 1, 0), (1., .6), False); C.grid(m, [[(0, y1, 8.7), (dn, y1, 8.7)], [(0, y1, 17.33), (dn, y1, 17.33)]], (0, -1, 0), (1., .6), False); C.grid(m, [[(0, y0, 17.33), (0, y1, 17.33)], [(dn, y0, 17.33), (dn, y1, 17.33)]], (0, 0, -1), .4, False)
        m.join(mid if rise else side, (dn, c, W0)); glass and m.join(panes(w, W0, spring, rise, (.27, .73) if rise else (.5,), ((.32, .035), (.62, .12), (.985, .10)) if rise else ((.24, .035), (.48, .035), (.73, .12)), dn - .2, lod), (0, c, 0))
    left, right = SIDES[0] - 1.68, SIDES[1] + 1.68; [skin(m, 0, p, q, G0, TOP + .02) for p, q in ((0, left), (SIDES[0] + 1.68, MID - b), (MID + b, SIDES[1] - 1.68))]; [skin(m, 0, *sorted((MID + s * 2.56, MID + s * 2.60)), G0, TOP + .02) for s in (1, -1)]
    y = right + 1.75; zs = [G0]          # small windows on the stair of the tower
    for z0, z1 in ((10.80, 11.60), (13.76, 14.43), (16.60, 17.20)): pierced(m, 0, right, END, zs[-1], (z1 + z0) / 2 + 1.2 if z1 < 17 else TOP + .02, y, .43, z0, z1, 0, .2); m.add([(-.19, y + s, z) for s, z in ((-.22, z0), (.22, z0), (.22, z1), (-.22, z1))], [[0, 1, 2, 3]], mat=GLASS[0], tint=GLASS[1]); f and m.join(C.frame(C.rect(.43, z1 - z0), .06, .03, closed=True, lod=lod, **STONE), (0, y, z0)); zs.append((z1 + z0) / 2 + 1.2)
    f and C.block(m, 0, .07, right + .72, right + 2.27, 8.55, 8.70); C.grid(m, [[(0, END, z), (-3.9, END, z)] for z in (G0, TOP + .02)], (0, 1, 0), .9, False); flat(m, .03, 0, 1.6, G0, TOP, lod, 3.22); C.ledge(m, [(0, right + .25), (0, END), (-1, END)], [(.12, G0), (.12, 4.76), (.16, 4.80, .8), (.16, 4.88), (0, 4.95, .8)] if f else [(.12, G0), (.14, 4.86), (0, 4.95)])
    for s in (1, -1): flat(m, .14, *sorted((MID + s * a, MID + s * b)), G0, TOP + .02, lod, 3.22)
    q, d = bay(1.415, .265, 6.70, 1.42, lod), side_door(lod); [(m.join(q, (0, c, 0)), m.join(d, (0, c, 0))) for c in SIDES]; m.join(bay(2.17, .39, 6.78, 1.38, lod, .36), (0, MID, 0)); m.join(portal(lod), (0, MID, 0)); return m.join(beams(lod))
def whole(lod=0, glass=True, belfry=True):
    """The complete front, with or without the bell tower over its right end."""
    m = front(lod, glass); m.join(gable(lod)); m.join(cross(2.35, lod), (-.32, MID, 26.72)); return m.join(tower(lod), (TOWER[0], TOWER[1], 0)) if belfry else m
def world(p, a, b, normals=False):
    """{material: (triangles (n, 3, 3) in project metres, uv in metres, colours (n, 3, 3))} of a piece, for places built without Blender. a, b: ends of the front on the map, a at its left corner. normals=True: a fourth part, the directions (n, 3, 3) that make rounded stone look round; without them every triangle shows as a facet."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a) / np.hypot(*(b - a)); q = np.array([d[1], -d[0]]); v, t, c = p.tris(); mat = np.repeat(np.array(p.m), [len(f) - 2 for f in p.f]); w = np.c_[a + v[:, 1:2] * d + v[:, :1] * q, v[:, 2]]
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); g = np.abs(n).argmax(1); uv = np.where((g == 2)[:, None, None], v[t][..., [1, 0]], np.where((g == 1)[:, None, None], v[t][..., [0, 2]], v[t][..., [1, 2]])) * (1, -1); N = p.normals() if normals else None; N = N if N is None else np.concatenate([N[..., 1:2] * d + N[..., :1] * q, N[..., 2:]], 2)
    return {k: (w[t[mat == k]], uv[mat == k], c[t[mat == k]]) + ((N[mat == k],) if normals else ()) for k in sorted(set(p.m))}


if __name__ == '__main__':
    import pathlib, look, sys; from PIL import Image
    out = pathlib.Path(__file__).resolve().parent / 'cache/look'; out.mkdir(parents=True, exist_ok=True); lod = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    for i in (0, 1, 2): print('lod', i, *(f'{k} {p.count()}' for k, p in dict(side_window=side_window(i), middle=middle_window(i), side_door=side_door(i), portal=portal(i), beams=beams(i), gable=gable(i), tower=tower(i), front=front(i), whole=whole(i)).items()))
    W = whole(lod); A, B = (247.34, -497.77), (234.04, -510.72); w = world(W, A, B); assert abs(sum(len(t) for t, *_ in w.values()) - W.count()) < 1 and all(np.isfinite(t).all() for t, *_ in w.values()); t = w['plaster'][0]; assert abs(t[..., 2].max() - 28.1) < .3 and np.hypot(*(t[..., :2].reshape(-1, 2) - A).T).max() < END + 1.5
    def part(y0, y1, z0, z1): v, tr, c = W.tris(); ce = v[tr].mean(1); keep = (ce[:, 1] > y0) & (ce[:, 1] < y1) & (ce[:, 2] > z0) & (ce[:, 2] < z1); P = C.Piece(); P.v = [tuple(x) for x in v.tolist()]; P.t = [tuple(x) for x in c.tolist()]; P.f = tr[keep].tolist(); P.s = np.repeat(W.s, [len(x) - 2 for x in W.f])[keep].tolist(); P.m = ['x'] * len(P.f); u = sorted({i for t_ in P.f for i in t_}); ix = {i: j for j, i in enumerate(u)}; P.v = [P.v[i] for i in u]; P.t = [P.t[i] for i in u]; P.f = [[ix[i] for i in t_] for t_ in P.f]; return P
    for name, P, w_, az, el in (('whole', W, 1100, 0, -14), ('side', W, 1100, -30, -20), ('doors', part(1, 12, 1.6, 9), 1400, 0, -4), ('tower', part(17, 21.6, 19, 31), 800, -25, -25), ('windows', part(1, 12, 8.7, 20), 1200, -10, -14)):
        im = look.draw(P, w_, az, el, True, sun=(.62, -.35, .70))[0]; f = out / f'madalena-{name}.png'; Image.fromarray((im * 255).astype('uint8')).save(f); print(f, im.shape)
