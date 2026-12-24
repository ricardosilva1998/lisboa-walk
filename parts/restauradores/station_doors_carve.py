# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Hand-carved pieces of the station's street level, as real shapes: vine, vine leaves, acanthus scrolls, square flowers, the uncial letters (photos 446 and 459).
Every piece is drawn flat: o out of the stone, y to the right, z up; bend() lays it along an arch. Fixed random seed, no two pieces are quite equal."""
from station_base import *          # noqa: F403
from station_base import K, math, np
R = np.random.default_rng(1890)
SHADE, HOLE = (.80, .77, .73), (.15, .105, .072)               # ground between the carving, drilled holes
A = lambda *p: np.array(p, float)
def spline(p, n=4):
    """Smooth line through the points (any number of columns), n steps per span."""
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]
    return np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])] + [p[-1:]])
def rib(m, p, w, sec, o0=0., h=1., mat='dressed', tint=(1, 1, 1), caps=True, smooth=True):
    """Low bar along the flat line p, half width w (one or per point); sec = [(across -1..1, height)...] from left to right, heights times h over o0."""
    p = np.asarray(p, float); n, k = len(p), len(sec); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; w, h, o0 = (np.broadcast_to(np.asarray(q, float), (n,)) for q in (w, h, o0)); x, z = np.asarray(sec, float).T
    v = [(o0[i] + h[i] * z[j], p[i, 0] + t[i, 1] * w[i] * x[j], p[i, 1] - t[i, 0] * w[i] * x[j]) for i in range(n) for j in range(k)]; f = [[i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j] for i in range(n - 1) for j in range(k - 1)]
    if caps: f += [list(range(k))[::-1], [(n - 1) * k + j for j in range(k)]]
    m.add(v, f, mat, smooth, tint)
ROUND = [(math.cos(a), math.sin(a)) for a in np.linspace(math.pi, 0, 6)]
STEM = [(-1, 0), (-.90, .72), (-.46, 1), (0, .68), (.46, 1), (.90, .72), (1, 0)]      # two ribs with a groove
def dome(m, y, z, r, h, o=0., n=6, tint=(1, 1, 1)):
    v = [(o + a * h, y + b * r * math.cos(t), z + b * r * math.sin(t)) for a, b in ((-.1, 1.), (.68, .78)) for t in np.arange(n) * math.tau / n] + [(o + h, y, z)]
    m.add(v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n] for i in range(n)], 'dressed', True, tint)
def berry(m, y, z, r, h, o):
    """Grape: five-sided, blunt top, 9 triangles."""
    t = np.arange(5) * math.tau / 5 + R.uniform(0, 1); v = [(o - .012, y + r * math.cos(a), z + r * math.sin(a)) for a in t] + [(o + h * .62, y + r * .62 * math.cos(a), z + r * .62 * math.sin(a)) for a in t[::2]]
    m.add(v, [[0, 1, 5], [1, 2, 6, 5], [2, 3, 6], [3, 4, 7, 6], [4, 0, 5, 7], [5, 6, 7]], 'dressed', True)
def hole(m, y, z, r, o):
    """Drilled by hand: no two are equally big or quite round."""
    a, b, c = r * R.uniform(.65, 1.1), r * R.uniform(.65, 1.1), R.uniform(0, 3); y, z = y + R.uniform(-.3, .3) * r, z + R.uniform(-.3, .3) * r
    m.add([(o, y + a * math.cos(t) * math.cos(c) - b * math.sin(t) * math.sin(c), z + a * math.cos(t) * math.sin(c) + b * math.sin(t) * math.cos(c)) for t in np.arange(5) * math.tau / 5], [list(range(5))], 'dressed', False, HOLE)
def drill(m, y, z, l, w, a=0., n=6):
    """Dark hole laid on whatever is carved in m so far: l long along a, w wide."""
    top = n > 5; t = np.array([(f[0], f[k], f[k + 1]) for f in m.f for k in range(1, len(f) - 1)]); P = np.asarray(m.v, float); B, C, D = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]; d = (C[:, 1] - B[:, 1]) * (D[:, 2] - B[:, 2]) - (D[:, 1] - B[:, 1]) * (C[:, 2] - B[:, 2]); d = np.where(abs(d) < 1e-12, 1e-12, d); v = []
    for q in [*np.arange(n) * math.tau / n + .2, *[None] * top]:
        e, f = (0, 0) if q is None else (l / 2 * math.cos(q) * R.uniform(.85, 1.1), w / 2 * math.sin(q) * R.uniform(.85, 1.1)); y1, z1 = y + e * math.cos(a) - f * math.sin(a), z + e * math.sin(a) + f * math.cos(a)
        s = ((y1 - B[:, 1]) * (D[:, 2] - B[:, 2]) - (D[:, 1] - B[:, 1]) * (z1 - B[:, 2])) / d; u = ((C[:, 1] - B[:, 1]) * (z1 - B[:, 2]) - (y1 - B[:, 1]) * (C[:, 2] - B[:, 2])) / d; ok = (s >= -.01) & (u >= -.01) & (s + u <= 1.01); v.append((np.max((B[:, 0] + s * (C[:, 0] - B[:, 0]) + u * (D[:, 0] - B[:, 0]))[ok], initial=0.) + .004, y1, z1))
    m.add(v, [[i, (i + 1) % n, n] for i in range(n)] if top else [list(range(n))], 'dressed', False, HOLE)
LOBE = [(-1, 0), (-.62, .82), (0, 1), (.62, .82), (1, 0)]      # round lobe
VEIN = [(-1, 0), (-.93, .50), (-.42, .52), (0, 1), (.42, .52), (.93, .50), (1, 0)]      # hollow lobe with a raised vein
def petal(m, y, z, a, l, w, h, bow=0., sec=LOBE, prof=((0, .55, .55), (.40, 1, .85), (.78, .84, 1.), (1, .10, .45)), o=0., tint=(1, 1, 1)):
    """One lobe of a leaf from (y, z) along a, l long, half width w, bent by bow on its way; prof = (along, width, height)."""
    rib(m, [(y + l * u * math.cos(a + bow * u), z + l * u * math.sin(a + bow * u)) for u, _, _ in prof], [w * q[1] for q in prof], sec, o, [h * q[2] for q in prof], tint=tint, caps=False)
def capleaf(m, h, w, d, tint=(1, 1, 1)):
    """Leaf of a capital, h high: a middle lobe whose tip rolls out, two lobes beside it, no holes."""
    for f in (-1, 1): petal(m, 0, h * .10, math.pi / 2 - f * .62, h * .66, w * .50, d * .75, f * .14, tint=tint)
    petal(m, 0, 0, math.pi / 2, h, w * .52, d, 0, VEIN, ((0, .8, .5), (.35, 1, .6), (.70, .85, 1.0), (.90, .75, 1.75), (1, .35, 1.25)), tint=tint)
def tie(m, a, b, r, o, strands=5, bow=.02):
    """Twisted cord bound round the stems, from a to b."""
    n = strands * 2 + 1; q = np.linspace(0, 1, n); p = A(*a) + (A(*b) - A(*a)) * q[:, None]; d = (A(*b) - A(*a)); d /= np.hypot(*d); e = A(d[1], -d[0]); v = []
    for i, s in enumerate(q):
        for j, t in enumerate(np.linspace(-.25, math.pi + .25, 5)): g = r * (1 + .24 * math.cos((s * strands + (i % 2) * 0) * math.tau + (t - 1.57) * 1.3)) * (.75 if i in (0, n - 1) else 1); u = p[i] - e * g * math.cos(t); v.append((o + bow * math.sin(math.pi * s) + g * math.sin(t) * .85, *u))
    m.add(v, [[i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5] for i in range(n - 1) for j in range(4)] + [list(range(5))[::-1], [(n - 1) * 5 + j for j in range(5)]], 'dressed', True)
def leaf(m, y, z, a, s, o=0., h=.04, lobes=5, eyes=2, n=3, tint=(1, 1, 1), broad=1.):
    """Pointed leaf of vine or oak: stalk at (y, z), pointing along a, s long. A raised rib in every lobe, holes drilled between them."""
    k = lobes * n; th = np.linspace(-2.35, 2.35, k + 1); c, d = math.cos(a), math.sin(a); v = []; jit = R.uniform(.92, 1.08, k + 1); at = lambda x, w: (y + c * x - d * w, z + d * x + c * w)
    for i, t in enumerate(th):
        lob = abs(math.cos(math.pi * (i / n - lobes / 2))); r = s * (.41 + .14 * math.cos(t)) * (.62 + .44 * lob ** .8) * jit[i]
        for q, e in ((1., -.15), (.93, .60 + .06 * lob), (.45, .74 + .30 * lob)): v.append((o + h * e, *at(r * q * math.cos(t) + s * .42, r * q * math.sin(t) * 1.12 * broad)))
    j = 3; v.append((o + h * .72, *at(s * .30, 0))); m.add(v, [[i * j + e, (i + 1) * j + e, (i + 1) * j + e + 1, i * j + e + 1] for i in range(k) for e in range(2)] + [[i * j + 2, (i + 1) * j + 2, len(v) - 1] for i in range(k)] + [[k * j + e, e, e + 1, k * j + e + 1] for e in range(2)] + [[k * j + 2, 2, len(v) - 1]], 'dressed', True, tint)
    for i in (range(n, k, n) if eyes > 2 else (n * (lobes // 2 + int(R.integers(2)) * (lobes % 2)),) if eyes else ()): x, w = v[i * j][1:]; hole(m, x, w, s * .058, o + .003)      # drilled deep in the notches
def acanthus(m, p, w, h, o=0., lobes=4, side=0, tint=(1, 1, 1), curl=.0, eyes=True):
    """Long serrated leaf along the line p (tip last), half width w, height h; side -1 or 1 keeps the teeth on one edge only. curl lifts the tip off the wall."""
    n = lobes * 3; q = spline(p, 6); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; g = np.linspace(0, s[-1], n + 1); q = np.c_[np.interp(g, s, q[:, 0]), np.interp(g, s, q[:, 1])]; t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; v = []
    for i in range(n + 1):
        u = i / n; env = math.sin(math.pi * min(1, .16 + .84 * u) ** .8) ** .75 if i < n else .03; saw = (i % 3) / 2; tooth = .52 + .53 * saw; lift = curl * u ** 2
        for x, e in ((-1, -.1), (-.86, .72), (-.45, 1.), (0, .66), (.45, 1.), (.86, .72), (1, -.1)):
            k = w * env * (tooth if side == 0 or x * side > 0 else .72); fwd = .30 * w * abs(x) * saw * env; v.append((o + h * (e if abs(x) < 1 else e) * (.45 + .55 * env) + (lift if abs(x) < 1 else 0), q[i, 0] + t[i, 1] * k * x + t[i, 0] * fwd, q[i, 1] - t[i, 0] * k * x + t[i, 1] * fwd))
    m.add(v, [[i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7] for i in range(n) for j in range(6)], 'dressed', True, tint)
    for i in range(1, lobes if eyes else 1):
        j = (2 if i % 2 else 4) if side == 0 else 4 if side > 0 else 2; c = v[(i * 3 + 1) * 7 + j]; hole(m, c[1], c[2], w * R.uniform(.07, .13), c[0] + .0015)
# ---------------------------------------------------------------- the vine
UNIT, HALF = .617, .262                                      # one heart of the vine: length and half width
def heart(fine=False):
    """One bay of the vine: two double stems tied twice, a cup with a heart of grapes in the middle, small bunches at the ends."""
    m = Mesh(); j = lambda q=.012: R.uniform(-q, q); X, Y = HALF, UNIT; u0 = j(.01)
    for s in (1, -1):
        w = [(.22, .755, .115), (.27, .88, .125), (.46, .965, .12), (.72, .94, .125), (.90, .80, .115), (.84, .62, .115), (.55, .47, .115), (.24, .335, .125), (.17, .21, .135), (.34, .085, .125), (.60, .035, .12), (.83, .10, .12), (.86, .20, .115)]
        q = spline([(s * (a + j(.02)) * X, (b + u0 + j(.007)) * Y, c) for a, b, c in w], 3); q = q if fine else q[::2]; r = np.interp(np.linspace(0, 1, len(q)), [0, .1, .5, .9, 1], [.040, .050, .053, .048, .038]) * R.uniform(.96, 1.05); rib(m, q[:, :2], r, STEM, 0., q[:, 2] - .012)
        acanthus(m, [(s * .60 * X, .955 * Y), (s * .84 * X, .985 * Y), (s * 1.04 * X, 1.012 * Y)], .034, .080, .02, 1); acanthus(m, [(s * .60 * X, .035 * Y), (s * .34 * X, .075 * Y), (s * .10 * X, .02 * Y)], .028, .08, .03, 1)
        c = s * .87 * X; tie(m, (c - .045, .205 * Y), (c + .045, .205 * Y), .017, .085, 2)                     # little cup and grapes where the stem ends
        rib(m, [(c, .20 * Y), (c, .25 * Y), (c, .305 * Y)], [.030, .040, .052], [(-1, 0), (-.9, .75), (-.4, 1), (.4, 1), (.9, .75), (1, 0)], 0., [.085, .10, .092])
        for a, b in ((-.022, .328), (.020, .326), (-.024, .366), (.022, .368), (.0, .350), (.0, .402)): berry(m, c + a + j(.003), b * Y + j(.003), .0205, .048, .056)
    for z, b, r in ((.755 + u0, .34, .020), (.275 + u0, .42, .020)): tie(m, (-b * X, (z + j(.008)) * Y), (b * X, (z + j(.008)) * Y), r, .100, 6, .018)
    z = (.735 + u0) * Y; rib(m, [(0, z), (0, z - .045), (0, z - .088), (0, z - .100)], [.066, .070, .094, .104], [(-1, 0), (-.94, .74), (-.5, 1), (0, .92), (.5, 1), (.94, .74), (1, 0)][::1], 0., [.088, .108, .104, .070])
    [acanthus(m, [(s * .070, z - .072), (s * .100, z - .088), (s * .135, z - .080)], .017, .080, .02, 1) for s in (1, -1)]
    for i, (k, d) in enumerate(((4, .121), (5, .155), (3, .189), (2, .220), (1, .246))): [dome(m, (a - (k - 1) / 2) * .0310 + j(.002), z - d + j(.002), .0190, .054, .066 - .004 * i) for a in range(k)]
    prism(m, [(0, z - .275), (.045, z - .215), (.076, z - .140), (.066, z - .09), (-.066, z - .09), (-.076, z - .140), (-.045, z - .215)], 0, .066, 'dressed', .012, SHADE); return m
def endblock(w):
    """The rolled leaf the vine stands on, wavy lower edge, two curls."""
    m = Mesh(); n = 29; v = []
    for i, x in enumerate(np.linspace(-1, 1, n)):
        g = .5 + .5 * math.cos(x * math.pi * 5); k = .5 + .5 * math.cos(x * math.pi * 2.5 + .6)
        for e, o in ((-.125 + .040 * g, 0), (-.115 + .042 * g, .075), (-.075 + .02 * g, .120 - .030 * g), (-.03, .105 + .020 * k), (.02, .135 + .012 * k), (.060 - .012 * g, .110), (.075 - .010 * g, 0)): v.append((o, x * w / 2, e))
    m.add(v, [[(i + 1) * 7 + j, (i + 1) * 7 + j + 1, i * 7 + j + 1, i * 7 + j] for i in range(n - 1) for j in range(6)] + [list(range(7)), [(n - 1) * 7 + j for j in range(7)][::-1]], 'station_marble', True)
    for x in (-.47, .43): q = [(x * w / 2 + r * math.cos(t), -.018 + r * math.sin(t)) for t, r in zip(np.linspace(-2.4, 4.6, 12), np.linspace(.050, .016, 12))]; rib(m, q, .011, ROUND, .095, .040, 'station_marble'); hole(m, *q[-1], .009, .1365)
    return m
def bend(m, src, path, s0, r0, flip=False):
    """Lay a flat piece on a line of (y, z) points: its z runs along the line from s0, its y away from the opening, 0 at r0. flip: upside down."""
    p = np.asarray(path, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; e = outward(p); v = np.asarray(src.v, float); g = -1 if flip else 1; t = s0 + g * v[:, 2]; r = r0 + g * v[:, 1]; t2 = np.clip(t, 0, s[-1])
    y, z, a, b = (np.interp(t2, s, q) for q in (p[:, 0], p[:, 1], e[:, 0], e[:, 1])); l = np.hypot(a, b); a, b = a / l, b / l; x = t - t2; q = Mesh(); q.join(src); q.v = list(zip(v[:, 0], y + a * r - b * x, z + b * r + a * x)); m.join(q)
def cord(m, path, r, w, o, pitch=.138, tint=(1, 1, 1)):
    """Half-round twisted cord on the stone along a line round an opening, r outside it, half width w: every strand is a slanting ridge."""
    q = off(resample(path, .02)[0], r); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; e = outward(q); k = max(1, round(s[-1] / pitch)); v = []
    for i in range(2 * k + 1):
        for x, h, d in ((-1, 0, -.75), (-.60, .85, -.42), (.60, .85, .42), (1, 0, .75)): t = np.clip((i / 2 + d) * s[-1] / k, 0, s[-1]); f = 1.0 if i % 2 else .30; y, z, a, b = (np.interp(t, s, c) for c in (q[:, 0], q[:, 1], e[:, 0], e[:, 1])); v.append((o + w * h * f * 1.05 - (.01 if not h else 0), y + a * w * x * (.80 + .20 * f), z + b * w * x * (.80 + .20 * f)))
    m.add(v, [[i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4] for i in range(2 * k) for j in range(3)], 'dressed', True, [tuple(a * (1 if i % 2 else .62) for a in tint) for i in range(2 * k + 1) for _ in range(4)])
# ---------------------------------------------------------------- leaves, scrolls, flowers
BAY = .128                                                   # one leaf of the outer band; it is .16 long, so each covers a fifth of the next
def bandleaf(kind):
    """Leaf of the outer band: five round lobes, drilled holes of unequal size between them (photo 446). Points along +z from (0, 0)."""
    m = Mesh(); j = lambda q: R.uniform(-q, q); k = 1 if kind % 2 else -1; P = ((0, .000, 0., .160, .031, .066), (1, .018, .78, .132, .032, .058), (-1, .012, .84, .124, .032, .060), (1, .004, 1.62, .086, .026, .048), (-1, .004, 1.75, .080, .027, .050))
    for f, z, a, l, w, h in P: petal(m, 0, z, math.pi / 2 - k * f * (a + j(.08)), l * (1 + j(.06)), w * (1 + j(.08)), h * (1 + j(.10)), k * f * (.30 + j(.12)) if f else j(.25), sec=[(-1, 0), (-.5, .95), (.5, .95), (1, 0)], prof=((0, .6, .55), (.55, 1, 1.), (.88, .72, .85), (1, .12, .05)))
    for f, a, d, l, w in ((1, .40, .084, .028, .010), (-1, .44, .070, .020, .012), (1, 1.18, .058, .024, .012), (-1, 1.30, .048, .017, .012))[:3 + kind % 3 % 2]: t = math.pi / 2 - k * f * (a + j(.06)); drill(m, d * math.cos(t), .008 + d * math.sin(t), l * R.uniform(.8, 1.2), w * R.uniform(.8, 1.2), t, 5)
    return m
def band(l, n):
    """The outer band drawn straight, l long with n leaves: a thin wavy stem, leaves to its left and right in turn."""
    m = Mesh(); K_ = [bandleaf(i) for i in range(4)]; q = np.linspace(0, l, 3 * n + 1); rib(m, [(.046 * math.cos(math.pi * z / (l / n)), z) for z in q], .009, [(-1, 0), (0, 1), (1, 0)], 0., .058, caps=False)
    for i in range(n): f = 1 - i % 2 * 2; put(m, K_[int(R.integers(4))], -f * .052, (i + .12) * l / n, f * (-.60 + R.uniform(-.08, .08)), False, R.uniform(-.002, .004))
    return m
def put(m, src, y, z, a=0., mirror=False, o=0.):
    """Set a flat piece on the wall, turned by a; mirror swaps its left and right first."""
    q = Mesh(); q.join(src, mirror=mirror); c, s = math.cos(a), math.sin(a); q.v = [(e + o, y + c * u - s * v, z + s * u + c * v) for e, u, v in q.v]; m.join(q)
def acscroll(s):
    """Acanthus scroll that lies on the back of an arch, s long: a stem that rolls up over the arch, lobed leaves inside and behind it, a small roll at its foot. y = up the arch."""
    m = Mesh(); P = lambda a: [(x * s, z * s) for x, z in a]; j = lambda q=.02: R.uniform(-q, q); c = (.17, .27)
    sp = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t, r in zip(np.linspace(-1.5, 5.6, 17), np.linspace(.245, .055, 17))]; q = np.array(P([(-.48, .055), (-.28, .045), (-.06, .035)] + sp)); n = len(q); rib(m, q, np.interp(np.linspace(0, 1, n), [0, .25, .7, 1], [.030, .050, .040, .020]) * s, STEM, 0., np.interp(np.linspace(0, 1, n), [0, .3, 1], [.12, .20, .22]) * s)
    dome(m, (c[0] + .01) * s, c[1] * s, .055 * s, .24 * s, 0, 8)
    for t, r0, r1 in ((.35, .20, .085), (1.65, .19, .08), (2.9, .17, .075), (4.3, .15, .07)): acanthus(m, P([(c[0] + r0 * math.cos(t), c[1] + r0 * math.sin(t)), (c[0] + (r0 * .75) * math.cos(t + .45), c[1] + r0 * .75 * math.sin(t + .45)), (c[0] + r1 * math.cos(t + 1.1), c[1] + r1 * math.sin(t + 1.1))]), .092 * s, .185 * s, 0, 2, eyes=t < 2)
    acanthus(m, P([(.02, .06), (-.10, .20 + j()), (-.14, .34), (-.09, .47 + j())]), .125 * s, .17 * s, 0, 3, curl=.03); acanthus(m, P([(-.10, .05), (-.24, .15), (-.33, .26 + j()), (-.33, .35)]), .108 * s, .16 * s, 0, 3, curl=.02); acanthus(m, P([(-.28, .05), (-.40, .12), (-.50, .20 + j())]), .080 * s, .14 * s, 0, 2)
    c2 = (-.545, .085); q = np.array(P([(-.40, .06), (-.47, .02)] + [(c2[0] + r * math.cos(t), c2[1] + r * math.sin(t)) for t, r in zip(np.linspace(-1.2, -6.6, 10), np.linspace(.082, .025, 10))])); rib(m, q, np.linspace(.034, .018, len(q)) * s, STEM, 0., .15 * s); dome(m, c2[0] * s, c2[1] * s, .028 * s, .17 * s, 0, 6); return m
# ---------------------------------------------------------------- uncial letters
LW, LH, WIDE = .56, .485, 1.14                                           # width and height of a letter
def fat(m, p, w, bead=True):
    """Broad stroke: raised edge on both sides, sunk between, a row of beads. p in the letter's box 0..1, w = widths in metres."""
    q = spline([(a * LW, b * LH) for a, b in p], 4 if len(p) > 3 else 1); w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(w)), w) / 2; n = len(q); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; v = []
    for i in range(n):
        k = lambda d: max(0, w[i] - d) if w[i] > .034 else w[i] * max(0, 1 - d / .034)
        for x, o in ((-w[i], 0), (-w[i], .066), (-k(.006), .076), (-k(.015), .074), (-k(.022), .056), (k(.022), .056), (k(.015), .074), (k(.006), .076), (w[i], .066), (w[i], 0)): v.append((o, q[i, 0] + t[i, 1] * x, q[i, 1] - t[i, 0] * x))
    m.add(v, [[i * 10 + j, i * 10 + j + 1, i * 10 + j + 11, i * 10 + j + 10] for i in range(n - 1) for j in range(9)] + [list(range(10))[::-1], [(n - 1) * 10 + j for j in range(10)]], 'dressed', False, (1.05, 1.04, 1.02))
    if not bead: return
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; k = round((s[-1] - .05) / .068); g = np.linspace(.035, s[-1] - .035, k)
    for u in g:
        r = min(.027, np.interp(u, s, w) - .022)
        if r > .011: dome(m, np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1]), r, .024, .055, 7, (1.05, 1.04, 1.02))
def thin(m, p, r=.013, ball=0.):
    """Hair line of a letter, with a knob where it curls up."""
    q = spline([(a * LW, b * LH) for a, b in p], 4) if len(p) > 2 else A(*[(a * LW, b * LH) for a, b in p]); r = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, np.size(r)), np.atleast_1d(r)); rib(m, q, r, [(-1, 0), (-.95, .78), (-.4, 1), (.4, 1), (.95, .78), (1, 0)], 0., .072, tint=(1.05, 1.04, 1.02))
    if ball: dome(m, *q[-1], ball, .078, 0, 8, (1.05, 1.04, 1.02))
BOWL = [('fat', [(.50, .955), (.22, .86), (.085, .52), (.20, .15), (.50, .045)], (.030, .100, .128, .100, .030))]
ROUNDED = BOWL + [('fat', [(.46, .955), (.66, .84), (.745, .52), (.72, .22), (.80, .06)], (.030, .085, .118, .100, .040)), ('thin', [(.48, .045), (.60, .10), (.70, .24)], .013), ('thin', [(.70, .80), (.80, .92), (.90, 1.0), (.97, .97)], (.030, .020, .011), .020), ('thin', [(.76, .10), (.86, .02), (.97, .05)], (.030, .018, .010), .016)]
AA = [('thin', [(.0, .90), (.10, .985), (.35, .955), (.70, .965), (1.02, 1.0)], (.010, .020, .022, .020, .010)), ('thin', [(.27, .95), (.235, .50), (.19, .05)], .014), ('thin', [(.39, .95), (.355, .50), (.31, .05)], .014), ('fat', [(.72, .955), (.735, .5), (.75, .045)], (.125, .125, .125)), ('thin', [(.235, .45), (.45, .47), (.64, .45)], .013), ('thin', [(.36, .36), (.50, .37), (.64, .36)], .010),
      ('fat', [(.17, .90), (.055, .72), (.10, .56), (.20, .50)], (.030, .072, .070, .026)), ('thin', [(.02, .0), (.12, .045), (.40, .035), (.44, .0)], (.010, .018, .018, .010)), ('thin', [(.53, .0), (.62, .045), (.88, .045), (.98, .0)], (.010, .018, .018, .010))]
FOOT = [('thin', [(.0, .01), (.10, .05), (.34, .045), (.44, .0)], (.010, .019, .019, .010))]
FLAG = [('thin', [(.02, .80), (.08, .95), (.22, .965), (.38, .94)], (.012, .022, .020, .014), 0.)]
GLYPH = {'E': ROUNDED + [('thin', [(.17, .44), (.67, .60)], .012)], 'C': ROUNDED, 'Ç': ROUNDED, 'A': AA, 'Ã': AA,
 'S': [('fat', [(.78, .80), (.52, .93), (.22, .78), (.34, .56), (.66, .45), (.80, .24), (.58, .06), (.34, .10)], (.034, .070, .125, .110, .110, .125, .070, .030)), ('thin', [(.70, .86), (.80, .82), (.86, .93), (.95, 1.0)], (.018, .024, .018, .010), .018), ('thin', [(.42, .06), (.24, .10), (.18, .24), (.27, .33), (.36, .27)], (.018, .024, .018, .012), .022), ('thin', [(.20, .13), (.08, .02), (.02, .03)], (.022, .014, .009))],
 'T': [('fat', [(.40, .76), (.17, .62), (.115, .36), (.26, .12), (.52, .045)], (.036, .095, .115, .095, .030)), ('fat', [(.50, .045), (.76, .12), (.88, .33), (.76, .54), (.60, .57)], (.030, .095, .115, .080, .030)), ('thin', [(.62, .57), (.48, .52), (.45, .40), (.54, .36)], (.018, .016, .013, .012), .024), ('fat', [(.02, .73), (.18, .83), (.42, .86), (.70, .83), (.90, .86)], (.022, .060, .092, .060, .024), False), ('thin', [(.86, .85), (.96, .90), (.985, .99), (.92, 1.0)], (.018, .016, .011), .017), ('thin', [(.22, .80), (.32, .94), (.46, .955), (.52, .88)], (.014, .017, .012), .015)],
 'O': [('fat', [(.50, .955), (.22, .86), (.085, .50), (.20, .15), (.50, .045)], (.040, .110, .132, .110, .040)), ('fat', [(.50, .045), (.80, .15), (.915, .50), (.78, .86), (.50, .955)], (.040, .110, .132, .110, .040)), ('fat', [(.36, .90), (.44, .72), (.36, .56), (.44, .50)], (.060, .062, .040, .016), False)],
 'N': FLAG + FOOT + [('fat', [(.23, .955), (.24, .5), (.22, .045)], (.118, .118, .118)), ('fat', [(.30, .84), (.52, .95), (.76, .84), (.82, .52), (.76, .20), (.86, .04)], (.024, .058, .112, .125, .095, .030)), ('thin', [(.36, .05), (.55, .07), (.76, .10)], .012), ('thin', [(.80, .10), (.90, .03), (1.0, .08)], (.024, .016, .010), .015)],
 'R': FLAG + FOOT + [('fat', [(.23, .955), (.24, .5), (.22, .045)], (.118, .118, .118)), ('fat', [(.30, .94), (.62, .95), (.82, .78), (.68, .56), (.34, .53)], (.026, .060, .112, .070, .026)), ('fat', [(.50, .54), (.74, .44), (.80, .22), (.78, .04)], (.026, .100, .118, .050)), ('thin', [(.52, .54), (.60, .30), (.70, .05)], .012), ('thin', [(.74, .08), (.88, .02), (1.0, .08)], (.026, .016, .010), .016)],
 'L': [('fat', [(.30, .93), (.29, .5), (.27, .06)], (.122, .122, .122)), ('thin', [(.02, .84), (.08, .96), (.30, .965), (.60, .93), (.98, 1.0)], (.012, .022, .022, .018, .009)), ('thin', [(.04, .0), (.14, .05), (.45, .05), (.72, .03), (.86, .10), (.90, .24), (.82, .30)], (.010, .020, .022, .024, .020, .014), .020)]}
def glyph(ch):
    """One letter, LW x LH, standing on z = 0, middle at y = 0."""
    m = Mesh(); [globals()[g[0]](m, *g[1:]) for g in GLYPH[ch]]; m.v = [(o, (y - LW / 2) * WIDE, z) for o, y, z in m.v]; return m
