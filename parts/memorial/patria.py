# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Upper group of the war memorial on the Avenida (BRIEF.md) as distance fields, by the tools of parts/king_jose and parts/pombal (west.py, south.py).
top(h) = Patria with flag, cloak and wreath, the crouching soldier, their rock. h = cell in metres.
Frame: x = front (east), y = north, z = 0 at the top of the lowest slab. Joints read from photos 275 and 263 with measure/cams.json. Faces invented.
WREATH(points) = which of them are the bronze wreath. Preview: look.sh. State and what is left: NOTES.md, LEFT.md."""
import os, pathlib, sys
import numpy as np
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / p) for p in ('king_jose', 'pombal')]; sys.dont_write_bytecode = True
from west import *
import south as SO
from groups import waves, eyes, drape

WC, WR = A(1.07, -.25, 7.80), .27      # wreath: centre and radius of its ring, level over the helmet; her fingers hook its west point

def WREATH(p):
    """True where a point (n x 3) is the bronze wreath: within 11 cm of its ring, but not in the fist that holds it (a ball of 11 cm at the ring's west point)."""
    p = np.atleast_2d(p) - WC; return (np.hypot(np.hypot(p[:, 0], p[:, 1]) - WR, p[:, 2]) < .11) & (np.linalg.norm(p + (WR, 0, 0), axis=1) > .11)
def ring(c, r, n=25, z=0.): a = np.linspace(0, 2 * np.pi, n); return A(*c) + np.stack([r * np.cos(a), r * np.sin(a), z * np.sin(a)], 1), np.stack([np.cos(a), np.sin(a), 0 * a], 1)

HILLS = [(-.45, .15, .80, .40), (-.40, -.76, .34, .52), (.70, -.52, .40, .22), (.42, .60, .36, .62), (.05, -.30, .50, .28), (-1.0, -.3, .4, .10)]      # x, y, radius, height: under her, his fist, his knee, the pile of beams, his seat
def rock(F, lo=(-1.36, -.93), hi=(1.36, .93), z0=5.23):
    """Broken rock as one surface on the block's top: it ends in a wandering edge just inside the block's own edge, so nothing hangs over."""
    g = np.random.default_rng(5); x, y = F.ax[0][:, None], F.ax[1][None]; z = .11 + sum(h * np.exp(-((x - a) ** 2 + (y - b) ** 2) / r ** 2) for a, b, r, h in HILLS) + 0 * x * y; w = 0 * z
    for i in range(24): f = 4 * 12 ** (i / 23); a, o = g.uniform(0, 6.28, 2); q = np.sin(f * (x * np.cos(a) + y * np.sin(a)) + o + 1.3 * np.sin(.6 * f * (y * np.cos(a) - x * np.sin(a)) + 2 * o)); z = z + .11 / f * (1 - 2 * np.abs(q) if i % 3 == 0 else q); w = w + .13 / f ** .8 * q      # every third wave is creased: broken faces
    e = np.min(np.broadcast_arrays(x - lo[0], hi[0] - x, y - lo[1], hi[1] - y), 0) - np.abs(w) * 1.3 - .015; z = np.where(e > 0, z0 + z * np.sqrt(np.clip(e / .20, 0, 1)), -9.)
    for i in range(F.n[0]): F.d[i] = np.minimum(F.d[i], np.maximum((F.ax[2][None] - z[i][:, None]) * f4(.7), f4(z0 - .06) - F.ax[2][None]).astype(f4))
    for i in range(16): c = A(g.uniform(lo[0] + .28, hi[0] - .28), g.uniform(lo[1] + .28, hi[1] - .28), 0); c[2] = z0 + .10 + sum(h * np.exp(-((c[0] - a) ** 2 + (c[1] - b) ** 2) / r ** 2) for a, b, r, h in HILLS); stone(F, c, g.uniform(.10, .18, 3) * (1, 1, .7), 60 + i, k=.05)

def grown(F, r, by):
    """The solid so far grown out by `by` metres (at most r) and rounded over r: heavy cloth over a body. Counts full cells, so it does not depend on how far the distances of F reach."""
    n = max(1, round(r / F.h)); return ((.5 - blur((F.d < 0).astype(f4), n)) * f4((2 * n + 1) * F.h) - f4(by)).astype(f4)
def hug(F, q, c, off):
    """Points q pushed out from c and walked back to the surface; one that meets nothing stays where it was given."""
    q = np.asarray(q, float); o = q + (q - c) * .6; m = march(F, o, c - q, off); return np.where((np.abs(m - o).sum(1) > 1e-9)[:, None], m, q)

def patria(F, s=2.35):
    with part(F, (-1.6, -1.25, 5.2), (1.5, 1.3, 11.2)) as G:
        h = G.h; dirs = [sq(*u) for u in (((1, 0, 0), (0, 0, 1)), ((1, 0, .0), (.04, 0, 1)), ((1, 0, -.1), (.10, 0, 1)), ((1, 0, -.3), (.30, 0, 1)), ((1, -.12, -.6), (.55, 0, .85)))]
        arms = {-1: dict(wrist=(.50, -.22, 7.93), pole=(-.7, -.3, -.7), hand=(.85, -.08, -.4), palm=(0, 0, -1), curl=(1.0, 1.1, 1.0), thumb=(.5, .5), girdle=.55), 1: dict(wrist=(.12, .80, 8.52), pole=(-.8, .3, -.6), hand=(.5, .4, .75), palm=(0, 1, 0), curl=(1.1, 1.3, .9), thumb=(.5, .5), girdle=.45)}
        M, b, W = person('female', s, (-.25, .30, 7.78), *dirs, arms, {-1: (A(-.30, .08, 6.00), A(1, -.1, 0), A(1, -.15, -.25)), 1: (A(-.18, .52, 6.00), A(1, .1, 0), A(1, .15, -.25))}, {**SO.CALM, 'jaww': .95, 'chin': .004, 'nose': .65}, (('upper', .96), ('fore', .94)), .97); J = lambda n: W(b.head_of(n))
        for v, f in M: G.solid(v, f, .006, band=.14)
        sL, sR, nk = J('upperL'), J('upperR'), J('neck'); z0 = (sL[2] + sR[2]) / 2
        if os.environ.get('JOINTS'): print('patria', {n: J(n).round(2) for n in ('neck', 'head', 'upperL', 'upperR', 'foreL', 'foreR', 'handL', 'handR', 'chest', 'spine')}, W(b.to('head', b.eye)).round(3), z0)
        # dress: the body grown out from the belt to the neck line, short sleeves with it; below the belt one column of long folds to the rock
        i, j = (int((z - G.lo[2]) / h) for z in (7.98, z0 + .12)); B = G.d[:, :, i:j]; D = blur(np.minimum(B, .25), max(1, round(.07 / h))) - f4(.035); G.d[:, :, i:j] = np.minimum(B, np.where(G.ax[0][:, None, None] < .22, D, 1).astype(f4)); del B, D
        a = np.arange(11) * .571 + .2; SO.column(G, [(8.65, -.24, .30, .30, .38), (8.1, -.26, .30, .36, .43), (7.5, -.27, .30, .38, .45), (6.8, -.28, .30, .42, .47), (6.1, -.32, .29, .52, .52), (5.62, -.36, .28, .62, .58)], [(q, q + .25 * np.sin(3 * q), .05 + .025 * np.sin(5 * q), .17 + .05 * np.cos(2 * q), -.1 + .2 * (i % 3)) for i, q in enumerate(a)], .05)
        t = np.radians(np.linspace(-50, 85, 15)); v = np.stack([np.cos(t), np.sin(t), 0 * t], 1); c = A(-.18, .30, 8.27); p = march(G, c + v * .75, -v, .0); r = np.minimum(np.linalg.norm((p - c)[:, :2], axis=1), .44); G.add(tube(c + v * (r + .01)[:, None], .055, .028, v, 3), .008)      # belt under the breast, in front only: her right arm hangs over its south end
        on = lambda y, z: march(G, [(.7, y, z)], (-1, 0, 0), .0)[0]
        for y in np.linspace(.08, .50, 6): G.add(tube([on(y, z) for z in (8.31, 8.38, 8.46)], [.020, .016, .010]), .03)      # the bodice gathers into the belt
        for y, z in ((.16, 8.66), (.40, 8.62), (.12, 8.50), (.44, 8.48), (.28, 8.56)):      # five groups of leaves in relief
            for a in (-.9, 0, .9): t = A(0, np.sin(a), np.cos(a)); G.add(ell(on(y, z) + t * .05, (.055, .028, .028), turned(t, X)), .006)
        for t in (sL, sR): e = J('fore' + ('L' if t is sL else 'R')); u = unit(e - t); cuff(G, t + u * .42, u, .19, .050, .030, k=.012)
        hd, R, _ = waves(G, b, W, 11, .010); lines(G, b, W, .8, .4); Rh = b.rot_of('head'); c0, cap = A(0, .088, .048), A(.081, .100, .094) * 1.05
        for e in b.eyec: G.add(ell(W(b.to('head', e + A(0, -.007, .004))), A(.017, .010, .009) * s, Rh), .005)      # lowered lids: she looks down
        for d in (-1, 1):      # hair combed back in waves from a centre parting, over the ears, into a low soft roll along the nape
            for i in range(8):
                f0 = np.radians(24 + 17 * i); o0 = A(d * .04, -np.cos(f0), np.sin(f0)); o1 = unit(A(d * .95, .20 + .08 * i, -.25)); u = np.linspace(0, 1, 9)[:, None]; o = (1 - u) ** 2 * o0 + 2 * u * (1 - u) * unit(o0 + o1 + A(d * .9, 0, .3)) + u * u * o1; o /= np.linalg.norm(o, axis=1)[:, None]
                o += np.cross(o, np.gradient(o, axis=0)) * .3 * np.sin(3 * np.pi * u + i); q = [hd(x) for x in c0 + o * cap] + [hd(A(d * .078, .115 + .008 * i, -.040))]; G.add(tube(q, .026 * np.interp(np.linspace(0, 1, 10), [0, .2, .8, 1], [.6, 1, 1, .8]), .030, None, 3), .004)
            G.add(ell(hd(A(d * .066, .100, -.020)), (.05, .10, .10), R), .04)
        G.add(tube([hd(A(*q)) for q in ((-.066, .125, -.050), (-.04, .160, -.064), (0, .175, -.068), (.04, .160, -.064), (.066, .125, -.050))], [.035, .058, .066, .058, .035], None, None, 5), .03)
        # cloak: from the shoulders round the back, falling wide to the rock and trailing behind
        t = np.radians(np.linspace(-120, 72, 9)); rows = [np.stack([cx - rx * np.cos(t), cy + ry * np.sin(t), z + 0 * t + dz * np.cos(t)], 1) for z, cx, cy, rx, ry, dz in ((z0 + .10, nk[0] - .05, .27, .20, .53, -.04), (z0 - .35, nk[0] - .07, .24, .38, .63, 0), (7.9, -.33, .18, .50, .67, 0), (7.0, -.36, .10, .60, .70, 0), (6.2, -.40, .03, .68, .72, 0), (5.62, -.42, .0, .74, .72, 0))]
        cloth(G, rows, .030, lines=[(q, q + .03 * np.sin(9 * q), .075 - .03 * (i % 2), .060, .08 + .1 * (i % 3)) for i, q in enumerate(np.linspace(.07, .93, 10))], seed=3, n=14, hem=.022, k=.02, ripple=.025, flip=-1)
        for q in ([rows[0][0], sR + A(.10, .04, .12), (.16, .14, 8.78), (.18, .30, 8.62), (.14, .46, 8.50)], [sL + A(.04, -.10, .12), (.14, .46, 8.72), (.14, .46, 8.50)]): G.add(tube(hug(G, np.array([A(*x) for x in q]), A(-.15, .30, 8.6), .01), np.linspace(.055, .03, len(q)), np.linspace(.036, .02, len(q)), None, 4), .012)      # the cloak's edge: a rolled band from her right shoulder in a V across the breast
        # furled flag on its pole at her left shoulder, spear head; the wreath in her right hand
        px = lambda z: .01 + (10.70 - z) * .06; P = lambda z, a, b, y=.89: (z, px(z), y, a, b, 0); G.add(tube([(px(z), .89, z) for z in (10.70, 8.2, 5.75)], .038), .01)      # the pole leans a little to the east on its way down
        fl = [(10.52, 0, .89, .050, .045), (10.25, 0, .89, .07, .06), (9.75, -.01, .88, .09, .075), (9.3, -.06, .85, .16, .10), (8.9, -.17, .81, .27, .10), (8.3, -.21, .78, .28, .10), (7.65, -.22, .76, .27, .10)]      # z, shift to the west, y, half widths: slim under the cord, then a flat sheet over her left shoulder and side down to the hip
        drape(G, [(z, px(z) + dx, y, a, b, 0) for z, dx, y, a, b in fl], 5, twist=.25, seed=12, folds=8, amp=.06, width=.045, start=.10, sway=.08, th=.018, k=.01, crush=.02, ripple=.02)
        G.add(tube([(px(z) + dx, y, z + .03) for z, dx, y, a, b in fl[1:]], [a - .03 for z, dx, y, a, b in fl[1:]], [b - .03 for z, dx, y, a, b in fl[1:]], (0, 1, 0), 4), .02); G.add(tube([(px(10.52) + .06 * np.sin(a), .89 - .055 * np.cos(a), 10.52 + .012 * np.sin(2 * a)) for a in np.linspace(0, 2 * np.pi, 13)], .024), .008); G.add(ell((px(10.58), .89, 10.59), (.06, .055, .05)), .01); G.add(ell((.19, .86, 8.62), (.14, .13, .16)), .04)      # its filling, the cord, a tuft of cloth over the cord, a bunch of cloth closed in her left fist
        G.add(tube([(.01, .89, 10.62), (.015, .89, 10.76), (.02, .89, 10.88), (.02, .89, 11.02), (.02, .89, 11.13)], [.045, .040, .095, .055, .02], [.045, .040, .032, .028, .02], (1, 0, 0), 4), .008); G.add(ell((.012, .89, 10.70), (.07, .07, .045)), .008)
        c, v = ring(WC, WR, 41, .02); L = 2 * np.pi * WR; G.add(tube(c, .062, .050, (0, 0, 1), 3, info=True), .008, disp=lambda X_, Y, Z_, U: (.016 * np.sin(U[0] * 16 * 2 * np.pi / L + 2 * np.sin(U[1]))).astype(f4)); g = np.random.default_rng(4)
        for i in range(40): tn = A(-v[i, 1], v[i, 0], 0); G.add(ell(c[i] + v[i] * (.045 if i % 2 else -.035) + Z * g.uniform(-.03, .04), (.10, .038, .022), turned(tn + v[i] * g.uniform(-.5, .5) + Z * g.uniform(-.3, .3), Z + v[i] * g.uniform(-.6, .6))), .006)      # laurel leaves

def soldier(F, s=1.9, yaw=.21):
    """Crouches on his right heel, right knee on the rock, left knee up, leaning on the straight right arm; yaw turns him to the north-east."""
    c_, s_ = np.cos(yaw), np.sin(yaw); Y = lambda v: (v[0] * c_ - v[1] * s_, v[0] * s_ + v[1] * c_, v[2])
    with part(F, (-.9, -1.25, 5.2), (1.6, .95, 7.95)) as G:
        b, W, J = man(G, (.14, -.44, 6.18), [(Y(f), Y(u)) for f, u in (((1, 0, -.35), (.35, 0, 1)), ((1, 0, -.6), (.6, 0, 1)), ((1, 0, -.9), (.9, 0, 1)), ((1, 0, -1.6), (1, 0, .45)), ((1, .05, -.2), (.2, 0, 1)))],
            {-1: ((-.30, -.88, 6.10), (-1, -.4, .3), (-.2, -.1, -1), (-1, 0, 0), (1.2, 1.3, 1.2), .1), 1: ((.36, .46, 6.44), (-.3, 1, .4), (-.2, .5, -.8), (0, 0, -1), (.5, .6, .5))}, {1: ((1.00, .12, 5.52), (1, .1, .6), (1, .55, -.05)), -1: ((.10, -.72, 5.50), (1, -.2, -.6), (-.6, 0, -1))}, s,
            dict(nose=.9, big=1.05, bridge=.06, jaww=1.08, bone=.003, socket=.004, brow=.004, chin=.004))
        if os.environ.get('JOINTS'): print('soldier', {n: J(n).round(2) for n in ('neck', 'head', 'upperL', 'upperR', 'handL', 'handR', 'pelvis', 'chest')}, W(b.to('head', b.eye)).round(3))
        nk, ch, pv, sL, sR = J('neck'), J('chest'), J('pelvis'), J('upperL'), J('upperR'); u = unit(nk - ch); l = unit(sL - sR); f = unit(np.cross(l, u)); R = np.stack([f, l, u], 1); kL, aL = J('shinL'), J('footL'); x, y, z = (g.reshape([-1 if i == j else 1 for j in range(3)]) for i, g in enumerate(G.ax))
        # greatcoat: trunk, hips and thighs in one heavy mass (the body grown out), not the head, the left shin or the boots
        m = ((x - nk[0]) * u[0] + (y - nk[1]) * u[1] + (z - nk[2]) * u[2] < .02) & ~((z < kL[2] - .10) & (x > kL[0] - .30)) & (x > .0); G.d = np.where(m, np.minimum(G.d, grown(G, .09, .08)), G.d)
        te = W(b.to('footL', b.bones['footL'][1])); G.add(tube([kL + (aL - kL) * .12, (kL + aL) / 2, aL], [.165, .175, .13], None, None, 6, info=True), .02, disp=lambda X_, Y, Z_, U: (.010 * np.sin(U[0] * 50 + U[1])).astype(f4)); G.add(tube([aL + (aL - kL) * .05, (aL + te) / 2, te + (te - aL) * .2], [.140, .130, .105]), .04)      # puttee and boot of the leg that shows
        G.add(tube([sR + u * .07, nk + u * .05 - f * .05, sL + u * .07], [.19, .23, .19], [.17, .19, .17], f, 6), .06); G.add(tube([nk + u * .04, nk + u * .13 + f * .04], [.18, .16], [.16, .14], f, 4), .03); hj = J('head'); G.add(tube([nk, hj + unit(hj - nk) * .07], [.19, .175]), .03)      # hunched shoulders and a collar: the chin sits in it
        w = pv + (ch - pv) * .40; cuff(G, w, u, .62, .07, .028, k=.012)      # belt, two rows of pouches on each side of the chest, pack and rolled blanket on the back
        for a in (-1.15, -.72, -.30, .30, .72, 1.15):
            v = f * np.cos(a) + l * np.sin(a)
            for dz, hz in ((.16, .11), (.40, .10)): q = march(G, [w + u * dz + v * .95], -v, .0)[0]; G.add(solid(q + u * .02, (.075, .085, hz), np.stack([v, np.cross(u, v), u], 1), .03), .012)
        G.add(solid(ch - f * .46 + u * .10, (.16, .28, .30), R, .08), .04); G.add(tube([ch - f * .48 + u * .44 - l * .30, ch - f * .53 + u * .48, ch - f * .48 + u * .44 + l * .30], .12), .03)
        for d in (-1, 1): q = np.array([ch - f * .36 + u * .30 + l * d * .22, nk - u * .06 + l * d * .25 - f * .12, nk - u * .10 + l * d * .25 + f * .22, ch + f * .40 + l * d * .22, w + f * .5 + l * d * .20]); G.add(tube(hug(G, q, ch, .008), .055, .022, None, 4), .008)      # shoulder straps
        # coat tails: one tent of heavy cloth from the belt to the rock, from his back round the south side to the knee that is up; bag and bottle lie on it at the right hip
        a = np.radians(np.linspace(35, -215, 11)); rows = [np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a), z_ + 0 * a], 1) for z_, cx, cy, rx, ry in ((w[2] + .02, w[0], w[1], .36, .36), (pv[2] - .05, pv[0] + .14, pv[1], .50, .44), (5.85, .32, -.38, .66, .45), (5.42, .34, -.36, .80, .46))]
        cloth(G, rows, .030, lines=[(q, q + .05 * np.sin(7 * q), .11 - .03 * (i % 2), .075, .04 + .08 * (i % 3)) for i, q in enumerate(np.linspace(.08, .92, 6))], seed=11, hem=.02, k=.03, ripple=.045, flip=-1)
        for c_, hf in ((pv - f * .10 - l * .40 + u * .02, (.16, .08, .18)), (pv + f * .16 - l * .40 - u * .06, (.11, .08, .14))): q = march(G, [c_ - l * .5], l, .0)[0]; G.add(ell(q + l * .02, hf, R), .02)
        limbs(G); [G.add(tube([J('upper' + d), J('fore' + d), J('hand' + d) - (J('hand' + d) - J('fore' + d)) * .12], [.165, .145, .125]), .03) for d in 'RL']; [sleeve(G, J, d, 1.0, .21, roll=False) for d in 'RL']
        for d in 'LR': e, w_ = J('fore' + d), J('hand' + d); G.add(tube([e, (e + w_) / 2, w_ - (w_ - e) * .08], [.150, .135, .115]), .03); cuff(G, w_ - (w_ - e) * .10, w_ - e, .12, .040, .024)
        H = lambda *q: W(b.to('head', b.eye + A(*q))); Rh = b.rot_of('head'); zt = b.top - b.eye[2]      # flat British helmet: shallow crown, wide brim
        G.add(ell(H(0, .085, zt - .095), A(.150, .166, .020) * s, Rh), .012); G.add(ell(H(0, .085, zt - .095), A(.112, .126, .100) * s, Rh), .02); lines(G, b, W, 1., .8)
        q = np.array([H(.07, .06, zt - .06), H(.075, .02, -.11), H(0, -.03, -.135), H(-.075, .02, -.11), H(-.07, .06, zt - .06)]); G.add(tube(hug(G, q, H(0, .08, 0), .004), .030, .014, None, 4), .006)      # chin strap

def top(h=.03):
    F = Field((-1.62, -1.27, 5.15), (1.62, 1.32, 11.2), h); rock(F)
    for c, hf, u in (((.78, .40, 5.80), (.28, .045, .045), (.1, .05, 1)), ((.64, .52, 5.86), (.30, .05, .04), (-.08, .1, 1)), ((.92, .58, 5.72), (.22, .04, .04), (.05, -.1, 1)), ((.50, .72, 5.92), (.48, .06, .05), (1, .25, .40)), ((.42, .74, 5.90), (.44, .05, .05), (1, -.15, -.35)), ((.08, .70, 5.84), (.30, .055, .05), (.8, .6, .25))): F.add(solid(c, hf, turned(u, (.3, 1, .2)), .012), .012)
    for c, r in (((.34, .50, 6.22), (.30, .20, .10)), ((.15, .66, 6.00), (.30, .17, .09)), ((.62, .80, 5.66), (.27, .14, .08))): F.add(ell(c, r, turned((1, .3, 0), (-.3, 1, 0))), .03)
    keep = lambda ex, ey: np.maximum(np.abs(F.ax[0])[:, None, None] - f4(ex), np.abs(F.ax[1])[None, :, None] - f4(ey)); F.d = np.maximum(F.d, keep(1.36, .93)); patria(F); soldier(F)      # rock and beams end at the rock's own edge
    F.d = np.maximum(F.d, np.where(F.ax[2][None, None] < 6.0, keep(1.40, .97), f4(-9))); return F      # and below 6 m nothing hangs over the block
def heads(h=.012, c=(.05, .29, 9.20), fig=patria):
    """One head and shoulders in a cube of .8 m, for a look at the build cell in seconds: heads = hers, helm = his."""
    F = Field(A(*c) - .4, A(*c) + .4, h); fig(F); return F
def helm(h=.012): return heads(h, (.92, -.27, 7.2), soldier)
