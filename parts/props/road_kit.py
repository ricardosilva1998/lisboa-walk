# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Things of the avenues, for placing by the hundred: lamps, traffic light on an arm, parking meter, bus shelter and stop, benches, recycling pillars, charging post, hydrant, metro post and stairs.

road_kit.glb, nodes <name> and <name>_far, made by terrace_kit_build.py -- road_kit. In Blender: import road_kit as rk; rk.lamp(2); far=True: light form.
Origin on the ground, metres. +Y is the front: the road for lamps, light arm, shelter, stop, charger; the walker for the rest. The light arm stands on the right kerb and its signals look to -X, at the cars that come.
Where each goes: docs/objects-rest-of-lisbon.md. Photos looked at: the same table. No photo, size by norm: charger, hydrant_light. No words, no names on anything."""
import math, random
import numpy as np
from mathutils import Matrix
import details
from details import Bag, T, piece
from terrace_kit import stone, rod, I
GREEN, IRON, STEEL, GOLD = np.array((.020, .034, .029)), (.014, .015, .016), np.array((.46, .47, .47)), (.52, .32, .055)
BLUE, WOOD, STONE = (.010, .070, .285), np.array((.170, .062, .030)), np.array((.56, .54, .49))
def finish(g, *a):
    """Paint that has stood in the sun for years: a quarter of the colour gone, a little paler. Dirt is not in here: used() of skin.js, wave 3"""
    for i, c in enumerate(g.c): c = np.asarray(c, float); y = (c[..., :3] @ (.3, .5, .2))[..., None]; q = c.copy(); q[..., :3] = np.where(y > .5, c[..., :3], c[..., :3] * .74 + y * .26 + .012); g.c[i] = q
    return details.finish(g, *a)
def soft(P, k=3):
    """The same path with k steps between its points (Catmull-Rom)"""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = (np.arange(k) / k)[:, None]
    return np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])] + [P[-1:]])
def disc(g, c, ax, r, col, n=10):
    """Flat round plate looking along the unit vector ax"""
    ax = np.array(ax, float); u = np.cross(ax, (0, 0, 1.) if abs(ax[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(ax, u); a = np.arange(n) * math.tau / n
    g.add(np.array(c) + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w), [ax] * n, [(.5, .5)] * n, col, [list(range(n))], 'plain')
def prism(g, prof, w, col, x=0.):
    """Side outline (y, z), anticlockwise seen from +X, drawn out to width w"""
    P = np.array(prof, float); n = len(P)
    for i in range(n): a, b = P[i], P[(i + 1) % n]; g.quad([(x - w / 2, *a), (x + w / 2, *a), (x + w / 2, *b), (x - w / 2, *b)][::-1], col)
    for s in (1, -1): V = [(x + s * w / 2, *p) for p in P]; g.add(V, [(s, 0, 0)] * n, P * .5, col, [list(range(n))[::s]], 'plain')

def _head(g, y, z, s, near):
    """Flat oval lamp head, tip drooping, light below"""
    if not near: g.box((.24, .66, .09), T((0, y + s * .30, z)), 'plain', GREEN, 0); return
    rows = [(0, .00, .06, .035), (.10, -.035, .075, .09), (.32, -.055, .085, .145), (.54, -.06, .06, .13), (.68, -.05, .01, .05)]
    g.loft([(y + s * t, z + a, z + b, w) for t, a, b, w in (rows if s > 0 else rows[::-1])], GREEN * 1.2, n=10, p=.9)
    g.quad([(-.09, y + s * .16, z - .064), (.09, y + s * .16, z - .064), (.09, y + s * .56, z - .066), (-.09, y + s * .56, z - .066)][::-s], (.62, .60, .52))
@piece
def lamp(arms=1, height=9.5, wear=.4, seed=0, level='near'):
    """Dark green avenue lamp with a small gold crown; arms 1: over the road (+Y), 2: to both sides."""
    g = Bag(); near = level == 'near'; h = height; j = h - .75
    if near: g.lathe([(.16, 0), (.16, .03), (.115, .05), (.112, 1.10), (.088, 1.16), (.080, h * .55), (.062, h - .12)], (0, 0, 0), 'plain', GREEN, 10); g.lathe([(.078, j - .09), (.088, j - .03), (.088, j + .05), (.07, j + .11)], (0, 0, 0), 'plain', GREEN, 10)
    else: g.tube([(0, 0, 0), (0, 0, h - .1)], .085, 4, 'plain', GREEN, False)
    for s in (1, -1)[:arms]:
        path = [(0, s * .04, j), (0, s * .32, j + .17), (0, s * .85, j + .34), (0, s * 1.75, j + .47)]; g.tube(soft(path) if near else path[::3], .034 if near else .045, 6 if near else 3, 'plain', GREEN, False); _head(g, s * 1.70, j + .45, s, near)
    if near:
        g.lathe([(.062, h - .12), (.085, h - .10), (.05, h - .05), (.075, h + .02), (.085, h + .06)], (0, 0, 0), 'plain', GOLD, 8)
        for k in range(4): a = k * math.pi / 2 + .4; c, s = math.cos(a), math.sin(a); g.tube([(.08 * c, .08 * s, h + .05), (.10 * c, .10 * s, h + .13), (.02 * c, .02 * s, h + .22)], .012, 3, 'plain', GOLD, False)
        g.box((.05, .05, .07), T((0, 0, h + .24)), 'plain', GOLD, .012)
    else: g.box((.15, .15, .3), T((0, 0, h + .10)), 'plain', GOLD, 0)
    return finish(g, f'lamp_{arms}', level, wear, seed)

def _signal(g, y, z, near, x=0.):
    """Three lamps looking to -X, red lit; z = middle"""
    g.box((.17, .32, .98), T((x, y, z)), 'plain', IRON, .02 if near else 0)
    for c, dz in (((.80, .030, .018), .31), ((.085, .045, .004), 0), ((.004, .055, .028), -.31)):
        disc(g, (x - .089, y, z + dz), (-1, 0, 0), .105, c, 10 if near else 4)
        if near:
            a = np.radians(np.linspace(-15, 195, 7)); p = [(y + .125 * math.cos(q), z + dz + .125 * math.sin(q)) for q in a]
            for (y0, z0), (y1, z1) in zip(p, p[1:]): g.quad([(x - .085, y0, z0), (x - .27, y0, z0), (x - .27, y1, z1), (x - .085, y1, z1)], IRON, both=True)
@piece
def light_arm(reach=5.4, wear=.4, seed=0, level='near'):
    """Traffic light on one long curve over the road, a second head on the post."""
    g = Bag(); near = level == 'near'; k = reach / 5.4
    path = [(0, 0, 0), (0, 0, 3.2), (0, .10 * k, 4.2), (0, .42 * k, 4.95), (0, 1.0 * k, 5.52), (0, 1.9 * k, 5.88), (0, 3.4 * k, 6.05), (0, 5.4 * k, 6.10)]
    g.tube(np.vstack([path[:1], soft(path[1:], 3)]) if near else [path[i] for i in (0, 1, 3, 5, 7)], .062, 8 if near else 4, 'plain', GREEN)
    if near: g.lathe([(.15, 0), (.15, .03), (.105, .06), (.10, .95), (.07, 1.02)], (0, 0, 0), 'plain', GREEN, 10)
    _signal(g, reach + .12, 6.02, near); _signal(g, 0, 2.75, near, -.16)
    if near:
        for z in (2.45, 3.05): g.box((.10, .05, .04), T((-.07, 0, z)), 'plain', IRON, 0)
        g.box((.20, .26, .34), T((0, -.17, 1.55)), 'plain', IRON, .015)      # control box behind the post
    return finish(g, 'light_arm', level, wear, seed)

@piece
def meter(wear=.5, seed=0, level='near'):
    """Parking meter: blue sheet-steel box with a sloping top."""
    g = Bag(); near = level == 'near'; w = .44
    prism(g, [(-.15, .06), (.15, .06), (.15, 1.54), (.13, 1.60), (-.15, 1.72)] if near else [(-.15, 0), (.15, 0), (.15, 1.56), (-.15, 1.72)], w, BLUE)
    f = lambda x0, z0, x1, z1, c, d=.004: g.quad([(x1, .15 + d, z0), (x0, .15 + d, z0), (x0, .15 + d, z1), (x1, .15 + d, z1)], c)
    if near:
        g.box((w - .03, .27, .07), T((0, 0, .035)), 'plain', IRON, 0); g.box((w + .02, .02, .025), T((0, .155, 1.555)), 'plain', np.array(BLUE) * .7, 0)
        g.box((.34, .016, .40), T((0, .152, 1.30)), 'plain', (.055, .058, .062), .005); f(-.12, 1.34, .12, 1.46, (.10, .13, .11), .013)
        for i in range(12): f(-.13 + (i % 4) * .035, 1.18 + (i // 4) * .042, -.105 + (i % 4) * .035, 1.21 + (i // 4) * .042, (.42, .43, .43), .013)
        f(.045, 1.19, .13, 1.205, (.004,) * 3, .013); f(.045, 1.25, .13, 1.30, (.50, .30, .02), .013); f(-.15, .78, .15, .98, (.003, .02, .085)); g.box((.30, .03, .02), T((0, .155, .985)), 'plain', np.array(BLUE) * .8, 0)
        for z in (.30, .55): f(-.20, z, .20, z + .006, np.array(BLUE) * .35)
        f(-.20, .995, -.13, 1.075, (.72, .72, .70)); f(-.20, 1.075, -.13, 1.10, (.02, .22, .06))
        for s in (-1, 1): g.quad([(s * (w / 2 + .003), .10 * s, 1.18), (s * (w / 2 + .003), -.02 * s, 1.18), (s * (w / 2 + .003), -.02 * s, 1.30), (s * (w / 2 + .003), .10 * s, 1.30)][::-1], (.72, .72, .70)); g.quad([(s * (w / 2 + .003), .10 * s, 1.12), (s * (w / 2 + .003), -.02 * s, 1.12), (s * (w / 2 + .003), -.02 * s, 1.18), (s * (w / 2 + .003), .10 * s, 1.18)][::-1], (.42, .02, .016))
    else: f(-.17, 1.10, .17, 1.50, (.055, .058, .062))
    return finish(g, 'meter', level, wear, seed)

@piece
def shelter(length=4., tone=(.045, .16, .20), wear=.4, seed=0, level='near'):
    """Bus shelter: thin roof, glass back, poster case carries the -X end, two posts the other. Poster: two plain fields in `tone`."""
    g = Bag(); near = level == 'near'; L, D, H = length, 1.5, 2.45; b = .008 if near else 0; c = GREEN * .9; X = L / 2
    g.box((L + .1, D, .09), T((0, 0, H)), 'plain', c, .02 if near else 0); g.quad([(-X, D / 2 - .06, H - .05), (X, D / 2 - .06, H - .05), (X, -D / 2 + .06, H - .05), (-X, -D / 2 + .06, H - .05)][::-1], (.50, .50, .47))
    px = -X + .10; g.box((.15, 1.28, 1.95), T((px, 0, 1.33)), 'plain', c, .012 if near else 0); g.box((.10, .9, .36), T((px, 0, .18)), 'plain', IRON, 0); g.box((.10, .9, .14), T((px, 0, H - .1)), 'plain', IRON, 0)
    for s in (-1, 1):
        x = px + s * .079
        for z0, z1, q in ((.46, 1.28, np.array(tone)), (1.28, 2.20, np.array((.62, .60, .53)))): v = [(x, -.55, z0), (x, .55, z0), (x, .55, z1), (x, -.55, z1)]; g.quad(v if s > 0 else v[::-1], q)
    for y in (D / 2 - .10, -D / 2 + .10): g.box((.06, .06, H - .04), T((X - .08, y, (H - .04) / 2)), 'plain', c, b)
    yb = -D / 2 + .10; g.box((L - .3, .035, .05), T((.03, yb, 2.18)), 'plain', c, 0); g.box((L - .3, .035, .05), T((.03, yb, .32)), 'plain', c, 0)
    n = 3
    for i in range(n):
        w = (L - .32) / n; x = -X + .20 + (i + .5) * w; v = [(x - w / 2 + .01, yb, .35), (x + w / 2 - .01, yb, .35), (x + w / 2 - .01, yb, 2.15), (x - w / 2 + .01, yb, 2.15)]; g.quad(v, (.10, .14, .13), mat='screen_glass', both=True)
        if i: g.box((.03, .03, 2.38), T((x - w / 2, yb, 1.19)), 'plain', c, 0)
    if near:
        for i in range(3): g.quad([(-X + .2, yb + .004, 1.42 + i * .05), (X - .12, yb + .004, 1.42 + i * .05), (X - .12, yb + .004, 1.435 + i * .05), (-X + .2, yb + .004, 1.435 + i * .05)], (.66, .68, .66), both=True)      # white lines, so that nobody walks into the glass
        for k in range(3): g.box((1.7, .095, .03), T((.35, yb + .22 + k * .115, .47)), 'plain', WOOD * (.9 + .1 * k), .006)
        for x in (-.25, .95): g.box((.05, .34, .04), T((x, yb + .33, .435)), 'plain', IRON, 0); g.box((.05, .05, .42), T((x, yb + .33, .21)), 'plain', IRON, 0)
        g.box((.42, .03, .60), T((X - .42, yb + .03, 1.55)), 'plain', c, .006); g.quad([(X - .60, yb + .048, 1.28), (X - .24, yb + .048, 1.28), (X - .24, yb + .048, 1.82), (X - .60, yb + .048, 1.82)][::-1], (.66, .66, .62)); g.quad([(X - .60, yb + .051, 1.72), (X - .24, yb + .051, 1.72), (X - .24, yb + .051, 1.82), (X - .60, yb + .051, 1.82)][::-1], (.62, .38, .02))
        for i in range(5): z = 1.33 + i * .07; g.quad([(X - .57, yb + .051, z), (X - .27 - .04 * (i % 2), yb + .051, z), (X - .27 - .04 * (i % 2), yb + .051, z + .02), (X - .57, yb + .051, z + .02)][::-1], (.25, .25, .25))
    else: g.box((1.7, .34, .05), T((.35, yb + .33, .46)), 'plain', WOOD, 0)
    return finish(g, 'shelter', level, wear, seed)

@piece
def stop_post(wear=.4, seed=0, level='near'):
    """Bus stop: post, plate with a bus sign on both sides, frame for the times. The plate reaches to -Y, away from the road, and is square to it: read from the pavement and by a driver."""
    g = Bag(); near = level == 'near'; YEL = (.66, .40, .012); g.tube([(0, 0, 0), (0, 0, 2.80)], .034, 8 if near else 3, 'plain', STEEL * .7)
    g.box((.46, .024, .58), T((-.27, 0, 2.46)), 'plain', (.70, .70, .67), .004 if near else 0)
    for s in (1, -1):      # yellow head, dark bus
        q = lambda x0, z0, x1, z1, c, d=.0145: g.quad([(-.27 + s * x1, s * d, z0), (-.27 + s * x0, s * d, z0), (-.27 + s * x0, s * d, z1), (-.27 + s * x1, s * d, z1)], c)
        q(-.225, 2.62, .225, 2.745, YEL)
        if near:
            q(-.15, 2.30, .15, 2.52, (.03, .035, .04)); [q(-.13 + i * .068, 2.41, -.075 + i * .068, 2.49, (.62, .64, .62), .017) for i in range(4)]; [disc(g, (-.27 + s * x, s * .017, 2.30), (0, s, 0), .034, (.03, .035, .04), 8) for x in (-.085, .085)]
            q(-.17, 2.20, .17, 2.225, (.25, .25, .25)); g.quad([(s * .13, s * .046, 1.20), (-s * .13, s * .046, 1.20), (-s * .13, s * .046, 1.62), (s * .13, s * .046, 1.62)], (.66, .66, .62)); [g.quad([(s * .10, s * .048, z), (-s * .10, s * .048, z), (-s * .10, s * .048, z + .015), (s * .10, s * .048, z + .015)], (.22, .22, .22)) for z in np.arange(1.25, 1.55, .055)]
        else: q(-.15, 2.28, .15, 2.52, (.10, .11, .12))
    g.box((.30, .085, .46), T((0, 0, 1.41)), 'plain', STEEL * .55, .006 if near else 0)
    if near: g.lathe([(.09, 0), (.09, .012), (.036, .02)], (0, 0, 0), 'plain', STEEL * .5, 8)
    turned = Bag(); turned.put(g, Matrix.Rotation(math.pi / 2, 4, 'Z'))      # out of the way of the bus, faces up and down the street
    return finish(turned, 'stop_post', level, wear, seed)

@piece
def bench(back=False, wear=.7, seed=0, level='near'):
    """Red-brown slats on two curved iron feet, 1.8 m, with or without back."""
    g = Bag(); near = level == 'near'; r = random.Random(seed); L = 1.8
    for k in range(5 if near else 1): w = .075 if near else .43; g.box((L, w, .036), T((0, -.18 + k * .09 if near else 0, .445 + (.012 if k in (0, 4) and near else 0))), 'plain', WOOD * r.uniform(.8, 1.2), .008 if near else 0)
    if back:
        for k in range(3 if near else 1): z = .60 + k * .105 if near else .70; g.box((L, .032, .08 if near else .29), T((0, -.27 - (z - .60) * .22, z)) @ Matrix.Rotation(math.radians(12), 4, 'X'), 'plain', WOOD * r.uniform(.8, 1.2), .008 if near else 0)
    for x in (-.62, .62):
        for s in (-1, 1): p = [(x, s * .03, .42), (x, s * .06, .26), (x, s * .13, .12), (x, s * .23, .015)]; g.tube(p if near else p[::3], .020 if near else .024, 5 if near else 3, 'plain', IRON, near)
        g.box((.05, .44, .03), T((x, 0, .415)), 'plain', IRON, 0)
        if near: g.box((.055, .10, .02), T((x, .235, .01)), 'plain', IRON, 0); g.box((.055, .10, .02), T((x, -.235, .01)), 'plain', IRON, 0)
        if back: p = [(x, -.20, .42), (x, -.255, .56), (x, -.32, .86)]; g.tube(p if near else p[::2], .018, 4 if near else 3, 'plain', IRON, near)
    return finish(g, 'bench_back' if back else 'bench', level, wear, seed)

@piece
def recycle(colour='blue', wear=.6, seed=0, level='near'):
    """One pillar of a sunk recycling place on its own cover, 1.7 x 1.9 m; put 3 to 5 side by side, 1.7 m apart. Stripe tells the kind."""
    g = Bag(); near = level == 'near'; c = dict(blue=(.012, .10, .42), yellow=(.68, .42, .012), green=(.02, .24, .05), grey=(.05, .05, .055))[colour]; W, D, H = .72, .62, 1.0; P = .03
    for size, at, q in (((1.70, 1.90, P), (0, 0, P / 2), STONE * .95), ((1.50, 1.70, .006), (0, 0, P + .003), STEEL * .62), ((1.38, 1.58, .010), (0, 0, P + .005), STONE * .72)): g.box(size, T(at), 'plain', q, 0)
    a = np.linspace(0, math.pi, 11 if near else 5); top = [(D / 2 * math.cos(q), P + H + .27 * math.sin(q)) for q in a]; prism(g, [(-D / 2, P), (D / 2, P), *top], W, STEEL * .62)
    if near:      # round the barrel top smooth: same faces, normals from the axis
        k = 2 + 1
        for i in range(k - 1, k - 1 + len(top) - 1): v = g.v[-2 - len(top) - 2 + i]; n = np.array([(0, p[1] / (D / 2) ** 2, max(p[2] - P - H, 0) / .27 ** 2) for p in v]); g.n[-2 - len(top) - 2 + i] = n / np.linalg.norm(n, axis=1)[:, None]
        t = [(1.012 * y, P + H + (z - P - H) * 1.02) for y, z in top[1:6]]
        for (y0, z0), (y1, z1) in zip(t, t[1:]): g.quad([(.27, y0, z0), (-.27, y0, z0), (-.27, y1, z1), (.27, y1, z1)], STEEL * .42)      # lid
        g.tube([(-.12, D / 2 + .01, P + H + .07), (-.12, D / 2 + .05, P + H + .07), (.12, D / 2 + .05, P + H + .07), (.12, D / 2 + .01, P + H + .07)], .009, 4, 'plain', IRON, False); g.box((W + .012, D + .012, .02), T((0, 0, P + H - .01)), 'plain', STEEL * .40, 0); g.box((W + .02, D + .02, .05), T((0, 0, P + .025)), 'plain', STEEL * .30, 0)
        for s in (-1, 1): g.box((.07, .02, .02), T((s * .28, D / 2 + .005, .60)), 'plain', IRON, 0)
        for x, y in ((-.62, .72), (.62, .72), (-.62, -.72), (.62, -.72)): g.box((.09, .05, .012), T((x, y, P + .008)), 'plain', IRON, 0)
    for s in (1, -1): y = s * (D / 2 + .004); g.quad([(s * .30, y, .74), (-s * .30, y, .74), (-s * .30, y, .98), (s * .30, y, .98)], c)
    if near: y = D / 2 + .007; g.quad([(.26, y, .78), (.06, y, .78), (.06, y, .94), (.26, y, .94)], (.70, .70, .67)); [g.quad([(0, y, .80 + k * .05), (-.24 + .05 * (k % 2), y, .80 + k * .05), (-.24 + .05 * (k % 2), y, .818 + k * .05), (0, y, .818 + k * .05)], (.70, .70, .67)) for k in range(3)]
    return finish(g, 'recycle_' + colour, level, wear, seed)

@piece
def charger(wear=.3, seed=0, level='near'):
    """Charging post for two cars: pale case, dark screen head, a socket and a hanging cable on each side."""
    g = Bag(); near = level == 'near'; W, D, H = .38, .24, 1.55; pale = np.array((.60, .61, .60))
    g.box((W, D, H - .42), T((0, 0, .04 + (H - .42) / 2)), 'plain', pale, .03 if near else 0); g.box((W, D, .36), T((0, 0, H - .18)), 'plain', (.018, .020, .022), .03 if near else 0); g.box((W + .01, D + .01, .025), T((0, 0, H - .37)), 'plain', (.02, .42, .20), 0)
    if near:
        g.box((W + .08, D + .08, .04), T((0, 0, .02)), 'plain', STEEL * .5, .006); g.quad([(.12, D / 2 + .004, H - .24), (-.12, D / 2 + .004, H - .24), (-.12, D / 2 + .004, H - .08), (.12, D / 2 + .004, H - .08)], (.05, .10, .13)); disc(g, (0, D / 2 + .004, H - .29), (0, 1, 0), .022, (.45, .46, .46), 8)
        g.quad([(.13, D / 2 + .004, .62), (-.13, D / 2 + .004, .62), (-.13, D / 2 + .004, .86), (.13, D / 2 + .004, .86)], (.02, .30, .16))
        for s in (-1, 1):
            g.box((.05, .13, .16), T((s * (W / 2 + .02), 0, 1.02)), 'plain', IRON, .01); g.tube([(s * (W / 2 + .05), .02, 1.02), (s * (W / 2 + .11), .03, .96)], .026, 6, 'plain', IRON)
            g.tube([(s * (W / 2 + q), y, z) for q, y, z in ((.11, .03, .96), (.13, .06, .78), (.11, .10, .52), (.07, .06, .34), (.05, -.02, .30), (.06, -.09, .42), (.03, -.09, .66), (.0, -.06, .80))], .014, 5, 'plain', IRON, False)
    return finish(g, 'charger', level, wear, seed)

@piece
def hydrant_light(wear=.6, seed=0, level='near'):
    """Pillar hydrant, red, two outlets with caps."""
    g = Bag(); near = level == 'near'; R = (.36, .018, .012)
    if not near: g.tube([(0, 0, 0), (0, 0, .73)], .085, 5, 'plain', R); g.box((.28, .10, .09), T((0, 0, .47)), 'plain', R, 0); return finish(g, 'hydrant_light', level, wear, seed)
    g.lathe([(.13, 0), (.13, .025), (.085, .035), (.078, .10), (.078, .38), (.098, .41), (.098, .55), (.105, .56), (.105, .585), (.085, .60), (.06, .665), (.028, .69), (.026, .73), (0, .73)], (0, 0, 0), 'plain', R, 12)
    for s in (-1, 1): g.tube([(s * .08, 0, .48), (s * .135, 0, .48)], .042, 8, 'plain', R, False); g.tube([(s * .125, 0, .48), (s * .155, 0, .48)], .050, 6, 'plain', STEEL * .6); g.box((.02, .024, .024), T((s * .163, 0, .48)), 'plain', STEEL * .5, 0)
    g.box((.05, .02, .07), T((0, .10, .48)), 'plain', STEEL * .55, .005); [g.box((.024, .024, .02), T((.108 * math.cos(a), .108 * math.sin(a), .03)), 'plain', IRON, 0) for a in np.arange(6) * math.tau / 6]
    return finish(g, 'hydrant_light', level, wear, seed)

@piece
def metro_post(wear=.8, seed=0, level='near'):
    """Stone post with the red cube of the underground, a plain white field where the letter would be."""
    g = Bag(); near = level == 'near'; w = .36
    if near: stone(g, [((w, w, 1.36), (0, 0, .68), .008), ((w, w, 1.30), (0, 0, 2.02), .008)], seed, 1.05)
    else: g.box((w, w, 2.67), T((0, 0, 1.335)), 'plain', STONE, 0)
    g.box((w + .03, w + .03, .46), T((0, 0, 2.93)), 'plain', (.50, .016, .020), .012 if near else 0)
    if near:
        for ax in range(4): M = Matrix.Rotation(ax * math.pi / 2, 4, 'Z'); s = Bag(); y = w / 2 + .019; s.quad([(.13, y, 2.78), (-.13, y, 2.78), (-.13, y, 2.82), (.13, y, 2.82)], (.72, .72, .70)); g.put(s, M)
    return finish(g, 'metro_post', level, wear, seed)

@piece
def metro_stairs(width=2.4, wear=.8, seed=0, level='near'):
    """Stairs down with stone parapet on three sides, entered from +Y; the ground needs a hole of width x 5.3 m, y -5.3 to 0. Behind the last step a dark passage."""
    g = Bag(); near = level == 'near'; n, rise, go = 18, .165, .295; W, t, h = width, .32, 1.02; L = n * go; Z = -n * rise
    if near: stone(g, [((t, L / 3 - .006, h), (s * (W + t) / 2, -L * (k + .5) / 3, h / 2), .012) for s in (-1, 1) for k in range(3)] + [((W / 2 + t - .003, t, h), (s * (W / 2 + t) / 2, -L - t / 2, h / 2), .012) for s in (-1, 1)], seed, 1.0)
    else:
        for s in (-1, 1): g.box((t, L, h), T((s * (W + t) / 2, -L / 2, h / 2)), 'plain', STONE, 0)
        g.box((W + 2 * t, t, h), T((0, -L - t / 2, h / 2)), 'plain', STONE, 0)
    S = STONE * .80; X = W / 2
    for k in range(n if near else 0): y, z = -k * go, -k * rise; g.quad([(X, y, z - rise), (-X, y, z - rise), (-X, y, z), (X, y, z)][::-1], S * .8); g.quad([(-X, y - go, z - rise), (X, y - go, z - rise), (X, y, z - rise), (-X, y, z - rise)], S); g.quad([(-X, y - .05, z - rise + .002), (X, y - .05, z - rise + .002), (X, y - .02, z - rise + .002), (-X, y - .02, z - rise + .002)], (.03, .03, .03))
    if not near: g.quad([(-X, -L, Z), (X, -L, Z), (X, 0, 0), (-X, 0, 0)], S * .85)
    for s in (-1, 1): x = s * X; v = [(x, 0, Z), (x, -L, Z), (x, -L, .0), (x, 0, .0)]; g.quad(v[::s], STONE * .72)
    g.quad([(X, -L + .001, Z), (-X, -L + .001, Z), (-X, -L + .001, Z + 2.25), (X, -L + .001, Z + 2.25)], (.006, .006, .007)); g.quad([(X, -L + .001, Z + 2.25), (-X, -L + .001, Z + 2.25), (-X, -L + .001, 0), (X, -L + .001, 0)], STONE * .6)
    for s in (-1, 1):
        x = s * (X - .07); g.tube([(x, .0, .92), (x, -.25, .92), (x, -L + .1, .92 + Z + .12)], .021, 6 if near else 3, 'plain', STEEL, near)
        if near: [g.box((.07, .02, .02), T((x + s * .035, y, .90 + (y + .25) / (L - .35) * (-Z - .12) if y < -.25 else .90)), 'plain', STEEL * .7, 0) for y in (-.3, -2., -3.7)]
    me = finish(g, 'metro_stairs', level, wear, seed); me.transform(Matrix.Translation((0, 0, Z))); return me      # finish sets the lowest step on 0; the street is 0 here

SET = dict(lamp=lamp, lamp_double=lambda **k: lamp(2, **k), light_arm=light_arm, meter=meter, shelter=shelter, stop_post=stop_post, bench=bench, bench_back=lambda **k: bench(True, **k), recycle_blue=recycle, recycle_yellow=lambda **k: recycle('yellow', **k), recycle_green=lambda **k: recycle('green', **k), charger=charger, hydrant_light=hydrant_light, metro_post=metro_post, metro_stairs=metro_stairs)
