# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Monumento ao Calceteiro: two life-size bronze pavers on the paving in front of the ship emblem, one standing with a rammer, one kneeling with hammer and stone (poses read from the night photo 36).
python3 tools/slot.py blender -b --factory-startup -P parts/restauradores/pavers.py [-- --far]     Clay picture in seconds: <Blender's python> pavers.py <standing|kneeling> <out.jpg> [turn] [tilt]
Shaped as distance fields with the tools of ../king_jose; -y looks to the ship, x is the right-hand side seen from the ship, z = 0 the paving."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
CLAY = 'bpy' not in sys.modules and __name__ == '__main__' and not any('blender' in a.lower() for a in sys.argv[:1])
import obelisk_figures as OF
from obelisk_figures import A, G, Field, KING, block, ell, load, ring, sdf, spline, tools, tube, unit
SHIP, WEST, RIGHT = np.array([-136.8, 185.5]), np.array([-.9583, -.2858]), np.array([-.2858, .9583]); PLACE = dict(standing=(-1.4, 3.039), kneeling=(1.2, 3.081))      # metres right of the line through the mast; floor there: square.road + .12
CELL, TRIS, SHEET, FEW = .0065, 8800, 1024, 380; FACE = dict(nose=1.05, big=1.02, jaww=1.06, bone=.003, socket=.003, brow=.004, fold=.002, chin=.002, cord=.002)
def dressed(F, b, W, front, seed, hem):
    """Trousers, shoes, shirt with short rolled sleeves and a belt over the bare body."""
    T, E = tools(F); J = lambda n: W(b.head_of(n)); r = np.random.default_rng(seed)
    def cloth_(p, rx, ry=None, n=None, amp=.006, k=.012):
        a, c = r.uniform(0, 6, 2); F.add(tube(p, rx, ry, n, info=True), k, disp=lambda X, Y, Z, U: amp * (np.sin(38 * Z + 2.2 * np.sin(U[1] + a) + 9 * X + a) * .6 + np.sin(21 * (X + Z) - 3 * U[1] + c) * .7))
    for t in 'LR':
        h, k, a = J('thigh' + t), J('shin' + t), J('foot' + t); toe = W(b.to('foot' + t, b.bones['foot' + t][1])); d = unit(toe - a); flat = d[2] > -.8; toe[2] = .036 if flat else max(toe[2], .034); g = unit(d * (1, 1, 0)); tip = toe + (g * .068 if flat else d * .02)
        T([a - A(0, 0, .03), toe, tip + (tip - toe)], .125, k=.004, sub=True)      # no bare foot beside the shoe
        cloth_([h + (h - k) * .10, h + (k - h) * .4, k, k + (a - k) * .5, k + (a - k) * .93], [.098, .092, .076, .072, .072]); u = unit(a - k); ring(T, k + (a - k) * .93, sdf.frame(u, A(*np.cross(u, (1, .3, .2)))), (.070, .070), .008, k=.006)
        T([a - d * .050 - A(0, 0, .012), a + d * .06 - A(0, 0, .022), toe, tip], [.043, .050, .052, .042], [.046, .046, .036, .028], np.cross(d, np.cross((0, 0, 1), d)) if abs(d[2]) < .9 else front, .015)      # shoe
        if flat: q = a * (1, 1, 0) + A(0, 0, .004); T([q - g * .058, q - g * .02, (toe * (1, 1, 0)) + A(0, 0, .004), tip * (1, 1, 0) + g * .006 + A(0, 0, .004)], [.040, .046, .056, .046], .015, A(0, 0, 1), .003)
        s, e = J('upper' + t), J('fore' + t); cloth_([s + (s - e) * .12, s + (e - s) * .4, s + (e - s) * .72], [.086, .080, .078], amp=.006); u = unit(e - s); ring(T, s + (e - s) * .70, sdf.frame(u, A(*np.cross(u, (1, .3, .2)))), (.077, .077), .011, k=.006)
    p, q, c, n = J('pelvis'), J('spine'), J('chest'), J('neck'); up = unit(q - p); f = unit(front - up * (front @ up)); q, c = q + f * .030, c + f * .036; cloth_([p - up * hem, q, c, c + (n - c) * .62, n - unit(n - c) * .01], [.186, .178, .192, .200, .090], [.166, .160, .170, .152, .088], front, .011, .03); s = np.cross(up, f); T([p - up * .050 - f * .018 - s * .062, p - up * .050 - f * .018 + s * .062], .122, k=.04)      # shirt, and the seat of the trousers
    m = (p + q) / 2; h = p - up * hem; T(F.hug(A(*[h + s * .200 * math.cos(a) + f * (.005 + .175 * math.sin(a)) for a in np.linspace(0, math.tau, 33)]), .004, None), .010, .010, up, .004); T(F.hug(spline(A(h + f * .180, q + f * .164, c + f * .172, c + (n - c) * .55 + f * .156), 5), .004, None), .016, .006, f, .004); w = unit(n - c); g = unit(np.cross(np.cross(w, f), w))
    [T(F.hug(A(n + g * .035 + s * e * .080, n - w * .035 + g * .100 + s * e * .050, n - w * .10 + g * .130 + s * e * .045), .010, None), [.030, .036, .010], .009, g, .004) for e in (1, -1)]; return m, f, s, up      # collar
def crop(F, b, W, seed): G.eyes(F, b, W); G.hair(F, b, W, seed, 90, .013, .25)
def standing(h):
    F = Field((-.52, -.52, -.01), (.56, .36, 1.92), h); T, E = tools(F); up = (0, 0, 1)
    M, b, W = G.posed('male', 1.06, (-.02, .02, .925), (((.05, -1, 0), (.0, .0, 1)), ((.05, -1, 0), (.01, .02, 1)), ((.08, -1, -.02), (.0, -.03, 1)), ((.15, -1, -.2), (.04, -.25, 1)), ((.28, -1, -.42), (.08, -.40, 1))),
        {-1: (((-.20, .02, 1.42), (-.30, -.02, 1.14), (-.035, -.265, 1.125), (.065, -.300, 1.13)), (.1, 1, 0), (1.1, 1.3, .8)), 1: (((.17, .02, 1.42), (.38, -.10, 1.22), (.175, -.275, 1.275), (.075, -.305, 1.28)), (-.1, 1, 0), (1.1, 1.3, .8))},
        {-1: ((-.11, .02, .92), (-.12, -.03, .50), (-.12, .03, .075), (-.15, -.14, .02)), 1: ((.08, .02, .92), (.14, -.02, .50), (.17, .05, .075), (.27, -.08, .02))}, FACE, (('upper', 1.12), ('fore', 1.10)), lambda q: q.soften(.9))
    G.put(F, M); crop(F, b, W, 3); m, f, s, u = dressed(F, b, W, A(.05, -1, 0), 1, .10); x, y = .085, -.262
    c = A(x + .025, y + .025, 0); F.add((c - A(.15, .15, .02), c + A(.15, .15, .31), lambda X, Y, Z: np.maximum(np.hypot(X - c[0], Y - c[1]) - .136 + .045 * Z, np.abs(Z - .14) - .15)), .006); T([(x + .02, y + .02, .20), (x, y, .8), (x - .012, y + .005, 1.47)], [.021, .018, .015], k=.004); [ring(T, c + A(0, 0, z), sdf.frame(A(0, 0, 1), A(0, 1, 0)), (r, r), .007, k=.004) for z, r in ((.045, .133), (.245, .121))]      # rammer
    R = sdf.frame(unit(A(-.35, -1, 0)), A(0, 0, 1)); q = m + A(-.095, -.150, -.11); block(F, q - A(.065, .022, .075), q + A(.065, .022, .075), .008, R, q); block(F, q + A(-.069, -.03, .01), q + A(.069, .022, .08), .005, R, q); return F      # tool pouch
def kneeling(h):
    F = Field((-1.02, -.62, -.01), (.62, .42, 1.32), h); T, E = tools(F); f, l = A(-.86, -.51, 0), A(.51, -.86, 0); P = lambda a, b_, z: tuple(f * a + l * b_ + A(.14, .02, z)); D = lambda a, z, s=0.: tuple(f * a + l * s + A(0, 0, z)); t = lambda a: (D(math.cos(a), -math.sin(a)), D(math.sin(a), math.cos(a)))      # t: trunk bent forward by a
    M, b, W = G.posed('male', 1.06, P(0, 0, .51), (t(.25), t(.55), t(.95), t(1.0), (D(.62, -.80, .10), D(.80, .60))),
        {1: ((P(.36, .19, .88), P(.16, .33, .66), P(.40, .25, .60), P(.50, .20, .60)), D(-.2, 1.), (.7, .8, .6)), -1: ((P(.40, -.19, .90), P(.60, -.36, .70), P(.78, -.24, .86), P(.82, -.17, .91)), D(-.4, .3, .8), (1.2, 1.4, .9))},
        {1: (P(0, .10, .51), P(.43, .13, .515), P(.40, .13, .078), P(.57, .15, .02)), -1: (P(0, -.10, .51), P(.06, -.13, .085), P(-.335, -.12, .20), P(-.385, -.12, .05))}, FACE, (('upper', 1.12), ('fore', 1.10)), lambda q: q.soften(.9))
    G.put(F, M); crop(F, b, W, 4); dressed(F, b, W, A(*D(math.cos(.6), -math.sin(.6))), 2, -.05); hl = W(b.to('middle1L', b.bones['middle1L'][1]))
    q = hl + A(*D(.0, .040)); block(F, q - .038, q + .038, .006, sdf.frame(A(.3, -1, .2), A(.2, .1, 1)), q)                # paving stone
    d = unit(A(*D(.53, .52, -.67))); c = A(*P(.80, -.163, .937));      # across the closed fist
    T([c - d * .10, c + d * .20], [.013, .011], k=.004); u = unit(np.cross(d, l)); T([c + d * .20 - u * .075, c + d * .20 - u * .03, c + d * .20 + u * .05, c + d * .20 + u * .10], [.021, .024, .022, .006], k=.004); return F      # hammer
MAKE = dict(standing=standing, kneeling=kneeling)
def paint_(k):
    """Green-brown bronze: brown and shiny where hands and clothes rub, pale green in the wet places and on the lower legs."""
    import obelisk_paint as OP; KP = OP.KP; KP.save = OP.save; KP.CACHE = HERE / 'cache'; KP.TEX = HERE / 'tex'; C, ss, lerp, noise = KP.C, KP.ss, KP.lerp, KP.noise
    def coat(q):
        p = q.p; m, s, g = noise(p, .16, 4, 51), noise(p, .035, 3, 52), noise(p, .008, 2, 53); low = ss(.95, .15, p[:, 2]); wet = ss(-.7, 1.7, .9 * low + .40 * m + .12 * s - .1); c = lerp(C(.058, .070, .057), C(.125, .195, .168), .75 * wet); c = lerp(c, C(.100, .078, .048), .38 * ss(-.2, 1.8, .6 * m - 1.2 * low + .5 * q.n[:, 2] + .4)) * (1 + .07 * s + .06 * g)[:, None]
        c = lerp(c, C(.018, .022, .020), .75 * ss(.8, .25, q.small + .05 * s)); return c, .34 + .26 * wet + .04 * s, np.zeros(len(p), 'f4'), .0006 * s + .0002 * g
    s = KP.Sheet('paver_' + k); s.write(*s.each(coat))
def make():
    """Inside Blender, in a process of its own: thin mesh, sheet and light mesh of one man after the other."""
    for k in MAKE:
        c = HERE / f'cache/paver_{k}.npz'
        S = load('king_sculpt', KING / 'sculpt.py'); sys.path.remove(str(KING)); S.HERE = HERE; S.PIECES = {'paver_' + k: (CELL, TRIS, SHEET)}; S.fields = lambda n, h: [MAKE[k](h).mesh()]; S.run('paver_' + k)
        z = dict(np.load(c)); o = S.obj('far', z['v'], z['f']); S.modify(o, 'REMESH', mode='VOXEL', voxel_size=.03); S.modify(o, 'TRIANGULATE'); S.modify(o, 'DECIMATE', ratio=FEW / len(o.data.polygons)); S.modify(o, 'TRIANGULATE'); v, f = S.corners(o.data); np.savez(c, **{**z, 'fv': v, 'ff': f}); del z, o; paint_(k)
    from condes_relief import peak; peak('pavers')
def clay(a):
    sys.path.append(str(HERE.parent / 'statues')); q = load('quick', HERE.parent / 'statues/quick.py'); v, f = MAKE[a[0]](CELL * 1.6).mesh(); P, N = q.cloud([(v, f)], .003); w = [float(x) for x in a[2:]] + [0, 0]; lo, hi = v.min(0), v.max(0); q.save(a[1], q.ortho(P, N, w[0], w[1], (lo + hi) / 2, max(hi - lo) * 1.06, 1000)); print(a[0], len(v), lo.round(2), hi.round(2))
if CLAY: clay(sys.argv[1:]); sys.exit()
if 'sculpt' in sys.argv: make(); sys.exit()
import work
from shapes import FAR, tube as rod
work.FARCOL['paver_bronze'] = (.075, .092, .072)
def man(k):
    def f(m, iron, glass):
        c = HERE / f'cache/paver_{k}.npz'
        if not c.exists(): m.add([(0, 0, 0), (.5, 0, 0), (.5, 0, 1.8), (0, 0, 1.8)], [[0, 1, 2, 3]], 'paver_bronze'); return      # only in a dry run before the first build
        z = np.load(c)
        if FAR: m.add(z['fv'], z['ff'].tolist(), 'paver_bronze', True); rod(m, *dict(standing=([(.105, -.242, .2), (.073, -.257, 1.47)], .018), kneeling=([(-.551, -.279, .885), (-.791, -.187, 1.041)], .013))[k], 'paver_bronze', 4); return      # thin rods do not survive the thinning
        k_ = np.sort(np.unique(np.sort(z['f'], 1), axis=0, return_index=True)[1]); m.add(z['v'], z['f'][k_].tolist(), 'paver_' + k, True); m.uv = {i: u for i, u in enumerate(z['uv'][k_].tolist())}
    return f
class Pavers(work.House):
    def world(s, ob):
        """Each man stands on his own spot, facing the ship."""
        from mathutils import Matrix
        ob.name = ob.name.removeprefix('pavers_'); right, z = PLACE[ob.name.removeprefix('paver_')]; x, y = SHIP + WEST * 4.6 + RIGHT * right; ob.data.transform(Matrix(((RIGHT[0], WEST[0], 0, x), (RIGHT[1], WEST[1], 0, y), (0, 0, 1, z), (0, 0, 0, 1)))); ob.data.update()
def mats(m): m('paver_bronze', col=(.075, .092, .072), rough=.45); [m('paver_' + k, img='paver_' + k, rough=.45) for k in MAKE]
HOUSE = Pavers('pavers', {'paver_' + k: (man(k), 0) for k in MAKE}, tuple(SHIP), tuple(SHIP + RIGHT), 1., lambda y: 0., mats=mats)
if __name__ == '__main__':
    import rig
    from condes_relief import apart, peak; apart('pavers.py', *(f for k in MAKE for f in (f'cache/paver_{k}.npz', f'tex/paver_{k}_c.webp', f'tex/paver_{k}_n.webp', f'tex/paver_{k}_r.webp')))
    rig.run(HOUSE, 'pavers_ship,pavers_side'); peak('pavers in the square')
