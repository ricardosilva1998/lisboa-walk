# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two giants of the war memorial (BRIEF.md) under the stone, south and north, each on rough rock: giants(h), by the tools of parts/king_jose and parts/pombal. Frame of BRIEF.md; preview: look.sh."""
import pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / p) for p in ('king_jose', 'pombal')]; sys.dont_write_bytecode = True
from west import *
import south as SO
from groups import waves, eyes, flag
from cloth import cloth

def rock(F, lo, hi, seed, n, top=.22):
    """Rough rock that fills a block's top: a slab and broken lumps on it."""
    lo, hi = A(*lo), A(*hi); c = (lo + hi) / 2; F.add(solid((c[0], c[1], lo[2] + top / 2), ((hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2, top / 2 + .04), None, .05), .02); g = np.random.default_rng(seed)
    for i in range(n): p = lo + (hi - lo) * g.random(3) * (1, 1, .55); r = g.uniform(.16, .34, 3) * (1, 1, .7); stone(F, p, r, seed * 50 + i, k=.08)


FACE_G = dict(nose=1., big=1.08, bridge=.10, jaww=1.10, bone=.004, socket=.005, brow=.006, fold=.002, chin=.005, cord=.004); HEAVY = (('upper', 1.65), ('fore', 1.55), ('thigh', 1.65), ('shin', 1.55), ('chest', 1.28), ('spine', 1.45), ('pelvis', 1.35), ('foot', 1.25), ('hand', 1.2)); LEAN = tuple({**dict(HEAVY), 'upper': 1.3, 'fore': 1.25, 'thigh': 1.45, 'pelvis': 1.2}.items()); SC = 2.85; BIG = .95
def short(b): b.long.update(neck=.5)      # the head sinks between the shoulders

def crop(G, b, W, seed):
    """Short hair that leaves the ears free: a cap with shallow curls carved in, closed (loose locks left holes that showed as dark dots from 25 m)."""
    s = np.linalg.norm(W(A(1, 0, 0)) - W(A(0, 0, 0))) * b.big; c, cap = A(0, .096, .050), A(.0775, .0965, .0890); C = W(b.to('head', c + b.eye)); R = b.rot_of('head')
    def curls(x, y, z, _):
        u = [((x - f4(C[0])) * f4(R[0, i]) + (y - f4(C[1])) * f4(R[1, i]) + (z - f4(C[2])) * f4(R[2, i])) / f4(s) for i in range(3)]; q = [170 * u[i] + seed + 2.1 * np.sin(95 * u[i - 1] + i) + 1.3 * np.sin(140 * u[i - 2]) for i in range(3)]; return f4(.0032 * s) * (np.abs(np.sin(q[0] + .6 * q[2])) + np.abs(np.sin(q[1] - .5 * q[2])) - f4(1.2))
    G.add(ell(C, cap * s, R), .010, disp=curls)

def back(G, J, front, cords=True):
    """Broad, tense upper back: the muscle from the neck to both shoulders, the two shoulder blades, the long cords beside the spine; the neck sinks into it."""
    o = -unit(A(*front)); L, Q, n = J('upperL'), J('upperR'), J('neck'); m = (L + Q) / 2; e = unit(L - Q); o = unit(o - e * (o @ e)); d = np.cross(e, o); d = d if d @ (J('chest') - m) > 0 else -d; w = np.linalg.norm(L - Q) / 2
    P = lambda x, y, z: m + e * x * w + o * z + d * y; T = lambda q, r, k=.04, **kw: G.add(tube([P(*v) for v in q], r, None, None, 6), k, **kw)
    G.add(ell(P(0, .10, .08), (w + .14, .27, .42), np.stack([e, o, d], 1)), .14)      # the mass; o * .35 is its surface
    for s in (1, -1):
        G.add(tube([n + o * .04, P(s * .45, -.08, .25), P(s * 1.0, -.02, .16)], [.12, .15, .12], None, None, 6), .08); T([(s * .82, .02, .27), (s * .62, .22, .30), (s * .40, .42, .22)], [.07, .11, .05], .08); 
        if cords: T([(s * .17, -.06, .24), (s * .17, .22, .25), (s * .18, .55, .14)], [.05, .08, .05], .12); T([(s * .30, .02, .375), (s * .33, .22, .36), (s * .28, .44, .28)], [.015, .030, .015], .03, sub=True)
    T([(0, -.12, .37), (0, .20, .375), (0, .55, .25)], [.02, .035, .02] if cords else [.012, .020, .012], .04 if cords else .08, sub=True)

def dress(G, J, b, W, seed, rows, to=(.90, .90), belt=.42, flesh=1.45, amp=.08, start=.25):
    """What both wear and show: cloth wrapped round hips and thighs, one heavy length of it falling to the rock (rows of cloth()), then arms, muscles, short hair, the lines of the face."""
    if to: SO.loins(G, J, to, seed, .37, belt, folds=6, amp=.06)
    cloth(G, rows, th=.03, folds=6 if to else 9, amp=amp, width=.07 if to else .05, seed=seed, start=start, sway=.05, hem=.02, k=.03)
    limbs(G); [muscles(G, J, d, flesh) for d in 'LR']; crop(G, b, W, seed); lines(G, b, W, 1.1, 1.2)

def south(F):
    """South giant (photo 275): kneels on his right knee facing the avenue, left knee up at the east edge, trunk folded level over it under the stone, head hanging between the shoulders and turned to the south, left fist under the chin."""
    with part(F, (-1.33, -3.2, 1.25), (1.75, -.55, 4.78)) as G:
        b, W, J = man(G, (-0.47, -1.28, 3.09), (((1.00, -0.09, 0.01), (0.12, 0.48, 0.85)), ((0.73, -0.29, -0.63), (0.00, 0.13, -0.07)), ((0.05, -0.02, -1.00), (0.63, -0.36, 0.48)), ((-0.30, -0.17, -0.88), (0.26, -0.42, -1.13)), ((-0.45, -0.66, -0.54), (0.72, -0.29, 0.09))),      # by measure/joints.py south fit
            {1: ((.80, -1.40, 2.90), (.3, .6, -.6), (-.2, -.5, .8), (-.6, .6, 0), (.9, .9, .9)), -1: ((.45, -1.80, 3.00), (-.5, -.8, .6), (.6, .3, -.4), (0, 0, -1), (.7, .7, .7), .6)},
            {1: ((0.76, -1.50, 1.70), (0.78, -0.77, 0.71), (.5, -.85, 0)), -1: ((-0.76, -2.59, 1.69), (0.54, 0.35, 0.09), (-.15, -.45, -.9))}, SC, FACE_G, HEAVY, BIG, edit=short)
        back(G, J, (.01, -.09, -1))
        dress(G, J, b, W, 19, [[(-.34, -1.80, 2.95), (-.10, -1.80, 2.98), (.12, -1.72, 2.96), (.32, -1.50, 2.9)], [(-.22, -2.05, 2.30), (.05, -2.02, 2.35), (.28, -1.86, 2.35), (.45, -1.55, 2.35)], [(-.30, -2.35, 1.80), (.02, -2.25, 1.82), (.35, -2.02, 1.82), (.55, -1.62, 1.82)], [(-.55, -2.62, 1.48), (-.05, -2.58, 1.48), (.42, -2.25, 1.48), (.70, -1.75, 1.48)]], (.90, .62))

def north(F):
    """North giant (photo 263): faces the die with chest and cheek against it, back out to the north, trunk leaning east; right arm out to the west with the hand flat on the stone above, right leg set far out west, left knee on the rock."""
    with part(F, (-1.33, .55, 1.25), (1.75, 3.2, 4.78)) as G:
        b, W, J = man(G, (-0.20, 1.47, 2.78), (((0.07, -1.00, -0.18), (0.69, -0.05, 0.77)), ((0.08, -0.97, -0.42), (0.02, -0.03, -0.07)), ((-0.34, -0.87, -0.23), (0.28, -0.16, 0.70)), ((0.25, -0.61, -0.44), (0.22, -0.44, -0.19)), ((-0.80, -0.27, -0.45), (0.62, 0.20, 0.42))),      # by measure/joints.py north fit; head turned in to the die, the face hidden (263)
            {-1: ((-.15, 1.02, 3.95), (-1, .5, -.3), (.2, 0, 1), (0, -1, 0), (.05, .05, .05), .6), 1: ((.75, 1.25, 2.50), (.5, 1, 0), (0, 0, -1), (0, -1, 0), (.6, .7, .6))},
            {-1: ((-0.71, 2.04, 1.74), (-0.42, -0.25, -0.08), (-.6, .5, -.1)), 1: ((0.50, 2.40, 1.62), (0.60, 0.30, -1.00), (0, 1, -.6))}, SC, FACE_G, LEAN, BIG, edit=short)
        back(G, J, (.1, -.95, -.40), False)
        h, v = J('thighL'), J('shinL') - J('thighL'); SO.sheets(G, tube([h - v * .05, h + v * .5], [.34, .30]), .06); SO.tubecloth(G, [h - v * .05, h + v * .5, h + v * .95], [.37, .35, .31], .025, seed=21, folds=6, amp=.06, width=.026, start=.3, th=.016, hem=.012, m=9, sway=.10, k=.014)      # left thigh, he kneels on it
        # one cloth from the waist over hip and right thigh, falling in slanting folds to the rock (263); columns from the knee in the west to the flank in the east
        dress(G, J, b, W, 21, [[(-1.15, 1.30, 2.62), (-.80, 1.42, 2.97), (-.40, 1.52, 3.33), (-.05, 1.70, 3.28), (.25, 1.82, 3.02)], [(-1.15, 1.64, 2.38), (-.80, 1.82, 2.64), (-.42, 1.94, 2.90), (-.05, 1.98, 2.80), (.28, 1.94, 2.65)], [(-1.02, 1.68, 2.15), (-.72, 1.92, 2.27), (-.38, 2.08, 2.30), (0, 2.12, 2.25), (.32, 2.04, 2.20)],
            [(-.94, 1.72, 1.98), (-.62, 2.14, 1.80), (-.32, 2.30, 1.80), (.02, 2.30, 1.80), (.36, 2.17, 1.82)], [(-.88, 1.72, 1.84), (-.54, 2.34, 1.48), (-.25, 2.55, 1.46), (.10, 2.55, 1.46), (.45, 2.32, 1.46)]], None, flesh=1.1, amp=.07, start=.12); e = J('foreR'); m = (J('upperR') + J('handR')) / 2; G.add(ell(e + unit(e - m) * .05, (.085,) * 3), .08)      # point of the raised elbow

def giants(h=.03, which=(-1, 1)):
    F = Field((-1.36, -3.25, 1.2), (1.8, 3.25, 4.8), h)      # east to 1.8: both heads reach out past the die
    for sg in which: y = sorted((sg * 1.0, sg * 2.92)); rock(F, (-.88, y[0], 1.24), (.88, y[1], 1.70), 8 + sg, 26, .22); rough(F, (-.95, y[0] - .1, 1.2), (.95, y[1] + .1, 2.3), .022, 8, 40, 5 + sg); (south if sg < 0 else north)(F)      # the rock roughened before the figure stands on it
    return F
def s(h=.03): return giants(h, (-1,))      # one giant alone, for quick looks
def n(h=.03): return giants(h, (1,))
