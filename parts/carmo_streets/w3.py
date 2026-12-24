# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The rest of W3 beside the sample: two more basket arches downhill (s 35 to 47), the plain part with five openings uphill (s 56 to 80.8), the wall above; and the two shops of W2 (its walls and windows: west.py), whose lamplight is baked in the same picture. sample.glb stays as it is:
python3 tools/slot.py blender -b --factory-startup -P parts/carmo_streets/w3.py -- [quick]      -> w3.blend, w3.glb
Same frame as arcade.py. Seen in photos: arches, capitals and lilies (25, 118), the shoe shop's black iron front (118, 25), blind arches, corner stones and cornice (1), a long pale metal awning over the upper shops (149), a smooth wall with a pipe left of Luvaria Ulisses (25, 44). Everything else of the shops is invented."""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import arcade
from arcade import *
TOP = 17.7 - T      # arcade.py uses the name again for its showcases
K.data, R.data, arcade.BRAND = {}, {}, {}; CAPITAL, LILY = COPIES['sample_capital'], COPIES['sample_lily']      # the sample's own shapes are left out; what pillar() and fleur() add from here on is ours
for q in (CAPITAL[1], LILY[1], *CARDS.values()): q.clear()
def sign(word, font, size, depth, mat, place, space=1., res=1, name='sign_w3'):      # invented names in a font of this Mac, stored as triangles in objects of their own
    if not hasattr(bpy, 'data'): return
    c = bpy.data.curves.new('t', 'FONT'); c.body, c.size, c.resolution_u, c.align_x, c.space_character = word, size, res, 'CENTER', space; f = pathlib.Path('/System/Library/Fonts/Supplemental') / font; c.font = bpy.data.fonts.load(str(f if f.exists() else f.parents[1] / font), check_existing=True); c.extrude = depth / 2
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); v = np.array([q.co[:] for q in me.vertices]); t = v[np.array([q.vertices[:] for q in me.loop_triangles])]; bpy.data.objects.remove(o)
    p = place(np.c_[t.reshape(-1, 3)[:, 0], -t.reshape(-1, 3)[:, 2], t.reshape(-1, 3)[:, 1]]).reshape(-1, 3, 3); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); p = p[n[:, 2] > -.5 * np.linalg.norm(n, axis=1)]; arcade.BRAND.setdefault(name, Kit()).tris(mat, p)
r = R; tilt = np.random.default_rng(5); W0_, W1_ = -30.34, 15.5      # both ends of the house
def apart(f):      # draws into a kit of its own: a shape that is used several times
    was, K.data = K.data, {}; f(); k = Kit(); k.data, K.data = K.data, was; return k
def hexa(c): return tuple((int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
rect = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
def bars(mat, col, x0, x1, z0, z1, y, w=.05, d=.05, xs=(), zs=(), thin=.03):      # frame with posts and rails
    for a, b, c, e in [(x0, x0 + w, z0, z1), (x1 - w, x1, z0, z1), (x0 + w, x1 - w, z0, z0 + w), (x0 + w, x1 - w, z1 - w, z1)] + [(x - thin / 2, x + thin / 2, z0 + w, z1 - w) for x in xs] + [(x0 + w, x1 - w, z - thin / 2, z + thin / 2) for z in zs]: box(mat, a, b, y, y + d, c, e, col, skip='b')
def pane(x0, x1, z0, z1, y): a, b = tilt.normal(0, .010, 2) * (z1 - z0) / 2; K.grid('glass', [[(x, y + e * a + f * b, z) for f, x in ((-1, x0), (1, x1))] for e, z in ((-1, z0), (1, z1))], out=(0, -1, 0))      # no two panes hang alike: one holds the sky, the next the house opposite

# ================================================================ two arches, x 3.5 to 15.5
for cx, f in ((9., .06), (15., -.39)): pillar(cx, f)
A_, B_ = [tuple(q + (6., 0)) for q in OUT_], [tuple(q + (12., 0)) for q in OUT_]; A_ = [(3.5, float(np.interp(3.5, *np.array(A_)[:24].T)))] + [q for q in A_ if q[0] > 3.5]
plate('stone', A_[:-1] + [(8.8, ABA), (9.2, ABA)] + B_[1:-1] + [(14.8, ABA), (W1_, ABA), (W1_, LEDGE + .1), (3.5, LEDGE + .1)], WALL, .3)
ledge(3.5, W1_, .10); ledge(8.10, 9.90, .34); ledge(14.10, W1_, .34); box('stone', 3.5, W1_, -.06, .2, LEDGE + .4, LEDGE + .95, skip='bd'); fleur(9.0, 4.52)
ARCH = apart(lambda: (band('stone', IN, OUT_, [(0, -.10), (.02, -.115), (.30, -.115), (.33, -.09), (.40, -.085), (.72, -.085), (.76, -.125), (.92, -.14), (1.0, -.135)]), grid('stone', [xz(OUT_, -.135), xz(OUT_, .0)], inside=(0, 0, ABA)), grid('stone', [xz(IN, y) for y in np.linspace(-.10, SHOP + .05, 4)], inside=(0, 0, ABA + 9))))
tube('iron', smooth([(3.5, -.4, LEDGE + .48), (3.95, -.4, LEDGE + .47), (4.05, -.12, LEDGE + .5), (8.0, -.12, LEDGE + .46), (8.08, -.4, LEDGE + .49), (9.95, -.4, LEDGE + .48), (10.0, -.12, LEDGE + .5), (14.0, -.12, LEDGE + .46), (14.1, -.4, LEDGE + .48), (15.5, -.4, LEDGE + .47)], 3), .011, 5)

# ---------- goods with real depth, cheap: shoe, folded cloth, bag, hat, jar, hanging garment
rng = np.random.default_rng(11); pick = lambda L: L[int(rng.integers(len(L)))]
def shoe(x, y, z, turn, col, s=1.):
    k = Kit(); t = np.linspace(0, math.pi, 6); G = [[(w * math.cos(a), y_, h * math.sin(a) ** .7) for a in t] for y_, w, h in ((.125, .026, .02), (.13, .032, .078), (.07, .034, .070), (.0, .034, .052), (-.07, .043, .038), (-.115, .036, .026), (-.14, .012, .010))]; k.grid('leather', G, out=(0, 0, 1), colour=col); k.box('dark', -.036, .036, -.12, .125, -.012, .004, skip='d'); r.put(k, move(x, y, z + .012, s, False, turn))
def pair(x, y, z, turn, col): [shoe(x + e * .048 * math.cos(turn), y + e * .048 * math.sin(turn), z, turn, col) for e in (-1, 1)]
def pile(x, y, z, n, cols, w=.15, d=.12):      # folded cloth
    for i in range(n): h = .030 + .012 * rng.random(); e = .012 * rng.normal(); r.mould('paint', [(x - w + e, y + d), (x - w + e, y - d), (x + w + e, y - d), (x + w + e, y + d)], [(-.012, z), (0, z + h * .3), (0, z + h * .7), (-.012, z + h), (-.10, z + h)], pick(cols)); z += h
def bag(x, y, z, s, col, turn=0.):
    k = Kit(); k.grid('leather', [[(e * w, f * d, h) for e, f in ((-1, 1), (-1, -1), (1, -1), (1, 1))] for w, d, h in ((.15, .06, 0), (.17, .07, .05), (.14, .045, .20), (.10, .015, .235))], out=(0, -1, 0), colour=col); q = [(math.cos(a) * .07, -.02, .22 + math.sin(a) * .11) for a in np.linspace(0, math.pi, 7)]; k.tube('leather', q, .007, 4, tuple(.7 * v for v in col)); r.put(k, move(x, y, z, s, False, turn))
def hat(x, y, z, col): r.lathe('paint', (x, y, z), [(.16, .0), (.155, .012), (.095, .015), (.088, .09), (.06, .11), (0, .10)], 7 if y > 1.9 else 12, col); r.lathe('dark', (x, y, z), [(.0965, .016), (.093, .04)], 7 if y > 1.9 else 12)      # on the back shelves fewer sides
def jar(x, y, z, s, col, mat='paint'): r.lathe(mat, (x, y, z), [(.04 * s, 0), (.055 * s, .03 * s), (.05 * s, .10 * s), (.025 * s, .13 * s), (.03 * s, .16 * s), (0, .16 * s)], 5 if y > 1.9 else 8, col)
def garment(x, y, z, h, col, turn=1.2):      # on a rail, seen from the side
    k = Kit(); u = np.linspace(-1, 1, 7); G = [[(a * w, .025 * math.sin(a * 7 + 2 * z_) * f, -z_) for a in u] for z_, w, f in ((0, .05, 0), (.05, .16, .2), (.12, .21, .6), (h * .6, .20, 1), (h, .23, 1.4))]; k.grid('paint', G, out=(0, -1, 0), colour=col); k.grid('paint', np.array(G) + (0, .03, 0), out=(0, 1, 0), colour=col); r.put(k, move(x, y, z, 1., False, turn))
def bust(x, y, z, col):      # tailor's dummy in one plain cloth, on a wooden foot
    r.lathe('paint', (x, y, z), [(.0, .0), (.13, .0), (.150, .10), (.115, .27), (.150, .44), (.165, .52), (.10, .60), (.05, .62), (.048, .69), (0, .70)], 12, col); r.lathe('mahog', (x, y, z - .5), [(.14, 0), (.13, .02), (.018, .03), (.018, .5)], 8)
def room(x0, x1, z0, z1, y1, wall, base, floor='boards', y0=.32, col=(1, 1, 1)):      # shallow: wall in two colours, floor, ceiling, picture rail
    for x, o in ((x0, 1), (x1, -1)): r.grid(wall, [[(x, y0, z), (x, y1, z)] for z in (z0, z1)], out=(o, 0, 0), colour=col)
    r.grid(wall, [[(x0, y1, z), (x1, y1, z)] for z in (z0, z1)], out=(0, -1, 0), colour=col); r.box(base, x0, x1, y1 - .03, y1, z0, z0 + .85, skip='bdlr'); r.grid(floor, [[(x0, y, z0), (x1, y, z0)] for y in (y0, y1)], out=(0, 0, 1)); r.grid('dark', [[(x0, y, z1), (x1, y, z1)] for y in (y0, y1)], out=(0, 0, -1)); r.box(base, x0, x1, y1 - .025, y1, z1 - .30, z1 - .24, skip='blr')
def shelves(x0, x1, y0, y1, zs, mat='honey', posts=()):
    for z in zs: r.box(mat, x0, x1, y0, y1, z - .022, z, skip='b')
    for x in posts: r.box(mat, x - .015, x + .015, y0 + .01, y1, zs[0] - .3, zs[-1] + .14, skip='bd')
def poster(x, z, y, w, h, a, b): r.box('dark', x - w - .02, x + w + .02, y - .02, y, z - h - .02, z + h + .02, skip='b'); r.box('paint', x - w, x + w, y - .024, y - .02, z - h, z + h, a, skip='blrud'); r.box('paint', x - w * .7, x + w * .5, y - .026, y - .024, z - h * .6, z + h * .2, b, skip='blrud')
LAMPS = []      # x, y, z, watt, size: weak ones, the openings stay darker than the stone beside them

# ---------- glazing of an arch: posts, glass, what stands behind it
def arch_glass(c, mat, col, inner, outer, spokes, behind, xs):
    I_, O_ = basket(*inner) + (c, 0), basket(*outer) + (c, 0); y = .20; band_ = lambda a, b, p: K.grid(mat, [np.c_[a[:, 0] + (b - a)[:, 0] * f, np.full(len(a), y_), a[:, 1] + (b - a)[:, 1] * f] for f, y_ in p], out=(0, -1, 0), colour=col)
    J = O_ + (I_ - O_) * .86; band_(I_, J, [(0, y + .05), (0, y - .02), (1, y - .02), (1, y + .03)]); band_(O_, O_ + (O_ - J) * .5, [(0, y + .03), (0, y - .02), (1, y - .02)])
    K.grid('paintw', [xz(J, y + .03), xz(O_, y + .03)], out=(0, -1, 0), colour=(.055, .062, .068))
    for i in np.linspace(0, len(I_) - 1, spokes).round().astype(int): K.sweep(mat, [(J[i][0], y + .01, J[i][1]), ((J[i][0] + O_[i][0]) / 2, y + .01, (J[i][1] + O_[i][1]) / 2), (O_[i][0], y + .01, O_[i][1])], [(-.013, 0), (-.013, .03), (.013, .03), (.013, 0)], col)
    K.fill('glass', [tuple(q) for q in I_], [], lambda p: np.c_[p[:, 0], np.full(len(p), y + .012), p[:, 1]], (0, -1, 0))
    for x in xs: top = float(np.interp(x, I_[:, 0], I_[:, 1])); box(mat, x - .025, x + .025, y - .02, y + .05, ABA, top, col, skip='bud')
    behind(I_, y + .55)
def curtain(I_, y):      # upper floor behind the arch: pale blind, folds, dark above
    x = np.linspace(I_[0, 0] - .5, I_[-1, 0] + .5, 60); r.grid('paint', [np.c_[x, y + .03 * np.sin(x * 23) + .02 * np.sin(x * 9), np.full(60, z)] for z in (ABA - .1, 6.4)], out=(0, -1, 0), colour=(.20, .215, .225))
def store(I_, y):      # a storeroom: boxes on a shelf before a grey wall
    x0, x1 = I_[0, 0] - .5, I_[-1, 0] + .5; r.grid('paint', [[(x0, y + .5, z), (x1, y + .5, z)] for z in (ABA - .1, 6.8)], out=(0, -1, 0), colour=(.13, .15, .165)); r.grid('dark', [[(x0, y_, ABA + .04), (x1, y_, ABA + .04)] for y_ in (.24, y + .5)], out=(0, 0, 1)); x = x0 + .7
    while x < x1 - .7: w, h = .16 + .14 * rng.random(), .16 + .30 * rng.random(); r.box('paint', x, x + w, y, y + .3, ABA + .04, ABA + .04 + h, pick([(.20, .13, .07), (.24, .22, .18), (.10, .12, .15), (.22, .05, .035)]), skip='bd'); x += w + .02 + .25 * (rng.random() < .3)
SOUL = [(.05, .022, .012), (.012, .012, .014), (.16, .07, .025), (.02, .03, .055), (.13, .012, .016), (.25, .20, .14), (.09, .05, .03)]

# ================================================================ A1, x 6: shoe shop in black iron (118, 25)
c, g = 6., ground(6.); IR = (.020, .021, .023); Z0 = float(ground(3.6)) + .42; H0 = 2.62
arch_glass(c, 'paintw', IR, (2.10, 1.06), (2.46, 1.38), 17, store, (c + .55, ))
box('paintw', c - 2.6, c + 2.6, .15, .5, 3.44, ABA + .02, IR, skip='b'); [box('paintw', x, x + .022, .13, .15, 3.45, ABA, (.05, .052, .056), skip='bud') for x in np.arange(c - 2.5, c + 2.55, .21)]; box('paintw', c - 2.6, c + 2.6, .19, .5, 2.90, 3.44, (.030, .032, .036), skip='b')
box('paintw', c - .75, c + 2.05, .10, .19, 2.95, 3.40, (.60, .60, .57)); sign('SAPATARIA', 'Futura.ttc', .30, .012, 'black', flat(c + .65, .095, 3.075), 1.12)
bars('paintw', IR, c - 2.6, c + 2.6, H0, 2.90, .16, .035, .06, np.arange(c - 2.38, c + 2.5, .235), thin=.022); pane(c - 2.6, c + 2.6, H0, 2.9, .19); r.grid('paint', [[(c - 2.6, .36, z), (c + 2.6, .36, z)] for z in (H0, 2.9)], out=(0, -1, 0), colour=(.30, .27, .20))
D0, D1 = c + .85, c + 2.05; zb = Z0 - .38      # door on the right, open leaves of small panes beside it
bars('paintw', IR, c - 2.6, c - 2.27, zb, H0, .16, .035, .06, zs=np.arange(zb + .28, H0 - .1, .27), thin=.022); pane(c - 2.6, c - 2.27, zb, H0, .19); bars('paintw', IR, D1, c + 2.6, zb - .3, H0, .16, .035, .06, zs=np.arange(zb - .02, H0 - .1, .27), xs=(D1 + .27, ), thin=.022); pane(D1, c + 2.6, zb - .3, H0, .19)
bars('paintw', IR, c - 2.27, D0, Z0, H0, .16, .045, .07); pane(c - 2.27, D0, Z0, H0, .20); box('stone', c - 2.62, D0, .02, .4, ground(c + 2.6) - .9, Z0, skip='bd'); box('stone', D0, c + 2.62, .04, .5, ground(c + 2.6) - .9, float(ground(D0)) + .03, skip='bd')
DZ = float(ground(D0)) + .03; [bars('paintw', IR, x, x + .06, DZ, H0, .2, .02, .55) for x in (D0, D1 - .06)]
room(c - 2.65, c + 2.65, DZ, 2.95, 2.3, 'boards', 'mahog', 'parquet'); r.box('honey', c - 2.6, D0 - .06, .34, 1.0, Z0 - .06, Z0, skip='bd'); r.box('dark', c - 2.6, D0 - .06, .98, 1.0, Z0, Z0 + .25, skip='d')
for z, y, n in ((Z0, .46, 9), (Z0, .74, 8), (Z0 + .42, .80, 7), (Z0 + .86, .84, 7), (Z0 + 1.30, .86, 6)):      # stepped boards of shoes, each pair its own place and turn
    if z > Z0: r.box('honey', c - 2.45, D0 - .22, y - .13, y + .14, z - .02, z, skip='b')
    for i in range(n):
        if rng.random() < .86: pair(c - 2.25 + (D0 - c + 1.95) * (i + .5) / n + .05 * rng.normal(), y + .03 * rng.normal(), z, rng.normal() * .35, pick(SOUL))
shelves(c - 2.5, c + 2.5, 1.98, 2.27, [DZ + .9 + .36 * i for i in range(5)], 'honey', np.linspace(c - 2.5, c + 2.5, 6)); [r.box('paint', x, x + .29, 2.0, 2.2, z, z + .11 * n, pick([(.20, .19, .16), (.10, .035, .02), (.03, .045, .05), (.17, .12, .07)]), skip='bd') for z in [DZ + .9 + .36 * i for i in range(5)] for x in np.arange(c - 2.4, c + 2.2, .33) for n in [int(rng.integers(0, 4))] if n]
bag(D0 + .75, 1.3, DZ + .02, 1.2, (.10, .03, .015), .5); LAMPS += [(c - 1.6, .6, 2.55, 3.0, .15), (c - .2, .6, 2.55, 3.0, .15), (c + 1.4, 1.6, 2.85, 7., .4)]

# ================================================================ A2, x 12: shirts and hats, painted timber
c = 12.; NA, NB = hexa('1f2f3d'), hexa('33485a'); Z0 = float(ground(9.6)) + .50; ZF = float(ground(11.3)) + .03; H0 = 2.30
arch_glass(c, 'paintw', NA, (2.20, 1.16), (2.46, 1.38), 13, curtain, (c - .75, c + .75))
box('paintw', c - 2.6, c + 2.6, .10, .5, 2.72, ABA + .02, NA, skip='b'); mould('paintw', [(c - 2.6, .1), (c + 2.6, .1)], [(0, 3.42), (.03, 3.44), (.05, 3.52), (.12, 3.58), (.12, 3.66), (0, 3.68)], NB); mould('paintw', [(c - 2.6, .1), (c + 2.6, .1)], [(0, 2.70), (.035, 2.72), (.035, 2.77), (0, 2.80)], NB); sign('CAMISARIA', 'Cochin.ttc', .40, .02, 'signgold', flat(c, .085, 2.98), 1.25)
for x in (c - 2.45, c - .78, c + .78, c + 2.45): box('paintw', x - .13, x + .13, .08, .4, ground(x) - .5, 2.70, NA, skip='bd'); box('paintw', x - .085, x + .085, .062, .08, ZF + .75, 2.45, NB, skip='b'); box('paintw', x - .16, x + .16, .05, .3, ground(x) - .5, float(ground(x)) + .32, NA, skip='bd')
for a, b in ((c - 2.32, c - .91), (c + .91, c + 2.32)): box('paintw', a, b, .14, .4, ground(b) - .5, Z0, NA, skip='b'); box('paintw', a + .10, b - .10, .125, .14, float(ground(a)) + .12, Z0 - .10, NB, skip='b'); bars('paintw', NA, a, b, Z0, 2.70, .15, .045, .06, zs=(H0, )); pane(a, b, Z0, 2.7, .18)
bars('paintw', NB, c - .65, c + .65, ZF, 2.70, .52, .06, .05, (c, ), (ZF + .72, H0), .07); pane(c - .65, c + .65, ZF, 2.7, .55); box('paintw', c - .6, c + .6, .53, .56, ZF, ZF + .70, NA, skip='b'); [box('paintw', x, x + .02, .2, .55, ZF, 2.70, NA) for x in (c - .67, c + .65)]; box('stone', c - .66, c + .66, .05, .8, ground(c + .7) - .9, ZF, skip='bd'); tube('brass', [(c + .07, .47, ZF + .85), (c + .07, .45, ZF + 1.05), (c + .07, .47, ZF + 1.25)], .012, 6)
room(c - 2.6, c + 2.6, ZF, 2.75, 2.5, 'wallgreen', 'mahog', 'parquet', .58); CL = [(.24, .25, .26), (.10, .14, .22), (.25, .21, .16), (.05, .06, .08), (.20, .07, .06), (.17, .19, .16)]
for e in (-1, 1):
    a, b = sorted((c + e * .86, c + e * 2.4)); m = (a + b) / 2; r.box('mahog', a, b, .24, .95, Z0 - .05, Z0, skip='d'); x = np.linspace(a, b, 40); r.grid('velvet', [np.c_[x, .95 + .025 * np.sin(x * 38 + e), np.full(40, z)] for z in (Z0, Z0 + 1.25)], out=(0, -1, 0)); [r.grid('dark', [[(x_, .24, z), (x_, .95, z)] for z in (Z0, 2.7)], out=(o_, 0, 0)) for x_, o_ in ((a, 1), (b, -1))]; r.tube('goldy', [(a, .95, Z0 + 1.26), (m, .95, Z0 + 1.26), (b, .95, Z0 + 1.26)], .012, 5, GOLD)
    [pile(m + dx, y, Z0, n, CL) for dx, y, n in ((-.46, .42, 4), (-.10, .55, 7), (.42, .45, 5))]; bust(m + e * .02 + .18, .72, Z0 + .42, pick([(.17, .16, .14), (.045, .055, .075)])); r.box('honey', m - .62, m - .22, .62, .88, Z0 + .52, Z0 + .54); r.box('honey', m - .44, m - .40, .72, .78, Z0, Z0 + .52, skip='du'); hat(m - .42, .74, Z0 + .54, pick([(.035, .025, .02), (.12, .10, .075)])); LAMPS.append((m, .5, 2.6, 3.2, .2))
shelves(c - 2.5, c + 2.5, 2.1, 2.46, [ZF + .95 + .40 * i for i in range(5)], 'mahog', np.linspace(c - 2.5, c + 2.5, 5)); [pile(x, 2.26, ZF + .95 + .40 * i, int(rng.integers(2, 6)), CL) for i in range(4) for x in np.arange(c - 1.05, c + 1.1, .42)]; LAMPS.append((c, 1.6, 2.65, 7., .4))

# ================================================================ W3b, x -30.34 to -5.5: smooth stone wall, five openings
C5 = [-7.98, -12.95, -17.92, -22.89, -27.86]; WD = [1.30, 1.85, 1.75, 1.60, 1.65]; sill = [float(ground(x - w)) + .03 for x, w in zip(C5, WD)]; head = [3.75, 3.85, 4.42, 4.62, 4.82]
hole = [rect(x - w, x + w, s, h) for x, w, s, h in zip(C5, WD, sill, head)]
xs = np.linspace(W0_, -5.5, 12); plate('stone', [(x, float(ground(x)) - .95) for x in xs] + [(-5.5, LEDGE + .1), (W0_, LEDGE + .1)], WALL, .32, hole); ledge(W0_, -5.5, .10); box('stone', W0_, -5.5, -.06, .2, LEDGE + .4, LEDGE + .95, skip='bd')
solid = lambda x0, x1, z: not any(x1 > a - w - .02 and x0 < a + w + .02 and s - .02 < z < h + .02 for a, w, s, h in zip(C5, WD, sill, head))
edges = sorted([W0_, -5.5] + [x + e * w for x, w in zip(C5, WD) for e in (-1, 1)])
for z in np.arange(1.05, LEDGE - .1, .82):      # joints of the slabs: thin dark lines
    for a, b in zip(edges, edges[1:]):
        if z > ground(a) + .5 and solid(a, b, z): box('stonejoint', a, b, -.0015, 0, z, z + .006, skip='blr')
for a, b in zip(edges, edges[1:]): m = (a + b) / 2; [box('stonejoint', x, x + .006, -.0015, 0, max(float(ground(x)) + .5, head[i] if not solid(x - .1, x + .1, 3) else 0), LEDGE - .06, skip='bud') for i in [int(np.argmin(np.abs(np.array(C5) - m)))] for x in ((m, ) if b - a < 3 else ())]
for a, b in zip(edges[::2], edges[1::2]): q = np.linspace(a, b, 3); K.grid('stone', [[(x, y, float(ground(x)) + dz) for x in q] for y, dz in ((-.045, -.9), (-.045, .42), (-.03, .45), (0, .455))], out=(0, -1, 0)); [K.grid('stone', [[(x, y, float(ground(x)) + z) for y in (-.045, 0)] for z in (-.9, .44)], out=(o_, 0, 0)) for x, o_ in ((a, -1), (b, 1)) if abs(x + 5.5) > .01]
for x, w, s, h in zip(C5, WD, sill, head):      # flat stone surround
    sweep('stone', [(x - w - .07, 0, s - .9), (x - w - .07, 0, s + .5), (x - w - .07, 0, h - .3)], [(-.09, 0), (-.09, .03), (.07, .03), (.07, 0)]); sweep('stone', [(x + w + .07, 0, s - .9), (x + w + .07, 0, s + .5), (x + w + .07, 0, h - .3)], [(-.07, 0), (-.07, .03), (.09, .03), (.09, 0)]); [box('stone', a, b, -.03, 0, c_, d_, skip='b') for a, b, c_, d_ in ((x - w - .16, x - w, h - .3, h + .14), (x + w, x + w + .16, h - .3, h + .14), (x - w, x + w, h, h + .14))]; box('stone', x - w, x + w, -.01, .5, s - .9, s, skip='bd')
# 1: closed roller shutter, its box above, a slot for letters
x, w, s, h = [q[0] for q in (C5, WD, sill, head)]; SH = (.30, .305, .30); box('paintw', x - w, x + w, .08, .3, h - .38, h, (.20, .205, .20), skip='b'); z = np.arange(s, h - .38, .085); K.grid('paintw', np.concatenate([[[(a, y, q + dz) for a in (x - w, x + w)] for y, dz in ((.16, 0), (.135, .02), (.135, .062), (.16, .082))] for q in z]), out=(0, -1, 0), colour=SH); [box('paintw', a, a + .05, .09, .2, s, h - .38, (.16, .165, .16), skip='bd') for a in (x - w, x + w - .05)]; box('paintw', x - w, x + w, .12, .15, s, s + .09, (.16, .165, .16)); [box('iron', x + e * .7 - .05, x + e * .7 + .05, .10, .12, s + .10, s + .20, skip='b') for e in (-1, 1)]
# 2: house door with fanlight, and beside it a narrow show window
x, w, s, h = [q[1] for q in (C5, WD, sill, head)]; GR, GL = hexa('24382c'), hexa('30493a'); m = x + .35; box('stone', m - .11, m + .11, -.01, .4, s - .5, h, skip='bud'); a, b = x - w, m - .11; bars('paintw', GR, a, b, s, h, .14, .07, .09, zs=(h - .62, ), thin=.08); box('paintw', a + .05, b - .05, .18, .22, s, h - .62, GR, skip='b')
for e, (p, q) in enumerate(((a + .10, (a + b) / 2 - .015), ((a + b) / 2 + .015, b - .10))):
    for z0, z1 in ((s + .10, s + .62), (s + .74, s + 1.42), (s + 1.54, h - .74)): mould('paintw', [(p + .05, .18), (p + .05, .165), (q - .05, .165), (q - .05, .18)], [(0, z0), (.012, z0 + .02), (.012, z1 - .02), (0, z1), (-.06, z1)], GL)
box('iron', (a + b) / 2 - .008, (a + b) / 2 + .008, .176, .182, s, h - .66, skip='bud'); tube('brass', [((a + b) / 2 + .10, .13, s + 1.0), ((a + b) / 2 + .10, .11, s + 1.12), ((a + b) / 2 + .10, .13, s + 1.24)], .013, 6); pane(a, b, h - .6, h - .05, .2); r.box('dark', a, b, .5, .52, h - .7, h, skip='blrud'); [tube('iron', [((a + b) / 2, .17, h - .56), ((a + b) / 2 + math.cos(t) * .5, .17, h - .56 + math.sin(t) * .26), ((a + b) / 2 + math.cos(t) * .92, .17, h - .56 + math.sin(t) * .46)], .009, 4) for t in np.linspace(.2, math.pi - .2, 7)]
a, b = m + .11, x + w; box('paintw', a, b, .10, .4, s - .3, s + .62, GR, skip='b'); bars('paintw', GR, a, b, s + .62, h, .12, .06, .08, zs=(h - .62, )); pane(a, b, s + .62, h, .16); room(a, b, s + .6, h, 1.3, 'wallgreen', 'mahog', y0=.2); [jar(a + .22 + .24 * i, .45 + .1 * (i % 2), s + .62, 1.6 + .5 * rng.random(), pick([(.05, .10, .16), (.20, .12, .05), (.16, .16, .14)])) for i in range(5)]; shelves(a + .05, b - .05, .75, 1.0, [s + 1.35, s + 1.9]); [jar(a + .18 + .2 * i, .86, z, 1.3 + .5 * rng.random(), pick([(.03, .07, .13), (.18, .10, .05), (.19, .18, .15), (.05, .08, .05)])) for z in (s + 1.35, s + 1.9) for i in range(6)]; LAMPS.append(((a + b) / 2, .6, h - .3, 2.2, .15))
# 3: clothes, slim black frame, door in the middle
x, w, s, h = [q[2] for q in (C5, WD, sill, head)]; IR2 = (.022, .022, .022); box('paintw', x - w, x + w, .10, .4, h - .52, h, IR2, skip='b'); sign('MODAS', 'Futura.ttc', .27, .015, 'white', flat(x, .09, h - .37), 1.5); HD = h - .52
for a, b in ((x - w, x - .55), (x + .55, x + w)): bars('paintw', IR2, a, b, s + .16, HD, .18, .04, .06); pane(a, b, s + .16, HD, .21); box('paintw', a, b, .16, .4, s, s + .16, IR2, skip='b')
bars('paintw', IR2, x - .55, x + .55, s, HD, .55, .05, .05, zs=(s + 2.1, )); pane(x - .5, x + .5, s, HD, .58); [box('glass', a, a + .002, .24, .55, s, HD, skip='budf') for a in (x - .55, x + .55)]; room(x - w, x + w, s, HD + .05, 2.6, 'lining', 'boards', y0=.2, col=(.45, .45, .45))
for e in (-1, 1):
    m = x + e * 1.15; r.box('boards', m - .5, m + .5, .3, .95, s, s + .16, skip='bd'); bust(m - .15, .62, s + .98, pick([(.045, .05, .06), (.16, .04, .035)])); bust(m + .27, .74, s + .90, (.17, .155, .13)) if e > 0 else bag(m + .25, .55, s + .16, 1.3, (.12, .04, .02), .3); pile(m + .28, .5, s + .16, 3, CL) if e > 0 else None
    r.tube('silver', [(x + e * .75, 1.75, s + 1.75), (x + e * 1.2, 1.75, s + 1.75), (x + e * 1.68, 1.75, s + 1.75)], .012, 5); [garment(x + e * (.80 + .085 * i), 1.75, s + 1.74, .75 + .25 * rng.random(), pick(CL)) for i in range(10)]; LAMPS.append((m, .6, HD - .1, 3., .2))
r.box('honey', x - .55, x + .55, 2.0, 2.4, s, s + .95, skip='bd'); poster(x, s + 1.75, 2.6, .35, .45, (.20, .19, .16), (.09, .05, .05)); LAMPS.append((x, 1.7, HD, 6., .4))
# 4: souvenirs: green timber, trays of small things on both sides of the door
x, w, s, h = [q[3] for q in (C5, WD, sill, head)]; BR = hexa('4a2a1a'); HD = h - .50; box('paintw', x - w, x + w, .08, .4, HD, h, BR, skip='b'); sign('LEMBRANÇAS', 'Rockwell.ttc', .25, .012, 'signgold', flat(x, .072, HD + .15), 1.1); DX0, DX1 = x + .45, x + w - .06
box('paintw', x - w, DX0, .12, .4, s - .2, s + .55, BR, skip='b'); bars('paintw', BR, x - w, DX0, s + .55, HD, .14, .06, .07, (x - w + (DX0 - x + w) / 2, )); pane(x - w, DX0, s + .55, HD, .18); box('paintw', DX1, x + w, .10, .4, s, HD, BR, skip='bud'); box('paintw', DX0, DX0 + .05, .10, .5, s, HD, BR, skip='bud'); room(x - w, x + w, s, HD + .05, 2.3, 'boards', 'mahog', y0=.22); r.box('honey', x - w, DX0, .22, .9, s + .5, s + .55, skip='d'); BRIGHT = [(.03, .08, .20), (.22, .16, .03), (.20, .03, .02), (.20, .19, .16), (.03, .11, .08), (.12, .06, .03)]
shelves(x - w + .05, DX0 - .04, .72, .95, [s + .95, s + 1.33, s + 1.70]); 
for z, y, n in ((s + .55, .34, 9), (s + .55, .55, 8), (s + .95, .83, 9), (s + 1.33, .83, 9), (s + 1.70, .83, 8)):
    for i in range(n):
        q, t = x - w + .16 + (DX0 - x + w - .3) * (i + .3 * rng.random()) / n, rng.random(); col = pick(BRIGHT)
        if t < .55: jar(q, y, z, .8 + .8 * rng.random(), col)
        elif t < .8: r.box('paint', q - .06, q + .06, y - .02, y + .02, z, z + .10 + .08 * rng.random(), col, skip='bd')
        else: r.ball('paint', (q, y, z + .05), .05, 6, col, (1, .8, 1.1))
shelves(x - w + .1, x + w - .1, 2.0, 2.27, [s + .85 + .38 * i for i in range(3)], 'mahog', (x - w + .1, x, x + w - .1)); [jar(q, 2.12, z, 1. + rng.random(), pick(BRIGHT)) if rng.random() < .6 else r.box('paint', q - .09, q + .09, 2.05, 2.2, z, z + .1 + .15 * rng.random(), pick(BRIGHT), skip='bd') for z in [s + .85 + .38 * i for i in range(3)] for q in np.arange(x - w + .25, x + w - .2, .27)]; LAMPS += [(x - .6, .5, HD - .1, 3., .2), (x + .6, 1.5, HD - .05, 6., .4)]
# 5: pastry shop: stone counter window, cakes on stands, half curtain
x, w, s, h = [q[4] for q in (C5, WD, sill, head)]; CR = hexa('b9ad93'); HD = h - .46; box('paintw', x - w, x + w, .10, .4, HD, h, CR, skip='b'); sign('PASTELARIA', 'Cochin.ttc', .27, .012, 'bronze', flat(x, .092, HD + .13), 1.15); DX0, DX1 = x - w, x - w + 1.05
bars('paintw', CR, DX0, DX1, s, HD, .36, .08, .05, zs=(s + .72, )); pane(DX0, DX1, s, HD, .39); box('paintw', DX0 + .05, DX1 - .05, .37, .40, s, s + .70, CR, skip='b'); box('paintw', DX1, x + w, .13, .4, s - .2, s + .72, CR, skip='b'); bars('paintw', CR, DX1, x + w, s + .72, HD, .15, .06, .07, zs=(HD - .40, )); pane(DX1, x + w, s + .72, HD, .19); box('paintw', DX1 - .04, DX1 + .06, .13, .5, s, HD, CR, skip='bud'); room(x - w, x + w, s, HD + .05, 2.4, 'wallgreen', 'honey', y0=.24); r.box('lining', DX1, x + w, .24, .8, s + .66, s + .72, skip='d')
for i, (q, y, z) in enumerate(((DX1 + .32, .42, .16), (DX1 + .75, .58, .30), (DX1 + 1.2, .42, .16), (DX1 + 1.65, .56, .28))): zz = s + .72; r.lathe('silver', (q, y, zz), [(.06, 0), (.02, .02), (.02, z), (.15, z + .01), (.155, z + .025)], 12); [r.lathe('leather', (q + .085 * math.cos(t), y + .085 * math.sin(t), zz + z + .025), [(.034, 0), (.042, .025), (.03, .034), (0, .036)], 8, pick([(.35, .16, .03), (.26, .09, .02), (.40, .26, .09)])) for t in np.arange(6) * 1.047]
shelves(x - w + .1, x + w - .1, 2.05, 2.36, [s + 1.0, s + 1.38, s + 1.76], 'honey', (x - w + .1, x, x + w - .1)); stock = [(q, z, rng.random()) for z in (s + 1.0, s + 1.38, s + 1.76) for q in np.arange(x - w + .25, x + w - .2, .23)]; [jar(q + .03 * rng.normal(), 2.2, z, 1.1 + .5 * u, pick([(.12, .09, .05), (.17, .16, .13), (.05, .07, .04)])) for q, z, u in stock if u < .45]; [r.box('paint', q - .13 * u, q + .08, 2.12, 2.28, z, z + .05 + .16 * rng.random(), pick([(.20, .17, .11), (.13, .04, .03), (.07, .09, .08)]), skip='bd') for q, z, u in stock if .45 < u < .85]; r.box('mahog', x - .3, x + w, 1.35, 1.8, s, s + 1.05, skip='bd'); LAMPS += [(DX1 + 1., .5, HD - .15, 3., .2), (x, 1.5, HD - .05, 6., .4)]
# the long pale awning of sheet metal over 3 and 4 (149), and the pipe's foot
a, b, zt = -25.0, -15.6, 5.02; K.grid('paintw', [[(x, y, z) for x in np.linspace(a, b, 9)] for y, z in ((.0, zt), (-1.05, zt - .20), (-1.07, zt - .22), (-1.07, zt - .34))], out=(0, -.3, 1), colour=(.42, .43, .42)); K.grid('paintw', [[(x, y, z) for x in (a, b)] for y, z in ((.0, zt - .03), (-1.05, zt - .23), (-1.05, zt - .34))], out=(0, .3, -1), colour=(.30, .31, .31)); [box('paintw', x - .012, x + .012, -1.03, 0, zt - .30, zt - .25, (.25, .26, .26)) for x in np.linspace(a + .1, b - .1, 6)]; [K.tris('paintw', [[(x, 0, zt), (x, -1.07, zt - .22), (x, 0, zt - .22)]][:: 1], (.38, .39, .38)) for x in (a, )]; K.tris('paintw', [[(b, 0, zt), (b, 0, zt - .22), (b, -1.07, zt - .22)]], (.38, .39, .38))

# ================================================================ the wall above, whole length: near.js hides the sample's own piece of it (sample_upper)
# Photo 1: pilasters with leaf capitals over the pillars of the arcade, wide arches that spring from capital to capital, yellow inside, white corner towers with a framed panel; cornice on close blocks with scrolls between them
UPS, PLA, CAPZ = 'stone_up', 'plaster_up', 8.96
def extrude(mat, outline, x0, x1):      # shape in y, z carried along x
    o = np.asarray(outline, float); [K.fill(mat, o, [], lambda p, x=x: np.c_[np.full(len(p), x), p], (e, 0, 0)) for x, e in ((x0, -1), (x1, 1))]; c = o.mean(0)
    K.grid(mat, [[(x, *q) for q in np.r_[o, o[:1]]] for x in (x0, x1)], inside=((x0 + x1) / 2, *c), only=(0, 1, 1))
def console(x):      # S scroll under the cornice
    q = [(0, 12.36), (-.10, 12.38), (-.16, 12.46), (-.15, 12.56), (-.12, 12.64), (-.16, 12.72), (-.28, 12.78), (-.37, 12.86), (-.40, 12.95), (-.38, 13.01), (0, 13.01)]; extrude(UPS, q, x - .10, x + .10)
    for e in (-1, 1): K.sweep(UPS, [(x + e * .10, -.26 + y, 12.90 + z) for y, z in spiral(.085, .02, 1.2, 9, .5)], [(-.012, 0), (0, .016), (.012, 0)], ref=(e, 0, 0))
def crown_(x0, x1, blocks=True):
    e = [(x0, 0), (x1, 0)]; mould(UPS, e, [(.02, 12.35), (.06, 12.38), (.06, 12.5), (.10, 12.55), (.10, 12.75)]); mould(UPS, e, [(.10, 13.0), (.42, 13.02), (.42, 13.12), (.47, 13.15), (.52, 13.26), (.52, 13.30), (.1, 13.38)]); mould(UPS, e, [(.05, 13.36), (.05, 13.5), (.0, 13.52), (.0, TOP - .16), (.05, TOP - .14), (.08, TOP - .10), (.08, TOP - .01), (.06, TOP), (-.42, TOP), (-.42, 13.0)]); box(UPS, x0, x1, -.09, 0, 12.75, 13.0, skip='bud')
    n = max(1, round((x1 - x0) / .5)); [console(x) if (i % 4 == 1) else box(UPS, x - .08, x + .08, -.37, -.08, 12.77, 13.0, skip='bu') for i, x in enumerate(x0 + (x1 - x0) * (np.arange(n) + .5) / n)]
def pil(p):
    w = .36; plan = [(p - w, .1), (p - w, -.12), (p + w, -.12), (p + w, .1)]; mould(UPS, plan, [(.06, Z1 - .02), (.06, Z1 + .25), (.02, Z1 + .32), (0, Z1 + .35), (0, 8.2), (.03, 8.22), (.03, 8.28), (0, 8.3), (.0, 8.75), (.08, 8.85), (.10, 8.95), (0, CAPZ)]); s = Kit()
    for e in (-1, 1): q = spiral(.10, .02, 1.6, 16, math.radians(200)); s.sweep(UPS, np.c_[e * q[:, 0] + e * .26, np.full(16, -.14), q[:, 1] + .36], [(-.025, -.02), (-.02, .05), (.02, .04), (.022, -.02)], scale=np.linspace(1, .5, 16))
    for x, h in ((-.2, .26), (0, .34), (.2, .26)): leaf(s, UPS, [(x, -.10, 0), (x, -.15, h * .6), (x, -.19, h)], .085, 3, .03)
    for x, h in ((-.1, .16), (.1, .16)): leaf(s, UPS, [(x, -.12, 0), (x, -.17, h * .6), (x, -.21, h)], .07, 3, .03, n_=3)
    K.put(s, move(p, 0, 8.32)); w = .20; mould(UPS, [(p - w, .1), (p - w, -.07), (p + w, -.07), (p + w, .1)], [(.04, CAPZ), (.04, CAPZ + .12), (0, CAPZ + .15), (0, 11.95), (.04, 12.0), (.04, 12.12), (.0, 12.16), (0, 12.4)])
def field(x0, x1):      # between two pilasters: yellow wall, wide arch, white spandrels
    c, half = (x0 + x1) / 2, (x1 - x0) / 2; ro, z0, h = half - .22, CAPZ + .05, 2.75; el = lambda q: np.array([(c + q * math.cos(t), z0 + (h - ro + q) * math.sin(t)) for t in np.linspace(math.pi, 0, 33)]); a, b = el(ro - .30), el(ro)
    grid(PLA, [[(x, .12, z) for x in np.linspace(x0, x1, 4)] for z in np.linspace(Z1, z0 + h, 5)], out=(0, -1, 0)); band(UPS, a, b, [(0, .12), (0, -.03), (.25, -.045), (.30, -.02), (.68, -.02), (.74, -.075), (1, -.08), (1, 0)])
    plate(UPS, [(x0, z0), *map(tuple, b), (x1, z0), (x1, 12.6), (x0, 12.6)], 0, .1)
    box(UPS, x0, x1, -.05, .12, Z1 - .02, Z1 + .22, skip='bdlr'); [box(UPS, x0 if e < 0 else x1 - .62, x0 + .62 if e < 0 else x1, .05, .12, Z1 + .22, z0, skip='bd') for e in (-1, 1)]
    k = [(0, 11.55), (-.12, 11.58), (-.16, 11.72), (-.12, 11.86), (-.17, 12.05), (-.22, 12.22), (-.20, 12.36), (0, 12.38)]; extrude(UPS, k, c - .13, c + .13)      # key stone
def tower(x0, x1, quoin, panel=None):      # white end of the wall: corner stones, a framed panel
    plate(UPS, rect(x0, x1, Z1, 12.6), 0, .1); q0, q1 = quoin; z = Z1 + .02; i = 0
    while z < 12.2: h = min(.46, 12.3 - z); d = .22 * (i % 2); box(UPS, q0 + (d if panel is None or q0 > panel[0] else 0), q1 - (d if panel and q0 < panel[0] else 0), -.09, 0, z, z + h - .035, skip='b'); z += h; i += 1
    if panel:
        a, b = panel
        for d, w, y in ((0, .09, -.06), (.24, .05, -.035)): [box(UPS, *q, y, 0, *v, skip='b') for q, v in (((a + d, a + d + w), (Z1 + .5 + d, 12.0 - d)), ((b - d - w, b - d), (Z1 + .5 + d, 12.0 - d)), ((a + d + w, b - d - w), (Z1 + .5 + d, Z1 + .5 + d + w)), ((a + d + w, b - d - w), (12.0 - d - w, 12.0 - d)))]
    box(UPS, x0, x1, -.10, 0, Z1 - .02, Z1 + .30, skip='bd')
STEP = (-5.12 + 29.1) / 4; BAY = apart(lambda: (pil(0), field(.2, 5.80), crown_(0, 6))); BAY6 = [(-29.1 + STEP * i, 0, 0, STEP / 6) for i in range(4)] + [(-3.0, 0, 0, 1.02), (3.12, 0, 0, .98)]
pil(-5.12); pil(9.0); plate(PLA, rect(-4.92, -3.2, Z1, 12.6), .06, .1); crown_(-5.12, -3.0); tower(9.2, W1_, (14.0, W1_ - .02), (10.1, 13.6)); crown_(9.0, W1_); tower(W0_, -29.3, (W0_ + .02, -29.45)); crown_(W0_, -29.1)

# ================================================================ the two shops and the house door of W2 (photo 1: a black front with a big name board, a house door between stone piers, a front under a black awning)
from west_plan import DOOR, SHOP_A, SHOP_B, X0
import json; W2Z = next(h['z'] for h in json.loads((HERE / 'data/houses.json').read_text()) if h['id'] == 'W2'); base_ = ground
def ground(x): x = np.asarray(x, float); return np.where(x > X0, np.interp(x, np.linspace(X0, X0 + 11.827, len(W2Z)), W2Z) - T, base_(x))      # along both houses
BK = (.014, .015, .017); low = lambda a, b: float(ground(a)) + .03
def cheeks(a, b, top, col, d=.62):      # sides and top of a shop's opening, from the stone frame back to the room
    lo = float(ground(b)) - .9; [grid('paintw', [[(x, 0, lo), (x, d, lo)], [(x, 0, top), (x, d, top)]], out=(e, 0, 0), colour=col) for x, e in ((a - .004, 1), (b + .004, -1))]; grid('paintw', [[(a, 0, top - .002), (b, 0, top - .002)], [(a, d, top - .002), (b, d, top - .002)]], out=(0, 0, -1), colour=col)
# A: optician, all glass; the door stands open on the uphill side, where the pavement is highest
a, b, top = SHOP_A[0] + X0, SHOP_A[1] + X0, SHOP_A[2] - T; cheeks(a, b, top, BK); s0 = low(a, b); zf = top - .95; da, db = a + .12, a + 1.15
box('paintw', a, b, .06, .5, zf, top, BK, skip='bu'); box('paintw', a, b, .03, .06, zf, zf + .05, (.05, .052, .056)); sign('ÓCULOS', 'Futura.ttc', .36, .05, 'white', flat((a + b) / 2 + .35, .03, zf + .32), 1.15, 4); lathe('signwhite', ((a + b) / 2 - 1.1, .06, zf + .45), [(.17, -.05), (.17, .02), (.155, .025), (0, .025)], 24, axis='y')
bars('paintw', BK, db, b, s0 + .02, zf, .16, .05, .07, ((db + b) / 2 + .1, )); [pane(p, q, s0 + .05, zf, .19) for p, q in ((db, (db + b) / 2 + .1), ((db + b) / 2 + .1, b))]; box('stone', a, b, -.02, .5, float(ground(b)) - .9, s0, skip='bd'); box('paintw', a, a + .12, .10, .3, s0, zf, BK, skip='bd'); box('paintw', db - .06, db, .12, .75, s0, zf, BK, skip='bud'); box('glass', a + .14, a + .143, .22, 1.1, s0, zf - .05, skip='budf')
room(a - .1, b + .1, s0, zf + .04, 3.0, 'lining', 'boards', y0=.2, col=(.75, .75, .74)); tint_ = [(.02, .02, .022), (.06, .03, .015), (.03, .05, .10), (.16, .05, .03), (.05, .07, .05), (.30, .22, .12)]
def specs(x, y, z, col, turn=0.):      # sunglasses: two lenses, a bridge, both arms
    k = Kit()
    for e in (-1, 1): q = [(e * .036 + .030 * math.cos(t), .024 * math.sin(t)) for t in np.arange(7) * math.tau / 7]; k.fill('dark', q, [], lambda p: np.c_[p[:, 0], np.zeros(len(p)), p[:, 1]], (0, -1, 0)); k.box('paint', e * .066 - .003, e * .066 + .003, 0, .13, .010, .018, col, skip='bd')
    k.box('paint', -.069, .069, -.003, .003, .016, .026, col, skip='bd'); r.put(k, move(x, y, z, 1.35, False, turn))
for x0, x1, y0, y1, nn in ((a + .1, b - .1, 2.72, 2.98, 12), ):      # lit wall of shelves behind
    zs = [s0 + .75 + .27 * i for i in range(7)]; r.box('lamp', x0, x1, y1 - .015, y1 - .01, zs[0] - .1, zs[-1] + .25, (.10, .10, .11), skip='blrud'); shelves(x0, x1, y0, y1 - .02, zs, 'lining', np.linspace(x0, x1, 4)); [specs(x + .02 * rng.normal(), y0 + .06, z + .035, pick(tint_), .15 * rng.normal()) for z in zs for x in np.linspace(x0 + .15, x1 - .15, nn) if rng.random() < .9]
for x, h, c_ in ((db + .55, 1.02, (.62, .60, .57)), (b - .62, .86, (.62, .60, .57))):      # stands in the window, a picture behind each
    r.box('paint', x - .38, x + .38, .32, .72, s0, s0 + h, c_, skip='bd'); [specs(x + dx, y, s0 + h + .03, pick(tint_), .3 * rng.normal()) for dx, y in ((-.24, .42), (.0, .50), (.24, .40), (.12, .62), (-.12, .63))]
poster(db + .55, s0 + 1.95, 1.02, .42, .55, (.45, .22, .08), (.03, .05, .07)); poster(b - .62, s0 + 1.95, 1.02, .42, .55, (.10, .22, .30), (.55, .45, .33)); r.box('paint', a + 1.6, b - .9, 1.55, 2.0, s0, s0 + .95, (.05, .05, .055), skip='bd'); LAMPS += [(db + .6, .55, zf - .05, 7., .3), (b - .6, .55, zf - .05, 7., .3), ((a + b) / 2, 1.8, zf, 22., .8), (a + .7, 1.2, zf, 9., .4)]
# the house door between the shops
a, b, top = DOOR[0] + X0, DOOR[1] + X0, DOOR[2] - T; cheeks(a, b, top, hexa('2a4236'), .5); s1 = low(a, b); GD = hexa('2a4236'); GE = hexa('355244'); zt = s1 + 2.2; box('stone', a, b, .02, .5, float(ground(b)) - .9, s1, skip='bd'); bars('paintw', GD, a, b, s1, top, .20, .06, .07, zs=(zt, ), thin=.08); box('paintw', a + .05, b - .05, .235, .26, s1, zt, GD, skip='b'); pane(a, b, zt, top, .24); r.box('dark', a - .55, b + .55, .5, .52, zt - .5, top + .3, skip='blrud'); m = (a + b) / 2; box('iron', m - .005, m + .005, .23, .236, s1, zt - .04, skip='bud')
for p, q in ((a + .09, m - .03), (m + .03, b - .09)): [mould('paintw', [(p, .235), (p, .222), (q, .222), (q, .235)], [(0, z0), (.012, z0 + .018), (.012, z1 - .018), (0, z1), (-.05, z1)], GE) for z0, z1 in ((s1 + .12, s1 + .62), (s1 + .72, s1 + 1.30), (s1 + 1.40, zt - .12))]
tube('brass', [(m + .07, .19, s1 + .98), (m + .07, .17, s1 + 1.05), (m + .07, .19, s1 + 1.12)], .012, 6); box('steel', m - .30, m - .10, .216, .222, s1 + 1.0, s1 + 1.05, skip='b')
# B: hats, under a black awning; stone sill, glass above
a, b, top = SHOP_B[0] + X0, SHOP_B[1] + X0, SHOP_B[2] - T; cheeks(a, b, top, hexa('2b2622')); s0 = low(a, b); zf = top - .55; da = a + 1.0; TK = hexa('2b2622')
box('paintw', a, b, .16, .5, zf, top, TK, skip='bu'); sign('CHAPÉUS', 'Cochin.ttc', .125, .004, 'signgold', flat((a + b) / 2, -1.098, top - .735), 1.3); box('stone', a, b, .02, .6, float(ground(b)) - .9, s0, skip='bd'); box('paintw', da, b, .16, .5, s0, s0 + .55, TK, skip='bd'); [box('paintw', p, q, .145, .16, float(ground(da)) + .14, s0 + .45, hexa('3b352f'), skip='b') for p, q in ((da + .12, (da + b) / 2 - .06), ((da + b) / 2 + .06, b - .12))]
bars('paintw', TK, da, b, s0 + .55, zf, .17, .055, .07, ((da + b) / 2, ), (zf - .42, ), .035); [pane(p, q, s0 + .55, zf, .20) for p, q in ((da, (da + b) / 2), ((da + b) / 2, b))]; bars('paintw', TK, a, da, s0, zf, .45, .07, .05, zs=(s0 + .6, zf - .42), thin=.05); pane(a, da, s0 + .6, zf, .47); box('paintw', a + .05, da - .05, .465, .49, s0, s0 + .6, TK, skip='b'); box('paintw', da - .05, da + .02, .17, .55, s0, zf, TK, skip='bud')
room(a - .05, b + .05, s0, zf + .04, 2.6, 'lining', 'mahog', 'parquet', y0=.22, col=(.50, .43, .33)); r.box('mahog', da + .02, b, .24, .95, s0 + .5, s0 + .55, skip='d'); HT = [(.035, .025, .02), (.17, .14, .10), (.07, .075, .085), (.30, .25, .17), (.09, .035, .025), (.05, .06, .04)]
for x, y, h in ((da + .35, .45, .10), (da + .85, .62, .45), (da + 1.25, .42, .22), (da + 1.7, .64, .55), (da + 2.05, .42, .12)): zz = s0 + .55; r.lathe('mahog', (x, y, zz), [(.07, 0), (.06, .015), (.012, .03), (.012, h), (.05, h + .01)], 8); hat(x, y, zz + h, pick(HT))
shelves(a + .05, b - .05, 2.2, 2.56, [s0 + .95 + .36 * i for i in range(5)], 'mahog', np.linspace(a + .05, b - .05, 5)); [hat(x + .03 * rng.normal(), 2.36, s0 + .95 + .36 * i, pick(HT)) for i in range(4) for x in np.arange(a + .3, b - .2, .40) if rng.random() < .85]; r.box('mahog', da + .5, b - .3, 1.45, 1.9, s0, s0 + .95, skip='bd'); LAMPS += [(da + .6, .5, zf - .06, 4., .2), (b - .5, .5, zf - .06, 4., .2), ((a + b) / 2, 1.5, zf, 12., .6)]
u = np.linspace(a - .12, b + .10, 15); AW = [[(x, y - .02, z + .012 * math.sin(9 * x)) for x in u] for y, z in ((.0, top + .02), (-.40, top - .20), (-.80, top - .44), (-1.05, top - .60))]; grid('paintw', AW, out=(0, -.3, 1), colour=(.016, .016, .017)); grid('paintw', np.array(AW) - (0, 0, .012), out=(0, .3, -1), colour=(.010, .010, .011)); hem = [[(x, -1.07 + .02 * math.sin(21 * x + 5 * f), top - .60 - f * (.17 + .02 * math.sin(26 * x))) for x in u] for f in (0, 1)]; grid('paintw', hem, out=(0, -1, 0), colour=(.018, .018, .019)); grid('paintw', np.array(hem) + (0, .006, 0), out=(0, 1, 0), colour=(.012, .012, .012)); [tube('steel', [(x, .05, top - .62), (x + e * .25, -.5, top - .55), (x, -1.03, top - .61)], .014, 5) for x, e in ((a + .15, 1), (b - .15, -1))]

box('paintw', 14.35, X0 + .1, .32, .5, float(ground(X0)) - .9, 4.9, BK, skip='bu')      # closes the slit behind the last pillar
box(UPS, W0_, W1_, .13, .2, Z1 - .6, Z1 + .5, skip='bud')      # behind the joint between arcade and wall
r.box('dark', 3.42, 15.3, 1.40, 1.42, 2.9, 5.35, skip='blrud'); [r.grid('dark', [[(x, .42, 2.9), (x, 1.4, 2.9)], [(x, .42, 5.35), (x, 1.4, 5.35)]], out=(e, 0, 0)) for x, e in ((3.42, 1), (15.3, -1), (8.8, -1), (9.2, 1))]; r.grid('dark', [[(3.42, .42, 5.35), (15.3, .42, 5.35)], [(3.42, 1.4, 5.35), (15.3, 1.4, 5.35)]], out=(0, 0, -1))      # behind the panes over the shops: no sky
# age: run-off below the ledges, splashes at the foot, stains where stones meet
for i, x in enumerate(np.arange(3.6, W1_ - 1.5, 1.95)): soil(('soot', 'drips')[i % 2], x, x + 2.0, LEDGE - .055, (.42, .60, .34)[i % 3], -.0015)
for i, x in enumerate(np.arange(W0_ + .1, -7.4, 2.05)): soil(('drips', 'soot', 'soot')[i % 3], x + (i % 2) * 2.1, x + ((i + 1) % 2) * 2.1, LEDGE - .055, (.95, .5, .7, .4)[i % 4], -.0015)
for i, x in enumerate(np.arange(W0_ + .2, W1_ - 2.2, 2.3)): soil(('drips', 'soot')[i % 2], x, x + 2.35, 12.34, (1.0, .55, 1.3, .7)[i % 4], -.004); soil('soot', x + 2.3, x, TOP - .12, .28, -.0015)
for x0, x1 in ((9.3, 13.9), (W0_ + .05, -29.35)): soil('soot', x1, x0, Z1 + .29, -.45, -.004)
def thin(kit, ratio):      # the capital of the sample with half its triangles: it stands three times on this side of the street
    import bmesh; out = Kit()
    for m, L in kit.data.items():
        t, c = np.concatenate([q for q, _ in L]), np.concatenate([q for _, q in L]); me = bpy.data.meshes.new('t'); me.from_pydata(t.reshape(-1, 3).tolist(), [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(t))]); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); b.to_mesh(me); b.free()
        o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = ratio; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v = np.array([p.co[:] for p in e.vertices]); f = np.array([p.vertices[:] for p in e.loop_triangles]); bpy.data.objects.remove(o)
        old = t.reshape(-1, 3); near = np.array([((old - p) ** 2).sum(1).argmin() for p in v]); out.data.setdefault(m, []).append((v[f], c.reshape(-1, 3)[near][f]))
    return out
if __name__ == '__main__': CAPITAL = (thin(CAPITAL[0], .5), CAPITAL[1])
MINE = dict(w3_capital=CAPITAL, w3_lily=LILY, w3_arch=(ARCH, [(6., 0, 0, 1.), (12., 0, 0, 1.)]), w3_wall=(BAY, BAY6))      # x, y, z, stretch along the wall
if __name__ == '__main__': import arcade_out; LAMPS = [(x, y, z, w * (2.6 if x > 3.5 and x < 15.5 else 1.5), q) for x, y, z, w, q in LAMPS]; arcade_out.main(K, R, arcade.BRAND, MINE, world, ground, 'quick' in sys.argv, cards=CARDS, tag='w3', lamps=LAMPS, reach=(-32, -20, -9, 9, 16, 28))
