# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two reclining bronze figures on the base of the south fountain: river_god and nymph (each placed twice). NOTES-seated.md has what the photos show.
A posed CC0 base body (body.py) becomes a distance field; drapery, hair, beard and attributes are sculpted on it with numpy (sdf.py). Both wear drapery from the
waist down at every stage, the nymph over the chest and left shoulder too (BRIEF.md, Modesty): dress() is the only way to a figure, there is no bare one.
Life size in the figure's own space (facing -Y, +X its left, z 0 = top of the base plate), scaled when meshed so the head top is 1.1 m above the plate.

In Blender (queue), ONE job for everything:  blender -b --factory-startup -P parts/statues/build.py -- river_god nymph
    builds the figures named (build.py finds this file through figures.ELSEWHERE), freezes their posed skin in cache/seated_look/ (body.Frozen) for the previews,
    writes test_seated/part.blend and renders the ten test pictures SHOTS into cache/seated_look/. (This file cannot be Blender's own script: `import cap` must come first.)
Without Blender and without the queue, with Blender's own python (numpy, openvdb, OpenImageIO), PY = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13:
    PY parts/statues/seated.py clay river_god       the whole figure (20 s, 1.7 GB) -> cache/clay_river_god.npz; the bake calls the same function
    PY parts/statues/seated.py pic river_god <out.jpg> 45,2,head -40,20,lap 180,5      draws that clay: azimuth, height in degrees[, head | lap | feet]
    PY parts/statues/seated.py paint river_god [folder]         paint again from the masks the last build left (cache/masks/), into tex/ or into another folder to try it"""
import cap      # memory guard: ends this process over 2 GB outside the queue (tools/guard.py)
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from sdf import Field, ell, tube, frame, unit, smooth, spline, V
import tex

SIZE = {'river_god': (.006, 22000, 2048), 'nymph': (.0075, 22000, 2048)}      # voxel in metres, triangles, texture px (sculpt.run)
TOP = 1.10                                  # top of the head above the plate, metres
PX, YF, YB = .425, -1.16, .265              # the arm of the base: half width, its end, the shaft's face behind the figure (final metres)
BOX = dict(river_god=((-.56, -1.02, -.16), (.66, .275, 1.13)), nymph=((-.62, -1.30, -.16), (.50, .275, 1.13)))      # final metres
LOOK = HERE / 'cache' / 'seated_look'; FROZEN = str(LOOK / '%s_skin.npz')      # the posed skin a Blender run left for the previews outside Blender
# where the photos have them (NOTES-seated.md): god on the south-east and north-west arms, nymph north-east and south-west; fountain centre, distance, top of the plate
PLACE = (('river_god', (315, 135)), ('nymph', (45, 225))); CX, CY, RAD, ZP = .1, -50.5, .62, .12 + 1.28
# cameras of the photos: photo, width, height, x, y, z, heading, pitch (degrees), focal length in px; and the arm the figure sits on there
PHOTO = {'111': (111, 1920, 1208, 11.102, -55.873, 1.7, 154.1, 11.9, 1755), '177': (177, 1280, 852, 11.992, -52.714, 1.48, 170.77, 11.2, 1049)}      # 177: height as quick.py has it since the fountain's levels came down
ARM = {('river_god', '111'): 315, ('river_god', '177'): 315, ('nymph', '111'): 45, ('nymph', '177'): 45}

try: from figures import Sculpt
except Exception:      # figures.py belongs to another builder and is sometimes half edited: the previews then use this copy of its class
    class Sculpt:
        def __init__(s, lo, hi, h, scale, crop=None):
            if crop is not None: c, r = np.asarray(crop[:3], float) / scale, crop[3] / scale / 2; lo, hi = np.maximum(lo, c - r), np.minimum(hi, c + r)
            s.scale = scale; s.f = Field(lo, hi, h / scale); s.marks = {}; s.views = {}; s.extra = []; s.hole = None; s.ball = None if crop is None else (c, r)
        def e(s, c, r, R=None, k=.015, **kw): s.f.add(ell(c, r, R), k, **kw)
        def t(s, p, w, t=None, nrm=None, k=.015, n=6, **kw): s.f.add(tube(p, w, t, nrm, n, info=kw.get('disp') is not None), k, **kw)
        def view(s, name, c, size, az): s.views[name] = (*(np.asarray(c) * s.scale), size * s.scale, az)
class Seat(Sculpt):
    def parts(s, low=False): return [s.whole]      # the closed skin clay() made

class Pose:
    """What dress() needs of a posed Body: where each bone is and how it is turned."""
    def __init__(s, names, rest, head, R, eyec, big, sc, J): s.names, s.rest, s.head, s.R, s.eyec, s.big, s.sc, s.J = list(names), rest, head, R, eyec, float(big), float(sc), J; s.i = {k: i for i, k in enumerate(s.names)}; s.eye = np.mean(eyec, 0)
    @classmethod
    def of(cls, B, sc, J): n = list(B.bones); return cls(n, np.array([B.bones[k][0] for k in n]), np.array([B.head_of(k) for k in n]), np.array([B.rot_of(k) for k in n]), np.array(B.eyec), B.big, sc, {k: np.asarray(v, float) for k, v in J.items()})
    def to(s, b, p): i = s.i[b]; return s.head[i] + (np.asarray(p, float) - s.rest[i]) @ s.R[i].T * (s.big if b == 'head' else 1.)
    def rot_of(s, b): return s.R[s.i[b]]
    def head_of(s, b): return s.head[s.i[b]]

# ---------- the poses (Blender only)
def leg(B, t, ankle, pole, toe, up):
    """Bring the ankle of leg t ('L', 'R') to a point with the knee towards pole; the foot points along toe with its upper side towards up."""
    from body import ik
    hip = B.head_of('thigh' + t); kn, an = ik(hip, np.asarray(ankle, float), B.len('thigh' + t), B.len('shin' + t), np.asarray(pole, float))
    B.aim('thigh' + t, kn - hip, V(0, -1, 0), kn - an, 1.); B.aim('shin' + t, an - kn, V(0, -1, 0), kn - hip, 1.)
    f = unit(toe); u = unit(up - f * (up @ f)); B.aim('foot' + t, f * .949 - u * .316, V(0, 0, 1), u, 1.); return kn, an      # the foot bone points 18 degrees below the sole

def pose(name):
    """The reshaped, posed base body and the joints dress() builds on. Life size."""
    from body import body
    if name == 'river_god':      # an old, heavy man: upright against the shaft, right knee drawn up with the right hand on it, left leg folded flat under it, left arm straight down on a coil of rope
        B = body(0, frozen=FROZEN % name); B.fat('spine', 1.24, 1.20); B.fat('pelvis', 1.08, 1.08); B.fat('upper2', 1.12); B.fat('upperL', 1.07); B.fat('upperR', 1.07); B.fat('fore', 1.10); B.fat('hand', 1.05); B.fat('neck', 1.20, 1.18)
        B.fat('chest', 1.14, 1.12); B.fat('clav', 1.06); B.fat('scap', 1.04); B.fat('thigh', 1.08); B.fat('shin', 1.06); B.fat('foot', 1.08); B.grow(1.06); B.long['neck'] = .88
        B.face(nose=.95, big=1.18, bridge=.05, low=.004, jaww=1.05, bone=.003, hollow=.0045, socket=.0045, brow=.006, fold=.003, chin=.004, cord=.003)      # an old man: deep sockets, hollow cheeks, a heavy brow and nose
        B.at = V(-.04, -.025, .115)
        B.set('pelvis', frame(V(0, -1, .30), V(.05, .30, 1))); B.set('spine', frame(V(0, -1, .22), V(.07, .22, 1))); B.set('chest', frame(V(-.05, -1, .12), V(.05, .12, 1)))
        B.set('neck', frame(V(.55, -.83, -.08), V(.03, -.03, 1))); B.set('head', frame(V(.82, -.55, -.22), V(.10, -.08, 1)))      # the head turned 56 degrees to HIS LEFT, towards the straight arm and the rope, chin a little down: the nose points to the picture's RIGHT in 177 (camera 35 degrees to his left) and in 111 (19 degrees)
        knR, anR = leg(B, 'R', V(-.215, -.46, .075), V(-.18, -.1, 1), V(-.2, -1, 0), V(0, 0, 1))
        knL, anL = leg(B, 'L', V(-.16, -.26, .05), V(.62, -.78, .03), V(-1, -.1, -.25), V(0, -.9, .45))
        elL, wrL = B.arm(1, V(.40, -.08, .13), V(.3, 1, .2), V(.35, -.75, -.55), V(-.1, -.5, -1), curl=(.5, .6, .4), spread=.08, thumb=(.5, .3))
        elR, wrR = B.arm(-1, knR + V(.035, .05, .080), V(-1, .6, -.5), V(.1, -.9, -.42), V(.05, -.4, -1), curl=(.45, .6, .4), spread=.06, thumb=(.4, .3))
    else:      # a grown woman turned to her right, legs stretched along the arm, right elbow on an urn with the hand at her cheek, left hand on the left thigh
        B = body(1, frozen=FROZEN % name); B.fat('spine', 1.34, 1.22); B.fat('pelvis', 1.30, 1.12); B.fat('upper2', 1.22); B.fat('upperL', 1.18); B.fat('upperR', 1.18); B.fat('fore', 1.17); B.fat('hand', 1.05); B.fat('neck', 1.13, 1.12)
        B.fat('chest', 1.15, 1.06); B.fat('clav', 1.08); B.fat('scap', 1.06); B.fat('thigh', 1.14); B.fat('shin', 1.10); B.fat('foot', 1.05); B.grow(1.03); B.soften(1., .125); B.fat('head', .97, 1.)
        B.face(nose=1., big=1.04, bridge=.2, long=.005, low=.003, jaww=1.12, bone=.003, hollow=.003, socket=.003, brow=.0025, fold=.0016, chin=.003, puff=.002, cord=.002)
        B.at = at = V(.04, -.10, .11)
        B.set('pelvis', frame(V(-.5, -.87, .22), V(.08, .22, 1))); B.set('spine', frame(V(-.72, -.70, .15), V(0, .18, 1))); B.set('chest', frame(V(-.85, -.55, .08), V(-.04, .10, 1)))
        B.set('neck', frame(V(-.8, -.6, 0), V(-.12, .05, 1))); B.set('head', frame(V(-.7, -.7, -.05), V(-.25, 0, 1)))
        knL, anL = leg(B, 'L', at + V(.09, -.70, -.055), V(.8, 0, .5), V(.30, -.50, .95), V(-.1, .88, .45))      # heel on the plate, toes up and a little out, as a resting foot lies
        knR, anR = leg(B, 'R', at + V(-.02, -.47, -.02), V(-.2, 0, 1), V(-.08, -1, .06), V(0, .05, 1))      # this foot stands nearly flat; the upper knee drawn up high (111)
        H = lambda x, y, z: B.to('head', B.eye + V(x, y, z)); w = H(-.104, .050, -.172); tip = H(-.084, .040, -.080)      # the hand lies along jaw and cheek, palm to the face, fingers together
        elR, wrR = B.arm(-1, w, V(-.6, -.1, -1), tip - w, H(0, .062, -.085) - tip, curl=(.10, .22, .18), spread=.10, thumb=(.15, .2))
        hip = B.head_of('thighL'); elL, wrL = B.arm(1, hip + (knL - hip) * .62 + V(-.03, 0, .105), V(.35, 1, -.3), V(-.2, -.9, -.25), V(0, -.2, -1), curl=(.35, .45, .3), spread=.06, thumb=(.4, .3))
    return B, dict(knR=knR, anR=anR, knL=knL, anL=anL, elR=elR, wrR=wrR, elL=elL, wrL=wrL, hipR=B.head_of('thighR'), hipL=B.head_of('thighL'), root=B.at, nb0=B.bones['neck'][0])

# ---------- sculpting helpers (numpy)
def grid(f): return [g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(f.ax)]
def plane(f, p, n): X, Y, Z = grid(f); n = unit(n); return ((X - np.float32(p[0])) * np.float32(n[0]) + (Y - np.float32(p[1])) * np.float32(n[1]) + (Z - np.float32(p[2])) * np.float32(n[2])).astype(np.float32)      # positive on n's side
def whole(f, prim): return np.broadcast_to(prim[2](*grid(f)), f.n).astype(np.float32)      # a primitive's distance on the whole grid (1 far from it)
def copy(f): c = f.like(); c.d = f.d.copy(); return c
unit3 = lambda v: v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)      # row by row
def strands(n, twist=0., amp=.003): return lambda X, Y, Z, U: amp * np.sin(U[1] * n + U[0] * twist)
def _combed(X, Y, Z, c, R):
    q = [(X - np.float32(c[0])) * np.float32(R[0, i]) + (Y - np.float32(c[1])) * np.float32(R[1, i]) + (Z - np.float32(c[2])) * np.float32(R[2, i]) for i in range(3)]
    return np.arctan2(q[0], np.sqrt(q[1] ** 2 + q[2] ** 2) + 1e-6), np.arctan2(q[2], -q[1])      # angle to the side, angle from the front over the top to the back
def combed(c, R, amp=.006, n=14, wave=1.8):
    """Strand waves carved into a hair mass centred at c, from the hairline over the top to the nape (as figures.combed)."""
    def d(X, Y, Z, _): xi, ph = _combed(X, Y, Z, c, R); xi = xi + .09 * wave * np.sin(3.2 * ph + 2 * xi); return amp * smooth(1.42, 1.05, np.abs(xi)) * (np.sin(n * xi) + .3 * np.sin(3 * n * xi + 1.) + .35 * np.sin(4.5 * ph + 5 * xi))
    return d

def cone(T, drop, n):
    """Let a height map fall away from its high places by `drop` per cell (a tent pitched over them): n passes over the eight neighbours."""
    T = np.pad(T, 1, constant_values=-1.)
    for _ in range(n):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)): T = np.maximum(T, np.roll(T, (dx, dy), (0, 1)) - drop * math.hypot(dx, dy))
        T[0] = T[-1] = -1; T[:, 0] = T[:, -1] = -1
    return T[1:-1, 1:-1]

class Cloth:
    """Drapery as its own field `c` on the grid of the figure b. shell: the skin grown where a thin cloth lies on it. tent: one heavy cloth thrown over pelvis and legs,
    as a height map: it spans from high place to high place, falls to the plate, lies there in uneven laps and hangs over the plate's edge where it gets that far.
    fold: relief in that surface, a ridge steeper on one side with a hollow beside it (or a plain hollow). roll: a rolled edge.
    Points pulled onto a surface with lay() are remembered (b.memo), so the finer head ball of the same figure gets exactly the same folds."""
    DEEP, NARROW = 1.7, .8      # all folds at once: after the first clay they were soft swellings
    def __init__(s, b, sk, like): s.b, s.sk, s.c, s.T, s.soft = b, sk, b.f.like(), None, None; s.old = iter(like.memo) if like is not None else None; b.memo = []
    def lay(s, pts, lift=0., toward=None, field=None):
        if s.old is not None: q, n = next(s.old)
        else: f = field or s.c; q = f.hug(np.array(pts, float), 0., toward); n = f.grad(q); q = q + n * np.broadcast_to(lift, len(q))[:, None]
        s.b.memo.append((q, n)); return q, n
    def shell(s, th, inside): s.c.d = np.minimum(s.c.d, np.maximum(s.sk.d - np.float32(th), inside))      # the skin grown by th where inside < 0
    def loose(s, th, inside, r=.024, lift=0.):
        """As shell, but over the body blurred by r: a loose cloth that bridges the body's hollows, so no anatomy shows through it (a plain shell read as bare skin). Never nearer to the skin than th."""
        if s.soft is None:
            n = max(int(round(r / s.c.h)), 1); d = s.sk.d
            for _ in range(2):
                for ax in range(3): c = np.cumsum(np.pad(d, [(n + 1, n) if i == ax else (0, 0) for i in range(3)], mode='edge'), ax, dtype='f4'); N = d.shape[ax]; d = (np.take(c, range(2 * n + 1, 2 * n + 1 + N), ax) - np.take(c, range(N), ax)) / np.float32(2 * n + 1); del c
            s.soft = np.minimum(d - np.float32(lift), s.sk.d + np.float32(.6 * th * (lift > 0)))      # lift: the blurred body so much fuller, and the skin's own small forms sunk under it
        s.c.d = np.minimum(s.c.d, np.maximum(s.soft - np.float32(th), inside))
    def tent(s, src, lines, edge, th=.024, slope=2.4, lap=.75, hang=.026, hem=.075, k=.04):
        """src: the skin that carries the cloth (3D mask); lines: (a, b, sag) spans between two points that hang through by sag metres; edge: 2D map, positive beyond the plate's edge."""
        f = s.c; h = f.h; x, y = f.ax[0][:, None].astype(float), f.ax[1][None, :].astype(float); T = np.where(src, f.ax[2][None, None, :], np.float32(-1)).max(2).astype(float) + th * src.any(2)
        for a, b_, sag in lines:
            t = np.linspace(0, 1, int(np.linalg.norm(b_ - a) / h * 2) + 2)[:, None]; p = a + (b_ - a) * t - V(0, 0, sag) * np.sin(np.pi * t) ** .8; i = np.clip(((p[:, :2] - f.lo[:2]) / h).round().astype(int), 0, f.n[:2] - 1); np.maximum.at(T, (i[:, 0], i[:, 1]), p[:, 2])
        T = cone(T, slope * h, 80)
        T = np.maximum(T, tex.blur(T.astype('f4'), 2).astype(float))      # it bridges only the narrow gaps beside a limb: the legs must read under it (231, 111)
        nz = .5 + .25 * np.sin(8 * x + 2) * np.sin(6 * y) + .25 * np.sin(5 * x + 7 * y + 1)      # uneven, 0 to 1
        T = np.maximum(T, cone(np.minimum(T, .020 + .05 * nz ** 2), lap * h, 40)); T = tex.blur(T.astype('f4'), 1).astype(float); keep = src.any(2)
        for _ in range(400):      # laps that lie apart from the cloth are dropped
            g = keep.copy(); g[1:] |= keep[:-1]; g[:-1] |= keep[1:]; g[:, 1:] |= keep[:, :-1]; g[:, :-1] |= keep[:, 1:]; g &= T > .014
            if (g == keep).all(): break
            keep = g
        T[~keep] = -.05; T = np.minimum(T, .012 + 1.6 * np.maximum(-edge, 0)); T = tex.blur(T.astype('f4'), 1).astype(float); s.T = T      # where it reaches the plate it runs out in laps of unequal reach
        gx, gy = np.gradient(T, h); sl = np.hypot(gx, gy); cs = 1 / np.sqrt(1 + sl ** 2); u = x - y; v = x + y; rim = (.016 - T) / np.maximum(sl, .35)      # a cloth ends in an edge 16 mm high, not in a film
        pl = .5 + .5 * np.sin(11 * u + 1.2 * np.sin(4 * u) + 1.5 * np.sin(3 * v)); thick = hang * (.7 + .5 * pl); low = hem * (.8 + .2 * pl) * (.85 + .15 * np.sin(3 * u + 1.))      # what hangs over the edge: pleats, and each hangs as low as it is thick
        Z = f.ax[2][None, None, :]; d = np.maximum((Z - T[..., None].astype('f4')) * cs[..., None].astype('f4'), np.maximum(np.maximum((edge[..., None] - thick[..., None] * (1 + .4 * np.clip(Z / np.maximum(low[..., None], 1e-3), -1, 0))).astype('f4'), rim[..., None].astype('f4')), -(Z + low[..., None].astype('f4'))))      # thinning towards the hem
        f.d = _soft(f.d, np.maximum(d, edge[..., None]), k).astype(np.float32)      # a wide fillet: a plain minimum left a step line where this cloth ends on the tight one
    def roll(s, q, n, w, k=.012, twist=0.):
        """A rolled edge of cloth along the points q that lie on the cloth (normals n): a thick, uneven rope with slanting creases, half sunk in."""
        w = np.broadcast_to(np.asarray(w, float), len(q)); s.c.add(tube(q + n * (w * .35)[:, None], w, w * .8, n, 8, info=True), k, disp=strands(2, twist, .004) if twist else None)

    def gathers(s, P, C, root, neck, arms, girdle=.175):
        """Gathered folds all round her upper body, laid ON the cloth (never into it, so nothing shows through): they fan out from the knot on the left shoulder, slanting down over back and front to
        the girdle, where the cloth bags over a cord; below it they fall to the plate, wider and wider. 5 to 8 folds over the back, each of its own depth (up to 3 cm) and width. girdle: metres above the hips."""
        f = s.c; top = C(0, 0, 0); ax = unit(top - root); X, Y, Z = grid(f); q = [g - np.float32(r) for g, r in zip((X, Y, Z), root)]; dot = lambda n: q[0] * np.float32(n[0]) + q[1] * np.float32(n[1]) + q[2] * np.float32(n[2])
        v = dot(ax); Rc, Rp = P.rot_of('chest'), P.rot_of('pelvis'); lf = unit(Rc[:, 0] + Rp[:, 0]); lf = unit(lf - ax * (lf @ ax)); bk = np.cross(ax, lf); bk = bk * np.sign(bk @ Rc[:, 1]); ph = np.arctan2(dot(lf), dot(bk)); k = C(.165, .0, .0) - root; vk = float(k @ ax)      # ph: 0 back, pi/2 her left
        du = np.abs((ph - math.atan2(k @ lf, k @ bk) + math.pi) % (2 * np.pi) - np.pi) * .13; w = vk - v; far = np.hypot(du, w); th = du / (np.maximum(w, 0) + .18) ** .6; front = smooth(.2, -.5, np.cos(ph))
        rag = np.random.default_rng(3).uniform(size=64).astype('f4'); own = lambda n: rag[n.astype(int) % 64]; hump = lambda t: np.sin(np.pi * t) ** 2
        u = 7.5 * th + .40 * np.sin(6 * th + 1 + .6 * np.sin(2 * ph)) + .20 * np.sin(11 * v + 2 * th); n = np.floor(u); upper = (hump(u) * (.55 + .45 * own(n + 7)) + .22 * hump(2.3 * u + .3)) * smooth(.02, .16, far)
        u = 13 * ph / (2 * np.pi) + .35 * np.sin(3 * ph + 1) + .22 * np.sin(2 * ph + 9 * v) + 40; n = np.floor(u); lower = hump(u) * (.65 + .35 * own((n - 40) % 13 + 20)) + .25 * hump(2 * u + .4)
        g = v - girdle; bag = np.exp(-((g - .035) / .035) ** 2) * (g > 0); up = smooth(-.008, .03, g); lo = smooth(-.008, -.05, g)
        A = up * (.038 * upper * (1 - .35 * front) + .016 * bag * (1 - .5 * front)) + lo * (.032 * lower + .025 * smooth(.07, .0, Z)) * smooth(-.45, .05, np.cos(ph))      # the lap in front has its own cloth
        s.c.d -= (A * smooth(.34, .25, np.hypot(dot(lf), dot(bk))) * smooth(.005, .05, arms) * (.25 + .75 * smooth(.0, -.035, neck))).astype('f4'); s.c.d = np.maximum(s.c.d, neck - np.float32(.004))
        o = C(.165, .0, .0); e = unit(P.J['elL'] - o); q = [g - np.float32(r) for g, r in zip((X, Y, Z), o)]; w = dot(e); e1 = unit(Rc[:, 1] - e * (Rc[:, 1] @ e)); e2 = np.cross(e, e1); a, b_ = dot(e1), dot(e2); r = np.hypot(a, b_); a = np.arctan2(a, b_); u = 8 * a / (2 * np.pi) + .35 * np.sin(2 * a + 1) + 1.2 * w      # the sleeve hangs from the same knot: its own folds down the upper arm
        s.c.d -= (.009 * hump(u) * (.6 + .4 * own(np.floor(u) % 8 + 40)) * smooth(.15, .10, r) * smooth(-.01, .07, w) * smooth(-.005, .035, arms)).astype('f4')
        a = np.linspace(0, 2 * np.pi, 40, endpoint=False); c = root + ax * girdle; return [c + (lf * math.sin(t) + bk * math.cos(t)) * .17 for t in np.r_[a, a[:1]]], c

def lock(b, pts, w, t=None, grooves=4, twist=30., amp=.0035, k=.008, nrm=None, wave=0., seed=0., split=0.):
    """A lock of hair through pts, pointed at its end, with strand grooves; wave swings it from side to side."""
    p = np.array(pts, float); m = len(p)
    if wave: s = np.linspace(0, 1, m); d = unit(p[-1] - p[0]); sd = unit(np.cross(d, V(.3, -.9, .2))); p = p + sd * (wave * np.sin(7 * s + seed) * np.minimum(3 * s, 1))[:, None]
    b.t(p, w, t, nrm=nrm, k=k, n=8, disp=strands(grooves, twist, amp))
    if split and t is not None:      # a thinner lock leaves it half way down, lies on it and ends at its own place
        h_ = max(m // 2 - 1, 0); e_ = m - 1 if m - h_ > 3 else m; q = p[h_:e_].copy(); d = unit(q[-1] - q[0]); sd = unit(np.cross(d, V(.3, -.9, .2))); u = np.linspace(0, 1, len(q)); w2, t2 = np.asarray(w, float)[h_:e_], np.asarray(t, float)[h_:e_]      # it ends on the lock, before the lock's own end: nothing hangs free
        b.t(q + sd * (w2 * split * u ** .5)[:, None] + np.cross(sd, d) * (t2 * .5)[:, None], w2 * .55 * (1 - .9 * u), t2 * .6 * (1 - .8 * u), nrm=nrm, k=k * .7, n=8, disp=strands(3, twist, amp))

OUT = dict(river_god=dict(R=.035, L=.0), nymph=dict(R=.02, L=.03))      # life metres beyond the ankle where the cloth ends on each foot
def cut_head(name, b, P):
    """The body's own head (and the nymph's right hand) make room for the sculpted ones of head()."""
    Rh = P.rot_of('head'); H = lambda x, y, z: P.to('head', P.eye + V(x, y, z)); g = P.big
    b.t([H(0, .046, -.095), H(0, .056, -.150), P.head_of('neck') + P.R[P.i['chest']] @ V(0, -.012, -.01)], V(*((.054, .066, .076) if name == 'river_god' else (.045, .055, .062))), k=.04)      # the neck
    b.e(H(0, .085, 0), V(.118, .150, .135) * g, Rh, .035, sub=True); b.e(H(0, 0, -.055), V(.095, .070, .088) * g, Rh, .004, sub=True); b.t([H(0, .050, -.050), H(0, .054, -.110), H(0, .062, -.170)], V(.050, .054, .066) if name == 'river_god' else V(.049, .050, .056), k=.04); b.e(H(0, .078, -.085), V(.046, .046, .075) * g, Rh, .03)
    if name == 'nymph': w = P.J['wrR']; d = unit(P.head_of('middle3R') - w); b.t([w + d * .060, w + d * .11, w + d * .24], .062, k=.004, sub=True)

HEAD = dict(river_god=(.53, 1.05), nymph=(.50, .93))      # life metres per unit of women.greek_face, and its width
class Kit(Sculpt):
    def __init__(s, f): s.f = f
def head(name, b, h=.0042):
    """Head, hair and beard as one mesh in metres of the fountain figure: women.greek_face (metres of Justice, straight, from between the eyes) with this figure's age, hair and wreath; the beard's ends are laid on the chest of b."""
    from women import greek_face, waves, _obox
    P = b.P; k, wide = HEAD[name]; i = P.i['head']; off = P.eye + V(0, -.010 * k, 0); god = name == 'river_god'; ax = V(wide, 1, 1) * k
    out = lambda q: P.to('head', off + np.asarray(q, float) * ax); back = lambda p: ((np.asarray(p, float) - P.head[i]) @ P.R[i] / P.big + P.rest[i] - off) / ax
    f = Field((-.36, -.34, -.82) if god else (-.29, -.17, -.42), (.36, .40, .32) if god else (.29, .40, .30), h); greek_face(f); s = Kit(f); X, Y, Z = grid(f)
    f.d = np.maximum(f.d, (np.float32(-.256) + .66 * np.maximum(Y + np.float32(.02), 0) - Z) * np.float32(.83)).astype('f4')      # its own neck goes, just under the jaw: the body's neck reaches up into it
    for g in (-1, 1):      # eyes that still read at 3 mm: a deeper iris under a heavier upper lid, a line over and under
        a_ = lambda y, z_, c: [(g * (.055 + x), y + .10 * abs(x), z_ - c * x * x) for x in (-.030, -.012, .012, .031)]
        if god: s.t(a_(-.034, .021, 11), [.004, .006, .006, .004], k=.004); s.t(a_(-.037, .034, 12), .0038, k=.006, sub=True); s.t(a_(-.030, -.020, -8), .0034, k=.006, sub=True); s.e((g * .054, -.033, .005), (.0105, .017, .0115), None, .002, sub=True)
        else: s.t(a_(-.034, .0245, 10), [.003, .0045, .0045, .003], k=.008); s.t(a_(-.037, .037, 11), .003, k=.010, sub=True); s.t(a_(-.030, -.0225, -7), .0026, k=.010, sub=True); s.e((g * .054, -.033, .005), (.0115, .017, .0135), None, .004, sub=True)      # hers a little wider, the lids softer (gate 1: narrow with a hard upper lid)
    comb = lambda n, a: (lambda X, Y, Z, _: a * np.sin(n * np.arctan2(X, np.hypot(Y - np.float32(.11), Z - np.float32(.02))) + 2.2 * np.sin(2.6 * np.arctan2(Z - np.float32(.02), Y - np.float32(.11)))).astype('f4'))
    if god:
        for g in (-1, 1):
            s.t([(g * .012, -.045, .026), (g * .046, -.047, .047), (g * .094, -.022, .022)], [.009, .011, .006], k=.016); s.e((g * .088, -.034, -.080), (.026, .020, .046), None, .045, sub=True); s.t([(g * .028, -.044, -.026), (g * .055, -.045, -.034), (g * .080, -.032, -.026)], .0035, k=.010, sub=True)      # shaggy brow, hollow cheek, bag under the eye
            s.t([(g * .024, -.062, -.074), (g * .046, -.050, -.105)], [.004, .006], k=.012, sub=True); s.e((g * .019, -.062, -.070), (.013, .017, .013), None, .008)
        for z_ in (.070, .092, .113): s.t([(-.062, -.026, z_ - .004), (-.02, -.040, z_ + .003), (.02, -.040, z_), (.062, -.026, z_ + .002)], .0035, k=.010, sub=True)      # forehead
        s.e((0, .125, .040), (.138, .150, .142), None, .02, disp=comb(16, .008)); rg = np.random.default_rng(4)
        waves(f, line=[(.006, -.020, .134), (.040, -.018, .137), (.086, .002, .118), (.124, .040, .072), (.142, .085, .005), (.146, .118, -.085), (.142, .130, -.185), (.150, .120, -.285), (.165, .115, -.370)], r=[.024, .034, .044, .052, .058, .062, .062, .052, .022], locks=7, wave=.15, swing=.60, deep=.66)      # swept off the brow, over the ears, down behind the jaw to the shoulders
        lk = lambda p, w, t, **q_: lock(s, p, np.asarray(w, float), np.asarray(t, float), **{**dict(grooves=3, twist=16., amp=.0055, k=.006, nrm=V(0, -1, .1)), **q_})
        for a in np.linspace(-1., 1., 9):      # long locks over the back of the head to the nape
            c_ = math.cos(1.25 * a); u_ = .07 * math.sin(11 * a + .7); p = np.array([(.10 * a, .11 + .05 * c_, .165 - .04 * abs(a)), (.125 * a, .16 + .075 * c_, .125), (.135 * a, .165 + .10 * c_, .0), (.135 * a, .16 + .085 * c_, -.12), (.15 * a + .018 * math.sin(7 * a), .15 + .07 * c_, -.23 + .5 * u_), (.17 * a + .035 * math.sin(7 * a + 1), .14 + .07 * c_, -.33 + u_)]); lk(p, [.018, .030, .034, .034, .030, .008], [.010, .016, .020, .022, .020, .006], wave=.050 + .014 * math.sin(9 * a), seed=1.3 * a, nrm=p - V(0, .1, 0))
        s.t([(0, .165, .0), (0, .160, -.14), (0, .150, -.25), (0, .145, -.40)], [.12, .125, .115, .03], [.09, .080, .055, .01], nrm=V(0, 1, 0), k=.01)      # nothing hollow behind the ears
        # the beard: a broad core from ear to ear, then two layers of locks; their ends are given on the chest in metres of the figure
        ch = b.f; sc = P.sc; on = lambda x, z, up: back((lambda q: q + ch.grad(q) * up)(ch.hug(np.array([V(x, -.40, z) / sc]), 0., np.array([x * .6, -.02, z]) / sc))[0])
        root = lambda a: V(.126 * math.sin(1.5 * a), -.052 + .118 * abs(a) ** 2.2, -.178 + .150 * abs(a) ** 1.6)
        s.t([root(a) + V(0, .018, -.012) for a in np.linspace(-1, 1, 9)], [.020, .030, .036, .042, .044, .042, .036, .030, .020], k=.02); m_ = on(.062, .69, .008); s.t([(0, -.02, -.20), (V(0, -.02, -.20) + m_) / 2, m_], [.105, .105, .060], [.045, .040, .022], nrm=V(0, -1, .1), k=.03)
        for lay_, n_ in ((0, 9), (1, 7)):
            for j in range(n_):
                a = -1 + 2 * (j + .5) / n_; r_ = root(a * (.98 if lay_ == 0 else .72)) + V(0, -.004 - .014 * lay_, -.004 + .012 * lay_); L_ = (1 - .42 * a * a) * (1. if lay_ == 0 else .68) * rg.uniform(.80, 1.14)
                tip = on(.056 + .085 * a + rg.uniform(-.008, .008), .775 - .165 * L_, .003 + .010 * lay_); mid = r_ * .55 + tip * .45 + V(.018 * a, -.034 - .012 * lay_, .004); w = rg.uniform(.023, .032) * (1.12 - .2 * lay_)
                p = np.array([r_ + V(0, .026, .016), r_ * .8 + mid * .2 + V(0, -.012, 0), mid, mid * .45 + tip * .55 + V(0, -.012, 0), tip + V(.013 * (-1) ** j, 0, -.010)]); lk(p, [w * .45, w, w * 1.05, w * .85, .005], [w * .35, w * .75, w * .8, w * .6, .004], wave=.029, seed=.7 * j + 2 * lay_, split=(-1) ** j * .8)
        for g in (-1, 1):      # moustache: two locks a side from under the nose over the corners of the mouth into the beard
            lk([(g * .006, -.066, -.094), (g * .030, -.068, -.104), (g * .060, -.056, -.132), (g * .078, -.046, -.175), (g * .070, -.056, -.215)], [.009, .014, .015, .012, .004], [.007, .010, .011, .009, .004], k=.004); lk([(g * .022, -.060, -.092), (g * .052, -.050, -.106), (g * .086, -.032, -.140), (g * .100, -.022, -.19)], [.008, .012, .012, .004], [.006, .009, .009, .004], k=.004)
            lk([(g * .118, .035, .02), (g * .128, .022, -.04), (g * .122, .006, -.10), (g * .112, -.012, -.16)], [.014, .020, .022, .010], [.010, .014, .015, .008])      # whiskers join hair and beard
        s.t([(-.020, -.062, -.134), (0, -.067, -.136), (.020, -.062, -.134)], [.006, .010, .006], k=.006)
    else:
        for g in (-1, 1): s.e((g * .062, -.010, -.100), (.042, .034, .046), None, .04)      # full, soft cheeks
        s.e((0, .124, .040), (.134, .148, .144), None, .02, disp=comb(18, .007))
        waves(f, line=[(.004, -.016, .146), (.034, -.012, .146), (.074, .004, .122), (.106, .034, .076), (.126, .078, .024), (.126, .130, -.018), (.10, .185, -.040), (.05, .230, -.045)], r=[.026, .036, .047, .056, .062, .062, .056, .046], locks=8, wave=.10, swing=.34, deep=.60)
        s.e((0, .262, -.095), (.098, .078, .088), None, .012, disp=lambda X, Y, Z, _: (.010 * np.sin(3 * np.arctan2(X, Z + np.float32(.095)) + 50 * np.hypot(X, Z + np.float32(.095)))).astype('f4'))      # the knot, wound
        lock(s, [(.02, .25, -.07), (.045, .205, -.12), (.03, .188, -.18), (.045, .185, -.24)], np.array([.020, .026, .022, .006]), np.array([.014, .018, .016, .006]), grooves=3, k=.006)
        rg = np.random.default_rng(5); c = V(0, .112, .030)
        for j, a in enumerate(np.linspace(-2.75, 2.75, 15)):      # the wreath: round flowers, a leaf between them
            d = V(math.sin(a), -math.cos(a), 0); p = c + d * V(.150, .166, 0) + V(0, 0, .100 + .02 * math.cos(a)) - d * .034; n = unit(d + V(0, 0, .75)); e1 = unit(np.cross(n, V(0, 0, 1))); e2 = np.cross(n, e1)
            if j % 3 == 1: s.t([p - e1 * .035, p + n * .012, p + e1 * .040], [.006, .019, .004], [.005, .007, .004], nrm=n, k=.004); continue
            r_ = rg.uniform(.025, .033); s.e(p + n * .004, (r_, r_, r_ * .62), np.stack([e1, e2, n], 1), .003, disp=lambda X, Y, Z, _, p=p, e1=e1, e2=e2: (.0045 * np.cos(5 * np.arctan2((X - np.float32(p[0])) * np.float32(e2[0]) + (Y - np.float32(p[1])) * np.float32(e2[1]) + (Z - np.float32(p[2])) * np.float32(e2[2]), (X - np.float32(p[0])) * np.float32(e1[0]) + (Y - np.float32(p[1])) * np.float32(e1[1]) + (Z - np.float32(p[2])) * np.float32(e1[2])))).astype('f4')); s.e(p + n * (r_ * .62), .010, None, .002, sub=True); s.e(p + n * (r_ * .55), .008, None, .001)
        # her right hand, loosely closed, the cheek resting on the bent fingers
        w = back(P.J['wrR']); e = back(P.J['elR']); K_ = [V(-.158 + .004 * j, -.030 + .036 * j, -.120 - .004 * j) for j in range(4)]; pm = (K_[1] + K_[2]) / 2; s.t([w + (e - w) * .34, w + (e - w) * .04, (w + pm) / 2 + V(-.006, 0, 0), pm], [.074, .064, .057, .058], [.070, .054, .038, .026], nrm=V(-1, -.1, .2), k=.02)
        s.e((-.134, .022, -.088), (.024, .050, .036), None, .01); s.e((-.128, -.012, -.105), (.030, .050, .042), None, .014)      # the fist is closed: no ring of thumb and finger (N3)
        for j, q in enumerate(K_):
            l_ = (.92, 1., .96, .80)[j]; s.t([q + V(.004, 0, -.02), q + V(-.006, 0, .012), q + V(.0, -.003, .048 * l_), q + V(.018, -.004, .070 * l_), q + V(.036, -.004, .062 * l_), q + V(.040, -.003, .040 * l_)], [.018, .0185, .0170, .0160, .0150, .0125], k=.004, n=5)
        s.t([(w + pm) / 2 + V(.004, -.035, 0), V(-.142, -.054, -.155), V(-.126, -.064, -.120), V(-.116, -.056, -.088)], [.020, .019, .016, .012], k=.008, n=5)
    v, q = f.mesh(); return out(v) * P.sc, q

def things(name, b, h=.0042):
    """What lies beside them, each a mesh in metres: his coil of rope, the ribbed shell and the flap of cloth over the plate's edge (231, 171); her anchor with ring and rope."""
    from women import _obox
    J = {k: v * b.scale for k, v in b.P.J.items()}; res = []
    def coil(s, c, R, r, turns, rise): th = np.linspace(0, 2 * np.pi * turns, int(18 * turns)); s.t([c + V((R - .010 * a / 6.28) * math.cos(a + .6), (R - .010 * a / 6.28) * math.sin(a + .6), r * .9 + rise * a / 6.28 + .004 * math.sin(3 * a)) for a in th], r, k=.002, n=3, disp=lambda X, Y, Z, U: (.30 * r * np.abs(np.sin(1.5 * U[1] + U[0] * np.float32(1.05 / r))) ** 1.5 - .10 * r).astype('f4'))      # three strands, wound
    if name == 'river_god':
        s = Kit(Field((.28, -.50, -.004), (.64, -.12, .22), h)); coil(s, V(.455, -.315, 0), .118, .021, 3.4, .031); s.t([(.56, -.27, .02), (.60, -.22, .02), (.60, -.16, .02), (.55, -.10, .02)], .021, k=.004, n=5); res.append((*s.f.mesh(), 2))
        f = Field((-.64, -.52, -.17), (-.28, .06, .48), h); s = Kit(f); A = np.array([(-.49, -.29, .070), (-.50, -.21, .095), (-.49, -.12, .16), (-.46, -.05, .27), (-.42, -.01, .41)])
        s.t(A, [.066, .086, .076, .052, .010], [.050, .072, .066, .046, .008], nrm=V(-.6, -.8, .3), k=.01, n=8, disp=lambda X, Y, Z, U: (.006 * (1 - np.abs(np.sin(U[0] * 34 + .5 * U[1]))) + .010 * np.abs(np.sin(5 * U[1] + 6 * U[0]))).astype('f4')); d = unit(A[0] - A[1]); s.e(A[0] + d * .035, V(.044, .040, .034), None, .008, sub=True)      # a fluted horn shell, its mouth forward (231)
        res.append((*f.mesh(), 2)); f.d[:] = 1; import drape
        u, w_ = np.meshgrid(np.linspace(-1, 1, 61), np.linspace(0, 1, 50)); o = -.20 + .40 * w_; wide = .165 * (1 - smooth(.44, 1.02, w_)) + .004; e = -.085 + u * wide + .02 * np.sin(5 * w_); bend = .020; low = np.maximum(o - .012, 0); fold = (.011 * np.sin(e * 58 + 2 * w_) + .002 * np.sin(e * 121 + 1)) * smooth(.0, .5, w_)
        O_ = np.minimum(o, .012) + bend * (1 - np.exp(-low / bend)) * .6 + fold * smooth(.45, .6, w_); Zz = .016 - np.maximum(low - bend * .4, 0) + np.maximum(fold, -.004) * (1 - smooth(.45, .6, w_)); r2 = 2 ** .5; m = -.865 / 2; P_ = np.stack([m + (e - O_) / r2, m - (e + O_) / r2, Zz], -1)      # the flap of cloth: from under the shell over the plate's edge, ending in a point
        for _ in range(2): P_[1:-1] = (P_[:-2] + 2 * P_[1:-1] + P_[2:]) / 4
        f.solid(*drape.solid(P_, .013), .004); res.append((*f.mesh(), 1))
    else:
        e = J['elR']; c = V(e[0] - .055, e[1] - .050, 0); a = unit(V(.30, -.95, 0)); n = unit(V(.95, .30, 0)); zt = e[2] - .025; f = Field((c[0] - .26, c[1] - .30, -.004), (c[0] + .30, c[1] + .26, zt + .14), h); s = Kit(f); X, Y, Z = grid(f); R = np.stack([a, n, V(0, 0, 1)], 1)
        for q, r in ((V(0, 0, zt / 2), (.021, .017, zt / 2)), (V(0, 0, zt - .034), (.020, .044, .017))): f.d = _soft(f.d, _obox(X, Y, Z, c + q, R, r), .004).astype('f4')      # shank and stock: square bars
        s.t([c + V(0, 0, zt + .042) + (a * math.cos(t) + V(0, 0, 1) * math.sin(t)) * .055 for t in np.linspace(0, 2 * np.pi, 17)], .013, k=.003, n=3)      # the ring
        arc = [c + a * (.17 * math.sin(t)) + V(0, 0, .030 + .20 * (1 - math.cos(t))) for t in np.radians((-66, -40, -14, 14, 40, 66))]; s.t(arc, [.018, .025, .030, .030, .025, .018], k=.010, n=5)
        for g, q, p in ((-1, arc[0], arc[1]), (1, arc[-1], arc[-2])): d = unit(q - p); s.t([q - d * .055, q - d * .01, q + d * .035], [.050, .042, .006], [.012, .012, .006], nrm=np.cross(d, n), k=.004, n=4)
        coil(s, c + a * .17 - n * .02 + V(0, 0, 0), .085, .018, 2.3, .027); s.t([c + V(0, 0, zt + .0) + a * .045, c + a * .075 - n * .01 + V(0, 0, zt - .10), c + a * .070 - n * .035 + V(0, 0, zt * .5), c + a * .10 - n * .03 + V(0, 0, .06)], .0165, k=.003, n=8, disp=lambda X, Y, Z, U: (.005 * np.abs(np.sin(1.5 * U[1] + U[0] * 62)) ** 1.5).astype('f4')); v, q = f.mesh(); v = np.asarray(v, float)
        v[:, :2] = c[:2] + (v[:, :2] - c[:2]) * .76 + np.outer(v[:, 2] - zt, (n * .11 + a * .07)[:2]); res.append((v, q, 2))      # smaller, and it leans: the top stays under her elbow, the foot stands out towards the corner
    return res
REST = dict(river_god=('R', V(.03, -.75, -.25), -1), nymph=('L', V(.16, -.95, .0), 1))      # the hand that rests on the cloth, its direction, the side of its thumb (+1: to the right of that direction)
def rest_hand(name, b, h=.0035):
    """His right hand on the knee, her left hand in the lap: palm and four closed fingers follow the cloth they lie on (posed hands stood over it like bridges with black holes, review 2, G2 and N6)."""
    t, d, side = REST[name]; sc = b.scale; w = b.P.J['wr' + t] * sc; e = b.P.J['el' + t] * sc; d = unit(d); f = Field(w - .19, w + .19, h); s = Kit(f)
    def on(p, up): p = b.f.hug(np.array([p]) / sc, 0.); return (p[0] + b.f.grad(p)[0] * up / sc) * sc
    K = on(w + d * .078, .012); n = unit(b.f.grad(K[None] / sc)[0]); r = unit(np.cross(d, n)); fore = unit(w - e)
    s.t([w - fore * .045, w - fore * .005, (w + K) / 2 + n * .004, K], [.031, .030, .036, .039], [.027, .023, .017, .013], nrm=n, k=.014)      # wrist, back of the hand
    s.e((w + K) / 2 - n * .012, (.034, .034, .022), None, .014)      # the ball of the thumb: nothing hollow under the palm
    for j in range(4):
        o = (j - 1.5) * .0185 * side * -1; L = (.92, 1., .95, .78)[j] * .078; g = unit(d + r * o * .3); p0 = K + r * o; q = [p0 - g * .02, p0 + n * .003]; c = p0
        for u, up in ((.42, .0125), (.74, .009), (1., .006)): c = on(p0 + g * L * u if u < .5 else c + g * L * .3, up); q.append(c)
        s.t(q, [.0100, .0112, .0108, .0102, .0080], k=.004, n=5)
    a = (w + K) / 2 + r * .024 * side; p1 = on(a + d * .030 + r * .020 * side, .011); s.t([a - d * .01, p1, on(p1 + d * .034, .008)], [.014, .0115, .0075], k=.008, n=5)
    return f.mesh()
def _soft(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4

# the folds: points in metres of the figure (pulled onto the cloth, so they need to be right within 3 cm), height and half width along the line, lean to one side; read off 171, 111 and 231
def between(A, B, ks, H, W, lean):
    """Ridges side by side, each a mix of the two outer lines A and B (0 = A, 1 = B): they keep one flow and close up or open where A and B do. No two are equally high or wide."""
    H, W = np.array(H), np.array(W); late = lambda i: 1 - .6 * (i % 3 == 1) * smooth(.5, .1, np.linspace(0, 1, len(H)))      # every third one starts lower down, or they read as a comb
    return [(np.array(A) * (1 - k) + np.array(B) * k, H * late(i) * (1 + .16 * math.sin(2.4 * i + 1)), W * (1 + .20 * math.sin(1.7 * i + .5)), lean) for i, k in enumerate(ks)]
BIG, WIDE, SWAG = (0, .022, .038, .042, .042, .040, .036), (.007, .018, .025, .027, .027, .026, .024), (0, .020, .036, .042, .038, .022, 0)      # height and half width along a big ridge, metres: BIG grows out of the taut cloth and runs into the hem, SWAG dies away at both ends
pol = lambda c: lambda *q: [(c[0] + r * math.sin(math.radians(a)), c[1] + r * math.cos(math.radians(a)), z) for a, r, z in q]      # points round an upright axis: degrees from her or his back towards the left side, radius, height
G_, N_ = pol((-.046, -.10)), pol((.03, -.09)); thin = lambda k: (tuple(k * x for x in BIG), tuple(.8 * x for x in WIDE))
FOLDS = dict(      # long RAISED ridges that follow one flow (gate 2: ten thin ones read as bath towel)
    river_god=between([(-.27, -.46, .46), (-.29, -.53, .27), (-.31, -.61, .01)], [(-.29, -.33, .46), (-.37, -.23, .25), (-.43, -.12, .0)], (0, .24, .48, .74, 1), BIG, WIDE, .6)      # from under his hand down the outside of the shin, a fan
        + between([(-.19, -.31, .50), (-.13, -.24, .44), (-.05, -.20, .32), (.03, -.19, .30), (.11, -.17, .28)], [(-.21, -.50, .35), (-.14, -.50, .22), (-.05, -.48, .15), (.04, -.50, .16), (.13, -.52, .19)], (0, .2, .4, .72, 1), SWAG, WIDE, .6)      # loops between raised knee and flat thigh, one below the other
        + between([(.12, -.15, .28), (.17, -.28, .25), (.21, -.40, .22), (.23, -.52, .19), (.23, -.61, .06)], [(.21, -.07, .18), (.27, -.20, .14), (.31, -.35, .09), (.32, -.50, .06), (.29, -.60, .01)], (0, .33, .66, 1), BIG, WIDE, -.6)      # hip, flat thigh, knee, plate
        + between([(.19, -.61, .14), (.08, -.56, .11), (-.03, -.50, .10), (-.17, -.52, .10)], [(.21, -.61, .07), (.09, -.57, .035), (-.02, -.50, .04), (-.18, -.53, .02)], (0, 1), SWAG, WIDE, .5)      # along the lying shin to the hem
        + [(G_((278, .18, .335), (290, .23, .27), (300, .25, .238), (320, .245, .213), (340, .23, .204), (0, .23, .206), (20, .23, .202), (40, .25, .206), (60, .255, .218), (80, .255, .240), (100, .24, .262)), (.018, .024, .022, .026, .022, .026, .022), (.013, .016, .015, .017, .015, .017, .014), .2),      # the rolled upper edge of the cloth, all round behind him (G1)
           (G_((288, .25, .19), (310, .26, .160), (340, .245, .145), (10, .25, .150), (40, .265, .145), (62, .27, .16)), (0, .016, .020, .018, 0), (.012, .018, .020, .018, .012), -.5)]
        + between(G_((300, .25, .18), (300, .265, .11), (301, .28, .05), (302, .30, .0)), G_((422, .255, .18), (424, .27, .11), (426, .29, .05), (428, .31, .0)), (0, .24, .47, .78, 1), *thin(.38), .5)      # behind, down to the plate
        + between(G_((228, .46, .43), (244, .38, .34), (262, .30, .27), (284, .24, .20)), G_((228, .48, .24), (245, .47, .15), (262, .39, .09), (284, .28, .05)), (0, .34, .68, 1), SWAG, WIDE, .5),      # from the raised knee back over thigh and hip (231)
    nymph=between([(-.07, -.43, .45), (-.08, -.52, .29), (-.05, -.62, .14), (-.03, -.70, .0)], [(-.16, -.35, .40), (-.20, -.38, .24), (-.21, -.43, .11), (-.20, -.50, .0)], (0, .18, .50, .74), BIG, WIDE, .6) + between([(-.16, -.35, .40), (-.20, -.38, .24), (-.21, -.43, .11), (-.20, -.50, .0)], [(-.10, -.16, .39), (-.20, -.08, .24), (-.27, -.10, .11), (-.30, -.22, -.01)], (0, .32, .52, .82, 1), BIG, WIDE, .6)      # her right side: from knee and thigh down the wedge, closest at the ankle
        + [([(-.01, -.45, .45), (.03, -.53, .33), (.055, -.59, .23), (.07, -.63, .15)], (0, .022, .030, .024, 0), (.008, .020, .024, .018, .012), .6), ([(.27, -.52, .31), (.23, -.62, .22), (.20, -.72, .20), (.17, -.82, .14), (.14, -.90, .04)], tuple(.35 * x for x in SWAG), WIDE, .6)]      # between the legs, to the feet
        + between([(.27, -.06, .30), (.33, -.11, .19), (.38, -.20, .08), (.41, -.30, .0)], [(.24, .04, .30), (.30, .05, .18), (.34, .04, .08), (.37, .03, .0)], (.4,), BIG, WIDE, .5)      # from the girdle over her left hip to the plate
        + between([(.28, -.34, .36), (.32, -.48, .31), (.32, -.62, .29), (.28, -.76, .21), (.21, -.89, .14)], [(.37, -.24, .22), (.43, -.40, .18), (.435, -.56, .17), (.36, -.74, .12), (.25, -.90, .07)], (0, .55), *thin(.42), -.6) + between([(.37, -.24, .22), (.43, -.40, .18), (.435, -.56, .17), (.36, -.74, .12), (.25, -.90, .07)], [(.36, -.14, .13), (.42, -.32, .07), (.42, -.52, .04), (.38, -.72, .03), (.28, -.90, .0)], (.1, 1), *thin(.5), -.6)      # her left side, all sweeping to the foot
        + between([(-.02, -.33, .50), (.04, -.36, .42), (.10, -.34, .27), (.17, -.31, .28), (.24, -.29, .30)], [(.0, -.41, .49), (.05, -.43, .36), (.11, -.42, .27), (.17, -.42, .26), (.21, -.41, .28)], (0, 1), (.008, .028, .026, .008), (.012, .022, .022, .012), .5)      # across the lap
        + between([(.21, -.20, .73), (.17, -.27, .60), (.15, -.29, .46), (.14, -.27, .34)], [(.20, -.20, .74), (.10, -.24, .62), (.0, -.24, .48), (-.07, -.21, .35)], (0, .33, .66, 1), (.006, .022, .024, .010), (.012, .020, .022, .016), .5)
        + [(N_((236, .29, .31), (262, .265, .305), (285, .235, .300), (320, .245, .300), (0, .245, .300), (30, .245, .300), (60, .25, .300), (88, .27, .302)), (.018, .026, .022, .028, .022, .026, .018), (.014, .019, .017, .020, .017, .019, .014), .2)]      # the sash, all round her back (N2)
        + between(N_((64, .23, .69), (54, .20, .57), (47, .19, .45), (47, .22, .345)), N_((34, .24, .64), (24, .22, .54), (18, .20, .44), (14, .235, .345)), (0, .5, 1), (.008, .026, .028, .016), (.011, .017, .019, .017), .5)      # hanging folds from the knot over her back
        + between(N_((80, .25, .70), (82, .25, .61), (84, .235, .51)), N_((122, .29, .71), (119, .32, .61), (113, .30, .51)), (0, .5, 1), (0, .017, .018, .006), (.010, .016, .018, .014), .5)      # the sleeve
        + between(N_((30, .25, .27), (32, .27, .17), (33, .30, .06), (33, .31, .0)), N_((92, .27, .27), (90, .31, .17), (86, .34, .06), (84, .35, .0)), (0, .35, .70, 1), *thin(.75), .5))      # pleats from the knot on her left shoulder to the girdle

def even(p, n):
    for _ in range(n): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    return p
def drapery(F, v, q, rows, live):
    """Lays the ridges on the fine mesh v, q of the plain mass F, last of all and in one pass (after women.drapery, NOTES-women.md): round crest, one steep side it leans over, one gentle side running out, tapered ends; where two meet the higher wins, so they merge or leave a valley.
    live(p): 1 where there is cloth, 0 on skin."""
    N = normals(v, q, 8); g = lambda x, u: np.interp(u, np.linspace(0, 1, np.size(x)), x)
    up = np.zeros(len(v), 'f4'); side = np.zeros((len(v), 3), 'f4'); o = np.argsort(v[:, 2]); z = v[o, 2]; K = 5
    for P, H, W, lean in rows:
        S = F.hug(spline(P, 12)); S = even(F.hug(even(S, 8)), 4)      # a crest is one calm curve: hugging a stepped surface left it jagged
        ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; m = max(8, int(ln[-1] / .004)); s = np.linspace(0, ln[-1], m); D = np.stack([np.interp(s, ln, S[:, k]) for k in range(3)], 1); u = s / ln[-1]; t = unit3(np.gradient(D, axis=0)); n = unit3(even(F.grad(D), 30)); sd = unit3(np.cross(t, n))
        ww = g(W, u); hh = g(H, u) * smooth(0, 1, s / .02 + .3) * smooth(0, 1, (ln[-1] - s) / (.05 if D[-1, 2] < .04 else .14) + .1); reach = float(np.max(W)) * (1 + 1.2 * abs(lean)) + .01
        a, b = np.searchsorted(z, (D[:, 2].min() - reach, D[:, 2].max() + reach)); I = o[a:b]; I = I[((v[I] > D.min(0) - reach) & (v[I] < D.max(0) + reach)).all(1)]
        for I in np.array_split(I, max(1, len(I) * m // 5000000 + 1)):
            if not len(I): continue
            e2 = (v[I] ** 2).sum(1)[:, None] - 2 * v[I] @ D.T + (D ** 2).sum(1); k = e2.argmin(1); dv = v[I] - D[k]; al = (dv * t[k]).sum(1); x = (dv * sd[k]).sum(1); x = np.where(x < 0, -1, 1) * np.sqrt(np.maximum(e2[np.arange(len(I)), k] - al ** 2, 0)); face = smooth(-.1, .45, (N[I] * n[k]).sum(1))
            d = np.hypot(x, np.maximum(np.abs(al) - .006, 0)) / (ww[k] * np.where(x * lean > 0, 1 - .45 * abs(lean), 1 + 1.2 * abs(lean))); e = (hh[k] * face * (1 - smooth(.08, 1, d))).astype('f4') ** K; up[I] += e; side[I] += (e * np.sign(lean))[:, None] * sd[k]
    H = up ** (1 / K); return v + (N * H[:, None] + side / np.maximum(up, 1e-14)[:, None] * (H * .06)[:, None]) * live(v)[:, None]
    for _ in range(8): c = v[q].mean(1); v = v + (np.stack([sum(np.bincount(q[:, i], c[:, k], len(v)) for i in range(4)) for k in range(3)], 1) / np.bincount(q.ravel(), minlength=len(v))[:, None] - v) * (up > 0)[:, None]      # the steep sides are few stretched faces: evened out over about 8 mm
    return v

CELL = .006
def stuff(name, M):
    """Which material lies where, for patina(): cache/masks/<name>_cloth.npz with two grids of 6 mm, the share of cloth and of things (rope, shell, anchor) round every surface point of the meshes M; the rest is skin and hair.
    Without it cloth and skin got one paint, and the clothed hips and her back read as bare (review 2, G1 and N2)."""
    lo, hi = (np.array(x) for x in BOX[name]); n = np.ceil((hi - lo) / CELL).astype(int) + 12; lo = lo - 5 * CELL; N, C, T = (np.zeros(n.prod(), 'f4') for _ in range(3))
    for v, _, kind in M:
        g = np.clip(((v - lo) / CELL).round().astype(int), 0, n - 1); i = g[:, 0] * n[1] * n[2] + g[:, 1] * n[2] + g[:, 2]; kind = np.broadcast_to(np.asarray(kind, float), len(v))
        N += np.bincount(i, minlength=len(N)).astype('f4'); C += np.bincount(i, np.where(kind > 1, 0, kind), len(N)).astype('f4'); T += np.bincount(i, kind > 1, len(N)).astype('f4')
    N, C, T = (a.reshape(n) for a in (N, C, T))
    for r in range(3):      # spread outwards: the baked positions are good to 4 mm only
        for ax in range(3): N, C, T = (a + .5 * (np.roll(a, 1, ax) + np.roll(a, -1, ax)) for a in (N, C, T))
    N = np.maximum(N, 1e-6); (HERE / 'cache/masks').mkdir(parents=True, exist_ok=True); np.savez_compressed(HERE / f'cache/masks/{name}_cloth.npz', lo=lo, cloth=(C / N * 255).round().astype('u1'), thing=(T / N * 255).round().astype('u1'))
def material(name, p):
    """Share of cloth and of things at the points p (n x 3, metres)."""
    m = np.load(HERE / f'cache/masks/{name}_cloth.npz'); g = (np.asarray(p, 'f4') - m['lo'].astype('f4')) / np.float32(CELL); out = []
    for k in ('cloth', 'thing'):
        a = m[k]; q = np.clip(g, 0, np.array(a.shape) - 1.001); i = q.astype('i4'); f = q - i; r = np.zeros(len(q), 'f4')
        for c in np.ndindex(2, 2, 2): j = i + c; r += a[j[:, 0], j[:, 1], j[:, 2]] * np.prod(np.where(c, f, 1 - f), 1)
        out.append(r / 255)
    return out

def normals(v, q, soft=0):
    n = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]]); add = lambda F_: np.stack([sum(np.bincount(q[:, i], F_[:, k], len(v)) for i in range(4)) for k in range(3)], 1); N = add(n)
    for _ in range(soft): N = add(unit3(N)[q].mean(1))
    return unit3(N)

def clay(name, h=None, skin=.003):
    """The figure with its one closed skin b.whole (v, q) in metres: body with taut cloth, folds cut last, then head, attributes, all joined on one grid."""
    import openvdb
    from women import finer, keep_big
    b = figure(name, h or SIZE[name][0], None, None, None); sc = b.scale; res = [(*head(name, b), 0), *things(name, b)]; res.append((*rest_hand(name, b), 0)); F_ = object.__new__(Field); F_.lo, F_.h, F_.n, F_.ax, F_.d = b.f.lo * sc, b.f.h * sc, b.f.n, [a * np.float32(sc) for a in b.f.ax], b.f.d * np.float32(sc)
    sk = b.sk; cloth = lambda p: smooth(.004, .010, sk.at(p / sc)); v, q = finer(*F_.mesh())
    e = np.sort(np.stack([q, np.roll(q, -1, 1)], -1).reshape(-1, 2), 1); m = np.maximum(.7 * cloth(v), (name == 'nymph') * smooth(.10, .05, np.abs(v[:, 1] + .065)) * smooth(.12, .17, v[:, 0]) * smooth(.46, .40, v[:, 2])); n_ = np.bincount(e.ravel(), minlength=len(v))[:, None]      # all cloth is evened before the ridges go on (steps where two spans of the tent meet read as cuts); the seam below her left sleeve fully
    kind = np.maximum(smooth(.35, .65, cloth(v) * smooth(.009, .004, b.c.at(v / sc))), smooth(.002, -.008, b.g.at(v / sc)))      # 1 on the garment, 0 on skin: the neck and the hand are new forms too, but not cloth
    for _ in range(60): v = v + (np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) + np.bincount(e[:, 1], v[e[:, 0], k], len(v)) for k in range(3)], 1) / n_ - v) * m[:, None]
    w, d = b.P.J['wr' + REST[name][0]] * sc, unit(REST[name][1]); calm = lambda p: cloth(p) * smooth(.045, .095, np.linalg.norm(p - w - np.clip((p - w) @ d, 0, .15)[:, None] * d, axis=1))      # no ridge rises through the hand that lies on the cloth
    M = [(drapery(F_, v, q, FOLDS[name], calm), q, kind), *res]; del v, q, F_, res, kind; b.f = b.sk = b.c = b.g = sk = None; stuff(name, M)
    lo, hi = (np.array(x) for x in BOX[name]); hi = hi + V(.03, 0, .06); n = np.ceil((hi - lo) / skin).astype(int); M[0][0][:, 1] -= sum(g_ * np.exp(-((M[0][0] - V(*p_)) ** 2).sum(1) / .06 ** 2) for g_, p_ in ((.026, (.165, .105, .640)), (.009, (-.155, .100, .600)))) * (name == 'nymph'); G = [openvdb.FloatGrid.createLevelSetFromPolygons((v - lo) / skin, triangles=np.vstack([q[:, :3], q[:, [0, 2, 3]]]).astype(np.uint32), halfWidth=3.) for v, q, _ in M]; del M; out = openvdb.FloatGrid(background=3.)
    x, y = (lo[i] + skin * np.arange(n[i]) for i in (0, 1)); ax = np.abs(x)[:, None]; edge = np.maximum(YF - y, np.minimum(ax - PX, ax - .865 - y)) + .008; shaft = (y - (YB - .004))[None]
    for k in range(0, n[2], 64):      # in slabs: memory
        D = np.full((n[0], n[1], min(64, n[2] - k)), 3, 'f4'); d = np.empty_like(D)
        for g in G: g.copyToArray(d, ijk=(0, 0, k)); np.minimum(D, d, out=D)
        z = lo[2] + skin * (k + np.arange(D.shape[2])); np.maximum(D, (np.maximum(np.minimum(-z[None, None] - .003, -edge[..., None]), shaft[..., None]) / skin).clip(-3, 3).astype('f4'), out=D); out.copyFromArray(D, ijk=(0, 0, k))      # nothing goes into the plate or the shaft; cloth may hang over the plate's edge
    del G, D, d; v, q = out.convertToQuads(0.); del out; v, q = keep_big(v * skin + lo, q); np.savez(HERE / f'cache/clay_{name}.npz', v=v.astype('f4'), q=q.astype('i4'), **{f'J_{k}': x * sc for k, x in b.P.J.items()}, fold=b.fold)
    import resource; print('CLAY', name, len(q), 'quads', v.min(0).round(3), v.max(0).round(3), 'peak MB', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)); b.whole = (v, q); return b

# ---------- the figures
def lay_foot(v, P, t='L', d=V(.10, -1., -.10), up=V(0, -.10, 1), lift=V(0, 0, .022)):
    """The nymph's far foot was posed heel down, toes up (a hook at the end of the arm): turned about the ankle until it lies flat, toes forward."""
    a = P.J['an' + t]; k = P.J['kn' + t]; i = P.i['foot' + t]; toe = P.to('foot' + t, P.rest[i] + V(0, -.19, -.063)); far = lambda p, q: np.linalg.norm(v - p - np.clip((v - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)[:, None] * (q - p), axis=1); sole = unit(P.R[i] @ V(0, 0, -1)); foot = np.minimum(far(a + sole * .03, toe), far(a + sole * .03, a + sole * .05 - unit(toe - a) * .05))
    other = np.minimum.reduce([far(a + (k - a) * .16, k)] + [far(P.J[x], P.J[y]) for x, y in (('anR', 'knR'), ('knR', 'hipR'))]); w = smooth(-.025, .035, other - foot) * (foot < .11); w = w * w * (3 - 2 * w); R = frame(d, up) @ P.R[i].T; P.R[i] = R @ P.R[i]
    v = v + ((v - a) @ R.T - (v - a) + lift) * w[:, None]; P.head[i] = a + (P.head[i] - a) @ R.T + lift; J = P.J['anL'] = a + lift; return v

def mend(name, v, P):
    """Last changes to the posed skin v (life metres) and the joints P, in numpy so that the previews outside Blender show them too. The god: right hand onto the top of the raised knee; back and upper arms
    slimmer where the shaft's carved brackets stand (0.47 to 0.74 m, free half width 0.16 m behind y = +0.05, parts/fountain/build.py) and all of him MOVE nearer the front. The nymph: no pout."""
    v = v.copy(); sc = P.sc; ga = lambda x, w: np.exp(-(x / w) ** 2)
    if name == 'nymph':
        i = P.i['head']; q = (v - P.head[i]) @ P.R[i] / P.big + P.rest[i] - P.eye; x, y, z = q.T; m = (y < 0) * (np.abs(x) < .06); d = np.zeros_like(q)
        d[:, 1] = .0052 * ga(z + .072, .012) * ga(x, .024) * m; d[:, 2] = (-.22 * (z + .075) * ga(z + .075, .014) * ga(x, .028) + .0030 * ga(np.abs(x) - .027, .009) * ga(z + .073, .010)) * m; v = v + d @ P.R[i].T * P.big
        c_, s_ = math.cos(.27), math.sin(.27); P.R[i] = P.R[i] @ np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]]); return lay_foot(v, P)      # the head 15 degrees further down (105, 171; review 2, N4)
    J = P.J; hand = P.head_of('middle1R'); arm = [J['elR'], J['wrR'], hand, P.head_of('middle3R')]; kn = [J['hipR'], J['knR'], J['anR']]; ax = unit(J['wrR'] - J['elR']); L = np.linalg.norm(J['wrR'] - J['elR'])
    def near(q, pts): return np.min([np.linalg.norm(q - a - np.clip((q - a) @ (b_ - a) / ((b_ - a) @ (b_ - a)), 0, 1)[:, None] * (b_ - a), axis=1) for a, b_ in zip(pts[:-1], pts[1:])], 0)
    def lift(q, w=1.): return q + (smooth(.1, .95, (q - J['elR']) @ ax / L) * w)[:, None] * V(-.034, .0, .020)
    v = lift(v, smooth(.095, .075, near(v, arm)) * smooth(-.012, .004, near(v, kn) - .055 - near(v, arm) + .045)); own = [k for k, n in enumerate(P.names) if n.endswith('R') and n.startswith(('hand', 'thumb', 'index', 'middle', 'ring', 'little', 'fore2'))]; P.head[own] = lift(P.head[own]); J['wrR'] = lift(J['wrR'][None])[0]
    x, y, z = v.T * sc; slim = smooth(.09, .19, np.abs(x)) * smooth(.34, .46, z) * smooth(.92, .78, z) * (y > .0); v[:, 1] -= slim * .32 * y / sc
    v = lay_foot(v, P, d=V(-1, -.62, -.02), up=V(0, 0, 1), lift=V(-.080, -.040, .030))
    v = v + MOVE / sc; P.head = P.head + MOVE / sc; P.J = {k: a + MOVE / sc for k, a in J.items()}; return v
MOVE = V(0, -.075, 0)

def dress(name, b, P, like):
    """Everything but the bare body: drapery first (BRIEF.md, Modesty), then attributes, hair and beard. b holds the posed skin already."""
    J = P.J; sc = P.sc; f = b.f; t = REST[name][0]; w, m3 = J['wr' + t], P.head_of('middle3' + t); d = unit(m3 - w)      # the hand that rests on the cloth goes, before the cloth is laid: rest_hand() puts a new one on it
    f.d = np.where((np.minimum(whole(f, tube([w + d * .012, w + d * .10, m3 + d * .07], .062)), whole(f, tube([w + d * .02, P.head_of('thumb2' + t), P.head_of('thumb3' + t) * 2 - P.head_of('thumb2' + t)], .040))) < 0) & (whole(f, tube([J['hip' + t], J['kn' + t], J['an' + t]], [.085, .060, .05])) > 0) & (plane(f, w + d * .008, d) > 0), .03, f.d).astype('f4'); sk = copy(f); X, Y, Z = grid(f); god = name == 'river_god'; Rp, Rc, Rh = P.rot_of('pelvis'), P.rot_of('chest'), P.rot_of('head')
    H = lambda x, y, z: P.to('head', P.eye + V(x, y, z)); C = lambda x, y, z: P.to('chest', J['nb0'] + V(x, y, z)); root = J['root']; px, yf = PX / sc, YF / sc
    toe = {t: P.to('foot' + t, P.rest[P.i['foot' + t]] + V(0, -.19, -.063)) for t in 'LR'}; an = {t: J['an' + t] for t in 'LR'}; kn = {t: J['kn' + t] for t in 'LR'}; hip = {t: J['hip' + t] for t in 'LR'}
    feet = np.minimum(*(np.maximum(whole(f, tube([an[t] - unit(toe[t] - an[t]) * .06, an[t] + (toe[t] - an[t]) * .5, toe[t] + unit(toe[t] - an[t]) * .11], .086)), -plane(f, an[t] + unit(toe[t] - an[t]) * OUT[name][t], unit(toe[t] - an[t]) + V(0, 0, .5))) for t in 'LR'))      # negative round the feet beyond the ankle: they stay bare, the cloth ends round the ankle and rests on the instep
    cl = Cloth(b, sk, like); mid = (hip['L'] + hip['R']) / 2; cap = lambda pts, r: whole(f, tube(pts, r))
    waist = plane(f, root + Rp @ V(0, 0, .095 if god else .10), Rp @ V(0, -.25 if god else -.1, 1))      # the cloth's upper edge: low on his hips, at her waist
    arms = np.minimum(*(cap([J['el' + t], J['wr' + t] * .55 + J['el' + t] * .45] if t == REST[name][0] else [J['el' + t], J['wr' + t], P.head_of('middle3' + t)], [.062, .052] if t == REST[name][0] else [.062, .052, .058]) for t in 'LR'))      # forearms and hands stay bare too
    lower = np.minimum(np.minimum(*(cap([hip[t], kn[t], an[t]], [.125, .10, .08]) for t in 'LR')), np.maximum(whole(f, ell(root + Rp @ V(0, 0, -.03), (.25, .21, .17), Rp)), waist))      # round legs and pelvis (the raised knee is above the waist: no plane will do)
    carry = (sk.d < 0) & (lower < 0) & (arms > -.028) & (feet > -.03); lower = np.maximum.reduce([lower, -feet, -arms])      # carry: the skin the big cloth lies on, also under a hand that rests on it
    z_ = V(0, 0, .034 if god else .04); over = np.minimum(*(cap([J['el' + t] * .4 + J['wr' + t] * .6 + z_, J['wr' + t] * (.85 if t == REST[name][0] else 1) + J['el' + t] * (.15 if t == REST[name][0] else 0) + z_, P.head_of('middle1' + t) + z_, P.head_of('middle3' + t) + z_][:2 if t == REST[name][0] else 4], .046 if god else .052) for t in 'LR'))      # above a hand: no cloth falls over it
    x2, y2 = f.ax[0][:, None].astype(float), f.ax[1][None, :].astype(float); edge = np.maximum(yf - y2, np.minimum(np.abs(x2) - px, np.abs(x2) - .865 / sc - y2))      # positive beyond the plate (its arm and the inner corners)
    kR, kL, aR, aL = kn['R'], kn['L'], an['R'], an['L']; up = V(0, 0, 1); cl.loose(.011, lower, r=.016); cl.soft = None; on = lambda pts, toward=None: cl.c.hug(np.array(pts, float), 0., toward)
    L_ = lambda u: hip['L'] + (kL - hip['L']) * min(u, 1) + (aL - kL) * max(u - 1, 0); R_ = lambda u: hip['R'] + (kR - hip['R']) * min(u, 1) + (aR - kR) * max(u - 1, 0)      # along each leg: 0 hip, 1 knee, 2 ankle
    fillet = .002 + .045 * smooth(.0, .06, np.minimum(over, arms)).astype('f4')      # none near a hand: it stays free
    if god and not b.ball:      # (the head ball holds no cloth)
        d, U = tube([root + Rp @ V(0, .02, .16), root + V(0, .03, .0), root * (1, 1, 0) + V(0, .04, -.02)], [.180, .215, .245], [.125, .165, .185], nrm=Rp[:, 1], info=True)[2](*grid(f)); wrap = plane(f, root + Rp @ V(0, 0, .115), Rp @ V(0, .05, 1))      # behind and at the sides the cloth is wrapped round the hips, loose and in folds, up to the waist (it had sunk to the seat)
        cl.c.d = np.minimum(cl.c.d, np.maximum.reduce([d - .014 * np.sin(6.5 * U[1] + .9 * np.sin(3 * U[1])) ** 2, wrap, -arms])).astype('f4'); cl.loose(.024, np.maximum.reduce([wrap, whole(f, ell(root + Rp @ V(0, .03, .02), (.27, .25, .20), Rp)), -arms])); del d, U, wrap; q = on([root + Rp @ V(.20 * math.sin(t), -.17 * math.cos(t), .108) for t in np.linspace(1.5, 2 * np.pi - 1.3, 16)], root + Rp @ V(0, 0, .108)); cl.roll(q, cl.c.grad(q), .014 + .003 * np.sin(1.9 * np.arange(16)), twist=40.)
        cl.tent(carry, [(R_(u) + V(.03, 0, .03), L_(v_) + V(-.01, .0, .05), g_) for u, v_, g_ in ((.92, .10, .07), (.80, .35, .09), (.60, .20, .06), (.35, .10, .03), (1.15, .55, .05), (1.4, .8, .04), (.7, .5, .06), (.85, .6, .07), (.95, .75, .07))], edge, th=.013, slope=3.6, lap=1., k=fillet)      # taut over knee, shin and lying thigh; between the thighs it hangs through
    elif not god:
        xc, yc, zc = (plane(f, C(0, 0, 0), Rc[:, i]) for i in (0, 1, 2)); back = smooth(.0, .11, yc); neck = (zc - (.42 * xc - .045) * (1 - back) - (.10 * xc + .004) * back).astype('f4') * np.float32(.92); del yc, zc, back      # the upper hem: from the top of her left shoulder down across the breastbone to under the right arm; at the back it runs high, from shoulder to shoulder
        shL, shR = P.head_of('upperL'), P.head_of('upperR'); pS = shL * .42 + J['elL'] * .58; nS = unit(unit(J['elL'] - shL) - Rc[:, 0] * .55)      # the cloth falls from the knot over the upper arm, longer on the outside: no sleeve with a cut edge (cut higher, at the shoulder, the side of the chest showed: never)
        armL = cap([shL, J['elL'], J['wrL'], P.head_of('middle3L')], .070); armR = cap([shR * .55 + J['elR'] * .45, J['elR'], J['wrR'], P.head_of('middle3R')], .074); cut = np.maximum(np.minimum(np.minimum(-armL, plane(f, pS, nS)), cap([C(.06, .0, -.13), root + Rp @ V(.05, 0, .06)], .12)), -armR)      # no cloth on the left arm below the sleeve's end (but always on the side of the body behind it), none on the right arm
        cl.soft = None; cl.loose(.02, np.maximum.reduce([neck, -waist - np.float32(.15), -xc - np.float32(.24), cut]), r=.030, lift=.004); del xc, armL      # down over the belly into the lap: one garment from shoulder to feet
        cl.c.add(ell(C(-.105, -.082, -.170), (.072, .062, .080), Rc), .030)      # the cloth bunches under the right arm: the cut round that arm left the side of the chest open
        cl.c.add(tube([root + Rp @ V(0, .02, .16), root + V(.02, .03, .02), root * (1, 1, 0) + V(.03, .04, -.02)], [.13, .205, .225], [.11, .175, .205], nrm=Rp[:, 1]), .03)      # the skirt stands out from girdle to plate: no body under it
        cord, c_ = cl.gathers(P, C, root, neck, np.minimum(arms, -cut)); e_ = unit(J['elL'] - shL); o_ = unit((shL + J['elL']) / 2 - C(0, 0, -.20)); q = np.sqrt(np.maximum((X - np.float32(shL[0])) ** 2 + (Y - np.float32(shL[1])) ** 2 + (Z - np.float32(shL[2])) ** 2 - plane(f, shL, e_) ** 2, 0)); cl.c.d = np.where((q < .17) & (plane(f, shL, e_) > .02) & (plane(f, shL, o_ - e_ * (o_ @ e_)) > .0), np.maximum(cl.c.d, q - np.float32(.064) + np.minimum(.5 * plane(f, pS, nS), 0) - 2 * np.maximum(.035 - plane(f, shL, o_ - e_ * (o_ @ e_)), 0)), cl.c.d).astype('f4')      # towards its end the sleeve lies close to the arm on the outside (it stood off like a wing)
        q, n = cl.lay(cord, .008, c_); cl.roll(q, n, .024, k=.006, twist=45.); del cut, neck      # the girdle: a roll of cloth
        cl.c.add(ell(C(.168, .0, .018), (.036, .032, .028), Rc), .012)      # the cloth is gathered in a knot on the left shoulder; the arm below it is bare
        for dx, dy in ((.02, -.04), (-.03, -.05), (.03, .04)): cl.c.add(tube(cl.lay([C(.168 + .3 * dx, .3 * dy, .010), C(.168 + dx, dy, -.02), C(.168 + 1.8 * dx, 1.8 * dy, -.065)], 0., C(.1, 0, -.1))[0], [.014, .012, .008]), .012)
        if not b.ball: cl.tent(carry, [(R_(u) + V(0, 0, .045), L_(v_) + V(0, 0, .045), g_) for u, v_, g_ in ((1., 1., .06), (.75, .8, .05), (.5, .5, .04), (1.3, 1.3, .05))], edge, th=.013, slope=3.2, lap=.8, k=fillet)
        hem = lambda x, y: C(x, y, (.42 * x - .045) * (1 - smooth(.0, .11, y)) + (.10 * x + .004) * smooth(.0, .11, y) - .010); a = np.linspace(np.pi / 2 + .42, 2.5 * np.pi - .42, 26)      # az: from her left shoulder over the back, under the right arm and up the front      # the hem all round, thick and uneven
        q, n = cl.lay([C(.165, .02, .012)] + [hem(.19 * math.sin(t), -.15 * math.cos(t)) for t in a] + [C(.165, -.02, .012)], .004, C(0, 0, -.06)); q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4; cl.roll(q, unit3(q - C(0, 0, -.06)), .013 + .003 * np.sin(2.3 * np.arange(len(q))), k=.007, twist=50.)
    cl.c.d = -_soft(-cl.c.d, feet + np.float32(.012), .045).astype('f4')      # the feet come out of the cloth bare, toes and all (in bronze a foot under a lap of cloth read as a flipper)
    if not b.ball:      # a thin cut round a hand comes out as a fringe of steps: smoothed there
        q = cl.c.d
        for ax in (0, 1, 2) * 3: q = (np.roll(q, 1, ax) + 2 * q + np.roll(q, -1, ax)) / 4
        m = np.maximum(smooth(.065, .035, feet), god * smooth(.17, .08, Z) * smooth(.03, .06, arms)); cl.c.d = (cl.c.d + (q - cl.c.d) * m).astype('f4')      # the hem over a foot too
        cl.c.d = np.where((arms if god else np.minimum(arms, armR + np.float32(.02))) < .045, q, cl.c.d).astype('f4')
    if not god:      # Modesty (BRIEF.md): no figure, not even a preview, leaves here with her torso uncovered
        u = np.linspace(0, 2 * np.pi, 36, endpoint=False); q = np.array([C(.02, .01, z_) + Rc @ (V(math.sin(a), -math.cos(a), 0) * r_) for z_ in (-.16, -.21, -.26, -.31) for a in u for r_ in np.linspace(.05, .24, 60)]).reshape(-1, 60, 3); ds = sk.at(q.reshape(-1, 3)).reshape(-1, 60); k = np.argmax(ds > 0, 1); i = np.arange(len(k)); p_ = q[i, k]; far = (ds > 0).any(1) & (np.minimum(*(np.linalg.norm(np.cross(p_ - J['el' + t], unit(J['wr' + t] - J['el' + t])), axis=1) for t in 'LR')) > .09) & (np.linalg.norm(np.cross(p_ - J['elL'], unit(shL - J['elL'])), axis=1) > .08) & (np.linalg.norm(p_ - J['elL'], axis=1) > .11) & (np.linalg.norm(p_ - J['elR'], axis=1) > .11)
        bad = far & (cl.c.at(p_) > -.003) & np.array([f.lo[0] < x_ < f.lo[0] + f.h * f.n[0] and f.lo[2] < z_ < f.lo[2] + f.h * f.n[2] for x_, _, z_ in p_]); assert b.ball or bad.mean() < .02, f'her torso is bare at {bad.sum()} of {far.sum()} points: {((p_[bad] - C(0, 0, 0)) @ Rc).round(2).tolist()[:6]}'
    cl.c.d = np.maximum(cl.c.d, np.minimum(edge[..., None] + .02, .014 + 1.3 * np.maximum(edge[..., None], 0) - Z)).astype('f4')      # beside the plate no cloth hangs below its top (it ended in square teeth)
    covered = np.maximum(np.maximum(np.minimum(*(cap([hip[t], kn[t], an[t]], [.15, .12, .09]) for t in 'LR')), -feet - np.float32(.0 if god else .02)), (.068 if god else .048) - np.minimum(*(cap([J['el' + t], J['wr' + t]], .001) for t in 'LR'))).astype('f4')      # negative on both legs: whatever is not foot or forearm there is garment, also where it lies thin on the leg
    del lower, arms, waist, carry, feet, over; cl.soft = None; b.f.merge(cl.c, .006); b.sk = sk; b.c = cl.c; b.g = f.like(); b.g.d = covered
    cut_head(name, b, P)
    # ---- the base: nothing goes into the plate (the cloth may hang over its edges, 1 cm into its sides) or into the shaft
    ax = np.abs(X); fp = np.maximum(np.float32(yf) - Y, np.minimum(ax - np.float32(px), ax - np.float32(.865 / sc) - Y)) + np.float32(.01)      # negative on the plate
    b.f.d = np.maximum(b.f.d, np.minimum(-Z - np.float32(.004 / sc), -fp)); b.f.d = np.maximum(b.f.d, Y - np.float32((YB - .004) / sc))
    t = 'R' if god else 'L'; b.fold = np.array([J['el' + t], J['wr' + t], P.head_of('middle3' + t), *(P.to('head', e) for e in P.eyec), *((H(0, 0, 0) + V(*q_) for q_ in ((0, -.02, -.11), (-.01, -.05, -.19), (-.04, -.07, -.30))) if god else ())]) * sc;      # what patina() must know: the arm that rests on the cloth, the eyes, his beard
    b.land = {}; b.head = (H(0, .035, -.085), .255) if god else (H(0, .05, .0), .215)      # the ball round the head, for the bake's close views
    b.view('face', b.head[0], .42, ((-25, 5), (20, 5), (-70, 5))); b.view('lap', (kn['R'] + kn['L'] + hip['L'] + hip['R']) / 4 + V(0, -.05, .05), 1.0, ((0, 20), (-60, 15), (60, 15)))

def figure(name, h, crop, like, fine):
    import body as body_
    B, J = pose(name); skin = B.skin(); sc = TOP / (skin[0][0][:, 2].max() + .028); P = Pose.of(B, sc, J)      # the hair adds about 3 cm
    if body_.bpy and crop is None: LOOK.mkdir(parents=True, exist_ok=True); B.freeze(FROZEN % name, skin)
    b = Seat(*(np.array(x) / sc for x in BOX[name]), h, sc, crop)
    skin = [(mend(name, v, P) if i == 0 else v + (MOVE / sc if name == 'river_god' else 0), q) for i, (v, q) in enumerate(skin)]
    for v, q in skin: b.f.solid(v, q, .012, .11)
    b.P = P; dress(name, b, P, like)
    return b

def river_god(h=.006, crop=None, bare=False, like=None, fine=None): return clay('river_god', h)      # bare is ignored: there is no undraped stage
def nymph(h=.0075, crop=None, bare=False, like=None, fine=None): return clay('nymph', h)

# ---------- bronze
BODY, SPECK, SHADE, HAIR = tex.C(.475, .515, .450), tex.C(.110, .125, .105), tex.C(.120, .130, .108), tex.C(.070, .098, .090)      # pale stone-beige, its small dark specks, its hollows, the hair (231, 111)
FOOT, TEAL, DEEP, RIDGE, FILM = tex.C(.026, .142, .124), tex.C(.034, .172, .148), tex.C(.009, .056, .050), tex.C(.170, .360, .325), tex.C(.095, .240, .215)      # the garment is the metal of the fountain's plate (its foot, its top: ZONES['base']), its valleys, thin pale lines on its ridges, the thin film of lime on what faces up
WET = dict(river_god=.245, nymph=.33)      # metres in front of the fountain figure's own axis (-y) where the cloth is half wet
def patina(name, ao, mid, line, e60, e130, up, n1, n2, st, n3, st2, z, x, y, fold):
    """Two calm surfaces of ONE bronze (231 in sun, 111 in shade): pale stone-beige with small dark specks, and smooth deep teal where the water of the bowl falls. w says how wet a place is: it grows
    away from the shaft and towards the plate, runs ahead in the valleys of the folds and lags on their ridges, and passes over within 10 to 25 cm inside the cloth, never at its hem.
    fold: the joints dress() left (elbow, wrist, knuckles of the arm that rests on the knee): that arm stays pale over the wet cloth. All masks as tex.patina gets them."""
    used = (e60 + e130 + up > 1e-4).astype('f4'); soft = lambda q, r: tex.blur(q * used, r) / np.maximum(tex.blur(used, r), .05); g = lambda q: np.clip((q - .5) / .14, -2.5, 2.5); ss, lerp = tex.ss, tex.lerp
    ao, valley, mid, line = soft(ao, 4), soft(mid, 7), soft(mid, 1), soft(line, 1); a, f, s1, m, s2, e, k = (g(q) for q in (n1, n2, st, n3, st2, e60, e130)); r = np.random.default_rng(7).standard_normal(z.shape).astype('f4'); g2 = np.clip(tex.blur(r, 3) * 7, -2.5, 2.5)
    q = np.stack([x, y, z], -1); arm = np.full(z.shape, 9., 'f4')
    for p0, p1, rad in ((fold[0], fold[1], .052), (fold[1], fold[2], .050)): d = p1 - p0; t = np.clip((q - p0) @ d / (d @ d), 0, 1); arm = np.minimum(arm, np.linalg.norm(q - p0 - t[..., None] * d, axis=-1) - rad)
    w = -y - WET[name] + .15 * (.25 - z) + .24 * ss(.20, .02, z) + .24 * (.82 - valley).clip(-.18, .4) + .032 * s1 + .022 * m + .008 * f; w = ss(-.10, .10, w) * ss(.0, .050, arm + .008 * f); w = np.clip(w + 1.6 * w * (1 - w) * (.30 * e + .30 * f + .25 * k), 0, 1)      # where it is half wet the pale crust breaks up in small islands
    cl, th = (a.reshape(z.shape) for a in material(name, np.stack([soft(c, 3) for c in (x, y, z)], -1).reshape(-1, 3))); cl = ss(.42, .58, cl + .03 * f); w = cl + (1 - cl) * w * (.30 + .70 * ss(.4, .6, th))      # the garment is dark metal from edge to edge, skin stays pale down to the toes: no cloth can be taken for skin (review 2, G1, N2, N5)
    head = ss(.84, .90, z); face = head * ss(.108, .075, np.linalg.norm(q - (fold[3] + fold[4]) / 2 + tex.C(0, 0, .040), axis=-1))
    beard = np.full(z.shape, 9., 'f4')
    for p0, p1 in zip(fold[5:-1], fold[6:]): d = p1 - p0; t = np.clip((q - p0) @ d / (d @ d), 0, 1); beard = np.minimum(beard, np.linalg.norm(q - p0 - t[..., None] * d, axis=-1))
    dark = np.maximum(head * (1 - .62 * face), .8 * ss(.080, .055, beard + .004 * f))      # hair and beard are the darkest of the pale bronze
    speck = ss(1.05, 1.7, .8 * g2 + .5 * k + .35 * f) * (.75 - .4 * face); hollow = 1 - (1 - .75 * ss(.92, .45, mid)) * (1 - .55 * ss(.75, .30, ao)) * (1 - .55 * ss(.97, .72, line))
    pale = BODY * (1 - .32 * ss(-.3, 1.5, .7 * m + .4 * a + .4 * s1 + .4 * f) - .22 * ss(.50, .15, up) + .08 * f + .07 * e + .05 * k)[..., None]; pale = lerp(pale, SHADE, hollow[..., None]); pale = lerp(pale, SPECK, (speck * (1 - hollow))[..., None]); pale = lerp(pale, HAIR * (1 + .15 * f)[..., None], (dark * (.84 + .1 * m).clip(0, 1))[..., None])
    teal = lerp(lerp(FOOT, TEAL, ss(.0, .5, up)[..., None]) * (1 + .08 * a + .09 * m + .10 * f + .08 * e + .05 * k)[..., None], FILM, (.12 * ss(-.6, 1.6, .7 * m + .5 * f + .5 * s1) * ss(.2, .7, up))[..., None]); teal = lerp(teal, DEEP, (1 - (1 - .75 * ss(.85, .40, mid)) * (1 - .5 * ss(.6, .2, ao)))[..., None]); ridge = ss(.97, 1., line) * ss(.90, .99, mid) * ss(.2, 1.8, s2 + .4 * f + .3 * k) * .20; teal = lerp(teal, RIDGE, ridge[..., None])
    for c in fold[3:]: pale = lerp(pale, SHADE, (.55 * ss(.022, .012, np.linalg.norm(q - c, axis=-1)))[..., None])      # the eyes lie in shade, no white balls
    tex.EXTRA['crust'] = 1 - w; tex.EXTRA['pits'] = np.clip((.7 * speck + .16 * e + .12 * k) * (1 - .6 * w), 0, 1.2)
    return lerp(pale, teal, w[..., None]).astype('f4'), np.clip(lerp(.84 + .04 * f, .44 + .04 * m + .04 * f + .03 * e - .22 * ridge, w), .2, 1).astype('f4'), (.12 * w).astype('f4')
OWN = tex.patina      # tex.py's, also while write() has patina() above in its place
def write(name, out=None):
    """Paint the masks of the last build (cache/masks/) at full size with tex.write, which also cuts the pits and crust edges into the normal map. out: another folder than tex/."""
    keep = tex.QC, tex.QN; tex.patina, tex.QC, tex.QN = patina, 78, 74      # 1.4 MB for a figure of half the pool figures' size
    try: tex.write(name, out)
    finally: tex.patina = OWN; tex.QC, tex.QN = keep

# ---------- test scene (Blender)
def test():
    """parts/statues/test_seated/part.blend: the four figures where the photos have them, on a plain stand-in of the cross-shaped base, for tools/render.py --parts statues/test_seated."""
    import bpy, geo
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('statues_test_seated'); bpy.context.scene.collection.children.link(coll)
    def box(hx, hy, z0, z1, deg, cx=0.):
        a = math.radians(deg); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); c = np.array([(x, y) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * (hx, hy) + (cx, 0); c = c @ R.T
        return dict(v=np.array([(x, y, z) for z in (z0, z1) for x, y in c], 'f4'), f=[(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], uv=np.zeros((5, 4, 2)))
    L = RAD - YF      # the arms reach this far from the axis
    base = [box(L / 2, PX, .12 + 1.02, ZP, d, L / 2) for d in (45, 135, 225, 315)] + [box(1.05, 1.05, .12 + 1.02, ZP, 0)]      # arms on the diagonals; the inner corners are cut by faces that look N, E, S, W
    stone = [box(L / 2 + .04, PX + .075, .12, .12 + 1.02, d, L / 2) for d in (45, 135, 225, 315)] + [box(1.12, 1.12, .12, .12 + 1.02, 0)]
    shaft = [box(RAD - YB, RAD - YB, ZP, ZP + 1.5, 45), box(RAD - .165, RAD - .165, ZP + 1.5, ZP + 1.6, 45)]
    geo.obj('test_base', geo.mesh('test_base', base), coll, geo.material('test_base', color=(.040, .165, .145), rough=.37, metal=.12), loc=(CX, CY, 0))      # the plate: the fountain body's green; the shaft behind is much darker
    geo.obj('test_shaft', geo.mesh('test_shaft', shaft), coll, geo.material('test_shaft', color=(.015, .056, .058), rough=.37, metal=.12), loc=(CX, CY, 0))
    geo.obj('test_stone', geo.mesh('test_stone', stone), coll, geo.material('test_stone', color=(.55, .5, .42), rough=.8), loc=(CX, CY, 0))
    for name, dirs in PLACE:
        if not (geo.CACHE / f'{name}.npz').exists(): continue
        p = geo.CACHE / f'{name}.npz'; d = dict(np.load(p)); one = np.sort(np.unique(np.sort(d['f'], 1), axis=0, return_index=True)[1])
        if len(one) < len(d['f']): print(name, 'dropped', len(d['f']) - len(one), 'double triangles'); d['f'], d['uv'] = d['f'][one], d['uv'][one]; t_ = p.with_name(f'.{name}.tmp.npz'); np.savez_compressed(t_, **d); t_.replace(p)      # the glTF export called his mesh not valid
        write(name); me = geo.mesh(name, [dict(v=d['v'], f=d['f'], uv=d['uv'])], sharp=180); me.materials.append(geo.material(name, *(geo.load_tex(name + x, not x) for x in ('', '_n', '_orm'))))
        for k, a in enumerate(dirs): t = math.radians(a); geo.obj(f'{name}.{k}', me, coll, loc=(CX + RAD * math.cos(t), CY + RAD * math.sin(t), ZP), rot=t + math.pi / 2)
    (HERE / 'test_seated').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'test_seated' / 'part.blend'), relative_remap=True)
    import gc, runpy      # and the test pictures in the same job (a place in the queue costs up to half an hour): tools/render.py with its shared light, once per picture
    LOOK.mkdir(parents=True, exist_ok=True)
    for out, args in SHOTS.items(): sys.argv = ['blender', '--', '--out', str(LOOK / f'{out}.png'), '--parts', 'statues/test_seated', '--samples', '64'] + args.split(); runpy.run_path(str(HERE.parents[1] / 'tools/render.py'), run_name='__main__'); gc.collect()

# test pictures that test() renders at the end of every build (tools/render.py's arguments): each figure from 3 m, front, both sides and back, and from 8 m, with the cameras of review 2
SHOTS = {k: f'--pos={p} --look={"-0.536,-49.864,1.9" if k[4] == "g" else "-0.536,-51.136,1.9"} --mm {mm} --res 960x720 --ev {ev}' for k, p, mm, ev in (
    ('s90-god3-front', '-2.658,-47.742,1.7', 60, 0), ('s91-god3-right', '0.731,-47.145,1.7', 60, 1), ('s92-god3-left', '-3.255,-51.131,1.7', 60, 0), ('s93-god3-back', '2.062,-48.364,2.6', 60, 1.2), ('s94-god8', '-7.090,-45.275,1.7', 110, 0),
    ('s95-nymph3-front', '-2.658,-53.258,1.7', 60, 0), ('s96-nymph3-right', '-3.255,-49.869,1.7', 60, 0), ('s97-nymph3-left', '0.731,-53.855,1.7', 60, 1), ('s98-nymph3-back', '2.062,-52.636,2.6', 60, 1.2), ('s99-nymph8', '-7.090,-55.725,1.7', 110, 0))}

# ---------- previews without Blender: the frozen skin, dressed, drawn by ray marching
def save_img(path, a):
    import OpenImageIO as oiio
    a = np.ascontiguousarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); o = oiio.ImageOutput.create(str(path)); assert o and o.open(str(path), oiio.ImageSpec(a.shape[1], a.shape[0], 3, 'uint8')), oiio.geterror(); o.write_image(a); o.close()

def pictures(name, want, out, px=520):
    """The clay in cache/clay_<name>.npz drawn by women.draw: want = az,el[,part] with part head, lap or feet."""
    import women as w
    z = np.load(HERE / f'cache/clay_{name}.npz'); v, q = z['v'].astype(float), z['q']; im = []; h = z['fold'][3:5].mean(0); mid = (z['J_knR'] + z['J_knL'] + z['J_anR'] + z['J_anL']) / 4
    for s in want:
        a = s.split(','); az, el = (math.radians(float(x)) for x in a[:2]); at, size = dict(head=(h - V(0, 0, .06), .50), lap=(mid + V(0, .08, .05), .95), feet=(V(mid[0], z['J_anL'][1] * .5 + z['J_anR'][1] * .5, .1), .6))[a[2]] if len(a) > 2 else ((v.min(0) + v.max(0)) / 2, 1.45)
        d = V(math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)); c = w.aimed(at + d * 6, at, 6 * px / size, px, px); r = -d; sun = unit(V(-.45 * math.cos(az) + .55 * math.sin(az), -.55 * math.cos(az) - .45 * math.sin(az), .7)); im.append(w.draw(v, q, c, (0, 0, px, px), 1, sun)[..., :3])
    save_img(out, (np.hstack(im) / 255.) ** 1.6)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'clay': clay(a[1])
    elif a[0] == 'pic': pictures(a[1], a[3:], a[2])      # pic <name> <out.jpg> az,el[,head|lap|feet] ...
    elif a[0] == 'paint': write(a[1], *a[2:3])
