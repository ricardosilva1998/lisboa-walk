# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""e, inner right: the Marquês de Pombal. Frame and tools as men.py; the tools below are his own (round 2)."""
from men import *
from men import A, unit
from top import crest
from groups import march
f4 = np.float32; smooth = sdf.smooth; DEG = pi / 180

class Body(Man):
    """Man with his own head size and collar bones (narrow sloping shoulders); the skin keeps true distances three cells deep, so no stripes."""
    def __init__(s, h, hip, look, arms, legs, fat, face, chest, pelvis, neck=-.26, short=.55, grow=1.05, clav=.74, scale=S * 1.035, arm=1.10, nod=.40):
        """scale: the whole body; grow: the head alone; clav, arm: length of collar bones and arms; nod: how far the head bows forward."""
        s.F = Field(LO, HI, h); s.T, s.E = tools(s.F); sq = lambda f, u: (np.asarray(f, float) - np.asarray(u, float) * np.dot(f, u) / np.dot(u, u), np.asarray(u, float)); s.s, s.s0 = scale * grow, scale
        M, s.b, s.W = person('male', scale, hip, *(sq(*q) for q in (((0, -1, 0), pelvis), ((0, -1, 0), (A(*pelvis) + A(*chest)) / 2), ((0, -1, 0), chest), ((look[0] * .4, -1, 0), (0, neck, 1)), (look, (0, -nod, 1)))), arms, legs, face, FAT + tuple(fat), grow, lambda b: b.long.update(neck=short, clavL=clav, clavR=clav, **{k + t: arm for k in ('upper', 'fore') for t in 'LR'}))
        [s.F.solid(v, f, .01, band=max(.05, 3 * h)) for v, f in M]; s.R = s.b.rot_of('head')

def mantle(F, prof, hem=None, folds=(), th=.5, k=.03, power=2.4):
    """Smooth cloth round an upright line, as a formula (no facets). prof = (z, x, y, half width, depth in front, depth behind[, angle where it opens on his right, on his left]) from the top down;
    hem = [(angle, z)] its lower edge; folds = [((angle, z) points from the top down, height, width)] raised ridges with a narrow hollow beside them; th = thickness of the cloth. Angle 0 = south, positive to his left (east).
    Answers at(angle, z, off) = the point on its outer face."""
    q = np.asarray(prof, float); q = q[np.argsort(q[:, 0])]; p = spline(q, 8); nc = q.shape[1]; z0, z1 = (q[0, 0] if hem is None else min(z for _, z in hem)), q[-1, 0]; hem = [(-pi, z0), (pi, z0)] if hem is None else hem; ha, hz = np.array(hem, float).T
    na, nz = 721, 420; aa, zz = np.meshgrid(np.linspace(-pi, pi, na), np.linspace(z0, z1, nz), indexing='ij'); Rm = q[:, 3].mean(); tab = np.zeros((na, nz))
    for pts, H, w in folds:
        ln = spline(np.asarray(pts, float), 6); s_ = np.r_[0, np.cumsum(np.hypot(*(np.diff(ln, axis=0) * (Rm, 1)).T))]; best = np.full((na, nz), 9.); x = np.zeros((na, nz)); e = np.zeros((na, nz))
        for sh in (-2 * pi, 0, 2 * pi):
            for i in range(len(ln) - 1):
                a = (ln[i] + (sh, 0)) * (Rm, 1); b = (ln[i + 1] - ln[i]) * (Rm, 1); ox, oz = aa * Rm - a[0], zz - a[1]; t = np.clip((ox * b[0] + oz * b[1]) / (b @ b + 1e-12), 0, 1); ox, oz = ox - t * b[0], oz - t * b[1]; d = np.hypot(ox, oz); c = d < best; best[c] = d[c]; x[c] = (d * np.sign(b[1] * ox - b[0] * oz))[c]; e[c] = ((s_[i] + t * np.hypot(*b)) / s_[-1])[c]
        tab += H * smooth(0, .22, e) * smooth(0, .10, 1 - e) * crest(x / w)
    def look(a, Z): i, j = (a + pi) / (2 * pi) * (na - 1), np.clip((Z - z0) / (z1 - z0), 0, 1) * (nz - 1) + 0 * a; i0, j0 = np.clip(i.astype(int), 0, na - 2), np.clip(j.astype(int), 0, nz - 2); u, v = i - i0, j - j0; return (tab[i0, j0] * (1 - u) + tab[i0 + 1, j0] * u) * (1 - v) + (tab[i0, j0 + 1] * (1 - u) + tab[i0 + 1, j0 + 1] * u) * v
    col = lambda Z: [np.interp(Z, p[:, 0], p[:, j]) for j in range(1, nc)]
    rad = lambda a, c, front: ((np.abs(np.sin(a)) / c[2]) ** power + (np.abs(np.cos(a)) / np.where(front, c[3], c[4])) ** power) ** (-1 / power)
    def fn(X, Y, Z):
        c = [v.astype(f4) for v in col(Z)]; x, y = X - c[0], Y - c[1]; a = np.arctan2(x, -y); r = np.sqrt(x * x + y * y) + f4(1e-6); R = rad(a, c, y < 0) + look(a, Z).astype(f4); d = np.maximum(r - R, R - f4(th) - r) * f4(.8)
        if nc > 6: d = np.maximum(d, np.minimum(a - c[5], c[6] - a) * r * f4(.9))
        return np.maximum(d, np.maximum(Z - f4(z1), np.interp(a, ha, hz).astype(f4) - Z)).astype(f4)
    m_ = q[:, 3:6].max() + .3; F.add((A(q[:, 1].min() - m_, q[:, 2].min() - m_, z0 - .05), A(q[:, 1].max() + m_, q[:, 2].max() + m_, z1 + .05), fn), k)
    def at(a, z, off=0.): c = col(z); a = np.asarray(a, float); R = rad(a, c, np.cos(a) > 0) + look(a, np.asarray(z, float)) + off; return np.stack([c[0] + R * np.sin(a), c[1] - R * np.cos(a), z + 0 * a], -1)
    return at

def locks(F, G, p, flow, ln, w, r, hand, lift=.03, swing=.42, gap=.008, tip=.012, st=11):
    """Thin tapering locks that walk over the surface G along flow(points): the idea of comb in parts/pombal/lion.py at the size of a head. Three strands each, later locks lie on earlier ones; hand = which way each one swings."""
    n = len(p); m = np.linspace(0, 1, st); e = float(np.mean(w)) / .066; rows = lambda v: v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9); ln = ln * r.uniform(.75, 1.25, n); w = w * r.uniform(.8, 1.2, n); up = lift * r.uniform(.5, 1.5, n); ph = r.uniform(-.5, .5, n); hand = hand * np.where(r.random(n) < .2, -1, 1)
    q = G.hug(p, 0.); P, N = [], []
    for s in m:
        g = G.grad(q); t = flow(q); t = rows(t - g * (t * g).sum(1)[:, None]); c = np.cross(g, t); P.append(q); N.append(g); a = (swing * hand * np.cos(s * 4.7 + ph))[:, None]
        q = q + (t * np.cos(a) + c * np.sin(a)) * (ln / (st - 1))[:, None]; q = q - G.grad(q) * np.clip(G.at(q), -.04, .04)[:, None]
    P, N = np.stack(P, 1), np.stack(N, 1); high = np.interp(m, [0, .3, .7, 1], [-.02, 1, .8, 0]); body = np.interp(m, [0, .2, .45, .75, 1], [.65, .9, 1, .78, .10])
    for i in range(n):
        o = (up[i] * high + tip * m ** 3)[:, None]; c = rows(np.cross(N[i], np.gradient(P[i], axis=0))); b = P[i] + N[i] * o; wd = w[i] * body
        F.add(tube(b[1:] + N[i][1:] * .02 * e, wd[1:] + gap, wd[1:] * .32 + gap, N[i][1:], 2), .008 * e, sub=True); F.add(tube(b - N[i] * .02 * e, wd * .95, wd * .34, N[i], 2), .008 * e)
        for j, u in ((-1.2, .32), (1.2, .30), (0, .36)): F.add(tube(b + c * (wd * (.50 * j + .10 * hand[i] * np.sin(m * 5 + j)))[:, None] + N[i] * (wd * (.24 - .09 * abs(j)))[:, None], wd * u, wd * u, N[i], 2), .006 * e)

def wig(m):
    """Full wig of about 1750: from a thin, slightly peaked hairline the hair rises softly and is combed straight back over the head in fine strands; beside the face rows of small tight curls go down to the collar, wider at the bottom; long locks fall on the nape."""
    F, T, H, s, b = m.F, m.T, m.H, m.s, m.b; R = m.R; c, r = A(0, .098, .030), A(.087, .106, .099); o = H(*c); g = np.random.default_rng(7); side, back, up = R.T
    line = ((-.073, -.016), (-.071, .018), (-.062, .041), (-.038, .056), (0, .066), (.038, .056), (.062, .041), (.071, .018), (.073, -.016))
    hl = march(F, [m.W(b.to('head', A(x, b.eye[1] - .07, b.eye[2] + z))) for x, z in line], R @ A(0, 1, 0), 0.) + R @ A(0, .004, .002) * s      # found on the bare skin, before any hair
    G = F.like(); tt = (0, .33, .67, 1)      # the wig's own masses alone: the locks walk on these and never stray onto the coat
    mass = lambda t: (.072 + .020 * t, .066 + .010 * t, (.042 + .016 * t) * s, (.024 + .012 * t) * s)      # what the curls lie on, at t from the temple (0) to the collar (1): x, y, half width, half thickness
    for q, k in [(ell(o, r * s, R), .02)] + [(tube([H(d * mass(t)[0], mass(t)[1], .05 - .25 * t) for t in tt], [mass(t)[2] for t in tt], [mass(t)[3] for t in tt], R @ A(d, 0, 0)), .03) for d in (1, -1)] + [(tube([H(0, .125, .04), H(0, .152, -.06), H(0, .150, -.21)], np.array([.075, .090, .100]) * s, np.array([.040, .045, .040]) * s, R @ A(0, 1, 0)), .05)]: G.add(q, k); F.add(q, k)      # skull cap, the two sides, the fall on the nape
    lx = lambda q: ((q - o) @ side / (r[0] * s))[:, None]; on = lambda p: G.hug(np.array(p), 0., o, 60)
    for x0, y, z, n, ln, dn in ((.080, .190, .00, 10, .50, 1.), (.078, .175, .09, 11, .55, .85), (.082, .120, .14, 13, .50, .25), (.084, .060, .14, 15, .50, .0)):      # from the back forwards, so each row lies on the one behind it
        p = on([H(x + g.uniform(-.004, .004), y + g.uniform(-.008, .008), z) for x in np.linspace(-x0, x0, n)]); locks(F, G, p, lambda q: back * (1 - dn * .7) - up * dn + side * lx(q) * .5, ln, .038, g, np.sign(lx(p)[:, 0] + 1e-6), .016, .16, gap=.004)
    p = spline(hl, 2); locks(F, G, p, lambda q: back + side * lx(q) * .35 + up * .2, .50, .036, g, np.sign(lx(p)[:, 0] + 1e-6), .020, .12, gap=.004)      # the front: from the hairline straight back
    for d in (1, -1):
        for j in range(9, -1, -1):      # the curls, from the collar up: short locks that hook round, each row turned against the next
            t = j / 9; x, y, wy, tx = mass(t); z = .040 - .026 * j; a = np.radians([-30, 10, 50, 90, 130, 170]) + g.uniform(-.08, .08, 6) + .4 * (j % 2); cz = H(d * x, y, z)
            p = G.hug(cz + 1.5 * (-back * (np.cos(a) * wy)[:, None] + side * (d * np.sin(a) * tx)[:, None]), 0., cz, 60)
            locks(F, G, p, lambda q: back + side * d * .7 - up * .10, .18, .038 + .010 * t, g, np.full(6, d * (-1.) ** j), .022, .75, gap=.005)

def arm_cloth(m, t, r=(.20, .235, .23, .22, .205, .195), cuff=.035):
    """Long straight sleeve with few folds, most at the bend of the elbow, and a small turned-back cuff."""
    sh, el, wr = m.arm(t); d = 1 if t == 'L' else -1; u, f = unit(el - sh), wr - el; ax = [sh + A(-d * .12, 0, -.03), sh + u * .22, (sh + el) / 2, el - u * .10, el + unit(f) * .14, el + f * .93]
    wound(m.F, ax, list(r), [(.10, d * 2.4, .36, d * .2, -.03, .6), (.38, d * .9, .56, -d * 1.4, .04, 1.), (.50, d * 2.7, .62, d * .5, .02, .8, .05), (.70, d * 2.2, .80, -d * .6, .02, .5)], .034, .06, .10)
    m.T([el + f * .60, el + f * .95], [r[-1] + cuff + .008, r[-1] + cuff], k=.003); o = unit(A(d * .8, -.6, 0)); [m.E(el + f * q + o * (r[-1] + cuff + .012), (.04, .04, .04), .004) for q in (.67, .77, .87)]      # deep turned-back cuff, three buttons on it

def leg_cloth(m, t, r=(.52, .50, .46, .41, .37, .335, .32)):      # folds low and broad: soft cloth
    """Breeches: loose on the thigh, folds running from the crotch and behind the knee, a band closed under the knee."""
    hp, kn, an = m.leg(t); d = 1 if t == 'L' else -1; v = an - kn; ax = [hp + (kn - hp) * x for x in (.05, .3, .55, .8, .97)] + [kn + v * .08, kn + v * .16]
    wound(m.F, ax, list(r), [(.05, -d * .9, .20, d * 1.5, .02, 1.), (.13, -d * 1.1, .32, d * .7, .03, .8, .06), (.24, -d * .6, .40, d * 1.9, .01, .5), (.66, d * 1.9, .82, -d * .5, .02, .9), (.80, -d * 1.3, .90, d * 1.0, .01, .7, .05)], .032, .09)
    m.T([kn + v * .135, kn + v * .20], [.325, .32], k=.006); m.T([kn + v * .20, kn + v * .38, kn + v * .70, kn + v * 1.0], [.25, .275, .21, .17], k=.02)      # knee band, stocking

def broken(m, c, half, ax, a, seed):
    """A block of the fallen city: flat faces, but two or three corners and an edge on its outer side broken away at odd angles, so no two are alike and none is a box."""
    g = np.random.default_rng(seed); c, half = A(*c), A(*half); slab(m, c, half, ax, a, .012, .025)
    for sy, sz, f in ((1, 1, .62), (-1, 1, .5), (-1, -.2, .42))[:int(g.integers(2, 4))]: m.F.add(solid(c + half * A(-1.05, sy * g.uniform(.8, 1.1), sz * g.uniform(.8, 1.1)), half.mean() * f * g.uniform(.8, 1.2, 3), turn(g.normal(size=3), g.uniform(.5, 1.2)), .01), .01, sub=True)      # only towards -x, away from his leg

def e(h=.03):
    """The Marquês de Pombal: wig smooth on the skull and in soft waves on the shoulders, long narrow coat closed at the neck and hanging open below, waistcoat closed over the belly and parting in a V, loose breeches, stockings, buckled shoes; weight on his left leg, the right foot forward on a broken stone, right hand down, the left on a bundle of rolled plans that stands on a piece of cornice; blocks of the fallen city at both sides."""
    m = Body(h, (.12, .05, 4.26), (-.08, -1, -.48), {-1: dict(wrist=(-1.08, -.36, 3.93), pole=(-.5, .8, 0), hand=(-.06, -.22, -1), palm=(.9, .1, 0), curl=(.35, .45, .35), thumb=(.3, .3), girdle=.5), 1: dict(wrist=(1.16, -.40, 4.00), pole=(.6, .8, 0), hand=(.10, -.55, -.8), palm=(-.4, -.2, -.6), curl=(.7, .8, .6), thumb=(.6, .5), girdle=.5)},
        {-1: ((-.46, -.44, .60), (-.25, -1, .1), (-.35, -1, -.05)), 1: ((.42, .10, .36), (.15, -1, .1), (.12, -1, -.05))}, (('thigh', 1.0), ('shin', 1.06), ('chest', .92), ('upper', .92)), dict(FACE, nose=1., big=1.10, low=.002, jaww=1.10, cheekw=1.07, socket=.003, brow=.002, chin=.004, fold=.0015, cheek=.005, puff=.001), chest=(.04, 0, 1), pelvis=(-.08, 0, 1), neck=-.32); F, T, E = m.F, m.T, m.E
    u = lambda z: 4.26 + (z - 4.12) * 1.035      # heights of the first sketch -> this body
    lines(F, m.b, m.W, .7, 1.0); eyes(F, m.b, m.W); wig(m)
    T([m.J('neck') + A(0, -.05, -.18), m.J('head') + A(0, -.07, .14)], [.37, .31], k=.04)      # neck cloth up to the chin
    wat = mantle(F, [(u(6.45), .13, .10, .42, .40, .42), (u(6.10), .13, .08, .62, .53, .52), (u(5.50), .12, .08, .70, .60, .58), (u(4.90), .12, .06, .70, .65, .56), (u(4.30), .12, .05, .74, .68, .58), (3.5, .12, .04, .82, .70, .62)], [(-pi, 3.98), (-56 * DEG, 3.96), (-35 * DEG, 3.70), (-28 * DEG, 3.66), (-7 * DEG, 4.14), (0, 4.38), (7 * DEG, 4.14), (28 * DEG, 3.66), (35 * DEG, 3.70), (56 * DEG, 3.96), (pi, 3.98)],
        [(((-38 * DEG, 5.06), (-8 * DEG, 4.90), (30 * DEG, 5.02)), .024, .05), (((-30 * DEG, 5.36), (2 * DEG, 5.24), (24 * DEG, 5.30)), .018, .04), (((-6 * DEG, 4.74), (16 * DEG, 4.62), (36 * DEG, 4.70)), .022, .045), (((2.5 * DEG, 6.3), (2.5 * DEG, 5.2), (3 * DEG, 4.3)), .016, .03)], th=.6, k=.02)      # waistcoat: smooth over the belly with cross folds, parting in a V, its two points on the breeches
    [E(wat(-2 * DEG, z, .010), (.036, .028, .036), .004) for z in np.linspace(5.82, 4.50, 10)]      # its buttons, flat on the cloth
    column(F, [(u(4.6), .12, .0, .70, .50), (u(4.1), .11, -.02, .78, .54), (u(3.72), .10, -.03, .78, .54)], [], .06)
    for t in 'RL': leg_cloth(m, t)
    shoe(m, 'L', buckle=True); shoe(m, 'R', .24, buckle=True)
    gap = ((u(6.62), -32, 32), (u(6.42), -24, 24), (u(6.22), -21, 21), (u(6.02), -22, 22), (u(5.80), -24, 23), (u(5.40), -27, 25), (u(4.80), -32, 29), (u(4.20), -40, 34), (3.40, -50, 39), (2.60, -57, 42), (1.05, -62, 44)); gz, gr, gl = np.array(gap)[::-1].T; edge = lambda d, z: np.interp(z, gz, gl if d > 0 else gr) * DEG
    cat = mantle(F, [(z, cx, cy, rx, rf, rb, a * DEG, b * DEG) for (z, a, b), (cx, cy, rx, rf, rb) in zip(gap, ((.14, .12, .34, .36, .40), (.14, .11, .62, .50, .52), (.14, .10, .80, .61, .60), (.13, .09, .82, .68, .64), (.13, .09, .82, .72, .66), (.12, .08, .80, .75, .66), (.12, .08, .80, .78, .66), (.12, .08, .86, .82, .70), (.12, .08, .94, .85, .76), (.12, .09, 1.00, .87, .80), (.12, .10, 1.06, .89, .84)))],
        [(-pi, 1.35), (-62 * DEG, 1.28), (44 * DEG, 1.12), (100 * DEG, 1.15), (pi, 1.35)],
        [(((70 * DEG, 4.9), (71 * DEG, 3.), (73 * DEG, .9)), .07, .10), (((101 * DEG, 4.0), (104 * DEG, .9)), .05, .08), (((150 * DEG, 4.7), (155 * DEG, .9)), .06, .09), (((182 * DEG, 4.4), (181 * DEG, .9)), .05, .07), (((-150 * DEG, 4.3), (-153 * DEG, .9)), .045, .08), (((-88 * DEG, 4.7), (-90 * DEG, .9)), .07, .10), (((-118 * DEG, 3.8), (-121 * DEG, .9)), .04, .07)]
        + [([(edge(d, z) + d * 8 * DEG, z) for z in (5.9, 5.6, 5.0, 4.4, 3.4, 2.6, .9)], .035, -d * .055) for d in (1, -1)], th=.11, k=.012)      # coat: narrow, hanging straight and open beside both legs, one long front edge on each side
    slab(m, (.14, .46, 1.7), (.46, .26, 1.7), k=.05)      # the stone left standing behind the legs
    ca = np.linspace(-pi, pi, 181); cz = 6.20 + .54 * smooth(18 * DEG, 72 * DEG, np.abs(ca))      # the collar's edge: one round U on the breast, rising to the sides of the neck
    col = mantle(F, [(z, cx, cy, rx + .025, rf + .025, rb + .025, -.6 * DEG, .6 * DEG) for (z, a, b), (cx, cy, rx, rf, rb) in zip(gap[:5], ((.14, .12, .34, .36, .40), (.14, .11, .62, .50, .52), (.14, .10, .80, .61, .60), (.13, .09, .82, .68, .64), (.13, .09, .82, .72, .66)))], list(zip(ca, cz)), th=.08, k=.008); F.add(tube(col(ca[8:-8], cz[8:-8] + .022, -.010), .022, None, None, 1), .008)      # small flat turned-down collar, its edge one smooth raised rim
    jz = np.linspace(6.74, 5.70, 16); jp = march(F, [(.135 + .012 * np.sin(z * 9), -1.1, z) for z in jz], (0, 1, 0), 0.); jp[:, 1] = np.convolve(np.pad(np.lib.stride_tricks.sliding_window_view(np.pad(np.minimum(jp[:, 1], march(F, [(.26, -1.1, z) for z in jz], (0, 1, 0), 0.)[:, 1] + .02), 2, 'edge'), 5).min(1), 2, 'edge'), np.ones(5) / 5, 'valid') - .015      # jabot: one long narrow fall of crumpled lace from the throat to the breast, its outline uneven
    F.add(tube(jp, np.interp(jz, [5.70, 5.82, 6.2, 6.74], [.05, .12, .145, .095]) * (1 + .13 * (-1) ** np.arange(16)), np.interp(jz, [5.70, 5.85, 6.74], [.025, .055, .055]), (0, -1, 0), 4, info=True), .012, disp=lambda X, Y, Z, U: .030 * (1 - np.abs(np.sin(pi * (U[0] / .105 + .45 * np.abs(np.sin(U[1]))) + .6 * np.sin(U[0] * 17))) ** .6) + .014 * np.exp(-(np.sin(U[1]) / .22) ** 2), m=.08)
    for z in np.arange(5.45, 3.4, -.44): a = edge(-1, z) - 15 * DEG; E(cat(a, z, .012), (.052, .030, .052), .005, turn((0, 0, 1), a))      # buttons down his right front, flat discs on the cloth
    for z in np.arange(5.45, 3.4, -.44): a = edge(1, z); T([cat(a + 4 * DEG, z, .006), cat(a + 13 * DEG, z, .006)], .016, k=.004)      # buttonholes worked on his left front edge
    for d, a0, a1 in ((1, 46, 74), (-1, -56, -84)): T([cat(a * DEG, 3.52 - .03 * abs(a - a0) / 28, .0) for a in np.linspace(a0, a1, 4)], .13, .045, (np.sin((a0 + a1) / 2 * DEG), -np.cos((a0 + a1) / 2 * DEG), 0), .005); [E(cat(a * DEG, 3.36, .012), (.04, .03, .04), .004) for a in np.linspace(a0, a1, 5)[1:4]]      # pocket flaps with three buttons under them
    for t in 'RL': arm_cloth(m, t)
    for t, d in (('L', 1), ('R', -1)):      # one garment: the coat's shoulder runs down into the sleeve, and one seam goes round the arm
        sh, el, _ = m.arm(t); v = unit(el - sh); T([A(.12 + d * .26, .12, sh[2] + .36), sh + A(-d * .10, 0, .13), sh + A(d * .02, 0, .02) + v * .12, sh + v * .42], [.15, .20, .235, .235], k=.09)
        c = sh + v * .08; e1 = d * unit(np.cross(v, (0, 1., 0))); e2 = np.cross(v, e1); T(F.hug(np.array([c + .33 * (np.cos(a) * e1 + np.sin(a) * e2) for a in np.linspace(-1.8, 1.8, 19)]), 0., c, 60), .014, k=.006, sub=True)
    r = (m.J('middle1L') + m.J('index1L')) / 2 + A(-.07, -.02, -.13); 
    for c, ax_, w_, l0, l1 in ((r, unit(A(.05, -1, -.12)), .115, .30, .27), (r + A(-.17, .06, -.11), unit(A(-.12, -1, -.05)), .082, .34, .33)): T([c - ax_ * l0, c + ax_ * l1], w_, k=.006); T([c + ax_ * (l1 + .04), c + ax_ * (l1 - .12)], w_ * .62, k=.004, sub=True); T([c + ax_ * (l1 - .14), c + ax_ * (l1 - .02)], w_ * .3, k=.004)      # the plans: two rolls under his left hand, ends open with the core showing
    for (x, y, zs), w_ in (((.96, .06, (3.45, 3.1, 2.7, 2.3, 2.02)), (.15, .16, .17, .17, .15)), ((1.09, 0, (3.45, 3.15, 2.75, 2.3, 1.9, 1.62)), (.17, .19, .20, .21, .21, .20))): T([(x + .02 * np.sin(z * 2.3), y + np.interp(z, [1.6, 2.3, 3.2, 3.5], [-.66, -.76, -.82, -.76]), z) for z in zs], w_, .045, (0, -1, 0), .006)      # and two loose sheets hanging from them, the longer one down to the cornice
    T([(.89, -.66, 1.63), (1.30, -.64, 1.64)], .055, k=.006)      # its end curled up

    slab(m, (-.62, -.56, .13), (.52, .56, .15), (0, 0, 1), .22, .012, .025); broken(m, (-1.12, .12, .56), (.42, .52, .48), (1, .3, .2), .34, 3); broken(m, (-1.27, -.66, .40), (.27, .32, .26), (.2, 1, .3), .6, 8); broken(m, (-.98, .44, 1.20), (.34, .36, .19), (.5, .2, 1), .5, 5)      # the fallen city on his right: broken blocks with flat faces, his foot on one
    slab(m, (1.17, -.10, .50), (.39, .62, .50), (0, 0, 1), -.05, .012, .025); slab(m, (1.17, -.10, 1.07), (.42, .68, .075), (0, 0, 1), -.05, .012, .02); slab(m, (1.17, -.06, 1.34), (.36, .56, .20), (0, 0, 1), .04, .012, .025)      # on his left a piece of cornice and a block on it
    for c, ax, a in (((-1.52, -.20, 1.04), (1, 1, 0), .8), ((-1.05, -1.05, .30), (0, 1, 1), .7), ((1.56, .52, 1.56), (1, 1, 1), .9)): F.add(solid(c, (.22, .22, .22), turn(ax, a), .01), .01, sub=True)      # corners broken off
    return plinth(m)

if __name__ == '__main__': check(e)
