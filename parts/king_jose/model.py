# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone and iron of the King José monument: every body closed, in the monument's own frame (origin = its middle, x east, y north, z of the project).
Numbers come from measure/ (six photos with solved cameras, map outline): see NOTES.md. bodies(near) -> [(name, material, vertices, faces)]."""
import numpy as np, sys, pathlib
sys.dont_write_bytecode = True
AT, TURN = (23.87, -740.78), -1.0          # middle in project metres, turned with the square (degrees)
FLOOR, FOOT, STREET = -4.785, -6.03, -6.9  # terrace, kerb platform, everything reaches down to here
WALL, KERB, INNER, OUTER = (7.86, 6.92), (10.6, 9.36), (5.53, 4.85), (7.5, 6.55)      # half axes of the ovals: block wall, kerb, inner fence, outer fence
PILLARS = {'oe': (6.36, 3.75), 'on': (4.04, 5.61), 'ie': (4.67, 2.61), 'in': (3.32, 3.72)}      # one quarter; mirrored
BX, BY, R, C = 1.65, 1.47, 1.41, 1.21      # pedestal: side box half sizes, radius of the round ends and distance of their centres
ARM_NS, ARM_EW = (1.87, 3.38), (3.78, 1.80)      # lower die, a cross: half x, half y
GROUP = (3.87, 1.83, -2.15, -1.84)         # slab under the side groups: x end, half y, bottom, top

def oval(ab, th): a, b = ab; r = 1 / np.sqrt((np.cos(th) / a) ** 2 + (np.sin(th) / b) ** 2); return np.stack([r * np.cos(th), r * np.sin(th)], -1)
def normal(ab, p): n = np.array([p[0] / ab[0] ** 2, p[1] / ab[1] ** 2]); return n / np.linalg.norm(n)

def loop(rows, closed):
    """rows: [(points (n, 2), z)] going once round the cross-section (outside bottom to top, then inside back down). closed: the ring closes, else both ends get a cap."""
    m, n = len(rows), len(rows[0][0]); v = np.vstack([np.column_stack([p, np.full(n, z)]) for p, z in rows]); f = []
    for i in range(m):
        a, b = i * n, (i + 1) % m * n
        f += [(a + k, a + (k + 1) % n, b + (k + 1) % n, b + k) for k in range(n if closed else n - 1)]
    if not closed: f += [tuple(i * n for i in range(m)), tuple(i * n + n - 1 for i in range(m))[::-1]]
    return outward(v, f)

def outward(v, f):
    v = np.asarray(v, float); o = v.mean(0); s = sum(np.dot(np.cross(v[q[i]] - o, v[q[i + 1]] - o), v[q[0]] - o) for q in f for i in range(1, len(q) - 1)); return v, [q[::-1] for q in f] if s < 0 else f

def plan(th, h): return np.asarray(th, float), np.asarray(h, float)
def stadium(n): th = np.arange(n) * 2 * np.pi / n; return plan(th, R + C * np.abs(np.sin(th)))
def box(hx, hy): return plan(np.arange(4) * np.pi / 2, [hx, hy, hx, hy])
def sweep(pl, profile, c=(0, 0), turn=0.):
    """Convex plan (wall directions and distances) grown by the profile's offsets [(offset, z)], closed at both ends."""
    th, h = pl[0] + turn, pl[1]; n = len(th); v = []
    for o, z in profile:
        d = h + o
        for i in range(n):
            j = (i + 1) % n; x, y = np.linalg.solve([[np.cos(th[i]), np.sin(th[i])], [np.cos(th[j]), np.sin(th[j])]], [d[i], d[j]]); v.append((x + c[0], y + c[1], z))
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(profile) - 1) for i in range(n)]
    t = (len(profile) - 1) * n; f += [tuple(range(n - 1, -1, -1)), tuple(range(t, t + n))]; return outward(v, f)

def lathe(prof, n, c=(0, 0, 0), flute=None):
    """Turned body from [(radius, z)] bottom to top; radius 0 closes it to a point. flute(k ring, angles) -> factor on the radius."""
    v, f, t = [], [], np.arange(n) * 2 * np.pi / n
    for k, (r, z) in enumerate(prof): q = r * (flute(k, t) if flute else 1.); v += list(zip(c[0] + q * np.cos(t), c[1] + q * np.sin(t), np.full(n, c[2] + z)))
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
    t = (len(prof) - 1) * n; f += [tuple(range(n - 1, -1, -1)), tuple(range(t, t + n))]; return np.array(v, float), f

def strip(path, sec, up=(0, 0, 1.), ends=True, closed=False):
    """Bar of constant section [(sideways, up)] along a 3D path."""
    P = np.asarray(path, float); m, n = len(P), len(sec); up = np.asarray(up, float); d = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0); s = np.cross(d, up); s /= np.linalg.norm(s, axis=1, keepdims=True)
    v = np.concatenate([P[i] + np.outer([a for a, _ in sec], s[i]) + np.outer([b for _, b in sec], up) for i in range(m)]); f = []
    for i in range(m if closed else m - 1): a, b = i * n, (i + 1) % m * n; f += [(a + k, a + (k + 1) % n, b + (k + 1) % n, b + k) for k in range(n)]
    if ends and not closed: f += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    return outward(v, f)

def curve(o0, z0, o1, z1, hollow, n):
    """Quarter curve between two profile points: hollow (cavetto, leaves level) or round (leaves upright)."""
    t = np.linspace(0, np.pi / 2, n + 1); a, b = (np.sin(t), 1 - np.cos(t)) if hollow else (1 - np.cos(t), np.sin(t)); return [(o0 + (o1 - o0) * p, z0 + (z1 - z0) * q) for p, q in zip(a, b)]
def bead(o, z0, z1, out, n): t = np.linspace(0, np.pi, n + 1); return [(o + out * np.sin(a), z0 + (z1 - z0) * (1 - np.cos(a)) / 2) for a in t]

# ---- maps for what sits on the pedestal: (u to the right, v = height, h out of the wall) -> metres
def on_box(sign): return lambda p: np.column_stack([sign * (BX + p[:, 2]), sign * p[:, 0], p[:, 1]])
def on_round(sign, r=R): return lambda p: np.column_stack([-sign * (r + p[:, 2]) * np.sin(p[:, 0] / r), sign * (C + (r + p[:, 2]) * np.cos(p[:, 0] / r)), p[:, 1]])      # sign -1: south front, +1: north; right for someone looking at it

def frame(u0, u1, v0, v1, sec, at, step):
    """Moulded frame round a rectangle on the wall: sec = [(inwards, out of the wall)], mitred corners, cut into short pieces so that it follows a round wall."""
    n = len(sec); ins = np.array([s for s, _ in sec]); out = np.array([h for _, h in sec]); pts = []
    k = max(1, int(np.ceil((u1 - u0) / step))); m = 1 if step > 90 else max(1, int(np.ceil((v1 - v0) / (step * 3))))
    side = [(np.linspace(0, 1, k + 1)[:-1], (u0, v0), (u1, v0)), (np.linspace(0, 1, m + 1)[:-1], (u1, v0), (u1, v1)), (np.linspace(0, 1, k + 1)[:-1], (u1, v1), (u0, v1)), (np.linspace(0, 1, m + 1)[:-1], (u0, v1), (u0, v0))]
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    for ts, a, b in side:
        for t in ts:
            p = np.array(a) + (np.array(b) - a) * t; fu, fv = (p[0] - cu) / ((u1 - u0) / 2), (p[1] - cv) / ((v1 - v0) / 2)
            pts.append(np.column_stack([cu + fu * ((u1 - u0) / 2 - ins), cv + fv * ((v1 - v0) / 2 - ins), out]))
    M = len(pts); v = np.vstack(pts); f = [(i * n + a, i * n + (a + 1) % n, (i + 1) % M * n + (a + 1) % n, (i + 1) % M * n + a) for i in range(M) for a in range(n)]
    s = sum((p[1:, 0] * p[:-1, 1]).sum() for p in ()) if () else 0
    w = v.copy(); vol = sum(np.dot(np.cross(w[q[0]], w[q[1]]), w[q[2]]) + np.dot(np.cross(w[q[0]], w[q[2]]), w[q[3]]) for q in f); f = [q[::-1] for q in f] if vol < 0 else f
    P = at(v); vol2 = sum(np.dot(np.cross(P[q[0]], P[q[1]]), P[q[2]]) + np.dot(np.cross(P[q[0]], P[q[2]]), P[q[3]]) for q in f); return P, [q[::-1] for q in f] if vol2 < 0 else f

def quarters():
    for sx in (1, -1):
        for sy in (1, -1): yield sx, sy

def pillar(near):
    """Pillar with its urn, foot at the origin (z = FLOOR), faces along x and y. Two bodies."""
    c = 3 if near else 1; z = FLOOR
    prof = [(.318, z - .05), (.318, -4.115), (.326, -4.105), *([(.345, -4.09), (.35, -4.065), (.338, -4.045), (.31, -4.02)] if near else []), (.295, -4.005), (.295, -2.868), *([(.318, -2.856), (.332, -2.838), (.332, -2.822), (.312, -2.81)] if near else [(.33, -2.84)]), (.295, -2.80), (.295, -2.575),
            *([(.312, -2.565)] if near else []), (.34, -2.545), (.40, -2.515), (.452, -2.505), (.462, -2.405), *([(.452, -2.392)] if near else []), *curve(.42, -2.38, .195, -2.225, True, 6 if near else 2), (.185, -2.215), (.185, -2.10)]
    sq = plan(np.arange(4) * np.pi / 2, [0, 0, 0, 0]); out = [('pillar', 'stone', *sweep(sq, prof))]
    if near:
        for k in range(4):      # a sunk field on every side of the shaft, drawn by a thin raised border
            t = k * np.pi / 2; r = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); at = lambda p, r=r: np.column_stack([(np.column_stack([.295 + p[:, 2], p[:, 0]]) @ r.T), p[:, 1]])
            out.append(('pillar_field', 'stone', *frame(-.225, .225, -3.925, -2.945, [(0, -.01), (0, .004), (.012, .009), (.03, .004), (.034, -.01)], at, 99)))
    n = 16 if near else 8
    urn = [(.158, -2.10), (.165, -2.085), (.150, -2.062), (.105, -2.035), (.078, -1.985), (.072, -1.94), (.088, -1.918), (.112, -1.905), (.152, -1.865), (.180, -1.80), (.192, -1.745), (.196, -1.722), (.212, -1.705), (.216, -1.668), (.204, -1.622), (.178, -1.582), (.138, -1.555), (.092, -1.530), (.056, -1.508), (.030, -1.497), (.040, -1.478), (.046, -1.455), (.038, -1.43), (.014, -1.416)]
    if not near: urn = [urn[i] for i in (0, 5, 8, 13, 15, 18, 23)]
    lid = lambda k, t: 1 + (.075 * np.cos(8 * t) if near and 15 <= k <= 18 else 0) + .0 * t      # shallow ribs on the lid
    out.append(('urn', 'stone', *lathe(urn, n, flute=lid)))
    if near:      # eight curling leaves round the bowl
        for k in range(8):
            t = k * np.pi / 4; e, s = np.array([np.cos(t), np.sin(t), 0]), np.array([-np.sin(t), np.cos(t), 0]); rows = []
            for r, h, w in [(.110, -1.905, .034), (.156, -1.862, .052), (.186, -1.80, .062), (.200, -1.75, .066), (.222, -1.728, .062), (.246, -1.735, .046), (.250, -1.757, .024)]: rows.append([e * (r + d) + s * w * q + (0, 0, h) for q, d in ((-1, .002), (-.72, .013), (-.30, .017), (0, .009), (.30, .017), (.72, .013), (1, .002), (0, -.02))])
            v = np.array(rows).reshape(-1, 3); m = 8; f = [(i * m + a, i * m + (a + 1) % m, (i + 1) * m + (a + 1) % m, (i + 1) * m + a) for i in range(len(rows) - 1) for a in range(m)] + [tuple(range(m)), tuple(range((len(rows) - 1) * m, len(rows) * m))[::-1]]
            out.append(('urn_leaf', 'stone', *outward(v, f)))
    return out

def pillar_places():
    """(x, y, angle) of the sixteen pillars: one side along the fence they carry."""
    out = []
    for sx, sy in quarters():
        for k, (x, y) in PILLARS.items(): n = normal(OUTER if k[0] == 'o' else INNER, (x, y)); out.append((sx * x, sy * y, float(np.arctan2(sy * n[1], sx * n[0]) + len(out) % 4 * np.pi / 2)))      # each turned by a quarter: dirt differs
    return out

def runs():
    """Middle lines of all fence pieces, pillar to pillar: [(points (n, 2))]."""
    P = {k: np.array(p) for k, p in PILLARS.items()}; out = []; an = lambda p: np.arctan2(p[1], p[0])
    for s in (1, -1):
        t = np.linspace(-an(P['ie']), an(P['ie']), 25); out.append(oval(INNER, t) * s); t = np.linspace(an(P['in']), np.pi - an(P['in']), 25); out.append(oval(INNER, t) * s)
    for sx, sy in quarters():
        m = np.array([sx, sy]); out.append(oval(OUTER, np.linspace(an(P['oe']), an(P['on']), 13)) * m)
        for k in 'en': out.append(np.linspace(P['i' + k], P['o' + k], 5) * m)
    res = []
    for p in out:      # stop inside the pillars
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(.26, d[-1] - .26, max(3, int((d[-1] - .5) / .25) + 1)); res.append(np.column_stack([np.interp(q, d, p[:, 0]), np.interp(q, d, p[:, 1])]))
    return res

PITCH = .197
def bars():
    """Foot point and direction of every bar of the fence (z = FLOOR): (x, y, angle)."""
    out = []
    for p in runs():
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = int(round((d[-1] - .06) / PITCH)); q = np.linspace(.03 + PITCH * .35, d[-1] - .03 - PITCH * .35, n)
        x, y = np.interp(q, d, p[:, 0]), np.interp(q, d, p[:, 1]); g = np.gradient(np.column_stack([x, y]), axis=0); out += list(zip(x, y, np.arctan2(g[:, 1], g[:, 0]), np.gradient(q)))
    return out

def bar(near):
    """One bar with half an arch on either side, foot at the origin, running along x, PITCH wide."""
    if not near: return lathe([(.026, -4.7), (.026, -2.62)], 4)
    z = [(.016, -4.02), (.027, -3.98), (.020, -3.95), (.033, -3.875), (.021, -3.77), (.031, -3.74), (.031, -3.715), (.020, -3.70), (.0195, -3.10), (.027, -3.085), (.027, -3.065), (.020, -3.045), (.037, -2.90), (.022, -2.835), (.029, -2.81), (.018, -2.775)]
    P = [lathe([(max(r, .004), h) for r, h in z], 6)]; h = PITCH / 2; sec = [(-.014, -.010), (.014, -.010), (.014, .010), (-.014, .010)]
    def arc(cz, a, b, up): t = np.linspace(0, np.pi, 9); return [(-h * np.cos(s) * a, 0, cz + (1 if up else -1) * b * np.sin(s)) for s in t]
    def rod(pts): P.append(strip(pts, sec, up=(0, 1., 0)))
    s = np.linspace(0, np.pi / 2, 4)
    for m in (1, -1):
        rod([(m * h * (1 - np.cos(q)), 0, -2.77 + .115 * np.sin(q)) for q in s])      # half arch from the bar's head to the next bar's
        rod([(m * h * (1 - np.cos(q)), 0, -4.00 - .105 * np.sin(q)) for q in s])      # half bow at the foot
        rod([(m * h * (1 - np.cos(q)), 0, -4.335 + .085 * np.sin(q)) for q in s]); rod([(m * h * (1 - np.cos(q)), 0, -4.575 - .085 * np.sin(q)) for q in s])      # the long loops of the lower band
    P.append(lathe([(.016, -4.60), (.013, -4.45), (.016, -4.31)], 4)); P.append(lathe([(.012, -4.80), (.025, -4.762), (.012, -4.73)], 5))      # upright of a loop, small foot ball
    return join(P)

def join(parts):
    v, f, n = [], [], 0
    for a, b in parts: v.append(a); f += [tuple(i + n for i in q) for q in b]; n += len(a)
    return np.vstack(v), f

def bodies(near=True):
    B = []; add = lambda name, mat, vf: B.append((name, mat, *vf)); k = 4 if near else 2
    # kerb platform
    th = np.linspace(0, 2 * np.pi, 97 if near else 41)[:-1]; ab = lambda d: (KERB[0] + d, KERB[1] + d)
    add('kerb', 'stone', loop([(oval(ab(0), th), STREET), (oval(ab(0), th), FOOT - .025), (oval(ab(-.008), th), FOOT - .008), (oval(ab(-.03), th), FOOT), (oval((6.2, 5.3), th), FOOT), (oval((6.2, 5.3), th), STREET)], True))
    # four blocks beside the steps
    W1, W2 = (6.915, 3.645), (3.86, 6.115); w1, w2 = (4.75, 2.33), (2.93, 4.375); an = lambda p: np.arctan2(p[1], p[0]); n = 17 if near else 6
    for sx, sy in quarters():
        m = np.array([sx, sy]); out = lambda d: oval((WALL[0] + d, WALL[1] + d), np.linspace(an(W1), an(W2), n)) * m; inn = np.linspace(w1, w2, n) * m
        add('block', 'stone', loop([(out(.02), FOOT - .12), (out(.0), FLOOR - .012), (out(-.012), FLOOR), (inn, FLOOR), (inn, FOOT - .12)], False))
    # six steps on each side, the top one is the terrace edge
    for side, lim in ((0, .50), (1, .60), (2, .50), (3, .60)):
        n = 13 if near else 7; t = np.linspace(-lim, lim, n) + side * np.pi / 2
        for i in range(6):
            q = i / 5; a = (5.62 + (WALL[0] - .06 - 5.62) * q, 4.93 + (WALL[1] - .06 - 4.93) * q); z = FLOOR - .2075 * i; lo = FOOT - .1 if i == 5 else z - .2075 - .02; o = lambda d: oval((a[0] + d, a[1] + d), t)
            nose = [(o(-.045), z - .062), (o(-.02), z - .052), (o(.0), z - .036), (o(.0), z - .014), (o(-.008), z - .004), (o(-.02), z)] if near else [(o(0), z - .05), (o(0), z)]
            back = oval((a[0] - .75, a[1] - .75), t); add('step', 'stone', loop([(o(-.05), lo), *nose, (back, z), (back, lo)], False))
    # terrace floor inside the fence
    t = np.linspace(0, 2 * np.pi, 49 if near else 25)[:-1]; add('terrace', 'stone', loop([(oval((5.2, 4.5), t), FLOOR - .3), (oval((5.2, 4.5), t), FLOOR - .004), (oval((2.2, 1.6), t), FLOOR - .004), (oval((2.2, 1.6), t), FLOOR - .3)], True))
    # lower die: a cross of two boxes under one cornice
    die = [(.09, FLOOR - .05), (.09, -4.36), *(bead(.05, -4.35, -4.29, .03, 3) if near else []), (.0, -4.27), (.0, -2.60), *(bead(.02, -2.59, -2.55, .02, 3) if near else []), *curve(.03, -2.54, .19, -2.41, True, k), (.265, -2.40), (.275, -2.225), (.26, -2.205)]
    add('die_ns', 'stone', sweep(box(*ARM_NS), die)); add('die_ew', 'stone', sweep(box(*ARM_EW), [(o - .004, z - (.006 if z > -3 else 0)) for o, z in die]))
    # slabs under the two groups
    x, y, z0, z1 = GROUP; add('slab', 'stone', sweep(box(x, y), [(0, z0 - .1), (0, z1 - .012), (-.012, z1)]))
    # pedestal: round ends and side box share one profile
    base = [(.235, -2.25), (.235, -1.605), (.215, -1.59), (.215, -1.185), *(bead(.21, -1.175, -1.005, .075, 6) if near else [(.28, -1.15), (.28, -1.03)]), (.20, -.985), *(curve(.19, -.975, .085, -.90, False, 3) if near else [(.09, -.90)]), *(bead(.075, -.89, -.835, .022, 3) if near else []),
            (.05, -.80), (.018, -.66), (.0, -.56), (.0, -.525), (.022, -.515), (.022, -.30), (.0, -.285)]
    top = [(.0, 3.045), *([(.012, 3.055), (.03, 3.09), (.04, 3.13), (.04, 3.165), (.02, 3.18)] if near else [(.04, 3.13)]), (.012, 3.19), (.012, 3.60), *([(.03, 3.61), (.03, 3.64)] if near else []), *curve(.05, 3.65, .30, 3.86, True, k), *([(.325, 3.862), (.325, 3.892), (.355, 3.897), (.355, 3.925), (.395, 3.93), (.425, 3.95), (.425, 4.05), (.410, 4.054), (.410, 4.075), (.445, 4.082), (.465, 4.105), (.465, 4.145)] if near else [(.33, 3.87), (.395, 3.875), (.43, 3.905), (.43, 4.10), (.445, 4.115), (.445, 4.145)]), *curve(.41, 4.15, .06, 4.50, True, k + 1), (.03, 4.76), (.02, 4.78)]
    add('pedestal_round', 'stone', sweep(stadium(96 if near else 28), base + top)); add('pedestal_box', 'stone', sweep(box(BX, BY), [(o * 1.0 + (.09 if -2.2 < z < -1.0 else 0), z) for o, z in base] + [(o, z) for o, z in top]))
    if near:
        mould = [(0, -.02), (0, .036), (.012, .050), (.045, .054), (.060, .050), (.070, .032), (.110, .030), (.118, .042), (.140, .038), (.165, .004), (.165, -.02)]
        for s in (1, -1): add('panel', 'stone', frame(-1.09, 1.09, -.22, 2.66, mould, on_box(s), 99)); add('panel', 'stone', frame(-1.52, 1.52, -.22, 2.66, mould, on_round(s), .11))
    # iron fence: rails
    for p in runs():
        q = p if near else p[::3] if len(p) > 6 else p[[0, -1]]
        def rail(z, sec): add('rail', 'iron', strip(np.column_stack([q, np.full(len(q), z)]), sec))
        if near: rail(-2.60, [(-.04, -.045), (.04, -.045), (.045, -.02), (.065, .0), (.075, .022), (.065, .04), (.03, .052), (-.03, .052), (-.065, .04), (-.075, .022), (-.065, .0), (-.045, -.02)]); rail(-4.18, [(-.028, -.055), (.028, -.055), (.04, -.035), (.028, -.012), (.028, .012), (.045, .035), (.03, .055), (-.03, .055), (-.045, .035), (-.028, .012), (-.028, -.012), (-.04, -.035)]); rail(-4.69, [(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)])
        else: [rail(z, [(-w, -h), (w, -h), (w, h), (-w, h)]) for z, w, h in ((-2.59, .06, .05), (-4.18, .04, .055), (-4.6, .03, .1))]
    return B

def place(v):
    """Monument frame -> project metres."""
    t = np.radians(TURN); v = np.asarray(v, float); return np.column_stack([AT[0] + v[:, 0] * np.cos(t) - v[:, 1] * np.sin(t), AT[1] + v[:, 0] * np.sin(t) + v[:, 1] * np.cos(t), v[:, 2]])

def turned(v, x, y, a): c, s = np.cos(a), np.sin(a); return np.column_stack([x + v[:, 0] * c - v[:, 1] * s, y + v[:, 0] * s + v[:, 1] * c, v[:, 2]])

def everything(near):
    """All bodies with the repeated ones written out (for the far version and for tests)."""
    B = bodies(near)
    for x, y, a in pillar_places(): B += [(n, m, turned(v, x, y, a), f) for n, m, v, f in pillar(near)]
    b = bar(near)
    for x, y, a, w in bars(): v = b[0].copy(); v[:, 0] *= w / PITCH; B.append(('bar', 'iron', turned(v, x, y, a), b[1]))
    return B

def tris(f): return sum(len(q) - 2 for q in f)
def volume(v, f): return sum(np.dot(np.cross(v[q[0]], v[q[i]]), v[q[i + 1]]) for q in f for i in range(1, len(q) - 1)) / 6

if __name__ == '__main__':      # self-check: closed bodies look outwards; counts per name
    for near in (False, True):
        c = {}
        for n, m, v, f in everything(near):
            assert volume(v - v.mean(0), f) > 0, (n, 'faces point inwards'); c[n] = c.get(n, 0) + tris(f)
        print('near' if near else 'far', sum(c.values()), c)
