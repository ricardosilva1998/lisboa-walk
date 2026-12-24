# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""City hall (Paços do Concelho). Heights h are metres above B, measured in the front-on photo 787 (43 px a metre) and checked against the laser: balustrade 15.0, pediment 17.5, dome 23.6, lantern 27.3.
The map's outline lies 1.2 m too far north (laser), so SHIFT moves it."""
from common import *
import mesh as K
B = -6.1; SHIFT = -1.2
NW, SW, SE, NE = [(x, y + SHIFT) for x, y in ((-145.61, -590.97), (-146.26, -634.5), (-101.09, -635.27), (-100.43, -591.73))]
RING = [NW, SW, SE, NE]                       # counterclockwise
MAIN, SIDE = math.dist(NW, SW), math.dist(SW, SE); C = MAIN / 2
STR, CAP0, CAP1, CORN, BAL = 7.35, 16.1, 17.1, 19.7, 21.05      # string course, capitals, top of the cornice, top of the balustrade
ENT = [(0, 17.1), (.17, 17.1), (.17, 17.38), (.21, 17.38), (.21, 17.68), (.27, 17.75), (.08, 17.8), (.08, 18.45), (.2, 18.5), (.24, 18.72), (.42, 18.76), (.44, 18.9), (.86, 18.98), (.88, 19.26), (.98, 19.34), (1.04, 19.6), (1.02, 19.68), (0, 19.76)]
ENT = L(ENT, [ENT[i] for i in (0, 1, 5, 6, 7, 11, 13, 15, 17)])
PORCH, HALF = 3.6, 10.75                      # how far the porch comes out, half its width
COLS = [s * a for s in (-1, 1) for a in (2.44, 3.74, 8.70, 10.0)]; DOORS = (-6.2, 0, 6.2); CO = 3.0      # columns, doors, depth of the columns' middle

def arched(m, y, main):
    """Ground floor window with its moulded arch, impost and head on the keystone."""
    h = round_(y, 1.8, 1.35, 4.5); lights(m, h, -.38, y, 1.8, 1.35, 5.4, 'window', 4.5); a = round_(y, 1.8, 1.35, 4.5, L(9, 5))[1:-1]
    if FAR and not main: return
    sweep(m, a, L([(0, -.05), (.34, -.05), (.34, .10), (.27, .13), (.10, .09), (0, .04)], [(0, -.05), (.34, -.05), (.34, .12), (0, .06)]), 'lioz')
    if main: sweep(m, [(y + (q[0] - y) * 1.55, 4.5 + (q[1] - 4.5) * 1.55) for q in a], L([(0, -.02), (.10, -.02), (.10, .10), (0, .06)], [(0, -.02), (.10, -.02), (.05, .10)]), 'lioz')
    for s in (-1, 1): e = y + s * (.9 + .27); box(m, 0, .16, min(e - .36, e + .36), max(e - .36, e + .36), 4.22, 4.5, 'lioz', L(.04, 0)); box(m, 0, .07, e - .27, e + .27, 1.45, 4.22, 'pier')
    box(m, 0, .16, y - 1.1, y + 1.1, 1.10, 1.35, 'lioz', L(.03, 0)); mask(m, y, 5.98, .24)
def mask(m, y, z, r, o=.10):
    if FAR: return box(m, 0, o + .12, y - r * .8, y + r * .8, z - r * 1.3, z + r * 1.2, 'lioz')
    prism(m, [(y - r * .7, z - r * 1.6), (y + r * .7, z - r * 1.6), (y + r * 1.0, z + r * 1.2), (y - r * 1.0, z + r * 1.2)], 0, o, 'lioz', .03); ball(m, (o + .04, y, z), (.12, r * .62, r * .8), 'lioz', 10, 7); ball(m, (o + .15, y, z - r * .1), (.05, r * .12, r * .2), 'lioz', 5, 3)
    for s in (-1, 1): scroll(m, o + .02, y + s * r * .85, z + r * .5, r * .3, 'lioz'); scroll(m, o + .02, y + s * r * .55, z - r * .7, r * .26, 'lioz')
    leaf(m, o, y, z + r * .6, 0, r * 2.2)
def balcony(m, y, w=2.9, d=.95, plain=False):
    if plain: return (box(m, 0, d, y - w / 2, y + w / 2, 7.28, 7.66, 'lioz'), box(m, 0, d - .1, y - w / 2, y + w / 2, 7.66, 8.66, 'lioz', tint=grey(.7)))
    moulding(m, y - w / 2, y + w / 2, 7.28, [(0, 0), (d - .12, 0), (d - .05, .08), (d - .05, .2), (d + .04, .26), (d + .04, .38), (0, .38)]); [console(m, y + s * (w / 2 - .30), 7.28, .95, d - .16) for s in (-1, 1)]
    balustrade(m, y - w / 2, y + w / 2, d - .15, 7.66, 1.0, .235, (y - w / 2 + .17, y + w / 2 - .17), .2, pier_w=.34)
    for s in (-1, 1): box(m, 0, d - .25, y + s * (w / 2 - .12) - .08, y + s * (w / 2 - .12) + .08, 8.5, 8.66, 'lioz', 0, True); FAR or [baluster(m, o, y + s * (w / 2 - .12), 7.8, .7) for o in (.2, .46)]
def upper(m, y, main):
    """Balcony door with its hood on brackets, and the round window above."""
    h = rect(y, 1.56, 7.66, 12.05); lights(m, h, -.38, y, 1.56, 7.66, 12.05); balcony(m, y, plain=FAR and not main)
    if FAR and not main: box(m, 0, .7, y - 1.6, y + 1.6, 13.0, 13.5, 'lioz'); return lights_round(m, circle(y, 15.35, .95, 8), y)
    for a, b, c, d in ((y - 1.08, y - .78, 7.66, 12.05), (y + .78, y + 1.08, 7.66, 12.05), (y - 1.08, y + 1.08, 12.05, 12.36)): box(m, 0, .08, a, b, c, d, 'lioz', L(.03, 0))
    for s in (-1, 1): console(m, y + s * 1.27, 12.92, L(1.15, .9), .50, .24); FAR or [ball(m, (.07, y + s * 1.27, 11.72 - .14 * i), (.07, .08 - .012 * i, .09), 'lioz', 5, 3) for i in range(5)]
    moulding(m, y - 1.62, y + 1.62, 12.92, [(0, 0), (.44, 0), (.5, .08), (.62, .12), (.66, .30), (.74, .36), (.76, .5), (0, .62)]); FAR or (box(m, 0, .10, y - .22, y + .22, 12.45, 12.82, 'lioz', .05), [scroll(m, .06, y + s * .36, 12.62, .09, 'lioz') for s in (-1, 1)])
    c = circle(y, 15.35, .80); lights_round(m, c, y); n = len(c); ring(m, circle(y, 15.35, .80), .02, circle(y, 15.35, 1.0), .10, 'lioz', closed=True); ring(m, circle(y, 15.35, 1.0), .10, circle(y, 15.35, 1.14), 0, 'lioz', closed=True)
    box(m, 0, .16, y - .15, y + .15, 16.32, 16.72, 'lioz', L(.05, 0)); FAR or (leaf(m, .1, y, 16.45, 0, .9), [scroll(m, .08, y + s * .24, 16.45, .10, 'lioz') for s in (-1, 1)])
    if main:
        t = np.linspace(-.12, math.pi + .12, L(27, 7)); g = [(.05, y + 1.42 * math.cos(a), 15.45 + 1.30 * math.sin(a) - (.0 if 0 < a < math.pi else .3)) for a in t]
        if FAR: tube(m, g, .10, 'lioz', 4)
        else: [ball(m, p, (.10, .10, .085), 'lioz', 5, 3) for p in g]; [ball(m, (.05, y + s * 1.42, 15.2 - .15 * i), (.10, .10 - .008 * i, .09), 'lioz', 5, 3) for s in (-1, 1) for i in range(5)]
def lights_round(m, c, y):
    if FAR: return pane(m, c, [], .03, 'glass')
    f = [tuple(q) for q in inset(c, .09)]; pane(m, c, [f], -.25, 'white'); ring(m, f, -.25, f, -.30, 'white', closed=True); pane(m, f, [], -.30, 'glass'); box(m, -.3, -.24, y - .045, y + .045, 14.6, 16.1, 'white')
def bay(m, y0, y1, y, main, kind='window'):
    """Wall from y0 to y1 with the openings of one bay."""
    low = round_(y, 1.8, 1.35 if kind == 'window' else .15, 4.5); mat = 'wall'
    wall(m, y0, y1, -.6, STR, [low], mat, back=None); wall(m, y0, y1, STR, 13.9, [rect(y, 1.56, 7.66, 12.05)], mat, back=None); wall(m, y0, y1, 13.9, CAP1, [circle(y, 15.35, .80)], mat, deep=.3, back=None)
    if kind == 'door': door_side(m, y)
    else: arched(m, y, main)
    upper(m, y, main)
def door_side(m, y):
    h = round_(y, 1.8, .15, 4.5); lights(m, h, -.38, y, 1.8, .15, 5.4, L('window', 'door'), 4.5); a = h[1:-1]; FAR or (sweep(m, a, [(0, -.05), (.34, -.05), (.34, .10), (.27, .13), (.10, .09), (0, .04)], 'lioz'), mask(m, y, 5.98, .24))
def plinth(m, y0, y1, gaps=()):
    e = [y0, *[q for y, w in gaps for q in (y - w, y + w)], y1]
    for a, b in zip(e[::2], e[1::2]): b - a > .1 and moulding(m, a, b, 0, [(.0, -.6), (.17, -.6), (.17, 1.2), (.10, 1.42), (0, 1.46)], 'pier', top=None)
def stringcourse(m, y0, y1): moulding(m, y0, y1, STR, [(0, -.1), (.08, -.1), (.12, 0), (.26, .06), (.30, .24), (0, .32)])
def low_pilaster(m, y, w=1.2, e=0): box(m, 0, .16, y - w / 2, y + w / 2, -.6, STR - .1, 'pier', L(.02, 0)); box(m, 0, .32, y - w / 2 - (.14 if e <= 0 else .16), y + w / 2 + (.14 if e >= 0 else .16), -.6, 1.3, 'pier', L(.06, 0))
def high_pilaster(m, y, w=1.1): box(m, 0, .24, y - w / 2 - .12, y + w / 2 + .12, STR + .3, 8.95, 'lioz', L(.03, 0)); pilaster(m, y, w, 8.95, CAP1, 1.0)
def rustic(m, y0, y1, y, w=1.8):
    """Banded courses beside an arch."""
    if FAR: return
    for i in range(9):
        z = 1.5 + i * .62; e = [y0 + .03, y - w / 2 - .62, y + w / 2 + .62, y1 - .03]
        if z + .56 > 5.6: e = [y0 + .03, y - 1.05, y + 1.05, y1 - .03]
        for a, b in zip(e[::2], e[1::2]): b - a > .15 and box(m, 0, .055, a, b, z, z + .56, 'pier', .025)
def wing(m, c):
    """West front, two bays beside the porch, c = -1 left, 1 right."""
    ys = [C + c * q for q in (13.2, 18.45)]; mid = C + c * 15.85; a, b = sorted((C + c * HALF, mid)); d, e = sorted((mid, C + c * C)); bay(m, a, b, ys[0], True); bay(m, d, e, ys[1], True)
    low_pilaster(m, mid); high_pilaster(m, mid); low_pilaster(m, C + c * (C - .50), 1.32); high_pilaster(m, C + c * (C - .47), 1.26)
    for y in ys: rustic(m, y - 1.95, y + 1.95, y)
    a, b = sorted((C + c * HALF, C + c * C)); plinth(m, a, b, [(y, .0) for y in ()]); stringcourse(m, a, b)
def west(m):
    for c in (-1, 1): wing(m, c)
    # loggia: back wall with three big arched windows, pilasters behind the columns
    y0, y1 = C - HALF, C + HALF
    for k, d in enumerate(DOORS):
        y = C + d; a, b = [(y0, C - 3.1), (C - 3.1, C + 3.1), (C + 3.1, y1)][k]; h = round_(y, 2.5, 7.66, 13.1); wall(m, a, b, 7.4, CAP1, [h], 'wall', back=None); lights(m, h, -.38, y, 2.5, 7.66, 14.35, 'window', 13.1)
        sweep(m, h, L([(0, -.05), (.22, -.05), (.22, .10), (.0, .05)], [(0, -.05), (.22, -.05), (.1, .1)]), 'lioz'); f = round_(y, 3.7, 7.66, 13.1); sweep(m, f, L([(0, -.02), (.16, -.02), (.16, .16), (.05, .12)], [(0, -.02), (.16, -.02), (.1, .16)]), 'lioz')
        if not FAR:
            g = round_(y, 3.14, 7.9, 13.1, 20); s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(g), axis=0).T))]; [ball(m, (.05, np.interp(q, s, [p[0] for p in g]), np.interp(q, s, [p[1] for p in g])), (.09, .11, .11), 'lioz', 5, 3) for q in np.arange(.1, s[-1], .225)]
            [ball(m, (.03, y + s_ * (.4 + .28 * i), 15.55 - .09 * i * i), (.08, .17, .13), 'lioz', 7, 5) for s_ in (-1, 1) for i in range(4)]
        mask(m, y, 14.95, .34, .16)
    for q in COLS: pilaster(m, C + q, .72, 8.0, CAP1, .95, out=.12)
def porch(m):
    y0, y1 = C - HALF, C + HALF; o = PORCH
    for k, d in enumerate(DOORS):      # ground floor
        y = C + d; a, b = [(y0, C - 3.1), (C - 3.1, C + 3.1), (C + 3.1, y1)][k]; h = round_(y, 2.7, -.02, 4.68); wall(m, a, b, -.6, STR, [h], 'pier', o, .55, None); lights(m, h, o - .55, y, 2.7, -.02, 6.03, 'door', 4.68)
        sweep(m, h[1:-1], [(p, o + q) for p, q in L([(0, -.05), (.12, .02), (.36, .02), (.42, .10), (.10, .10), (0, .05)][::1], [(0, -.05), (.4, -.05), (.4, .1), (0, .05)])], 'lioz'); t = Mesh(); mask(t, y, 6.62, .34, .14); m.join(t, (o, 0, 0))
        for s in (-1, 1): box(m, o, o + .16, y + s * 1.62 - .30, y + s * 1.62 + .30, 4.4, 4.68, 'lioz', L(.04, 0))
    for q in COLS: y = C + q; box(m, o, o + .10, y - .48, y + .48, 1.4, 6.35, 'pier', L(.02, 0)); t = Mesh(); console(t, y, 7.28, 1.0, .62, .42); m.join(t, (o, 0, 0))
    for a, b in ((y0, C - 7.85), (C - 4.55, C - 1.65), (C + 1.65, C + 4.55), (C + 7.85, y1)): moulding(m, a, b, 0, [(0, -.6), (.2, -.6), (.2, 1.2), (.12, 1.42), (0, 1.46)], 'pier', o=o, top=None)
    for s, y in ((-1, y0), (1, y1)):      # sides of the ground floor
        n = Mesh(); pane(n, [(0, -.6), (o, -.6), (o, STR), (0, STR)] if s < 0 else [(-o, -.6), (0, -.6), (0, STR), (-o, STR)], [], 0, 'pier'); n.v = [((v if s < 0 else -v), y, z) for _, v, z in n.v]; m.join(n)
    moulding(m, y0 - .55, y1 + .55, 7.28, [(-3.6, 0), (.55, 0), (.6, .1), (.72, .16), (.75, .36), (.72, .4), (-3.6, .4)], o=o); piers = [C + q for q in COLS]
    balustrade(m, y0 - .45, y1 + .45, o + .50, 7.68, 1.05, .24, piers, .24, pier_w=.95)
    for s, y in ((-1, y0 - .38), (1, y1 + .38)): box(m, .1, o + .5, y - .12, y + .12, 7.68, 7.82, 'lioz', 0, True); box(m, .1, o + .5, y - .15, y + .15, 8.6, 8.73, 'lioz', 0, True); [baluster(m, p, y, 7.82, .78) for p in np.arange(.4, o + .3, L(.26, .8))]
    for q in COLS: column(m, CO, C + q)
    # entablature, ceiling, pediment: the porch carries the same mouldings as the wings
    t = o - .15 - .17; prof = [(p - .0, z) for p, z in ENT]; path = [(0, y0 + .25), (t, y0 + .25), (t, y1 - .25), (0, y1 - .25)]; n = Mesh(); skirt(n, path, prof[1:], 'lioz'); m.join(n)
    m.add([(0, y0 + .1, 17.1), (0, y1 - .1, 17.1), (t + .17, y1 - .1, 17.1), (t + .17, y0 + .1, 17.1)], [[0, 1, 2, 3]], 'lioz', tint=grey(.8)); m.add([(-1, y0 - .5, 19.73), (t + 1., y0 - .5, 19.73), (t + 1., y1 + .5, 19.73), (-1, y1 + .5, 19.73)], [[0, 1, 2, 3]], 'dirt')
    if not FAR: [box(m, t + .2, t + .40, y - .06, y + .06, 18.52, 18.71, 'lioz') for y in np.arange(y0 + .2, y1 - .1, .24)]; [box(m, p - .06, p + .06, y0 + .25 - .4, y0 + .25, 18.52, 18.71, 'lioz', 0, True) for p in np.arange(.2, t + .3, .24)]; [box(m, p - .06, p + .06, y1 - .25, y1 + .15, 18.52, 18.71, 'lioz', 0, True) for p in np.arange(.2, t + .3, .24)]
    pediment(m, t, y0 + .25, y1 - .25)
def column(m, o, y):
    box(m, o - .52, o + .52, y - .52, y + .52, 7.66, 8.72, 'lioz', L(.03, 0), True); box(m, o - .56, o + .56, y - .56, y + .56, 8.66, 8.8, 'lioz', L(.02, 0), True)
    if FAR: return (lathe(m, [(.42, 8.8), (.36, 16.2)], (o, y, 0), 'lioz', 8), capital(m, o, y, 16.15, .36, .95))
    box(m, o - .54, o + .54, y - .54, y + .54, 8.8, 8.94, 'lioz', .02, True); lathe(m, [(.53, 8.94), (.56, 9.0), (.53, 9.08), (.46, 9.12), (.45, 9.18), (.49, 9.22), (.49, 9.28), (.43, 9.32), (.415, 9.4), (.415, 11.5), (.395, 13.8), (.36, 16.0), (.39, 16.05), (.39, 16.12), (.35, 16.15)], (o, y, 0), 'lioz', 28); capital(m, o, y, 16.15, .36, .95)
APEX = 23.5
def pediment(m, t, y0, y1):
    """Raking cornice, field and carved group; the roof behind it."""
    half = (y1 - y0) / 2 + 1.0; s = (APEX - 19.72) / half; zf = 19.76; f = t + .02
    pane(m, [(C - half + 1.3, zf - .05), (C + half - 1.3, zf - .05), (C, zf + s * (half - 1.3) - .05)], [], f - .25, 'wall', grey(.9))
    prof = [(-.3, -.62), (.12, -.62), (.16, -.42), (.40, -.38), (.42, -.26), (.84, -.2), (.88, .04), (1.0, .14), (1.03, .32), (-.6, .36)]
    for g in (-1, 1):
        a = [(t + p, C + g * half, 19.72 + z - (0 if z > 0 else 0)) for p, z in prof]; b = [(t + p, C, APEX + z) for p, z in prof]; a, b = (a, b) if g > 0 else (b, a); strip(m, a, b, 'lioz'); m.m[-1] = 'dirt'
        if not FAR:
            for q in np.arange(.8, half - .2, .26): y, z = C + g * (half - q), 19.72 + s * q; box(m, t + .12, t + .32, y - .06, y + .06, z - .60, z - .42, 'lioz')
        m.add([(t + 1., C + g * half, 20.06), (-9., C + g * half, 20.06), (-9., C, APEX + .34), (t + 1., C, APEX + .34)], [[0, 1, 2, 3][::g]], 'dirt', tint=grey(.8))
    for g in (-1, 1): box(m, .2, 1.5, C + g * 9.4 - 1.25, C + g * 9.4 + 1.25, 19.7, 22.05, 'lioz', L(.05, 0), True); box(m, .1, 1.6, C + g * 9.4 - 1.35, C + g * 9.4 + 1.35, 21.8, 22.05, 'dirt', 0, True)
    figures(m, f - .25, zf, s, half - 1.3); tube(m, [(-1.0, C, 23), (-1.0, C, 32)], .07, 'white', L(8, 4))
def figures(m, o, z, s, w):
    """The arms of the city between two standing women, and people of the crafts, sciences and river that crouch lower towards the ends. shortcut: smooth bodies out of simple shapes, good from the square; carve them if the walk ever goes up there."""
    r = np.random.default_rng(3); q = Mesh(); k = 'lioz'
    if FAR:
        for y in np.linspace(-w * .72, w * .72, 9): h = min(s * (w - abs(y)) * .82, 2.4); box(m, o, o + .3, C + y - .55, C + y + .55, z, z + h, k, .1, tint=grey(.9))
        return
    P = lambda *a: np.array(a, float); limb = lambda a, b, ra, rb: tube(q, [a, a * .5 + b * .5 + P(.03, 0, 0), b], [ra, (ra + rb) * .55, rb], k, 8, True)
    def person(y, h, lean, seat):
        """h: height of the head; lean: how far the body lies towards that side; seat: 0 stands, 1 sits, 2 lies."""
        hip = P(.20, y, z + (h * .52 if not seat else .32 if seat == 1 else .22)); sh = hip + P(.05, lean * (.18 if seat < 2 else .55), h * .33 if seat < 2 else .42); head = sh + P(.05, lean * .08, .33)
        limb(hip, sh, .20, .21); ball(q, sh, (.17, .27, .16), k, 10, 7); ball(q, head, (.13, .125, .16), k, 10, 8); ball(q, head + P(-.03, 0, .05), (.15, .15, .15), k, 8, 6)
        d = -1 if lean > 0 else 1
        for e in (-1, 1):
            if seat: knee = hip + P(.20 + .05 * e, d * (.45 if seat == 1 else .65), .16 + .14 * (e > 0)); foot = P(.24, knee[1] + d * (.12 if seat == 1 else .6), z + .08)
            else: knee = P(.27 + .04 * e, y + .13 * e, z + h * .27); foot = P(.26, y + .15 * e, z + .05)
            limb(hip + P(0, .08 * e, 0), knee, .16, .115); limb(knee, foot, .11, .07); el = sh + P(.10, e * .33, -.22 + .1 * r.uniform()); limb(sh + P(0, e * .2, 0), el, .085, .07); limb(el, el + P(.12, e * r.uniform(-.25, .25), r.uniform(-.18, .22)), .07, .05)
        for i in range(5): a = hip + P(.12, (i - 2) * .10, .05); limb(a, P(.22 + .05 * r.uniform(), a[1] + (d * .5 if seat else 0) + .1 * r.uniform(-1, 1), z + .05), .075, .10)
    for y, h, lean, seat in ((-.98, 2.75, .2, 0), (.98, 2.75, -.2, 0), (-1.75, 2.35, -.2, 0), (1.75, 2.35, .2, 0), (-2.3, 1.75, .5, 1), (2.3, 1.75, -.5, 1), (-2.95, 2.1, .3, 0), (2.95, 2.1, -.3, 0), (-3.6, 1.6, .5, 1), (3.6, 1.6, -.5, 1), (-4.3, 1.75, .3, 0), (4.3, 1.75, -.3, 0),
                             (-4.95, 1.25, .7, 1), (4.95, 1.25, -.7, 1), (-5.7, 1.3, .5, 1), (5.7, 1.3, -.5, 1), (-6.7, .8, 1, 2), (6.7, .8, -1, 2)): person(y, h, lean, seat)
    for y in np.arange(-6.8, 6.9, .42): ball(q, (.05, y, z + .25 * s * (w - abs(y))), (.17, .34, .28 * s * (w - abs(y))), k, 8, 6)      # cloth and gear between them
    for y in (-7.9, 7.9, -7.5, 7.5): ball(q, (.14, y, z + .16), (.16, .3, .18), k, 8, 6)
    prism(q, [(a, c + z) for a, c in ((-.52, .75), (-.3, .52), (0, .42), (.3, .52), (.52, .75), (.55, 1.8), (-.55, 1.8))], 0, .42, k, .06)
    prism(q, [(b, c + z) for b, c in ((-.38, .85), (0, .62), (.38, .85), (.40, 1.68), (-.40, 1.68))], .3, .47, k, .03); box(q, .4, .52, -.25, .25, z + .95, z + 1.1, k, .02); box(q, .4, .5, -.03, .03, z + 1.1, z + 1.55, k)      # the ship of Lisbon
    for i in range(5): w_ = (i - 2) * .22; box(q, .05, .42, w_ - .08, w_ + .08, z + 1.95, z + 2.45, k, .02, True)
    box(q, .0, .45, -.55, .55, z + 1.82, z + 2.02, k, .03, True)
    if hasattr(K.bpy, 'data'): q = K.fuse(q, .05, 24000, .55, 2)      # one skin; quick.py has no Blender and shows the simple shapes
    m.join(q, (o, C, 0))
def side(m, length, doors=()):
    """North, south and east front: nine bays, the outer two on each side between pilasters."""
    c = length / 2; p = 4.72; ys = [c + k * p for k in range(-4, 5)]; e = [0, *[(a + b) / 2 for a, b in zip(ys, ys[1:])], length]
    for i, y in enumerate(ys): bay(m, e[i], e[i + 1], y, False, 'door' if i in doors else 'window'); 2 <= i <= 6 and rustic(m, e[i], e[i + 1], y)
    for y in (e[1], e[2], e[7], e[8]): low_pilaster(m, y, 1.1); high_pilaster(m, y, 1.0)
    for y in (.50, length - .50): low_pilaster(m, y, 1.32); high_pilaster(m, y, 1.26)
    plinth(m, 0, length, [(ys[i], .92) for i in doors]); stringcourse(m, 0, length)
def top(m):
    """Cornice, balustrade, roofs and dome."""
    corner(m, RING, 0, ENT)
    def inner(d): p = np.array(RING); return [tuple(q) for q in inset(p, d)]
    a, b = inner(-1.0), inner(1.4); m.add([(*q, 19.77) for q in a] + [(*q, 19.77) for q in b], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'dirt')
    for (p, q), piers in (((SW, SE), 1), ((SE, NE), 1), ((NE, NW), 1)): n = Mesh(); l = math.dist(p, q); balustrade(n, .1, l - .1, -.32, 19.76, 1.28, .27, [.45, *[l / 2 + k * 4.72 for k in (-3.5, -2.5, -1.2, 0, 1.2, 2.5, 3.5)], l - .45], .32, pier_w=.7); stand(m, n, p, q)
    n = Mesh(); [balustrade(n, y0, y1, -.32, 19.76, 1.28, .27, ps, .32, pier_w=.75) for y0, y1, ps in ((.1, C - 10.6, (.48, C - 15.85)), (C + 10.6, MAIN - .1, (C + 15.85, MAIN - .48)))]; stand(m, n, NW, SW)
    w = 'roof'; g = inner(1.2); h = inner(9.5); m.add([(*q, 19.8) for q in g] + [(*q, 21.3) for q in h], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7]], w)
    slab_ = lambda x0, x1, y0, y1, z0, z1, mat='roof': box(m, x0, x1, y0, y1, z0, z1, mat, 0, True); slab_(-112, -103, -630, -598, 20, 23.2); slab_(-130.4, -116.2, -621.2, -606.8, 21, 22.3)
    x, y = -123.3, -614.0; k = L(48, 14); lathe(m, [(6.9, 22.2), (6.9, 23.0), (7.05, 23.05), (6.9, 23.3), (6.6, 25.0), (5.9, 26.8), (4.7, 28.4), (3.2, 29.4), (2.1, 29.75), (1.75, 29.8)], (x, y, 0), 'dome', k)
    lathe(m, [(2.0, 29.7), (2.0, 29.95), (1.55, 29.95), (1.55, 30.4)], (x, y, 0), 'dome', k // 2); lathe(m, [(1.5, 30.4), (1.5, 31.9)], (x, y, 0), 'glass', k // 2); lathe(m, [(1.75, 31.85), (1.8, 32.05), (1.55, 32.15), (1.4, 32.9), (.95, 33.5), (.3, 33.9), (.1, 34.1), (.05, 36.5), (.01, 36.6)], (x, y, 0), 'dome', k // 2)
    if FAR: return
    for i in range(24): a = i * math.tau / 24; r = lambda q: (x + q[0] * math.cos(a), y + q[0] * math.sin(a), q[1]); tube(m, [r(q) for q in ((6.92, 23.2), (6.63, 25.0), (5.93, 26.8), (4.73, 28.4), (3.2, 29.44))], .05, 'dome', 4)
    for i in range(12): a = i * math.tau / 12; tube(m, [(x + 1.53 * math.cos(a), y + 1.53 * math.sin(a), z) for z in (30.3, 32)], .05, 'dome', 4)
    for i in range(8):      # round dormers
        a = (i + .5) * math.tau / 8; n = Mesh(); q = circle(0, 24.4, .85, 18); [ring(n, q, 0, q, -1.4, 'dome', closed=True), pane(n, q, [], -.08, 'glass'), ring(n, q, .02, circle(0, 24.4, 1.02, 18), .02, 'dome', closed=True)]; R = 7.2; p = (x + R * math.cos(a), y + R * math.sin(a)); stand(m, n, p, (p[0] - math.sin(a), p[1] + math.cos(a)))
def build(m):
    t = Mesh()
    for fn, a, b, *arg in ((west, NW, SW), (porch, NW, SW), (side, SW, SE, SIDE, (3, 4, 5)), (side, SE, NE, MAIN, ()), (side, NE, NW, SIDE, (3, 4, 5))): q = Mesh(); fn(q, *arg); stand(t, q, a, b)
    top(t); m.join(t, (0, 0, B))
