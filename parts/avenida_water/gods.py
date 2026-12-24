# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two stone river gods of the ponds, sculpted with the kit of the arch's river gods (parts/statues/arch_river.py and arch_out.py, read only). Photos avenida-405 (west) and avenida-257 (east), for looking only: faces are invented.
Both wear cloth from the waist to below the knees at every stage. Units of the kit, front to -y; UNIT metres each; x and z were read off the photos (x = (px - 760) / 350 in the 4 x crop of 405).
PY = Blender's python:  PY parts/avenida_water/gods.py west|east [save|saved] <out.png> front|left|right|back|head|rim ...      pictures without Blender; `save` thins them into cache/god_<name>.npz"""
import math, os, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'statues')); sys.dont_write_bytecode = True
import arch_out as o
import arch_river as r
from arch_river import K, V, Field, ell, spline, smooth, turn, trunk, arm, leg, foot, hand, urn, face, tress
o.CACHE = HERE / 'cache'; o.SUFFIX = ''
UNIT = .50                                    # metres per unit: about 1.7 times life size (405, against the fence)

class God(r.God):
    def __init__(s, h): s.g, s.h = 1, h; s.f = Field(V(-2.6, -1.75, -1.5) / K, V(2.6, 1.15, 2.3) / K, h / K); s.body = s.f; s.parts = [(s.f, 0, 1)]
    def folds(s, F):
        for P, w, u in F: s.fold(P, w, u)

def wreathed(s, C, R, rng, wind):
    """Thick wet hair: rolls of it lie across the brow and round the skull like a turban, swept to one side (wind), short waves to the neck."""
    s.ball(C + R @ V(0, .13, .12), (.300, .355, .325), R, .04); at = lambda az, el, f=1.: (math.sin(az) * math.cos(el) * .335 * f, .11 - math.cos(az) * math.cos(el) * .385 * f, .10 + math.sin(el) * .375 * f)
    for j, (e0, e1, w, a0) in enumerate(((.30, .52, .064, -1.75), (.16, .30, .060, -1.7), (.62, .78, .064, -1.9), (.86, .60, .058, -1.5), (.95, 1.10, .064, -2.0), (1.25, 1.0, .060, -1.8))):      # the rolls over the brow and higher up
        t = np.linspace(0, 1, 7); P = [at(wind * (a0 + 3.6 * u), e0 + (e1 - e0) * u + .07 * math.sin(5 * u + j), 1.10 + .03 * (j % 2)) for u in t]; tress(s, C, R, P, [w * .5, w, w * 1.1, w * 1.1, w, w * .8, w * .3], .30, .030, j * 1.3, rng=rng)
    for l in (-1, 1):
        for j, az in enumerate((1.25, 1.6, 1.95, 2.3, 2.65, 3.0)):
            P = [at(l * az, .75, 1.08), at(l * az, .35, 1.14), at(l * az, -.05, 1.12), at(l * (az + .05), -.55, 1.12), at(l * (az + .08), -1.0 - .1 * (j % 2), 1.55 if az > 2 else 1.35)]; tress(s, C, R, P, [.03, .058, .060, .052, .014], .24, .034, j * .9 + l, rng=rng)

def longbeard(s, C, R, rng, ends, n=30):
    """Long wet beard: locks from cheeks, lip and chin that fall free and then lie on the chest; ends = [(x, z, share)] where its tongues end, in the figure's frame."""
    ys = np.linspace(-1.7, 1.0, 270); inside = lambda f, q: np.where(np.all((q > f.lo) & (q < f.lo + (np.array(f.d.shape) - 1) * f.h), 1), f.at(q), 9.)
    def front(x, z, last, both):
        q = np.column_stack([ys * 0 + x, ys, ys * 0 + z]) / K; d = inside(s.body, q); d = np.minimum(d, inside(s.f, q)) if both else d; i = np.nonzero(d < 0)[0]; return ys[i[0]] if len(i) else last
    chin = C + R @ V(0, -.25, -.36)
    s.ball(C + R @ V(0, -.17, -.38), (.20, .15, .19), R, .06)
    for l in (-1, 1): s.ball(C + R @ V(l * .19, -.09, -.24), (.07, .15, .17), R, .06); s.ball(C + R @ V(l * .125, -.20, -.27), (.09, .10, .12), R, .05)
    for xe, ze, w in ends:      # the mass under the locks
        t = np.linspace(0, 1, 7)[1:]; x = chin[0] + (xe - chin[0]) * t ** .8; z = chin[2] - .10 + (ze + .16 - chin[2]) * t; y = [min(front(a, b, chin[1], False), chin[1] + .16 + .30 * u) - .02 for a, b, u in zip(x, z, t)]
        s.bar([chin + V((xe - chin[0]) * .15, .02, 0), *np.column_stack([x, y, z])], np.array([.13, .15, .16, .155, .13, .09, .04]) * (.55 + .45 * w), [.08, .085, .08, .07, .06, .045, .02], V(0, -1, .15), k=.07)
    total = np.cumsum([e[2] for e in ends]); total = total / total[-1]; todo = []
    for layer, (m, lift, wd) in enumerate(((n, .012, .050), (n * 2 // 3, .042, .040))):
        for i in range(m):
            u = (i + .5 + rng.uniform(-.3, .3)) / m; a = (u * 2 - 1) * (1.40 if layer == 0 else 1.0); xe, ze, w = ends[int(np.searchsorted(total, u))]; root = C + R @ V(.235 * math.sin(a), -.06 - .235 * math.cos(a), -.13 - .20 * math.cos(a) ** 2 - .05 * layer)
            xe += (u * 2 - 1) * .10 + rng.uniform(-.08, .08); ze += rng.uniform(-.03, .30) + .12 * abs(a); P = [root]; y = root[1]; bow = rng.uniform(-.05, .05) + .06 * np.sign(a) * abs(a)
            for t in (.12, .26, .42, .58, .74, .88, 1.): x, z = root[0] + (xe - root[0]) * t ** .8 + bow * math.sin(math.pi * t), root[2] + (ze - root[2]) * t; y = front(x, z, y, True); P.append(V(x, y - lift * (1 - .5 * t), z))
            P = np.array(P); P[1:-1, 1] = np.minimum(P[1:-1, 1], (P[:-2, 1] + P[2:, 1]) / 2 + .02); todo.append((P, np.array([.7, 1, 1.15, 1.2, 1.1, .9, .6, .12]) * wd, .40 * rng.uniform(.8, 1.4), .036 * rng.uniform(.6, 1.3), u * 9 + layer * 2))
    for P, w, lam, amp, ph in todo: tress(s, C, R, (P - C) @ R, w, lam, amp, ph, rng=rng)
    for l in (-1, 1): tress(s, C, R, [(l * .012, -.375, -.205), (l * .08, -.375, -.225), (l * .15, -.335, -.31), (l * .185, -.32, -.45), (l * .16, -.36, -.60)], [.028, .042, .044, .036, .010], .3, .018, .5, rng=rng, n=2)      # moustache

def head(s, C, R, neck, seed, ends, wind):
    s.part(C - (.75, 1.05, 1.95), C + (.75, .85, .72), .5); s.bar([neck, C + V(0, .14, -.30)], [.20, .22], k=.12); face(s, C, R, mouth=.015); rng = np.random.default_rng(seed); wreathed(s, C, R, rng, wind); longbeard(s, C, R, rng, ends); s.mask(C, R, 1.)

def west(h):
    """405: upright, both legs to his right, shins crossed; right hand on the thigh, left arm stretched over the jar the water runs from."""
    s = God(h); p, L = s.p, s.L; B = V(0, .15, .50); SR, SL = trunk(s, B, turn(4, 2, 2), (.0, .05), .60); s.bar([B + V(.02, .06, 1.22), B + V(.03, -.02, 1.56)], [.23, .21], k=.15)
    leg(s, p(-.28, .08, .42), p(-1.66, -.18, .32), p(-1.88, -.36, -.86)); leg(s, p(.22, -.02, .38), p(-1.16, -.66, -.02), p(-1.62, -.62, -1.02))
    foot(s, p(-1.86, -.28, -1.14), p(-2.10, -1.02, -1.26), V(1, 0, 0)); foot(s, p(-1.60, -.52, -1.28), p(-1.70, -1.30, -1.40), V(-1, 0, 0))
    # cloth: one mass over the lap and both thighs, round the knees and down to the calves, its end hanging between and over the seat
    s.bar(L((.50, .05, .52), (.20, -.26, .60), (-.25, -.30, .62), (-.55, .0, .60)), [.20, .19, .19, .18], k=.12); s.bar(L((.30, .02, .36), (-.45, -.08, .42), (-1.15, -.18, .38), (-1.72, -.20, .28)), [.40, .40, .33, .29], k=.10); s.bar(L((.28, -.12, .28), (-.45, -.42, .16), (-1.16, -.68, -.02)), [.40, .37, .31], k=.10)
    s.bar(L((-1.70, -.22, .24), (-1.80, -.30, -.20), (-1.86, -.36, -.52)), [.27, .235, .22], k=.08); s.bar(L((-1.16, -.70, -.04), (-1.36, -.72, -.36), (-1.50, -.70, -.66)), [.29, .245, .22], k=.08)
    s.bar(L((-1.36, -.56, .16), (-1.55, -.64, -.22), (-1.68, -.66, -.66)), [.36, .36, .38], [.20, .19, .16], V(-.25, -1, 0), k=.12); s.bar(L((-2.02, -.46, -.62), (-1.80, -.76, -.70), (-1.50, -.88, -.74), (-1.28, -.74, -.70)), [.05, .055, .055, .05], k=.03)      # the sheet across both shins and its hem
    s.bar(L((.35, -.34, .30), (.10, -.52, -.02), (-.35, -.66, -.28), (-.85, -.72, -.42)), [.20, .24, .24, .16], [.13, .15, .15, .10], V(0, -1, .2), k=.10)
    s.bar(L((.42, .02, .20), (.62, -.10, -.15), (.72, -.16, -.50)), [.26, .28, .24], [.14, .14, .10], V(0, -1, 0), k=.10)      # the end that falls over the rock beside the jar
    urn(s, p(.92, -.62, .66), V(.02, -1, -.10), .30)
    E = p(1.24, .02, 1.16); W = p(1.72, -.26, .80); arm(s, SL, E, W, V(.3, -.6, .8)); F = p(-.94, .10, .98); W2 = p(-.70, -.34, .84); arm(s, SR, F, W2, V(-.3, -1, 0)); s.body = s.f
    s.folds(WEST); hand(s, W, p(.60, -.35, -.62), V(.55, -.35, .72), -1, (.25, .45, .35), .03, size=1.08); hand(s, W2, p(.22, -.80, -.26), V(-.15, -.30, 1), -1, (.75, .55, .3), .03, size=1.10)
    head(s, V(.05, -.14, 2.32), turn(9, 15, 2), B + V(.02, .10, 1.20), 7, ((-.24, 1.28, 1.), (.02, .86, .8), (.34, 1.16, 1.)), 1); return s
WEST = [([(.42, .60), (.05, .74), (-.35, .76), (-.70, .72)], .06, .08), ([(.34, .46), (-.10, .58), (-.60, .60), (-1.10, .60), (-1.55, .52)], .055, .075), ([(.20, .34), (-.30, .40), (-.80, .42), (-1.35, .40), (-1.75, .30)], .05, .07), ([(.25, .20), (-.20, .16), (-.65, .10), (-1.05, .12)], .055, .075),
        ([(.12, .06), (-.35, -.05), (-.80, -.14), (-1.20, -.10)], .05, .075), ([(.05, -.10), (-.40, -.26), (-.90, -.32), (-1.30, -.24)], .05, .07), ([(-1.52, .34), (-1.66, .02), (-1.72, -.30), (-1.80, -.66)], .05, .085), ([(-1.86, .28), (-1.96, -.02), (-1.96, -.32), (-2.0, -.56)], .04, .055),
        ([(-1.00, .10), (-1.18, -.16), (-1.30, -.42), (-1.44, -.70)], .045, .07), ([(-1.26, .08), (-1.38, -.14), (-1.46, -.40), (-1.60, -.66)], .045, .06), ([(-1.40, .20), (-1.52, -.06), (-1.60, -.36), (-1.66, -.70)], .05, .085), ([(-.80, .24), (-1.02, .10), (-1.20, .16)], .035, .05),
        ([(.50, .26), (.58, -.04), (.60, -.32), (.66, -.60)], .045, .065), ([(.66, .16), (.76, -.12), (.80, -.46)], .04, .055)]

def east(h):
    """257: bent forward, right forearm across the raised right knee, the hand hanging; left hand on the shaft of an oar behind a jar; left leg stretched to his left."""
    s = God(h); p, L = s.p, s.L; B = V(.10, .22, .48); T = turn(6, 13, -3); SR, SL = trunk(s, B, T, (-.02, .06), .60); s.bar([B + T @ V(0, .06, 1.22), B + T @ V(.02, -.08, 1.54)], [.23, .21], k=.15)
    leg(s, p(-.16, .06, .42), p(-.62, -1.12, .56), p(-.76, -.98, -.62)); foot(s, p(-.76, -.88, -.90), p(-.86, -1.66, -1.02), V(1, 0, 0)); leg(s, p(.36, .06, .40), p(1.52, -.56, .42), p(2.14, -.80, -.50)); foot(s, p(2.12, -.70, -.78), p(2.42, -1.34, -.96), V(-1, 0, 0))
    s.bar(L((.66, .10, .60), (.38, -.36, .66), (-.10, -.42, .66), (-.42, .0, .62)), [.20, .21, .21, .18], k=.08); s.bar(L((.0, .10, .40), (-.30, -.45, .46), (-.62, -1.10, .54)), [.42, .38, .30], k=.10); s.bar(L((.25, .10, .36), (.85, -.20, .38), (1.52, -.56, .40)), [.42, .38, .30], k=.10)
    s.bar(L((-.62, -1.12, .50), (-.70, -1.08, .05), (-.75, -1.02, -.36)), [.28, .25, .22], k=.08); s.bar(L((1.52, -.58, .38), (1.78, -.68, .04), (1.98, -.76, -.26)), [.28, .25, .21], k=.08)
    s.bar(L((-.50, -.62, .52), (-.05, -.50, .46), (.45, -.46, .44), (1.05, -.42, .48)), [.24, .34, .36, .24], [.20, .22, .22, .20], V(0, -1, .9), k=.16)      # the lap: one sheet from knee to knee
    s.bar(L((-.42, -.75, .36), (.05, -.72, .08), (.60, -.64, .0), (1.25, -.58, .22)), [.22, .30, .32, .24], [.13, .15, .15, .12], V(0, -1, .3), k=.12); s.bar(L((-.45, -.86, .10), (.0, -.82, -.24), (.50, -.76, -.36), (1.1, -.70, -.20)), [.20, .28, .28, .20], [.12, .13, .13, .10], V(0, -1, .2), k=.10)
    s.ball(p(1.22, .36, .78), (.52, .44, .42), None, .03); s.bar([p(1.72, .30, .80), p(1.94, .28, .80)], [.24, .26], k=.05); s.bar([p(1.96, .28 + .26 * math.cos(a), .80 + .26 * math.sin(a)) for a in np.linspace(0, math.tau, 17)], [.07] * 17, k=.02, n=2)      # the jar behind his hip, lying on its side
    E = p(-1.10, -.30, .88); W = p(-.42, -1.06, .98); arm(s, SR, E, W, V(-.2, -1, 0)); F = p(1.02, .36, 1.06); W2 = p(1.34, -.18, 1.32); arm(s, SL, F, W2, V(.3, -.5, .6))
    s.bar([p(1.50, -.22, 1.62), p(1.42, -.10, .90), p(1.34, .04, .10)], [.062, .062, .062], k=.02); s.body = s.f      # shaft of the oar
    s.folds(EAST); hand(s, W, p(.62, -.55, -.55), V(.1, -.62, .78), 1, (.45, .35, .3), .03, size=1.10); hand(s, W2, p(.62, -.55, .12), V(.45, .30, .85), -1, fist=True, size=1.05)
    head(s, B + T @ V(.03, -.22, 1.86), turn(12, 30, -4), B + T @ V(0, .08, 1.18), 11, ((-.18, 1.02, 1.), (.10, .84, .9), (.40, .98, 1.)), -1); return s
EAST = [([(.70, .74), (.30, .60), (-.10, .58), (-.42, .66)], .05, .07), ([(.55, .56), (1.0, .64), (1.45, .64)], .055, .075), ([(-.40, .54), (.05, .40), (.50, .38), (.95, .46)], .05, .075), ([(.40, .34), (.85, .46), (1.35, .48), (1.72, .36)], .05, .07), ([(-.36, .40), (.0, .24), (.45, .20), (.95, .30), (1.35, .34)], .055, .08), ([(-.42, .20), (.0, .04), (.50, -.02), (1.00, .06), (1.40, .18)], .05, .075),
        ([(-.44, .0), (.0, -.18), (.50, -.24), (1.05, -.14), (1.55, .06)], .05, .075), ([(-.42, -.18), (.05, -.38), (.55, -.44), (1.05, -.34)], .045, .06), ([(-.52, .60), (-.56, .30), (-.60, .0), (-.66, -.36)], .045, .065), ([(-.76, .56), (-.86, .24), (-.86, -.06), (-.88, -.36)], .04, .06),
        ([(1.62, .52), (1.80, .24), (1.90, -.02), (2.06, -.24)], .045, .06), ([(1.40, .40), (1.62, .12), (1.78, -.12), (1.90, -.34)], .045, .06)]
MAKE = {'west': west, 'east': east}; COUNT = ((3600, 190), (420, 12), (420, 12), (2100, 80), (900, 40))      # triangles near and far: body, hands, hair and beard, face
def fine(name, h=.03):
    P = MAKE[name](h).pieces(); k = np.cumsum([0] + [len(v) for v, _ in P]); return P, np.vstack([v for v, _ in P]), np.vstack([f + i for (_, f), i in zip(P, k)])
WARM, OLD, DARK, MOSS = (np.array(c, float) for c in ((176, 162, 138), (118, 110, 94), (58, 52, 43), (74, 78, 46)))      # warm grey-brown stone of 257 and 405; to be judged in the walk only
def stone(v, n, s):
    """Stone under trees: grey-brown, dark in folds and where rain runs, moss on what looks up. s = shade()."""
    big, run, fine = o.cloud(v, 1.1), o.cloud(v * (1, 1, .16), .20, 1), o.cloud(v, .08, 2); up = np.clip(n[:, 2], 0, 1); c = WARM * (1 + .06 * big + .04 * fine)[:, None]
    c = c + (OLD - c) * np.clip(.45 * up + .30 * np.clip(run + .3, 0, 1) + .25 * big + .20 * np.clip(n[:, 1], 0, 1), 0, .85)[:, None]; c = c + (MOSS - c) * np.clip(.55 * up ** 2 * np.clip(big + run + .25, 0, 1.2), 0, .5)[:, None]
    return c + (DARK - c) * np.clip(1.15 * s ** .9, 0, .9)[:, None]
o.stone = stone
def save(name):
    s = MAKE[name](.03); P = s.pieces(); o.save_parts(f'god_{name}', [(*q, *c) for q, c in zip(P, COUNT)]); [r.heal(f'god_{name}{e}', s, P) for e in ('', '_far')]
VIEWS = dict(front=((0, -16, 1.2), (0, 0, .6), 5.0), left=((13, -9, 1.0), (0, 0, .6), 5.0), right=((-13, -9, 1.0), (0, 0, .6), 5.0), back=((4, 15, 2), (0, 0, .6), 5.0), head=((1, -12, 1.0), (.05, -.2, 1.8), 2.2), rim=((-1.5, -13, -3.4), (0, 0, .7), 5.0))

if __name__ == '__main__':
    name, *A = sys.argv[1:]; out, *views = [a for a in A if a not in ('save', 'saved')]; save(name) if 'save' in A else None
    if A[0] in ('save', 'saved'): m = [(q[0], q[1], q[3], q[2]) for q in (o.read(f'god_{name}'), o.read(f'god_{name}_far'))]
    else: P, v, f = fine(name, float(os.environ.get('CELL', .035))); m = [(v, f, None, np.full((len(v), 3), 190.))]; print(name, [len(q) for _, q in P], v.min(0).round(2), v.max(0).round(2), flush=True)
    im = np.vstack([np.hstack([o.picture(None, v, f, *VIEWS[k][:2], VIEWS[k][2], 640, n=n, col=c) for k in views]) for v, f, n, c in m])
    import OpenImageIO as oi; w = oi.ImageOutput.create(out); w.open(out, oi.ImageSpec(im.shape[1], im.shape[0], 3, 'uint8')); w.write_image(np.ascontiguousarray(im)); w.close()
