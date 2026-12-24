# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The front beside the portico, and the shapes portico.py and sides.py share with it.
Kit frame of the front: o = 99.6 - world y (out of the wall), y = world x, z up. build.py turns the finished mesh."""
import math, random, numpy as np
from mesh import Mesh, box, prism, run, strip, tube, wall, arc
from carve import relief
from sizes import *
from skin import tone, mixed, JOINT, PIER
from pieces import S, P, nest, on, capital, casement, lunette, railing, door, glaze, poster_case

# ---------------------------------------------------------------- shared shapes
def arched(y, k, grow=0, foot=None, n=16):
    """Left foot, arch, right foot of an opening, `grow` wider; n = 16 is smooth from the pavement."""
    a, r = k.a + grow, k.rise + grow; foot = k.z0 if foot is None else foot
    return ([(y - a, foot)] if foot < k.zs else []) + arc(y - a, y + a, k.zs, r, n) + ([(y + a, foot)] if foot < k.zs else [])
def finer(k, n): return 24 if n == 16 and k.z0 < 2 else n      # arches of the ground floor are looked at from a few metres
def own(*a): return tone(random.Random(str([round(v, 2) for v in a])), .18)      # one tone for one piece of stone, by its place
def pierced(m, y0, y1, z0, z1, o, ops, N=16, tint=(1, 1, 1), mat=S):
    """Wall in the plane o with arched openings [(y, Kind)...], their sides and their panes. tint, mat: tone and material of the wall itself."""
    s = Mesh(); wall(s, y0, y1, z0, z1, [(y - k.a, y + k.a, k.z0, k.zs + k.rise) for y, k in ops], mat, 99); s.t = [tint] * len(s.v)
    for y, k in ops:
        n = finer(k, N); top = k.zs + k.rise; line = arched(y, k, n=n); ring = line[::-1]; top_line = arc(y - k.a, y + k.a, k.zs, k.rise, n)
        for p, q in zip(top_line, top_line[1:]):      # mesh.wall only cuts rectangles: fill the corners above the arch
            c = list(dict.fromkeys((0, round(a, 5), round(b, 5)) for a, b in (p, q, (q[0], top), (p[0], top)))); s.add(c, [list(range(len(c)))], mat, tint=tint)
        j = len(s.v); p = ring + ring[:1] * (k.z0 < k.zs); strip(s, [(0, *a) for a in p], [(-k.depth, *a) for a in p], S if k.depth < .5 else 'lioz'); s.t[j:] = [mixed(own(y, 1) if z0 < 0 else (.99, .99, .99), (1 if i < len(p) else .72) * (.74 if k.depth > 1 else 1)) for i in range(len(s.v) - j)]      # darker towards the pane. A half-round window stands on the ledge of the attic base: no sill of its own, two faces in one plane flicker
        if k.mat: s.add(P(-k.depth, ring), [list(range(len(ring)))], k.mat)
    m.join(s, (o, 0, 0))
def band(m, y, k, o, foot=None, n=16):
    """Raised band round an arch: flat, with a small rim outside; with a foot it runs down beside the opening too."""
    n = finer(k, n); j = len(m.v); foot = k.zs if foot is None else foot; rows = [[(o + p, *q) for q in arched(y, k, k.band * t, foot, n)] for t, p in ((0, 0), (0, .034), (.76, .034), (.79, .05), (.97, .05), (1, 0))]
    for a, b in zip(rows, rows[1:]): strip(m, a, b, S)
    for i, g in ((0, 1), (-1, -1)): m.add([(o, *rows[0][i][1:])] + [r[i] for r in rows[1:]], [list(range(len(rows)))[::g]], S)
    if k.z0 < 2: m.t[j:] = [own(y, 2)] * (len(m.v) - j)
def mitre(path, i, closed=True):
    """Direction and length by which corner i of a plan line (o, y) moves per metre of projection. Outside is on the right hand."""
    p = np.array(path, float); n = len(p); d = [p[i % n] - p[(i - 1) % n], p[(i + 1) % n] - p[i % n]]
    if not closed: d = [d[1]] * 2 if i == 0 else [d[0]] * 2 if i == n - 1 else d
    a, b = (np.array([v[1], -v[0]]) / np.linalg.norm(v) for v in d); return (a + b) / (1 + a @ b)
def sweep(m, path, prof, ij=None, mat=S, stones=0, seed=1, ease=.008, caps=True):
    """Moulding along a plan line, mitred at every corner: prof = [(projection, z)...] from bottom to top.
    ij = (first, last) corner of a closed line; without it the line is open and its ends are capped.
    ease: width of the chamfer on outer corners. A closed line gives the one at a cut to the part that starts there.
    stones: length of the blocks of the hanging slab (all that projects more than .5): dark joints, and every block a few millimetres out of line."""
    idx = range(len(path)) if ij is None else range(ij[0], ij[1] + 1); k = len(prof); rows = []; dark = set(); rnd = random.Random(seed); out = (0, 0)
    def row(q, w): rows.append([(*(q + w * (d + out[0] * (d > .5))), z + out[1] * (d > .5)) for d, z in prof])
    for i in idx:
        q, w = np.array(path[i % len(path)], float), mitre(path, i, ij is not None); u, v = [(lambda d: d / (np.linalg.norm(d) or 1))(np.array(path[b % len(path)], float) - path[a % len(path)]) for a, b in ((i - 1, i), (i, i + 1))]
        if ease and (ij is not None or 0 < i < len(path) - 1) and u[0] * v[1] - u[1] * v[0] > .5:
            row(q - u * ease, w)
            if i != idx[-1]: row(q + v * ease, w)
        else: row(q, w)
        if not stones or i == idx[-1]: continue
        e = np.array(path[(i + 1) % len(path)], float) - q; l = np.linalg.norm(e); e /= l; n = np.array([e[1], -e[0]]); c = round((l - 1.8) / stones)      # no joint within .9 of a corner, where the mitre cuts across
        for j in range(c + 1 if c > 0 else 0):
            t = .9 + (l - 1.8) * (j + rnd.uniform(-.22, .22) * (0 < j < c)) / c; row(q + e * (t - .008), n); dark.add(len(rows)); row(q + e * t, n); out = (0, 0) if j == c else (rnd.gauss(0, .003), rnd.gauss(0, .003)); row(q + e * (t + .008), n)
    m.add([p for r in rows for p in r], [[j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1] for j in range(len(rows) - 1) for i in range(k - 1)], mat, tint=[(.12, .105, .09) if j in dark and d > .5 else (1, 1, 1) for j in range(len(rows)) for d, _ in prof])      # joints of the slab are dark, not cut: a cut shows its sunlit side as a white line
    if ij is None and caps: m.add(rows[0], [list(range(k))], mat); m.add(rows[-1], [list(range(k))[::-1]], mat)
def step(m, y, o0, o1, z0, z1): m.add([(o0, y, z0), (o1, y, z0), (o1, y, z1), (o0, y, z1)], [[0, 1, 2, 3]], S)      # face between two wall planes, left plane first
def panel(m, y, o, w, z0, z1, k=1.):
    """Moulded frame round a field: a proud outer band that slopes down to the field (303)."""
    j = len(m.v); nest(m, on(o), y - w / 2, y + w / 2, z0, z1, [(d * k, h) for d, h in ((0, 0), (0, .078), (.012, .092), (.044, .096), (.056, .072), (.072, .068), (.084, .03), (.108, .024), (.116, 0))], 'lioz', False)
    m.t[j:] = [tuple(a * b for a, b in zip(own(y, z0), (.94, .94, .92)))] * (len(m.v) - j)      # cream like the pilasters, not brown like the field (303)
def base(z):
    """Attic base on its slab, from 303: big roll, hollow, small roll."""
    roll = lambda z0, r, x, n: [(x + r * math.cos(t), z0 + r + r * math.sin(t)) for t in np.linspace(-1.4, 1.4, n)]
    return [(.17, z + .005), (.17, z + .165), (.125, z + .17)] + roll(z + .17, .068, .115, 6) + [(.125, z + .315), (.125, z + .33), (.095, z + .355), (.085, z + .39), (.095, z + .425), (.105, z + .435)] + roll(z + .435, .036, .085, 5) + [(.06, z + .512), (.06, z + .55), (.02, z + .575), (0, z + .62)]
def pilaster(m, path, foot, z, top=ARCHI):
    """Pedestal, base, and the shaft as one piece of stone up to the capital: it reads one of the four pilasters of skin.pier, laid round its corners. No caps: they would lie in the wall and cover its joints."""
    y = float(np.mean([p[1] for p in path])); k = len(m.f); sweep(m, path, [(.17, foot), (.17, z)], caps=False); painted(m, k, lambda _, v: v if foot < .5 else v - foot + G); j = len(m.v); sweep(m, path, [(.17, z), (.17, z + .165)] + base(z)[2:], caps=False); m.t[j:] = [tuple(a * b for a, b in zip(own(y, 3), (.74, .635, .515) if .30 < q[2] - z < .40 else (.80, .80, .79))) for q in m.v[j:]]      # ochre in the hollow (303)
    p = [np.array(q, float) for q in path]; line = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): u, v = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b); line += [b - u * .008, b + v * .008] if u[0] * v[1] - u[1] * v[0] > .5 else [b]
    line.append(p[-1]); at = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(line, line[1:])])]; at = (int(abs(y) * 10) % 4 + .5) / 4 + (at - at[-1] / 2) / (4 * PIER) * min(1, 1.66 / at[-1])
    strip(m, [(*q, z + .62) for q in line], [(*q, top) for q in line], 'pier'); m.uv.update({i: [(at[a], (m.v[q][2] - 2.3) / 9.2) for a, q in zip((i - len(m.f) + len(line) - 1 + d for d in (0, 1, 1, 0)), m.f[i])] for i in range(len(m.f) - len(line) + 1, len(m.f))})
def flat(o0, o1, a, b): return [(o0, a), (o1, a), (o1, b), (o0, b)]      # plan line of a pilaster
def string(m, y0, y1, o): run(m, [(o + d * 1.16, STRING[0] + z) for d, z in ((0, 0), (.035, 0), (.035, .05), (.055, .06), (.055, .15), (.065, .16), (.08, .20), (.11, .25), (.155, .29), (.165, .295), (.165, .315), (.19, .32), (.205, .335), (.205, .40), (.19, .42), (0, .44))], y0, y1, S, step=99)
def plinth(m, y0, y1, o, doors=(), out=.06):
    """Foot of the wall in one flat face: its slabs and joints are painted (skin.plinth), because a bevel a pixel wide catches the low sun as a white line."""
    e = [y0] + [v for d in doors for v in (d - DOOR.a, d + DOOR.a)] + [y1]; k = len(m.f)
    for a, b in zip(e[::2], e[1::2]): run(m, [(o - .03, FOOT), (o + out, FOOT), (o + out, PLINTH - .012), (o + out - .010, PLINTH - .002), (o - .03, PLINTH - .012)], a, b, S, step=99)
    painted(m, k, lambda y, z: z)
def painted(m, k, v, shift=0., mat='plinth'):
    H = WALLPIC if mat == 'plinth' else 2.62
    """Upright faces made since face k read the painted slabs of the foot; v(y, z): height in that picture; mat: 'plinth', or 'pile' for the grey blocks at the steps."""
    for i in range(k, len(m.f)):
        p = np.array([m.v[a] for a in m.f[i]]); n = np.cross(p, np.roll(p, -1, 0)).sum(0); n = n / (np.linalg.norm(n) + 1e-12)
        if m.m[i] == S and abs(n[2]) < .3 and max(v(y, z) for _, y, z in p) < 1.74: g = 0 if abs(n[0]) > .5 else 1 if n[1] < 0 else -1; m.m[i] = mat; m.uv[i] = [((y + g * o + shift) / 11.6, (v(y, z) + .9) / H) for o, y, z in p]
def inset(poly, d):
    """Move edge i (from corner i to i + 1, counterclockwise) inwards by d[i]."""
    p = np.array(poly, float); e = np.roll(p, -1, 0) - p; e /= np.linalg.norm(e, axis=1)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); out = []
    for i in range(len(p)):
        a, b = n[i - 1], n[i]; k = a[0] * b[1] - a[1] * b[0]; out.append(p[i] + (b * d[i] if abs(k) < .05 else np.array([b[1] * d[i - 1] - a[1] * d[i], a[0] * d[i] - b[0] * d[i - 1]]) / k))
    return out
GROOVE = .07                                         # depth of the joints between the bands: with less the dark wall behind the stones fights with them from the far end of the square
def block(m, poly, edges, o, gap=.0115, deep=GROOVE, tint=(1, 1, 1), shift=0.):
    """One facing stone; no chamfer, thinner than a pixel it only sparkles. edges, one letter per side: j = open joint, e = free end at an opening, f = runs on or is covered."""
    r = [P(o - h, inset(poly, [j * (k == 'j') for k in edges])) for h, j in ((deep, gap * .8), (0, gap + .003))]; n = len(poly)
    m.add(r[0] + r[1], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n) if edges[i] == 'j'], 'joint', tint=[mixed(JOINT, .3)] * n + [mixed(JOINT, .15 + .45 * ((poly[0][0] * 3.7 + poly[0][1] * 9.1) % 1))] * n)      # brown, paler in places (303); the sun grazes the front: without a dark side every groove lights up as a white line
    m.add(r[1], [list(range(n))], 'plinth', tint=tint, uv=[((y + shift) / 11.6, (z + .9) / WALLPIC) for _, y, z in r[1]])
    for i in range(n):
        if edges[i] == 'e': j = (i + 1) % n; m.add([r[0][i], r[0][j], r[1][j], r[1][i]], [[0, 1, 2, 3]], S, tint=mixed(tint, .95))
def worn_corner(q, e, rnd):
    """A few stones at an opening have lost a corner between joint and jamb (303): a straight flake, a rounded hollow or a stepped break, legs of unequal length."""
    at = [i for i in range(len(q)) if {e[i - 1], e[i]} == {'j', 'e'}]
    if not at or rnd.random() > .15: return q, e
    i = rnd.choice(at); c = np.array(q[i], float); u, v = ((np.array(p, float) - c) / math.dist(p, c) for p in (q[i - 1], q[(i + 1) % len(q)])); l, k = rnd.uniform(.015, .055), rnd.uniform(.01, .035); a, b = c + u * l, c + v * k; kind = rnd.randrange(3)
    cut = [a, b] if kind == 0 else [a, c + (u * l + v * k) * rnd.uniform(.2, .35), b] if kind == 1 else [a, c + u * l * .55 + v * k * .25, c + u * l * .35 + v * k * .75, b]
    return q[:i] + [tuple(p) for p in cut] + q[i + 1:], e[:i] + 'j' * (len(cut) - 1) + e[i:]
RAYS = [math.pi * (i + .5) / 11 for i in range(5)]    # eleven wedge stones round every arch, angles from the vertical (306)
def rustic(m, y0, y1, o, ops, seed=3):
    """Banded ground floor from the plinth to the string course: level joints that bend into a fan round each arch."""
    rnd = random.Random(seed + round(y0 * 10)); s = Mesh(); J, T = JOINTS, JOINTS[11]; ys = [y0] + [(a[0] + b[0]) / 2 for a, b in zip(ops, ops[1:])] + [y1]
    pierced(m, y0, y1, FOOT, STRING[0] + .1, o - GROOVE, [(y, k._replace(depth=k.depth - GROOVE)) for y, k in ops], tint=JOINT, mat='joint'); tones = {}
    def put(q, e, key=None):
        t = tone(rnd, .2); t = tones.setdefault(key, t) if key else t; block(m, *worn_corner(q, e, rnd), o + rnd.gauss(0, .0015), rnd.uniform(.0055, .0115), tint=t)      # key: a stone that is built in two halves, one tone
    for (yc, k), ya, yb in zip(ops, ys, ys[1:]):
        for i in range(7): put([(ya, J[i]), (yc - k.a, J[i]), (yc - k.a, J[i + 1]), (ya, J[i + 1])], 'jejf', (i, round(ya, 2))); put([(yc + k.a, J[i]), (yb, J[i]), (yb, J[i + 1]), (yc + k.a, J[i + 1])], 'jfje', (i, round(yb, 2)))
        r = k.a + k.band * .9; on_arc = lambda a, b: [(r * math.sin(t), k.zs + r * math.cos(t)) for t in np.linspace(a, b, 4)]; bend = lambda i, z: min((z - k.zs) * math.tan(RAYS[i]), (yb - ya) / 2 - .03)
        put([(yc + y, z) for y, z in on_arc(-RAYS[0], RAYS[0]) + [(bend(0, T), T), (-bend(0, T), T)]], 'fffjjj')
        for g, w in ((1, yb - yc), (-1, yc - ya)):      # right half, then the left one mirrored
            cells = [(on_arc(RAYS[0], RAYS[1]) + [(bend(1, T), T), (bend(0, T), T)], 'fffjjj')]
            for i in range(1, 5):
                lo, hi = J[11 - i], J[12 - i]; end = [(bend(i + 1, lo), lo)] if i < 4 else []
                cells.append((on_arc(RAYS[i], RAYS[i + 1] if i < 4 else math.pi / 2) + end + [(w, lo), (w, hi), (bend(i, hi), hi)], 'fffj' + 'j' * len(end) + 'fjj'))
            for c_, (q, e) in enumerate(cells): q = [(yc + g * y, z) for y, z in q]; put(*((q, e) if g > 0 else (q[::-1], e[-2::-1] + e[-1])), key=(11 - c_, round(yc + g * w, 2)) if c_ else None)
    put([(y0, T), (y1, T), (y1, STRING[0] + .01), (y0, STRING[0] + .01)], 'jfff')
def surrounds(m, ops, o, n=16):
    for y, k in ops: band(m, y, k, o, STRING[1] if k is FIRST else None, n)

# ---------------------------------------------------------------- lines that run round the whole building
def plan(portico):
    """Frieze (with the portico) or attic base (without) as a closed line in the front's kit frame, from the west corner of the front eastwards."""
    a, b = CROWN['pav'], CROWN['link']; l, r, back = ATTIC_STEP; c = a - b; w = X1 - PILASTERS[-1][0]
    front = [(a, X0), (a, PAV_L[1]), (b, PAV_L[1])] + ([(b, PF[0]), (PFRIEZE, PF[0]), (PFRIEZE, PF[1]), (b, PF[1])] if portico else [(b, l), (b - back, l), (b - back, r), (b, r)]) + [(b, PAV_R[0]), (a, PAV_R[0]), (a, X1)]
    ys = [Y0 + w, Y0 + w, SIDE_MID[0], SIDE_MID[0], SIDE_MID[1], SIDE_MID[1], Y1 - w, Y1 - w, Y1]; inn = [0, c, c, 0, 0, c, c, 0, 0]
    return front + [(WALL - y, X1 - d) for y, d in zip(ys, inn)] + [(WALL - y, X0 + d) for y, d in zip(ys, inn)][::-1]
ENT, ATT = plan(True), plan(False)
SHELF = 13.61                                        # small moulding on the hanging slab; under the pediment the cornice stops here
CORNICE = [(0, 12.92), (.02, 12.92), (.03, 12.95), (.075, 13.02), (.10, 13.045), (.10, 13.08), (.21, 13.08), (.22, CORN), (.22, 13.26), (.235, 13.275), (.285, 13.33), (.30, 13.365), (.585, 13.365), (.60, 13.38), (.60, 13.54), (.625, 13.55), (.63, SHELF), (.655, 13.645), (.70, 13.675), (PROJ, 13.70), (PROJ, LIP)]      # right end of 306, enlarged ten times
ARCHITRAVE = [(.05, ARCHI), (.05, 11.605), (.065, 11.62), (.075, 11.655), (.09, 11.665), (.09, 11.80), (.105, 11.81), (.115, 11.845), (.145, 11.88), (.15, 11.89), (.15, 11.945), (.135, 11.955), (.135, 11.97), (.18, 11.975), (.18, FRIEZE - .01), (0, FRIEZE + .01)]      # two bands and a crowning moulding (314)
ENTABLATURE = [(-.5, ARCHI)] + ARCHITRAVE + CORNICE + [(-.1, CORN_TOP + .02)]
INSET = .16                                          # attic wall behind its base course
ATTIC_BASE = [(.17, 13.80), (.17, 13.915), (.155, 13.93), (0, 13.945), (0, SILL - .012), (-.012, SILL), (-.52, SILL)]
ATTIC_CROWN = [(-.4, 17.12), (-.10, 17.12), (-.10, 17.17), (-.085, 17.19), (-.04, 17.235), (-.025, 17.24), (-.025, ATTIC), (-.08, 17.285), (-.08, 17.57), (-.05, 17.58), (-.045, 17.61), (0, 17.65), (.04, 17.665), (.04, 17.72), (.07, 17.76), (.12, 17.83), (.17, 17.865), (.20, 17.87), (.20, ATTIC_TOP - .02), (.185, ATTIC_TOP), (0, ATTIC_TOP + .03), (0, PARAPET - .01), (-.01, PARAPET), (-.5, PARAPET + .03)]
def attic(m, ij): sweep(m, ATT, ATTIC_BASE, ij); sweep(m, ATT, ATTIC_CROWN, ij)
WALLTOP, ATTIC_WALL = ARCHI + .1, (SILL, ATTIC - .1)
def attic_pilaster(m, y, w, o):
    box(m, o, o + .10, y - w / 2, y + w / 2, SILL, ATTIC - .1, S, .01); box(m, o, o + .12, y - w / 2 - .02, y + w / 2 + .02, SILL, SILL + .10, S, .012)
    run(m, [(o + d, z) for d, z in ((.10, 17.03), (.115, 17.04), (.115, 17.06), (.14, 17.10), (.155, 17.115), (.155, 17.20), (0, 17.21))], y - w / 2 - .035, y + w / 2 + .035, S)

# ---------------------------------------------------------------- the front
def openings(l, y0, y1): return [v for v in l if y0 < v < y1]
def pavilion(east):
    m = Mesh(); y0, y1 = (PAV_R[0], X1 - SIDE) if east else (X0 + SIDE, PAV_L[1]); inside = lambda l: openings(l, y0, y1); doors = inside(DOORS)
    low = sorted([(y, GROUND) for y in inside(WINDOWS)] + [(y, DOOR) for y in doors]); up = [(y, FIRST) for y in inside(WINDOWS + DOORS)]; o = CROWN['pav'] - INSET; edge = PILASTERS[4:] if east else PILASTERS[:4]
    rustic(m, y0, y1, PAV, low); pierced(m, y0, y1, STRING[0] + .1, WALLTOP, PAV, up); surrounds(m, low + up, PAV); string(m, y0, y1, PAV)
    for d in doors: box(m, PAV - DOOR.depth, PAV + .07, d - DOOR.a, d + DOOR.a, FOOT, .235, S, .012); box(m, PAV - DOOR.depth, PAV + .10, d - DOOR.a, d + DOOR.a, .235, DOOR_FOOT, S, .015)
    for a, b in edge:
        s = Y0 + b - a; line = [(WALL - s, X0 + SIDE), (WALL - s, X0), (PIL, X0), (PIL, b), (PAV, b)] if a == X0 else [(PAV, a), (PIL, a), (PIL, X1), (WALL - s, X1), (WALL - s, X1 - SIDE)] if b == X1 else flat(PAV, PIL, a, b); pilaster(m, line, FOOT, PLINTH)
    for (_, a), (b, _) in zip(edge, edge[1:]):      # under the windows the plinth comes forward to the pilasters' pedestals, only beside the door it stays back (303, 325)
        d = openings(doors, a, b); e = .1 if d else .165; plinth(m, a + e, b - e, PAV, d, out=.03 if d else PIL - PAV + .17)
    for y, _ in up: panel(m, y, PAV, *GARLAND)
    ya, yb = (y0 + INSET, X1 - INSET) if east else (X0 + INSET, y1 - INSET); lun = [(y, LUNETTE) for y in inside(LUNETTES)]; pierced(m, ya, yb, *ATTIC_WALL, o, lun); surrounds(m, lun, o)
    for y in inside(RELIEFS): panel(m, y, o, *RELIEF, 1.2)
    for y, w in ATTIC_PILASTERS:
        if ya < y < yb: attic_pilaster(m, y, w, o)
    j = PAV_R[0] if east else PAV_L[1]; step(m, j, *((0, PAV) if east else (PAV, 0)), FOOT, WALLTOP); step(m, ya if east else yb, *((o - .15, o) if east else (o, o - .15)), *ATTIC_WALL)
    sweep(m, ENT, ENTABLATURE, (8, 9) if east else (0, 1), stones=1.7, seed=11 + east); attic(m, (8, 9) if east else (0, 1)); return m
def link(east):
    m = Mesh(); y0, y1 = (BACK[1], PAV_R[0]) if east else (PAV_L[1], BACK[0]); ys = openings(WINDOWS, y0, y1); low, up = ([(y, k) for y in ys] for k in (GROUND, FIRST))
    rustic(m, y0, y1, 0, low); pierced(m, y0, y1, STRING[0] + .1, WALLTOP, 0, up); surrounds(m, low + up, 0); plinth(m, y0, y1, 0, out=.03); string(m, y0, y1, 0); sweep(m, ENT, ENTABLATURE, (6, 8) if east else (1, 3), stones=1.7, seed=13 + east)
    for y in ys: panel(m, y, 0, *GARLAND)
    return m
def attic_middle():
    """Attic wall between the pavilions; behind the pediment it lies a little further back."""
    m = Mesh(); q = CROWN['link'] - INSET; l, r, back = ATTIC_STEP; e = [PAV_L[1] - INSET, l + INSET, r - INSET, PAV_R[0] + INSET]
    for i, (a, b) in enumerate(zip(e, e[1:])): ops = [(y, LUNETTE) for y in openings(LUNETTES, a, b)]; o = q - back * (i == 1); pierced(m, a, b, *ATTIC_WALL, o, ops); surrounds(m, ops, o)
    step(m, e[1], q, q - back, *ATTIC_WALL); step(m, e[2], q - back, q, *ATTIC_WALL); attic(m, (1, 8))
    for a, b in BLANKS: panel(m, (a + b) / 2, q - back, b - a, SILL + .25, BLANK_TOP, 1.4)
    return m

# ---------------------------------------------------------------- joinery, iron and small things, most of them shared meshes
DOOR_FOOT = .28
def room(rnd): return rnd.randrange(8) if rnd.random() < .68 else rnd.randrange(8, 16)      # rooms of skin.rooms: a third with a curtain or blind (315)
BLINDS = {('win_first', -20.04): 13, ('win_first', 14.23): 12, ('win_ground', 29.08): 14, ('win_attic', -12.71): 15}      # the only windows with a blind, half down
def wall_at(y): return PAV if y < PAV_L[1] or y > PAV_R[0] else 0
def windows():
    """Joinery as instances; glass as one mesh, because no two panes hang alike."""
    rnd = random.Random(1846); g = Mesh(); out = []; low, up = casement(GROUND.zs - GROUND.z0, .39), casement(FIRST.zs - FIRST.z0, .68); lun = lunette(); rows = [('win_ground', low, WINDOWS, GROUND), ('win_first', up, WINDOWS + DOORS + BAYS, FIRST), ('win_attic', lun, LUNETTES, LUNETTE)]
    for name, (m, panes), ys, k in rows:
        at = [(wall_at(y) if k is not LUNETTE else CROWN['pav' if wall_at(y) else 'link'] - INSET, y, k.z0) for y in ys]; out.append((name, m, 'front', at))
        for o, y, z in at: glaze(g, rnd, y, z, o - (.21 if k is LUNETTE else .255), panes, 2 * k.a, k.zs + k.rise - k.z0, BLINDS.get((name, y), room(rnd)))
    m, fan = door(DOOR.zs - DOOR_FOOT, [(.67, 1.17), (1.48, 2.75), (2.94, 3.36)]); at = [(PAV, y, DOOR_FOOT) for y in DOORS]; out.append(('door_pavilion', m, 'front', at))
    for o, y, z in at: glaze(g, rnd, y, z, o - .33, fan, 2 * DOOR.a, 4.6, 3)
    return out + [('railing', railing(), 'front', [(wall_at(y), y, STRING[1]) for y in WINDOWS + DOORS + BAYS]), ('glass', g, 'front')]
def roof_rail():
    """Safety railing all round the roof."""
    m = Mesh(); k, z, e = WALL - Y0 - .45, 18.4, .45; b = WALL - Y1 + e; line = [(b, X0 + e), (k, X0 + e), (k, X1 - e), (b, X1 - e), (b, X0 + e)]
    for h, r in ((.88, .021), (.46, .008)):
        for a, b in zip(line, line[1:]): tube(m, [(*a, z + h), (*b, z + h)], r, 'steel', 5)
    for a, b in zip(line, line[1:]):
        n = round(math.dist(a, b) / 1.85)
        for i in range(n): tube(m, [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, h) for h in (z, z + .88)], .016, 'steel', 4)
    return m
def details():
    m = Mesh(); q = CROWN['link'] - INSET - ATTIC_STEP[2]
    for y in (ATTIC_STEP[0] + .13, ATTIC_STEP[1] - .13):      # rain boxes in front of the attic mouldings, pipe below (314)
        box(m, q + .30, q + .42, y - .07, y + .07, 17.12, 18.08, 'lead', .012, True); box(m, q, q + .42, y - .07, y + .07, 17.05, 17.17, 'lead', .012, True); box(m, q + .29, q + .43, y - .085, y + .085, 18.02, 18.08, 'lead', .01, True)
        prism(m, [(y - .05, 16.82), (y + .05, 16.82), (y + .085, 17.0), (y + .085, 17.05), (y - .085, 17.05), (y - .085, 17.0)], q, q + .15, 'lead', .01); tube(m, [(q + .075, y, 15.0), (q + .075, y, 16.85)], .05, 'lead', 8)
    return m
def carved(name, at, frame='front'):
    """Copies of a carved piece: at = [(o, y, z)...], the middle of each."""
    return (name, relief(name), frame, at)
HEADS = [0, 1, 2, 3, 4, 0, 2, 4, 1, 3, 0, 1, 3, 0, 2, 1, 4]      # heads of the garland panels from left to right (303, 306); those behind the portico are not readable in any photo
def ornament():
    z = lambda k: (k[1] + k[2]) / 2; ys = sorted(WINDOWS + DOORS + BAYS); f = (FRIEZE + CORN) / 2 - .07; q = CROWN['link'] - INSET
    out = [carved(f'garland_{k}', [(wall_at(y), y, z(GARLAND)) for y, h in list(zip(ys, HEADS))[1:] if h == k]) for k in range(5)] + [('garland_w', relief('garland_0'), 'front', [(wall_at(ys[0]), ys[0], z(GARLAND))])]      # the westernmost stands in shade: its own, paler tone
    out += [carved('rosette', [(PFRIEZE, y, f) for y in BAYS]), carved('leafspan', [(PFRIEZE, (a + b) / 2, f) for a, b in zip(BAYS, BAYS[1:])]), carved('end_l', [(PFRIEZE, BAYS[0] - .895, f)]), carved('end_r', [(PFRIEZE, BAYS[4] + .895, f)])]
    return out + [carved(n, [(q, y, MASK_Z) for y in MASKS[i::3]]) for i, n in enumerate(('mask_a', 'mask_b', 'mask_c'))] + [carved(n, [(CROWN['pav'] - INSET, y, z(RELIEF))]) for n, y in zip(('night', 'dusk', 'noon', 'dawn'), RELIEFS)]
def build():
    caps = capital(False); y = [(a + b) / 2 for a, b in PILASTERS]; cases = [(PIL, v, 2.31) for v in (y[1], y[2])]
    return [('pavilion_w', pavilion(False), 'front'), ('link_w', link(False), 'front'), ('attic', attic_middle(), 'front'), ('link_e', link(True), 'front'), ('pavilion_e', pavilion(True), 'front'), ('details', details(), 'front'), ('roof_rail', roof_rail(), 'front'),
            ('cap_front', caps, 'front', [(PAV, v, ARCHI) for v in y]), ('case_1', poster_case(0), 'front', cases[:1]), ('case_2', poster_case(1), 'front', cases[1:])] + ornament() + windows()
