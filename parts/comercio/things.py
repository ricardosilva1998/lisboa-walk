# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What stands on the floor and is only drawn near the eye: tram rails, stone drums and pillars, corner posts of the river terrace, masts, lamps. floor.py calls it and writes cache/things.npz.
Places: OpenStreetMap, and photo 618 with its camera solved (3.5 px). Heights from the same photo. The five-lantern lamps are plain stand-ins until parts/props has the real one (LAMPS = False then)."""
import json, math, numpy as np, shapely
from shapely.geometry import LineString, Point
import floor as F
from geo_ import Mesh, tris
TRAM = ('w440216931', 'w440216919', 'w674709334', 'w689203547', 'w689383258', 'w1589189476'); GAUGE = .90; LAMPS = False
BLOCKS = [L[0][0] for t, L in F.D.values() if t.get('barrier') == 'block' and F.OUT.contains(Point(L[0][0]))]
LAMP = [(54.7, -769.3), (-7.5, -768.4), (55.6, -715.0), (-6.5, -714.1)]                       # on crossings of the white bands
MAST = [(37.87, -808.9), (6.84, -808.8)]; POST = [(77.8, -813.6), (53.35, -813.45), (-9.06, -813.3), (-33.46, -812.95)]
BALL = [(45.2, -824.5), (37.35, -824.5), (6.55, -824.1), (-.75, -824.05), (36.11, -848.0), (7.3, -847.25)]; LOW = [(31.45, -842.08), (11.65, -841.97)]     # corner posts with a stone ball; low blocks with a lamp
deck = lambda y: -7.25 if y > -833 else -7.42
def on(m, p):
    """Height of the finished floor under the points p, not of the laser: its triangles are flat between corners 9 m apart."""
    T = np.array([[m.v[i] for i in f] for f in m.f if len(f) == 3]); a, b, c = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; d = b[:, 0] * c[:, 1] - c[:, 0] * b[:, 1]; ok = abs(d) > 1e-6; a, b, c, d = a[ok], b[ok], c[ok], d[ok]; out = []
    for x, y in p: u, v = x - a[:, 0], y - a[:, 1]; s = (u * c[:, 1] - c[:, 0] * v) / d; t = (b[:, 0] * v - u * b[:, 1]) / d; i = (s > -1e-4) & (t > -1e-4) & (s + t < 1.0001); out.append((a[i, 2] + s[i] * b[i, 2] + t[i] * c[i, 2]).max() if i.any() else np.nan)
    return np.array(out)
def turned(m, x, y, z, prof, mat, k=16, turn=0., smooth=True):
    """Body of revolution [(radius, height)...] from bottom to top; k = 4 with turn 45 degrees gives square posts."""
    a = np.linspace(0, math.tau, k + 1)[:-1] + math.radians(turn); g = 1 / math.cos(math.pi / k) if k < 7 else 1; n = len(prof); m.add([(x + r * g * math.cos(t), y + r * g * math.sin(t), z + h) for r, h in prof for t in a], [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(n - 1) for j in range(k)], mat, smooth); r, h = prof[-1]; m.add([(x + r * g * math.cos(t), y + r * g * math.sin(t), z + h) for t in a], [list(range(k))], mat)          # the lid has its own corners, or it shades like a ball
def tube(m, p, r, mat, k=6):
    """Round bar along a line of points."""
    p = np.array(p, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; u = np.cross(t, [0, 0, 1.]); u[np.linalg.norm(u, axis=1) < .05] = [1, 0, 0]; u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(u, t); a = np.linspace(0, math.tau, k + 1)[:-1]; m.add([(*(q + r * (math.cos(s) * e - math.sin(s) * f)),) for q, e, f in zip(p, u, w) for s in a], [[i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k][::-1] for i in range(len(p) - 1) for j in range(k)], mat, True)
def lantern(m, x, y, z):
    turned(m, x, y, z, [(.05, -.10), (.13, 0), (.15, .03)], 'post', 6, smooth=False); turned(m, x, y, z, [(.14, .03), (.24, .52)], 'lamp', 6, smooth=False); turned(m, x, y, z, [(.24, .52), (.28, .55), (.17, .70), (.07, .76), (.08, .82), (.02, .95)], 'post', 6, smooth=False)
def lamp(m, x, y, z):
    turned(m, x, y, z, [(.36, -.1), (.36, .12), (.29, .16), (.27, .55), (.30, .62), (.20, .74), (.17, 1.35), (.20, 1.42), (.115, 1.52), (.085, 5.5), (.13, 5.56), (.07, 5.70), (.06, 6.9), (.10, 6.95), (.05, 7.05), (.05, 7.45)], 'post', 12); lantern(m, x, y, z + 7.5)
    for k in range(4): a = k * math.pi / 2 + .02; s = np.linspace(0, 1, 9); r = .06 + .80 * s; h = 6.05 - .30 * np.sin(s * math.pi) + .55 * s ** 2; tube(m, [(x + math.cos(a) * i, y + math.sin(a) * i, z + j) for i, j in zip(r, h)], .025, 'post', 5); lantern(m, x + math.cos(a) * .86, y + math.sin(a) * .86, z + 6.72)
def things(floor):
    m = Mesh(); C = [p for i, p in enumerate(json.loads((F.HERE / 'data/crossings.json').read_text())) if (i * 7) % 5 < 3]          # iron covers where bands cross, on most of them (photo 618); which ones is a guess
    for (x, y), z in zip(C, on(floor, C)):
        if np.isfinite(z): m.add([(x + a * .30, y + b * .27, z + .006) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], [[0, 1, 2, 3]], 'groove')
    for k in TRAM:
        if k not in F.D: continue
        way = LineString(F.D[k][1][0]).intersection(F.OUT.buffer(-.2)).difference(F.SOLID_)
        for l in getattr(way, 'geoms', [way]):
            if l.length < 2: continue
            c = np.array(l.segmentize(1.5).coords); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
            for s in (1, -1):
                for e0, e1, mat, up in ((GAUGE / 2, GAUGE / 2 + .055, 'rail', .006), (GAUGE / 2 - .042, GAUGE / 2, 'groove', .005)):
                    a, b = c + n * s * e0, c + n * s * e1; za, zb = on(floor, a) + up, on(floor, b) + up; k_ = len(c); f = [[i, i + 1, i + 1 + k_, i + k_] for i in range(k_ - 1) if np.isfinite([*za[i:i + 2], *zb[i:i + 2]]).all()]; m.add([*np.c_[a, np.nan_to_num(za)].tolist(), *np.c_[b, np.nan_to_num(zb)].tolist()], [q if s > 0 else q[::-1] for q in f], mat)
    n = np.array([np.cross(np.subtract(m.v[q[1]], m.v[q[0]]), np.subtract(m.v[q[2]], m.v[q[0]]))[2] for q in m.f]); assert (n > 0).all(), 'rails look down'
    for (x, y), z in zip(BLOCKS, on(floor, BLOCKS)): turned(m, x, y, z, [(.255, -.1), (.25, .47), (.235, .50), (.20, .515)] if y > -820 else [(.215, -.1), (.20, .98), (.18, 1.05), (.10, 1.10)], 'block', 20)
    for x, y in BALL: z = deck(y); turned(m, x, y, z, [(.40, -.6), (.40, .18), (.35, .22), (.35, 1.02), (.42, 1.08), (.42, 1.20), (.30, 1.26)], 'block', 4, 45, False); turned(m, x, y, z, [(.17, 1.25), (.11, 1.34), (.13, 1.40), (.22, 1.47), (.29, 1.60), (.31, 1.74), (.28, 1.88), (.19, 1.99), (.06, 2.05), (.05, 2.13)], 'block', 16)
    for x, y in LOW: z = deck(y); turned(m, x, y, z, [(.55, -.6), (.55, 1.02), (.60, 1.06), (.60, 1.16), (.50, 1.20)], 'block', 4, 45, False); turned(m, x, y, z, [(.07, 1.18), (.045, 1.3), (.045, 3.0), (.09, 3.02), (.09, 3.35), (.05, 3.38)], 'post', 8)
    for (x, y), z in zip(MAST, on(floor, MAST)):
        side = lambda h: .46 - .040 * h
        for s in (1, -1): tube(m, [(x + s * side(0), y, z - .1), (x + s * side(9.8), y, z + 9.8)], .055, 'mast', 8)
        for h in (4.3, 5.1, 5.9): tube(m, [(x - side(h), y, z + h), (x + side(h), y, z + h)], .025, 'mast', 5)
        for h in (7.7, 9.1):          # spotlights with cooling ribs behind (photo 1240)
            at = lambda t: (x + .1 - .2 * t, y + .34 - .68 * t, z + h + .08 - .2 * t); tube(m, [at(.30), at(1)], .20, 'mast', 14); tube(m, [at(0), at(.32)], .11, 'mast', 10); [tube(m, [at(t), at(t + .025)], .19, 'mast', 14) for t in (0, .07, .14, .21)]; tube(m, [at(1), at(1.01)], .185, 'lamp', 14)
    for (x, y), z in zip(POST, on(floor, POST)): turned(m, x, y, z, [(.14, -.1), (.13, .9), (.09, .95), (.055, 10.5), (.02, 10.55)], 'mast', 10); tube(m, [(x, y, z + 9.1), (x, y - .9, z + 9.25)], .03, 'mast', 5); turned(m, x, y - 1.05, z + 9.2, [(.20, 0), (.22, .05), (.12, .12)], 'mast', 10)
    np.save(F.HERE / 'cache/lamps.npy', [(*p, z) for p, z in zip(LAMP, on(floor, LAMP))])          # their feet: build.py and light.py put the lamps of parts/props there
    if LAMPS: [lamp(m, *p, z) for p, z in zip(LAMP, on(floor, LAMP))]
    v = np.array(m.v)[sorted({i for q, k in zip(m.f, m.m) if k != 'groove' and k != 'rail' for i in q})]; assert np.isfinite(v).all() and -9 < v[:, 2].min() and v[:, 2].max() < 5, (v[:, 2].min(), v[:, 2].max()); return m
def plain(floor):
    """The same things in few faces, for the light version: nothing may appear out of nowhere when the detailed one takes over."""
    m = Mesh(); z = lambda L: zip(L, on(floor, L)); T = lambda *a, k=5, **q: turned(m, *a, k, smooth=False, **q)
    for (x, y), h in z(BLOCKS): T(x, y, h, [(.255, -.1), (.24, .515)] if y > -820 else [(.215, -.1), (.17, 1.10)], 'block', k=7)
    for x, y in BALL: T(x, y, deck(y), [(.38, -.6), (.38, 1.26)], 'block', k=4, turn=45); T(x, y, deck(y), [(.12, 1.26), (.28, 1.52), (.30, 1.76), (.18, 2.0), (.04, 2.1)], 'block', k=7)
    for x, y in LOW: T(x, y, deck(y), [(.57, -.6), (.57, 1.2)], 'block', k=4, turn=45); T(x, y, deck(y), [(.05, 1.2), (.05, 3.0), (.09, 3.02), (.07, 3.38)], 'post', k=4)
    for (x, y), h in z(MAST): [tube(m, [(x + s * .46, y, h - .1), (x + s * .07, y, h + 9.8)], .06, 'mast', 4) for s in (1, -1)]; [tube(m, [(x + .1, y + .34, h + q + .08), (x - .1, y - .34, h + q - .12)], .18, 'mast', 6) for q in (7.7, 9.1)]
    for (x, y), h in z(POST): T(x, y, h, [(.13, -.1), (.055, 10.5)], 'mast', k=4)
    for (x, y), h in z(LAMP) if LAMPS else ():
        T(x, y, h, [(.36, -.1), (.30, .6), (.18, .75), (.10, 1.5), (.07, 7.4)], 'post', k=6)
        for a in range(5): c = a * math.pi / 2 + .02; r = .86 * (a < 4); X, Y, Z = x + r * math.cos(c), y + r * math.sin(c), h + (6.72 if r else 7.5); T(X, Y, Z, [(.14, 0), (.24, .52)], 'lamp', k=4); T(X, Y, Z, [(.27, .52), (.04, .95)], 'post', k=4); r and tube(m, [(x, y, h + 6.1), (x + .45 * math.cos(c), y + .45 * math.sin(c), h + 5.9), (X, Y, Z)], .035, 'post', 3)
    return m
def posts():
    """[x, y, radius, from, to] of everything a walker bumps into."""
    z = lambda x, y: float(F.H(x, y)) if y > -824.4 and (x, y) not in BALL else deck(y); return [[x, y, r, round(z(x, y) - .4, 2), round(z(x, y) + h, 2)] for L, r, h in ((BLOCKS, .27, 1.0), (LAMP, .36, 8.4), (MAST, .5, 9.8), (POST, .14, 10.5), (BALL, .45, 2.1), (LOW, .6, 1.2)) for x, y in L]
