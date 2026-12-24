# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Monument to Afonso de Albuquerque (Belém palace): the bronze man on the column and the seated winged stone figures round its foot. Invented faces.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/albuquerque.py man | winged [look]    look: pictures only
 -> cache/albuquerque{,_far}.npz: 4.0 m high with his heap of weapons; origin = middle under the heap, on the column's top
 -> cache/belem_{banner,shield}{,_far}.npz: robed woman with a banner, robed young man with a shield, seated, winged; place each twice, alternating; origin = floor under the middle of the seat's back, feet 1.95 m in front of it
Each v, f, n, col (linear). Metres, front towards +x, +y to the viewer's right, z up (built facing -y, turned at the end). The seated ones are Temperance and Fortitude of the Dom Pedro IV monument (cache/clay_mon_*.npz), wings from angel_house.py. The young men of the original wear little; ours are robed. Photos: belem-52, 84, 110, 117, 120."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O, manhead
from republic import cloud
from sdf import Field, ell, tube, V, smooth
F = np.float32; UP = .15; SC = 2.13      # height of his soles above the column in life size; life size to the bronze
rid = lambda a: F(1) - np.abs(np.sin(a))
def tool(f):
    def t(p, w, d=None, k=.012, n=10, sub=False, up=V(0, -1, 0), fold=None): f.add(tube([V(*q) for q in p], np.array(w, float), None if d is None else np.array(d, float), up, n=n, info=fold is not None), k, sub, fold)
    return t, lambda c, r, k=.01, sub=False, disp=None: f.add(ell(V(*c), V(*r)), k, sub, disp)
def man(vox=.0052):
    f = Field((-.64, -.46, -.02), (.64, .48, 1.72), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; U_ = UP; parts = []
    def cut(): parts.append(f.d.copy()); f.d[:] = 1
    # gown: a long heavy coat, open in front, hollow
    t([(0, .055, U_ + .10), (0, .050, U_ + .45), (0, .035, U_ + .85), (0, .025, U_ + 1.15), (0, .020, U_ + 1.36), (0, .025, U_ + 1.45)], [.320, .305, .275, .255, .215, .110], [.225, .215, .190, .170, .135, .080], .02, 14, fold=lambda X, Y, Z, U: -(F(.022) * rid(U[1] * 5 + 1.2 * np.sin(Z * 4)) + F(.008) * rid(U[1] * 11 + Z * 5)) * np.clip((F(U_ + 1.30) - Z) * 2.2, 0, 1))
    f.d = np.maximum(f.d, F(U_ + .13) + F(.02) * np.sin(X * 14) - Z); f.d = np.maximum(f.d, -(f.d + F(.030))); w = np.interp(Z[0, 0], [U_, U_ + .9, U_ + 1.38], [.215, .135, .045]).astype(F)[None, None]; f.d = np.maximum(f.d, np.minimum(w - np.abs(X), F(-.01) - Y) * F(.9)).astype(F)
    for s in (-1, 1): t([(s * .235, -.120, U_ + .14), (s * .200, -.150, U_ + .50), (s * .150, -.160, U_ + .90), (s * .100, -.150, U_ + 1.18), (s * .062, -.105, U_ + 1.40), (s * .075, .02, U_ + 1.475), (0, .09, U_ + 1.485)], [.034, .036, .040, .046, .046, .040, .040], [.018] * 7, .012)      # broad turned-back edge
    cut()
    # tunic: breast and pleated skirt to the knee
    t([(0, .012, U_ + .50), (0, .006, U_ + .75), (0, .0, U_ + .98), (0, -.005, U_ + 1.05), (0, -.008, U_ + 1.22), (0, .0, U_ + 1.36), (0, .01, U_ + 1.44)], [.205, .195, .168, .158, .178, .165, .080], [.165, .155, .132, .122, .135, .115, .070], .02, 14, fold=lambda X, Y, Z, U: -F(.018) * rid(U[1] * 8 + .5 * np.sin(Z * 9)) * smooth(U_ + 1.02, U_ + .92, Z) - F(.006) * rid(X * 46) * smooth(U_ + 1.06, U_ + 1.12, Z)); f.d = np.maximum(f.d, F(U_ + .52) - Z)
    t([(-.165, -.02, U_ + 1.02), (-.10, -.105, U_ + 1.02), (0, -.132, U_ + 1.02), (.10, -.105, U_ + 1.02), (.165, -.02, U_ + 1.02)], [.017] * 5, [.010] * 5, .004); t([(-.165, -.085, U_ + .82), (-.03, -.150, U_ + .92), (.09, -.138, U_ + 1.00), (.165, -.06, U_ + 1.05)], [.015] * 4, [.010] * 4, .004)      # belt, sword belt
    for i in range(9): a = (i - 4) / 4; e((a * .085, -.150 + .02 * a * a, U_ + 1.22 + .10 * a * a), (.010, .008, .010), .003)
    e((0, -.160, U_ + 1.195), (.020, .010, .026), .003); cut()      # chain and medal
    # legs in hose, soft shoes
    for (hx, hy), (kx, ky), (ax, ay), q in (((-.095, .01), (-.125, -.030), (-.160, .000), -.10), ((.095, .01), (.105, -.045), (.125, -.020), .07)):
        t([(hx, hy, U_ + .72), (kx, ky, U_ + .47), (kx * .6 + ax * .4, ky * .5 + ay * .5 + .018, U_ + .32), (ax, ay + .008, U_ + .11), (ax, ay + .008, U_ + .05)], [.082, .058, .057, .037, .040], [.086, .062, .062, .042, .046], .012)
        t([(ax, ay + .040, U_ + .035), (ax + q * .3, ay - .05, U_ + .045), (ax + q * .8, ay - .125, U_ + .032), (ax + q, ay - .165, U_ + .026)], [.036, .042, .050, .034], [.036, .040, .030, .022], .014); t([(kx - .06, ky - .02, U_ + .415), (kx, ky - .068, U_ + .415), (kx + .06, ky - .02, U_ + .415)], [.011] * 3, k=.004)
    cut()
    # arms: slashed puffs above, close sleeves below
    puff = lambda q: lambda X, Y, Z, U: -F(.022) * rid(U[1] * 4 + q) - F(.020) * np.exp(-((U[0] - F(.62)) / F(.07)) ** 2)
    for P, q in ((((-.215, .015, U_ + 1.36), (-.290, .010, U_ + 1.20), (-.325, -.015, U_ + 1.06), (-.345, -.055, U_ + .90), (-.352, -.080, U_ + .81)), 0), (((.215, .015, U_ + 1.36), (.292, .005, U_ + 1.20), (.330, -.030, U_ + 1.06), (.375, -.110, U_ + .97), (.405, -.150, U_ + .945)), 1)):
        t(P[:3], [.074, .096, .066], [.082, .100, .070], .010, fold=puff(q)); t(P[2:], [.054, .046, .036], [.054, .046, .036], .010, fold=lambda X, Y, Z, U: -F(.006) * rid(U[0] * 22 + np.sin(U[1])))
        t([tuple(np.array(P[2]) + (0, 0, .012)), tuple(np.array(P[2]) - (0, 0, .012))], [.064, .062], k=.006); t([P[4], tuple(np.array(P[4]) * 1.02 - np.array(P[3]) * .02)], [.044, .044], k=.004)
    e((-.356, -.090, U_ + .760), (.028, .036, .044), .010)      # hanging hand, first finger down
    for j, l in enumerate((.095, .060, .055, .050)): t([(-.352, -.112 + .020 * j, U_ + .740), (-.352, -.118 + .020 * j, U_ + .740 - l * .6), (-.346 + .006 * (j > 0), -.112 + .020 * j, U_ + .740 - l)], [.0115, .0105, .008], k=.004)
    t([(-.340, -.118, U_ + .775), (-.325, -.140, U_ + .735)], [.013, .010], k=.005)
    g, b = V(.415, -.165, U_ + .955), V(.235, -.235, U_ + .02); d = b - g; at = lambda u: tuple(g + d * u)      # sword under the other hand
    t([at(-.02), at(.12)], [.014, .014], k=.004); e(at(-.045), (.024, .024, .024), .004); t([at(.15), at(1)], [.022, .010], [.008, .005], .003)
    t([(g[0] + d[0] * .15 - .085, g[1] + d[1] * .15 - .02, g[2] + d[2] * .15 + .040), at(.14), (g[0] + d[0] * .15 + .085, g[1] + d[1] * .15 + .02, g[2] + d[2] * .15 - .040)], [.010, .013, .010], k=.004)
    e((.412, -.160, U_ + .940), (.036, .036, .030), .008)
    for j in range(4): t([(.436 - .010 * j, -.138 - .004 * j, U_ + .945 - .019 * j), (.420 - .010 * j, -.196, U_ + .935 - .019 * j), (.385 - .008 * j, -.186, U_ + .930 - .019 * j)], [.012, .0115, .009], k=.004)
    cut()
    # heap of weapons: shields, a gun, lances, points to all sides
    e((0, .02, .045), (.36, .30, .115), .02, disp=lambda X, Y, Z, U: -F(.020) * rid(X * 19 + Y * 8 + np.sin(Y * 17)) - F(.012) * rid(Y * 27 - X * 9)); r = np.random.default_rng(6)
    for i in range(15): a = i / 15 * 6.283 + r.uniform(-.15, .15); h = r.uniform(-.02, .15); l = r.uniform(.44, .58); c, s = math.cos(a), math.sin(a) * .72; t([(c * .10, s * .10, .10), (c * l * .80, s * l * .80, .06 + h * .8), (c * l * .84, s * l * .84, .06 + h * .84), (c * l * 1.06, s * l * 1.06, .06 + h * 1.06)], [.012, .011, .024, .004], k=.004)
    t([(.12, .16, .10), (.44, .30, .17)], [.044, .034], k=.006); t([(.42, .29, .165), (.455, .307, .173)], [.044, .044], k=.004); [e((x, y, .11), (.13, .11, .035), .006) for x, y in ((-.27, .12), (.25, -.14), (-.08, .26))]; [e((x, y, .145), (.030, .028, .020), .006) for x, y in ((-.27, .12), (.25, -.14))]
    f.d = np.maximum(f.d, -Z); parts.append(f.d); d = parts[0]
    for p in parts[1:]: d = np.minimum(d, p)
    f.d = d.astype(F); v, q = f.mesh(); t_ = O.tris(q); return O.main_pieces(v, t_, .002)[:2]
def head(beard='long', S=.53, cap_=True, curls=False, turn=.12, at=(0, -.050, UP + 1.615)):
    f = manhead.field(.0042, beard=beard, room=.09)
    if cap_: f.add(ell(V(0, .125, .130), V(.150, .185, .075)), .012); f.add(ell(V(0, .185, .115), V(.195, .200, .140)), .03, disp=lambda X, Y, Z, U: -F(.016) * rid(np.arctan2(X, Y - F(.15)) * 5 + Z * 9)); f.add(tube([V(s * .150, .10 - .13 * abs(s) * 0, .100) if i in (0, 4) else V(s * .110, -.020, .112) if i in (1, 3) else V(0, -.062, .118) for i, s in enumerate((-1, -1, 0, 1, 1))], np.array([.034] * 5), n=12), .010)      # full round cap over a rolled band
    if curls == 'combed':      # short hair with a parting, clear edge at brow and temples
        f.add(ell(V(0, .118, .080), V(.139, .186, .178)), .008, disp=lambda X, Y, Z, U: np.where((Z > .131 + .010 * np.sin(X * 95 + 1) - .9 * np.clip(Y - F(.010), 0, .12)) & ((Z > .005) | (Y > .135)) & (Z > -.10), -F(.013) * rid(X * 24 + Y * 22 * np.sign(X - F(.035)) + 1.2 * np.sin(Z * 25)), F(.03)))
    elif curls:      # short thick locks, brushed forward over the brow
        g = np.random.default_rng(3)
        for i in range(150):
            a, b = g.uniform(-3.14, 3.14), g.uniform(-.35, 1.5); n = V(math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)); p = V(0, .108, .062) + n * V(.128, .166, .152)
            if (n[1] < -.30 and p[2] < .125) or (abs(n[0]) > .75 and p[2] < .02 and p[1] < .13): continue
            u = np.cross(n, V(0, 0, 1)); u = u / (np.linalg.norm(u) + 1e-6) * g.choice((-1, 1)); w = np.cross(u, n); f.add(tube([p - u * .034 + n * .006, p + w * .010 + n * .020, p + u * .030 - w * .012 + n * .008], np.array([.016, .023, .012]), n=6), .008)
    v, q = f.mesh(); t = O.tris(q); v, t = O.main_pieces(v * S, t, .002)[:2]; c, s = math.cos(turn), math.sin(turn); return v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]) + V(*at), t
def seated(name):
    """Closed pieces (v, triangles, triangle share near, far) in the monument's frame: facing -y, seat's back at y 0."""
    import angel_house; d = np.load(HERE / f"cache/clay_mon_{'temperance' if name == 'banner' else 'fortitude'}.npz"); f = Field((-.98, -2.05, -.02), (.98, .06, 3.42), .0085); f.solid(d['v'].astype(float), O.tris(d['q']), .004, .06); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; out = []
    f.d = np.where(Z > 1.90, np.maximum(f.d, Z - F(1.98)), f.d).astype(F)      # head off: it comes back as a finer piece
    fold = lambda X, Y, Z, U: -F(.030) * rid(np.sqrt((X - F(.05)) ** 2 * 1.2 + (Z - F(2.02)) ** 2) * 26 + .8 * np.sin(X * 6)) - F(.008) * rid(X * 21 + Z * 13)
    e((.05, -.42, 1.73), (.47, .33, .25), .03, disp=fold); t([(-.30, -.52, 1.86), (-.12, -.70, 1.76), (.08, -.76, 1.72), (.28, -.66, 1.78), (.40, -.48, 1.88)], [.050, .062, .066, .062, .050], [.030] * 5, .02, fold=lambda X, Y, Z, U: -F(.012) * rid(U[1] * 2 + U[0] * 7))      # cape over shoulders and breast
    if name == 'banner':
        h = Field((-.36, -.86, 1.74), (.40, -.06, 2.50), .0048); h.solid(d['v'].astype(float), O.tris(d['q']), .003, .04); hz = h.ax[2][None, None]; h.d = np.maximum(h.d, F(1.80) - hz); hr = np.sqrt((h.ax[0][:, None, None] - F(.03)) ** 2 + (h.ax[1][None, :, None] + F(.47)) ** 2); h.d = np.maximum(h.d, (hr - F(.125) - F(3) * np.maximum(hz - F(2.045), 0)) * F(.4)).astype(F); hv, hq = h.mesh(); out.append((*O.main_pieces(hv, O.tris(hq), .002)[:2], 3000, 110))
        t([(.74, -.80, .02), (.72, -.72, 1.4), (.68, -.42, 3.30)], [.030, .028, .022], k=.01); e((.68, -.41, 3.33), (.045, .045, .075), .01)
        t([(.67, -.42, 3.12), (.64, -.46, 2.70), (.66, -.56, 2.15), (.70, -.64, 1.55), (.70, -.70, 1.10)], [.05, .13, .15, .13, .04], [.05, .10, .11, .10, .04], .02, 14, fold=lambda X, Y, Z, U: -F(.040) * rid(U[1] * 3 + U[0] * 5) - F(.010) * rid(U[1] * 7 - U[0] * 9))      # banner wound round its pole
    else:
        t([(-.26, -.72, 1.13), (.0, -.86, 1.08), (.26, -.74, 1.12)], [.060, .070, .060], [.045] * 3, .03, fold=lambda X, Y, Z, U: -F(.014) * rid(U[1] * 2 + U[0] * 6))      # sash
        c = np.maximum(np.maximum(np.abs(X - F(.74)) - F(.21), np.abs(Z - F(.62)) - F(.60)), np.abs(Y + F(.95) - F(.5) * (X - F(.74)) ** 2) - F(.045)); f.d = np.minimum(f.d, c - F(.012)); e((.74, -1.00, .70), (.10, .055, .14), .02); t([(.55, -1.0, 1.20), (.93, -1.0, 1.20)], [.03, .03], k=.01)      # tall shield standing at his side
        hv, ht = head('', .98, False, True, .10, (.07, -.55, 2.17)); out.append((hv, ht, 3000, 110))
    f.d = np.maximum(f.d, -Z).astype(F); v, q = f.mesh(); v, t_ = O.main_pieces(v, O.tris(q), .002)[:2]; out.insert(0, (v, t_, 6000 if name == 'banner' else 5600, 420))
    v, q = angel_house.wings(.0055); t_ = O.tris(q); keep = v[t_].mean(1)[:, 2] > .40; used, inv = np.unique(t_[keep], return_inverse=True); v, t_ = v[used], inv.reshape(-1, 3); u = v - V(-.085, 0, .90); w = np.stack([u[:, 1] * 1.45, np.clip(-u[:, 0], -.1, 1) * .95 - .16, np.where(u[:, 2] > 0, u[:, 2] * 2.3, u[:, 2] * 2.3) + 1.72], 1); w[:, 0] += np.sign(w[:, 0]) * .10; w[:, 2] += .30 * np.abs(w[:, 0]); out.append((w, t_ if O.volume(w, t_) > 0 else t_[:, ::-1], 2600, 260)); return out
def finish(name, P, look, scale, paint, view):
    LK = HERE / 'cache/albu_look'; LK.mkdir(exist_ok=True); Q = []
    for v, t, m, mf in P: n = O.normals(v, t); Q.append((v, t, n, paint(v, n, O.shade(v, t, n, .012 if scale > 1 else .025)), m, mf)); print(name, 'closed', O.closed(t), len(t), v.min(0).round(2), v.max(0).round(2))
    for far in (0, 1):
        vs, fs, ns, cs, o = [], [], [], [], 0
        for v, t, n, c, m, mf in Q: 
            lv, lf, i = O.reduce(v, t, mf if far else m)
            vs.append(lv * scale); fs.append(lf + o); ns.append(n[i]); cs.append(c[i]); o += len(lv)
        v, f, n, c = map(np.concatenate, (vs, fs, ns, cs)); turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1); print(name, 'far' if far else 'near', len(f), v.min(0).round(2), v.max(0).round(2))
        if not look: np.savez_compressed(HERE / f"cache/{name}{'_far' if far else ''}.npz", v=turn(v).astype('f4'), f=f.astype('i4'), n=turn(n).astype('f4'), col=((c / 255) ** 2.2).astype('f4'))
        if not far:
            for j, (eye, at, h) in enumerate(view): O.picture(LK / f'{name}{j}.png', v, f, eye, at, h, 900, .75, n, c)
def bronze(v, n, a): b = V(74, 82, 74) * (1 + .14 * cloud(v, .06, 6))[:, None]; run = np.clip(cloud(v * (1, 1, .2), .06, 4) * .8 + .35 * n[:, 2] + .1, 0, 1)[:, None] * .55; b = b + (V(120, 146, 128) - b) * run; return np.clip(b * (1 - .62 * np.clip(a, 0, 1))[:, None], 4, 255)
def stone(v, n, a): c = V(222, 214, 200) * (1 + .05 * cloud(v, .25, 2))[:, None]; dirt = np.clip(cloud(v * (1, 1, .25), .16, 5) * .7 + .55 * np.clip(n[:, 2], 0, 1) - .25, 0, 1)[:, None] * .55; c = c + (V(104, 102, 96) - c) * dirt; li = (np.clip(cloud(v, .07, 9) - .75, 0, 1) * np.clip(n[:, 2] + .3, 0, 1))[:, None] * .8; c = c + (V(176, 150, 92) - c) * li; return np.clip(c * (1 - .60 * np.clip(a, 0, 1))[:, None], 4, 255)
if __name__ == '__main__':
    look = 'look' in sys.argv
    if 'man' in sys.argv: finish('albuquerque', [(*man(), 9500, 700), (*head(), 3500, 200)], look, SC, bronze, ((V(1, -11, -3), V(0, 0, 2.0), 4.6), (V(-10, -4, -3), V(0, 0, 2.0), 4.6), (V(6, 9, -2), V(0, 0, 2.0), 4.6), (V(-1.2, -7, 2.4), V(0, 0, 3.3), 1.7)))
    if 'winged' in sys.argv:
        for n in ('banner', 'shield'): finish('belem_' + n, seated(n), look, 1., stone, ((V(1, -10, 0), V(0, -.8, 1.7), 3.9), (V(-9, -5, 0), V(0, -.8, 1.7), 3.9), (V(8, -5, 0), V(0, -.8, 1.7), 3.9), (V(-1.5, -6, 1.2), V(0, -.5, 2.1), 1.5)))
