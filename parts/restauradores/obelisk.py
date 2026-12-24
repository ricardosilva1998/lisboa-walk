# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Monumento aos Restauradores (António Tomás da Fonseca, 1886) with its eight lamps.
Drawn round its own axis: o = across the avenue to the east, y = along the avenue to the north, z = city height; the front of the drawing is the east side. `side` draws one side as if it were a front and turns it.
Sizes: photos 117, 49 and 190 solved together as cameras (lamps from the map, top 34.25 and centre from the laser): edges agree to about 3 px, 2 cm. Figures and carving: obelisk_figures.py, pictures: obelisk_paint.py.
python3 tools/slot.py blender -b --factory-startup -P parts/restauradores/obelisk.py [-- --far]"""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import numpy as np
import work, paint
from shapes import *
from kit import skirt, plate, leaf
K = work.K; paint.SIZE.update(obelisk_stone=3.6, obelisk_dirty=2.4); # not "leaf" in the name: the walk lights such materials as foliage, the carved panels came out cream
S, D, LEAF, METAL, INK = 'obelisk_stone', 'obelisk_dirty', 'obelisk_laurel', 'obelisk_metal', 'obelisk_ink'
AT, AXIS, Q = (-124.65, 269.38), (-.301, .954), math.tau / 4
STATUES = dict(victory=(1, 0), genius=(3, 0), trophy=(0, 2), corner=(.5, 1, 2, 3))      # quarter turns of the first one from the east side, then of its copies
P, R = 5.75, 7.60; LAMPS = [(a * x, b * y) for a in (1, -1) for b in (1, -1) for x, y in ((P, R), (R, P))]; FOOT = 4.60
work.FARCOL.update(obelisk_stone=(.56, .53, .47), obelisk_dirty=(.40, .38, .33), obelisk_laurel=(.50, .47, .41), obelisk_metal=(1, 1, 1), obelisk_ink=(.05, .05, .05), obelisk_milk=(.55, .55, .50))

def turn(m, src, quarters, at=(0., 0., 0.)):
    """Join src turned about the axis; its pictures are laid on first, so that they turn with it."""
    v = np.array(src.v, float); a = quarters * Q; c, s = round(math.cos(a), 12), round(math.sin(a), 12); t = Mesh(); t.join(src)
    for i, f in enumerate(src.f):
        if i not in src.uv and src.m[i] in paint.SIZE: p = v[f]; e = p - p[0]; n = np.cross(e[1:-1], e[2:]).sum(0); t.uv[i] = [tuple(q) for q in work.autouv(src.m[i])(p, np.repeat(n[None], len(f), 0))]
    t.v = [(c * o - s * y + at[0], s * o + c * y + at[1], z + at[2]) for o, y, z in t.v]; m.join(t)
def sides(m, draw, which=(0, 1, 2, 3)):
    for q in which: t = Mesh(); draw(t, q); turn(m, t, q)
def stack(m, rows, mat=S, c=.012, top=False):
    """Square courses round the axis: rows (half width, z) from below, corners slightly blunt."""
    if FAR: c = 0
    t = Mesh(); n = len(rows)
    for i, ((w0, z0), (w1, z1)) in enumerate(zip(rows, rows[1:])): t.add([(w0, -w0 + c, z0), (w0, w0 - c, z0), (w1, w1 - c, z1), (w1, -w1 + c, z1)], [[0, 1, 2, 3]], mat); c and t.add([(w0, w0 - c, z0), (w0 - c, w0, z0), (w1 - c, w1, z1), (w1, w1 - c, z1)], [[0, 1, 2, 3]], mat)
    [turn(m, t, q) for q in range(4)]
    if top: w, z = rows[-1]; m.add([(w, -w, z), (w, w, z), (-w, w, z), (-w, -w, z)], [[0, 1, 2, 3]], mat)
def pier(m, rows, back, mat=S, c=.012):
    """Block in front of a wall: rows (z, o, left, right) from below; closed at the sides and on top."""
    if FAR: c = .0001
    V = [q for z, o, a, b in rows for q in ((back, a, z), (o - c, a, z), (o, a + c, z), (o, b - c, z), (o - c, b, z), (back, b, z))]; n = len(rows)
    for i in range(n - 1): [m.add([V[i * 6 + j], V[i * 6 + j + 1], V[i * 6 + j + 7], V[i * 6 + j + 6]], [[0, 1, 2, 3]], mat) for j in range(5)]
    m.add(V[-6:], [list(range(6))], mat)
def disc(m, o, y, z, prof, mat=S, n=12, petals=0, deep=0.):
    """Round ornament on the wall: prof (radius, height) from the rim inwards; petals scallop it."""
    if FAR: return
    n = petals * 2 if petals else n; w = np.arange(n) * math.tau / n; m.add([(o + h * (1 - deep * (i % 2) * (0 < k < len(prof) - 1)), y + r * math.cos(a), z + r * math.sin(a)) for k, (r, h) in enumerate(prof) for i, a in enumerate(w)], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(prof) - 1) for i in range(n)] + [[(len(prof) - 1) * n + i for i in range(n)]], mat, not petals)
RING = [(1, 0), (.90, .022), (.72, .004), (.52, .022), (.34, .008), (.10, .032)]
def ring(m, o, y, z, r): disc(m, o, y, z, [(a * r, b) for a, b in RING])
def write(m, s, y, z, cap, width, o, font='Times New Roman Bold.ttf'):
    """One line of letters, baseline z, stretched to the measured height of the capitals and width."""
    if FAR: return
    t, e = Mesh(), Mesh(); K.text(t, s, 0, 0, 1., 0, INK, font, res=1); K.text(e, 'E', 0, 0, 1., 0, INK, font, res=1); v = np.array(t.v); h = max(p[2] for p in e.v); lo, hi = v[:, 1].min(), v[:, 1].max()
    f = o if callable(o) else lambda z_: o; t.v = [(f(z + c / h * cap) + .004, y + ((b - lo) / (hi - lo) - .5) * width, z + c / h * cap) for a, b, c in t.v]; m.join(t)
def lines(m, rows, z, step, cap, o, y=0.): [write(m, s, y, z - i * step, cap, w, o) for i, (s, w) in enumerate(rows)]
def frame(m, y0, y1, z0, z1, ear, o, h=.022, w=.030, mat=S):
    """Raised line round a panel with stepped-out corners."""
    if FAR: return
    e = ear; p = [(y1, z0), (y1, z0 + e), (y1 - e * .45, z0 + e), (y1 - e * .45, z1 - e), (y1, z1 - e), (y1, z1), (y0, z1), (y0, z1 - e), (y0 + e * .45, z1 - e), (y0 + e * .45, z0 + e), (y0, z0 + e), (y0, z0)] if e else [(y1, z0), (y1, z1), (y0, z1), (y0, z0)]
    sweep(m, p, [(-w, -.01), (0, -.01), (-.006, h), (-w + .006, h)], mat, closed=True)

# --- the base -------------------------------------------------------------------------------------------------
FOOTING = [(3.66, 4.9), (3.65, 5.36), (3.60, 5.40), (3.50, 5.50), (3.42, 5.62), (3.37, 5.75), (3.355, 6.10), (3.40, 6.12), (3.42, 6.15), (3.40, 6.18), (3.36, 6.19), (3.36, 6.21), (3.41, 6.24), (3.415, 6.35), (3.40, 6.37), (3.31, 6.38), (3.30, 6.59), (3.28, 6.605)]
FIELD = [(2.92, 6.615), (2.92, 6.82), (2.86, 6.84), (2.86, 7.02), (2.82, 7.05), (2.80, 7.15), (2.80, 8.02), (2.825, 8.03), (2.825, 8.10), (2.80, 8.12), (2.80, 8.17), (2.83, 8.20), (2.83, 8.35), (2.86, 8.37), (2.86, 8.41), (2.80, 8.42), (2.80, 8.60)]
CORNICE = [(3.08, 8.60), (3.10, 8.62), (3.10, 8.80), (3.13, 8.81), (3.13, 8.84), (3.16, 8.86), (3.22, 8.95), (3.265, 9.0), (3.27, 9.06), (3.25, 9.08)]
def steps(m, iron, glass):
    """Upper step (its corners run out between the lamps) on a wide lower one whose outline is the hole in floor.glb; the lower one climbs 24 cm with the pavement to the north, so its riser is .10 to .23 all round."""
    rise = lambda y: .0156 * y      # floor at the edge of the lower step (square.road + .12): north 4.94, east 4.72, west 4.69, south 4.57
    for c, z, low in (([(5.45, 3.0), (R + .10, P), (P, R + .10), (3.0, 5.45)] if FAR else [(5.45, 3.0), (R - .30, P - .40), (R + .10, P), (P, R + .10), (P - .40, R - .30), (3.0, 5.45)], 5.14, 0), ([(7.66, 5.5), (5.5, 7.66)], 4.92, 1)):
        p = [(round(a * math.cos(k * Q) - b * math.sin(k * Q), 4), round(a * math.sin(k * Q) + b * math.cos(k * Q), 4)) for k in range(4) for a, b in c]; p = resample([*p, p[0]], 1.2)[0][:-1] if low and not FAR else p
        t = Mesh(); skirt(t, p, [(0, 4.0), (-.04, z)] if FAR else [(0, 4.0), (0, z - .035), (-.012, z - .010), (-.04, z)], S, closed=True)      # pale blocks, not the dirty picture: its run-off reads as black stripes on a low riser
        t.t = [(.84, .83, .79)] * len(t.t)
        for a, b in zip(p, p[1:] + p[:1] if isinstance(p, list) else np.roll(p, -1, 0)):      # a joint every 1.2 m
            if FAR: break
            a, b = np.array(a), np.array(b); l = np.linalg.norm(b - a); e = (b - a) / max(l, 1e-9); out = np.array((e[1], -e[0])) * .003
            for i in range(max(1, round(l / 1.2))): q = a + (b - a) * i / max(1, round(l / 1.2)) + out; t.add([(*(q - e * .005), 4.0), (*(q + e * .005), 4.0), (*(q + e * .005), z - .036), (*(q - e * .005), z - .036)], [[0, 1, 2, 3]], S, tint=(.45, .43, .38))
        plate(t, inset(np.array(p), .04), z, S); t.v = [(a, b, h + (rise(b) if low and h > 4.5 else 0)) for a, b, h in t.v]; m.join(t)
    t = Mesh(); pier(t, [(4.1, 9.60, -1., 1.), (4.80, 9.60, -1., 1.), (4.82, 9.58, -1., 1.)], 9.0, D); [turn(m, t, k + .5) for k in range(4) if not FAR]
def base(m, iron, glass):
    if FAR:
        stack(m, [(3.66, 4.9), (3.35, 6.6), (2.95, 6.62), (2.90, 8.6), (3.27, 9.08), (2.76, 9.1), (2.72, 9.66), (2.32, 9.67)]); diag(m); sides(m, lambda t, q: box(t, 2.7, 3.05, -.95, .95, 9.1, 9.66, S)); return
    stack(m, FOOTING + [(2.92, 6.615)]); stack(m, FIELD); stack(m, [(2.80, 8.60)] + CORNICE); stack(m, [(3.25, 9.08), (2.84, 9.12)], D)
    stack(m, [(2.86, 9.10), (2.86, 9.26), (2.82, 9.30), (2.76, 9.34), (2.74, 9.36), (2.72, 9.64), (2.70, 9.66), (2.25, 9.69)], D)
    sides(m, base_side); diag(m)
def base_side(m, q):
    back = 2.70; g = lambda rows, a, b: pier(m, [(z, o, a - h if a else -h, b if a else h) for z, o, h in rows], back)
    low = [(6.82, .66, 0), (7.0, .64, 0), (7.08, .60, 0), (7.16, .53, 0), (7.25, .50, 0), (8.02, .50, 0), (8.04, .52, .012), (8.10, .52, .012), (8.13, .50, 0), (8.25, .53, 0), (8.35, .60, .01), (8.42, .66, .02), (8.62, .66, .02)]
    high = [(6.61, .52, .06), (6.82, .52, .06), (6.84, .50, .03), (7.02, .50, .03), (7.06, .48, .025), (7.15, .39, .015), (7.21, .37, .01), (8.02, .37, .01), (8.03, .39, .03), (8.08, .39, .03), (8.10, .37, .01), (8.20, .38, .015), (8.30, .43, .05), (8.36, .50, .085), (8.42, .53, .095), (8.43, .52, .085), (8.62, .52, .085)]
    for rows, o in ((low, 2.895), (high, 2.97)):
        pier(m, [(z, o + e, -h, h) for z, h, e in rows], back)
        for s in (1, -1): pier(m, [(z, o + e, *sorted((s * (2.51 - h), s * 2.86))) for z, h, e in rows], back)
    for y in (-2.27, -.225, .225, 2.27): ring(m, 3.03, y, 6.72 + .10, .088)
    n = 15
    for s in (1, -1):
        c = s * 1.255; grid_leaf(m, c - .75, c + .75, 7.29, 7.87, 2.80, s < 0); a, b = c - .60, c + .60; box(m, 2.70, 2.806, a - .1, b + .1, 8.42, 8.60, S, tint=(.35, .34, .32))
        for i in range(n + 1): y = a + (b - a) * i / n; box(m, 2.80, 2.885, y - .024, y + .024, 8.42, 8.60, S)
    pier(m, [(9.10, 3.13, -1.01, 1.01), (9.27, 3.13, -1.01, 1.01), (9.31, 3.09, -.98, .98), (9.34, 3.05, -.94, .94), (9.64, 3.03, -.93, .93), (9.66, 3.01, -.91, .91)], 2.6, D if q in (0, 2) else S)
    if q == 3:
        box(m, 2.96, 2.99, -.115, .115, 7.35, 7.95, METAL, .008, tint=(.022, .024, .024)); write(m, 'EM 1886', 0, 5.98, .055, .34, 3.372, 'Arial Narrow Bold.ttf'); write(m, 'POR SUBSCRIPÇÃO NACIONAL ERIGIU A COMMISSÃO CENTRAL PRIMEIRO DE DEZEMBRO DE 1640', 0, 5.86, .058, 3.55, 3.372, 'Arial Narrow Bold.ttf')
    if q == 1:                                                      # bronze laurel ring with a shield
        k = 26; [leaf_flat(m, 3.445 + .02 * (i % 2), .24 + .335 * math.sin(a), 6.10 - .37 * math.cos(a), a if i % 2 else a + .35, .13, .035, METAL, (.030, .042, .038)) for i in range(k * 2) for a in [math.tau * i / (k * 2)]]; tube(m, [(3.44, .24 + .335 * math.sin(a), 6.10 - .37 * math.cos(a)) for a in np.linspace(0, math.tau, 25)], .026, METAL, 6, tint=(.026, .034, .031))
        prism(m, [(.24, 5.68), (.35, 5.76), (.37, 5.92), (.24, 5.95), (.11, 5.92), (.13, 5.76)], 3.40, 3.485, METAL, .012, (.020, .024, .022))
def leaf_flat(m, o, y, z, a, l, w, mat, tint=(1, 1, 1), up=.02):
    """Small folded leaf on a wall, from its foot in direction a (0 = to the right)."""
    c, s = math.cos(a), math.sin(a); f = lambda t, d, h: (o + h, y + t * l * c - d * w * s, z + t * l * s + d * w * c); m.add([f(0, 0, 0), f(.45, -1, .3 * up), f(1, 0, up), f(.45, 1, .3 * up), f(.45, 0, up)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], mat, True, tint)
def grid_leaf(m, y0, y1, z0, z1, o, flip):
    import obelisk_paint
    H = obelisk_paint.leaves(); h, w = H.shape; n, k = 38, 15; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(1, 0, k), indexing='ij'); r = 5; B = np.maximum.reduce([np.roll(H, (a, b), (0, 1)) for a in (-r, 0, r) for b in (-r, 0, r)]) * .75
    e = B[np.minimum((v * h).astype(int), h - 1), np.minimum((u * w).astype(int), w - 1)]; e[[0, -1]] = 0; e[:, [0, -1]] = 0; q = u[::-1] if flip else u
    grid(m, [(o + a + .002, y0 + (y1 - y0) * b, z0 + (z1 - z0) * c) for a, b, c in zip(e.ravel(), u.ravel(), v.ravel())], [(a, b) for a, b in zip(u.ravel(), v.ravel())], n, k, LEAF)
    # shortcut: both fields of a side show the same carving; paint a second sheet if somebody notices
def diag(m):
    low = [(4.9, 5.53, .66), (5.36, 5.52, .66), (5.40, 5.47, .62), (5.50, 5.38, .54), (5.62, 5.32, .48), (5.75, 5.28, .45), (6.10, 5.25, .44), (6.12, 5.29, .48), (6.15, 5.31, .50), (6.18, 5.29, .48), (6.19, 5.25, .45), (6.21, 5.25, .45), (6.24, 5.30, .49), (6.35, 5.30, .49), (6.37, 5.28, .47), (6.38, 5.17, .39), (6.59, 5.16, .38), (6.605, 5.14, .37)]
    up = [(6.60, 4.42, .385), (6.82, 4.42, .385), (6.86, 4.38, .37), (7.08, 4.34, .35), (7.18, 4.30, .335), (8.02, 4.28, .33), (8.03, 4.31, .35), (8.08, 4.31, .35), (8.10, 4.28, .33), (8.24, 4.30, .34), (8.36, 4.38, .39), (8.42, 4.42, .42), (8.43, 4.41, .41), (8.60, 4.41, .41)]
    top = [(8.60, 4.46, .48), (8.62, 4.47, .49), (8.80, 4.47, .49), (8.83, 4.50, .52), (8.86, 4.52, .54), (8.95, 4.57, .59), (9.0, 4.61, .63), (9.06, 4.61, .63), (9.08, 4.60, .62)]
    if FAR: low, up, top = [low[0], low[5], low[-1]], [up[0], up[-1]], [top[0], top[-1]]
    t = Mesh(); [pier(t, [(z, o, -h, h) for z, o, h in r], 3.4) for r in (low, up, top)]; [turn(m, t, q + .5) for q in range(4)]
# --- pedestal, cube and shaft ---------------------------------------------------------------------------------
W = lambda z: .952 - .0197 * (z - 21.1)
BANDS = (21.58, 23.97, 26.37, 28.86, 31.30); LINES = sorted([z + d for z in BANDS for d in (-.36, -.20, -.16, .16, .20, .36) if 21.2 < z + d < 31.72])
def die(m, iron, glass):
    stack(m, [(2.33, 9.68), (2.31, 9.97), (2.24, 9.975), (2.19, 10.40), (2.10, 10.405), (2.0, 10.85)] if not FAR else [(2.33, 9.67), (1.98, 10.9), (1.9, 11.3), (1.76, 11.6), (1.76, 14.95), (2.2, 15.93), (2.40, 16.34), (2.38, 16.42), (1.86, 16.5), (1.72, 17.05), (1.41, 17.42), (1.405, 18.9), (1.78, 19.4), (1.79, 19.57), (1.5, 19.6), (1.24, 20.3), (1.09, 20.6), (1.09, 20.9)], D)
    if FAR: stack(m, [(1.09, 20.9), (.95, 21.1), (W(31.7), 31.7), (.74, 32.4), (.86, 32.7), (.73, 32.84), (.01, 34.25)]); return
    stack(m, [(2.0, 10.85), (2.03, 10.89), (2.03, 10.96), (1.98, 10.99), (1.90, 11.02), (1.885, 11.07), (1.90, 11.10), (1.95, 11.12), (1.965, 11.16), (1.95, 11.20), (1.90, 11.22), (1.87, 11.24), (1.87, 11.30), (1.82, 11.33), (1.79, 11.42), (1.78, 11.50), (1.80, 11.52), (1.80, 11.57), (1.755, 11.60)], D)
    stack(m, [(1.755, 11.60), (1.75, 14.62), (1.765, 14.63), (1.765, 14.78), (1.785, 14.79), (1.785, 14.93), (1.83, 14.95), (1.86, 14.97), (1.86, 15.01), (1.76, 15.02), (1.76, 15.72), (1.79, 15.74), (1.79, 15.93), (2.22, 15.93), (2.24, 15.95), (2.24, 16.13), (2.27, 16.15), (2.28, 16.19), (2.33, 16.24), (2.39, 16.30), (2.40, 16.34), (2.40, 16.39), (2.37, 16.42)])
    stack(m, [(2.37, 16.42), (1.90, 16.47), (1.86, 16.66), (1.76, 16.67), (1.74, 16.80), (1.70, 16.84), (1.69, 16.97), (1.71, 17.0), (1.71, 17.06), (1.66, 17.09), (1.55, 17.15), (1.50, 17.22), (1.50, 17.29), (1.46, 17.31), (1.45, 17.38), (1.405, 17.43)], D)
    stack(m, [(1.405, 17.43), (1.405, 18.87), (1.43, 18.88), (1.43, 18.92), (1.44, 18.93), (1.44, 19.04), (1.50, 19.05), (1.52, 19.10), (1.58, 19.17), (1.58, 19.37), (1.73, 19.38), (1.75, 19.44), (1.79, 19.50), (1.80, 19.55), (1.78, 19.58)])
    stack(m, [(1.78, 19.58), (1.52, 19.63), (1.37, 19.87), (1.36, 19.90), (1.30, 20.04), (1.29, 20.06), (1.29, 20.16), (1.24, 20.18), (1.23, 20.32), (1.225, 20.40), (1.17, 20.45), (1.10, 20.56), (1.085, 20.60), (1.085, 20.80), (1.105, 20.83), (1.105, 20.90), (1.06, 20.94), (.99, 20.99), (.955, 21.06)], D)
    s = [(W(21.06), 21.06)] + [(W(z) - e, z + d) for z in LINES for d, e in ((-.014, 0), (-.008, .012), (.008, .012), (.014, 0))] + [(W(31.72), 31.72), (.725, 31.73), (.725, 32.42)]
    stack(m, s); stack(m, [(.75, 32.42), (.78, 32.46), (.81, 32.55), (.82, 32.60), (.86, 32.64), (.86, 32.73), (.84, 32.76), (.73, 32.84), (.02, 34.25)]); sides(m, die_side)
def die_side(m, q):
    # tablet with its own cornice in an eared frame
    run(m, [(1.75, 14.22), (1.79, 14.23), (1.80, 14.29), (1.84, 14.33), (1.86, 14.35), (1.86, 14.40), (1.90, 14.44), (1.90, 14.47), (1.75, 14.50)], -1.12, 1.12, S, step=9); box(m, 1.74, 1.785, -1.0, 1.0, 14.11, 14.23, S, .01); frame(m, -1.09, 1.09, 13.26, 14.66, .13, 1.752); frame(m, -.99, .99, 13.52, 14.12, 0, 1.752, .016, .022); box(m, 1.74, 1.778, -.83, .83, 13.62, 14.08, S, .02)
    y = np.linspace(-1.58, 1.58, 5)
    for i, a in enumerate(y):                                       # scrolled brackets, drops below them, rosettes between
        c = [(1.75, 15.02), (1.90, 15.02), (1.905, 15.10), (1.88, 15.25), (1.89, 15.42), (1.96, 15.56), (2.08, 15.66), (2.14, 15.72), (2.15, 15.80), (2.11, 15.86), (2.11, 15.88), (2.18, 15.89), (2.18, 15.935)]; run(m, c, a - .125, a + .125, S, step=9)
        for d in (-.095, -.032, .032, .095): run(m, [(o + .018, z) for o, z in c[1:10:2]], a + d - .019, a + d + .019, S, step=9)
        for d in (-1, 1): t = [(2.06 + r * math.cos(w), a + d * .128, 15.76 + r * math.sin(w)) for w in np.linspace(0, 8.5, 10) for r in [.075 * (1 - w / 12)]]; tube(m, t, .014, S, 3, up=(0, 1, 0))
        for d in (-.10, -.05, 0, .05, .10): box(m, 1.76, 1.825, a + d - .018, a + d + .018, 14.86, 14.93, S)
        box(m, 1.76, 1.835, a - .135, a + .135, 14.93, 14.96, S)
        if i < 4: b = (a + y[i + 1]) / 2; disc(m, 1.76, b, 15.31, [(.20, 0), (.185, .035), (.165, .012), (.10, .045), (.055, .03), (.02, .06)], petals=9, deep=.7); [box(m, 1.78, 1.84, b + d - .025, b + d + .025, 15.62, 15.72, S) for d in np.linspace(-.24, .24, 6)]
    write(m, *{0: ('26 DE MAIO', 0, 13.875, .105, .97), 1: ('17 DE JUNHO', 0, 13.90, .11, 1.04), 2: ('8 DE JUNHO', 0, 13.90, .11, .98), 3: ('1º DE DEZEMBRO', 0, 13.90, .11, 1.24)}[q], 1.778); write(m, {0: 'DE 1644', 1: 'DE 1665', 2: 'DE 1663', 3: 'DE 1640'}[q], 0, 13.70, .105, .68, 1.778)
    # cube: framed name, dentils, modillions
    frame(m, -1.05, 1.05, 17.60, 18.61, .14, 1.405, .03, .04); frame(m, -.92, .92, 17.74, 18.50, 0, 1.405, .016, .022); frame(m, -.80, .80, 17.88, 18.38, 0, 1.405, .012, .016)
    if q == 3: lines(m, [('AOS', .26), ('RESTAURADORES', 1.36), ('DE 1640', .60)], 18.24, .145, .095, 1.405)
    else: write(m, {0: 'MONTIJO', 1: 'MONTES CLAROS', 2: 'AMEIXIAL'}[q], 0, 18.06, .15, {0: 1.02, 1: 1.36, 2: 1.10}[q], 1.405)
    for a in np.linspace(-1.36, 1.36, 21): box(m, 1.44, 1.495, a - .038, a + .038, 18.93, 19.035, S)
    for a in np.linspace(-1.23, 1.23, 7): pier(m, [(19.19, 1.66, a - .10, a + .10), (19.22, 1.69, a - .10, a + .10), (19.33, 1.71, a - .10, a + .10), (19.335, 1.725, a - .117, a + .117), (19.385, 1.725, a - .117, a + .117)], 1.57)
    # shaft
    t = {0: [('S.TO ALEIXO', 1.02, '12 DE AGOSTO', 'DE 1641'), ('ANGOLA', .74, '15 DE AGOSTO', 'DE 1648'), ('PERNAMBUCO', 1.10, '27 DE JANEIRO', 'DE 1654'), ('BADAJOZ', .80, '22 DE JULHO', 'DE 1658')], 2: [('ELVAS', .60, '14 DE JANEIRO', 'DE 1659'), ('EVORA', .62, '4 DE JUNHO', 'DE 1663'), ('ALMEIDA', .82, '2 DE JULHO', 'DE 1663'), ('CASTELLO RODRIGO', 1.24, '7 DE JULHO', 'DE 1664')],
         1: [('VILLA VIÇOZA', 1.17, '14 DE JUNHO', 'DE 1665'), None, None, ('TRATADO DE PAZ', 1.28, '13 DE FEVEREIRO', 'DE 1668')], 3: [('LISBOA', .72, '15 DE DEZEMBRO', 'DE 1640'), None, None, ('ANGRA', .66, '16 DE MARÇO', 'DE 1642')]}[q]
    for g, z in zip(t, (22.93, 25.32, 27.75, 30.24)):
        if g: lines(m, [(g[0], g[1]), (g[2], .088 * len(g[2])), (g[3], .68)], z, .30, .128, W)
    for z in BANDS:
        if z != 26.37 or q in (0, 2): [ring(m, W(z), s * .49 * W(z), z, .118) for s in (1, -1)]
    for a in np.linspace(-.57, .57, 7): disc(m, W(31.6), a, 31.60, [(.025, 0), (.018, .018), (.006, .022)], n=6)
    scrolls(m)
    if q in (1, 3): arms(m, q)
def scrolls(m):
    """Acanthus scrolls below the top cornice: the sheet's vine, bent to the height of the frieze."""
    band(m, [(.72, 31.74), (-.72, 31.74)], 0, .66, .722, 'vine', 1.1, 10, .05)
def arms(m, q):
    """Coat of arms in rays cut into the stone: Lisbon's ship under a mural crown (north), the kingdom's shield and crown (south)."""
    dy, c = W(27) + .003, 26.55; ray = lambda a, r0, r1: m.add([(W(z) + .003, y, z) for r, s in ((r0, -1), (r1, -1), (r1, 1), (r0, 1)) for y, z in [(r * math.sin(a) + s * .014 * math.cos(a), c + r * math.cos(a) - s * .014 * math.sin(a))]], [[0, 1, 2, 3][::-1]], INK, tint=(1.6, 1.55, 1.45))
    for a, r0, r1 in ((0, .80, 1.80), (.21, .80, 1.62), (.42, .75, 1.80), (.66, .70, 1.22), (.90, .66, 1.02), (2.25, .66, 1.02), (2.52, .70, 1.38), (2.74, .72, 1.95), (2.94, .74, 1.60), (math.pi, .74, 2.08)): [ray(s * a, r0, r1) for s in ((1, -1) if 0 < a < 3.1 else (1,))]
    o = W(26.9); e = [(.33 * x, 26.90 - z) for x, z in ((1, 0), (1, .45), (.93, .58), (.72, .70), (.38, .77), (0, .79), (-.38, .77), (-.72, .70), (-.93, .58), (-1, .45), (-1, 0))][::-1]
    prism(m, e, o - .02, o + .13, S, .015); ie = inset(np.array(e), .035); pane(m, ie, [], o + .134, S, (.93, .92, .90))
    for s in (1, -1):                                               # laurel on both sides, meeting below
        for i, a in enumerate(np.linspace(.10, 1.95, 13)):
            y, z = s * .50 * math.sin(a), 26.42 - .56 * math.cos(a); d = a if s > 0 else math.pi - a
            for k in (-.75, 0, .75): leaf_flat(m, W(z) + .05 + .03 * (k == 0), y, z, d + k * .9, .165, .042, S, up=.045)
        tube(m, [(W(26.4) + .035, s * .50 * math.sin(a), 26.42 - .56 * math.cos(a)) for a in np.linspace(0, 1.95, 12)], .055, S, 6)
    if q == 1:
        tube(m, [(o + .15, -.20, 26.45), (o + .16, -.12, 26.36), (o + .165, 0, 26.33), (o + .16, .12, 26.36), (o + .15, .21, 26.47)], .035, S, 5); [tube(m, [(o + .14, y, 26.36), (o + .14, y, z)], .012, S, 4) for y, z in ((0, 26.82), (-.12, 26.70), (.13, 26.72))]
        for y, z, a in ((-.02, 26.62, .10), (.12, 26.58, .07), (-.13, 26.57, .06)): ball(m, (o + .145, y, z), (.03, a * .8, a), S, 8, 5)
        [ball(m, (o + .16, s * .20, 26.52), (.02, .035, .025), S, 6, 4) for s in (1, -1)]
        t = [(.40 * math.sin(a), .30 * math.cos(a) - .10) for a in np.linspace(-1.35, 1.35, 13)]      # mural crown
        for z0, z1, g in ((26.94, 27.04, 1.02), (27.04, 27.22, .97), (27.22, 27.27, 1.03)): skirt_arc(m, t, o, z0, z1, g)
        for a in np.linspace(-1.2, 1.2, 5): y, x = .40 * math.sin(a), .30 * math.cos(a) - .10; box(m, o + x - .06, o + x + .015, y - .062, y + .062, 27.20, 27.36, S, .006, True); [box(m, o + x - .05, o + x + .018, y + d - .018, y + d + .018, 27.36, 27.40, S, .003, True) for d in (-.045, 0, .045)]; box(m, o + x, o + x + .018, y - .018, y + .018, 27.10, 27.24, S, tint=(.25, .24, .22))
    else:
        for y, z in ((-.24, 26.80), (0, 26.81), (.24, 26.80), (-.26, 26.55), (.26, 26.55), (-.17, 26.27), (.17, 26.27)): box(m, o + .12, o + .165, y - .032, y + .032, z - .04, z + .035, S, .008)
        i = [(.17 * x, 26.72 - z) for x, z in ((1, 0), (.95, .26), (.6, .38), (0, .43), (-.6, .38), (-.95, .26), (-1, 0))][::-1]; prism(m, i, o + .12, o + .165, S, .01); [ball(m, (o + .165, y, z), (.015, .026, .032), S, 6, 4) for y, z in ((0, 26.65), (0, 26.52), (0, 26.39), (-.10, 26.52), (.10, 26.52))]
        t = [(.38 * math.sin(a), .28 * math.cos(a) - .10) for a in np.linspace(-1.35, 1.35, 13)]; skirt_arc(m, t, o, 26.94, 27.05, 1.02); skirt_arc(m, t, o, 27.05, 27.09, 1.07)
        for a in np.linspace(-1.2, 1.2, 5): y, x = .39 * math.sin(a), .29 * math.cos(a) - .10; [ball(m, (o + x, y + d, 27.15 + h), (.03, .035, .045), S, 6, 4) for d, h in ((-.05, 0), (.05, 0), (0, .06))]; tube(m, [(o + x, y, 27.12), (o + x + .03, y * 1.12, 27.30), (o + x * .7, y * .75, 27.45), (o + .05, 0, 27.47)], .024, S, 5)
        ball(m, (o + .05, 0, 27.53), .05, S, 8, 5); box(m, o + .035, o + .065, -.012, .012, 27.57, 27.68, S, 0, True); box(m, o + .035, o + .065, -.04, .04, 27.62, 27.645, S, 0, True)
def skirt_arc(m, t, o, z0, z1, g):
    k = len(t); m.add([(o + x * g, y * g, z) for z in (z0, z1) for y, x in t] + [(o - .1, 0, z1), (o - .1, 0, z0)], [[i, i + 1, k + i + 1, k + i] for i in range(k - 1)] + [[k + i, k + i + 1, 2 * k] for i in range(k - 1)] + [[i + 1, i, 2 * k + 1] for i in range(k - 1)], S, False)
# --- lamp -----------------------------------------------------------------------------------------------------
GREEN, RUST = (.024, .033, .029), (.080, .040, .025)
def lamp_post(m, iron, glass):
    """One lamp round its own axis, foot at FOOT; 9.35 - 4.6 m high (photos 117, 49)."""
    foot = [(.43, 4.0), (.43, 5.02), (.415, 5.04), (.37, 5.12), (.345, 5.20), (.335, 5.22), (.335, 5.40), (.345, 5.41), (.345, 5.45), (.31, 5.47), (.295, 5.53), (.295, 5.57), (.255, 5.59), (.235, 5.63), (.215, 5.70), (.205, 5.79), (.215, 5.80), (.225, 5.83), (.225, 5.88), (.21, 5.90)]
    cols = [(.167, 5.90), (.165, 5.93), (.125, 5.97), (.10, 6.05), (.092, 6.14), (.115, 6.16), (.118, 6.19), (.095, 6.21), (.092, 6.24), (.108, 6.26), (.105, 6.29), (.078, 6.34), (.074, 6.45), (.088, 6.47), (.088, 6.50), (.074, 6.53)]
    neck = [(.058, 7.86), (.070, 7.88), (.070, 7.92), (.056, 7.94), (.056, 8.02), (.066, 8.04), (.062, 8.07), (.075, 8.18), (.105, 8.27), (.105, 8.30), (.055, 8.31), (.05, 8.38), (.075, 8.42), (.13, 8.47), (.15, 8.49)]
    if FAR: stack(m, [foot[0], foot[1], foot[-1]]); lathe(m, [(.10, 5.9), (.06, 8.45)], (0, 0, 0), METAL, 3, GREEN); loft(m, 0, 0, [(.13, 8.49), (.235, 8.97), (.03, 9.3)], 0, 4, 0, 'obelisk_milk', (.7, .7, .7)); return
    stack(m, foot, S, .02, True); lathe(m, cols, (0, 0, 0), METAL, 12, GREEN); lathe(m, neck, (0, 0, 0), METAL, 10, GREEN)
    n = 20; m.add([(r * (1 - .10 * (i % 2)) * math.cos(a), r * (1 - .10 * (i % 2)) * math.sin(a), z) for r, z in ((.074, 6.53), (.066, 7.2), (.058, 7.86)) for i, a in enumerate(np.arange(n) * math.tau / n)], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)], METAL, False, GREEN)
    for i in range(8): a = i * math.tau / 8; leaf(m, .056 * math.cos(a), .056 * math.sin(a), 8.05 + .07 * (i % 2), a, .42, METAL, GREEN)
    t = Mesh(); k = 18; w = np.linspace(0, math.tau, k + 1); tube(t, [(.10, .125 * math.sin(a), 7.55 + .125 * math.cos(a)) for a in w], .020, METAL, 5, tint=GREEN, up=(1, 0, 0)); [leaf_flat(t, .10 + .012, .125 * math.sin(a) * (1 + .1 * s), 7.55 + .125 * math.cos(a) * (1 + .1 * s), -a + s * .32, .085, .026, METAL, GREEN, .018) for a in w[:-1] for s in (1, -1)]; turn(m, t, 0)
    for i in range(4):                                              # bracket collar: two long arms with knobs, two curls
        a = i * Q; l = .235 if i % 2 else .17; f = lambda r, z: (r * math.cos(a), r * math.sin(a), z); tube(m, [f(.05, 8.46), f(l, 8.50)], .011, METAL, 5, tint=GREEN); ball(m, f(l, 8.50), .022, METAL, 6, 4, GREEN); tube(m, [f(.055, 8.33), f(.10, 8.29), f(l * .75, 8.33), f(l * .85, 8.42), f(l * .62, 8.44)], .009, METAL, 4, tint=GREEN)
    h = 6; X = lambda r, z, g=0.: [(r * math.cos((i + g) * math.tau / h), r * math.sin((i + g) * math.tau / h), z) for i in range(h)]; b, u, tp = X(.150, 8.52), X(.232, 8.90), X(.242, 8.985); r_ = X(.05, 9.15)
    quad = lambda p, q, mat, c: m.add(p + q, [[i, (i + 1) % h, h + (i + 1) % h, h + i] for i in range(h)], mat, False, c); quad(b, u, 'obelisk_milk', (1, 1, 1)); quad(X(.15, 8.49), X(.158, 8.525), METAL, RUST); quad(X(.236, 8.895), tp, METAL, RUST); quad(X(.252, 8.975), X(.252, 9.0), METAL, RUST); quad(X(.252, 9.0), r_, 'obelisk_milk', (.42, .40, .36)); m.add(X(.236, 8.895) + X(.20, 8.89), [[h + i, h + (i + 1) % h, (i + 1) % h, i] for i in range(h)], METAL, False, RUST)
    for p, q, s in zip(X(.153, 8.52), X(.236, 8.90), X(.250, 9.0)): tube(m, [p, q], .0095, METAL, 4, tint=RUST); tube(m, [s, (s[0] * .2, s[1] * .2, 9.155)], .010, METAL, 4, tint=RUST); m.add([(s[0] * (1 + e) - f * s[1] * .09, s[1] * (1 + e) + f * s[0] * .09, z) for e, f, z in ((0, -1, 8.98), (0, 1, 8.98), (.14, 0, 9.03), (.04, 0, 9.10))], [[0, 1, 2], [2, 1, 3], [0, 2, 3], [1, 0, 3]], METAL, True, RUST)
    for p, q in zip(X(.153, 8.52, .5), X(.236, 8.90, .5)): c = math.cos(math.pi / h); tube(m, [(p[0] * c, p[1] * c, p[2]), (q[0] * c, q[1] * c, q[2])], .006, METAL, 4, tint=RUST)
    lathe(m, [(.055, 9.14), (.06, 9.165), (.03, 9.18), (.028, 9.20), (.05, 9.215)], (0, 0, 0), METAL, 8, RUST); [leaf(m, .03 * math.cos(a), .03 * math.sin(a), 9.205, a, .34, METAL, RUST) for a in np.arange(6) * math.tau / 6]

# --- old stone: finer faces and a tone for each corner -----------------------------------------------------------
def aged(draw, streaks=1.):
    def f(m, iron, glass):
        t = Mesh(); draw(t, iron, glass)
        if FAR: m.join(t); return
        import obelisk_paint
        cut(m, t, .42); v = np.array(m.v); n = np.zeros_like(v); stone = np.zeros(len(v), bool)
        for q, k in zip(m.f, m.m):
            e = v[q] - v[q[0]]; n[q] += np.cross(e[1:-1], e[2:]).sum(0)
            if k in (S, D, LEAF): stone[q] = True
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; T = np.array(m.t, float); T[stone] *= obelisk_paint.age(v[stone], n[stone], streaks); m.t = [tuple(c) for c in T]
    return f
def cut(m, src, size):
    """Large four-sided faces in pieces of about `size`, so that dirt can change across them."""
    for i, (f, mat, sm) in enumerate(zip(src.f, src.m, src.s)):
        p = np.array([src.v[a] for a in f]); u = src.uv.get(i); c = np.array([src.t[a] for a in f])
        if len(f) != 4 or mat not in (S, D): m.add(p, [list(range(len(f)))], mat, sm, c, u); continue
        e = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1); a, b = max(1, math.ceil(max(e[0], e[2]) / size - .2)), max(1, math.ceil(max(e[1], e[3]) / size - .2))
        if min(e) < .06: a, b = (1, b) if e[0] < e[1] else (a, 1); a, b = max(1, a // 3), max(1, b // 3)
        if a * b == 1: m.add(p, [[0, 1, 2, 3]], mat, sm, c, u); continue
        s, t = (x.ravel()[:, None] for x in np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1), indexing='ij')); mix = lambda q: q[0] * (1 - s) * (1 - t) + q[1] * s * (1 - t) + q[2] * s * t + q[3] * (1 - s) * t; U = mix(np.array(u if u is not None else auto(p, mat), float))
        m.add(mix(p), [[x * (b + 1) + y, (x + 1) * (b + 1) + y, (x + 1) * (b + 1) + y + 1, x * (b + 1) + y + 1] for x in range(a) for y in range(b)], mat, sm, mix(c), [tuple(q) for q in U])
def auto(p, mat): e = p - p[0]; return work.autouv(mat)(p, np.repeat(np.cross(e[1:-1], e[2:]).sum(0)[None], len(p), 0))

def plain(m, name):
    """The sculpted pieces of the light version in a few blocks and flat blades (thinning the sculptures stops at about 1,600 triangles, they are many shells)."""
    metal = name in ('victory', 'genius'); mat, tint = (METAL, (.075, .10, .093)) if metal else (S, (.97, .97, .97))
    def tower(o, rings):                                            # (z, half depth, half width[, y])
        v = [(o + a * d, (q[0] if q else 0) + b * w, z) for z, d, w, *q in rings for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = len(rings); m.add(v, [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(n - 1) for j in range(4)] + [[4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]], mat, tint=tint)
    def blade(*p): n = len(p); m.add(list(p), [list(range(n)), list(range(n))[::-1]], mat, tint=tint)
    stick = lambda o, y0, z0, y1, z1, w: blade((o, y0, z0 - w), (o, y1, z1 - w), (o, y1, z1 + w), (o, y0, z0 + w))
    if name == 'victory':
        tower(2.52, [(9.68, .44, .74), (11.85, .22, .30, -.05), (12.55, .17, .36, -.06), (12.72, .08, .08, -.05), (13.2, .13, .13, -.04)]); stick(2.55, -.38, 12.45, -1.08, 13.42, .07); stick(2.6, .28, 12.4, 1.08, 11.6, .07)
        blade((2.6, -1.36, 13.68), (2.6, -1.10, 13.42), (2.6, -.84, 13.68), (2.6, -1.10, 13.95)); blade((2.6, 1.10, 11.5), (2.6, 1.05, 12.6), (2.6, .78, 13.6), (2.6, .78, 12.4)); blade((2.2, .2, 12.5), (2.0, 1.1, 11.75), (1.95, 1.9, 13.5), (2.1, .7, 12.8)); blade((2.65, .6, 9.8), (2.65, 1.4, 9.8), (2.65, 1.35, 10.6), (2.65, .7, 10.6))
    elif name == 'genius':
        tower(2.45, [(9.68, .32, .42), (11.5, .28, .46), (12.6, .19, .40), (12.75, .09, .09, -.05), (13.2, .13, .13, -.06)]); stick(2.55, -.33, 12.7, -.5, 13.7, .13); stick(2.7, -.04, 13.6, 1.3, 10.95, .07)
        blade((2.2, .2, 12.4), (2.0, 1.1, 11.95), (1.95, 1.85, 13.7), (2.1, .7, 12.9)); blade((2.2, -.2, 12.9), (2.0, -1.5, 13.4), (2.0, -1.3, 12.6), (2.2, -.3, 12.0)); blade((2.65, .4, 9.8), (2.65, .95, 9.8), (2.65, 1.0, 10.9), (2.65, .5, 10.9))
    elif name == 'trophy':
        tower(2.35, [(9.66, .52, .98), (10.4, .36, .92), (11.12, .25, .36), (12.2, .25, .38), (12.34, .14, .17), (13.15, .16, .17)]); [blade((2.1, 0, z0), (2.1, y, z1), (2.1, y * .42, z0 - .15)) for y, z0, z1 in ((-1.5, 11.7, 13.3), (1.35, 11.7, 13.3), (-1.3, 10.9, 11.75), (1.33, 10.9, 11.9))]
    else: tower(4.72, [(6.6, .38, .55), (8.0, .05, .30)]); tower(4.2, [(9.08, .42, .42), (9.98, .25, .18)])
def sculpted(name):
    """Light mesh of a figure with its own picture sheet (obelisk_figures.py shaped it, already at its height)."""
    def f(m, iron, glass):
        c = HERE / f'cache/obelisk_{name}.npz'
        if FAR: return plain(m, name)
        if not c.exists(): box(m, 2.0, 2.6, -.5, .5, 9.7, 12.5, S, 0, True); return      # only in a dry run before the first build
        z = np.load(c); mat = 'obelisk_' + name
        k = np.sort(np.unique(np.sort(z['f'], 1), axis=0, return_index=True)[1]); m.add(z['v'], z['f'][k].tolist(), mat, True); m.uv = {i: u for i, u in enumerate(z['uv'][k].tolist())}      # the decimated mesh holds some faces twice
    return f
def extra(m):
    m(S, img=S, rough=.8, tint=True); m(D, img=D, rough=.85, tint=True); m(LEAF, img=LEAF, rough=.8, tint=True); m(METAL, rough=.45, tint=True, metal=.35); m(INK, col=(.022, .021, .020), rough=.55); m('obelisk_milk', rough=.35, tint=True)
    for k in STATUES: m('obelisk_' + k, img='obelisk_' + k, rough=.6)
class Monument(work.House):
    def world(s, ob):
        """Lamps and repeated figures stay round their own axis and are set down as linked copies; the rest turns into the city at once."""
        from mathutils import Matrix
        M = Matrix.Translation((*AT, 0)) @ Matrix.Rotation(math.atan2(-AXIS[0], AXIS[1]), 4, 'Z'); name = ob.name.removeprefix('obelisk_')
        if name in STATUES:
            q = STATUES[name]; ob.data.transform(Matrix.Rotation(q[0] * Q, 4, 'Z'))
            l = ob.data.uv_layers
            if 'lightmap' in l: a = np.empty(len(ob.data.loops) * 2, 'f4'); l['UVMap'].uv.foreach_get('vector', a); l['lightmap'].uv.foreach_set('vector', a)      # its sheet has no overlaps
            places = [Matrix.Rotation(k * Q, 4, 'Z') for k in ((0, *q[1:]) if q[1] else (0,))]
        elif name == 'lamp_post': ob.name = ob.data.name = 'lamp_post'; places = [Matrix.Translation((x, y, 0)) for x, y in LAMPS]
        else: ob.data.transform(M); return
        for i, p in enumerate(places):
            o = ob if i == 0 else ob.copy()
            if i: ob.users_collection[0].objects.link(o)
            o.matrix_world = M @ p
        print(f'{name}: {len(places)} linked copies')
PIECES = dict(steps=(aged(steps), 0), base=(aged(base), 0), shaft=(aged(die), 0), lamp_post=(lamp_post, 0), **{k: (sculpted(k), 0) for k in STATUES})
HOUSE = Monument('obelisk', PIECES, AT, (AT[0] + AXIS[0], AT[1] + AXIS[1]), 1., lambda y: 0., (), 0., extra)
if __name__ == '__main__':
    import obelisk_figures
    if not FAR: obelisk_figures.make(sys.argv)
    shade = work.hollows; work.hollows = lambda obs: shade([o for o in obs if o.data.users == 1 and not o.matrix_world.translation.length])      # linked copies share one mesh: it would be darkened once per copy, and in the wrong place
    HOUSE.main('ob_north,ob_south,ob_east,ob_victory,ob_genius,ob_trophy,ob_base,ob_lamp,ob_shaft')
    from condes_relief import peak; peak('monument')
