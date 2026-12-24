# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The four seated stone women on the pedestal of the Dom Pedro IV monument (parts/monument/WOMEN.md): mon_justice first.
A posed CC0 base body (body.py) in a distance field (sdf.py, figures.Sculpt), dressed in the field: seat, dress, mantle and folds are solid forms, as carved stone is.
Frame: she faces -Y, +X is her left, z 0 = top of the seat block, back at the pier (y 0). Numbers written with F(...) are metres at her real size, 1.85 times life.

In Blender (the shared build):  blender -b --factory-startup -P parts/statues/build.py -- mon_justice
Body only, for work without Blender: blender -b --factory-startup -P parts/statues/women.py -- mon_justice 10 b4      (poses the body, leaves its field in cache/women_look/)
All in one queue job:                blender -b --factory-startup -P parts/statues/women.py -- all mon_justice        (those body fields, the same bake as build.py, test scene, four test pictures)
Clay pictures without Blender:       /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 parts/statues/women.py look mon_justice 10 [views]     (or b4 [views]: only the head's ball; one of the two per run: 0.5 to 0.8 GB, the guard in cap.py ends a run above 2 GB)
(Blender's own python has numpy and openvdb; it reads the body's field left by the line above and writes cache/women_look/<name>_<view>.png. No photo pixels in there.)"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))      # Blender -P does not put the script's folder on the path: without this line `import cap` fails there
import cap      # memory guard: ends this process over 2 GB outside the queue (tools/guard.py)
import json, math, pathlib, struct, sys, types, zlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
try: import bpy; BLENDER = True
except ImportError:      # plain python: figures.py and body.py only need their arithmetic
    BLENDER = False; sys.modules.setdefault('bpy', types.ModuleType('bpy')); sys.modules.setdefault('mathutils', types.ModuleType('mathutils')); sys.modules['mathutils'].Matrix = None
import figures
from sdf import ell, tube, frame, unit, smooth, spline, V
from body import rot, basis, SIDE

SC = 1.85      # her size against life
SISTER = dict(mon_fortitude='fortitude', mon_prudence='prudence', mon_temperance='temperance')      # the files of the other three: each has clay_all() (one closed skin in her frame) and EYE (between her eyes)
SIZE = {n: (.007, 20000, 2048) for n in ('mon_justice', *SISTER)}
LOOK = HERE / 'cache/women_look'; BALL = .40      # radius of the ball round the head that is sculpted finer, metres at her size
F = lambda *p: np.array(p, float) / SC      # metres at her size -> the model's life-size units
LO, HI = F(-.80, -1.92, -.03), F(.76, .04, 2.68)
CAM271 = [0.68116, 9.39833, 1.45, -0.09292, 0.31155, 0.03212, 8.73228, 0.0, 0.0, 0.0]      # camera of photo 271 (1920 x 2560), fitted on six landmarks of the model with the camera height held at 1.45 m (free, it runs away); format of parts/monument/measure/cams.json
ORIGIN = dict(mon_justice=((2.312, -2.312, 1.975), 45.), mon_fortitude=((-2.312, -2.312, 1.975), -45.), mon_prudence=((-2.312, 2.312, 1.975), -135.), mon_temperance=((2.312, 2.312, 1.975), 135.))      # her frame in the monument's (z above the foot of the marble base): origin, turn about z

# ---------------------------------------------------------------- body
POSE = dict(mon_justice=dict(      # metres at her size. Read from 204, 203 and 271 (NOTES-women.md)
    root=(0, -.36, .95), pelvis=((0, -1, .10), (0, .10, 1)), spine=((0, -1, .12), (0, .12, 1)), chest=((0, -1, .12), (0, .12, 1)), neck=((0, -1, -.40), (0, -.40, 1)), head=((-.04, -1, .07), (0, .07, 1)),
    legs={1: ((.41, -1.25, .97), (.36, -1.13, .16), (.25, -1, 0)), -1: ((-.40, -1.23, .85), (-.02, -1.49, .15), (.10, -1, 0))},      # knee, ankle, toe direction
    arms={-1: dict(wrist=(-.55, -.60, 1.705), pole=(-.6, .6, -1), hand=(0, -1, -.25), palm=(.15, -.1, -1), curl=(.95, 1.05, .7), thumb=(.7, .5), girdle=.3),      # right fist on the hilt, from above
          1: dict(wrist=(.35, -1.04, 1.17), pole=(.8, .2, -1), hand=(.05, -1, -.25), palm=(0, -.25, -1), curl=((.25, .35, .3), (.35, .45, .3), (.45, .5, .35), (.55, .55, .4)), spread=.05, thumb=(.3, .25), girdle=.2)},      # left hand hangs over the left knee
    grow=1.04, neck_long=.80, long_arm={1: 1.15}, face=dict(nose=1., big=1.02, bridge=.14, long=-.002, low=-.006, cheekw=1.05, jaww=1.09, brow=.002, cheek=.005, socket=.001)))

def leg(B, d, knee, ankle, toe):
    """Knee and ankle of side d exactly where asked (the leg is under cloth: thigh and shin take the length they need); toe = direction of the foot."""
    t = SIDE[d]; h = B.head_of('thigh' + t); knee, ankle = np.asarray(knee, float), np.asarray(ankle, float)
    B.long['thigh' + t] = np.linalg.norm(knee - h) / B.len('thigh' + t); B.aim('thigh' + t, unit(knee - h), V(0, -1, 0), V(0, 0, 1), 1.)
    B.long['shin' + t] = np.linalg.norm(ankle - knee) / B.len('shin' + t); B.aim('shin' + t, unit(ankle - knee), V(0, -1, 0), V(0, -1, .3), 1.)
    B.G['foot' + t] = basis(unit(toe), V(0, 0, 1)) @ basis(V(0, -1, 0), V(0, 0, 1)).T

def posed(name):
    """The base body of figure `name` in its pose (Blender only). Answers the Body and J: the joints and frames everything else is hung on, in model units."""
    from body import body
    P = POSE[name]; B = body(1); B.fat('spine', 1.14, 1.10); B.fat('pelvis', 1.10, 1.06); B.fat('upper', 1.14); B.fat('fore', 1.12); B.fat('hand', 1.05); B.fat('neck', 1.12, 1.10); B.fat('chest', 1.06, 1.04); B.fat('foot', 1.08)
    B.soften(.9, .125); B.face(**P['face']); B.grow(P.get('grow', 1.)); B.long['neck'] = P.get('neck_long', 1.); B.at = F(*P['root'])
    for k in ('pelvis', 'spine', 'chest', 'neck', 'head'): B.set(k, frame(V(*P[k][0]), V(*P[k][1])))
    for d, (kn, an, toe) in P['legs'].items(): leg(B, d, F(*kn), F(*an), toe)
    for d, a in P['arms'].items():
        f = P.get('long_arm', {}).get(d, 1.); B.long.update({k + SIDE[d]: f for k in ('upper', 'upper2', 'fore', 'fore2')}); ln = B.len; B.len = lambda k: ln(k) * B.long.get(k, 1.)      # an arm under cloth may be longer: the elbow is solved with the longer bones
        B.arm(d, F(*a['wrist']), **{k: v for k, v in a.items() if k != 'wrist'}); del B.len
    J = {k: B.head_of(k) for k in B.bones}; J.update({'R' + k: B.rot_of(k) for k in ('head', 'chest', 'pelvis', 'handL', 'handR', 'footL', 'footR')})
    J.update(eye=B.to('head', B.eye), eyeR=B.to('head', B.eyec[0]), eyeL=B.to('head', B.eyec[1]), big=np.array(B.big), nb=B.to('chest', B.bones['neck'][0]),
             toeR=B.head_of('footR') + B.rot_of('footR') @ V(0, -.17, -.05), toeL=B.head_of('footL') + B.rot_of('footL') @ V(0, -.17, -.05))
    J.update({k: B.to('head', v) for k, v in B.land(B.v).items()}); return B, J

def body_into(b, name, tag):
    """Fuses the posed body into the field of b and answers J. In Blender it also leaves field and J in cache/women_look/ for work without Blender, where they are read back."""
    p = LOOK / f'body_{name}_{tag}.npz'
    if BLENDER:
        B, J = posed(name); b.solid(B.skin(), .012); LOOK.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(p, d=np.clip(b.f.d, -.06, .06).astype('f2'), lo=b.f.lo, n=b.f.n, **{'J_' + k: v for k, v in J.items()}); return J
    z = np.load(p); assert (z['n'] == b.f.n).all() and np.allclose(z['lo'], b.f.lo), f'{p.name} was made for another grid: run the body line of the docstring again'
    b.f.d = z['d'].astype('f4'); return {k[2:]: z[k] for k in z.files if k.startswith('J_')}

# ---------------------------------------------------------------- forms shared by the four
def grid(f):
    """X, Y, Z of every voxel (model units), ready to broadcast."""
    return f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]

def slab(lo, hi, r=.004):
    """Box with rounded edges."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); c, e = (lo + hi) / 2, (hi - lo) / 2 - r
    def fn(X, Y, Z):
        q = [np.abs(a - np.float32(c[i])) - np.float32(e[i]) for i, a in enumerate((X, Y, Z))]
        return np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - np.float32(r)
    return lo, hi, fn

def disc(c, ax, r, t, rim=0., dish=0.):
    """Round plate: centre, axis, radius, half thickness; rim = how far a raised rim stands out on the axis side, dish = how deep the middle lies."""
    c, ax = np.asarray(c, float), unit(ax)
    def fn(X, Y, Z):
        q = [a - np.float32(c[i]) for i, a in enumerate((X, Y, Z))]; z = sum(q[i] * np.float32(ax[i]) for i in range(3)); rr = np.sqrt(np.maximum(sum(a * a for a in q) - z * z, 0))
        top = t + rim * smooth(r * .80, r * .90, rr) - dish * (1 - (rr / r) ** 2).clip(0); return np.maximum(rr - r, np.maximum(z - top, -z - t)).astype(np.float32)
    return c - r - t, c + r + t, fn

def tri(u): return np.abs(2 * (u - np.floor(u + .5)))      # triangle wave 0..1, period 1

def underhem(b, c=(-.02, -1.12), top=(.38, .40), foot=(.50, .62), z=.34, n=46, amp=.016):
    """The fine dress under the mantle where it meets the block (271, 237): an oval skirt from z down to the block, spreading, in n narrow upright ripples of unequal width."""
    def fn(X, Y, Z):
        t = np.clip(1 - Z * SC / z, 0, 1) ** 1.6; x, y = X * SC - c[0], Y * SC - c[1]; a = np.arctan2(y, x); r = np.sqrt((x / (top[0] + (foot[0] - top[0]) * t)) ** 2 + (y / (top[1] + (foot[1] - top[1]) * t)) ** 2)
        u = n * a + 1.3 * np.sin(5 * a) + .9 * np.sin(11 * a + 1.) + .5 * np.sin(9 * Z * SC); return (np.maximum((r - 1) * .45 + amp * (np.abs(np.sin(u / 2)) ** .7 - .5) * (.4 + .6 * t), np.abs(Z * SC) - z) / SC).astype(np.float32)
    b.f.add((F(c[0] - foot[0] - .05, c[1] - foot[1] - .05, -.05), F(c[0] + foot[0] + .05, c[1] + foot[1] + .05, z), fn), .006 / SC)

def seat(b, x=.50, y0=.02, y1=-.98, z=.90):
    """The plain cube she sits on (203 and 204 show its bare sides), in metres at her size."""
    b.f.add(slab(F(-x, y1, -.05), F(x, y0, z), .006), .004)

def clip(b, back=.012):
    """Flat and closed underneath (z 0) and at the back (she enters the pier by 1 cm)."""
    X, Y, Z = grid(b.f); b.f.d = np.maximum(b.f.d, np.maximum(-Z, Y - np.float32(back / SC))).astype(np.float32)

# ---------------------------------------------------------------- folds as lines in her own frame, relief of the head read off a photo
# {figure: {part: [(points in metres at her size, half width, height: a number or one per point; below 0 a valley)]}}. The points were read off 204 and 271 and thrown onto the plain mass (rays through the photos'
# cameras); where the two photos overlap, at her right shin, they agree within 3 cm, so each fold is ONE line round the body: from under the right thigh over the shin to the left knee.
FOLDS = dict(mon_justice=dict(
    hem=([(-.545, -1.04, .40), (-.53, -1.12, .27), (-.51, -1.22, .185), (-.46, -1.40, .115), (-.36, -1.54, .085), (-.25, -1.61, .10), (-.16, -1.65, .145), (-.08, -1.67, .205), (0, -1.67, .245), (.07, -1.66, .24), (.16, -1.63, .185), (.28, -1.55, .15), (.41, -1.38, .165), (.49, -1.22, .25), (.52, -1.08, .40)], .034, [.01, .02, .025, .025, .025, .025, .025, .025, .025, .025, .03, .035, .035, .03, .01]),      # a round edge over the feet, under which the cloth ends
    lap=[
        # the fan from the knot under her right thigh, three strong folds and three weak ones, each running over into an arc of the front, and the pouches between the knees
        ([(0.364, -1.281, 1.119), (0.272, -1.271, 1.035), (0.188, -1.301, 0.953), (0.064, -1.339, 0.853), (-0.028, -1.362, 0.765), (-0.13, -1.385, 0.70), (-.24, -1.41, .665), (-.35, -1.42, .67)], [.050, .059, .061, .056, .056, .068, .085, .095], [.011, .044, .055, .050, .034, .018, .007, .001]),
        ([(0.10, -1.345, 0.835), (0.03, -1.365, 0.745), (-0.048, -1.396, 0.675), (-0.15, -1.42, 0.625)], [.022, .026, .034, .044], [-.006, -.026, -.022, -.002]),
        ([(-0.262, -1.590, 0.300), (-0.210, -1.605, 0.361), (-0.140, -1.602, 0.415), (-0.060, -1.598, 0.447), (0.060, -1.572, 0.468), (0.183, -1.464, 0.543), (0.282, -1.383, 0.654), (0.337, -1.368, 0.818), (0.365, -1.391, 0.967)], [.012, .018, .030, .043, .054, .064, .073, .066, .055], [.002, .014, .034, .050, .055, .055, .055, .041, .007]),
        ([(-0.174, -1.622, 0.353), (-0.133, -1.621, 0.388), (-0.060, -1.614, 0.419), (0.059, -1.601, 0.428), (0.178, -1.508, 0.491), (0.293, -1.388, 0.625), (0.359, -1.372, 0.800), (0.386, -1.398, 0.958)], [.012, .016, .023, .031, .034, .032, .027, .020], [-.015, -.060, -.075, -.075, -.075, -.075, -.056, -.009]),
        ([(-0.013, -1.623, 0.402), (0.085, -1.632, 0.349), (0.173, -1.604, 0.336), (0.291, -1.506, 0.383), (0.408, -1.338, 0.517), (0.456, -1.333, 0.681), (0.454, -1.373, 0.862)], [.014, .023, .034, .045, .055, .057, .050], [.009, .036, .045, .045, .045, .034, .005]),
        ([(0.087, -1.638, 0.330), (0.192, -1.600, 0.321), (0.302, -1.511, 0.349), (0.430, -1.298, 0.448)], [.012, .019, .025, .030], [-.011, -.055, -.055, -.007]),
        ([(-0.550, -1.030, 0.740), (-0.372, -1.446, 0.557), (-0.323, -1.441, 0.625), (-0.250, -1.430, 0.662), (-0.13, -1.395, 0.70)], [.030, .028, .028, .034, .046], [.007, .028, .030, .015, .001]),
        ([(-0.550, -1.030, 0.740), (-0.356, -1.456, 0.524), (-0.325, -1.466, 0.537), (-0.289, -1.461, 0.584)], [.018, .018, .018, .018], [-.008, -.040, -.040, -.005]),
        ([(-0.540, -1.080, 0.710), (-0.352, -1.460, 0.500), (-0.295, -1.528, 0.425), (-0.225, -1.540, 0.470), (-0.10, -1.545, 0.53)], [.028, .027, .027, .032, .044], [.006, .026, .030, .016, .001]),
        ([(-0.550, -1.050, 0.710), (-0.480, -1.200, 0.600), (-0.440, -1.360, 0.530), (-0.360, -1.460, 0.420), (-0.216, -1.626, 0.286), (-0.179, -1.627, 0.334), (-0.134, -1.619, 0.392)], [.030, .033, .033, .030, .023, .018, .014], [.007, .029, .036, .036, .036, .027, .004]),
        ([(-0.530, -1.080, 0.680), (-0.485, -1.200, 0.575), (-0.445, -1.360, 0.470), (-0.360, -1.480, 0.370), (-0.216, -1.633, 0.251), (-0.177, -1.637, 0.306), (-0.132, -1.634, 0.360)], [.016, .021, .025, .026, .022, .018, .014], [-.012, -.048, -.060, -.060, -.060, -.045, -.007]),
        ([(-0.540, -1.080, 0.690), (-0.480, -1.200, 0.540), (-0.450, -1.360, 0.410), (-0.370, -1.490, 0.310), (-0.273, -1.604, 0.244), (-0.222, -1.631, 0.227), (-0.162, -1.642, 0.302), (-0.096, -1.634, 0.373), (-0.013, -1.633, 0.387), (0.103, -1.631, 0.337), (0.270, -1.544, 0.333), (0.477, -1.215, 0.428), (0.490, -1.240, 0.560)], [.030, .037, .042, .044, .040, .033, .026, .022, .020, .028, .040, .051, .055], [.010, .039, .049, .049, .049, .049, .049, .049, .049, .049, .049, .037, .006]),
        ([(-0.530, -1.090, 0.670), (-0.480, -1.200, 0.490), (-0.455, -1.370, 0.345), (-0.360, -1.530, 0.240), (-0.223, -1.633, 0.185), (-0.160, -1.654, 0.229), (-0.091, -1.658, 0.312), (-0.019, -1.646, 0.353), (0.069, -1.641, 0.336)], [.018, .020, .022, .022, .020, .018, .015, .013, .012], [-.010, -.040, -.050, -.050, -.050, -.050, -.050, -.038, -.006]),
        ([(-0.530, -1.100, 0.670), (-0.470, -1.230, 0.440), (-0.450, -1.400, 0.290), (-0.360, -1.540, 0.200), (-0.246, -1.619, 0.161), (-0.196, -1.641, 0.146), (-0.133, -1.657, 0.198), (-0.066, -1.667, 0.282), (0.007, -1.659, 0.309), (0.107, -1.642, 0.291), (0.195, -1.609, 0.279)], [.022, .028, .032, .034, .031, .025, .019, .016, .017, .019, .020], [.007, .029, .036, .036, .036, .036, .036, .036, .036, .027, .004]),
        ([(-0.530, -1.090, 0.650), (-0.480, -1.210, 0.370), (-0.460, -1.390, 0.200), (-0.350, -1.560, 0.130), (-0.202, -1.639, 0.099), (-0.133, -1.653, 0.153), (-0.058, -1.668, 0.230), (0.012, -1.666, 0.270), (0.076, -1.657, 0.261), (0.158, -1.633, 0.223)], [.016, .017, .018, .019, .019, .017, .015, .012, .013, .014], [.004, .016, .020, .020, .020, .020, .020, .020, .015, .002]),
        ([(-0.530, -1.090, 0.660), (-0.475, -1.210, 0.410), (-0.455, -1.400, 0.240), (-0.350, -1.560, 0.165), (-0.184, -1.644, 0.114), (-0.116, -1.658, 0.182), (-0.047, -1.669, 0.253)], [.014, .015, .017, .018, .016, .014, .012], [-.007, -.029, -.036, -.036, -.036, -.027, -.004]),
        ([(-0.550, -1.030, 0.740), (-0.548, -1.026, 0.785), (-0.538, -1.106, 0.808), (-0.547, -1.256, 0.856), (-0.436, -1.372, 0.891)], [.022, .026, .030, .030, .030], [.006, .022, .028, .021, .003]),
        ([(-0.550, -1.030, 0.740), (-0.550, -1.041, 0.764), (-0.519, -1.139, 0.756), (-0.525, -1.285, 0.778), (-0.480, -1.360, 0.825)], [.014, .018, .022, .018, .014], [-.010, -.040, -.050, -.038, -.006]),
        ([(-0.550, -1.030, 0.740), (-0.541, -1.082, 0.740), (-0.499, -1.218, 0.695), (-0.441, -1.363, 0.630), (-0.259, -1.433, 0.656)], [.020, .024, .028, .027, .026], [.007, .027, .034, .026, .004]),
        ([(-0.550, -1.030, 0.740), (-0.532, -1.098, 0.700), (-0.477, -1.246, 0.607), (-0.422, -1.393, 0.562), (-0.191, -1.436, 0.630)], [.016, .019, .022, .018, .014], [-.009, -.036, -.045, -.034, -.005]),
        # lap: the turned edge from knee to knee, the sunk lap under it, the first broad sweep from the left knee, the small folds from under the right knee
        ([(-.28, -1.20, 1.00), (-.12, -1.10, 1.02), (.05, -1.08, 1.03), (.22, -1.10, 1.08)], .06, [.004, .035, .042, .014]), ([(-.21, -1.27, .97), (-.08, -1.32, .92), (.06, -1.32, .92), (.18, -1.27, .98), (.27, -1.22, 1.06)], .075, [-.027, -.082, -.100, -.082, -.018]),
        # the mantle's end beside the thigh, behind the sword: gathered upright folds from the crease under it
        ([(-.52, -.70, .85), (-.55, -.85, .815), (-.55, -.98, .79), (-.545, -1.08, .755), (-.52, -1.16, .725)], .024, [-.020, -.068, -.074, -.074, -.014]),
        *[([(-.55, a, .77), (-.55, b, .56), (-.55, c, z)], w, h) for a, b, c, z, w, h in ((-.90, -.90, -.86, .33, .045, [.01, .034, .030]), (-.78, -.71, -.67, .43, .022, [.02, .045, .01]), (-.66, -.57, -.58, .50, .034, [.02, .036, .02]), (-.82, -.80, -.72, .40, .018, [-.04, -.065, -.02]), (-.70, -.64, -.63, .52, .014, [-.04, -.05, -.005]))]],
    top=[
        # the mantle on the chest (271): from the left shoulder to the right hip, a turned border, then fold and crease in turn; the pleats of the dress on her right breast
        ([(-0.003, -0.468, 1.786), (-0.111, -0.467, 1.722), (-0.209, -0.485, 1.641), (-0.262, -0.471, 1.562)], [.035, .035, .030, .020], [.010, .052, .052, .006]),
        ([(0.126, -0.418, 1.846), (0.017, -0.474, 1.761), (-0.089, -0.466, 1.695)], [.012, .016, .012], [-.008, -.039, -.005]),
        ([(0.105, -0.422, 1.849), (0.029, -0.467, 1.721), (-0.045, -0.450, 1.645), (-0.135, -0.474, 1.565), (-0.220, -0.479, 1.482), (-0.277, -0.492, 1.410)], [.014, .020, .024, .026, .024, .020], [.009, .035, .044, .044, .033, .005]),
        ([(0.138, -0.409, 1.852), (0.065, -0.465, 1.715), (0.012, -0.442, 1.649), (-0.074, -0.468, 1.558), (-0.164, -0.496, 1.487)], [.008, .011, .014, .013, .012], [-.008, -.033, -.042, -.031, -.005]),
        ([(0.101, -0.459, 1.743), (0.047, -0.444, 1.647), (-0.021, -0.447, 1.576), (-0.128, -0.514, 1.479), (-0.202, -0.507, 1.433), (-0.255, -0.531, 1.349)], [.016, .021, .024, .026, .025, .020], [.010, .040, .049, .049, .037, .006]),
        ([(0.224, -0.396, 1.835), (0.144, -0.452, 1.713), (0.082, -0.448, 1.623), (0.029, -0.446, 1.566), (-0.077, -0.560, 1.459)], [.008, .011, .014, .012, .010], [-.008, -.031, -.039, -.029, -.005]),
        ([(0.058, -0.441, 1.634), (0.010, -0.436, 1.599), (-0.060, -0.474, 1.542), (-0.135, -0.491, 1.505)], [.010, .010, .010, .010], [.004, .018, .018, .002]),
        ([(0.272, -0.416, 1.800), (0.215, -0.450, 1.727), (0.134, -0.463, 1.628), (0.036, -0.465, 1.544), (-0.091, -0.602, 1.402), (-0.196, -0.624, 1.315), (-0.296, -0.545, 1.281)], [.022, .026, .030, .031, .032, .031, .030], [.012, .048, .060, .060, .060, .045, .007]),
        ([(0.266, -0.500, 1.661), (0.182, -0.480, 1.594), (0.065, -0.531, 1.496), (-0.059, -0.642, 1.372), (-0.154, -0.661, 1.293)], [.010, .013, .016, .015, .014], [-.009, -.037, -.047, -.035, -.006]),
        ([(0.272, -0.520, 1.639), (0.216, -0.509, 1.558), (0.115, -0.531, 1.478), (-0.004, -0.653, 1.375), (-0.091, -0.679, 1.298), (-0.145, -0.673, 1.250)], [.014, .019, .022, .024, .022, .018], [.009, .037, .047, .047, .035, .006]),
        ([(0.272, -0.545, 1.593), (0.204, -0.502, 1.536), (0.104, -0.588, 1.435), (-0.008, -0.681, 1.330)], [.008, .012, .013, .010], [-.009, -.044, -.044, -.005]),
        ([(0.276, -0.578, 1.540), (0.240, -0.569, 1.468), (0.156, -0.627, 1.379), (0.059, -0.687, 1.310), (-0.018, -0.698, 1.260)], [.012, .015, .018, .017, .016], [.005, .021, .026, .020, .003]),
        ([(0.278, -0.592, 1.515), (0.247, -0.607, 1.415), (0.181, -0.652, 1.314)], [.030, .030, .030], [.009, .044, .005]),
        ([(0.343, -0.471, 1.733), (0.291, -0.574, 1.564), (0.248, -0.602, 1.427), (0.192, -0.645, 1.317)], [.022, .026, .029, .030], [.012, .060, .060, .007]),
        ([(0.323, -0.369, 1.868), (0.299, -0.463, 1.731), (0.266, -0.527, 1.620)], [.014, .014, .014], [-.012, -.058, -.007]),
        ([(0.320, -0.601, 1.547), (0.290, -0.653, 1.434), (0.264, -0.694, 1.298)], [.014, .024, .026], [-.021, -.104, -.073]),
        ([(0.411, -0.433, 1.907), (0.380, -0.509, 1.723), (0.340, -0.600, 1.560)], [.020, .024, .018], [.009, .047, .006]),
        ([(-0.218, -0.437, 1.784), (-0.148, -0.425, 1.827), (-0.071, -0.450, 1.802), (-0.027, -0.467, 1.762)], [.014, .014, .014, .014], [.008, .039, .039, .005]),
        ([(-0.210, -0.454, 1.758), (-0.139, -0.437, 1.804), (-0.066, -0.456, 1.776)], [.011, .011, .011], [-.005, -.023, -.003]),
        ([(-0.098, -0.421, 1.853), (-0.042, -0.459, 1.788)], [.012, .012], [.005, .003]),
        ([(-0.069, -0.424, 1.866), (-0.018, -0.460, 1.804)], [.012, .012], [.005, .003]),
        ([(-0.238, -0.447, 1.752), (-0.257, -0.467, 1.668), (-0.278, -0.466, 1.604)], [.014, .014, .014], [.007, .035, .004]),
        ([(-0.210, -0.486, 1.667), (-0.238, -0.470, 1.576), (-0.268, -0.476, 1.488)], [.017, .017, .017], [.009, .043, .005]),
        ([(-0.181, -0.490, 1.658), (-0.204, -0.474, 1.567), (-0.248, -0.475, 1.470)], [.016, .016, .016], [.008, .039, .005]),
        ([(-0.142, -0.485, 1.674), (-0.176, -0.478, 1.585), (-0.211, -0.476, 1.514)], [.012, .012, .012], [.005, .027, .003]),
        ([(-0.224, -0.482, 1.661), (-0.253, -0.469, 1.580), (-0.279, -0.480, 1.496)], [.010, .010, .010], [-.008, -.039, -.005]),
        ([(-.31, -.38, 1.76), (-.345, -.42, 1.62), (-.36, -.44, 1.45), (-.36, -.44, 1.28), (-.34, -.46, 1.14)], .028, [-.01, -.05, -.065, -.06, -.02]),      # between breast and sleeve a deep hollow
        ([(-.34, -.46, 1.17), (-.20, -.60, 1.19), (0, -.68, 1.20), (.19, -.63, 1.21), (.29, -.56, 1.23)], .020, [.01, .03, .032, .03, .01]), ([(-.34, -.46, 1.215), (-.20, -.60, 1.235), (0, -.68, 1.245), (.19, -.63, 1.255)], .012, [-.01, -.028, -.028, -.01]),      # the girdle, just above the lap
        # the dress on her right shoulder and breast: its border round the neck, pleats spreading from the clasp (without them she looked bare-shouldered in stone)
        ([(-.19, -.20, 1.93), (-.17, -.31, 1.90), (-.11, -.42, 1.85), (-.04, -.47, 1.80)], .016, [.028, .046, .046, .034]), ([(-.215, -.24, 1.90), (-.19, -.35, 1.87), (-.12, -.45, 1.81), (-.05, -.48, 1.76)], .014, [-.012, -.032, -.032, -.012]),
        *[([(-.23, -.30, 1.88), tuple((np.array((-.23, -.30, 1.88)) + np.array(e)) / 2 + (0, -.01, .02)), e], [.009, .014, .017], [.018, .040, .008]) for e in ((-.12, -.47, 1.70), (-.19, -.48, 1.64), (-.27, -.46, 1.62), (-.34, -.42, 1.64), (-.42, -.37, 1.66), (-.48, -.29, 1.68), (-.49, -.19, 1.70), (-.45, -.10, 1.74))],
        # her right sleeve: pleats fanning from the bend of the arm down into loops, and gathers on the shoulder (204)
        ([(-0.612, -0.199, 1.575), (-0.518, -0.280, 1.126)], [.012, .016], [.006, .004]),
        ([(-0.596, -0.215, 1.608), (-0.646, -0.204, 1.382), (-0.513, -0.127, 1.227), (-0.538, -0.250, 1.155), (-0.525, -0.372, 1.153)], [.010, .016, .019, .018, .014], [.006, .024, .030, .022, .004]),
        ([(-0.642, -0.286, 1.597), (-0.660, -0.273, 1.372), (-0.564, -0.242, 1.237), (-0.548, -0.333, 1.182), (-0.527, -0.413, 1.186)], [.010, .015, .017, .017, .014], [.006, .024, .030, .022, .004]),
        ([(-0.670, -0.342, 1.586), (-0.658, -0.329, 1.389), (-0.573, -0.325, 1.260), (-0.545, -0.405, 1.212)], [.009, .013, .015, .014], [.006, .028, .028, .003]),
        ([(-0.679, -0.382, 1.575), (-0.628, -0.363, 1.388), (-0.565, -0.381, 1.278), (-0.536, -0.432, 1.248)], [.009, .012, .013, .012], [.005, .026, .026, .003]),
        ([(-0.679, -0.416, 1.538), (-0.604, -0.390, 1.388), (-0.559, -0.417, 1.307)], [.010, .010, .010], [.004, .020, .002]),
        ([(-0.649, -0.238, 1.565), (-0.517, -0.187, 1.149)], [.011, .011], [-.006, -.004]),
        ([(-0.670, -0.290, 1.565), (-0.660, -0.244, 1.376), (-0.548, -0.195, 1.230), (-0.534, -0.287, 1.165)], [.011, .011, .011, .011], [-.006, -.030, -.030, -.004]),
        ([(-0.679, -0.331, 1.558), (-0.658, -0.301, 1.378), (-0.562, -0.282, 1.247), (-0.540, -0.367, 1.194)], [.011, .011, .011, .011], [-.006, -.030, -.030, -.004]),
        ([(-0.684, -0.369, 1.553), (-0.641, -0.345, 1.384), (-0.563, -0.351, 1.272)], [.011, .011, .011], [-.006, -.030, -.004]),
        ([(-0.529, -0.218, 1.707), (-0.542, -0.331, 1.671)], [.012, .012], [.004, .002]),
        ([(-0.565, -0.186, 1.640), (-0.568, -0.270, 1.652), (-0.628, -0.407, 1.602)], [.008, .008, .008], [-.004, -.018, -.002]),
        ([(-0.482, -0.241, 1.787), (-0.496, -0.332, 1.724)], [.010, .010], [.003, .002]),
        ([(-0.506, -0.235, 1.746), (-0.536, -0.326, 1.682)], [.010, .010], [.003, .002]),
        ([(-0.437, -0.260, 1.848), (-0.408, -0.335, 1.822)], [.010, .010], [.003, .002])],
    left=[
        # her left side (203): the curtain of the mantle, three hanging loops one inside the other, its front edge and the falls by the pier; under it the folds from the knot behind the thigh over knee and calf
        ([(.5, -.93, 1.25), (.5, -.82, 1.10), (.5, -.72, .95), (.5, -.64, .78), (.5, -.54, .58), (.5, -.42, .44)], .030, [.008, .024, .030, .030, .026, .010]),
        ([(.5, -.82, 1.28), (.5, -.70, 1.09), (.5, -.59, .94), (.5, -.48, .84), (.5, -.38, .83), (.5, -.30, .96), (.5, -.23, 1.16), (.5, -.20, 1.39), (.5, -.20, 1.58)], [.022, .032, .040, .044, .040, .036, .032, .028, .022], [.010, .034, .045, .050, .050, .045, .036, .024, .004]),
        ([(.5, -.74, 1.02), (.5, -.64, .87), (.5, -.53, .75), (.5, -.41, .75), (.5, -.32, .85), (.5, -.25, 1.01)], .020, [-.010, -.045, -.060, -.060, -.045, -.008]),
        ([(.5, -.66, .84), (.5, -.57, .71), (.5, -.48, .65), (.5, -.39, .66), (.5, -.31, .80), (.5, -.24, 1.01), (.5, -.19, 1.30)], [.018, .030, .038, .038, .032, .026, .020], [.006, .034, .045, .045, .038, .026, .004]),
        ([(.5, -.53, .58), (.5, -.44, .56), (.5, -.33, .66), (.5, -.24, .87)], .018, [-.008, -.045, -.045, -.006]),
        ([(.5, -.57, 1.33), (.5, -.51, 1.15), (.5, -.43, 1.09), (.5, -.34, 1.16), (.5, -.27, 1.34), (.5, -.24, 1.53)], [.018, .028, .034, .032, .026, .020], [.008, .034, .042, .036, .024, .004]),
        ([(.5, -.64, 1.17), (.5, -.53, 1.04), (.5, -.42, .96), (.5, -.33, 1.05), (.5, -.25, 1.29)], .017, [-.008, -.045, -.055, -.045, -.006]),
        ([(.5, -.52, 1.42), (.5, -.44, 1.30), (.5, -.36, 1.33), (.5, -.29, 1.50), (.48, -.25, 1.66)], [.014, .022, .026, .022, .016], [.006, .026, .030, .022, .004]),
        ([(.5, -.13, 1.62), (.5, -.13, 1.30), (.5, -.14, .83), (.5, -.14, .46)], [.020, .028, .034, .036], [.004, .024, .032, .028]), ([(.5, -.18, 1.07), (.5, -.21, .74), (.5, -.23, .45)], .018, [-.010, -.045, -.030]), ([(.5, -.35, .64), (.5, -.36, .44)], [.022, .034], [.006, .026]),
        ([(.44, -.95, .75), (.44, -1.10, .83), (.44, -1.24, .93), (.44, -1.36, 1.0)], [.018, .024, .030, .030], [.022, .026, .018, .002]), ([(.44, -.95, .79), (.44, -1.07, .87), (.44, -1.19, .94)], .014, [-.030, -.026, -.004]),
        ([(.44, -.91, .78), (.44, -.99, .87), (.44, -1.06, .96)], [.016, .020, .022], [.020, .022, .003]), ([(.44, -.88, .79), (.44, -.94, .89), (.44, -1.01, .98)], .012, [-.026, -.020, -.003]),
        ([(.44, -.96, .73), (.44, -1.11, .61), (.44, -1.26, .50), (.44, -1.38, .44)], [.018, .028, .034, .034], [.024, .034, .022, .003]), ([(.44, -.96, .69), (.44, -1.12, .55), (.44, -1.28, .43)], .017, [-.030, -.040, -.006]), ([(.44, -.96, .67), (.44, -1.06, .50), (.44, -1.24, .35), (.44, -1.38, .28)], [.018, .026, .030, .028], [.022, .032, .022, .003]),
        # her back, hidden by the pier: the mantle drawn from the left shoulder towards the right hip
        *[([(.36 - .10 * i, -.03, 1.80 - .02 * i), (.22 - .12 * i, -.03, 1.42 - .05 * i), (-.02 - .10 * i, -.03, 1.02)], [.020, .034 + .006 * (i % 2), .026], [.006, .026 + .006 * (i % 2), .010]) for i in range(5)]]))
def true(b, lo, hi, skip=None):
    """The field of b as true distances again: flat tubes and wide blends understate them, and a relief of 3 cm then came out as a shelf of 10. Only between lo and hi (metres), and not in the ball skip = (point, radius): thin fingers would suffer."""
    v, q = b.f.mesh(); one = b.f.like(); one.solid(v, np.vstack([q[:, :3], q[:, [0, 2, 3]]]), .001, band=.075); sl, X = b.f.box(F(*lo), F(*hi), 0); far = True if skip is None else sum((x * SC - k) ** 2 for x, k in zip(X, skip[0])) > skip[1] ** 2; b.f.d[sl] = np.where(far, one.d[sl], b.f.d[sl])

# ---------------------------------------------------------------- Justice
def ft(b, pts, w, t=None, nrm=None, k=.03, **kw):
    """figures.Sculpt.t with points, widths and blend in metres at her size."""
    b.t(np.asarray(pts, float) / SC, np.asarray(w, float) / SC, None if t is None else np.asarray(t, float) / SC, nrm, k / SC, **kw)
def fe(b, c, r, R=None, k=.03, **kw): b.e(np.asarray(c, float) / SC, np.asarray(r, float) / SC, R, k / SC, **kw)

def blur(a, r):
    """Box blur, three times along each axis, r voxels each way: rounds a distance field off."""
    for ax in range(3):
        for _ in range(3):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode='edge'), axis=ax, dtype=np.float32); n = a.shape[ax]      # float32 is enough for a few hundred clipped values
            a = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax) - np.take(c, np.arange(n), axis=ax)) / (2 * r + 1)).astype(np.float32)
    return a

def dressed(b, J, off=.045, soft=.035, bare_arm=(-1, 1)):
    """The dress as one plain form: the body rounded off (soft) and pushed out (off) from the neck down, so no anatomy shows through; not on the forearms and hands of the sides in bare_arm, the feet and the head."""
    X, Y, Z = grid(b.f); w = smooth(J['nb'][2] + .03, J['nb'][2] - .02, Z + .30 * (Y - J['nb'][1]))      # the neckline dips in front
    for d in bare_arm: t = SIDE[d]; lo, hi, fn = tube([J['fore' + t] * .45 + J['hand' + t] * .55, J['hand' + t], J['middle1' + t], J['middle3' + t]], [.055, .06, .07, .06]); w = w * smooth(-.01, .02, fn(X, Y, Z))
    for t in 'LR': w = w * smooth(.0, .03, ell(J['foot' + t] + J['Rfoot' + t] @ V(0, -.09, -.04), (.075, .17, .075))[2](X, Y, Z))
    g = blur(np.clip(b.f.d, -.06, .06), max(1, round(soft / SC / b.f.h / 1.7))) - np.float32(off / SC); b.f.d = (b.f.d * (1 - w) + np.minimum(b.f.d, g) * w).astype(np.float32)

CREST = [-1.7, -1.15, -.80, -.38, -.10, .12, .55, 1.1, 1.7], [0, -.16, -.34, .62, .97, 1, .55, .16, 0]      # a carved fold across its line, in half widths, below to above: crisp crest near its lower side, steep drop into a narrow crease, long hollow slope above
def relief(b, lines, lo, hi, skip=None, exact=True):
    """Lays folds on the surface between lo and hi (metres) as one height function on that surface. Each line (points, half width, height; see FOLDS) is a bump across its line, a ridge falling twice as steeply on its lower side;
    of all ridges only the HIGHEST counts at a place, and of all valleys the deepest: neighbours meet in a narrow crease with round tops between, never as a pile. Heights belong to the nearest surface point, so nothing grows into the air."""
    if exact: true(b, lo, hi, skip)
    sm = b.f.like(); sm.d = blur(np.clip(b.f.d, -.08, .08), max(1, round(.012 / SC / b.f.h))); sl, X = b.f.box(F(*lo), F(*hi), 0); d = b.f.d[sl]; I = np.nonzero(np.abs(d) < .075 / SC); P = np.stack([X[i].ravel()[I[i]] for i in range(3)], 1).astype(np.float32)
    del X
    for i in range(0, len(P), 100000):      # in pieces: at 7 mm all points at once took the run over 2 GB
        for _ in range(2): q = P[i:i + 100000]; P[i:i + 100000] = q - np.clip(b.f.at(q), -.08, .08)[:, None] * sm.grad(q)
    del sm
    e = P * SC; up = np.zeros(len(P), np.float32); dn = up.copy(); tr = up.copy(); cr = up.copy()
    for pts, w, h in lines:
        n = 24; u = np.linspace(0, len(pts) - 1, (len(pts) - 1) * n + 1); Q = b.f.hug(spline(np.asarray(pts, float) / SC, n), 0.); T = np.gradient(Q, axis=0); S = np.cross(T, b.f.grad(Q)); S = np.stack([np.convolve(np.pad(c, 8, 'edge'), np.ones(17) / 17, 'valid') for c in S.T], 1); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-12; S *= np.sign(S[:, 2:].sum() or 1); Q = Q * SC
        g = lambda x: np.interp(u, np.arange(len(pts)), np.broadcast_to(np.asarray(x, float), len(pts))); W, H = g(w), g(h); r = 3 * W.max(); k = np.nonzero(((e > Q.min(0) - r) & (e < Q.max(0) + r)).all(1))[0]
        if not len(k): continue
        D = np.full(len(k), 1e9, np.float32); at = np.zeros(len(k), int)
        for i, q in enumerate(Q): dd = ((e[k] - q.astype(np.float32)) ** 2).sum(1); m = dd < D; D[m] = dd[m]; at[m] = i
        rel = e[k] - Q[at]; T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; al = (rel * T[at]).sum(1); al[(at == 0) & (al < 0) | (at == len(Q) - 1) & (al > 0)] = 0; side = (rel * S[at]).sum(1); D = np.sqrt(np.maximum(D - al ** 2, 0)) / W[at]; hh = H[at]
        x = np.where(side > 0, D, -D)
        if H.sum() > 0: p = hh * np.interp(x, *CREST); up[k] = np.maximum(up[k], p); tr[k] = np.maximum(tr[k], -p); cr[k[np.abs(x) < 1.2]] = 1
        else: dn[k] = np.maximum(dn[k], -hh * np.clip(1 - D / 1.25, 0, 1) ** 1.3)
    dn = np.maximum(dn, tr * np.clip(1 - up / .015, 0, 1))      # a fold's own crease does not cut its neighbour's crest
    edge = np.min(np.minimum(e - np.array(lo), np.array(hi) - e) / .04, 1).clip(0, 1)
    if skip: edge = edge * smooth(skip[1], skip[1] + .06, np.linalg.norm(e - np.asarray(skip[0]), axis=1))
    d[I] -= ((up - dn) * edge / SC).astype(np.float32); g = d
    for ax in (0, 1, 2, 0, 1, 2): p = np.pad(g, [(1, 1) if i == ax else (0, 0) for i in range(3)], mode='edge'); n = g.shape[ax]; g = (np.take(p, range(n), ax) + 2 * np.take(p, range(1, n + 1), ax) + np.take(p, range(2, n + 2), ax)) / 4      # a crest sharper than the grid came out as a string of beads in the bake
    d[I] = d[I] + (g[I] - d[I]) * ((.45 + .5 * cr) * (edge > .5))

def under(b, line, c=(0, -1.), depth=.07):
    """Below a hem (its line in FOLDS) the cloth ends: the stone steps back by depth, all round the front as far as the line goes."""
    P = np.array(line, float); a = np.arctan2(P[:, 0] - c[0], c[1] - P[:, 1]); X, Y, Z = grid(b.f); az = np.arctan2(X * SC - np.float32(c[0]), np.float32(c[1]) - Y * SC); zh = np.interp(az, a, P[:, 2]).astype(np.float32)
    w = smooth(-.012, -.034, Z * SC - zh) * smooth(-.99, -1.04, Y * SC); b.f.d = (b.f.d + w * np.float32(depth / SC)).astype(np.float32)

def leaf(b, x, tilt, P, t=.05, k=.006, lean=0.):
    """One flat hanging layer beside her: polygon P (y, z) t thick, its right face at x in the middle, turned by tilt (dx/dy) and above z 1.35 leaning to her right by lean (dx/dz). The base for a curtain of folds (relief)."""
    P = np.array(P, float); ym = P[:, 0].mean()
    def fn(X, Y, Z):
        y, z = np.broadcast_arrays((Y * SC)[0], (Z * SC)[0]); d = np.full(y.shape, 9., np.float32); ins = np.zeros(y.shape, bool)
        for (y0, z0), (y1, z1) in zip(P, np.roll(P, -1, 0)):
            e = V(y1 - y0, z1 - z0); u = np.clip(((y - y0) * e[0] + (z - z0) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(y - y0 - u * e[0], z - z0 - u * e[1]))
            if z0 != z1: ins ^= ((z0 > z) != (z1 > z)) & (y < (y1 - y0) * (z - z0) / (z1 - z0) + y0)
        out = x + tilt * (y - ym) - lean * np.maximum(z - 1.35, 0) + .028 * (1 - np.where(ins, d, 0) / .035).clip(0) ** 2; q = X * SC; return (np.maximum(np.maximum(out[None] - q, q - out[None] - t), np.where(ins, -d, d)[None]) / SC).astype(np.float32)
    b.f.add((F(x - .06 - lean * .5, P[:, 0].min(), P[:, 1].min()), F(x + t + .06, P[:, 0].max(), P[:, 1].max()), fn), k / SC)

def sheet(b, hem, top, t=.022, fold=.5, m=36, k=.006):
    """A thin cloth hanging from a gathered line (top) to its zigzag hem, both as points in metres along the cloth: every hem point hangs straight from its own point of the top line, so an S in the hem becomes an S-fold that closes upwards.
    fold below 1: the folds open quickly under the gathers. t: thickness."""
    A = spline(np.array(hem, float), 12); T = np.array(top, float); T = T[0] + (T[-1] - T[0]) * np.linspace(0, 1, len(A))[:, None]; u = np.linspace(0, 1, m)[:, None, None]
    P = T + (A - T) * np.concatenate([u ** fold, u ** fold, u], -1); n = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    w = len(A); v = np.vstack([(P + n * t / 2).reshape(-1, 3), (P - n * t / 2).reshape(-1, 3)]); g = np.arange(m * w).reshape(m, w); q = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4); o = m * w
    e = np.r_[g[0], g[1:, -1], g[-1, -2::-1], g[-2:0:-1, 0]]; e2 = np.roll(e, -1); q = np.vstack([q, q[:, ::-1] + o, np.stack([e2, e, e + o, e2 + o], -1)]); b.f.solid(v / SC, np.vstack([q[:, :3], q[:, [0, 2, 3]]]), k / SC)

def shoe(b, x, y, s=1., turn=0.):
    """A shoe from under the hem (271, 204): tip at (x, y), a flat sole with its own edge, a broad rounded toe, the upper rising in one slope to the instep. s: size, turn: radians outwards."""
    ca, sa = math.cos(turn), math.sin(turn)
    def fn(X, Y, Z):
        u, v = X * SC - x, Y * SC - y; u, v = (u * ca + v * sa) / s, (v * ca - u * sa) / s; z = Z * SC / s; t = np.clip(v / .11, 0, 1); w = np.float32(.112) * np.sqrt(np.maximum(1 - (1 - t) ** 2.4, 1e-4)); past = np.maximum(-v, 0)
        top = np.interp(v, [0, .05, .14, .26, .40], [.050, .078, .108, .175, .25]); q = ((np.abs(u) / w) ** 2.6 + (np.maximum(z, 0) / top) ** 2.6) ** (1 / 2.6); up = (q - 1) * np.minimum(w, top) * .8 + past
        sole = np.maximum(np.maximum(np.abs(u) - w - .012, z - .034), -v - .012); return (np.minimum(up, sole) * s / SC).astype(np.float32)
    b.f.add((F(x - .2, y - .03, -.03), F(x + .2, y + .42, .28), fn), .006 / SC)

def justice(b, J, bare):
    """Dress, mantle, hair, diadem, sword and scales of Justice on the body already in the field. Lengths in metres at her size."""
    j = {k: v * SC for k, v in J.items() if np.shape(v) == (3,)}; KL, KR, AL, AR, HL, HR = j['shinL'], j['shinR'], j['footL'], j['footR'], j['thighL'], j['thighR']; SL, SR, EL, ER, WL = j['upperL'], j['upperR'], j['foreL'], j['foreR'], j['handL']
    dressed(b, J)
    if not b.ball:
        seat(b, .40, z=.80)
        # ---- the mass under the mantle (271, 237): two thighs and knees as separate round forms set wide apart, each with its own lower leg that can be followed down through 2 to 4 cm of cloth
        for H, K, A in ((HL, KL, AL + V(-.10, -.12, 0)), (HR, KR, AR)): ft(b, [H + V(0, .05, 0), (H + K) / 2, K], [.17, .155, .135], k=.05); fe(b, K + V(0, -.01, 0), .13, k=.04); ft(b, [K, (K + A) / 2, A + V(0, -.03, .06)], [.13, .115, .10], k=.05)
        fe(b, V(0, -.40, .98), (.36, .20, .12), k=.08)      # the mantle bunched round her hips
        # below the waist: one plain smooth mass, then the folds as lines on it (FOLDS), the hem, the fine dress and the shoes under it
        ft(b, [V(0, -.50, .97), V(0, -.95, .95), V(.01, -1.20, .93)], [.32, .32, .30], .06, V(0, 0, 1), k=.08); ft(b, [V(.01, -1.24, .90), V(.03, -1.34, .56), V(.04, -1.40, .28)], [.32, .30, .28], .07, V(0, -1, -.2), k=.08)      # the lap sags between the thighs and falls between the shins
        fe(b, V(-.03, -1.19, .20), (.46, .46, .44), k=.12)      # a bell over shins and insteps down to the hem
        ft(b, [V(-.42, -.62, .86), V(-.43, -.98, .66), V(-.36, -1.28, .40)], [.22, .26, .22], .07, V(-1, 0, 0), k=.08)      # beside her right leg drawn from the hip forward and down to the shin (237)
        b.f.add(slab(F(-.50, -1.10, .0), F(-.34, -.57, .84), .03 / SC), .05 / SC, disp=lambda X, Y, Z, _: (np.maximum(np.interp(Y * SC, [-1.02, -.97, -.60], [.02, .27, .40]) - Z * SC, 0) * .8 / SC).astype(np.float32))      # the mantle's end beside her right thigh, behind the sword, its lower edge rising to the back
        ft(b, [V(0, -.62, 1.09), V(0, -1.02, 1.0)], [.30, .28], .06, V(0, 0, 1), k=.06)      # the lap rises under the girdle: no gap and no cushion edge
        box = F(-.62, -1.92, 0), F(.62, -.62, 1.16); sl, (X, Y, Z) = b.f.box(*box, 0); g = b.f.d[sl]; w = (smooth(-.62, -.80, Y * SC) * smooth(1.16, 1.08, Z * SC)).astype(np.float32); b.f.d[sl] = g * (1 - w) + blur(np.clip(g, -.06, .06), max(1, round(.03 / SC / b.f.h / 1.7))) * w
        f = FOLDS['mon_justice']; relief(b, [*f['lap'], f['hem']], (-.70, -1.93, .0), (.64, -.60, 1.15)); under(b, f['hem'][0])
        sheet(b, [(-.52, -.60, .44), (-.522, -.655, .41), (-.578, -.705, .375), (-.540, -.775, .355), (-.585, -.85, .325), (-.594, -.90, .325), (-.580, -.935, .355), (-.548, -.915, .375), (-.530, -.915, .345), (-.545, -.955, .27), (-.572, -.99, .19), (-.585, -1.045, .10), (-.594, -1.09, .025), (-.590, -1.125, .055), (-.565, -1.165, .125), (-.525, -1.10, .175), (-.505, -1.03, .235), (-.515, -1.03, .30),
                  (-.555, -1.09, .355), (-.592, -1.17, .43), (-.580, -1.215, .465), (-.545, -1.15, .50), (-.515, -1.09, .47), (-.52, -1.16, .42), (-.54, -1.22, .36), (-.535, -1.23, .28), (-.50, -1.29, .17)], [(-.525, -.82, .81), (-.515, -1.12, .75)], .017)      # the mantle's end behind the sword: one thin cloth whose hem runs in S-folds down to its tip and up again to the corner before the thigh (204)
        underhem(b); shoe(b, .02, -1.94, 1.12, -.06); shoe(b, .20, -1.80, .95, .16)
        b.f.add(slab(F(.405, -.92, .02), F(.70, -.52, .84), .02 / SC), .03 / SC, sub=True)      # on her left the cloth ends under the thigh: the plain side of the cube shows behind the knee (203)
        leaf(b, .35, .12, [(-.93, 1.24), (-.90, 1.19), (-.83, 1.08), (-.75, .94), (-.67, .75), (-.57, .58), (-.46, .43), (-.35, .39), (-.02, .38), (-.02, 1.78), (-.36, 1.74), (-.60, 1.44)], .15, .06, .36)      # the mantle hangs from her left forearm and shoulder like a curtain (203)
        sheet(b, [(.40, -1.27, .01), (.47, -1.22, .01), (.43, -1.17, .01), (.485, -1.11, .01), (.43, -1.06, .01), (.49, -1.00, .01), (.44, -.95, .02), (.485, -.89, .06), (.44, -.86, .16)], [(.43, -1.06, .72), (.43, -.90, .70)], .03)      # the gathered end under her left thigh, in pleats to the block (203)
        fe(b, V(.42, -.96, .73), (.04, .07, .05), k=.07)
        b.f.add(slab(F(-.38, -.30, .78), F(.42, -.035, 1.80), .05 / SC), .10 / SC); b.f.add(slab(F(-.42, -1.14, .0), F(.42, -.80, .80), .03 / SC), .04 / SC); fe(b, V(.32, -.88, 1.11), (.08, .16, .07), k=.05)      # the mantle flat over her back; no gaps between leg and seat or under the wrist
        sheet(b, [(.47, -.30, .40), (.52, -.24, .37), (.50, -.15, .36), (.535, -.20, .31), (.52, -.10, .27), (.545, -.04, .20)], [(.47, -.30, .60), (.47, -.03, .60)])      # its corner by the pier
        # ---- the mantle on the body: over the left shoulder and arm, gathered in closed rings above the elbow and on the forearm, a thin cuff; round the belly
        fe(b, SL + V(.01, .02, -.01), (.15, .15, .10), k=.06); ft(b, [SL, EL], [.125, .115], k=.05); cu = EL + .52 * (WL - EL); ft(b, [EL, cu], [.115, .095], k=.04); ua, fa = unit(EL - SL), unit(WL - EL)
        ft(b, [V(-.31, -.40, 1.17), V(-.15, -.60, 1.18), V(.12, -.62, 1.22), V(.33, -.45, 1.28)], .17, .06, V(0, -1, 0), k=.07)
        bag = V(-.42, -.30, 1.40); fe(b, SR + V(-.03, .0, .0), (.125, .14, .115), k=.05)
        b.e(bag / SC, V(.17, .27, .36) / SC, None, .05 / SC)      # the wide sleeve of the dress: a full bag from her right arm down to z 1.05, between arm and pier, in upright pleats (237)
        arm = [([c + r * (math.cos(t) * unit(np.cross(ax, V(.3, 1, 0))) + math.sin(t) * unit(np.cross(ax, np.cross(ax, V(.3, 1, 0))))) + s_ * math.sin(t) * ax for t in np.linspace(0, 2 * math.pi, 15)], w, h)
               for c, ax, r, s_, w, h in ((EL - .09 * ua, ua, .13, .02, .026, .040), (EL + .02 * fa, fa, .125, -.02, .026, .040), (EL + .115 * fa, fa, .12, -.02, .024, .034), (cu - .015 * fa, fa, .10, 0, .018, .028))]      # the mantle in rings round her left arm, the last one its clear edge
        sl, (X, Y, Z) = b.f.box(F(-.40, -.85, 1.02), F(.42, -.25, 1.80), 0); g = b.f.d[sl]; c = [x * SC for x in (X, Y, Z)]; w = (smooth(-.40, -.32, c[0]) * smooth(.42, .30, c[0]) * smooth(1.80, 1.68, c[2]) * smooth(-.25, -.36, c[1]) * smooth(.10, .17, np.sqrt((c[0] - WL[0]) ** 2 + (c[1] - WL[1]) ** 2 + (c[2] - WL[2]) ** 2))).astype(np.float32); b.f.d[sl] = g * (1 - w) + blur(np.clip(g, -.07, .07), max(1, round(.028 / SC / b.f.h))) * w      # no girdle roll or breast edge under the mantle: the folds need one calm form
        fe(b, V(-.17, -.375, 1.665), (.115, .11, .115), k=.05)      # her right breast under the thin dress
        fe(b, b.f.hug([F(-.23, -.30, 1.88)], .004)[0] * SC, .024, k=.006)      # the clasp
        relief(b, FOLDS['mon_justice']['top'] + arm, (-.74, -.95, 1.02), (.62, -.02, 1.98), skip=(j['handR'] + V(0, -.07, 0), .17)); relief(b, FOLDS['mon_justice']['left'], (-.45, -.95, .55), (.66, .06, 1.95))
        b.f.add(slab(F(.60, -2, -.1), F(.9, .1, 1.3), .01), .03 / SC, sub=True)      # nothing wider than the block (x .605)
        if not bare: sword(b, J)
    head(b, J)

def face(b, J):
    """Her head as own forms on a plain oval, in place of the base body's (which gave a small collapsed mouth and full cheeks): brow line, lids over blank eyeballs, straight nose, closed full lips, round chin (271, 204).
    H: metres of a life-size head from the middle between the eyes, x to her left, y back, z up."""
    R = J['Rhead']; H = lambda x, y, z: J['eye'] + R @ V(x, y, z); T = lambda P, w, t=None, k=.004, **kw: b.t([H(*q) for q in P], w, t, R @ V(0, -1, 0), k, **kw); E = lambda c, r, k, **kw: b.e(H(*c), r, R, k, **kw)
    sl, X = b.f.box(J['eye'] - .19, J['eye'] + .19, 0); q = [sum((x - np.float32(e)) * np.float32(R[a, i]) for a, (x, e) in enumerate(zip(X, J['eye']))) for i in range(3)]
    u = q[2] + .135 - .55 * np.clip(q[1] + .01, 0, .1); b.f.d[sl] += (.025 * smooth(-.06, .0, u) + .08 * smooth(-.004, .014, u)).astype(np.float32); del q, X, u      # the base head goes, its neck stays
    b.t([J['nb'] + J['Rchest'] @ V(0, .0, .01), H(0, .086, -.105), H(0, .080, -.02)], [.060, .054, .05], k=.03)
    E((0, .065, .028), (.074, .098, .092), .01); E((0, .046, -.022), (.069, .078, .088), .02); E((0, .006, -.088), (.028, .036, .023), .04)
    for g in (1, -1):
        E((g * .034, .012, -.032), (.024, .032, .034), .02); E((g * .030, -.034, .001), (.0225, .031, .0175), .003, sub=True); E((g * .031, .0000, -.0010), (.0190, .0185, .0190), .001)
        T([(g * .0065, -.031, .0145), (g * .016, -.0335, .0200), (g * .034, -.0290, .0215), (g * .051, -.011, .0145)], [.0035, .0045, .0045, .003], k=.008)      # brow
        T([(g * .0135, -.0195, -.003), (g * .021, -.0240, .0070), (g * .031, -.0250, .0095), (g * .042, -.0205, .0068), (g * .0505, -.0110, -.004)], [.0020, .0036, .0038, .0036, .0024], k=.0012); T([(g * .0140, -.0195, -.004), (g * .023, -.0235, -.0095), (g * .034, -.0230, -.0105), (g * .0485, -.0115, -.0045)], [.0016, .0022, .0024, .0018], k=.0012)
        E((g * .0092, -.0375, -.0365), (.0050, .0095, .0058), .006)
    T([(0, -.0285, .019), (0, -.0345, .004), (0, -.0435, -.015), (0, -.0500, -.031)], [.0062, .0056, .0060, .0062], [.007, .008, .009, .009], k=.005); E((0, -.0495, -.0345), (.0064, .0085, .0060), .006)
    for g in (1, -1): E((g * .0064, -.0435, -.0430), (.0026, .0048, .0026), .001, sub=True)
    E((0, -.012, -.060), (.027, .024, .021), .02); T([(-.0200, -.0265, -.0615), (-.010, -.0360, -.0580), (-.0035, -.0385, -.0565), (0, -.0380, -.0575), (.0035, -.0385, -.0565), (.010, -.0360, -.0580), (.0200, -.0265, -.0615)], [.0015, .0036, .0042, .0040, .0042, .0036, .0015], k=.004)
    T([(-.0170, -.0280, -.0640), (-.009, -.0350, -.0675), (0, -.0370, -.0685), (.009, -.0350, -.0675), (.0170, -.0280, -.0640)], [.002, .0045, .0052, .0045, .002], k=.004); T([(-.0208, -.0275, -.0625), (-.011, -.0405, -.0618), (0, -.0430, -.0625), (.011, -.0405, -.0618), (.0208, -.0275, -.0625)], .0023, k=.002, sub=True); E((0, -.0400, -.0785), (.013, .0085, .0050), .006, sub=True)

def head(b, J):
    """Hair in carved waves from a centre parting back over the ears, the crescent diadem standing in it, a band hanging down behind each ear (264, 273, 204), and the blank eyes."""
    face(b, J); R = J['Rhead']; H = lambda x, y, z: J['eye'] + R @ V(x, y, z); hc = H(0, .098, .043)
    def back(X, Y, Z, _):      # the hair behind the rolls: strands combed back from the diadem to the nape
        q = [sum((x - np.float32(e)) * np.float32(R[a, i]) for a, (x, e) in enumerate(zip(X_, J['eye']))) for X_ in [(X, Y, Z)] for i in range(3)]; a = np.arctan2(q[2] - .03, np.abs(q[0])); return -.0045 * (np.abs(np.sin(7 * a + .9 * np.sin(q[1] / .0085 + 2 * a))) ** .7 - .6)
    b.e(H(0, .100, .038), (.104, .118, .086), R, .008, disp=back, m=.02)
    bare_ = b.f.d[b.f.box(hc - .17, hc + .17, 0)[0]].copy()
    for g in (1, -1):      # from the parting two rolls on either side sweep over temple and ear to the nape, the front one fuller
        for ph, w, P in ((.4, [.013, .019, .024, .026, .024, .018], [(0, -.022, .071), (.034, -.018, .064), (.064, .006, .044), (.079, .034, .012), (.078, .064, -.016), (.058, .102, -.034)]), (1.9, [.013, .019, .023, .025, .024, .018], [(0, .004, .098), (.040, .008, .090), (.074, .030, .066), (.090, .062, .032), (.086, .094, .000), (.050, .130, -.022)])):
            b.t([H(g * x, y, z) for x, y, z in P], np.array(w) - .001, k=.016, n=8)
    A_, B_ = np.array([(.002, -.030, .062), (.034, -.028, .054), (.060, -.006, .036), (.074, .024, .004), (.074, .060, -.022), (.056, .100, -.042)]), np.array([(.002, -.004, .112), (.040, .0, .106), (.078, .020, .084), (.100, .052, .048), (.098, .090, .010), (.055, .135, -.015)])
    sl, X = b.f.box(hc - .17, hc + .17, 0); d = b.f.d[sl]; on = bare_ - d; I = np.nonzero((on > .001) & (np.abs(d) < .016)); q = (np.stack([X[i].ravel()[I[i]] for i in range(3)], 1) - J['eye']) @ R; side = np.where(q[:, 0] < 0, 1., -1.); q[:, 0] = np.abs(q[:, 0])
    A_, B_ = spline(A_, 60), spline(B_, 60); E_ = B_ - A_; u = np.linspace(0, 1, len(A_)); best = np.full(len(q), 9.); U = np.zeros(len(q)); W = U.copy()      # U: along the hair from parting to nape, W: 0 at the hairline, 1 at the diadem
    for k in range(len(u)): t_ = (q - A_[k]) @ E_[k] / (E_[k] @ E_[k]); m_ = np.linalg.norm(q - A_[k] - t_.clip(-.3, 1.3)[:, None] * E_[k], axis=1); m = m_ < best; best[m], U[m], W[m] = m_[m], u[k], t_[m]
    ph = 3.9 * W + .60 * np.minimum(1, 5 * U) * (.45 + .55 * smooth(0, .4, W)) * np.sin(2 * np.pi * (3.6 * U + .12 * W) + .5 * side); r_ = np.abs(ph - np.round(ph)) * 2      # six strands swinging together, r_: 0 in the groove, 1 on the crest
    d[I] += (.0085 * ((1 - np.sin(r_ * np.pi / 2)) ** 1.15 - .3) * smooth(.001, .004, on[I]) * smooth(0, .03, U)).astype(np.float32)      # one relief on the rolls: separate locks crossed each other like worms
    def band(X, Y, Z):      # the diadem: an upright band standing in the hair behind the front waves, highest over the brow, its top edge falling straight back to nothing behind the ears (204, 203)
        q = [(X - np.float32(hc[0])) * np.float32(R[0, i]) + (Y - np.float32(hc[1])) * np.float32(R[1, i]) + (Z - np.float32(hc[2])) * np.float32(R[2, i]) for i in range(3)]
        rad = np.sqrt((q[0] / .112) ** 2 + ((q[1] - .036) / .110) ** 2); wall = np.abs(rad - 1) * .10 - .0065; return np.maximum(np.maximum(wall, q[2] - (.118 - .55 * (q[1] + .074))), -.02 - q[2]).astype(np.float32)
    b.f.add((hc - .18, hc + .18, band), .003)
    for sg in (1, -1):      # two narrow bands from behind the ears down the side of the neck onto the shoulder, lying on the skin, their broad face to the front
        P = np.array([H(sg * .070, .100, -.02), H(sg * .066, .092, -.07), J['nb'] + J['Rchest'] @ V(sg * .062, .005, .03), J['nb'] + J['Rchest'] @ V(sg * .082, -.035, -.012)]); P[1:] = b.f.hug(P[1:], .003); b.t(P, .009, .0045, nrm=b.f.grad(P), k=.004)

def sword(b, J, at=(-.555, -.645), guard=1.575, top=1.795):
    """Sword upright on the block at her right, point down, the fist on its hilt (204, 271). Of the scales: the beam held in the same fist, one pan hanging flat behind the blade on three cords, a rope looped from the guard."""
    x, y = at; b.f.add(slab(F(x - .040, y - .010, -.05), F(x + .040, y + .010, guard), .0015), .0015)      # blade, its broad face to the front
    b.f.add(slab(F(x - .17, y - .026, guard - .026), F(x + .17, y + .026, guard + .026), .002), .002)      # straight cross-guard
    b.t([F(x, y, guard), F(x, y, top - .03)], .024 / SC, k=.004); b.e(F(x, y, top), .043 / SC, None, .004)      # grip and pommel
    c = F(x - .03, y + .115, 1.27); b.f.add(disc(c, V(0, -1, 0), .178 / SC, .016 / SC, rim=.012 / SC, dish=.008 / SC), .003)      # the pan
    for a in (90, 215, 325): t = math.radians(a); b.t([c + V(math.cos(t), -.02, math.sin(t)) * (.165 / SC), F(x - .02, y + .05, guard + .03)], .0105 / SC, k=.003)      # cords
    m, u = V(x + .01, y - .05, top - .07), unit(V(.45, -.72, .36)); b.t([(m - u * .11) / SC, (m + u * .11) / SC], .018 / SC, k=.004)
    for e in (-.11, .11): b.e((m + u * e) / SC, .024 / SC, None, .003)      # the beam of the scales, through the fist, a knob at each end
    b.t([F(x - .15, y, guard - .01), F(x - .185, y + .03, 1.36), F(x - .17, y + .07, 1.10), F(x - .10, y + .10, .97), F(x - .02, y + .11, 1.09)], .017 / SC, k=.004, n=8)      # rope

DRESS = dict(mon_justice=justice); MARK = dict(mon_justice=dict(guard=V(-.555, -.645, 1.575), pan=V(-.585, -.53, 1.27)))      # more landmarks for the overlays

def figure(name, h, crop=None, bare=False, like=None, fine=None):
    b = figures.Sculpt(LO, HI, h, SC, crop); J = body_into(b, name, f"{round(h * 1e4)}{'b' if crop else ''}"); b.J = J; b.plain = b.fish = (np.zeros((0, 3)), np.zeros((0, 4), int)); b.fold = (0., 0., 0.)
    b.head = (J['eye'] + J['Rhead'] @ V(0, .075, .03), BALL / SC)      # the ball that holds head, hair and diadem
    DRESS[name](b, J, bare); clip(b)
    if crop is None and fine: c, r = b.head; v, q = figure(name, fine, (*(c * SC), 2 * r * SC), bare, b).mesh(); b.hole = (c, r); b.extra.append((v / SC, q))
    b.land = {k: J[k] * SC for k in ('eye', 'tip', 'men', 'upperL', 'upperR', 'foreL', 'foreR', 'handL', 'handR', 'shinL', 'shinR', 'footL', 'footR', 'toeR')}; b.land.update(MARK.get(name, {}))
    b.land.update(kneeL=b.land['shinL'] + V(0, -.13, .10), kneeR=b.land['shinR'] + V(0, -.13, .10), diadem=(J['eye'] + J['Rhead'] @ V(0, .098 - .092, .043 + .108)) * SC); return b

def mon_justice(h=.007):
    """What sculpt.run bakes: the clay as one closed skin; needs no body field."""
    m = clay_all(h); return types.SimpleNamespace(parts=lambda low=False: [m], extra=[], marks={}, fold=(0., 0., 0.), views={}, face=lambda P: head_points('mon_justice', P))

def sister(name):
    import importlib; return importlib.import_module(SISTER[name])
def _of(name):
    def make(h=.007): m = sister(name).clay_all(); return types.SimpleNamespace(parts=lambda low=False: [m], extra=[], marks={}, fold=(0., 0., 0.), views={}, face=lambda P: head_points(name, P))
    return make
mon_fortitude, mon_prudence, mon_temperance = (_of(n) for n in SISTER)

# ---------------------------------------------------------------- clay pictures without Blender
def camera(p, W, H):
    """parts/monument/measure/camfit.cam: centre, right, up, forward, focal length, principal point."""
    az, d, hc, yaw, pitch, roll, lf, ox, oy, la = p; C = np.array([d * np.sin(az), -d * np.cos(az), hc]); th = az + yaw; fh = np.array([-np.sin(th), np.cos(th), 0.]); rt = np.array([np.cos(th), np.sin(th), 0.]); zz = np.array([0, 0, 1.])
    fw = np.cos(pitch) * fh + np.sin(pitch) * zz; up = -np.sin(pitch) * fh + np.cos(pitch) * zz; return C, np.cos(roll) * rt + np.sin(roll) * up, -np.sin(roll) * rt + np.cos(roll) * up, fw, np.exp(lf), W / 2 + ox, H / 2 + oy, np.exp(lf + la)
def aimed(eye, at, f, W, H):
    """A camera at eye looking at `at` (her frame), focal length f px."""
    eye, at = np.asarray(eye, float), np.asarray(at, float); fw = unit(at - eye); rt = unit(np.cross(fw, V(0, 0, 1))); return eye, rt, np.cross(rt, fw), fw, f, W / 2, H / 2, f
def to_world(name, p): o, t = ORIGIN[name]; a = math.radians(t); return np.atleast_2d(p) @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]).T + o
def pix(c, P): C, rt, up, fw, f, cx, cy, fy = c; q = np.atleast_2d(P) - C; z = q @ fw; return np.stack([cx + f * (q @ rt) / z, cy - fy * (q @ up) / z, z], 1)

SUN = {'271': (.25, -.25, .93), '204': (.55, -.55, .63), '203': (.55, -.55, .63), '237': (.55, -.55, .63)}      # light of each photo for its clay picture, monument frame: 271 overcast from above, the others morning sun on her front
def views(name):
    """name: (camera, the points it sees as (her frame -> its frame), pixel box, scale of the picture). Photo views show the photo's own pixels box, so a picture lies exactly over a crop of the photo."""
    cams = json.loads((HERE.parent / 'monument/measure/cams.json').read_text()); w = lambda p: to_world(name, p); s = lambda p: np.atleast_2d(p)
    return {'204': (camera(cams['204'], 1920, 1444), w, (1290, 620, 1850, 1200), 2.), '203': (camera(cams['203'], 1920, 1393), w, (0, 520, 560, 1100), 2.), '271': (camera(CAM271, 1920, 2560), w, (0, 0, 1920, 2560), .5), '237': (camera(cams['237'], 1920, 2880), w, (1170, 2215, 1450, 2520), 4.),
            'eye4': (aimed((.6, -5.8, -.5), (0, -.9, 1.22), 2000, 1280, 960), s, (0, 0, 1280, 960), 1.), 'side': (aimed((-7, -1.0, 1.2), (0, -.9, 1.2), 2600, 1000, 1200), s, (0, 0, 1000, 1200), 1.),
            'left': (aimed((7, -1.0, 1.2), (0, -.9, 1.2), 2600, 1000, 1200), s, (0, 0, 1000, 1200), 1.), 'face': (aimed((.5, -3.2, 1.6), (0, -.42, 2.22), 5200, 1000, 1000), s, (0, 0, 1000, 1000), 1.),
            'top': (aimed((0, -1.2, 9), (0, -.9, 1), 3000, 1000, 1000), s, (0, 0, 1000, 1000), 1.)}

def draw(v, q, c, box, k, sun=(-.45, -.55, .7)):
    """Grey picture of a quad mesh through camera c (points scattered over the faces, the nearest per pixel wins; hollows darkened). uint8 RGBA, clear where nothing is.
    Memory: triangles outside the picture are dropped first and points are made 1.5 million at a time (scattering over every triangle, seen or not, once took 14 GB)."""
    T = v[np.vstack([q[:, :3], q[:, [0, 2, 3]]])].astype(np.float32); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-14; T, n = T[ok], n[ok] / ln[ok, None]
    x0, y0, x1, y1 = box; w, h = round((x1 - x0) * k), round((y1 - y0) * k); p = pix(c, T.reshape(-1, 3).astype(float)).reshape(-1, 3, 3); p[..., :2] = (p[..., :2] - (x0, y0)) * k; lo, hi = p.min(1), p.max(1)
    keep = ((n * (np.asarray(c[0], np.float32) - T.mean(1))).sum(1) > 0) & (lo[:, 2] > .1) & (hi[:, 0] >= 0) & (lo[:, 0] < w) & (hi[:, 1] >= 0) & (lo[:, 1] < h); n, p = n[keep], p[keep].astype(np.float32); del T
    e = p[:, :, :2]; area = np.abs((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])) / 2; cnt = np.minimum(np.ceil(area * 4 + 3), 20000).astype(int)
    r = np.random.default_rng(1); Z = np.full(w * h, np.inf, np.float32); who = np.full(w * h, -1, np.int32); order = np.cumsum(cnt); at = 0
    while at < len(cnt):
        end = max(at + 1, int(np.searchsorted(order, (order[at - 1] if at else 0) + 1.5e6))); i = np.repeat(np.arange(at, end, dtype=np.int32), cnt[at:end]); a, bb = r.random((2, len(i)), np.float32); fl = a + bb > 1; a[fl], bb[fl] = 1 - a[fl], 1 - bb[fl]
        s = p[i, 0] + (p[i, 1] - p[i, 0]) * a[:, None] + (p[i, 2] - p[i, 0]) * bb[:, None]; x, y = s[:, 0].astype(np.int32), s[:, 1].astype(np.int32); g = (x >= 0) & (x < w) & (y >= 0) & (y < h); cell = y[g] * w + x[g]; dep = s[g, 2]; i = i[g]
        o = np.lexsort((dep, cell)); cell, dep, i = cell[o], dep[o], i[o]; f = np.r_[True, cell[1:] != cell[:-1]] if len(cell) else np.zeros(0, bool); cell, dep, i = cell[f], dep[f], i[f]; m = dep < Z[cell]; Z[cell[m]] = dep[m]; who[cell[m]] = i[m]; at = end
    sun = unit(sun); got = who >= 0; lit = np.zeros(w * h, np.float32); lit[got] = .34 + .14 * n[who[got], 2] + .58 * np.clip(n[who[got]] @ sun, 0, 1); Z = np.where(got, Z, 0).reshape(h, w); lit = lit.reshape(h, w); got = got.reshape(h, w)
    nb = [np.roll(got, s_, (0, 1)) for s_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]; cn = sum(x.astype(np.int8) for x in nb); fill = ~got & (cn >= 3)      # pinholes between the points take their neighbours' mean
    for A in (Z, lit): A[fill] = (sum(np.roll(A, s_, (0, 1)) for s_ in ((1, 0), (-1, 0), (0, 1), (0, -1))) / np.maximum(cn, 1))[fill]
    got = got | fill; Zf = np.where(got, Z, Z[got].max() if got.any() else 1); hol = np.zeros_like(Zf)
    for st in (2, 5, 11): hol += np.clip(Zf - sum(np.roll(Zf, (da * st, db * st), (0, 1)) for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1))) / 4, -.01, .05)      # cheap dark in hollows
    im = np.zeros((h, w, 4), np.uint8); im[..., :3] = (np.clip(lit * np.clip(1 - 7 * hol, .3, 1.1), 0, 1) ** (1 / 1.7) * 235)[..., None] * got[..., None]; im[..., 3] = 255 * got; return im

def png(path, a):
    raw = b''.join(b'\x00' + r.tobytes() for r in a); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    pathlib.Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', a.shape[1], a.shape[0], 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))

def look(name, h, ball, want):
    """Clay pictures of the whole figure at voxel h, or (ball) of the head's ball alone at that voxel: one of the two per run keeps a run under 1 GB."""
    if name == 'mon_justice':      # the new way: no body field, no landmarks
        v, q = woman_head(h=h) if ball else clay_all(h)
        for key in want or (['face'] if ball else ['271', '204']): c, T, box, k = views(name)[key]; png(LOOK / f'{name}_{key}.png', draw(T(v), q, c, box, k, **({'sun': SUN[key]} if key in SUN else {})))
        return print('BOX', v.min(0).round(3), v.max(0).round(3), len(q), 'quads')
    if ball: z = np.load(LOOK / f'body_{name}_{round(h * 1e4)}b.npz'); c = z['J_eye'] + z['J_Rhead'] @ V(0, .075, .03); b = figure(name, h, (*(c * SC), 2 * BALL))
    else: b = figure(name, h)
    v, q = figures.join(b.parts()); LOOK.mkdir(parents=True, exist_ok=True); V_ = views(name); marks = {}; land = b.land; del b
    print('BOX', v.min(0).round(3), v.max(0).round(3), len(q), 'quads'); print('LAND', {k: p.round(3).tolist() for k, p in land.items()})
    for key in want or [k for k in V_ if (k == 'face') == ball]:
        c, T, box, k = V_[key]; png(LOOK / f'{name}_{key}.png', draw(T(v), q, c, box, k, **({'sun': SUN[key]} if key in SUN else {}))); marks[key] = {m: pix(c, T(p))[0, :2].round(1).tolist() for m, p in land.items()}
    if not ball: (LOOK / f'{name}_marks.json').write_text(json.dumps(dict(marks=marks, land={k: p.tolist() for k, p in land.items()})))

# ---------------------------------------------------------------- stone
def texels(name, R):
    """Where every texel of the figure's texture lies: its points (n, 3; metres, her frame) and their rows and columns in the R x R sheet, three texels past the seams too. From the mesh being baked, or from cache/<name>.npz."""
    if BLENDER and 'lo' in bpy.data.objects:
        me = bpy.data.objects['lo'].data; v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); i = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', i); u = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers[0].uv.foreach_get('vector', u); T, U = v.reshape(-1, 3)[i].reshape(-1, 3, 3), u.reshape(-1, 3, 2)      # the low mesh is all triangles
    else: d = np.load(HERE / f'cache/{name}.npz'); T, U = d['v'][d['f']], d['uv'].reshape(-1, 3, 2)
    P = np.zeros((R, R, 3), 'f4'); best = np.full((R, R), 9., 'f4'); q = np.stack([U[..., 0] * R - .5, (1 - U[..., 1]) * R - .5], -1)
    for t, p in zip(T, q):
        x0, y0 = np.maximum(p.min(0) - 3, 0).astype(int); x1, y1 = np.minimum(p.max(0) + 4, R - 1).astype(int); e1, e2 = p[1] - p[0], p[2] - p[0]; dt = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(dt) < 1e-6: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) - p[0, 0], np.arange(y0, y1 + 1) - p[0, 1]); a = (X * e2[1] - Y * e2[0]) / dt; b = (Y * e1[0] - X * e1[1]) / dt; out = np.maximum(np.maximum(-a, -b), a + b - 1) * math.sqrt(abs(dt)); m = (out < 3) & (out < best[y0:y1 + 1, x0:x1 + 1])
        P[y0:y1 + 1, x0:x1 + 1][m] = (t[0] + a[..., None] * (t[1] - t[0]) + b[..., None] * (t[2] - t[0]))[m]; best[y0:y1 + 1, x0:x1 + 1][m] = np.maximum(out[m], 0)
    k = np.nonzero(best < 9); return P[k], k

def noise(P, f, seed):
    """Smooth noise at points P, about -1 to 1; f: how many bumps per metre along x, y, z."""
    q = P * np.asarray(f, 'f4') + 100.; i = np.floor(q).astype(np.int32); t = q - i; t = t * t * (3 - 2 * t); tab = np.random.default_rng(seed).uniform(-1, 1, 65536).astype('f4'); r = np.zeros(len(P), 'f4')
    for c in np.ndindex(2, 2, 2): h = (i[:, 0] + c[0]) * 73856093 ^ (i[:, 1] + c[1]) * 19349663 ^ (i[:, 2] + c[2]) * 83492791; r += tab[(h ^ h >> 15) & 65535] * np.prod(np.where(c, t, 1 - t), 1)
    return r * 1.6

def runs(P, src, cell=.02, keep=.955):
    """How much dirty water runs over each point: what the sheltered places above it (src, 0 to 1) let go, straight down and weaker with every cell of 2 cm."""
    lo = P.min(0) - 2 * cell; i = ((P - lo) / cell).astype(int); n = i.max(0) + 3; V = np.zeros(n, 'f4'); np.maximum.at(V, tuple(i.T), src)
    for z in range(n[2] - 2, -1, -1):
        a = V[:, :, z + 1] * keep; w = a.copy()      # the wall below may stand a cell further out or in
        for ax in (0, 1):
            for s in (1, -1): w = np.maximum(w, np.roll(a, s, ax) * .96)
        V[:, :, z] = np.maximum(V[:, :, z], w)
    f = (P - lo) / cell - .5; i = np.floor(f).astype(int); f = (f - i).astype('f4'); r = np.zeros(len(P), 'f4')
    for c in np.ndindex(2, 2, 2): r += V[tuple((i + c).T)] * np.prod(np.where(c, f, 1 - f), 1)
    return r

def patina(name, ao, mid, line, e60, e130, up, n1, n2, st, n3, st2, z, x, y, fold):
    """Weathered lioz, the stone of her seat (masks as tex.patina gets them: occlusion within 30, 7 and 1.8 cm, fine noises, slope, ...). Painted sRGB at 10, 50, 90 percent like the block's sides: (100,95,88) (188,184,179) (202,199,194).
    Dirt follows water and shelter: it sits in hollows and under edges, and runs from there straight down in streaks (runs); rain keeps open tops pale. Thin wavy veins of uneven direction and strength. In the face a soft shade where the chisel lines are (271)."""
    P, at = texels(name, ao.shape[0]); ss = lambda a, b, q: np.clip((q - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((q - a) / (b - a), 0, 1)); C = lambda *c: np.array(c, 'f4'); N = lambda f, s: noise(P, f, s)
    ao, mid, line, up = (m[at] for m in (ao, mid, line, up)); grain = np.clip((e130[at] - .5) / .14, -2.5, 2.5); fleck = np.clip((e60[at] - .5) / .14, -2.5, 2.5); big, m14, sm = N((2.2,) * 3, 1), N((7,) * 3, 2), N((23,) * 3, 3)
    col = C(.590, .570, .539) * (1 + .05 * big + .05 * m14 + .035 * sm + .035 * grain)[:, None]; col *= 1 + C(.02, 0, -.03) * m14[:, None]
    e = head_points(name, P); head = (e[:, 2] > -.13) & (np.abs(e[:, 0]) < .12) & (e[:, 1] < .2); soft = np.where(head & (e[:, 1] < .035), .72 - .60 * np.exp(-((np.abs(e[:, 0]) - .0297) / .015) ** 4 - ((e[:, 2] - .001) / .0070) ** 4), 1.)      # the face stays readable: less dirt (least on the eyeballs), hardly a vein, its own shade below
    # veins: where a noise stretched along one slanting plane crosses zero: thin, nearly parallel, no curls
    q = P.copy(); q[:, 2] += .42 * P[:, 0] + .30 * P[:, 1] + .012 * m14; vein = np.zeros(len(P), 'f4')
    for f, wd, s, a in (((3, 3, 15), .022, 11, .42), ((6, 6, 24), .026, 12, .38), ((13, 13, 34), .034, 13, .30)): vein = np.maximum(vein, a * ss(wd, wd * .25, np.abs(noise(q, f, s))) * ss(-.1, .8, N((4, 4, 6), s + 20)))
    col *= 1 - (vein * np.where(soft < 1, .35, 1))[:, None] * C(.92, 1, 1.06)
    # shelter: hollows and undersides; what they hold runs down
    under = ss(.45, .15, up); steep = ss(.93, .70, up); hollow = np.clip(.50 * ss(.60, .20, ao) + .80 * ss(.68, .28, mid) + .35 * ss(.75, .35, line) + .40 * under * ss(.95, .6, ao), 0, 1); rag = .55 * m14 + .60 * sm + .45 * N((60,) * 3, 4) + .20 * grain      # rag: the edge of the crust is torn, not shaded
    x_ = P[:, 0] + .03 + .05 * big; lap = np.exp(-(x_ / .17) ** 2) * ss(-1.00, -1.12, P[:, 1]) * ss(.18, .55, P[:, 2]) * ss(1.10, .98, P[:, 2])      # rain stands in the lap and spills down the middle of the cloth between the knees
    run = runs(P, np.maximum(ss(.18, .62, hollow), .8 * lap)); s1 = .6 * N((55, 55, 1.6), 31) + .5 * N((24, 24, 1.1), 32) + .25 * N((110, 110, 5), 33) + .35 * m14; streak = run * steep * ss(-.20, .65, s1)
    open_ = ss(.55, .80, mid); crust = ss(.56, .88, hollow + .34 * rag + .06 * run) * (1 - .9 * open_); bloom = lap * ss(-.55, .55, .5 * rag + .6 * s1 + .2 * big + .25) * ss(-.9, .7, .8 * fleck + .5 * grain + .6 * N((150,) * 3, 41))
    film = np.clip(.40 * ss(.80, .35, ao) + .52 * ss(.12, .62, hollow + .15 * rag) + .16 * ss(.95, .65, mid) + .10 * ss(.9, .6, line) + .60 * streak * (1 - .4 * open_) + .42 * bloom + .10 * ss(.1, 1., big + .5 * m14), 0, .9); wash = ss(.70, .92, up) * ss(.55, .9, ao)
    if name == 'mon_justice': film = np.maximum(film, ss(.078, .084, np.hypot(e[:, 0], e[:, 2] - .015)) * ss(-.02, .02, e[:, 2]) * ss(.10, .08, e[:, 1]) * np.clip(.42 + .30 * rag, 0, .8))      # her diadem is stained grey all over (264)
    col *= (1 + .07 * wash * (1 - film))[:, None]; col = col * (1 - (film * soft)[:, None] * C(.50, .54, .60)); dirt = crust; k = (crust * soft * .92)[:, None]; col = col * (1 - k) + C(.058, .049, .038) * (1 + .25 * grain)[:, None] * k
    speck = ss(1.0, 1.6, fleck + .5 * grain + .5 * sm) * (.30 + .70 * ss(.15, .6, film + dirt)) * soft; col = col * (1 - .60 * speck[:, None])      # black crust in specks
    g = lambda cx, cz, rx, rz, a: a * np.exp(-((np.abs(e[:, 0]) - cx) / rx) ** 2 - ((e[:, 2] - cz) / rz) ** 2)
    shade = np.maximum.reduce([g(.030, .0185, .019, .0036, .22), g(.0135, .004, .004, .009, .38), g(.0297, .0098, .015, .0010, .25), g(.0118, -.020, .0030, .014, .20), g(.0165, -.0385, .0022, .006, .34), g(.0060, -.0450, .0055, .0026, .62),
                               g(0, -.0662, .0230, .0013, .62), g(.0250, -.0680, .0025, .0025, .25), g(0, -.0850, .012, .0045, .28), g(0, -.052, .004, .005, .12)]) * (e[:, 1] < .02) * (up < .93); shade -= g(.0297, -.001, .013, .0050, .10) * (shade < .3)
    col *= 1 - shade[:, None] * C(.92, .96, 1.); c = np.full((*e60.shape, 3), .45, 'f4'); c[at] = col; r = np.full(e60.shape, .84, 'f4'); r[at] = np.clip(.84 + .02 * grain + .04 * dirt - .03 * wash, .78, .92)
    p = np.percentile(np.where(c[at] <= .0031308, c[at] * 12.92, 1.055 * np.maximum(c[at], 1e-9) ** (1 / 2.4) - .055) * 255, (10, 50, 90), axis=0); print('painted sRGB at 10, 50, 90 percent', p.round().astype(int).tolist(), flush=True); return np.clip(c, 0, 1), r, np.zeros_like(r)

def head_points(name, P):
    """P (her frame, metres) as greek_face() counts, but in: metres of a life-size head from between the eyes, x to her left, y back, z up."""
    if name == 'mon_justice': return (held(P - EYE, TURN, NOD, True) / SC).astype('f4')
    m = sister(name); return (held(P - m.EYE, getattr(m, 'TURN', 0), getattr(m, 'NOD', 0), True) / getattr(m, 'FACE', 1) / SC).astype('f4')

def repaint(name):
    """Paint again without Blender and without the queue, from the masks of the last bake (cache/masks/, as sculpt.paint hands them over): writes tex/<name>.webp and tex/<name>_orm.webp as geo.save_tex does. Then only the pictures need a job."""
    import OpenImageIO as oiio
    m = np.load(HERE / 'cache/masks' / f'{name}.npz'); ch = lambda k: [m[k][..., i].astype('f4') / 255 for i in range(3)]; o, a = ch('o'), ch('a'); col, rough, metal = patina(name, *o, *a, *[None] * 8, (0, 0, 0)); del o, a
    def save(nm, a, q):
        b = np.ascontiguousarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); spec = oiio.ImageSpec(b.shape[1], b.shape[0], b.shape[2], 'uint8'); spec.attribute('Compression', f'webp:{q}'); o = oiio.ImageOutput.create(str(HERE / 'tex' / f'{nm}.webp')); assert o and o.open(str(HERE / 'tex' / f'{nm}.webp'), spec), oiio.geterror(); o.write_image(b); o.close()
    save(name, np.where(col <= .0031308, col * 12.92, 1.055 * np.maximum(col, 1e-9) ** (1 / 2.4) - .055), 78); save(name + '_orm', np.stack([np.ones_like(rough), rough, metal], -1), 74); print('painted', name, 'mean linear colour', col.mean((0, 1)).round(3))

# ---------------------------------------------------------------- test scene
FOOT = .23      # the foot of the marble base above the square (WOMEN.md: origin z 2.205 = 0.23 + 1.975)
STANDIN = [((-.605, -1.95, -.185), (.605, 0, 0)), ((-.45, 0, -.185), (.45, 1.37, 2.065)), ((-.40, .0, 2.065), (.40, .30, 2.33)), ((-.24, .0, 2.33), (.24, .30, 2.575)),      # seat block, pier, its scroll top (WOMEN.md)
           ((-1.9, .75, -.185), (1.9, 3.3, 2.03)), ((-1.0, -2.2, -1.975), (1.0, 3.3, -.185)), ((-2.6, -2.9, -2.205), (2.6, 3.3, -1.975))]      # roughly: pedestal behind the pier, marble base, apron
SHOTS = dict(eye4='--pos=6.837,-5.989,1.7 --look=2.948,-2.948,3.32 --mm 85 --res 1280x1280 --ev 1', p204='--pos=0.712,-13.492,1.789 --look=2.913,-2.913,3.355 --mm 140 --res 1280x1326',      # 4 m in front at eye height (her front is in shade at the layout's hour); from where 204 was taken
             p271='--pos=5.918,-7.301,1.68 --look=3.277,-3.342,3.213 --mm 87 --res 960x1280 --ev 1', square='--pos=3.0,-40.0,1.7 --look=2.948,-2.948,3.205 --mm 135 --res 1280x853')      # from where 271 was taken; across the square from the south
def shots(name):
    """Justice's four pictures, turned round the monument to the corner where this woman sits; one stop more where the front is in shade."""
    a = math.radians(ORIGIN[name][1] - 45); c, s = math.cos(a), math.sin(a); out = {}
    for k, v in SHOTS.items():
        w = v.replace('--pos=', '').replace('--look=', '').split(); p, q = ([*map(float, x.split(','))] for x in w[:2]); f = lambda x: f'{x[0] * c - x[1] * s:.3f},{x[0] * s + x[1] * c:.3f},{x[2]}'; rest = w[2:]
        if name in ('mon_fortitude',) and '--ev' in rest: rest = rest[:rest.index('--ev')]
        out[k] = [f'--pos={f(p)}', f'--look={f(q)}', *rest]
    return out
def test():
    """parts/statues/test_women/part.blend: each finished woman on a plain stand-in of block and pier at her real place (for tools/render.py --parts statues/test_women)."""
    import geo
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('statues_test_women'); bpy.context.scene.collection.children.link(coll); stone = geo.material('standin', color=(.56, .55, .54), rough=.9)
    Fq = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for name, (o, t) in ORIGIN.items():
        if not (geo.CACHE / f'{name}.npz').exists(): continue
        d = np.load(geo.CACHE / f'{name}.npz'); me = geo.mesh(name, [dict(v=d['v'], f=d['f'], uv=d['uv'])], sharp=180); me.materials.append(geo.material(name, *(geo.load_tex(name + x, not x) for x in ('', '_n', '_orm')))); loc = (o[0], o[1], o[2] + FOOT)
        geo.obj(name, me, coll, loc=loc, rot=math.radians(t))
        for i, (lo, hi) in enumerate(STANDIN): c = np.array([(x, y, z) for z in (lo[2], hi[2]) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))], 'f4'); geo.obj(f'{name}_standin{i}', geo.mesh(f'{name}_standin{i}', [dict(v=c, f=Fq, uv=np.zeros((6, 4, 2)))]), coll, stone, loc, math.radians(t))
    (HERE / 'test_women').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'test_women' / 'part.blend'), relative_remap=True)

# ---------------------------------------------------------------- second way (clay round 2, NOTES-women.md): a plain mass inside the outlines of two photos,
# then folds cut LAST, on the mesh, as lines traced in photo pixels and laid on the mass in space ("Folds in space"). Everything here is in metres at her size.
EYE271 = [-0.2164, -8.3795, -1.6976, 0.0302, 0.3628, -0.0318, 9.1551]      # camera of 271 (1920 x 2560) in her frame, solved free on block corners, pier corner, head and guard: 1 to 11 px at the block, about 5 cm at the head
def cam271(p=EYE271):
    C = np.array(p[:3]); yaw, pit, rol, lf = p[3:]; fw = V(np.sin(yaw) * np.cos(pit), np.cos(yaw) * np.cos(pit), np.sin(pit)); rt = V(np.cos(yaw), -np.sin(yaw), 0); up = np.cross(rt, fw); f = np.exp(lf)
    return C, np.cos(rol) * rt + np.sin(rol) * up, -np.sin(rol) * rt + np.cos(rol) * up, fw, f, 960., 1280., f
def eyes(name='mon_justice'):
    """Cameras in her own frame: 271 as solved above, 204 and 203 from the monument's file turned into it."""
    cams = json.loads((HERE.parent / 'monument/measure/cams.json').read_text()); o, t = ORIGIN[name]; a = math.radians(t); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    own = lambda c: ((c[0] - np.array(o)) @ R, c[1] @ R, c[2] @ R, c[3] @ R) + tuple(c[4:]); return {'271': cam271(), '204': own(camera(cams['204'], 1920, 1444)), '203': own(camera(cams['203'], 1920, 1393))}

def bilinear(A, x, y):
    x, y = np.clip(x, 0, A.shape[1] - 1.001), np.clip(y, 0, A.shape[0] - 1.001); i, j = x.astype(int), y.astype(int); a, b = x - i, y - j; return (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b

def outline(f, c, poly, r=.03, step=8, pad=700):
    """Cuts the field f to an outline drawn in the pixels of camera c, the edge rounded by about r metres."""
    P = np.array(poly, float); x0, y0 = P.min(0) - pad; w, h = ((P.max(0) - P.min(0) + 2 * pad) / step).astype(int) + 1; x, y = np.meshgrid(x0 + step * np.arange(w), y0 + step * np.arange(h)); d = np.full(x.shape, 1e9); ins = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
        e = (bx - ax, by - ay); u = np.clip(((x - ax) * e[0] + (y - ay) * e[1]) / (e[0] ** 2 + e[1] ** 2 + 1e-9), 0, 1); d = np.minimum(d, np.hypot(x - ax - u * e[0], y - ay - u * e[1]))
        if ay != by: ins ^= ((ay > y) != (by > y)) & (x < e[0] * (y - ay) / e[1] + ax)
    d = np.where(ins, -d, d).astype(np.float32)
    for i in range(0, f.n[0], 24):      # in slices: memory
        X = np.stack([a.ravel() for a in np.meshgrid(f.ax[0][i:i + 24], f.ax[1], f.ax[2], indexing='ij')], 1); p = pix(c, X); e = (bilinear(d, (p[:, 0] - x0) / step, (p[:, 1] - y0) / step) * p[:, 2] / c[4]).reshape(-1, f.n[1], f.n[2]).astype(np.float32); a = f.d[i:i + 24]
        t = np.maximum(r - np.abs(a - e), 0) / r; f.d[i:i + 24] = np.maximum(a, e) + t * t * r / 4

def finer(v, q):
    """Every quad in four."""
    e = np.sort(np.stack([q, np.roll(q, -1, 1)], -1).reshape(-1, 2), 1); k = e[:, 0].astype(np.int64) * len(v) + e[:, 1]; _, first, inv = np.unique(k, return_index=True, return_inverse=True); m = v[e[first]].mean(1); E = inv.reshape(-1, 4) + len(v); c = np.arange(len(q)) + len(v) + len(m)
    return np.vstack([v, m, v[q].mean(1)]), np.vstack([np.stack([q[:, i], E[:, i], c, E[:, i - 1]], 1) for i in range(4)])

def normals(v, q, soft=0):
    n = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]]); add = lambda F_: np.stack([sum(np.bincount(q[:, i], F_[:, k], len(v)) for i in range(4)) for k in range(3)], 1); N = add(n)
    for _ in range(soft): N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; N = add(N[q].mean(1))
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)

def unit3(a): return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-12)

# outlines, clockwise, in photo pixels: 271 the body with her left hand's knee (loose behind sword and pan), 204 the front and the hanging end (loose at the back, where the pier is)
OUT271 = [(700, 560), (985, 560), (992, 680), (1017, 668), (1100, 690), (1200, 712), (1236, 745), (1300, 800), (1322, 893), (1412, 952), (1462, 1000), (1522, 1080), (1560, 1150), (1590, 1250), (1622, 1330), (1620, 1420), (1602, 1500), (1580, 1610), (1550, 1710), (1512, 1800), (1518, 1900), (1526, 2010), (1548, 2080), (1578, 2160), (1606, 2264),
          (1690, 2950), (350, 2950), (350, 2290), (345, 2190), (340, 2110), (344, 2010), (352, 1880), (360, 1760), (368, 1668), (376, 1655), (366, 1600), (370, 1540), (385, 1450), (412, 1390), (452, 1330), (480, 1290), (440, 1240), (330, 1200), (300, 900), (420, 740), (560, 690), (660, 676), (700, 640)]
OUT204 = [(1300, 600), (1468, 600), (1466, 762), (1474, 780), (1492, 783), (1506, 797), (1508, 815), (1524, 838), (1546, 858), (1568, 864), (1582, 874), (1604, 884), (1640, 905), (1668, 925), (1692, 943), (1703, 958), (1707, 980), (1706, 1050), (1712, 1080), (1732, 1100), (1745, 1112), (1745, 1290), (1600, 1290), (1522, 1200), (1520, 1156), (1505, 1130), (1500, 1102), (1450, 1098), (1436, 1078), (1415, 1050), (1406, 1010), (1412, 996), (1396, 990), (1340, 990), (1300, 990)]

def mass(h=.010):
    """Her plain clothed form, calm everywhere, with the outlines of 271 and 204; knees level, a shallow bowl between them. Without head, hands, feet, sword."""
    from sdf import Field
    f = Field((-.80, -2.0, -.03), (.80, .05, 2.02), h); t = lambda P, w, th=None, n=None, k=.06: f.add(tube(P, w, th, n), k); e = lambda c, r, k=.08, R=None: f.add(ell(c, r, R), k)
    f.add(slab(V(-.46, -1.0, -.03), V(.44, .03, .82), .03), .03); f.add(slab(V(-.36, -.30, .75), V(.36, .03, 1.80), .08), .10)
    f.add(slab(V(-.42, -.28, .72), V(.42, .03, 1.02), .03), .05); e((0, -.29, 1.62), (.335, .215, .36)); e((0, -.42, 1.20), (.38, .37, .32), .16); e((-.15, -.43, 1.66), (.125, .115, .125), .08); e((.15, -.42, 1.64), (.14, .12, .15), .12)      # chest, belly, breasts
    t([(.02, -.38, 1.62), (0, -.46, 1.40), (-.02, -.58, 1.10), (.02, -.74, .93)], [.27, .30, .33, .36], [.12, .16, .19, .16], V(0, -1, .2), .14)      # the mantle hangs from the breasts to the lap: no waist under it
    for g in (1, -1): e((g * .285, -.25, 1.745), (.135, .145, .125), .10)
    t([(-.02, -.20, 1.80), (-.03, -.25, 1.95), (-.04, -.30, 2.10)], [.13, .088, .086], k=.09)      # neck
    t([(.31, -.27, 1.72), (.46, -.42, 1.47), (.50, -.62, 1.385)], [.125, .135, .125]); t([(.50, -.60, 1.385), (.485, -.76, 1.375), (.468, -.875, 1.345)], [.125, .122, .112])      # her left sleeve
    t([(-.31, -.25, 1.73), (-.47, -.28, 1.50), (-.52, -.45, 1.50)], [.125, .125, .10]); e((-.45, -.23, 1.45), (.175, .235, .40), .12)      # her right sleeve, a full bag
    for x0, x1 in ((-.17, -.265), (.20, .41)): t([(x0, -.42, 1.00), ((x0 + x1) / 2, -.85, .985), (x1, -1.22, .885)], [.18, .175, .145], k=.08); e((x1, -1.25, .885), (.150, .150, .145), .05)
    t([(-.265, -1.24, .88), (-.20, -1.36, .55), (-.10, -1.40, .20)], [.15, .15, .15]); t([(.41, -1.24, .88), (.35, -1.28, .55), (.30, -1.33, .20)], [.145, .15, .17])      # shins
    t([(.06, -.55, .97), (.06, -1.00, .93), (.06, -1.26, .80), (.06, -1.36, .55), (.05, -1.42, .25)], [.26, .26, .26, .26, .30], .10, V(0, -.7, .7), .10)      # the cloth stretched between them
    e((-.02, -1.20, .13), (.55, .50, .40), .12); t([(-.38, -.62, .92), (-.40, -.95, .70), (-.36, -1.22, .42)], [.20, .28, .28], .12, V(-1, 0, 0), .08); f.add(slab(V(-.50, -1.10, -.03), V(-.34, -.60, .86), .05), .06)      # hem, side of the right thigh, hanging end
    e((.36, -.95, .45), (.17, .33, .55), .08); e((.36, -.52, .40), (.175, .60, .52), .16); e((.40, -.66, 1.13), (.13, .26, .20), .12)      # one calm side from knee to seat; the sleeve's cloth rests on the thigh
    f.add(ell(V(.05, -1.505, .80), V(.27, .20, .22)), .12, sub=True); t([(-.27, -1.10, .955), (.07, -1.06, .935), (.41, -1.10, .955)], [.085, .085, .085], k=.05); t([(-.25, -.80, .99), (.38, -.80, .99)], .16, .09, V(0, 0, 1), .08); t([(.05, -.98, .990), (.05, -1.12, .960), (.05, -1.24, .880), (.05, -1.34, .765)], [.27, .26, .24, .20], [.075, .072, .066, .050], V(0, -.5, .86), .06)      # the bowl between the knees, the taut edge above it, the lap flat behind that edge; from the edge the cloth runs down into the bowl without a gap
    t([(.0, -.50, 1.42), (.01, -.60, 1.24), (.03, -.73, 1.05)], [.26, .30, .34], [.14, .17, .19], V(0, -1, .3), .14)      # belly and lap are one cloth: no slit between them
    f.add(slab(V(.30, -.62, -.03), V(.50, .0, 1.40), .08), .10)      # her left side, clothed to the pier
    f.d = blur(np.clip(f.d, -.08, .08), max(1, round(.022 / h / 1.7))); c = eyes(); outline(f, c['271'], OUT271, .035); g = f.d.copy(); outline(f, c['204'], low204(OUT204), .035)
    x, y = f.ax[0][:, None, None], f.ax[1][None, :, None]; w = (smooth(.05, .30, x) * smooth(-.95, -.70, y)).astype(np.float32); f.d = f.d * (1 - w) + g * w; f.add(slab(V(.05, -.80, -.03), V(.47, .02, .92), .08), .12)      # 204 cannot see her left side: its outline cut a corner off there
    f.add(slab(V(-.90, -1.80, .30), V(-.408, -1.14, .58), .03), .07, sub=True)      # the mantle steps back here: the layered fall beside it shows from the front (271)
    f.add(slab(V(-.40, -1.0, -.03), V(.44, .03, .84), .01), .01); f.add(slab(V(-.40, -.34, .70), V(.42, .03, 1.06), .03), .03)      # the plain cube under her, seen beside the hanging end (204)
    X, Y, Z = f.box(f.lo, f.lo + h * (f.n - 1), 0)[1]; f.d = np.maximum(f.d, np.maximum(-Z, Y - np.float32(.012))).astype(np.float32); return f

def low204(px):
    """Pixels of 204 as they are in the photo -> as its camera sees her frame. The camera is right above the lap but puts the block 22 (sword foot) to 40 px (front corner) too low: without this everything traced low in 204 hangs 10 to 18 cm too high."""
    px = np.array(px, float); px[:, 1] += np.clip((px[:, 1] - 950) / 200, 0, 1.2) * np.interp(px[:, 0], [1440, 1713], [22, 40]); return px

# The cloth: long RAISED ridges on the calm mass, traced along their crests in photo pixels: (view, points, height, half width, lean), metres, one or one per point. lean: which side is steep, + the right-hand one going along the points, - the left; the other side
# runs out gently. A valley is only what is left between two ridges: nothing is ever cut in. 'step' in place of the width: the cloth's edge, heights to its left and right. east (y, z) and back (x, z), breast and nape: points of her own frame.
FOLD = [
    # mantle on the lap (271): edge from knee to knee, the diagonal over the bowl, the big swag, the outer shin's pouch, three long ones over the foot, the hem's roll
    ('271', [(690, 1290), (850, 1314), (1000, 1320), (1150, 1310), (1300, 1284), (1410, 1256)], [.006, .022, .026, .024, .016, .004], .034, .5),
    ('271', [(1440, 1262), (1330, 1312), (1230, 1382), (1130, 1444), (1030, 1502), (930, 1556), (830, 1604)], [.012, .036, .044, .044, .038, .024, 0], [.030, .038, .042, .044, .046, .050, .055], .7),
    ('271+204', ([(1480, 1310), (1405, 1400), (1345, 1510), (1270, 1640), (1175, 1750), (1060, 1812), (940, 1820), (830, 1842), (740, 1896), (660, 1938)], [(1643, 1077), (1610, 1066), (1577, 1047), (1545, 1017), (1520, 1000)]), [.008, .038, .048, .050, .050, .046, .038, .034, .034, .036, .038, .040, .038, .030, .010], [.030, .040, .044, .046, .046, .042, .034, .030, .030, .029, .030, .031, .030, .024, .014], -.75),
    ('271', [(1560, 1440), (1540, 1590), (1485, 1740), (1405, 1868), (1300, 1928), (1185, 1922), (1075, 1880), (970, 1862), (880, 1880), (800, 1930), (720, 1985)], [.006, .024, .038, .048, .048, .042, .034, .030, .028, .024, .006], [.030, .040, .044, .046, .042, .034, .026, .022, .022, .022, .020], -.75),
    ('271+204', ([(1500, 1830), (1452, 1945), (1360, 2002), (1240, 1990), (1120, 1946), (1000, 1912), (900, 1914), (815, 1956), (735, 2012), (660, 2044)], [(1630, 1091), (1600, 1073), (1567, 1045), (1538, 1015), (1522, 1001)]), [.008, .034, .038, .036, .034, .032, .034, .036, .038, .038, .038, .038, .036, .028, .010], [.026, .032, .032, .028, .025, .024, .025, .027, .029, .029, .029, .029, .027, .022, .014], -.6),
    ('271+204', ([(1190, 2015), (1090, 1978), (980, 1962), (880, 1982), (790, 2038), (705, 2096), (630, 2118)], [(1637, 1107), (1608, 1091), (1577, 1064), (1548, 1030), (1528, 1006)]), [0, .020, .028, .032, .036, .036, .036, .036, .036, .034, .028, .010], [.022, .024, .024, .025, .028, .028, .028, .029, .030, .029, .024, .015], -.6),
    ('271+204', ([(1500, 1960), (1478, 2070), (1405, 2140), (1310, 2162), (1210, 2126), (1110, 2062), (1020, 2020), (930, 2028), (840, 2082), (740, 2140), (640, 2188)], [(1620, 1118), (1587, 1109), (1557, 1087), (1537, 1050)]), [.006, .022, .028, .030, .030, .028, .026, .028, .030, .028, .024, .020, .016, .012, 0], [.022, .026, .028, .028, .025, .022, .021, .022, .025, .027, .030, .032, .034, .034, .034], -.5),
    ('204+271', ([(1537, 1095), (1553, 1113), (1587, 1125), (1620, 1129), (1647, 1130)], [(640, 2226), (690, 2204), (770, 2158), (840, 2100), (900, 2054), (965, 2030), (1030, 2038), (1100, 2084), (1170, 2142), (1250, 2190), (1340, 2190), (1420, 2152), (1475, 2088), (1512, 1990), (1520, 1900)]), (.010, -.048), 'step', 0),
    # the tunic under the hem: few, uneven (271), and the five thin pleats fanning out at her left
    *[('271', P_, [.012, h_, h_], h_ * .75, l_) for P_, h_, l_ in (([(700, 2205), (668, 2235), (640, 2310)], .026, .5), ([(765, 2170), (742, 2215), (728, 2310)], .034, -.5), ([(840, 2120), (822, 2190), (800, 2310)], .024, .5), ([(1185, 2160), (1200, 2210), (1216, 2310)], .030, .5), ([(1262, 2195), (1272, 2228), (1285, 2310)], .018, -.5), ([(1330, 2196), (1345, 2228), (1356, 2310)], .032, .5),
        ([(1420, 2160), (1440, 2210), (1452, 2310)], .024, -.5), ([(1462, 2110), (1488, 2185), (1504, 2310)], .030, .5), ([(1486, 2085), (1520, 2175), (1542, 2310)], .024, .5), ([(1502, 2050), (1545, 2160), (1574, 2310)], .030, .5), ([(1515, 2010), (1562, 2140), (1598, 2310)], .026, .5))],
    *[('204', [(x_, 1118 + .06 * abs(x_ - 1620)), (x_ + d_, 1140), (x_ + 2 * d_, 1146)], [.012, h_, h_], h_ * .75, .5 * (-1) ** (i_ // 2)) for i_, (x_, d_, h_) in enumerate(((1548, 1, .042), (1564, 2, .030), (1577, 3, .040), (1597, -2, .028), (1608, 3, .042), (1628, 2, .032), (1652, 5, .044), (1676, 1, .030), (1692, 4, .038)))],
    # the pinch under her right thigh, and the one long line over the right knee's side
    ('204+271', ([(1520, 998), (1543, 1013), (1570, 1031), (1600, 1043), (1630, 1049)], [(690, 1796), (790, 1766), (870, 1768)]), [.010, .028, .036, .036, .034, .026, .016, 0], [.014, .024, .029, .030, .030, .031, .034, .040], .6),
    ('204', [(1487, 989), (1517, 995), (1547, 988), (1573, 975), (1597, 962)], [.008, .026, .032, .024, 0], [.016, .022, .027, .030, .034], .6), ('204', [(1520, 997), (1537, 1004), (1567, 1002), (1597, 992), (1627, 977)], [.006, .026, .032, .024, 0], [.014, .022, .027, .030, .034], .5),
    # mantle over the chest (271): the rolled edge from her left shoulder to her right waist, five long ones along it, two falling from the shoulder
    ('271+204', ([(1130, 712), (1040, 722), (950, 742), (860, 786), (780, 838), (700, 888), (625, 946), (575, 1010), (545, 1085)], [(1441, 886), (1416, 902)]), [.020, .036, .044, .048, .050, .048, .044, .040, .036, .030, .010], [.030, .034, .038, .040, .040, .038, .034, .031, .028, .026, .020], -.45),
    ('271+204', ([(1030, 775), (950, 805), (885, 872), (800, 940), (715, 1000), (640, 1056), (580, 1120), (550, 1175)], [(1447, 906), (1420, 924)]), [.006, .022, .032, .034, .034, .032, .030, .028, .026, .008], [.024, .026, .027, .028, .027, .025, .023, .022, .022, .018], -.6),
    ('271+204', ([(1060, 800), (990, 860), (920, 940), (840, 1015), (750, 1070), (665, 1118), (600, 1180), (560, 1225)], [(1452, 923), (1424, 941)]), [.006, .022, .032, .034, .034, .032, .030, .028, .024, .006], [.024, .027, .028, .028, .027, .025, .023, .022, .022, .018], -.6),
    ('271+204', ([(1095, 835), (1055, 920), (985, 1000), (890, 1062), (800, 1105), (710, 1162), (630, 1225)], [(1466, 934), (1438, 950)]), [.006, .026, .036, .036, .034, .032, .030, .026, .006], [.026, .032, .033, .031, .029, .026, .024, .022, .018], -.6),
    ('271', [(1112, 940), (1065, 1028), (975, 1090), (870, 1140), (775, 1196), (690, 1250)], [.006, .024, .030, .030, .026, .012], [.022, .026, .027, .026, .024, .020], -.6),
    ('271', [(1150, 760), (1146, 880), (1122, 1000), (1085, 1110), (1050, 1200), (1000, 1262)], [.010, .030, .042, .046, .038, .010], [.022, .026, .030, .031, .029, .024], -.75), ('271', [(1232, 790), (1206, 910), (1188, 1040), (1178, 1150), (1165, 1262)], [.008, .024, .032, .034, .018], [.024, .026, .025, .024, .020], -.5),
    ('271', [(995, 690), (1045, 735), (1090, 780), (1132, 805)], [.018, .036, .040, .020], [.020, .024, .022, .016], 0), ('271', [(1120, 742), (1190, 750), (1240, 790), (1290, 850)], [.012, .024, .024, .008], .022, .4),      # the knot's loose end, and the edge of the flap on the shoulder
    # her left sleeve: four rings
    ('271', [(1190, 1230), (1200, 1090), (1245, 985), (1330, 945), (1400, 970)], [.012, .024, .026, .024, .010], .022, .5), ('271', [(1255, 1235), (1258, 1110), (1300, 1022), (1380, 988), (1440, 1010)], [.012, .024, .026, .024, .010], .021, .5), ('271', [(1330, 1215), (1325, 1120), (1365, 1055), (1430, 1035), (1490, 1070)], [.010, .024, .028, .026, .012], .021, .5)]
OVER = dict(breast=aimed((-2., -7., 4.5), (0, 0, 1.7), 4000, 1200, 1200), nape=aimed((0, 6., 6.), (0, 0, 1.8), 4000, 1200, 1200))      # two made-up cameras; lines for them are points of her frame
for i_ in range(8):      # her tunic: fine pleats from the shoulder seam over the right breast to the mantle's edge; behind, from the neck over both shoulders
    k_ = i_ / 7; u_ = 1 + .3 * math.sin(2.7 * i_); FOLD.append(('breast', [(-.13 - .26 * k_, -.27 + .05 * k_, 1.86 - .05 * k_), (-.12 - .25 * k_, -.42 + .05 * k_, 1.74 - .02 * k_), (-.10 - .22 * k_ + .01 * u_, -.52 + .05 * k_, 1.62), (-.10 - .20 * k_, -.52, 1.46)], [.004, .012 * u_, .012 * u_, .004], .015 * u_, .4))
for i_ in range(9):
    k_ = i_ / 4 - 1; u_ = 1 + .3 * math.sin(2.3 * i_); FOLD.append(('nape', [(.13 * k_ - .02, -.20, 1.95), (.26 * k_, -.14, 1.88), (.44 * k_, -.09 - .10 * abs(k_), 1.80 - .05 * abs(k_)), (.50 * k_, -.05 - .14 * abs(k_), 1.68 - .1 * abs(k_))], [.004, .015 * u_, .018 * u_, .010], .022 * u_, .4 * (-1) ** i_))
FOLD += [('breast', [(-.17, -.17, 1.90), (-.15, -.30, 1.85), (-.09, -.38, 1.80), (-.01, -.42, 1.76)], [.012, .020, .020, .014], .018, .5), ('nape', [(-.19, -.24, 1.88), (-.13, -.12, 1.90), (0, -.09, 1.91), (.13, -.12, 1.90), (.19, -.22, 1.88)], .018, .018, .5)]      # edge of the tunic round the neck
for P_ in ([(-1.22, .93), (-1.00, .79), (-.72, .72), (-.42, .70), (-.16, .72)], [(-1.29, .80), (-1.10, .60), (-.84, .48), (-.52, .44), (-.20, .47)], [(-1.31, .64), (-1.16, .42), (-.92, .28), (-.62, .23), (-.30, .25)], [(-1.32, .46), (-1.20, .26), (-1.00, .13), (-.74, .07)], [(-.34, 1.66), (-.24, 1.34), (-.24, 1.02), (-.34, .84)], [(-.50, 1.40), (-.48, 1.18), (-.62, .98), (-.86, .88)]): FOLD.append(('east', P_, [.010, .032, .036, .026, 0][:len(P_) - 1] + [0], [.028, .042, .054, .062, .070][:len(P_)], .8))      # east side, no photo: from the left knee down and back to the seat
FOLD += [('back', P_, [.004, .016, .006], .060, .3) for P_ in ([(.26, 1.78), (.10, 1.40), (-.14, 1.02)], [(.06, 1.72), (-.10, 1.36), (-.26, 1.05)], [(-.20, .85), (-.16, .45), (-.20, .04)], [(.28, .90), (.26, .45), (.30, .04)])]

def cast(f, c, px):
    """Where the sight lines of camera c through the pixels px meet the field f (nan: they miss)."""
    px = np.asarray(px, float); d = c[3] + (px[:, :1] - c[5]) / c[4] * c[1] - (px[:, 1:] - c[6]) / c[7] * c[2]; d = unit3(d); t = np.linalg.norm(c[0] - V(0, -.8, 1)) - 1.6; p = c[0] + d * t; e = np.zeros(len(p))
    for _ in range(150):
        e = np.where(((p >= f.lo) & (p <= f.lo + f.h * (f.n - 1))).all(1), f.at(p), .03); p = p + d * (np.clip(e, -.02, .03) * .6)[:, None]
    p[np.abs(e) > .012] = np.nan; return p

def lines(f, rows=FOLD):
    """The rows laid on the mass f: [(points in space, height row, half width row, lean, step)]."""
    C = eyes(); L = []
    for view, P, H, W, lean in rows:
        P = P if '+' in view else (P,); S, us, a, m = [], [], 0, sum(map(len, P))
        for w, p in zip(view.split('+'), P):      # 'a+b': one ridge traced on in a second photo
            us.append((a + np.linspace(0, len(p) - 1, len(spline(p, 12)))) / (m - 1)); a += len(p); p = np.array(spline(p, 12))
            S.append(cast(f, aimed((8., -1.2, 1.2), (0, -1.2, 1.2), 4000, 1200, 1300), np.stack([600 + 520 * (p[:, 0] + 1.2), 650 - 520 * (p[:, 1] - 1.2)], 1)) if w == 'east' else cast(f, aimed((0, 8., 1.2), (0, 0, 1.2), 4000, 1200, 1300), np.stack([600 - 500 * p[:, 0], 650 - 500 * (p[:, 1] - 1.2)], 1)) if w == 'back'
                else cast(f, OVER[w], pix(OVER[w], p)[:, :2]) if w in OVER else cast(f, C[w], low204(p) if w == '204' else p))
        S, us = np.vstack(S), np.concatenate(us)
        ok = np.isfinite(S[:, 0])
        if ok.sum() < 6: print('no hit', view, P[0][0]); continue
        S, u = S[ok], us[ok]; ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; s = np.linspace(0, ln[-1], max(8, int(ln[-1] / .005)))
        D = np.stack([np.interp(s, ln, S[:, k]) for k in range(3)], 1)
        for _ in range(60 if '+' in view else 12): D[1:-1] = (D[:-2] + 2 * D[1:-1] + D[2:]) / 4      # sight lines graze the side of the leg: no kinks
        L.append((D, s, np.interp(s, ln, u), H, W, lean, W == 'step'))
    return L

def drapery(f, v, q, rows=FOLD, small=0, seed=3):
    """Lays all ridges on the fine mesh v, q of the plain mass f, in one pass and in space, so no camera leaves a seam: round crest, one steep side it leans over, one gentle side running out; where two meet the higher one wins, so they merge or leave a valley.
    small, seed: no longer used (small chance folds read as gashes)."""
    N = normals(v, q, 8); K = 5; up, far = np.zeros(len(v), np.float32), np.zeros(len(v), np.float32); side = np.zeros((len(v), 3), np.float32); o = np.argsort(v[:, 2]); z = v[o, 2]
    for D, s, us, H, W, lean, step in lines(f, rows):
        m = len(s); t = unit3(np.gradient(D, axis=0)); n = f.grad(D)
        for _ in range(30): n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4      # the voxels' grain in the normals would bead the crests
        n = unit3(n); sd = unit3(np.cross(t, n)); g = lambda x: np.interp(us, np.linspace(0, 1, np.size(x)), np.atleast_1d(np.asarray(x, float))); end = np.minimum(s, s[-1] - s)
        if step: reach = .20
        else: hh, ww = g(H) * smooth(0, 1, end / .05 + .05), g(W); reach = float(ww.max()) * (1 + 1.2 * abs(lean)) + .01
        a, b = np.searchsorted(z, (D[:, 2].min() - reach, D[:, 2].max() + reach)); I = o[a:b]; I = I[((v[I] > D.min(0) - reach) & (v[I] < D.max(0) + reach)).all(1)]
        for I in np.array_split(I, max(1, len(I) * m // 6000000 + 1)):
            if not len(I): continue
            e2 = (v[I] ** 2).sum(1)[:, None] - 2 * v[I] @ D.T + (D ** 2).sum(1); k = e2.argmin(1); dv = v[I] - D[k]; al = (dv * t[k]).sum(1); x = (dv * sd[k]).sum(1); x = np.where(x < 0, -1, 1) * np.sqrt(np.maximum(e2[np.arange(len(I)), k] - al ** 2, 0)); face = smooth(-.1, .45, (N[I] * n[k]).sum(1))
            if step:
                fade = smooth(0, .05, end[k] + .004) * smooth(.03, .0, np.abs(al) - .006) * face; far[I] += ((np.exp(-np.abs(x) / .05) * H[0]) * smooth(.003, -.003, x) + H[1] * smooth(-.003, .004, x) * smooth(.20, .09, x)) * fade; continue
            d = np.hypot(x, np.maximum(np.abs(al) - .006, 0)) / (ww[k] * np.where(x * lean > 0, 1 - .45 * abs(lean), 1 + 1.2 * abs(lean))); q_ = (hh[k] * face * (1 - smooth(.08, 1, d))).astype(np.float32) ** K; up[I] += q_; side[I] += (q_ * np.sign(lean))[:, None] * sd[k]
    H = up ** (1 / K); v = v + N * (H + far)[:, None] + side / np.maximum(up, 1e-14)[:, None] * (H * .30)[:, None]
    for _ in range(6): c = v[q].mean(1); v = np.stack([sum(np.bincount(q[:, i], c[:, k], len(v)) for i in range(4)) for k in range(3)], 1) / np.bincount(q.ravel(), minlength=len(v))[:, None]      # the steep sides are few stretched faces: evened out over about 5 mm
    return v

# The hanging end beside the sword as one cloth, corners matched between 204 (pixel) and 271 (how far out: outer corner x -.59, inner -.43, so its layers show from the front too): its hem from back to front as (u, v, how far it stands out in m), turning back on itself, and the short line it hangs from; photo pixel = (1440 + u / 3.295, 960 + v / 3.295)
HEM = [(18, 409, 0.022), (69, 434, 0.062), (142, 413, 0.114), (174, 416, 0.114), (212, 453, 0.107), (212, 511, 0.114), (208, 570, 0.114), (237, 614, 0.092), (267, 636, 0.047), (296, 602, 0.022), (318, 562, 0.007), (281, 529, 0.042), (242, 504, 0.087), (245, 470, 0.082), (281, 446, 0.032), (303, 416, -0.008), (288, 380, 0.032), (267, 348, 0.077), (288, 330, 0.057), (332, 339, 0.012), (383, 370, -0.043), (373, 406, -0.038), (340, 438, -0.003), (315, 470, 0.032), (347, 504, 0.032), (405, 523, 0.017), (493, 541, 0.002), (573, 552, -0.028)]
HANG = [(16, 150, .030), (50, 116, .050), (100, 98, .050), (150, 98, .060), (190, 100, .050), (215, 108, .040), (240, 125, .010), (262, 145, -.020), (285, 170, .0), (345, 225, -.020)]
def cloth(f, side=1, k=1., move=(0., 0.), base=-.478, sink=0., t=.0085):
    """Lays that cloth into the field f as a skin of 2 t between the two lines, so its folds lie over each other and open underneath. side -1: at her left, k times as big, moved in y and z, the top sunk by `sink` into what is there."""
    c = eyes()['204']; q = (-.52 - c[0][0]); at = lambda P: np.array([np.r_[(lambda p: (lambda d: (c[0] + d * q / d[0])[1:])(c[3] + c[1] * (p[0] - c[5]) / c[4] - c[2] * (p[1] - c[6]) / c[7]))(low204([(1440 + u / 3.295, 960 + v / 3.295)])[0]), w] for u, v, w in P])
    H, T = at(HEM), at(HANG); ev = lambda P, n, s: (lambda C, a: np.stack([np.interp(s, a, C[:, i]) for i in range(3)], 1))(*(lambda C: (C, np.linspace(0, 1, len(C))))(np.array(spline(P, n)))); a = np.linspace(0, 1, 1400); H, T = ev(H, 14, a), ev(T, 14, a); w = np.linspace(-.06, 1, 260)[:, None, None]
    S = T + (H - T) * w; S[..., 2] = (T[:, 2] + (H[:, 2] - T[:, 2]) * smooth(-.1, .9, w[..., 0]) ** .8) + .013 * smooth(.1, .5, w[..., 0]) * (1 - w[..., 0]) * np.sin(a * 60); x = np.maximum(base - S[..., 2] + (sink * (1 - smooth(0, .45, w[..., 0]))), -.592)
    P = np.stack([x, S[..., 0], S[..., 1]], -1).reshape(-1, 3); P = P if side > 0 else np.stack([-P[:, 0] + .002, (P[:, 1] + .90) * k + move[0], (P[:, 2] - .30) * k + move[1]], 1)
    d2 = np.full(f.d.size, 1., np.float32); g = (P - f.lo) / f.h; o = np.rint(g).astype(int)
    for e in np.ndindex(7, 7, 7):
        n = o + np.array(e) - 3; ok = ((n >= 0) & (n < f.n)).all(1); np.minimum.at(d2, np.ravel_multi_index(n[ok].T, f.n), ((n[ok] - g[ok]) ** 2).sum(1).astype(np.float32) * f.h ** 2)
    f.d = np.minimum(f.d, np.sqrt(d2).reshape(f.d.shape) - np.float32(t)).astype(np.float32)

def falls(h=.005):
    """The zigzag of cloth beside the sword (204, 271). At her left there is none: thin pleats fan out there (FOLD)."""
    from sdf import Field
    f = Field((-.64, -1.36, -.005), (-.34, -.46, .98), h); cloth(f); return [f.mesh()]

def sleeve(h=.005):
    """Her right sleeve (204): one big bag from the shoulder to the elbow band, folds fanning out from the shoulder and gathered again below the elbow."""
    from sdf import Field
    f = Field((-.63, -.60, 1.12), (-.20, .02, 1.92), h); P = [(-.27, -.22, 1.80), (-.42, -.235, 1.68), (-.49, -.25, 1.52), (-.50, -.285, 1.37), (-.475, -.36, 1.255), (-.44, -.43, 1.235)]
    def cut(X, Y, Z, U):
        L, a, R = U; q = (a + .35 * np.sin(5 * L)) * 15 / (2 * np.pi); j = np.floor(q); t = 2 * (q - j) - 1; own = np.sin(j * 2.4 + .7); return R * (.20 + .06 * own) * np.abs(t) ** 2.2 * smooth(.02, .14, L) + R * .07 * own
    f.add(tube(P, [.12, .160, .180, .175, .125, .06], [.09, .125, .135, .130, .10, .05], V(-1, 0, .1), n=24, info=True), .004, disp=cut); d = f.d
    for i in range(3): d = (np.roll(d, 1, i) + 2 * d + np.roll(d, -1, i)) / 4
    f.d = -_u(-d, f.ax[0][:, None, None] + np.float32(.600), .02); f.add(tube([(-.49, -.345, 1.60), (-.55, -.40, 1.575), (-.575, -.47, 1.585), (-.53, -.52, 1.60)], .016), .012); return f.mesh()      # with the band at the crook of the arm

def left_sleeve(h=.005):
    """Her left sleeve down to the wrist (271, 204): gathered in five soft uneven rings, open at the end, its cloth lying on the thigh."""
    from sdf import Field
    f = Field((.18, -1.12, 1.00), (.72, -.44, 1.56), h); P = [(.500, -.56, 1.385), (.488, -.72, 1.350), (.462, -.86, 1.315), (.430, -.985, 1.268)]
    def rings(X, Y, Z, U):
        L, a, _ = U; w = L + .022 * np.sin(a + .6) + .010 * np.sin(2 * a + 1.); o = 0
        for i, (c, hw, ht) in enumerate(((.105, .040, .018), (.180, .026, .016), (.232, .032, .028), (.322, .040, .020), (.388, .030, .030), (.445, .022, .008))): o = o + ht * (.62 + .5 * np.sin(a * (1 + i % 2) + 2.3 * i)) * np.exp(-((w - c) / hw) ** 2 * np.where(w > c, 2.6, 1.1))
        return -o * smooth(.02, .10, L)
    f.add(tube(P, [.115, .115, .105, .098], [.110, .110, .100, .088], V(0, -.3, 1), n=10, info=True), .004, disp=rings)
    f.add(tube([(.482, -.62, 1.20), (.455, -.80, 1.16), (.425, -.93, 1.13)], [.100, .100, .085], [.12, .11, .09], V(0, 0, 1)), .05)      # its cloth on the thigh: no air under the arm
    f.add(tube([(.440, -.93, 1.272), (.416, -1.03, 1.238), (.40, -1.12, 1.21)], [.072, .080, .090], [.058, .066, .075], V(0, -.45, 1)), .012, sub=True); d = f.d      # open round the wrist, close over its top
    for i in (0, 1, 2) * 2: d = (np.roll(d, 1, i) + 2 * d + np.roll(d, -1, i)) / 4
    f.d = d.astype('f4')
    return f.mesh()

def clay(h=.010, fine=True):
    """Her body as a mesh: plain mass, points twice as dense, all folds cut last."""
    f = mass(h); v, q = f.mesh(); v, q = finer(v, q) if fine else (v, q); return drapery(f, v, q), q

HX = -.065      # middle of her face
EYE = V(HX, -.470, 2.240); TURN, NOD = 9, -7      # between her eyes; how her head is held, degrees
def _u(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4      # soft union of two distances; -_u(-a, -b, k) is the soft cut
def greek_face(f):
    """The face all four women share, sculpted by planes on a plain form: metres at her size from between the eyes, x to her left, y back, z up. Read from 264, 271, 204."""
    X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; z = f.ax[2]; I = lambda *p: np.mean([np.interp(z + o, *np.array(sorted(p)).T) for o in np.linspace(-.012, .012, 9)], 0).astype('f4')[None, None]      # tables over height, corners rounded
    yF = I((.20, .05), (.16, .000), (.12, -.026), (.08, -.039), (.045, -.044), (0, -.042), (-.04, -.045), (-.09, -.052), (-.13, -.055), (-.16, -.055), (-.19, -.059), (-.215, -.050), (-.245, -.02)); W = I((.20, .05), (.16, .08), (.12, .100), (.08, .112), (.045, .118), (0, .123), (-.04, .125), (-.09, .123), (-.13, .119), (-.16, .113), (-.19, .102), (-.215, .086), (-.245, .05))
    n = I((-.21, 2.0), (-.15, 2.3), (.05, 2.4)); D = np.where(Y < .09, .09 - yF, .11).astype('f4'); r = ((np.abs(X) / W) ** n + (np.abs(Y - np.float32(.09)) / D) ** n) ** (1 / n); d = (r - 1) * np.minimum(W, D); d /= np.clip(np.sqrt(sum(g * g for g in np.gradient(d, f.h))), .5, 3)      # broad oval sections, true distances again
    f.d = -_u(-d, -((np.float32(-.238) + .60 * np.maximum(Y + np.float32(.02), 0) - Z) * np.float32(.86)), .07); f.d = np.maximum(f.d, Z - np.float32(.15)).astype('f4'); e = lambda c, r, k, sub=False: f.add(ell(c, r), k, sub=sub); t = lambda P, w, k, sub=False: f.add(tube(P, w, n=8), k, sub=sub)
    e((0, -.030, -.197), (.040, .034, .031), .035); f.add(tube([(0, .095, -.10), (0, .10, -.22), (0, .125, -.32), (0, .15, -.50)], [.084, .088, .098, .122], n=30), .06)      # round chin, neck
    for s in (-1, 1):
        t([(s * .016, -.041, .031), (s * .040, -.037, .041), (s * .072, -.023, .040), (s * .098, .004, .021)], [.005, .005, .005, .004], .020); e((s * .056, -.038, .007), (.045, .019, .026), .005, True)      # brow edge, deep and crisp under it
        e((s * .070, .008, -.072), (.043, .041, .050), .05)      # full cheek
        a = np.float32(s) * X - np.float32(.055); u = np.clip(np.abs(a) / .0350, 0, 1.3); up, lo_ = .0165 * (1 - u ** 2.1) - .001, -.0125 * (1 - u ** 1.9) - .001; q = np.sqrt((a / 1.12) ** 2 + (Y - np.float32(.010)) ** 2 + Z * Z)
        lid = q - np.float32(.0352) - (.0022 + .0090 * smooth(-.002, .012, Z)); f.d = _u(f.d, lid, .008); open_ = np.maximum(np.maximum(Z - up, lo_ - Z) * .9, Y - np.float32(.01)); f.d = -_u(-f.d, open_, .004); f.d = np.minimum(f.d, q - np.float32(.0352)).astype('f4')      # lids: a thick skin over the ball with an almond cut out
    yn = I((.06, -.044), (.03, -.050), (0, -.057), (-.03, -.071), (-.054, -.083), (-.064, -.086), (-.073, -.082), (-.084, -.07)); wf = I((.06, .024), (.035, .0180), (.01, .0138), (-.03, .0130), (-.06, .0150), (-.09, .015)); m = lambda a, b, k: -_u(-a, -b, k)
    d = m(yn - Y, (np.abs(X) - wf - (Y - yn) * np.float32(.36)) * np.float32(.94), .005); d = m(d, np.float32(-.083) + (np.float32(-.055) - Y) * np.float32(.42) - Z, .006); d = m(np.maximum(d, Y - np.float32(.02)), Z - np.float32(.050), .03); f.d = _u(f.d, d, .010).astype('f4')      # nose: flat bridge with edges, straight on from the brow
    for s in (-1, 1): e((s * .0205, -.059, -.0715), (.0088, .018, .0105), .008); e((s * .0112, -.066, -.0835), (.0062, .0110, .0070), .003, True)
    M = -.121; e((0, -.042, M - .002), (.052, .019, .024), .03); t([(0, -.062, M + .032), (0, -.066, M + .018)], [.003, .0035], .008, True)      # M: height of the line between the lips
    for P, w, k in (([(.046, -.0445, -.0035), (.029, -.0560, .0045), (.0100, -.0655, .0098), (0, -.0640, .0068)], [.0034, .0066, .0080, .0070], .006), ([(.043, -.0455, -.0065), (.024, -.0580, -.0098), (0, -.0630, -.0108)], [.0036, .0098, .0122], .006)):
        t([(-x, y_, M + z_) for x, y_, z_ in P[:-1]] + [(x, y_, M + z_) for x, y_, z_ in P[::-1]], w[:-1] + w[::-1], k)      # full lips, closed, a clear bow, the corners a little down
    t([(-.047, -.047, M - .005), (-.025, -.0645, M - .0018), (0, -.0735, M - .0006), (.025, -.0645, M - .0018), (.047, -.047, M - .005)], [.0014, .0017, .0018, .0017, .0014], .003, True); e((0, -.068, M - .034), (.030, .013, .0085), .014, True)
    for s in (-1, 1): e((s * .125, .092, -.066), (.012, .024, .040), .006); e((s * .127, .080, -.100), (.012, .014, .016), .006)      # ears: only the lower half shows

# A woman's hair as rolls: points of the roll's middle line from the parting to the nape (her left side; mirrored for the right), its radius, locks round it, wave length and swing
JUSTICE_HAIR = dict(line=[(-.014, -.010, .134), (.014, -.010, .135), (.048, -.006, .130), (.086, .016, .102), (.118, .050, .056), (.138, .092, .008), (.142, .135, -.048), (.115, .185, -.088), (.06, .220, -.105)], r=[.028, .031, .040, .050, .056, .060, .062, .058, .05], locks=7, wave=.105, swing=.55, deep=.70)
def waves(f, line, r, locks, wave, swing, deep):
    """Carved hair: a roll on either side of the parting, cut along its length into thick waving locks with round tops and deep grooves between."""
    g = f.like()
    for s in (-1, 1):
        def cut(X, Y, Z, U):
            L, a, R = U; ph = 2 * np.pi * L / wave * (1 - .25 * L) + (.5 if s > 0 else 0); q = (a * s + swing * smooth(.03, .08, L) * np.sin(ph)) * locks / (2 * np.pi) + .15 + .30 * np.sin(L * 31 + a * 1.7 + s) * smooth(.05, .14, L); j = np.floor(q); t = 2 * (q - j) - 1; own = np.sin(j * 2.4 + 1 + s)
            return R * deep * np.abs(t) ** 2.6 + R * .08 * np.exp(-(t / .16) ** 2) + R * .24 * smooth(1.7, 2.5, np.abs(a)) + R * .12 * own + R * .16 * np.sin(ph * (1 + .18 * own) + 1.2 + 2 * own)
        P = np.array(line) * (s, 1, 1); g.add(tube(P, r, nrm=P - V(0, .13, .0), n=30, info=True), .004, disp=cut)
    d = g.d
    for i in range(3): d = (np.roll(d, 1, i) + 2 * d + np.roll(d, -1, i)) / 4      # one light blur: no saw teeth in the grooves
    g.d = d; f.merge(g, .004)

def rim(f, r0=.13, r1=.209, tall=.022, th=.034, lean=.010, to=114):
    """Justice's diadem: a solid band standing up behind the front waves, highest in the middle, its ends going down behind the ears."""
    p = np.radians(np.linspace(-to, to, 73)); at = lambda r, l: np.stack([r * np.sin(p), -.022 + l + .145 * (1 - np.cos(p)), .028 + (r + (r > r0) * tall) * np.cos(p)], 1); T = np.linspace(0, 1, 6)[:, None, None]; T = T * (1 - .7 * smooth(math.radians(75), math.radians(to), np.abs(p)))[None, :, None]; G = at(r0, 0) * (1 - T) + at(r1, lean) * T
    n = -unit3(np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)).reshape(-1, 3)); n *= np.sign(n[:, 1:2]); S = G.reshape(-1, 3); w = len(p); i = np.arange(len(S)).reshape(-1, w); Q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); k = len(S); e = np.r_[i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]; e2 = np.roll(e, -1); Q = np.vstack([Q, Q[:, ::-1] + k, np.stack([e, e + k, e2 + k, e2], 1)]); f.solid(np.vstack([S, S + n * th]), np.vstack([Q[:, :3], Q[:, [0, 2, 3]]]), .005, .03)

def veil(f):
    """Cloth over crown and nape behind the diadem, falling to the shoulders, a flat band free at either side of the neck."""
    f.add(ell((0, .110, .020), (.150, .115, .140)), .02); f.add(ell((0, .160, .005), (.172, .140, .160)), .03, disp=lambda X, Y, Z, _: .005 * np.cos(9 * np.arctan2(X, Z + np.float32(.12)) * 2) * smooth(.10, .20, Y)); f.add(ell((0, .235, -.085), (.085, .065, .070)), .05)      # crown, low knot under the cloth
    f.add(tube([(0, .180, .02), (0, .225, -.12), (0, .235, -.26), (0, .225, -.36), (0, .205, -.50)], [.150, .140, .160, .225, .240], [.07, .060, .050, .050, .060], V(0, 1, .1)), .03, disp=lambda X, Y, Z, _: .006 * np.cos(X * 105 + 3 * Z) * smooth(.0, -.12, Z))
    for s in (-1, 1): f.add(tube([(s * .128, .185, -.05), (s * .132, .165, -.14), (s * .146, .150, -.25), (s * .168, .135, -.42)], [.030, .034, .037, .042], [.012] * 4, V(s * .35, -1, .1)), .006, disp=lambda X, Y, Z, _: .0025 * np.cos(X * 260))

def woman_head(gear=(rim, veil), hair=JUSTICE_HAIR, at=EYE, turn=TURN, nod=NOD, h=.0025):
    """A whole head with neck, as a mesh: the shared Greek face, this woman's hair and what she wears (functions that add to the field). turn: degrees to her left, nod: chin in. Its foot stays where it is."""
    from sdf import Field
    f = Field((-.27, -.15, -.455), (.27, .345, .30), h); greek_face(f); waves(f, **hair)
    for g in gear: g(f)
    f.d = np.maximum(f.d, np.float32(-.435) - f.ax[2]).astype('f4'); v, q = f.mesh()
    return held(v, turn, nod) + at, q
def held(v, turn, nod, back=False):
    """Points of the straight head -> of the turned and nodding one, both from between the eyes; back: the other way (exact above the neck)."""
    w = smooth(-.32, -.18, v[:, 2]); a, b = w * math.radians(turn), w * math.radians(nod); c = V(0, .15, 0); x, y, z = (v - c).T
    if back: x, y = x * np.cos(a) + y * np.sin(a), y * np.cos(a) - x * np.sin(a); y, z = y * np.cos(b) - z * np.sin(b), z * np.cos(b) + y * np.sin(b)
    else: y, z = y * np.cos(b) + z * np.sin(b), z * np.cos(b) - y * np.sin(b); x, y = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
    return np.stack([x, y, z], 1) + c

def finger(f, P, r, k=.008): f.add(tube(P, np.array(r)), k)
def seen(px, py, y, view='271'):
    """The point of her frame that photo shows at that pixel, at depth y."""
    c = eyes()[view]; d = c[3] + c[1] * (px - c[5]) / c[4] - c[2] * (py - c[6]) / c[7]; return c[0] + d * (y - c[0][1]) / d[1]
def digits(f, rows, k=.006):
    """Fingers: rows of (joints as (px, py, y) in 271, radii). A joint is a little thicker than the bones beside it, the tip rounded."""
    for P, r in rows: finger(f, [seen(*p) for p in P], r, k)

LEFT = [([(1470, 1165, -1.110), (1530, 1230, -1.200), (1566, 1284, -1.245), (1592, 1320, -1.240), (1603, 1342, -1.225)], [.034, .033, .031, .027, .020]), ([(1500, 1145, -1.100), (1586, 1202, -1.195), (1616, 1256, -1.230), (1630, 1302, -1.215), (1633, 1328, -1.200)], [.034, .033, .031, .027, .021]),
        ([(1510, 1125, -1.080), (1614, 1180, -1.165), (1643, 1230, -1.190), (1650, 1276, -1.175), (1648, 1304, -1.160)], [.033, .031, .029, .026, .020]), ([(1505, 1110, -1.050), (1622, 1160, -1.120), (1652, 1202, -1.140), (1656, 1240, -1.130), (1652, 1264, -1.115)], [.031, .028, .026, .023, .018])]
RIGHT = [([(222, 780, -.66), (170, 800, -.705), (194, 850, -.735), (238, 890, -.705)], [.030, .0275, .0245, .018]), ([(240, 755, -.67), (212, 760, -.740), (246, 828, -.775), (288, 893, -.735)], [.030, .0285, .0255, .019]),
         ([(255, 745, -.68), (264, 728, -.765), (308, 797, -.800), (348, 866, -.760)], [.030, .0290, .0260, .0195]), ([(275, 735, -.69), (324, 708, -.775), (350, 745, -.810), (350, 790, -.790)], [.030, .0295, .0265, .022]),
         ([(290, 740, -.70), (375, 742, -.765), (430, 706, -.790), (484, 686, -.795)], [.032, .0270, .0250, .019])]      # little finger, ring, middle, first; the last lies stretched along the grip
def left_hand(h=.005):
    """Her left hand over the outer edge of the knee (271, 204): bent wrist, broad flat back, fingers close together and curling down, thumb along the side."""
    from sdf import Field
    a = Field((.20, -1.42, .86), (.72, -.78, 1.46), h); n = V(.15, -.72, .68)
    a.add(tube([(.455, -.78, 1.335), (.430, -.93, 1.305), seen(1440, 1112, -1.030), seen(1484, 1172, -1.120), seen(1545, 1212, -1.180)], [.066, .064, .076, .092, .086], [.060, .056, .056, .054, .038], n), .02); digits(a, LEFT, .006)
    digits(a, [([(1428, 1170, -1.06), (1430, 1222, -1.16), (1476, 1248, -1.25), (1530, 1280, -1.30)], [.044, .042, .031, .022])], .012)
    for (P, r) in LEFT: a.add(ell(seen(*P[1]) + n * .010, V(.030, .030, .026)), .016)      # knuckles
    return a.mesh()
def right_hand(h=.005):
    """Her right hand lying over the hilt from above (271, 204): back level, fingers hanging uneven, one stretched along the grip."""
    from sdf import Field
    b = Field((-.80, -.95, 1.38), (-.26, -.28, 1.92), h); n = V(-.10, -.25, 1.)
    b.add(tube([(-.50, -.36, 1.58), (-.575, -.50, 1.700), (-.612, -.605, 1.752), seen(230, 752, -.675), seen(252, 745, -.735)], [.080, .064, .056, .076, .088], [.072, .058, .048, .046, .040], n), .02); b.add(tube([seen(240, 822, -.700), seen(328, 790, -.765)], [.048, .044]), .02); digits(b, RIGHT, .010)
    for (P, r) in RIGHT[:4]: b.add(ell(seen(*P[1]) + n * .004, V(.025, .025, .023)), .012)
    return b.mesh()
def sword_scales(h=.004):
    """Round grip with a shaped end, cross-guard and blade with bevelled edges; two rimmed pans on twisted ropes, one knot with a tassel."""
    from sdf import Field
    g = Field((-.86, -.95, .98), (-.24, -.36, 1.88), h); A, B_ = seen(300, 895, -.665), seen(512, 722, -.785); u = unit(B_ - A)
    g.add(tube([A, A + (B_ - A) * .5, B_], [.0250, .0275, .0240]), .002); g.add(tube([B_ - u * .004, B_ + u * .012], [.034, .034]), .004); g.add(ell(B_ + u * .048, V(.034, .034, .034)), .006)      # grip, collar, knob
    def bar(p, q, w, t, c):      # a bar from p to q, half height w, half depth t, its long edges cut by c
        p, q = V(*p), V(*q); d = unit(q - p); s = unit(np.cross(V(0, 0, 1) if abs(d[2]) < .9 else V(0, 1, 0), d)); e = np.cross(d, s); m, L = (p + q) / 2, np.linalg.norm(q - p) / 2; r = np.abs(d) * L + .08
        def fn(X, Y, Z): x = [sum((a - np.float32(m[i])) * np.float32(k[i]) for i, a in enumerate((X, Y, Z))) for k in (d, e, s)]; return np.maximum(np.maximum(np.maximum(np.abs(x[0]) - L, np.abs(x[1]) - w), np.abs(x[2]) - t), (np.abs(x[1]) + np.abs(x[2]) - (w + t - c)) * .707).astype(np.float32)
        return m - r, m + r, fn
    g.add(bar((-.580, -.700, 1.588), (-.752, -.645, 1.588), .030, .026, .012), .003); g.add(bar((-.585, -.700, 1.588), (-.380, -.625, 1.600), .030, .026, .012), .003)
    pans = [(seen(330, 1205, -.545), unit(V(-.10, -1, -.18)), .198), (V(-.632, -.465, 1.27), unit(V(-.18, -1, -.30)), .190)]
    for c, ax, r in pans: g.add(disc(c, ax, r, .012, rim=.026, dish=.004), .004)
    def rim_at(i, deg): c, ax, r = pans[i]; e1 = unit(V(1, 0, 0) - ax * ax[0]); e2 = np.cross(e1, ax); e2 = e2 * np.sign(e2[2]); t = math.radians(deg); return c + (r - .006) * (e1 * math.cos(t) + e2 * math.sin(t)) + ax * .014
    twist = lambda X, Y, Z, U: .0045 - .0075 * np.abs(np.sin(1.5 * U[1] + 100 * U[0])) ** 1.0
    for P in ([(-.745, -.650, 1.575), (-.768, -.640, 1.47), (-.778, -.590, 1.42), rim_at(0, 172)], [(-.735, -.650, 1.575), (-.800, -.600, 1.46), (-.815, -.530, 1.34), rim_at(1, 178)], [(-.690, -.670, 1.575), (-.692, -.640, 1.52), (-.675, -.600, 1.48), rim_at(0, 122)], [(-.615, -.700, 1.575), (-.625, -.665, 1.47), (-.632, -.610, 1.38), pans[0][0] + V(-.085, 0, .02) + pans[0][1] * .010]):
        g.add(tube(P, .0165, info=True, n=10), .002, disp=twist)
    k = V(-.748, -.655, 1.535); g.add(tube([k + V(0, 0, .022), k - V(0, 0, .022)], [.030, .030]), .006, disp=None); g.add(ell(k + V(-.004, -.020, 0), V(.022, .018, .030)), .004)      # the knot, and its tassel
    g.add(tube([k + V(.018, -.018, -.01), k + V(.040, -.022, -.05), k + V(.044, -.020, -.085)], [.013, .015, .017]), .003); g.add(tube([k + V(.044, -.020, -.080), k + V(.046, -.018, -.165)], [.019, .027], info=True), .003, disp=lambda X, Y, Z, U: -.004 * np.abs(np.sin(4 * U[1])))
    v, q = g.mesh(); b = Field((-.66, -.75, -.02), (-.44, -.56, 1.62), h); b.add(bar((-.548, -.655, -.015), (-.548, -.655, 1.60), .019, .054, .014), .002); return [(v, q), b.mesh()]
def foot(h=.005):
    """One broad heavy foot in a soft shoe (271, 204): smooth, no toes, the sole a line 4 cm above the block, the whole of it solid down to the stone."""
    from sdf import Field
    s = Field((-.26, -2.0, -.02), (.28, -1.28, .54), h); tab = lambda y, *t: np.interp(y, *zip(*t)).astype(np.float32)
    def fn(X, Y, Z, w=0.):
        W = tab(Y, (-1.88, .138), (-1.80, .140), (-1.72, .120), (-1.62, .102), (-1.45, .096)) + np.float32(w); H = tab(Y, (-1.945, .092), (-1.88, .118), (-1.80, .150), (-1.70, .235), (-1.60, .36), (-1.45, .50)) + np.float32(w)
        x = X - tab(Y, (-1.95, .012), (-1.70, .000), (-1.45, .004)); q = np.float32(3.); r = ((np.abs(x) / W) ** q + (np.maximum(Z, 0) / H) ** q + (np.maximum(-1.86 - Y, 0) / np.float32(.085 + w)) ** q) ** (1 / q); return ((r - 1) * np.float32(.085)).astype(np.float32)
    lo, hi = V(-.26, -2.0, -.02), V(.28, -1.28, .54); s.add((lo, hi, fn), .002)
    s.add((lo, hi, lambda X, Y, Z: np.maximum(-fn(X, Y, Z, -.006), np.abs(Z - np.float32(.042)) - np.float32(.003))), .004, sub=True)      # the sole's line, 6 mm deep
    return s.mesh()
def pleats(h=.005):
    """The tunic under the mantle's hem: small pleats of uneven width and lean, fanning out down to the block (271 beside the foot, 204 along her right side). No row of equal slabs."""
    from sdf import Field
    f = Field((-.64, -1.86, -.02), (.62, -.95, .30), h); r = np.random.default_rng(4)
    for path, t0, fan in (([(-.10, -1.70), (-.20, -1.63), (-.33, -1.56), (-.43, -1.46), (-.465, -1.30), (-.475, -1.12)], .0, -1), ([(.12, -1.69), (.20, -1.61), (.31, -1.55), (.41, -1.46), (.46, -1.28)], .0, 1)):
        C = spline(np.array(path), 20); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; at = lambda t: V(np.interp(t, L, C[:, 0]), np.interp(t, L, C[:, 1])); t = .005
        while t < L[-1]:
            w = r.uniform(.012, .026); p, q = at(t), at(t + .03); d = unit(np.r_[q - p, 0]); n = V(d[1], -d[0], 0) * (1 if fan < 0 else -1); n = n if n @ V(p[0], p[1] + 1.1, 0) > 0 else -n; P = np.r_[p, 0]; sp = r.uniform(.02, .055) * smooth(.42, .05, t) + r.uniform(-.008, .012); out = r.uniform(.006, .026)
            f.add(tube([P - n * .035 + V(0, 0, .215), P - n * .012 + d * sp * .35 + V(0, 0, .11), P + n * out + d * sp + V(0, 0, -.015)], [w * .75, w, w * 1.35], [.022, .026, .030], n), .006); t += w * 1.9 + r.uniform(0, .014)
    return f.mesh()
def things(h=.005):
    """What she holds and what is bare, as meshes: left hand over the knee, right hand on the hilt, sword and scales, foot."""
    return [left_hand(h), right_hand(h), *sword_scales(), foot(h)]
def _obox(X, Y, Z, c, R, r):
    q = [np.abs(sum((a - np.float32(c[i])) * np.float32(R[i, k]) for i, a in enumerate((X, Y, Z)))) - np.float32(r[k]) for k in range(3)]; return (np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - .003).astype(np.float32)

def clay_all(h=.010, skin=.0035):
    """Everything in one closed skin: each part becomes a distance field on one grid, the nearest wins, one surface comes out. Answers mesh (v, q) in metres at her size."""
    import openvdb
    lo = V(-.90, -2.06, -.0175); n = np.ceil((V(.78, .06, 2.62) - lo) / skin).astype(int); G = []
    for v, q in [clay(h), woman_head(), pleats(), sleeve(), left_sleeve(), *falls(), *things()]: G.append(openvdb.FloatGrid.createLevelSetFromPolygons((v - lo) / skin, triangles=np.vstack([q[:, :3], q[:, [0, 2, 3]]]).astype(np.uint32), halfWidth=3.))
    out = openvdb.FloatGrid(background=3.)
    for k in range(0, n[2], 32):      # in slabs of height: memory
        D = np.full((n[0], n[1], min(32, n[2] - k)), 3, np.float32); d = np.empty_like(D)
        hard = np.full_like(D, 3)
        for i, g in enumerate(G): g.copyToArray(d, ijk=(0, 0, k)); to = hard if i >= len(G) - 6 else D; np.minimum(to, d, out=to)
        D = np.minimum(_u(np.where(D > 2.99, 99, D), np.where(hard > 2.99, 99, hard), np.float32(3)), 3).astype(np.float32)      # the hanging end, what she holds and what is bare (the last six) meet the cloth in a small round, no hairline between them
        np.maximum(D, (-(lo[2] / skin + k + np.arange(D.shape[2])))[None, None].astype(np.float32), out=D); out.copyFromArray(D, ijk=(0, 0, k))
    del G, g; r = .005 / skin; v, q = out.convertToQuads(r); g = openvdb.FloatGrid.createLevelSetFromPolygons(v, triangles=np.vstack([q[:, :3], q[:, [0, 2, 3]]]).astype(np.uint32), halfWidth=3.); X = [lo[i] + skin * np.arange(n[i]) for i in range(2)]
    w = (smooth(-.36, -.40, X[0])[:, None] * smooth(-1.42, -1.34, X[1])[None])[..., None]      # beside the sword and in the hanging cloth: grown by 5 mm and shrunk again, so every gap under 1 cm there is stone and no two skins nearly touch (dotted shadows in the walk)
    for k in range(0, int((1.10 - lo[2]) / skin), 32):
        D = np.empty((n[0], n[1], 32), np.float32); d = np.empty_like(D); out.copyToArray(D, ijk=(0, 0, k)); g.copyToArray(d, ijk=(0, 0, k)); np.minimum(D, d + (r + 3 * (1 - w)).astype(np.float32), out=D); out.copyFromArray(D, ijk=(0, 0, k))
    del g, D, d; v, q = out.convertToQuads(0.); del out; return keep_big(v * skin + lo, q)

def keep_big(v, q):
    """Only the largest connected piece: closed-in bubbles and crumbs go."""
    l = np.arange(len(v)); e = np.vstack([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 3]]])
    while True:
        m = np.minimum(l[e[:, 0]], l[e[:, 1]]); k = l.copy(); np.minimum.at(k, l[e[:, 0]], m); np.minimum.at(k, l[e[:, 1]], m); k = k[k]; k = k[k]
        if (k == l).all(): break
        l = k
    q = q[l[q[:, 0]] == np.bincount(l).argmax()]; u, i = np.unique(q, return_inverse=True); return v[u], i.reshape(-1, 4)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if a[0] == 'look': look(a[1], float(a[2].lstrip('b')) / 1000, a[2][0] == 'b', a[3:])
    elif a[0] == 'clay': v, q = clay_all(float(a[2]) / 1000 if len(a) > 2 else .010); np.savez(HERE / f'cache/clay_{a[1]}.npz', v=v.astype('f4'), q=q.astype('i4')); print('CLAY', len(q), 'quads', v.min(0).round(3), v.max(0).round(3))      # no Blender, no queue: python3.13 parts/statues/women.py clay mon_justice [voxel in mm]
    elif a[0] == 'paint': repaint(a[1])      # without Blender: python3.13 parts/statues/women.py paint mon_justice
    elif a[0] == 'all':      # one queue job: body fields for the previews, the bake of the shared code, the test scene and the four test pictures (cache/women_look/<name>_r_<view>.png)
        import runpy, sculpt
        for w in a[1:]: sculpt.run(w, *SIZE[w])
        test()
        for w, key, args in [(w, *k) for w in a[1:] for k in shots(w).items()]: sys.argv = ['blender', '--', '--parts', 'statues/test_women', '--out', str(LOOK / f'{w}_r_{key}.png'), *args]; runpy.run_path(str(HERE.parents[1] / 'tools/render.py'), run_name='__main__')['lock'].close()      # render.py holds the render lock until its process ends: closed here, or the second picture waits for the first for ever
    elif a[0] in ('shots', 'repaint'):      # only the test scene and its pictures again (all, or the views named), from the bake that is there; repaint: paint first, from the masks in $STATUES_MASKS
        import runpy
        if a[0] == 'repaint': import sculpt; sculpt.repaint(a[1])
        test()
        for key in a[2:] or SHOTS: sys.argv = ['blender', '--', '--parts', 'statues/test_women', '--out', str(LOOK / f'{a[1]}_r_{key}.png'), *shots(a[1])[key]]; runpy.run_path(str(HERE.parents[1] / 'tools/render.py'), run_name='__main__')['lock'].close()
    else:      # in Blender: pose the body and leave its field for every voxel size asked (b4 = the head's ball at 4 mm)
        for x in a[1:]:
            if x[0] == 'b': c, r = whole.head; figure(a[0], float(x[1:]) / 1000, (*(c * SC), 2 * r * SC))
            else: whole = figure(a[0], float(x) / 1000)
