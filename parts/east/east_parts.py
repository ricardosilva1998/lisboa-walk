# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pieces that stand many times in the row: sashes, balcony railing, wall lantern, dormers, air conditioners, terrace. One mesh each, centred on y = 0; build.py places copies.
Shapes and sizes read on photo 18 (full size), through its solved camera."""
import math, numpy as np
from mesh import *
from fronts import TABLE, parasol_open, tinted, turned
from east_houses import *

def hole(y0, y1, z0, z1, rise=0, n=8): return [(y0, z0), (y1, z0)] + arc(y0, y1, z1 - rise, rise, n)[::-1]
def steps(rise): return 32 if rise > .5 else 12      # of an arch: a round one shows its corners from the pavement with 12
def ring(m, poly, prof, mat, tint=(1, 1, 1)):
    """Mitred moulding round an opening: prof = (inwards, o) from the stone to the glass."""
    n = len(poly); L = [[(o, *p) for p in inset(poly, d)] for d, o in prof]
    for a, b in zip(L, L[1:]): m.add(a + b, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], mat, tint=tint)
def mould(m, prof, y0, y1, mat, tint=(1, 1, 1)):
    """Moulding that returns to the wall at both ends, mitred: prof = (o, z) from bottom to top. y0, y1: its widest ends. tint: one, or one per point of prof."""
    O = max(o for o, _ in prof); P = [[(0, y0 + O - o, z), (o, y0 + O - o, z), (o, y1 - O + o, z), (0, y1 - O + o, z)] for o, z in prof]
    t = tint if np.ndim(tint) == 2 else [tint] * len(P)
    for a, b, p, q in zip(P, P[1:], t, t[1:]): strip(m, a, b, mat, tint=[p] * 4 + [q] * 4)
    m.add(P[0], [[3, 2, 1, 0]], mat, tint=t[0]); m.add(P[-1], [[0, 1, 2, 3]], mat, tint=t[-1])

# ---------------------------------------------------------------- windows
FACE = STONE_OUT - REVEAL; WF = FACE - .032; PANE = WF - .024      # dark green frame, white casements, glass (o)
GREEN = [(-.02, FACE), (.034, FACE), (.040, FACE - .012), (.066, FACE - .012), (.066, PANE - .01)]
WHITE = [(0, WF - .02), (0, WF), (.036, WF), (.046, WF - .014), (.046, PANE - .01)]
def casement(m, panes, poly, z_bars=(), panel=0):
    """One white sash; poly may have an arched top. panel: height of the solid foot of a French window."""
    ring(m, poly, WHITE, 'white'); (y0, z0), (y1, _) = poly[0], poly[1]; y0, y1, z0 = y0 + .046, y1 - .046, z0 + .046; z1 = max(z for _, z in poly) - .046
    if panel:
        zp = z0 + panel; box(m, PANE - .01, WF - .012, y0, y1, z0, zp - .05, 'white'); ring(m, hole(y0 + .05, y1 - .05, z0 + .05, zp - .10), [(0, WF - .012), (.012, WF - .002), (.03, WF - .012)], 'white'); box(m, PANE - .01, WF, y0, y1, zp - .05, zp, 'white'); z0 = zp
    for z in z_bars: box(m, PANE - .005, WF - .004, y0, y1, z - .013, z + .013, 'white')
    e = [z0, *z_bars, z1]; panes += [(y0, y1, p, q) for p, q in zip(e, e[1:])]
def sash(w, h, rise=0, kind='window', gone=False):
    """Joinery of an upper window, sill at z = 0: dark green frame and transom, white fanlight of two panes, two casements of two. gone: the left casement stands open inwards."""
    m, panes = Mesh(), []; a, g = w / 2, .066; ring(m, hole(-a, a, 0, h, rise), GREEN, 'frame'); i = a - g; R = (a * a + rise * rise) / (2 * rise) if rise else 0
    top = lambda y: h - g - (R - math.sqrt(R * R - y * y) if rise else 0); half = lambda s: np.linspace(0, i, 5 if rise else 2)[::-1] * s
    if kind == 'dormer': t0, bars = h - g, [h * .5]
    else:
        zt = ROWS[1][1] - .32 * (ROWS[1][1] - ROWS[1][0]) - DOOR if kind == 'door' else h * .68; t0 = zt - .045; bars = [(6.03 - DOOR if kind == 'door' else (t0 + g) / 2)]
        run(m, [(PANE - .01, t0), (FACE - .006, t0), (FACE, t0 + .012), (FACE, t0 + .05), (FACE - .014, t0 + .062), (FACE - .014, t0 + .09), (PANE - .01, t0 + .09)], -i, i, 'frame', step=9)
        for s in (-1, 1):
            up = [(y, top(y)) for y in half(s)]; z = t0 + .09; casement(m, panes, [(0, z), (i, z)] + up if s > 0 else [(-i, z), (0, z)] + up[::-1])
        box(m, PANE, WF + .008, -.022, .022, t0 + .09, top(0), 'white')
    for s in (-1, 1):
        if gone and s < 0: continue
        casement(m, panes, hole(*sorted((0, s * i)), g, t0), bars, .36 if kind == 'door' else 0)
    if gone:
        q = Mesh(); p = []; casement(q, p, hole(0, i, g, t0), bars, .36 if kind == 'door' else 0); q.v = [(o - WF, y, z) for o, y, z in q.v]
        for y0, y1, z0, z1 in p: q.add([(PANE - WF, y0, z0), (PANE - WF, y1, z0), (PANE - WF, y1, z1), (PANE - WF, y0, z1)], [[0, 1, 2, 3]], 'glass', uv=[(.01, .01), (.11, .01), (.11, .2), (.01, .2)])
        turned(m, q, WF, -i, math.radians(74), 1)
    else: box(m, PANE, WF + .012, -.022, .022, g, t0, 'white')
    return m, panes
H = {r: ROWS[r][1] - ROWS[r][0] for r in ROWS}
SASH = {'rect': (WIDE, H[1]), 'rect_open': (WIDE, H[1], 0, 'window', True), 'arch': (WIDE, H[3], ROWS[3][4]), 'arch_open': (WIDE, H[3], ROWS[3][4], 'window', True), 'door': (WIDE, ROWS[1][1] - DOOR, 0, 'door'),
        'door_open': (WIDE, ROWS[1][1] - DOOR, 0, 'door', True), 'big': (BIG['win'][0], BIG['win'][2] - BIG['win'][1], 0, 'dormer'), 'small': (SMALL['win'][0], SMALL['win'][2] - SMALL['win'][1], 0, 'dormer')}
assert len(SASH) <= 8      # budget in BRIEF.md
PANES = {k: sash(*a)[1] for k, a in SASH.items()}

# ---------------------------------------------------------------- dormers and tiles
CREAM, TRIM = (.80, .765, .69), (.96, .94, .90)      # plaster of the dormers and their lighter mouldings, on the white render sheet
def curve(*k, n=9):
    """Smooth line through control points (Bezier). Copied from the kit, which dropped it on 23 December."""
    k = np.array(k, float); out = []
    for t in np.linspace(0, 1, n):
        p = k.copy()
        while len(p) > 1: p = p[:-1] * (1 - t) + p[1:] * t
        out.append(tuple(p[0]))
    return out
def shell(m, y0, y1, z0, z1, o0, o1, tint=(.05, .046, .042)):
    """Dark space behind an opening: five faces looking out."""
    v = [(o, y, z) for o in (o0, o1) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]; m.add(v, [[4, 5, 6, 7], [0, 4, 7, 3], [5, 1, 2, 6], [0, 1, 5, 4], [7, 6, 2, 3]], 'matte', tint=tint)

PITCH, COURSE = .215, .40                                     # one canal tile; the sheet of east_paint.tiles is 16 by 8 of them
def tile_uv(y, t): return (y / (16 * PITCH), t / (8 * COURSE))
def eave(m, at, y0, y1, mat, tint):
    """Row of real cover tiles along an eave, over the first course of the sheet: at(y, along the slope, off it) -> point."""
    for i in range(math.ceil(y0 / PITCH - .45), math.floor(y1 / PITCH - .55) + 1):
        c = (i + .5) * PITCH; j = .010 * math.sin(i * 12.9898); W = [w * math.pi / 4 for w in range(5)]; k = .92 + .10 * math.sin(i * 78.233); t = tuple(q * k for q in tint)
        v = [at(c + j - r * math.cos(w), s - .055 + j, h + r * math.sin(w)) for s, r, h in ((0, .076, .022), (COURSE, .064, .004)) for w in W]; uv = [tile_uv(c - r * .92 * math.cos(w), s) for s, r in ((.03, .066), (COURSE * .9, .060)) for w in W]
        m.add(v, [[q, q + 1, q + 6, q + 5] for q in range(4)], mat, True, t, uv); m.add(v[:5], [[4, 3, 2, 1, 0]], mat, False, tuple(q * .30 for q in t), uv[:5])
def ridge(m, a, b, mat, tint):
    """Half-round tiles over a ridge or hip from a up to b, each lapping over the one before it."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, round(L / .38)); d = (b - a) / L; s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s); up = np.cross(s, d)
    for i in range(n):
        p, q = a + (b - a) * i / n - d * .02, a + (b - a) * (i + 1) / n + d * .03; k = 1.02 + .12 * math.sin(i * 4.7 + L); v = [tuple(e + s * r * math.cos(w) + up * (r * math.sin(w) + h)) for e, r, h in ((p, .125, -.03), (q, .105, -.045)) for w in np.linspace(math.pi, 0, 5)]
        m.add(v, [[j, j + 1, j + 6, j + 5] for j in range(4)], mat, True, tuple(c * k for c in tint), [tile_uv(PITCH * (.5 + .3 * f), COURSE * g) for g in (.1, .85) for f in (-1, -.5, 0, .5, 1)])
def plane_uv(pts):
    """Tile sheet on any slope: courses run level, tiles run uphill."""
    p = np.array(pts, float); n = np.cross(p - p[0], np.roll(p - p[0], -1, 0)).sum(0); n /= np.linalg.norm(n); n = n if n[2] >= 0 else -n; up = np.array([0, 0, 1.]) - n * n[2]; up /= np.linalg.norm(up); return [tile_uv(q @ np.cross(up, n), q @ up) for q in p]

def dormer(k, wall, mat, tint):
    m = Mesh(); y = 0; o, w, (ww, w0, w1) = -k['back'], k['w'] / 2, k['win']; z0, ze = k['z0'], k['eave']; a = ww / 2; B = lambda *q: box(m, o - .15, o, *q, wall, tint=CREAM)
    B(y - w, y - a, z0, ze - .1); B(y + a, y + w, z0, ze - .1); B(y - a, y + a, z0, w0); B(y - a, y + a, w1, ze - .1); shell(m, y - w + .05, y + w - .05, z0, ze - .1, o - .12, o - .5)
    for s in (-1, 1): c = [(o - .1, y + s * w, z0), (o - .1, y + s * w, ze), (-2.4, y + s * w, ze), (-2.4, y + s * w, z0)]; m.add(c, [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], wall, tint=CREAM)
    v = k['over']; box(m, -2.0, o + v * .7, y - w - v * .7, y + w + v * .7, ze - .10, ze, wall, .02, tint=TRIM); box(m, -2.0, o + v * .35, y - w - v * .35, y + w + v * .35, ze - .22, ze - .1, wall, .02, tint=TRIM); h = v
    if k['top']:
        f = k['foot'] / 2; t = np.linspace(0, 1, 6); flare = [(f - (f - w) * (1 - (1 - q) ** 2.2), z0 + .10 + .62 * q) for q in t]      # the foot sweeps out in a hollow curve, sideways and forward (208, 146)
        prism(m, [(y - f, z0), (y + f, z0)] + [(y + p, z) for p, z in flare] + [(y - p, z) for p, z in flare[::-1]], -1.4, .03, wall, .012, CREAM); run(m, [(.17, z0), (.17, z0 + .05), (.09, z0 + .10), (.045, z0 + .19), (.03, z0 + .30)], y - f, y + f, wall, tint=CREAM, step=9)
        for s in (-1, 1): box(m, 0, .055, *sorted((y + s * (a + .02), y + s * (a + .13))), w0 - .13, w1 + .10, wall, .012, tint=TRIM); box(m, .03, .062, *sorted((y + s * (a + .02), y + s * (a + .19))), w0 - .20, w0 - .12, wall, .01, tint=TRIM)      # raised frame with small ears at its foot
        box(m, 0, .055, y - a - .02, y + a + .02, w1 + .01, w1 + .10, wall, .012, tint=TRIM); box(m, .03, .075, y - a - .02, y + a + .02, w0 - .09, w0 - .01, wall, .012, tint=TRIM); ring(m, hole(y - a + .02, y + a - .02, z0 + .30, w0 - .16), [(0, .03), (.008, .05), (.035, .05), (.045, .03)], wall, TRIM)
        c = [(h, y - w - h, ze), (h, y + w + h, ze), (-2.0, y + w + h, ze + .1), (-2.0, y - w - h, ze + .1), (-.9, y, k['top']), (-3.0, y, k['top'])]
        [m.add([c[i] for i in f], [list(range(len(f)))], mat, False, tint, plane_uv([c[i] for i in f])) for f in ([0, 1, 4], [1, 2, 5, 4], [3, 0, 4, 5])]; m.add([(p, q, r - .06) for p, q, r in c[:4]] + c[:4], [[0, 1, 5, 4], [1, 2, 6, 5], [3, 0, 4, 7], [3, 2, 1, 0]], wall, tint=TRIM)
        rise = lambda a, b: (np.array(b) - a) / np.linalg.norm(np.array(b, float) - a); f0 = rise((h, 0, ze), (-.9, 0, k['top'])); eave(m, lambda q, t, e: (h + f0[0] * t + e * f0[2], q, ze + f0[2] * t - e * f0[0]), -w - h, w + h, mat, tint)
        for s in (-1, 1): f1 = rise((0, s * (w + h), ze), (0, 0, k['top'])); eave(m, lambda q, t, e: (s * -q, s * (w + h) + f1[1] * t, ze + f1[2] * t + e + .0435 * max(0, s * q + h)), min(s * -h, s * 1.9), max(s * -h, s * 1.9), mat, tint); ridge(m, (h - .02, s * (w + h - .02), ze + .02), (-.9, 0, k['top']), mat, tint)
        ridge(m, (-.9, 0, k['top']), (-2.9, 0, k['top']), mat, tint)
    else:
        box(m, -2.2, o + .2, y - w - .1, y + w + .1, ze, ze + .06, wall, tint=TRIM); c = [(o + .2, y - w - .1, ze + .06), (o + .2, y + w + .1, ze + .06), (-2.1, y + w + .1, 18.52), (-2.1, y - w - .1, 18.52)]; m.add(c, [[0, 1, 2, 3]], mat, False, tint, plane_uv(c))
        L = math.hypot(o + 2.3, 18.46 - ze); eave(m, lambda q, t, e: (o + .2 - (o + 2.3) / L * t, q, ze + .06 + (18.46 - ze) / L * t + e), -w - .1, w + .1, mat, tint)
    return m

# ---------------------------------------------------------------- iron
def railing():
    """Cast balusters: bell foot, ring, long vase, ring, bell cap; 14 on the front, two more on each side. z = 0 is the top of the slab."""
    m = Mesh(); w, d, h = BALCONY[0] / 2 - .07, BALCONY[1] - .07, BALCONY[2]; P = [(.036, .05), (.017, .15), (.029, .235), (.016, .27), (.027, .37), (.013, .75), (.027, .80), (.015, .84), (.037, .955)]
    for o, y in [(d, y) for y in np.linspace(-w, w, 14)] + [(k * d, s * w) for k in (.12, .56) for s in (-1, 1)]: lathe(m, P, (o, y, 0), 'iron', 4)
    for z0, z1, t in ((.03, .055, .020), (.955, h, .042)):
        box(m, d - t, d + t, -w - t, w + t, z0, z1, 'iron', 0, True)
        for s in (-1, 1): box(m, 0, d - t, s * w - t, s * w + t, z0, z1, 'iron')
        m.add([(o, s * y, z0) for s in (-1, 1) for o, y in ((0, w - t), (0, w + t), (d - t, w + t), (d - t, w - t))], [[0, 1, 2, 3], [7, 6, 5, 4]], 'iron')
    for y in (-w * .5, w * .5): box(m, d - .015, d + .015, y - .015, y + .015, 0, .04, 'iron')
    return m
def lantern():
    """Wall lantern: scrolled bracket with a caravel in it, six-sided lamp at its end (18, through the camera). y = 0 is the middle of its strip, z as on the wall."""
    m = Mesh(); bar = lambda pts, r=.016, n=3: tube(m, [(o, 0, z) for o, z in pts], r, 'iron', n, up=(0, 1, 0)); bend = lambda *k, r=.021, n=6: bar(curve(*k, n=n), max(r, .017))
    def scroll(o, z, R, a0, turns, r=.021): t = np.linspace(0, 1, max(7, int(abs(turns) * 7))); w = math.radians(a0) + turns * math.tau * t; q = R * (1 - .78 * t); bar(list(zip(o + q * np.cos(w), z + q * np.sin(w))), r + .004 * t)
    L = LAMP_OUT; box(m, .07, .14, -.024, .024, 7.12, 8.26, 'iron', 0, True); box(m, .10, L + .06, -.02, .02, 8.02, 8.075, 'iron', 0, True); tube(m, [(.10, 0, 8.24), (.12, 0, 8.33), (.05, 0, 8.36), (.03, 0, 8.33)], .018, 'iron', 4, up=(0, 1, 0))
    for z in (7.17, 7.77, 8.14): box(m, 0, .08, -.05, .05, z - .015, z + .015, 'iron')
    bar([(1.95, 8.02), (1.83, 7.99), (1.25, 7.53), (.81, 7.51)], .019); bend((.81, 7.51), (.62, 7.38), (.52, 7.22), (.30, 7.36), (.13, 7.20), r=.019); scroll(1.94, 7.93, .09, 60, -1.3)      # lower edge
    scroll(.55, 7.85, .16, 20, 1.6); bend((.70, 7.90), (.72, 7.66), (.46, 7.72), (.52, 7.56), r=.014); scroll(.26, 7.92, .10, 180, -1.5); bend((.36, 7.92), (.34, 7.74), (.20, 7.70), (.14, 7.55)); scroll(.36, 7.54, .13, 150, -1.5); bend((.24, 7.60), (.28, 7.78), (.12, 7.66), (.16, 7.34), (.26, 7.30))
    bend((.97, 8.02), (.94, 7.70), (.70, 7.56), (.56, 7.36), (.36, 7.41), r=.021); scroll(.94, 7.96, .06, 80, 1.3); scroll(.77, 7.95, .07, 120, -1.4); bend((.84, 7.96), (.86, 7.80), (.76, 7.72), (.72, 7.60)); scroll(.68, 7.45, .05, 90, 1.3)
    scroll(1.47, 7.92, .10, 0, 1.6); bend((1.57, 7.92), (1.60, 7.80), (1.52, 7.78)); scroll(1.28, 7.95, .07, 120, -1.3); bend((1.37, 7.93), (1.40, 7.82), (1.30, 7.82), (1.27, 7.76), r=.012)
    hull = [(1.28, 7.79), (1.27, 7.70), (1.19, 7.60), (.96, 7.60), (.90, 7.70), (.88, 7.77), (.96, 7.755), (1.00, 7.725), (1.15, 7.715), (1.19, 7.79)]; n = len(hull)      # caravel: stern castle towards the lamp, planks, three masts, furled sails (18)
    for s in (-1, 1):
        m.add([(o, s * .034, z) for o, z in hull], [list(range(n))[::s]], 'iron')
        for k in range(3): bar_ = [(o, s * .036, 7.635 + .034 * k + .10 * abs(o - 1.08) ** 1.6) for o in np.linspace(.945 - .02 * k, 1.215 + .02 * k, 6)]; tube(m, bar_, .0055, 'iron', 3)
        tube(m, [(1.17, s * .036, 7.80), (1.30, s * .036, 7.815)], .009, 'iron', 3); tube(m, [(.87, s * .036, 7.785), (.97, s * .036, 7.765)], .008, 'iron', 3); [tube(m, [(o, s * .036, 7.80), (o, s * .036, 7.85)], .006, 'iron', 3) for o in (1.19, 1.24, 1.29)]; tube(m, [(1.18, s * .036, 7.85), (1.30, s * .036, 7.86)], .007, 'iron', 3)
        for k in (-.11, -.06, .06, .11): tube(m, [(1.07 + k, s * .034, 7.735), (1.07 + k * .15, 0, 7.955)], .0045, 'iron', 3)
    m.add([(o, s * .034, z) for s in (-1, 1) for o, z in hull], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'iron')
    for o, z0, z1 in ((1.07, 7.70, 8.02), (1.24, 7.78, 7.98), (.94, 7.75, 7.93)): bar([(o, z0), (o, z1)], .010)
    lathe(m, [(.012, 7.945), (.030, 7.955), (.034, 7.985), (.028, 7.985)], (1.07, 0, 0), 'iron', 6); bar([(.90, 7.765), (.82, 7.84)], .008, 3)
    for o, z, w in ((1.07, 7.925, .11), (1.24, 7.945, .07), (.94, 7.895, .065)): m.add([(o, y, z + e - .5 * abs(y) * (e < 0)) for y in (-w, -w / 3, w / 3, w) for e in (.012, -.040)] + [(o + .028, y, z - .012) for y in (-w * .9, -w / 3, w / 3, w * .9)], [f for i in range(3) for f in ([2 * i, 2 * i + 2, 9 + i, 8 + i], [8 + i, 9 + i, 2 * i + 3, 2 * i + 1], [2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i])], 'iron', True); tube(m, [(o - .004, -w - .01, z + .014), (o - .004, w + .01, z + .014)], .007, 'iron', 3)
    for z in (7.555, 7.585): bar([(1.30 - .065 * k, z + .012 * (-1) ** k) for k in range(8)], .009, 3)      # waves
    m.add([(.97, 0, 7.94), (1.17, 0, 7.935), (1.14, .05, 7.89), (1.00, .05, 7.89)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'iron')      # furled sail
    H6 = lambda r, z, a=.2: [(L + r * math.cos(w), r * math.sin(w), LAMP_Z + z) for w in np.arange(7) * math.tau / 6 + a]
    for r0, z0, r1, z1, mt in ((.18, 0, .30, .62, 'lamppane'), (.30, .62, .345, .635, 'iron'), (.345, .635, .35, .675, 'iron'), (.35, .675, .25, .72, 'iron'), (.25, .72, .20, .79, 'iron'), (.20, .79, .11, .83, 'iron'), (.11, .83, .085, .86, 'iron'), (.085, .86, .135, .89, 'iron'), (.135, .89, .145, .94, 'iron'), (.05, -.045, .185, -.03, 'iron'), (.185, -.03, .185, .005, 'iron')): strip(m, H6(r0, z0), H6(r1, z1), mt)
    lo, hi = np.array(H6(.182, 0)), np.array(H6(.303, .62)); P = lambda i, k, f: (lo[i] * (1 - k) + lo[i + 1] * k) * (1 - f) + (hi[i] * (1 - k) + hi[i + 1] * k) * f; rim = np.array(H6(.348, .67))
    for i in range(6):
        tube(m, [lo[i], hi[i]], .020, 'iron', 3); [tube(m, [P(i, k, 0), P(i, k, 1)], .0085, 'iron', 3) for k in (.33, .67)]; [tube(m, [P(i, 0, f), P(i, 1, f)], .0075, 'iron', 3) for f in (.2, .8)]
        c = lo[i] - (L, 0, LAMP_Z); tube(m, [lo[i], (L + .75 * c[0], .75 * c[1], LAMP_Z - .10), (L + .1 * c[0], .1 * c[1], LAMP_Z - .19)], .014, 'iron', 3); tube(m, [(L + a * c[0], a * c[1], LAMP_Z + z) for a, z in ((1.0, -.03), (1.2, -.04), (1.2, -.09), (1.08, -.08))], .008, 'iron', 3)      # basket under the lamp
        for k in range(7): p, q, t = (rim[i] * (1 - f) + rim[i + 1] * f for f in (k / 7, (k + 1) / 7, (k + .5) / 7)); z = (.11, .07, .085, .10, .085, .07, .11)[k]; m.add([p, q, q * (.5, .5, 0) + t * (.5, .5, 1) + (0, 0, z * .7), t + (0, 0, z)], [[0, 1, 2, 3]], 'iron')      # cresting
        c = np.array(H6(.14, .93, .5)[i]) - (L, 0, 0); tube(m, [(L + a * c[0], a * c[1], c[2] + z) for a, z in ((1, 0), (1.06, .08), (1.25, .10), (1.33, .07))], .027, 'iron', 3, True)      # crown
    lathe(m, [(.012, -.29), (.028, -.24), (.02, -.20), (.035, -.17)], (L, 0, LAMP_Z), 'iron', 6); tube(m, [(L, 0, LAMP_Z + .88), (L, 0, 8.24)], .015, 'iron', 6); lathe(m, [(.02, 8.22), (.05, 8.25), (.045, 8.30), (.07, 8.38)], (L, 0, 0), 'iron', 6); return m
RAIL = (.50, .20, .78)      # one piece of the rail before the dormers of N10-21: long, out, high (189, 1091)
def rail():
    m = Mesh(); w, o, h = RAIL; z = CORNICE['N']
    for k in range(4): tube(m, [(o, w * (k + .5) / 4 - w / 2, z), (o, w * (k + .5) / 4 - w / 2, z + h)], .009, 'iron', 3)
    for e, r in ((h, .017), (.10, .010)): tube(m, [(o, -w / 2, z + e), (o, w / 2, z + e)], r, 'iron', 3)
    return m
def aircon(w=.80, h=.56, d=.29, fan=True, tint=(.36, .35, .315), o=.13):
    """Outdoor unit on two brackets, its hose hanging to the wall. fan: round grille; else a louvred front (189, 146)."""
    m = Mesh(); f = o + d; dark = (.030, .030, .030); box(m, o, f, -w / 2, w / 2, 0, h, 'matte', .014, True, tint); c = -.13 * w; R = min(.42 * h, .24); a = np.arange(14) * math.tau / 14
    box(m, f, f + .004, w / 2 - .19 * w, w / 2 - .03, .04, h - .04, 'matte', tint=tuple(q * .86 for q in tint))      # service panel
    if fan:
        prism(m, [(c + R * math.cos(q), h / 2 + R * math.sin(q)) for q in a], f, f + .003, 'matte', tint=dark); wire = tuple(q * .55 for q in tint)
        for r in (R, .72 * R, .44 * R): tube(m, [(f + .012, c + r * math.cos(q), h / 2 + r * math.sin(q)) for q in np.linspace(0, math.tau, 13)], .007 if r == R else .004, 'matte', 3, tint=wire)
        for q in a[::2]: tube(m, [(f + .014, c, h / 2), (f + .014, c + R * math.cos(q), h / 2 + R * math.sin(q))], .004, 'matte', 3, tint=wire)
        prism(m, [(c + .16 * R * math.cos(q), h / 2 + .16 * R * math.sin(q)) for q in a[::2]], f, f + .020, 'matte', tint=tuple(q * .6 for q in tint))
    else:
        b = w / 2 - .21 * w; m.add([(f + .002, y, z) for y, z in ((-w / 2 + .03, .04), (b, .04), (b, h - .04), (-w / 2 + .03, h - .04))], [[0, 1, 2, 3]], 'matte', tint=dark)
        for z in np.linspace(.06, h - .09, 8): m.add([(f + .003, -w / 2 + .03, z + .035), (f + .003, b, z + .035), (f + .014, b, z), (f + .014, -w / 2 + .03, z)], [[3, 2, 1, 0]], 'matte', tint=tuple(q * .62 for q in tint))
    if o > 0:
        for s in (-.34, .34): box(m, 0, f - .02, s * w - .016, s * w + .016, -.045, 0, 'iron'); m.add([(0, s * w, -.30), (.02, s * w, -.30), (f - .06, s * w, -.045), (f - .10, s * w, -.045)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'iron')
        tube(m, [(o + .10, w / 2, .12), (o + .08, w / 2 + .07, .08), (.05, w / 2 + .09, -.10), (.02, w / 2 + .03, -.42)], .017, 'matte', 5, tint=(.42, .41, .38)); tube(m, [(o + .05, -.1 * w, 0), (o + .04, -.1 * w, -.10), (.02, -.12 * w, -.20), (.015, -.12 * w, -.60)], .008, 'rubber', 3)
    m.t = [tuple(c * (.60 + .40 * min(1, max(0, z) / (.8 * h))) * (1 - .22 * (z > h - .02)) * (.93 + .07 * math.sin(31 * y + 17 * z)) for c in t) for t, (_, y, z) in zip(m.t, m.v)]      # grime gathers at the bottom and lies on top (146, 189)
    return m
AIRCON = {'aircon': aircon, 'aircon_old': lambda: aircon(.88, .68, .33, False, (.27, .25, .195)), 'aircon_box': lambda: aircon(.60, .40, .34, False, (.17, .16, .14), -.06)}

# ---------------------------------------------------------------- terrace of N8-9: dark blue cloths and parasols, beige metal chairs (photo 89)
def chair():
    """Beige sheet-metal chair with tube legs that turn into arms, facing +y."""
    m = Mesh(); C = (.60, .52, .38); s = G + .45; t = lambda pts: tube(m, pts, .011, 'gloss', 4, tint=C)
    for x in (-1, 1): t([(x * .26, .24, G), (x * .25, .20, s + .2), (x * .25, -.18, s + .22), (x * .20, -.24, s + .20)]); t([(x * .24, -.30, G), (x * .20, -.20, s)])
    seat = [[(x * .20, y, z) for x in (-1, 0, 1)] for y, z in ((.21, s - .015), (.0, s - .005), (-.19, s), (-.23, s + .08), (-.27, s + .40))]
    for a, b in zip(seat, seat[1:]): strip(m, a, b, 'gloss', True, C); strip(m, b, a, 'gloss', True, C)
    return m
TERRACE = {'table': lambda: TABLE(False, (.012, .014, .035)), 'chair': chair, 'parasol': lambda: tinted(parasol_open(1.75, 2.15, 2.75), (.075, .065, .075))}
