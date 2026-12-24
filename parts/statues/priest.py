# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Priest of the museum of São Roque: bronze in a cassock, a small cross raised in his left hand, on a block of pink banded stone with a dark plaque. Invented face. The three children of the real group are left out on purpose.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/priest.py [look]    -> cache/priest{,_far}.npz (bronze), cache/priest_stone.npz (v, f, n, col linear); look: pictures only
Metres; origin = ground in the middle of the block, front towards +x, +y to the viewer's right, z up (built facing -y). 3.1 m high with the cross, block 1.15 wide. Photos: saoroque-1282, 1184."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O, bust as B
from republic import cloud
from sdf import Field, ell, tube, V
F = np.float32; S0 = 1.16; TOP = .98      # scale of the figure, top of the bronze plate
def man(vox=.0042):
    f = Field((-.42, -.62, -.01), (.52, .34, 1.98), vox); z = f.ax[2][None, None]; e = lambda c, r, k=.01, sub=False: f.add(ell(V(*c), r), k, sub)
    def t(p, w, d=None, k=.012, n=10, sub=False, up=V(0, -1, 0), fold=None): f.add(tube([V(*q) for q in p], np.array(w, float), None if d is None else np.array(d, float), up, n=n, info=fold is not None), k, sub, fold)
    rid = lambda a: F(1) - np.abs(np.sin(a)); at = lambda u, c, w: np.exp(-((u - F(c)) / F(w)) ** 2)
    for s, y in ((-1, -.03), (1, -.10)): t([(s * .10, y + .05, .035), (s * .115, y - .10, .040), (s * .125, y - .17, .032)], [.045, .050, .040], [.036, .040, .028])      # shoes
    def skirt(X, Y, Z, U): low = np.clip((F(1.02) - Z) / F(1.0), 0, 1) ** F(.7); a = U[1] + .22 * np.sin(Z * 4.5) + .10 * np.sin(Z * 11 + 1); return -(low * (.060 * rid(a * 2.5 + .5 * np.sin(a) + .4) + .034 * rid(a * 5.5 + 1.2 * np.sin(a * 2 + 1)) - .030) + .006 * at(Z, .98, .07) * rid(a * 9))
    t([(0, .02, -.08), (0, .02, .10), (0, .02, .35), (0, .015, .62), (0, .01, .86), (0, .008, 1.03)], [.245, .235, .215, .195, .180, .168], [.205, .200, .185, .165, .148, .132], .012, 12, fold=skirt)      # cassock below the belt
    chest = lambda X, Y, Z, U: -(.016 * at(Z, 1.25, .16) * rid(np.abs(X) * 17 - Z * 12 + .7 * np.sin(Z * 17 + X * 8)) * np.clip(np.abs(X) * 9 - .2, 0, 1) + .015 * at(Z, 1.10, .06) * rid(X * 26 + 1.2 * np.sin(X * 15 + 2)))
    t([(0, .008, 1.00), (0, .006, 1.10), (0, .0, 1.24), (0, .006, 1.36), (0, .015, 1.44)], [.168, .178, .198, .188, .100], [.132, .140, .148, .128, .084], .012, 12, fold=chest)
    a = np.linspace(0, 2 * math.pi, 33); t([(.176 * math.sin(q), .008 - .142 * math.cos(q), 1.030 + .006 * math.sin(q + 1)) for q in a], [.030] * 33, [.010] * 33, .004, 3, up=V(0, -1, 0)); t([(-.055, -.148, 1.03), (-.070, -.180, .90), (-.060, -.200, .70), (-.075, -.215, .52)], [.024, .030, .032, .036], [.012] * 4, .005)      # belt and its hanging end
    sleeve = lambda q, el: lambda X, Y, Z, U: -(.014 * at(U[0], el, .12) * rid(U[0] * 32 + 1.4 * np.sin(U[1] + q)) + .010 * rid(U[1] * 2 + 7 * U[0] + q))
    t([(-.165, .008, 1.375), (-.245, .030, 1.20), (-.270, .020, 1.02), (-.262, -.040, .845)], [.070, .072, .070, .074], [.074, .074, .070, .070], .022, fold=sleeve(0, .33))      # her sleeve hangs, wide at the end
    t([(.165, .0, 1.375), (.265, -.080, 1.36), (.320, -.200, 1.44), (.330, -.330, 1.585)], [.074, .074, .072, .070], [.078, .080, .080, .076], .024, fold=sleeve(1, .26)); t([(.320, -.215, 1.40), (.335, -.300, 1.48), (.338, -.345, 1.53)], [.030, .050, .030], [.05, .06, .04], .03)      # raised arm, cloth hanging from it
    t([(0, .098, 1.452), (.072, .058, 1.460), (.082, -.030, 1.455), (.022, -.098, 1.425)], [.026] * 4, [.010] * 4, .004); t([(0, .098, 1.452), (-.072, .058, 1.460), (-.082, -.030, 1.455), (-.022, -.098, 1.425)], [.026] * 4, [.010] * 4, .004)      # standing collar, open in front
    line = [(0, -.102, 1.40), (.004, -.150, 1.24), (.006, -.148, 1.10)]; t(line, [.010] * 3, [.004] * 3, .008); [e((.004, np.interp(h, (1.10, 1.24, 1.40), (-.156, -.158, -.110)), h), (.008, .005, .008), .002) for h in (1.36, 1.29, 1.22, 1.15)]
    t([(0, .012, 1.38), (0, .002, 1.52)], [.070, .066], k=.012)
    H = V(0, -.052, 1.628); S = .575; v, q = B.head(beard=False); v[:, 2] = np.where(v[:, 2] > .09, .09 + (v[:, 2] - .09) * .72, v[:, 2]); v = v * S; c, s = math.cos(.18), math.sin(.18); Q = np.stack([V(c, s, 0), V(-s, c, 0), V(0, 0, 1)], 1); f.solid(v @ Q.T + H, O.tris(q), .006, .03); R = lambda x, y, h: H + Q @ V(x, y, h)
    f.add(ell(R(0, .078, .025), (.083, .088, .072)), .010, disp=lambda X, Y, Z, U: -.004 * rid(X * 70 + 25 * Z + 2 * np.sin(Y * 40)))      # short hair round the bald crown
    fur = lambda X, Y, Z, U: -.004 * rid(X * 85 + 1.5 * np.sin(Z * 60)); f.add(ell(R(0, -.022, -.098), (.052, .036, .034)), .012, disp=fur)
    for s in (-1, 1): f.add(tube([R(s * .068, .018, -.030), R(s * .063, -.002, -.070), R(s * .035, -.026, -.100)], np.array([.012, .020, .024]), np.array([.010, .016, .020]), n=8), .010, disp=fur); f.add(tube([R(s * .004, -.050, -.050), R(s * .026, -.045, -.058), R(s * .042, -.030, -.075)], np.array([.008, .010, .006]), n=8), .005)      # short beard and moustache
    # hands and the cross
    t([(-.262, -.045, .850), (-.258, -.070, .775)], [.026, .036], [.030, .022], .010, up=V(-1, 0, 0)); [t([(-.262 + .003 * j, -.050 - .017 * j, .770), (-.248, -.064 - .017 * j, .725), (-.236, -.068 - .016 * j, .690)], [.0105, .0100, .0075], k=.004) for j in range(4)]; t([(-.245, -.092, .815), (-.222, -.112, .775), (-.220, -.116, .750)], [.013, .012, .008], k=.006)
    t([(.332, -.335, 1.600), (.332, -.375, 1.665)], [.028, .036], [.028, .026], .010); [t([(.312, -.385, 1.640 + .020 * j), (.330, -.418, 1.645 + .020 * j), (.352, -.402, 1.645 + .020 * j)], [.0105, .0105, .0085], k=.004) for j in range(4)]; t([(.352, -.360, 1.655), (.356, -.392, 1.690), (.340, -.408, 1.715)], [.013, .012, .009], k=.006)
    t([(.332, -.398, 1.610), (.332, -.402, 1.880)], [.0085] * 2, k=.002, n=2); t([(.255, -.402, 1.815), (.409, -.402, 1.815)], [.0085] * 2, k=.002, n=2)
    return f.mesh()
def box(lo, hi, nx=1, nz=1):
    """Box with its four walls and its top divided; own points per side."""
    lo, hi = V(*lo), V(*hi); vs, fs, k = [], [], 0; c = [(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])]
    def grid(p, a, b, n, m):
        nonlocal k; u, w = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, m + 1)); vs.append(p + u.reshape(-1, 1) * a + w.reshape(-1, 1) * b); i = (np.arange(m)[:, None] * (n + 1) + np.arange(n)).ravel() + k; fs.append(np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)])); k += (n + 1) * (m + 1)
    for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]): grid(V(x0, y0, lo[2]), V(x1 - x0, y1 - y0, 0), V(0, 0, hi[2] - lo[2]), nx, nz)
    grid(V(lo[0], lo[1], hi[2]), V(hi[0] - lo[0], 0, 0), V(0, hi[1] - lo[1], 0), 1, 1); v = np.concatenate(vs); t = np.concatenate(fs); n = np.zeros_like(v); g = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); [np.add.at(n, t[:, j], g) for j in range(3)]; return v, t, n / np.linalg.norm(n, axis=1, keepdims=True)
if __name__ == '__main__':
    look = 'look' in sys.argv; LK = HERE / 'cache/priest_look'; LK.mkdir(exist_ok=True); turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1); lin = lambda c: ((np.clip(c, 4, 255) / 255) ** 2.2).astype('f4')
    v, q = man(); t = O.tris(q); v, t = O.main_pieces(v, t, .002)[:2]; print('closed', O.closed(t), 'box', v.min(0).round(2), v.max(0).round(2), len(t)); n = O.normals(v, t); a = O.shade(v, t, n, .012)
    green = np.clip(.35 + .9 * cloud(v * (1, 1, .25), .10, 4) + .35 * n[:, 2] + .5 * np.exp(-((v[:, 2] - 1.3) / .2) ** 2), 0, 1)[:, None]; b = V(58, 58, 52) * (1 + .10 * cloud(v, .04, 6))[:, None]; b = b + (V(98, 142, 130) - b) * green * .75; col = b * (1 - .62 * np.clip(a, 0, 1))[:, None]; v = v * S0 + V(0, 0, TOP - .012)
    W = 1.15 / 2; plate = box((-W - .02, -W - .02, .89), (W + .02, W + .02, TOP)); sign = box((.12, -W - .012, .0), (.36, -W + .02, .895)); sv, sf, sn = box((-W, -W, 0), (W, W, .895), 10, 34)
    g = sv[:, 2] + .018 * np.sin(sv[:, 0] * 7 + sv[:, 1] * 5) + .010 * np.sin(sv[:, 0] * 19 - sv[:, 1] * 13); band = .5 + .5 * np.sin(g * 46 + 3 * np.sin(g * 17)) * np.cos(g * 9 + 1); sc = V(206, 160, 134) + (V(226, 200, 176) - V(206, 160, 134)) * band[:, None]; sc = sc + (V(160, 92, 76) - sc) * (np.clip(np.sin(g * 23 + 2) - .55, 0, 1) * 1.3)[:, None]; sc *= (1 - .25 * np.clip(1 - sv[:, 2] / .10, 0, 1))[:, None]
    if not look: np.savez_compressed(HERE / 'cache/priest_stone.npz', v=turn(sv).astype('f4'), f=sf.astype('i4'), n=turn(sn).astype('f4'), col=lin(sc))
    for k, m in (('', 20000), ('_far', 900)):
        lv, lf, i = O.reduce(v, t, m); P = [(lv, lf, n[i], col[i])] + [(x[0], x[1], x[2], np.tile(V(52, 56, 52), (len(x[0]), 1))) for x in (plate, sign)]; o = np.cumsum([0] + [len(p[0]) for p in P]); lv = np.concatenate([p[0] for p in P]); lf = np.concatenate([p[1] + x for p, x in zip(P, o)]); ln = np.concatenate([p[2] for p in P]); lc = np.concatenate([p[3] for p in P])
        if not look: np.savez_compressed(HERE / f'cache/priest{k}.npz', v=turn(lv).astype('f4'), f=lf.astype('i4'), n=turn(ln).astype('f4'), col=lin(lc))
        print('PRIEST', k, len(lf), 'stone', len(sf))
        if not k:
            av, af, an, ac = np.concatenate([lv, sv]), np.concatenate([lf, sf + len(lv)]), np.concatenate([ln, sn]), np.concatenate([lc, sc])
            for j, (eye, at, h) in enumerate(((V(.8, -7, 1.6), V(0, 0, 1.6), 3.4), (V(-5, -4.6, 1.6), V(0, 0, 1.6), 3.4), (V(3, 6.4, 1.6), V(0, 0, 1.6), 3.4), (V(-.8, -4, 1.7), V(.05, 0, 2.55), 1.15))): O.picture(LK / f'{j}.png', av, af, eye, at, h, 950, .56 if j < 3 else .85, an, ac)
