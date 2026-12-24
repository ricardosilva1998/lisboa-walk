# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 100, the tiled house with Tony Miranda and Miu Miu, right of the red jeweller's house, as in 2022. Measures, sources, guesses: no100.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no100.py -- --shot photo,front,close        no100.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = 49.17 - o), y = 126.99 - s (southwards, to the right seen from the avenue; y = 0 is the wall shared with no. 102), z up."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from no69a import cabinet           # the lit shop room; its own start() is replaced below
from houses3 import *
import houses
start('no100', 'east', 126.99, 49.17); iron('no100')
E, FOOT = 14.35, 7.9; C = tuple(2.08 + 2.68 * k for k in range(5)); PIPES = (3.42, 11.46)
STONE_, WHITE_, TILED, BLACK, GREEN, GOLD, CREAM = (.455, .425, .365), (.70, .69, .65), (.93, .93, .92), (.020, .020, .022), (.020, .060, .045), (.55, .38, .13), (.55, .50, .41); S = dict(tint=STONE_)
F1, F2, F3, F4 = (1.35, 13.22, 16.10), (1.35, 17.86, 20.45), (1.30, 23.40, 24.62), (1.30, 25.26, 27.75); FR = .25; LOW, SHOP = 12.0, 1.62       # width, foot and head of the openings; frame; shop windows
PANELS = [(13.2, 17.2, .95, F1), (17.8, 21.25, .62, F2), (22.95, 25.02, .62, F3), (25.2, 28.32, .62, F4)]                                                # tiled fields: foot, head, stone at both ends, openings
houses.MEAN['tile'] = ONE; houses.FARTINT['tile'] = (.53, .55, .57)
old = houses.materials
def materials(also=()):
    o = old(also)
    if not FAR: m = o['tile'] = mats._material(H['name'] + '_tile', img='no100_tile', rough=.28, tint=True, tex=TEX); m.use_backface_culling = True
    return o
houses.materials = materials
LEDGES = [17.2, 21.25, 25.0, 28.3]; WORN = weather(100, STONE_, (.575, .55, .485), (.17, .155, .13), 9.3, [13., *LEDGES]); GLAZE = weather(7, TILED, (1., 1., .98), (.52, .51, .48), 13.2, LEDGES)
def foot(y): return pav(y) + .02
def low(k): return foot(C[k]) + (0 if k == 0 else .38)
def tiles(m, y0, y1, z0, z1, holes):
    """Tiled field cut into pieces of 84 cm (three medallions, the height of the picture's wall part), every corner in its own tone; holes: (y0, y1, z0, z1)."""
    if FAR: pane(m, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], [], 0, 'tile', TILED); return
    cut = lambda a, b, ks: sorted({round(k, 4) for k in (a, b, *ks) if a <= k <= b}); q = .84; Y_ = cut(y0, y1, [h[i] for h in holes for i in (0, 1)] + [q * i for i in range(20)]); Z_ = cut(z0, z1, [h[i] for h in holes for i in (2, 3)] + [q * i for i in range(12, 40)])
    for a, b in zip(Y_, Y_[1:]):
        for c, d in zip(Z_, Z_[1:]):
            y, z = (a + b) / 2, (c + d) / 2
            if any(h[0] < y < h[1] and h[2] < z < h[3] for h in holes): continue
            n = q * math.floor(z / q); p = [(a, c), (b, c), (b, d), (a, d)]; m.add([(0, *v) for v in p], [[0, 1, 2, 3]], 'tile', tint=[tuple(min(1, t) for t in GLAZE(*v)) for v in p], uv=[(v / 1.12, .75 * (w - n) / q) for v, w in p])
def chain(m, pts, w=.15, o=.008):
    """Blue border strip along a line of (y, z) points, to its left."""
    if FAR: return
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = math.hypot(c - a, d - b); e = (c - a) / n, (d - b) / n; s = (-e[1] * w, e[0] * w); m.add([(o, a, b), (o, c, d), (o, c + s[0], d + s[1]), (o, a + s[0], b + s[1])], [[0, 1, 2, 3]], 'tile', tint=(.80, .82, .86), uv=[(0, .785), (n / 1.12, .785), (n / 1.12, .965), (0, .965)])
def walls(m):
    if FAR: face(m, -.01, 0, E, FOOT, 28.5, 'plain', STONE_)
    for z0, z1, e, (w, a, b) in PANELS:
        g = FR + (.0 if z0 < 14 else 0); holes = [(c - w / 2 - .1, c + w / 2 + .1, max(z0, a - .1), b + .1) for c in C]; tiles(m, e, E - e, z0, z1, holes)
        if FAR: continue
        chain(m, [(e, z0 + .02), (E - e, z0 + .02), (E - e, z1 - .02), (e, z1 - .02), (e, z0 + .02)])
        for c in C: h, t = w / 2 + g, b + g + (.62 if z0 < 14 else 0); chain(m, [(c - h, z0 + .02), (c - h, t), (c + h, t), (c + h, z0 + .02)], .15, .010)
    if FAR: return
    t = Mesh(); pane(t, [(0, FOOT), (E, FOOT), (E, 13.2), (0, 13.2)], [rect(c, SHOP, low(k), LOW) for k, c in enumerate(C)], .02, 'plain', STONE_); [face(t, .02, 0, E, a, b, 'plain', STONE_) for a, b in ((17.2, 17.8), (21.25, 22.95), (25.02, 25.2), (28.32, 28.5))]
    for z0, z1, e, _ in PANELS: [bar(t, 0, .06, a, b, z0, z1, 'plain', STONE_) for a, b in ((0, e), (E - e, E))]
    [bar(t, 0, .07, a, b, FOOT, 12.75, 'plain', STONE_) for a, b in ((0, .95), (E - .8, E))]; wear(t, STONE_, WORN, .8); m.join(t)
    grooves(m, .02, .95, E - .8, np.arange(9.4, 13., .60), [(c - SHOP / 2, c + SHOP / 2, FOOT, LOW) for c in C], STONE_, .012, 1.3, .62); [grooves(m, .062 if z > 12.7 else .072, a, b, [z], (), STONE_, .012, 0, .6) for z in np.arange(9.6, 28.2, .72) if not (17.1 < z < 17.9 or 21.2 < z < 23. or 24.9 < z < 25.3) for a, b in ((0, .62), (E - .62, E))]
    for a, b in zip((.62, *PIPES), (*PIPES, E - .62)):                          # blue fields between the third floor and the ledge under it
        a, b = a + .12, b - .12; m.add([(.026, a, 21.98), (.026, b, 21.98), (.026, b, 22.62), (.026, a, 22.62)], [[0, 1, 2, 3]], 'tile', tint=(.60, .70, .90), uv=[(a / 1.12, .1), (b / 1.12, .1), (b / 1.12, .67), (a / 1.12, .67)]); chain(m, [(a, 21.98), (b, 21.98), (b, 22.62), (a, 22.62), (a, 21.98)], .10, .032)
def frame(m, c, w, z0, z1):
    q, g = rect(c, w, z0, z1), rect(c, w + 2 * FR, z0 - .02, z1 + FR)
    if FAR: pane(m, g, [], .04, 'stone', STONE_); return q
    slab(m, g, [q], -.02, .055, 'stone', mul(STONE_, RND.uniform(.95, 1.03)), back=False); hole(m, q, .055, -.24, **S); return q
def windows(m):
    r = np.random.default_rng(3); TEAL = (.020, .055, .058)
    for k, c in enumerate(C):
        w, a, b = F1; q = frame(m, c, w, a, b); hoodmould(m, c, w + .62, 16.82, .22, .20, STONE_)
        if FAR: pane(m, q, [], .05, 'glass')
        else:
            bar(m, 0, .03, c - w / 2 - FR + .02, c + w / 2 + FR - .02, b + FR, 16.82, **S); border(m, q, -.24, .05, .07, BLACK); bar(m, -.24, -.18, c - .02, c + .02, a, b, 'paint', BLACK)
            if k in (0, 2, 3):                                                                                            # drawn curtain
                y = np.linspace(c - w / 2 - .05, c + w / 2 + .05, 33); o = -.295 - .035 * np.sin(np.arange(33) * 2.1 + k) - .015 * r.random(33); v = [(p, s, z) for z in (a, b) for p, s in zip(o, y)]; m.add(v, [[i, i + 1, i + 34, i + 33] for i in range(32)], 'matt', tint=[mul(TEAL, .8 + 9 * (p + .345)) for p in o] * 2)
            else: glass(m, q, -.24, k=.7)
        w, a, b = F2; q = frame(m, c, w, a, b)
        if FAR: pane(m, q, [], .05, 'paint', (.13, .12, .11))
        else: border(m, q, -.24, .05, .07, BLACK); cabinet(m, c, w, a, b - .02, .9, 'cloth')
        w, a, b = F3; q = frame(m, c, w, a, b); FAR and pane(m, q, [], .05, 'glass'); bar(m, 0, .13, c - w / 2 - FR - .05, c + w / 2 + FR + .05, a - .14, a, b=.015, **S); FAR or (glass(m, q, -.24, k=.75), border(m, q, -.24, .05, .07, BLACK), bar(m, -.24, -.18, c - .02, c + .02, a, b, 'paint', BLACK))
        w, a, b = F4; q = frame(m, c, w, a, b); FAR and (pane(m, q, [], .05, 'paint', WHITE_), [face(m, .06, c + s * .30 - .22, c + s * .30 + .22, a + .4, b - .72, 'glass') for s in (-1, 1)], face(m, .06, c - .5, c + .5, b - .52, b - .12, 'glass')); FAR or shut(m, c, w, a, b, -.24, WHITE_, b - .62, (.5,), .3)
def ledges(m):
    p = [(0, 0), (0, E)]; T_ = lambda f: f if not FAR else [f[0], f[len(f) // 2], f[-2], f[-1]]
    moulding(m, p, T_([(0, 17.16), (.06, 17.18), (.06, 17.28), (.16, 17.34), (.26, 17.46), (.30, 17.52), (.58, 17.54), (.64, 17.58), (.64, 17.74), (.61, 17.79), (0, 17.80)]), **S); moulding(m, p, T_([(0, 21.18), (.05, 21.2), (.05, 21.27), (.16, 21.34), (.28, 21.38), (.30, 21.42), (.30, 21.52), (0, 21.58)]), **S)
    moulding(m, p, T_([(0, 25.0), (.86, 25.02), (.92, 25.05), (.92, 25.17), (.89, 25.2), (0, 25.21)]), tint=mul(STONE_, .96)); moulding(m, p, T_([(0, 28.24), (.08, 28.26), (.08, 28.32), (.40, 28.36), (.56, 28.39), (.56, 28.53), (.53, 28.56), (0, 28.57)]), tint=WHITE_)
    for a, b in ((.3, 1.0), *((c + 1.0, c + 1.68) for c in C[:4]), (13.35, 14.05)): y = (a + b) / 2; console(m, y, .17, 24.62, 25.02, 0, .72, STONE_, False)
    for c in C:
        a, b = c - 1.17, c + 1.17; q = [(0, a), (.40, a), (.40, b), (0, b)]; moulding(m, q, [(-.12, 12.98), (-.03, 13.0), (0, 13.04), (0, 13.19), (-.02, 13.2)] if not FAR else [(-.05, 13.), (0, 13.2)], **S, caps=False); plate(m, q, 13.2, **S); k = L(.1, .05); plate(m, [(0, a + k), (.40 - k, a + k), (.40 - k, b - k), (0, b - k)], L(12.98, 13.), tint=mul(STONE_, .7), down=True)
    bar(m, 0, .11, .95, E - .8, 12.62, 12.76, b=.015, **S)
def rails(m):
    for c in C: a, b = c - 1.13, c + 1.13; railing(m, [(0, a), (.36, a), (.36, b), (0, b)], 13.21, .95, 0, STONE_, [(.36, a), (.36, b)])
    for o, z, h, bh in ((.58, 17.81, .95, TILED), (.86, 25.22, .95, TILED), (.50, 28.58, .92, WHITE_)): railing(m, [(0 if z < 28 else -.3, .04), (o, .04), (o, E - .04), (0 if z < 28 else -.3, E - .04)], z, h, 0, bh, [(o, .04), (o, E - .04)]); FAR or [tube(m, [(o, y, z - .02), (o, y, z + h)], .015, 'paint', 4, tint=IRON) for y in np.linspace(.04, E - .04, 10)[1:-1]]
def shops(m):
    for k, c in enumerate(C):
        z0 = low(k); q = rect(c, SHOP, z0, LOW)
        if FAR: pane(m, q, [], .03, 'paint', (.24, .22, .19)); continue
        hole(m, q, .02, -.24, 'plain', mul(STONE_, .95)); METAL = GOLD if k == 0 else (.42, .40, .36); border(m, q, -.24, .05, .08, METAL, 'metal'); cabinet(m, c, SHOP, z0, LOW - .03, 3. if k in (0, 3) else 1.05, 'cloth'); k in (0, 3) or face(m, -1.28, c - SHOP / 2 + .08, c + SHOP / 2 - .08, LOW - .80, LOW - .22, 'bulb')
        if k in (0, 3):
            [bar(m, -.24, -.17, c + s * .035 - .03, c + s * .035 + .03, z0, LOW, 'metal', METAL, True) for s in (-1, 1)]; [ball(m, (-.14, c + s * .035, z0 + 1.15), (.03, .05, .09), 'metal', 8, 6, METAL) for s in (-1, 1)]; bar(m, -.4, .02, c - SHOP / 2, c + SHOP / 2, FOOT, z0 + .005, tint=mul(STONE_, .8))
        else: bar(m, -.26, .07, c - SHOP / 2 - .04, c + SHOP / 2 + .04, z0 - .09, z0 + .006, tint=mul(STONE_, .92), b=.01)
    x = 0
    for k, c in [*enumerate(C), (5, E + 1)]:
        if not FAR and c - SHOP / 2 - x > .1: bar(m, .0, .09, x, min(E, c - SHOP / 2), FOOT, foot(min(E - .3, (x + c - SHOP / 2) / 2)) + .48, 'plain', mul(STONE_, .60), b=.01)
        x = c + SHOP / 2
def awnings(m):
    """Black box awnings on the second and third floor, small white sign boxes, the shop's awnings. All blank."""
    for c in C:
        for (w, _, b), z in ((F2, 20.12), (F3, 24.30)):
            a, e = c - w / 2 - .08, c + w / 2 + .08; o = .80; m.add([(.0, a, z + .34), (o, a, z + .20), (o, a, z), (0, a, z), (0, e, z + .34), (o, e, z + .20), (o, e, z), (0, e, z)], [[0, 1, 5, 4], [1, 2, 6, 5], [0, 3, 2, 1], [4, 5, 6, 7]], 'matt', tint=BLACK); m.add([(0, a, z), (0, e, z), (o, e, z), (o, a, z)], [[0, 1, 2, 3]], 'matt', tint=(.60, .59, .56))
        bar(m, .05, .30, c - .74, c + .66, 16.10, 16.30, 'paint', (.74, .74, .72), True)
    c = C[0]; a, e = c - .98, c + .98; P_ = [(.02, 12.92), (.40, 12.86), (.80, 12.62), (1.05, 12.30), (1.05, 12.08)]; m.add([(o, y, z) for y in (a, e) for o, z in P_], [[i, i + 1, i + 6, i + 5] for i in range(4)], 'matt', tint=BLACK); FAR or m.add([(o - .012, y, z - .012) for y in (a, e) for o, z in P_], [[i, i + 5, i + 6, i + 1] for i in range(4)], 'matt', tint=mul(BLACK, .8))
    FAR and plate(m, [(0, a), (1.05, a), (1.05, e), (0, e)], 12.08, 'matt', BLACK, True)
    for y, s in ((a, 1), (e, -1)): q = [(o, y, z) for o, z in [(.02, 12.08), *P_[::-1]]]; m.add(q, [list(range(6))[::s]], 'matt', tint=BLACK); FAR or m.add([(o, v + s * .012, z) for o, v, z in q], [list(range(6))[::-s]], 'matt', tint=BLACK)
    for c in C[1:]:
        a, e = c - .90, c + .90; q = [(.02, a, 12.55), (.72, a, 12.27), (.72, a, 12.15), (.72, e, 12.15), (.72, e, 12.27), (.02, e, 12.55)]; m.add(q, [[0, 1, 4, 5], [1, 2, 3, 4]], 'matt', tint=CREAM)
        if not FAR: m.add([(o - .01, y, z - .012) for o, y, z in q], [[5, 4, 1, 0], [4, 3, 2, 1]], 'matt', tint=mul(CREAM, .8)); [tube(m, [(.03, y, 12.2), (.70, y, 12.2)], .012, 'metal', 4, tint=(.4, .4, .4)) for y in (a + .02, e - .02)]
        [m.add([(.02, y, 12.55), (.72, y, 12.27), (.72, y, 12.15), (.02, y, 12.15)], [k], 'matt', tint=mul(CREAM, .9)) for y, k in ((a, [0, 1, 2, 3]), (a + .01, [3, 2, 1, 0]), (e - .01, [0, 1, 2, 3]), (e, [3, 2, 1, 0]))]
        FAR and plate(m, [(0, a), (.72, a), (.72, e), (0, e)], 12.15, 'matt', mul(CREAM, .7), True)
        bar(m, .02, .10, c - .62, c + .62, 11.80, 11.98, 'paint', (.74, .74, .72))
def roof(m):
    a = [(-.55, 28.5), (-1.25, 31.95), (-5.5, 34.2), (-10., 32.5), (-10., FOOT), (.02, FOOT), (.02, 28.5)]; b = [(o * 1.31 if o < -9 else o, z) for o, z in a]; WALL = (.66, .655, .63)
    for q, y0 in ((a, 0), (b, E)):
        t = Mesh(); pane(t, [(o if y0 == 0 else -o, z) for o, z in q], [], 0, 'plain', WALL); y0 == 0 and wear(t, WALL, weather(5, WALL, (.72, .71, .69), (.42, .41, .38), 24., [32.]), 1.3); t.v = [((v if y0 == 0 else -v), y0 + (-o if y0 == 0 else o), z) for o, v, z in t.v]; m.join(t)
    Q = lambda p, q, mat, c: m.add([(p[0][0], 0, p[0][1]), (p[1][0], E, p[1][1]), (q[1][0], E, q[1][1]), (q[0][0], 0, q[0][1])], [[0, 1, 2, 3]], mat, tint=c)
    Q((a[0], b[0]), (a[1], b[1]), 'plain', WALL); Q((a[1], b[1]), (a[2], b[2]), 'matt', (.36, .15, .085)); Q((a[2], b[2]), (a[3], b[3]), 'matt', (.36, .15, .085)); Q((a[3], b[3]), (a[4], b[4]), 'plain', mul(WALL, .8)); plate(m, [(-.7, 0), (.5, 0), (.5, E), (-.7, E)], 28.565, 'matt', (.40, .38, .35)); plate(m, [(-.7, 0), (0, 0), (0, E), (-.7, E)], 28.5, 'plain', WALL, True)
    tube(m, [(-1.2, -.02, 31.98), (-1.2, E, 31.98)], .10, 'paint', L(8, 4), True, (.16, .27, .22))
    for c in C: dormer(m, c, 1.46, 28.57, 30.95, .45, 1.7, (.98, 28.66, 30.58), WHITE_, .22, (.40, .46, .43))
    FAR or [bar(m, -7.6, -7.0, y, y + .9, 33.0, 35.0, 'plain', mul(WALL, .8), True) for y in (.4, 12.6)]
def pipes(m):
    if FAR: return
    for y in PIPES: tube(m, [(-1.1, y, 31.9), (-.62, y, 29.5), (-.5, y, 28.7), (.09, y, 28.2), (.09, y, 13.3)], .05, 'paint', 8, tint=GREEN); [bar(m, 0, .15, y - .065, y + .065, z, z + .04, 'paint', GREEN, True) for z in (14.5, 16.4, 18.9, 20.8, 22.8, 24.4, 26.4, 27.8)]
    bar(m, .07, .085, .30, .56, 11.55, 11.85, 'paint', (.7, .7, .68)); bar(m, .07, .10, 1.02, 1.16, 11.0, 11.3, 'paint', (.10, .10, .11)); [tube(m, [(.09, y, 9.35), (.19, y, 9.35)], .05, 'metal', 8, True, (.30, .27, .22)) for y in (.45, .72)]
def tony(m):
    W = (.80, .79, .76)
    for c in C: [lettering(m, 'tony miranda', c, z + .06, 1.0, .803, 'Arial.ttf', W, 1.05) for z in (20.12, 24.30)]
    lettering(m, 'tony miranda', C[0], 12.14, 1.45, 1.056, 'Arial.ttf', W, 1.05)
def miu(m): [lettering(m, 'MIU MIU', c - .04, 16.14, .62, .303, 'Arial Rounded Bold.ttf', GOLD, 1.05, 'metal') for c in C]; [lettering(m, 'MIU MIU', c, 11.835, .56, .103, 'Arial Rounded Bold.ttf', GOLD, 1.05, 'metal') for c in C[1:]]
def stains(m):
    runs(m, .014, .62, E - .62, 21.2, 1.0); runs(m, .014, .95, E - .8, 17.16, .8); runs(m, .014, .62, E - .62, 28.24, 1.1); runs(m, .076, 0, .95, 12.9, 1.8); runs(m, .076, E - .8, E, 12.9, 1.6); runs(m, .026, .95, E - .8, 12.6, .55); runs(m, .034, .62, E - .62, 22.9, .5); runs(m, .30 + .004, 0, E, 21.5, .11); runs(m, .645, 0, E, 17.74, .16); runs(m, .925, 0, E, 25.17, .12); runs(m, .565, 0, E, 28.53, .14)
    for c in C: [runs(m, .062, c + s * .82 - .14, c + s * .82 + .14, z, h) for s in (-1, 1) for z, h in ((23.26, .9), (16.8, .9), (23.26, 1.3))]; runs(m, .404, c - 1.15, c + 1.15, 13.17, .13); runs(m, .026, c - 1.1, c + 1.1, 12.96, .3)
    for a, b in ((0, .6), (E - .6, E)): [runs(m, .066, a, b, z, 1.2) for z in (28.2, 24.95, 21.15, 17.1)]

PARTS = dict(walls=[walls], windows=[windows], ledges=[ledges], rails=[rails], shops=[shops], awnings=[awnings], roof=[roof], pipes=[pipes], runs=[stains]); FARPARTS = dict(far=[walls, windows, ledges, rails, shops, awnings, roof]); BRANDS = dict(tony_miranda=[tony], miu_miu=[miu])
CAMS = dict(front=((27., 7., 11.), (0, 7.2, 19.8), 24), close=((8., -.5, 10.6), (0, 3.6, 13.6), 22), street=((13., 22., 10.6), (0, 6., 18.5), 22), roofs=((45., -30., 42.), (-3., 7., 27.), 36))
PHOTOS = dict(photo=(13.721, -21.586, 11.804, .795, .240, .016, 1471.281, 1280, 1707)); BLOCKS = [(-6.2, -.1, -9.3, -.02, 6, 26., (.19, .02, .03)), (-14, -.1, E + .02, E + 12.4, 6, 32.6, (.55, .54, .50))]
EYES = ((3., 3., 10.6), (3., 11., 10.6), (12., 7., 10.6), (14., -14., 10.6), (15., 24., 10.6), (27., 7., 11.), (45., -30., 42.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(.1, 14.2, 9.2, 33.))
