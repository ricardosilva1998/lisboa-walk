# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes of the church São Miguel. Frame: u along the front from its west corner to the east, v inwards (north), z as everywhere; origin and turn in FRAME.
Measured with photo 14 (camera CAM14, about 5 cm on the front, 20 cm on the towers), photos 12, 26 and 33 (long side, tower tops), the laser (ridge, eaves, tower heights) and OSM (plan).
Not seen in any photo: east side and its low annex. A wall is drawn as (o out, y to the right seen from outside, z), as in parts/alfama/church.py, whose helpers it uses."""
import math, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / p) for p in ('alfama', 'carmo')]
import church, kit
from kit import Mesh, box, lathe, tube, ball, skirt, pane, stand, sweep, run, ccw
from mesh import arc
from church import rect, arched, rings, frame, bars, sash, slabz, tiles, ridge, grille, plate_uv, cross
FRAME = ((724.23, -562.52), 13.316); W, C = 18.71, 9.355
CAM14 = (13.2, -14.64, 2.43, 102.25, 23.84, -2.14, 1057., -18.7, 85.3)       # u, v, z, heading, pitch, roll, focal px, centre dx, dy (960 x 1440)
G, S, T, OLD = (.99, .995, 1), (.90, .885, .85), (.95, .935, .90), (.60, .575, .53)      # plaster, pilasters, frames, tops where dirt lies
PW = 3.95                                                            # width of the tower walls on the front
ZA, ZE, MID = 16.93, 18.15, .14                                       # underside of the architrave, top of the main cornice, how far the middle of the front stands back
ATT = MID + .06                                                      # face of the low wall over the cornice
R = np.random.default_rng(96758905); STAINS = []; CU = 1.86; church.CLAY['A'] = (.84, .85, .86)
def window(F, c, w, z0, z1, t=.3, o=.08, d=.32, close='curtain'): r = rect(c - w / 2, c + w / 2, z0, z1); rings(F, r, frame(t, o, d), 'trim', T, close); return r
def gable(F, c, hw, z, rise, round_, d=.34):
    """Shelf with a pointed or curved gable on it."""
    slabz(F, c - hw, c + hw, z, .20, d, 'trim', T); p = arc(c - hw, c + hw, z, rise, 10)[::-1] if round_ else [(c + hw, z), (c, z + rise), (c - hw, z)]
    pane(F, ccw(p), [], .07, 'trim', T); sweep(F, p, [(-.17, 0), (.03, 0), (.03, d + .02), (-.02, d + .05), (-.07, d - .03), (-.10, .18), (-.17, .15)], 'trim', T); sweep(F, p, [(.028, 0), (.045, 0), (.045, d + .03), (.028, d + .03)], 'trim', OLD)
def bracket(F, y, z, h, w, d):
    run(F, [(0, z), (0, z - h), (d * .22, z - h * .98), (d * .34, z - h * .85), (d * .30, z - h * .6), (d * .42, z - h * .42), (d * .80, z - h * .34), (d, z - h * .20), (d * .92, z - h * .06), (d, z)], y - w / 2, y + w / 2, 'trim', T); box(F, 0, d * 1.1, y - w * .62, y + w * .62, z - .05, z + .04, 'trim', .012, tint=T)
FLAT = (1, 0, 0)                                                     # tubes that curl in the plane of the wall
def rosette(F, c, z, r=.42, o=0.):
    a = np.arange(16) * math.tau / 16; rings(F, [(c + r * math.cos(t), z + r * math.sin(t)) for t in a], [(-.05, o + .005), (-.02, o + .035), (0, o)], 'plaster', G)
    for t in np.arange(5) * math.tau / 5 + .3: ball(F, (o + .01, c + r * .42 * math.cos(t), z + r * .42 * math.sin(t)), (.05, r * .2, r * .2), 'plaster', 6, 4, G)
def field(F, y0, y1, z0, z1, o=0.): rings(F, rect(y0, y1, z0, z1), [(-.05, o + .002), (-.02, o + .03), (0, o + .03), (.02, o)], 'plaster', G)

# ---------------------------------------------------------------- front
def pier(F, y0, w, foot, holes=(), sill=5.05, k=1.36):
    """Tower wall below the cornice: stone strips left and right of a plaster field."""
    p = rect(y0 + k, y0 + w - k, sill, ZA - .5); pane(F, rect(y0, y0 + w, foot, ZA), [p], 0, 'stone', S); rings(F, p, [(0, -.035), (0, 0)], 'stone', S); pane(F, p, holes, -.035, 'plaster', G)
def slits(F, c):
    h = []
    for z0, z1, w in ((13.25, 13.92, .19), (10.1, 11.15, .82), (8.0, 8.65, .19), (5.28, 5.93, .19)):
        h.append(window(F, c, w, z0, z1, .17, .03, .35, 'dark'))
        if w > .5: bars(F, c - w / 2, c + w / 2, z0, z1, -.06, 5, 5, r=.012)
    return h
def front(m):
    F = Mesh()
    for y in (0, W - PW): pier(F, y, PW, .3 if y else 1.6, slits(F, y + PW / 2))
    for y, s in ((PW, 1), (W - PW, -1)): F.add([(0, y, .3), (-MID, y, .3), (-MID, y, ZA), (0, y, ZA)], [[0, 1, 2, 3][::s]], 'stone', tint=S)
    stand(m, F, (0, 0), (W, 0)); F = Mesh(); a, b = PW, W - PW; holes = []
    for s in (-1, 0, 1):                                              # upper windows, small windows under the outer two, side doors
        c = C + s * 3.70; w = 1.34; holes.append(window(F, c, w, 12.06, 14.71)); sash(F, c - w / 2, c + w / 2, 12.06, 14.71, -.27, 1, 3, 13.86); slabz(F, c - w / 2 - .36, c + w / 2 + .36, 11.80, .14, .16, 'trim', T)
        box(F, 0, .10, c - w / 2 - .22, c + w / 2 + .22, 15.01, 15.40, 'trim', .015, tint=T); gable(F, c, 1.23 if s else 1.21, 15.60, .60 if s else .62, not s)
        if not s: continue
        c = C + s * 3.70; holes.append(window(F, c, 1.34, 9.97, 10.83, .28, .06))
        for q in (-1, 1): a_, b_ = sorted((c + q * .05, c + q * .66)); pane(F, rect(a_, b_, 9.97, 10.83), [rect(a_ + .06, b_ - .06, 10.04, 10.77)], -.27, 'white')
        c = C + s * 3.70; z0 = 3.28; r = window(F, c, 1.34, z0, 6.10, .31, .10, .36, 'wood'); holes.append(r); box(F, 0, .09, c - .87, c + .87, 6.41, 6.66, 'trim', .015, tint=T); gable(F, c, 1.17, 6.88, .46, True)
        for q in (-1, 1): [kit.panel(F, -.36, *sorted((c + q * .05, c + q * .62)), z, z + .46, .07, 'wood') for z in np.arange(z0 + .09, 5.7, .545)]
        box(F, -.36, -.30, c - .03, c + .03, z0, 6.10, 'wood', .008); box(F, 0, .40, c - 1.15, c + 1.15, 2.9, z0, 'step', .02, tint=(1.05, 1.02, .97))
        box(F, .02, .28, c - .16, c + .16, 7.32, 7.56, 'trim', .02, tint=T); lathe(F, [(.06, 7.55), (.06, 7.63), (.13, 7.70), (.17, 7.84), (.15, 8.0), (.08, 8.13), (.03, 8.21), (0, 8.23)], (.16, c, 0), 'trim', 9, T)
    holes.append(portal(F)); pane(F, rect(a, b, 1.6, ZA), holes, 0, 'plaster', G); d = [a, C - 4.68, C - 2.72, C - 1.68, C + 1.68, C + 2.72, C + 4.68, b]
    for p, q in zip(d[::2], d[1::2]): box(F, 0, .025, p, q, 1.6, 4.55, 'stone', .01, tint=T)       # stone foot between the doors
    stand(m, F, (0, MID), (W, MID))
    skirt(m, [(1.1, 5.1), (0, 5.1), (0, 0), (PW, 0), (PW, MID)], PLINTH(1.6), 'stone', S); skirt(m, [(W - PW, MID), (W - PW, 0), (W, 0), (W, 5.1)], PLINTH(.3), 'stone', S)
    tube(m, [(14.85, -.13, 3.62), (14.85, -.34, 3.62), (18.6, -.34, 2.05), (18.6, -.13, 2.05)], .022, 'iron', 6)
def PLINTH(foot): return [(.12, foot), (.12, 4.78), (.15, 4.82), (.21, 4.86), (.21, 4.93), (.15, 4.96), (.12, 5.02), (0, 5.06)]
def portal(F):
    """Middle door with its curved gable that ends in a point."""
    c, z0, z1 = C, 3.28, 7.58; r = window(F, c, 2.2, z0, z1, .32, .11, .46, 'wood')
    for s in (-1, 1):
        [kit.panel(F, -.46, *sorted((c + s * .07, c + s * 1.05)), z, z + .78, .12, 'wood') for z in (4.10, 4.96, 5.82, 6.68)]; box(F, -.46, -.42, *sorted((c + s * .05, c + s * 1.09)), z0, z0 + .72, 'wood', .02)
        box(F, 0, .20, *sorted((c + s * 1.36, c + s * 1.68)), 3.1, 8.1, 'trim', .02, tint=T); box(F, 0, .27, *sorted((c + s * 1.08, c + s * 1.76)), 3.1, 4.0, 'trim', .03, tint=T); bracket(F, c + s * 1.46, 8.34, .95, .30, .40)
        slabz(F, *sorted((c + s * .92, c + s * 1.90)), 8.62, .30, .58, 'trim', T); a = np.linspace(-.6, 1.6 * math.pi, 15); tube(F, [(.13, c + s * (.92 - (.30 - .016 * i) * math.cos(t)), 8.82 + (.30 - .016 * i) * math.sin(t)) for i, t in enumerate(a)], .045, 'trim', 5, True, T, up=FLAT)
        for y, z, k in ((.18, 9.14, .13), (.29, 9.10, .11), (.38, 9.02, .08)): ball(F, (.22, c + s * y, z), (.05, k * .9, k * .6), 'trim', 7, 5, T)
    box(F, 0, .16, c - 1.34, c + 1.34, 7.91, 8.14, 'trim', .03, tint=T); box(F, -.46, -.36, c - .04, c + .04, z0, z1, 'wood', .01)
    half = [(1.90, 8.62), (1.63, 8.93), (1.30, 9.18), (.95, 9.36), (.62, 9.46), (.36, 9.53), (.17, 9.64), (.06, 9.78), (0, 9.93)]; p = [(c + y, z) for y, z in half] + [(c - y, z) for y, z in half[-2::-1]]
    pane(F, ccw([(c - 1.36, 8.0), (c + 1.36, 8.0)] + p[1:-1]), [], .06, 'trim', T); sweep(F, p, [(-.26, 0), (.03, 0), (.03, .58), (-.03, .62), (-.09, .52), (-.13, .34), (-.22, .28)], 'trim', T); sweep(F, p, [(.028, 0), (.05, 0), (.05, .60), (.028, .60)], 'trim', OLD)
    ball(F, (.34, c, 9.12), (.12, .13, .15), 'trim', 9, 6, T); tube(F, [(.12, c + y, 8.29 + .07 * math.cos(y * 7)) for y in np.linspace(-.85, .85, 19)], .035, 'trim', 5, True, T, up=FLAT); box(F, 0, .42, c - 2.0, c + 2.0, 2.9, z0, 'step', .02, tint=(1.05, 1.02, .97)); return r
LINE = [(1.1, 5.1), (0, 5.1), (0, 0), (PW, 0), (PW, MID), (W - PW, MID), (W - PW, 0), (W, 0), (W, 5.1), (17.3, 5.1)]
def cornice(m):
    skirt(m, LINE, [(-.03, ZA - .04), (.05, ZA), (.05, ZA + .12), (.09, ZA + .16), (.16, ZA + .22), (.16, ZA + .28), (0, ZA + .33), (0, 17.56), (.06, 17.59), (.08, 17.66), (.20, 17.74), (.42, 17.80), (.44, 17.90)], 'plaster', G)
    skirt(m, LINE, [(.44, 17.90), (.50, 17.94), (.56, 18.04), (.56, ZE), (-.3, ZE + .05)], 'trim', OLD); skirt(m, LINE[2:-2], [(.16, ZA + .275), (.17, ZA + .285), (0, ZA + .34)], 'trim', OLD)
def attic(m):
    """Low wall over the cornice, and the shrine with the archangel between two scrolls."""
    F = Mesh(); cope = lambda y0, y1, d, z: (run(F, [(d - .3, z - .10), (d - .3, z - .24), (d, z - .24), (d + .05, z - .21), (d + .09, z - .13), (d + .14, z - .10)], y0, y1, 'plaster', G), run(F, [(d + .14, z - .10), (d + .14, z - .01), (-.6, z + .03), (-.6, z - .10)], y0, y1, 'trim', OLD))
    pane(F, rect(3.2, W - 3.2, ZE, 19.8), [], 0, 'plaster', G); pane(F, rect(3.2, W - 3.2, ZE, 19.8), [], -.6, 'plaster', G, True)
    for s in (-1, 1):
        cope(*sorted((C + s * 3.1, C + s * 6.1)), 0, 19.86); c = C + s * 4.4; field(F, c - 1.0, c + 1.0, 18.45, 19.45); rosette(F, c, 18.95, .4); y = sorted((C + s * 1.72, C + s * 3.12)); box(F, 0, .10, *y, ZE, 19.75, 'plaster', tint=G); cope(y[0] - .04, y[1] + .04, .10, 19.92); field(F, y[0] + .2, y[1] - .2, 18.45, 19.45, .10)
    box(F, 0, .30, C - 1.74, C + 1.74, ZE, 20.0, 'plaster', tint=G); cope(C - 1.80, C + 1.80, .30, 20.22); field(F, C - 1.45, C + 1.45, 18.45, 19.7, .30); rosette(F, C, 19.08, .5, .30)
    z = 20.2; niche = arched(C, 1.15, z + .12, 22.75, 23.33, 10); f = rect(C - 1.0, C + 1.0, z + .1, 23.95)                                # the shrine
    pane(F, rect(C - 1.5, C + 1.5, z, 24.9), [f], .22, 'plaster', G); rings(F, f, [(0, .14), (0, .22)], 'plaster', G); pane(F, f, [niche], .14, 'plaster', G); rings(F, niche, [(-.12, -.62), (0, -.40), (0, .17), (.10, .17), (.12, .14)], 'plaster', G); pane(F, kit.inset(niche, .12), [], -.62, 'plaster', (.86, .86, .86)); pane(F, rect(C - 1.5, C + 1.5, 19.8, 25.2), [], -.705, 'plaster', G, True)
    for s in (-1, 1):
        y = C + s * 1.5; F.add([(.22, y, z), (-.7, y, z), (-.7, y, 24.9), (.22, y, 24.9)], [[0, 1, 2, 3][::s]], 'plaster', tint=G)
        e = [(1.5, 19.9), (3.0, 19.9), (3.02, 20.35), (2.92, 20.62), (2.70, 20.74), (2.48, 20.66), (2.30, 20.72), (2.08, 21.05), (1.90, 21.55), (1.78, 22.2), (1.73, 22.9), (1.90, 23.25), (1.97, 23.6), (1.86, 23.95), (1.74, 24.12), (1.76, 24.5), (1.5, 24.55)]; kit.slab(F, ccw([(C + s * a, b) for a, b in e]), [], -.7, -.02, 'plaster', G)
        for y, zz, r in ((2.68, 20.40, .30), (1.78, 23.62, .19)): a = np.linspace(0, 2 * math.tau, 21); tube(F, [(.0, C + s * (y + r * (1 - .8 * t / a[-1]) * math.cos(t)), zz + r * (1 - .8 * t / a[-1]) * math.sin(t)) for t in a], .035, 'plaster', 5, True, G, up=FLAT)
        tube(F, [(.0, C + s * a, b) for a, b in ((2.40, 20.78), (2.2, 21.05), (2.02, 21.5), (1.9, 22.1), (1.85, 22.9))], .035, 'plaster', 4, True, G, up=FLAT)
        for y, zz, r in ((.42, 26.72, .25), (.38, 27.38, .18)): ball(F, (-.24, C + s * y, zz), (.24, r, r), 'plaster', 8, 6, G)
    top = [(0, 24.16), (.05, 24.20), (.05, 24.30), (.02, 24.34), (0, 24.72), (.09, 24.76), (.13, 24.90), (.36, 25.02), (.38, 25.16)]; lip = [(.38, 25.16), (.45, 25.28), (.45, 25.42), (-.25, 25.46)]
    for hw, d in ((1.5, .22), (1.86, -.10)): P = [(-.7, C - hw), (d, C - hw), (d, C + hw), (-.7, C + hw)]; skirt(F, P, top, 'plaster', G, True); skirt(F, P, lip, 'trim', OLD, True)
    p = [(C + 1.97, 25.42), (C, 26.56), (C - 1.97, 25.42)]; kit.slab(F, ccw(p), [], -.72, .20, 'plaster', G); sweep(F, p, [(-.30, .19), (.03, .19), (.03, .72), (-.03, .74), (-.12, .62), (-.16, .42), (-.28, .36)], 'plaster', G); sweep(F, p, [(.02, -.8), (.06, -.8), (.06, .74), (.02, .74)], 'trim', OLD); q = [(C + 1.0, 25.64), (C, 26.2), (C - 1.0, 25.64)]; rings(F, ccw(q), [(0, .21), (.04, .28), (.1, .20)], 'plaster', G)
    stand(m, F, (0, ATT), (W, ATT)); kit.loft(m, C, ATT + .24, [(.50, 26.2), (.44, 27.0), (.36, 27.5), (.38, 28.1), (.50, 28.22), (.50, 28.36), (.05, 28.42)], 0, 4, .5, 'plaster', (.86, .86, .84)); cross(m, (C, ATT + .24), 28.38, 1.5, .85, (1, 0), .032)
    v, z = ATT + .43, z + .65; box(m, C - .45, C + .45, v - .3, v + .3, z - .65, z, 'trim', tint=T)                                                    # figure in the niche: kilt, armour, helmet, banner and the two scale pans
    for s in (-1, 1): tube(m, [(C + s * .13, v, z), (C + s * .12, v, z + .5), (C + s * .10, v, z + .95)], [.09, .10, .13], 'trim', 7, True, T); tube(m, [(C + s * .22, v, z + 1.52), (C + s * .38, v - .08, z + 1.2), (C + s * .32, v - .26, z + 1.02)], [.08, .07, .05], 'trim', 6, True, T); ball(m, (C + s * .26, v - .32, z + .92), (.15, .05, .13), 'dark', 8, 5)
    lathe(m, [(.02, .74), (.30, .72), (.27, .95), (.17, 1.15), (.21, 1.4), (.22, 1.52), (.08, 1.64), (.07, 1.70)], (C, v, z), 'trim', 10, T); ball(m, (C, v, z + 1.82), (.11, .12, .15), 'trim', 8, 6, T)
    tube(m, [(C - .22, v - .3, z + .1), (C - .48, v - .35, z + 2.0)], .018, 'dark', 5); tube(m, [(C - .72, v - .35, z + 1.72), (C - .18, v - .35, z + 1.60)], .02, 'dark', 5); m.add([(C - .60, v - .36, z + 1.66), (C - .30, v - .36, z + 1.6), (C - .28, v - .36, z + 1.25), (C - .5, v - .36, z + 1.32)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'dark')

# ---------------------------------------------------------------- towers
def octa(cu, cv, hu, hv, c): return [(cu - hu + c, cv - hv), (cu + hu - c, cv - hv), (cu + hu, cv - hv + c), (cu + hu, cv + hv - c), (cu + hu - c, cv + hv), (cu - hu + c, cv + hv), (cu - hu, cv + hv - c), (cu - hu, cv - hv + c)]
BULB = [(1.30, 26.95), (1.22, 27.10), (1.04, 27.35), (.94, 27.65), (.90, 27.92), (1.00, 28.02), (1.24, 28.10), (1.42, 28.24), (1.50, 28.42), (1.50, 28.60), (1.42, 28.80), (1.24, 28.98), (.98, 29.10), (.74, 29.22), (.58, 29.42), (.50, 29.70), (.47, 30.05), (.49, 30.22), (.62, 30.32), (.66, 30.40), (.66, 30.52), (.50, 30.58), (.34, 30.74), (.10, 30.86), (.01, 30.87)]
def tower(m, cu):
    cv = 2.45; p = octa(cu, cv, 1.85, 2.2, .5); skirt(m, p, [(.06, ZE), (.06, 18.32), (0, 18.36), (0, 20.16), (.05, 20.20), (.08, 20.30), (.16, 20.36)], 'plaster', G, True); skirt(m, p, [(.16, 20.36), (.17, 20.46), (-.3, 20.54)], 'trim', OLD, True)
    for i in range(8):
        a, b = p[i], p[(i + 1) % 8]; w = math.dist(a, b); F = Mesh(); field(F, .16, w - .16, 18.62, 19.95)
        if i % 2 == 0: rosette(F, w / 2, 19.28, .46)
        stand(m, F, a, b)
    p = octa(cu, cv, 1.72, 2.02, .48); skirt(m, p, [(.07, 20.45), (.07, 20.96), (0, 21.02)], 'plaster', G, True); INN = (.42, .41, .39)
    for i in range(8):
        a, b = p[i], p[(i + 1) % 8]; w = math.dist(a, b); F = Mesh(); wall, c = rect(0, w, 20.45, 24.62), w / 2
        if i % 2: pane(F, wall, [], 0, 'plaster', G); pane(F, rect(.25, w - .25, 20.9, 24.5), [], -.6, 'plaster', INN, True); stand(m, F, a, b); continue
        f, h = rect(c - .82, c + .82, 21.14, 24.36), arched(c, 1.0, 21.42, 23.45, 23.95, 10); pane(F, wall, [f], 0, 'plaster', G); rings(F, f, [(0, -.08), (0, 0)], 'plaster', G); pane(F, f, [h], -.08, 'plaster', G); rings(F, h, [(0, -.6), (0, -.02), (.02, 0), (.17, 0), (.19, -.08)], 'trim', T); pane(F, rect(.25, w - .25, 20.9, 24.5), [h], -.6, 'plaster', INN, True)
        for s in (-1, 1): box(F, -.35, .05, *sorted((c + s * .47, c + s * .75)), 23.26, 23.40, 'trim', .02, tint=T)
        bracket(F, c, 24.30, .42, .22, .12); slabz(F, c - .78, c + .78, 21.42, .14, .06, 'trim', T); stand(m, F, a, b)
    q = octa(cu, cv, 1.12, 1.42, .33); m.add([(*a, 24.5) for a in q[::-1]] + [(*a, 20.95) for a in q], [list(range(8)), list(range(8, 16))], 'plaster', tint=INN)
    v = cv - 1.05; lathe(m, [(.50, 0), (.47, .05), (.38, .22), (.32, .48), (.29, .70), (.20, .82), (.02, .86)], (cu, v, 21.95), 'bell', 14); lathe(m, [(.02, .10), (.44, .02), (.50, 0)], (cu, v, 21.95), 'dark', 14); box(m, cu - .52, cu + .52, v - .12, v + .12, 22.86, 23.30, 'wood', .03, True); box(m, cu - .9, cu + .9, v - .05, v + .05, 22.98, 23.10, 'wood', 0, True)
    skirt(m, p, [(-.02, 24.56), (.05, 24.60), (.05, 24.70), (.09, 24.76), (.09, 24.84), (.01, 24.90), (0, 25.30), (.05, 25.34), (.08, 25.46), (.14, 25.54), (.36, 25.66), (.40, 25.80), (.44, 25.88)], 'plaster', G, True); skirt(m, p, [(.44, 25.88), (.50, 26.02), (.50, 26.26), (-.2, 26.42)], 'trim', OLD, True)
    skirt(m, octa(cu, cv, 1.64, 1.94, .46), [(0, 26.3), (0, 26.86), (.04, 26.88), (.04, 26.95), (-.6, 27.0)], 'plaster', (.93, .93, .92), True); k = octa(cu, cv, 1.54, 1.84, .46)
    for i in (1, 3, 5, 7): lathe(m, [(.29, 0), (.29, .52), (.33, .56), (.33, .62), (.26, .66), (.25, .92), (.20, 1.06), (.10, 1.14), (.01, 1.16)], (*np.mean([k[i], k[(i + 1) % 8]], 0), 26.3), 'plaster', 9, (.92, .92, .91))
    for i in range(8):                                                # each side is a smooth strip of its own, so the eight ridges stay sharp
        e = [[(*octa(cu, cv, h, h * 1.06, h * .42)[j % 8], z) for h, z in BULB] for j in (i, i + 1)]; n = len(BULB); m.add(e[0] + e[1], [[k, n + k, n + k + 1, k + 1] for k in range(n - 1)], 'plaster', True, [tuple(.93 - .26 * (28.5 < z < 29.15) - .16 * (z > 30.4) for _ in range(3)) for _, z in BULB] * 2)
    cross(m, (cu, cv), 30.82, 1.75, .72, (1, 0), .026); m.add([(cu + a, cv, 31.3 + b) for a, b in ((.03, 0), (.16, -.07), (.34, .10), (.2, .14), (.03, .1), (-.18, .12), (-.2, .02))], [list(range(7)), list(range(7))[::-1]], 'iron')

# ---------------------------------------------------------------- long sides, roof, annex
def picture(F, pts, o, uv): ys, zs = zip(*pts); plate_uv(F, pts, o, (min(ys), max(ys), min(zs), max(zs), *uv))
def west(m):
    F = Mesh(); w = 5.1; r = window(F, 2.6, .72, 6.86, 7.58, .22, .04, .4, 'dark'); bars(F, 2.24, 2.96, 6.86, 7.58, -.08, 3, 3); pier(F, 0, w, 2.0, [r], 5.05, 1.5); half = [(0, 0), (.62, 0), (.72, .10), (.72, 1.25), (.62, 1.5), (.46, 1.66), (.26, 1.70), (.2, 1.78), (0, 1.82)]
    picture(F, [(2.6 + y, 7.98 + z) for y, z in half] + [(2.6 - y, 7.98 + z) for y, z in half[-2:0:-1]], -.015, (.5, 1, 0, 1)); stand(m, F, (0, 5.1), (0, 0)); F = Mesh(); pane(F, rect(0, 1.1, 3, ZA), [], 0, 'stone', S); stand(m, F, (1.1, 5.1), (0, 5.1))
    F = Mesh(); w = 18.5; hs = [grille(F, 23.6 - v, 1.2, 12.4, 14.4) for v in (7.64, 13.8, 20.0)]; pane(F, rect(0, w, 7.0, ZA), hs, 0, 'plaster', G); STAINS.extend([((1.1, 23.6), (1.1, 5.1), y, z, b, h) for y, z, b, h in ((3.6, 12.1, 1.5, 1.2), (9.8, 12.1, 1.5, 1.0), (15.96, 12.1, 1.5, 1.5), (2.0, ZA, 1.2, .8), (8.0, ZA, 1.2, .8), (14.6, ZA, 1.2, .9), (17.4, ZA, 1.2, 1.2))])
    for v in (10.7, 16.9, 23.1): y = 23.6 - v; box(F, 0, .06, y - .43, y + .43, 7.0, ZA, 'stone', .012, tint=S); skirt(F, [(-.02, y - .47), (.10, y - .47), (.10, y + .47), (-.02, y + .47)], [(0, 6.9), (.07, 6.98), (.07, 7.08), (0, 7.14)], 'stone', S)
    run(F, [(0, 3.6), (.10, 3.6), (.10, 7.0), (0, 7.05)], 0, w, 'stone', S); run(F, [(0, 7.02), (.12, 7.02), (.12, 10.9), (0, 11.25)], 7.75, 11.75, 'plaster', G)              # stone foot, thick patch of plaster under the middle window
    q = [(0, 0), (.42, 0), (.40, .30), (.26, .62), (.30, .92), (.44, 1.10), (.60, 1.18), (.62, 1.55), (.56, 1.95), (.60, 2.25), (.42, 2.38), (.30, 2.62), (.12, 2.80), (0, 2.85)]; picture(F, [(9.9 + y, 8.15 + z) for y, z in q] + [(9.9 - y, 8.15 + z) for y, z in q[-2:0:-1]], .14, (0, .5, 0, 1))
    box(F, 0, .72, 17.45, 18.5, 3.6, 10.0, 'stone', .03, tint=(.62, .60, .56)); F.add([(.74, 17.42, 10.0), (.74, 18.5, 10.0), (0, 18.5, 10.65), (0, 17.42, 10.65), (0, 17.42, 10.0)], [[0, 1, 2, 3], [0, 3, 4]], 'plaster', tint=(.85, .85, .84))      # buttress in the corner of the tower
    tube(F, [(.05, 17.1, 12.0), (.05, 17.1, 7.2), (.16, 17.1, 7.0), (.16, 17.1, 5.0)], .03, 'iron', 5); stand(m, F, (1.1, 23.6), (1.1, 5.1))
EAVE = [(-.02, ZA - .02), (.05, ZA + .02), (.05, ZA + .12), (0, ZA + .16), (0, 17.26), (.05, 17.30), (.07, 17.40), (.20, 17.54), (.27, 17.66), (.33, 17.70), (.33, 17.86), (-.2, 17.90)]
def nave(m):
    a, b = (17.3, 5.1), (17.3, 23.6); F = Mesh(); hs = [grille(F, v - 5.1, 1.2, 12.9, 14.6) for v in (7.64, 13.8, 20.0)]; pane(F, rect(0, 18.5, 9.8, ZA), hs, 0, 'plaster', G); [box(F, 0, .06, v - 5.53, v - 4.67, 9.8, ZA, 'stone', tint=S) for v in (10.7, 16.9, 23.1)]; stand(m, F, a, b)
    skirt(m, [(1.1, 23.6), (1.1, 5.05)], EAVE, 'plaster', G); skirt(m, [(17.3, 5.05), (17.3, 23.6)], EAVE, 'plaster', G)
    F = Mesh(); pane(F, [(0, 2.4), (16.2, 2.4), (16.2, 17.9), (8.1, 21.62), (0, 17.9)], [], 0, 'plaster', G); stand(m, F, b, (1.1, 23.6)); F = Mesh(); pane(F, [(1.1, 17.5), (17.3, 17.5), (17.3, 18.06), (9.2, 21.70), (1.1, 18.06)], [], 0, 'plaster', G); stand(m, F, (0, .92), (W, .92))
    z, zr, n, s = 17.93, 21.75, 23.75, 5.1; f = .17; at = lambda u, v: (u, v, zr - abs(u - 9.2) / 8.48 * (zr - z)); e0, e1 = .72, 17.68; k = 8.48 * f
    tiles(m, [at(e0, n), at(e0, s), at(e0 + k, s), at(e0 + k, n)], 'A', eave=(0,)); tiles(m, [at(e1, s), at(e1, n), at(e1 - k, n), at(e1 - k, s)], 'A', eave=(0,)); tiles(m, [at(e0 + k - .2, n), at(e0 + k - .2, .88), at(9.2, .88), at(9.2, n)], 'A', False); tiles(m, [at(e1 - k + .2, .88), at(e1 - k + .2, n), at(9.2, n), at(9.2, .88)], 'A', False); ridge(m, [(9.2, .9, zr + .02), (9.2, n, zr + .02)], 'A')
    for u, d in ((e0, 1), (e1, -1)): m.add([(u - d * .055, s, z - .09), (u - d * .055, n, z - .09), (u + d * .5, n, z + .11), (u + d * .5, s, z + .11), (u - d * .03, s, z + .015), (u - d * .03, n, z + .015)], [[0, 1, 2, 3][::d], [0, 1, 5, 4][::-d]], 'plaster', tint=(.62, .60, .56))      # mortar bed: closes the tiles from below
ANNEX = [(W, 1.96), (21.84, 5.39), (21.82, 14.43), (17.81, 23.53), (17.3, 23.6)]
def annex(m):
    """Low sacristy along the east side; no photo shows it, so plain: plaster, stone foot, barred windows."""
    top = lambda u: 12.1 - .44 * (u - 17.3); zf = -.1
    for (a, b), cs in zip(zip(ANNEX, ANNEX[1:]), ((2.3,), (2.2, 6.8), (2.5, 7.0), ())):
        F = Mesh(); w = math.dist(a, b); hs = [r for c in cs for z, h in ((4.6, 1.3), (7.7, 1.3)) for r in [window(F, c, .95, z, z + h, .2, .05, .3, 'dark')]]; pane(F, [(0, zf), (w, zf), (w, top(b[0])), (0, top(a[0]))], hs, 0, 'plaster', G); [bars(F, c - .475, c + .475, z, z + 1.3, -.05, 5, 7) for c in cs for z in (4.6, 7.7)]; run(F, [(.07, zf), (.07, 3.4), (0, 3.46)], 0, w, 'stone', S)
        F.add([(o, y, top(u) + h) for y, u in ((0, a[0]), (w, b[0])) for o, h in ((0, -.42), (.10, -.30), (.24, -.12), (.24, -.0))], [[i, i + 4, i + 5, i + 1] for i in range(3)], 'plaster', tint=G); stand(m, F, a, b)
    p = [(17.0, 1.5), (18.9, 1.72), (22.12, 5.25), (22.1, 14.5), (17.95, 23.9), (17.0, 23.9)]; tiles(m, [(u, v, top(u) + .05) for u, v in p], 'A', False); n = len(p); m.add([(u, v, top(u) + h) for h in (-.02, .12) for u, v in p], [list(range(n))[::-1]] + [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'plaster', tint=(.62, .60, .56)); k = 20.7; tiles(m, [(22.12, 5.25, top(22.12) + .07), (22.1, 14.5, top(22.1) + .07), (k, 14.5, top(k) + .07), (k, 5.25, top(k) + .07)], 'A', eave=(0,)); F = Mesh(); pier(F, 0, 5.1, .3, [], 5.05, 1.5); stand(m, F, (W, 0), (W, 5.1)); F = Mesh(); pane(F, rect(0, W - 17.3, 9.8, ZA), [], 0, 'stone', S); stand(m, F, (W, 5.1), (17.3, 5.1))

# ---------------------------------------------------------------- stair
N, RISE, Z0 = 12, .165, 3.12; WEST = (1.9, 2.7, 3.4, 4.3, 5.6, 6.9, 8.0, 8.9, 9.7, 10.4, 11.1, 11.8)      # u where the lane lies level with step k
def edge(k):
    """Front edge of step k (0 = landing): where it dives into the slope, the bend, where it meets the east pier."""
    t = k / 11; v = -2.2 - k / 3; return [(WEST[min(k, 11)] + max(0, k - 11), v), (11.6 + 2.1 * t, v), (14.0 + 3.8 * t, 0.)]
STAIR = [(edge(k)[0][0] + .25, edge(k)[0][1] + .03 * (k == N - 1)) for k in range(N)] + [(edge(N - 1)[1][0] - .016, edge(N - 1)[1][1] + .03), (edge(N - 1)[2][0] - .037, 0), (W - PW, 0), (W - PW, MID), (PW, MID), (PW, 0), (2.2, 0)]          # where the ground has to give way; 3 cm behind the lowest riser, so the two never lie in one plane
def stair(m):
    """Worn steps, stone by stone; the west ends run on 0.9 m under the ground, the east ends into the pier."""
    for k in range(N):
        z = Z0 - RISE * k; w, c, e = (np.array(p) for p in edge(k)); w = w - (.9, 0); back = [np.array(p) for p in edge(max(k - 1, 0))]; back[0] = back[0] - (.9, 0)
        for a, b, ba, bb in ((w, c, back[0], back[1]), (c, e + (e - c) * .08, back[1], back[2] + (back[2] - back[1]) * .08)):
            n = max(2, round(np.linalg.norm(b - a) / 1.3)); s = np.r_[0, (np.arange(1, n) + R.uniform(-.25, .25, n - 1)) / n, 1]; d = (b - a) / np.linalg.norm(b - a); o = np.array([d[1], -d[0]])
            for s0, s1 in zip(s, s[1:]):
                p, q, h = a + (b - a) * s0, a + (b - a) * s1, z + R.uniform(-.008, .006); g = R.uniform(.80, 1.06); t = (g * 1.04, g * 1.0, g * R.uniform(.88, .97)); u0, u1 = (ba + (bb - ba) * s0, ba + (bb - ba) * s1) if k else ((p[0], .6), (q[0], .6)); p, q = p + d * .004, q - d * .004; i = .022; low = z - RISE - (.03 if k < N - 1 else .5)
                m.add([(*p, low), (*q, low), (*q, h - i), (*p, h - i)], [[0, 1, 2, 3]], 'step', tint=tuple(.86 * x for x in t)); m.add([(*p, h - i), (*q, h - i), (*(q - o * i), h), (*(p - o * i), h), (*u1, h), (*u0, h)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'step', tint=t)
            m.add([(*(a - o * .02), z - RISE - .02), (*(b - o * .02), z - RISE - .02), (*(b - o * .02), z - .014), (*(a - o * .02), z - .014), (*(bb if k else (b[0], .6)), z - .014), (*(ba if k else (a[0], .6)), z - .014)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'step', tint=(.4, .38, .35))      # dark joints behind the stones
PARTS = [front, cornice, attic, lambda m: [tower(m, u) for u in (CU, W - CU)], west, nave, annex]

# ---------------------------------------------------------------- far
def far(m):
    """About 1,400 triangles, one material, colours of church_build.FLAT."""
    FRONT = LINE[:3] + LINE[-3:]      # straight: flat() drops faces under 0.1 m2, also the small steps of the cornice
    q = lambda F, y0, y1, z0, z1, o, mat, t=(1, 1, 1): F.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat, tint=t)
    skirt(m, FRONT, [(0, .3), (0, ZA)], 'plaster', G); skirt(m, FRONT, [(0, ZA), (0, 17.6), (.5, 17.9)], 'plaster', G); skirt(m, FRONT, [(.5, 17.9), (.56, ZE), (-1.2, ZE + .05)], 'trim', OLD); F = Mesh()
    for y in (0, 2.59, W - PW, W - 1.36): q(F, y, y + 1.36, .3, ZA, .03, 'stone', S)
    stand(m, F, (0, 0), (W, 0)); F = Mesh()
    for s in (-1, 0, 1): c = C + s * 3.70; q(F, c - 1, c + 1, 11.74, 15.01, .03, 'trim', T); q(F, c - .7, c + .7, 12.06, 14.71, .06, 'curtain'); q(F, c - 1.25, c + 1.25, 15.4, 15.8, .2, 'trim', T); s and [q(F, C + s * 3.70 - .95, C + s * 3.70 + .95, 3, 6.9, .03, 'trim', T), q(F, C + s * 3.70 - .63, C + s * 3.70 + .63, 3, 6.1, .06, 'dark', (1.2, 1.3, 1.4)), q(F, c - .68, c + .68, 9.97, 10.83, .05, 'curtain')]
    q(F, C - 1.6, C + 1.6, 3, 8.5, .03, 'trim', T); F.add([(.3, C - 1.9, 8.5), (.3, C + 1.9, 8.5), (.3, C, 9.85)], [[0, 1, 2]], 'trim', tint=T); q(F, C - 1.07, C + 1.07, 3, 7.58, .06, 'dark', (1.2, 1.3, 1.4)); stand(m, F, (0, 0), (W, 0))
    F = Mesh(); q(F, 3.2, W - 3.2, ZE, 19.86, 0, 'plaster', G); q(F, 3.2, W - 3.2, ZE, 19.86, -.6, 'plaster', G); m_ = [(C - 3, 19.8), (C + 3, 19.8), (C + 2.9, 20.6), (C + 2.2, 20.9), (C + 1.75, 22.3), (C + 1.75, 24.9), (C + 2.0, 25.3), (C, 26.56), (C - 2.0, 25.3), (C - 1.75, 24.9), (C - 1.75, 22.3), (C - 2.2, 20.9), (C - 2.9, 20.6)]
    kit.slab(F, m_, [], -.7, .1, 'plaster', G); box(F, 0, .25, C - 1.7, C + 1.7, ZE, 20.2, 'plaster', tint=G); q(F, C - .57, C + .57, 20.4, 23.2, .13, 'plaster', (.55, .55, .56)); stand(m, F, (0, ATT), (W, ATT)); kit.loft(m, C, ATT + .24, [(.5, 26.2), (.36, 27.6), (.5, 28.36)], 0, 4, .5, 'plaster', G); tube(m, [(C, ATT + .24, 28.3), (C, ATT + .24, 29.9)], .05, 'iron', 3); tube(m, [(C - .42, ATT + .24, 29.4), (C + .42, ATT + .24, 29.4)], .08, 'iron', 3)
    for cu in (CU, W - CU):
        p = octa(cu, 2.45, 1.8, 2.1, .5); skirt(m, p, [(.06, ZE), (.14, 20.46), (-.1, 20.54), (-.1, 25.3), (.4, 25.9)], 'plaster', G, True); skirt(m, p, [(.4, 25.9), (.4, 26.26), (-.17, 26.4), (-.17, 26.95), (-.8, 27.0)], 'trim', (.86, .85, .83), True)
        for i in (0, 2, 4, 6): F = Mesh(); w = math.dist(p[i], p[i + 1]) / 2; pane(F, arched(w, 1.0, 21.42, 23.45, 23.95, 4), [], -.08, 'dark', (1.6, 1.6, 1.6)); stand(m, F, p[i], p[i + 1])
        for (h, z), (h2, z2) in zip(b := [BULB[i] for i in (0, 3, 5, 8, 10, 13, 15, 17, 20, 24)], b[1:]): o, o2 = octa(cu, 2.45, h, h * 1.06, h * .42), octa(cu, 2.45, h2, h2 * 1.06, h2 * .42); m.add([(*a, z) for a in o] + [(*a, z2) for a in o2], [[i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i] for i in range(8)], 'plaster', tint=(.9, .9, .9))
        tube(m, [(cu, 2.45, 30.8), (cu, 2.45, 32.5)], .05, 'iron', 3); tube(m, [(cu - .36, 2.45, 32.0), (cu + .36, 2.45, 32.0)], .09, 'iron', 3)
    for a, b, z in (((1.1, 23.6), (1.1, 5.1), 3.6), ((17.3, 5.1), (17.3, 23.6), 9.8)):
        F = Mesh(); q(F, 0, 18.5, z, 17.9, 0, 'plaster', G)
        for v in (7.64, 13.8, 20.0): y = abs(v - a[1]); q(F, y - .85, y + .85, 12.15, 14.65, .03, 'trim', T); q(F, y - .6, y + .6, 12.4, 14.4, .05, 'dark')
        for v in (10.7, 16.9, 23.1): y = abs(v - a[1]); q(F, y - .43, y + .43, z, ZA, .04, 'stone', S)
        if z < 5: q(F, 0, 18.5, z, 7.05, .06, 'stone', S); q(F, 9.3, 10.5, 8.2, 11.0, .06, 'azulejo')
        stand(m, F, a, b)
    F = Mesh(); [q(F, y, y + 1.5, 2.4, ZA, .03, 'stone', S) for y in (0, 3.6)]; q(F, 1.95, 3.25, 8.0, 9.8, .03, 'azulejo'); stand(m, F, (0, 5.1), (0, 0)); F = Mesh(); pane(F, [(0, 2.4), (16.2, 2.4), (16.2, 17.9), (8.1, 21.7), (0, 17.9)], [], 0, 'plaster', G); stand(m, F, (17.3, 23.6), (1.1, 23.6)); pane(F := Mesh(), [(1.1, 17.5), (17.3, 17.5), (9.2, 21.7)], [], 0, 'plaster', G); stand(m, F, (0, .92), (W, .92))
    m.add([(.72, 23.75, 17.93), (.72, 1, 17.93), (9.2, 1, 21.75), (9.2, 23.75, 21.75), (17.68, 1, 17.93), (17.68, 23.75, 17.93)], [[0, 1, 2, 3], [4, 5, 3, 2]], 'tile'); m.add([(.72, 23.75, 17.92), (.72, 1, 17.92), (1.1, 1, 17.85), (1.1, 23.75, 17.85), (17.68, 1, 17.92), (17.68, 23.75, 17.92), (17.3, 23.75, 17.85), (17.3, 1, 17.85)], [[3, 2, 1, 0], [7, 6, 5, 4]], 'plaster', tint=(.62, .60, .56))
    top = lambda u: 12.1 - .44 * (u - 17.3)
    for a, b in zip(ANNEX, ANNEX[1:]): m.add([(*a, -.1), (*b, -.1), (*b, top(b[0])), (*a, top(a[0]))], [[0, 1, 2, 3]], 'plaster', tint=G)
    p = [(17.0, 1.5), (18.9, 1.72), (22.12, 5.25), (22.1, 14.5), (17.95, 23.9), (17.0, 23.9)]; m.add([(u, v, top(u) + .05) for u, v in p], [list(range(6))], 'tile')
    for k in range(0, N, 3): z = Z0 - RISE * k; e, f = (((a - .9, b), *q) for (a, b), *q in (edge(k), edge(max(k - 3, 0)))); m.add([(*p, z) for p in e] + [(*p, z) for p in ([(x, .4) for x, _ in e] if not k else f)] + [(*p, z - .6) for p in e], [[0, 1, 4, 3], [1, 2, 5, 4], [6, 7, 1, 0], [7, 8, 2, 1]], 'step')
