# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One bay of the yellow wings as plain meshes, without Blender. Frame of a front: o out of the wall, y to the right of somebody looking at it, z up from the arcade floor; y = 0 is the axis of the arch.
Sizes from photos 99 (front), 268, 342, 122 (arcade) and 1144 (mouldings), see NOTES.md. fine=False: the same bay for 40 m and more."""
import math, pathlib, sys, types
import numpy as np
ARCH = pathlib.Path(__file__).resolve().parents[1] / 'arch'; sys.path.insert(1, str(ARCH))       # shape helpers of the arch, read only
from geo import Mesh, box, prism, strip, run, tube, lathe, ball, paste, sweep, cube, arc_pts, ogee, ovolo, ring, arched_wall, tris
from mesh import arc

P = 4.53; H = P / 2; A = 1.65; ZS = 5.05                  # pitch, half of it, half width and spring of the arch
T = 1.25; BACK = -5.66; PIL = .28; SHY = H - .38          # wall behind the arch, back wall of the arcade, pilasters: how far out, where their side is
FOOT = -.9; PLINTH = 1.0; TOP = 18.0
SPAN = (-T - PIL, BACK + PIL); CO = sum(SPAN) / 2; R = (SPAN[0] - SPAN[1]) / 2          # arches across the arcade
IMPOST = [(0, 4.78), (.025, 4.80), (.025, 4.95), (.04, 4.97), *ogee(.04, 4.98, .13, 5.13), (.15, 5.14), (.15, 5.24), (.13, 5.27), (0, 5.27)]
STRING = [(0, 7.23), (.05, 7.24), (.05, 7.32), *ogee(.07, 7.33, .20, 7.46), (.24, 7.47), (.24, 7.60), *ovolo(.27, 7.61, .30, 7.66), (.30, 7.72), (0, 7.75)]
CORNICE = [(0, 14.84), (.05, 14.85), (.05, 15.08), (.08, 15.09), (.08, 15.24), *ogee(.09, 15.25, .22, 15.42), (.24, 15.43), (.24, 15.50), *ovolo(.25, 15.51, .33, 15.60), (.55, 15.61), (.56, 15.63), (.56, 15.86), *ogee(.58, 15.88, .70, 16.06), (.72, 16.07), (.72, 16.14), (-.05, 16.27)]
HOOD = [(0, 12.50), *ogee(.02, 12.51, .14, 12.62), (.26, 12.63), (.26, 12.72), *ovolo(.27, 12.73, .32, 12.79), (.32, 12.83), (-.06, 12.88)]
BASE = [(.05, FOOT), (.05, .02), (.05, .14), (.05, .42), (.05, .95), (.03, PLINTH), (0, PLINTH + .005)]          # rows near the ground: the dirt sits in the corner points (build.upstairs)
COARSE = lambda p: p[:1] + p[1:-1][::3] + p[-2:]
SIDES = (1, -1)

def flip(part): return paste(Mesh(), part, lambda p: p * (1, -1, 1), True)
def both(m, part): m.join(part); m.join(flip(part))
def quad(m, o, y0, y1, z0, z1, mat): m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat)
def pierced(m, o, y0, y1, z0, z1, a, holes, mat, n=10):
    """Wall with openings of half width a one above the other: (sill, spring, rise) from below."""
    quad(m, o, y0, -a, z0, z1, mat); quad(m, o, a, y1, z0, z1, mat); ys = np.linspace(-a, a, n + 1) if any(h[2] for h in holes) else [-a, a]; low = [z0] * len(ys)
    for sill, spring, rise in [*holes, (z1, z1, 0)]:
        if sill > max(low) + 1e-6: strip(m, [(o, y, z) for y, z in zip(ys, low)], [(o, y, sill) for y in ys], mat)
        low = [z for _, z in bow(a, spring, rise, len(ys) - 1)]
def bow(a, z, rise, n):
    """Flat arch over even steps of y."""
    y = np.linspace(-a, a, n + 1)
    if not rise: return [(t, z) for t in y]
    r = (a * a + rise * rise) / (2 * rise); return [(t, z + rise - r + math.sqrt(r * r - t * t)) for t in y]
def moulding(m, prof, y0, y1, mat, cap=0):
    """Profile along the front, open at the edge of the bay, where the next one goes on; cap: +1 closes the left end, -1 the right one."""
    for (a, b), (c, d) in zip(prof, prof[1:]): m.add([(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)], [[0, 1, 2, 3]], mat)
    if cap: y = y0 if cap > 0 else y1; m.add([(o, y, z) for o, z in prof], [list(range(len(prof)))[::cap]], mat)
def lining(m, a, sill, spring, rise, o0, o1, mat, n=10, foot=True):
    """The stone inside of an opening, from o0 (deep) to o1 (front)."""
    q = [(-a, sill), *bow(a, spring, rise, n), (a, sill)]; q += [(-a, sill)] * foot; strip(m, [(o0, *p) for p in q], [(o1, *p) for p in q], mat)
def band(m, a, sill, spring, rise, prof, mat='stone', n=10):
    """Moulding round an opening: profile [(away from the opening, o)...], open at the foot."""
    L = [[(o, -a - r, sill), *[(o, y * (a + r) / a, z + r) for y, z in bow(a, spring, rise, n)], (o, a + r, sill)] for r, o in prof]
    for p, q in zip(L, L[1:]): strip(m, p, q, mat)
def half_panel(m, o0, o1, y0, z0, z1, mat, b):
    """Raised panel that goes on in the next bay: from y0 to the edge of this one, bevelled on three sides."""
    m.add([(o0, y0, z0), (o0, H, z0), (o1, H, z0 + b), (o1, y0 + b, z0 + b), (o1, y0 + b, z1 - b), (o1, H, z1 - b), (o0, H, z1), (o0, y0, z1)], [[3, 2, 5, 4], [0, 1, 2, 3], [4, 5, 6, 7], [0, 3, 4, 7]], mat)
def balusters(m, y0, y1, o, z, h, n, prof, mat, sides):
    for i in range(n): lathe(m, [(r, k * h) for r, k in prof], (o, y0 + (i + .5) * (y1 - y0) / n, z), mat, sides)
STONE_B = [(.085, 0), (.085, .07), (.05, .11), (.055, .16), (.092, .34), (.088, .44), (.05, .66), (.042, .78), (.06, .83), (.045, .87), (.08, .92), (.08, 1)]
IRON_B = [(.018, 0), (.018, .10), (.038, .15), (.020, .21), (.026, .34), (.038, .45), (.024, .60), (.018, .74), (.036, .80), (.018, .86), (.018, 1)]

def pier(f):
    """Right half of a bay: half a pier with its plinth, impost, raised panel; half an arch across the arcade."""
    m = Mesh(); path = [(-T - PIL, H), (-T - PIL, SHY), (-T, SHY), (-T, A), (0, A), (0, H)]
    sweep(m, path, BASE if f else BASE[:1] + BASE[4:], 'wall', False); sweep(m, path, IMPOST if f else COARSE(IMPOST), 'stone', False)
    sweep(m, path[:4], [(0, PLINTH), (0, 4.78)], 'wall', False); half_panel(m, 0, .025, A + .17, 1.16, 4.70, 'wall', .012)                       # front and inside of the opening: see front()
    n = 24 if f else 8; L = lambda r, y: [(CO + r * math.cos(t), y, ZS + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; strip(m, L(R, SHY), L(R, H), 'wall', True); strip(m, L(2.2, SHY), L(R, SHY), 'wall')
    return m
def front(m, f):
    """Ground storey: arch with its double band, spandrels, piers."""
    n = 32 if f else 12; arched_wall(m, -H, H, FOOT, 7.24, 0, A, ZS, 'wall', n, deep=T); b = Mesh(); arched_wall(b, -H, H, FOOT, 7.24, 0, A, ZS, 'plaster', n); paste(m, b, lambda p: p - (T, 0, 0), True)
    line = lambda r: arc_pts(0, ZS, A + r, n); lo = 5.27
    ring(m, line, [(0, 0), (0, .03), (.22, .03), (.235, .012), (.25, .012)] if f else [(0, 0), (0, .03), (.25, .03), (.25, 0)], smooth=False)
    t1 = math.pi / 2; part = Mesh(); outer = lambda r: np.array([(A + r) * np.array([math.cos(t), math.sin(t)]) + (0, ZS) for t in np.linspace(math.asin((5.51 - ZS) / (A + .37)), t1, n // 2)])          # outer band: it turns level above the impost and closes over the crown (photo 480)
    prof = [(.25, 0), (.25, .055), (.355, .065), (.37, 0)]; L = [[(o, y, z) for y, z in outer(r)] for r, o in prof]
    for a, b_ in zip(L, L[1:]): strip(part, b_, a, 'stone')
    y0 = (A + .25) * math.cos(math.asin((5.51 - ZS) / (A + .37))); box(part, 0, .06, y0, H, 5.51, 5.62, 'stone'); box(part, 0, .045, 0, H, 6.98, 7.24, 'stone'); quad(part, .031, A + .02, H, lo, 5.51, 'stone'); both(m, part)
def vault(m, f):
    """Groined vault of one bay, a hair higher than the arches beside it."""
    n = 28 if f else 10; s = -np.cos(np.linspace(0, math.pi, n + 1)); a, b = np.meshgrid(s, s, indexing='ij'); z = ZS + 2.08 * np.sqrt(np.maximum(1 - np.minimum(abs(a), abs(b)) ** 2, 0)); k = n + 1; c, w = (BACK - T) / 2, (-T - BACK) / 2; F = []
    for i in range(n):
        for j in range(n):
            q = [i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j]; F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if (i < n // 2) == (j < n // 2) else [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]          # cut along the groins
    p = abs(a).ravel() - abs(b).ravel(); t = np.where(p > 1e-6, .90, np.where(p < -1e-6, 1., .84)); m.add(np.c_[(c + w * a).ravel(), (SHY * b).ravel(), z.ravel()].tolist(), F, 'plaster', True, tint=[(k,) * 3 for k in t])          # the groins stay crisp in even shade (photo 268)

ROOMS = ((2, 6, 10, 7, 14, 11, 1), (6, 14, 3, 0, 10, 14, 11))          # rooms of the kit's interiors sheet, large and small windows: dark, curtains at the sides, half curtains, half blinds; one shut (photos 89, 480, 1144)
def joinery(m, y, z, o, w, h, rise, f, cell, pale=False, **kw):
    """Window or glazed door of the shared kit; o = its frame. Rooms behind the glass come from the kit's interiors; pale: 1 large, 2 small window of the upper storeys (ROOMS)."""
    if pale: cell = ROOMS[pale - 1][cell % 7]
    if f:
        import elements as E; k = types.SimpleNamespace(glass=Mesh(), last=-1); j, panes = E.sash(round(w, 3), round(h, 3), rise, **kw); E.glaze(k, 0, 0, w, h, panes, cell); m.join(j, (o + .14, y, z)); e = .03          # the kit's bars are 5 and 2.4 cm wide, the real ones about 8 (photo 1144)
        [box(m, o - .03, o + .012, y + a, y + b, z + c, z + d, 'white', .004) for l, r, p, q in panes for a, b, c, d in ((l, l + e, p, q), (r - e, r, p, q), (l, r, p, p + e), (l, r, q - e, q))]
        m.join(k.glass, (o + .14, y, z)); return
    prism(m, [(y - w / 2, z), (y + w / 2, z), *[(y + a, z + b) for a, b in bow(w / 2, h - rise, rise, 6)[::-1]]], o - .06, o - .04, 'day' if pale else 'pane')
    for a, b, c, d in {1: ((-.5, .5, 0, 1),), 2: ((-.5, -.25, 0, 1), (.25, .5, 0, 1)), 7: ((-.5, .5, 0, .55),), 11: ((-.5, .5, .44, 1),)}.get({10: 2, 3: 11}.get(cell, cell), ()) if pale else (): quad(m, o - .035, y + a * w, y + b * w, z + c * h, z + d * h, 'blind')
    # the bars are wider than up close: at 60 m one is a single dot
    for a, b, c, d in ((-w / 2, -w / 2 + .10, 0, h), (w / 2 - .10, w / 2, 0, h), (-.065, .065, 0, h), (-w / 2, w / 2, h * .66, h * .66 + .11), (-w / 2, w / 2, h - .10, h), *([(-w / 2, w / 2, h * .33, h * .33 + .09)] if h > 3 else [])): box(m, o - .04, o, y + a, y + b, z + c, z + min(d, h - rise * .5), 'white')
def leaves(m, z, o, w, h, rise, f):
    """Closed panelled door, dark green, with its fixed board under the arch."""
    a = w / 2; q = [(-a, z), (a, z), *bow(a, z + h - rise, rise, 10)[::-1]]; prism(m, q, o - .06, o - .03, 'green')
    if not f: return
    box(m, o - .03, o + .05, -a, a, z + 2.62, z + 2.72, 'green', .01)
    for s in SIDES:
        x = lambda p, r: (min(s * p, s * r), max(s * p, s * r)); box(m, o - .03, o + .01, *x(.012, a - .05), z + .02, z + 2.60, 'green', .006); box(m, o - .03, o + .05, *x(a - .05, a), z, z + h - rise, 'green', .008)
        for z0, z1 in ((.12, .72), (.82, 1.18), (1.28, 2.50)):
            box(m, o + .01, o + .028, *x(.09, a - .13), z + z0, z + z1, 'green', .016); box(m, o + .028, o + .04, *x(.15, a - .19), z + z0 + .06, z + z1 - .06, 'green', .012)
    if z == 0: handles(m, o + .01)
def handles(m, o, c=.05):
    """Brass plates with keyhole and knob on both leaves of a door; o = face of its middle stiles, c = how far from the middle."""
    for s in SIDES:
        y = sorted((s * (c - .024), s * (c + .024))); box(m, o, o + .006, *y, .94, 1.20, 'brass', .002); box(m, o + .006, o + .008, s * c - .006, s * c + .006, .98, 1.015, 'hollow')
        tube(m, [(o + .004, s * c, 1.12), (o + .05, s * c, 1.12)], .010, 'brass', 6); ball(m, (o + .065, s * c, 1.12), (.022, .028, .028), 'brass', 10, 6)
def back(m, f, kind='door', cell=3):
    """Back wall of the arcade: pilaster halves, yellow strips, a stone panel with door or window below and an arched window above."""
    W = Mesh(); a = .80; low = dict(door=(-.0, 3.32, .40), glass=(0, 3.32, .40), window=(1.12, 3.32, .40))[kind]; up = (4.47, 6.22, .40); n = 12 if f else 6
    pierced(W, 0, -H, H, FOOT, 7.2, a, [low, up], 'field', n); pierced(W, .06, -1.24, 1.24, FOOT, 4.30, a, [low], 'wall', n); [strip(W, *[[(.06, s * 1.24, z), (0, s * 1.24, z)][::s] for z in (FOOT, 4.3)], 'wall') for s in SIDES]
    lining(W, a, *low, -.34, .10, 'wall', n); lining(W, a, *up, -.22, .06, 'wall', n)
    s = Mesh(); path = [(0, 1.05), (0, 1.755), (.05, 1.755), (.05, SHY), (PIL, SHY), (PIL, H)]                                                       # pilaster with the strip behind it
    sweep(s, path[1:], [(0, PLINTH), (0, 4.78)], 'wall', False); sweep(s, path, BASE if f else BASE[:1] + BASE[4:], 'wall', False); sweep(s, path, IMPOST if f else COARSE(IMPOST), 'stone', False); s.add([(d, 1.05, z) for d, z in IMPOST], [list(range(len(IMPOST)))], 'stone')
    sweep(s, [(.06, a + .14), (.06, 1.24), (0, 1.24)], BASE if f else BASE[:1] + BASE[4:], 'wall', False); box(s, .0, .11, a, a + .14, FOOT, PLINTH, 'wall'); both(W, s)
    if low[0] > 0: box(W, .05, .11, -a, a, FOOT, PLINTH, 'wall')
    band(W, a, max(low[0], PLINTH if kind != 'window' else low[0]), 3.32, .40, [(0, .05), (0, .10), (.15, .10), (.16, .085), (.24, .085), (.24, .05)] if f else [(0, .05), (0, .1), (.24, .1), (.24, .05)], 'stone', n)
    if f:                                                                                                                                       # the stepped brow over the arch
        e = [(-1.06, 3.50), (-.72, 3.64), (-.72, 3.76), *[(y, z + .36) for y, z in bow(.62, 3.32 + .12, .27, 8)], (.72, 3.76), (.72, 3.64), (1.06, 3.50)]; strip(W, [(.092, *q) for q in e], [(.092, y, 4.2) for y, _ in e], 'wall'); strip(W, [(.05, *q) for q in e], [(.092, *q) for q in e], 'wall')
    SILL = [(0, 4.18), *ogee(.02, 4.20, .12, 4.31), (.19, 4.32), (.19, 4.45), (-.06, 4.48)]; sweep(W, [(0, -1.10), (.06, -1.10), (.06, 1.10), (0, 1.10)], SILL if f else COARSE(SILL), 'stone', False)
    band(W, a, 4.47, 6.22, .40, [(0, -.01), (0, .07), (.13, .07), (.14, .10), (.25, .10), (.26, 0)] if f else [(0, 0), (0, .08), (.26, .08), (.26, 0)], 'stone', n)
    if kind == 'door': leaves(W, 0, -.28, 2 * a, 3.72, .40, f)
    elif kind == 'glass': joinery(W, 0, .02, -.24, 2 * a, 3.70, .40, f, cell, leaves=2, rows=2, trans=.27, panel=.75, frame='green')
    else: joinery(W, 0, 1.12, -.20, 2 * a, 2.60, .40, f, cell, leaves=2, rows=2, trans=.33, frame='green')
    box(W, -.36, .09, -a, a, -.03, .03, 'stone', .01) if kind != 'window' else None
    joinery(W, 0, 4.47, -.16, 2 * a, 2.15, .40, f, cell + 5, leaves=2, rows=2, trans=.36, frame='green'); m.join(W, (BACK, 0, 0))

def upper(m, f, cell=1):
    """The two yellow storeys: string course, balcony, French window with its hood, small window."""
    c = (lambda p: p) if f else COARSE; a = .79; W = -.02; moulding(m, c(STRING), -H, H, 'stone'); quad(m, 0, -H, H, 7.72, 8.20, 'wall'); m.add([(W, -H, 8.2), (W, H, 8.2), (0, H, 8.2), (0, -H, 8.2)], [[3, 2, 1, 0]], 'wall')
    pierced(m, W, -H, H, 8.20, 14.86, a, [(8.20, 11.70, 0), (13.20, 14.80, 0)], 'field'); [quad(m, .001, s * a if s > 0 else -1.24, 1.24 if s > 0 else -a, 7.75, 8.2, 'stone') for s in SIDES]
    lining(m, a, 7.80, 11.70, 0, -.30, .05, 'stone', 1); lining(m, a, 13.20, 14.80, 0, -.30, .05, 'stone', 1)
    frame = [(0, .03), (0, .055), (.20, .055), (.215, .035), (.24, .035), (.255, .075), (.38, .085), (.39, W)] if f else [(0, 0), (0, .06), (.39, .08), (.39, W)]
    band(m, a, 7.75, 11.70, 0, frame, 'stone', 1)
    for s in SIDES:                                                                                                                             # ears of the frame
        y = sorted((s * (a + .38), s * (a + .45))); box(m, W, .08, *y, 11.52, 12.09, 'stone')
    box(m, W, .05, -1.10, 1.10, 12.08, 12.52, 'stone'); box(m, .05, .065, -.98, .98, 12.17, 12.43, 'stone', .01 if f else 0); sweep(m, [(W, -1.14), (.05, -1.14), (.05, 1.14), (W, 1.14)], c(HOOD), 'stone', False)
    box(m, W, .07, -1.15, 1.15, 12.84, 13.20, 'stone'); [box(m, W, .07, *sorted((s * a, s * 1.15)), 13.19, 14.86, 'stone', .008 if f else 0) for s in SIDES]; box(m, W, .07, -a - .01, a + .01, 14.80, 14.86, 'stone')
    joinery(m, 0, 7.80, -.20, 2 * a, 3.90, 0, f, cell, pale=True, leaves=2, rows=3, trans=.32, panel=.55, frame='green'); joinery(m, 0, 13.20, -.20, 2 * a, 1.60, 0, f, cell + 7, pale=2, leaves=2, rows=1, trans=.30, frame='green')
    if f: m.join(bars(a))                                                                                                                       # one bar across the light on top, as in photo 480
    z, h, e, o = 7.78, .97, 1.40, .52; box(m, 0, o + .03, -e - .04, e + .04, z - .05, z, 'iron')                                                          # balcony: cast balusters under a flat rail
    if f:
        post = [(.02, -e), (o, -e), (o, e), (.02, e)]
        for zz, r in ((z + h, .030), (z + h - .10, .014), (z + .08, .014)): tube(m, [(q[0], q[1], zz) for q in post], r, 'iron', 6, flat=.6)
        balusters(m, -e, e, o, z, h, 20, IRON_B, 'iron', 6); [tube(m, [(o, s * e, z), (o, s * e, z + h)], .024, 'iron', 6) for s in SIDES]
        for s in SIDES:
            for i in range(3): lathe(m, [(r, k * h) for r, k in IRON_B], (.10 + i * .14, s * e, z), 'iron', 6)
        tube(m, [(-.03, -a, 13.82), (-.03, a, 13.82)], .020, 'iron', 6); tube(m, [(-.03, -a, 13.27), (-.03, a, 13.27)], .012, 'iron', 4); balusters(m, -a, a, -.03, 13.2, .62, 11, IRON_B, 'iron', 5)
    else:
        for y0, y1, o0, o1 in ((-e, e, o - .02, o), (-e, -e + .02, 0, o), (e - .02, e, 0, o)): [box(m, o0, o1, y0, y1, p, q, 'iron') for p, q in ((z + h - .05, z + h), (z + .05, z + .09))]
        for i in range(20): y = -e + (i + .5) * e / 10; box(m, o - .02, o, y - .022, y + .022, z, z + h, 'iron')
        for i in range(11): y = -a + (i + .5) * a / 5.5; box(m, -.05, -.03, y - .02, y + .02, 13.2, 13.82, 'iron')
        box(m, -.05, -.03, -a, a, 13.80, 13.84, 'iron')
def bars(a):
    m = Mesh(); z = 7.8 + 3.9 * .84; [box(m, -.28, -.215, *sorted((s * .05, s * (a - .09))), z - .013, z + .013, 'white') for s in SIDES]; return m
def crown(m, f):
    """Cornice and balustrade: solid blocks over the piers, turned balusters over the windows."""
    c = (lambda p: p) if f else COARSE; moulding(m, c(CORNICE), -H, H, 'crown'); D = -.42; e = 1.13                                                   # half width of the opening
    box(m, D, -.04, -e, e, 16.2, 16.80, 'crown', back=True); box(m, D - .02, -.02, -e, e, 16.80, 16.86, 'crown', .01 if f else 0, back=True)
    for s in SIDES:
        y = sorted((s * e, s * H)); box(m, D - .03, .05, *y, 16.2, 16.88, 'crown', back=True); box(m, D, .02, *y, 16.88, 17.76, 'crown', back=True)
    rail = [(0, 17.74), (.03, 17.76), (.05, 17.81), (.08, 17.82), (.08, 17.94), (.05, TOP - .01), (-.2, TOP)]; hb = .88
    for y0, y1, d in ((-H, -e, 0), (-e, e, -.05), (e, H, 0)): run(m, [(o + d, z) for o, z in (rail if f else COARSE(rail))], y0, y1, 'crown', step=50) if d else moulding(m, rail if f else COARSE(rail), y0, y1, 'crown', (y0 > 0) - (y0 < 0))
    m.add([(D - .06, -H, 17.74), (D - .06, H, 17.74), (D - .06, H, TOP), (D - .06, -H, TOP), (-.2, H, TOP), (-.2, -H, TOP), (0, -H, 17.74), (0, H, 17.74)], [[1, 0, 3, 2], [2, 3, 5, 4], [0, 1, 7, 6]], 'crown')
    q = Mesh(); half_panel(q, .02, .032, e + .13, 16.98, 17.66, 'crown', .008); both(m, q)
    if f: balusters(m, -e, e, -.22, 16.86, hb, 8, STONE_B, 'crown', 10)
    else: [box(m, -.29, -.15, y - .06, y + .06, 16.86, 17.74, 'crown', back=True) for y in -e + (np.arange(8) + .5) * e / 4]
def lion():
    """Water spout over every second pier: a lion's head on the cornice, about 0.45 m."""
    m = Mesh(); c = 'crown'; o, z = .74, 15.98; ball(m, (o + .02, 0, z), (.16, .27, .24), c, 14, 9); ball(m, (o + .16, 0, z - .01), (.17, .16, .16), c, 12, 8); ball(m, (o + .29, 0, z - .06), (.10, .10, .075), c, 10, 7); ball(m, (o + .36, 0, z - .02), (.04, .05, .035), c, 8, 6)
    for s in SIDES: ball(m, (o + .25, s * .075, z + .06), (.05, .045, .04), c, 8, 6); ball(m, (o + .10, s * .15, z + .13), (.05, .05, .06), c, 8, 6)
    for k, rr in ((11, .20), (14, .27)):
        for i in range(k): t = math.pi * (i / (k - 1) * 1.5 - .25); q = np.array([math.cos(t), math.sin(t)]); x = o + (.12 if k == 11 else .02); tube(m, [(x + .02, *(q * (rr - .07) + (0, z))), (x + .03, *(q * rr + (0, z - .01))), (x - .05, *(q * (rr + .06) + (0, z - .03)))], [.05, .062, .03], c, 6, True)
    tube(m, [(o + .26, 0, z - .115), (o + .44, 0, z - .14)], .035, 'iron', 8); return m
def floor(m): m.add([(BACK - .4, -H, 0), (.6, -H, 0), (.6, H, 0), (BACK - .4, H, 0)], [[0, 1, 2, 3]], 'arcade')
def roof(m, y0=-H, y1=H):
    """Front slope only; the ridge lies 14.5 m behind the front."""
    m.add([(-.40, y0, 16.45), (-.40, y1, 16.45), (-.75, y1, 16.45), (-.75, y0, 16.45), (-.75, y0, 16.75), (-.75, y1, 16.75)], [[0, 1, 2, 3], [3, 2, 5, 4]], 'plaster'); m.add([(-.65, y0, 16.78), (-.65, y1, 16.78), (-14.5, y1, 21.7), (-14.5, y0, 21.7)], [[0, 1, 2, 3]], 'tile')

def shell(fine=True, cell=1):
    """What is the same in every bay."""
    m = Mesh(); front(m, fine); both(m, pier(fine)); vault(m, fine); upper(m, fine, cell); crown(m, fine); return m
def bay(fine=True, kind='door', cell=1, spout=False):
    m = shell(fine, cell); back(m, fine, kind, cell + 2); floor(m); roof(m)
    if spout: m.join(lion(), (0, H, 0))
    return m
if __name__ == '__main__':          # self-check: nothing outside its bay, sizes as measured, budget
    for f in (True, False):
        m = bay(f); v = np.array(m.v); print('fine' if f else 'coarse', tris(m), 'triangles', {k: round(sum(len(q) - 2 for q, n in zip(m.f, m.m) if n == k)) for k in sorted(set(m.m))})
        assert abs(v[:, 1]).max() < H + 1e-6 and abs(v[v[:, 0] > -.5][:, 2].max() - TOP) < .02 and np.isfinite(v).all(); assert tris(m) < (26000 if f else 2600)
