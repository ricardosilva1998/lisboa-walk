# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The long wing: bays, buttresses, end bays, four turrets, middle pavilion, the blocks behind. Measures from cams.py (photos 952, 013, 682), laser for roofs."""
import math
import numpy as np
from kit import *
E0, EP, W0, WP = 16.50, 6.71, -17.38, 6.82                           # buttresses: first one and pitch, east and west of the pavilion
P = 6.77
TOP, FOOT, CORN = 10.70, 9.69, 9.26                                  # parapet top, parapet foot, foot of the cornice
STONE = 'ashlar'
def cornice(m, y0, y1, o=0., z=CORN, h=.43, mat='dressed', tint=WHITE):
    run(m, [(o, z), (o + .05, z), (o + .07, z + .10), (o + .16, z + .16), (o + .16, z + .22), (o + .26, z + h - .06), (o + .26, z + h), (o - .2, z + h)] if not FAR else [(o, z), (o + .2, z + h), (o - .2, z + h)], y0, y1, mat, tint, 1.6 if not FAR else 99)
    if not FAR:
        for y in np.arange(y0 + .25, y1 - .1, .50): [leaf(m, o + .13, y, z + .17, a, .38, mat, tint) for a in (.75, 2.35, 3.95, 5.5)]; ball(m, (o + .15, y, z + .19), (.05, .05, .05), mat, 6, 4, tint)      # a flower of four leaves every half metre (photo 682)
HONEY, LEAD = (.90, .81, .66), (.34, .38, .31)
def tracery(m, c, w, z0, zs, za, o, light, tint=HONEY, star=8):
    """Two pointed lights under a pierced wheel, with glass in the corners between them (photo 682)."""
    lw = w / 2 - .34; r = .44; zo = za - .74; line = ogive(c, w, z0, zs, za); h = [ogive(c + s * (w / 4 + .02), lw, z0 + .001, zs, za - .80, L(16, 3)) for s in (-1, 1)]
    corner = [] if FAR else [ccw([(c + s * a, za - b) for a, b in q]) for s in (-1, 1) for q in ([(.66, .47), (.95, .70), (.69, .85)],)] + [ccw([(c - .13, za - 1.38), (c + .13, za - 1.38), (c, za - 1.66)])]
    slab(m, line, [*h, circle(c, zo, r, L(20, 6)), *corner], o - .30, o, 'dressed', tint, back=FAR is False)
    if FAR: return
    for q in h: sweep(m, q, [(0, o-.05), (.07, o-.05), (.05, o+.035), (.01, o+.035)], 'dressed', tint)
    for q in corner: sweep(m, q, [(0, o-.05), (.05, o-.05), (.03, o+.025), (0, o+.025)], 'dressed', tint, True)
    sweep(m, circle(c, zo, r, 32), [(-.02, o-.16), (.12, o-.16), (.09, o+.05), (0, o+.06)], 'dressed', tint, True); sweep(m, circle(c, zo, .265, 24), [(-.026, o-.13), (.026, o-.13), (.022, o-.01), (-.022, o-.01)], 'dressed', tint, True)
    for a in np.arange(star) * math.tau / star: plank(m, [(c + .05 * math.cos(a), zo + .05 * math.sin(a)), (c + .245 * math.cos(a), zo + .245 * math.sin(a))], .030, o - .11, o - .06, 'dressed', tint)
    for a in np.arange(12) * math.tau / 12: plank(m, [(c + q * math.cos(a), zo + q * math.sin(a)) for q in (.285, r - .015)], .034, o - .125, o - .07, 'dressed', tint)
    for q in (circle(c, zo, r + .01, 20), *corner): pane(m, q, [], o - .17, light)      # glass close behind the openings, or their deep sides fill them from below
    ball(m, (o - .06, c, zo), (.05, .065, .065), 'dressed', 8, 5, tint); lathe(m, [(.13, 0), (.13, .12), (.085, .2), (.085, zs - z0 - .42), (.12, zs - z0 - .36), (.10, zs - z0 - .30), (.15, zs - z0 - .16), (.15, zs - z0 - .10)], (o - .03, c, z0), 'dressed', 8)
def bars(m, y0, y1, z0, z1, o, n=1, rails=(), r=.02, mat='iron', tint=WHITE):
    if FAR: return
    for i in range(1, n + 1): y = y0 + (y1 - y0) * i / (n + 1); box(m, o, o + 2 * r, y - r, y + r, z0, z1, mat, tint=tint)
    for z in rails: box(m, o, o + 2.4 * r, y0, y1, z - r, z + r, mat, tint=tint)
def arcade(m, c=0., tint=WHITE, light='glass'):
    """Pointed arch of the ground floor; returns the hole."""
    FULL[0] = True; h = opening(m, c, 4.29, -4.93, -2.28, -.06, [(0, .43), (-.10, .36), (-.12, .26), (-.26, .20), (-.28, .10), (-.55, 0)], 'dressed', None, .31, (.99, .94, .84) if tint == WHITE else tint)
    tracery(m, c, 4.29, -4.95, -2.28, -.06, -.42, light); pane(m, ogive(c, 4.29, -4.95, -2.28, -.06), [], -.74, light, WHITE)
    for s in (-1, 1): bars(m, c + s * 1.0925 - .90, c + s * 1.0925 + .90, -4.95, -.89, -.735, 1, (-2.24,), .016, 'dressed', LEAD)      # close to the glass, or they seem to run on over the reveal
    hood(m, c, 4.29, -2.28, -.06, .43, .06, .09, tint=tint); FULL[0] = False
    if not FAR:
        for s in (-1, 1):                                            # thin wall shafts with rings beside the opening
            for g, o in ((.33, -.05), (.14, -.24)): y = c + s * (2.145 + g); lathe(m, [(.12, 0), (.12, .16), (.08, .24), (.10, .30), (.055, .36), (.055, 2.3), (.09, 2.34), (.075, 2.40), (.13, 2.58), (.13, 2.64)], (o, y, -4.93), 'dressed', 8, tint)
        run(m, [(0, -5.32), (.10, -5.30), (.10, -5.22), (0, -5.12)], c - 2.5, c + 2.5, 'dressed', tint)
    return h
def window(m, c=0., tint=WHITE, lit=False):
    """Upper window: red casement under a leafy hood on twisted shafts."""
    w, z0, zs, za = 1.42, 4.18, 6.79, 7.50; h = opening(m, c, w, z0, zs, za, [(0, .22), (-.10, .18), (-.12, .08), (-.32, 0)], 'dressed', None, .12, tint); a = round_arch(c, w, z0, zs)
    if FAR:
        pane(m, a, [], -.26, 'red', (.16, .05, .045))
        for s in (-1, 1): m.add([(-.24, c + s * .37 - .24, 4.3), (-.24, c + s * .37 + .24, 4.3), (-.24, c + s * .37 + .24, 6.6), (-.24, c + s * .37 - .24, 6.6)], [[0, 1, 2, 3]], 'white', tint=(.30, .32, .33))
    else:
        fan = lambda s, g=0.: ccw([(c + s * (.08 + g), 6.72 + g), *[(c + s * (.08 + g + (.52 - 2.2 * g) * math.cos(t)), 6.72 + g + (.60 - 2.2 * g) * math.sin(t)) for t in np.linspace(.0, 1.57, 7)]])
        slab(m, a, [rect(c + s * .355 - .265, c + s * .355 + .265, 4.30, 6.44) for s in (-1, 1)], -.34, -.26, 'red')
        for s in (-1, 1):                                            # quarter fans: red boards in white frames; below, a cream blind behind the middle panes
            slab(m, fan(s), [fan(s, .055)], -.26, -.235, 'white', back=False); y = c + s * .355; k = min(3, int(abs(c) * 7 + 2 + s) % 4)
            for j, (za_, zb_) in enumerate(((4.30, 4.62), (4.62, 5.92 - .1 * k), (5.92 - .1 * k, 6.44))): m.add([(-.325, y - .265, za_), (-.325, y + .265, za_), (-.325, y + .265, zb_), (-.325, y - .265, zb_)], [[0, 1, 2, 3]], 'dressed' if j == 1 else 'glass', tint=(.56, .53, .46) if j == 1 else WHITE)
        for s in (-1, 1):
            y = c + s * .355; slab(m, rect(y - .265, y + .265, 4.30, 6.44), [rect(y - .185, y + .185, 4.38 + j * .505, 4.38 + j * .505 + .465) for j in range(4)], -.32, -.27, 'white', back=False)
        hood(m, c, w, zs, za, .24, .055, .10, tint=tint); hood(m, c, w, zs, za, .42, .07, .14, tint=tint)
        for t in (.25, .72, math.pi - .72, math.pi - .25): curled(m, .05, c + 1.20 * math.cos(t), zs + 1.12 * math.sin(t), .17, tint)
        for t in np.linspace(-.35, math.pi + .35, 15): ball(m, (.03, c + .84 * math.cos(t), zs + .83 * math.sin(t) - (.3 * abs(t - 1.57) if not 0 < t < 3.14 else 0)), (.045, .06, .05), 'dressed', 6, 4, tint)      # beads and buds in the hollow of the frame
        for s in (-1, 1): curled(m, .05, c + s * .27, 7.90, .23, tint)
        for s in (-1, 1):
            rope(m, [(.05, c + s * 1.12, 4.12), (.05, c + s * 1.12, 6.52)], .075, 'dressed', tint); lathe(m, [(.02, -.34), (.09, -.20), (.12, -.02), (.12, .06)], (.05, c + s * 1.12, 4.06), 'dressed', 8, tint); lathe(m, [(.08, 0), (.14, .14), (.14, .20)], (.05, c + s * 1.12, 6.50), 'dressed', 8, tint)
            lathe(m, [(.02, -.40), (.08, -.24), (.13, -.04), (.13, .04), (.055, .10), (.055, 1.2), (.09, 1.25), (.055, 1.3), (.055, 2.45), (.12, 2.54), (.12, 2.60), (.06, 2.66), (.06, 3.05), (.10, 3.12), (.05, 3.2), (.04, 3.5), (.09, 3.62), (.02, 3.84)], (.04, c + s * 1.44, 4.08), 'dressed', 7, tint)
            for q, k_ in ((4.9, .3), (5.9, .3), (6.72, .55), (7.18, .6)): leaf(m, .06, c + s * 1.44, q, 0, k_, 'dressed', tint)
        run(m, [(0, 3.86), (.09, 3.92), (.09, 4.10), (0, 4.16)], c - 1.56, c + 1.56, 'dressed', tint)
    finial(m, .05, c, 7.92, .86, 'dressed', tint)
    return h
def bay(m):
    """One bay between two buttresses, y from -P/2 to P/2."""
    h = [arcade(m), window(m)]; y0, y1 = -P / 2, P / 2; stains = L(WHITE, WHITE)
    if FAR: slab(m, rect(y0, y1, G, 2.2), h[:1], -.5, 0, STONE, back=False); slab(m, rect(y0, y1, 2.2, 8.3), h[1:], -.5, 0, STONE, back=False); slab(m, rect(y0, y1, 8.3, CORN), [], -.5, 0, STONE, (.62, .61, .60), back=False)
    else: slab(m, rect(y0, y1, G - .3, FOOT), h, -.5, 0, STONE, back=False)
    strings(m, y0, y1); cornice(m, y0, y1); rail(m, y0, y1, FOOT, TOP, .12, .2)
def strings(m, y0, y1, o=0.):
    if FAR: run(m, [(o, 2.02), (o + .16, 2.35), (o + .16, 2.75), (o, 2.82)], y0, y1, 'dressed', (.80, .79, .78), 99); return
    run(m, [(o, 2.0), (o + .06, 2.06), (o + .16, 2.34), (o + .16, 2.42), (o, 2.46)], y0, y1, 'dressed'); rope(m, [(o + .06, y0, 2.60), (o + .06, y1, 2.60)], .13)
def buttress(m, tall=1.):
    """y = 0 in the middle."""
    if FAR:
        for w, o, a, b, t in ((.95, 1.30, G, -.22, WHITE), (.85, 1.0, -.22, 3.0, (.86, .85, .84)), (.83, .75, 3.0, 9.6, (.80, .79, .78)), (.83, .75, 9.6, 10.75, WHITE)): column(m, square(w, o, 0), a, b, STONE, t, a < 0 or b > 10)
        loft(m, .33, 0, [(.42, 0), (.03, 2.05)], 10.75, 4, .5, 'dressed'); return
    column(m, square(1.10, 1.42), G - .3, -5.45, STONE); column(m, square(1.10, 1.42), -5.45, -5.33, 'dressed', pts1=square(.95, 1.30)); column(m, square(.95, 1.30), -5.45, -.80, STONE, top=False)
    column(m, square(.95, 1.30), -.80, -.62, 'dressed', pts1=square(1.09, 1.42)); column(m, square(1.09, 1.42), -.62, -.12, 'dressed', pts1=half_oct(.85, 1.0)); column(m, half_oct(.85, 1.0), -.20, 2.72, STONE, top=False)
    column(m, half_oct(.85, 1.0), 2.72, 2.80, 'dressed', pts1=half_oct(.89, 1.03)); column(m, half_oct(.89, 1.03), 2.80, 3.16, 'dressed', pts1=half_oct(.83, .75)); column(m, half_oct(.83, .75), 3.0, 10.45, STONE, top=False)
    for z0, z1, a, b in ((10.45, 10.60, 0, .13), (10.60, 10.74, .13, .13), (10.74, 10.95, .13, -.05)): column(m, half_oct(.83 + 2 * a, .75 + a, -.35 - a), z0, z1, 'dressed', pts1=half_oct(.83 + 2 * b, .75 + b, -.35 - b))
    loft(m, .22, 0, [(.44, 0), (.44, .06), (.38, .12)], 10.92, 8, .5); spiral(m, .22, 0, 11.03, .40, 1.72, leafy=False); ball(m, (.22, 0, 12.76), (.05, .05, .06), 'worn', 6, 5); gargoyle(m, .72, 0, 9.62)
def gargoyle(m, o, y, z, k=1., tint=(.72, .71, .69)):
    """Water spout as a crouching beast."""
    if FAR: return
    tube(m, [(o - .1, y, z), (o + .18 * k, y, z + .03), (o + .42 * k, y, z + .02), (o + .60 * k, y, z + .06)], [.13 * k, .12 * k, .085 * k, .06 * k], 'worn', 7, True, tint); ball(m, (o + .62 * k, y, z + .10), (.13 * k, .09 * k, .09 * k), 'worn', 8, 6, tint); ball(m, (o + .74 * k, y, z + .06), (.07 * k, .055 * k, .045 * k), 'worn', 6, 5, tint)
    for s in (-1, 1): ball(m, (o + .56 * k, y + s * .07 * k, z + .19 * k), (.03, .03, .05), 'worn', 5, 4, tint); tube(m, [(o + .05, y + s * .10 * k, z), (o + .22 * k, y + s * .15 * k, z - .07), (o + .30 * k, y + s * .13 * k, z - .17)], [.05, .045, .035], 'worn', 5, True, tint)
def balcony(m, y0, y1, z0, z1, o, tint=WHITE):
    run(m, [(0, z0 - .42), (.10, z0 - .40), (o - .16, z0 - .12), (o - .16, z0 - .04), (o + .03, z0), (o + .03, z0 + .10), (0, z0 + .10)] if not FAR else [(0, z0 - .3), (o, z0), (o, z0 + .1), (0, z0 + .1)], y0, y1, 'dressed', tint, 99)
    if FAR: slab(m, rect(y0, y1, z0 + .1, z1), [], o - .14, o, 'dressed', (.82, .81, .80)); [block(m, 0, o, *(q, q + .14), z0 + .1, z1, 'dressed', tint, True) for q in (y0, y1 - .14)]; return
    lattice(m, y0, y1, z0 + .10, z1, o - .02, .13, tint)
    for q in (y0 + .06, y1 - .06): t = Mesh(); lattice(t, 0, o - .1, z0 + .10, z1, 0, .13, tint); t.v = [(b, q + a + .065, c) for a, b, c in t.v]; t.f = [f[::-1] for f in t.f]; m.join(t)
    for q in np.linspace(y0 + .45, y1 - .45, 3): loft(m, .16, q, [(.05, -.75), (.12, -.62), (.15, -.40), (.26, -.12), (.28, 0)], z0 - .02, 8, .5, 'dressed', tint)
def lattice(m, y0, y1, z0, z1, o, t=.12, tint=WHITE, unit=.36):
    """Balcony front: crossed bars between two rails (photo 013)."""
    box(m, o - t, o + .02, y0, y1, z0, z0 + .10, 'dressed', .02, True, tint); box(m, o - t - .03, o + .05, y0, y1, z1 - .13, z1, 'dressed', .03, True, tint); n = max(1, round((y1 - y0) / unit)); w = (y1 - y0) / n; a, b = z0 + .10, z1 - .13
    for i in range(n): y = y0 + i * w; plank(m, [(y, a), (y + w / 2, (a + b) / 2), (y + w, b)], .06, o - t + .02, o - .01, 'dressed', tint); plank(m, [(y, b), (y + w / 2, (a + b) / 2), (y + w, a)], .06, o - t + .03, o - .02, 'dressed', tint); plank(m, [(y + w / 2, a), (y + w / 2, b)], .05, o - t + .03, o - .03, 'dressed', tint)
def end_bay(m):
    """Between the last buttress and a turret: carved double door, balcony, double window. y = 0 on the axis."""
    y0, y1 = -3.2, 3.2; w = 2.54; zs = -3.05
    d = opening(m, 0, w, -5.55, zs, zs + w / 2, [(0, .84), (-.08, .80), (-.10, .66), (-.24, .60), (-.26, .44), (-.40, .38), (-.42, .20), (-.60, 0)], 'dressed', None, .12, shade=[1, .9, 1, .85, 1, .85, .9])
    slab(m, round_arch(0, w, -5.55, zs), [round_arch(s * .66, 1.02, -5.545, -2.62, L(7, 3)) for s in (-1, 1)], -.72, -.58, 'carved', HONEY, back=False); pane(m, round_arch(0, w, -5.55, zs), [], -.80, 'glass')
    q = opening(m, 0, 2.60, 3.45, 6.20, 7.50, [(0, .84), (-.08, .80), (-.10, .62), (-.26, .56), (-.28, .30), (-.42, .20), (-.50, 0)], 'dressed', None, .05, shade=[1, .9, 1, .85, 1, .9])
    slab(m, round_arch(0, 2.6, 3.45, 6.20), [round_arch(s * .68, 1.12, 3.46, 6.13, L(7, 3)) for s in (-1, 1)], -.60, -.46, 'dressed', HONEY, back=False)
    for s in (-1, 1):
        if FAR: pane(m, round_arch(s * .68, 1.12, 3.46, 6.13, 3), [], -.62, 'red', (.16, .05, .045)); m.add([(-.61, s * .68 - .34, 3.75), (-.61, s * .68 + .34, 3.75), (-.61, s * .68 + .34, 6.0), (-.61, s * .68 - .34, 6.0)], [[0, 1, 2, 3]], 'white', tint=(.30, .32, .33)); continue
        c = s * .68; fan = lambda g: ccw([(c - .44 + g, 6.06 + g), (c + .44 - g, 6.06 + g), *[(c + (.44 - g) * math.cos(t), 6.10 + g + (.44 - 1.6 * g) * math.sin(t)) for t in np.linspace(0, math.pi, 11)[1:-1]]])
        slab(m, round_arch(c, 1.12, 3.46, 6.13), [rect(c - .44, c + .44, 3.57, 5.90)], -.66, -.58, 'red'); slab(m, fan(0), [fan(.05)], -.58, -.555, 'white', back=False); pane(m, rect(c - .44, c + .44, 3.57, 5.90), [], -.65, 'glass')
        pane(m, rect(c - .44, c + .44, 4.75, 5.90), [], -.648, 'dressed', (.56, .53, .46)); slab(m, rect(c - .44, c + .44, 3.57, 5.90), [rect(c - .39 + i * .40, c - .39 + i * .40 + .37, 3.63 + j * .565, 3.63 + j * .565 + .52) for i in range(2) for j in range(4)], -.64, -.60, 'white', back=False)
    slab(m, rect(y0, y1, G - L(.3, 0), L(FOOT, CORN)), [d, q], -.5, 0, STONE, back=False); balcony(m, -2.25, 2.25, 2.62, 3.66, .72); cornice(m, y0, y1); rail(m, y0, y1, FOOT, TOP, .12, .2)
    if not FAR:
        hood(m, 0, w, zs, zs + w / 2, .86, .06, .10); hood(m, 0, 2.6, 5.62, 6.92, .86, .06, .10)
        for r_, z_, o in ((1.98, zs, -.09), (1.98, 5.62, -.09)):       # leaves lying in the hollow of both arches
            for t in np.linspace(.08, math.pi - .08, 21): leaf(m, o, r_ * math.cos(t), z_ + r_ * math.sin(t), 0, .42, 'dressed')
        for z0_, h_ in ((-5.55, 2.5), (3.3, 2.3)):
            for s in (-1, 1):
                for g, o in ((.72, .02), (.50, -.17), (.28, -.34)): lathe(m, [(.13, 0), (.13, .14), (.085, .22), (.10, .28), (.06, .34), (.06, h_ - .34), (.10, h_ - .28), (.08, h_ - .22), (.14, h_ - .04), (.14, h_ + .02)], (o, s * (1.28 + g), z0_), 'dressed', 8)
            lathe(m, [(.12, 0), (.12, .14), (.08, .2), (.08, h_ - .4), (.13, h_ - .1), (.13, h_)], (-.52, 0, z0_), 'dressed', 8)
        for s in (-1, 1): rope(m, [(.04, s * 2.62, 3.4), (.04, s * 2.62, 8.6)], .06)
def turret(m):
    """Eight-sided stair turret; centre at 0, 0, one face to the south. Works in plan coordinates."""
    n = 8; ap = 1.95; r = ap / math.cos(math.pi / 8); A = (np.arange(8) + .5) * math.pi / 4
    if FAR:
        loft(m, 0, 0, [(r * 1.06, 0), (r * 1.06, 5.1), (r, 5.4), (r, 17.9), (r * 1.09, 18.2), (r, 18.5), (r, 23.0), (r * 1.17, 24.1), (r * 1.10, 24.3), (r * 1.10, 26.6)], G, 8, .5, STONE)
        loft(m, 0, 0, [(r * .86, 0), (.10, 7.5)], 20.6, 8, .5, 'dressed', (.84, .83, .81)); loft(m, 0, 0, [(.06, 0), (.30, .7), (.06, 1.1), (.22, 1.7), (.02, 2.1)], 28.1, 4, .5, 'dressed')
        for a in A: x, y = r * 1.10 * math.cos(a), r * 1.10 * math.sin(a); loft(m, x, y, [(.20, 0), (.20, 2.6), (.02, 4.2)], 18.4, 4, .5, 'dressed')
        for k in range(8): w = k * math.pi / 4; t = Mesh(); pane(t, round_arch(0, .55, 13.3, 15.15, 2), [], ap + .01, 'glass', (.03, .03, .035)); out(m, t, (0, 0), math.degrees(w))
        return
    loft(m, 0, 0, [(r * 1.07, -.3), (r * 1.07, .45), (r * 1.02, .55), (r * 1.02, 5.0), (r, 5.2), (r, 17.95)], G, 8, .5, STONE)      # shaft up to z 12, slim (photos 280, 683)
    for a in A:                                                       # thin round shafts up the corners: beaked foot, a twisted length, small rings
        q = (r * 1.02 * math.cos(a), r * 1.02 * math.sin(a)); loft(m, *q, [(.34, -.3), (.34, .55), (.29, .65), (.29, 4.85), (.34, 4.95), (.34, 5.10), (.17, 5.6)], G, 6, .5, STONE); lathe(m, [(.17, 5.0), (.17, 17.95)], (*q, G), STONE, 10)
        rope(m, [(*q, 4.72), (*q, 6.35)], .18)
        for z, k in ((4.55, 1.), (6.32, 1.), (11.9, .9)): lathe(m, [(.18, 0), (.24 * k, .07), (.24 * k, .15), (.17, .28)], (*q, z), 'dressed', 10)
    loft(m, 0, 0, [(r, 0), (r * 1.04, .08), (r * 1.04, .18), (r, .3), (r * 1.04, .42), (r * 1.04, .5), (r, .62)], 11.95, 8, .5, 'dressed')
    loft(m, 0, 0, [(r, 0), (r * 1.05, .1), (r * 1.05, .2), (r * .7, .25)], 12.35, 8, .5, 'dressed')
    loft(m, 0, 0, [(r * .9, 0), (r, .05), (r * 1.05, .2), (r * 1.05, .4), (r * 1.10, .6), (r * 1.10, .75), (r * .9, .8)], 17.35, 8, .5, 'dressed')      # cornice over the arched stage
    loft(m, 0, 0, [(r * .91, 0), (r * .91, 2.0), (r * 1.0, 2.15), (r * 1.0, 2.3), (r * .8, 2.35)], 18.1, 8, .5, STONE)      # storey of the shields
    s = ap * math.tan(math.pi / 8)
    for k in range(8):
        t = Mesh(); w = opening(t, 0, .54, 13.4, 15.26, 15.53, [(0, .20), (-.08, .15), (-.12, .06), (-.40, 0)], 'dressed', 'glass', .1, shade=[1, .8, .7]); slab(t, rect(-s, s, 12.5, 17.4), [w], -.45, 0, STONE, back=False)      # one tall opening a face
        hood(t, 0, .54, 15.26, 15.53, .22, .05, .09); finial(t, .06, 0, 15.75, .95); run(t, [(0, 13.12), (.07, 13.18), (.09, 13.30), (0, 13.38)], -.52, .52, 'dressed')
        for y in (-1, 1): lathe(t, [(.07, 0), (.045, .1), (.045, 1.95), (.08, 2.05), (.08, 2.15), (.02, 2.5)], (.02, y * .50, 13.35), 'dressed', 8)
        for y in np.linspace(-.6, .6, 6): t.join(_corbel(), (0, y, 16.95))
        t.v = [(o + ap, y, z) for o, y, z in t.v]; out(m, t, (0, 0), 45 * k)
        t = Mesh(); f = ap * .91
        for y0, y1, z0, z1 in ((-.55, .55, 18.45, 18.55), (-.55, .55, 19.75, 19.85), (-.55, -.45, 18.55, 19.75), (.45, .55, 18.55, 19.75)): box(t, f - .02, f + .08, y0, y1, z0, z1, 'dressed', .015)
        shield(t, f + .03, 0, 19.15, .95); [arch_crest(t, y, 20.35, .18) for y in np.linspace(-.54, .54, 4)]; out(m, t, (0, 0), 45 * k)
    for a in A:                                                       # little pinnacles at the corners, round the foot of the spire
        q = (r * .97 * math.cos(a), r * .97 * math.sin(a)); lathe(m, [(.12, 0), (.12, 2.1), (.18, 2.25)], (*q, 18.1), 'dressed', 8); pinnacle(m, *q, 20.35, .18, 1.35, 0, 'dressed', WHITE, .4)
    spire(m, 0, 0, 20.45, r * .86, 7.7, 8, 'worn', (.60, .58, .53), 2.3, .85, .12); loft(m, 0, 0, [(.10, 0), (.28, .12), (.28, .22), (.10, .36), (.08, .62), (.22, .74), (.22, .84), (.07, .95)], 28.1, 8, .5); cross_top(m, 0, 0, 29.0, 1.35, turn=True)
def _corbel(): t = Mesh(); loft(t, .16, 0, [(.02, 0), (.09, .16), (.10, .34), (.12, .48)], 0, 6, .5, 'dressed'); return t
def shield(m, o, y, z, h, tint=WHITE):
    """Coat of arms with the cross of Christ."""
    if FAR: return
    w = h * .42; line = [(y - w, z + h / 2), (y - w, z - h * .1), (y - w * .7, z - h * .36), (y, z - h / 2), (y + w * .7, z - h * .36), (y + w, z - h * .1), (y + w, z + h / 2)]; slab(m, line, [], o - .1, o + .05, 'dressed', tint, back=False); sweep(m, ccw(line), [(-.09, 0), (0, 0), (0, .10), (-.07, .10)], 'dressed', tint, True); cross_top(m, o + .07, y, z - h * .34, h * .72, 'dressed', tint)
def arch_crest(m, y, z, w):
    """Little round merlon."""
    slab(m, [(y - w * .62, z), (y + w * .62, z), *[(y + w * .62 * math.cos(a), z + .26 + w * .62 * math.sin(a)) for a in np.linspace(0, math.pi, 7)]], [], .06, .20, 'dressed')
def pier(m, w, o, spires=(0,), twin=0):
    """Clustered pier of the pavilion, y = 0 in the middle."""
    if FAR:
        column(m, square(w + .12, o + .15, 0), G, .05, STONE, top=True); column(m, square(w, o, 0), .05, 16.0, STONE)
        for y in spires: loft(m, o - .55, y, [(.62, 0), (.50, .5), (.10, 3.0), (.26, 3.4), (.02, 4.2)], 15.95, 4, .5, 'dressed')
        return
    column(m, square(w + .24, o + .26), G - .3, G + .55, STONE, pts1=square(w + .24, o + .26)); column(m, square(w + .12, o + .15), G + .5, -.35, STONE); column(m, square(w + .12, o + .15), -.35, -.15, 'dressed', pts1=square(w + .36, o + .30)); column(m, square(w + .36, o + .30), -.15, .30, 'dressed', pts1=half_oct(w, o))
    column(m, half_oct(w, o), .2, 9.6, STONE, top=False); column(m, half_oct(w + .10, o + .06), 9.55, 9.72, 'dressed'); column(m, half_oct(w - .06, o - .04), 9.70, 15.45, STONE, top=False)
    for z0, z1, a, b in ((15.45, 15.62, -.05, .16), (15.62, 15.78, .16, .16), (15.78, 16.02, .16, 0)): column(m, half_oct(w + 2 * a, o + a, -.5 - a), z0, z1, 'dressed', pts1=half_oct(w + 2 * b, o + b, -.5 - b))
    gargoyle(m, o - .05, 0, 13.35, .9)
    for y in spires:
        x = o - .55; loft(m, x, y, [(.60, 0), (.60, .10), (.50, .18), (.50, .50), (.44, .56)], 15.98, 8); None
        spiral(m, x, y, 16.50, .52, 2.35, tip=.09); knop(m, x, y, 18.75, 1.35)
        if twin: x -= .95; y += twin; loft(m, x, y, [(.45, 0), (.36, .3), (.36, .5)], 15.98, 8); spiral(m, x, y, 16.40, .42, 2.1, tip=.07); knop(m, x, y, 18.4, 1.15); block(m, x - .5, x + .5, y - .5, y + .5, 14.9, 16.0, STONE, top=True)          # the outer piers carry a second, smaller spire behind
def casement(m, y0, y1, z0, zm, z1, o, n=4, blind=0.):
    """Museum window behind its stone: iron grid with small arches below, a net of diamonds above, cream blinds behind (photo 682). Corners hide behind the wall."""
    pale, green = (.68, .73, .67), (.42, .47, .42); w = (y1 - y0) / n; q = lambda a, b, c, d, mt, t=WHITE: m.add([(o, a, c), (o, b, c), (o, b, d), (o, a, d)], [[0, 1, 2, 3]], mt, tint=t)
    if FAR: q(y0, y1, z0, z1, 'dressed', (.36, .39, .37)); return
    q(y0, y1, z0, z0 + blind, 'glass'); q(y0, y1, z0 + blind, z1, 'dressed', pale); box(m, o, o + .09, y0, y1, zm - .09, zm + .09, 'dressed', .02, tint=green); bars(m, y0, y1, z0, zm, o + .01, n - 1, np.arange(z0 + .02, zm - .9, .68), .017, 'dressed', green)
    for i in range(n): c = y0 + w * (i + .5); plank(m, [(c - w * .5, zm - .74), (c - w * .28, zm - .52), (c, zm - .40), (c + w * .28, zm - .52), (c + w * .5, zm - .74)], .03, o + .01, o + .04, 'dressed', green); sweep(m, circle(c, zm - .26, w * .34, 10), [(-.014, o + .01), (.014, o + .01), (.014, o + .04), (-.014, o + .04)], 'dressed', green, True)
    h = z1 - zm; k = .30
    for i in range(math.ceil((y1 - y0 + h / 1.7) / k) + 1):            # two families of slanted bars, cut at the frame
        for s in (-1, 1):
            a = (y0 if s > 0 else y1) + s * (i * k - h / 1.7); b = a + s * h / 1.7; t = lambda y: zm + (y - a) / (b - a) * h; ya, yb = [min(max(y, y0), y1) for y in (a, b)]
            if abs(yb - ya) > .03: plank(m, [(ya, t(ya)), (yb, t(yb))], .022, o + .01, o + .03, 'dressed', green)
def museum_door(m, c, w, z0, zs, za, o):
    """Glazed door in four leaves with a rose of thin bars above (photo 682)."""
    dark = (.15, .17, .165); y0, y1 = c - w / 2, c + w / 2; n = 4; k = (y1 - y0) / n; box(m, o + .02, o + .12, y0, y1, zs - .07, zs + .07, 'dressed', .02, tint=dark)
    for i in range(n + 1): box(m, o + .01, o + .07, y0 + i * k - .05, y0 + i * k + .05, z0, zs, 'dressed', .01, tint=dark)
    for i in range(n): a = y0 + i * k; box(m, o + .01, o + .05, a, a + k, z0, z0 + .85, 'dressed', tint=dark); [plank(m, [(a + k * f, z0 + .10), (a + k * f, z0 + .30), (a + k * (f + .15), z0 + .42), (a + k * (f + .15), z0 + .75), (a + k * (f + .30), z0 + .75), (a + k * (f + .30), z0 + .42), (a + k * (f + .15), z0 + .30)], .02, o + .05, o + .065, 'dressed', dark) for f in (.14, .52)]; bars(m, a, a + k, z0 + .85, zs, o + .01, 1, np.linspace(z0 + .85, zs, 5)[1:], .015, 'dressed', dark)
    r = (za - zs) * .40; cz = zs + r + .16
    for y, z, q in ((c, cz, r), (c, cz, r * .42), (c - 1.25, zs + .50, .42), (c + 1.25, zs + .50, .42)): sweep(m, circle(y, z, q, 20), [(-.013, o + .01), (.013, o + .01), (.013, o + .035), (-.013, o + .035)], 'dressed', dark, True)
    for a in np.arange(6) * math.pi / 3: plank(m, [(c + r * .42 * math.cos(a), cz + r * .42 * math.sin(a)), (c + r * math.cos(a), cz + r * math.sin(a))], .024, o + .01, o + .035, 'dressed', dark)
def pavilion(m):
    """Middle pavilion of the museum; drawn on its wall face, y = u + 0.6."""
    a, b = -10.4, 10.8; holes = []; c0 = .15
    holes.append(opening(m, c0, 3.84, -5.75, -2.65, -.75, [(0, 1.42), (-.10, 1.33), (-.12, 1.13), (-.30, 1.03), (-.32, .81), (-.50, .71), (-.52, .49), (-.72, .37), (-.74, .15), (-1.0, 0)], 'dressed', 'glass', .05, HONEY, shade=[1, .85, 1, .8, 1, .8, 1, .8, .9]))
    for s in (-1, 1):
        c = s * 7.35; holes.append(opening(m, c, 2.05, -5.45, -1.95, -.92, [(0, .50), (-.12, .42), (-.14, .24), (-.40, .16), (-.55, 0)], 'dressed', 'glass', .1)); holes.append(opening(m, c, 1.52, 2.9, 7.31, 8.07, [(0, .48), (-.10, .42), (-.12, .22), (-.34, .16), (-.5, 0)], 'dressed', None, .05)); casement(m, c - .80, c + .80, 2.85, 6.55, 8.2, -.52, 5, .75 if s > 0 else 0); hood(m, c, 1.52, 7.31, 8.07, .50, .16, .28); finial(m, .10, c, 8.65, 2.3); hood(m, c, 2.05, -1.95, -.92, .52, .10, .17)
        if not FAR:
            for z0_, h_, w_ in ((-5.45, 3.4, 1.02), (2.95, 4.3, .76)):
                for q in (-1, 1): lathe(m, [(.13, 0), (.13, .16), (.08, .26), (.08, h_ * .5), (.12, h_ * .5 + .05), (.08, h_ * .5 + .1), (.08, h_ - .2), (.14, h_), (.14, h_ + .08)], (-.02, c + q * (w_ + .34), z0_), 'dressed', 8); rope(m, [(-.24, c + q * (w_ + .14), z0_ + .1), (-.24, c + q * (w_ + .14), z0_ + h_)], .06)
    # the triple window: a tall middle light with a round lobe on top, two lower ones
    zf = 2.9; mid = [(1.26, zf), *[(1.26 * math.cos(t), 7.55 + .72 * math.sin(t)) for t in np.linspace(0, .86, L(5, 2))], *[(.60 * math.cos(t), 8.80 + .60 * math.sin(t)) for t in np.linspace(-.75, math.pi + .75, L(15, 6))], *[(-1.26 * math.cos(t), 7.55 + .72 * math.sin(t)) for t in np.linspace(.86, 0, L(5, 2))], (-1.26, zf)]; sides = [round_arch(s * 2.17, 1.25, zf, 7.68) for s in (-1, 1)]
    line = ccw([(3.55, zf), *[(2.17 + 1.38 * math.cos(t), 7.68 + 1.25 * math.sin(t)) for t in np.linspace(0, 1.95, L(9, 4))], *[(1.32 * math.cos(t), 8.92 + 1.25 * math.sin(t)) for t in np.linspace(.12, math.pi - .12, L(13, 5))], *[(-2.17 - 1.38 * math.cos(t), 7.68 + 1.25 * math.sin(t)) for t in np.linspace(1.95, 0, L(9, 4))], (-3.55, zf)]); mv = lambda pts: [(y + c0 - .15, z) for y, z in pts]
    holes.append(mv(line)); slab(m, mv(line), [mv(mid), *[mv(q) for q in sides]], -.55, -.32, 'carved', HONEY, back=False)
    n = len(line); m.add([(-.32, *q) for q in mv(line)] + [(0, *q) for q in mv(line)], [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)], 'dressed', tint=(.9, .88, .84)); [casement(m, y0 + c0 - .15, y1 + c0 - .15, zf - .05, 6.35, z1, -.54, k, b_) for y0, y1, z1, k, b_ in ((-1.30, 1.30, 9.5, 6, 1.1), (-2.85, -1.50, 8.4, 3, 0), (1.50, 2.85, 8.4, 3, 2.3))]
    if not FAR:
        from church import along, vine
        museum_door(m, c0, 3.84, -5.75, -2.65, -.75, -.98)
        for s in (-1, 1):
            for g, o_ in ((1.38, .0), (1.08, -.18), (.76, -.38), (.43, -.60), (.10, -.86)): lathe(m, [(.15, 0), (.15, .50), (.11, .58), (.13, .64), (.085, .72), (.085, 2.78), (.13, 2.84), (.10, 2.92), (.16, 3.10), (.16, 3.20)], (o_, c0 + s * (1.92 + g), -5.75), 'dressed', 9)
        for g, o_, k_ in ((.60, -.50, .34), (1.22, -.08, .30)): along(m, [(o_, *q) for q in ogive(c0, 3.84, -5.0, -2.65, -.75, 16, g)], .30, lambda p_, d, i: vine(m, p_, d, i, k_))
        for q in ([(2.17 + 1.03 * math.cos(t), 7.68 + .93 * math.sin(t)) for t in np.linspace(-.1, 2.0, 9)], [(.98 * math.cos(t), 8.90 + .93 * math.sin(t)) for t in np.linspace(.0, math.pi, 13)], [(-2.17 - 1.03 * math.cos(t), 7.68 + .93 * math.sin(t)) for t in np.linspace(-.1, 2.0, 9)], [(3.17, 3.2), (3.17, 7.4)], [(-3.17, 3.2), (-3.17, 7.4)]): along(m, [(-.24, *x) for x in mv(q)], .30, lambda p_, d, i: vine(m, p_, d, i, .36))
        sweep(m, mv(line), [(0, -.02), (.16, -.02), (.12, .12), (.03, .12)], 'dressed'); sweep(m, mv(line), [(-.22, -.33), (-.05, -.33), (-.08, -.14), (-.18, -.14)], 'dressed')
        for q in (mid, *sides): sweep(m, mv(q), [(0, -.36), (.10, -.36), (.08, -.22), (.02, -.22)], 'dressed')
        for y in (-1.42, 1.42): lathe(m, [(.16, 0), (.16, .2), (.10, .3), (.10, 4.2), (.17, 4.45), (.17, 4.55)], (-.22, y, zf), 'dressed', 8)
        for y in (-3.42, 3.42): rope(m, [(-.12, y, zf), (-.12, y, 7.6)], .09); lathe(m, [(.12, 0), (.12, .2), (.07, .3), (.07, 4.4), (.13, 4.6), (.13, 4.7)], (.06, y * 1.055, zf), 'dressed', 8)
        for y in (-4.25, 4.25): lathe(m, [(.03, -.4), (.14, -.1), (.14, 0), (.07, .1), (.07, 1.6), (.13, 1.7), (.07, 1.8), (.07, 3.3), (.14, 3.45), (.06, 3.6), (.06, 4.6), (.12, 4.7), (.02, 5.2)], (.05, y, 4.2), 'dressed', 8); [leaf(m, .08, y, z, 0, .5) for z in (5.6, 7.4, 8.4)]
        p = np.array(mv(line)); [curled(m, .10, p[i][0] * 1.05, p[i][1] + .16, .44) for i in range(3, n - 3, 2)]; sweep(m, mv(line), [(.14, -.02), (.30, -.02), (.28, .18), (.18, .20)], 'dressed')
    for y, z, k in ((0, 10.2, 2.7), (-2.5, 9.0, 2.3), (2.5, 9.0, 2.3)): finial(m, .12, y, z, k)
    slab(m, rect(a, b, G - L(.3, 0), 13.13), holes, -1.0, 0, STONE, back=False)
    for y0, y1 in ((a, b),):
        run(m, [(0, 2.05), (.12, 2.15), (.30, 2.50), (.55, 2.66), (.55, 2.78), (0, 2.8)] if not FAR else [(0, 2.05), (.55, 2.66), (.55, 2.8), (0, 2.8)], y0, y1, 'dressed', (.85, .84, .82), 99)
    for y0, y1, o in ((-9.6, -6.0, .5), (-4.45, 4.95, .5), (6.5, 9.7, .5)): band(m, y0, y1, 2.80, 3.82, o, .16)
    cornice(m, a, b, 0, 13.13, .72); rail(m, a, b, 13.85, 14.91, .14, .22, unit=.60)
    for y, w, sp in ((-5.45 + .55, 1.12, (0,)), (5.05, 1.12, (0,)), (-9.62, 1.55, (.1,)), (10.0, 1.6, (-.1,))):
        t = Mesh(); pier(t, w, 1.05, sp, 0 if w < 1.3 else math.copysign(.35, y)); moved(m, t, 0, y); q = half_oct(w + .08, 1.09, .5)                                       # belt and ledge follow the pier's faces
        for (oa, ya), (ob, yb) in zip(q[1:], q[2:] + q[:1]):
            t = Mesh(); n = math.dist((oa, ya), (ob, yb)); band(t, 0, n, 2.80, 3.82, 0, .10); run(t, [(-.08, 2.30), (.06, 2.42), (.14, 2.68), (.14, 2.80), (-.08, 2.80)], 0, n, 'dressed', WHITE, 99); e = ((ob - oa) / n, (yb - ya) / n); t.v = [(oa + b * e[0] + a * e[1], y + ya + b * e[1] - a * e[0], z) for a, b, z in t.v]; m.join(t)
def band(m, y0, y1, z0, z1, o, t=.16, tint=WHITE):
    """Belt of interlaced loops with a bud in each, between two mouldings (photo 682)."""
    if FAR: slab(m, rect(y0, y1, z0, z1), [], o - t, o, 'dressed', (.84, .83, .80)); [block(m, 0, o, *(q, q + .1), z0, z1, 'dressed', tint, True) for q in (y0, y1 - .1)]; return
    box(m, o - t, o, y0, y1, z0, z1, 'carved', .01, True, (.86, .82, .74)); [box(m, o - t, o + .07, y0 - .02, y1 + .02, a, b, 'dressed', .03, True, tint) for a, b in ((z0, z0 + .10), (z1 - .10, z1))]; rope(m, [(o + .02, y0, z0 + .13), (o + .02, y1, z0 + .13)], .04, 'dressed', tint)
    h = z1 - z0 - .30; n = max(1, round((y1 - y0) / .50)); w = (y1 - y0) / n; c = (z0 + z1) / 2 + .02
    for i in range(n):
        y = y0 + w * (i + .5); a = np.linspace(0, math.tau, 13); r = min(w * .66, y - y0 - .03, y1 - y - .03)
        tube(m, [(o + .025 + .025 * math.sin(2 * k), y + r * math.cos(k) * (1 - .18 * math.sin(k) ** 2), c + h * .48 * math.sin(k)) for k in a], .042, 'dressed', 6, False, tint)
        for s in (-1, 1): ball(m, (o + .01, y + s * .02, c + s * h * .20), (.04, .07, h * .13), 'dressed', 6, 4, tint)
def west_end(m):
    """Short end wall between the two western turrets: porch of the Museu de Marinha, balcony, window (photo 635). y = 0 between the turrets."""
    y0, y1 = -4.1, 4.1; w = 6.6; zs = -3.35; h = round_arch(0, w, G, zs, L(14, 6)); h2 = [(y, -.02 + (z - zs) * .98 if z > zs else z) for y, z in h]
    q = opening(m, 0, 1.9, 3.2, 5.9, 6.85, [(0, .75), (-.12, .66), (-.14, .4), (-.34, .3), (-.5, 0)], 'dressed', None, .05); slab(m, rect(y0, y1, G - L(.3, 0), L(FOOT, CORN)), [h, q], -.7, 0, STONE, (.82, .81, .79), back=False); A = round_arch(0, 1.9, 3.2, 5.9)
    if FAR: pane(m, A, [], -.5, 'red', (.16, .05, .045)); m.add([(-.49, -.7, 3.5), (-.49, .7, 3.5), (-.49, .7, 5.4), (-.49, -.7, 5.4)], [[0, 1, 2, 3]], 'white', tint=(.30, .32, .33))
    else: slab(m, A, [rect(-.80, -.07, 3.3, 5.5), rect(.07, .80, 3.3, 5.5), ccw([(-.07 - .7 * math.cos(t), 5.68 + .8 * math.sin(t)) for t in np.linspace(0, 1.45, 6)] + [(-.07, 5.68)]), ccw([(.07 + .7 * math.cos(t), 5.68 + .8 * math.sin(t)) for t in np.linspace(0, 1.45, 6)] + [(.07, 5.68)])], -.6, -.5, 'red'); pane(m, A, [], -.59, 'glass'); [slab(m, rect(c - .365, c + .365, 3.3, 5.5), [rect(c - .32 + i * .33, c - .32 + i * .33 + .30, 3.36 + j * .54, 3.36 + j * .54 + .49) for i in range(2) for j in range(4)], -.59, -.55, 'white', back=False) for c in (-.435, .435)]
    k = 5; n = len(h); D = -5.2                                      # vaulted porch behind the arch
    m.add([(0, *p) for p in h] + [(D, *p) for p in h], [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)], 'plaster', tint=(.62, .50, .38)); pane(m, [(-w / 2, G), (w / 2, G), *h[1:-1]], [], D, 'plaster', (.60, .49, .37)); m.add([(0, -w / 2, G + .02), (0, w / 2, G + .02), (D, w / 2, G + .02), (D, -w / 2, G + .02)], [[0, 1, 2, 3]], 'paving')
    for c in (-1.65, 1.65): t = Mesh(); opening(t, 0, 1.25, G + .05, -3.5, -2.75, [(.12, .42), (.02, .36), (0, .2), (-.12, .14), (-.3, 0)] if not FAR else [(.05, .3), (-.0, 0)], 'dressed', 'red' if not FAR else 'door', .02, (.85, .78, .66)); moved(m, t, D + L(.31, .02), c)
    if not FAR:
        hood(m, 0, w, zs, zs + w / 2, .02, .12, .16); 
        for s in (-1, 1):
            for f in (0, .5, 1): pts = [(D * (.02 + .96 * ((1 - math.cos(math.pi * t)) / 2) if f == .5 else D * (.0 + f) * (t) if f else 0), s * 3.25 * (1 - t), zs + 3.2 * math.sin(math.pi / 2 * t)) for t in np.linspace(0, 1, 11)]; tube(m, pts, .11, 'dressed', 7, True, (.80, .70, .58))
            tube(m, [(D * t, 3.25 * s * (1 - 2 * t), zs + 3.2 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 17)], .11, 'dressed', 7, True, (.80, .70, .58))
    balcony(m, y0, y1, 1.75, 2.85, .45); cornice(m, y0, y1); rail(m, y0, y1, FOOT, TOP, .12, .2)
def roofs(m):
    """Main roof with hips at the turrets, broken by the pavilion; the backs of the wing and the blocks round the courts (laser plan)."""
    T = L((.41, .70, .40), (.19, .10, .035)); O = T
    for a, b, h0, h1 in ((-91.6, -10.5, 5.2, 0), (9.5, 89.6, 0, 5.2)): hip(m, a, b, .3, 11.4, 10.0, 14.0, 'u', h0, h1, 'tile', T); m.add([(a, 11.2, G), (b, 11.2, G), (b, 11.2, 10.1), (a, 11.2, 10.1)], [[1, 0, 3, 2]], STONE, tint=(.8, .79, .77))
    m.add([(-10.6 - .6, 3, 14.2 - 4), (9.8, 3, 10.2), (9.8, 28, 10.2), (-11.2, 28, 10.2)], [[0, 1, 2, 3]], STONE); block(m, -10.9, 10.0, -1.9, 28, G, 14.2, STONE, WHITE)
    hip(m, -10.9, 9.7, -2.8, 11.0, 14.0, 16.5, 'u', None, None, 'tile', O); hip(m, -10.9, 9.7, 11.0, 28, 14.0, 17.4, 'u', None, None, 'tile', O)
    def back(u0, u1, v0, v1, z0, z1, along, g0=None, g1=None, t=(.86, .85, .83)): block(m, u0, u1, v0, v1, G, z0, STONE, t); hip(m, u0 - .3, u1 + .3, v0 - .3, v1 + .3, z0, z1, along, g0, g1, 'tile', T)
    if not FAR: return
    back(-78, -64.7, 11, 107, 10, 13.6, 'v', 0); back(-64.7, 77.5, 94, 106.5, 10, 13.6, 'u', 0); back(-12.5, 11, 88, 111, 12.6, 13.9, 'u'); back(-63, -51, 11, 27, 10, 14, 'v', 0); back(-24, -11.2, 11, 27, 10, 14, 'v', 0); back(10, 23.5, 11, 27, 10, 14, 'v', 0); back(51, 62, 11, 26.5, 10, 14, 'v', 0); back(65, 76.5, 11, 34, 10, 14, 'v', 0); block(m, 65, 79, 34, 94, G, 2.6, STONE, GREY, True)
def wing(place):
    """Everything of the wing. place(name, function, positions): positions = [(u, v, z, scale along the front)...] in the frame; functions draw facades (stood to the south) unless they draw in plan."""
    half = P / 2
    bays = [(E0 - EP / 2 + EP * k, 0, 0, EP / P) for k in range(11)] + [(W0 + WP / 2 - WP * k, 0, 0, WP / P) for k in range(11)]
    place('bay', bay, bays); place('buttress', buttress, [(E0 + EP * k, 0, 0, 1) for k in range(11)] + [(W0 - WP * k, 0, 0, 1) for k in range(11)])
    place('end', end_bay, [(E0 + 10 * EP + 3.1, 0, 0, 1), (W0 - 10 * WP - 3.1, 0, 0, -1)]); place('turret', turret, [(-93.8, 0, 0, 1), (-93.7, 11.8, 0, 1), (91.8, 0, 0, 1), (91.5, 11.6, 0, 1)], plan=True)
    place('pavilion', pavilion, [(-.6, -3.0, 0, 1)])
