# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ponte 25 de Abril. blender -b --factory-startup -P parts/bridge/build.py
Own frame: origin midway between the two main towers at water level, +Y to Lisbon, +X east, metres (placing: NOTES.md).
All measures and where they come from: NOTES.md."""
import json, math, pathlib, struct, sys
import bpy
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import paint, tex
V = lambda *a: np.array(a, float)

# ---- measures ----
T, Y5, Y6, Y7 = 506.44, 989.8, 1089.4, 1189.0          # towers, shore piers 5 and 6, pier 7 (south side mirrored, ends at Y6)
H, HB = 2*T/88, (Y6 - Y5)/9                            # truss half-panel: main and side spans, end spans
XT, XC, DEP, ROAD = 10.75, 11.8, 10.65, 12.4           # truss planes, cable planes, chord to chord, road above bottom chord
ROADW, TOP = 10.9, 190.5                               # half road width, tower top
Z0 = 10.2                                              # tower foot
CAB = {'lower': (188.3, 83.1, 78.0, .29), 'upper': (192.0, 86.45, 83.5, .175)}   # at the tower's middle, midspan, pier 5; radius
END = {'lower': ((10.6, 1187.4, 25.5), (12.5, -1089.6, 52.5)), 'upper': ((24.6, 1210.6, 25.4), (17.5, -1089.6, 57.0))}
XT_LOW, XT_UP = (29.6, 57.2), (115.5, 142.9, 170.5)     # centres of the tower crosses
PIERS = [(.4, 1193.6), (1.1, 1271.8), (3.45, 1346.2), (11.55, 1421.8), (25.8, 1497.2), (45.7, 1570.9), (71.0, 1642.6), (101.7, 1710.3),
         (138.0, 1774.7), (170.7, 1841.6), (205.6, 1909.2), (240.5, 1977.3), (261.5, 2027.0), (283.0, 2076.2)]   # pier 7 to the north abutment
VROAD = [71.2, 69.7, 68.3, 66.8, 65.1, 63.8, 62.2, 60.8, 59.3, 57.8, 56.2, 54.8, 53.6, 52.4]                    # laser scan
VGROUND = [4, 3.2, 2.3, 2.9, 4.5, 4.0, 8.7, 13.1, 16.7, 18.1, 19.5, 26.3, 32.0, 50.0]

def deck(y):
    """Height of the bottom chord's centre."""
    y = abs(y); k = [(0, 73.2, 0), (T, 71.4, -.0105), (Y5, 63.9, -.0225), (Y7, 58.75, -.027)]
    for (a, za, sa), (b, zb, sb) in zip(k, k[1:]):
        if y <= b:
            h = b - a; t = (y - a)/h
            return za*(2*t**3 - 3*t*t + 1) + zb*(3*t*t - 2*t**3) + h*(sa*(t**3 - 2*t*t + t) + sb*(t**3 - t*t))
    return k[-1][1] + (y - Y7)*k[-1][2]

def cable(c, y):
    """Height of a main cable's centre between the shore piers; the side spans hang with the same curvature as the main span."""
    s, m, e, _ = CAB[c]; q = (s - m)/T**2; y = abs(y)
    return m + q*y*y if y <= T else s + (e - s)*(y - T)/(Y5 - T) - q*(y - T)*(Y5 - y)

# ---- mesh builder ----
MATS = list(paint.MAT)
class B:
    detail = True                                          # the far version leaves small things out
    only = None                                            # materials to keep, all if None
    def __init__(s): s.v, s.f, s.m, s.sm, s.piece, s.high, s.uv, s.tint, s.thin, s.splice, s.t, s.n = [], [], [], [], [], [], {}, {}, set(), set(), None, 0
    def add(s, v, f, mat, smooth=False, uv=None):
        """uv: texture coordinates per corner of v. s.t = own colour for what follows: r, g, b or a function of the place."""
        if s.only and mat not in s.only: return
        n, k = len(s.v), len(s.f); v = [tuple(p) for p in v]; s.v += v; s.f += [tuple(i + n for i in q) for q in f]; s.m += [MATS.index(mat)]*len(f); s.sm += [smooth]*len(f); s.piece += [s.n]*len(f)
        z = [p[2] for p in v]; s.high += [max(z) - min(z)]*len(f)
        for i, q in enumerate(f):
            if uv: s.uv[k + i] = [uv[j] for j in q]
            if s.t: s.tint[k + i] = s.t
    def loft(s, rings, mat, caps=(True, True), smooth=False):
        """Closed rings of equal length, seen from their end counter-clockwise."""
        n = len(rings[0]); f = [(k*n + i, k*n + (i + 1) % n, (k + 1)*n + (i + 1) % n, (k + 1)*n + i) for k in range(len(rings) - 1) for i in range(n)]
        s.add([p for r in rings for p in r], f, mat, smooth)
        if caps[0]: s.add(rings[0], [tuple(range(n))[::-1]], mat)
        if caps[1]: s.add(rings[-1], [tuple(range(n))], mat)
        s.n += 1
    def bar(s, p, q, w, h, mat='truss', up=(0, 0, 1), caps=False, n=4, smooth=False):
        """Bar from p to q: w across, h along `up`. n = 4 box, otherwise round."""
        p, q, up = V(*p), V(*q), V(*up); d = (q - p)/np.linalg.norm(q - p); r = np.cross(d, up)
        if np.linalg.norm(r) < 1e-6: r = V(1, 0, 0)
        r /= np.linalg.norm(r); u = np.cross(r, d); sec = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)] if n == 4 else [(.5*math.cos(a), .5*math.sin(a)) for a in np.arange(n)*2*math.pi/n]
        if max(w, h) <= .16 and not caps: s.thin.add(s.n); smooth = True                  # one colour and shared corners: a third of the file size
        k = len(s.f); s.loft([[c + r*w*a + u*h*b for a, b in sec][::-1] for c in (p, q)], mat, caps if isinstance(caps, tuple) else (caps, caps), smooth)
        if mat == 'holes' and len(s.f) > k:                                                # rows of holes on the two faces across `up`
            u0 = s.n*.37 % 1; u1 = u0 + np.linalg.norm(q - p)/8.8
            for i in range(4): lo, hi = ((.1, .4), (.6, .9))[i % 2]; s.uv[k + i] = [(u0, lo), (u0, hi), (u1, hi), (u1, lo)]
    def box(s, x0, x1, y0, y1, z0, z1, mat): s.loft([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)], mat)
    def tube(s, pts, r, mat, n, up=(1, 0, 0)):
        pts = [V(*p) for p in pts]; R = []
        for i, p in enumerate(pts):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d); a = V(*up) - d*np.dot(up, d); a /= np.linalg.norm(a); b = np.cross(d, a)
            R.append([p + r*(a*math.cos(t) + b*math.sin(t)) for t in np.arange(n)*2*math.pi/n])
        if r < .07: s.thin.add(s.n)
        s.loft(R, mat, (False, False), n > 4 or r < .07)
    def quad(s, pts, n, mat):
        """Flat face that looks along n."""
        pts = [V(*p) for p in pts]; s.add(pts if np.dot(sum(np.cross(p - pts[0], q - pts[0]) for p, q in zip(pts[1:], pts[2:])), n) > 0 else pts[::-1], [tuple(range(len(pts)))], mat)
    def cover(s, q, t, rows=0):
        """Splice plate t thick on four corners q (counter-clockwise from outside), darker, rivet rows in the picture along its edges; rows: real rivets at the top and bottom edge."""
        q = [V(*p) for p in q]; n = np.cross(q[1] - q[0], q[3] - q[0]); n /= np.linalg.norm(n); o = [p + n*t for p in q]; k = 2*max(1, round(np.linalg.norm(q[1] - q[0])/2)); u, v = (.03/4, (k - .03)/4), (.03/4, 1.97/4); f = [(0, 1, 2, 3)] + [(4 + i, 4 + (i + 1) % 4, (i + 1) % 4, i) for i in range(4)]
        s.splice.add(s.n); s.add(o + q, f, 'tower', uv=[(u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1])] + [(u[0], v[0] + .01), (u[1], v[0] + .01), (u[1], v[1] - .01), (u[0], v[1] - .01)]); s.n += 1
        L = np.linalg.norm(q[1] - q[0]); m = round(L/.17)
        for r in range(rows):
            for a, c, g in ((o[0], o[1], 1), (o[3], o[2], -1)):
                for i in range(m): w = (i + .5)/m; s.rivet(a*(1 - w) + c*w + (q[3] - q[0])*g*(.05 + .075*r), n)
    def rivet(s, c, n, r=.036):
        a = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)); a = a/np.linalg.norm(a)*r; d = np.cross(n, a); s.thin.add(s.n); s.add([c + a + d, c - a + d, c - a - d, c + a - d, c + n*.034], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'bolt', True); s.n += 1
    def plate(s, pts, n, t, mat, holes=(), skip=()):
        """Flat outline, extruded t to both sides of its plane along n; holes: edges whose cover plate is pierced; skip: edges left open."""
        n = V(*n); pts = [V(*p) for p in pts]; c = sum(pts)/len(pts); k = len(pts)
        if np.dot(sum(np.cross(a - c, b - c) for a, b in zip(pts, pts[1:] + pts[:1])), n) < 0: pts = pts[::-1]; holes, skip = ([(k - 2 - i) % k for i in h] for h in (holes, skip))
        for i in holes: s.pierced(pts[i] - n*t, pts[(i + 1) % k] - n*t, n*2*t, mat)
        s.add([p - n*t for p in pts] + [p + n*t for p in pts],
              [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k) if i not in holes and i not in skip] + [tuple(range(k))[::-1], tuple(range(k, 2*k))], mat); s.n += 1
    def pierced(s, a, b, v, mat):
        """Rectangle from a to b, v across, with a row of oval holes."""
        L = np.linalg.norm(b - a); d = (b - a)/L; m = max(1, round((L - 1.6)/1.75)); e = (L - m*1.75)/2; o = np.cross(d, v); o /= np.linalg.norm(o); w = v/np.linalg.norm(v); q = lambda x, y: a + d*x + v*(.5 + y) - o*.1; gx, gy = (.38, .22) if np.linalg.norm(v) < 1 else (.47, .31); hole = [(x, y) for x, y in ((1, -.4), (1, .4), (.88, .8), (.6, 1), (-.6, 1), (-.88, .8), (-1, .4), (-1, -.4), (-.88, -.8), (-.6, -1), (.6, -1), (.88, -.8))]
        for x0, x1 in ((0, e), (L - e, L)): s.add([q(x0, -.5), q(x1, -.5), q(x1, .5), q(x0, .5)], [(0, 1, 2, 3)], mat)
        for i in range(m):
            x = e + (i + .5)*1.75; s.add([q(x + .875, -.5), q(x + .875, .5), q(x - .875, .5), q(x - .875, -.5)] + [q(x + gx*g, gy*h) for g, h in hole], [(0, 1, 5, 4), (1, 6, 5), (1, 7, 6), (1, 2, 8, 7), (2, 9, 8), (2, 10, 9), (2, 3, 11, 10), (3, 12, 11), (3, 13, 12), (3, 0, 14, 13), (0, 15, 14), (0, 4, 15)], mat)
        for g in (-1, 1):                                                                  # the web lies 10 cm behind the edges of the cover plates
            c = a + v*(.5 + .5*g); i = w*g*-.05
            for p, f in (((c + i, c + d*L + i, c + d*L + i - o*.1, c + i - o*.1), -w*g), ((c, c + d*L, c + d*L + i, c + i), o)): s.quad(p, f, mat)
        for c, f in ((a, d), (b, -d)): s.quad((c, c + v, c + v - o*.1, c - o*.1), f, mat)
    def spot(s, c, a, b, mat):
        """Flat dark strip with half axes a and b: the small holes in the truss bars."""
        c, a, b = V(*c), V(*a), V(*b); s.add([c + a*x + b*y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], mat); s.n += 1
    def mesh(s, name, seed=0):
        m = bpy.data.meshes.new(name); m.from_pydata(s.v, [], s.f); assert len(m.polygons) == len(s.f)
        tx = [paint.MAT[MATS[i]][0] for i in s.m]; used = sorted(set(tx))
        for k in used: m.materials.append(bpy.data.materials['bridge_' + k])
        m.polygons.foreach_set('material_index', [used.index(k) for k in tx]); m.polygons.foreach_set('use_smooth', s.sm); m.update(); paint.finish(m, s, name, seed); return m

ROOF = (.27, .25, .215)
RUST, RAIL, OLIVE, HOLE, WHITE, LAMP = (.15, .062, .03), (.17, .115, .085), (.20, .15, .09), (.012, .006, .005), (.62, .60, .56), (.40, .36, .33)
def mirror(f):
    for e in (-1, 1): f(e)

# ---- the truss deck ----
def slab(b, y0, y1, z0, z1, x=ROADW, z2=None):
    """Road slab with its texture on top; z2: height of the top at y1. The rest is dark steel."""
    z2 = z1 if z2 is None else z2; k = 23.02; b.add([(-x, y0, z1), (x, y0, z1), (x, y1, z2), (-x, y1, z2)], [(0, 1, 2, 3)], 'road', uv=[(.5 - x/2/ROADW, y0/k), (.5 + x/2/ROADW, y0/k), (.5 + x/2/ROADW, y1/k), (.5 - x/2/ROADW, y1/k)])
    v = [(-x, y0, z0), (x, y0, z0), (x, y1, z0 + z2 - z1), (-x, y1, z0 + z2 - z1), (-x, y0, z1), (x, y0, z1), (x, y1, z2), (-x, y1, z2)]; sides = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if not b.detail or x != ROADW: b.t = (.10, .045, .035); b.add(v, [(3, 2, 1, 0)] + sides, 'truss')
    else:                                                  # daylight falls through the steel gratings: seen from below the road surface is not drawn (one-sided), only this ladder is
        b.t = (.40, .25, .195); b.add(v, sides, 'truss'); xs = [-x, -9.35, -8.55, -3.56, -.68, .68, 3.56, 8.55, 9.35, x]
        for i, (p, q) in enumerate(zip(xs, xs[1:])):
            u = ((0, .5) if q - p > 1 else (.0, .1667)); w = [(p, y1, z0 + z2 - z1), (q, y1, z0 + z2 - z1), (q, y0, z0), (p, y0, z0)]
            if i % 2: b.add(w, [(0, 1, 2, 3)], 'grate', uv=[(u[0], y1/2.3), (u[1], y1/2.3), (u[1], y0/2.3), (u[0], y0/2.3)])
            else: b.add(w, [(0, 1, 2, 3)], 'truss')
            m = round((q - p)/.48) if i % 2 else 0                                         # long bars under the grating: seen from the side it is closed, only from steeply below the sky shows (photos 148, 201)
            own, b.t = b.t, (.10, .062, .05)
            for j in range(m if m > 1 else 0): c = p + (q - p)*j/m; b.add([(c, y0, z0 - .56), (c, y1, z0 + z2 - z1 - .56), (c, y1, z0 + z2 - z1), (c, y0, z0)], [(0, 1, 2, 3)], 'truss')
            b.t = own
    b.t = None; b.n += 1
def truss(b, n, h, hang=True, first=0, last=0):
    """n half-panels of length h from a bottom joint at s = 0; every joint has a post and a cross frame.
    A piece leaves its last joint to the next one, unless last = 1; first = 1 leaves out its own first."""
    L = n*h; zt = DEP; joints = range(first, n + last)
    def side(e):
        x = e*XT
        for z in (0, zt): b.bar((x, 0, z), (x, L, z), .55, .7)
        for k in range(n):
            lo, hi = (0, zt) if k % 2 == 0 else (zt, 0)
            b.bar((x, k*h, lo), (x, (k + 1)*h, hi), .5, .55, 'holes')
            b.bar((e*4.3, (k + 1)*h, -.1), (x, k*h, -.05), .3, .3)
        for k in joints:
            lo = 0 if k % 2 == 0 else zt
            b.bar((x, k*h, .3), (x, k*h, zt - .3), .38, .4, 'holes', (0, 1, 0))
            z = lo; g = 1 if lo == 0 else -1; o = .3*e   # joint plate, hanger bracket
            b.t = (.46, .26, .215) if b.detail else None; b.plate([(x, k*h - 1.45, z - g*.3), (x, k*h + 1.45, z - g*.3), (x, k*h + 1.0, z + g*1.2), (x, k*h - 1.0, z + g*1.2)], (1, 0, 0), .3, 'truss'); b.t = None
            if hang and not b.detail: b.box(*sorted((x + o, e*12.25)), k*h - .55, k*h + .55, zt - .75, zt + .6, 'truss')
            elif hang:                                     # bracket of the hangers: two side plates, front and lid, open below
                q = [(px, k*h + py, zt + pz) for py in (-.55, .55) for px, pz in ((x + o, -.75), (e*12.05, -.35), (e*12.25, .6), (x + o, .6))]
                b.t = (.54, .33, .28); b.add(q, [f[::e] for f in ((0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (2, 1, 5, 6))], 'truss'); b.t = None; b.n += 1
        for z, w, t in ((ROAD + .35, .07, .07), (ROAD + .75, .07, .07), (ROAD + 1.15, .12, .09)): b.bar((e*11, 0, z), (e*11, L, z), w, t, 'rail')
        for i in range(round(L/2.3)):
            b.bar((e*11, i*2.3, ROAD - .1), (e*11, i*2.3, ROAD + 1.15), .1, .13, 'rail', (0, 1, 0), n=3); b.bar((e*10.5, i*2.3, ROAD - .42), (e*11.4, i*2.3, ROAD - .42), .2, .34, caps=(False, True))   # post on the end of a cross beam
            if b.detail: b.bar((e*10.31, i*2.3, ROAD), (e*10.31, i*2.3, ROAD + .85), .13, .16, 'steel', (0, 1, 0), n=3)
        for z in (.38, .74): b.bar((e*10.2, 0, ROAD + z), (e*10.2, L, ROAD + z), .08, .26, 'steel')
        b.t = lambda p: (.56, .34, .265) if p[2] < 0 else (.07, .035, .028)                # pale below (photo 201), dark above, so that the sun between the sleepers paints no stripes on them
        zb = 0 if b.detail else .85                                                     # far away they lie in the dark sheet, or the cross frames get steps where strips cut them
        for xs in (.9, 3.0): b.bar((e*xs, 0, zb), (e*xs, L, zb), .32, .75)               # rail beams with their lacing
        m = round(L/2.88); b.t = (.60, .37, .29)
        for i in range(m): b.bar((e*(.9 if i % 2 else 3.0), i*L/m, .1 + .02*(i % 2)), (e*(3.0 if i % 2 else .9), (i + 1)*L/m, .1 + .02*(i % 2)), .12, .1)
        b.t = RAIL
        for xs in (1.95 - .87, 1.95 + .87): b.bar((e*xs, 0, .62), (e*xs, L, .62), .08, .17, 'steel')
        b.t = None
        if b.detail:
            b.t = (.20, .165, .125); q = [(e*1.95 + g*1.3, y, .5) for g, y in ((-1, 0), (1, 0), (1, L), (-1, L))]; b.add(q, [(0, 1, 2, 3)], 'grate', uv=[(.51, 0), (.84, 0), (.84, L/2.3), (.51, L/2.3)]); b.n += 1   # sleepers, daylight between them (photo 201)
            b.t = (.10, .075, .055)                                                        # overhead line: contact and carrying wire, an arm at every second joint
            for z, w in ((5.95, .03), (6.75, .04)): b.bar((e*1.95, 0, z), (e*1.95, L, z), w, w, 'steel')
            b.t = LAMP
            for k in range(1, n, 2): y = k*h; b.bar((e*3.5, y, 5.7), (e*3.5, y, 9.0), .12, .12, 'steel', (0, 1, 0)); b.bar((e*3.5, y, 6.75), (e*1.9, y, 6.75), .06, .06, 'steel'); b.bar((e*3.5, y, 6.0), (e*1.9, y, 6.0), .05, .05, 'steel')
            b.t = None
        b.t = (.30, .215, .165); b.box(*sorted((e*3.6, e*4.5)), 0, L, .75, .85, 'steel'); b.t = (.05, .03, .025); b.add([(e*x, y, ROAD - .2) for x, y in ((10.2, 0), (11.35, 0), (11.35, L), (10.2, L))], [(0, 1, 2, 3)[::e]], 'truss'); b.n += 1; b.t = None                               # walkway beside the track
        for xs in (3.6, 7.1, 8.8): b.bar((e*xs, 0, 11.65), (e*xs, L, 11.65), .3, .65)
    mirror(side)
    b.bar((0, 0, 11.65), (0, L, 11.65), .3, .65); slab(b, 0, L, ROAD - .25, ROAD)
    for x, z in ((-.22, .38), (-.22, .74), (.22, .38), (.22, .74)): b.bar((x, 0, ROAD + z), (x, L, ROAD + z), .06, .26, 'steel')   # guard rail between the two directions
    for i in range(round(L/2.3)): b.bar((0, i*2.3, ROAD), (0, i*2.3, ROAD + .85), .15, .15, 'steel', (0, 1, 0))
    b.t = OLIVE; b.box(-.55, .55, 0, L, 7.05, 7.15, 'steel'); b.t = None                                            # inspection walkway under the road
    for k in joints:
        y = k*h
        b.bar((-12.2, y, 11.0), (12.2, y, 11.0), .4, .5); b.bar((-XT, y, 9.05), (XT, y, 9.05), .3, .3)
        xs = np.linspace(-10.4, 10.4, 13)
        for i in range(12): b.bar((xs[i], y + .02*(i % 2), 9.05 if i % 2 else 10.9), (xs[i + 1], y + .02*(i % 2), 10.9 if i % 2 else 9.05), .16, .18, up=(0, 1, 0))
        prof = [(-XT, .22), (-5.2, .3), (-4.3, .38), (4.3, .38), (5.2, .3), (XT, .22), (XT, -.28), (5.2, -.45), (4.3, -.62), (-4.3, -.62), (-5.2, -.45), (-XT, -.28)]
        i = len(b.f); b.plate([(px, y, pz) for px, pz in prof], (0, 1, 0), .22, 'holes')
        for i in range(i, len(b.f)): b.uv[i] = [(b.v[j][0]/8.8 + k*.31, .25 + (b.v[j][2] + .08)/2.3 if len(b.f[i]) > 4 else .75) for j in b.f[i]]
        if b.detail:                                       # wide joint plates and patches of red primer under the frame (photo 201)
            for e in (-1, 1):
                for px, w, l, pz, t in ((4.2, .95, .55, -.70, (.72, .50, .40)), (9.9, .8, .6, -.42, (.68, .45, .36)), (4.2 + .5*((k + e) % 2), .42, .56, -.71, (.36, .055, .035))): b.t = t; b.add([(e*px + u, y + v, pz) for u, v in ((-w, -l), (-w, l), (w, l), (w, -l))], [(0, 1, 2, 3)], 'truss'); b.n += 1
            b.t = None
        mirror(lambda e: (b.bar((e*4.1, y, -.2), (e*11.5, y, 10.9), .34, .36, up=(0, 1, 0)), b.bar((e*10.5, y, .4), (e*3.4, y, 9.0), .28, .26, up=(0, 1, 0)), b.bar((e*.55, y, 7.1), (e*.55, y, 9.0), .1, .1, up=(0, 1, 0))))

# ---- towers and steel piers ----
def cross(b, y, zc, hw, hh, a, t, mat='tower', r=1.8, open=.62, dark=False):
    """X brace as one plate box with rounded corners: hw, hh half width and height at the legs, a arm width, t half thickness, open: depth of the pockets above and below the middle, dark: nothing to see through the holes (photo 201; through the tower's one sees the sky, photo 148)."""
    if not b.detail and a < 1: mirror(lambda e: b.bar((-hw, y, zc - e*hh), (hw, y, zc + e*hh), a, a, mat)); b.bar((0, y, zc - 1.2), (0, y, zc + 1.2), 3.9, .9, mat); return   # with the plate in the middle
    al = math.atan2(hh, hw); L = math.hypot(hh, hw); out = []; N, E = (8, 7) if b.detail else (5, 4); M = 2*E + N + 1
    for k in range(4):   # arms at al, pi-al, pi+al, -al: outline goes arm edge, flare, end, flare, arm edge, corner
        th = [al, math.pi - al, math.pi + al, 2*math.pi - al][k]; th2 = [math.pi - al, math.pi + al, 2*math.pi - al, 2*math.pi + al][k]
        d, n = V(math.cos(th), math.sin(th)), V(-math.sin(th), math.cos(th)); d2, n2 = V(math.cos(th2), math.sin(th2)), V(-math.sin(th2), math.cos(th2)); sx = 1 if d[0] > 0 else -1
        def end(sg):   # where the arm's edge meets the leg, with a rounded flare
            nn = n*sg; f = (hw*sx - nn[0]*a/2)/d[0]; p = nn*a/2 + d*f; g = V(0, r*.55 if nn[1] > 0 else -r*.55); q = p - d*r
            return [q*(1 - t)**2 + p*2*t*(1 - t) + (p + g)*t*t for t in np.linspace(0, 1, E)]
        lo, hi = end(-1), end(1); out += lo + hi[::-1]
        h = (th2 - th)/2; c = (d + d2)/np.linalg.norm(d + d2)*(a/2 + r)/math.sin(h); A = c - n*r; Z = c + n2*r   # corner between two arms
        a0, a1 = math.atan2(*(A - c)[::-1]), math.atan2(*(Z - c)[::-1]); da = (a1 - a0 + math.pi) % (2*math.pi) - math.pi
        out += [c + r*V(math.cos(a0 + da*i/N), math.sin(a0 + da*i/N)) for i in range(N + 1)]
    b.plate([(p[0], y, zc + p[1]) for p in out], (0, 1, 0), t, mat, [i for k in range(4) for i in (M*k + 2*E - 1, (M*k - 1) % (4*M))]*b.detail, [M*k + 2*E + i for k in (0, 2) for i in range(1, N - 1)]*b.detail)   # both long edges of each arm are pierced (photos 148, 201)
    if not b.detail: return
    for k, g in ((0, 1), (2, -1)):                           # the box in the middle is open above and below: between two lips one sees a stiffener and the pierced ends of the arms (photo 201)
        arc = [V(p[0], 0, zc + p[1]) for p in out[M*k + 2*E + 1:M*k + 2*E + N]]; A, Z = arc[0], arc[-1]; mid = arc[len(arc)//2]; f = lambda p, s: V(p[0], y + s, p[2]); lip = .2*t; zi = min(p[2]*g for p in arc)*g - g*open; Ai, Zi = V(A[0], 0, zi), V(Z[0], 0, zi)
        for s in (-1, 1):
            for p, q in zip(arc, arc[1:]): b.quad([f(p, s*t), f(q, s*t), f(q, s*(t - lip)), f(p, s*(t - lip))], V(0, 0, g) - (p + q - 2*V(0, 0, zc))*V(.1, 0, 0), mat)
            b.quad([f(p, s*(t - lip)) for p in arc] + [f(Zi, s*(t - lip)), f(Ai, s*(t - lip))], V(0, -s, 0), mat)
        for p, i, x in ((A, Ai, Z - A), (Z, Zi, A - Z)):
            b.quad([f(p, -t + lip), f(p, t - lip), f(i, t - lip), f(i, -t + lip)], x, mat); c = (p + i)/2; h, w = abs(p[2] - i[2])*.30, (t - lip)*.5; own, b.t = b.t, HOLE; b.quad([(c[0] + np.sign(x[0])*.012, y + w*u, c[2] + h*v) for u, v in ((1, -.5), (1, .5), (.6, 1), (-.6, 1), (-1, .5), (-1, -.5), (-.6, -1), (.6, -1))], x, mat); b.t = own
        b.quad([f(Ai, -t + lip), f(Zi, -t + lip), f(Zi, t - lip), f(Ai, t - lip)], V(0, 0, g), mat); b.box(mid[0] - .03, mid[0] + .03, y - t + lip, y + t - lip, *sorted((zi, mid[2] - g*.04)), mat); b.n += 1
    if dark:
        own, b.t = b.t, HOLE
        for h in (al, math.pi - al, math.pi + al, -al): d, n = V(math.cos(h), 0, math.sin(h)), V(-math.sin(h), 0, math.cos(h)); c = V(0, y, zc); e = V(0, t - .03, 0); b.add([c + d*a*.8 - e, c + d*(L - .6) - e, c + d*(L - .6) + e, c + d*a*.8 + e], [(0, 1, 2, 3)], mat)
        b.t = own; b.n += 1
    D = a*1.75; J = []                                      # joint plate with its bolts on both faces
    for k, h in enumerate((al, math.pi - al, math.pi + al, -al)): d, n = V(math.cos(h), math.sin(h)), V(-math.sin(h), math.cos(h)); J += [d*D - n*(a/2 - .08), d*D + n*(a/2 - .08), out[M*k + 2*E + N//2]*.93]
    for s in (-1, 1):
        b.splice.add(b.n); b.quad([(p[0], y + s*(t + .03), zc + p[1]) for p in J], (0, s, 0), mat)
        for p, q in zip(J, J[1:] + J[:1]): b.add([(p[0], y + s*t, zc + p[1]), (q[0], y + s*t, zc + q[1]), (q[0], y + s*(t + .03), zc + q[1]), (p[0], y + s*(t + .03), zc + p[1])], [(0, 1, 2, 3)[::-s]], mat)
        b.n += 1
        for h in (al, math.pi - al, math.pi + al, -al):
            d, n = V(math.cos(h), math.sin(h)), V(-math.sin(h), math.cos(h))
            for i in range(6 if zc < 60 else 0):           # nobody comes near the upper crosses
                for o in (-.34, -.16, .16, .34): p = d*(D - .1 - i*.17) + n*a*o; b.rivet(V(p[0], y + s*(t + .03), zc + p[1]), V(0, s, 0))

leg_x = lambda z: 13.8 + (11.7 - 13.8)*(z - Z0)/(TOP - Z0)
leg_w = lambda z: 4.6 + (3.6 - 4.6)*(z - Z0)/(TOP - Z0)
leg_y = lambda z: 7.5 + (5.8 - 7.5)*(z - Z0)/(TOP - Z0)
def leg_ring(e, z, g=0):
    w, d, x = leg_w(z)/2 + g, leg_y(z)/2 + g, e*leg_x(z); f = 1.35 + g; m = (w + f)/2
    q = [(f, d), (f, d - .55), (m, d - .55), (m, d - 1.1), (w, d - 1.1)]
    r = q[::-1] + [(-a, c) for a, c in q] + [(-a, -c) for a, c in q[::-1]] + [(a, -c) for a, c in q]
    return [(x + a, c, z) for a, c in r]
def railing(b, pts, mat='rail', w=.06, rails=(.55, 1.1)):
    for p, q in zip(pts, pts[1:]):
        for z in rails: b.bar(V(*p) + V(0, 0, z), V(*q) + V(0, 0, z), w, w, mat)
        n = max(1, round(math.dist(p, q)/2))
        for i in range(n + 1): c = V(*p) + (V(*q) - V(*p))*i/n; b.bar(c, c + V(0, 0, 1.1), w, w, mat, (0, 1, 0))
def worn(b, e):
    """Paint that has come off above the foot (photo 148): one large ragged patch over the steps of a corner, small chips on the broad faces; picture `worn`."""
    z0, z1 = Z0 + 1.3, Z0 + 6.6
    for sa, sc, u0, top in ((-1, 1, 0, 1), (-1, -1, .3, .75)) if e > 0 else ((1, 1, .3, .6),):   # corner (side of the leg, face), column of the picture, how much of its height
        def ring(z): w, d = leg_w(z)/2, leg_y(z)/2; m = (w + 1.35)/2; return [V(e*leg_x(z) + sa*(x + .012), sc*(c + .012), z) for x, c in ((1.35, d), (1.35, d - .55), (m, d - .55), (m, d - 1.1), (w, d - 1.1), (w, d - 2))]
        lo, hi = ring(z0), ring(z0 + (z1 - z0)*top); us = [u0 + .3*x/2.95 for x in (0, .55, 1.03, 1.58, 2.05, 2.95)]
        for i in range(5): b.add([lo[i], lo[i + 1], hi[i + 1], hi[i]], [(0, 1, 2, 3)[::-sa*sc]], 'worn', uv=[(us[i], 0), (us[i + 1], 0), (us[i + 1], top), (us[i], top)])
    for g in (-1, 1):
        p = lambda a, z: (e*leg_x(z) + a, g*(leg_y(z)/2 + .012), z); k = 1 if e > 0 else .45; zt = z0 + (z1 - z0)*k
        b.add([p(-1.3, z0), p(1.3, z0), p(1.3, zt), p(-1.3, zt)], [(0, 1, 2, 3)[::-g]], 'worn', uv=[(.6, 0), (1, 0), (1, k), (.6, k)])
        q = lambda c, z: (e*leg_x(z) + g*(leg_w(z)/2 + .012), c, z); b.add([q(-2.2, z0), q(2.2, z0), q(2.2, zt), q(-2.2, zt)], [(0, 1, 2, 3)[::g]], 'worn', uv=[(1, 0), (.6, 0), (.6, k), (1, k)])
    b.n += 1
def tower(b):
    def leg(e):
        b.loft([leg_ring(e, z) for z in (paint.bands(Z0, 182.4) if b.detail else np.linspace(Z0, 182.4, 8))], 'tower', (False, False)); b.loft([leg_ring(e, 182.4), leg_ring(e, 184.2, .3), leg_ring(e, 186.2, .3)], 'tower', (False, True))
        b.t = (.15, .115, .09); b.loft([leg_ring(e, z, .12) for z in (Z0 - .1, Z0 + 1.35)], 'steel', (False, True))
        if b.detail:
            w, l, m = leg_w(Z0)/2 + .2, leg_y(Z0)/2 + .2, e*leg_x(Z0)                         # ribs of the dark foot, and places where the paint has come off above it (photo 148)
            for g in (-1, 1):
                for a in np.linspace(-1, 1, 7): b.bar((m + a*(w - .15), g*(l - (0 if abs(a) < .5 else 1.05)), Z0), (m + a*(w - .15), g*(l - (0 if abs(a) < .5 else 1.05)), Z0 + 1.45), .1, .2, 'steel', (0, 1, 0))
                for a in np.linspace(-1, 1, 9): b.bar((m + g*w, a*(l - 1.35), Z0), (m + g*w, a*(l - 1.35), Z0 + 1.45), .2, .1, 'steel', (0, 1, 0))
            b.t = None; worn(b, e)
            for i in range(1, 21):                                                            # splice plates, 4 cm proud, on the four broad faces (photos 148, 201)
                z1 = paint.FOOT + paint.BAND*i; z0 = z1 - paint.BANDH
                for g in (-1, 1):
                    s = leg_y(z1)/2 - 1.2; p = lambda a, z: V(e*leg_x(z) + a, g*leg_y(z)/2, z); b.cover([p(g*1.29, z0), p(-g*1.29, z0), p(-g*1.29, z1), p(g*1.29, z1)], .04, 2 if i < 4 else 0)
                    p = lambda c, z: V(e*leg_x(z) + g*leg_w(z)/2, c, z)
                    if g == e or all(abs(abs(z1 - .7 - zc) - 11.2) > 3.2 for zc in XT_LOW + XT_UP): b.cover([p(-g*s, z0), p(g*s, z0), p(g*s, z1), p(-g*s, z1)], .04, 2 if i < 4 else 0)
            for z, h, a, w in ((81, 2.6, -.1, 1.1), (88.5, 1.5, .5, .7), (97.6, 3.1, .1, 1.2), (118, 2.0, -.4, .8), (37, 2.4, .2, 1.0)):   # repainted, paler (photo 148)
                b.t = (.50, .115, .078) if z != 88.5 else (.47, .15, .105)
                for g in (-1, 1): b.add([(e*leg_x(z + v) + a*g + u, g*(leg_y(z + v)/2 + .015), z + v) for u, v in ((-w, 0), (w, 0), (w, h), (-w, h))], [(0, 1, 2, 3)[::g]], 'truss'); b.n += 1
            if e > 0:
                b.t = (.36, .035, .025)
                for g in (-1, 1):
                    for a in (-.25, .25): b.bar((m + a, g*(leg_y(Z0)/2 + .25), Z0), (m + a, g*(leg_y(Z0)/2 + .2), Z0 + 5), .06, .06, 'rail', (0, 1, 0))
                    for i in range(9): b.bar((m - .25, g*(leg_y(Z0)/2 + .24), Z0 + .4 + i*.52), (m + .25, g*(leg_y(Z0)/2 + .24), Z0 + .4 + i*.52), .05, .05, 'rail', n=3)
        b.t = None; x = e*leg_x(TOP)
        for g in (-1, 1): b.box(*sorted((x + g*1.75, x + g*2.15)), -3.3, 3.3, 186.2, 190.3, 'tower')   # saddle house: two side walls, the cables come in between
        b.box(x - 1.75, x + 1.75, -1.9, 1.9, 186.2, 190.3, 'tower')
        for z in (186.2, 190.3): b.box(x - 2.2, x + 2.2, -3.6, 3.6, z - .22, z + .03, 'tower')
        if b.detail:
            for g in (-1, 1):                                                                 # pale round plate round the cable, long fittings below the head (photo 148)
                b.t = (.33, .32, .25); b.bar((x, g*1.85, 188.3), (x, g*2.05, 188.3), 2.6, 2.6, 'steel', caps=True, n=12); b.t = (.30, .045, .028)
                for a in (-.55, .55): b.box(x + a - .22, x + a + .22, *sorted((g*2.7, g*3.35)), 174.5, 181.2, 'tower')
            b.t = None
        b.loft([[(x + dx, y, z) for y, z in ((-2.9, 190.3), (2.9, 190.3), (1.6, 192.1), (0, 192.45), (-1.6, 192.1))] for dx in (-.55, .55)], 'tower')   # saddle on the roof
        b.bar((x + e*1.2, 0, 190.3), (x + e*1.2, 0, 194.0), .12, .12, 'rail', (0, 1, 0))   # beacon
        railing(b, [(x - 2.2, -3.3, 190.3), (x + 2.2, -3.3, 190.3), (x + 2.2, 3.3, 190.3), (x - 2.2, 3.3, 190.3), (x - 2.2, -3.3, 190.3)])
    mirror(leg)
    for z0, z1 in ((182.4, 184.9), (68.1, 70.0)): x = leg_x(z0) - leg_w(z0)/2 + .3; b.box(-x, x, -1.9, 1.9, z0, z1, 'tower')
    x = leg_x(184.9) - 2; mirror(lambda e: railing(b, [(-x, e*1.8, 184.9), (x, e*1.8, 184.9)]))
    for zc in XT_LOW + XT_UP: cross(b, 0, zc, leg_x(zc) - leg_w(zc)/2 + .1, 11.2, 1.3, .85)
    if b.detail:                                                                            # curved plates on the legs between two crosses (photo 148)
        for zm in [(p + q)/2 for k in (XT_LOW, XT_UP) for p, q in zip(k, k[1:])]:
            x = leg_x(zm) - leg_w(zm)/2 + .1; mirror(lambda e: b.plate([(e*x, 0, zm - 2.3), (e*x, 0, zm + 2.3)] + [(e*(x - .14 - .75*(v/2.3)**2), 0, zm + v) for v in np.linspace(2.3, -2.3, 9)], (0, 1, 0), .83, 'tower'))
    n = 8; arc = [math.pi/2*i/n for i in range(n + 1)]; ring = [(sx*15.3 + 2.5*sx*(math.sin(t) if k else math.cos(t)), sy*(3.2 + 2.5*(math.cos(t) if k else math.sin(t)))) for sx, sy, k in ((1, 1, 0), (-1, 1, 1), (-1, -1, 0), (1, -1, 1)) for t in arc]
    if b.detail:
        b.add([(x, y, 10.1) for x, y in ring], [tuple(range(len(ring)))], 'concrete'); q = ring + ring[:1]; s = np.concatenate([[0], np.cumsum([math.dist(c, d) for c, d in zip(q, q[1:])])])/38.8
        b.add([(x, y, z) for z in (6.2, 10.1) for x, y in q], [(i, i + 1, i + 1 + len(q), i + len(q)) for i in range(len(ring))], 'pier', uv=[(u, v) for v in (2/3 + .002, 2/3 + 3.9/7.4/3) for u in s])
    else: b.loft([[(x, y, z) for x, y in ring] for z in (6.2, 10.1)], 'concrete')
    b.box(-19.4, 19.4, -10.4, 10.4, -4, -1.2, 'concrete')
    if b.detail:                                                                            # navigation marks on the corners (photo 148)
        for x, y, t in ((-18.7, 9.6, (.01, .16, .08)), (-18.7, -9.6, (.5, .02, .02))): b.t = t; b.box(x - .3, x + .3, y - .3, y + .3, 6.2, 8.4, 'steel'); b.t = None
    b.add([(x, y, z) for z in (-1.2, 6.2) for x, y in ((-19.4, -10.4), (19.4, -10.4), (19.4, 10.4), (-19.4, 10.4))], [(4, 5, 6, 7)], 'concrete')
    for (x0, y0), (x1, y1), w, v in (((-19.4, -10.4), (19.4, -10.4), 1, 0), ((19.4, -10.4), (19.4, 10.4), 20.8/38.8, 1/3), ((19.4, 10.4), (-19.4, 10.4), 1, 0), ((-19.4, 10.4), (-19.4, -10.4), 20.8/38.8, 1/3)):
        if not b.detail:
            for z0, z1, m in ((-1.2, 2, 'worn'), (2, 6.2, 'pier')): b.add([(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)], [(0, 1, 2, 3)], m)
            d = V(x1 - x0, y1 - y0)/math.hypot(x1 - x0, y1 - y0); L = math.hypot(x1 - x0, y1 - y0)
            for u0, z0, s, turn, bend, way in ((3.9, 2.9, 7, -.75, .9, 1), (14.2, 3.4, 14, -.05, .35, 1), (29, 3.3, 11, -.1, 1.3, 1)) if L > 30 else ((5, 3, 8, -.75, .6, 1), (14.8, 3.3, 9.5, -.1, 1.3, -1)):
                q = []
                for u, z in ((0, 0), (.08, .035), (.13, .075), (.25, .12), (.38, .14), (.45, .138), (.60, .235), (.57, .125), (.70, .09), (.85, .05), (.93, .03), (1, .075), (.975, .02), (1, -.035), (.92, .005), (.8, -.005), (.62, -.04), (.47, -.06), (.47, -.15), (.36, -.07), (.2, -.045), (.1, -.02)):
                    u -= .5; z -= bend*u*u - .1*bend; q.append(V(u0 + way*s*(u*math.cos(turn) - z*math.sin(turn)), z0 + s*(u*math.sin(turn) + z*math.cos(turn))))
                q = [p for c, n in zip(q, q[1:] + q[:1]) for p in ([c] if c[1] > 2.02 else []) + ([c + (n - c)*(2.02 - c[1])/(n[1] - c[1])] if (c[1] > 2.02) != (n[1] > 2.02) else [])]      # what is below the growth line is gone
                b.add([(x0 + d[0]*u + d[1]*.12, y0 + d[1]*u - d[0]*.12, z) for u, z in q[::-way]], [tuple(range(len(q)))], 'grate')
            continue
        b.add([(x0, y0, -1.2), (x1, y1, -1.2), (x1, y1, 6.2), (x0, y0, 6.2)], [(0, 1, 2, 3)], 'pier', uv=[(0, v + .001), (w, v + .001), (w, v + .332), (0, v + .332)])

def ribbed(b, x, hx, hy, w, z0, z1):
    """Leg of a shore pier: box with a raised strip on every side."""
    if not b.detail: return b.box(x - hx, x + hx, -hy, hy, z0, z1, 'tower')
    g = .14; q = [(hx - g, w), (hx, w), (hx, -w), (hx - g, -w), (hx - g, -hy + g), (w, -hy + g), (w, -hy), (-w, -hy), (-w, -hy + g), (-hx + g, -hy + g), (-hx + g, -w), (-hx, -w), (-hx, w), (-hx + g, w), (-hx + g, hy - g), (-w, hy - g), (-w, hy), (w, hy), (w, hy - g), (hx - g, hy - g)][::-1]
    b.loft([[(x + a, c, z) for a, c in q] for z in paint.bands(z0, z1)], 'tower')
    for i in range(1, 20):                                 # splice plates on the raised strip and beside it, with rivets as far as one can see them from the quay (photo 201)
        t1 = paint.FOOT + paint.BAND*i; t0 = t1 - paint.BANDH; n = (2 if hx == 1 else 1) if t1 < 40 else 0
        if t1 > z1 - .5: break
        for s in (-1, 1):
            b.cover([(x + s*w*.94, s*hy, t0), (x - s*w*.94, s*hy, t0), (x - s*w*.94, s*hy, t1), (x + s*w*.94, s*hy, t1)], .03, n)
            b.cover([(x + s*hx, -s*w*.94, t0), (x + s*hx, s*w*.94, t0), (x + s*hx, s*w*.94, t1), (x + s*hx, -s*w*.94, t1)], .03, n)
            for q in (-1, 1):
                p0, p1 = sorted((q*(w + .03), q*(hx - g - .04))); y0, y1 = sorted((q*(w + .03), q*(hy - g - .04)))
                b.cover([(x - s*a, s*(hy - g), z) for a, z in (((p0, t0), (p1, t0), (p1, t1), (p0, t1)))], .03, n)
                b.cover([(x + s*(hx - g), s*c, z) for c, z in ((y0, t0), (y1, t0), (y1, t1), (y0, t1))], .03, n)
    b.t = (.15, .115, .09); b.box(x - hx - .12, x + hx + .12, -hy - .12, hy + .12, z0 - .1, z0 + 1.1, 'steel'); b.t = None
def head5(b, e, x):
    """Head of a leg of pier 5: the new cable lies on top, the old one passes through an arch; ribs and a small platform below."""
    w, a, m, z0, za = 1.23, .55, e*XC, 75.6, 78.6; arch = [(m + a*math.cos(t), za + a*math.sin(t)) for t in np.linspace(math.pi, 0, 9)]
    b.plate([(px, 0, pz) for px, pz in [(e*x - w, z0), (m - a, z0), *arch, (m + a, z0), (e*x + w, z0), (e*x + w, 82.9), (e*x - w, 82.9)]], (0, 1, 0), 1.33, 'tower')
    b.loft([[(e*x + dx, y, z) for y, z in ((-1.3, 82.85), (1.3, 82.85), (.8, 83.8), (-.8, 83.8))] for dx in (-.45, .45)], 'tower')
    b.bar((m, -1.6, 78.0), (m, 1.6, 78.0), .95, .95, 'tower', caps=True, n=10)
    for y in (-1.05, -.35, .35, 1.05): b.box(*sorted((e*(x + .98), e*(x + 1.2))), y - .16, y + .16, 74.2, 75.7, 'tower')
    b.box(*sorted((e*(x + .9), e*(x + 2))), -2, 2, 73.1, 73.3, 'tower'); railing(b, [(e*(x + 1), -1.95, 73.3), (e*(x + 1.95), -1.95, 73.3), (e*(x + 1.95), 1.95, 73.3), (e*(x + 1), 1.95, 73.3)])
def pier5(b):
    """Shore pier with the bent of the cables: foot at y = 0."""
    x, zs = 12.0, deck(Y5) - .75
    def leg(e): ribbed(b, e*x, 1, 1.1, .42, 7.3, 76.0); head5(b, e, x); b.box(*sorted((e*7.8, e*15.8)), -4, 4, -3, 7.3, 'concrete')
    mirror(leg); g = zs - 1.45
    if b.detail:
        for e in (-1, 1):
            [b.bar((e*a, -2.85, g - .06), (e*a, 2.85, g - .06), .13, .1, 'tower') for a in (13.3, 13.72, 14.14, 14.56)]; railing(b, [(e*9.4, -2.85, g), (e*15.05, -2.85, g), (e*15.05, 2.85, g), (e*9.4, 2.85, g)], w=.1, rails=(.4, .75, 1.1))   # broad gallery on brackets (photos 128, 201)
            b.box(*sorted((e*14.95, e*15.1)), -2.9, 2.9, g - .3, g, 'tower')
            for s in (-1, 1):
                [b.bar((e*9.4, s*c, g - .06), (e*13.2, s*c, g - .06), .13, .1, 'tower') for c in (1.25, 1.67, 2.09, 2.5)]; b.box(*sorted((e*9.4, e*15.1)), *sorted((s*2.75, s*2.9)), g - .3, g, 'tower')   # planks with gaps, the sky shows between them
                for a in (9.6, 11.2, 12.9): b.bar((e*a, s*1.1, g - 1.9), (e*a, s*2.8, g - .4), .2, .2, 'tower'); b.bar((e*a, s*1.1, g - .3), (e*a, s*2.8, g - .3), .16, .28, 'tower')
                b.bar((e*13.1, s*.8, g - 1.9), (e*14.95, s*.8, g - .4), .2, .2, 'tower')
            if e > 0:                                       # painters' cage beside it
                X, Y, Z = (12.4, 14.6), np.linspace(3.1, 9.7, 5), (g - 1.7, g + .45)
                for px in np.linspace(12.7, 14.3, 5): b.bar((px, Y[0], Z[0]), (px, Y[-1], Z[0]), .14, .05, 'tower')        # planks with gaps
                for px in X:
                    for z in (*Z, g - .6): b.bar((px, Y[0], z), (px, Y[-1], z), .11, .11, 'tower')
                    for i, py in enumerate(Y):
                        b.bar((px, py, Z[0]), (px, py, Z[1]), .11, .11, 'tower', (0, 1, 0))
                        if i: b.bar((px, Y[i - 1], Z[i % 2]), (px, py, Z[1 - i % 2]), .08, .08, 'tower')
                for py in Y:
                    for z in Z: b.bar((X[0], py, z), (X[1], py, z), .11, .11, 'tower')
    b.box(-x + 1, x - 1, -.6, .6, 82.7, 83.9, 'tower'); b.box(-x + 1, x - 1, -.9, .9, zs - 1.9, zs, 'tower');
    for zc in (21.6, 48.0): cross(b, 0, zc, x - .95, 12.9, .9, .4 if zc < 30 else .38, r=.6, open=.75, dark=True)
def pier6(b):
    x, zs = 11.2, deck(Y6) - .75
    mirror(lambda e: (ribbed(b, e*x, .85, .65, .36, 7.3, zs), b.box(*sorted((e*(x - 2), e*(x + 2))), -2, 2, 1, 7.3, 'concrete')))
    b.box(-x + .8, x - .8, -.7, .7, zs - 1.7, zs, 'tower')
    for zc, hh in ((21.2, 12.6), (47.1, 11.9)): cross(b, 0, zc, x - .8, hh, .7, .3 if zc < 30 else .28, r=.5, dark=True)

# ---- cables ----
def cables(b):
    count = 0
    for c, (_, _, e5, r) in CAB.items():
        for e in (-1, 1):
            n, s = (V(e*p[0], *p[1:]) for p in END[c]); path = [(e*XC, y, cable(c, y)) for y in np.concatenate([np.linspace(-Y5, -T, 43), np.linspace(-T, T, 89)[1:], np.linspace(T, Y5, 43)[1:]])]
            path = [s] + path + [n]; b.tube(path, r, 'cable', 10 if r > .2 else 8)
            b.t = (.12, .05, .045)
            for o in (-.5, .5): b.tube([V(*p) + V(o, 0, 1.15) for p in path], .025, 'cable', 3)
            b.t = None
            for p in (s, n): b.bar(p - V(0, .8 if p is n else -.8, -.2), p, 1.3, 1.3, 'cable', caps=True, n=10)
            for sp, a, k0 in ((-1, -Y5, 42), (0, -T, 88), (1, T, 42)):
                for k in range(1, k0):
                    if (k % 2 == 0) != (c == 'lower'): continue
                    y = a + k*H; z = cable(c, y); zb = deck(y) + DEP - .5
                    if c == 'lower' and sp == 0 and k == 44: b.box(*sorted((e*(XT + .3), e*(XC + .45))), y - 1.2, y + 1.2, z - .5, z + .45, 'truss'); continue   # clamped to the truss at midspan
                    count += 1
                    low = c == 'lower' and (40 <= k <= 48 if sp == 0 else k == (40 if sp > 0 else 2)); zb -= 6.2*low   # beside midspan and pier 5 the old cable is too near the top chord (photos 127, 128)
                    dz = cable(c, y + .5) - cable(c, y - .5); b.bar((e*XC, y - .45, z - .45*dz), (e*XC, y + .45, z + .45*dz), 2*r + .16, 2*r + .16, 'cable', n=8, caps=False)
                    fr = c == 'upper' and z - zb > 3.5; w, l = (.42, .22) if fr else (r, .17)   # the new cable's ropes spread at a frame, to pass the old cable on both sides
                    b.t = (.15, .055, .05)
                    for ox in (-1, 1):
                        for oy in (-1, 1):
                            q = V(e*XC + ox*w, y + oy*l, z - 2 if fr else z); b.bar((e*XC + ox*w, y + oy*l, zb), q, .065, .065, 'cable', (0, 1, 0))
                            if fr: b.bar(q, (e*XC + ox*r, y + oy*.15, z), .065, .065, 'cable', (0, 1, 0)); b.bar(q, q - V(0, 2*oy*l, 0) if ox > 0 else q - V(2*ox*w, 0, 0), .1, .1, 'cable')
                    b.t = None
                    if low: b.box(*sorted((e*(XT + .3), e*(XC + .5))), y - .5, y + .5, zb - .5, zb + .3, 'truss')
    return count

# ---- pier 7, anchor blocks, viaduct, south end ----
def ends(b):
    b.box(-7.8, 7.8, Y5 - 1, Y5 + 1, -3, 4.2, 'concrete')                                       # ties the two blocks of the north shore pier; the south one has none (photo 432)
    b.box(-14.4, 15.2, 1187.4, 1199.8, 0, 54.3, 'concrete'); b.box(-14.4, 15.2, 1187.4, 1190.3, 54.3, 56.6, 'concrete')   # wall with the seat of the railway girders
    b.box(12.3, 15.2, 1187.4, 1190.3, 56.6, 72.4, 'concrete'); b.box(-14.4, -11.5, 1187.4, 1190.3, 56.6, 72.4, 'concrete')     # the truss ends in a pocket between two fins
    b.box(5.1, 15.2, 1190.3, 1199.8, 54.3, 69.9, 'concrete'); b.box(-14.4, -4.3, 1190.3, 1199.8, 54.3, 69.9, 'concrete')       # behind it only a slot for the railway
    b.box(10.9, 15.2, 1190.3, 1199.8, 69.9, 72.4, 'concrete'); b.box(-14.4, -10.1, 1190.3, 1199.8, 69.9, 72.4, 'concrete')
    slab(b, 1189, 1199.8, 69.9, 71.2, 10.1); b.box(10.1, 10.9, 1189, 1199.8, 69.9, 71.2, 'concrete')
    if not b.detail:                                       # lift tower as dark glass with its frame, joints of the wall
        b.box(-21.3, -14.4, 1187.2, 1194.2, 0, 73.4, 'glass')
        for x, y in ((-21.35, 1187.15), (-21.35, 1194.25), (-17.6, 1187.1), (-17.6, 1194.3), (-19.5, 1187.1), (-21.4, 1190.7)): b.line((x, y, 0), (x, y, 73.4), .3, 'steel')
        for z in np.arange(4.9, 74, 4.9):
            for p, q in (((-21.35, 1187.1), (-17.6, 1187.1)), ((-21.35, 1194.3), (-17.6, 1194.3)), ((-21.4, 1187.15), (-21.4, 1194.25))): b.line((*p, z), (*q, z), .24, 'steel')
        for z in np.arange(6, 54, 6.04): [b.line((*p, z), (*q, z), .26, 'joint') for p, q in (((-14.4, 1187.3), (15.2, 1187.3)), ((15.3, 1187.4), (15.3, 1199.8)), ((-14.4, 1199.9), (15.2, 1199.9)), ((-14.5, 1194.3), (-14.5, 1199.8)))]
        for x, h, w in ((-12.6, 6, .5), (-11.7, 11, .9), (-6.2, 5, .4), (-1.4, 8, .7), (-.6, 4, .4), (5.2, 10, .8), (11.9, 5, .5), (13.4, 7, .7)):
            for k in (1, .6, .3): b.line((x, 1199.9, 54.2), (x, 1199.9, 54.2 - h*(1.3 - k)), w*k, 'worn')                      # rain marks
        for z in (6, 12, 18, 24): b.line((-37.2, 1253.5, z), (-22.9, 1254.5, z), .26, 'joint'); b.line((-37.2, 1253.3, z), (-33.5, 1209.8, z), .26, 'joint'); b.line((37.3, 1253.4, z), (23.5, 1254.4, z), .26, 'joint')
    if b.detail:
        x0, x1, y0, y1 = -21.3, -17.6, 1187.2, 1194.2; b.box(x0, x1, y0, y1, 0, 73.4, 'glass')   # lift tower: see-through glass on a steel frame, its half next to the wall dark sheet metal with small lights (photo 128)
        b.t = (.055, .068, .085); b.box(x1, -14.4, y0, y1, 0, 73.4, 'steel'); b.t = (.085, .11, .13)
        for px, py in ((x0, y0), (x0, y1), (x1 - .1, y0), (x1 - .1, y1), (x0, (y0 + y1)/2), ((x0 + x1)/2, y0), ((x0 + x1)/2, y1)): b.bar((px, py, 0), (px, py, 73.4), .17, .17, 'steel', (0, 1, 0))
        for z in np.arange(2.45, 74, 2.45):
            for p, q in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1))): b.bar((*p, z), (*q, z), .1, .13, 'steel')
        for px in (-20.5, -18.7):                                                         # the lift's own shaft and its landings
            for py in (1188.9, 1192.3): b.bar((px, py, 0), (px, py, 72.5), .2, .2, 'steel', (0, 1, 0))
        for z in np.arange(4.9, 72, 4.9): b.box(-20.5, -18.7, 1188.9, 1192.3, z - .12, z, 'steel')
        b.box(-20.4, -18.8, 1189, 1192.2, 52, 54.6, 'steel'); b.t = (.75, .78, .80)
        for i in range(46): b.add([(-16.9 + 1.5*(i % 2) + u, y0 - .02, 2.2 + 1.55*i + v) for u, v in ((-.09, -.09), (.09, -.09), (.09, .09), (-.09, .09))], [(0, 1, 2, 3)], 'steel')
        b.n += 1; b.t = (.30, .036, .026)
        b.box(-14.4, 15.2, 1186.0, 1187.4, 54.05, 54.2, 'tower'); railing(b, [(-14.4, 1187.3, 54.2), (-14.4, 1186.05, 54.2), (15.2, 1186.05, 54.2), (15.2, 1187.3, 54.2)])
        for x in np.linspace(-14.2, 15, 13): b.bar((x, 1186.1, 54.05), (x, 1187.4, 52.6), .18, .18, 'tower', (1, 0, 0)); b.bar((x, 1186.05, 53.95), (x, 1187.4, 53.95), .16, .2, 'tower')
        b.t = None
    b.box(-14.4, 15.2, 1186.6, 1187.4, 56.0, 56.6, 'tower')
    for e, out in ((1, [(23.6, 1254.2), (21.4, 1210.9), (33.3, 1210.2), (37.2, 1253.2)]), (-1, [(-23, 1254.3), (-37.1, 1253.3), (-33.4, 1209.8), (-21, 1210.8)])):
        q = lambda t: [V(*(V(*a) + (V(*c) - V(*a))*t)) for a, c in ((out[1], out[0]), (out[2], out[3]))] if e > 0 else [V(*(V(*a) + (V(*c) - V(*a))*t)) for a, c in ((out[2], out[1]), (out[3], out[0]))]
        s = [(0, 29), (.33, 29), (1, 21.5)]; R = []
        for t, z in s: a, c = q(t); R.append([(a[0], a[1], 0), (c[0], c[1], 0), (c[0], c[1], z), (a[0], a[1], z)])
        b.t = lambda p: (.80, .76, .68) if p[2] < 1 else (.93, .92, .89); b.loft([r[::-1] for r in R], 'concrete'); b.t = ROOF
        for u, v in zip(R, R[1:]): b.add([V(*p) + V(0, 0, .04) for p in (u[3], u[2], v[2], v[3])], [(0, 1, 2, 3) if e > 0 else (3, 2, 1, 0)], 'concrete')
        b.t = None; b.n += 1
    R = [[(-a, y, 0), (c, y, 0), (c, y, z), (-a, y, z)] for a, c, y, z in ((16.8, 17.5, 1194.3, 28.5), (16.9, 17.5, 1198, 28.5), (19, 19.6, 1234.8, 20.4))]; b.loft([r[::-1] for r in R], 'concrete'); b.t = ROOF; b.add([V(*p) + V(0, 0, .04) for p in (R[1][3], R[1][2], R[2][2], R[2][3])], [(0, 1, 2, 3)], 'concrete'); b.t = None; b.n += 1
    if b.detail:
        r = np.random.default_rng(17); b.t = lambda p: (.84, .81, .74) if round(p[2]) % 2 else (.72, .66, .55)
        def line(p, q, z): p, q = V(*p), V(*q); p, q = p + (q - p)*r.uniform(0, .3)*(r.random() < .6), q - (q - p)*r.uniform(0, .3)*(r.random() < .6); z += r.uniform(-.12, .12); b.add([(*p, z - .025), (*q, z - .025), (*q, z + .025), (*p, z + .025)], [(0, 1, 2, 3)], 'concrete'); b.n += 1
        for z in np.arange(3, 54, 3.02): line((-14.4, 1187.385), (15.2 if z > 28.5 else 17.48, 1187.385), z)
        for z in np.arange(57.4, 72, 3.02): line((12.3, 1187.385), (15.2, 1187.385), z); line((15.215, 1187.4), (15.215, 1199.8), z)
        for z in np.arange(30.2, 54, 3.02): line((15.215, 1187.4), (15.215, 1199.8), z)
        for z in np.arange(3, 28, 3.02): line((21.4, 1210.88), (33.3, 1210.18), z); line((-33.4, 1209.78), (-21, 1210.78), z)
        b.t = None
    b.box(15.2, 17.48, 1187.4, 1194.4, 0, 28.48, 'concrete')                                 # it runs on beside the wall to its river face; the lift tower stands there on the west
    for x0, x1, dz, m in ((-33, -11, -.4, 'concrete'), (11, 35, -.4, 'concrete')):    # south platform, falls gently like the laser ground
        b.loft([[(x0, y, 0), (x1, y, 0), (x1, y, z + dz), (x0, y, z + dz)][::-1] for y, z in ((-1160, 72.6), (-1089.5, 73.83))], m)
    for x0, x1, xe in ((-33, -11, -33), (11, 35, 34.65)):                                   # flat grey-brown roofs behind a raised edge, wall of panels towards the river (photos 48, 120)
        Z = lambda y: 72.6 + (y + 1160)*1.23/70.5 - .4
        b.t = ROOF; b.add([(x, y, Z(y) + .03) for x, y in ((x0, -1160), (x1, -1160), (x1, -1089.5), (x0, -1089.5))], [(0, 1, 2, 3)], 'concrete'); b.n += 1; b.t = None
        b.loft([[(xe, y, Z(y)), (xe + .35, y, Z(y)), (xe + .35, y, Z(y) + 1.1), (xe, y, Z(y) + 1.1)][::-1] for y in (-1160, -1089.5)], 'concrete'); b.box(x0, x1, -1089.85, -1089.5, 73.4, 74.55, 'concrete')
        for x in np.arange(x0 + 2.2, x1 - 1, 2.2 if b.detail else 4.4):
            if b.detail: b.t = (.62, .59, .53); b.add([(x + u, -1089.48, z) for u, z in ((.03, 45), (-.03, 45), (-.03, 74.5), (.03, 74.5))], [(0, 1, 2, 3)], 'concrete'); b.n += 1; b.t = None
            else: b.line((x, -1089.4, 50), (x, -1089.4, 74.5), .3, 'worn')
        for y in () if b.detail else np.arange(-1154, -1092, 7.5): b.line((x0 + .4, y, Z(y) + .08), (x1 - .4, y, Z(y) + .08), .3, 'joint')   # seams of the roof
    for x in (-10.25, -.22, .22, 10.25):                                                     # the guard rails of the bridge run on
        for z in (.38, .74): b.bar((x, -1160, 72.6 + z), (x, -1089.5, 73.83 + z), .07, .26, 'steel')
        for y in np.arange(-1159, -1090, 4.6) if b.detail else (): b.bar((x, y, 72.6 + (y + 1160)*1.23/70.5), (x, y, 73.45 + (y + 1160)*1.23/70.5), .15, .15, 'steel', (0, 1, 0))
    if True:                                               # scrawls on the blocks of the south shore pier (photo 432), no letters
        r = np.random.default_rng(23)
        for x0, x1, dark, pale in ((8.6, 14.6, (.03, .03, .035), (.62, .60, .52)), (-15, -9.4, (.035, .06, .09), (.30, .42, .50))):
            wall = lambda q, lift: b.add([(x, -Y5 + 4.02 + lift, z) for x, z in q], [tuple(range(len(q)))], 'concrete' if b.detail or lift else 'grate'); X = np.linspace(x0, x1, 6); forms = []
            for i, x in enumerate(X):                      # bulging letters that lean and run into each other, first all outlines, then the fillings
                w, h, up, lean = r.uniform(.62, .95), r.uniform(.75, 1.35), r.uniform(2.5, 3.0), r.uniform(.05, .45); s = r.uniform(.62, 1.12, 11); s[r.integers(0, 11, 2)] = (1.4, .42)
                forms.append([(x + w*c*math.cos(a) + lean*h*c*math.sin(a), up + h*c*math.sin(a)) for c, a in zip(s, -np.arange(11)*math.tau/11 + r.uniform(0, .5))])
            b.t = dark; [wall(q, 0) for q in forms]
            for n, q in enumerate(forms): b.t = tuple(np.array(pale)*(.7 + .5*(n % 3)/2)); m = np.mean(q, 0); wall([tuple(m + (np.array(p) - m)*(.66, .74) + (.07, .06)) for p in q], .012)
            b.t = dark
            for q in ([(x0 + .3, 1.25), (x0 + 1.4, 1.5), (x0 + 1.1, 1.05), (x0 + 2.6, 1.42), (x0 + 3.9, 1.2)], [(x1 - 2.1, 4.6), (x1 - 1.5, 5.3), (x1 - 1.3, 4.5), (x1 - .7, 5.2), (x1 - .5, 4.7)]):    # quick strokes beside them
                for p, c in zip(q, q[1:]): d = np.subtract(c, p)/math.dist(p, c)*.045; g = (-d[1], d[0]); wall([(p[0] + g[0], p[1] + g[1]), (c[0] + g[0], c[1] + g[1]), (c[0] - g[0], c[1] - g[1]), (p[0] - g[0], p[1] - g[1])], .006) if b.detail else None
            b.n += 1
        b.t = None
    b.loft([[(-11, y, 0), (11, y, 0), (11, y, z - .5), (-11, y, z - .5)][::-1] for y, z in ((-1160, 72.6), (-1089.5, 73.83))], 'concrete'); slab(b, -1160, -1089.5, 72.3, 72.6, 10.9, 73.83)

d_, r_ = lambda d: V(d[0], d[1], 0), lambda d: V(d[1], -d[0], 0)
def spline(P, per):
    """Catmull-Rom through P, `per` steps between two points; gives points and unit directions."""
    P = np.array(P, float); Q = np.vstack([2*P[0] - P[1], P, 2*P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, c, d, e = Q[i - 1:i + 3]; k = range(per + (i == len(Q) - 3))
        for j in k: t = j/per; out.append(.5*(2*c + (d - a)*t + (2*a - 5*c + 4*d - e)*t*t + (3*c - a - 3*d + e)*t**3))
    out = np.array(out); g = np.gradient(out[:, :2], axis=0); return out, g/np.linalg.norm(g, axis=1)[:, None]
def viaduct(b, per=12):
    P, D = spline([(x, y, z) for (x, y), z in zip(PIERS, VROAD)], per); R = np.stack([D[:, 1], -D[:, 0]], 1)
    at = lambda i, x, z: (P[i, 0] + R[i, 0]*x, P[i, 1] + R[i, 1]*x, P[i, 2] + z)
    rings = []
    for i in range(len(P)):
        t = 1 - abs((i % per)/per*2 - 1); k = (1 - t)**1.9; d, w = 1.4 + 2.7*k, .9 + 4.1*k   # t: 0 at a pier, 1 at midspan
        half = [(9.95, 0), (9.95, -.45), (9.6, -.55), (9.6, -d), (9.6 - w, -d), (9.6 - w - .4, -.6)]
        rings.append([at(i, x, z) for x, z in half] [::-1] + [at(i, -x, z) for x, z in half])
    b.t = (lambda p: tuple(np.array((1, .985, .95))*(.90 + .10*math.sin(p[0]*.9 + p[1]*.6 + p[2])))) if b.detail else None; b.loft([r[::-1] for r in rings], 'concrete')
    if b.detail:
        b.t = (.50, .47, .41)
        for i in range(1, len(P), 3):                                                      # joints of the girder, every quarter span
            k = (i % per)/per; d = 1.4 + 2.7*abs(2*k - 1)**1.9
            for e in (-1, 1): b.add([V(*at(i, e*x, z)) + g*d_(D[i]) for g, x, z in ((-.03, 9.62, -.6), (.03, 9.62, -.6), (.03, 9.62, -d + .03), (-.03, 9.62, -d + .03))], [(0, 1, 2, 3)[::e]], 'concrete'); b.n += 1
        r = np.random.default_rng(8)
        def drip(p, u, h, w):                                                              # brown water mark, fading downwards (photos 131, 307)
            z0 = p[2]; b.t = lambda q: tuple(np.array((.95, .93, .88))*(1 - (a := np.clip(1 - (z0 - q[2])/h, 0, 1)*.75)) + np.array((.42, .34, .23))*a); b.add([p - u*w, p + u*w, p + u*w*.35 - V(0, 0, h), p - u*w*.35 - V(0, 0, h)], [(0, 1, 2, 3)], 'concrete'); b.n += 1
        for i in range(1, len(P), 3):
            d = 1.4 + 2.7*abs(2*((i % per)/per) - 1)**1.9
            for e in (-1, 1): drip(V(*at(i, e*9.63, -.6)) + d_(D[i])*r.uniform(-.25, .25), d_(D[i]), min(d - .7, r.uniform(.8, 3)), r.uniform(.08, .2))
        for n in range(1, len(PIERS) - 1):
            i = n*per
            for e in (-1, 1):
                for y in (-1.9, .3, 1.7): drip(V(*at(i, e*9.64, -.6)) + d_(D[i])*(y + r.uniform(-.4, .4)), d_(D[i]), r.uniform(2.2, 3.4), r.uniform(.1, .28))   # above the columns
                if n != 10:
                    for x in (-3.2, .5, 3): drip(V(*at(i, x + r.uniform(-.8, .8), -16.2)) + d_(D[i])*e*1.73, r_(D[i]), r.uniform(1.5, 4), r.uniform(.12, .35))          # on the beam under the railway
    b.t = None
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))])/23.02
    b.add([at(i, x, .02) for i in range(len(P)) for x in (-9.3, 9.3)], [(2*i, 2*i + 1, 2*i + 3, 2*i + 2) for i in range(len(P) - 1)], 'vroad', uv=[(u, s[i]) for i in range(len(P)) for u in (0, 1)])
    for e in (-1, 1):
        for z in (.36, .7, 1.05, 2.1): b.tube([at(i, e*9.8, z) for i in range(0, len(P), 1 if b.detail else 3)], .05, 'rail', 3)
        if not b.detail:
            for i in range(0, len(P) - 3, 3): b.line(at(i, e*9.8, 1.58), at(i + 3, e*9.8, 1.58), .5, 'net')                              # the dark net in the railing (photo 131), joints of the girder
            for i in range(1, len(P), 3): k = (i % per)/per; b.line(at(i, e*9.7, -.6), at(i, e*9.7, -1.4 - 2.7*abs(2*k - 1)**1.9), .14, 'joint')
            for i in range(per, len(P) - 1, per): b.line(at(i, e*9.7, -.6), at(i, e*9.7, -3.4), .5, 'worn')              # rain marks above the columns
        for i in range(len(P) - 1):
            for j in range(3): p = V(*at(i, e*9.8, 0)); q = V(*at(i + 1, e*9.8, 0)); c = p + (q - p)*j/3; b.bar(c, c + V(0, 0, 2.1), .07, .07, 'rail', (0, 1, 0))
        if b.detail: b.t = (.030, .028, .052); b.add([at(i, e*9.8, z) for i in range(len(P)) for z in (1.08, 2.08)], [(2*i, 2*i + 2, 2*i + 3, 2*i + 1) for i in range(len(P) - 1)], 'grate', uv=[(u, 10*s[i]) for i in range(len(P)) for u in (.86, .99)]); b.t = None; b.n += 1
    for n in range(1, len(PIERS) - 1):                                     # columns and the beam that carries the railway
        i = n*per; d, r = V(*D[i], 0), V(*R[i], 0); c = V(*P[i, :2], 0); z = P[i, 2]; g = VGROUND[n] - 3
        inner = 0 if n == 10 else 4.6                                     # pier 17 is one wall
        for e in ((1,) if n == 10 else (-1, 1)):
            q = [c + r*x + d*y for x, y in ((e*inner if inner else -9.6, -2.7), (e*9.6, -2.7), (e*9.6, 2.7), (e*inner if inner else -9.6, 2.7))]; q = q if e > 0 else q[::-1]
            top = z - 3.9 if inner else z - 16.2; b.t = lambda p, g=g: tuple(np.interp(p[2] - g - 3, (0, 7), (.74, 1))*np.array((1, .99, .95)))     # splash and dust near the ground
            b.loft([[p + V(0, 0, h) for p in q] for h in ((g, g + 10, top) if b.detail and top > g + 12 else (g, top))], 'concrete'); b.t = None
            if not inner: mirror(lambda s: b.loft([[p + V(0, 0, h) for p in ([c + r*x + d*y for x, y in ((s*4.6, -2.7), (s*9.6, -2.7), (s*9.6, 2.7), (s*4.6, 2.7))][::s])] for h in (z - 16.2, z - 3.9)], 'concrete'))
        if inner: b.bar(c - r*4.65 + V(0, 0, z - 2.5), c + r*4.65 + V(0, 0, z - 2.5), 1.2, 2.9, 'concrete'); b.bar(c - r*4.6 + V(0, 0, z - 18.9), c + r*4.6 + V(0, 0, z - 18.9), 3.4, 5.5, 'concrete')
    for i in range(per//2, len(P), per): b.bar(at(i, -8.2, -.9), at(i, 8.2, -.9), .6, 1.0, 'concrete')
    sec = ((-.5, -.5), (-.5, .5), (.5, .5), (.5, -.5))
    for x, z, w in ((x, z, w) for x, w in ((-9.25, .08), (-.22, .06), (.22, .06), (9.25, .08)) for z in (.38, .74)): b.loft([[at(i, x + w*a, z + .26*c) for a, c in sec] for i in range(len(P))], 'steel')   # guard rails
    for i in range(len(P)):
        for x in (-9.33, 0, 9.33): b.bar(at(i, x, 0), at(i, x, .85), .15, .15, 'steel', (0, 1, 0))
    last = round(151*per/12)                                                          # there the hill reaches the railway (laser ground 36 to 44 m between points 150 and 153)
    d, r0 = V(*D[last], 0), V(*R[last], 0); c = V(*P[last]); wall = lambda x0, x1, z0, z1: b.loft([[c + r0*x + d*y + V(0, 0, z) for x, y in ((x0, -.4), (x1, -.4), (x1, 9), (x0, 9))] for z in (z0, z1)], 'concrete')
    wall(-6.2, -5, -22, -4.4); wall(5, 6.2, -22, -4.4); wall(-5, 5, -22, -16.1); wall(-5, 5, -5.2, -4.4)   # tunnel mouth, estimated
    for x, z, w, h, m in ((-2.5, -13.85, .75, 4.4, 'truss'), (2.5, -13.85, .75, 4.4, 'truss'), (0, -11.35, 8.6, .4, 'steel'), *((e*4.3, -10.4, .25, 2.2, 'panel') for e in (-1, 1)), *((e*4.48, -11.85, .13, .34, 'steel') for e in (-1, 1) if b.detail), *((e*4.5, -11.38, .16, .42, 'truss') for e in (-1, 1) if b.detail), *((e*1.95, z, w, w, 'steel') for e in (-1, 1) for z, w in ((-5.7, .03), (-4.9, .04)) if b.detail),
                       *((s*1.95 + g, -11.05, .08, .17, 'steel') for s in (-1, 1) for g in (-.87, .87))):
        drop = lambda i: -.78*max(0, 1 - i/per)**2     # comes down to the truss rail over the first span
        y0 = 1190.4 if h == 4.4 else 1189.0; R0 = [(PIERS[0][0] + x + w*a, y0, VROAD[0] + z + h*c - .78) for a, c in sec]
        stain = lambda c, lo, seed: (lambda p: tuple(np.array(c)*(lo + (1 - lo)*(.5 + .5*math.sin(p[1]*1.7 + p[2]*2.3 + seed)))))                              # faded and dirty stretches
        b.t = {('steel', .34): stain((.74, .73, .69), .42, 1), ('steel', .17): RUST, ('truss', 4.4): stain((.44, .135, .11), .55, 0), ('panel', 2.2): stain((.66, .34, .25), .72, 2), ('truss', .42): (.27, .034, .026)}.get((m, h)); b.loft([R0] + [[at(i, x + w*a, z + h*c + drop(i)) for a, c in sec] for i in range(last + 1)], m); b.t = None
    if b.detail:
        for i in range(per//2, last, per//2):                                              # masts of the overhead line behind the noise wall, each on a box (photo 131)
            if i % per:
                for e in (-1, 1): q = lambda x, z: at(i, e*x, z + drop(i)); b.bar(q(5.0, -10.75), V(*q(5.0, -10.75)) + 3.2*d_(D[i]), 1.3, 1.9, 'panel', caps=True); b.t = LAMP; b.bar(q(4.75, -10.4), q(4.75, -4.3), .16, .16, 'steel', r_(D[i])); b.bar(q(4.75, -4.9), q(1.9, -4.9), .07, .07, 'steel'); b.bar(q(4.75, -5.6), q(1.9, -5.65), .06, .06, 'steel'); b.t = None
        cradle(b, lambda x, y, z: V(*at(6*per + 4, x, z)) + y*d_(D[6*per + 4]), 11.2, -3.4)  # inspection platform under the road (photo 131)
        for e in (-1, 1): lattice(b, lambda t, y, z, e=e: V(*at(6*per + 4, e*(10.75 + z), -3.4 + 4.2*t)) + y*d_(D[6*per + 4]), -.45, .45, 1.6, 6, .11, 'tower', (.34, .040, .024))
        b.t = (.34, .10, .075)
        for i in range(0, last + 1, per):                                                    # stiffeners of the railway girder beside the piers
            for k in (i - 1, i + 1):
                if 0 < k < last: mirror(lambda e: b.bar(at(k, e*2.95, -15.9 + drop(k)), at(k, e*2.95, -11.8 + drop(k)), .2, .3, 'truss', r_(D[k])))
        b.t = (.25, .04, .03)
        for i in range(last):                                                                # struts under the noise wall (photo 131)
            for t in (.25, .75): mirror(lambda e: b.bar(V(*at(i, e*2.9, -12.6 + drop(i)))*(1 - t) + V(*at(i + 1, e*2.9, -12.6 + drop(i + 1)))*t, V(*at(i, e*4.6, -11.35 + drop(i)))*(1 - t) + V(*at(i + 1, e*4.6, -11.35 + drop(i + 1)))*t, .1, .14, 'rail', n=3))
        b.t = None
    for i in range(last): z, zn = drop(i) - 15.8, drop(i + 1) - 15.8; b.bar(at(i, -2.2, z), at(i + 1, 2.2, zn), .3, .25); b.bar(at(i, 2.2, z - .03), at(i + 1, -2.2, zn - .03), .3, .25); b.bar(at(i, -2.2, z), at(i, 2.2, z), .3, .25)

# ---- lamps, gantries, stairs, platforms ----
def lamp(b, tint):
    """Post outside the railing, two bent arms over the road (photos 148, 191); arms towards -x."""
    b.t = tint; f = lambda h, r: [(r*math.cos(a), r*math.sin(a), h) for a in np.arange(6)*math.pi/3]; b.loft([f(-.6, .12), f(9.6, .07)], 'rail', (False, True), True); b.box(-.17, .17, -.17, .17, -.5, .35, 'rail')
    b.tube([(-x, 0, 9.5 + 1.25*math.sin(min(x/3.5, 1)*1.45)) for x in (0, .5, 1.1, 1.9, 2.8, 3.7)], .045, 'rail', 4, (0, 1, 0)); b.tube([(0, 0, 8.3), (-.7, 0, 9.0), (-1.5, 0, 9.85), (-2.3, 0, 10.5)], .035, 'rail', 4, (0, 1, 0)); b.bar((-.55, 0, 8.86), (-.55, 0, 10.0), .05, .05, 'rail', (0, 1, 0))
    b.t = WHITE; b.loft([[(-x, y*w, 10.72 + .12*(x - 3.6)/.95 + z*t) for y, z in ((-.17, -.06), (-.12, .07), (.12, .07), (.17, -.06))][::-1] for x, w, t in ((3.6, .5, .7), (3.9, 1, 1), (4.55, .8, .6))], 'steel'); b.t = None
def lattice(b, at, z0, z1, w, n, a, mat, tint):
    """Girder of four rods w wide between z0 and z1 with zigzags; at(t, y, z) places it, t from 0 to 1."""
    b.t = tint
    for y in (-w/2, w/2):
        for z in (z0, z1): b.bar(at(0, y, z), at(1, y, z), a, a, mat, at(0, 1, 0) - at(0, 0, 0))
        for i in range(n): b.bar(at(i/n, y, z0 if i % 2 else z1), at((i + 1)/n, y, z1 if i % 2 else z0), a*.6, a*.6, mat, at(0, 1, 0) - at(0, 0, 0))
    for z in (z0, z1):
        for i in range(n + 1): b.bar(at(i/n, -w/2, z), at(i/n, w/2, z), a*.6, a*.6, mat)
    b.t = None
def gantry(b, board=0):
    """Portal over all lanes, 0 = road level: a dark lane signal over each lane (photo 127) or one switched-off board (photo 128). No writing."""
    for e in (-1, 1): lattice(b, lambda t, y, z, e=e: V(e*(11.75 + z), y, -.9 + 7.5*t), -.2, .2, .4, 12, .09, 'steel', (.42, .41, .32))
    lattice(b, lambda t, y, z: V(-11.75 + 23.5*t, y, z), 6.0, 6.6, .5, 26, .09, 'steel', (.42, .41, .32)); b.t = (.025, .026, .028)
    if board: b.box(1.6, 9.2, -.55, -.3, 5.3, 7.3, 'steel'); b.t = LAMP; b.box(1.5, 9.3, -.29, -.2, 5.2, 7.4, 'steel')
    else:
        for x in (-8.3, -5.2, -2.1, 2.1, 5.2, 8.3): b.box(x - .36, x + .36, -.33, .33, 5.93, 6.62, 'steel')
    b.t = None
def stairs(b):
    """Steel stairs outside the truss from the railing (0 = road level) down to a landing halfway, running along +y."""
    b.t = (.44, .40, .34); lo, hi = V(12.0, 0, -6.6), V(12.0, 8.6, .1)
    for x in (-.45, .45):
        for z, w in ((0, .26), (1.0, .07), (.55, .05)): b.bar(lo + V(x, 0, z), hi + V(x, 0, z), .06, w, 'steel')
        for t in (0, .25, .5, .75, 1): c = lo + (hi - lo)*t + V(x, 0, 0); b.bar(c, c + V(0, 0, 1), .05, .05, 'steel', (0, 1, 0))
    for i in range(1, 26): c = lo + (hi - lo)*i/26; b.box(11.57, 12.43, c[1] - .13, c[1] + .13, c[2] - .02, c[2] + .02, 'steel')
    for (y0, y1, z) in ((-2.2, 0, -6.6), (8.6, 10.2, .1)):
        b.box(11.0, 12.5, y0, y1, z - .15, z, 'steel'); railing(b, [(12.45, y0, z), (12.45, y1, z)], 'steel'); m = y0 if z < 0 else y1; railing(b, [(11.0, m, z), (12.45, m, z)], 'steel')
    b.bar((11.1, -1.9, -6.7), (11.1, -1.9, -11.9), .1, .1, 'steel', (0, 1, 0)); b.bar((12.3, -1.9, -6.7), (11.1, -1.9, -9.6), .1, .1, 'steel', (0, 1, 0)); b.t = None
def cradle(b, at, half=13.4, z=-2.6):
    """Red travelling platform for the painters under the deck; at(x, y, z)."""
    red = (.36, .042, .026); lattice(b, lambda t, y, h: at(-half + 2*half*t, y, h), z - 2, z, 2.6, 18, .15, 'tower', red); b.t = (.26, .055, .036); q = [at(x, y, z + .05) for x, y in ((-half, -1.4), (half, -1.4), (half, 1.4), (-half, 1.4))]
    b.add([at(x, y, z - h) for y in (-1.25, 1.25) for x, h in ((-half, .4), (half, .4), (half, .1), (-half, .1))], [(0, 1, 2, 3), (7, 6, 5, 4)], 'truss'); b.n += 1
    b.add(q + [p - V(0, 0, .06) for p in q], [(0, 1, 2, 3), (7, 6, 5, 4)], 'truss'); b.n += 1; b.t = red
    for y in (-1.35, 1.35):
        for h in (.5, 1.15): b.bar(at(-half, y, z + h), at(half, y, z + h), .09, .09, 'tower')
        for i in range(15): x = -half + 2*half*i/14; b.bar(at(x, y, z), at(x, y, z + 1.15), .09, .09, 'tower', (0, 1, 0))
    if half > 12:
        for x in (-10.9, 10.9):
            for y in (-1.2, 1.2): b.bar(at(x, y, z), at(x, y*.3, -.4), .18, .18, 'tower', (0, 1, 0))
        b.t = (.55, .30, .02); b.loft([[at(x, y, z + h) for x, y in ((5.6, -.6), (7.4, -.6), (7.4, .6), (5.6, .6))] for h in (.05, 1.0)], 'steel'); b.t = (.40, .37, .32); b.loft([[at(x, y, z + h) for x, y in ((-3, -.5), (-1.4, -.5), (-1.4, .5), (-3, .5))] for h in (.05, .9)], 'steel')
    b.t = None

def fittings():
    """Where they stand: lamps on the bridge and on the viaduct, gantries, the one with a board, stairs, platforms."""
    top = lambda y: deck(y) + ROAD; ys = [(3*k + .5)*H for k in range(-32, 35) if -1085 < (3*k + .5)*H < 1183]; turned = lambda e: math.pi*(e < 0); P, D = spline([(x, y, z) for (x, y), z in zip(PIERS, VROAD)], 12)
    return ([(e*11.35, y, top(y), 0, turned(e)) for y in ys for e in (-1, 1)], [(P[i][0] + e*D[i][1]*9.78, P[i][1] - e*D[i][0]*9.78, P[i][2], 0, math.atan2(-D[i][0], D[i][1]) + turned(e)) for i in range(3, len(P), 6) for e in (-1, 1)],
        [(0, y, top(y), 0, 0) for y in (-214, 214, T + 38, -T - 38)], [(0, 1186.6, top(1186.6), 0, 0)],
        [(0, y, top(y), 0, 0) for y in (150, T - 29, -T + 29, 1160)] + [(0, y, top(y), 0, math.pi) for y in (-150, T - 20, -T + 38)], [(0, y, deck(y), 0, 0) for y in (-T + 60, T + 7, T + 112, Y5 + 8.5, Y7 - 50)])

# ---- put it together ----
def light(m):
    """Second texture coordinates for the baked light of the big solid shapes. The truss, cables and fittings are strips thinner than a pixel: none."""
    o = next(o for o in bpy.data.objects if o.data == m); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); m.uv_layers.active = m.uv_layers.new(name='lightmap')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.001, correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT'); m.uv_layers.active = m.uv_layers['UVMap']; m.uv_layers['UVMap'].active_render = True
def slim(path):
    """Vertex colours as bytes instead of floats: 2.5 MB less."""
    d = path.read_bytes(); n = struct.unpack('<I', d[12:16])[0]; g = json.loads(d[20:20 + n]); data = d[28 + n:]; col = {p['attributes']['COLOR_0'] for m in g['meshes'] for p in m['primitives']}; out = b''
    of = {g['accessors'][a]['bufferView']: a for a in col}; assert len(of) == len(col)
    for i, w in enumerate(g['bufferViews']):
        raw = data[w['byteOffset']:w['byteOffset'] + w['byteLength']]
        if i in of:
            a = g['accessors'][of[i]]; assert a['componentType'] == 5126 and not a.get('byteOffset') and 'byteStride' not in w; c = np.frombuffer(raw, '<f4').reshape(a['count'], -1)
            c = np.hstack([c[:, :3], np.ones((len(c), 1))]); raw = np.round(np.clip(c, 0, 1)*255).astype(np.uint8).tobytes(); a.update(componentType=5121, type='VEC4', normalized=True); a.pop('min', 0); a.pop('max', 0)
        w['byteOffset'], w['byteLength'] = len(out), len(raw); out += raw + bytes(-len(raw) % 4)
    g['buffers'][0]['byteLength'] = len(out); j = json.dumps(g, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(out)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(out), b'BIN\0') + out)
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    tex.make()
    for k in sorted({m[0] for m in paint.MAT.values()}): paint.material(k)
    col = bpy.data.collections.new('bridge'); bpy.context.scene.collection.children.link(col); tris = {}
    def make(name, fn, places=((0, 0, 0, 0, 0),), *a, seed=0, only=None):
        b = B(); b.only = only; r = fn(b, *a); m = b.mesh(name, seed); t = sum(len(f) - 2 for f in b.f); tris[name] = (t, len(places))
        for i, (x, y, z, tilt, turn) in enumerate(places):
            o = bpy.data.objects.new(f'{name}{i or ""}', m); o.location = (x, y, z); o.rotation_euler = (tilt, 0, turn); col.objects.link(o)
        return r
    at = lambda y, L: (0, y, deck(y), math.atan2(deck(y + L) - deck(y), L), 0)
    back = lambda y, L: (0, y, deck(y), math.atan2(deck(y - L) - deck(y), L), math.pi)   # turned round, runs towards -y
    every = [at(-Y5 + 2*H*i, 2*H) for i in range(21)] + [at(-T + 2*H*i, 2*H) for i in range(44)] + [at(T + 2*H*i, 2*H) for i in range(21)]; pick = np.random.default_rng(4).permutation(np.arange(86) % 4)
    for j in range(4): make('panel_' + 'abcd'[j], truss, [p for p, k in zip(every, pick) if k == j], 2, H, seed=j)            # four with different wear, so that the pattern does not repeat
    make('end_span_5', truss, [at(Y5, 99.6)], 9, HB, False, 0, 1); make('end_span_7', truss, [back(Y7, 99.6)], 9, HB, False); make('end_span_south', truss, [back(-Y5, 99.6)], 9, HB, False, 1, 1)
    solid = set(MATS) - {'bolt'}
    for name, fn, ys in (('tower', tower, (T, -T)), ('pier5', pier5, (Y5, -Y5)), ('pier6', pier6, (Y6,))): make(name, fn, [(0, y, 0, 0, 0) for y in ys], only=solid); make(name + '_bolts', fn, [(0, y, 0, 0, 0) for y in ys], only={'bolt'})
    hang = make('cables', cables); make('ends', ends); thin = {'rail', 'steel', 'grate'}; make('viaduct', viaduct, only=set(MATS) - thin); make('viaduct_rails', viaduct, only=thin)
    lamps, along, gates, board, steps, below = fittings(); make('lamp', lamp, lamps, (.30, .115, .09)); make('lamp_viaduct', lamp, along, (.23, .22, .215)); make('gantry', gantry, gates); make('gantry_board', gantry, board, 1)
    make('stairs', stairs, steps); make('platform', lambda b: cradle(b, V, z=-3.2), below)
    total = sum(t*n for t, n in tris.values()); print('TRIANGLES', tris, 'drawn', total)
    assert abs(T*2 - 1012.88) < .01 and abs(Y5 - T - 483.4) < .1 and 41.9 < (Y5 - T)/H < 42.1 and hang == 336, hang
    assert 70 <= deck(0) - .62 <= 74 and abs(deck(Y7) + ROAD - 71.2) < .15 and total <= 400000, total   # published clearance, laser road level, contract
    for k in ('tower', 'pier5', 'pier6', 'ends', 'viaduct'): light(bpy.data.meshes[k])
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'part.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(HERE/'part.glb'), export_format='GLB', export_yup=True, use_active_scene=True, export_image_format='AUTO', export_vertex_color='MATERIAL', export_all_vertex_colors=False)
    slim(HERE/'part.glb'); print('GLB MB', round((HERE/'part.glb').stat().st_size/1e6, 2))

if __name__ == '__main__': build()
