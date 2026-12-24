# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bronze bust of the newspaper's founder, garden of São Pedro de Alcântara (São Roque): bald crown, side curls, moustache and goatee, coat, waistcoat, bow tie. The face is invented, no portrait. Closed all round.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY parts/statues/bust.py   -> cache/bust_coelho.npz (v, f, n, col): metres, origin = middle of the foot on the pedestal, front towards +x, +y to the viewer's right, z up, 1.10 m high. Colour (linear, 0 to 1) and normal per point, no sheet, one draw. Pictures: cache/bust_look/
Photos (looked at only): saoroque-747, 640."""
import math, pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cap      # memory guard
import numpy as np
import arch_out as O, women
from sdf import Field, ell, tube, smooth, V, frame
HERE = pathlib.Path(__file__).resolve().parent; F = np.float32; NEAR, FAR = 24000, 1500
# work frame: he looks towards -Y, +X = viewer's right, z 0 = top of the pedestal
Z = [0, .05, .10, .16, .25, .36, .48, .58, .66, .72, .77, .82]; W = [.215, .205, .205, .235, .305, .375, .425, .435, .385, .265, .150, .110]; D = [.150, .145, .150, .175, .215, .245, .250, .232, .200, .155, .118, .100]; C = [.01, .01, .01, .0, -.01, -.02, -.02, .0, .015, .02, .02, .015]      # half width, half depth, middle y of the trunk
def inside(P, X, Zz):
    """Distance to a closed outline (x, z), minus = inside."""
    P = np.asarray(P, float); d = np.full(np.broadcast_shapes(X.shape, Zz.shape), 9., F); s = np.zeros(d.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; x, z = X - F(a[0]), Zz - F(a[1]); t = np.clip((x * e[0] + z * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - t * e[0], z - t * e[1]))
        if a[1] != b[1]: s ^= ((a[1] > Zz) != (b[1] > Zz)) & (X < (b[0] - a[0]) * (Zz - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(s, -d, d).astype(F)
def relief(X, Zz, Yf):
    """How far the clothes stand out before the trunk, by place seen from the front."""
    on = lambda P, e=.006: 1 - smooth(-e, e, inside(P, X, Zz)); h = np.zeros(np.broadcast_shapes(X.shape, Zz.shape), F)
    vest = [(-.115, .69), (-.012, .47), (.012, .47), (.115, .69), (.20, .60), (.17, .10), (-.17, .10), (-.20, .60)]; h += .012 * on(vest)      # waistcoat, open in a narrow V
    for x0, x1, z0, z1 in ((-.115, -.012, .69, .47), (.115, .012, .69, .47)): h += .007 * on([(x0, z0), (x1, z1), (x1 + .035 * np.sign(x0) * 1., z1 - .02), (x0 + .05 * np.sign(x0), z0 - .06)], .004)      # its small collar
    seam = np.abs(X - F(.012)); h -= .006 * np.exp(-(seam / .006) ** 2) * ((Zz < .47) & (Zz > .08))
    for i, z in enumerate((.42, .35, .28, .21, .145)): h += .010 * np.clip(1 - (np.hypot(X + .012, Zz - z) / .0135) ** 4, 0, 1); h += .0035 * np.sin((Zz - z) * 45 + X * 9) * np.exp(-((Zz - z) / .03) ** 2) * np.exp(-(X / .12) ** 2)
    for s in (-1, 1):
        x = X * F(s); q = 1 if s > 0 else -.6; c = lambda P: inside(P, x, Zz)
        coat = 1 - smooth(-.006, .006, c([(.085, .80), (.115, .62), (.150, .45), (.150 + .02 * q, .30), (.175 + .03 * q, .06), (.6, .02), (.6, .9)])); h += .024 * coat
        up = c([(.080, .80), (.205, .705), (.245, .625), (.165, .610), (.118, .63)]); low = c([(.122, .632), (.170, .603), (.262, .592), (.285, .545), (.235, .40), (.165 + .01 * q, .235), (.158 + .01 * q, .30), (.143, .45)])      # collar and lapel with the notch between
        h += .017 * (1 - smooth(-.005, .005, up)) + .017 * (1 - smooth(-.005, .005, low)) - .004 * np.exp(-((low + .012) / .004) ** 2) - .003 * np.exp(-((up + .011) / .004) ** 2)
        for a, b, w, d in (((.30, .64), (.36, .36), .020, .010), ((.36, .67), (.42, .42), .018, .009), ((.27, .36), (.25, .14), .022, .011), ((.33, .30), (.28, .12), .018, -.008), ((.24, .52), (.38, .47), .020, .006), ((.21, .26), (.225, .10), .013, .008)):
            a, b = np.array(a), np.array(b); e = b - a; t = np.clip(((x - a[0]) * e[0] + (Zz - a[1]) * e[1]) / (e @ e), 0, 1); r = np.hypot(x - a[0] - t * e[0] + .012 * np.sin(5 * t + s), Zz - a[1] - t * e[1]); h += d * (1 + .3 * s * np.sin(a[0] * 40)) * np.exp(-(r / w) ** 2) * coat      # pulls in the cloth
    return h
def trunk(h=.0055):
    f = Field((-.52, -.36, -.01), (.52, .36, .88), h); X, Y, Zz = (a.reshape([-1 if i == j else 1 for j in range(3)]) for i, a in enumerate(f.ax)); t = np.linspace(0, .82, 200); k = np.hanning(17)[1:-1]; k /= k.sum(); so = lambda u: np.convolve(np.pad(np.interp(t, Z, u), 7, mode='edge'), k, 'valid')
    g = lambda u: np.interp(Zz, t, so(u)).astype(F); w, d, c = g(W), g(D), g(C); y = Y - c; m = 2.25; q = ((np.abs(X) / w) ** m + (np.abs(y) / d) ** m) ** F(1 / m); base = (q - 1) * np.hypot(X, y) / np.maximum(q, 1e-3)
    fr = smooth(.25, .75, -y / d) * smooth(.03, .10, Zz); R = relief(X[:, :, :], Zz, None); back = smooth(.0, .5, y / d) * (.007 * np.sin(X * 21 + 2 * Zz) * np.sin(Zz * 9 + 1) - .006 * np.exp(-(X / .006) ** 2) * (Zz > .1))      # coat's back seam and soft folds
    f.d = np.maximum(base - (R * fr).astype(F) - back.astype(F) - F(.020) * (1 - fr) * smooth(.10, .16, Zz), np.maximum(-Zz, Zz - F(.80))).astype(F)
    for s in (-1, 1): f.add(ell((s * .405, .005, .545), (.092, .145, .150), frame(V(0, -1, 0), V(s * .32, 0, .95)).T if False else None), .05); [f.add(tube([(s * (.33 + a), -.150 + b, .66), (s * (.445 + a), -.125 + b, .565), (s * (.43 + a), -.09 + b, .45)], [.006, .014, .006]), .025) for a, b in ((0, 0), (.02, .05), (.03, .13))]; f.add(ell((s * .515, .0, .500), (.045, .18, .17)), .012, True)      # the cut arms, a flat cut
    f.add(tube([(-.10, -.115, .755), (0, -.150, .735), (.10, -.115, .755)], [.05, .055, .05], [.03, .03, .03]), .02)      # shirt front
    for s in (-1, 1): f.add(tube([(s * .125, .02, .800), (s * .105, -.085, .800), (s * .040, -.150, .792)], [.034, .036, .030], [.010, .011, .009], V(s * .6, -.8, .1), n=9), .006); f.add(tube([(s * .040, -.152, .806), (s * .075, -.152, .775), (s * .10, -.135, .752)], [.012, .026, .006], [.006, .008, .005], V(s * .3, -.95, .1), n=9), .005)      # standing collar with turned points
    f.add(tube([(-.125, .02, .800), (0, .105, .805), (.125, .02, .800)], [.036, .038, .036], [.011, .012, .011], V(0, 1, 0), n=9), .008)
    f.add(ell((0, -.125, .745), (.12, .055, .045)), .02)      # filled behind the bow
    for s in (-1, 1): f.add(tube([(0, -.186, .742), (s * .040, -.194, .750), (s * .088, -.178, .738), (s * .104, -.165, .732)], [.016, .030, .036, .030], [.016, .018, .014, .010], V(s * .15, -1, 0), n=9), .006); f.add(tube([(s * .008, -.182, .735), (s * .028, -.184, .695), (s * .042, -.178, .660)], [.012, .021, .022], [.010, .009, .007], V(0, -1, .1), n=9), .006); f.add(tube([(s * .018, -.212, .748), (s * .050, -.214, .755), (s * .075, -.206, .752)], [.004, .006, .003]), .008, True)      # bow with a crease, two short ends
    f.add(ell((0, -.200, .742), (.020, .017, .024)), .006); return f.mesh()
EYE, HS = V(0, -.160, .935), .85; RH = frame(V(-.20, -.98, .02), V(0, 0, 1))
def head(h=.0030, beard=True):
    f = Field((-.26, -.17, -.40), (.26, .34, .30), h); women.greek_face(f); t = lambda P, w, k=.012, sub=False, th=None, n=None: f.add(tube(P, np.asarray(w, float), th, n, n=8), k, sub=sub); e = lambda c, r, k=.02, sub=False: f.add(ell(c, r), k, sub=sub)
    e((0, .105, .060), (.136, .168, .175), .03); e((0, .060, .120), (.112, .125, .110), .04); e((0, -.046, -.127), (.052, .021, .036), .025); e((0, -.040, -.205), (.046, .040, .036), .03)      # high bald skull, plain mouth filled in, short broad chin
    t([(0, -.045, .030), (0, -.070, -.010), (0, -.088, -.050)], [.016, .0190, .0200], .012); e((0, -.094, -.060), (.022, .021, .018), .012)
    t([(0, .10, -.18), (0, .09, -.30), (0, .09, -.42)], [.125, .118, .125], .04)      # thick neck
    for s in (-1, 1):
        S = lambda *P: [(s * x, y, z) for x, y, z in P]; e((s * .024, -.068, -.068), (.013, .017, .012), .008); e((s * .080, .015, -.150), (.040, .066, .050), .05); e((s * .070, -.016, -.075), (.038, .030, .034), .03)
        t(S((.026, -.064, -.066), (.052, -.050, -.092), (.068, -.036, -.120)), [.005, .0065, .003], .016, True); t(S((.014, -.052, .030), (.046, -.056, .040), (.084, -.036, .034), (.104, -.006, .012)), [.010, .0140, .013, .007], .012)
        t(S((.024, -.040, .0120), (.055, -.0480, .0180), (.090, -.024, .006)), [.005, .0080, .0050], .005); t(S((.028, -.040, -.0170), (.056, -.0450, -.0200), (.088, -.024, -.012)), [.004, .0056, .004], .005); t(S((.028, -.044, -.034), (.056, -.045, -.043), (.086, -.028, -.034)), .0040, .009, True); e((s * .055, -.0445, .0025), (.0070, .0060, .0070), .003, True)
        e((s * .132, .085, -.045), (.017, .034, .050), .008); e((s * .148, .078, -.040), (.010, .018, .028), .006, True)      # ear
    for z, x in ((.082, .054), (.104, .060)): t([(-x, -.024, z - .006), (-.02, -.045, z + .003), (.02, -.045, z + .004), (x, -.024, z - .003)], .0036, .009, True)
    lock = lambda P, w, g=0., k=.010, fl=.6: f.add(tube(P, np.array(w), np.array(w) * fl, np.asarray(P) - V(0, .11, .02), n=12, info=True), k, disp=lambda X, Y, Zz, U: .0042 * np.sin(U[1] * 3 + U[0] * 26 + g))
    for s in (-1, 1) if beard else ():      # moustache with raised ends, under-lip tuft and goatee
        lock([(s * .003, -.086, -.090), (s * .032, -.086, -.103), (s * .066, -.068, -.114), (s * .100, -.044, -.100), (s * .112, -.034, -.082)], [.017, .024, .021, .012, .005], s, .006, .95); lock([(s * .010, -.084, -.102), (s * .038, -.078, -.122), (s * .066, -.060, -.134)], [.014, .016, .006], 2 + s, .005, .9)
    if beard: t([(-.030, -.056, -.132), (0, -.066, -.136), (.030, -.056, -.132)], [.006, .009, .006], .006); t([(-.030, -.058, -.121), (0, -.070, -.124), (.030, -.058, -.121)], .0035, .004, True)
    for i, (x, dx) in enumerate(((-.030, -.006), (-.012, .004), (.010, -.003), (.030, .005)) if beard else ()): lock([(x * .6, -.070, -.150), (x, -.092, -.184), (x + dx, -.094, -.224), (x * .6 + dx, -.080, -.268)], [.012, .021, .019, .006], i, .005, .9)
    rng = np.random.default_rng(5)
    for s in (-1, 1) if beard else ():      # thick curls at the sides and round the back, crown bare
        for i, a in enumerate(np.linspace(1.02, 3.05, 10)):
            for j, z in enumerate((.085, .035, -.02, -.07)):
                if a < 1.30 and j > 1: continue      # the ear stays free
                a_ = a + .08 * (j % 2); r = 1 + .03 * rng.normal(); lift = (1.12, 1.17, 1.12, 1.02)[j]; x, y = s * .134 * math.sin(a_) * r * lift, .105 - .165 * math.cos(a_) * r * (1.0 + .4 * (lift - 1)); z += .012 * rng.normal(); n = V(x, y - .105, .02); n /= np.linalg.norm(n); u = np.cross(n, V(0, 0, 1)); u /= np.linalg.norm(u); R = .021 + .006 * rng.random(); g = 1 if rng.random() > .4 else -1; p0 = rng.random() * 6.28
                P = [V(x, y, z) + n * (.004 + .014 * q) + R * (1 - .55 * q) * (math.cos(p0 + g * 4.6 * q) * u + math.sin(p0 + g * 4.6 * q) * V(0, 0, 1)) for q in np.linspace(0, 1, 6)]; f.add(tube(P, [.012, .017, .017, .015, .013, .007], n=10), .006)
                f.add(ell((x * .95, y * .95 + .005, z), (.030, .030, .034)), .012)
    f.d = np.maximum(f.d, F(-.20) - f.ax[2] - 9 * 0); v, q = f.mesh(); v = v[:]; return v, q
def neck_cut(v, q): return v @ RH.T * HS + EYE, q
def build():
    parts = [trunk()]; f = Field((-.26, -.17, -.40), (.26, .34, .30), .0030); v, q = head(); parts.append(neck_cut(v, q)); parts.append((lambda g: (g.add(tube([(0, .0, .70), (0, -.02, .80), (0, -.03, .87)], [.112, .098, .092], n=8), .01), g.mesh())[1])(Field((-.2, -.2, .62), (.2, .2, .95), .005)))
    w = Field((-.53, -.40, -.012), (.53, .37, 1.14), .0044)      # one clean closed skin
    for v, q in parts: w.solid(v, O.tris(q), .003)
    w.d = np.maximum(w.d, -w.ax[2]).astype(F); v, q = w.mesh(); t = O.tris(q); v, t = O.main_pieces(v, t, .01)[:2]; assert O.closed(t); return v, t
if __name__ == '__main__':
    v, t = build(); s = 1.10 / v[:, 2].max(); print('height before scaling', v[:, 2].max().round(3), 'box', v.min(0).round(2), v.max(0).round(2)); v = v * s; n = O.normals(v, t); a = O.shade(v, t, n, .02); print('shade', np.percentile(a, (5, 50, 95)).round(2)); from arch_out import cloud
    run = np.clip(cloud(v * (1, 1, .10), .05, 4) * .9 + .35 * cloud(v, .16, 5), -1, 1.5); up = np.clip(n[:, 2], 0, 1); pat = np.clip(.10 + .55 * np.clip(run, 0, 1) + .35 * up - .5 * a, 0, 1)[:, None]; base = V(44, 53, 48) * (1 + .12 * cloud(v, .05, 6))[:, None]; col = base + (V(104, 134, 117) - base) * pat * .75; col *= (1 - .65 * np.clip(a, 0, 1))[:, None]; col = np.clip(col, 4, 255)
    turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1); lin = lambda c: (c / 255) ** 2.2; L = HERE / 'cache/bust_look'; L.mkdir(exist_ok=True); out = {}
    for k, m in (('', NEAR), ('_far', FAR)):
        lv, lf, near = O.reduce(v, t, m); from_ = lambda a: a[near]; out[k] = (lv, lf, n[near], col[near]); np.savez_compressed(HERE / f'cache/bust_coelho{k}.npz', v=turn(lv).astype('f4'), f=lf.astype('i4'), n=turn(n[near]).astype('f4'), col=lin(col[near]).astype('f4')); print('BUST', k, len(lf), 'triangles', O.closed(lf), lv.min(0).round(3), lv.max(0).round(3))
    lv, lf, ln, lc = out['']
    for i, (e, at, m) in enumerate(((V(0, -7, -1.6), V(0, 0, .55), 1.35), (V(-4.5, -5.4, -1.6), V(0, 0, .55), 1.35), (V(7, 0, -.8), V(0, 0, .55), 1.35), (V(2.5, 6.5, -1.), V(0, 0, .55), 1.35), (V(-1.2, -5, .5), V(0, 0, .92), .6))): O.picture(L / f'{i}.png', lv, lf, e, at, m, 800, .9, ln, lc)
