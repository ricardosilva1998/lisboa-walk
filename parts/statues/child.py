# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The child of the south fountain: a chubby toddler in a loose tunic, four copies round the column under the small bowl (photos 111 centre, 105 centre).
All of it is a signed-distance field (sdf.py); there is no base body. THE TUNIC IS THE BODY'S SURFACE from the neck and shoulders to below the knees: nothing is modelled
under it, and only head, neck, forearms and hands, lower legs and feet exist besides. Never draw or save this figure without `cloth`.
Final metres: 1.2 m tall, base at z 0, faces -Y, +X is its left. The column's axis is at y = +AXIS; the copies are turned by 90 degrees round it.
  In Blender:  build.py -- child        (child(), SIZE, patina(), test())
  Clay, no Blender, no queue:  /usr/bin/python3 parts/statues/child.py look <name> [voxel mm] [views]   -> cache/child_look/<name>_*.jpg (no photo pixels)
  Outline over a photo:        /usr/bin/python3 parts/statues/child.py photo <scratch folder> [voxel mm] -> sheets with photo pixels, refused inside the project
  Self-check (size, neighbours, column, feet):  /usr/bin/python3 parts/statues/child.py check
  The four shots in one queue job:  ... blender -b --factory-startup -P parts/statues/child.py -- shots"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))      # Blender -P does not put the script's folder on the path: without this line `import cap` fails there
import cap      # memory guard: ends this process over 2 GB outside the queue (tools/guard.py)
import math
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
if str(HERE) not in sys.path: sys.path.insert(0, str(HERE))
try: import bpy
except ImportError:      # the numpy look runs outside Blender: figures.py imports body.py, which needs these two names only to load
    import types; sys.modules['bpy'] = types.ModuleType('bpy'); sys.modules['mathutils'] = types.ModuleType('mathutils'); sys.modules['mathutils'].Matrix = None
from sdf import ell, tube, frame, unit, smooth, spline, V
from figures import Sculpt

SIZE = {'child': (.0025, 7000, 1024), 'child_b': (.0025, 7000, 1024)}      # voxel in metres, triangles, texture px
AXIS, COL_R, PED, COLLAR = .22, .13, (.36, .41), (.225, 1.25)      # the column's axis (y) and radius; the pedestal is flat to .36 from the axis and rounded off at .41; the collar's radius and height above the feet
F = np.float32
rad = lambda a: math.radians(a) if np.ndim(a) == 0 else np.radians(a)      # a plain float for one angle: a numpy float64 would turn float32 grids into float64 (memory)

# ---------- the tunic: one closed cloth body in polar coordinates round a leaning middle line, folds as a height field on it
# z, middle x, middle y, half width, depth to the front, depth to the back. Close to the body: .32 m wide at the hem (111: .27 of the height), the belly pushes it forward under the
# sash (z .58), below that it falls back to the legs; the back lies against the column (its face is at y = +.09). The hips are shifted over the standing leg.
# Above the sash it is a loose sack from the neckline down, 2 to 3 cm off any body there could be: no chest and no belly shows through (round 4: it read as a bare chest with a strap).
PROF = np.array([(.16, -.004, -.036, .138, .100, .108), (.30, -.004, -.036, .140, .108, .110), (.45, -.010, -.034, .150, .136, .114), (.52, -.012, -.032, .156, .156, .114), (.58, -.012, -.030, .160, .166, .112),
                 (.66, -.010, -.024, .160, .160, .106), (.74, -.006, -.016, .154, .146, .104), (.80, -.002, -.008, .144, .126, .100), (.84, .000, -.002, .126, .104, .094),
                 (.87, .000, .004, .096, .080, .080), (.895, .000, .006, .064, .058, .060), (.92, .000, .008, .045, .045, .046)])
PROF = spline(PROF, 6); assert (np.diff(PROF[:, 0]) > 0).all()      # a smooth curve through the rows: straight pieces left a crease round the belly at every row
HEM, TOP = .235, .910
M = 1      # 1: the child as written here (weight on its right leg, knot on the left hip); -1: child_b, its mirror image
# Folds of the skirt: angle where it is born and angle at the hem (degrees: 0 front, 90 the child's left), height where it is born, depth in metres (negative: a hollow), half width in radians at the hem.
# Three narrow ones fall from the sash between the legs; two are pulled from the standing hip towards the free knee (111 centre); round the sides and back they hang straight.
# No two are born at one height (LESSONS: one falling cloth, not organ pipes).
FOLDS = [(-9, -5, .60, .022, .075), (2, 4, .57, -.028, .075), (13, 11, .61, .020, .065), (-62, -32, .64, .024, .10), (-57, -16, .62, -.018, .085),
         (62, 60, .52, -.020, .10), (76, 80, .66, .024, .13), (104, 108, .56, -.022, .12), (135, 140, .62, .030, .16), (178, 175, .50, -.020, .12), (-140, -146, .60, .030, .16), (-112, -108, .52, -.022, .12),
         (-88, -84, .66, .022, .12)]
# What stands under the cloth and shows through it: angle, height, how far it pushes the cloth out, half width (radians), half height. The free knee, the standing thigh and shin, the hollow between the legs.
UNDER = [(42, .30, .022, .28, .09), (-42, .40, .016, .30, .15), (-40, .26, .010, .26, .06), (0, .31, -.030, .15, .17)]
# Folds above the sash: soft, falling straight from neckline and shoulders into the sash, where the cloth is bloused; five crests in front, four behind, one under each arm, hollows between.
# Angle (degrees), depth (m), half width (radians), height where it is born. No slanting line.
UPPER = [(-44, .014, .10, .86), (-20, .017, .09, .87), (4, .013, .08, .88), (27, .018, .10, .87), (50, .013, .10, .85), (-32, -.010, .06, .86), (-8, -.011, .06, .87), (15, -.010, .06, .87), (39, -.009, .06, .86),
         (132, .014, .11, .85), (162, .012, .10, .86), (-164, .013, .10, .86), (-134, .014, .11, .85), (147, -.009, .07, .85), (180, -.010, .07, .86), (-149, -.009, .07, .85), (88, .010, .12, .83), (-90, .010, .12, .83)]
PLAIN = False      # True: without the small creases and the grooves of the locks: the mesh the game mesh is decimated from, so that its triangles go to heads and hands; the maps are baked from the full one

def prof(z): cx, *r = [np.interp(z, PROF[:, 0], PROF[:, i]).astype(F) for i in range(1, 6)]; return [cx * M, *r]
def wrap(a): return (a + np.pi) % (2 * np.pi) - np.pi
def hem(th): tm = th * M; return HEM + .018 * np.sin(2 * tm + 1.) + .006 * np.sin(4 * tm + .5) + .018 * np.exp(-(wrap(tm - rad(42)) / .40) ** 2)      # one continuous hem with soft waves; the free knee lifts it a little

def sash(th): return .655 - .035 * np.cos(th) - .032 * np.sin(th * M + .5)      # height of the sash: lower in front, under the belly, and slanting down from the standing hip to the other
def radius(th, z, folds=True):
    """How far the cloth is from its middle line at angle th and height z."""
    _, _, a, bf, bb = prof(z); s, c = np.sin(th), np.cos(th); R = 1 / np.sqrt((s / a) ** 2 + (c / np.where(c > 0, bf, bb)) ** 2)
    zs = sash(th); R = R + F(.014) * np.exp(-((z - zs - .05) / .032) ** 2) - F(.010) * np.exp(-((z - zs) / .018) ** 2)      # bloused over the sash, drawn in under it
    if not folds: return R
    tm = th * M
    for t0, t1, zt, amp, w in FOLDS:
        u = np.clip((zt - z) / (zt - HEM), 0, 1.2); R = R + F(amp) * smooth(0, .11 / (zt - HEM), u) * (.8 + .2 * u) * np.exp(-(wrap(tm - rad(t0 + (t1 - t0) * u ** 1.4)) / (w * (.7 + .3 * np.minimum(u, 1)))) ** 2)
    for i, (t0, amp, w, zt) in enumerate(UPPER):
        u = np.clip((zt - z) / (zt - zs), 0, 1.2); R = R + F(amp) * smooth(0, .3, u) * smooth(1.18, .98, u) * (.7 + .5 * u) * np.exp(-(wrap(tm - rad(t0) - .07 * np.sin(9 * z + i)) / w) ** 2)
    if not PLAIN: R = R + F(.0048) * np.sin(19 * tm + 4 * np.sin(3 * tm) + 2 * np.sin(7 * tm + 1)) * (.3 + .7 * np.sin(2.5 * tm + .7) ** 2) * np.exp(-((z - zs) / (.055 + .03 * np.sin(4 * tm))) ** 2) + F(.0050) * np.sin(8 * tm + 34 * z + 2 * np.sin(3 * tm)) * np.sin(2.2 * tm + 9 * z) ** 2 * smooth(zs, zs - .04, z) + F(.0042) * np.sin(-7 * tm + 30 * z + 1 + 2 * np.sin(4 * tm + 1)) * np.sin(1.7 * tm - 11 * z + 2) ** 2 * smooth(zs, zs - .04, z)      # gathered under and over the sash; below it two families of small folds that cross each other, each only in patches
    for t0, z0, amp, w, hz in UNDER: R = R + F(amp) * np.exp(-(wrap(tm - rad(t0)) / w) ** 2 - ((z - z0) / hz) ** 2)
    return R.astype(F)

def cloth(inset=0., top=TOP):
    """The tunic as a distance function; inset > 0 is the hollow under the hem (the cloth is that thick)."""
    def fn(X, Y, Z):
        cx, cy, *_ = prof(Z); x, y = X - cx, Y - cy; rho = np.sqrt(x * x + y * y) + F(1e-6); th = np.arctan2(x, -y); d = (rho - radius(th, Z) + F(inset)) * F(.4)      # .4: the folds make the surface steep, so the plain difference of radii overstates the distance
        if inset: return np.maximum(d, Z - (top - F(.30) * rho))      # a dome: dark space round the legs
        a, b_ = d, (hem(th).astype(F) - Z) * F(.4); h_ = np.maximum(F(.004) - np.abs(a - b_), 0) / F(.004); return np.maximum(np.maximum(a, b_) + h_ * h_ * F(.001), Z - F(top))      # the hem's edge rounded over about a centimetre: a thick soft edge, not paper
    return (-.24, -.22, .14), (.24, .17, .98), fn
def on(th, z, off=0., folds=False):
    """A point on the cloth (off metres outside it)."""
    cx, cy, *_ = prof(z); r = radius(np.asarray(th, float), np.asarray(z, float), folds) + off; return np.stack([cx + r * np.sin(th), cy - r * np.cos(th), np.asarray(z, float) + 0 * r], -1)

def ik(a, c, l1, l2, pole):
    """Elbow of a two-bone arm from shoulder a to wrist c, bent towards pole."""
    d = c - a; n = min(np.linalg.norm(d), (l1 + l2) * .995); u = unit(d); x = (l1 * l1 - l2 * l2 + n * n) / (2 * n); p = unit(pole - u * (pole @ u)); return a + u * x + p * math.sqrt(max(l1 * l1 - x * x, 0))

# The two children that alternate round the column, from the same code. m: -1 mirrors body, legs, folds and sash (other standing leg, knot on the other hip). Head: which way it looks
# (front, up, in the figure's axes), where its middle is; hair: 'curls' (231 left: loose curls) or 'cap' (111 right: blown forward to a point over the brow).
JOINT = (.336, AXIS - .336)      # where the hands of two neighbours meet: on the border of the quarters (x = AXIS - y), .56 of the height apart for one child (111)
KIND = dict(child=dict(m=1, seed=31, front=(.30, -.93, -.22), up=(-.05, -.20, 1), c=(.006, -.054, 1.064), hair='curls', ends=((-.10, .52, .028), (.14, .47, .024))),      # turned to its left neighbour, lowered a little
            child_b=dict(m=-1, seed=47, front=(-.34, -.94, .02), up=(.05, .02, 1), c=(-.004, -.046, 1.069), hair='cap', ends=((.12, .54, .024), (-.12, .48, .028))))      # turned the other way, lifted

def child(h=.003, crop=None, bare=False, like=None, kind='child', plain=False):
    """bare and like are accepted for preview.py and ignored: there is no bare child."""
    global M, PLAIN
    K = KIND[kind]; M = K['m']; PLAIN = plain; b = Sculpt((-.39, -.26, -.012), (.39, .20, 1.235), h, 1., crop); rng = np.random.default_rng(K['seed']); b.land = {}
    # ---- tunic first: the body's surface. Then the hollow under its hem, so the legs stand in dark space
    b.f.add(cloth(), .004); b.f.add(cloth(.022, .33), .010, sub=True)
    # sash: a soft roll low round the belly, lower in front, knotted on one hip with two ends hanging (the side folds of 111)
    th = np.linspace(-np.pi, np.pi + .5, 30); zs = sash(th); ring = on(th, zs, .002); nr = unit3(ring - np.stack([prof(zs)[0], prof(zs)[1], zs], -1))
    b.t(ring, .027, .017, nrm=nr, k=.008, n=5, disp=lambda X, Y, Z, U: .0034 * np.sin(U[1] * 2 + U[0] * 34 + 1.5 * np.sin(U[0] * 9)) + .0015 * np.sin(U[0] * 60 + 2 * np.sin(U[1])))      # rolled: creases wind round it, unevenly
    kn = on(M * rad(72), .668, .010); b.e(kn, (.022, .020, .024), None, .01)
    for dth, z1, w in K['ends']:      # the two ends, one longer
        zz = np.linspace(.665, z1, 6); pts = on(M * (rad(72) + dth * np.linspace(0, 1, 6) + .05 * np.sin(zz * 30)), zz, .006, True); nn = unit3(pts - np.stack([prof(zz)[0], prof(zz)[1], zz], -1))
        b.t(pts, [w * .6, w * .8, w, w, w * 1.1, w * .9], .010, nrm=nn, k=.006, n=5, disp=lambda X, Y, Z, U: .0025 * np.sin(U[1] * 2 + U[0] * 20))
    # ---- arms, hands, legs and feet are written for the first child; for the other every point goes through the mirror
    mx = V(M, 1, 1); be, bt = b.e, b.t
    b.e = lambda c, r, R=None, k=.015, **kw: be(np.asarray(c) * mx, r, None if R is None else R * mx[:, None], k, **kw)
    b.t = lambda p, w, t=None, nrm=None, k=.015, n=6, **kw: bt(np.asarray(p) * mx, w, t, None if nrm is None else np.asarray(nrm) * mx, k, n, **kw)
    e, t = b.e, b.t
    # sleeves to the elbow, arms a little out and down: the hands nearly meet the next child's beside the hips (111, 105)
    for sd, sh, zt in ((1, V(.078, -.026, .845), .530), (-1, V(-.078, -.026, .835), .518)):      # zt: height of the finger tips; child_b is the mirror image, so at each joint the two hands are at one height
        tip = V(sd * (JOINT[0] - .004), JOINT[1] - .004, zt); hd = unit(V(sd * .74, -.22, -.63)); wr = tip - hd * .118; b.land['tip' + 'RL'[sd > 0]] = tip * mx
        el = ik(sh, wr, .170, .148, V(sd * 1, .2, .3)); ua = unit(el - sh); cuff = sh + (el - sh) * .88      # elbows out to the side and up (111): the group is widest there, and there is air between arm and body
        t([sh - ua * .01, sh + (el - sh) * .45, cuff], [.046, .054, .058], [.045, .052, .056], nrm=V(0, 1, 0), k=.018, n=6, disp=lambda X, Y, Z, U: .004 * np.sin(U[1] * 3 + U[0] * 26) * smooth(.03, .12, U[0]))
        t([cuff - ua * .014, cuff + ua * .004], .0645, .0625, nrm=V(0, 1, 0), k=.003)      # the sleeve's hem: a rolled edge that stands out
        e(cuff + ua * .034, (.052, .052, .036), frame(np.cross(ua, V(0, 0, 1)), ua), .003, sub=True)      # ... and the dark opening the arm comes out of
        fa = unit(wr - el); t([sh + (el - sh) * .6, el, el + fa * .08, wr - fa * .012, wr], [.036, .039, .039, .032, .028], k=.006, n=6)      # chubby forearm with a crease at the wrist; it leaves the sleeve with a centimetre of dark air round it
        hand(b, wr, hd, unit(V(-sd * .45, .55, -.70)), sd, 1.04)
    # legs from inside the hollow: weight on one leg, the other knee a little bent and forward
    for sd, hip, knee, ank, yaw in ((-1, V(-.070, .010, .42), V(-.070, .006, .295), V(-.070, .040, .058), -6), (1, V(.072, -.010, .42), V(.078, -.030, .292), V(.078, .034, .058), 14)):
        t([hip, knee, (knee + ank) / 2 + V(0, .012, .01), ank + V(0, 0, .03), ank], [.056, .054, .052, .040, .037], k=.012, n=6)
        foot(b, ank, yaw, sd)
    b.e, b.t = be, bt; head(b, rng, K)
    Zg = b.f.ax[2][None, None, :]; b.f.d = np.maximum(b.f.d, -Zg)      # flat under the feet
    b.fold = V(0, 0, 0); b.parts = lambda low=False: [child(h, None, kind=kind, plain=True).mesh() if low else b.mesh()]; return b      # (sculpt.run asks for parts(low=True) once: the plain figure, sculpted then)
def child_b(h=.003, crop=None, bare=False, like=None): return child(h, crop, bare, like, 'child_b')

unit3 = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)

def hand(b, wr, d, n, sd, S=1.):
    """Chubby relaxed hand from the wrist wr along d; n is the way the palm faces; sd 1 left, -1 right; S its size (1: 11 cm). The thumb stands apart, the forefinger a little
    apart from the other three, which lie together and curl more: three groups that read from below."""
    n = unit(n - d * (n @ d)); d, n, s = d * S, n * S, np.cross(d, n) * sd * S      # s: towards the thumb
    b.e(wr + d * .036, np.array((.031, .017, .040)) * S, np.stack([s, n, d], 1) / S, .010)
    for i in range(4):
        o = (.0245, .0075, -.0060, -.0190)[i]; c = (.45, .85, 1., 1.15)[i]; sp = (.010, .0, -.002, -.004)[i]; p0 = wr + d * .066 + s * o
        b.t([p0, p0 + d * .026 + n * .006 * c + s * sp * .5, p0 + d * .044 + n * .018 * c + s * sp, p0 + d * .050 + n * .028 * c + s * sp], np.array([.0088, .0084, .0076, .0066]) * S, k=.0035, n=4)
    p0 = wr + d * .022 + s * .027; b.t([p0, p0 + d * .022 + s * .020 + n * .004, p0 + d * .040 + s * .030 + n * .010], np.array([.0108, .0098, .0082]) * S, k=.005, n=4)

def foot(b, ank, yaw, sd):
    """Bare chubby foot under the ankle ank, toes turned yaw degrees to the child's left; sd 1 left, -1 right (the big toe is on the inside)."""
    f = V(math.sin(rad(yaw)), -math.cos(rad(yaw)), 0); s = np.cross(V(0, 0, 1), f) * -sd; g = V(ank[0], ank[1], 0) + f * -.012; R = np.stack([s, f, V(0, 0, 1)], 1)      # s: towards the little toe
    b.e(g + f * -.012 + V(0, 0, .030), (.033, .038, .032), R, .012); b.t([g + f * .0 + V(0, 0, .048), g + f * .060 + V(0, 0, .034), g + f * .105 + V(0, 0, .022)], [.035, .037, .040], [.030, .026, .018], nrm=V(0, 0, 1), k=.012)
    b.e(g + f * .112 + V(0, 0, .019), (.043, .034, .019), R, .010)
    for i, (o, a, r) in enumerate(((-.027, .156, .0135), (-.009, .153, .0105), (.006, .147, .0098), (.019, .138, .0092), (.030, .127, .0086))):
        b.e(g + f * a + s * o + V(0, 0, r * .92), (r, r * 1.35, r * .9), R, .004)

HEAD = 1.13      # the head is modelled .25 m tall with its hair and enlarged to .285
def head(b, rng, K):
    """Head with hair .29 m tall and .25 wide (111, 231: .24 and .21 of the height): full but not wide cheeks, a chin, small nose, open eyes with a drilled pupil under a clear upper
    lid; brow, nose and mouth are big enough to stay in a mesh of 7,000 triangles. K: which way it looks and which hair it wears."""
    Rh = frame(V(*K['front']), V(*K['up'])); c = V(*K['c']); S = HEAD; H = lambda x, y, z: c + Rh @ V(x, y, z) * S
    e = lambda c_, r, R=None, k=.015, **kw: b.e(c_, np.asarray(r) * S, R, k * S, **kw); t = lambda p, w, t_=None, **kw: b.t(p, np.asarray(w) * S, None if t_ is None else np.asarray(t_) * S, **{**kw, 'k': kw.get('k', .015) * S})
    b.t([V(0, .012, .85), H(0, .034, -.070)], .050, k=.02)      # short neck, right between the shoulders
    b.t([V(.068 * math.sin(a), .006 - .064 * math.cos(a), .892 - .010 * math.cos(a)) for a in np.linspace(0, 6.6, 14)], .0135, k=.005, n=4)      # the neckline: a thick roll of cloth close round the neck
    e(H(0, .012, 0), (.080, .096, .092), Rh, .01); e(H(0, -.020, -.060), (.060, .066, .058), Rh, .02); e(H(0, -.062, -.104), (.024, .019, .017), Rh, .026)      # skull, jaw, a broad chin of its own
    e(H(0, -.056, -.071), (.031, .021, .025), Rh, .02); e(H(0, -.036, -.110), (.036, .036, .016), Rh, .025)      # the mound the mouth sits on; soft under the chin
    for sg in (1, -1):
        e(H(sg * .037, -.050, -.060), (.030, .030, .033), Rh, .030)      # cheek; no brow ridge: on a child the forehead runs smooth into the eyes
        e(H(sg * .033, -.0830, -.012), (.024, .0085, .015), Rh, .016, sub=True); e(H(sg * .033, -.0680, -.0125), .0150, None, .004)      # shallow socket, smooth eyeball (no pupil: with one the eyes read as masks)
        t([H(sg * x, y, z) for x, y, z in ((.014, -.0750, -.013), (.024, -.0825, -.0025), (.042, -.0815, -.0025), (.054, -.0710, -.012))], .0024, k=.006, n=5)      # upper lid: it stands out over the eyeball and throws a line of shadow
        t([H(sg * x, y, z) for x, y, z in ((.016, -.0740, -.016), (.033, -.0800, -.0255), (.052, -.0710, -.0155))], .0014, k=.006, n=4)      # lower lid
        e(H(sg * .079, .012, -.030), (.010, .018, .026), Rh, .008)      # ear, mostly under the hair
        e(H(sg * .0100, -.0845, -.0465), (.0075, .0080, .0062), Rh, .006)      # nose wing

    t([H(0, -.0795, -.014), H(0, -.0850, -.033)], [.0080, .0095], k=.014); e(H(0, -.0880, -.0420), (.0100, .0110, .0092), Rh, .010)      # bridge, nose
    e(H(0, -.0800, -.0690), (.021, .0085, .0060), Rh, .007); e(H(0, -.0780, -.0800), (.017, .0085, .0060), Rh, .007)      # lips: wide and flat, not a pout
    t([H(x, y, z) for x, y, z in ((-.021, -.0765, -.0738), (-.010, -.0850, -.0752), (0, -.0872, -.0758), (.010, -.0850, -.0752), (.021, -.0765, -.0738))], .0022, k=.004, n=4, sub=True)      # a small closed mouth: one soft line, no dark points at its corners
    hair(b, rng, H, Rh, e, t, K['hair'])

def hair(b, rng, H, Rh, e, t, style):
    """A thin cap of hair and on it rounded locks, 3 to 4 cm wide, that lie on the skull, with creases between. 'curls': short locks that flow away from the crown, each turning
    its own way (231). 'cap': longer locks combed forward from the back of the head (111 right). No lock runs out over brow and eyes, none stands off as a loose plate or a peak
    (round 4). Close to the skull at the sides: the whole head is .24 m wide. No rings (chain links from afar), no comb lines, no roll."""
    hc = V(0, .014, .004); hr = V(.091, .101, .098); main = b.f; b.f = main.like(); e(H(*hc), hr, Rh, .01)
    nh = unit(V(0, .80, .60)); ph = V(0, -.058, .068)      # the hairline: a sloping plane across the forehead, down behind the temples
    b.f.add((H(*hc) - .2, H(*hc) + .2, lambda X, Y, Z: sum((q - F(p)) * F(n) for q, p, n in zip((X, Y, Z), H(*ph), Rh @ nh))), .014, sub=True); cap = b.f; b.f = main; b.f.merge(cap, .008)
    cap_ = style == 'cap'; crown = unit(V(.1, .95, .3)) if cap_ else unit(V(.15, .5, .85)); roots = []
    def lock(u, a, curl, L, big, wind=V(0, 0, 0)):
        gr = rng.uniform(0, 3); pts = []; nrs = []
        for s in np.linspace(0, 1, 6):
            fl = unit(u - crown * 1.001 + wind); e1 = unit(fl - u * (fl @ u)); e2 = np.cross(u, e1); nr = unit(u / hr); side = 1 - .55 * abs(u[0]) ** 2      # thinner over the ears
            pts.append(H(*(hc + u * hr + nr * .003 * side))); nrs.append(Rh @ nr); u = unit(u + (math.cos(a + curl * s) * e1 + math.sin(a + curl * s) * e2) * L / 5 / .1)
        t(pts, np.array([.013, .018, .019, .0175, .0145, .0100]) * big, np.array([.011, .0145, .015, .0135, .0110, .0075]) * big, nrm=nrs, k=.009 if PLAIN else .006, n=4, disp=None if PLAIN else lambda X, Y, Z, U, gr=gr: .0018 * np.sin(U[1] * 2 + gr))
    for _ in range(9000):
        u = unit(rng.normal(size=3)); q = hc + u * hr; far = (q - ph) @ nh      # far: how far the root is from the hairline
        L = rng.choice((.058, .072, .088) if cap_ else (.040, .050, .062)) * rng.uniform(.9, 1.1); L = min(L, .020 + (.9 if cap_ else .7) * far)      # none runs out over brow and eyes
        if far < .006 or q[2] < -.07 - .03 * (q[1] > 0) or any(np.linalg.norm(q - r) < .024 + .13 * L for r in roots): continue
        roots.append(q); big = (max(L, .035) / .055) ** .35 * rng.uniform(.9, 1.1)
        if cap_: lock(u, rng.uniform(-.2, .2), rng.choice((-1, 1)) * rng.uniform(.2, .7), L, big, wind=V(-.5 * u[0], -2.6, -.5))      # combed forward, drawn together towards the middle
        else: lock(u, rng.uniform(-1., 1.), rng.choice((-1, 1)) * rng.uniform(.9, 2.0), L, big)      # short curls; no lock turns far enough to close a ring
    print('locks', len(roots))

# ---------- bronze and test scene (Blender: build.py -- child)
GREEN = np.array([(.040, .165, .145), (.030, .125, .110)], 'f4')      # the fountain body's own green metal and its tone in hollows (linear; one value for all figures, coordinator 23 December): no other teal
def patina(name, ao, mid, line, e60, e130, up, n1, n2, st, n3, st2, z, x, y, fold):
    """Colour, roughness, metallic from the baked masks (arguments as tex.patina). One smooth thickness of crust decides the colour (coordinator, 23 December: pale and green as two
    colours with hard edges read as white paint flaking off enamel): thick = the mermaid's pale warm grey (times .78: the sunlit chest of this round figure rendered 206 instead of
    190 with her value), thin = grey-green tones in between, none = the fountain's own green metal (GREEN). The crust is thin in folds, under the arms and other overhangs, on the legs, in patches
    and along soft runs; it is gone on the feet and in the deepest folds: 5 to 10 percent of the surface, in-between tones about 20 (printed). The changes are 2 to 6 cm wide with
    grain inside; only a few thin runs on the legs have hard edges. On top: near black in deep folds and as a thin line under locks, lids and cloth edges, pits, thin dark runs."""
    import tex
    ss, lerp, C = tex.ss, tex.lerp, tex.C; L = tex.LOOK['mermaid']; g = lambda q: np.clip((q - .5) / .14, -2.5, 2.5); a, f, s1, m, s2, e, k = g(n1), g(n2), g(st), g(n3), g(st2), g(e60), g(e130)
    used = (z > .002).astype('f4'); soft = lambda q, r: tex.blur(q * used, r) / np.maximum(tex.blur(used, r), .05); ao, mid, line = soft(ao, 2), soft(mid, 1), soft(line, 1)      # radii for 1024 px
    on_ = (used > 0) & (ao > .22); P = lambda q, *p: np.percentile(q[on_], p)      # thresholds at percentiles of this figure's own masks, not counting the hollow under the hem: a round, chubby figure has little occlusion, and fixed numbers painted it porcelain white
    steep = ss(.92, .55, up); face = ss(.90, .97, z); hol = ss(*P(ao, 50, 10), ao)      # hol: how deep in a hollow
    runs = steep * (1 - .6 * face) * np.maximum(ss(.75, 1.25, s2 + .2 * a), ss(.9, 1.4, s1 + .2 * m))      # soft runs
    thin = np.clip(.52 * ss(*P(ao, 80, 10), ao) + .26 * ss(*P(mid, 66, 10), mid) + .20 * ss(.36, .05, up) + .22 * ss(.40, .12, z) + .95 * ss(.085, .040, z)      # folds and under things; undersides; the legs; the feet
                   + .14 * ss(-.2, .9, a) + .24 * ss(-.2, .8, m) + .26 * runs * (1 + ss(.5, .2, z)), 0, 1.3) * (1 - .5 * face)      # the crust drifts in areas of 10 to 20 cm; runs, stronger on the legs; the face stays clear
    t = 1 - thin + .05 * f + .03 * e + .02 * k      # thickness of the crust, with grain
    mid_, none = ss(.62, .34, t), ss(.02, -.16, t) * (1 - face)      # where it is thin; where it is gone
    hard = steep * ss(1.25, 1.42, s1 + .3 * m) * ss(.46, .16, z) * ss(.03, .08, z)      # a few thin runs of bare metal on the legs, the only hard edges
    none = np.maximum(none, hard); print(name, 'paint: green metal', round(float(none[on_].mean()), 3), 'of the surface, in-between tones', round(float((mid_ * (1 - none))[on_].mean()), 3), flush=True)
    col = L['crust'] * .78 * (1 + .06 * a + .07 * m + .07 * f + .05 * e + .03 * k)[..., None] * lerp(C(1.03, 1, .96), C(1., 1, .99), ss(-.8, .8, .7 * a - .6 * m)[..., None])      # neutral to slightly warm, no blue
    col = lerp(col, lerp(L['fold'], GREEN[0], .25) * (1 + .06 * f + .05 * a)[..., None], (.9 * mid_)[..., None])
    col = lerp(col, lerp(GREEN[0], GREEN[1], hol[..., None]) * (1 + .10 * f + .06 * a)[..., None], (.95 * none)[..., None])
    fine = steep * (1 - .6 * face) * ss(1.1, 1.45, s2 + .3 * a)      # thin dark runs
    deep = (1 - (1 - ss(*P(ao, 30, 7), ao)) * (1 - .95 * ss(*P(mid, 26, 5), mid)) * (1 - (.9 - .30 * face) * ss(*P(line, 22, 4), line)) * (1 - .5 * ss(.22, .0, up)) * (1 - .7 * ss(1.35, 1.8, e + .6 * k) * hol) * (1 - .6 * fine)) * (1 - .65 * face)
    col = lerp(col, L['metal'] * (1 + .08 * f)[..., None], (.85 * deep * (1 - .7 * none))[..., None])      # (on the face much less: with full occlusion paint the eyes were masks; pits only in hollows: all over they read as stone)
    rough = lerp(lerp(.9, .72, mid_) - .12 * deep, np.clip(.37 + .05 * f + .05 * m + .25 * hol, .2, .7), none)
    return col, rough, none * .12 * (1 - hol)      # crust: matt, no metal. Green as on the fountain's body: roughness .37 give or take .1, up to .25 rougher and no metal in hollows

def test():
    """test_child/part.blend: child and child_b, two of each in turn, round a plain column with pedestal, collar and a plate for the bowl above, where the fountain has them (tools/render.py --parts statues/test_child)."""
    import bpy, geo
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('statues_test_child'); bpy.context.scene.collection.children.link(coll); cx, cy, z0, _ = PLACE
    for name, dirs in (('child', (45, 225)), ('child_b', (135, 315))):      # the two alternate; while child_b is not built the first child stands everywhere
        src = name if (geo.CACHE / f'{name}.npz').exists() else 'child'; d = np.load(geo.CACHE / f'{src}.npz'); me = geo.mesh(name, [dict(v=d['v'], f=d['f'], uv=d['uv'])], sharp=180); me.materials.append(geo.material(name, *(geo.load_tex(src + x, not x) for x in ('', '_n', '_orm'))))
        for a in dirs: t = math.radians(a); geo.obj(f'{name}.{a}', me, coll, loc=(cx + AXIS * math.cos(t), cy + AXIS * math.sin(t), z0), rot=t + math.pi / 2)
    rows = [(.30, .12), (.30, z0 - .30), (PED[1], z0 - .13), (PED[1], z0 - .05), (PED[0], z0), (COL_R, z0), (COL_R, z0 + COLLAR[1]), (COLLAR[0], z0 + COLLAR[1]), (COLLAR[0], z0 + COLLAR[1] + .09), (.48, z0 + 1.60), (1.03, z0 + 1.83), (1.03, z0 + 1.87), (.01, z0 + 1.87)]
    geo.obj('test_column', geo.mesh('test_column', [geo.lathe(rows, 48)], sharp=30), coll, geo.material('test_column', color=(.030, .135, .100), rough=.45, metal=.2), loc=(cx, cy, 0))
    (HERE / 'test_child').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'test_child' / 'part.blend'), relative_remap=True)

# ---------- clay pictures with numpy alone (sphere tracing of the field): the group of four round the column, seen as the photos see it
CLAY = np.array((.62, .62, .60))
def group(f, g=None):
    """Distance to the four children with column, pedestal and collar, in the axes of the child that looks south-east (g: the field of child_b, which stands there and
    opposite; f, the first child, stands in the other two quarters). Without g: the one child f alone."""
    def d(p):
        if g is None: return f.at(p)
        x, y, z = p[:, 0], p[:, 1] - AXIS, p[:, 2]; r = np.hypot(x, y); k = np.round((np.arctan2(y, x) + np.pi / 2) / (np.pi / 2))
        q0, q1 = np.maximum(r - PED[0], 0), np.maximum(z + .05, 0); out = np.minimum(np.maximum(r - COL_R, -z), np.maximum(np.hypot(q0, q1) - .05 + np.minimum(np.maximum(r - PED[0], z + .05), 0), -.13 - z))
        out = np.minimum(out, np.maximum(np.maximum(r - COLLAR[0], COLLAR[1] - z), z - COLLAR[1] - .09))
        for dk in (0, 1, -1):      # the child whose quarter this is, and both neighbours
            a = -(k + dk) * np.pi / 2; c, s = np.cos(a), np.sin(a); q = np.stack([x * c - y * s, x * s + y * c + AXIS, z], 1); odd = (k + dk) % 2 == 1; v = np.empty(len(q)); v[odd] = f.at(q[odd]); v[~odd] = g.at(q[~odd]); out = np.minimum(out, v)
        return out
    return d

def trace(d, O, D, t0, t1, n=160):
    t = t0.copy(); live = np.arange(len(O)); hit = np.zeros(len(O), bool)
    for _ in range(n):
        v = d(O[live] + D[live] * t[live, None]); done = v < .0012; hit[live[done]] = True; t[live[~done]] += np.clip(v[~done] * .8, .0015, .05); live = live[~done]; live = live[t[live] < t1[live]]
        if not len(live): break
    return t, hit

def render(d, O, D, shape, sun=V(-.45, -.55, .70), mid=V(0, AXIS, .62), R=1.0):
    """Clay picture (h, w, 3) and its mask for rays O + t D."""
    tc = ((mid - O) * D).sum(1); t, hit = trace(d, O, D, np.maximum(tc - R, 0), tc + R); P = (O + D * t[:, None])[hit]
    g = np.stack([d(P + .003 * v) - d(P - .003 * v) for v in np.eye(3)], 1); nrm = unit3(g); L = unit(sun)
    _, sh = trace(d, P + nrm * .006, np.tile(L, (len(P), 1)), np.zeros(len(P)), np.full(len(P), 1.2), 60)      # the sun's shadow
    ao = np.clip(d(P + nrm * .012) / .012, 0, 1) * .45 + np.clip(d(P + nrm * .05) / .05, 0, 1) * .55
    lit = .30 * (.6 + .4 * nrm[:, 2]) * (.35 + .65 * ao) + .75 * np.clip(nrm @ L, 0, 1) * ~sh
    img = np.full((len(O), 3), .16); img[hit] = CLAY * lit[:, None] ** (1 / 2.2) * 1.02; return img.reshape(*shape, 3), hit.reshape(shape)

def persp(eye, look, f, W, H, box=None, zoom=1, fit=(1, 0, 0)):
    """Rays of a camera at eye looking at look (level horizon), focal length f px for a picture W x H; box = x0, y0, x1, y1 renders that part, zoom times larger."""
    fw = unit(np.asarray(look, float) - eye); rt = unit(np.cross(fw, V(0, 0, 1))); up = np.cross(rt, fw); x0, y0, x1, y1 = box or (0, 0, W, H)
    j, i = np.meshgrid(np.arange(x0 * zoom, x1 * zoom) / zoom + .5 / zoom, np.arange(y0 * zoom, y1 * zoom) / zoom + .5 / zoom); sh = j.shape; j, i = (j - fit[1]) / fit[0], (i - fit[2]) / fit[0]; D = unit3(fw * f + rt * (j[..., None] - W / 2) - up * (i[..., None] - H / 2))
    return np.tile(np.asarray(eye, float), (j.size, 1)), D.reshape(-1, 3), sh
def ortho(c, az, el, size, px):
    """Parallel rays: az 0 looks at the front, 90 at the child's left side; el degrees from above; a square of size metres round c."""
    a, e = rad(az), rad(el); fw = -V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); rt = unit(np.cross(fw, V(0, 0, 1))); up = np.cross(rt, fw)
    j, i = np.meshgrid((np.arange(px) + .5) / px - .5, (np.arange(px) + .5) / px - .5); O = np.asarray(c, float) - fw * 3 + size * (j[..., None] * rt - i[..., None] * up); return O.reshape(-1, 3), np.tile(fw, (px * px, 1)), (px, px)

VIEWS = dict(head=((0, -.05, 1.05), .40, ((0, -25), (40, -20), (-70, -10), (0, 5))), hands=((.25, -.09, .52), .26, ((20, -15), (90, 0), (150, 10))), feet=((0, -.04, .12), .44, ((0, -10), (60, 10), (-50, 25))),
             skirt=((0, -.03, .42), .62, ((0, -20), (50, -20), (-50, -20), (125, -10))), chest=((0, -.01, .76), .52, ((0, -8), (90, 0), (180, 0))))      # centre, size, (angle, degrees from above)
# World to the first child's axes: the copy that looks to 315 degrees (south-east) at the fountain's place; feet at world z 4.60
PLACE = (.1, -50.5, 4.60, 315.)
def local(p): a = rad(270 - PLACE[3]); c, s = math.cos(a), math.sin(a); x, y, z = np.asarray(p, float) - PLACE[:3]; return V(x * c - y * s, x * s + y * c + AXIS, z)
# Cameras of the photos: width, height, x, y, z, heading, pitch (degrees), focal length in px (111: NOTES-seated.md; 231: preview.PHOTO)
# FIT: where the photo has the axis at the feet and at the collar's underside (px, read off an enlarged crop). The fitted cameras are a little off this high up (111: 12 percent in scale), so the clay is moved and scaled to these two points.
FIT = {111: ((963, 583), (963, 437)), 231: ((931, 614.5), (931, 510.8))}
PHOTO = {111: (1920, 1208, 11.102, -55.873, 1.7, 154.1, 11.9, 1755), 231: (1920, 1334, 7.967, -66.895, 1.892, 114.54, 7.89, 1742)}
def photo_cam(n, box, zoom, fit=(1, 0, 0)):
    W, H, x, y, z, hd, pt, f = PHOTO[n]; hd, pt = rad(hd), rad(pt); eye = V(x, y, z); fw = V(math.cos(hd) * math.cos(pt), math.sin(hd) * math.cos(pt), math.sin(pt)); return persp(local(eye), local(eye + fw), f, W, H, box, zoom, fit)
def pix(n, p):
    """Photo pixel of a point given in the first child's axes."""
    W, H, x, y, z, hd, pt, f = PHOTO[n]; hd, pt = rad(hd), rad(pt); e = local(V(x, y, z)); fw = local(V(x, y, z) + V(math.cos(hd) * math.cos(pt), math.sin(hd) * math.cos(pt), math.sin(pt))) - e
    rt = unit(np.cross(fw, V(0, 0, 1))); up = np.cross(rt, fw); w = np.asarray(p, float) - e; return W / 2 + f * (w @ rt) / (w @ fw), H / 2 - f * (w @ up) / (w @ fw)

def save(path, img):
    from PIL import Image
    Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)).save(path, quality=92)

def check(mm=5.):
    """Self-check with random points, for both children: height; head, shoulders and hem as parts of the height (111 and 231: head .23 to .26 tall and .20 wide, shoulders .29,
    hand span .56, hem .28); how much lies inside the neighbours (the other child, turned by 90 degrees) and the column; how far the finger tips are from the neighbour; that the feet stand on
    the pedestal. /usr/bin/python3 parts/statues/child.py check"""
    B = {k: child(mm / 1000, kind=k) for k in KIND}; lo, hi = V(-.39, -.26, 0), V(.39, .20, 1.23); p = np.random.default_rng(0).uniform(lo, hi, (3_000_000, 3)); cm3 = np.prod(hi - lo) / len(p) * 1e6; x, y, z = p[:, 0], p[:, 1] - AXIS, p[:, 2]
    turned = lambda q, s: np.stack([-(q[:, 1] - AXIS) * s, q[:, 0] * s + AXIS, q[:, 2]], 1)      # a point in the axes of the neighbour on one side or the other
    ok = True
    for k, o in (('child', 'child_b'), ('child_b', 'child')):
        f, g = B[k].f, B[o].f; d0 = f.at(p) < 0; top = z[d0].max(); wide = lambda m: np.ptp(x[d0 & m]) / top; chin = KIND[k]['c'][2] - .125 * HEAD
        share = [cm3 * (d0 & (g.at(turned(p, s)) < 0)).sum() for s in (1, -1)]; col = cm3 * (d0 & (np.hypot(x, y) < COL_R)).sum(); feet = np.hypot(x, y)[d0 & (z < .03) & (y < -.2)].max()
        tips = [min(g.at(turned(np.array([t]), s))[0] for s in (1, -1)) for t in B[k].land.values()]
        print(k, 'height', round(top, 3), '| head', round((top - chin) / top, 3), 'tall', round(wide(z > chin + .03), 3), 'wide, shoulders', round(wide((z > .83) & (z < .87)), 3), 'hand span', round(abs(B[k].land['tipL'][0] - B[k].land['tipR'][0]) / top, 3), 'hem', round(wide((z > HEM + .04) & (z < HEM + .09) & (p[:, 1] < .0)), 3),
              '| cm3 inside the neighbours', np.round(share), 'inside the column', round(col), '| finger tips to the neighbour, cm', np.round(np.array(tips) * 100, 1), '| feet reach', round(feet, 3), '(flat to', PED[0], 'edge', PED[1], ')')
        ok = ok and 1.185 < top < 1.21 and max(share) < 150 and col < 300 and feet < PED[1]
    assert ok

if __name__ == '__main__' and sys.argv[1:2] == ['check']: check()
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] in ('look', 'photo'):
    import time; t0 = time.time(); a = sys.argv[2:]; mm = float(a[1]) if len(a) > 1 else 5.; what = a[2].split(',') if len(a) > 2 else ['group', 'sides']
    fa, fb = (child(mm / 1000, kind=k).f for k in KIND); print('fields', fa.n, round(time.time() - t0, 1), 's', flush=True); G = group(fa, fb)
    if sys.argv[1] == 'look':
        out = HERE / 'cache' / 'child_look'; out.mkdir(parents=True, exist_ok=True)
        if 'group' in what:      # from the paving 8 m from the axis, eye height 1.7 m, a normal lens: one child in front, then from between two
            for nm, az in (('front', 0), ('between', 45)):
                eye = V(8 * math.sin(rad(az)), AXIS - 8 * math.cos(rad(az)), 1.7 - PLACE[2]); img, _ = render(G, *persp(eye, V(0, AXIS, .62), 2100, 640, 800)); save(out / f'{a[0]}_group_{nm}.jpg', img); print(nm, round(time.time() - t0, 1), 's', flush=True)
        if 'sides' in what:
            save(out / f'{a[0]}_sides.jpg', np.vstack([np.hstack([render(group(f), *ortho(V(0, 0, .60), az, 0, 1.3, 360), mid=V(0, 0, .6))[0] for az in (0, 60, 120, 180, 240, 300)]) for f in (fa, fb)]))      # upper row child, lower row child_b
        for nm in what:      # close-ups: the part again in a box at 2 or 3 mm (cap.py: well under 2 GB, one part per run)
            if nm not in VIEWS: continue
            c_, size, az = VIEWS[nm]; save(out / f'{a[0]}_{nm}.jpg', np.vstack([np.hstack([render(group(child(.003 if size > .5 else .002, crop=(c_[0] * KIND[k]['m'], *c_[1:], size * 1.05), kind=k).f), *ortho(V(c_[0] * KIND[k]['m'], *c_[1:]), z_ * KIND[k]['m'], el, size, 420), mid=V(c_[0] * KIND[k]['m'], *c_[1:]), R=size)[0] for z_, el in az]) for k in KIND]))
        print('DONE', round(time.time() - t0, 1), 's')
    else:      # our outline over the photo: photo crop, clay through the same camera, outline on the photo. Photo pixels: only outside the project
        from PIL import Image
        out = pathlib.Path(a[0]).resolve(); assert HERE.parents[1] not in out.parents, 'sheets with photo pixels stay out of the project'
        for n in PHOTO:
            a0, a1 = np.array(pix(n, V(0, AXIS, 0))), np.array(pix(n, V(0, AXIS, COLLAR[1]))); p0, p1 = FIT[n] or (a0, a1); sc = np.linalg.norm(np.subtract(p1, p0)) / np.linalg.norm(a1 - a0); fit = (sc, *(p0 - sc * a0))
            u, v = (p0 + np.asarray(p1)) / 2; m = np.linalg.norm(np.subtract(p1, p0)) / COLLAR[1]; box = [int(u - .75 * m), int(v - .95 * m), int(u + .75 * m), int(v + .95 * m)]; zoom = max(1, round(700 / (box[3] - box[1])))
            img, hit = render(G, *photo_cam(n, box, zoom, fit)); ph = np.asarray(Image.open(HERE.parents[1] / f'reference/refs/{n:03d}.jpg').convert('RGB').crop(box).resize(hit.shape[::-1], Image.LANCZOS)) / 255.
            inner = hit.copy()
            for ax in (0, 1):
                for s_ in (-2, 2): inner &= np.roll(hit, s_, ax)
            over = ph.copy(); over[hit & ~inner] = (1, .9, 0); save(out / f'cmp_{n}.jpg', np.hstack([ph, img, over])); print(n, 'px per m', round(m * zoom), box, round(time.time() - t0, 1), 's', flush=True)

# ---------- build, test scene and the four shots in one queue job (the build as build.py -- child does it; each shot a run of tools/render.py, the shared light): python3 parts/statues/q.py && python3 tools/slot.py blender -b --factory-startup -P parts/statues/child.py -- shots
# 80: from the paving 8 m from the axis, south-west (the sunlit side), a normal lens. 81, 82: from where photos 111 and 231 were taken, aimed at the group with a longer lens (a crop of that
# view; at the photos' own 33 mm the children are 90 px tall); 111 looks at the shaded side, so one stop more. 83: from 4 m. 84: from 6 m, south-west.
SHOTS = {'80-child-group-8m-below': ('--pos=-6.453,-55.089,1.82', '--look=0.1,-50.5,5.2', '--mm', '50'), '81-child-camera-111': ('--pos=11.102,-55.873,1.7', '--look=0.1,-50.5,5.2', '--mm', '120', '--ev', '1'),
         '82-child-camera-231': ('--pos=7.967,-66.895,1.892', '--look=0.1,-50.5,5.2', '--mm', '170'), '83-child-group-4m': ('--pos=-1.9,-53.964,1.82', '--look=0.1,-50.5,5.15', '--mm', '70'),
         '84-child-group-6m': ('--pos=-4.815,-53.941,1.82', '--look=0.1,-50.5,5.2', '--mm', '70')}
if __name__ == '__main__' and sys.argv[-1] in ('shots', 'repaint'):      # the build first (repaint: only the paint again, from cache/masks/): one place in the queue for everything (50 jobs wait)
    import gc, runpy, sculpt, figures
    for n_ in SIZE: sculpt.repaint(n_) if sys.argv[-1] == 'repaint' else sculpt.run(n_, *SIZE[n_])
    figures.module('child').test()
    import OpenImageIO as oiio
    for nm, args in SHOTS.items():      # each picture: tools/render.py as it is, then the shot for the owner as a JPEG, so the job leaves nothing to do by hand
        png = HERE / 'cache' / 'child_look' / f'{nm}.png'; sys.argv = sys.argv[:sys.argv.index('--') + 1] + ['--parts', 'statues/test_child', '--res', '1280x960', '--seconds', '35', '--out', str(png), *args]
        runpy.run_path(str(HERE.parents[1] / 'tools' / 'render.py'), run_name='__main__'); gc.collect()      # (gc frees render.py's lock file before the next picture asks for it)
        try: rgb = oiio.ImageBufAlgo.channels(oiio.ImageBuf(str(png)), (0, 1, 2)); rgb.specmod().attribute('Compression', 'jpeg:90'); print('SHOT', nm, rgb.write(str(HERE / 'shots' / f'{nm}.jpg')), rgb.geterror(), flush=True)
        except Exception as e_: print('SHOT FAILED', nm, repr(e_), flush=True)
