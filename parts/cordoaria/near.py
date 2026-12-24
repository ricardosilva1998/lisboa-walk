# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes of the near version, plain numpy: build.py uses them in Blender, dry.py draws them without it.
Facade frame as in mesh.py: o out of the wall, y to the right seen from outside, z up. Every face brings its place in a picture (maps.py):
stone (4 m sheet: smooth, rough, white plaster, dirty), clay (16 tiles x 12 rows), gates, rooms; 'paint' has only its corner colour. Shapes that repeat are built once (SHAPES) and placed (PLACES)."""
import math, random
import numpy as np
from mesh import Mesh, tube, lathe
R = random.Random(1779); SHAPES, PLACES, SPECIAL = {}, [], {}                             # SPECIAL: openings of the street side (street.py)
SHEET = 4.; BAND = dict(smooth=(0, 1.3), rough=(1.3, 2.4), white=(2.4, 3.2), dirty=(3.2, 4.))                 # metres of the stone sheet
PITCH, ROW, RISE = .22, .36, .095                                                       # roof tiles: step along the eave, visible length, height of a cover tile
GREEN, WHITE, IRON, DARKIRON = (.012, .035, .028), (.72, .73, .72), (.010, .030, .024), (.012, .013, .013)
grey = lambda k: (k, k*.985, k*.955)
def tone(a=.86, b=1.): return grey(R.uniform(a, b))
def times(t, k): return tuple(min(1, q*k) for q in t)

# ---------- stone ----------
def stone(m, v, f, kind='smooth', tint=(1, 1, 1), smooth=False):
    """Stone piece: every face is laid on its own place of the sheet, the long side of the piece along the sheet."""
    v = np.asarray(v, float); lo, hi = BAND[kind]; ext = np.ptp(v, axis=0); a = int(np.argmax(ext)); rest = [i for i in range(3) if i != a]; r = R.random()*SHEET; span = hi - lo; s = R.uniform(0, max(0, span - sorted(ext)[1] - .1))
    t = np.broadcast_to(np.asarray(tint, float).reshape(-1, 3), (len(v), 3))
    for q in f:
        p = v[q]; n = np.abs(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(q) - 1))); k = int(np.argmax(n)); i, j = (a, [x for x in rest if x != k][0]) if k != a else rest
        w = p[:, j] - v[:, j].min(); uv = np.c_[(p[:, i] + r)/SHEET, (lo + .03 + s + np.clip(w, 0, span - .06 - s))/SHEET]; m.add(p, [list(range(len(q)))], 'stone', smooth, t[q], uv)
def block(m, y0, y1, z0, z1, o0, o1, kind='smooth', b=.01, tint=None):
    """Cut stone with worn edges; its back is open."""
    e = .35*b; t = tint or tone(); rings = [(o0, 0, .55), (o1 - b, 0, .8), (o1 - e, e, .97), (o1, b, 1.)] if kind == 'rough' else [(o0, 0, .9), (o1 - b, 0, .97), (o1, b, 1.)]
    v = [(o + (R.gauss(0, .004) if kind == 'rough' and d else 0), y, z) for o, d, _ in rings for y, z in ((y0 + d, z0 + d), (y1 - d, z0 + d), (y1 - d, z1 - d), (y0 + d, z1 - d))]; n = 4*len(rings)
    stone(m, v, [[k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i] for k in range(0, n - 4, 4) for i in range(4)] + [[n - 4, n - 3, n - 2, n - 1]], kind, [times(t, c) for _, _, c in rings for _ in range(4)])
def wedge(m, a, b, o0, o1, kind='rough', c=.03, tint=None):
    """Stone of an arch between two equally long lines a (inner) and b (outer), both from left to right."""
    t = tint or tone(); a, b = np.array(a, float), np.array(b, float); n = len(a); lp = np.r_[a, b[::-1]]; mid = lp.mean(0); k = len(lp); d = lp - mid; ins = mid + d*(1 - c/np.maximum(np.abs(d).max(0), .05))
    s = Mesh(); v = [(o0, *p) for p in lp] + [(o1 - c, *p) for p in lp] + [(o1, *p) for p in ins]; stone(m, v, [[j + i, j + (i + 1) % k, j + k + (i + 1) % k, j + k + i] for j in (0, k) for i in range(k)] + [[2*k + i, 2*k + i + 1, 3*k - 2 - i, 3*k - 1 - i] for i in range(n - 1)], kind, [times(t, q) for q in (.5, .85, 1.) for _ in range(k)])
def sweep(m, pts, prof, kind='smooth', tint=None, length=0, soft=False):
    """Moulding along pts (u, v, lift, du, dv: the way out), prof [(out, z)...] from bottom to top, in plan coordinates; length: cut into stones of about so many metres with a hair joint."""
    lo, hi = BAND[kind]; arc = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(prof, prof[1:])])]; arc = lo + .03 + arc*min(1, (hi - lo - .06)/arc[-1])
    for p, q in zip(pts, pts[1:]):
        p, q = np.array(p, float), np.array(q, float); L = math.hypot(*(q - p)[:3]); n = max(1, round(L/length)) if length else 1; c = np.linspace(0, 1, n + 1); c[1:-1] += [R.uniform(-.2, .2)/n for _ in range(n - 1)]; r = R.random()*4
        for a, b in zip(c, c[1:]):
            t = tint or tone(.80, 1.); g = 0; kk = kind if kind != 'dirty' or not length or R.random() < .6 else 'smooth'; dv = (BAND[kk][0] - lo)/SHEET; ends = [p + (q - p)*(a + g*(a > 0)), p + (q - p)*(b - g*(b < 1))]; j = 0
            v = [(e[0] + (o + j)*e[3], e[1] + (o + j)*e[4], z + e[2]) for e in ends for o, z in prof]; k = len(prof); uv = [((r + s*L)/SHEET, w/SHEET + dv) for s in (a, b) for w in arc]
            m.add(v, [[i, k + i, k + i + 1, i + 1] for i in range(k - 1)], 'stone', soft, [t]*len(v), uv)
BELT = [(0, -2.03), (.03, -2.02), (.045, -1.985), (.085, -1.955), (.12, -1.94), (.125, -1.9), (.15, -1.89), (.15, -1.815), (.13, -1.80), (0, -1.785)]
def run(m, y0, y1, prof, kind='smooth', length=1.5, tint=None):
    """Moulding on a straight wall (facade frame) with closed ends."""
    s = Mesh(); sweep(s, [(0, y0, 0, 1, 0), (0, y1, 0, 1, 0)], prof, kind, tint, length); m.join(s)
    for y, d in ((y0, 1), (y1, -1)): stone(m, [(o, y, z) for o, z in prof], [list(range(len(prof)))[::d]], kind, tone())
def quoins(m, a0, a1, lo, hi, out=.10, side=0):
    """Rough corner stones, one per course, on a thin strip of smooth stone; side: -1 the corner is at a0, 1 at a1, 0 a pier (no corner)."""
    if side: c = (a0, a0 + .075) if side < 0 else (a1 - .075, a1); block(m, *c, lo, hi, 0, .075, 'smooth', .012); a0, a1 = (a0 + .10, a1) if side < 0 else (a0, a1 - .10)
    m.add([(.028, a0 - .025, lo), (.028, a1 + .025, lo), (.028, a1 + .025, hi), (.028, a0 - .025, hi)], [[0, 1, 2, 3]], 'stone', False, grey(.42), [(0, .1), (.3, .1), (.3, .12), (0, .12)])
    for y, d in ((a0 - .025, 1), (a1 + .025, -1)): m.add([(0, y, lo), (.028, y, lo), (.028, y, hi), (0, y, hi)], [[0, 1, 2, 3][::d]], 'stone', False, grey(.7), [(0, .1), (.02, .1), (.02, .2), (0, .2)])
    z = lo
    for n, top in (((max(1, round((min(hi, -2.03) + 6.25)/.472))), min(hi, -2.03)), (8, hi)):
        if z >= top - .1: continue
        if z < -6.3: block(m, a0, a1, z, -6.25, 0, out + .015, 'smooth', .012); z = -6.25
        h = (top - z)/n
        for i in range(n): j = R.uniform(-.006, .006); block(m, a0 + R.uniform(0, .008), a1 - R.uniform(0, .008), z + i*h + .009, z + (i + 1)*h - .009, .02, out + j, 'rough', .038, tone(.80, 1.))
        z = top + .245                                                                  # the belt lies between
def slabs(m, a0, a1, z0, top, out=.05):
    """Plinth of smooth slabs."""
    n = max(1, round((a1 - a0)/1.05)); c = np.linspace(a0, a1, n + 1); c[1:-1] += [R.uniform(-.18, .18) for _ in range(n - 1)]
    for a, b in zip(c, c[1:]): block(m, a + .003, b - .003, z0, top + R.uniform(-.004, .004), 0, out + R.uniform(-.004, .004), 'smooth', .010, tone(.78, 1.))

# ---------- windows ----------
def bar(m, y0, y1, z0, z1, o0, o1, col, mat='paint'):
    c = times(col, R.uniform(.92, 1.05)); m.add([(o0, y0, z0), (o0, y1, z0), (o0, y1, z1), (o0, y0, z1), (o1, y0, z0), (o1, y1, z0), (o1, y1, z1), (o1, y0, z1)], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7]], mat, False, c, [(0, 0)]*8)
def leaf(m, y0, y1, z0, z1, cols, rows, t=.042, g=.02, o=-.10, low=0, top=None):
    """White casement with its panes; low: height of a solid panel at the foot; top: height of a flat arch over y, for the head of the frame."""
    top = top or (lambda y: z1); s = 6 if top(y0) != z1 or top(y1) != z1 or top((y0 + y1)/2) != z1 else 1
    bar(m, y0, y0 + t, z0, top(y0 + t/2), o - .04, o, WHITE); bar(m, y1 - t, y1, z0, top(y1 - t/2), o - .04, o, WHITE); bar(m, y0 + t, y1 - t, z0, z0 + t + low, o - .04, o - .004, WHITE)
    if low: bar(m, y0 + t + .05, y1 - t - .05, z0 + .07, z0 + low - .03, o - .004, o + .006, WHITE)
    ys = np.linspace(y0 + t, y1 - t, s + 1)
    for a, b in zip(ys, ys[1:]): za, zb = top(a), top(b); m.add([(o, a, za - t), (o, b, zb - t), (o, b, zb), (o, a, za), (o - .04, a, za - t), (o - .04, b, zb - t)], [[0, 1, 2, 3], [4, 5, 1, 0]], 'paint', False, WHITE, [(0, 0)]*6)
    a, b, c = y0 + t, y1 - t, z0 + t + low; w = (b - a)/cols; h = (z1 - t - c)/rows
    for i in range(1, cols): y = a + i*w; bar(m, y - g/2, y + g/2, c, top(y) - t, o - .035, o - .006, WHITE)
    for i in range(1, rows): bar(m, a, b, c + i*h - g/2, c + i*h + g/2, o - .034, o - .008, WHITE)
    for i in range(cols):
        for j in range(rows):
            for y, yy in zip(np.linspace(a + i*w, a + (i + 1)*w, s//2 + 2)[:-1] if s > 1 else [a + i*w], np.linspace(a + i*w, a + (i + 1)*w, s//2 + 2)[1:] if s > 1 else [a + (i + 1)*w]):
                p = R.gauss(0, .0025); q = R.gauss(0, .0025); z, zz = c + j*h, c + (j + 1)*h; m.add([(o - .022 + p, y, z), (o - .022 - p, yy, z), (o - .022 + q, yy, min(zz, top(yy) - t)), (o - .022 - q, y, min(zz, top(y) - t))], [[0, 1, 2, 3]], 'glass', False, (1, 1, 1), [(0, 0)]*4)
def sash(m, w, h, small=(2, 1), lower=(1, 4), split=.755, low=0, o=-.10, arch=None, edge=GREEN, broad=1.):
    """Green fixed frame, white top light and two white leaves, for a clear opening from -w to w and 0 to h; arch: rise of a flat arch."""
    top = (lambda y: h - arch*(y/w)**2) if arch else lambda y: h; g = .055; z = h*split; bar(m, -w, -w + g, 0, top(w), o - .07, o + .035, edge); bar(m, w - g, w, 0, top(w), o - .07, o + .035, edge); bar(m, -w + g, w - g, 0, g, o - .07, o + .03, edge); bar(m, -w + g, w - g, z - .035, z + .035, o - .07, o + .045, GREEN)
    ys = np.linspace(-w + g, w - g, 9 if arch else 2)
    for a, b in zip(ys, ys[1:]): m.add([(o + .035, a, top(a) - g), (o + .035, b, top(b) - g), (o + .035, b, top(b)), (o + .035, a, top(a)), (o - .07, a, top(a) - g), (o - .07, b, top(b) - g)], [[0, 1, 2, 3], [4, 5, 1, 0]], 'paint', False, edge, [(0, 0)]*6)
    leaf(m, -w + g, w - g, z + .035, h - g, *small, o=o, top=(lambda y: top(y) - g) if arch else None, t=.034*broad, g=.02*broad); [leaf(m, a, b, g, z - .035, *lower, o=o, low=low, t=.042*broad, g=.02*broad) for a, b in ((-w + g, 0), (0, w - g))]; bar(m, -.028*broad, .028*broad, g, z - .035, o, o + .014, WHITE)
def frame(m, w, h, f, out=.035, ears=0, sill=True, deep=.24):
    """Flat stone frame round a clear opening of half width w and height h."""
    k = R.uniform(-.02, .02); t = [tone(.80, 1.) for _ in range(4)]
    for s, c in ((-1, t[0]), (1, t[1])): a, b = sorted((s*w, s*(w + f))); block(m, a, b, 0, h - ears + (0 if ears else 0), -deep, out, 'smooth', .009, c)
    if ears:
        for s in (-1, 1): a, b = sorted((s*w, s*(w + f + .05))); block(m, a, b, h - ears, h - .002, -deep, out + .004, 'smooth', .009, times(t[2], .97))
    block(m, -w - f - (.05 if ears else 0), w + f + (.05 if ears else 0), h, h + f, -deep, out + .004, 'smooth', .009, t[2])
    if sill: block(m, -w - f, w + f, -f, 0, -deep, out + .012, 'smooth', .011, t[3])
def grille(m, w, h, n=7, cross=(.05, .27, .5, .73, .95), o=-.015):
    for y in np.linspace(-w, w, n + 2)[1:-1]: tube(m, [(o, y, .01), (o, y, h - .01)], .012, 'paint', 5, tint=DARKIRON)
    for c in cross:
        tube(m, [(o + .012, -w - .01, c*h), (o + .012, w + .01, c*h)], .015, 'paint', 5, tint=DARKIRON)
        for y in np.linspace(-w, w, n + 2)[1:-1]: bar(m, y - .02, y + .02, c*h - .021, c*h + .021, o - .01, o + .032, DARKIRON)
def cell(k, a, b): k = int(k); return ((k % 4 + .01 + .98*a)/4, (k//4 + .01 + .98*b)/4)
def behind(m, w, h, k, deep=1.1, o=-.19):
    """What stands behind the glass: cells 0 to 5 and 14 are rooms (back wall in the middle of the picture, side walls round it), the others hang right behind the panes."""
    if k < 6 or k == 14:
        q = [(-w, 0), (w, 0), (w, h), (-w, h)]; u = [(0, 0), (1, 0), (1, 1), (0, 1)]; ins = lambda p: (.22 + .56*p[0], .22 + .56*p[1]); v = [(o, *p) for p in q] + [(o - deep, *p) for p in q]; t = [cell(k, *p) for p in u] + [cell(k, *ins(p)) for p in u]
        m.add(v, [[4, 5, 6, 7]] + [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'rooms', False, (1, 1, 1), t)
    else: m.add([(o, -w, 0), (o, w, 0), (o, w, h), (o, -w, h)], [[0, 1, 2, 3]], 'rooms', False, (1, 1, 1), [cell(k, *p) for p in ((0, 0), (1, 0), (1, 1), (0, 1))])

# ---------- gates ----------
def arc(w, zs, rise, y): return zs + rise*np.sqrt(np.maximum(0, 1 - (np.asarray(y)/w)**2)) if rise > .7 else zs + rise*(1 - (np.asarray(y)/w)**2)
def portal(m, w, f, zs, rise, joints, inner, outer, shoulder, crown, key=(.20, .24), deep=.34, out=.15):
    """Rough stones round a gate: w clear half width, f width of the stones, zs spring; inner, outer: where the wedge joints meet the lower and upper line; shoulder: height of the outer corner; crown: top."""
    up = lambda y: shoulder + (crown - .05 - shoulder)*(1 - (abs(y)/(w + f))**2)
    for s in (-1, 1):
        a, b = sorted((s*w, s*(w + f))); c, d = sorted((s*(w + f), s*(w + f + .055))); block(m, c, d, joints[0], shoulder - .03, 0, .05, 'smooth', .01, tone())
        for lo, hi in zip(joints, joints[1:]): block(m, a, b, lo + .008, hi - .008, -deep, out + R.uniform(-.008, .008), 'rough', .042, tone(.80, 1.))
        i = np.linspace(inner[0], w, 4); I = [(y, arc(w, zs, rise, y)) for y in i[:-1]] + [(w, joints[-1] + .008)]; O = [(outer[0], up(outer[0])), (outer[0]*.5 + (w + f)*.5, up(outer[0]*.5 + (w + f)*.5)), (w + f, shoulder), (w + f, joints[-1] + .008)]; stones = [(I, O)]
        for (i0, i1), (o0, o1) in zip(zip(inner[1:], inner), zip(outer[1:], outer)): y = np.linspace(i0 + .008, i1 - .008, 4); q = np.linspace(o0 + .008, o1 - .008, 4); stones.append(([(a, arc(w, zs, rise, a)) for a in y], [(a, up(a)) for a in q]))
        for I, O in stones: I, O = ([(-y, z) for y, z in L[::-1]] for L in (I, O)) if s < 0 else (I, O); I, O = list(I), list(O); wedge(m, I, O, -deep, out + R.uniform(-.006, .006), tint=tone(.80, 1.))
    z = arc(w, zs, rise, 0) - .03; wedge(m, [(-key[0], z), (0, z), (key[0], z)], [(-key[1], crown), (0, crown), (key[1], crown)], -deep, out + .075, tint=tone(.85, .95))
def boards(m, w, zs, rise, g, side):
    """Old double gate: two leaves with raised frames under a fixed head; side 0 green (west), 1 grey blue (east): the half of the gates picture."""
    H = 3.75; o = -.20; z0 = g - .02; uv = lambda y, z: ((side + .02 + .96*(y + w)/(2*w))/2, min(.995, max(.003, (z - z0)/H))); lin = zs - .38
    def plate(y0, y1, a, b, d, c=.012, k=1.):
        v = [(o, y0, a), (o, y1, a), (o, y1, b), (o, y0, b), (o + d, y0 + c, a + c), (o + d, y1 - c, a + c), (o + d, y1 - c, b - c), (o + d, y0 + c, b - c)]; m.add(v, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7]], 'gates', False, [(.62*k,)*3]*4 + [(k,)*3]*4, [uv(y, z) for _, y, z in v])
    n = 13; y = np.linspace(-w, w, n); m.add([(o, a, z0) for a in y] + [(o, a, float(arc(w, zs, rise, a)) + .02) for a in y], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'gates', False, (.72, .72, .72), [uv(a, z0) for a in y] + [uv(a, float(arc(w, zs, rise, a))) for a in y])
    plate(-w, w, lin - .02, lin + .12, .085); [plate(s*.13 - .07, s*.13 + .07, lin + .12, zs + rise - .06, .04) for s in (-1, 1)]
    for s in (-1, 1): a, b = sorted((s*.30, s*(w - .22))); plate(a, b, lin + .20, zs + rise*.30, .035)
    for s in (-1, 1):
        q = lambda a, b, z, zz, d, k=1.: plate(*sorted((s*a, s*b)), z, zz, d, k=k); e = w - .006; q(.006, .19, z0 + .01, lin - .03, .055); q(e - .17, e, z0 + .01, lin - .03, .055); t = lin - .03
        for a, b in ((z0 + .01, z0 + .22), (t - .20, t), (t - 1.02, t - .84), (z0 + 1.02, z0 + 1.10)): q(.18, e - .16, a, b, .05)                       # rails
        q(e/2 - .05, e/2 + .05, t - .86, t - .19, .05); [q(a, b, t - .78, t - .27, .035) for a, b in ((.25, e/2 - .11), (e/2 + .11, e - .23))]; q(.25, e - .23, z0 + .30, t - 1.10, .028); q(.40, e - .38, z0 + .42, t - 1.35, .055, .96)
        for z in (z0 + .07, z0 + .16, t - .06, t - .14):
            for a in np.linspace(.10, e - .08, 9): lathe(s2 := Mesh(), [(.016, 0), (.012, .010), (0, .013)], (0, 0, 0), 'paint', 6, DARKIRON); m.join(Mesh().add([(o + .052 + c, s*a + x, z + yy) for x, yy, c in s2.v], s2.f, 'paint', True, DARKIRON, [(0, 0)]*len(s2.v)))
        tube(m, [(o + .075 + .01*math.cos(c), s*.27 + .055*math.sin(c), z0 + 1.0 - .055*math.cos(c)) for c in np.linspace(.4, math.tau - .4, 11)], .009, 'paint', 5, tint=DARKIRON); bar(m, s*.27 - .03, s*.27 + .03, z0 + 1.03, z0 + 1.10, o, o + .07, DARKIRON)
def spiral(c, r0, r1, a0, a1, o, n=14): return [(o, c[0] + (r0 + (r1 - r0)*t)*math.cos(a0 + (a1 - a0)*t), c[1] + (r0 + (r1 - r0)*t)*math.sin(a0 + (a1 - a0)*t)) for t in np.linspace(0, 1, n)]
def ironwork(m, w, zs, rise, g, lin):
    """Wrought-iron gate: two leaves of bars with rings, bows and spear points in three fields, and a fan of scrolls in the arch."""
    o = -.16; P = lambda pts, r=.009, n=4: tube(m, pts, r, 'paint', n, tint=IRON); z0 = g + .04
    for z, h in ((lin, .045), (lin - .11, .022), (z0, .035)): bar(m, -w, w, z - h, z + h, o - .02, o + .02, IRON)
    for s in (-1, 1):
        for y in (.03, w - .03): bar(m, *sorted((s*y - .028, s*y + .028)), z0, lin, o - .022, o + .022, IRON)
    fields = [z0 + .04, z0 + (lin - z0)*.33, z0 + (lin - z0)*.67, lin - .13]; n = max(8, round((w - .12)/.118)); ys = np.linspace(.09, w - .09, n)
    for a in fields[1:3]: bar(m, -w + .03, w - .03, a - .02, a + .02, o - .016, o + .016, IRON)
    for s in (-1, 1):
        for i, y in enumerate(ys):
            P([(o, s*y, z0), (o, s*y, lin - .11)], .0085)
            for lo, hi in zip(fields, fields[1:]):
                h = hi - lo; d = (ys[1] - ys[0])/2
                if i < n - 1:
                    c = s*(y + d)
                    for z, r in ((lo + .085, d*.92), (hi - .085, d*.92)): P([(o + .008, c + r*math.cos(t), z + r*math.sin(t)) for t in np.linspace(0, math.tau, 9)], .006, 3)
                    for q in (-1, 1): P([(o + .006, c + q*(d*.82 - d*.80*math.sin(math.pi*t)**2), lo + h*(.30 + .40*t)) for t in np.linspace(0, 1, 7)], .0055, 3)      # bows
                bar(m, s*y - .017, s*y + .017, lo + h*.5 - .02, lo + h*.5 + .02, o - .014, o + .014, IRON)
    top = lambda y: float(arc(w, zs, rise, y)) - .02; H = top(0) - lin; edge = [(o, y, top(y)) for y in np.linspace(-w + .02, w - .02, 17)]; P(edge, .02, 4)
    for a in np.linspace(-1.42, 1.42, 15):                                                 # rays that bend outwards and curl at the end
        reach = min(H*.97/max(math.cos(a), .05), (w - .06)/max(abs(math.sin(a)), .05))*(.93 if round((a + 1.42)/.2029) % 2 else .74); p = [(o, reach*t*math.sin(a*(.55 + .45*t)), lin + .05 + reach*t*math.cos(a*(.55 + .45*t))*.95) for t in np.linspace(.12, 1, 8)]; P(p, .0075, 4); _, y, z = p[-1]; d = 1 if a > 0 else -1; r = .055; P(spiral((y + d*r, z), r, .012, math.pi if d > 0 else 0, (math.pi if d > 0 else 0) - d*5.2, o), .0065, 3)
        if abs(a) < 1.35: _, y, z = p[4]; [P(spiral((y + q*.05, z), .05, .012, math.pi if q > 0 else 0, (math.pi if q > 0 else 0) + q*4.6, o + .006, 9), .0055, 3) for q in (-1, 1)]
    for q in (-1, 1): P(spiral((q*.10, lin + .16), .10, .02, math.pi/2, math.pi/2 + q*7, o + .01, 16), .010, 4)

# ---------- roofs ----------
CROSS = [(0, 0), (.22, .012), (.32, .045), (.5, RISE), (.68, .045), (.78, .012), (1, 0)]
def drift(u, v): return .5*math.sin(u*.9 + 1.7*math.sin(v*.6)) + .5*math.sin(v*1.3 + u*.37 + 2)
def slope(m, p, along, up, n, reach, eave=True, rows=2, lift=0., wide=0):
    """Roof slope of n columns of Roman tiles. p: left end of the eave seen from outside, along, up: unit vectors (up the slope), reach(i): length of column i from the eave; wide: width of all columns together, if they must fill it exactly. The first rows are real tiles, the rest a folded sheet with the picture of the rows."""
    PITCH = wide/n if wide else .22; p, along, up = (np.array(q, float) for q in (p, along, up)); nn = np.cross(along, up); pt = lambda y, t, h: tuple(p + along*y + up*t + nn*(h + lift)); c0 = R.randrange(16)
    for i in range(n):
        L = reach(i); y = i*PITCH; col = (c0 + i) % 16; U = lambda f: (col + f)/16; V = lambda t: t/(12*ROW); real = min(rows, max(1, int(L/ROW) - 1)) if eave else 0; k = .90 + .10*drift(p[0] + along[0]*y, p[1] + along[1]*y)
        for r in range(real):
            t0, t1 = r*ROW - (.03 if r else 0) + R.gauss(0, .007), (r + 1)*ROW + .05; q = k*R.uniform(.86, 1.06); T = grey(min(1, q)); yc = y + PITCH/2 + R.gauss(0, .005); w = (0, .8, math.pi/2, math.pi - .8, math.pi)
            for k0, (tt, rr, h) in enumerate(((t0, .073, .028), (t1, .060, .012))):
                ring = [(yc - rr*math.cos(a), tt, h + rr*math.sin(a)*1.05) for a in w]; hold = ring if not k0 else hold + ring
            m.add([pt(*a) for a in hold], [[j, j + 1, j + 6, j + 5] for j in range(4)], 'clay', True, T, [(U(.5 + (a[0] - yc)/PITCH), V(max(a[1], .02))) for a in hold])
            lip = [(yc - .058*math.cos(a), t0, .028 + .058*math.sin(a)*1.05) for a in w]; m.add([pt(*a) for a in hold[:5]] + [pt(*a) for a in lip], [[j + 5, j + 6, j + 1, j] for j in range(4)], 'clay', False, times(T, .95), [(U(.5), V(.1))]*10)
            m.add([pt(a[0], t0 + .03, a[2]) for a in lip], [[4, 3, 2, 1, 0]], 'clay' if r else 'stone', False, grey(.30 if r else R.uniform(.35, .6)), [(U(.5), V(.1))]*5 if r else [(.1, .5)]*5)          # mortar or shade in the mouth of the tile
            a0 = t0 - (.045 if r == 0 else 0); g = [(-.30, .034), (-.16, -.006), (0, -.020), (.16, -.006), (.30, .034)]; v = [pt(y + f*PITCH, a, h) for a in (a0, t1) for f, h in g]; m.add(v, [[j, j + 1, j + 6, j + 5] for j in range(4)], 'clay', True, times(T, .62), [((col + f + 16)/16, V(max(a, .02))) for a in (a0, t1) for f, h in g])
            if r == 0: s = [pt(y + f*PITCH, a, h - .014) for a in (a0, .5) for f, h in g]; m.add(s + v[:5], [[j + 5, j + 6, j + 1, j] for j in range(4)] + [[j, j + 1, 11 + j, 10 + j] for j in range(4)], 'clay', False, times(T, .8), [((col + f + 16)/16, .05) for f, h in g]*3); m.add([pt(y + f*PITCH, a, .008) for a, f in ((a0 + .03, .27), (a0 + .03, .73), (.5, .73), (.5, .27))], [[3, 2, 1, 0]], 'clay', False, times(T, .5), [((col + .5)/16, .05)]*4)      # underside, edge, mortar under the cover tiles
        a = real*ROW
        if L - a < .02: continue
        c = 3 if L - a > 4 else 2 if L - a > 1.5 else 1; ts = np.linspace(a, L, c + 1); v, uv, tt = [], [], []
        for t in ts:
            q = min(1, .95*k + .06*drift(p[0] + along[0]*y + t*2, t + i*.3)); v += [pt(y + f*PITCH, t, h) for f, h in CROSS]; uv += [(U(f), V(t)) for f, h in CROSS]; tt += [grey(q)]*7
        m.add(v, [[7*j + e, 7*j + e + 1, 7*j + e + 8, 7*j + e + 7] for j in range(c) for e in range(6)], 'clay', True, tt, uv)
def ridge(m, a, b, r=.115, up=(0, 0, 1)):
    """Line of big half round tiles from a to b, set in mortar."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, round(L/.40)); t = (b - a)/L; s = np.cross(t, up); s /= np.linalg.norm(s); h = np.cross(s, t); w = np.linspace(-.25, math.pi + .25, 7); c = R.randrange(16)
    for i in range(n):
        p, q = a + t*(i*L/n - .02), a + t*((i + 1)*L/n + .02); k = grey(R.uniform(.72, 1.)); v = [tuple(e + s*rr*math.cos(x)*1.05 + h*(rr*math.sin(x) + .03)) for e, rr in ((p, r), (q, r*.86)) for x in w]; col = (c + i) % 16
        m.add(v, [[j + 7, j + 8, j + 1, j] for j in range(6)], 'clay', True, k, [((col + .3 + .4*j/6)/16, (i % 12 + e)/12) for e in (.05, .95) for j in range(7)]); m.add(v[:7], [list(range(7))], 'clay', False, grey(.35), [((col + .5)/16, .1)]*7)
def hipped(m, u0, u1, v0, v1, ze, zr, a, sides='SEWN', cut=None):
    """Hipped roof like build.hip, ridge along u, with tiles on the slopes named in sides; the others stay flat sheets. cut: (u, half width, rise, own slope) of the raised eave in the south slope."""
    c = (v0 + v1)/2; A, B = (u0 + a, c, zr), (u1 - a, c, zr); half = (v1 - v0)/2; dz = zr - ze; S = math.hypot(half, dz); E = math.hypot(a, dz)
    for d, n, p, al, up, W, reach in (('S', round((u1 - u0)/PITCH), (u0, v0, ze), (1, 0, 0), (0, half/S, dz/S), u1 - u0, lambda x, W: S*min(1, x/a, (W - x)/a)), ('N', round((u1 - u0)/PITCH), (u1, v1, ze), (-1, 0, 0), (0, -half/S, dz/S), u1 - u0, lambda x, W: S*min(1, x/a, (W - x)/a)),
                                      ('W', round((v1 - v0)/PITCH), (u0, v1, ze), (0, -1, 0), (a/E, 0, dz/E), v1 - v0, lambda x, W: E*min(x, W - x)/half), ('E', round((v1 - v0)/PITCH), (u1, v0, ze), (0, 1, 0), (-a/E, 0, dz/E), v1 - v0, lambda x, W: E*min(x, W - x)/half)):
        if d in sides:
            if d == 'S' and cut:                                                     # in front of the raised eave the gablet has its own tiles
                g, k, h, flat = cut; q = dz/half - flat
                for x0, x1 in ((u0, g - k), (g + k, u1)): slope(m, (x0, v0, ze), al, up, round((x1 - x0)/PITCH), lambda i, x0=x0: max(0, reach(x0 - u0 + (i + .5)*PITCH, W)), wide=x1 - x0)
                for i in range(round(2*k/PITCH)): x = g - k + (i + .5)*PITCH; t = S/half*h*max(0, 1 - abs(x - g)/k)/q; slope(m, tuple(np.array((x - PITCH/2, v0, ze)) + np.array(up)*t), al, up, 1, lambda _, t=t: S - t, eave=False)
            else: slope(m, p, al, up, n, lambda i: max(0, reach((i + .5)*W/n, W)), wide=W)
        else: q = dict(S=[(u0, v0, ze), (u1, v0, ze), B, A], N=[(u1, v1, ze), (u0, v1, ze), A, B], W=[(u0, v1, ze), (u0, v0, ze), A], E=[(u1, v0, ze), (u1, v1, ze), B])[d]; m.add(q, [list(range(len(q)))], 'clay', False, (.8, .8, .8), [((np.dot(np.subtract(x, q[0]), al))/(16*PITCH), math.dist((x[2], np.dot(x, (up[0], up[1], 0))), (q[0][2], np.dot(q[0], (up[0], up[1], 0))))/(12*ROW)) for x in q])
    ridge(m, A, B); [ridge(m, p, q) for p, q in (((u0, v0, ze + .05), A), ((u0, v1, ze + .05), A), ((u1, v0, ze + .05), B), ((u1, v1, ze + .05), B))]
def gablet(m, g, k, v0, ze, rise, flat, pitch, eave=True):
    """Tiles over a raised eave: they follow it up and down, run back at the low slope `flat` and end in the big slope (pitch)."""
    e = math.hypot(k, rise); n = round(e/PITCH); q = math.hypot(1, flat)
    for s, p in ((1, (g - k, v0, ze)), (-1, (g, v0, ze + rise))): slope(m, p, (k/e, 0, s*rise/e), (0, 1/q, flat/q), n, lambda i, s=s: rise*((i + .5)/n if s > 0 else 1 - (i + .5)/n)/(pitch - flat)*q, eave=eave, wide=e)
    d = rise/(pitch - flat); ridge(m, (g, v0 + .02, ze + rise + .05), (g, v0 + d, ze + rise + flat*d + .05))

# ---------- the repeated shapes ----------
def shape(name, fn): m = Mesh(); fn(m); SHAPES[name] = m; return m
def place(name, y, z): PLACES.append([name, y, z])
def passage(m, w, top, g): h = top - g + .1; s = Mesh(); behind(s, w + .05, h, 14, 3.2, -.34); m.join(s, (0, 0, g - .05))
ROOMS = dict(end=(0, 1, 2, 3, 6, 6, 7, 8, 9, 10, 11), mid=(0, 2, 12, 12, 13, 4), wing=(0, 1, 2, 3, 4, 5, 6, 7, 10))
def hole(y, w, z0, z1, f, kind='rect', fill='glass', depth=.2):
    """The hole in the wall for an opening (outer size of its stone frame given): a little wider than the clear part, the stones cover its edge."""
    if fill in SPECIAL: w, a, b, _ = SPECIAL[fill]; return y - w, y + w, a, b
    if fill in ('gate', 'door', 'leaf'): c, t = {1.735: (1.285, -2.9), 2.1: (1.45, -2.66), 1.522: (1.17, -2.72)}.get(round(w, 3), (w - f, z1 - f)); return y - c - .05, y + c + .05, z0, t
    if round(w, 2) == .94: return y - .68, y + .68, z0, 1.49                             # French window
    return y - w + f - .04, y + w - f + .04, z0 + f - .04, z1 - f + .04
def opening(m, y, w, z0, z1, f, wallmat, kind='rect', fill='glass', depth=.2):
    if fill in SPECIAL: place(fill, y, 0); SPECIAL[fill][3] and SPECIAL[fill][3](m, y, wallmat); return
    if fill in ('gate', 'door', 'leaf'):
        n = {1.522: 'gate_wing', 2.1: 'gate_mid', 1.735: 'gate_street' if fill == 'gate' else None}.get(round(w, 3)); n and place(n, y, 0); return
    if kind != 'rect' or round(w, 2) == .94: return                                      # the French and the arched window are made where they stand
    t = 'mid' if w > .95 else 'wing' if round(w, 3) == .868 else 'end'; place(f'frame_{t}_' + ('c' if wallmat == 'street' else R.choice('ab')), y, z0 + f); place('sash_' + t, y, z0 + f); place(f'room_{t}_{R.choice(ROOMS[t])}', y, z0 + f)
    if fill == 'bars': place('grille_' + t, y, z0 + f)
def stones(m, a0, a1, lo, hi, out, mat, rough, y0, y1):
    """Stone strip on a wall from y0 to y1: corner stones, belt or plinth."""
    lo = max(lo, -7.4)
    if mat == 'none': return                                                             # only the dirt round it; street.py draws the stone
    if hi - lo > a1 - a0: quoins(m, a0, a1, lo, hi, side=-1 if a0 - y0 < .01 else 1 if y1 - a1 < .01 else 0)
    elif lo > -3: abs(lo + 2) < .01 and run(m, a0, a1, BELT, *(('dirty', 1.5, grey(.66)) if mat == 'street' else ()))
    else: slabs(m, a0, a1, lo, hi, out)

# ---------- what stands only once or twice ----------
MOULD = [(0, 2.10), (.03, 2.11), (.05, 2.135), (.065, 2.17), (.05, 2.21), (.03, 2.225), (0, 2.24)]
CORNICE = [(0, 2.585), (.02, 2.60), (.10, 2.635), (.22, 2.69), (.34, 2.72), (.42, 2.73), (.43, 2.735), (.43, 2.79), (.455, 2.80), (.47, 2.87), (.50, 2.95), (.52, 3.02), (.52, 3.06), (0, 3.12)]
ARCHITRAVE = [(0, 1.92), (.05, 1.93), (.06, 1.99), (.10, 2.01), (.125, 2.06), (.125, 2.09), (0, 2.12)]
CROWN = [(0, 2.40), (.05, 2.41), (.07, 2.45), (.15, 2.49), (.22, 2.54), (.24, 2.545), (.24, 2.58), (.42, 2.60), (.43, 2.72), (.47, 2.76), (.52, 2.83), (.53, 2.87), (.50, 2.91), (0, 2.98)]
EAVE = [(0, -2.36), (.04, -2.35), (.05, -2.31), (.10, -2.28), (.17, -2.23), (.21, -2.17), (.22, -2.12), (.27, -2.11), (.27, -2.04), (.30, -1.93), (0, -1.85)]
def south(m, fn, u, v):
    """Draw fn(mesh) in the facade frame and set it on a wall that looks south."""
    s = Mesh(); fn(s); s.v = [(u + y, v - o, z) for o, y, z in s.v]; m.join(s)
def turned(m, c, prof, kind='smooth', n=4, tint=None):
    """Turned stone (n sides; 4 = square with flat faces to the front), prof [(half width, z)...]."""
    q = math.pi/n; r = 1/math.cos(q) if n == 4 else 1; t = tint or tone(.75, .95); v = [(c[0] + r*a*math.cos(q + i*2*q), c[1] + r*a*math.sin(q + i*2*q), c[2] + z) for a, z in prof for i in range(n)]
    stone(m, v, [[k*n + i, k*n + (i + 1) % n, (k + 1)*n + (i + 1) % n, (k + 1)*n + i] for k in range(len(prof) - 1) for i in range(n)] + [[(len(prof) - 1)*n + i for i in range(n)]], kind, t, n > 6)
def balcony(m, U, v):
    p = [(U - 1.36, v, 0, -1, 0), (U - 1.36, v - .58, 0, -1, -1), (U + 1.36, v - .58, 0, 1, -1), (U + 1.36, v, 0, 1, 0)]; sweep(m, p, [(-.02, -2.17), (0, -2.12), (.05, -2.09), (.08, -2.03), (.14, -2.0), (.15, -1.97), (.15, -1.83), (.135, -1.81), (0, -1.80)])
    for z, k, d in ((-1.80, 1., 1), (-2.17, .45, -1)): stone(m, [(U - 1.36, v - .58, z), (U + 1.36, v - .58, z), (U + 1.36, v, z), (U - 1.36, v, z)], [[0, 1, 2, 3][::d]], 'smooth' if d > 0 else 'dirty', grey(k))
    a, b, w = U - 1.42, U + 1.42, v - .64; t = lambda p, q, r: tube(m, [p, q], r, 'paint', 6, tint=DARKIRON)
    for z, r in ((-1., .018), (-1.12, .010), (-1.77, .012)): t((a, w, z), (b, w, z), r); t((a, v, z), (a, w, z), r); t((b, w, z), (b, v, z), r)
    P = [(c, w) for c in np.linspace(a, b, 13)] + [(x, w + d) for x in (a, b) for d in (.21, .42)]
    for i, (x, y) in enumerate(P): full = i in (0, 12) or i % 3 == 0; lathe(m, [(.010, 0), (.010, .10), (.018, .14), (.011, .19), (.010, .26), (.021, .33), (.010, .40), (.010, .46), (.017, .52), (.009, .57), (.009, .80 if full else .68)], (x, y, -1.80), 'paint', 6, DARKIRON)
def end_extras(m, U, s, K, vp, H, LIP, ZE, ZR, VAL, VB, around, G):
    """What an end pavilion has besides its walls: gate, French window with balcony, mouldings, cornice, roofs."""
    def gate(q): portal(q, 1.285, .435, -3.28, .37, (G - .25, -5.88, -5.36, -4.85, -4.36, -3.83, -3.28), (1.13, .68, .24), (1.30, .80, .27), -2.90, -2.39); boards(q, 1.30, -3.28, .37, G + .13, 0 if s < 0 else 1)
    south(m, gate, U, vp)
    def french(q): frame(q, .64, 3.25, .24, ears=.56, sill=False); sash(q, .64, 3.25, (2, 1), (1, 5), .82, low=.50); behind(q, .64, 3.25, 1 if s < 0 else 7)
    n = Mesh(); south(n, french, U, vp); m.join(n, (0, 0, -1.80)); balcony(m, U, vp); a, b, k, r = U - H, U + H, K['k'], K['zg'] - K['zq']
    pts = around(a, b, vp, VB, [(U - k, vp, 0, 0, -1), (U, vp, r, 0, -1), (U + k, vp, 0, 0, -1)]); pts = pts + pts[:1]; [sweep(m, pts, p, 'white', (.98,)*3, length=0) for p in (MOULD, CORNICE)]
    v0 = vp - LIP; pitch = (ZR - ZE)/((VAL[0] - v0)/2); gablet(m, U, k, v0, ZE, r, .2, pitch); out = 'W' if s < 0 else 'E'
    for p, q in zip((v0, *VAL), (*VAL, VB + LIP)): hipped(m, a - LIP, b + LIP, p, q, ZE, ZR, 6.6, 'SEW' if p == v0 else 'EW', cut=(U, k, r, .2) if p == v0 else None)
    for d, at, us in (('S', vp, ((a, a + 1.), (b - 1., b))), (out, U + s*H, ((vp, vp + 1.), (VB - 1., VB)))):                              # the corner stones go on up to the cornice
        for p, q in us: x = Mesh(); block(x, *(sorted((-p, -q)) if d == 'W' else (p, q)), 2.24, 2.61, 0, .055, 'smooth', .01, tone(.8, .95)); x.v = [(y, at - o, z) if d == 'S' else (at + o, y, z) if d == 'E' else (at - o, -y, z) for o, y, z in x.v]; m.join(x)
    d = Mesh(); v = [vp + K['s1'] + i*(VB - vp - 2*K['s1'])/8 for i in range(9)]; f = K['fw']
    for y in v:
        for z0, z1 in ((K['l0'], K['l1']), (K['T0'], K['T1']))[y == v[4]:]:
            for z, o in ((z1 - .045, .048), (z0 + .012, .056)): bar(d, y - f + R.uniform(0, .2), y + f - R.uniform(0, .2), z, z + R.uniform(.015, .035), 0, o, times((.05, .048, .04), R.uniform(.7, 1.6)))
            for side in (-1, 1): q = R.uniform(z0, z1 - .7); bar(d, *sorted((y + side*(f - .05), y + side*(f - .05 - R.uniform(.015, .04)))), q, q + R.uniform(.2, .7), 0, .042, (.09, .085, .07))
    if s > 0: d.v = [(U + s*H + o, y, z) for o, y, z in d.v]
    else: d.v = [(U + s*H - o, y, z) for o, y, z in d.v]; d.f = [q[::-1] for q in d.f]
    m.join(d); edge_ = [(U + s*H, vp, 0, s, 0), (U + s*H, VB, 0, s, 0)][::s]; [ledge(m, edge_, BELT, z, .03) for z in (-1.85, -1.95)]
    [spout(m, c, vp, d, -1, 2.38) for c, d in ((a, -1), (b, 1))]; s < 0 and south(m, lambda q: noparking(q, .17, -4.78, -.12), U, vp)
def anchor(m, o, z, h):
    """Black iron anchor with its rope, h high."""
    P = lambda p, r=.03: tube(m, [(o + .03, y*h, z + q*h) for y, q in p], r, 'paint', 6, True, DARKIRON); P([(0, .08), (0, .86)], .036); P([(-.20, .74), (.20, .74)]); P([(.07*math.sin(t), .93 + .07*math.cos(t)) for t in np.linspace(0, math.tau, 11)], .022); P([(.40*math.sin(t), .42 - .40*math.cos(t)) for t in np.linspace(-1.25, 1.25, 11)], .036)
    for s in (-1, 1): m.add([(o + .06, s*y*h, z + q*h) for y, q in ((.30, .33), (.47, .28), (.42, .47))], [[0, 1, 2][::s]], 'paint', False, DARKIRON, [(0, 0)]*3)
    P([(.13*math.sin(5.2*t), .86 - .66*t) for t in np.linspace(0, 1, 15)], .016)
def arch_window(q):
    w, h, rise = .80, 2.40, .33; ys = np.linspace(-w, w, 9)
    for s in (-1, 1): a, b = sorted((s*w, s*(w + .24))); block(q, a, b, 0, h - .55, -.26, .04, 'smooth', .01, tone(.82, 1.)); a, b = sorted((s*w, s*(w + .32))); block(q, a, b, h - .55, h - rise, -.26, .045, 'smooth', .01, tone(.85, 1.))
    wedge(q, [(-w - .24, h - rise)] + [(y, h - rise*(y/w)**2) for y in ys] + [(w + .24, h - rise)], [(-w - .24, h + .26)] + [(y, h + .26) for y in ys] + [(w + .24, h + .26)], -.26, .045, 'smooth', .01, tone(.85, 1.)); sash(q, w, h, (6, 2), (2, 2), .74, arch=rise); behind(q, w, h, 2)
def apron(q):
    """Stone panel with curved sides under the arched window."""
    z = np.linspace(-1.80, -1.08, 9); half = lambda t: 1.52 if t < -1.68 else 1.14 + .38*((-1.08 - t)/.60)**2.2; n = 9
    for k, o0, o1, lo in ((1., 0, .06, 0), (.80, .06, .075, 1)): v = [(o, y*half(t)*k, t) for o in (o0, o1) for y in (-1, 1) for t in (z if not lo else np.clip(z, -1.70, -1.16))]; stone(q, v, [f for i in range(n - 1) for f in ([2*n + i, 3*n + i, 3*n + i + 1, 2*n + i + 1], [n + i, n + i + 1, 3*n + i + 1, 3*n + i], [i + 1, i, 2*n + i, 2*n + i + 1])] + ([[2*n - 1, n - 1, 3*n - 1, 4*n - 1]]), 'smooth', grey(.95 if lo else .88))
    run(q, -1.22, 1.22, [(0, -1.09), (.05, -1.08), (.07, -1.04), (.12, -1.02), (.125, -.985), (.10, -.975), (0, -.96)], length=0)
def ledge(m, pts, prof, z, h=.07):
    """Thin broken line of black dirt on the edge of a moulding, pts as for sweep."""
    for p, q in zip(pts, pts[1:]):
        p, q = np.array(p, float), np.array(q, float); n = max(1, round(math.dist(p[:3], q[:3])/.7))
        for i in range(n): t = z + h*R.uniform(.5, 1.2); sweep(m, [p + (q - p)*i/n, p + (q - p)*(i + 1)/n], [(float(np.interp(q_, [b for _, b in prof], [a for a, _ in prof])) + .006, q_) for q_ in (z, t)], 'smooth', grey(R.uniform(.08, .3)))      # just proud of the moulding
def mid_front(m, K, vc, C, LIP, G):
    """River side of the middle pavilion: arched window on its stone panel, pediment, anchor, vane, flagpole."""
    n = Mesh(); south(n, arch_window, 0, vc); m.join(n, (0, 0, -1.0))
    south(m, apron, 0, vc); w, k, r = 4.97, 5.45, 3.02
    f = vc - .14; run_ = [(-w, vc, 0, -1, 0), (-w, f, 0, -1, -1), (w, f, 0, 1, -1), (w, vc, 0, 1, 0)]
    sweep(m, run_, ARCHITRAVE, 'dirty', length=1.6); sweep(m, run_, CROWN, 'dirty', grey(.7), 1.3); [ledge(m, run_, p, z) for p, z in ((CROWN, 2.725), (CROWN, 2.85), (ARCHITRAVE, 2.04))]; south(m, lambda q: [block(q, a, b, 2.10, 2.42, 0, .14, 'smooth', .006, tone(.75, .95)) for a, b in zip(np.linspace(-w, w, 8), np.linspace(-w, w, 8)[1:])], 0, vc)
    for s in (-1, 1): q = [(s*k, f, 0, 0, -1), (0, f, r, 0, -1)][::-s]; sweep(m, q, [(-.04, 2.44)] + [(a + .02, z + .04) for a, z in CROWN[2:]], 'dirty', grey(.7), 1.5); [ledge(m, q, [(a + .02, b + .04) for a, b in CROWN[2:]], z) for z in (2.765, 2.89)]
    n = 12; x = np.linspace(-k + .4, k - .4, n + 1); t = lambda u: 2.60 + r*(1 - abs(u)/k)
    for a, b in zip(x, x[1:]): stone(m, [(a, f + .02, 2.85), (b, f + .02, 2.85), (b, f + .02, t(b) + .1), (a, f + .02, t(a) + .1)], [[0, 1, 2, 3]], *(('dirty', grey(.62)) if R.random() < .4 else ('smooth', tone(.8, .92))))
    south(m, lambda q: (block(q, -.36, .36, 3.12, 4.42, -.02, .035, 'white', .008, (1, 1, 1)), anchor(q, .03, 3.36, .86), block(q, -2.05, 2.05, 3.13, 3.165, -.02, .05, 'dirty', .006, grey(.6))), 0, f)
    v0 = f - .5; m.add([(-k, v0, 2.93), (0, v0, 2.95 + r), (0, vc + 9, 2.95 + r), (-k, vc + 9, 2.93), (k, v0, 2.93), (k, vc + 9, 2.93)], [[0, 1, 2, 3], [1, 4, 5, 2]], 'clay', False, (.7, .7, .7), [(0, 0), (1.6, 0), (1.6, 2), (0, 2), (1.6, 0), (1.6, 2)])
    y = vc - .15; turned(m, (0, y, 5.72), [(.46, 0), (.44, .16), (.36, .20), (.24, .38), (.17, .62), (.16, .74), (.22, .78), (.22, .86), (.10, .95)], 'white', 4, (.95,)*3); I = lambda p, q=.012: tube(m, [(a, y, z) for a, z in p], q, 'paint', 6, tint=DARKIRON); I([(0, 6.6), (0, 9.)], .016); curl = lambda x, z, r, a, b: [(x + r*(1 - .75*t)*math.cos(a + (b - a)*t), z + r*(1 - .75*t)*math.sin(a + (b - a)*t)) for t in np.linspace(0, 1, 12)]
    for s in (-1, 1): I(curl(s*.14, 6.86, .13, math.pi/2 - s*math.pi/2, math.pi/2 - s*math.pi/2 + s*5.2)); I([(s*.27*math.sin(math.pi*t), 6.86 + .62*t) for t in np.linspace(.0, 1, 9)], .012); I(curl(s*.09, 7.95, .08, math.pi/2 - s*math.pi/2, math.pi/2 - s*math.pi/2 + s*5.2), .011); I([(s*.14*math.sin(math.pi*t), 7.6 + .7*t) for t in np.linspace(0, 1, 7)], .010)
    fl = [(-.02, 8.52), (.10, 8.42), (.26, 8.50), (.36, 8.66), (.30, 8.72), (.36, 8.90), (.18, 8.80), (.06, 8.96), (-.10, 8.84), (-.16, 8.66)]; [m.add([(a, y - .012*q, z) for a, z in fl], [list(range(len(fl)))[::q]], 'paint', False, DARKIRON, [(0, 0)]*len(fl)) for q in (1, -1)]; lathe(m, [(0, 0), (.04, .03), (.05, .06), (.03, .10), (0, .12)], (0, y, 7.3), 'paint', 8, DARKIRON)
    tube(m, [(0, vc - .12, -1.92), (.10, vc - 1.5, 6.4)], [.065, .045], 'paint', 10, True, (.62, .63, .62)); lathe(m, [(0, 0), (.09, 0), (.09, .06), (0, .08)], (.10, vc - 1.5, 6.4), 'paint', 10, (.62, .63, .62))
def spout(m, u, v, du, dv, z=2.50):
    """Water spout shaped like a gun barrel, on the corner under the cornice."""
    d = np.array([du, dv, .10])/math.sqrt(2.01); r = [.10, .115, .10, .095, .085, .078, .10, .105, .06]; t = [-.1, .12, .15, .30, .50, .62, .64, .70, .70]; s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s); h = np.cross(s, d); n = 10
    v_ = [tuple(np.array((u, v, z)) + d*a + (s*math.cos(w) + h*math.sin(w))*q) for a, q in zip(t, r) for w in np.arange(n)*math.tau/n]; stone(m, v_, [[(k + 1)*n + i, (k + 1)*n + (i + 1) % n, k*n + (i + 1) % n, k*n + i] for k in range(len(r) - 1) for i in range(n)], 'dirty', grey(.95), True); m.add(v_[-n:], [list(range(n))[::-1]], 'stone', False, grey(.15), [(.1, .1)]*n)
def noparking(m, y, z, o=0., r=.19):
    """Round sign: white rim, blue field, white slash (no letters)."""
    for k, c, d in ((1., (.75, .76, .76), 0), (.80, (.01, .30, .62), .004)): m.add([(o + d, y + r*k*math.cos(a), z + r*k*math.sin(a)) for a in np.arange(24)*math.tau/24], [list(range(24))], 'paint', False, c, [(0, 0)]*24)
    e = .055*r; m.add([(o + .007, y + a*r*.55 - b*e*1.4, z + a*r*.55 + b*e*1.4) for a, b in ((-1, 1), (-1, -1), (1, -1), (1, 1))], [[0, 1, 2, 3]], 'paint', False, (.75, .76, .76), [(0, 0)]*4)
def yard_gate(q):
    """Shaped stone shoulders round the gate and an iron lamp on each side of it (photo 35)."""
    for s in (-1, 1):
        pts = [(1.60, -3.95), (2.06, -3.95), (2.10, -3.70), (2.00, -3.45), (2.06, -3.05), (2.22, -2.90), (2.22, -2.40), (1.95, -2.30), (1.62, -2.02), (1.20, -2.02), (1.55, -2.55), (1.72, -3.20)]; P = [(s*a, b) for a, b in pts][::s]; n = len(P)
        stone(q, [(o, a, b) for o in (0, .12) for a, b in P], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n, 2*n))], 'smooth', grey(.95))
        y = s*2.75; t = lambda p, r=.022: tube(q, p, r, 'paint', 5, tint=DARKIRON); t([(.02, y, -3.75), (.22, y, -3.62), (.40, y, -3.45)]); t([(.02, y, -3.30), (.20, y, -3.32), (.36, y, -3.45)], .014)
        lathe(q, [(.03, 0), (.10, .06), (.11, .08)], (.40, y, -3.45), 'paint', 6, DARKIRON); lathe(q, [(.105, .08), (.19, .52)], (.40, y, -3.45), 'paint', 4, (.10, .12, .12)); lathe(q, [(.24, .52), (.21, .56), (.09, .68), (.03, .72), (.04, .78), (0, .80)], (.40, y, -3.45), 'paint', 6, DARKIRON)
        for a in range(4): c, d = math.cos(a*math.pi/2), math.sin(a*math.pi/2); t([(.40 + .105*c, y + .105*d, -3.37), (.40 + .19*c, y + .19*d, -2.93)], .012)
def mid_extras(m, K, vc, vbc, C, LIP, ZEC, ZR, VAL, around, G):
    pts = around(-C, C, vc, vbc); pts = pts + pts[:1]; sweep(m, pts, ARCHITRAVE, length=1.6); sweep(m, pts, CROWN, length=1.5); a, b, v0 = -C - LIP, C + LIP, vc - LIP
    for d, at in ((1, vc), (-1, vbc)): s = Mesh(); [block(s, p, q, 2.10, 2.42, 0, .02, 'smooth', .006, tone(.78, .95)) for p, q in zip(np.linspace(-C, C, 13), np.linspace(-C, C, 13)[1:])]; s.v = [(d*y, at - d*o, z) for o, y, z in s.v]; m.join(s)
    for p, q in zip((v0, *VAL), (*VAL, vbc + LIP)): hipped(m, a, b, p, q, ZEC, ZR, 6.6, 'SEW' if p == v0 else 'EWN' if q > VAL[1] else 'EW', cut=(0, 5.32, 3.02, 0) if p == v0 else None)
    for s in (-1, 1): c = (s*(C - .62), vc + .30); turned(m, (*c, 2.80), [(.44, 0), (.44, .62), (.40, .66), (.30, .68), (.30, .78), (.22, .82)], 'smooth'); turned(m, (*c, 3.62), [(.22, 0), (.22, .08), (.10, .13), (.10, .22), (.16, .30), (.30, .62), (.40, .86), (.40, .94), (.30, .99), (.15, 1.06), (.14, 1.18), (.24, 1.22), (.24, 1.29), (.13, 1.36), (.06, 1.42), (.10, 1.50), (.07, 1.57), (.01, 1.62)], 'smooth', 4, grey(.86))
    south(m, lambda q: [run(q, s*x - .53, s*x + .53, [(o + (.10 if o else 0), z) for o, z in BELT], length=0) for s in (-1, 1) for x in (4.36, C - .50)], 0, vc); south(m, lambda q: noparking(q, .72, -4.45, -.12), 0, vc)
    n = Mesh(); arch_window(n); n.v = [(-y, vbc + o, z - 1.0) for o, y, z in n.v]; m.join(n)                  # towards the yard
    n = Mesh(); apron(n); yard_gate(n); n.v = [(-y, vbc + o, z) for o, y, z in n.v]; m.join(n)
    [spout(m, s*C, v, s, d) for s in (-1, 1) for v, d in ((vc, -1), (vbc, 1))]; mid_front(m, K, vc, C, LIP, G)
def wing_roof(m, a, b, v0, v1, ze, zr, rw, ends):
    """River slope of a wing with eave and ridge, from a to b; ends: 0 plain cut, -1 the hip lies at a, 1 at b. The yard side stays the light version's."""
    c = (v0 + v1)/2; half = c - v0; dz = zr - ze; S = math.hypot(half, dz); n = round((b - a)/PITCH); lim = lambda x: min(1, x/rw if ends < 0 else 9, (b - a - x)/rw if ends > 0 else 9); slope(m, (a, v0, ze), (1, 0, 0), (0, half/S, dz/S), n, lambda i: S*lim((i + .5)*(b - a)/n), wide=b - a); p, q = a + (rw if ends < 0 else 0), b - (rw if ends > 0 else 0); ridge(m, (p, c, zr), (q, c, zr))
    if ends: e, r = (a, p) if ends < 0 else (b, q); ridge(m, (e, v0, ze + .05), (r, c, zr))
def solid(m, w, zs, rise, g):
    """Sheet and close rails behind the iron: the river gates are almost opaque."""
    y = np.linspace(-w, w, 17); n = len(y); m.add([(-.20, a, g - .02) for a in y] + [(-.20, a, float(arc(w, zs, rise, a))) for a in y], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'paint', False, (.004, .012, .009), [(0, 0)]*2*n)
    for z in np.arange(g + .25, zs - .2, .21): bar(m, -w + .03, w - .03, z, z + .035, -.19, -.168, times(IRON, .9))
    for a in np.linspace(-w + .06, w - .06, round(w/.06)): bar(m, a - .007, a + .007, g, float(arc(w, zs, rise, a)) - .03, -.20, -.186, times(IRON, .8))
def library(K, G):
    """All shapes that are used more than once. K: measures (cameras.json), G: ground."""
    WE, HE = K['fw'] - .2, 2.28; WM, HM = K['cw'] - .22, 2.27; WW, HW = K['ww'] - .22, K['w1'] - K['w0'] - .44
    for v in 'ab': shape('frame_end_' + v, lambda m: frame(m, WE, HE, .2)); shape('frame_mid_' + v, lambda m: frame(m, WM, HM, .22)); shape('frame_wing_' + v, lambda m: frame(m, WW, HW, .22))
    for n_, w_, h_, f_ in (('end', WE, HE, .2), ('mid', WM, HM, .22), ('wing', WW, HW, .22)): s_ = shape(f'frame_{n_}_c', lambda m: frame(m, w_, h_, f_)); s_.t = [times(t, .74 if R.random() < .6 else .9) for t in s_.t]      # weathered: the west side
    shape('sash_end', lambda m: sash(m, WE, HE)); shape('sash_mid', lambda m: sash(m, WM, HM, (6, 2), (2, 2), .76)); shape('sash_wing', lambda m: sash(m, WW, HW, (2, 1), (1, 3), o=-.13))
    shape('grille_end', lambda m: grille(m, WE, HE)); shape('grille_mid', lambda m: grille(m, WM, HM, 9)); shape('grille_wing', lambda m: grille(m, WW, HW))
    for t, w, h, o in (('end', WE, HE, -.19), ('mid', WM, HM, -.19), ('wing', WW, HW, -.22)): [shape(f'room_{t}_{i}', lambda m: behind(m, w, h, i, o=o)) for i in set(ROOMS[t])]
    J = (G - .25, -5.88, -5.36, -4.85, -4.36, -3.83, -3.28)
    shape('gate_wing', lambda m: (portal(m, 1.17, .35, -3.28, .54, J, (1.04, .60, .22), (1.18, .70, .25), -2.84, -2.23), ironwork(m, 1.17, -3.28, .54, G, -3.42), noparking(m, -.55, -4.75, -.12), solid(m, 1.17, -3.28, .54, G)))
    shape('gate_street', lambda m: (portal(m, 1.285, .435, -3.28, .37, J, (1.13, .68, .24), (1.30, .80, .27), -2.90, -2.39), ironwork(m, 1.285, -3.28, .37, G, -3.45), solid(m, 1.285, -3.28, .37, G)))
    shape('gate_mid', lambda m: (portal(m, 1.45, .44, -3.59, .88, (G - .35, -6.31, -5.84, -5.39, -4.92, -4.46, -3.97, -3.57), (1.30, .86, .53, .18), (1.62, 1.02, .62, .19), -2.80, -2.04, key=(.17, .20)), ironwork(m, 1.45, -3.59, .88, G, -3.65), solid(m, 1.45, -3.59, .88, G)))
