# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two houses north of the Calçada da Glória: the Café Palladium house (Norte Júnior: terracotta and white, two curved gables, one balcony along the front, slate roof) and the office tower beside it (raw concrete, a dark and a white band on every floor, slab roof on fins).
python3 tools/slot.py blender -b --factory-startup -P parts/restauradores/north.py                -> north/part.blend, north.glb and test pictures
python3 tools/slot.py blender -b --factory-startup -P parts/restauradores/north.py -- --far       -> north_far.glb
One drawing for both: y = 0 is the corner of the Calçada, 17.7 the joint, 36.5 the north end. Sizes: photo 192, its camera solved on Palácio Foz and the obelisk (1 px mean error), the bays of the ground floor from photo 144; floors of the tower
from 192 and 162. Outline: OpenStreetMap w96188737, w96188736. Laser: roofs 24.9 and 40.9, terrace 37.4, box on the tower 43.5. Not seen in any photo: the north and west sides, the front behind the trees of photo 144 (drawn as a mirror picture)."""
import math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import paint, work, foz_paint as FP, north_paint as NP
from shapes import *          # noqa: F403
from shapes import FAR, L, Mesh
from kit import stand, skirt, plate
from foz import STONE, PINK, PANE, WHITE, GREEN, SLATE, rect, on, pane_uv, bars, den, poster, face, french, scrollwork, leaden, mats as foz_mats
A, B, END, FOOT = (-193.01, 342.49), (-203.21, 377.56), 36.52, 5.6; W, C, G = 17.7, 8.85, 3.6                     # the line of both fronts; the left house: width, middle, distance of the gables from it
BACK, DROP = -19.5, -.83                                                 # its side wall along the Calçada ends here (o, y)
ground = lambda y: float(np.interp(y, np.arange(0, 37, 3), (6.64, 6.59, 6.56, 6.55, 6.58, 6.64, 6.72, 6.79, 6.85, 6.90, 6.93, 6.96, 7.0))); hill = lambda y: float(np.interp(y, np.arange(0, 20, 2), (10.01, 9.73, 9.41, 9.04, 8.65, 8.25, 7.85, 7.47, 7.15, 6.88)))      # finished pavement, square.road + .12
RED, PALE, GREY, CON, STEEL, PANEL = (.66, .41, .35), (1.05, 1.03, 1.01), (.80, .80, .76), 'nor_concrete', 'nor_steel', 'nor_panel'      # RED turns the rose plaster of the Foz into this terracotta (photo 144: 165, 99, 82 beside 201, 166, 153)
work.FARCOL.update(nor_concrete=(.50, .455, .385), nor_steel=(.07, .042, .03), nor_panel=(.62, .66, .67)); RNG = np.random.default_rng(192)
BAY = [-7.15, -4.8, -2.4, 0, 2.4, 4.8, 7.15]; LOW = [.62, 1.0, .60, .70, .60, 1.0, .62]; SIDEW = [3.3, 7.0, 9.3, 11.6, 13.9, 16.9]
def basket(c, w, z0, zs, rise, k=.74, n=9):
    """Opening with a flat arch and round shoulders, counterclockwise from its lower right corner."""
    t = np.linspace(0, math.pi, L(n, 4) + 1); return [(c + w, z0)] + [(c + w * math.copysign(abs(math.cos(a)) ** k, math.cos(a)), zs + rise * abs(math.sin(a)) ** k) for a in t] + [(c - w, z0)]
low = lambda i: (C + BAY[i], LOW[i], FOOT, 9.72, .62); first = lambda i: (C + BAY[i], .60, 11.9, 14.05, .62); single = lambda x: (C + x, .62, 17.42, 19.62, .55); triple = lambda s: (C + s * G, 1.74, 17.42, 19.35, 1.36)
def bow(c, n=14, r=0.): t = np.linspace(0, 1.312, L(n, 5) + 1); q = [(c + (2.15 + r) * math.cos(a), 20.95 + (2.2 + r) * math.sin(a)) for a in t]; return q, [(2 * c - y, z) for y, z in q[::-1]]      # the two halves of a gable's curve, right to left
# ---------------------------------------------------------------- Palladium: walls and frames
def walls(m, iron, glass):
    slab(m, rect(0, W, FOOT, 11.72), [basket(*low(i)) for i in range(7)], -.42, 0, STONE, GREY, back=False)
    slab(m, rect(0, W, 11.72, 22.4), [basket(*first(i)) for i in range(7)] + [basket(*single(x)) for x in (BAY[0], 0, BAY[6])] + [basket(*triple(s), k=.86, n=16) for s in (-1, 1)], -.30, 0, PINK, RED, edge=STONE, back=False)
    for s in (-1, 1): r, l = bow(C + s * G); q = [p for p in r + l if p[1] > 22.4]; slab(m, [(C + s * G + 1.62, 22.38)] + q + [(C + s * G - 1.62, 22.38)], [], -.3, 0, PINK, RED, edge=STONE)
def crest(m, c, w, zs, rise, feet=.32, big=1.):
    """White frame of an opening: flat inner band, hood with ears that turn out, a small shell on top."""
    p = basket(c, w + .16, zs - feet, zs, rise + .16); sweep(m, p, [(0, -.01), (.17, -.01), (.17, .09), (.10, .15), (.03, .12), (0, .05)], STONE, PALE); top = zs + rise + .24
    for s in (-1, 1): y = c + s * (w + .29); box(m, 0, .16, y - .12, y + .12, zs - feet - .07, zs - feet + .05, STONE, .03, tint=PALE); ball(m, (.06, y - s * .02, zs - feet - .15), (.05, .06, .10), STONE, 6, 4, PALE)
    a = np.linspace(-.15, math.pi + .15, 9); sweep(m, [(c + .27 * big * math.cos(t), top + .22 * big * math.sin(t)) for t in a], [(-.05, 0), (.06, 0), (.06, .19), (0, .22), (-.05, .16)], STONE, PALE); [tube(m, [(.05, c, top - .06), (.12, c + .17 * big * math.cos(t), top + .15 * big * math.sin(t))], [.03, .05], STONE, 4, tint=(.86, .84, .80)) for t in (.5, 1.57, 2.64)]
def frames(m, iron, glass):
    band = [(0, -.02), (.16, -.02), (.16, .04), (.12, .07), (.03, .05)]
    for i in range(7):
        c, w, z0, zs, h = low(i); sweep(m, basket(c, w, ground(c) - .05, zs, h), band, STONE, PALE); crest(m, c, w, zs, h, big=1.1)
        c, w, z0, zs, h = first(i); sweep(m, basket(c, w, z0, zs, h), band, STONE, PALE); crest(m, c, w, zs, h, .75); french(m, glass, c, w, 11.92, 14.66, -.25, ((i * 3 + 1) % 4, (i * 5) % 4))
    for j, x in enumerate((BAY[0], 0, BAY[6])):             # roller blinds half down
        c, w, z0, zs, h = single(x); sweep(m, basket(c, w, z0, zs, h), band, STONE, PALE); crest(m, c, w, zs, h, .55, .8); box(m, 0, .16, c - w - .3, c + w + .3, z0 - .14, z0, STONE, .03, tint=PALE); [box(m, 0, .12, c + s * .72 - .07, c + s * .72 + .07, z0 - .30, z0 - .12, STONE, .02, tint=PALE) for s in (-1, 1)]
        d = (17.7, 18.75, 18.1)[j]; box(m, -.24, -.19, c - w, c + w, d, zs + h, WHITE, 0, tint=(.86, .87, .86)); pane(glass, rect(c - w, c + w, z0, d), [], -.25, 'foz_dim'); bars(m, [(c - .04, c + .04, z0, d, .05), (c - w, c - w + .07, z0, zs + h, .10), (c + w - .07, c + w, z0, zs + h, .10), (c - w, c + w, z0, z0 + .07, .08)], -.25)
    for s in (-1, 1):
        c, w, z0, zs, h = triple(s); o = -.22; q = basket(c, w, z0, zs, h, k=.86, n=16); sweep(m, q, band, STONE, PALE); pane(glass, q, [], o - .02, 'foz_dim'); f = lambda y: zs + h * max(0., 1 - (abs(y) / w) ** (2 / .86)) ** (.86 / 2)
        for a, b in ((-w, -.70), (-.50, .50), (.70, w)):    # three lights between two stone posts, their heads follow the arch
            y0, y1 = c + a, c + b; bars(m, [(y0, y0 + .07, z0, f(a) if a > -w else zs, .06), (y1 - .07, y1, z0, f(b) if b < w else zs, .06), (y0, y1, z0, z0 + .08, .06), (y0, y1, 19.28, 19.38, .07)] + ([(c - .04, c + .04, z0, 19.3, .06)] if a == -.5 else []), o); pane_uv(glass, y0 + .07, y1 - .07, z0 + .08, 19.28, o - .01, (int(a > 0) + s + 1, 2), s > 0)
        [box(m, -.30, .02, *sorted((c + g * .50, c + g * .70)), z0, f(.6), STONE, .03, tint=PALE) for g in (-1, 1)]; box(m, 0, .17, c - w - .24, c + w + .24, z0 - .15, z0, STONE, .03, tint=PALE)
        p = basket(c, w + .16, zs - .15, zs, h + .13, k=.86, n=16); sweep(m, p, [(0, -.01), (.13, -.01), (.13, .10), (.06, .15), (0, .08)], STONE, PALE)
        for g in (-1, 1):                                   # white lines on the red field: a broken hood and a second curve under the roof window
            tube(m, [(.04, c + g * y, z) for y, z in ((1.62, 21.22), (1.36, 20.98), (.98, 21.12), (.62, 21.16))], .045, STONE, 5, tint=PALE); tube(m, [(.04, c + g * y, z) for y, z in ((1.62, 21.22), (1.40, 21.62), (1.02, 21.95), (.78, 21.98))], .045, STONE, 5, tint=PALE); ball(m, (.05, c + g * (w + .26), zs - .24), (.06, .08, .14), STONE, 6, 4, PALE)
        a = np.linspace(0, math.pi, 9); sweep(m, [(c + .62 * math.cos(t), 21.12 + .32 * math.sin(t)) for t in a], [(-.05, 0), (.06, 0), (.06, .14), (-.05, .16)], STONE, PALE); [ball(m, (.05, c + y, z), (.07, .11, .09), STONE, 6, 4, (.80, .77, .72)) for y, z in ((-.34, 21.16), (-.17, 21.24), (0, 21.28), (.17, 21.24), (.34, 21.16))]
def pillars(m, iron, glass):
    for x in (-5.85, -1.25, 1.25, 5.85):                    # thin white strips on a hanging foot
        y = C + x; box(m, 0, .11, y - .18, y + .18, 13.75, 20.95, STONE, .025, tint=PALE); levels(m, y, [(13.35, .16, .05), (13.55, .34, .17), (13.75, .40, .20), (13.82, .40, .20)], .03, STONE, PALE); box(m, 0, .16, y - .23, y + .23, 20.55, 20.70, STONE, .02, tint=PALE); [box(m, .10, .13, y - .10, y + .10, z, z + .5, STONE, .015, tint=PALE) for z in (19.9, 14.2)]
    for s in (-1, 1): [box(m, 0, .045, C + s * G - 2.0, C + s * G + 2.0, z - .035, z + .035, STONE, .01, tint=PALE) for z in (16.12, 16.86)]
    box(m, 0, .07, C - .24, C + .24, 16.0, 16.55, STONE, .02, tint=PALE)
    box(m, 0, .11, .0, .62, 11.7, 20.95, STONE, .03, tint=PALE); [box(m, .10, .14, a, b, 12.1, 20.5, STONE, .02, tint=PALE) for a, b in ((.05, .20), (.27, .42), (.49, .60))]; box(m, 0, .11, W - .42, W, 11.7, 20.95, STONE, .03, tint=PALE)
    box(m, 0, .16, 0, .70, FOOT, 11.05, STONE, .03, tint=GREY); box(m, 0, .22, 0, .76, FOOT, 7.35, STONE, .04, tint=GREY); box(m, 0, .22, 0, .76, 11.02, 11.30, STONE, .05, tint=GREY)
    e = [.76] + [v for i in range(7) for v in (C + BAY[i] - LOW[i] - .18, C + BAY[i] + LOW[i] + .18)] + [W]; [box(m, 0, .07, a, b, FOOT, 7.25, STONE, .03, tint=GREY) for a, b in zip(e[::2], e[1::2]) if b - a > .1]
def shops(m, iron, glass):
    for i in range(7):
        c, w, _, zs, h = low(i); z0 = ground(c) + .08; a, b = c - w, c + w; t = zs + h; box(m, -.42, .10, a - .1, b + .1, FOOT, z0, STONE, .02, tint=GREY); den(m, a, b, z0, t, 2.2, ((.10, .085, .07), (.12, .11, .10))[i % 2]); box(m, -.95, -.80, c - .3, c + .3, t - .10, t - .07, 'lamp', 0, True); o = -.30
        bars(m, [(a, a + .07, z0, t, .08), (b - .07, b, z0, t, .08), (a, b, 9.02, 9.12, .08), (a, b, z0, z0 + (.45 if i not in (3, 4) else .10), .07)] + [(y - .035, y + .035, z0, 9.05, .07) for y in ((c,) if w > .65 else ())], o, 'foz_iron'); pane(glass, basket(c, w - .03, z0 + .1, zs, h), [], o + .03, 'foz_window')
        if i in (0, 2): poster(m, c, .62, z0 + 1.0, .93, -.40, 2 + i)
        if i in (1, 5): box(m, -1.5, -.8, c - .8, c + .8, z0, z0 + .75, 'room', .02, True, (.20, .13, .08)); [box(m, -1.4, -1.0, c - .7 + .3 * j, c - .52 + .3 * j, z0 + .75, z0 + .75 + RNG.uniform(.15, .45), 'room', .02, True, tuple(RNG.uniform(.1, .4, 3))) for j in range(5)]
        if i == 5: box(m, -.24, -.20, a + .08, b - .08, 8.35, 9.02, WHITE, .01, tint=(.52, .50, .46))
        if i == 4: box(m, .06, .13, c - .74, c + .74, 8.62, 9.24, 'wine', .02, True)
    for y, z, w, h in ((C - 1.55, 8.1, .30, .22), (C + 1.45, 8.0, .26, .5), (C + 1.45, 7.5, .22, .28)): box(m, 0, .03, y - w / 2, y + w / 2, z, z + h, WHITE, .005, tint=(.62, .60, .55))
def balcony(m, iron, glass):
    a, b = .72, W - .05; run(m, [(0, 11.30), (.16, 11.32), (.24, 11.48), (.72, 11.54), (.80, 11.60), (.86, 11.70), (.86, 11.80), (.80, 11.84), (0, 11.86)], a, b, STONE, (.86, .84, .79), 3.)
    for y in [C + x for x in (-5.95, -3.5, -1.2, 1.2, 3.5, 5.95)] + [1.0, W - .4]: levels(m, y, [(10.72, .16, .10), (10.90, .24, .26), (11.12, .22, .32), (11.46, .26, .66)], .03, STONE, (.92, .90, .86))
    plan = [(0, a + .06), (.76, a + .06), (.76, b - .06), (0, b - .06)]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(plan), axis=0).T))]; s /= s[-1]; P = lambda t, z: (float(np.interp(t, s, [p[0] for p in plan])), float(np.interp(t, s, [p[1] for p in plan])), z)
    scrollwork(iron, P, 11.95, 12.62, 24); [tube(iron, [P(t, z) for t in s], r, 'foz_iron', 4) for z, r in ((11.94, .016), (12.62, .013), (12.88, .024))]; [tube(iron, [P(t, 11.86), P(t, 12.90)], .024, 'foz_iron', 4) for t in np.linspace(0, 1, 9)]
CORNICE = [(0, 20.92), (.07, 20.95), (.07, 21.06), (.14, 21.10), (.40, 21.14), (.52, 21.22), (.56, 21.32), (.56, 21.40), (0, 21.46)]
def top(m, iron, glass):
    e = C - G - 2.1; skirt(m, [(BACK, DROP), (0, 0), (0, e)], CORNICE, STONE, PALE); [run(m, CORNICE, y0, y1, STONE, PALE, 9) for y0, y1 in ((C - 1.5, C + 1.5), (W - e, W))]
    for y0, y1 in ((.0, e), (C - 1.5, C + 1.5), (W - e, W)):
        [box(m, 0, .30, y - .06, y + .06, 20.96, 21.12, STONE, .02, tint=PALE) for y in np.arange(y0 + .18, y1 - .05, .36)]; box(m, 0, .06, y0, y1, 21.46, 21.62, STONE, .01, tint=PALE); box(m, -.3, .10, y0, y1, 22.32, 22.5, STONE, .03, True, PALE); [box(m, 0, .05, y - .09, y + .09, 21.6, 22.34, STONE, .01, tint=PALE) for y in np.linspace(y0 + .12, y1 - .12, 4)]
    for s in (-1, 1):                                       # the curved eaves of a gable, rolled up beside its roof window
        c = C + s * G; r, l = bow(c); [sweep(m, q, [(-.44, -.02), (.03, -.02), (.03, .56), (-.05, .60), (-.11, .48), (-.30, .34), (-.36, .12), (-.44, .10)], STONE, PALE) for q in (r, l)]
        for g in (-1, 1):
            t = np.linspace(0, 1, 13); q = [(.46, c + g * (.80 + .30 * (1 - .75 * k) * math.cos(1.2 + 7.4 * k)), 22.78 + .30 * (1 - .75 * k) * math.sin(1.2 + 7.4 * k)) for k in t]; tube(m, q, [.085 - .03 * k for k in t], STONE, 5, True, PALE, up=(1, 0, 0)); ball(m, (.50, c + g * .80, 22.78), (.08, .10, .10), STONE, 7, 4, PALE); prism(m, circle(c + g * .80, 22.78, .30, 12)[:-1], 0, .42, STONE, tint=(.74, .72, .67)); box(m, 0, .52, c + g * 2.12 - .22, c + g * 2.12 + .22, 20.72, 21.0, STONE, .04, tint=PALE)
            box(m, -.5, .24, *sorted((c + g * .38, c + g * .54)), 21.86, 23.36, STONE, .02, tint=PALE); y = c + g * .53; p = [(.1, y, 22.4), (.1, y, 23.5), (-1.9, y, 23.5), (-1.9, y, 22.4)]; face(m, p if g < 0 else p[::-1], SLATE)
        box(m, -.1, .30, c - .60, c + .60, 21.76, 21.88, STONE, .02, tint=PALE); pane_uv(glass, c - .38, c + .38, 21.88, 23.36, .06, (s + 1, 1)); bars(m, [(c - .03, c + .03, 21.88, 23.36, .05), (c - .38, c + .38, 22.95, 23.0, .05), (c - .38, c - .32, 21.88, 23.36, .05), (c + .32, c + .38, 21.88, 23.36, .05)], .07)
        h = [(.86, 23.34), (.84, 23.44), (.52, 23.52), (.26, 23.72), (.10, 24.0), (0, 24.08)]; prism(m, [(c + a, b) for a, b in h] + [(c - a, b) for a, b in h[-2::-1]], -2.0, .46, 'foz_lead', .02, (1.1, 1.1, 1.1)); box(m, -.1, .34, c - .60, c + .60, 23.26, 23.38, STONE, .02, tint=PALE)
# ---------------------------------------------------------------- Palladium: roof and the wall along the Calçada
ZB, ZT, OB, OT = 22.42, 24.40, -.42, -1.40
def roof(m, iron, glass):
    tl = DROP; face(m, [(OB, -OB, ZB), (OB, W, ZB), (OT, W, ZT), (OT, -OT, ZT)], SLATE); face(m, [(BACK, tl - OB, ZB), (OB, -OB, ZB), (OT, -OT, ZT), (BACK, tl - OT, ZT)], SLATE); face(m, [(-.02, 0, ZB), (-.02, W, ZB), (OB, W, ZB), (OB, -OB, ZB)], 'foz_lead'); face(m, [(BACK, tl, ZB), (-.02, 0, ZB), (OB, -OB, ZB), (BACK, tl - OB, ZB)], 'foz_lead')
    e = [(BACK, tl - OT), (OT, -OT), (OT, W)]; skirt(m, e, [(-.02, 24.34), (.10, 24.36), (.12, 24.50), (.24, 24.58), (.26, 24.84), (-.1, 24.90)], 'foz_lead', (1.25, 1.27, 1.28)); face(m, [(BACK, tl - OT, 24.86), (OT, -OT, 24.86), (OT, W, 24.86), (BACK, W, 24.86)], 'foz_lead', (1.1, 1.1, 1.1))
    r0, r1 = (-7., 10., 27.6), (-14.5, 10., 27.6); a, b, c, d = (-2.6, 3.2, 24.9), (-2.6, 16.8, 24.9), (-18.6, 16.8, 24.9), (-18.6, 3.2, 24.9); [face(m, q, 'foz_lead', k) for q, k in (((a, b, r0), (1.2,) * 3), ((b, c, r1, r0), (.95,) * 3), ((c, d, r1), (1,) * 3), ((d, a, r0, r1), (1.35,) * 3))]
    box(m, OB - .62, OB + .02, C - .62, C + .62, 22.62, 23.9, STONE, .03, True, PALE) if not FAR else None
    if FAR: return
    bars(m, [(C - .5, C + .5, 22.74, 23.78, .02)], OB + .02, 'foz_iron'); pane_uv(glass, C - .46, C + .46, 22.78, 23.74, OB + .05, (2, 2)); bars(m, [(C - .035, C + .035, 22.76, 23.76, .03), (C - .5, C - .43, 22.76, 23.76, .03), (C + .43, C + .5, 22.76, 23.76, .03)], OB + .05); [unit(m, C + x, 22.52, OB + .06) for x in (1.05, -1.1)]
    for y in (1.35, W - 1.2): rib_ = [(OB + .03, y, ZB), (OT + .03, y + (.25 if y < C else 0), ZT)]; tube(m, rib_, .05, 'foz_lead', 4, tint=(1.6, 1.6, 1.6))
def unit(m, y, z, o=0., w=.84, h=.56, d=.34):
    """Outdoor box of an air conditioner with its round grille."""
    box(m, o, o + d, y - w / 2, y + w / 2, z, z + h, WHITE, .015, True, (.80, .79, .74)); pane(m, circle(y - .10, z + h / 2, .21, 10)[:-1], [], o + d + .004, 'foz_iron')
def side(m, iron, glass):
    """Wall along the Calçada da Glória, drawn from the uphill end to the corner, then turned into place."""
    t, i, g = Mesh(), Mesh(), Mesh(); S = math.hypot(BACK, DROP); up = lambda y: (y, .48, 17.42, 19.65, .45); mid = lambda y: (y, .48, 12.35, 14.2, .42); wins = [f(y) for f in (up, mid) for y in SIDEW]; band = [(0, -.02), (.15, -.02), (.15, .05), (.02, .05)]; small = [(y, max(8.9, hill(y) + .6)) for y in SIDEW[1:]]
    slab(t, rect(0, S, 11.6, 22.4), [basket(*q, n=8) for q in wins], -.28, 0, PINK, RED, edge=STONE, back=False); slab(t, rect(0, S, FOOT, 11.6), [rect(y - .42, y + .42, z, 10.6) for y, z in small], -.28, 0, STONE, (.70, .69, .66), back=False)
    for k, (y, w, z0, zs, h) in enumerate(wins):
        sweep(t, basket(y, w, z0, zs, h, n=8), band, STONE, PALE); box(t, 0, .13, y - w - .2, y + w + .2, z0 - .12, z0, STONE, .02, tint=PALE); top_ = zs + h; d = z0 + (.0, .9, .35, 1.3)[k % 4]
        pane_uv(g, y - w, y + w, z0, 19.7 if k < 6 else 14.3, -.24, (k % 4, (k * 3) % 4)); pane(g, basket(y, w, zs - .05, zs, h, n=8), [], -.235, 'foz_dim'); bars(t, [(y - w, y - w + .06, z0, zs + .1, .05), (y + w - .06, y + w, z0, zs + .1, .05), (y - .035, y + .035, z0, zs, .05), (y - w, y + w, zs - .06, zs, .05), (y - w, y + w, z0, z0 + .07, .05)], -.23); d > z0 and box(t, -.20, -.17, y - w, y + w, d + .4, top_, WHITE, 0, tint=(.80, .79, .74))
        q = [(.03, zs + .12), (.42, zs - .22), (.42, zs - .32)]; [t.add([(o - e, y + s * (w + .04), z - e) for s in (-1, 1) for o, z in q], f, 'room', tint=(.17, .17, .16)) for e, f in ((0, [[1, 4, 3, 0], [2, 5, 4, 1]]), (.02, [[0, 3, 4, 1], [1, 4, 5, 2]]))]       # small folding awning
    for y, z in small: sweep(t, rect(y - .42, y + .42, z, 10.6)[1:] + [(y - .42, z)], band, STONE, PALE); pane(g, rect(y - .42, y + .42, z, 10.6), [], -.2, 'foz_dim'); [box(i, -.12, -.10, y + x - .01, y + x + .01, z, 10.6, 'foz_iron', 0) for x in (-.28, -.14, 0, .14, .28)]
    for y in (5.2, 15.35): box(t, 0, .09, y - .15, y + .15, 11.9, 20.95, STONE, .02, tint=PALE)
    [unit(t, y, z) for y, z in ((7.05, 16.72), (9.5, 16.72), (13.2, 11.95))]; run(t, [(0, 11.42), (.10, 11.46), (.16, 11.58), (.16, 11.78), (0, 11.86)], 0, S, STONE, GREY, 9)
    e = S - 1.35; box(t, 0, .11, e, S + .02, 11.7, 20.95, STONE, .03, tint=PALE); [box(t, .10, .14, e + .10 + .30 * k, e + .30 + .30 * k, 12.1, 20.5, STONE, .02, tint=PALE) for k in range(4)]; box(t, 0, .16, e - .08, S + .02, FOOT, 11.3, STONE, .03, tint=GREY)
    [box(t, 0, .30, y - .06, y + .06, 20.96, 21.12, STONE, 0, tint=PALE) for y in np.arange(.3, S, .72)]; box(t, 0, .05, 0, S, 21.46, 21.60, STONE, tint=PALE); box(t, -.3, .10, 0, S + .08, 22.32, 22.5, STONE, .03, True, PALE); [box(t, 0, .05, y - .13, y + .13, 21.6, 22.34, STONE, .01, tint=PALE) for y in (5.2, 15.35, S - .6)]
    for k, y in enumerate((2.2, 5.6, 9.0, 12.4, 15.8)):     # white roof windows
        box(t, -1.3, -.40, y - .55, y + .55, 22.62, 23.82, STONE, .03, True, PALE); box(t, -1.5, -.28, y - .68, y + .68, 23.82, 23.94, 'foz_lead', .02, True, (1.3, 1.3, 1.3)); pane_uv(g, y - .42, y + .42, 22.76, 23.70, -.39, (k % 4, 3)); bars(t, [(y - .03, y + .03, 22.76, 23.70, .02)], -.38)
        k % 2 and unit(t, y + 1.2, 22.52, -.44)
    [stand(p, q, (BACK, DROP), (0., 0.)) for p, q in ((m, t), (iron, i), (glass, g))]; shell(m)
def shell(m):
    """Plain walls nobody can stand in front of."""
    on(m, (BACK, W), (BACK, DROP), lambda t, w: pane(t, [(0, FOOT), (w, FOOT), (w, ZB), (w + OB, ZB), (w + OT, ZT), (w + OT, 24.88), (0, 24.88)], [], 0, PINK, RED)); on(m, (0, W), (-.7, W), lambda t, w: pane(t, rect(0, w, 10.4, ZB), [], 0, PINK, RED)); on(m, (-15.2, W), (BACK, W), lambda t, w: pane(t, rect(0, w, FOOT, 24.88), [], 0, PINK, RED))
# ---------------------------------------------------------------- office tower
Y0, Y1, O, D = 17.72, 36.5, -.60, -15.2; COLS = np.linspace(Y0 + .72, Y1 - .30, 14); ROWS = [38.6 - 3.16 * i for i in range(8)]; DEEP = (.80, .80, .76)      # side walls, front face, back; bronze posts; upper edge of the white bands
def tower(m, iron, glass):
    side_ = lambda a, b, z0, z1, k=(1, 1, 1): on(m, a, b, lambda t, w: pane(t, rect(0, w, z0, z1), [], 0, CON, k)); side_((D, Y0 + .012), (O, Y0 + .012), 23.5, 39.0); side_((O, Y1 - .012), (D, Y1 - .012), FOOT, 39.0); side_((D, Y1), (D, Y0), FOOT, 39.0)
    box(m, O - .3, O + .14, Y0, COLS[0] - .05, 12.8, 39.0, CON, .02, tint=(.72, .67, .61)); box(m, O - .3, O + .14, COLS[-1] + .05, Y1, 12.8, 39.0, CON, .02, tint=(.72, .67, .61)); pane(glass, rect(COLS[0], COLS[-1], 12.8, 37.4), [], O - .26, 'foz_dim')
    for i, z in enumerate(ROWS):
        for j, (a, b) in enumerate(zip(COLS, COLS[1:])):
            k = 1 + float(RNG.normal(0, .025)); box(m, O - .24, O, a + .045, b - .045, z - 1.45, z, PANEL, tint=(k, k, k)); u = RNG.uniform()
            if i and u < .30: pane(m, rect(a + .06, b - .06, z + (.0 if u < .1 else .85), z + 1.66), [], O - .25, PANEL, (.30, .29, .26) if u < .2 else (.13, .13, .13))
            if RNG.uniform() < (.04, .10, .10, .16, .06, .45, .45, .40)[i]: unit(m, (a + b) / 2 + .1, z - .45, O + .02, .86)
        box(iron, O - .22, O + .02, COLS[0], COLS[-1], z, z + .05, STEEL); i and box(iron, O - .25, O - .20, COLS[0], COLS[-1], z + .82, z + .87, STEEL)
    for y in COLS: box(iron, O - .24, O + .20, y - .045, y + .045, 12.9, 38.64, STEEL)
    box(m, -3.9, O - .02, Y0 + .02, Y1 - .02, 37.3, 37.42, CON, tint=DEEP); pane(m, rect(Y0, Y1, 37.4, 39.85), [], -3.6, CON, (.62, .60, .55)); pane(glass, rect(Y0 + 1.6, Y1 - 1.6, 37.9, 39.6), [], -3.58, 'foz_dim'); on(m, (D + .3, Y0 + .45), (-3.6, Y0 + .45), lambda t, w: pane(t, rect(0, w, 38.9, 39.8), [], 0, CON, (.45, .42, .38)))      # terrace behind the top band, set-back storey
    face(m, [(D, Y0, 39.0), (O, Y0, 39.0), (O, Y0 + .46, 39.0), (D, Y0 + .46, 39.0)], CON); on(m, (-3.6, Y1 - .4), (O, Y1 - .4), lambda t, w: pane(t, rect(0, w, 37.4, 39.0), [], 0, CON, DEEP)); face(m, [(-3.6, Y1 - .4, 39.0), (O, Y1 - .4, 39.0), (O, Y1 - .012, 39.0), (-3.6, Y1 - .012, 39.0)], CON); slabs(m)
    for y in COLS[::1]: box(m, -3.7, -.12, y - .09, y + .09, 39.95, 40.75, CON, 0, True, DEEP)
    for a, b, z0, z1, o0, o1 in ((25.2, 32.8, 40.9, 43.5, -14.0, -8.2), (30.4, 31.6, 43.5, 45.3, -13.6, -12.2)): box(m, o0, o1, a, b, z0, z1, CON, .03, True, (1.12, 1.10, 1.04))
    [pane(glass, rect(a, b, 41.4, 43.0), [], -8.19, 'foz_dim') for a, b in ((25.8, 27.4), (30.6, 32.2))]; on(glass, (-14., 25.19), (-8.2, 25.19), lambda t, w: [pane(t, rect(a, b, 41.3, 43.1), [], .01, 'foz_dim') for a, b in ((.4, 1.5), (4.4, 5.5))])
    for o, y, h in ((-6., 28., 6.5), (-3., 34., 4.), (-3.4, 34.9, 5.), (-1., 18.2, 1.2)): tube(m, [(o, y, 40.9), (o, y, 40.9 + h)], [.035, .015], 'foz_lead', 4)
    ball(m, (-9.4, 19.4, 42.0), (.18, .55, .55), WHITE, 10, 6, (.9, .9, .9)); tube(m, [(-9.4, 19.4, 40.9), (-9.4, 19.4, 41.8)], .04, 'foz_lead', 4)
    for z in (41.35, 41.85): tube(m, [(D + .3, Y0 + .2, z), (-1.8, Y0 + .2, z)], .025, WHITE, 4)
    [tube(m, [(o, Y0 + .2, 40.9), (o, Y0 + .2, 41.85)], .025, WHITE, 4) for o in np.linspace(D + .3, -1.8, 9)]
def slabs(m):
    """Roof slab: closed at the back, in front only a beam on fins with the sky between them."""
    box(m, D, -3.6, Y0, Y1, 39.75, 40.9, CON, .02, True, DEEP); box(m, -.55, .22, Y0, Y1, 39.75, 40.9, CON, .02, True, DEEP); [box(m, -3.6, -.55, a, b, 39.75, 40.9, CON, 0, True, DEEP) for a, b in ((Y0, Y0 + .35), (Y1 - .35, Y1))]
def foot(m, iron, glass):
    """Ground floor of the tower: four stone bands over a set-back glass front."""
    for i in range(4): z = 10.42 + .62 * i; box(m, -1.2, (.10, .16, .16, .22)[i], Y0, Y1, z, z + .52, STONE, .03, True, (.86, .80, .70))
    box(m, -1.2, .02, Y0 + .006, Y1 - .006, 10.42, 12.77, 'foz_iron', 0, True); a, b, g = Y0 + .5, Y1 - .5, min(ground(Y0), ground(Y1)) + .02; [box(m, -1.3, .05, u, v, FOOT, 10.42, STONE, .03, tint=(.62, .58, .52)) for u, v in ((Y0, a), (b, Y1), ((a + b) / 2 - .3, (a + b) / 2 + .3))]
    face(m, [(-1.3, Y0, g + .1), (.0, Y0, g + .1), (.0, Y1, g + .3), (-1.3, Y1, g + .3)], STONE, GREY); face(m, [(0, Y0, FOOT), (0, Y1, FOOT), (0, Y1, g + .3), (0, Y0, g + .1)], STONE, GREY); den(m, a, b, g + .1, 10.4, 2.6, (.12, .105, .085), -1.2); xs = np.linspace(a, b, 9)
    for k, (u, v) in enumerate(zip(xs, xs[1:])): bars(iron, [(u - .04, u + .04, g, 10.42, .09), (u, v, 9.35, 9.45, .08), (u, v, g + .1, g + .5, .06)], -1.05, STEEL); pane(glass, rect(u, v, g + .4, 10.4), [], -1.04, 'foz_window'); k % 3 == 1 and poster(m, (u + v) / 2, .8, 8.0, 1.2, -1.16, k); box(m, -2.2, -2.0, u + .5, v - .5, 10.30, 10.33, 'lamp', 0, True)
def mats(m): foz_mats(m); m(CON, img=CON, rough=.92, tint=True); m(STEEL, col=(.075, .040, .028), rough=.55); m(PANEL, col=(1, 1, 1), rough=.35, tint=True)
def panels(f):
    """The white panels carry their grey in the vertices: the drawing gives only the shade."""
    def g(m, i, gl):
        f(m, i, gl)
        if not FAR: w = {a for q, k in zip(m.f, m.m) if k in (PANEL, WHITE) for a in q}; m.t = [tuple(a * b for a, b in zip(t, (.68, .72, .73))) if j in w else t for j, t in enumerate(m.t)]
    return g
# ---------------------------------------------------------------- light version
def light(m, iron, glass):
    at = lambda c, w, z0, z1, k, o=.03, t=(1, 1, 1): pane(m, rect(c - w, c + w, z0, z1), [], o, k, t); pane(m, rect(0, W, FOOT, 11.7), [], 0, STONE, GREY); pane(m, rect(0, W, 11.7, 22.4), [], 0, PINK, RED); at(.32, .32, 11.7, 21, STONE); [at(C + x, .18, 13.7, 21, STONE) for x in (-5.85, -1.25, 1.25, 5.85)]
    for i in range(7): c, w = C + BAY[i], LOW[i]; at(c, w + .25, FOOT, 10.75, STONE, .02); at(c, w, ground(c), 10.3, 'foz_iron', .04); at(c, .85, 11.9, 15.1, STONE, .02); at(c, .58, 12.8, 14.6, PANE, .04)
    for x in (BAY[0], 0, BAY[6]): at(C + x, .85, 17.2, 20.5, STONE, .02); at(C + x, .55, 17.5, 20.0, WHITE, .04)
    box(m, 0, .8, .7, W, 11.35, 11.85, STONE, tint=GREY); at(C + .3, 8.4, 12.0, 12.88, 'foz_iron', .78, (3, 3, 3)); skirt(m, [(BACK, DROP), (0, 0), (0, W)], [(0, 20.95), (.5, 21.25), (.5, 21.4), (0, 21.46)], STONE, PALE); at(C, C, 22.3, 22.5, STONE, .03)
    for s in (-1, 1):
        c = C + s * G; pane(m, basket(c, 1.95, 17.2, 19.4, 1.55, k=.86), [], .03, STONE); pane(m, basket(c, 1.6, 17.5, 19.3, 1.2, k=.86), [], .05, PANE); [at(c + g * .6, .1, 17.5, 20.4, STONE, .06) for g in (-1, 1)]; r, l = bow(c); pane(m, [(c + 2.15, 20.95)] + r[1:] + l[:-1] + [(c - 2.15, 20.95)], [], .52, STONE, (.92, .9, .86)); r, l = bow(c, r=-.42); q = [p for p in r + l if p[1] > 21.0]; pane(m, q, [], .54, PINK, RED); box(m, -1.8, .56, c - .55, c + .55, 21.9, 23.5, STONE); at(c, .36, 22., 23.3, PANE, .58); prism(m, [(c + .8, 23.4), (c, 24.05), (c - .8, 23.4)], -1.9, .6, 'foz_lead')
    roof(m, iron, glass); shell(m)
    def f(t, w):
        pane(t, rect(0, w, 11.6, 22.4), [], 0, PINK, RED); pane(t, rect(0, w, FOOT, 11.6), [], 0, STONE, (.7, .69, .66)); pane(t, rect(w - 1.35, w, 11.6, 21.), [], .03, STONE); [(pane(t, rect(y - .62, y + .62, a - .1, b + .15), [], .02, STONE), pane(t, rect(y - .45, y + .45, a, b), [], .04, PANE)) for y in SIDEW for a, b in ((17.4, 20.), (12.3, 14.6))]; [pane(t, rect(y - .5, y + .5, 22.7, 23.8), [], -.35, STONE) for y in (2.2, 5.6, 9., 12.4, 15.8)]
    on(m, (BACK, DROP), (0, 0), f)
    side_ = lambda a, b, z0: on(m, a, b, lambda t, w: pane(t, rect(0, w, z0, 39.), [], 0, CON)); side_((D, Y0 + .012), (O, Y0 + .012), 23.5); side_((O, Y1 - .012), (D, Y1 - .012), FOOT); side_((D, Y1), (D, Y0), FOOT); pane(m, rect(Y0, Y1, 12.8, 38.9), [], O, 'foz_iron'); at(Y0 + .36, .36, 12.8, 39., CON, O + .02, (.8, .76, .7)); w = (COLS[1] - COLS[0]) * 13 / 7
    for z in ROWS: [pane(m, rect(COLS[0] + w * k + .05, COLS[0] + w * (k + 1) - .05, z - 1.45, z), [], O + .04, PANEL) for k in range(7)]
    slabs(m); pane(m, rect(Y0, Y1, 37.4, 39.8), [], -3.6, 'foz_iron'); box(m, -14., -8.2, 25.2, 32.8, 40.9, 43.5, CON, 0, True); box(m, -.8, .16, Y0, Y1, 10.42, 12.8, STONE, 0, True, (.80, .74, .65)); pane(m, rect(Y0, Y1, FOOT, 10.45), [], -.5, 'foz_iron')
PIECES = dict(both=(light, 0)) if FAR else dict(walls=(walls, 3.), frames=(frames, 0), pillars=(pillars, 0), shops=(shops, 0), balcony=(balcony, 0), top=(leaden(top), 0), roof=(leaden(roof), 0), side=(leaden(side), 3.), tower=(panels(leaden(tower)), 0), foot=(foot, 0))
HOUSE = work.House('north', PIECES, A, B, END, ground, [11.4, 16.9, 21.0], mats=mats); HOUSE.own = 'norte', 'tower'      # rig.py leaves these two plain blocks out
if __name__ == '__main__': import rig; paint.paint(); FP.make(); NP.make(); rig.run(HOUSE, 'north_front,north_whole,north_street,north_top,north_tower,north_side')
