# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Near version of the side towards Rua da Junqueira: naval house, low wall, corner houses, garden sides. Same frames and materials as near.py; build.py calls the section functions.
Openings stand in near.SPECIAL: name -> (half width and heights of the hole, function that closes the hole up to a round frame, or None); the shape of that name brings frame, window and what lies behind, in real heights."""
import math
import numpy as np
from mesh import Mesh, tube, lathe
import near
from near import R, GREEN, WHITE, IRON, DARKIRON, SPECIAL, tone, grey, times, stone, block, wedge, sweep, run, slabs, bar, leaf, sash, behind, cell, turned, ironwork, portal, passage, noparking, hipped, slope, ridge, shape, place, balcony
PIPE = (.60, .41, .16)
# mouldings (out, z), from bottom to top
FLOOR = [(0, -1.12), (.05, -1.11), (.07, -1.04), (.12, -1.01), (.21, -.96), (.24, -.92), (.24, -.87), (.08, -.82), (.06, -.81), (.06, -.22), (0, -.20)]      # between ground and first floor
TOP = [(0, 4.52), (.05, 4.53), (.07, 4.58), (.05, 4.61), (.05, 4.97), (.09, 4.99), (.15, 5.08), (.27, 5.15), (.38, 5.18), (.39, 5.29), (.44, 5.33), (.49, 5.42), (.49, 5.46), (-.02, 5.52)]
ATTIC = [(0, 7.72), (.04, 7.73), (.06, 7.80), (.13, 7.87), (.26, 7.92), (.27, 8.02), (.32, 8.08), (.32, 8.12), (0, 8.16)]
LINE = [(0, 7.38), (.045, 7.39), (.06, 7.43), (.045, 7.47), (0, 7.48)]
EAVE = [(0, -.46), (.05, -.45), (.06, -.38), (.12, -.33), (.14, -.24), (.25, -.17), (.28, -.10), (.28, -.03), (.29, .05), (0, .09)]                                          # under the tiles of wall and corner houses, height above the wall's top
CAP = [(-.02, -.20), (.05, -.19), (.055, -.03), (.05, 0), (-.45, 0), (-.45, -1.2)]                                                                                # on a parapet, with its back
up = lambda prof, z: [(o, q + z) for o, q in prof]

# ---------- outlines (y, z), from the lowest point on the left, against the clock ----------
def oval(w, z0, z1, n=32): t = -math.pi/2 - np.arange(n)*-math.tau/n; return [(w*math.cos(a), (z0 + z1)/2 + (z1 - z0)/2*math.sin(a)) for a in t]
def slot(w, z0, z1, n=10): return [(w*math.cos(a), z0 + w + w*math.sin(a)) for a in np.linspace(-math.pi, 0, n)] + [(w*math.cos(a), z1 - w + w*math.sin(a)) for a in np.linspace(0, math.pi, n)]
def lune(w, z0, rise, side=0., n=17): return [(-w, z0), (w, z0)] + [(w*math.cos(a), z0 + side + rise*math.sin(a)) for a in np.linspace(0, math.pi, n)][0 if side else 1:None if side else -1]
def rim(m, a, b, oa, ob, col, mat='stone'):
    """Ring between two outlines of equally many points, a at depth oa, b at ob."""
    n = len(a); v = [(oa, *p) for p in a] + [(ob, *p) for p in b]; f = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    if mat == 'stone': [stone(m, [v[i] for i in q], [[0, 1, 2, 3]], 'smooth', col) for q in f]
    else: m.add(v, f, mat, False, col, [(0, 0)]*len(v))
def hug(outline):
    """Closes the square hole of a round window up to its outline with wall."""
    def fn(m, y, mat):
        p = np.array(outline); (w, z0), (_, z1) = np.abs(p).max(0)*(1, 0) + (0, p[:, 1].min()), (0, p[:, 1].max()); c = (z0 + z1)/2
        B = [(a/d, c + (b - c)/d) for a, b in outline for d in [max(abs(a)/w, abs(b - c)/(z1 - c))]]; n = len(p); m.add([(0, y + a, b) for a, b in B] + [(0, y + a, b) for a, b in outline], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], mat)
        for a, b in zip(B, B[1:] + B[:1]):
            if abs(a[0] - b[0]) > 1e-4 and abs(a[1] - b[1]) > 1e-4: m.add([(0, y + a[0], a[1]), (0, y + math.copysign(w, a[0] + b[0]), z1 if a[1] + b[1] > 2*c else z0), (0, y + b[0], b[1])], [[0, 1, 2]], mat)
    return fn
def special(name, w, z0, z1, fn, around=None): SPECIAL[name] = (w, z0, z1, around); return shape(name, fn)

# ---------- stone ----------
def pier(m, a0, a1, lo, hi, out=.07, kind='smooth', h=.455, k=1., old=False):
    """Upright strip of flat blocks with thin joints; old: black at the top, rough."""
    m.add([(.022, a0 + .01, lo), (.022, a1 - .01, lo), (.022, a1 - .01, hi), (.022, a0 + .01, hi)], [[0, 1, 2, 3]], 'stone', False, grey(.38 if old else .8), [(0, .1), (.3, .1), (.3, .12), (0, .12)]); n = max(1, round((hi - lo)/h)); e = (hi - lo)/n
    for i in range(n): f = (hi - lo - i*e)/1.1 if old else 9; t = tone(.86, 1.) if f > 1.6 else times(tone(.62, .85), .20 + .40*max(f, 0)); block(m, a0, a1, lo + i*e + .005, lo + (i + 1)*e - .005, 0, out + R.uniform(-.004, .004), ('rough' if i % 3 else 'dirty') if old else kind, .014 if old else .009, times(t, k))
def ashlar(m, a, b, zs, holes=(), out=.05, o0=0., kind='smooth', groove=.018, length=1.5, t=(.84, 1.)):
    """Courses with an open groove between them; holes (y0, y1, z0, z1): the courses stop there, their ends go back to o0."""
    for z0, z1 in zip(zs, zs[1:]):
        c = sorted((p, q) for p, q, lo, hi in holes if lo < (z0 + z1)/2 < hi and q > a and p < b); ends = [a] + [x for q in c for x in q] + [b]
        for p, q in zip(ends[::2], ends[1::2]):
            if q - p < .03: continue
            n = max(1, round((q - p)/length)); x = np.linspace(p, q, n + 1); x[1:-1] += [R.uniform(-.25, .25) for _ in x[1:-1]]
            for y0, y1 in zip(x, x[1:]): block(m, y0 + (.0015 if y0 > p else 0), y1 - (.0015 if y1 < q else 0), z0 + groove/2, z1 - groove/2, o0 if holes else 0, out, kind, .012, tone(*t))
def plane(m, a, b, lo, hi, holes, o=0.):
    """Stone behind the courses, seen only in the joints."""
    from mesh import wall
    s = Mesh(); wall(s, a, b, lo, hi, [(p, q, r, t) for p, q, r, t in holes], 'stone', 1e9); m.add([(o, y, z) for _, y, z in s.v], s.f, 'stone', False, grey(.5), [(y/4, .1 + .02*(z % 1)) for _, y, z in s.v])
def step(m, line, prof, kind='smooth', length=0):
    """Moulding along a line (o, y) that steps in and out; line runs to the right."""
    p = np.array(line, float); d = np.diff(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[d[:, 1], -d[:, 0]]; out = [n[0]] + [a + b if abs(a @ b) < .5 else a for a, b in zip(n, n[1:])] + [n[-1]]; sweep(m, [(*q, 0, *e) for q, e in zip(p, out)], prof, kind, length=length)
def mould(m, y0, y1, prof, turn=(0, 0), kind='smooth', length=1.6):
    """Like near.run, but where turn is 1 the end is cut slantwise and meets the moulding round the corner."""
    s = Mesh(); sweep(s, [(0, y0, 0, 1, -turn[0]), (0, y1, 0, 1, turn[1])], prof, kind, length=length); m.join(s)
    for y, d, t in ((y0, 1, turn[0]), (y1, -1, turn[1])): t or stone(m, [(o, y, z) for o, z in prof], [list(range(len(prof)))[::d]], kind, tone())
def cap(m, w, z, k=1.): run(m, -w, w, [(0, z - .13), (.03, z - .12), (.045, z - .08), (.09, z - .05), (.12, z - .04), (.12, z), (0, z + .02)], length=0)

# ---------- windows and doors, heights are real ----------
def casement(m, w, z0, z1, small, lower, split, o=-.12, room=0, arch=None, deep=1.1, edge=GREEN, broad=1.8): s = Mesh(); sash(s, w, z1 - z0, small, lower, split, o=o, arch=arch, edge=edge, broad=broad); behind(s, w, z1 - z0, room, deep, o - .10); m.join(s, (0, 0, z0))
def leaves(m, w, z0, z1, cols, rows, o=-.2, room=0): s = Mesh(); h = z1 - z0; leaf(s, -w, 0, 0, h, cols, rows, .085, .032, o=o); leaf(s, 0, w, 0, h, cols, rows, .085, .032, o=o); bar(s, -.03, .03, 0, h, o, o + .014, WHITE); behind(s, w, h, room, o=o - .10); m.join(s, (0, 0, z0))
def vault(m, w, zs, rise, half, H, n, deep, out, kind='smooth', c=.012, t=(.80, .97)):
    """Wedge stones over a gate: from the arch out to a rectangle of the courses, half wide and H high."""
    k = math.atan2(half, H); e = np.linspace(-math.pi/2, math.pi/2, n + 1); at = lambda a: (w*math.sin(a), float(near.arc(w, zs, rise, w*math.sin(a)*.99999))); to = lambda a: (lambda d: (math.sin(a)/d, zs + max(0, math.cos(a))/d))(max(abs(math.sin(a))/half, math.cos(a)/H))
    for a, b in zip(e, e[1:]): x = sorted({a + .004, *[q for q in (-k, k) if a + .02 < q < b - .02], (3*a + b)/4, (a + b)/2, (a + 3*b)/4, b - .004}); wedge(m, [at(q) for q in x], [to(q) for q in x], deep, out, kind, c, tone(*t))
def surround(m, w, f, z0, z1, foot, out=.05, deep=.26, head=.24, k=.95):
    """Straight stone frame from foot up, clear between z0 and z1, with a moulding on top."""
    t = [times(tone(.84, 1.), k) for _ in range(4)]; [block(m, *sorted((s*w, s*(w + f))), foot, z1, -deep, out, 'smooth', .010, t[i]) for i, s in enumerate((-1, 1))]; block(m, -w - f, w + f, z1, z1 + head, -deep, out, 'smooth', .010, t[2]); block(m, -w, w, z0 - .22, z0, -deep, out, 'smooth', .010, t[3])
def panel(m, w, z0, z1, out=.05, e=.10):
    """Stone field with a raised edge line."""
    block(m, -w, w, z0, z1, 0, out - .015, 'smooth', .006); q = [(-w + e, z0 + e), (w - e, z0 + e), (w - e, z1 - e), (-w + e, z1 - e)]; r = lambda d: [(y*(1 - d/abs(y)), z + (d if z < (z0 + z1)/2 else -d)) for y, z in q]
    for a, b, oa, ob, k in ((r(-.012), r(0), out - .0145, out - .001, .8), (r(0), r(.025), out - .001, out - .001, 1.), (r(.025), r(.037), out - .001, out - .0145, .8)): rim(m, a, b, oa, ob, grey(.95*k))
def baluster(m, y, z, o=0., h=.47, n=8):
    p = [(.050, 0), (.050, .04), (.030, .06), (.034, .09), (.062, .17), (.064, .22), (.040, .33), (.026, .38), (.040, .40), (.050, .42), (.050, .47)]; turned(m, (o, y, z), [(a, b*h/.47) for a, b in p], 'smooth', n, tone(.80, .97))
def tall(m, room):
    """Upper windows in groups of three: panel over them, balusters under them."""
    w = .66; surround(m, w, .30, .45, 2.48, -.66, deep=.34, head=.16); panel(m, w + .30, 2.64, 3.76, .05, .14); cap(m, w + .34, 3.90); leaves(m, w, .45, 2.48, 2, 6, -.24, room)
    [baluster(m, y, -.14, -.02, .50) for y in np.linspace(-.52, .52, 6)]; block(m, -w, w, .36, .47, -.30, .01, 'smooth', .01); block(m, -w, w, -.66, -.14, -.30, .01, 'smooth', .01); m.add([(-.29, -w, -.66), (-.29, w, -.66), (-.29, w, .45), (-.29, -w, .45)], [[0, 1, 2, 3]], 'stone', False, grey(.28), [(0, .1), (.3, .1), (.3, .3), (0, .3)])
def low(m, room, top=(1, 1), rest=(3, 4), w=.66, z0=-4.72, z1=-2.26, foot=-6.15, f=.28):
    surround(m, w, f, z0, z1, foot, deep=.26, head=.16); cap(m, w + f + .04, z1 + .28); panel(m, w, foot, z0 - .22, .05, .12); s = Mesh(); casement(s, w, z0, z1, (top[0]*2, top[1]), rest, .76, -.12, room); m.join(s)
def upper(m, room):
    """Single upper window: four rows of four panes, dark frame on one side."""
    w, z0, z1 = .75, 1.07, 3.50; t = [tone(.84, 1.) for _ in range(4)]; [block(m, *sorted((s*w, s*(w + .25))), z0, z1, -.24, .04, 'smooth', .010, t[i]) for i, s in enumerate((-1, 1))]; block(m, -w - .25, w + .25, z1, z1 + .28, -.24, .044, 'smooth', .010, t[2]); block(m, -w - .25, w + .25, z0 - .23, z0, -.24, .044, 'smooth', .010, t[3]); g = .06; o = -.11
    for a, b, c, d in ((-w, -w + g, z0, z1), (w - g, w, z0, z1), (-w + g, w - g, z0, z0 + .03), (-w + g, w - g, z1 - .05, z1)): bar(m, a, b, c, d, o - .06, o + .03, GREEN)
    e = (z1 - z0 - .15)/4; bar(m, -w + g, w - g, z0 + .03 + 3*e, z0 + .10 + 3*e, o - .06, o + .035, GREEN)
    for i in range(4): a = z0 + .03 + i*e + (.07 if i == 3 else 0); leaf(m, -w + g, w - g, a, a + e - .006, 4, 1, .08, .032, o + (.012 if i % 2 else 0))
    s = Mesh(); behind(s, w, z1 - z0, room, 1.1, -.20); m.join(s, (0, 0, z0))
def eye(m, w=.53, z0=-4.55, z1=-2.47, f=.26, room=11):
    """Tall oval window: stone ring of four pieces, thin green frame, leaded panes."""
    p = lambda k, a0, a1, n=9: [((w + k)*math.sin(a), (z0 + z1)/2 + ((z1 - z0)/2 + k)*math.cos(a)) for a in np.linspace(a0, a1, n)]
    for i in range(4): a = i*math.pi/2 - math.pi/4; wedge(m, p(0, a + .003, a + math.pi/2 - .003), p(f, a + .003, a + math.pi/2 - .003), -.30, .035, 'smooth', .012, tone(.84, 1.))
    O = lambda k: oval(w + k, z0 - k, z1 + k); rim(m, O(0), O(-.03), -.19, -.19, times(IRON, 1.), 'paint'); m.add([(-.20, *q) for q in O(-.02)], [list(range(32))], 'glass', False, (1, 1, 1), [(0, 0)]*32); L = lambda q, r=.008: tube(m, [(-.192, *a) for a in q], r, 'paint', 4, tint=(.03, .035, .035)); c = (z0 + z1)/2; h = (z1 - z0)/2
    for s in (-1, 1): L([(s*w*.30, c + t*h*.62) for t in (-1, 1)], .011); L([(s*w*.62, c + t*h*.45) for t in (-1, 1)]); [L([(s*w*.62*math.cos(a), c + b*(h*.45 + .30*math.sin(a))) for a in np.linspace(0, math.pi/2, 5)]) for b in (-1, 1)]; [L([(s*w*x0, c + y0*h), (s*w*x1, c + y1*h)]) for x0, y0, x1, y1 in ((.30, .62, .52, .82), (.30, -.62, .52, -.82), (.62, .45, .86, .48), (.62, -.45, .86, -.48), (.62, .15, .97, .15), (.62, -.15, .97, -.15))]
    for t in (.62, .20, -.20, -.62): L([(-w*.30, c + t*h), (w*.30, c + t*h)])
    s = Mesh(); behind(s, w, z1 - z0, room, o=-.32); m.join(s, (0, 0, z0))
def blind(m, w=.70, z0=-5.38, z1=-3.76, f=.275):
    """Ring of the low wall round a walled-up window: six worn stones."""
    c, h = (z0 + z1)/2, (z1 - z0)/2 - f; p = lambda k, a0, a1, n=8: [((w + k)*math.sin(a), c + (h + k)*math.cos(a)) for a in np.linspace(a0, a1, n)]
    for i in range(6): a = i*math.pi/3; wedge(m, p(0, a + .004, a + math.pi/3 - .004), p(f, a + .004, a + math.pi/3 - .004), -.16, .045, 'smooth' if i % 2 else 'rough', .016, times(tone(.70, .92), .9))
def half(m, w=.70, z0=5.60, f=.27, flat=False, room=1):
    """Window of the raised storey: half round with rays, or wide with a flat arch and upright panes (flat)."""
    side, rise = (.42, .22) if flat else (0, w); w = .82 if flat else w; n = 17; arc = lambda k: [(-(w + k)*math.cos(a), z0 + side + (rise + k)*math.sin(a)) for a in np.linspace(0, math.pi, n)]; rise0 = z0 - .06
    if flat: [block(m, *sorted((s*w, s*(w + f))), rise0, z0 + side, -.26, .04, 'smooth', .01) for s in (-1, 1)]
    for a, b in ((0, 6), (5, 12), (11, 17)): wedge(m, arc(0)[a:b], arc(f)[a:b], -.26, .04, 'smooth', .010, tone(.86, 1.))
    if not flat: [block(m, *sorted((s*w, s*(w + f))), rise0, z0, -.26, .04, 'smooth', .01) for s in (-1, 1)]
    block(m, -w, w, rise0, z0, -.26, .03, 'smooth', .01); O = lambda k: lune(w - k, z0 + k, rise - k*(.4 if flat else 1), side); rim(m, O(0), O(.06), -.09, -.09, GREEN, 'paint'); rim(m, O(.06), O(.06), -.09, -.13, GREEN, 'paint'); rim(m, O(.06), O(.15), -.115, -.115, WHITE, 'paint'); q = O(.14); m.add([(-.13, *a) for a in q], [list(range(len(q)))], 'glass', False, (1, 1, 1), [(0, 0)]*len(q)); c = z0 + .10; o = -.128
    if flat: [bar(m, y - .024, y + .024, c, z0 + side + rise*math.sqrt(1 - (y/w)**2) - .09, o, o + .018, WHITE) for y in np.linspace(-w + .1, w - .1, 7)[1:-1]]
    else:
        for a in np.linspace(0, math.pi, 7)[1:-1]: d = np.array([math.cos(a), math.sin(a)]); e = np.array([-d[1], d[0]])*.022; m.add([(o + .012, *(np.array([0, c]) + d*r + s*e)) for r, s in ((.12, 1), (.12, -1), (w - .10, -1), (w - .10, 1))], [[0, 1, 2, 3]], 'paint', False, WHITE, [(0, 0)]*4)
        hub = [(.13*math.cos(a), c - .005 + .13*math.sin(a)) for a in np.linspace(0, math.pi, 9)]; m.add([(o + .014, *a) for a in hub], [list(range(9))], 'paint', False, WHITE, [(0, 0)]*9)
    s = Mesh(); behind(s, w, side + rise, room, .9, -.27); m.join(s, (0, 0, z0))
def loop(m, z0, z1, w=.155, room=3):
    """Narrow window with round ends between the columns: thick dark frame, white bars."""
    g = .075; O = lambda k: slot(w + k, z0 - k, z1 + k)
    rect = [(max(-.30, min(.30, y*9)), z0 - .15 if z < z0 + .02 else z1 + .15 if z > z1 - .02 else z) for y, z in O(g)]; rim(m, rect, O(g), .05, .05, tone(.86, 1.)); rim(m, O(g), O(0), .055, .055, GREEN, 'paint'); rim(m, O(g + .001), O(g), .05, .055, GREEN, 'paint'); rim(m, O(0), O(0), .055, -.10, GREEN, 'paint'); rim(m, O(0), O(-.05), -.04, -.04, WHITE, 'paint'); q = O(-.04); m.add([(-.06, *a) for a in q], [list(range(len(q)))], 'glass', False, (1, 1, 1), [(0, 0)]*len(q)); n = round((z1 - z0)/.27)
    [bar(m, -w + .02, w - .02, z - .02, z + .02, -.075, -.045, WHITE) for z in np.linspace(z0, z1, n + 1)[1:-1]]; bar(m, -.018, .018, z0 + .02, z1 - .02, -.075, -.05, WHITE); s = Mesh(); behind(s, w, z1 - z0, room, .8, -.11); m.join(s, (0, 0, z0))
def panes(m, w, z0, z1, room):
    """Window of the eastern corner house: three panes over three times two."""
    surround(m, w, .30, z0, z1, -6.35, deep=.22, head=.17); cap(m, w + .34, z1 + .29); panel(m, w, -6.35, z0 - .22, .05, .12); h = z1 - z0; g = .05; o = -.10; s = Mesh()
    for a, b, c, d in ((-w, -w + g, 0, h), (w - g, w, 0, h), (-w + g, w - g, 0, g), (-w + g, w - g, h - g, h), (-w + g, w - g, h*.70 - .03, h*.70 + .03)): bar(s, a, b, c, d, o - .06, o + .035, GREEN)
    leaf(s, -w + g, w - g, h*.70 + .03, h - g, 3, 1, .035, .05, o); leaf(s, -w + g, w - g, g, h*.70 - .03, 3, 2, .035, .05, o); behind(s, w, h, room, 1.1, -.19); m.join(s, (0, 0, z0))
def barred(m, w=.70, z0=-4.12, z1=-1.98, f=.25):
    """Window of the western corner house: old stone, dark hole, iron bars."""
    [block(m, *sorted((s*w, s*(w + f))), z0, z1, -.28, .05, 'rough', .016, times(tone(.7, .9), .9)) for s in (-1, 1)]; block(m, -w - f, w + f, z1, z1 + f, -.28, .055, 'rough', .016, times(tone(.6, .8), .9)); block(m, -w - f, w + f, z0 - .30, z0, -.28, .06, 'smooth', .014, tone(.8, .95)); s = Mesh(); near.grille(s, w, z1 - z0, 9); behind(s, w, z1 - z0, 11, o=-.26); m.join(s, (0, 0, z0))
def door(m, w, z0, z1, f=.24, col=(.03, .085, .045), arch=0., out=.05):
    """Panelled double door in a stone frame; arch: rise of the head."""
    t = [tone(.8, 1.) for _ in range(3)]; top = lambda y: z1 - arch*(y/w)**2; [block(m, *sorted((s*w, s*(w + f))), z0, z1 - arch, -.28, out, 'smooth', .012, t[i]) for i, s in enumerate((-1, 1))]; ys = np.linspace(-w, w, 9); wedge(m, [(-w - f, z1 - arch)] + [(y, top(y)) for y in ys] + [(w + f, z1 - arch)], [(-w - f, z1 + f)] + [(y, z1 + f) for y in ys] + [(w + f, z1 + f)], -.28, out, 'smooth', .012, t[2]); o = -.2; zt = z1 - arch - .45
    m.add([(o, -w, z0), (o, w, z0), (o, w, z1), (o, -w, z1)], [[0, 1, 2, 3]], 'paint', False, times(col, .5), [(0, 0)]*4); bar(m, -w, w, zt, zt + .12, o, o + .10, col)
    for s in (-1, 1):
        q = lambda a, b, c, d, e, k=1.: bar(m, *sorted((s*a, s*b)), c, d, o, o + e, times(col, k)); q(.008, w - .01, z0 + .02, zt - .01, .03); e = w - .05
        for c, d in ((z0 + .12, z0 + .75), (z0 + .85, z0 + 1.0), (z0 + 1.1, (z0 + zt)/2 + .55), ((z0 + zt)/2 + .65, zt - .12)): q(.10, e - .06, c, d, .045, .8); q(.15, e - .11, c + .04, d - .04, .06)
def columns(m, vc):
    """Four columns on square bases, the balcony on them, and the slim ones above."""
    for y in (-3.668, -1.921, 1.921, 3.668):
        t = tone(.86, .98); turned(m, (vc, y, 0), [(.60, -7.4), (.60, -6.18), (.63, -6.15), (.63, -6.07), (.60, -6.05)], 'smooth', 4, t); turned(m, (vc, y, 0), [(.50, -6.05), (.50, -5.95), (.485, -5.94)], 'smooth', 4, t)
        turned(m, (vc, y, 0), [(.47, -5.95), (.50, -5.92), (.505, -5.87), (.47, -5.82), (.42, -5.80), (.40, -5.76), (.392, -5.6), (.388, -4.6), (.37, -3.6), (.345, -2.6), (.335, -2.14), (.36, -2.12), (.365, -2.08), (.34, -2.06), (.34, -1.94), (.38, -1.91), (.45, -1.84), (.47, -1.78)], 'smooth', 24, t); turned(m, (vc, y, 0), [(.34, -1.80), (.48, -1.80), (.49, -1.78), (.49, -1.66), (.47, -1.65)], 'smooth', 4, t)
        turned(m, (.42, y, 0), [(.30, -.86), (.30, -.76), (.32, -.72), (.29, -.66), (.27, -.62), (.265, .6), (.255, 2.), (.235, 3.6), (.235, 3.98), (.26, 4.0), (.26, 4.04), (.235, 4.06), (.235, 4.16), (.28, 4.22), (.32, 4.28)], 'smooth', 18, t); turned(m, (.42, y, 0), [(.22, 4.28), (.33, 4.28), (.34, 4.30), (.34, 4.40), (.32, 4.41)], 'smooth', 4, t)
    o, w = vc + .44, 4.20; line = [(0, -w), (o, -w), (o, w), (0, w)]; step(m, line, [(0, -1.66), (0, -1.40), (.02, -1.39), (.02, -1.20), (.06, -1.17), (.09, -1.10), (.20, -1.05), (.25, -1.02), (.25, -.92), (.05, -.86)], length=1.6)
    for z, k, d in ((-1.65, .62, -1), (-.86, .9, 1)): e = .05 if d > 0 else 0; stone(m, [(0, -w - e, z), (o + e, -w - e, z), (o + e, w + e, z), (0, w + e, z)], [[0, 1, 2, 3][::d]], 'smooth', grey(k))
    r = o - .02; line = [(0, -w), (r, -w), (r, w), (0, w)]; rail = lambda a, b, out: [(out - .30, a), (out - .02, a), (out, a + .03), (out, b - .03), (out - .02, b), (out - .30, b)]
    for q in (rail(-.86, -.68, .03), rail(-.08, .12, .05)): step(m, line, q, length=1.8)
    a, b = Mesh(), Mesh()
    for p, q in ((-w, -3.42), (-2.38, -1.62), (1.62, 2.38), (3.42, w)): block(m, p, q, -.68, -.08, r - .28, r - .02, 'smooth', .01); stone(m, [(r - .28, p, -.68), (r - .28, q, -.68), (r - .28, q, -.08), (r - .28, p, -.08)], [[3, 2, 1, 0]], 'smooth', grey(.85))
    [baluster(m, y, -.68, r - .15, .60) for p, q, n in ((-3.42, -2.38, 6), (-1.62, 1.62, 17), (2.38, 3.42, 6)) for y in np.linspace(p, q, 2*n + 1)[1::2]]
    for s in (-1, 1): [baluster(m, s*(w - .15), -.68, x, .60) for x in np.linspace(.25, r - .5, 5)]; stone(m, [(.0, s*(w - .28), -.68), (.0, s*(w - .02), -.68), (.0, s*(w - .02), -.08), (.0, s*(w - .28), -.08)], [[0, 1, 2, 3]], 'smooth', grey(.8))
    for y, h in ((-.95, 5.6), (-2.1, 3.2)): tube(m, [(r - .05, y, -.75), (r + .35, y - .25, h)], [.05, .035], 'paint', 8, True, (.66, .67, .66))
def arms(m, z, o):
    """Coat of arms as a simple relief: shield on a globe between two sprays of leaves."""
    k = lambda: grey(R.uniform(.86, 1.)); ball = lambda y, zz, r, d, n=12, kk=5: stone(m, [(o + d*math.sin(b), y + r[0]*math.cos(b)*math.cos(a), zz + r[1]*math.cos(b)*math.sin(a)) for b in np.linspace(0, math.pi/2*.98, kk) for a in np.arange(n)*math.tau/n], [[j*n + i, j*n + (i + 1) % n, (j + 1)*n + (i + 1) % n, (j + 1)*n + i] for j in range(kk - 1) for i in range(n)] + [[(kk - 1)*n + i for i in range(n)]], 'smooth', k(), True)
    ball(0, z - .02, (.36, .36), .16, 20); q = [(-.20, .42), (-.20, .02), (-.12, -.12), (0, -.20), (.12, -.12), (.20, .02), (.20, .42)]; v = [(d, a*e, z + .10 + b*e) for d, e in ((o + .10, 1), (o + .20, 1), (o + .22, .92)) for a, b in q]; stone(m, v, [[7*j + i, 7*j + (i + 1) % 7, 7*j + 7 + (i + 1) % 7, 7*j + 7 + i] for j in (0, 1) for i in range(7)] + [list(range(14, 21))], 'smooth', grey(.98))
    [ball(y, z + .10 + b, (.035, .045), .235 - (o and 0), 8, 3) for y, b in ((0, .26), (0, .02), (0, .14), (-.08, .14), (.08, .14))]; [ball(0, z - .02 + .36*math.sin(a)*.0 + b, (.37, .022), .172, 16, 3) for a, b in ((0, -.16),)]
    for s in (-1, 1):
        for i, a in enumerate(np.linspace(-1.35, .95, 9)):
            for r, t in ((.50, .5), (.62, -.35)): y, zz = s*r*math.cos(a), z + r*math.sin(a)*.92; d = a + math.pi/2 + t; e = np.array([s*math.cos(d), math.sin(d)])*.13; n = np.array([-e[1], e[0]])*.38; c = np.array([y, zz]); w = [c - e, c - n, c + e, c + n]; stone(m, [(o + .01, *p) for p in w] + [(o + .09, *(c + e*.2))], [[j, (j + 1) % 4, 4] for j in range(4)], 'smooth', k())
def middle(m):
    """Stone front of the naval house, 21.8 m wide, facade frame with y 0 in its middle."""
    W = 10.9; zs = np.linspace(-6.15, -1.12, 12); zu = np.linspace(-.20, 4.52, 11); sp = float(zs[6]); H = float(zs[9]) - sp; r = .93; two = lambda c, f, a, b: [(q*c - f, q*c + f, a, b) for q in (-1, 1)]; sl = two(2.795, .30, 1.01, 3.85)
    plane(m, -W, W, -7.4, 5.5, two(7.15, .68, -4.74, -2.24) + two(7.15, .78, .30, 3.12) + [(-r - .02, r + .02, -8, sp + r + .02), (-.9, .9, -.9, 3.42)] + sl)
    [ashlar(m, a, b, zs, two(7.15, .94, -7, zs[-3] + .02) + [(-r - .09, r + .09, -8, sp), (-1.75, 1.75, sp, sp + H)], t=t) for a, b, t in ((-10.02, -4.3, (.84, 1.)), (-4.3, 4.3, (.66, .90)), (4.3, 10.02, (.84, 1.)))]; ashlar(m, -10.02, 10.02, zu, two(7.15, 1., -.3, zu[-3] + .02) + [(-1.13, 1.13, -.9, 3.9)] + sl)
    for a, b in ((-10.95, -4.3), (-4.3, -.95), (.95, 4.3), (4.3, 10.95)): slabs(m, a, b, -7.4, -6.15, .08)
    for q in (-1, 1): a, b = sorted((q*10.05, q*W)); pier(m, a, b, -6.15, -1.12, .07); pier(m, a, b, -.20, 4.52, .07)
    vault(m, r, sp, r, 1.75, H, 9, -.34, .058); c = [-7.2, *zs[:7]]; [block(m, *sorted((q*r, q*(r + .09))), a + .009, b - .009, -.34, .055, 'smooth', .012, tone(.8, .97)) for q in (-1, 1) for a, b in zip(c, c[1:])]; ironwork(m, r, sp, r, -6.75, sp - .06); passage(m, r, sp + r, -6.75); bar(m, .22, .86, -5.05, -4.60, -.13, -.11, (.72, .48, .12))
    step(m, [(0, -W), (0, -4.25), (0, 4.25), (0, W)], FLOOR, length=1.6)
    for s in (-1, 1):
        x = Mesh(); low(x, 4 if s < 0 else 0); m.join(x, (0, s*7.15, 0)); x = Mesh(); w = .77; ys = np.linspace(-w, w, 9)
        for d in (-1, 1): block(x, *sorted((d*w, d*(w + .24))), .33, 2.92, -.30, .075, 'smooth', .01)
        wedge(x, [(-w - .24, 2.92)] + [(y, 2.92 + .20*(1 - (y/w)**2)) for y in ys] + [(w + .24, 2.92)], [(-w - .24, 3.56)] + [(y, 3.56) for y in ys] + [(w + .24, 3.56)], -.30, .075, 'smooth', .01); casement(x, w, .33, 3.12, (4, 2), (3, 5), .72, -.20, 5 if s < 0 else 9, .20); cap(x, w + .16, 3.72); run(x, -w - .34, w + .34, [(0, .20), (.09, .21), (.13, .25), (.13, .31), (0, .33)], length=0)
        z = np.linspace(-.24, .20, 7); half_ = lambda t: 1.02 + .30*((.20 - t)/.44)**2; stone(x, [(o, y*half_(t), t) for o in (0, .07) for y in (-1, 1) for t in z], [f for i in range(6) for f in ([14 + i, 21 + i, 22 + i, 15 + i], [7 + i, 8 + i, 22 + i, 21 + i], [i + 1, i, 14 + i, 15 + i])], 'smooth', grey(.95))
        for r0, r1, o0, o1 in ((.20, .17, .071, .085), (.17, .14, .085, .071), (.09, .07, .071, .09), (.07, .03, .09, .10)): c = lambda r: [(r*math.cos(a), -.02 + r*math.sin(a)) for a in np.arange(16)*math.tau/16]; rim(x, c(r0), c(r1), o0, o1, grey(.92))
        m.join(x, (0, s*7.15, 0)); [m.join(near.SHAPES['n_loop'], (0, s*2.795, 0))]
    # French window with its small gable
    x = Mesh(); w = .86
    for s in (-1, 1): block(x, *sorted((s*w, s*(w + .26))), -.86, 3.40, -.30, .09, 'smooth', .01); block(x, *sorted((s*(w + .02), s*(w + .24))), 2.75, 3.82, .09, .16, 'smooth', .02); turn = [(.09, 2.78), (.17, 2.80), (.19, 2.90), (.15, 3.02), (.17, 3.30), (.28, 3.55), (.32, 3.72), (.28, 3.82)]; [stone(x, [(o, s*(w + e), z) for o, z in turn] + [(.09, s*(w + e), 3.82)], [list(range(9))[::d]], 'smooth', grey(.92)) for e, d in ((.04, -s), (.22, s))]; stone(x, [(o, s*(w + e), z) for e in (.04, .22) for o, z in turn], [[i, 8 + i, 9 + i, i + 1][::s] for i in range(7)], 'smooth', grey(.98), True)
    block(x, -w - .26, w + .26, 3.40, 3.84, -.30, .10, 'smooth', .01); s_ = Mesh(); sash(s_, w, 4.26, (4, 2), (3, 6), .76, o=-.22, broad=1.8); behind(s_, w, 4.26, 9, o=-.32); x.join(s_, (0, 0, -.86)); g = [(0, 0), (.30, .01), (.32, .07), (.38, .10), (.40, .16), (0, .17)]; run(x, -1.30, 1.30, up(g, 3.84), length=0); sweep(x, [(0, -1.42, 0, 1, 0), (0, 0, .46, 1, 0), (0, 1.42, 0, 1, 0)], up(g, 3.98), length=0); stone(x, [(.06, -1.3, 4.0), (.06, 1.3, 4.0), (.06, 0, 4.45)], [[0, 1, 2]], 'smooth', grey(.8)); m.join(x)
    s4 = [(0, -W), (0, -4.20), (.42, -4.20), (.42, -1.42), (.12, -1.42), (.12, 1.42), (.42, 1.42), (.42, 4.20), (0, 4.20), (0, W)]; step(m, s4, TOP, length=1.5)
    for s in (-1, 1): a, b = sorted((s*1.42, s*4.20)); stone(m, [(0, a, 4.42), (.47, a, 4.42), (.47, b, 4.42), (0, b, 4.42)], [[3, 2, 1, 0]], 'smooth', grey(.6)); block(m, a, b, 4.42, 4.56, 0, .42, 'smooth', .006)
    crown(m)
def crown(m):
    """Raised middle over the columns: four flat pillars, broken cornice, gable with the arms."""
    f = .50; z0, z1 = 5.50, 8.80; w = 4.42; wins = [(-.80, .80, 6.10, 8.42), (-3.095, -2.495, 6.49, 8.37), (2.495, 3.095, 6.49, 8.37)]; s = Mesh(); plane(s, -w, w, z0, 9.4, wins); ashlar(s, -w, w, np.linspace(z0, z1, 8), [(-1.08, 1.08, 5, 9), *wins[1:]], .04); [s.join(near.SHAPES['n_loop_up'], (-.01, q*2.795, 0)) for q in (-1, 1)]
    for q in (-3.72, -1.94, 1.94, 3.72): block(s, q - .36, q + .36, z0, z0 + .55, 0, .14, 'smooth', .01); block(s, q - .33, q + .33, z0 + .55, z1, 0, .115, 'smooth', .01)
    surround(s, .77, .30, 6.15, 8.40, 5.55, .09, .30, .40); casement(s, .77, 6.15, 8.40, (4, 2), (3, 3), .66, -.20, 7); n = 13; t = np.linspace(-1, 1, n); arc_ = lambda k, h: [(y*(1.42 + k), 8.86 + h*(1 - y*y)) for y in t]                                                            # window with its round gable
    for a, b, oa, ob, k in ((arc_(0, .36), arc_(0, .44), .10, .24, .8), (arc_(0, .44), arc_(.02, .52), .24, .30, .95), (arc_(.02, .52), arc_(.02, .60), .30, .30, 1.), (arc_(.02, .60), arc_(0, .62), .30, 0, .9)): stone(s, [(oa, *p) for p in a] + [(ob, *p) for p in b], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'smooth', grey(k), True)
    stone(s, [(.10, y, z) for y, z in arc_(0, .37)], [list(range(n))[::-1]], 'smooth', grey(.88)); run(s, -1.40, 1.40, [(0, 8.72), (.10, 8.73), (.24, 8.78), (.28, 8.84), (.28, 8.90), (0, 8.92)], length=0)
    ent = [(0, z1), (.02, z1 + .01), (.02, z1 + .40), (.06, z1 + .42), (.10, z1 + .50), (.28, z1 + .56), (.30, z1 + .68), (.38, z1 + .74), (.38, z1 + .80), (0, z1 + .84)]
    for q in (-1, 1): a, b = sorted((q*1.55, q*4.10)); step(s, [(0, a), (.12, a), (.12, b), (0, b)], ent, length=0)
    apex, eave = 11.62, z1 + .80; e = w + .42; low_ = eave - .2 + (apex - .12 - eave + .2)*(1 - w/e) + .06; tri = [(.03, -w, eave - .3), (.03, w, eave - .3), (.03, w, low_), (.03, 0, apex - .06), (.03, -w, low_)]; s.add(tri + [(.03, -1.6, 8.6), (.03, 1.6, 8.6), (.03, 1.6, eave - .3), (.03, -1.6, eave - .3)], [[0, 1, 2, 3, 4], [5, 6, 7, 8]], 'gable'); arms(s, 10.20, .035); rake = [(-.02, 0), (.10, .02), (.14, .10), (.34, .16), (.36, .30), (.46, .38), (.46, .46), (-.05, .52)]
    sweep(s, [(0, -e, eave - .20, 1, 0), (0, 0, apex - .12, 1, 0), (0, e, eave - .20, 1, 0)], rake, length=1.6)
    for q in (-1, 1): stone(s, [(o, q*e, z + eave - .20) for o, z in rake], [list(range(len(rake)))[::-q]], 'smooth', grey(.9))
    m.join(s, (f, 0, 0))

# ---------- sections; face, VN and so on come from build.py ----------
def north(m, fn, u, v): s = Mesh(); fn(s); n = len(m.v); m.join(s); m.v[n:] = [(u - y, v + o, z) for o, y, z in m.v[n:]]
def side(d, m, fn, at, v):
    """fn drawn in the facade frame on a wall that looks east (E) or west (W), y 0 at v."""
    s = Mesh(); fn(s); n = len(m.v); m.join(s); g = 1 if d == 'E' else -1; m.v[n:] = [(at + g*o, v + g*y, z) for o, y, z in m.v[n:]]
def pipe(m, y, top, foot, o=.10): tube(m, [(o, y, foot), (o, y, top - .30)], .055, 'paint', 8, tint=PIPE); lathe(m, [(.055, 0), (.10, .10), (.12, .22), (.10, .28), (.0, .30)], (o, y, top - .32), 'paint', 8, PIPE); [bar(m, y - .065, y + .065, z, z + .05, 0, o + .06, times(PIPE, .8)) for z in np.arange(foot + 1, top - 1, 2.2)]
PICK = lambda base, n: f'{base}{R.randrange(n)}'
def naval(m, face, VN, s, NC, end, raised, ground):
    """East (s 1) or west (-1) part of the naval house: three close axes, one single axis under the raised storey, eight single ones."""
    u = lambda d: NC + s*d; W = 10.9; step_ = (end - raised)/8; tri = (14.2, 17.05, 19.9); one = [raised - 3.12] + [raised + (i + .5)*step_ for i in range(8)]; lines = [raised - 6.28] + [raised - .42] + [raised + i*step_ for i in range(1, 8)]
    def ops(ds, up): return [(u(d), .8, -4.8, -2.2, .2, 'rect', 'n_eye') for d in ds] + [(u(d), .98, .84, 3.8, .2, 'rect', PICK('n_up', 4)) for d in ds]
    three = [(u(d), .96, -6.15, -2., .2, 'rect', PICK('n_low', 3)) for d in tri] + [(u(d), .96, -.66, 3.9, .2, 'rect', PICK('n_tall', 3)) for d in tri] + [(u(d), .97, 5.55, 6.6, .2, 'rect', 'n_half') for d in tri] + [(u(one[0]), 1.1, 5.55, 6.5, .2, 'rect', 'n_flat')]
    bars = lambda a, b: [(*sorted((u(a), u(b))), -1.12, -.2, .06, 'none'), (*sorted((u(a), u(b))), 4.52, 5.5, .06, 'none')] + [(u(d) - .44, u(d) + .44, -6.15, 4.5, .06, 'none') for d in lines + [end - .5] if a < d < b]
    face(m, 'N', VN, *sorted((u(W), u(raised))), -8., 8.90, 'ochre', ops(one[:1], 1) + three, bars(W, raised), key='naval raised', flip=s < 0, wear=.35, fine=.75); face(m, 'N', VN, *sorted((u(raised), u(end))), -8., 6.55, 'ochre', ops(one[1:], 1), bars(raised, end), key='naval', per=3*step_, wear=.4, fine=.8)
    y = lambda d: -s*d                                                                       # facade frame looks from the street: east is left
    def stones(q):
        S = lambda a, b: sorted((y(a), y(b))); piers = [(d - .44, d + .44) for d in lines] + [(end - .98, end + .07)]
        for a, b in piers: hi = b < raised + .1; [pier(q, *S(a, b), lo, up_, .07) for lo, up_ in ((-6.15, -1.12), (-.20, 4.52), (5.52, 7.38 if hi else 6.35))]; hi and [block(q, *S(a, b), lo, up_, 0, .07, 'smooth', .01) for lo, up_ in ((7.48, 7.72), (8.16, 8.70))]
        a, b = S(W, end); T = (s > 0, s < 0); mould(q, a, b, FLOOR, T); mould(q, a, b, TOP, T); a, b = S(4.42, raised); run(q, a, b, LINE, length=2); run(q, a, b, ATTIC, length=1.6); run(q, a, b, up(CAP, 8.90), 'white', length=2.); a, b = S(raised, end); mould(q, a, b, up(CAP, 6.55), T, 'white', 2.); a, b = S(W, end); slabs(q, a, b, -7.6, -6.15, .08)
        [pipe(q, y(d), t, ground) for d, t in ((12.1, 4.5), (raised + 2*step_ - .75, 4.5), (raised + 6*step_ - .75, 4.5))]
        a, b = S(4.42, W); block(q, *S(9.95, W), 5.52, 7.38, 0, .07, 'smooth', .01); t = y(raised); stone(q, [(0, t, 6.5), (-.45, t, 6.5), (-.45, t, 8.9), (0, t, 8.9)], [[0, 1, 2, 3][::-s]], 'smooth', grey(.9))
    north(m, stones, NC, VN); face(m, 'N', VN, *sorted((u(4.42), u(W))), 5.45, 8.90, 'ochre', [(u(7.15), 1.1, 5.55, 6.5, .2, 'rect', 'n_flat')], [], key='naval over the stone', flip=s < 0, wear=.35, fine=.5)
def naval_middle(m, VN, NC): north(m, middle, NC, VN); north(m, lambda q: columns(q, 1.137), NC, VN)
def naval_east(m, face, U, VN):
    """End of the naval house over the eastern gate: blank wall between corner stones, and the ramp behind."""
    a = 55.6; face(m, 'E', U, a, VN, -8., 6.55, 'ochre', (), [(a, VN, -1.12, -.2, .06, 'none'), (a, VN, 4.52, 5.5, .06, 'none')], key='naval end', wear=.4, fine=.5)
    def fn(q): b = VN - a; [pier(q, *p, lo, hi) for p in ((0, .75), (b - .98, b)) for lo, hi in ((-6.15, -1.12), (-.20, 4.52), (5.52, 6.35))]; T = (0, 1); mould(q, 0, b, FLOOR, T); mould(q, 0, b, TOP, T); mould(q, 0, b, up(CAP, 6.55), T, 'white', 2.); slabs(q, 0, b, -7.6, -6.15, .08)
    side('E', m, fn, U, a)
def sweep_down(m, face, U, patches):
    """South of the end: the parapet sweeps down to a lower ochre wall (photo 30)."""
    v = [p for p, _ in SWEEP]; z = [q for _, q in SWEEP]; a, b = v[0], v[-1]; face(m, 'E', U, a, b, -8., z[0], 'ochre', (), [], key='naval sweep', wear=.4, fine=.5)
    p = patches['naval sweep']; n = len(SWEEP)
    m.add([(U, q, z[0] - .01) for q in v] + [(U, q, r) for q, r in SWEEP], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'ochre', uv=[p.uv(q - a, -1.) for q in v] + [p.uv(q - a, r - z[0] - 1) for q, r in SWEEP])
    sweep(m, [(U, q, r, 1, 0) for q, r in SWEEP], [(0, -.14), (.05, -.13), (.09, -.06), (.09, .03), (-.30, .06)], 'white')
SWEEP = [(43., 2.9), (49., 2.95), (51.5, 3.05), (52.8, 3.3), (53.8, 3.65), (54.7, 4.15), (55.6, 4.9)]
def garden_west(m, face, U, va, VN):
    """Side of the naval house towards the garden: seven upper windows, small ones below."""
    ups = [(va + VN)/2 + (i - 3)*3.6 for i in range(7)]; op = [(v, .98, .84, 3.8, .2, 'rect', PICK('n_up', 4)) for v in ups] + [(v, .75, -2.95, -2.2, .2, 'rect', 'n_wide') for v in ups[2:5]] + [(v, .45, -4.6, -2., .2, 'rect', 'n_thin') for v in (ups[0] - .9, ups[0] + .6, ups[1] - .5, ups[6] - .6, ups[6] + .7)] + [(ups[5] + 1.2, .62, -7., -3.6, .2, 'rect', 'n_door')]; lines = (ups[1] + 1.8, ups[5] + 2.2)
    face(m, 'W', U, va, VN, -8., 6.55, 'gold', op, [(va, VN, -1.12, -.2, .06, 'none'), (va, VN, 4.52, 5.5, .06, 'none')], key='garden side', wear=.4, fine=.65)
    def fn(q): b = VN - va; Y = lambda v: VN - v; [pier(q, *p, lo, hi) for p in [(0, .98)] + [(Y(v) - .44, Y(v) + .44) for v in lines] for lo, hi in ((-6.15, -1.12), (-.20, 4.52), (5.52, 6.35))]; T = (1, 0); mould(q, 0, b, FLOOR, T); mould(q, 0, b, TOP, T); mould(q, 0, b, up(CAP, 6.55), T, 'white', 2.); d = Y(ups[5] + 1.2); [slabs(q, *p, -7.6, -6.3, .05) for p in ((0, d - .66), (d + .66, b))]
    side('W', m, fn, U, VN)
def low_wall(m, face, VN, a, p, i0, i1, first, last):
    """Bays i0 to i1 of the wall with the blind round windows, tiles on top and a strip of old skylights over them."""
    z = -2.02; u0, u1 = a + i0*p, a + i1*p; face(m, 'N', VN, u0, u1, -8., z - .3, 'worn', [(a + (i + .5)*p, .9, -5.3, -3.84, .2, 'rect', 'n_blind') for i in range(i0, i1)], [(a + i*p - .43, a + i*p + .43, -8, z - .45, .06, 'none') for i in range(max(1, i0), i1 + (not last))] + [(u0, u1, z - .46, z, .2, 'none')], key='low wall', per=7*p, wear=.8, fine=.95)
    def fn(q):
        w = (u1 - u0)/2; [pier(q, max(-w, (u0 + u1)/2 - a - i*p - .43), min(w, (u0 + u1)/2 - a - i*p + .43), -7.2, z - .44, .055, old=True, h=.46) for i in range(max(1, i0), i1 + (not last))]; run(q, -w, w, up(EAVE, z), 'dirty', length=1.5)
        older(q, lambda: slope(q, (.40, -w, z + .02), (0, 1, 0), (-.93, 0, .367), round(2*w/near.PITCH), lambda i: .66, wide=2*w), .45, .82); g = -.20; h = .52; y = np.linspace(-w, w, round(2*w/.55) + 1)
        older(q, lambda: slope(q, (g, -w, z + .16), (0, 1, 0), (-.41, 0, .912), round(2*w/near.PITCH), lambda i: .40, eave=False, wide=2*w), .34, .9)      # dark weathered tiles with thin light ribs up to the top
        for c in y: q.add([(g + .11, c - .018, z + .19), (g + .11, c + .018, z + .19), (g - .05, c + .018, z + h + .05), (g - .05, c - .018, z + h + .05)], [[0, 1, 2, 3]], 'paint', False, grey(R.uniform(.30, .48)), [(0, 0)]*4)
        older(q, lambda: ridge(q, (g - .16, -w, z + h - .02), (g - .16, w, z + h - .02)), .36, .9)
        q.add([(g - .16, -w, z + h), (g - .16, w, z + h), (-1.2, w, z + h - .1), (-1.2, -w, z + h - .1)], [[0, 1, 2, 3]], 'paint', False, (.02, .016, .013), [(0, 0)]*4)
    north(m, fn, (u0 + u1)/2, VN)
def corner_wall(m, face, d, at, a, b, z, mat, ops, lines, key, foot=None, old=False, wear=1., turn=(0, 0)):
    """One wall of a one storey corner house, with piers, moulding and the edge of the tiles; the roof itself comes from hipped()."""
    doors = [(c, w) for c, w, lo, *_ in ops if lo < -6]; face(m, d, at, a, b, -8., z, mat, ops, [(u - .44, u + .44, -8, z - .45, .06, 'none') for u in lines] + [(a, b, z - .46, z, .2, 'none')], key=key, wear=wear, fine=.8)
    def fn(q):
        Y = (lambda x: (a + b)/2 - x) if d in 'NW' else (lambda x: x - (a + b)/2); w = (b - a)/2; ends = [a] + [x for c, h in sorted(doors) for x in (c - h - .25, c + h + .25)] + [b]
        for x in lines: p, r = max(-w, Y(x) - .44), min(w, Y(x) + .44); pier(q, p, r, foot if foot else -7.4, z - .44, .055, old=old, kind='smooth')
        mould(q, -w, w, up(EAVE, z), turn, 'dirty' if old else 'smooth')
        if foot: [slabs(q, *sorted((Y(p), Y(r))), -7.8, foot, .07) for p, r in zip(ends[::2], ends[1::2])]
    (north if d == 'N' else lambda M, f, c, v: side(d, M, f, v, c))(m, fn, (a + b)/2, at)
def older(m, fn, k=.55, warm=.93):
    """What fn draws in m, darker and browner: old roofs, dirty stone."""
    n = len(m.t); fn(); m.t[n:] = [(a*k, b*k*warm, c*k*warm*.95) for a, b, c in m.t[n:]]
def quarter(m, fn): s = Mesh(); fn(s); n = len(m.v); m.join(s); m.v[n:] = [(-y, x, z) for x, y, z in m.v[n:]]            # roof whose ridge runs north: drawn with u along v
def gate_wall(m, face, VN, a, b, x, w, zs, rise, top, g, old):
    """Stone wall with an arched iron gate between two houses."""
    y = (a + b)/2 - x; h = .45; half_ = w + .62; H = top - .40 - zs; kind, t = ('rough', (.42, .84)) if old else ('smooth', (.84, 1.))
    def fn(q):
        W = (b - a)/2; lines = zs + h*np.arange(-12, 9); lines = [z for z in lines if g - .6 < z < top - .36] + [top - .16]; plane(q, -W, W, g - .5, top, [(y - w - .03, y + w + .03, g - 1, zs + rise + .02)])
        ashlar(q, -W, W, lines, [(y - w - .45, y + w + .45, -9, zs), (y - half_, y + half_, zs, 9)], .06, 0, kind, length=1.0, t=t); s = Mesh(); c = [z for z in lines if z < zs + .01]
        vault(s, w, zs, rise, half_, H, 7, -.34, .09 if old else .065, kind, .02 if old else .012, t); [block(s, *sorted((k*w, k*(w + .45))), lo + .008, hi - .008, -.34, .11 if old else .065, kind, .035 if old else .012, tone(*t)) for k in (-1, 1) for lo, hi in zip(c, c[1:])]
        ironwork(s, w, zs, rise, g, zs - .10); old and noparking(s, .75, zs - 1.5, -.12); q.join(s, (0, y, 0)); run(q, -W, W, up(EAVE, top), 'dirty' if old else 'smooth', length=1.4); older(q, lambda: slope(q, (.40, -W, top + .02), (0, 1, 0), (-.93, 0, .367), round(2*W/near.PITCH), lambda i: 1.0, wide=2*W), .5 if old else 1, .85 if old else 1); passage(q_ := Mesh(), w, zs + rise, g); q.join(q_, (0, y, 0))
        lo = max(top - 1.0, zs + rise + .06); q.add([(-.62, -W, lo), (-.62, W, lo), (-.62, W, top + .39), (-.62, -W, top + .39)], [[3, 2, 1, 0]], 'stone', False, grey(.7), [(0, .1), (1, .1), (1, .4), (0, .4)])
        for d in (-1, 1): stone(q, [(0, d*W, g), (-.62, d*W, g), (-.62, d*W, top + .39), (.28, d*W, top - .02), (0, d*W, top - .4)], [[0, 1, 2, 3, 4][::-d]], 'dirty' if old else 'smooth', grey(.7))
    north(m, fn, (a + b)/2, VN)
def chimney(m, u, v):
    """Eight-sided cement chimney over the western corner house: smooth streaked cement, pale ribs, a separate straight beige head."""
    s = Mesh(); n = 8; q = [math.pi/8 + i*math.pi/4 for i in range(n)]; prof = [(3.1, .4), (2.65, 3.2), (2.25, 5.8), (1.90, 8.15)]; at = lambda r, e, z: np.array((r*math.cos(e), r*math.sin(e), z))
    def noise(x, z, seed):                                                                # smooth blotches, x once round the shaft
        g = np.random.default_rng(seed).uniform(-1, 1, (16, 64)); i, j = int(math.floor(z)), int(math.floor(x)); f, h = x - j, z - i; f, h = f*f*(3 - 2*f), h*h*(3 - 2*h); q = lambda a, b: g[a % 16, b % 64]
        return (q(i, j)*(1 - f) + q(i, j + 1)*f)*(1 - h) + (q(i + 1, j)*(1 - f) + q(i + 1, j + 1)*f)*h
    def shaft(levels, col, streak):
        zs = np.array([z for _, z in levels]); rs = [r for r, _ in levels]; zz = sorted({*zs, *np.arange(zs[0], zs[-1], .3)})
        def shade(face, x, z):
            w = (face + x)*8; k = 1 + streak*(1.1*noise(w/6, z/1.1, 1) + .7*noise(w/2, z/.45, 2) + .5*noise(w, z/2.5, 3)) + R.uniform(-.06, .06); return times(col, max(.35, k))
        for n_, (a, b) in enumerate(zip(q, q[1:] + q[:1])):
            for z0, z1 in zip(zz, zz[1:]):
                r0, r1 = np.interp([z0, z1], zs, rs); A, B, C, D = at(r0, a, z0), at(r0, b, z0), at(r1, b, z1), at(r1, a, z1)
                for i in range(4): x, y = i/4, (i + 1)/4; stone(s, [A + (B - A)*x, A + (B - A)*y, D + (C - D)*y, D + (C - D)*x], [[0, 1, 2, 3]], 'white', [shade(n_, x, z0), shade(n_, y, z0), shade(n_, y, z1), shade(n_, x, z1)])
    shaft(prof, (.42, .38, .29), .62); shaft([(1.42, 8.15), (1.40, 10.25)], (.42, .36, .24), .45); shaft([(1.58, 10.25), (1.58, 10.5)], (.52, .44, .30), .08)
    for r, z in ((1.90, 8.15), (1.58, 10.25), (1.58, 10.5)): stone(s, [at(r, a, z) for a in q], [list(range(n))[::-1 if z == 10.25 else 1]], 'white', (.34, .30, .22))
    s.add([at(1.1, a, 10.505) for a in q], [list(range(n))], 'paint', False, (.02, .02, .02), [(0, 0)]*n)
    for a in q:                                                                             # openings under the cap (photos 11, 13)
        e = a + math.pi/8; o = np.array((math.cos(e), math.sin(e), 0))*(1.40*math.cos(math.pi/8) + .012); t = np.array((-math.sin(e), math.cos(e), 0))*.34; s.add([o + t*k + (0, 0, z) for k, z in ((-1, 9.72), (1, 9.72), (1, 10.16), (-1, 10.16))], [[0, 1, 2, 3]], 'paint', False, (.012, .011, .01), [(0, 0)]*4)
    for a in q: tube(s, [at(r + .01, a, z) for r, z in prof], .07, 'paint', 5, tint=(.36, .33, .26))
    m.join(s, (u, v, 0))
def vent(m, u, v):
    """Louvred vent along the western roof slope and two round cowls (photos 13, 14); u: its face, v: its middle."""
    def box(a, b, c, col, mat='paint'): m.add([(x, y, z) for z in c for y in b for x in a], [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]], mat, False, col, [(0, 0)]*8)
    box((u, u + 2.4), (v - 2.6, v + 2.6), (-1.0, .55), (.20, .15, .09))
    for y in (-1.95, -.65, .65, 1.95):
        box((u - .02, u), (v + y - .55, v + y + .55), (-.55, .42), (.012, .01, .008))
        for z in np.arange(-.50, .40, .14): box((u - .07, u - .02), (v + y - .55, v + y + .55), (z, z + .05), (.30, .23, .14))
    box((u - .25, u + 2.6), (v - 2.8, v + 2.8), (.55, .68), (.28, .05, .03))
    for x, y, z in ((u + .7, v + 2.0, .68), (u + .4, v + 6.2, -.5)):
        lathe(m, [(.5, -.6), (.5, 0), (.62, .06), (.62, .85), (.55, .9), (0, .92)], (x, y, z), 'paint', 14, (.50, .40, .24))
def brick(m, u, v):
    """Tall round brick chimney in the yard: every brick its own quad in front of the mortar, soot towards the top."""
    rad = lambda z: float(np.interp(z, [-8, 4.4, 18.2, 18.5, 19., 19.3], [1.0, .9, .74, .95, .95, .80])); n = 22
    def ring(z0, z1, a0, a1, lift, col):
        pt = lambda a, z: (u + (rad(z) + lift)*math.cos(a), v + (rad(z) + lift)*math.sin(a), z); stone(m, [pt(a0, z0), pt(a1, z0), pt(a1, z1), pt(a0, z1)], [[0, 1, 2, 3]], 'smooth', col)
    zs = [-8., -2.5, 4.4, 11., 18.2, 18.5, 19., 19.3]
    for z0, z1 in zip(zs, zs[1:]): [ring(z0, z1, i*math.tau/n, (i + 1)*math.tau/n, -.012, (.52, .40, .30)) for i in range(n)]
    z = -2.5; row = 0
    while z < 19.25:
        h = min(.12, 19.3 - z); soot = 1 - .55*max(0, min(1, (z - 12.)/7.))
        for i in range(n):
            k = R.uniform(.72, 1.18)*soot*(.82 + .18*math.sin(i*.9 + z*.7)*math.sin(z*1.9 + i*2.3)); a = (i + .5*(row % 2))*math.tau/n
            ring(z + .006, z + h - .006, a + .008, a + math.tau/n - .008, 0, (.66*k, .22*k + .02*(1 - soot), .12*k + .03*(1 - soot)))
        z += .12; row += 1
    m.add([(u + .8*math.cos(a), v + .8*math.sin(a), 19.3) for a in np.arange(n)*math.tau/n], [list(range(n))], 'paint', False, (.03, .02, .018), [(0, 0)]*n)
def library():
    """Shapes of the street side; SPECIAL tells the walls which hole each needs."""
    SPECIAL.clear()
    special('n_eye', .74, -4.76, -2.26, eye, hug(oval(.74, -4.76, -2.26))); special('n_blind', .90, -5.30, -3.84, blind, None); b = [(y, z) for y, z in oval(.90, -5.30, -3.84)]; ring = hug(b)
    def fill(m, y, mat): ring(m, y, mat); q = oval(.72, -5.13, -4.01); stone(m, [(-.12, y + a, z) for a, z in q], [list(range(len(q)))], 'dirty', (.52, .41, .23))
    SPECIAL['n_blind'] = (.90, -5.30, -3.84, fill)
    for i, r in enumerate((0, 6, 7, 9)): special(f'n_up{i}', .80, 1.02, 3.56, lambda m: upper(m, r))
    for i, r in enumerate((3, 5, 12)): special(f'n_low{i}', .72, -4.80, -2.20, lambda m: low(m, r)); special(f'n_tall{i}', .72, -.60, 2.55, lambda m: tall(m, (9, 2, 10)[i]))
    q = lune(.80, 5.55, .80, .05); special('n_half', .80, 5.55, 6.40, half, hug(q)); q = lune(.95, 5.55, .34, .52); special('n_flat', .95, 5.55, 6.41, lambda m: half(m, flat=True), hug(q))
    shape('n_loop', lambda m: loop(m, 1.16, 3.70)); shape('n_loop_up', lambda m: loop(m, 6.64, 8.22))
    def plain(w, z0, z1, small, rest, split, room): return lambda m: (near.frame(s := Mesh(), w, z1 - z0, .16), m.join(s, (0, 0, z0)), casement(m, w, z0, z1, small, rest, split, -.10, room))
    special('n_wide', .66, -2.96, -2.18, lambda m: (near.frame(s := Mesh(), .62, .70, .14), leaf(s, -.62, .62, 0, .70, 4, 1), near.grille(s, .62, .70, 7, (.3, .7)), behind(s, .62, .70, 11), m.join(s, (0, 0, -2.92))))
    special('n_thin', .34, -4.44, -2.16, lambda m: (near.frame(s := Mesh(), .30, 2.2, .14), leaf(s, -.30, .30, 0, 2.2, 1, 3), behind(s, .30, 2.2, 6), m.join(s, (0, 0, -4.40))))
    special('n_door', .62, -8., -3.75, lambda m: door(m, .60, -6.62, -3.8, .12, (.012, .014, .014)))
    for i, r in enumerate((10, 7, 13)): special(f'c_east{i}', .72, -5.02, -2.82, lambda m: panes(m, .68, -4.98, -2.86, r))
    special('c_west', .76, -4.18, -1.92, barred); special('c_door', .92, -8., -2.70, lambda m: door(m, .88, -7.15, -2.76, .28)); special('c_gate', .88, -8., -2.30, lambda m: door(m, .84, -5.75, -2.28, .22, (.012, .022, .02), .22), None)
    def ring_window(m):
        c, r, f = -4.05, .68, .26; p = lambda k, a0, a1: [((r + k)*math.sin(a), c + (r + k)*math.cos(a)) for a in np.linspace(a0, a1, 8)]
        for i in range(6): a = i*math.pi/3; wedge(m, p(0, a + .004, a + math.pi/3 - .004), p(f, a + .004, a + math.pi/3 - .004), -.26, .04, 'smooth', .012, tone(.8, 1.))
        s = Mesh(); near.grille(s, r, 2*r, 7, (.17, .33, .5, .67, .83)); behind(s, r, 2*r, 11, o=-.28); m.join(s, (0, 0, c - r))
    special('y_ring', .86, -4.91, -3.19, ring_window, hug(oval(.86, -4.91, -3.19))); special('y_door', 2.36, -8., -3.0, lambda m: door(m, 2.3, -6.85, -3.05, .24, (.030, .036, .036)))
