# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared tools for the four standing men on the south front of the Arco da Rua Augusta (parts/arch/FIGURES.md, orders arch_man_*), limestone, as distance fields; the men themselves: vasco.py, marques.py, outer.py. Frame: x his left (east), he looks to -y (south), z 0 = the block. Worked at eight heads high, model.SIZE makes them right.
Poses and clothes seen in photos 407, 418, 488; faces invented; no shape is computed from a photo. ww(h) Viriato, w(h) Vasco da Gama, e(h) Marquês de Pombal, ee(h) Nuno Álvares Pereira."""
import pathlib, sys
P_ = pathlib.Path(__file__).resolve().parents[1]; [sys.path.insert(0, str(P_ / k)) for k in ('king_jose', 'pombal') if str(P_ / k) not in sys.path]
import numpy as np
from horse import *
from people import person, sdf
from cloth import *
from groups import waves, eyes, tress
from top import wound, sheet, tools, ringlet
from south import hair, lines, column, solid
pi = np.pi; LO, HI = (-2.0, -1.75, -.12), (2.0, 1.55, 8.75)
FACE = dict(nose=.8, big=1.10, bridge=.05, jaww=1.04, socket=.004, brow=.003, chin=.003, cheek=.002)
FAT = (('hand', 1.28), ('thumb', 1.2), ('index', 1.2), ('middle', 1.2), ('ring', 1.2), ('little', 1.2), ('fore', 1.08), ('upper', 1.08))
S = 4.6
class Man:
    """The posed body in its field with short names for its joints; hands and head stay as they are, the clothes go over the rest."""
    def __init__(s, h, hip, look, arms, legs, fat=(), face=FACE, chest=(.0, 0, 1), pelvis=(0, 0, 1), neck=-.26, short=.55):      # pelvis, chest: their up directions (weight on one leg); neck: how far it leans forward, so the chin sits low
        s.F = Field(LO, HI, h); s.T, s.E = tools(s.F); sq = lambda f, u: (np.asarray(f, float) - np.asarray(u, float) * np.dot(f, u) / np.dot(u, u), np.asarray(u, float))
        M, s.b, s.W = person('male', S, hip, *(sq(*q) for q in (((0, -1, 0), pelvis), ((0, -1, 0), (A(*pelvis) + A(*chest)) / 2), ((0, -1, 0), chest), ((look[0] * .4, -1, 0), (0, neck, 1)), (look, (0, -.06, 1)))), arms, legs, face, FAT + tuple(fat), 1.10, lambda b: b.long.update(neck=short))      # short: the neck's length, the head sits low between the shoulders
        [s.F.solid(v, f, .01) for v, f in M]
        s.R = s.b.rot_of('head')
    def J(s, n): return s.W(s.b.head_of(n))
    def H(s, *p): return s.W(s.b.to('head', A(*p) + s.b.eye))
    def leg(s, t): return s.J('thigh' + t), s.J('shin' + t), s.J('foot' + t)
    def arm(s, t): return s.J('upper' + t), s.J('fore' + t), s.J('hand' + t)
    def foot(s, t):      # (middle of the ankle on the ground, its direction, side to the right of it)
        R = s.b.rot_of('foot' + t); f = unit((R @ A(0, -1, 0)) * A(1, 1, 0)); a = s.J('foot' + t); return A(a[0], a[1], 0), f, np.cross(f, A(0, 0, -1))
def shoe(m, t, up=.0, r=.17, buckle=False, boot=False):
    F, T, E = m.F, m.T, m.E; B, f, sd = m.foot(t); B = B + A(0, 0, up)
    T([B - f * .24 + A(0, 0, .20), B + f * .15 + A(0, 0, .22), B + f * .60 + A(0, 0, .14), B + f * .92 + A(0, 0, .10)], [r, .20, .23, .14], [.20, .24, .16, .10], (0, 0, 1), .04); T([B - f * .30 + A(0, 0, .02), B + f * .3 + A(0, 0, .02), B + f * .72 + A(0, 0, .02), B + f * 1.0 + A(0, 0, .02)], [.15, .17, .25, .13], .035, (0, 0, 1), .008)
    if buckle: c = B + f * .32 + A(0, 0, .36); E(c, (.13, .08, .05), .01); T([c - sd * .2 - A(0, 0, .16), c - sd * .1, c + sd * .1, c + sd * .2 - A(0, 0, .16)], .05, .025, f, .008)
def sleeve(m, t, r, H=.06, w=.07, to=1., cuff=0., end=.85):
    """Cloth on the arm of side t from the shoulder to the part `to` of the forearm; cuff: width of a turned-back cuff."""
    sh, el, wr = m.arm(t); d = 1 if t == 'L' else -1; u, f = unit(el - sh), wr - el; ax = [sh + A(-d * .10, 0, .05), sh + u * .20, (sh + el) / 2, el - u * .12, el + unit(f) * .12, el + f * to]
    wound(m.F, ax, [r * .84, r * 1.05, r, r * .96, r * (.92 + end) / 1.77 * .96, r * end], [(.04, d * 2.4, .44, -d * .3, -.04, .9), (.20, d * 3.2, .58, d * .3, -.03, 1.1), (.34, d * .9, .62, -d * 1.4, .04, 1.), (.62, d * 2.2, .44, d * .2, .03, .9), (.54, d * 2.9, .72, -d * .2, .02, 1.1), (.66, d * 2.3, .80, -d * .9, 0, .9)], H, w, .04)
    if cuff: m.T([el + f * (to - .30), el + f * to], r * end + cuff, k=.004)      # flat straight cuff
def limbcloth(m, t, r0, r1, to, H=.045, w=.07):
    """Close breeches or hose on leg t, to = part of the shin they reach."""
    hp, kn, an = m.leg(t); d = 1 if t == 'L' else -1; g = np.linspace(0, 1, 5); ax = [hp + (kn - hp) * x for x in (.05, .3, .55, .8, .97)] + [kn + (an - kn) * to * .5, kn + (an - kn) * to]
    wound(m.F, ax, np.interp(np.linspace(0, 1, 7), [0, 1], [r0, r1]), [(.10, d * 1.6, .74, d * .3, .02, 1.), (.22, d * 1.0, .84, -d * .2, .02, .9), (.05, d * .6, .62, -d * .6, .02, .8), (.40, d * 2.2, .88, d * 1.2, .01, .8), (.70, -d * 1.2, .82, d * .9, .02, .8)], H, w)
def rock(m, c, r, seed, k=.03):
    """A broken block: an uneven lump cut by a few planes."""
    g = np.random.default_rng(seed); r = np.asarray(r, float); q = [unit(v) for v in g.normal(size=(16, 3))]; c = np.asarray(c, float); e = g.uniform(.66, .95, 16); lo, hi = c - r - .1, c + r + .1
    m.F.add((lo, hi, lambda X, Y, Z: (np.maximum.reduce([((X - c[0]) / r[0] * n[0] + (Y - c[1]) / r[1] * n[1] + (Z - c[2]) / r[2] * n[2]) - x for n, x in zip(q + [-v for v in q], np.r_[e, e[::-1]])]) * r.min() + .035 * np.sin(9 * X + 5 * Z) * np.sin(8 * Y - 6 * Z + 2) + .02 * np.sin(21 * X - 13 * Y) * np.sin(19 * Z + 7 * X)).astype('f4')), k)
def back(m, rows, folds, **kw): return sheet(m.F, rows, folds, **kw)      # cloak or coat, rows from the shoulder down
def pleat(m, line, r, deep, n, k): m.F.add(tube(line, np.asarray(r) + .04, None, (0, -1, 0), 6, info=True), k, disp=lambda X, Y, Z, U: .04 - deep * (1 - np.abs(np.sin(U[1] * n / 2)) ** .5), m=.12)      # round cloth in panes with n slits
def pleats(n, seed, H=.11, w=.13, born=.05, lean=.12, a0=-pi, a1=pi):
    """Folds for column(): n of them round the body, uneven in place, height and beginning."""
    g = np.random.default_rng(seed); return [(a, a * 1.02 + g.normal(0, lean), H * g.uniform(.7, 1.25), w * g.uniform(.75, 1.25), born + g.uniform(0, .25)) for a in np.linspace(a0, a1, n, endpoint=a1 - a0 < 6) + g.uniform(-.09, .09, n)]
def fullbeard(m, long=.075, wide=.060, seed=3):
    """Beard as one mass from cheek to cheek with wavy locks over it, and a moustache."""
    F, H = m.F, m.H; g = np.random.default_rng(seed); z1 = -.098 - long; F.add(tube([H(0, .012, -.078), H(0, .006, -.105), H(0, .002, z1 + .02), H(0, .004, z1)], np.array([wide * .95, wide, wide * .62, .012]) * S, np.array([.040, .040, .030, .010]) * S, m.R @ A(0, 1, 0), 6), .05)
    for d in (1, -1): F.add(tube([H(d * .066, .045, -.010), H(d * .064, .028, -.045), H(d * .045, .010, -.085)], [.05, .09, .13], None, None, 4), .04)
    for i, x in enumerate(np.r_[np.linspace(-1, 1, 9), np.linspace(-.7, .7, 6)]): lay = i > 8; sw = .006 * g.choice((-1, 1)); y = lambda q: -.030 - .006 * lay + .050 * q * q; F.add(tube([H(x * wide * f + sw * np.sin(3 * u + i), y(x * f) + dy, -.075 - .012 * lay - (z1 * -1 - .080) * (1 - .35 * x * x) * u) for u, f, dy in ((0, 1, .004), (.35, 1.0, -.002), (.7, .75, .004), (1, .50, .014))], np.array([.050, .062, .055, .015]) * g.uniform(.85, 1.15), None, None, 4), .012)
    for d in (1, -1): F.add(tube([H(d * .003, -.030, -.058), H(d * .020, -.026, -.062), H(d * .040, -.010, -.080), H(d * .046, -.006, -.100)], [.035, .055, .050, .015], None, None, 4), .012)
def neckcap(m): m.T([m.H(0, .06, -.02), m.H(0, .07, -.12)], [.26, .30], k=.05)

def turn(ax, a):      # rotation about ax by a
    x, y, z = unit(A(*ax)); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def slab(m, c, half, ax=(0, 0, 1), a=0., k=.02, edge=.03, **kw): m.F.add(solid(c, half, turn(ax, a), edge, **kw), k)      # squared or broken block with flat faces
def traps(m, r=.19, up=.06):
    """Cloth and muscle from the neck to the shoulder point: the shoulder line rises and the neck reads short."""
    n = (m.J('neck') + m.J('head')) / 2 + A(0, .06, 0)
    for t in 'RL': sh = m.J('upper' + t); m.T([n, (n + sh) / 2 + A(0, .04, up), sh + A(0, .03, up)], [r, r * .95, r * .8], k=.06)

def plinth(m, wide=1.):
    """One low plinth over the whole block, its edge a little uneven, so that no foot or stone floats."""
    for c, r, a in (((0, -.075, .05), (1.58, 1.11, .07), .0), ((.03, -.05, .04), (1.55, 1.10, .07), .025), ((-.04, -.09, .03), (1.54, 1.09, .07), -.03)): slab(m, c, (r[0] * wide, *r[1:]), (0, 0, 1), a, .02)
    return m.F

def check(*men):
    """Quick build of each man: does it stand in its block?"""
    for f in men: F = f(.06); v, _ = F.mesh(); v = np.asarray(v); print(f.__name__, len(v), v.min(0).round(2), v.max(0).round(2), 'widest at z', v[abs(v[:, 0]).argmax()].round(2)); assert 7.6 < v[:, 2].max() < 8.7 and abs(v[:, 0]).max() < 1.68 and -1.5 < v[:, 1].min() and v[:, 1].max() < 1.12
