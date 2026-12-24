# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two seated figures beside Glory on the Arco da Rua Augusta: arch_valour (west) and arch_genius (east). Order, places and photos: ARCH.md.
PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 (numpy and openvdb only, no bpy):
SLOT_HERE=1 python3 tools/slot.py $PY parts/statues/arch_pair.py look|save [valour|genius] [cell in mm] [--out <folder>] [--views 407,488,412,below,face,side,back] [--part body|head|lion|wings]
look: pictures of the fine shape; save: writes cache/arch_<name>_new.npz and ..._far_new.npz (arch_out.SUFFIX) and pictures of the saved files (near_<view>, far_<view>).
Frame of a figure: origin u -2.75 / 2.75, v -5.9, z 32.33 of the arch = the top of the low course. They sit on a seat .87 high (level with the block VIRTVTIBVS); the knees hang over the front of the
course (y -.86) and the feet reach the parapet coping (z -.95, front edge y -1.24). Sculpted at 1 / K, about life size (the kit's blends are made for people); all numbers here are metres at real size.
Joints were placed on the rays of the solved camera of photo 407 (parts/arch/cams.json) at a chosen depth: R7 below; check() prints how far the measured points land from the photos 407 and 488."""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import numpy as np
from sdf import Field, V, ell, smooth, spline, tube, unit

K = 3.6
ORIGIN = {'arch_valour': V(-2.75, -5.9, 32.33), 'arch_genius': V(2.75, -5.9, 32.33)}
ROOM = {'arch_valour': ((-2.65, -1.50, -1.0), (1.80, 1.60, 5.80)), 'arch_genius': ((-1.80, -1.50, -1.0), (2.65, 1.60, 5.55))}
SEAT, COURSE, COPING, EDGE = .87, -.86, -.95, -1.24      # seat top; front of the low course; top of the coping; its front edge
PART = {'lion': ((-2.65, -1.5, -.3), (-.55, 1.0, 1.9)), 'wings': ((-1.80, .2, -.3), (2.65, 1.6, 5.4))}      # rooms of parts that can be built alone (--part)
COUNT = {'arch_valour': dict(body=(6500, 1750), head=(3300, 600), lion=(2200, 450)), 'arch_genius': dict(body=(6600, 1750), head=(3300, 600), wings=(2100, 450))}      # triangles near, far: 12,000 and 2,800 a figure
CAMS = json.loads((HERE.parent / 'arch/cams.json').read_text())
CAMS['412'] = dict(size=[1920, 1277], cam=[21.26, -48.80, 1.70, -.4575, .6128, -.0563, 6141.8, 0.])      # fitted on thirteen points seen in 407, 488 and 412 (scratch fit412.py): good to about 5 pixels on the figures
# measured in the photos, pixels of the 1920 wide pictures: (407, 488); cache/arch_levels.py
SEEN = {'arch_valour': dict(crest=((758, 228), (815.7, 214)), chin=((764, 303), (820.7, 256)), knee=((762, 398), (818.3, 318.3)), toe=((585, 503), (746.7, 375)), elbow=((877, 362), (866.7, 291.7)), lion_nose=((588, 440), (755, 328.3)), lion_top=((645, 405), (771.7, 315)), spear=((680, 301), (780, 242.7))),
    'arch_genius': dict(hair=((1172, 241), (998.3, 224.3)), chin=((1174, 300), (997.3, 258.3)), knee_up=((1268, 370), (1038.3, 300)), knee_down=((1205, 405), (1011.7, 323.3)), toe=((1328, 495), (1065, 373.3)), hand=((1075, 435), (956.7, 336.7)), wing_e=((1208, 308), (1015, 253.3)), wing_w=((1068, 282), (956.7, 240)), cloth=((1155, 512), (995, 380)))}

def axes(c): u, v, e, h, p, r, f, sy = c; fw = V(math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), math.sin(p)); rt = V(math.cos(h), -math.sin(h), 0); return V(u, v, e), fw, rt, np.cross(rt, fw)
def project(k, P):
    """Pixels of points of the arch's frame in photo k."""
    c = CAMS[k]['cam']; W, H = CAMS[k]['size']; o, fw, rt, up = axes(c); r, f, sy = c[5:]; q = np.atleast_2d(P) - o; z = q @ fw; X, Y = f * (q @ rt) / z, f * (q @ up) / z; return np.stack([W / 2 + X * math.cos(r) + Y * math.sin(r), H / 2 + sy + X * math.sin(r) - Y * math.cos(r)], 1)
def R7(name, px, py, y):
    """The point of the figure's frame that photo 407 shows at pixel (px, py), at depth y."""
    c = CAMS['407']['cam']; W, H = CAMS['407']['size']; o, fw, rt, up = axes(c); r, f, sy = c[5:]; a, b = px - W / 2, py - H / 2 - sy; d = fw + (a * math.cos(r) + b * math.sin(r)) / f * rt - (-a * math.sin(r) + b * math.cos(r)) / f * up; O = ORIGIN[name]; return o + d * (y + O[1] - o[1]) / d[1] - O
v7 = lambda cx, cy, y: R7('arch_valour', 560 + cx / 4.194, 215 + cy / 4.194, y)      # read in a 4.2 times enlarged cut of 407 from (560, 215)
g7 = lambda cx, cy, y: R7('arch_genius', 1030 + cx / 4.333, 225 + cy / 4.333, y)      # and 4.3 times from (1030, 225)

def turn(yaw=0, pitch=0, roll=0):
    """Columns: the part's own left, back, up. yaw > 0 looks to +x (the figure's left), pitch > 0 bows forward, roll > 0 leans to +x."""
    y, p, r = np.radians([yaw, pitch, roll]); c, s = math.cos, math.sin
    return np.array([[c(y), -s(y), 0], [s(y), c(y), 0], [0, 0, 1]]) @ np.array([[c(r), 0, s(r)], [0, 1, 0], [-s(r), 0, c(r)]]) @ np.array([[1, 0, 0], [0, c(p), -s(p)], [0, s(p), c(p)]])
def rbox(lo, hi, r=.1):
    lo, hi = V(*lo), V(*hi); c, e = (lo + hi) / 2, (hi - lo) / 2 - r
    def fn(*X): q = [np.abs(x - np.float32(c[i])) - np.float32(e[i]) for i, x in enumerate(X)]; return np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - np.float32(r)
    return lo, hi, fn

class Clay:
    """A field at 1 / K that is spoken to in real metres."""
    def __init__(s, name, h): lo, hi = ROOM[name]; s.f = Field(V(*lo) / K, V(*hi) / K, h / K)
    def like(s): c = object.__new__(Clay); c.f = s.f.like(); return c
    def ball(s, c, r, R=None, k=.1, sub=False, disp=None): s.f.add(ell(np.asarray(c, float) / K, np.broadcast_to(np.asarray(r, float), 3) / K, R), k / K, sub, disp); return s
    def bar(s, P, w, t=None, nrm=None, k=.1, n=8, sub=False, disp=None): s.f.add(tube(np.asarray(P, float) / K, np.asarray(w, float) / K, None if t is None else np.asarray(t, float) / K, nrm, n, info=disp is not None), k / K, sub, disp); return s
    def box(s, lo, hi, r=.05, k=.02, sub=False): s.f.add(rbox(V(*lo) / K, V(*hi) / K, r / K), k / K, sub); return s
    def grid(s): return [g.reshape([-1 if i == j else 1 for j in range(3)]) * np.float32(K) for i, g in enumerate(s.f.ax)]      # X, Y, Z in real metres
    def put(s, d, k=.02):
        """Union with distances given in real metres on the whole grid."""
        d = (np.broadcast_to(d, s.f.n) / K).astype('f4'); k = k / K; h = np.maximum(k - np.abs(s.f.d - d), 0) / k; s.f.d = (np.minimum(s.f.d, d) - h * h * k / 4).astype('f4'); return s
    def cut(s, d): s.f.d = np.maximum(s.f.d, -(np.broadcast_to(d, s.f.n) / K)).astype('f4'); return s      # take away where d < 0
    def keep(s, d): s.f.d = np.maximum(s.f.d, np.broadcast_to(d, s.f.n) / K).astype('f4'); return s      # only where d < 0
    def merge(s, o, k=.03): s.f.merge(o.f, k / K); return s
    def calm(s, times=2):
        """Blur of the distances near the surface: joints melt into one form."""
        d = np.minimum(s.f.d, .03)
        for _ in range(times):
            for i in range(3): d = (np.roll(d, 1, i) + 2 * d + np.roll(d, -1, i)) / 4
        s.f.d = np.where(s.f.d < .029, d, s.f.d).astype('f4'); return s
    def exact(s, band=.35):
        """True distances on the whole band round the surface, so that points can be laid on it."""
        v, q = s.f.mesh(); g = s.like(); g.f.solid(v, np.vstack([q[:, :3], q[:, [0, 2, 3]]]), .001 / K, band / K); return g
    def mesh(s):
        import arch_out as A
        v, q = s.f.mesh(); f = A.tris(q); w, g = A.main_pieces(v, f, .01)      # crumbs go; a large piece that stands apart stays and is counted
        if len(g) < len(f): print('   dropped', len(f) - len(g), 'of', len(f), 'triangles as crumbs', flush=True)
        return w * K, g

def folds(c, lines, bold=1.8):
    """Long raised ridges on cloth: (points, half width, height[, side]). Steep on one side (side +1 or -1) with an undercut look, a long slope on the other, born at nothing and dying out; where ridges meet the higher wins."""
    g = c.exact(); f = g.f; I = np.argwhere(np.abs(f.d) < .16 / K); P = (f.lo + I * f.h).astype('f4'); up = np.zeros(len(P), 'f4')
    for P0, w, h, *o in lines:
        side = o[0] if o else 1; w, h = w * bold ** .5 / K, h * bold / K; P0 = np.asarray(P0, float) / K; S = f.hug(spline(P0, 10) if len(P0) > 2 else np.linspace(P0[0], P0[1], 14)); S = np.vstack([S[:1], (S[:-2] + 2 * S[1:-1] + S[2:]) / 4, S[-1:]]); n = f.grad(S)
        near = np.flatnonzero(((P > S.min(0) - 2 * w) & (P < S.max(0) + 2 * w)).all(1)); best = np.full(len(near), 9., 'f4'); lat = np.zeros(len(near), 'f4'); al = np.zeros(len(near), 'f4'); m = len(S) - 1
        for i in range(m):
            a, e = S[i], S[i + 1] - S[i]; l2 = e @ e + 1e-9; q = P[near] - a; t = np.clip(q @ e / l2, 0, 1); q = q - t[:, None] * e; s = unit(np.cross(e, unit(n[i]))); d = np.linalg.norm(q, axis=1); b = d < best; best[b] = d[b]; lat[b] = (q @ s)[b]; al[b] = ((i + t) / m)[b]
        x = lat * side / w; pro = np.where(x > 0, 1 - smooth(0, .5, x), 1 - smooth(0, 1.6, -x)); up[near] = np.maximum(up[near], h * pro * smooth(0, .22, al) * (1 - .6 * smooth(.75, 1, al)) * (best < 2 * w))
    f.d[tuple(I.T)] -= up; g.calm(1); return g

def hang(c, x0, x1, y0, top, low, out=.30, n=4, seed=1, th=.055, base=.07, fan=0., pivot=.5, skew=.3, step=None, slant=0.):
    """Cloth falling before a wall at depth y0 between x0 and x1, from top down to about low: a few pipe folds of very unequal width that swell downwards, each leaning to one side (a steep flank, a slow one),
    deep valleys between; fan > 0 lets them spread downwards from pivot (0 to 1 along the edge). step = (y1, z0, z1): below z0 the wall stands at y1, between z1 and z0 the cloth runs slanting from one to the other. Each pipe's end is cut at its own height and slope (the zigzag hem) and is hollow from below, so that the cloth's thickness shows."""
    X, Y, Z = c.grid(); r = np.random.default_rng(seed); w = r.uniform(.6, 1.5, n); w[r.integers(n)] *= 1.7; e = np.r_[0, np.cumsum(w)] / w.sum(); mid, half = (e[1:] + e[:-1]) / 2, np.diff(e) / 2; L = x1 - x0
    deep = np.clip(top - Z, 0, None); s = (X - np.float32(x0)) / np.float32(L); s = pivot + (s - pivot) / (1 + fan * deep); i = np.clip(np.searchsorted(e, s) - 1, 0, n - 1); u = np.clip((s - mid[i]) / half[i], -1, 1); u = u + (skew * r.choice((-1, 1), n) * r.uniform(.5, 1, n))[i] * (1 - u * u)
    P = np.clip(1 - u * u, 0, 1) ** .55; o = (out * r.uniform(.5, 1., n))[i]; hem = (low + r.uniform(-.08, .18, n))[i] + slant * (s - .5) + (r.uniform(-.6, .6, n) * L)[i] * (s - mid[i]) + .32 * (1 - P) ** 2; grow = smooth(0, .5, deep) * (.7 + .3 * smooth(.4, 1.6, deep))
    front = (base + o * grow * (.52 + .48 * P) + .02 * np.sin(X * 9 + seed) * grow) * smooth(0, .3, deep); q = (np.float32(y0) if step is None else y0 + (step[0] - y0) * smooth(step[2], step[1], Z)) - Y; ends = np.maximum(-s, s - 1) * L + .02
    d = np.maximum.reduce(np.broadcast_arrays((q - front) * .6, -q - .05, hem - Z, Z - np.float32(top), ends)); hollow = np.maximum.reduce(np.broadcast_arrays((q - front + th) * .6, Z - hem - .22 * grow, np.float32(th) - q)); c.put(np.maximum(d, -hollow), .03); return c

def leg(b, H, Kn, A, m=1., kneecap=None):
    """Thigh, knee, calf and ankle in one: H hip joint, Kn knee, A ankle; m the size against a figure of 8 m. Gives the direction the kneecap looks."""
    H, Kn, A = (np.asarray(p, float) for p in (H, Kn, A)); t, u = unit(Kn - H), unit(A - Kn); fr = unit(t - u) if kneecap is None else unit(kneecap); cf = -unit(fr - u * (fr @ u)); side = np.cross(u, fr)
    b.bar([H, H * .55 + Kn * .45 + fr * .04 * m, Kn * .88 + H * .12, Kn], np.array([.41, .36, .27, .245]) * m, k=.16)
    b.ball(Kn + fr * .09 * m, (.20 * m, .21 * m, .23 * m), np.stack([side, fr, np.cross(side, fr)], 1), .10)      # kneecap, broad and a little square
    b.bar([Kn, Kn * .72 + A * .28 + cf * .06 * m, Kn * .38 + A * .62 + cf * .02 * m, A * .92 + Kn * .08, A], np.array([.235, .255, .20, .155, .15]) * m, np.array([.24, .27, .21, .165, .16]) * m, cf, k=.12)
    b.ball(Kn * .70 + A * .30 + cf * .13 * m, (.17 * m, .19 * m, .40 * m), np.stack([side, cf, u], 1), .16)      # the calf's belly, high
    for s in (-1, 1): b.ball(A + side * s * .125 * m + u * (-.02 if s > 0 else .02) * m, .075 * m, None, .05)      # ankle bones
    return fr
def foot(b, A, d, m=1., inner=1, up=(0, 0, 1), sandal=False, splay=1.):
    """Foot under the ankle A pointing along d, 1.05 m long at m = 1: heel, a high arched instep, the ball, five toes apart (inner = +1: the big toe on the side of cross(d, up))."""
    d = unit(d); up = unit(np.asarray(up, float) - d * (np.asarray(up, float) @ d)); x = np.cross(d, up) * inner; L = 1.05 * m; q = lambda a, s, u: A + d * a * L + x * s * L + up * u * L; R = np.stack([d, x, up], 1)
    b.ball(q(-.13, 0, -.19), (.15 * L, .13 * L, .13 * L), R, .08); b.bar([q(-.02, 0, .01), q(.18, .01, -.05), q(.38, .015, -.15), q(.52, .015, -.215)], np.array([.125, .145, .175, .175]) * L, np.array([.15, .135, .10, .065]) * L, up, k=.09)
    for i, (s, l, r) in enumerate(((.115, .19, .074), (.030, .185, .060), (-.040, .17, .056), (-.100, .145, .052), (-.150, .11, .048))):
        a = q(.53, s, -.225); b.bar([a, a + (d * l * .5 + x * s * .22 * splay + up * .018) * L, a + (d * l + x * s * .32 * splay - up * .02) * L], np.array([r, r * 1.04, r * .88]) * L, k=.018)
    if sandal:
        b.bar([q(-.27, 0, -.31), q(.1, .0, -.305), q(.45, .01, -.30), q(.74, .01, -.295)], np.array([.12, .14, .19, .16]) * L, .035 * L, up, k=.012)      # the sole, a little wider than the foot
        for P in ([q(.40, .20, -.28), q(.40, .11, -.10), q(.37, -.02, -.05), q(.37, -.14, -.13), q(.40, -.19, -.28)], [q(.0, .14, -.2), q(.08, .10, .06), q(.10, -.0, .10), q(.08, -.09, .06), q(.0, -.13, -.2)]):
            b.bar(P, .05 * L, .022 * L, [unit(p - q(.2, 0, -.2)) for p in P], k=.015)      # two broad straps
def arm(b, S, E, W, m=1., thick=1., flat=None):
    S, E, W = (np.asarray(p, float) for p in (S, E, W)); a = np.array([.275, .265, .225, .20]) * m * thick; b.bar([S, S * .6 + E * .4, S * .15 + E * .85, E], a, k=.14)
    n = unit(np.cross(W - E, np.cross(E - S, W - E)) if flat is None else flat); b.bar([E, E * .70 + W * .30, E * .25 + W * .75, W], np.array([.205, .215, .165, .13]) * m * thick, np.array([.20, .20, .13, .095]) * m * thick, n, k=.10)
def hand(b, W, d, back, m=1., curl=.5, thumb=1, spread=1., fingers=None):
    """Hand from the wrist W along d, back = out of its back: a broad palm, four fingers that bend down by curl (one number or one per finger), the thumb apart on the side thumb * cross(d, back)."""
    d = unit(d); back = unit(np.asarray(back, float) - d * (np.asarray(back, float) @ d)); x = np.cross(d, back) * thumb; R = np.stack([x, d, back], 1); L = .86 * m; b.ball(W + d * .27 * L, (.245 * L, .30 * L, .095 * L), R, .07); curl = np.broadcast_to(curl, 4)
    for i in range(4):
        o = (1.5 - i) * .115 * L * spread; l = (.44, .50, .47, .37)[i] * L; go = lambda a: d * math.cos(a) - back * math.sin(a); A = W + d * .50 * L + x * o * .92 + d * (.03 - .02 * abs(i - 1.2)) * L; c1 = curl[i]; p1 = A + go(c1 * .7) * l * .42; p2 = p1 + go(c1 * 1.5) * l * .32; p3 = p2 + go(c1 * 2.2) * l * .26
        b.bar([A, p1, p2, p3], np.array([.074, .070, .064, .054]) * L * (1 if i < 3 else .88), k=.025)
    A = W + d * .10 * L + x * .20 * L - back * .02 * L; b.bar([A, A + (d * .26 + x * .16 - back * .06) * L, A + (d * .46 + x * .17 - back * (.10 + .12 * curl[0])) * L], np.array([.085, .078, .058]) * L, k=.05)
def trunk(b, B, Rp, C, Rc, m=1., male=True):
    """Pelvis at the middle of the hip joints B (axes Rp), rib cage at C (axes Rc), the waist between: calm broad forms. Gives the shoulder joints (right, left) and a function for points of the chest."""
    p = lambda *v: B + Rp @ (V(*v) * m); q = lambda *v: C + Rc @ (V(*v) * m); w = (.80, .56, .52) if male else (.84, .60, .55); r = (.92, .57, .84) if male else (.74, .52, .78)
    b.ball(p(0, .06, .02), np.array(w) * m, Rp, .2); b.bar([p(0, .03, .30), (p(0, .0, .85) + q(0, .0, -.85)) / 2, q(0, .0, -.40)], np.array([.66, .56, .72] if male else [.68, .50, .60]) * m, np.array([.47, .42, .50] if male else [.48, .40, .45]) * m, Rc[:, 1], k=.3); b.ball(q(0, .04, 0), np.array(r) * m, Rc, .3)
    sh = (1.00, .03, .60) if male else (.80, .03, .58); return q(-sh[0], sh[1], sh[2]), q(*sh), q, p
def girdle(b, q, m=1., male=True, lift=(0, 0)):
    """Shoulders, the slope of the neck, collar bones: on the chest's own axes q."""
    x, r = (1.00, (.36, .37, .40)) if male else (.80, (.29, .31, .33))
    for i, s in enumerate((-1, 1)):
        u = lift[i]; b.ball(q(s * x, .03, .60 + u), np.array(r) * m, None, .22); b.bar([q(s * .14, .16, .98), q(s * .50, .14, .87 + u * .4), q(s * (x - .12), .08, .80 + u)], np.array([.26, .27, .20] if male else [.21, .22, .17]) * m, k=.24)
        b.bar([q(s * .08, -.41 if male else -.37, .62), q(s * .48, -.36 if male else -.33, .70 + u * .4), q(s * (x - .10), -.14, .80 + u)], .052 * m, k=.11)
    b.ball(q(0, .10, .80), (.34 * m, .32 * m, .30 * m), None, .25); b.ball(q(0, -.47 if male else -.43, .66), .075 * m, None, .09, True)      # the root of the neck, the pit between the collar bones

def head(chin, s, yaw, nod, gear, tilt=0., zmax=.36, h=.0065):
    """The shared carved face with its own hair and gear, a closed piece with its neck: chin = where the tip of the chin comes, s the size (1 = .44 m from chin to crown), yaw: degrees to the figure's left, nod: degrees the face bows down."""
    import women
    g = Field((-.32, -.19, -.52), (.32, .40, zmax), h); women.greek_face(g); gear(g, women); g.d = np.maximum(g.d, np.float32(-.49) - g.ax[2]).astype('f4'); v, q = women.keep_big(*g.mesh()); R = turn(yaw, nod, tilt); p = V(0, .10, -.30)
    eye = np.asarray(chin, float) - (R @ (V(0, -.062, -.225) - p) + p) * s; to = lambda q: (q - p) @ R.T * s + eye + p * s
    def big(w):
        """The face 3.2 times larger, for the thinning only: it keeps that many more triangles."""
        q = ((w - eye) / s - p) @ R + p; k = smooth(.10, -.02, q[:, 1]) * smooth(.17, .07, np.abs(q[:, 0])) * smooth(.14, .06, q[:, 2]) * smooth(-.27, -.17, q[:, 2]); c = V(0, .10, -.05); return to(c + (q - c) * (1 + 2.2 * k[:, None]))
    return to(v), np.vstack([q[:, :3], q[:, [0, 2, 3]]]), big

# ---------------------------------------------------------------- Valour
def lion(d, at, R, m=1.):
    """The lion's head, 1.4 m with its mane: R columns = out of its face, to its left, up. Few big smooth forms: a broad flat muzzle with nose pad and split lip, a straight nose, two deep-set eyes under one heavy brow, a chin;
    the mane one full body round it, cut into twelve long flat locks that all flow backwards and down from the face."""
    L = lambda x, y, z: at + R @ (V(x, y, z) * m); E = lambda c, r, k=.08, sub=False, **kw: d.ball(L(*c), np.array(r) * m, R, k, sub, **kw); T = lambda P, w, t=None, nrm=None, k=.05, **kw: d.bar([L(*p) for p in P], np.asarray(w) * m, None if t is None else np.asarray(t) * m, nrm, k, **kw)
    def mane(X, Y, Z, _):
        x, y, z = [((X * K - at[0]) * R[0, i] + (Y * K - at[1]) * R[1, i] + (Z * K - at[2]) * R[2, i]) / m for i in range(3)]; th = np.arctan2(y, z); back = np.clip(.3 - x, 0, 1.3); a = np.abs(th) / (1 + .40 * back) * 7 / np.pi + .22 * np.sin(5.5 * back + 2 * np.floor(np.abs(th) * 2.2)) * smooth(0, .3, back)
        u = 2 * (a - np.floor(a)) - 1; return -(.075 * (1 - np.abs(u) ** 3) * (1 - .5 * smooth(.9, 1.3, back)) - .035) * smooth(-.05, .2, back) * m / K
    E((-.52, 0, -.06), (.72, .62, .68), .1, disp=mane); E((.04, 0, .10), (.40, .41, .40), .14); E((.40, 0, -.16), (.26, .28, .18), .12)      # mane, skull, muzzle
    T([(.30, 0, .24), (.50, 0, .10), (.61, 0, -.02)], [.10, .125, .14], [.07, .065, .055], R[:, 2], .06); E((.63, 0, -.06), (.045, .13, .065), .02)      # straight nose, its pad
    T([(.20, -.36, .17), (.33, -.22, .29), (.37, 0, .30), (.33, .22, .29), (.20, .36, .17)], [.07, .09, .08, .09, .07], k=.05)      # one heavy brow
    for s in (-1, 1):
        E((.36, s * .19, .17), (.08, .08, .05), .02, True); E((.30, s * .19, .165), .06, .012)      # the eye deep under it
        T([(.625, s * .012, -.235), (.52, s * .18, -.27), (.36, s * .26, -.235)], [.018, .022, .016], k=.02, sub=True)      # the mouth's line
    T([(.655, 0, -.11), (.625, 0, -.22)], [.015, .015], k=.015, sub=True); E((.42, 0, -.33), (.19, .17, .08), .05); T([(.44, 0, -.37), (.40, 0, -.52), (.30, 0, -.68)], [.11, .12, .05], k=.05)      # split lip, chin, tuft
def flag(d, top, low, r, n, seed, tip=True):
    """A furled flag on its staff: bound under the spear tip, the cloth falling in long folds that widen downwards."""
    top, low = V(*top), V(*low); u = unit(low - top); P = [top + (low - top) * t for t in (.10, .22, .45, .72, 1)]; d.bar([top - u * .1, low], .045, k=.01)
    d.bar(P, np.array([.08, .26, .40, .46, .46]) * r / .46, np.array([.08, .21, .30, .34, .34]) * r / .46, V(0, -1, 0), k=.02, disp=lambda X, Y, Z, U: -.40 * U[2] * (1 - np.abs(np.sin(U[1] * n / 2 + seed + .9 * np.sin(U[0] * K * 1.3 + seed) + .35 * np.sin(U[1] * 2 + seed)))) ** 1.3 * np.minimum(U[0] * K * 1.2, 1))
    if tip: d.ball(top + u * .14, .105, None, .02); d.bar([top + u * .12, top - u * .02, top - u * .26, top - u * .44], [.03, .15, .08, .012], [.03, .06, .04, .012], V(0, -1, 0), k=.01)
def sword(d, top, tip):
    """A short sword in its scabbard, standing: pommel, grip, guard; the scabbard's face in panels with a raised diamond in each, bands between, a ribbon wound round the lower half."""
    top, tip = V(*top), V(*tip); u = unit(tip - top); L = np.linalg.norm(tip - top); x = unit(np.cross(u, V(0, -1, 0))); n = np.cross(x, u); at = lambda a, s=0, o=0: top + u * a * L + x * s + n * o
    d.ball(at(.035), (.12, .12, .11), np.stack([x, n, u], 1), .02); d.bar([at(.07), at(.20)], [.075, .08], k=.02); d.bar([at(.215, -.24), at(.215, .24)], .07, .06, n, k=.02)
    def face(X, Y, Z, U): l = .23 + U[0] * K / L; p = (l - .25) / .145; j = np.floor(p); t = p - j - .5; a = U[1]; front = np.cos(a) > .2; dia = np.abs(t) * 2 + np.abs(np.sin(a)) * 1.9; return (-.022 * smooth(.42, .47, np.abs(t)) + np.where(front, -.03 * smooth(1.0, .86, dia) + .012 * smooth(.5, .42, dia), 0)) / K * (l > .24) * (l < .97)
    d.bar([at(.23), at(.60), at(.93), at(1.0)], [.155, .15, .135, .05], [.062, .058, .052, .03], n, k=.01, n=10, disp=face)
    P = [at(.52 + .43 * t, .175 * math.sin(t * 9.5), -.10 * math.cos(t * 9.5)) for t in np.linspace(0, 1, 15)]; d.bar(P, .06, .022, [unit(p - at(.7)) for p in P], k=.01, n=4)
def helmet(g, W):
    """Crested helmet: a bowl, a broad band over the forehead carved with a running wave, a tall plume from the brow over the top to the nape, a small wing at either temple; under it long waving hair to the shoulders."""
    g.add(tube([(0, .20, .02), (0, .255, -.15), (0, .26, -.35), (0, .235, -.50)], [.14, .16, .175, .15], [.065, .075, .07, .05], V(0, 1, .1), info=True), .02, disp=lambda X, Y, Z, U: .012 * np.cos(X * 78 + 2.2 * np.sin(Z * 24)))      # hair down the back
    W.waves(g, [(.0, -.03, .10), (.05, -.030, .098), (.092, -.004, .070), (.128, .045, .02), (.150, .095, -.05), (.160, .125, -.14), (.165, .130, -.24), (.172, .115, -.34), (.170, .09, -.45)], [.024, .030, .040, .048, .054, .058, .056, .052, .040], 5, .10, .34, .55); g.add(ell((0, .17, -.10), (.13, .12, .20)), .03)
    g.add(ell((0, .095, .090), (.158, .168, .148)), .01)      # bowl
    a = np.radians(np.linspace(-100, 100, 13)); B = np.stack([.166 * np.sin(a), .085 - .150 * np.cos(a), .118 - .022 * (1 - np.cos(a))], 1); g.add(tube(B, .012, .040, np.stack([np.zeros(13), np.full(13, -.18), np.ones(13)], 1), n=6, info=True), .004, disp=lambda X, Y, Z, U: .0045 * np.sin(U[0] * 150) * np.cos((Z - .118) * 60))      # band
    for z in (.082, .156): g.add(tube(B + (0, 0, z - .118) + np.stack([.004 * np.sin(a), -.004 * np.cos(a), 0 * a], 1), .0085), .003)      # its two rims
    X, Y, Z = g.box(g.lo, g.lo + g.h * (g.n - 1), 0)[1]; r = np.sqrt((Y - np.float32(.10)) ** 2 + (Z - np.float32(.02)) ** 2); ph = np.arctan2(Y - np.float32(.10), Z - np.float32(.02)) - np.float32(.12)      # the crest: a brush standing in the middle plane, thin from the front, wide from the side, leaning back
    d = np.maximum.reduce(np.broadcast_arrays(np.abs(X) - (.025 + .005 * np.cos(ph * 44) + .010 * smooth(.30, .22, r)), r - (.455 + .004 * np.cos(ph * 22)), .19 - r, (np.abs(ph) - .46) * r)); g.d = np.minimum(g.d, d * np.float32(.8)).astype('f4'); g.add(tube([(0, -.04, .215), (0, .10, .250), (0, .25, .205)], .030), .006)
    for s in (-1, 1): g.add(tube([(s * .150, .04, .13), (s * .172, .05, .168), (s * .180, .068, .205)], [.032, .030, .010], [.015, .014, .009], V(s, -.3, 0)), .012); g.add(ell((s * .165, .05, .08), (.026, .05, .05)), .01)

def valour(h, only=None):
    name = 'arch_valour'; b = Clay(name, h); c = b.like(); d = b.like(); li = b.like(); m = .97; top = lambda: head(v7(856, 369, .15), 2.30, -14, 6, helmet, -6, zmax=.54)      # b bare, c cloth, d things, li lion
    fw = unit(V(-.78, -.58, -.24)); lf = unit(np.cross(V(0, 0, 1), fw)); lion(li, V(-1.78, -.50, .88), np.stack([fw, lf, np.cross(fw, lf)], 1), 1.0)      # the lion
    if only: return (dict(lion=(li,)) if only == 'lion' else {}), top()
    B, Rp = V(.45, .82, 1.25), turn(-14, 0, 0); C, Rc = V(.12, .72, 2.98), turn(-10, 4, -11)
    sR, sL, q, p = trunk(c, B, Rp, C, Rc, m, False); sL = sL + V(0, 0, .12); kL, aL = v7(847, 767, -1.1) + V(-.02, .15, -.25), V(-1.60, -1.10, -.30); kR, aR = v7(545, 815, -.85) + V(.03, .13, -.24), V(-1.42, -.96, -.62); hL, hR = p(.43, 0, 0), p(-.43, 0, 0)
    eR, wR = V(-1.42, .0, 2.32), V(-1.85, -.62, 1.43); eL, wL = V(1.56, .02, 2.76), V(1.12, -.12, 3.36)
    # bare: shoulders and neck, arms, legs below the knee
    t0 = b.like(); trunk(t0, B, Rp, C - Rc[:, 1] * -.02, Rc, m * .975, False); b.merge(t0); girdle(b, q, m, False, (0, .12)); arm(b, sR, eR, wR, m, .86); arm(b, sL, eL, wL, m, .86)
    for H, Kn, A in ((hL, kL, aL), (hR, kR, aR)): leg(b, H, Kn, A, m * .95)
    b.calm(); foot(b, aL, v7(105, 1208, -1.27) + V(0, 0, .24) - aL, m, 1, V(-.2, 0, 1), True); foot(b, aR, V(-1, -.30, -.10), m * .95, -1, V(-.1, 0, 1), True)
    hand(b, wR, V(-.62, -.62, -.42), V(-.35, .1, 1), m, (.45, .5, .55, .6), -1, 1.1); hand(b, wL, V(-.55, -.45, .45), V(.5, -.8, .1), m, 1.25, 1)
    # tunic: breast and belly as one soft form, straps over both shoulders, skirt over both thighs to the knees
    for s in (-1, 1): c.ball(q(s * .33, -.43, .12), (.31 * m, .25 * m, .30 * m), Rc, .22); c.bar([q(s * .40, -.44, .40), q(s * .56, -.20, .98 + .06 * (s > 0)), q(s * .52, .30, 1.0), q(s * .40, .52, .55)], .27 * m, .085 * m, [Rc @ V(0, -1, .3), Rc @ V(0, -.3, 1), Rc @ V(0, .4, 1), Rc @ V(0, 1, .2)], k=.12)
    c.ball(q(0, -.36, .16), (.42 * m, .22 * m, .30 * m), Rc, .2); c.ball(q(0, -.02, .86), (.46, .50, .34), Rc, .1, True); c.bar([q(-.50, .05, .82), q(-.42, -.36, .62), q(0, -.50, .50), q(.42, -.36, .62), q(.50, .05, .82)], .06, k=.03)      # cloth spans from breast to breast; the round neckline with its rolled edge
    for H, Kn, A in ((hL, kL, aL), (hR, kR, aR)): c.bar([H, H * .55 + Kn * .45 + V(0, 0, .05), Kn * .86 + H * .14 + V(0, 0, .04)], np.array([.50, .47, .43]) * m, k=.12)
    c.bar([p(.0, -.40, .0), (kL + kR) / 2 + V(.15, .55, -.02), (kL + kR) / 2 + V(.0, .18, -.10)], [.50, .52, .46], [.24, .20, .16], V(0, 0, 1), k=.2)      # the lap between the thighs
    c.calm(); w = p(0, -.02, .96); ring = [w + Rp @ V(.56 * math.sin(a) * m, -.46 * math.cos(a) * m, 0) + (Rc[:, 2] - V(0, 0, 1)) * .0 for a in np.linspace(0, 2 * np.pi, 13)]; c.bar(ring, .11, .15, V(0, 0, 1), k=.08, n=6)      # the tunic pouched over the cord
    c = folds(c, valour_folds(q, p, kL, kR, hL, hR, m)); c.bar([r_ - V(0, 0, .15) for r_ in ring], .06, k=.02, n=6)      # cord
    # seat with the skirt spilling over its edge, lion, flags, sword
    d.box((-.80, -.40, -.2), (1.20, 1.25, SEAT), .10); hang(c, -.85, .95, -.36, SEAT + .40, .04, .36, 5, 3, fan=.10, pivot=.8)
    flag(d, v7(503, 360, 1.0), (-.95, 1.0, .9), .60, 7, 0.); flag(d, v7(1180, 285, .95), (.55, 1.05, .9), .62, 7, 1.); flag(d, v7(1320, 420, .9), (1.30, 1.0, 1.0), .44, 6, 2.)
    sword(d, V(.99, -.22, 3.54), V(1.24, -.36, .90))
    return dict(body=(b, c, d), lion=(li,)), top()
def valour_folds(q, p, kL, kR, hL, hR, m):
    """Tunic: fine gathers from both shoulders over the chest to the cord, then the skirt's folds from the cord and from the lap outwards over the thighs."""
    F = []
    for s, xs in ((-1, (.62, .50, .38, .26, .12)), (1, (.60, .48, .36, .22, .10))):
        for i, x in enumerate(xs): w = (.055, .07, .05, .065, .05)[i]; F.append(([q(s * (.52 - .05 * i), -.25, .98), q(s * x * .95, -.62, .45 - .03 * i), q(s * x * .8, -.62, -.25), q(s * x * .72 + .02, -.6, -.72 - .04 * (i % 2))], w, w * .75, s))
    F += [([q(-.30, -.6, .55), q(.02, -.7, .36), q(.34, -.6, .58)], .07, .05), ([q(-.20, -.6, .72), q(.05, -.66, .58), q(.28, -.6, .74)], .05, .035)]      # the neckline's catenaries
    for i, (x, lean) in enumerate(((-.50, -.5), (-.30, -.3), (-.12, -.1), (.08, .1), (.26, .25), (.46, .5))): w = (.07, .055, .08, .06, .075, .06)[i]; F.append(([p(x, -.52, .84), p(x + lean * .15, -.66, .55), p(x + lean * .40, -.9, .25 + .05 * (i % 2))], w, w * .8, 1 if lean < 0 else -1))      # out of the cord
    for Kn, H, s in ((kL, hL, 1), (kR, hR, -1)):
        a = unit(Kn - H); x = unit(np.cross(a, V(0, 0, 1)))
        for i, (t0, t1, o0, o1, w) in enumerate(((.10, .92, .30, .42, .09), (.22, .96, .05, .22, .07), (.05, .75, -.30, -.42, .10), (.35, .98, -.12, .02, .06), (.45, .97, .42, .50, .07))):
            L = np.linalg.norm(Kn - H); F.append(([H + a * t0 * L + x * o0 + V(0, 0, .5), H + a * (t0 + t1) / 2 * L + x * (o0 + o1) / 2 + V(0, 0, .5), H + a * t1 * L + x * o1 + V(0, 0, .45)], w, w * .8, s if i % 2 else -s))
    F += [([(kL + kR) / 2 + V(.25, .9, .2), (kL + kR) / 2 + V(.1, .45, .1), (kL + kR) / 2 + V(-.05, .1, .0)], .10, .08), ([(kL + kR) / 2 + V(.0, .9, .2), (kL + kR) / 2 + V(-.2, .5, .1), (kL + kR) / 2 + V(-.3, .15, .05)], .08, .06, -1)]
    return F

# ---------------------------------------------------------------- Genius
def wing(f, root, out, tip, lean=0., th0=.10):
    """Folded wing, a tall leaf: outline tip in its own plane (x outwards from root along out, z up, metres), thick at the bone along its top and inner edge; small round feathers in rows like scales on the upper part, long ones below, each row lying over the next."""
    ax = unit(V(*out)); n = unit(np.cross(ax, V(0, 0, 1))); n = n if n[1] < 0 else -n; O = V(*root); C = spline(tip, 12)[:-1]; X, Y, Z = f.grid()
    x = (X - np.float32(O[0])) * np.float32(ax[0]) + (Y - np.float32(O[1])) * np.float32(ax[1]); y = (X - np.float32(O[0])) * np.float32(n[0]) + (Y - np.float32(O[1])) * np.float32(n[1]); x, z = np.broadcast_arrays(x, Z); dd = np.full(x.shape, 9., 'f4'); ins = np.zeros(x.shape, bool)
    for a, b in zip(C, np.roll(C, -1, 0)):
        e = b - a; t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e + 1e-9), 0, 1); dd = np.minimum(dd, np.hypot(x - a[0] - t * e[0], z - a[1] - t * e[1])); cr = (a[1] > z) != (b[1] > z); ins ^= cr & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1] + 1e-9) + a[0])
    dd = np.where(ins, -dd, dd).astype('f4'); top = C[:, 1].max(); D = top - z; q = x + lean * D; th = np.full(x.shape, th0 * .55, 'f4'); edge0 = 9.
    for v, wd, t0 in ((2.75, .34, .060), (2.15, .31, .085), (1.62, .27, .105), (1.18, .23, .125), (.80, .20, .145), (.48, .17, .16), (.22, .15, .175)):      # from the long feathers up to the smallest: each row's round ends lie on the row below
        row = int(v * 10) % 2; fr = (q / wd + .5 * row) % 1 * 2 - 1; edge = v + wd * (.85 if v > 2 else .62) * np.sqrt(np.clip(1 - fr * fr, 0, 1)); th = np.where(D < edge, t0 + .075 * (1 - np.abs(fr) ** 2.5) * smooth(0, .20, edge - D) + .018 * (1 - smooth(0, .05, np.abs(fr))), th)
    fr = (q / .34) % 1 * 2 - 1; th = np.where(D > 2.75 + .34 * .85 * np.sqrt(np.clip(1 - fr * fr, 0, 1)), .045 + .07 * (1 - np.abs(fr) ** 2.5), th); th = th * (.30 + .70 * smooth(0, .16, -dd)); d = np.maximum(dd * .9, (np.abs(y) - th) * .8); f.put(d, .03)
def lyre(d, base, top, wide, n):
    """A lyre standing upright: a round sound box, two horns that swing out and in again, the crossbar on top with a knob at either end; n = the direction its face looks."""
    base, top = V(*base), V(*top); u = unit(top - base); n = unit(np.asarray(n, float) - u * (np.asarray(n, float) @ u)); x = np.cross(n, u); H = np.linalg.norm(top - base); at = lambda s, a, o=0: base + u * a * H + x * s * wide + n * o
    d.ball(at(0, .17), (wide * .62, .16, H * .20), np.stack([x, n, u], 1), .04)
    for s in (-1, 1): d.bar([at(s * .50, .20), at(s * .95, .40), at(s * 1.0, .62), at(s * .60, .84), at(s * .66, 1.0), at(s * .80, 1.06)], [.12, .115, .10, .085, .08, .10], [.085, .08, .07, .065, .06, .08], n, k=.03)
    d.bar([at(-1.0, .93), at(1.0, .93)], .085, k=.02); [d.ball(at(s * 1.06, .93), .12, None, .02) for s in (-1, 1)]
    for i in range(4): d.bar([at((i - 1.5) * .22, .30), at((i - 1.5) * .22, .93)], .016, k=.005)

def genius_gear(g, W):
    """Thick hair parted in the middle: it rises from the parting in a wave on either side of the forehead, covers the ears and reaches the neck, carved in broad waving locks; a man's brow, jaw and neck."""
    h = g.like(); h.add(ell((0, .122, .074), (.158, .164, .150)), .02); h.add(ell((0, .195, -.070), (.134, .082, .125)), .05)      # one mass close to the skull: cap, nape,
    for s in (-1, 1):
        h.add(ell((s * .130, .090, -.040), (.045, .110, .110)), .05)      # and over the ears
        g.add(ell((s * .086, .040, -.168), (.036, .062, .042)), .04); g.add(ell((s * .055, -.020, .004), (.031, .020, .0165)), .006); g.add(ell((s * .056, -.028, .024), (.040, .014, .012)), .012)      # broad jaw; the eyeball full to the lids, the brow soft
    X, Y, Z = g.box(g.lo, g.lo + g.h * (g.n - 1), 0)[1]; h.d = np.maximum(h.d + .0085 * np.sin(125 * (np.abs(X) + .30 * Z) + 2.6 * np.sin(24 * Y + 8 * Z)) * smooth(.004, .02, np.abs(X)), (np.float32(.122) - 1.1 * (Y + np.float32(.04)) - Z) * np.float32(.7)).astype('f4'); g.merge(h, .006)      # short thick waves, parted in the middle, swept back from the forehead
    g.add(ell((0, -.034, -.204), (.052, .034, .032)), .03); g.add(tube([(0, .10, -.18), (0, .12, -.32), (0, .15, -.50)], [.108, .114, .14]), .04); g.add(ell((0, .028, -.285), (.022, .022, .03)), .03)

def genius(h, only=None):
    name = 'arch_genius'; b = Clay(name, h); c = b.like(); d = b.like(); wg = b.like(); m = 1.; top = lambda: head(g7(624, 325, .1) + V(0, 0, .035), 2.20, 12, 9, genius_gear, 5, zmax=.38)
    if only == 'head': return {}, top()
    B, Rp = V(.0, .88, 1.27), turn(8, 0, 0); C, Rc = V(.08, .74, 2.96), turn(4, -3, 3.5)
    sR, sL, q, p = trunk(b, B, Rp, C, Rc, m, True); girdle(b, q, m, True); hR, hL = p(-.45, 0, 0), p(.45, 0, 0)
    kR, aR = g7(758, 780, -1.1) + V(-.03, .17, -.23), V(1.40, -1.12, -.62); kL, aL = g7(1031, 628, -.3) + V(-.05, .12, -.25), V(1.55, .10, .34)
    eR, wR = V(-1.05, .10, 2.20), V(-1.17, -.36, .99); eL, wL = V(1.38, .74, 2.22), V(1.40, .38, 3.08)
    for s in (-1, 1): b.ball(q(s * .43, -.42, .22), (.47, .16, .36), Rc @ turn(0, 0, -s * 12), .10); b.ball(p(s * .62, -.08, .46), (.21, .36, .30), Rp, .2)      # breast muscle, the flank over the hip
    wing(wg, (.55, 1.12, 0), (1, .10, 0), [(.0, 3.2), (.06, 4.1), (.30, 4.55), (.75, 4.45), (1.15, 4.05), (1.38, 3.65), (1.58, 2.9), (1.78, 1.9), (1.92, .9), (1.8, .3), (1.3, .6), (.6, 1.5), (.15, 2.3)], .30)
    wing(wg, (-.45, 1.10, 0), (-1, .12, 0), [(.0, 3.3), (.08, 4.5), (.40, 5.10), (.78, 5.0), (1.02, 4.2), (1.08, 3.0), (1.02, 1.7), (.85, .8), (.5, 1.1), (.12, 2.2)], .10)
    for s in (-1, 1): wg.bar([q(s * .30, .45, .2), q(s * .50, .62, .9), (s * .75 + .05, 1.10, 4.3)], [.26, .26, .16], k=.12)      # the wing's arm out of the shoulder blade
    wg.bar([(-.5, 1.08, 2.9), (.6, 1.08, 2.9)], .22, k=.1)      # both wings one piece, behind his back
    if only: return dict(wings=(wg,)), top()
    A = lambda t, l=0.: (1 - t) * p(l, -.41, .34) + t * q(l, -.475, -.50)
    for t in (.10, .46, .82):
        for s in (-1, 1): b.ball(A(t, s * .205), (.20, .07, .16), Rc, .10)
    b.bar([q(0, -.70, .40), q(0, -.67, -.30)], .12, k=.16, sub=True); b.bar([A(1.0) + V(0, -.13, 0), A(.12) + V(0, -.13, 0)], .085, k=.13, sub=True); b.ball(A(.10) + V(0, -.07, 0), .05, None, .04, True)      # breastbone, the belly's middle line, navel
    arm(b, sR, eR, wR, m); arm(b, sL, eL, wL, m); leg(b, hR, kR, aR, m); leg(b, hL, kL, aL, m, V(.25, -1, .45)); b.calm()
    foot(b, aR, V(.60, -.50, .30), m * .95, -1, V(-.25, -.6, .75)); foot(b, aL, V(-.08, -1, -.02), m, 1)
    hand(b, wR, V(.0, -1, -.04), V(-.1, 0, 1), m * 1.08, (.95, 1.0, 1.05, 1.05), -1); hand(b, wL, V(0, -.75, -.65), V(0, -.6, .8), m, .55, 1)
    # cloth: round the hips, over both thighs to the knees, heavy over the seat's edge and the course down to the coping
    c.ball(p(0, .10, .02), (.90, .68, .50), Rp, .1); c.bar([p(-.80, -.25, .40), p(-.45, -.62, .36), p(0, -.70, .30), p(.50, -.60, .40), p(.85, -.2, .5)], .12, .10, V(0, 0, 1), k=.1)      # rolled edge low on the belly
    c.bar([hR, hR * .55 + kR * .45 + V(0, 0, .04), kR * .87 + hR * .13], [.51, .47, .43], k=.12); c.bar([hL, hL * .55 + kL * .45, kL * .87 + hL * .13], [.51, .47, .43], k=.12)
    c.bar([p(.0, -.45, -.05), (kR + p(.3, -.3, 0)) / 2 + V(.1, .2, -.12), kR + V(.35, .45, -.30)], [.52, .50, .40], [.26, .22, .18], V(0, 0, 1), k=.2); c.calm()
    c = folds(c, genius_folds(p, kR, kL, hR, hL))
    d.box((-1.10, -.28, -.2), (1.02, 1.30, SEAT), .18); c.bar([(-1.0, -.12, 1.02), (-.55, -.34, .98), (-.05, -.40, .94), (.36, -.30, .90)], .34, .26, V(0, -.6, .8), k=.15); hang(c, -1.0, .28, -.36, 1.32, COPING + .22, .30, 3, 11, fan=.16, pivot=.25, skew=.5, step=(COURSE + .03, .0, .55), slant=-.45)      # one cloth from the lap over the seat's edge and the course down to the coping
    # wings, lyre, palette and box
    lyre(d, (1.56, .52, 1.02), (1.50, .22, 3.06), .44, V(.12, -1, 0)); d.box((1.05, .42, -.2), (2.15, 1.10, 1.06), .08)
    d.box((1.75, -.80, -.2), (2.45, -.15, .50), .05); fw = unit(V(.2, -.5, .85)); sd = unit(np.cross(fw, V(1, 0, .2))); d.ball(V(2.02, -.42, .72), (.50, .36, .045), np.stack([np.cross(sd, fw), sd, fw], 1), .02); d.ball(V(2.02, -.42, .72) + np.cross(sd, fw) * .22, (.09, .07, .2), np.stack([np.cross(sd, fw), sd, fw], 1), .02, True)
    return dict(body=(b, c, d), wings=(wg,)), top()
def genius_folds(p, kR, kL, hR, hL):
    F = [([p(-.78, -.2, .30), p(-.4, -.6, .10), p(.0, -.7, -.02), p(.4, -.62, .05)], .10, .075), ([p(-.85, .0, .05), p(-.5, -.5, -.15), p(-.1, -.72, -.25)], .09, .07, -1)]
    for Kn, H, s, hi in ((kR, hR, -1, .5), (kL, hL, 1, .55)):
        a = unit(Kn - H); x = unit(np.cross(a, V(0, 0, 1))); L = np.linalg.norm(Kn - H); up = unit(np.cross(x, a)); up = up if up[2] > 0 else -up
        for i, (t0, t1, o0, o1, w) in enumerate(((.08, .90, .34, .46, .10), (.20, .96, .02, .20, .08), (.04, .72, -.34, -.46, .11), (.38, .98, -.16, -.02, .07), (.50, .97, .40, .52, .08))):
            F.append(([H + a * t0 * L + x * o0 + up * hi, H + a * (t0 + t1) / 2 * L + x * (o0 + o1) / 2 + up * hi, H + a * t1 * L + x * o1 + up * hi * .9], w, w * .8, s if i % 2 else -s))
    return F

# ---------------------------------------------------------------- meshes, pictures, files
def arch(c, name, sink=.04):
    """What the arch has there, a little smaller so that the figure stands in it and not on its skin: the low course, the coping, the block VIRTVTIBVS and Glory's block (inner side)."""
    X, Y, Z = c.grid(); g = -1 if name == 'arch_valour' else 1; xi = -g * X; s = np.float32(sink)      # xi: towards Glory
    A = np.minimum.reduce(np.broadcast_arrays(np.maximum(np.float32(COURSE) + s - Y, Z + s), Z - np.float32(COPING) + s, np.maximum.reduce(np.broadcast_arrays(np.float32(1.02) + s - xi, Z - np.float32(.87) + s, np.float32(-.83) + s - Y)), np.maximum.reduce(np.broadcast_arrays(np.float32(1.49) + s - xi, Z - np.float32(2.05) + s, np.float32(-.75) + s - Y))))
    return A      # < 0 inside the arch
def figure(name, h=.03, only=None):
    """The closed pieces of a figure: {part: (points, triangles)}, and 'face': the function that enlarges the face for the thinning. only: one part alone, in its own small room."""
    room = ROOM[name]
    if only in PART: ROOM[name] = PART[only]
    parts, top = globals()[name.split('_')[1]](h, only); out = {}
    for k, F in parts.items():
        c = F[0]
        for o in F[1:]: c.merge(o, .03)
        c.cut(arch(c, name)); X, Y, Z = c.grid(); lo, hi = ROOM[name]; c.keep(np.maximum.reduce(np.broadcast_arrays(*[a - np.float32(t) + .06 for a, t in zip((X, Y, Z), hi)], *[np.float32(t) + .06 - a for a, t in zip((X, Y, Z), lo)]))); out[k] = c.mesh()
    ROOM[name] = room; out['head'] = top[:2]; out['face'] = top[2]; return out

def boxes(name):
    """The arch round a figure as plain blocks, for the pictures only: points, triangles."""
    g = -1 if name == 'arch_valour' else 1
    B = [((-3.6, COURSE, -1.5), (3.6, 1.6, 0)), ((-3.6, EDGE, -1.5), (3.6, 1.6, COPING))] + [(tuple(np.minimum(p, r_)), tuple(np.maximum(p, r_))) for p, r_ in ((V(-g * 1.02, -.83, 0), V(-g * 3.6, 1.6, .87)), (V(-g * 1.49, -.75, .87), V(-g * 3.6, 1.6, 2.05)))]
    vs, fs, k = [], [], 0
    for lo, hi in B:
        lo, hi = V(*lo), V(*hi)
        for ax in range(3):
            i, j = [a for a in range(3) if a != ax]; n, m = (max(1, int((hi[a] - lo[a]) / .35)) for a in (i, j)); G = np.stack(np.meshgrid(np.linspace(lo[i], hi[i], n + 1), np.linspace(lo[j], hi[j], m + 1), indexing='ij'), -1).reshape(-1, 2); I = np.arange((n + 1) * (m + 1)).reshape(n + 1, m + 1)
            for side, flip in ((lo[ax], ax != 1), (hi[ax], ax == 1)):
                P = np.zeros((len(G), 3)); P[:, i], P[:, j], P[:, ax] = G[:, 0], G[:, 1], side; q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); q = q[:, ::-1] if flip else q; vs.append(P); fs.append(np.vstack([q[:, :3], q[:, [0, 2, 3]]]) + k); k += len(P)
    return np.vstack(vs), np.vstack(fs)
AIM = {'arch_valour': V(-.35, -.2, 2.35), 'arch_genius': V(.35, -.2, 2.35)}
def views(name):
    """name of the view -> eye, aim (both in the figure's frame), metres of height, width / height, sun."""
    O = ORIGIN[name]; g = -1 if name == 'arch_valour' else 1; a = AIM[name]; cam = lambda k: V(*CAMS[k]['cam'][:3]) - O; hd = V(-.1, .2, 4.5) if g < 0 else V(.3, .15, 4.6)
    return {'407': (cam('407'), a, 7.4, .86, (-.45, -.55, .70)), '488': (cam('488'), a, 7.4, .86, (-.35, -.6, .70)), '412': (cam('412'), a, 7.4, .86, (-.50, -.45, .74)), 'below': (V(-O[0], -30., 1.7 - O[2]), a, 7.6, .86, (-.45, -.55, .70)),
        'face': (hd + V(g * -3., -16., -7.), hd, 3.0, 1., (-.45, -.55, .70)), 'side': (V(g * 34., -14., -16.), a, 7.6, .9, (g * .5, -.5, .7)), 'back': (V(g * -12., 30., -6.), a, 7.6, .86, (-.3, .6, .7)), 'legs': (V(g * 6., -22., -14.), V(g * 1.1, -.9, .2), 3.6, 1.3, (-.45, -.55, .70)),
        'lion': (V(-12., -20., -12.), V(-1.75, -.45, .8), 2.6, 1.2, (-.45, -.55, .70)), 'lion2': (V(-22., -4., -9.), V(-1.75, -.45, .8), 2.6, 1.2, (-.6, -.4, .70)), 'wing': (V(4., -30., -14.), V(.4, 1., 2.8), 5.6, .9, (-.45, -.55, .70))}
def look(name, P, out, want, tag='', px=760, col=None, n=None, room=True):
    """Pictures of meshes P = [(points, triangles)] in the figure's frame, with the arch's blocks round them."""
    import arch_out as A
    v = np.vstack([p[0] for p in P]); k = np.cumsum([0] + [len(p[0]) for p in P]); f = np.vstack([p[1] + i for p, i in zip(P, k)]); c = np.full((len(v), 3), 205.) if col is None else col; nn = A.normals(v, f) if n is None else n
    if room: bv, bf = boxes(name); f = np.vstack([f, bf + len(v)]); v = np.vstack([v, bv]); c = np.vstack([c, np.full((len(bv), 3), 172.)]); nn = np.vstack([nn, A.normals(bv, bf)])
    V_ = views(name)
    for w in want: e, a, mt, wide, sun = V_[w]; A.picture(f'{out}/{name[5:]}_{tag}{w}.png', v, f, e, a, mt, px, wide, nn, c, sun)
def check(name, P):
    """How far the measured points of the photos are from the model's nearest outline, in pixels of 407 and 488 (wanted: under 10): for each, the nearest projected point of the meshes."""
    v = np.vstack([p[0] for p in P]) + ORIGIN[name]
    for k in ('407', '488'):
        q = project(k, v); print(name, k, ' '.join(f'{n} {np.sqrt(((q - np.array(px[k == "488"])) ** 2).sum(1)).min():.0f}' for n, px in SEEN[name].items()), flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]; names = [n for n in ROOM if n[5:] in a] or list(ROOM); h = next((int(x) / 1000 for x in a if x.isdigit()), .03); out = a[a.index('--out') + 1] if '--out' in a else str(HERE / 'cache/arch_look'); pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    want = a[a.index('--views') + 1].split(',') if '--views' in a else ['407', '412']; only = a[a.index('--part') + 1] if '--part' in a else None
    for n in names:
        M = figure(n, h, only); big = M.pop('face'); P = [M[k] for k in M if only in (None, k)]; v = np.vstack([p[0] for p in P]); print(n, {k: len(p[1]) for k, p in M.items()}, 'from', v.min(0).round(2), 'to', v.max(0).round(2), flush=True); check(n, P)
        if a[0] == 'look': look(n, P, out, want, room=only is None)
        if a[0] == 'save':
            import arch_out as A
            A.save_parts(n, [(*M[k], *COUNT[n][k]) for k in COUNT[n]], warp={list(COUNT[n]).index('head'): big})
            for tag in ('', '_far'): w, f, c, nn = A.read(n + tag); look(n, [(w, f)], out, want, 'far_' if tag else 'near_', col=c.astype(float), n=nn)
