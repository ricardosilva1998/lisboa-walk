# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The square itself: floor (floor.py), pillory, ramps and stairs of the car park with their red railing, kiosk, bollards, flat roofs behind the house rows. Photos 827, 790, 822 (pillory), 856, 860 (kiosk, railing).
Lamps, planters, parasols, benches and the bikes are placed by near.js from parts/props."""
from common import *
import json
from kit import RND as _
PX, PY = -185.0, -613.1
def octo(r, t=math.pi / 8): return [(PX + r * math.cos(t + i * math.pi / 4), PY + r * math.sin(t + i * math.pi / 4)) for i in range(8)]
def eight(m, prof, z, mat='lioz', t=math.pi / 8, tint=(1, 1, 1)):
    """Eight-sided body from [(radius, height)...]."""
    v = [(*p, z + h) for r, h in prof for p in octo(r, t)]; f = [[8 * i + k, 8 * i + (k + 1) % 8, 8 * i + 8 + (k + 1) % 8, 8 * i + 8 + k] for i in range(len(prof) - 1) for k in range(8)]; m.add(v, f + [[8 * (len(prof) - 1) + k for k in range(8)]], mat, tint=tint)
def belly(m, prof, z):
    """Carving on the eight flaring sides (827, 793): by turns a strap with hanging bell flowers that rolls in at the foot, and a pair of scrolls with buttons between."""
    H = [h for _, h in prof]; R = [r * math.cos(math.pi / 8) for r, _ in prof]; half = lambda h: float(np.interp(h, H, R)) * math.tan(math.pi / 8)
    for i in range(8):
        b = i * math.pi / 4; c, s = math.cos(b), math.sin(b); at = lambda u, h, d: (PX + (float(np.interp(h, H, R)) + d) * c - u * s, PY + (float(np.interp(h, H, R)) + d) * s + u * c, z + h)
        up = np.linspace(.42, 1.86, 9)
        for q in (-1, 1): tube(m, [at(q * (half(h) - .065), h, .0) for h in np.linspace(.30, 1.92, 10)], .042, 'lioz', 6); tube(m, [at(q * (half(h) - .15), h, .0) for h in up], .018, 'lioz', 5)      # raised edges
        tube(m, [at(u, 1.92, .0) for u in (-half(1.92) + .05, half(1.92) - .05)], .035, 'lioz', 6)
        if i % 2:
            w = half(.2) - .03; v = [at(k * w, .20 + .17 * math.sin(a), .02 + .15 * math.cos(a)) for k in (-1, 1) for a in np.arange(16) * math.tau / 16]; m.add(v, [[a, 16 + a, 16 + (a + 1) % 16, (a + 1) % 16] for a in range(16)] + [list(range(16)), list(range(16, 32))[::-1]], 'lioz')      # the roll at the foot
            for h, k in ((1.50, 1.15), (1.20, 1.05), (.93, .95), (.70, .8)): x, y, q = at(0, h, -.01); lathe(m, [(0, 0), (.03 * k, .01), (.10 * k, 0), (.075 * k, .07 * k), (.065 * k, .15 * k), (.03 * k, .21 * k), (.018 * k, .30 * k)], (x, y, q), 'lioz', 10); ball(m, (x, y, q - .01), (.035 * k, .035 * k, .05 * k), 'lioz', 6, 4)
        else:
            for q in (-1, 1):
                t = np.linspace(0, 1, 26); tube(m, [at(q * (half(.3) - .20 + (.17 - .145 * k) * math.cos(1.75 * k * math.tau)), .22 + (.17 - .145 * k) * math.sin(-1.75 * k * math.tau), .045) for k in t], .036, 'lioz', 6)
            for u, h, k in ((0, .16, .11), (-.09, .27, .09), (.09, .27, .09), (0, .36, .10)): ball(m, at(u, h, .0), (k, k, k * .9), 'lioz', 8, 5)
            for h, k in ((.62, .115), (.92, .10), (1.20, .09), (1.45, .08)): ball(m, at(0, h, -.03), (k, k, k * .62), 'lioz', 10, 6)
            tube(m, [at(.075 * math.cos(a), 1.70 + .11 * math.sin(a), .0) for a in np.linspace(0, math.tau, 15)], .026, 'lioz', 5)
def strand(m, z, H, a0, n=42, k=24, flutes=6):
    """One of the three stone ropes: thick, with sharp ridges between hollow flutes, a whole turn over its height; they almost touch."""
    v = []
    for t in np.linspace(0, 1, n + 1):
        b = a0 + t * math.tau; rr = .345 - .055 * t; r = .315 - .055 * t; cx, cy = PX + rr * math.cos(b), PY + rr * math.sin(b)
        for j in range(k): p = j * math.tau / k; q = r * (1 - .15 * abs(math.sin(flutes * p / 2)) ** .9); v.append((cx + q * math.cos(b + p), cy + q * math.sin(b + p), z + H * t))
    m.add(v, [[k * i + j, k * i + (j + 1) % k, k * i + k + (j + 1) % k, k * i + k + j] for i in range(n) for j in range(k)], 'lioz')
def pillory(m, z):
    """On five steps (pave.py): foot, belly with scrolls, neck, three twisted strands, platform, bronze globe: 16.4 m in all."""
    g = z
    z = g + 1.0; eight(m, [(1.28, 0), (1.28, .95), (1.22, 1.0), (1.22, 1.08), (1.06, 1.15)], z); z += 1.15
    prof = [(1.00, 0), (1.02, .08), (1.12, .16), (1.17, .30), (1.13, .48), (1.03, .75), (.94, 1.10), (.88, 1.45), (.85, 1.80), (.85, 2.1)]; eight(m, L(prof, [prof[k] for k in (0, 3, 5, 9)]), z, tint=grey(L(.86, .96)))
    if not FAR: belly(m, prof, z)
    z += 2.1; eight(m, [(.75, 0), (.80, .08), (.80, .2), (1.02, .34), (1.06, .42), (1.06, .52), (.95, .58)], z); z += .58; eight(m, [(.74, 0), (.74, .62), (.84, .70), (.84, .78), (.7, .84)], z); z += .84
    lathe(m, [(.70, 0), (.74, .06), (.70, .14), (.60, .18), (.60, .26), (.66, .32), (.60, .38)], (PX, PY, z), 'lioz', L(28, 10)); z += .38; H = 5.0
    if FAR: eight(m, [(.62, 0), (.5, .5), (.46, H), (.5, H + .1)], z)
    else:
        for i in range(3): strand(m, z, H, i * math.tau / 3)
        lathe(m, [(.62, -.02), (.72, .06), (.75, .16), (.70, .26), (.60, .30)], (PX, PY, z), 'lioz', 24, tint=grey(.85))
        for i, a in enumerate(np.arange(12) * math.tau / 12):      # thick leaves that curl over at the tip, a tall one every second place
            t = i % 2; leaf(m, PX + .66 * math.cos(a), PY + .66 * math.sin(a), z - .02, a, (1.25, .95)[t], 'lioz'); ball(m, (PX + .79 * math.cos(a), PY + .79 * math.sin(a), z + (.54, .36)[t]), (.10, .10, .075), 'lioz', 8, 5); ball(m, (PX + .74 * math.cos(a), PY + .74 * math.sin(a), z + .15), (.10, .10, .13), 'lioz', 8, 5)
        lathe(m, [(.50, 0), (.60, .03), (.62, .10), (.56, .16), (.60, .22), (.50, .26)], (PX, PY, z + H - .42), 'lioz', 28); [leaf(m, PX + .50 * math.cos(a), PY + .50 * math.sin(a), z + H - .40, a, .62, 'lioz') for a in np.arange(10) * math.tau / 10]
    z += H; lathe(m, [(.52, -.05), (.58, .04), (.52, .12), (.46, .16), (.44, .55), (.50, .85), (.56, .95)], (PX, PY, z), 'lioz', L(28, 10)); z += .95
    lathe(m, [(.56, 0), (.62, .06), (.86, .26), (.92, .30)], (PX, PY, z), 'lioz', L(28, 10)); z += .28; eight(m, [(.95, 0), (1.0, .08), (1.02, .22), (1.18, .36), (1.22, .46), (1.22, .56), (.5, .66)], z); z += .62
    eight(m, [(.56, 0), (.56, .16), (.42, .3), (.34, .42), (.30, .9), (.40, .98), (.40, 1.08), (.26, 1.14)], z); z += 1.12; tube(m, [(PX, PY, z - .1), (PX, PY, z + 1.5)], .03, 'copper', 6); R = .52; c = z + .2 + R
    if FAR: return ball(m, (PX, PY, c), (R, R, R), 'copper', 8, 6)
    band = lambda f, w=.035: [m.add([v for a in np.linspace(0, math.tau, 33) for v in (f(a, -w), f(a, w))], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::s] for i in range(32) for s in (1, -1)], 'copper')]
    for e in (-.35, 0, .35): band(lambda a, w: (PX + R * math.cos(e + w * 1.6) * math.cos(a), PY + R * math.cos(e + w * 1.6) * math.sin(a), c + R * math.sin(e + w * 1.6)))
    for k in range(3): u = np.array([math.cos(k * math.pi / 3), math.sin(k * math.pi / 3), 0]); q = np.cross(u, (0, 0, 1)); band(lambda a, w: tuple(np.array([PX, PY, c]) + R * (u * math.cos(a) + np.array([0, 0, 1.]) * math.sin(a)) + q * w))
    band(lambda a, w: (PX + R * 1.02 * math.cos(a), PY + R * 1.02 * math.sin(a) * .92, c + R * 1.02 * math.sin(a) * .40 + w * 2)); ball(m, (PX, PY, c + R + .1), (.09, .09, .13), 'copper', 8, 6)
def railing(m, line, z, h=1.05, gaps=()):
    """Plain dark red railing. shortcut: no copy of the artist's red shapes on it."""
    for a, b in zip(line, line[1:]):
        n = max(1, round(math.dist(a, b) / 1.6)); p = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]; za, zb = z(*a), z(*b)
        for q in L((.12, h * .5, h), (h,)): tube(m, [(*a, za + q), (*b, zb + q)], .028, 'rosso', L(6, 3))
        for q in p: box(m, q[0] - .03, q[0] + .03, q[1] - .03, q[1] + .03, z(*q) - .1, z(*q) + h, 'rosso', 0, True)
        if FAR: m.add([(*a, za), (*b, zb), (*b, zb + h * .9), (*a, za + h * .9)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'rosso', tint=grey(.55)) if 0 else None
def hole(m, line, z, down, top, mouth=None):
    """Walls round an opening in the floor: line counterclockwise, down(x, y): bottom."""
    n = len(line)
    for a, b in zip(line, line[1:] + line[:1]):
        if mouth is not None and abs(a[1] - mouth) < .4 and abs(b[1] - mouth) < .4: continue      # a ramp begins at street level
        m.add([(*a, down(*a)), (*b, down(*b)), (*b, z(*b)), (*a, z(*a))], [[0, 3, 2, 1]], 'museum', tint=grey(.8)); 
    m.add([(*p, down(*p)) for p in line], [list(range(n))], 'asphalt', tint=grey(.7))
def kerbwall(m, line, z, h=.32, w=.16, closed=False):
    for a, b in zip(line, (line[1:] + line[:1]) if closed else line[1:]):
        d = np.array(b) - a; d = d / np.hypot(*d); q = np.array([d[1], -d[0]]) * w; P = [a, b, tuple(np.array(b) + q), tuple(np.array(a) + q)]; v = [(*p, z(*p) - .3) for p in P] + [(*p, z(*p) + h) for p in P]; m.add(v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'lioz', tint=grey(.9)); fix(m, 5)
def kiosk(m, x, y, z):
    """Dark green pavilion with a domed lantern and a curved skirt roof (860)."""
    def ring8(r0, z0, r1, z1, mat='green', tint=(1, 1, 1), k=8): m.add([(x + r * math.cos(a), y + r * math.sin(a), q) for r, q in ((r0, z0), (r1, z1)) for a in (np.arange(k) + .5) * math.tau / k], [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], mat, tint=tint)
    ring8(1.9, z - .3, 1.9, z + .9, tint=(1.6, 1.6, 1.6)); ring8(1.9, z + .9, 1.82, z + .9); ring8(1.82, z + .9, 1.82, z + 2.5, 'dark'); ring8(1.9, z + 2.5, 1.9, z + 2.8)
    for a in (np.arange(8) + .5) * math.tau / 8: tube(m, [(x + 1.88 * math.cos(a), y + 1.88 * math.sin(a), z), (x + 1.88 * math.cos(a), y + 1.88 * math.sin(a), z + 2.8)], .06, 'green', L(8, 4))
    s = [(3.1, 2.55), (3.1, 2.7), (2.5, 2.95), (1.9, 3.4), (1.5, 3.95), (1.45, 4.05), (1.45, 4.5), (1.55, 4.55), (1.5, 4.75), (1.25, 5.2), (.8, 5.55), (.3, 5.72), (.1, 5.95), (0, 6.3)]
    for (a, b), (c, d) in zip(s, s[1:]): ring8(a, z + b, c, z + d, tint=(1.2, 1.2, 1.2) if d != 4.5 else (1, 1, 1), k=L(32, 16))
    ring8(1.85, z + 2.6, 3.1, z + 2.55, tint=grey(.6), k=L(32, 16)); ring8(1.82, z + 2.5, 1.9, z + 2.5)      # both seen from below
    if FAR: return
    for a in (np.arange(8) + .5) * math.tau / 8: tube(m, [(x + r * math.cos(a), y + r * math.sin(a), z + q + .02) for r, q in s[8:12]], .025, 'white', 5)
def deck(m):
    """Flat roofs in the middle of the blocks; the rows of plain houses are only 11 m deep."""
    for P, z, mat in (([(-171, -566), (-212, -566), (-212, -554.2), (-171, -554.2)], 12.4, 'metal'), ([(-233, -622), (-233, -585), (-240, -585), (-240.62, -593.42), (-242.62, -593.42), (-242.62, -622)], 11.0, 'tile'), ([(-242.6, -624.5), (-296.3, -624), (-296.3, -621.6), (-260.2, -621.6), (-242.6, -618.5)], 10.6, 'tile')): 
        P = ccw(P); m.add([(*p, z) for p in P], [list(range(len(P)))], mat, tint=grey(1.4 if mat == 'metal' else .8)); [m.add([(*a, -6), (*b, -6), (*b, z), (*a, z)], [[0, 1, 2, 3]], 'plaster') for a, b in zip(P, P[1:] + P[:1])]
    m.add([(-240.6, -593.4, 10.9), (-238.4, -593.4, 10.9), (-238.4, -593.4, 14.5), (-240.6, -593.4, 14.5)], [[0, 1, 2, 3]], 'plaster')      # end of the strip SEAM of floor.py
def build(m):
    d = json.loads((HERE / 'data/floor.json').read_text()); w = json.loads((HERE / 'data/walk.json').read_text()); V = np.array(d['v'])
    def z(x, y): i = np.argsort((V[:, 0] - x) ** 2 + (V[:, 1] - y) ** 2)[:4]; return float(V[i, 2].max())
    pillory(m, d['spots']['pillory'])
    import floor_shapes as S
    for P, end, (ya, yb) in ((S.RAMP, .0, (-597.2, -621.5)), (S.RAMP2, .0, (-544.7, -577.4))):
        P = ccw(P); start = min(z(p[0], ya) for p in P if abs(p[1] - ya) < .4) - .01; hole(m, P, z, lambda x, y: start - (start + 9.35) * abs(y - ya) / abs(yb - ya), 0, ya); far_end = [p for p in P if abs(p[1] - yb) < 6]
        ends = [(a, b) for a, b in zip(P, P[1:] + P[:1]) if not (abs(a[1] - ya) < .4 and abs(b[1] - ya) < .4)]
        for a, b in ends: kerbwall(m, [a, b], z); railing(m, [a, b], lambda x, y: z(x, y) + .3, .95)
        if not FAR:      # barrier across the open end, where a walker is stopped too
            q = sorted(p for p in P if abs(p[1] - ya) < .4); (x0, y0), (x1, y1) = q[0], q[-1]; e = z((x0 + x1) / 2, ya)
            box(m, x0 + .05, x0 + .35, ya - .15, ya + .15, e - .3, e + 1.05, 'metal', .02, True); box(m, x1 - .2, x1 - .1, ya - .05, ya + .05, e - .3, e + .92, 'metal', 0, True)
            n = 8; [box(m, x0 + .35 + (x1 - x0 - .45) * i / n, x0 + .35 + (x1 - x0 - .45) * (i + 1) / n, ya - .03, ya + .03, e + .82, e + .92, ('white', 'rosso')[i % 2], 0, True) for i in range(n)]
    for x0, y0, x1, y1 in S.WELLS:
        P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; long = x1 - x0 > y1 - y0; hole(m, P, z, lambda x, y: -6.0 - 3.2 * ((x1 - x) / (x1 - x0) if long else (y1 - y) / (y1 - y0)), 0); e = [P[1], P[2], P[3], P[0], P[1]] if 0 else ([P[2], P[3], P[0], P[1]] if long else [P[3], P[0], P[1], P[2]]); kerbwall(m, e, z, .9, .2)
    kiosk(m, -202.9, -593.6, z(-202.9, -593.6)); deck(m)
    if not FAR:
        for x, y in S.BOLLARDS: lathe(m, [(.055, 0), (.055, .92), (.045, .97), (0, .98)], (x, y, z(x, y)), 'steel', 10)
