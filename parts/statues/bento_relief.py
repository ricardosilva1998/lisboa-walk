# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Relief in the pediment of the Parliament (São Bento): a seated woman on a high throne, robed men and women standing, sitting and lying down towards both corners. Everybody fully clothed, faces of nobody.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY parts/statues/bento_relief.py [look]   -> cache/bento_relief.npz (v, f, uv), tex/bento_relief{,_n,_orm}.webp; look: only the grey picture
Metres; origin = middle of the triangle's foot (u 0, z 43), on the wall; front towards +x, +y to the viewer's right, z up. 27 m wide, 4.5 m high, stands out up to 0.85 m. No back.
Made of: the four women of the Dom Pedro IV monument (cache/clay_mon_*.npz), flattened, and robed figures with the tools of saints.py. Photos: sao-bento-245, 246, 222."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O, crest as K, saints as A
from saints import CO, rod, blob, robe, head, arm, hand, breast, shoulders, book
from sdf import Field, ell, tube, V
F = np.float32; HALF, TALL, DEEP = 13.5, 4.5, .85; roof = lambda u: TALL * (1 - abs(u) / HALF) - .06      # highest place under the slope
def full_head(f, *a):
    """head() of saints.py is a shell; at this coarse grid it needs a core."""
    at = head(f, *a); rod(f, [at(0, .02, .0), at(0, .09, .0), at(0, .155, .0), at(0, .215, -.01)], [.046, .052, .062, .046], [.042, .052, .066, .048], k=.01)
def wrap(f, q=1, low=.5):
    """A cloth laid from one shoulder across the body to the other hip and down."""
    P0 = [(-q * .17, 1.51, CO + .06), (0, 1.32, CO + .145), (q * .17, 1.08, CO + .13), (q * .25, .82, CO + .09), (q * .26, low, CO + .10)]; rod(f, P0, [.055, .10, .12, .12, .14], [.02, .022, .022, .024, .024], k=.03, n=9)
    for u, w in ((-.075, .011), (-.03, .020), (.03, .013), (.075, .018)): rod(f, [(x + q * u * (.4 + .2 * i), z + u * (.6 - .1 * i), o + .024) for i, (x, z, o) in enumerate(P0)], [w * .5, w, w * 1.1, w, w * 1.2], k=.018, n=9)
def stand(name, seed, left, right, q=1, cloak=True, thing=None):
    """A robed citizen, 1.9 high. left, right: (elbow, wrist, angle of the hand) of the arm on the viewer's left and right."""
    def fn(f):
        if cloak: A.mantle(f, seed + 2.2, .36, .12)
        robe(f, [(.0, 0, CO, .27, .20, .040), (.55, 0, CO, .23, .175, .032), (1.06, 0, CO, .18, .135, .014), (1.30, 0, CO, .195, .130, .008), (1.47, 0, CO, .17, .112, .003), (1.56, 0, CO, .085, .075, 0)], 13, seed, .012, k=.02); shoulders(f); breast(f, 4, q); wrap(f, q, .40 + .1 * math.sin(seed)); full_head(f, name, 0, 1.60, CO + .02, 14 * math.sin(seed * 2), 6 * math.cos(seed), 8)
        arm(f, -1, left[:2], a=left[2]); arm(f, 1, right[:2], a=right[2])
        if thing: thing(f)
    return fn
def lying(name, seed, thing=None):
    """Lying on a low couch of cloth, propped on the elbow at the viewer's left, legs to the right under a long robe."""
    def fn(f):
        rod(f, [(-1.0, .10, CO - .06), (0, .10, CO - .04), (1.5, .07, CO - .04)], [.14, .13, .08], [.24, .24, .20], k=.03)
        rod(f, [(-.05, .30, CO), (-.35, .52, CO), (-.62, .84, CO), (-.68, 1.0, CO)], [.22, .23, .25, .10], [.17, .16, .15, .08], k=.05); rod(f, [(-.88, .85, CO - .02), (-.64, .92, CO), (-.40, .88, CO + .02)], [.085, .10, .085], k=.05)      # trunk, shoulders
        rod(f, [(-.05, .30, CO + .02), (.45, .50, CO + .05), (.80, .55, CO + .05), (1.15, .30, CO + .04), (1.62, .16, CO + .02)], [.20, .18, .165, .15, .13], [.18, .17, .15, .13, .11], k=.06); rod(f, [(.0, .24, CO + .06), (.6, .26, CO + .13), (1.2, .18, CO + .12), (1.78, .11, CO + .08)], [.17, .16, .13, .10], [.13, .12, .11, .08], k=.05)      # both legs under the robe, one knee raised
        for i in range(8): t = i / 7; rod(f, [(-.12 + .10 * i, .40 + .16 * math.sin(t * 2.2), CO + .15), (.02 + .14 * i, .24 + .10 * math.sin(t * 2.5), CO + .22), (.16 + .19 * i, .05, CO + .19)], [.008, .020 + .008 * (i % 2), .014], k=.022, n=9)      # folds from hip and knee to the ground
        for i in range(5): t = i / 4; rod(f, [(-.78 + .30 * t, .92 - .02 * t, CO + .10), (-.62 + .30 * t, .66 - .04 * t, CO + .155), (-.34 + .28 * t, .42 + .03 * t, CO + .16)], [.006, .017 + .006 * (i % 2), .007], k=.025, n=9)
        [blob(f, 1.82 + .05 * j, .10, CO + .05 + .10 * j, (.10, .055, .05), .02) for j in (0, 1)]; full_head(f, name, -.66, .985, CO + .02, 10, 4, 6)
        rod(f, [(-.88, .85, CO), (-1.02, .55, CO + .04), (-.98, .30, CO + .08), (-.78, .27, CO + .16)], [.080, .080, .075, .065], k=.03); hand(f, -.72, .27, CO + .18, 0); rod(f, [(-.42, .87, CO + .03), (-.18, .66, CO + .14), (.16, .60, CO + .20)], [.080, .080, .065], k=.03); hand(f, .23, .60, CO + .21, -10)
        for t in (.2, .5, .8): x, z = -.42 + .5 * t, .87 - .27 * t; rod(f, [(x - .02, z + .07, CO + .08), (x, z, CO + .17), (x + .03, z - .11, CO + .13)], [.005, .015, .006], k=.018)
        if thing: thing(f)
    return fn
def mesh_of(fn, lo=(-.62, -.62, -A.MID - .02), hi=(.62, .03, A.MID + .02), vox=.008):
    f = Field(lo, hi, vox); fn(f); f.d = np.maximum(f.d, np.maximum(f.ax[1].reshape(1, -1, 1) - F(.015), -(f.ax[2].reshape(1, 1, -1) + F(A.MID - .012)))).astype(F); v, q = f.mesh(); v, t = O.main_pieces(v, O.tris(q), .02)[:2]; return v + (0, 0, A.MID), t
def woman(name):
    d = np.load(HERE / f'cache/clay_mon_{name}.npz'); v, f = d['v'].astype(float), O.tris(d['q']); v, f, _ = O.reduce(v, f, 200000); return v, f
def put(f, m, u, z0, h, turn=0., lean=0., flip=False, deep=.70, back=.0):
    """Mesh m into the relief: foot at (u, z0), h high (never through the slope), turned about its upright axis, leaning, flattened to `deep` metres."""
    v, t = m; v = v.copy(); c = (v.min(0) + v.max(0)) / 2; v -= (c[0], c[1], v[:, 2].min())
    if flip: v[:, 0] *= -1; t = t[:, ::-1]
    a = math.radians(turn); v[:, :2] = np.stack([v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a), v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a)], 1); a = math.radians(lean); v[:, [0, 2]] = np.stack([v[:, 0] * math.cos(a) + v[:, 2] * math.sin(a), -v[:, 0] * math.sin(a) + v[:, 2] * math.cos(a)], 1); v[:, 2] -= v[:, 2].min()
    s = h / v[:, 2].max(); s *= min(1, min(((TALL - .06 - z0 - TALL * abs(u + x * 1.) / HALF) / z) if z > .3 * h else 9 for x, z in zip(*(v[::97, [0, 2]] * s).T)))      # shrink till it fits under the slope
    v *= s; y = v[:, 1]; v[:, 1] = (y - y.max()) * min(1, deep / np.ptp(y)) + .012 - back; f.solid(v + (u, 0, z0 - TALL / 2), t, .02, .08); return round(s, 2)
def relief(vox=.0145):
    f = Field((-HALF - .1, -DEEP - .05, -TALL / 2 - .05), (HALF + .1, .04, TALL / 2 + .05), vox); B = lambda u0, u1, z0, z1, d, k=.01: K.plate(f, [(u0, z0 - TALL / 2), (u1, z0 - TALL / 2), (u1, z1 - TALL / 2), (u0, z1 - TALL / 2)], 0, d, k); st = lambda u, z0, z1, d, lean=0., w=.035: f.add(tube([(u, -d, z0 - TALL / 2), (u + lean, -d, z1 - TALL / 2)], w), .004)
    B(-1.85, 1.85, 0, .42, .62); B(-1.12, 1.12, .40, 1.02, .55); B(-1.0, 1.0, 1.0, 2.9, .16); B(-12.4, 12.4, 0, .07, .50)      # throne, foot strip
    W = {k: woman(k) for k in ('justice', 'prudence', 'temperance', 'fortitude')}; P = lambda *a, **k: mesh_of(stand(*a, **k)); rest = [(.30, 1.20, CO + .04), (.20, 1.02, CO + .17), 20]; down = [(.33, 1.16, CO + .02), (.33, .92, CO + .10), -80]; up = [(.36, 1.42, CO + .05), (.42, 1.66, CO + .12), 70]; breast_ = [(.33, 1.22, CO + .06), (.12, 1.33, CO + .21), 20]; out = [(.34, 1.26, CO + .05), (.43, 1.20, CO + .18), 10]
    M = {'a': P('queen', 1.1, up, rest), 'b': P('paul', 2.3, breast_, down, -1), 'c': P('lady', 3.2, rest, out, 1, False), 'd': P('andrew', 4.4, down, up, -1), 'e': P('james', 5.6, out, breast_), 'g': P('elder', 6.1, breast_, rest, -1), 'h': P('nun', 7.3, rest, breast_, 1), 'i': P('bart', 8.8, breast_, out, -1, False)}
    big = ((-1.15, -.62, -A.MID - .02), (1.95, .03, .55)); L = [mesh_of(lying(n, s), *big) for n, s in (('joseph', 1.), ('lady', 2.))]
    j = ((M['a'], -1.85, .40, 3.30, 0, 6, False, .34), (M['d'], 1.85, .40, 3.30, 0, -5, False, .34), (M['b'], -2.85, .05, 3.40, 0, 4, False, .36), (M['e'], 2.80, .05, 3.40, 0, -4, True, .36), (M['c'], -3.62, .05, 2.95, 0, 7, False, .55), (M['i'], 3.60, .05, 3.05, 0, -9, False, .60), (M['h'], -4.35, .05, 2.75, 0, 5, True, .42), (M['g'], 4.42, .05, 2.80, 0, -4, True, .45),
         (W['temperance'], -2.30, .05, 2.20, -32, 0, False, .50, .33), (W['prudence'], 2.35, .05, 2.20, 35, 0, True, .50, .33), (W['prudence'], -5.35, .05, 2.45, 24, 0, False, .78), (W['fortitude'], 5.40, .05, 2.45, -22, 0, False, .78), (W['justice'], -6.65, .05, 1.90, -40, 8, True, .66), (W['temperance'], 6.70, .05, 1.90, 38, -8, True, .66), (L[1], -8.65, .05, 1.45, 0, 0, True, .60), (L[0], 8.70, .05, 1.45, 0, 0, False, .60))
    for a in j: print('u', a[1], 'scale', put(f, a[0], *a[1:]), flush=True)
    print('middle', put(f, W['justice'], 0, 1.0, 3.25, 0, 0, False, .80)); st(-1.10, 1.0, 3.92, .45, .03); st(1.10, 1.0, 3.92, .45, -.03); [f.add(ell((s * 1.07, -.45, 3.96 - TALL / 2), (.08, .08, .12)), .01) for s in (-1, 1)]; st(3.05, 1.2, 3.3, .42, .25)
    for s in (-1, 1):      # the corners: a jar lying down, fruit, leaves
        f.add(tube([(s * 10.55, -.22, .28 - TALL / 2), (s * 10.85, -.24, .30 - TALL / 2), (s * 11.12, -.23, .24 - TALL / 2), (s * 11.28, -.22, .21 - TALL / 2)], [.13, .21, .12, .15], n=9), .01); [f.add(ell((s * (11.42 + .13 * i), -.18 - .05 * (i % 2), (.17 - .012 * i) - TALL / 2), (.075, .08, .075)), .012) for i in range(5)]; [f.add(tube([(s * (10.3 + .33 * i), -.12, .08 - TALL / 2), (s * (10.5 + .33 * i), -.30, .16 - TALL / 2), (s * (10.7 + .33 * i), -.20, .10 - TALL / 2)], [.03, .09, .01], [.015, .02, .01], V(0, -.6, .8)), .01) for i in range(5)]
    x, z = np.abs(f.ax[0])[:, None, None], f.ax[2][None, None]; slope = (z + F(TALL / 2) + x * F(TALL / HALF) - F(TALL - .02)) * F(math.cos(math.atan(TALL / HALF))); y = f.ax[1][None, :, None]
    f.d = np.maximum(f.d, np.maximum(np.maximum(y, -F(DEEP) - y), np.maximum(slope, -z - F(TALL / 2)))).astype(F); return f
if __name__ == '__main__':
    f = relief(); LK = HERE / 'cache/bento_look'; LK.mkdir(exist_ok=True); v, q = f.mesh(); t = O.tris(q); v, t = O.main_pieces(v, t, .001)[:2]; print('clay', len(t), O.closed(t))
    O.picture(LK / 'clay.png', v, t, V(0, -45, -26), V(0, 0, 0), 5.8, 560, 5.2); O.picture(LK / 'left.png', v, t, V(-4, -45, -26), V(-4.4, 0, -.2), 4.8, 900, 2.); O.picture(LK / 'right.png', v, t, V(4, -45, -26), V(4.4, 0, -.2), 4.8, 900, 2.)
    if 'look' in sys.argv: sys.exit()
    S, R = 2 * HALF + .2, 2560; lv, lf, uv, col, ts, dirt, *_ = K.bake(f, S, R, 22000, False, True, .06); h = int(math.ceil(TALL / S * R / 8) * 8); r0 = (R - h) // 2; cut = lambda a: a[r0:r0 + h]; uv = np.stack([uv[:, 0], 1 - ((1 - uv[:, 1]) * R - r0) / h], 1); d = cut(dirt)
    k = K.save_webp('bento_relief', cut(col), 82) + K.save_webp('bento_relief_n', cut(ts) * .5 + .5, 84) + K.save_webp('bento_relief_orm', np.stack([1 - .8 * d, .82 + .12 * d, 0 * d], -1), 75); np.savez_compressed(HERE / 'cache/bento_relief.npz', v=np.stack([-lv[:, 1], lv[:, 0], lv[:, 2] + TALL / 2], 1).astype('f4'), f=lf.astype('i4'), uv=uv[lf].astype('f4')); print('RELIEF', len(lf), 'triangles, sheets', round(k / 1e6, 2), 'MB', (R, h), 'uv', uv.min(0).round(3), uv.max(0).round(3), 'box', lv.min(0).round(2), lv.max(0).round(2))
