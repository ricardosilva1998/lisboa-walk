# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""w, inner left: Vasco da Gama. Frame and tools as men.py."""
from men import *
from men import A, unit
from top import scroll
FACE_W = dict(FACE, socket=.013, brow=.008, nose=.88, big=1.10)      # eye sockets and brows deep enough for 25 to 60 m, a straight nose of modest size

class Body(Man):
    """Man with the size of the head open (men.py fixes it at 1.10, which gives under seven heads)."""
    def __init__(s, h, hip, look, arms, legs, grow=1.07, chest=(.0, 0, 1), pelvis=(0, 0, 1), neck=-.26, short=.42):
        s.F = Field(LO, HI, h); s.T, s.E = tools(s.F); sq = lambda f, u: (np.asarray(f, float) - np.asarray(u, float) * np.dot(f, u) / np.dot(u, u), np.asarray(u, float))
        M, s.b, s.W = person('male', S, hip, *(sq(*q) for q in (((0, -1, 0), pelvis), ((0, -1, 0), (A(*pelvis) + A(*chest)) / 2), ((0, -1, 0), chest), ((look[0] * .4, -1, 0), (0, neck, 1)), (look, (0, -.06, 1)))), arms, legs, FACE_W, FAT, grow, lambda b: b.long.update(neck=short))
        [s.F.solid(v, f, .01) for v, f in M]; s.R = s.b.rot_of('head'); sol = s.F.solid; s.F.solid = lambda v, f, k=.01, band=.05: sol(v, f, k, max(band, .14))      # thin sheets known only 1.4 cells far gave striped cloth

def rope(F, pts, r, k=.02, pitch=.55):
    """Thick rope of three twisted strands: narrow grooves wind round it."""
    F.add(tube(pts, r + .04, None, None, 6, info=True), k, disp=lambda X, Y, Z, U: .04 + .035 * (1 - np.abs(np.sin(1.5 * (U[1] + U[0] * 2 * pi / pitch))) ** .5), m=.12)
def ring(c, R, e1, e2, n=17): c, e1, e2 = A(*c), unit(A(*e1)), unit(A(*e2)); return [c + R * (np.cos(q) * e1 + np.sin(q) * e2) for q in np.linspace(0, 2 * pi, n)]

def band(F, rows, th=.07, k=.006):
    """Broad flat band with square edges: rows of (inner edge, outer edge) from the top down; its face looks south."""
    g = np.asarray(rows, float); a, b = (sdf.spline(g[:, j], 6) for j in (0, 1)); n = np.cross(b - a, np.gradient(a, axis=0)); n /= np.linalg.norm(n, axis=1)[:, None]; n = n * -np.sign(n[:, 1:2]) * th
    V = np.stack([a, b, b - n, a - n], 1); l = len(a); i = np.arange(l * 4).reshape(l, 4); q = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); q = np.vstack([q, i[:1], i[-1:, ::-1]])
    F.solid(V.reshape(-1, 3), np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), k, band=.05)

def brim(F, b0, Rb, r0=.50):
    """Upturned brim as a thin shell: two big lobes that meet in one notch above the forehead, lower behind."""
    def fn(X, Y, Z):
        x, y, z = ((X - b0[0]) * Rb[0, j] + (Y - b0[1]) * Rb[1, j] + (Z - b0[2]) * Rb[2, j] for j in range(3)); q = np.arctan2(x, -y); r = np.hypot(x, y * 1.05) - r0
        hg = .235 - .20 * np.exp(-(q / .10) ** 2) - .06 * np.clip((np.abs(q) - 1.5) / 1.2, 0, 1) + .02 * np.cos(2 * (np.abs(q) - .8)); r = r - .09; u = np.clip((r * -.08 + z * hg) / (.08 ** 2 + hg ** 2), 0, 1)      # the fold below is the widest place, the lobes lean in against the crown
        return (np.hypot(r + u * .08 - .02 * np.sin(u * pi), z - u * hg) - .03).astype('f4')
    F.add((b0 - 1., b0 + 1., fn), .012)

def head(m):
    """Soft flat cap whose upturned brim is two lobes meeting in a notch above the forehead; full broad short beard of small curls from ear to ear, squarish below, the moustache growing into it; hair at temples and nape."""
    from lion import comb
    F, T, E, H, R = m.F, m.T, m.E, m.H, m.R; g = np.random.default_rng(11)
    lines(F, m.b, m.W, 1.5, 1.2)
    E(H(0, .018, -.130), (.29, .20, .25), .05, R)      # the mass of the beard: chin block, square corners, jaw and cheeks up to the ear
    T([H(x, y, z) for x, y, z in ((-.076, .070, .0), (-.072, .040, -.060), (-.056, .004, -.112), (0, -.020, -.132), (.056, .004, -.112), (.072, .040, -.060), (.076, .070, .0))], [.05, .10, .14, .18, .14, .10, .05], k=.04)
    for d in (1, -1):
        E(H(d * .036, .008, -.160), (.14, .16, .13), .04, R); E(H(d * .052, .050, -.080), (.09, .20, .21), .08, R); E(H(d * .074, .075, -.010), (.06, .17, .18), .07, R); E(H(d * .046, -.002, -.080), (.10, .10, .15), .12, R); E(H(d * .058, .032, -.056), (.07, .17, .17), .09, R)
        T([H(d * .004, -.037, -.060), H(d * .024, -.035, -.066), H(d * .046, -.021, -.086), H(d * .052, -.012, -.104)], [.04, .065, .065, .05], k=.02)      # moustache, its ends sink into the beard
    E(H(0, .150, -.035), (.28, .14, .26), .05, R); E(H(0, -.014, -.100), (.17, .11, .11), .04, R)      # hair in the nape; the beard full under the lip
    dn, bk = R @ A(0, 0, -1), R @ A(0, 1, 0); P = []
    for z in (.0, -.03, -.055, -.08, -.092, -.110, -.130, -.150, -.168):      # small curls in rows from the temple down, later rows over earlier ones
        lim = 1.2 if z < -.12 else 2.0 if z < -.02 else 3.1; free = .0 if z < -.085 else .75 if z < -.02 else 1.25; n = 15 if z < -.02 else 12
        P += [H(.10 * np.sin(q), .03 - .10 * np.cos(q), z + g.uniform(-.008, .008)) for q in np.linspace(-lim, lim, n) + g.uniform(-.06, .06, n) if abs(q) >= free]
    P = np.array(P); c = np.array([H(0, .03, 0)] * len(P)); c = c + ((P - c) @ dn)[:, None] * dn; P = F.hug(P, 0., c, 60)
    comb(F, F, P, lambda p: dn + bk * .25, .15, .036, g, .012, .75, .006, .010)
    for d in (1, -1): p = F.hug(np.array([H(d * x, -.06, -.058) for x in (.008, .020, .032)]), 0., np.array([H(d * x, .0, -.060) for x in (.008, .020, .032)]), 60); comb(F, F, p, lambda p: R @ A(d, .45, -.55), .17, .036, g, .02, .35, .008, .01)      # moustache strands
    Rb = R @ turn((1, 0, 0), .16) @ turn((0, 1, 0), -.04); up = Rb @ A(0, 0, 1); b0 = H(0, .082, .052)      # wide soft cap, dipping at the front
    F.add(cone(b0 - up * .03, b0 + up * .04, .57, .59, .95, Rb @ A(1, 0, 0), .02), .02); brim(F, b0, Rb); E(b0 + Rb @ A(0, -.55, .025), (.05, .04, .035), .02, Rb)      # the foot of the notch closed
    E(b0 + up * .11, (.53, .55, .16), .03, Rb); E(b0 + up * .19 + Rb @ A(.05, .04, 0), (.40, .42, .12), .06, Rb)      # the low soft crown inside the brim, sagging a little to one side

def trunk(m):
    """Doublet smooth over a broad chest with one middle seam, small cross on a chain, flat belt, skirt whose front ends in a point."""
    F, T, E = m.F, m.T, m.E
    wound(F, [(.0, .0, 6.5), (.0, -.08, 6.0), (.0, -.07, 5.4), (.0, -.03, 4.75)], [.58, .80, .76, .70], [(.30, -1.4, .42, 1.0, .03, .5), (.70, 1.4, .82, -1.0, .03, .6), (.86, -1.2, .92, 1.2, .02, .6)], .022, .05, .05, [.40, .54, .50, .46])      # flat and firm, no belly
    T(F.hug([(0, -1.4, z) for z in np.linspace(6.2, 5.1, 7)], .0, [(0, .3, 5.5)] * 7, 60), .035, k=.02)      # the middle seam
    c = F.hug([(0, -1.4, 6.10)], .02, [(0, .3, 6.10)], 60)[0]; T([c + A(0, 0, .10), c - A(0, 0, .13)], .055, .04, (0, -1, 0), .006); T([c - A(.10, 0, 0), c + A(.10, 0, 0)], .055, .04, (0, -1, 0), .006)
    for d in (1, -1): F.add(tube(F.hug([(d * (.03 + .47 * np.sin(q)), -1.4, 6.22 + .42 * (1 - np.cos(q))) for q in np.linspace(0, 1.5, 9)], .012, [(0, .3, 6.3)] * 9, 60), .045, None, None, 6, info=True), .006, disp=lambda X, Y, Z, U: .015 + .013 * (1 - np.abs(np.cos(U[0] * pi / .085))), m=.08)      # a fine chain of links in one curve round the neck
    a = np.radians(np.linspace(-118, 118, 25)); hem = lambda q: 4.30 - .34 * np.exp(-(q / .27) ** 2) + .14 * np.exp(-((abs(q) - .58) / .10) ** 2) - .10 * np.exp(-((abs(q) - 1.05) / .30) ** 2)      # the skirt: flat, flaring a little; a pointed tab in front, a pointed flap on each side, notches between
    rows = [[A(rx * np.sin(q), -.03 - ry * np.cos(q), z0 + (hem(q) - z0) * u) for q in a] for u, z0, rx, ry in ((0, 4.96, .74, .52), (.5, 4.96, .81, .57), (1, 4.96, .87, .62))]
    sheet(F, rows, [(((.1, .30), (1, .27)), .05, .05), (((.1, .70), (1, .73)), .05, -.05)], th=.055, n=10, flip=-1, hem=.0)
    T([p + A(0, -.05, .10) for p in rows[2]], .065, .03, (0, -1, 0), .008)      # stitched border along its hem
    F.add(cone((0, -.03, 4.90), (0, -.03, 5.08), .56, .56, 1.36, (1, 0, 0), .015), .006)      # the belt lies flat
    T(F.hug([(.11 * np.sin(q), -1.4, 4.44 + .13 * np.cos(q)) for q in np.linspace(-2.5, 2.5, 9)], .0, [(0, .3, 4.44)] * 9, 60), .05, .035, (0, -1, 0), .01)      # the horseshoe on the tab

def legs(m):
    """Close short trousers with a worked pattern and one band above the knee, the knee free, soft boots with a slanting turned top and uneven hard folds."""
    F, T = m.F, m.T
    for t in 'RL':
        hp, kn, an = m.leg(t); d = 1 if t == 'L' else -1; u, v = kn - hp, an - kn; uu = unit(u); g = np.random.default_rng(5 + d); j = lambda a: a + g.uniform(-.05, .05); f = unit(A(0, -1, 0) - uu * -uu[1])
        wound(F, [hp + u * x for x in (.02, .25, .50, .72, .92)], [.46, .52, .50, .42, .35], [(.25, d * 1.5, .40, -d * .6, .03, .8), (.55, -d * 1.4, .72, d * .8, .02, .7, .05), (.10, d * .3, .30, d * 1.9, -.02, .6)], .03, .06, .03)      # puffed thigh breeches
        F.add(cone(hp + u * .86, hp + u * .86 + uu * .13, .375, .355, 1, None, .015), .01); sd = np.cross(uu, f)      # the one band above the knee
        for x0, x1 in ((.30, .52), (.60, .82)):      # the worked pattern: two rows of three low flat panes
            P = lambda q, x, o=.022: F.hug([hp + u * i + (np.cos(j) * f + np.sin(j) * sd) * .9 for i, j in zip(np.atleast_1d(x), np.atleast_1d(q))], o, [hp + u * i for i in np.atleast_1d(x)], 60); X = np.linspace(x0, x1, 4)
            for q in (-.62, -.19, .24): band(F, [[a, b] for a, b in zip(P([q + d * .05] * 4, X), P([q + .38 + d * .05] * 4, X))], .07, .004)
            for i, q in enumerate((-.62, -.19, .24)): scroll(F, P([q + .19 + d * .05], [(x0 + x1) / 2 + .02], .06)[0], uu * (1 if i % 2 else -1), .115, .012, d * (1 if i < 2 else -1))      # leaf work in low relief, one scroll on each pane
        wound(F, [kn + v * x for x in (.05, .30, .55, .80, .98)], [.30, .30, .26, .205, .22], [(j(.60), -d * 1.5, j(.76), d * .5, .03, 1.5, .035), (j(.78), d * 1.4, j(.90), -d * .4, -.02, 1.5, .035), (j(.90), -d * 1.2, j(.98), d * .8, .02, 1.2, .03), (j(.22), -d * .6, j(.46), d * 1.6, .03, 1., .045), (j(.40), d * 1.3, j(.56), -d * .9, .02, 1.2, .04), (j(.66), d * .2, j(.70), d * 2.6, -.02, 1.1, .03), (j(.30), d * 1.8, j(.34), -d * .2, .02, .8, .04)], .045, .04, .02)      # soft leather: a straight shaft, slanting creases gathered at the slim ankle, each leg its own
        c0, c1 = kn + v * (.03 + .02 * d) + A(d * .03, .03, 0), kn + v * (.17 + .02 * d) + A(-d * .02, -.03, 0); F.add(cone(c1, c0, .31, .355, 1, None, .02), .02); T([c0 + f * .41 - unit(v) * .04, c0 + f * .39 + unit(v) * .08], [.07, .02], k=.01, sub=True); shoe(m, t)      # the turned top, slanting, notched in front

def coat(m):
    """Long open gown: one calm sheet round the back from front edge to front edge, down to below the knee, a few long raised folds of differing size; on his right its front hangs free, out from the leg. Collar and fronts are one broad flat band with a crisp edge."""
    F, T = m.F, m.T; rows = []; out = lambda z: np.interp(z, [1.85, 3.2, 4.4, 5.4], [.24, .20, .12, 0]); fwd = lambda z: np.interp(z, [1.85, 3.2, 4.4, 5.4], [.14, .12, .08, 0])
    for z, rx, ry, ex, ey in ((6.62, .50, .36, .30, -.14), (6.25, .90, .52, .56, -.44), (5.4, 1.02, .62, .70, -.60), (4.4, 1.04, .64, .76, -.60), (3.2, 1.08, .70, .86, -.56), (1.85, 1.12, .76, .93, -.50)): a = np.radians(np.linspace(72, 288, 9)); rows.append([A(-ex - .04 - out(z), ey - fwd(z), z)] + [A(-.04 - rx * np.sin(q), .04 - ry * np.cos(q), z) for q in a] + [A(ex - .04, ey, z)])
    back(m, rows, [(((.30, .13), (.6, .12), (1, .10)), .09, .09), (((.22, .22), (.6, .23), (1, .21)), .15, .12), (((.5, .34), (1, .35)), .08, .07), (((.3, .50), (.7, .52), (1, .5)), .13, .11), (((.45, .68), (1, .70)), .09, -.08), (((.25, .80), (.7, .79), (1, .82)), .14, -.11)], th=.06, n=14)
    g = np.random.default_rng(7)
    for d in (-1, 1): o = d < 0; band(F, [[(d * (xi + e + o * out(z)) - .04, yi - o * fwd(z), z), (d * (xo + o * out(z)) - .04, yo - o * fwd(z), z)] for z, xi, xo, yi, yo in ((6.66, .24, .52, -.14, -.02), (6.30, .38, .76, -.56, -.44), (5.60, .50, .88, -.78, -.66), (4.80, .56, .92, -.80, -.68), (3.80, .64, .98, -.76, -.66), (2.80, .72, 1.04, -.72, -.62), (1.82, .78, 1.08, -.66, -.58)) for e in (g.normal(0, .012),)])
    T([(-.44, .18, 6.68), (-.04, .34, 6.76), (.36, .18, 6.68)], .26, .10, (0, 1, 0), .04)      # the collar behind the neck

def arms(m):
    """Upper sleeves of the gown: one long puff with slashes cut open, a band under it; narrow lower sleeves with a cuff; the scroll in his right hand."""
    F, T = m.F, m.T
    for t, d in (('R', -1), ('L', 1)):
        sleeve(m, t, .25, .04, .06, .93, .025, .74); sh, el, wr = m.arm(t); u = el - sh; uu = unit(u); f = unit(A(0, -1, 0) - uu * -uu[1]); s_ = np.cross(uu, f); ax = lambda x: sh + u * x + A(d * .03, 0, 0); X, Rr = (-.04, .14, .42, .68), (.31, .43, .41, .29)
        T([ax(x) for x in X], Rr, k=.03)
        for a in (-1.2, -.4, .4, 1.2): n = np.cos(a) * f + np.sin(a) * s_; T([ax(x) + n * np.interp(x, X, Rr) for x in (.08, .26, .46, .62)], [.03, .075, .075, .03], .10, [n] * 4, .012, sub=True)      # the slashes: long openings between the panes of the puff
        F.add(cone(sh + u * .68, sh + u * .78, .29, .28, 1, None, .015), .01)
    r = m.J('middle1R'); F.add(cone(r + A(.02, .34, -.05), r + A(-.03, -.46, .08), .105, .105, 1, None, .015), .015)

def things(m):
    """Shield with a pointed foot under his left hand, sword at the left hip, the big anchor lying at a slant with one broad fluke up, thick rope on the plinth and a coil leaning at his right foot."""
    F, T, E = m.F, m.T, m.E
    sheet(F, [[(.80, -.72, z), (1.21, -.77, z + .03), (1.62, -.56, z)] for z in (4.00, 3.45)] + [[(.84, -.72, 3.0), (1.22, -.77, 3.0), (1.60, -.57, 3.0)], [(1.02, -.72, 2.5), (1.24, -.76, 2.5), (1.46, -.62, 2.5)], [(1.22, -.72, 2.10), (1.26, -.73, 2.08), (1.30, -.70, 2.10)]], [], th=.065, n=10, hem=.0, k=.02)
    T([(.40, -.60, 5.00), (.56, -.84, 4.84)], .05, .035, (0, -1, 0), .01); T([(.55, -.87, 4.92), (.60, -.86, 4.60), (.76, -.80, 3.7), (.90, -.65, 3.0), (1.06, -.66, 1.15)], [.05, .06, .055, .05, .05], .04, (0, -1, 0), .015); E((.55, -.88, 4.91), .08, .01); T([(.50, -.91, 4.55), (.61, -.87, 4.58), (.72, -.82, 4.61)], .05, .04, (0, 0, 1), .01)      # a strap from the belt, the thin sword hanging at his left hip, slanting down, partly behind the shield
    C = A(.96, -.88, .36); T([(.10, .30, 1.50), (.55, -.25, .95), C], [.13, .15, .17], .12, (0, -1, .6), .03)      # anchor: the shank runs back between his legs
    T([C, (1.22, -.88, .70), (1.34, -.80, 1.40)], [.21, .20, .18], .13, (0, -1, 0), .03); T([C, (.86, -1.10, .26), (.74, -1.34, .22)], [.17, .15, .12], .11, (0, 0, 1), .03)      # its arms: one up, one along the ground
    sheet(F, [[(1.50, -.74, 2.20), (1.53, -.74, 2.20)], [(1.27, -.78, 1.85), (1.60, -.72, 1.82)], [(1.00, -.84, 1.42), (1.63, -.70, 1.36)], [(1.20, -.82, 1.22), (1.46, -.78, 1.18)]], [], th=.07, n=8, hem=.0, k=.02)      # the broad fluke, an arrow head, its point up under the foot of the shield
    for z, R in ((.22, .38), (.46, .35), (.70, .38)): rope(F, ring((1.12, -.02, z), R, (1, 0, 0), (0, 1, 0)), .125)      # rope laid in turns behind the fluke
    rope(F, [(.95, .30, .22), (.3, .62, .20), (-.5, .60, .20), (-1.05, .20, .22), (-1.25, -.35, .30)], .125)      # and running behind his feet to the coil
    for R, o in ((.50, 0), (.46, .22)): rope(F, ring(A(-1.06, -.46, .64) + o * A(.35, -.9, .2), R, (.93, .37, 0), (-.08, .2, .97)), .12)      # the coil: two turns leaning against his right boot

def w(h=.03):
    """Vasco da Gama, calm, weight on his right leg, the left set forward; right hand down with a scroll, left hand on the shield."""
    m = Body(h, (-.04, .04, 4.14), (-.05, -1, -.03), {-1: dict(wrist=(-1.22, -.28, 4.00), pole=(-.7, .8, 0), hand=(-.05, -.25, -1), palm=(.9, 0, 0), curl=(1.0, 1.1, .8), thumb=(.5, .5), girdle=.1), 1: dict(wrist=(1.24, -.46, 4.20), pole=(.8, .7, 0), hand=(.25, -.75, -.45), palm=(0, -.3, -1), curl=(.35, .5, .4), thumb=(.3, .3), girdle=.1)},
        {-1: ((-.42, -.08, .36), (-.2, -1, .1), (-.35, -1, -.05)), 1: ((.48, -.48, .36), (.2, -1, .1), (.30, -1, -.05))}, chest=(-.05, 0, 1), pelvis=(.08, 0, 1))
    traps(m, .21, .09); head(m); trunk(m); legs(m); coat(m); arms(m); things(m)
    return plinth(m)

if __name__ == '__main__': check(w)
