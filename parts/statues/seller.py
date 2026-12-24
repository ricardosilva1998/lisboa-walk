# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lottery seller of Largo Trindade Coelho (São Roque): bronze man of life size without a plinth, flat cap, jacket, wide trousers, tickets in one hand, the other open beside him. Invented face.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/seller.py [look]    -> cache/seller{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; origin = ground between his feet, front towards +x, +y to the viewer's right, z up (built facing -y). 1.75 m high. Photos: saoroque-1274, 1277."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O, manhead
from republic import cloud
from sdf import Field, ell, tube, V
F = np.float32
def man(vox=.0040):
    f = Field((-.46, -.42, -.03), (.46, .26, 1.80), vox); z = f.ax[2][None, None]; e = lambda c, r, k=.01, sub=False: f.add(ell(V(*c), r), k, sub)
    def t(p, w, d=None, k=.012, n=10, sub=False, up=V(0, -1, 0), fold=None): f.add(tube([V(*q) for q in p], np.array(w, float), None if d is None else np.array(d, float), up, n=n, info=fold is not None), k, sub, fold)
    rid = lambda a: F(1) - np.abs(np.sin(a)); at = lambda u, c, w: np.exp(-((u - F(c)) / F(w)) ** 2)      # rounded rolls with sharp creases; where along the tube
    trouser = lambda q: lambda X, Y, Z, U: -(.011 * at(U[0], .43, .11) * rid(U[0] * 34 + 1.3 * np.sin(U[1] + q)) + .016 * at(U[0], .80, .13) * rid(U[0] * 42 + 1.6 * np.sin(U[1] - q)) + .005 * rid(U[1] * 2 + 2 * U[0] + q))
    sleeve = lambda q, el, end: lambda X, Y, Z, U: -(.012 * at(U[0], el, .10) * rid(U[0] * 40 + 1.5 * np.sin(U[1] + q)) + .008 * at(U[0], end, .06) * rid(U[0] * 55 + np.sin(U[1] - q)) + .006 * at(U[0], .10, .12) * rid(U[1] * 2 + 9 * U[0]))
    coat = lambda X, Y, Z, U: -(.009 * at(Z, 1.22, .14) * rid(np.abs(X) * 24 + Z * 13 + .6 * np.sin(Z * 21 + X * 9)) * np.clip(np.abs(X) * 9 - .3, 0, 1) + .008 * at(Z, .98, .11) * rid(Z * 34 + 2.2 * np.sin(X * 7 + 1)) * np.clip(np.abs(X) * 9 - .2, 0, 1) + .004 * rid(X * 17 + 3 * Z)) * np.clip((Z - .82) * 9, 0, 1)
    legs = (((-.095, .01, .92), (-.105, .0, .66), (-.110, -.010, .46), (-.112, .010, .26), (-.112, .015, .06)), ((.095, .01, .92), (.110, -.015, .66), (.122, -.045, .46), (.135, -.010, .26), (.150, .0, .06)))
    for p in legs: t(p, [.098, .098, .090, .086, .092], [.110, .105, .094, .092, .102], .010, fold=trouser(p[0][0] * 20))      # wide trousers breaking over the shoes
    f.d = np.maximum(f.d, F(.045) - z)
    for p, a in zip(legs, (-.12, .45)):      # laced shoes: upper, welted sole, heel
        x, y = p[4][:2]; keep = f.d.copy(); f.d[:] = 1; t([(x - a * .03, y + .065, .045), (x + a * .03, y - .02, .058), (x + a * .07, y - .10, .046), (x + a * .10, y - .160, .036)], [.036, .038, .047, .036], [.046, .050, .038, .026], .010); Y = f.ax[1][None, :, None]
        g = np.maximum(f.d, F(.016) - z); sole = np.maximum(np.maximum(f.d - F(.007), z - F(.024)), -z); g = np.minimum(g, np.where((z < .013) & (np.abs(Y - F(y + .018)) < .022), F(.01), sole)); f.d = np.minimum(keep, g).astype(F)
        for q in range(3): t([(x + a * .07 - .022, y - .062 - .020 * q, .086 - .009 * q), (x + a * .07 + .022, y - .062 - .020 * q, .086 - .009 * q)], [.0035, .0035], k=.003)
    leg = f.d.copy(); f.d[:] = 1
    t([(0, .010, .68), (0, .010, .78), (0, .008, .90), (0, .004, 1.04), (0, .0, 1.20), (0, .006, 1.34), (0, .015, 1.425)], [.205, .202, .192, .184, .205, .200, .105], [.152, .150, .146, .138, .146, .128, .085], .03, 14, fold=coat)
    f.d = np.maximum(f.d, F(.765) - z); f.d = np.where(z < .81, np.maximum(f.d, -np.maximum(f.d + F(.030), z - F(.80))), f.d).astype(F)      # hollow under the hem
    t([(-.180, .008, 1.375), (-.262, .025, 1.23), (-.300, .030, 1.075), (-.235, -.080, 1.075), (-.150, -.175, 1.095)], [.072, .070, .066, .058, .054], [.076, .072, .066, .058, .054], .022, fold=sleeve(0, .31, .50)); t([(.180, .008, 1.375), (.258, .020, 1.23), (.312, .020, 1.075), (.318, -.040, .96), (.312, -.075, .870)], [.072, .070, .064, .056, .052], [.076, .072, .064, .056, .052], .022, fold=sleeve(2, .32, .50))
    X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; coat0 = f.d.copy()
    def patch(poly, h, k=.0):      # a flat piece of cloth sewn on: the coat's own surface, h higher inside the outline (x, z)
        a = np.array(poly, float); b = np.roll(a, -1, 0); x, zz = X[:, 0, :], Z[0, 0, :][None]; d = np.full((X.shape[0], Z.shape[2]), 9., F); ins = np.zeros(d.shape, bool)
        for (ax, az), (bx, bz) in zip(a, b):
            ex, ez = bx - ax, bz - az; u = np.clip(((x - ax) * ex + (zz - az) * ez) / (ex * ex + ez * ez), 0, 1); d = np.minimum(d, np.hypot(x - ax - u * ex, zz - az - u * ez))
            if az != bz: ins ^= ((az > zz) != (bz > zz)) & (x < ex * (zz - az) / ez + ax)
        d = np.where(ins, -d, d)[:, None]; f.d = np.minimum(f.d, np.maximum(np.maximum(d, coat0 - F(h)), Y + F(.02))).astype(F)
    for s in (-1, 1):
        patch([(s * .050, 1.175), (s * .130, 1.175), (s * .130, 1.262), (s * .050, 1.262)], .007); patch([(s * .046, 1.240), (s * .134, 1.240), (s * .134, 1.272), (s * .046, 1.272)], .013)      # breast pocket and its flap
        patch([(s * .045, .845), (s * .150, .845), (s * .150, .955), (s * .045, .955)], .007); patch([(s * .041, .925), (s * .154, .925), (s * .154, .965), (s * .041, .965)], .013)
        patch([(s * .012, 1.395), (s * .050, 1.440), (s * .118, 1.375), (s * .082, 1.330)], .016); patch([(s * .012, 1.385), (s * .082, 1.318), (s * .070, 1.290), (s * .012, 1.215)], .010)      # collar with its notch, lapel
        t([(0, .098, 1.462), (s * .070, .066, 1.462), (s * .088, -.010, 1.448), (s * .064, -.080, 1.415)], [.024, .027, .028, .020], [.010] * 4, .005)      # collar round the neck
    t([(.008, -.146, 1.22), (.010, -.157, 1.18), (.010, -.152, 1.04), (.012, -.165, .90), (.014, -.170, .77)], [.013] * 5, [.008] * 5, .004); t([(.026, -.150, 1.22), (.028, -.160, 1.18), (.028, -.154, 1.04), (.030, -.168, .90), (.032, -.173, .77)], [.0025] * 5, k=.004, sub=True)
    for h, y in ((1.13, -.160), (.99, -.162), (.85, -.174)): e((.010, y - .004, h), (.0085, .005, .0085), .002)
    f.d = np.minimum(f.d, leg)
    # hand with the tickets
    t([(-.158, -.168, 1.095), (-.105, -.225, 1.105)], [.030, .038], [.026, .024], .010, up=V(0, 0, 1))
    for j in range(4): t([(-.118 + .016 * j, -.240 + .012 * j, 1.092), (-.078 + .012 * j, -.272 + .016 * j, 1.085), (-.050 + .010 * j, -.262 + .020 * j, 1.100)], [.0105, .0100, .0080], k=.004)
    t([(-.128, -.205, 1.120), (-.088, -.232, 1.133), (-.058, -.245, 1.128)], [.012, .011, .008], k=.005)
    for j in range(3): t([(-.120, -.250 + .008 * j, 1.108 + .005 * j), (.010, -.268 + .010 * j, 1.112 + .007 * j)], [.036, .036], [.0028, .0028], .001, 2, up=V(0, .15, 1))
    # open hand, palm forward
    t([(.312, -.080, .875), (.314, -.100, .800)], [.030, .042], [.024, .018], .010)
    for j, l in enumerate((.070, .082, .078, .060)): x = .284 + .021 * j; g = (j - 1.5) * .014; t([(x, -.102, .795), (x + g * .6, -.116, .795 - l * .55), (x + g * 1.2, -.112, .795 - l)], [.0105, .0098, .0070], k=.004)
    t([(.278, -.095, .845), (.250, -.118, .805), (.240, -.128, .775)], [.013, .012, .008], k=.006)
    return f.mesh()
def head(S=.53):
    f = manhead.field(beard='moustache', room=.08); tip = lambda a: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); rid = lambda a: F(1) - np.abs(np.sin(a))
    f.add(ell(V(0, .110, .108), (.143, .188, .050), tip(.16)), .012); f.add(ell(V(0, .095, .172), (.200, .232, .066), tip(.16)), .024, disp=lambda X, Y, Z, U: -.009 * rid(X * 17 + Y * 11) * (Z > .13)); f.add(ell(V(0, -.088, .098), (.116, .094, .012), tip(.38)), .010)      # flat cap: band, loose crown, peak
    v, q = f.mesh(); t = O.tris(q); v, t = O.main_pieces(v * S, t, .002)[:2]; c, s = math.cos(-.22), math.sin(-.22); return v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]) + V(0, -.045, 1.607), t
if __name__ == '__main__':
    look = 'look' in sys.argv; LK = HERE / 'cache/seller_look'; LK.mkdir(exist_ok=True); v, q = man(); t = O.tris(q); v, t = O.main_pieces(v, t, .002)[:2]; print('closed', O.closed(t), 'box', v.min(0).round(2), v.max(0).round(2), len(t)); n = O.normals(v, t); a = O.shade(v, t, n, .012)
    def paint(v, n, a):
        b = V(88, 90, 78) * (1 + .12 * cloud(v, .05, 6))[:, None]; run = np.clip(cloud(v * (1, 1, .2), .06, 4) * .8 + .3 * n[:, 2], 0, 1)[:, None] * .45; b = b + (V(132, 144, 124) - b) * run; rub = np.maximum(np.exp(-(((v - V(-.07, -.25, 1.10)) / .09) ** 2).sum(1)), np.exp(-(((v - V(.31, -.11, .78)) / .08) ** 2).sum(1)))[:, None]; b = b + (V(168, 128, 70) - b) * rub * .8; return np.clip(b * (1 - .62 * np.clip(a, 0, 1))[:, None], 4, 255)      # hands rubbed golden
    hv, ht = head(); print('head closed', O.closed(ht), hv.min(0).round(2), hv.max(0).round(2)); hn = O.normals(hv, ht); body = (v, t, n, paint(v, n, a)); top = (hv, ht, hn, paint(hv, hn, O.shade(hv, ht, hn, .006))); turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1)
    for k, m, mh in (('', 12500, 7500), ('_far', 700, 220)):
        lv, lf, ln, lc = manhead.join(body, top, m, mh)
        if not look: np.savez_compressed(HERE / f'cache/seller{k}.npz', v=turn(lv).astype('f4'), f=lf.astype('i4'), n=turn(ln).astype('f4'), col=((lc / 255) ** 2.2).astype('f4'))
        print('SELLER', k, len(lf))
        if not k:
            for j, e in enumerate((V(.75, -1.5, 1.6), V(-1.6, -.25, 1.6))): O.picture(LK / f'{5 + j}.png', lv, lf, e, V(0, -.03, 1.60), .36, 800, .8, ln, np.full((len(lv), 3), 190.))      # the head in pale clay
            for j, (eye, at, h) in enumerate(((V(.8, -5, 1.6), V(0, 0, .9), 1.95), (V(-3.6, -3.4, 1.6), V(0, 0, .9), 1.95), (V(2, 4.6, 1.6), V(0, 0, .9), 1.95), (V(-.6, -3, 1.6), V(0, 0, 1.45), .75))): O.picture(LK / f'{j}.png', lv, lf, eye, at, h, 950, .56 if j < 3 else .85, ln, lc)
