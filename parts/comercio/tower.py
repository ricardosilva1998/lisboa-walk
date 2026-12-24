# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One corner tower as plain meshes, no Blender; used twice. Frame: middle of the ground plan, x out of the front with the porch, y to the right of it seen from inside... as bay.py: o out of a wall, y along it, z up from the pavement.
Sizes from photo 89 (Torreao Nascente, front flat to 1 %) with the laser scan for the height: parapet 26.7 m, wall planes 24.2 m apart."""
from bay import *
from bay import bars as _bars
W2 = 12.1; Q = 4.03; TT = 26.7; E1 = .20          # half the width between wall planes, pitch of the windows, top of the parapet, how far pilasters stand out
G0, G1 = 2.50, 5.30; M0, M1 = 7.85, 11.85; U0, U1 = 16.75, 20.50; AW = .84          # windows of the three storeys: sill and head; half width
BASE = [(.16, FOOT), (.16, .42), (.12, .46), (.12, 1.02), (.05, 1.10), (.0, 1.15)]
S1 = [(0, 6.62), (.05, 6.64), (.05, 6.84), *ogee(.06, 6.86, .18, 7.00), (.30, 7.02), (.30, 7.20), *ovolo(.32, 7.22, .38, 7.32), (.38, 7.38), (.10, 7.46), (.10, 7.76), (.04, 7.82), (0, 7.85)]
S2 = [(0, 14.72), (.05, 14.74), (.05, 14.98), (.02, 15.0), (.02, 15.30), *ogee(.04, 15.32, .20, 15.50), (.48, 15.52), (.48, 15.72), *ovolo(.50, 15.74, .62, 15.88), (.62, 15.94), (.10, 16.12), (.10, 16.55), (.05, 16.62), (0, 16.66)]
S3 = [(0, 23.42), (.05, 23.44), (.05, 23.66), (.02, 23.68), (.02, 24.02), *ogee(.04, 24.04, .22, 24.24), (.55, 24.26), (.55, 24.48), *ovolo(.58, 24.50, .74, 24.70), (.76, 24.80), (.0, 25.02)]
S4 = [(.04, 24.95), (.04, 25.30), (.0, 25.34)]; RAIL = [(-.0, 26.38), (.05, 26.42), (.10, 26.50), (.10, 26.62), (.05, TT - .01), (-.2, TT)]
PIERS = [(-W2, -11.02), (-10.82, -9.80), (-2.5 - Q, -1.53 - Q), (-2.5, -1.53), (1.53, 2.5), (1.53 + Q, 2.5 + Q), (9.80, 10.82), (11.02, W2)]
DOWN, SIDEWAYS = .28, .55; STONES = ('stone', 'wall', 'rust', 'crown')          # colour of undersides and of faces across the front: the west front stands in shade all day and showed no relief (photo 99)
def relief(m, across=True, down=DOWN):
    """Undersides and returns darker, with corners of their own, 0.3 mm aside: or weld() smears the dark over the front."""
    v = np.array(m.v, float); own = {}
    for i, (f, k) in enumerate(zip(m.f, m.m)):
        if k not in STONES: continue
        p = v[f]; n = np.cross(p, np.roll(p, -1, 0)).sum(0); n = n / (np.linalg.norm(n) + 1e-12); kind = 1 if n[2] < -.45 else 2 if across and n[1] > .7 else 3 if across and n[1] < -.7 else 0
        if not kind: continue
        g = []
        for j in f:
            if (j, kind) not in own: own[j, kind] = len(m.v); d = ((0, 0, .0003), (0, -.0003, 0), (0, .0003, 0))[kind - 1]; m.v.append(tuple(v[j] + d)); m.t.append(tuple(np.array(m.t[j]) * (down if kind == 1 else SIDEWAYS)))
            g.append(own[j, kind])
        m.f[i] = g
    return m
def under(m, o, y0, y1, z0, z1, dark=.45, mat='stone', low=1.):
    """Face in the shade of what hangs over it: dark at the top, `low` at the bottom."""
    zs = np.linspace(z0, z1, 4); [m.add([(o, y0, a), (o, y1, a), (o, y1, b), (o, y0, b)], [[0, 1, 2, 3]], mat, tint=[(p,) * 3, (p,) * 3, (q,) * 3, (q,) * 3]) for a, b in zip(zs, zs[1:]) for p, q in ((low - (low - dark) * (a - z0) / (z1 - z0), low - (low - dark) * (b - z0) / (z1 - z0)),)]
def loop(e=E1, d=0.):
    """Ground plan with the pilasters standing out by e, all four sides, solid on the left."""
    side = []
    for a, b in [(-W2, -9.80), *PIERS[2:-2], (9.80, W2)]: side += [(W2 + d + e, a), (W2 + d + e, b), (W2 + d, b)] if a == -W2 else [(W2 + d, a), (W2 + d + e, a), (W2 + d + e, b)] + ([(W2 + d, b)] if b < W2 else [])
    side[0] = (W2 + d + e, -W2 - d - e); side[-1] = (W2 + d + e, W2 + d + e); out = []
    for k in range(4): c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]; out += [(c * o - s * y, s * o + c * y) for o, y in side[:-1]]
    return out
def hood(m, kind, y, z, w, f, deep=1.):
    """Straight, bent or pointed hood over a window; z = its foot, w = half width."""
    c = (lambda p: p) if f else COARSE; prof = [(0, 0), *ogee(.02, .01, .13, .11), (.27 * deep, .12), (.27 * deep, .20), *ovolo(.29 * deep, .21, .34 * deep, .28), (.34 * deep, .31)]
    sweep(m, [(0, y - w), (.04, y - w), (.04, y + w), (0, y + w)], [(d, z + q) for d, q in c(prof)] + [(.0, z + .33)], 'stone', False); n = 10 if f else 6; h = w * (.50 if kind == 'tri' else .42); v = w + .34 * deep
    line = [(-v, 0), (0, h), (v, 0)] if kind == 'tri' else [(t, b) for t, b in bow(v, 0, h, n)] if kind == 'bow' else [(-v, 0), (-v * .62, .06), (-v * .34, h * .62), (0, h * 1.25), (v * .34, h * .62), (v * .62, .06), (v, 0)]
    up = [(.05, .10), (.27 * deep, .11), (.27 * deep, .20), (.34 * deep, .30), (.0, .33)]; L = [[(o + .04, y + a, z + .24 + b + r) for a, b in line] for o, r in up]; [strip(m, a, b, 'stone') for a, b in zip(L, L[1:])]
    [m.add([(o + .04, y + s * v, z + .24 + r) for o, r in [(-.04, .0), *up]], [list(range(6))[::s]], 'stone') for s in SIDES]
    prism(m, [(y - v, z + .24), (y + v, z + .24), *[(y + a, z + .24 + b + .1) for a, b in line[::-1]]], 0, .06, 'stone', tint=(.50, .49, .47))
def rails(m, y, z, e, o, h, n, f, mat='iron'):
    box(m, 0, o + .03, y - e - .04, y + e + .04, z - .07, z, mat)
    if f:
        for zz, r in ((z + h, .030), (z + h - .12, .014), (z + .09, .014)): tube(m, [(.02, y - e, zz), (o, y - e, zz), (o, y + e, zz), (.02, y + e, zz)], r, mat, 6, flat=.6)
        balusters(m, y - e, y + e, o, z, h, n, IRON_B, mat, 5); [tube(m, [(o, y + s * e, z), (o, y + s * e, z + h)], .024, mat, 6) for s in SIDES]
    else: [box(m, o - .02, o, y - e, y + e, z + a, z + b, mat) for a, b in ((h - .06, h), (.05, .10))]; [box(m, o - .02, o, t - .025, t + .025, z, z + h, mat) for t in y - e + (np.arange(n // 2) + .5) * 4 * e / n]
def window(m, y, z0, z1, f, cell, curtain=False, rows=3, trans=.32):
    a = AW; lining(p := Mesh(), a, z0, z1, 0, -.42, .05, 'stone', 1); band(p, a, z0, z1, 0, [(0, .03), (0, .06), (.18, .06), (.20, .04), (.24, .04), (.26, .09), (.36, .10), (.37, 0)] if f else [(0, 0), (0, .08), (.37, .09), (.37, 0)], 'stone', 1)
    joinery(p, 0, z0, -.28, 2 * a, z1 - z0, 0, f, cell, pale=True, leaves=2, rows=rows, trans=trans, frame='green'); paste(m, p, lambda v: v + (0, y, 0))
def capital(m, a, b, f):
    y = (a + b) / 2; w = (b - a) / 2; box(m, 0, E1 + .05, a - .03, b + .03, 23.16, 23.42, 'stone', .02 if f else 0); box(m, 0, E1 + .02, a, b, 22.72, 23.16, 'stone')
    for s in SIDES:
        n = 14 if f else 7; c = (y + s * (w - .06), 22.96); prism(m, [(c[0] + .21 * math.cos(t), c[1] + .21 * math.sin(t)) for t in np.linspace(0, math.tau, n + 1)[:-1]], E1, E1 + .13, 'stone', .03 if f else 0)
        if f: ball(m, (E1 + .14, *c), (.05, .08, .08), 'stone', 8, 6)
    if f: [ball(m, (E1 + .06, y + t * .26, 22.80 - .10 * (1 - t * t)), (.08, .10, .08), 'stone', 8, 6) for t in np.linspace(-1, 1, 7)]
def side(f=True, porch=False, cell=1):
    """One front, its wall in the plane o = 0."""
    m = Mesh(); a = AW; ys = [k * Q for k in range(-2, 3)]; edges = [-W2, *[(k + .5) * Q for k in range(-2, 2)], W2]
    for k, y in enumerate(ys):
        l, r = edges[k] - y, edges[k + 1] - y; w = Mesh(); door = porch and k == 2; low = (FOOT, 4.9, 0) if door else (G0, G1, 0); la = 1.30 if door else a; t = Mesh(); pierced(t, 0, l, r, FOOT, 6.7, la, [low], 'rust', 1); t.t = [(.55, .54, .52)] * len(t.t) if door else t.t; pierced(t, 0, l, r, 6.7, 23.5, a, [(M0, M1, 0), (U0, U1, 0)], 'wall', 1); paste(m, t, lambda v, y=y: v + (0, y, 0))
        if door:
            d = Mesh(); lining(d, la, 0, 4.9, 0, -.5, .05, 'stone', 1); box(d, -.52, -.45, -la, la, 0, 4.9, 'green'); [box(d, -.45, -.38, q - .05, q + .05, 0, 3.1, 'iron') for q in np.linspace(-la + .05, la - .05, 5)]; box(d, -.45, -.34, -la, la, 3.05, 3.35, 'iron'); [box(d, -.45, -.41, q - .02, q + .02, 3.35, 4.85, 'iron') for q in np.linspace(-la, la, 16 if f else 8)]; [box(d, -.46, -.44, s * .62 - .5, s * .62 + .5, .5, 2.9, 'pane') for s in SIDES]; d.t = [(.55, .54, .52)] * len(d.t); paste(m, d, lambda v, y=y: v + (0, y, 0))
        else: window(m, y, G0, G1, f, cell + k, rows=2); box(m, 0, .16, y - a - .5, y + a + .5, G0 - .22, G0, 'stone', .02 if f else 0)
        window(m, y, M0, M1, f, cell + k + 5); window(m, y, U0, U1, f, cell + k + 10); mid = k == 2; e = abs(k - 2)
        for z1, kind in ((M1, ('ogee', 'bow', 'tri')[e]), (U1, ('bow', 'tri', 'bow')[e])):
            box(m, 0, .06, y - 1.22, y + 1.22, z1 + .36, z1 + .80, 'stone'); under(m, .064, y - 1.21, y + 1.21, z1 + .38, z1 + .79); hood(m, kind, y, z1 + .78, 1.34 + .1 * mid, f, 1.9 if mid else 1.5)
            for s in SIDES if mid else (): p = y + s * 1.36; box(m, 0, .20, p - .13, p + .13, z1 - .55, z1 + .78, 'stone', .03 if f else 0); box(m, 0, .12, p - .10, p + .10, z1 - 1.5, z1 - .55, 'stone', .03 if f else 0); ball(m, (.20, p, z1 - .42), (.10, .12, .16), 'stone', 8, 6) if f else None
        if f: box(m, 0, .03, y - 1.15, y + 1.15, 13.95, 14.45, 'stone', .015); [box(m, 0, .035, y + s * 1.62 - .22, y + s * 1.62 + .22, G0, G1 + .5, 'rust', .015) for s in SIDES if not door]
        if not (porch and mid): rails(m, y, M0, 1.36, .50, .95, 18, f)
        rails(m, y, U0, a, .06, .85, 12, f)
    for i, (l, r) in enumerate(PIERS):
        l, r = (l - (E1 if i == 0 else 0)), (r + (E1 if i == 7 else 0)); [box(m, 0, d, l, r, z0, z1, mat) for z0, z1, d, mat in ((1.1, 6.7, .09, 'rust'), (7.8, 14.8, E1, 'wall'), (16.6, 22.75, E1, 'wall'))]; capital(m, l + (.17 if i == 0 else 0), r - (.17 if i == 7 else 0), f); box(m, 0, E1, l, r, 23.1, 23.45, 'wall')
    for (_, l), (r, _) in zip(PIERS, PIERS[1:]):                                                # balustrade: between the blocks over the pilasters
        if r - l < 1: continue
        if f: balusters(m, l, r, -.18, 25.34, 1.04, 11, STONE_B, 'stone', 8)
        else: [box(m, -.25, -.11, t - .06, t + .06, 25.34, 26.38, 'stone', back=True) for t in np.linspace(l, r, 12)[:-1] + (r - l) / 22]
    for i, (l, r) in enumerate(PIERS): l, r = min(l, -W2 if i == 0 else 99), max(r, W2 if i == 7 else -99); box(m, -.40, .0, l, r, 25.3, 26.40, 'stone', back=True)
    [box(m, -.40, .0, s * 10.9 - .2, s * 10.9 + .2, 25.3, 26.4, 'stone', back=True) for s in SIDES]
    if porch: porch_(m, f)
    return relief(m)
def porch_(m, f):
    o = 1.75; b = 2.52; c = (lambda p: p) if f else COARSE; k = 20 if f else 10
    for s in SIDES:
        y = s * 2.04; j = len(m.v); lathe(m, [(r, z) for r, z in [(.50, .0), (.50, .18), (.54, .24), (.54, .34), (.46, .42), (.43, .50), (.43, 2.2), (.37, 5.35), (.37, 5.42), (.42, 5.46), (.42, 5.52), (.37, 5.55), (.37, 5.72), (.50, 5.86)]], (o - .55, y, 0), 'stone', k); m.t[j:] = [(1 - .5 * float(np.clip((o - .33 - v[0]) / .6, 0, 1)),) * 3 for v in m.v[j:]]; box(m, o - 1.08, o - .02, y - .53, y + .53, FOOT, .02, 'stone'); box(m, o - 1.07, o - .03, y - .52, y + .52, 5.85, 6.0, 'stone'); box(m, 0, .25, y - .48, y + .48, FOOT, 6.0, 'stone', tint=(.55, .54, .52))
    under(m, .07, -1.56, 1.56, 4.96, 6.0, .3, low=.55)          # the wall over the door, under the porch
    path = [(0, -b), (o, -b), (o, b), (0, b)]; sweep(m, path, c([(0, 6.0), (0, 6.28), (.04, 6.30), (.04, 6.36), (0, 6.38), (0, 6.84), *ogee(.02, 6.86, .16, 7.0), (.28, 7.02), (.28, 7.20), *ovolo(.30, 7.22, .36, 7.32), (.36, 7.40), (0, 7.50), (0, 7.86)]), 'stone', False); m.add([(0, -b, 6.0), (0, b, 6.0), (o, b, 6.0), (o, -b, 6.0)], [[0, 1, 2, 3]], 'stone'); m.add([(0, -b, 7.86), (o, -b, 7.86), (o, b, 7.86), (0, b, 7.86)], [[0, 1, 2, 3]], 'stone')
    m.add([(0, -b, .02), (o + .6, -b - .1, .02), (o + .6, b + .1, .02), (0, b, .02)], [[0, 1, 2, 3]], 'stone')
    for y0, y1 in ((-b, -b + .5), (-1.42, -1.02), (1.02, 1.42), (b - .5, b)): box(m, o - .34, o, y0, y1, 7.86, 8.72, 'stone', back=True)
    for l, r in ((-b + .5, -1.42), (-1.02, 1.02), (1.42, b - .5)): n = round((r - l) / .26); balusters(m, l, r, o - .17, 7.86, .86, n, STONE_B if f else [(.07, 0), (.045, .7), (.07, 1)], 'stone', 8 if f else 4)
    [box(m, .0, o, *sorted((s * b, s * (b - .3))), 8.70, 8.90, 'stone', back=True) for s in SIDES]; box(m, o - .38, o + .05, -b - .05, b + .05, 8.70, 8.90, 'stone', .02 if f else 0, back=True); [box(m, .0, o, *sorted((s * b, s * (b - .2))), 7.86, 8.70, 'stone', back=True) for s in SIDES]
def rings(m, L, folds=0, deep=0., n=32):
    """Closed body through rings (x, y, z, half depth, half width), bottom first, with upright folds."""
    a = np.linspace(0, math.tau, n + 1)[:-1]; w = 1 + deep * np.cos(folds * a); k = len(L); V = [(x + rx * p * math.cos(t), y + ry * p * math.sin(t), z) for x, y, z, rx, ry in L for t, p in zip(a, w)]
    m.add(V, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(k - 1) for j in range(n)] + [list(range(n))[::-1], [(k - 1) * n + j for j in range(n)]], 'stone')
def trophy():
    """Armour before one closed mass of hanging flags, shields leaning at its feet, 4.1 m high; looks to +x, y across. Outline from photo 89: only the points of the lances stand free. Rounded together later in Blender."""
    m = Mesh(); c = 'stone'; b = .2; box(m, -.8, .8, -1.25, 1.2, 0, .22, c, back=True)
    rings(m, [(-.22, y, b + z, x, w) for y, z, x, w in ((-.10, 0, .50, 1.25), (-.12, .7, .50, 1.42), (-.14, 1.6, .44, 1.38), (-.14, 2.3, .36, 1.22), (-.12, 2.75, .26, 1.02), (-.10, 2.95, .12, .80))], 22, .05, 88)          # the cloth behind everything
    rings(m, [(0, 0, b, .55, .75), (0, 0, b + 1.1, .42, .55)])
    rings(m, [(.14, 0, b + 1.02, .50, .68), (.14, 0, b + 1.07, .52, .70), (.12, 0, b + 1.42, .43, .58), (.10, 0, b + 1.72, .36, .48)], 18, .06, 72); rings(m, [(.10, 0, b + z, x, y) for z, x, y in ((1.66, .41, .51), (1.78, .41, .51), (1.82, .34, .44), (2.0, .34, .43), (2.3, .40, .50), (2.58, .40, .58), (2.78, .30, .50), (2.88, .15, .20), (3.05, .13, .13))])
    for s in SIDES: ball(m, (.36, s * .22, b + 2.46), (.20, .25, .22), c, 12, 8); tube(m, [(.10, s * .50, b + 2.70), (.12, s * .64, b + 2.52), (.16, s * .68, b + 2.12)], [.17, .21, .19], c, 12); tube(m, [(.16, s * .69, b + 2.10), (.16, s * .69, b + 2.18)], .225, c, 12, caps=True)
    tube(m, [(.34, -.40, b + 2.78), (.57, -.10, b + 2.48), (.51, .20, b + 2.06), (.38, .40, b + 1.80)], .04, c, 6)
    ball(m, (.12, 0, b + 3.20), (.25, .23, .28), c, 16, 12); tube(m, [(.12, -.26, b + 3.22), (.40, 0, b + 3.19), (.12, .26, b + 3.22)], .04, c, 6); ball(m, (.10, 0, b + 3.48), (.09, .09, .14), c, 8, 6); [ball(m, (.10, y, b + z), (.16, r, r), c, 10, 8) for y, z, r in ((0, 3.73, .17), (-.2, 3.60, .14), (.2, 3.60, .14))]          # helmet with three plumes
    for y0, z0, y1, z1, x in ((-.35, 2.5, -.78, 3.52, -.12), (.32, 2.5, .74, 3.50, -.12), (-1.72, 1.9, -1.92, 2.58, .0), (-1.40, 2.6, -1.56, 3.10, .1), (.98, 2.5, 1.16, 3.02, -.05), (1.18, 2.4, 1.36, 2.98, .12)): e = (y1 - y0) / (z1 - z0); tube(m, [(x, y0, b + z0), (x, y1, b + z1)], .05, c, 8); tube(m, [(x, y1 + e * t, b + z1 + t) for t in (-.06, .06, .20, .40)], [.04, .13, .08, .025], c, 8)
    for s in SIDES: ball(m, (-.12, s * .82, b + 3.30), (.05, .15, .14), c, 8, 6); ball(m, (-.12, s * .56, b + 3.26), (.05, .10, .09), c, 8, 6)          # axe blades
    for x, top, foot, z0, z1, r in ((.02, -1.05, -1.02, .75, 3.0, .40), (.10, -1.42, -1.46, .6, 2.75, .27), (.12, -1.70, -1.78, .3, 2.1, .19), (.02, .80, .86, .8, 2.85, .34), (.14, 1.14, 1.20, .6, 2.6, .24)):          # single flags in front of it: full below, gathered under the point of the lance
        rings(m, [(x, foot + (top - foot) * t, b + z0 + (z1 - z0) * t, r * w * .95, r * w) for t, w in ((0, .45), (.06, .80), (.22, 1.), (.5, .92), (.78, .74), (.94, .52), (1, .25))], 7, .17, 56)
    ball(m, (.02, -1.22, b + 3.12), (.32, .33, .34), c, 14, 10); ball(m, (.30, -1.24, b + 3.02), (.14, .17, .15), c, 8, 6); [ball(m, (.0, -1.22 + s * .24, b + 3.38), (.08, .08, .16), c, 8, 6) for s in SIDES]          # beast's head on the left standard
    for y, w, h in ((-1.24, .40, .60), (.86, .44, .58)):
        ball(m, (.56, y, b + .62), (.13, w, h), c, 20, 12); ball(m, (.68, y, b + .62), (.09, .13, .17), c, 10, 8); t = np.linspace(0, math.tau, 21); [tube(m, [(.60 + .04 * (k < .8), y + w * k * math.cos(a), b + .62 + h * k * math.sin(a)) for a in t], .045, c, 6) for k in (.93, .62)]
    q = [(-.44 + .60 * math.sin(a + .15), b + .62 + .60 * math.cos(a + .15)) for a in np.arange(4) * math.pi / 2]; m.add([(x, y, z) for x in (.36, .60) for y, z in q], [[0, 1, 2, 3], [7, 6, 5, 4], *[[k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4] for k in range(4)]], c); ball(m, (.62, -.44, b + .62), (.05, .14, .14), c, 8, 6)
    ball(m, (.54, .20, b + .32), (.26, .32, .32), c, 12, 8); tube(m, [(.52, .02, b + .60), (.58, .2, b + .84), (.58, .4, b + .66), (.58, .42, b + .3)], [.08, .11, .11, .08], c, 8); return m
FACES = (0, 90, 0, 90)          # turn of the trophy on corner k beyond the corner's own quarter turns: two look to the front, two to the back
def around(m, part, k): c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]; return paste(m, part, lambda v: np.c_[c * (v[:, 0] + W2) - s * v[:, 1], s * (v[:, 0] + W2) + c * v[:, 1], v[:, 2]])
def frame_(f=True):
    """What runs round all four sides: foot (open at the door of the front), string courses, cornice, rail."""
    m = Mesh(); c = (lambda p: p) if f else COARSE; flat = [(o, y) for o, y in ((W2, -W2), (W2, W2), (-W2, W2), (-W2, -W2))]
    foot = Mesh(); sweep(foot, loop(.09), c(BASE), 'wall'); door = [all(foot.v[j][0] > W2 - .01 and abs(foot.v[j][1]) < 1.54 for j in q) and max(foot.v[j][1] for j in q) - min(foot.v[j][1] for j in q) > .2 for q in foot.f]; assert any(door); foot.f, foot.m, foot.s = ([x for x, d in zip(L, door) if not d] for L in (foot.f, foot.m, foot.s)); m.join(foot); [box(m, W2 - .02, W2 + .245, *sorted((s * 1.50, s * 1.532)), FOOT, 1.10, 'wall') for s in SIDES]; sweep(m, loop(.09), c(S1), 'stone'); sweep(m, loop(), c(S2), 'stone'); sweep(m, loop(), c(S3), 'crown'); sweep(m, loop(.04), S4, 'stone'); sweep(m, loop(.04), c(RAIL), 'stone'); z = 26.3; m.add([(o, y, 26.385) for w in (W2 + .04, W2 - .42) for o, y in ((w, -w), (w, w), (-w, w), (-w, -w))], [[k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4] for k in range(4)], 'stone'); i = W2 - .42; sq = [(-i, -i), (i, -i), (i, i), (-i, i)]; o = [(-W2 + .2, -W2 + .2), (W2 - .2, -W2 + .2), (W2 - .2, W2 - .2), (-W2 + .2, W2 - .2)]
    m.add([(*p, TT) for p in o] + [(*p, TT) for p in sq] + [(*p, z) for p in sq], [q for k in range(4) for j in ((k + 1) % 4,) for q in ([k, j, j + 4, k + 4], [k + 4, j + 4, j + 8, k + 8])], 'stone'); m.add([(*p, 25.0) for p in o], [[0, 1, 2, 3]], 'zinc'); m.t = [tuple(np.array(t) * (.6 if any(a < v[2] < a + .25 for a in (6.80, 15.27, 23.99)) else 1)) for v, t in zip(m.v, m.t)]; return relief(m, False, DOWN if f else .55)          # in the shade of the string courses and the cornice
def top(rise=2.0):
    """Low metal roof behind the parapet with its ridge along x, and the flagpole."""
    m = Mesh(); a = W2 - .9; z = 25.3; m.add([(-a, -a, z), (a, -a, z), (a, 0, z + rise), (-a, 0, z + rise), (a, a, z), (-a, a, z)], [[0, 1, 2, 3], [3, 2, 4, 5], [1, 4, 2], [5, 0, 3]], 'zinc'); tube(m, [(0, 0, z), (0, 0, 37.)], .055, 'iron', 6); return m
def tower(f=True):
    m = frame_(f); [around(m, side(f, k == 0, k * 7), k) for k in range(4)]; m.join(top()); t = trophy()
    for k in range(4): c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]; paste(m, t, lambda v: np.c_[c * v[:, 0] - s * v[:, 1], s * v[:, 0] + c * v[:, 1], v[:, 2]] + ((W2 - 1.0) * (c - s), (W2 - 1.0) * (s + c), TT))
    return m
PLACES = [(-77.65, -794.2, -7.0, -1.4, False), (123.95, -796.95, -6.75, 180 - .9, True)]          # west, east: middle, pavement, turn, mirrored
if __name__ == '__main__':
    for f in (True, False): print('fine' if f else 'coarse', tris(side(f, True)), tris(side(f)), tris(frame_(f)), tris(trophy())); v = np.array(tower(f).v); assert np.isfinite(v).all() and abs(v[:, 0]).max() < 15 and 30 < np.sort(v[:, 2])[-200] < 34, (abs(v[:, 0]).max(), v[:, 2].max())
