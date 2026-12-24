# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""White marble bust of a bearded man with long hair and a cloak on its round pedestal on two square steps, square west of the Museu Militar (photo santa-apolonia-230). Face of nobody, no writing.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    $PY -W ignore parts/statues/apolonia_bust.py [look]    (0.7 GB, may run outside the queue)    -> cache/bust_apolonia{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; origin = middle under the lowest step, front towards +x, +y to the viewer's right, z up. 3.0 m high, lowest step 1.8 m wide."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np, manhead
from albuquerque import tool, finish, rid, stone
from sdf import Field, V, ell, tube, smooth
import arch_out as O
F = np.float32; TOP = 2.17      # where the bust's socle stands
def body(vox=.0042):
    f = Field((-.36, -.27, -.01), (.36, .25, .66), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; N = .47
    t([(0, .01, .04), (0, .005, .20), (0, .005, .32), (0, .012, .39), (0, .022, .455)], [.170, .205, .222, .190, .088], [.120, .138, .140, .116, .080], .02, 14)
    for s in (-1, 1): t([(s * .06, .02, .385), (s * .19, .02, .335), (s * .33, .02, .270)], [.085, .098, .100], [.085, .092, .092], .05, 14)
    d = f.d.copy(); side = np.abs(X); gap = X + F(.012) + F(.10) * (F(.30) - Z)      # coat, closed left over right down to the breast bone, creases drawn from button and armpit
    crease = F(.008) * rid(np.arctan2(Z - F(.20), side + F(.02)) * 7 + .7 * np.sin(side * 30)) * np.clip(side * 9 - .3, 0, 1) + F(.004) * np.exp(-((side - F(.178) - F(.10) * (F(.36) - Z)) / F(.007)) ** 2) * (Z > .14); crease = (crease + F(.013) * rid(side * 30 + (Z - F(.3)) * 16 + .9 * np.sin(Y * 22)) * np.clip((side - F(.13)) * 14, 0, 1)) * smooth(.10, .16, Z)
    f.d = np.maximum(d + crease, 0 * d - 1).astype(F); flap = np.maximum(d + crease - F(.009), np.maximum(-gap, np.maximum(gap - F(.17), Y))); h = np.maximum(F(.006) - np.abs(f.d - flap), 0); f.d = (np.minimum(f.d, flap) - h * h * F(40)).astype(F)
    front = lambda x, z: float(f.ax[1][np.argmax(f.d[int((x - f.lo[0]) / f.h), :, int((z - f.lo[2]) / f.h)] < 0)])
    for z in (.135, .195, .255): x = .020 - .10 * (.30 - z); e((x, front(x, z) - .002, z), (.0125, .008, .0125), .001)
    for s in (-1, 1): P = [(s * .070, .045, N + .012), (s * .100, -.040, N - .022), (s * .112, front(s * .112, N - .090) - .006, N - .090), (s * .070, front(s * .070, N - .150) - .008, N - .150), (s * .018, front(s * .018, N - .195) - .008, N - .195)]; t(P, [.034, .044, .050, .040, .014], [.014, .014, .013, .012, .010], .003, 12)      # broad turned collar
    t([(0, .025, N - .05), (0, .012, N + .04), (0, .004, N + .11)], [.066, .060, .056], [.062, .060, .058], .015); t([(0, -.085, N + .010), (.004, -.122, N - .045), (0, -.134, N - .110)], [.050, .040, .022], [.018, .016, .012], .012, 12, fold=lambda X, Y, Z, U: -F(.006) * rid(X * 60 + Z * 20))      # neck, soft neckcloth under the beard
    q = X * F(.80) - (F(.44) - Z) * F(.55) - F(.035) + F(.014) * np.sin(Z * 26); u = X * F(.55) + Z * F(.80)      # cloak over his left shoulder: the body's own surface moved outwards, in long folds along its edge
    fold = F(.020) * rid(q * 26 + .9 * np.sin(u * 9)) + F(.006) * rid(q * 61 + u * 8); c = np.maximum(d - F(.040) + fold, (F(.006) - q) * F(.8)); h = np.maximum(F(.008) - np.abs(f.d - c), 0); f.d = (np.minimum(f.d, c) - h * h * F(30)).astype(F)
    w = np.interp(Z[0, 0], [0, .09, .13, .22, .30, .36, .42], [.085, .090, .135, .200, .270, .325, .36]).astype(F)[None, None]; c = (np.hypot(X, Y * F(.7)) - w) * F(.7); h = np.maximum(F(.005) - np.abs(f.d - c), 0); f.d = (np.maximum(f.d, c) + h * h * F(50)).astype(F)      # lower edge rises to the cut arms
    t([(0, .01, .16), (0, .008, .075), (0, .006, .045)], [.108, .098, .118], [.100, .094, .113], .015); t([(0, .006, .046), (0, .006, .0)], [.120, .124], [.115, .118], .004); f.d = np.maximum(f.d, -Z).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
def head(S=.56, turn=-.22, at=V(0, -.030, .650)):
    f = manhead.field(.0042, beard='long', room=.12); wave = lambda X, Y, Z, U: -F(.016) * rid(U[1] * 3 + .8 * np.sin(U[0] * 30)) - F(.005) * rid(U[1] * 7 + U[0] * 25)
    f.add(ell(V(0, .115, .080), V(.142, .180, .160)), .008, disp=lambda X, Y, Z, U: np.where((Z > .150 - 6 * X * X - .9 * np.clip(Y - F(.010), 0, .14)) & ((Z > -.02) | (Y > .10)), -F(.012) * rid(np.arctan2(X, Z + F(.02)) * 9 + Y * 14 + .8 * np.sin(Y * 30)), F(.03)))
    for s in (-1, 1):
        for k, (x, y, z) in enumerate(((.118, .050, -.135), (.132, .115, -.175), (.110, .185, -.195))): f.add(tube([V(s * .040, .03 + .06 * k, .205), V(s * .118, .030 + .062 * k, .150), V(s * .152, .045 + .064 * k, .030), V(s * (x + .022), y, z * .45), V(s * x, y - .01, z)], np.array([.030, .040, .044, .044, .026]), np.array([.020, .026, .030, .032, .022]), V(s, -.2, .1), n=10, info=True), .012, disp=wave)      # long locks over the ears down to the collar
    f.add(tube([V(0, .24, .10), V(0, .262, -.04), V(0, .235, -.19)], np.array([.10, .115, .080]), np.array([.05, .052, .035]), V(0, 1, 0), n=10, info=True), .02, disp=wave)
    v, q = f.mesh(); v, t = O.main_pieces(v * S, O.tris(q), .002)[:2]; c, s = math.cos(turn), math.sin(turn); return v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]) + at, t
def marble(v, n, a): return np.clip(stone(v, n, a) * V(1.06, 1.06, 1.08) + V(6, 7, 9), 4, 255)
def pedestal(far):
    """Two square steps with flat faces, everything above them turned round (photo 230): each moulding with its own normals, smooth around; hidden undersides left out."""
    R = [(.575, .37), (.575, .60), (.560, .62), (.450, .62), (.440, .68), (.375, .76), (.345, .82), (.340, 1.50), (.365, 1.505), (.365, 1.545), (.340, 1.555), (.340, 1.72), (.375, 1.76), (.480, 1.81), (.480, 1.87), (.465, 1.885), (.340, 1.89), (.340, 1.98), (.300, 2.06), (.215, 2.10), (.205, 2.11), (.205, TOP), (0, TOP)]
    if far: R = [(.575, .37), (.575, .62), (.450, .62), (.345, .82), (.340, 1.72), (.480, 1.81), (.480, 1.89), (.340, 1.89), (.340, 1.98), (.205, 2.11), (.205, TOP), (0, TOP)]
    vs, fs, ns, o = [], [], [], 0
    for P, m, k, a0 in (([(.90, 0), (.90, .13), (.72, .13), (.72, .37), (0, .37)], 4, 2 ** .5, -.75 * math.pi), (R, 12 if far else 28, 1., 0.)):
        for (w0, z0), (w1, z1) in zip(P, P[1:]):
            for i in range(m) if m == 4 else (None,):      # a flat side of the steps, or one whole turned band
                a = a0 + math.tau / m * (np.arange(m + 1) if i is None else np.array([i, i + 1])); q = len(a); mid = a if i is None else np.full(2, a.mean()); c = np.stack([np.cos(a), np.sin(a)], 1) * k; N = np.column_stack([np.cos(mid) * (z1 - z0), np.sin(mid) * (z1 - z0), np.full(q, w0 - w1)]); N /= np.linalg.norm(N, axis=1, keepdims=True)
                vs += [np.column_stack([c * w0, np.full(q, z0)]), np.column_stack([c * w1, np.full(q, z1)])]; ns += [N, N]; j = np.arange(q - 1) + o; fs.append(np.stack([j, j + 1, j + 1 + q], 1)); o += 2 * q
                if w1: fs.append(np.stack([j, j + 1 + q, j + q], 1))
    return np.concatenate(vs), np.concatenate(fs), np.concatenate(ns)
if __name__ == '__main__':
    s = .98; finish('_apolonia', [(*body(), 5200, 420), (*head(), 4600, 260)], False, s, marble, ()); view = ((V(1, -13, -.1), V(0, 0, 1.5), 3.3), (V(-9, -7, .3), V(0, 0, 1.5), 3.3), (V(1.2, -8, .3), V(0, 0, 2.58), 1.05), (V(-7, -5, .4), V(0, 0, 2.58), 1.05))
    for far in ('', '_far'):
        p = HERE / f'cache/_apolonia{far}.npz'; d = np.load(p); v, f, n, c = (d[k] for k in ('v', 'f', 'n', 'col')); p.unlink(); back = lambda q: np.stack([q[:, 1], -q[:, 0], q[:, 2]], 1); v = back(v) + V(0, 0, TOP); n = back(n)
        pv, pf, pn = pedestal(far); low = np.clip(1 - pv[:, 2] / .5, 0, 1); a = .10 + .25 * low + .25 * (np.abs(pn[:, 2]) < .5) * np.exp(-((pv[:, 2] - 1.70) / .07) ** 2); pc = (marble(pv, pn, a) / 255) ** 2.2
        v, f, n, c = np.concatenate([v, pv]), np.concatenate([f, pf + len(v)]), np.concatenate([n, pn]), np.concatenate([c, pc]); print('bust_apolonia' + far, len(f), v.min(0).round(2), v.max(0).round(2))
        n[np.linalg.norm(n, axis=1) < .5] = (0, 0, 1)      # middle points no triangle uses
        if 'look' not in sys.argv: np.savez_compressed(HERE / f'cache/bust_apolonia{far}.npz', v=np.stack([-v[:, 1], v[:, 0], v[:, 2]], 1).astype('f4'), f=f.astype('i4'), n=np.stack([-n[:, 1], n[:, 0], n[:, 2]], 1).astype('f4'), col=c.astype('f4'))
        for j in range(4) if not far else (): O.picture(HERE / f'cache/albu_look/apolonia{j}.png', v, f, view[j][0] + V(0, 0, view[j][1][2]), view[j][1], view[j][2], 900, .75, n, 255 * c ** (1 / 2.2))
