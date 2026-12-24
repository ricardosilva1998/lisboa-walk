# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The sculpted figures of the Café Nicola front (photos 290, 291, 293, 295, 299): nicola_woman, nicola_man, dolphin, nicola_poet.
Photo 299 shows two different bronzes: a woman in a ruffled dress right, a man in a knee-long cape left. Metres, base at z 0, facing -Y, +X on the right as seen from the square.
B = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13, from the project root:
    B parts/buildings/figures.py clay <name> [voxel mm] [views]      grey pictures without Blender, cache/figures/clay_<name>.png
    python3 tools/slot.py blender -b --factory-startup -P parts/buildings/figures.py -- bake <name> [<name> ..]      cache/figures/<name>.npz and tex/<name>{,_n,_orm}.webp
    B parts/buildings/figures.py paint <name>                         colours again from the baked masks
The distance fields and the posable CC0 bodies come from parts/statues (sdf.py, body.py); posing, baking and unwrapping are adapted copies of theatre.py and sculpt.py there."""
import math, pathlib, sys, types
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'cache/figures'; TEX = HERE / 'tex'; sys.path.append(str(HERE.parent / 'statues')); sys.dont_write_bytecode = True
try: import bpy; BLENDER = True
except ImportError: BLENDER = False; sys.modules['bpy'] = types.ModuleType('bpy'); sys.modules['mathutils'] = types.ModuleType('mathutils'); sys.modules['mathutils'].Matrix = None
import body as body_
from body import basis, SIDE
from sdf import Field, ell, tube, frame, unit, smooth, spline, V
F4 = np.float32

# ---------------------------------------------------------------- bodies
def rest():
    """Blender: the two base bodies in their rest pose, for posing without Blender (theatre.rest)."""
    for sex in (0, 1):
        B = body_.Body(sex, 0); me = B.ob.data; fs = np.empty(len(me.polygons), np.int32); me.attributes['.sculpt_face_set'].data.foreach_get('value', fs)
        lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
        np.savez_compressed(OUT / f'rest{sex}.npz', v0=B.v0.astype('f4'), f=body_.tris(me), W=B.W, names=np.array(B.names), heads=np.array([B.bones[k][0] for k in B.names]), tails=np.array([B.bones[k][1] for k in B.names]),
                            parents=np.array([B.bones[k][2] or '' for k in B.names]), vi=vi, fsl=np.repeat(fs, lt), eye=B.eye, eyec=np.array(B.eyec), top=B.top, nose=B.nose, lips=B.lips,
                            ev=np.vstack([v for v, _ in B.eyes]).astype('f4'), ef=np.vstack([f for _, f in B.eyes]), en=[len(v) for v, _ in B.eyes], em=[len(f) for _, f in B.eyes])
class Rest(body_.Body):
    """A base body outside Blender, blended linearly (theatre.Rest)."""
    def __init__(s, sex):
        z = np.load(OUT / f'rest{sex}.npz'); s.v0 = z['v0'].astype(float); s.f = z['f']; s.W = z['W']; s.names = [str(k) for k in z['names']]; vi, fsl = z['vi'], z['fsl']; n = len(s.v0)
        s.bones = {k: (h, t, str(p) or None) for k, h, t, p in zip(s.names, z['heads'].astype(float), z['tails'].astype(float), z['parents'])}
        def has(a): m = np.zeros(n, bool); m[vi[fsl == a]] = True; return m
        s.has = has; s.eye, s.eyec, s.top, s.nose, s.lips = z['eye'], list(z['eyec']), float(z['top']), z['nose'], z['lips']; a = np.cumsum([0, *z['en']]); b = np.cumsum([0, *z['em']])
        s.eyes = [(z['ev'][a[i]:a[i + 1]].astype(float), z['ef'][b[i]:b[i + 1]]) for i in range(len(a) - 1)]; s.reset()
    def skin(s):
        out = np.zeros_like(s.v)
        for i, k in enumerate(s.names):
            m = s.W[:, i] > 0
            if m.any(): out[m] += s.W[m, i, None] * ((s.v[m] - s.bones[k][0]) @ s.rot_of(k).T + s.head_of(k))
        return [(out, s.f)] + [(s.to('head', v), f) for v, f in s.eyes]
def pose(sex, S, hips, fr, legs, arms, face, grow=1.05, fat=()):
    """Posed body, S times life size. fr: (front, up) of pelvis, spine, chest, neck, head; legs {side: (knee, ankle, toe)}; arms {side: (wrist, elbow, hand, palm, curl)}, places in the figure's metres. Answers meshes and joints."""
    B = Rest(sex); [B.fat(*x) for x in fat]
    if sex: B.soften(.9, .125)
    B.face(**face); B.grow(grow); B.at = np.array(hips, float) / S
    for k, (f, u) in zip(('pelvis', 'spine', 'chest', 'neck', 'head'), fr): f, u = unit(f), unit(u); B.set(k, frame(f - u * (f @ u), u))
    for d, (kn, an, toe) in legs.items():
        t = SIDE[d]; kn, an = np.array(kn) / S, np.array(an) / S; h = B.head_of('thigh' + t); q = unit(V(toe[0], toe[1], 0)); B.long['thigh' + t] = np.linalg.norm(kn - h) / B.len('thigh' + t); B.aim('thigh' + t, unit(kn - h), V(0, -1, 0), q, 1.)
        B.long['shin' + t] = np.linalg.norm(an - kn) / B.len('shin' + t); B.aim('shin' + t, unit(an - kn), V(0, -1, 0), q, 1.); B.G['foot' + t] = basis(unit(toe), V(0, 0, 1)) @ basis(V(0, -1, 0), V(0, 0, 1)).T
    for d, (wr, el, hand, palm, curl) in arms.items(): B.arm(d, np.array(wr) / S, np.array(el) / S - B.head_of('upper' + SIDE[d]), hand, palm, curl)
    J = {k: B.head_of(k) * S for k in B.bones}; J['eye'] = B.to('head', B.eye) * S; J['R'] = B.rot_of('head'); J['s'] = S * B.big; J['lip'] = B.lips - B.eye; J['H'] = lambda x, y, z: J['eye'] + J['R'] @ V(x, y, z) * J['s']      # head frame: from between the eyes, in life-size metres
    print({k: J[k].round(3).tolist() for k in ('eye', 'upperL', 'upperR', 'foreL', 'foreR', 'handL', 'handR', 'shinL', 'shinR')}, 'crown', J['H'](0, .08, .115).round(3)); return [(v * S, f) for v, f in B.skin()], J

# ---------------------------------------------------------------- cloth
def loft(rows, disp=None, lip=.8, hem=None):
    """Upright form of oval sections; rows (z, cx, cy, rx, ry). disp(angle, z): metres added outwards; angle 0 is the front, positive towards +X. hem(angle): how much higher the lower edge is there."""
    r = np.array(sorted(rows), float); zz = np.linspace(r[0, 0], r[-1, 0], 200); s = spline(r, 24); R = np.stack([np.interp(zz, s[:, 0], s[:, i]) for i in range(1, 5)], 1); m = .06
    def fn(X, Y, Z):
        q = [np.interp(Z, zz, R[:, i]).astype(F4) for i in range(4)]; x, y = (X - q[0]) / q[2], (Y - q[1]) / q[3]; d = (np.sqrt(x * x + y * y) - 1) * np.minimum(q[2], q[3])
        a = np.arctan2(x, -y)
        if disp: d = d - disp(a, np.broadcast_to(Z, d.shape))
        return np.maximum(np.maximum(d * F4(lip), F4(r[0, 0]) - Z + (hem(a).astype(F4) if hem else 0)), Z - F4(r[-1, 0]))
    lo = np.array([(R[:, 0] - R[:, 2]).min() - m, (R[:, 1] - R[:, 3]).min() - m, r[0, 0]]); hi = np.array([(R[:, 0] + R[:, 2]).max() + m, (R[:, 1] + R[:, 3]).max() + m, r[-1, 0]]); return lo, hi, fn
def pleats(seed, n, amp, wave=.10, sharp=2.2, spread=.5):
    """Hanging folds round a loft: uneven widths, round tops, narrow valleys, one side steeper. amp: function of z."""
    g = np.random.default_rng(seed); w = np.exp(g.normal(0, spread, n)); e = np.concatenate([[0], np.cumsum(w)]) / w.sum() * math.tau - math.pi; a = g.uniform(.45, 1., n) * np.clip(w / w.mean(), .5, 1.4); p = g.uniform(0, 6, 4); fade = g.uniform(-.12, .12, n)
    def fn(t, z):
        u = t + wave * (np.sin(5 * z + p[0]) + .6 * np.sin(11 * z + p[1] + 2 * t)); u = (u + math.pi) % math.tau - math.pi; c = np.interp(u, e, np.arange(n + 1)); i = np.minimum(c.astype(int), n - 1); f = (c - i) ** np.where(i % 2, .75, 1.3)
        return ((1 - np.abs(2 * f - 1) ** sharp) * a[i] * amp(z + fade[i])).astype(F4)
    return fn
def folds(f, lines, off=0.):
    """Single folds as relief on the finished surface: (points, half width, height); below 0 a valley. At each place the highest ridge and the deepest valley count."""
    R, D = np.zeros(f.n, F4), np.zeros(f.n, F4)
    for pts, r, h in lines:
        p = spline(np.array(pts, float), 5) if len(pts) > 2 else np.array(pts, float); p = f.hug(p); m = len(p); r = np.broadcast_to(np.interp(np.linspace(0, 1, m), np.linspace(0, 1, np.size(r)), np.ravel(r)), m); u = np.linspace(0, 1, m); hh = h * np.clip(np.minimum(u, 1 - u) / .22, 0, 1) ** .7
        for a, b, r0, r1, h0, h1 in zip(p, p[1:], r, r[1:], hh, hh[1:]):
            w = max(r0, r1); sl, X = f.box(np.minimum(a, b), np.maximum(a, b), w); e = b - a; k = np.clip(sum((x - F4(o)) * F4(c) for x, o, c in zip(X, a, e)) / F4(e @ e + 1e-9), 0, 1); q = np.sqrt(sum((x - F4(o) - k * F4(c)) ** 2 for x, o, c in zip(X, a, e))) / (r0 + k * F4(r1 - r0)); v = np.clip(1 - q, 0, 1); v = (v * v * (3 - 2 * v) if h > 0 else v ** 1.4) * (h0 + k * F4(h1 - h0)); T = R if h > 0 else D; T[sl] = np.maximum(T[sl], v) if h > 0 else np.minimum(T[sl], v)
    f.d -= R + D
def blur(a, r):
    for ax in range(3):
        for _ in range(2):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode='edge'), axis=ax, dtype=np.float64); n = a.shape[ax]; a = ((np.take(c, range(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, range(0, n), ax)) / (2 * r + 1)).astype(F4)
    return a
def dress(f, M, J, off, soft, head=.135):
    """Clothes on the body: grown by off, rounded so that no anatomy is left (BRIEF.md, Modesty); head and hands are left out, their own finer fields hold them."""
    g = f.like()
    for v, q in M: g.solid(v, q, .004, .10)
    d = blur(g.d, max(1, round(soft / f.h))) - F4(off); X = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]
    for c, r in [(J['H'](0, .06, .0), head)] + [(J['hand' + t] + .075 * unit(J['hand' + t] - J['fore' + t]), .088) for t in 'LR']: d = np.maximum(d, F4(r) - np.sqrt(sum((x - F4(o)) ** 2 for x, o in zip(X, c))))
    return d
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return (np.minimum(a, b) - h * h * k / 4).astype(F4)
def crop(M, lo, hi, h, k=.003):
    """A finer field round a head or a hand, cut out of the whole body."""
    f = Field(lo, hi, h)
    for v, q in M: f.solid(v, q, k, .04)
    return f
def strands(J, fn, amp, n):
    """Hair relief in the head frame: fn(x, y, z) is the coordinate across the locks."""
    R, e, s = J['R'], J['eye'], J['s']
    def disp(X, Y, Z, info=None):
        q = [((X - F4(e[0])) * F4(R[0, i]) + (Y - F4(e[1])) * F4(R[1, i]) + (Z - F4(e[2])) * F4(R[2, i])) / F4(s) for i in range(3)]; u = fn(*q) * n; u = u + .35 * np.sin(u * .37 + 3 * q[2] / .05); return (-amp * (np.abs(np.sin(u)) ** .7 * .7 + .5 * np.abs(np.sin(u * 2.3 + 1)) ** .8) + amp * .6).astype(F4)
    return disp
def edge(f, lo, hi, d=.02):
    """Cuts a fine field off inside its own box, so that it ends within the body."""
    for i, (g, a, b) in enumerate(zip(f.ax, lo, hi)): sh = [1, 1, 1]; sh[i] = -1; f.d = np.maximum(f.d, np.maximum(F4(a + d) - g, g - F4(b - d)).reshape(sh))
    return f
def lids(f, J, open_=.0045, low=0.):
    """Eyes that hold in the shade: a deep line above and below each ball, a thick upper lid, the mouth line cut deeper, nostrils."""
    H = J['H']; s = J['s']
    for d in (1, -1):
        L = lambda z, o, w=.0165: [H(d * (.031 + w * a), o + .010 * a * a + .003 * a * d * 0, z * (1 - a * a) - .001 * a) for a in np.linspace(-1, 1, 7)]
        f.add(tube(L(0., -.0015, .0135), .0042 * s, .0036 * s, V(0, 0, 1)), .001, sub=True); f.add(ell(H(d * .031, .0050, .0005), .0085 * s), .0005); f.add(ell(H(d * .031, -.0040, .0), .0026 * s), .0005, sub=True)      # opening, ball set back in it, drilled pupil
        f.add(tube(L(open_ + .0030 + low, -.0062), .0021 * s), .001); f.add(tube(L(-open_ - .0006, -.0042), .0016 * s), .001); f.add(tube(L(open_ + .0085 + low, -.001), .0024 * s), .002, sub=True)
    m = f.hug(np.array([H(x, J['lip'][1] - .03, J['lip'][2] + .0015 * math.cos(x * 180)) for x in np.linspace(-.021, .021, 9)]), toward=H(0, .06, J['lip'][2])); f.add(tube(m, .0021 * s), .0015, sub=True)      # mouth
SOLE = lambda f: np.maximum(f.d, -f.ax[2][None, None, :]).astype(F4)
def shoe(f, J, t, toe, buckle=True):
    """Low shoe with a heel, tongue and buckle over the bare foot."""
    a = J['foot' + t]; q = unit(V(toe[0], toe[1], 0)); n = V(-q[1], q[0], 0); P = lambda l, s, z: V(a[0], a[1], 0) + q * l + n * s + V(0, 0, z)
    f.add(tube([P(-.045, 0, .035), P(.02, 0, .045), P(.09, 0, .040), P(.150, 0, .028), P(.180, 0, .020)], [.031, .034, .038, .034, .016], [.034, .042, .034, .026, .016], V(0, 0, 1)), .006); f.add(tube([P(-.045, 0, .012), P(.05, 0, .006), P(.12, 0, .006), P(.178, 0, .007)], [.036, .034, .044, .024], [.012, .007, .007, .007], V(0, 0, 1)), .002)
    f.add(tube([P(.045, 0, .092), P(.085, 0, .072)], .026, .006, V(q[0], q[1], 1.)), .003)
    if buckle: f.add(tube([P(.075, s * .024, .070 + z) for s, z in ((-1, 0), (1, 0), (1, .016), (-1, .016), (-1, 0))], .0035), .001)

# ---------------------------------------------------------------- figures: each answers a list of meshes
def leaf(o, u, n, l, w, curl=0., cup=.25, lobes=2, t=.009, veins=2, notch=.38):
    """An acanthus leaf from o along u, its face towards n: ragged lobed outline, midrib and side veins, curled over towards n by the angle curl (radians, along a true arc), edges bent back by cup."""
    o = np.asarray(o, float); u = unit(u); n = np.asarray(n, float); n = unit(n - u * (u @ n)); v = np.cross(n, u)
    def fn(X, Y, Z):
        p = (X - F4(o[0]), Y - F4(o[1]), Z - F4(o[2])); s, a, q = [p[0] * F4(e[0]) + p[1] * F4(e[1]) + p[2] * F4(e[2]) for e in (u, v, n)]; aa = np.abs(a)
        if curl > 1e-3: R = l / curl; s, q = R * np.arctan2(s, R - q), R - np.hypot(s, R - q)
        k = np.clip(s / l, 0, 1)
        W = w * (.6 + .4 * smooth(0, .35, k)) * (1 - k ** 1.7) ** .85 * (1 - notch * np.abs(np.cos(math.pi * lobes * k + 2.0 * aa / w)) ** 3) + .002; b = np.clip(aa / W, 0, 1)
        th = t * (1 + .7 * np.exp(-(b / .22) ** 2) + .40 * np.abs(np.cos(math.pi * veins * b)) * (b > .2)) * (1.15 - .5 * k); q = q + cup * a * a / w
        return (np.maximum(np.maximum(np.abs(q) - th, aa - W), np.maximum(-s, s - l)) * .7).astype(F4)
    m = l + w; return o - m, o + m, fn
def frond(o, u, n, l, spread, ribs, r0=0., curl=0., t=.010, notch=.24, bow=.03, seed=0., rib_=1.3):
    """A carved fin or shell leaf: ribs fanning from o about the axis u by +-spread radians, face towards n, hollow webs, ragged pointed ends of uneven length, bowed towards n and curled over by the angle curl; r0 cuts the root away."""
    o = np.asarray(o, float); u = unit(u); n = np.asarray(n, float); n = unit(n - u * (u @ n)); v = np.cross(n, u)
    def fn(X, Y, Z):
        p = (X - F4(o[0]), Y - F4(o[1]), Z - F4(o[2])); s, a, q = [p[0] * F4(e[0]) + p[1] * F4(e[1]) + p[2] * F4(e[2]) for e in (u, v, n)]
        if curl > 1e-3: R = l / curl; s, q = R * np.arctan2(s, R - q), R - np.hypot(s, R - q)
        r = np.hypot(s, a) + 1e-6; ang = np.arctan2(a, s); c = (ang + spread) / (2 * spread) * ribs; rib = np.abs(np.cos(math.pi * c)) ** 1.1; i = np.floor(c + .5)
        ln = l * (1 - notch * (1 - rib) ** 1.4) * (.78 + .22 * np.sin(math.pi * np.clip(c / ribs, 0, 1) * .9 + .3)) * (1 + .09 * np.sin(5.3 * i + seed) + .03 * np.sin(c * 9.1 + seed))
        return (np.maximum(np.maximum(np.maximum(np.abs(q - bow * np.sin(np.clip(r / l, 0, 1.2) * 2.4)) - t * (1.0 + rib_ * rib ** 2 * np.clip(1.25 - r / l, .1, 1)), r - ln), r0 - r), (np.abs(ang) - spread - .06) * r) * .7).astype(F4)
    m = l * 1.1; return o - m, o + m, fn
def dolphin(h):
    f = Field((-.42, -.32, -.02), (.42, .24, 1.50), h); Y = V(0, -1, 0); g = np.random.default_rng(3)
    spine = [(-.02, .02, .24), (.03, .02, .46), (.025, .03, .64), (-.045, .035, .81), (-.135, .035, .95), (-.175, .03, 1.09), (-.145, .02, 1.21), (-.075, .01, 1.295), (-.01, .0, 1.335)]; w = [.165, .172, .150, .118, .088, .073, .060, .047, .036]
    at = lambda z: [np.interp(z, [p[2] for p in spine], q) for q in ([p[0] for p in spine], [p[1] for p in spine], w)]      # the body's middle and half width at a height
    def sail(o, u, n, l, spread, ribs, r0=0., curl=0., t=.011, wave=.06, bow=.03, seed=0., rib_=1.1, bend=0., roll=0., tear=.10):
        """A fleshy fin or leaf: round ribs fanning from o about u and sweeping sideways by bend radians towards the tip, one soft scallop per rib on an uneven, here and there torn edge that thins and rolls under (roll, as a part of l)."""
        o = np.asarray(o, float); u = unit(u); n = np.asarray(n, float); n = unit(n - u * (u @ n)); v = np.cross(n, u)
        def fn(X, Y_, Z):
            p = (X - F4(o[0]), Y_ - F4(o[1]), Z - F4(o[2])); s, a, q = [p[0] * F4(e[0]) + p[1] * F4(e[1]) + p[2] * F4(e[2]) for e in (u, v, n)]
            if curl > 1e-3: R = l / curl; s, q = R * np.arctan2(s, R - q), R - np.hypot(s, R - q)
            r = np.hypot(s, a) + 1e-6; ang = np.arctan2(a, s) - bend * np.clip(r / l, 0, 1.2) ** 1.5; c = (ang + spread) / (2 * spread) * ribs; rib = .5 + .5 * np.cos(math.tau * c); k = np.clip(c / ribs, 0, 1)
            ln = l * (.70 + .30 * np.sin(math.pi * k * .9 + .3)) * (1 - .5 * wave * (1 - rib) ** 2 + .05 * np.sin(c * 2.3 + seed) + .03 * np.sin(c * 5.1 + 2 * seed) - tear * smooth(.82, 1., np.sin(c * 1.9 + 2.3 * seed))); e = np.clip(r / ln, 0, 1.3)
            th = t * (1 + rib_ * rib * np.clip(1.25 - r / l, .1, 1)) * (.68 + .32 * smooth(1.02, .72, e)); q = q - bow * np.sin(np.clip(r / l, 0, 1.2) * 2.4) + roll * l * smooth(.55, 1.05, e) ** 2
            return (np.maximum(np.maximum(np.maximum(np.abs(q) - th, r - ln), r0 - r), (np.abs(ang) - spread - .06) * r) * .7).astype(F4)
        m = l * 1.15; return o - m, o + m, fn
    def scales(X, Y_, Z, info):
        L, a, R = info; r = np.zeros(L.shape, F4); p = .012; cw = .024; s = a * R
        for o in (0, 1):      # small domed discs larger than their cell, each tilted up to its free edge towards the tail, which lies over the next one; low, so the outline stays a smooth curve
            q = ((L / p + o) / 2) % 1; b = ((s / cw + .5 * o) % 1 - .5) * cw
            for j in (-1, 0, 1): y = (q - .5 - j) * 2 * p; r = np.maximum(r, np.clip(1 - (b / .0145) ** 2 - (y / .021) ** 2, 0, 1) ** .55 * (.12 + .88 * np.clip(y / .042 + .5, 0, 1) ** 2))
        worn = .30 + .70 * smooth(-.45, .35, np.sin(L * 15 + a * 2.1) * np.sin(a * 3.3 - L * 8 + 1) + .5 * np.sin(L * 37 + a * 5)); back = smooth(-.85, -.30, np.sin(a)); belly = smooth(.50, .90, -np.sin(a))
        return (-.0085 * r * worn * back * smooth(.15, .30, L) * smooth(1.22, 1.08, L) - .0045 * belly * smooth(.20, .32, L) * smooth(1.05, .80, L) * (.5 + .5 * np.cos(L / .036 * math.tau)) ** 1.5).astype(F4)      # and soft cross ribs on the belly
    f.add(tube(spine, w, [x * .92 for x in w], Y, 8, True), .02, disp=scales)
    f.add(ell((-.05, .0, .30), (.215, .185, .22)), .05); f.add(ell((-.20, -.015, .235), (.150, .150, .085), frame((-.95, 0, -.3), (-.3, 0, .95))), .04)      # heavy head and snout
    f.add(ell((-.18, -.15, .045), (.23, .19, .080), frame((0, -1, 0), (.18, 0, 1))), .012, sub=True)      # open mouth
    f.add(tube([(-.340, -.02, .190), (-.320, -.11, .172), (-.23, -.180, .128), (-.12, -.212, .088), (-.02, -.200, .064)], [.022, .032, .030, .026, .011], [.030, .036, .033, .028, .012], Y, 6, True), .008, disp=lambda X, Y_, Z, I: (-.010 * np.abs(np.cos(I[0] / .034 + .6)) ** .5 * smooth(.05, .10, I[0])).astype(F4))      # thick upper lip
    f.add(tube([(-.332 + .034 * (1 - a / 7) * math.cos(a), -.045, .215 + .034 * (1 - a / 7) * math.sin(a)) for a in np.linspace(-1.2, 5.2, 12)], np.linspace(.020, .011, 12)), .005)      # which rolls up into a curl at the snout
    f.add(tube([(-.32, -.06, .225), (-.24, -.158, .180), (-.13, -.198, .140), (-.03, -.195, .108)], [.010, .013, .013, .007]), .006)
    f.add(tube([(-.27, -.04, .030), (-.19, -.115, .034), (-.07, -.150, .028), (.06, -.13, .026)], [.020, .028, .026, .018], [.018, .022, .020, .016], V(0, 0, 1), 6, True), .008, disp=lambda X, Y_, Z, I: (-.007 * np.abs(np.cos(I[0] / .030)) ** .6).astype(F4))      # lower lip in short curled lobes
    [f.add(ell((-.255 + .055 * i, -.115 - .028 * i, .140 - .026 * i), (.013, .012, .022)), .004) for i in range(4)]      # teeth in the shade
    f.add(ell((-.27, -.115, .262), (.020, .018, .014)), .010)
    e = f.hug(np.array([(-.115, -.25, .325)]), toward=V(-.08, 0, .32))[0]; C = lambda r, a, o=0.: (e[0] + r * math.cos(a), e[1] - o + .55 * r * r / .17, e[2] + r * math.sin(a))      # the eye, looking at the square
    f.add(ell(C(0, 0), (.068, .034, .064)), .010, sub=True); [f.add(tube([C(r, a, o) for a in np.linspace(0, math.tau, 17)], t), .003) for r, t, o in ((.068, .014, .008), (.042, .0085, .0))]; f.add(ell(C(0, 0, -.012), (.026, .022, .026)), .003); f.add(ell(C(0, 0, .010), (.009, .008, .009)), .001, sub=True)      # deep-set eye in two rings
    f.add(tube([C(.090, a, .026 * math.sin(a) ** .5) for a in np.linspace(.05, 3.05, 11)] + [C(.090 - .012 * i, 3.05 + .5 * i, .012) for i in (1, 2, 3)], [.010, .016, .022, .026, .027, .026, .024, .021, .018, .015, .013, .011, .009, .007]), .004)      # heavy brow over it, curled in at the back
    for i, a in enumerate(np.linspace(.0, 3.0, 9)): f.add(leaf(C(.100, a, .020), V(math.cos(a + .35), -.15, math.sin(a + .35)), Y, .075, .024, .7, .3, 1, .006), .003)
    f.add(sail((e[0], e[1] + .012, e[2]), V(1, .40, -.22), V(-.35, -1, 0), .335, 1.05, 7, .09, 0, .012, .10, .035, 1., 1.0, .30, .03), .006); f.add(sail((e[0], e[1] - .012, e[2]), V(1, .42, -.30), V(-.35, -1, 0), .215, .95, 6, .075, 0, .011, .12, .030, 4., 1.0, .30, .04), .006)      # two ribbed leaf collars behind the cheek, their ribs swept upwards
    for i, z in enumerate(np.linspace(.40, 1.17, 17)):      # the frill: curling leaves of unequal size lying ON the body where scaled back meets belly, in an S from the cheek up to the tail
        k = i / 16; z += g.normal(0, .006); c = V(*at(z)); P3 = lambda z: V(at(z)[0], at(z)[1], z); T = unit(P3(z + .02) - P3(z - .02)); a0 = -.58 + .26 * math.sin(k * 5.2 + .4); ss = unit(np.cross(T, Y)); nr = math.sin(a0) * ss + math.cos(a0) * Y; bel = -(math.cos(a0) * ss - math.sin(a0) * Y); big = i % 3 != 1
        l = (.125 if big else .080) * (1 - .35 * k) * g.uniform(.85, 1.15); f.add(leaf(V(c[0], c[1], z) + nr * (c[2] * .93 + .010), -T * (.85 if big else .55) + bel * (.45 if big else .85) + nr * .10, -nr, l, l * (.40 if big else .46), .22 + .25 * g.random(), -.22, 2 if big else 1, .010), .004)
    f.add(sail((.085, -.045, .15), V(.725, -.05, .689), Y, .335, .50, 7, .03, 0, .016, .09, .040, 2., .8, .28, .035), .008); f.add(ell((.13, -.05, .20), (.05, .045, .06)), .02)      # side fin: fleshy ribs sweeping upwards to a wavy edge
    c = at(.47); f.add(sail((c[0] + c[2] * .35, .030, .43), V(.66, 0, .75), Y, .315, .50, 6, 0, 0, .016, .10, .030, 2., 1.2, .42, .04), .010); c = at(.74); f.add(sail((c[0] + c[2] * .2, .040, .70), V(.66, 0, .75), Y, .205, .48, 4, 0, 0, .015, .12, .025, 7., 1.2, .42, .05), .010)      # dorsal fin: two fleshy sails, ribs curving back towards the tail, wavy edge
    f.add(sail((-.045, .005, 1.285), V(.42, -.10, 1), V(1, -1, -.35), .45, .32, 4, 0, 3.1, .018, .09, .0, 3., .55, .0, .06, .16), .012)      # fluke: one soft leaf curled over to the right and forwards, its wavy, slightly torn edge rolling under
    f.add(leaf((-.050, .020, 1.315), V(-.42, .05, 1), V(0, -1, .2), .150, .058, .45, .30, 1, .015, 1, .25), .012)      # and a smaller upright leaf like a bud behind it
    f.add(ell((.04, .02, .02), (.29, .16, .10)), .02); f.add(ell((-.15, -.02, .0), (.17, .17, .035)), .02)
    for i, x in enumerate(np.linspace(-.27, .29, 9)): y = -.030 - .135 * math.sqrt(max(1 - ((x - .0) / .34) ** 2, 0)) * (.9 if i % 2 else 1); o_ = unit(V(x * .5, y, 0)); f.add(leaf((x, y + .01, -.01), o_ * .22 + V(.30 if i % 2 else -.30, 0, 1), o_, .135 + .040 * (i % 3), .055, .95, .35, 2, .010), .008)      # waves curling out round the foot
    P = f.hug(np.array([(-.24, -.16, .245), (-.16, -.22, .215), (-.06, -.24, .200), (.03, -.23, .215), (.10, -.20, .26), (-.01, -.23, .125), (.09, -.21, .145), (.17, -.16, .19), (.22, -.10, .11), (.14, -.19, .07)]), toward=V(-.02, 0, .26)); N = f.grad(P)
    for i, (p, n) in enumerate(zip(P, N)): f.add(leaf(p + n * .002, V(-.45 + .16 * i + .25 * math.sin(i * 2.1), 0, -1) , n, .095 + .035 * math.sin(i * 1.7) ** 2, .038 + .008 * (i % 2), .45 + .3 * (i % 3) / 2, .30, 2 - i % 2, .0075), .006)      # the cheek breaks up into curling leaves that run down into the foot
    f.d = SOLE(f); return [f.mesh()]

BARE = dict(nose=.8, big=1.08, bridge=.12, socket=.004, brow=.003, cheek=.002, jaww=1.0)
def nicola_woman(h, plain=False):
    M, J = pose(1, .945, (.035, .02, .845), [((-.35, -1, 0), (-.06, -.03, 1)), ((-.40, -1, 0), (-.22, -.10, 1)), ((-.45, -1, 0), (-.40, -.16, 1)), ((-.7, -1, -.1), (-.5, -.35, 1)), ((-.75, -.80, -.30), (-.10, -.32, 1))],
                {1: ((.055, -.03, .48), (.045, .06, .085), (.35, -1, -.12)), -1: ((-.075, -.07, .48), (-.09, -.01, .085), (-.25, -1, -.12))},
                {-1: ((-.215, -.235, 1.205), (-.40, -.10, 1.250), (.25, .10, .75), (.3, .9, .1), (.5, .8, .6)), 1: ((.075, -.20, .80), (.235, -.03, .99), (-.55, -.45, -.65), (-.1, .9, -.2), (.35, .45, .4))}, BARE, 1.07)
    f = Field((-.52, -.42, -.02), (.40, .34, 1.60), h); up = lambda a, b: lambda z: a * smooth(b[0], b[1], z)
    f.d = dress(f, M[:1], J, .014, .022)
    p = J['pelvis']; sk = pleats(5, 19, lambda z: .034 * smooth(1.0, .60, z) + .004)
    if not plain:
        f.add(loft([(.16, -.01, .01, .175, .165), (.30, .0, .01, .175, .165), (.50, .01, .0, .170, .156), (.72, .025, .0, .165, .145), (.90, .02, .0, .130, .108), (1.0, .0, -.01, .105, .085)], pleats(8, 26, lambda z: .020 * smooth(.95, .4, z))), .03)      # underskirt
        rag = lambda k, a: lambda t: a * (1 + np.sin(3 * t + k)) + .012 * np.abs(np.sin(9 * t + 2 * k + np.sin(4 * t)))
        for z, z1, r, n, k in ((.115, .30, .196, 27, 1), (.215, .37, .200, 23, 2)): q = pleats(20 + k, n, lambda zz, z=z, z1=z1: .048 * smooth(z1, z, zz), .16, 1.8, .6); f.add(loft([(z, -.005, .01, r + .012, r - .002), (z + .06, -.003, .01, r + .002, r - .012), (z1, .01, .01, r - .035, r - .048)], q, .7, rag(k, .014)), .003)      # two deep ruffles, ragged below
        ov = lambda t, z: sk(t, z) + .022 * np.sin(t * 2 + 1) * smooth(.75, .45, z); f.add(loft([(.325, .015, .01, .195, .178), (.40, .02, .01, .218, .192), (.60, .03, .005, .203, .176), (.78, .035, .0, .176, .150), (.92, .02, .0, .135, .110), (1.0, .0, -.01, .110, .088)], ov, .8, rag(4, .03)), .006)      # gathered overskirt
        c = (J['upperL'] + J['upperR']) / 2; T = J['neck']
        f.add(tube([J['upperR'] + V(-.05, -.01, -.03), T + V(-.02, .035, -.03), J['upperL'] + V(.045, .0, -.03)], [.075, .10, .085], [.055, .07, .06], V(-.3, -.5, 1)), .02)      # shoulder cape
        hg = lambda P, o=.0: f.hug(np.array(P, float), o, toward=J['chest']); K = [hg([T + V(.05, .0, .0), T + V(.05, -.10, -.05), T + V(.02, -.14, -.13), J['chest'] + V(.0, -.20, .03)]), hg([T + V(-.06, -.02, .0), T + V(-.05, -.12, -.05), T + V(-.02, -.14, -.12)])]
        [f.add(tube(q, np.linspace(.030, .014, len(q)), .012, V(-.35, -1, .3)), .008) for q in K]      # crossed kerchief
        f.add(tube([T + V(-.012 + .056 * math.cos(a), -.014 + .054 * math.sin(a), .020 + .012 * math.cos(a)) for a in np.linspace(0, math.tau, 15)], .018, .012), .006)      # collar band
        w = J['foreL']; f.add(tube([w + V(-.02, .0, .06), w + V(.0, .01, -.01), w + V(-.005, .0, -.07)], [.060, .072, .080], n=6), .012); f.add(tube([w + (J['handL'] - w) * k for k in (0, .5, .95)], [.050, .044, .036]), .01)
        w = J['foreR']; f.add(tube([w + (J['handR'] - w) * k for k in (-.05, .3, .62)], [.064, .066, .072]), .012); f.add(tube([w + (J['upperR'] - w) * k for k in (0, .5, 1)], [.066, .070, .075]), .014)
        E, W, U = J['foreL'], J['handL'], J['upperL']; N = [((U + V(.05, -.04, -.03)), (U * .5 + E * .5) + V(.02, -.07, 0), E + V(.0, -.07, .02)), ((U + V(.0, -.07, -.04)), (U * .6 + E * .4) + V(-.05, -.05, 0), E + V(-.06, -.04, .0))]
        ln = [(q, .022, .012) for q in N] + [((E + V(.07, -.03, .02), E + V(.0, -.08, -.01), E + V(-.06, -.05, .03)), .016, -.012), ((E + V(.07, -.03, -.03), E + V(.0, -.08, -.06), E + V(-.06, -.05, -.03)), .014, -.010)]
        g = np.random.default_rng(2); hp = []
        for i in range(7): z = .87 - .072 * i + g.normal(0, .014); d = .11 + .014 * i + g.normal(0, .018); hp.append(((.20, -.02, z), (.16, -.14, z - d * .62), (.05, -.21, z - d), (-.06, -.20, z - d * .92), (-.17, -.12, z - d * .35)))      # overskirt gathered up in swags at the left hip
        hp += [((-.05, -.15, .97), (-.02, -.19, .80), (-.10, -.19, .62), (-.13, -.17, .45)), ((.10, .02, .95), (.18, .04, .72), (.21, .05, .45)), ((.0, -.15, .96), (.07, -.18, .84), (.13, -.15, .76))]
        ln += [(q, (.012, .028, .018), .017) for q in hp] + [([V(*a) + V(.010, -.004, -.032) for a in q], (.010, .016, .010), -.024) for q in hp]
        ct = [(T + V(.03 + .035 * i, -.06 + .015 * i, -.03), T + V(.045 + .045 * i, -.12 + .025 * i, -.12), T + V(.04 + .03 * i, -.12 + .025 * i, -.24)) for i in range(3)]; C_ = [T + V(.0, .10, -.10), T + V(.10, .05, -.10), T + V(.17, -.03, -.10), T + V(.13, -.12, -.17), T + V(.04, -.16, -.24)]; ln += [(C_, .014, .012), ([a + V(.004, -.002, -.020) for a in C_], .012, -.016)] + [(q, .013, .010) for q in ct] + [([a + V(.016, .004, 0) for a in q], .009, -.012) for q in ct]
        e, w = J['foreR'], J['handR']; ln += [([e * (1 - k) + w * k + V(-.01, .02, .07), e * (1 - k) + w * k + V(.0, -.08, .02), e * (1 - k) + w * k + V(.03, -.02, -.08)], .014, h_) for k, h_ in ((.05, .012), (.16, -.014), (.28, .012), (.38, -.014), (.50, .010), (.58, -.012))]
        u = J['upperR']; ln += [([e * (1 - k) + u * k + V(0, .0, .08), e * (1 - k) + u * k + V(0, -.08, .0), e * (1 - k) + u * k + V(.03, -.03, -.08)], .015, h_) for k, h_ in ((.2, -.013), (.35, .011), (.5, -.013), (.7, .010), (.82, -.012))]
        folds(f, ln)
        for t, toe in (('L', (.35, -1)), ('R', (-.25, -1))): f.add(tube([J['shin' + t], J['foot' + t]], [.052, .038]), .01); shoe(f, J, t, toe, False)
    f.add(loft([(-.02, -.01, .01, .235, .125), (.022, -.01, .01, .230, .120)]), .002); f.d = SOLE(f); out = [f.mesh()]
    lo, hi = J['eye'] + V(-.19, -.17, -.24), J['eye'] + V(.19, .20, .19); k = crop(M, lo, hi, h * .5); H = J['H']; s = J['s']; R = J['R']; lids(k, J, .0040, -.0015)
    st = lambda fn, a=.006, n=95: strands(J, fn, a, n); swept = lambda x, y, z: np.arctan2(z - .02 + .5 * y, np.abs(x) * .5 + y + .06) * .11
    k.add(hair(J, (.106, .120, .108), (0, .082, .026), -.004, (.078, .120, .112), 120, 0.), .004)
    k.add(tube([H(.085 * math.cos(a), .052 + .0 * a - .046 * math.sin(a), .066 + .034 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .023 * s, .020 * s), .006, disp=st(lambda x, y, z: x + .4 * z, .005, 110))      # roll over the brow
    k.add(ell(H(0, .165, .030), V(.055, .045, .055) * s, R), .008, disp=st(lambda x, y, z: np.hypot(x, z - .03), .005, 120)); k.add(ell(H(0, .075, .108), V(.050, .048, .022) * s, R), .006)
    for a in np.linspace(-1.2, 1.2, 7): k.add(tube([H(.050 * math.sin(a), .055, .096 + .016 * math.cos(a)), H(.066 * math.sin(a), .048, .112 + .020 * math.cos(a)), H(.076 * math.sin(a), .058, .120 + .022 * math.cos(a))], [.012, .012, .004], .006, R @ V(0, -1, 0)), .002)      # small spiky comb
    out.append(edge(k, lo, hi).mesh())
    for t in 'LR': mid = J['hand' + t] + .07 * unit(J['hand' + t] - J['fore' + t]); lo, hi = mid - .165, mid + .165; g = crop(M[:1], lo, hi, h * .6); q = J['hand' + t] - J['fore' + t]; g.d = np.maximum(g.d, -sum((x.reshape([-1 if i == j else 1 for j in range(3)]) - F4(J['hand' + t][i])) * F4(unit(q)[i]) for i, x in enumerate(g.ax)) - .05); out.append(edge(g, lo, hi, .005).mesh())
    return [(v * 1.04, q) for v, q in out]

def hair(J, r=(.092, .110, .120), c=(0, .078, .002), low=-.100, face=(.079, .128, .120), n=95, parting=.010, rag=0., lock=0.):
    """A man's hair of about 1800: parted, over the ears to the collar, cut free of the face. lock: depth of the valleys between wavy locks; rag: how much the locks differ in length, so that the lower edge is not a helmet's rim."""
    H, R, s = J['H'], J['R'], J['s']; e = J['eye']
    def fn(X, Y, Z):
        x, y, z = [((X - F4(e[0])) * F4(R[0, i]) + (Y - F4(e[1])) * F4(R[1, i]) + (Z - F4(e[2])) * F4(R[2, i])) / F4(s) for i in range(3)]; E = lambda c, r: (np.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2) - 1) * min(r)
        u = np.arctan2(y - .05, np.abs(x) + .012) * .085 * n; u = u + .35 * np.sin(u * .37 + 3 * z / .05); st = -.0050 * (np.abs(np.sin(u)) ** .7 * .7 + .5 * np.abs(np.sin(u * 2.3 + 1)) ** .8) + .0030
        U = u / 2.7 + .9 * np.sin(z / .034 + 2 * np.sign(x)) + 1.3 * (x > 0); i = np.floor(U / math.pi); hs = np.sin(i * 12.9898 + 4.1) * .5 + .5; st = st - lock * (np.abs(np.sin(U)) ** .45 - .6) * (.6 + .8 * hs)
        zz = np.where(z < 0, z * .62, z); a = (np.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((zz - c[2]) / r[2]) ** 2) - 1) * min(r); b = -E((0, -.055, -.050), face); part = parting * np.exp(-((x - .018) / .006) ** 2) * (z > .06)
        return (np.maximum(np.maximum(a + part, b + rag * .25 * (hs - .5)), low + rag * hs + .010 * np.sin(x * 70) * np.sin(y * 55 + 1) - z) * s + st).astype(F4)
    o = H(*c); return o - .22, o + .22, fn
def sleeve(f, J, t, d, cuff=.058):
    """Coat sleeve with a wide turned-back cuff, shirt frill; answers its cross folds."""
    u, e, w = J['upper' + t], J['fore' + t], J['hand' + t]; at = lambda k: e * (1 - k) + w * k; f.add(tube([u, u * .5 + e * .5, e, at(.45)], [.070, .062, .056, .050]), .015); f.add(tube([at(.44), at(.62), at(.78)], [cuff - .008, cuff - .002, cuff + .003]), .003); f.add(tube([at(.78), at(.98)], [.040, .034]), .003)
    n = unit(np.cross(w - e, V(0, 0, 1))); m = unit(np.cross(n, w - e)); return [([at(k) + n * .07 - m * .02, at(k + .05) - m * .07 * 0 + m * .07, at(k) - n * .07 - m * .02], .012, h_) for k, h_ in ((-.02, -.013), (.10, .010), (.20, -.013), (.31, .009))] + [([u * (1 - k) + e * k + n * .08, u * (1 - k) + e * k + m * .08, u * (1 - k) + e * k - n * .08], .014, h_) for k, h_ in ((.45, .010), (.58, -.013), (.72, .010), (.86, -.013))]
def hose(f, J, t, toe):
    """Breeches to below the knee, stocking with a calf, buckled shoe."""
    k_, a = J['shin' + t], J['foot' + t]; b = -unit(V(toe[0], toe[1], 0)); f.add(tube([k_ + V(0, 0, .06), k_, k_ * .85 + a * .15 + b * .006, k_ * .62 + a * .38 + b * .020, k_ * .3 + a * .7 + b * .008, a], [.056, .049, .046, .050, .036, .031]), .01); z = k_ * .92 + a * .08; f.add(tube([z + V(.050 * math.cos(q), .050 * math.sin(q), 0) for q in np.linspace(0, math.tau, 13)], .008), .004); shoe(f, J, t, toe)
def hands(M, J, h):
    out = []
    for t in 'LR': mid = J['hand' + t] + .07 * unit(J['hand' + t] - J['fore' + t]); lo, hi = mid - .165, mid + .165; g = crop(M[:1], lo, hi, h * .6); q = unit(J['hand' + t] - J['fore' + t]); g.d = np.maximum(g.d, -sum((x.reshape([-1 if i == j else 1 for j in range(3)]) - F4(J['hand' + t][i])) * F4(q[i]) for i, x in enumerate(g.ax)) - .05); out.append(edge(g, lo, hi, .005).mesh())
    return out
def man_head(M, J, h, **kw): lo, hi = J['eye'] + V(-.20, -.20, -.22), J['eye'] + V(.20, .23, .17); k = crop(M, lo, hi, h * .5); lids(k, J, .0036); k.add(hair(J, **kw), .004); return edge(k, lo, hi).mesh()

def nicola_poet(h, plain=False):
    G = -.105      # he leans over his toes
    M, J = pose(0, .86, (0, .02, .80), [((0, -1, 0), (0, -.03, 1)), ((0, -1, 0), (0, -.12, 1)), ((0, -1, .03), (0, -.06, 1)), ((0, -1, 0), (0, -.32, 1)), ((.03, -1, -.10), (0, -.05, 1))],
                {1: ((.075, -.055, .44), (.085, -.035, .095), (.25, -1, -.10)), -1: ((-.070, .015, .44), (-.075, .085, .095), (-.30, -1, -.10))},
                {1: ((.055, -.245, .865), (.185, -.03, .90), (-.35, -.9, .0), (-.6, .1, -.8), (.7, .9, .6)), -1: ((-.055, -.225, .845), (-.185, -.02, .90), (.35, -.9, -.05), (.6, .1, .6), (.6, .8, .6))}, dict(nose=1., big=1.20, bridge=.15, socket=.0048, brow=.005, fold=.0022, hollow=.003, bone=.002, chin=.003, jaww=1.02), 1.09)
    f = Field((-.36, -.42, -.02), (.36, .34, 1.50), h); f.d = dress(f, M[:1], J, .012, .014); cy = J['neck'][1]
    if not plain:
        cp = pleats(4, 17, lambda z: .036 * smooth(1.12, .62, z) + .004); ct = pleats(9, 14, lambda z: .020 * smooth(.85, .5, z), .05)
        f.add(loft([(.40, 0, -.005, .150, .125), (.55, 0, -.01, .148, .122), (.72, 0, -.015, .135, .112), (.88, 0, -.02, .125, .105), (1.02, 0, -.02, .130, .105)], ct), .015)      # coat skirts
        back = lambda t, z: cp(t, z) - .17 * smooth(1.10, .62, np.abs(t)); f.add(loft([(.345, 0, .050, .235, .200), (.50, 0, .040, .243, .195), (.70, 0, .025, .250, .180), (.90, 0, .010, .252, .160), (1.05, 0, .004, .262, .152), (1.12, 0, .0, .240, .134), (1.17, 0, cy + .045, .170, .098), (1.205, 0, cy + .025, .075, .058)], back, .8, lambda t: .030 * np.sin(4 * t + 1) - .02 * np.cos(t) + .012 * np.sin(9 * t)), .012)      # cloak from both shoulders, over the upper arms
        hg = lambda P, o=0.: f.hug(np.array(P, float), o, toward=V(0, .0, 1.0)); ln = []
        for d, t in ((1, 'L'), (-1, 'R')):
            ln += sleeve(f, J, t, d)[:4]; f.add(tube(hg([(d * .055, cy - .02, 1.215), (d * .070, -.18, 1.15), (d * .070, -.24, 1.07), (d * .045, -.24, .99)], .0), [.028, .044, .040, .010], [.012, .009, .008, .005], V(d * .4, -1, .3)), .004)      # lapels
            f.add(tube(hg([(d * .13, -.14, 1.17), (d * .185, -.12, 1.06), (d * .235, -.13, .92), (d * .235, -.15, .72), (d * .225, -.14, .52), (d * .215, -.13, .37)], .004), [.030, .040, .042, .040, .038, .03], [.018, .020, .020, .020, .020, .016], V(d, -.9, 0)), .012)      # front edge of the cloak
        f.add(tube([J['upperR'] + V(-.03, .02, -.03), J['upperR'] * .6 + J['neck'] * .4 + V(0, .03, .012), J['neck'] + V(0, .055, .0), J['upperL'] * .6 + J['neck'] * .4 + V(0, .03, .012), J['upperL'] + V(.03, .02, -.03)], [.085, .070, .060, .070, .085], [.078, .052, .045, .052, .078], V(0, -.2, 1)), .035)      # cloak over the shoulders
        f.add(tube([V(.078 * math.sin(a), cy + .005 - .070 * math.cos(a), 1.205 - .012 * math.cos(a)) for a in np.linspace(.35, math.tau - .35, 13)], .026, .014, None), .006)      # collar
        for i in range(5): f.add(ell(f.hug(np.array([(.022, -.3, 1.00 - .085 * i)]), toward=V(0, 0, 1.00 - .085 * i))[0], (.009, .008, .009)), .001)
        for q, w in ((.010, .020), (.032, .017)): f.add(tube([J['neck'] + V(.060 * math.sin(a), -.012 - q * .6 - .062 * math.cos(a), q + .004 - .006 * math.cos(a)) for a in np.linspace(0, math.tau, 15)], w, .016), .005)      # neckcloth wound twice
        for z in (1.170, 1.145): f.add(tube(hg([(-.030, -.25, z), (0, -.25, z - .012), (.030, -.25, z)], .003), [.012, .018, .012]), .004)      # neckcloth
        for d in (1, -1):
            for i in range(4): q = [V(d * .15, -.13 + .04 * i, 1.13), V(d * .25, -.09 + .06 * i, .97), V(d * .262, -.02 + .06 * i, .78 - .02 * i), V(d * .25, .03 + .06 * i, .62 - .03 * i)]; ln += [(q, (.012, .020, .012), -.020)]      # valleys only: ridges across the pleats read as beads
        folds(f, ln)
        for t, toe in (('L', (.25, -1)), ('R', (-.30, -1))):
            hose(f, J, t, toe)
        a = (J['handL'] + J['handR']) / 2; f.add(tube([a + V(-.02, -.02, .035), a + V(.01, -.085, .015), a + V(.02, -.135, .0)], [.019, .019, .021]), .002)      # rolled paper
    f.add(loft([(-.02, 0, .015, .205, .205), (.018, 0, .015, .205, .205), (.024, 0, .015, .195, .195), (.040, 0, .015, .190, .190)]), .002); f.d = SOLE(f); out = [f.mesh()]
    return out + [man_head(M, J, h, rag=.030, lock=.007)] + hands(M, J, h)

def nicola_man(h):
    """Left of the sign (299): a man in profile, bent over the volute on both arms, cape to the knees, stockings and buckled shoes."""
    M, J = pose(0, .90, (-.070, .03, .80), [((.9, -.40, 0), (.05, 0, 1)), ((.9, -.42, 0), (.22, -.02, 1)), ((.9, -.45, 0), (.50, -.06, 1)), ((.85, -.5, 0), (.85, -.12, 1)), ((.80, -.62, -.30), (.38, -.10, 1))],
                {-1: ((-.015, -.055, .44), (-.075, -.065, .095), (.95, -.35, -.10)), 1: ((.065, .055, .44), (.070, .050, .095), (.95, -.25, -.10))},
                {-1: ((.300, -.200, 1.185), (.100, -.235, 1.060), (.9, .1, -.10), (.1, .2, -.95), (.4, .5, .4)), 1: ((.450, -.040, 1.265), (.270, .030, 1.165), (.85, -.15, -.30), (.1, .1, -.95), (.25, .35, .3))}, dict(nose=.9, big=1.10, bridge=.12, socket=.0046, brow=.004, chin=.002), 1.08)
    f = Field((-.42, -.44, -.02), (.62, .36, 1.62), h); f.d = dress(f, M[:1], J, .012, .016); nk = J['neck']; c = (J['upperL'] + J['upperR']) / 2
    f.add(loft([(.44, -.02, .0, .155, .135), (.60, -.03, .0, .150, .130), (.80, -.05, .0, .140, .120), (.95, -.03, .0, .125, .110)], pleats(12, 13, lambda z: .018 * smooth(.9, .55, z), .05)), .015)
    cp = pleats(7, 13, lambda z: .058 * smooth(1.20, .70, z) + .006, .16, 3.0, .85); gap = lambda t, z: cp(t, z) - .13 * smooth(.80, .35, np.abs(t - 1.25)); hem = lambda t: .028 * np.sin(3 * t + 2) + .014 * np.sin(8 * t) - .02 * np.cos(t + .8)
    f.add(loft([(.415, -.045, .005, .205, .185), (.55, -.055, .005, .215, .190), (.75, -.060, .005, .215, .185), (.95, -.030, .0, .205, .180), (1.08, .010, -.005, .185, .170), (1.17, c[0] - .035, c[1], .150, .140), (1.24, c[0] + .0, c[1], .085, .080)], gap, .8, hem), .012)
    f.add(tube([J['upperR'] + V(-.02, -.01, .0), c + V(-.03, .0, .045), J['upperL'] + V(-.02, .0, .0)], [.085, .08, .085], [.07, .06, .07], V(-.5, 0, 1)), .03)
    ln = sleeve(f, J, 'R', -1, .064)[:4] + sleeve(f, J, 'L', 1, .060); f.add(tube([nk + V(-.02, 0, .01) + V(.074 * math.cos(a), .074 * math.sin(a), -.030 * math.cos(a)) for a in np.linspace(0, math.tau, 15)], .026, .015), .006); f.add(tube([nk + V(.030 + .060 * math.cos(a), -.004 + .060 * math.sin(a), .030 - .022 * math.cos(a)) for a in np.linspace(0, math.tau, 15)], .022, .015), .006)      # collar, neckcloth
    r = J['upperR']; g = np.random.default_rng(6)
    for i in range(6): x = -.20 + .062 * i; q = [r + V(-.06 + .022 * i, -.06, .02 - .004 * i), r + V(-.13 + .045 * i, -.09, -.16), V(x * .9 - .01, -.22, .80 + g.normal(0, .02)), V(x - .01, -.22, .50)]; ln += [(q, (.014, .024, .024) if i % 2 else (.012, .034, .020), .018 + .010 * (i % 3)), ([a + V(.026 + .008 * (i % 2), 0, 0) for a in q], (.008, .017, .011), -.026 - .010 * ((i + 1) % 3))]      # long folds of the cape from the near shoulder
    for i in range(2): z = 1.17 - .06 * i; q = [V(-.17, -.06, z + .03), V(-.10, -.19, z - .04), V(.02, -.24, z - .075), V(.12, -.20, z - .05)]; ln += [(q, .016, .011), ([a + V(0, 0, -.024) for a in q], .011, -.014)]
    folds(f, ln); [hose(f, J, t, toe) for t, toe in (('L', (.95, -.25)), ('R', (.95, -.35)))]
    f.add(loft([(-.02, .075, .0, .195, .125), (.022, .075, .0, .190, .120)]), .002); f.d = SOLE(f); return [(v * 1.06, q) for v, q in [f.mesh(), man_head(M, J, h, r=(.088, .106, .120), low=-.078, rag=.070, lock=.011, parting=.013)] + hands(M, J, h)]      # sizes as he looks over the volute in 299

FIG = dict(dolphin=(.0028, 7750, 1536), nicola_woman=(.004, 8500, 1024), nicola_man=(.004, 8000, 1024), nicola_poet=(.004, 8000, 1024))      # voxel for the bake, triangles, texture px

# ---------------------------------------------------------------- clay pictures without Blender
def normals(v, q): n = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]]); N = np.zeros_like(v); [np.add.at(N, q[:, i], n) for i in range(4)]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def clay(P, turn, H=800, box=None, tilt=0.):
    """Seen from the front turned by `turn` degrees (positive: the camera goes to the viewer's right), tilt: camera from below."""
    a, b = math.radians(turn), math.radians(tilt); rt = V(math.cos(a), math.sin(a), 0); fw = V(-math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)); up = np.cross(rt, fw); v = np.vstack([p for p, _ in P]); N = np.vstack([normals(p, q) for p, q in P]); c = (0, .75, .85) if box is None else box; s = H / (2 * c[2])
    x, y, z = (v @ rt - c[0]) * s + H * .36, H / 2 - (v @ up - c[1]) * s, v @ fw; o = np.argsort(-z); W = int(H * .72); D = np.full((H, W), 9., F4); Q = np.zeros((H, W, 3), F4); r = max(1, math.ceil(.0042 * s / 2))
    ok = (N @ fw < .15) & (x > r) & (x < W - r - 1) & (y > r) & (y < H - r - 1); o = o[ok[o]]
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            yy, xx = y[o].astype(int) + i, x[o].astype(int) + j; T = np.full((H, W), 9., F4); T[yy, xx] = z[o]; m = T < D - (.004 if i or j else 0); I = np.full((H, W), -1); I[yy, xx] = o; Q[m] = N[I[m]]; D[m] = T[m]
    L = unit(-.55 * rt - .6 * fw + .85 * up); E = np.where(D > 8, D[D < 8].max(), D); cav = np.zeros_like(E)
    for k in (3, 9): p = np.pad(E, k, mode='edge'); c_ = np.pad(np.cumsum(np.cumsum(p.astype('f8'), 0), 1), ((1, 0), (1, 0))); n = 2 * k + 1; cav += np.clip((E - (c_[n:, n:] - c_[:-n, n:] - c_[n:, :-n] + c_[:-n, :-n])[:H, :W] / n / n) * s / k / 2.2, -.12, .5)
    g = (.16 + .75 * np.clip(Q @ L, 0, 1) + .12 * np.clip(Q @ up, -1, 1)) * (1 - cav); return np.where(D > 8, .93, np.clip(g, 0.02, 1))
def png(path, a):
    import OpenImageIO as oiio
    b = np.ascontiguousarray((np.clip(a, 0, 1) ** (1 / 1.6) * 255).astype('u1')[..., None].repeat(3, 2)); o = oiio.ImageOutput.create(str(path)); o.open(str(path), oiio.ImageSpec(b.shape[1], b.shape[0], 3, 'uint8')); o.write_image(b); o.close()

# ---------------------------------------------------------------- bake (sculpt.py) and paint
def clash(uv, c, R=1024):
    """Triangles laid over another part of the figure in the sheet: several samples of each against who owns the pixel, far away in space."""
    own = np.full((R, R), -1); W = [(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6), (.45, .45, .1), (.1, .45, .45), (.45, .1, .45)]; P = [np.clip((np.einsum('k,nkd->nd', w, uv) * R).astype(int), 0, R - 1) for w in W]
    for q in P: own[q[:, 1], q[:, 0]] = np.arange(len(uv))
    return np.any([np.linalg.norm(c[own[q[:, 1], q[:, 0]]] - c, axis=1) > .04 for q in P[:4]], axis=0)
def unwrap(lo):
    """Few, large pieces: found and laid flat on a smoothed copy, packed by outline (sculpt.unwrap); the hidden underside gets little room."""
    E = lambda: (bpy.ops.object.mode_set(mode='EDIT'), bpy.ops.mesh.select_all(action='SELECT')); O = lambda: bpy.ops.object.mode_set(mode='OBJECT')
    E(); bpy.ops.mesh.quads_convert_to_tris(); O(); cp = bpy.data.objects.new('cp', lo.data.copy()); bpy.context.scene.collection.objects.link(cp); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = cp; cp.select_set(True)
    m = lo.data; n = len(m.loops); uv = np.empty(n * 2, 'f4'); k = cp.modifiers.new('s', 'SMOOTH'); k.factor = .5; k.iterations = 40; bpy.ops.object.modifier_apply(modifier='s'); E(); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.002); O(); assert len(cp.data.loops) == n
    cp.data.uv_layers[0].uv.foreach_get('vector', uv); bpy.data.objects.remove(cp); m.uv_layers.new(name='UVMap').uv.foreach_set('vector', uv); bpy.context.view_layer.objects.active = lo; lo.select_set(True)
    v = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', v); li = np.empty(n, 'i4'); m.loops.foreach_get('vertex_index', li); T = v.reshape(-1, 3)[li].reshape(-1, 3, 3); bad = clash(uv.reshape(-1, 3, 2), T.mean(1)); E(); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); O()
    m.polygons.foreach_set('select', bad); bpy.ops.object.mode_set(mode='EDIT'); bad.any() and bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.002); O(); E(); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); O()
    under = np.repeat((T[:, :, 2] < .004).all(1), 3); m.uv_layers[0].uv.foreach_get('vector', uv); q = uv.reshape(-1, 2); q[under] = q[under].mean(0) + (q[under] - q[under].mean(0)) * .15 if under.any() else q[under]; m.uv_layers[0].uv.foreach_set('vector', uv)
    E(); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(shape_method='CONCAVE', rotate=True, scale=True, margin_method='FRACTION', margin=.0022); O()
def bake(name):
    h, tris, px = FIG[name]; P = globals()[name](h); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; n0 = np.cumsum([0] + [len(v) for v, _ in P]); v, q = np.vstack([v for v, _ in P]), np.vstack([f + o for (_, f), o in zip(P, n0)])
    def ob(nm, mm):
        me = bpy.data.meshes.new(nm); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f4').ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype('i4').ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i4')); me.update(calc_edges=True)
        o = bpy.data.objects.new(nm, me); s.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = mm / 1000; m.adaptivity = 0; m.use_smooth_shade = True; bpy.ops.object.modifier_apply(modifier='r')
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); L = list(bpy.context.selected_objects); big = max(L, key=lambda x: len(x.data.vertices))      # the outer shell only: closed holes inside and loose bits go
        for x in L:
            if x is not big: bpy.data.objects.remove(x)
        bpy.context.view_layer.objects.active = big; big.select_set(True); return big
    hi = ob('hi', 2.4); lo = ob('lo', 3.5); m = lo.modifiers.new('d', 'DECIMATE'); m.ratio = tris / (2 * len(lo.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); unwrap(lo); lo.data.shade_smooth()
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 8; bk = s.render.bake; bk.cage_extrusion = .012; bk.max_ray_distance = .03; bk.margin = 8; ml = bpy.data.materials.new('lo'); ml.use_nodes = True; lo.data.materials.append(ml); tn = ml.node_tree.nodes.new('ShaderNodeTexImage'); ml.node_tree.nodes.active = tn
    mh = bpy.data.materials.new('hi'); mh.use_nodes = True; hi.data.materials.append(mh); nt = mh.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; out, em, comb, geom, co = [N('ShaderNode' + k) for k in ('OutputMaterial', 'Emission', 'CombineColor', 'NewGeometry', 'TexCoord')]; L(em.outputs[0], out.inputs[0]); L(comb.outputs[0], em.inputs['Color'])
    def half(x): n = N('ShaderNodeMath'); n.operation = 'MULTIPLY_ADD'; L(x, n.inputs[0]); n.inputs[1].default_value = .5; n.inputs[2].default_value = .5; return n.outputs[0]
    def noise(scale, detail, st=(1, 1, 1)): mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; L(co.outputs['Object'], mp.inputs['Vector']); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; L(mp.outputs[0], n.inputs['Vector']); return n.outputs['Fac']
    def occ(d): n = N('ShaderNodeAmbientOcclusion'); n.samples = 24; n.inputs['Distance'].default_value = d; return n.outputs['AO']
    nn, pp = N('ShaderNodeSeparateXYZ'), N('ShaderNodeSeparateXYZ'); L(geom.outputs['Normal'], nn.inputs[0]); L(geom.outputs['Position'], pp.inputs[0]); lo.select_set(True); hi.select_set(True); bpy.context.view_layer.objects.active = lo; bk.use_selected_to_active = True; s.world = bpy.data.worlds.new('w'); got = {}
    for key, ch in dict(n=None, o=(occ(.3), occ(.07), occ(.018)), a=(noise(60, 3), noise(140, 2), half(nn.outputs['Z'])), b=(noise(2.4, 5), noise(16, 4), noise(1, 3, (22, 22, 1.4))), c=(half(pp.outputs['Z']), half(nn.outputs['X']), half(nn.outputs['Y']))).items():
        for i, c in enumerate(ch or ()): [nt.links.remove(l) for l in list(comb.inputs[i].links)]; L(c, comb.inputs[i])
        img = bpy.data.images.new(key, px, px, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; tn.image = img; bpy.ops.object.bake(type='EMIT') if ch else bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT'); a = np.empty(px * px * 4, 'f4'); img.pixels.foreach_get(a); got[key] = a.reshape(px, px, 4)[::-1, :, :3].copy()
    got['n'][got['n'][..., 2] < .5] = (.5, .5, 1); np.savez_compressed(OUT / f'masks_{name}.npz', **{k: np.clip(x * 255 + .5, 0, 255).astype('u1') for k, x in got.items()}); size = paint(name)
    md = lo.data; md.calc_loop_triangles(); n = len(md.loop_triangles); vv = np.empty(len(md.vertices) * 3, 'f4'); md.vertices.foreach_get('co', vv); ti = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('vertices', ti); tl = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('loops', tl); uv = np.empty(len(md.loops) * 2, 'f4'); md.uv_layers[0].uv.foreach_get('vector', uv)
    T = vv.reshape(-1, 3)[ti.reshape(-1, 3)]; vol = np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6; assert vol > 0, 'inside out'; UV = uv.reshape(-1, 2)[tl].reshape(-1, 3, 2); a = UV[:, 1:] - UV[:, :1]; tmp = OUT / f'.{name}.npz'; np.savez_compressed(tmp, v=vv.reshape(-1, 3), f=ti.reshape(-1, 3), uv=UV); tmp.replace(OUT / f'{name}.npz')
    print('DONE', name, n, 'triangles', round(size / 1e6, 2), 'MB pictures, sheet used', round(float(np.abs(a[:, 0, 0] * a[:, 1, 1] - a[:, 0, 1] * a[:, 1, 0]).sum() / 2), 2), 'from', vv.reshape(-1, 3).min(0).round(3), 'to', vv.reshape(-1, 3).max(0).round(3), flush=True)
def save(name, a, q, srgb=False):
    import OpenImageIO as oiio
    a = np.clip(a, 0, 1); a = np.where(a < .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055) if srgb else a; b = np.ascontiguousarray((a * 255 + .5).astype('u1')); f = TEX / f'{name}.webp'; sp = oiio.ImageSpec(b.shape[1], b.shape[0], 3, 'uint8'); sp.attribute('Compression', f'webp:{q}'); o = oiio.ImageOutput.create(str(f)); assert o.open(str(f), sp); o.write_image(b); o.close(); return f.stat().st_size
def paint(name):
    """Colours from the baked masks: dirt in whole hollows and in thin ragged runs, dust on what faces up, worn ridges. Three dry looks: street bronze, waxed bronze indoors, grey limestone."""
    g = {k: x.astype(F4) / 255 for k, x in np.load(OUT / f'masks_{name}.npz').items()}; A, B, C = np.moveaxis(g['o'], -1, 0); n1, n2, up = np.moveaxis(g['a'], -1, 0); m1, m2, st = np.moveaxis(g['b'], -1, 0); z = g['c'][..., 0] * 2 - 1; up = up * 2 - 1; A, B, C = (blur(x[..., None].repeat(1, 2), r)[..., 0] if r else x for x, r in ((A, 4), (B, 2), (C, 0)))
    mix = lambda a, b, t: a + (np.asarray(b, F4) - a) * np.clip(t, 0, 1)[..., None]; col = lambda c: np.broadcast_to(np.asarray(c, F4), (*A.shape, 3)).copy(); hollow = smooth(.80, .30, B + .25 * (m2 - .5)); deep = smooth(.75, .25, C); run = smooth(.60, .72, st + .22 * (m1 - .5) + .10 * (n1 - .5)) * smooth(.75, .1, up); ridge = smooth(.93, 1., C) * smooth(.75, .95, B); dust = smooth(.15, .85, up + .5 * (m2 - .5)) * smooth(.25, .7, A); bl = lambda x, r: blur(x[..., None], r)[..., 0]; k = A.shape[0] // 512; prom = smooth(.015, .085, B - bl(B, 5 * k) + .5 * (C - bl(C, 2 * k)) + .03 * (n1 - .5))      # what stands out of its surroundings: where hands and rain wear the skin away
    if name == 'dolphin':      # pale grey limestone close to the piers beside it, matte: weathering only as darker streaks in the hollows and under the leaves, a little dirtier towards the ground
        c = mix(col((.46, .45, .42)), (.38, .37, .345), smooth(.38, .62, m1)); c = mix(c, (.33, .32, .30), .55 * smooth(.42, .66, m2) * smooth(1.05, .60, A)); c = mix(c, (.22, .21, .19), .50 * smooth(.85, .05, z + .25 * (m2 - .5))); c = mix(c, (.56, .55, .52), .60 * prom * smooth(.25, .65, m2 + .3 * (z - .5)))
        cav = smooth(-.012, -.075, B - bl(B, 5 * k) + .5 * (C - bl(C, 2 * k))); c = mix(c, (.13, .125, .115), .80 * np.maximum(hollow, .55 * cav)); c = mix(c, (.055, .052, .048), .85 * smooth(.92, .45, C)); c = mix(c, (.20, .195, .18), .60 * run); c = mix(c, (.36, .35, .32), .35 * dust * (1 - prom)); r = .93 + .06 * (n2 - .5); c *= (1 + .14 * (n2 - .5) + .12 * (n1 - .5))[..., None]
    elif name == 'nicola_poet':
        c = mix(col((.030, .023, .017)), (.020, .018, .016), smooth(.4, .6, m1)); c = mix(c, (.009, .008, .007), .8 * hollow); c = mix(c, (.080, .056, .034), .22 * ridge); c = mix(c, (.115, .078, .044), .45 * prom); c = mix(c, (.050, .046, .040), .35 * dust); r = .30 + .22 * hollow + .16 * dust + .12 * (m2 - .5) - .05 * ridge - .10 * prom; nx, ny = g['c'][..., 1] * 2 - 1, g['c'][..., 2] * 2 - 1; day = np.clip(-.35 * ny - .80 * nx + .35 * up, 0, 1); lamp = np.clip(.75 * up + .55 * nx - .25 * ny, 0, 1); c = c * (.40 + .45 * day)[..., None] + (col((.085, .092, .100)) * (day ** 11)[..., None] + col((.080, .058, .032)) * (lamp ** 13)[..., None]) * smooth(.45, .9, B)[..., None]      # the page has no light in the room: daylight from the window and the lamps' warm glints are painted, like the room itself
    else:      # street bronze: brown-black skin, black hollows, thin grey-green dust on what faces up, bare warmer metal on what stands out
        c = mix(col((.042, .034, .027)), (.027, .025, .024), smooth(.42, .60, m1)); c = mix(c, (.005, .0045, .004), .92 * hollow); c = mix(c, (.115, .128, .104), .60 * dust * (1 - .5 * prom)); c = mix(c, (.060, .078, .064), .40 * run); c = mix(c, (.125, .088, .050), .62 * prom * smooth(.25, .65, m2 + .4 * (n1 - .5))); c = mix(c, (.0035, .003, .003), .8 * smooth(.85, .40, C)); r = .66 + .16 * dust + .12 * hollow + .10 * (m2 - .5) - .14 * prom; c *= (1 + .22 * (n1 - .5))[..., None]
    n = g['n']; w = (n2 - .5) * (.05 if name == 'dolphin' else .02); d = np.stack([np.gradient(w, axis=1), -np.gradient(w, axis=0)], -1) * 3; n = n.copy(); n[..., :2] -= d; return save(name, c, 86, True) + save(name + '_n', n, 84) + save(name + '_orm', np.stack([.35 + .65 * np.minimum(A, B ** .6), np.clip(r, .05, 1), np.zeros_like(r)], -1)[::2, ::2], 80)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if BLENDER else sys.argv[1:]; job, name = a[0], a[1]
    if job == 'bake': (OUT / 'rest1.npz').exists() or rest(); [bake(n) for n in a[1:]]
    if job == 'paint': print(name, paint(name))
    if job == 'clay':
        P = globals()[name](float(a[2]) / 1000 if len(a) > 2 else .005); v = np.vstack([p for p, _ in P]); print(name, 'from', v.min(0).round(3), 'to', v.max(0).round(3)); np.savez(OUT / f'clay_{name}.npz', **{f'{c}{i}': x for i, p in enumerate(P) for c, x in zip('vq', p)}); job = 'look'
    if job == 'look':
        z = np.load(OUT / f'clay_{name}.npz'); P = [(z[f'v{i}'], z[f'q{i}']) for i in range(len(z.files) // 2)]; png(OUT / f'clay_{name}.png', np.hstack([clay(P, *[float(x) for x in w.split('/')][:1], 800, tuple(float(x) for x in w.split('/')[1:4]) or None) for w in (a[3] if len(a) > 3 else '0,-60,60').split(',')]))
