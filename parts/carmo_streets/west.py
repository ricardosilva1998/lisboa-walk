# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""West row of Rua do Carmo: the houses W1 and W2 and the roof walk on the arcade house W3 -> west.blend, west.glb (tex/west_*). The shops of W2 and all of W3 below the roof: w3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/carmo_streets/west.py [-- quick]      then west_look.py for pictures
Heights and windows from photo 1 laid flat on the fronts, W1 level with house Y of parts/west beside it; roofs, gable and roof walk from photos 43 and 149. Tools and picture maker of the east row (east.py, east_out.py), import only. Frame: o out of the wall, u from the uphill end down along the front, z up."""
import math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE.parent / 'buildings'), str(HERE)]
import bpy, numpy as np
import east as E, east_out as X, elements as el, tex
from mesh import Mesh, box, prism, run, tube, wall, strip
from west_plan import DOOR, SHOP_A, SHOP_B
from slim import slim
QUICK = 'quick' in sys.argv
E.H.update(W1=dict(zs=4.55, top=18.75, plaster='dfba60', stone='c4bdb2', base='b5aea2'), W2=dict(zs=5.05, top=19.2, plaster='d3d5c8', stone='c6c0b4', base='c9c4b9'))
win, balcony, block = E.win, E.balcony, E.House.block
GREY, PALEB = (.42, .42, .40), (.40, .40, .37)

def frame(h, u0, u1, top, t, proud=.05):      # stone frame of a hole whose joinery stands in w3.glb
    lo = min(h.g(u0), h.g(u1)) - .9; h.holes.append((u0, u1, lo, top)); [h.block(-.12, proud, a, b, lo, top) for a, b in ((u0 - t, u0), (u1, u1 + t))]; h.block(-.12, proud, u0 - t, u1 + t, top, min(h.zs, top + t * 1.15)); h.ops += [('soot', u0 - t, u1 + t, top, .3, .4), ('rise', u0 - t, u1 + t, lo + .9, .4, .7)]
def plinth(h, height, proud=.045):      # stones that step with the street, between the doors
    ed = sorted([0, h.ln, *[v for q in h.holes for v in (q[0] - .2, q[1] + .2) if q[2] < h.g(q[0])]])
    for a, b in zip(ed[::2], ed[1::2]):
        if b - a < .12: continue
        n = max(1, round((b - a) / 1.7)); s = np.linspace(a, b, n + 1); [h.block(0, proud, c + .002, d - .002, min(h.g(c), h.g(d)) - .9, max(h.g(c), h.g(d)) + height, rgb=h.base) for c, d in zip(s, s[1:])]
    for u in np.arange(0, h.ln, 1.5): h.ops.append(('rise', u, min(h.ln, u + 1.52), h.g(min(h.ln, u + .75)) - .05, .38, .8))
def quoin(h, a, b, z0, z1, step, side):      # corner stones, long and short
    z, i = z0, 0
    while z < z1 - .05: e = min(z1, z + .52); d = step * (i % 2); h.block(0, .055, a + (d if side < 0 else 0), b - (d if side > 0 else 0), z, e - .012, rgb=['c9c3b8', 'beb7ab', 'c5beb0'][i % 3]); z = e; i += 1
def vent(h, u, z, w=.24, d=.18): box(h.air, 0, .012, u, u + w, z, z + d, 'grey', .003, True); [box(h.air, .012, .02, u + .02, u + w - .02, z + .03 + k * .035, z + .042 + k * .035, 'iron') for k in range(int((d - .04) / .035))]
def meter(h, u, z, w, d, tint=PALEB): box(h.air, 0, .05, u, u + w, z, z + d, 'tint', .008, True, tint); box(h.air, .05, .056, u + .025, u + w - .025, z + .025, z + d - .025, 'tint', .003, True, tuple(1.12 * v for v in tint)); h.ops.append(('drip', u, u + w, z, .5, .7))

def inside(h):      # a hole painted as stone: its sides read that part of the picture
    for a, b, c, d in h.holes: h.ops.insert(0, ('stone', (a, b, c, d), h.stone))

def W1():
    h = E.House('W1'); U = (1.38, 4.13, 6.88)
    # street level (photo 1): poster window, white double door, door 97 with cut corners; all in broad pale frames
    E.opening(h, .72, 2.05, 3.72, 'x', sill=.62, t=.26, frame='green'); E.SHOPS.clear(); a, b, z0, z1 = .74, 2.03, h.g(1.4) + .6, 3.72
    box(h.air, -.40, -.38, a, b, z0, z1, 'tint', tint=(.70, .66, .55)); [box(h.air, -.38, -.378, *q, 'tint', tint=c) for q, c in (((a + .1, b - .1, z0 + .45, z1 - .55), (.045, .075, .13)), ((a + .1, b - .1, z0 + .45, z0 + 1.0), (.42, .16, .05)))]
    c = Mesh(); y, z = 1.38, z0 + 1.22; prism(c, [(y + .26 * math.cos(v), z + .26 * math.sin(v)) for v in np.arange(20) * math.tau / 20], -.378, -.374, 'tint'); c.t = [(.80, .62, .28)] * len(c.v); h.air.join(c)      # invented bill for an evening of fado: a moon over red ground
    E.word(h, 'sign_fado', 'NOITE DE FADO', y, z0 + .66, .145, -.374, (.85, .80, .66)); E.word(h, 'sign_fado', 'TODAS AS SEXTAS', y, z0 + .2, .085, -.374, (.10, .09, .08))
    n = len(h.m.v); E.opening(h, 3.38, 4.88, 3.72, 'metal', t=.24); h.m.t[n:] = [tuple(min(.74, v * k) for v, k in zip(t, (1.62, 1.72, 1.95))) if abs(t[0] - t[2]) > .05 else t for t in h.m.t[n:]]; box(h.air, -.2, -.12, 3.4, 4.86, 3.60, 3.72, 'green')
    E.opening(h, 6.22, 7.54, 3.78, 'door', 'cut', t=.26, proud=.055)
    wall(h.m, 0, h.ln, min(h.z) - .9, h.zs, h.holes, 'wall', 3.); plinth(h, .30)
    for i, u in enumerate(U):
        win(h, u, 4.88, 7.6, 1.12); balcony(h, u - 1.31, u + 1.31, 4.86, 'lace', .60, th=.27); win(h, u, 9.5, 11.5, 1.12); win(h, u, 13.2, 15.0, 1.12, .20); win(h, u, 17.0, 18.5, 1.05, t=.15, rows=2)
    for u in (U[0], U[2]): balcony(h, u - .85, u + .85, 16.98, 'bars', .42, th=.16)
    E.upper(h)      # after the windows, whose holes it leaves open
    E.strings(h, 8.45, .20, .045); block(h, 0, .06, 0, .44, .1, 16.0, course=(.62, 1.1), rgb='c9c3b8'); el.cornice(h, 0, h.ln, 16.3, .42, .34, rgb='c6bfb2'); run(h.m, [(0, 18.62), (.05, 18.65), (.12, 18.74), (.12, 18.82), (0, 18.84)], 0, h.ln, 'stone', step=4)
    meter(h, 5.28, 1.62, .36, .46); meter(h, 7.98, 1.40, .24, .34); vent(h, 2.62, 3.95); vent(h, 5.4, 3.3, .2, .15); box(h.air, 0, .12, 5.2, 5.42, 3.92, 4.12, 'iron', .01, True); box(h.air, .06, .14, .1, .3, 3.95, 4.2, 'grey', .01, True)
    E.lantern(h, .22, 8.6); E.ac(h, .43, 5.55); E.pipe(h, .54, h.g(.5), 16.1)
    E.cable(h, [(0, 8.30), (2.6, 8.24), (5.5, 8.31), (h.ln, 8.26)], .012); E.cable(h, [(0, 8.38), (3.4, 8.33), (h.ln, 8.36)]); E.cable(h, [(5.35, 4.1), (5.38, 5.9), (5.42, 8.3)]); E.cable(h, [(.62, 8.3), (.66, 12.4), (.62, 16.0)]); E.cable(h, [(2.7, 4.3), (4.5, 4.36), (6., 4.28), (h.ln, 4.33)])
    P = [(.36, 18.86), (-5.6, 21.6)]; E.tiles(h.m, P, lambda i: 0, lambda i: h.ln, .2); E.ridge(h.m, (-5.6, 0, 21.65), (-5.6, h.ln, 21.65)); E.back(h, P, 11., 19.2); E.dormer(h, 4.13, -.95, 19.35, 1.3, 1.35, 2.9)
    for u0, u1, z, l, k in ((0, h.ln, 15.9, 1.8, .7), (0, h.ln, 8.45, 1.2, .8), (0, h.ln, 4.6, .9, .9), (0, 2.6, 4.6, 1.6, .9), (5.0, 7.6, 12.9, 1.6, .5)): h.ops += [('drip', u0, u1, z, l, k), ('soot', u0, u1, z, l * .35, k * .5)]
    inside(h)
    return h
def W2():
    h = E.House('W2'); U = (1.63, 4.38, 7.13, 9.88)
    for q, t in ((SHOP_A, .22), (DOOR, .24), (SHOP_B, .16)): frame(h, *q, t)
    wall(h.m, 0, h.ln, min(h.z) - .9, h.zs, h.holes, 'stone', 3.); h.ops.insert(0, ('stone', (0, h.ln, min(h.z) - .9, h.zs), h.base, (.78, 1.35))); plinth(h, .34, .06)
    for i, u in enumerate(U):
        win(h, u, 5.42, 8.15, 1.12, frame='white'); balcony(h, u - 1.3, u + 1.3, 5.40, 'lace', .62, th=.30); win(h, u, 10.1, 12.0, 1.12, frame='white'); win(h, u, 14.0, 15.9, 1.12, .20, frame='white'); win(h, u, 17.04, 19.0, 1.08, t=.15, frame='white', rows=3)
    E.upper(h)      # after the windows, whose holes it leaves open
    E.strings(h, 8.80, .22, .05); balcony(h, .1, h.ln - .1, 17.0, 'lace', .70, th=.36); [E.hook(h, u, 17.7) for u in (3.0, 5.75, 8.5)]
    quoin(h, h.ln - .95, h.ln, 5.1, 16.5, .24, -1); quoin(h, 0, .62, 5.1, 16.5, .18, 1); el.cornice(h, 0, h.ln, 19.5, .38, .36, rgb='b9b4a9')
    E.cable(h, [(0, 8.62), (3, 8.55), (6, 8.63), (9, 8.52), (h.ln, 8.6)], .016); E.cable(h, [(0, 8.5), (4.4, 8.43), (8.6, 8.5), (h.ln, 8.42)]); E.cable(h, [(5.8, 8.5), (5.84, 11.), (5.7, 14.2), (5.8, 16.6)], .011); E.cable(h, [(6.0, 8.6), (6.1, 7.2), (5.95, 5.0), (5.9, 4.8)]); E.pipe(h, 3.02, 5.15, 16.6); E.ac(h, 8.52, 5.7); E.ac(h, 3.1, 12.8)
    meter(h, 4.28, 2.95, .24, .4, GREY); meter(h, 11.12, 2.6, .34, .5)
    P = [(.38, 19.54), (-5.8, 22.4)]; E.tiles(h.m, P, lambda i: 0, lambda i: h.ln, .5); E.ridge(h.m, (-5.8, 0, 22.45), (-5.8, h.ln, 22.45)); E.back(h, P, 11.5, 19.7); [E.dormer(h, u, -.75, 20.0, 1.45, 1.55, 3.3, rise=.6) for u in (3.0, 8.75)]
    # gable over the roof walk: cream party wall above the tiles, a flat white block by the street (43, 149)
    g = [(0, 16.8), (-11.5, 16.8), (-11.5, 19.95), (-5.8, 22.72), (0, 20.0)]; m = h.m; k = len(g); V = [(o, -.03, z) for o, z in g] + [(o, .22, z) for o, z in g]; top = lambda o: np.interp(o, (-11.5, -5.8, 0), (19.95, 22.72, 20.0)); UV = [(o / 8, 0 if z < 17 else 1) for o, z in g]; m.add(V, [list(range(k))[::-1], list(range(k, 2 * k))], 'render', tint=(.78, .70, .54), uv=UV * 2); m.add(V, [[i, i + k, (i + 1) % k + k, (i + 1) % k][::-1] for i in range(k)], 'tint', tint=(.62, .55, .40))
    for a, b in ((-11.5, -5.8), (-5.8, 0)): q = [(a, -.10, top(a) - .02), (b, -.10, top(b) - .02), (b, .29, top(b) - .02), (a, .29, top(a) - .02)]; q += [(o, y, z + .09) for o, y, z in q]; m.add(q, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7]], 'tint', tint=(.46, .44, .40))      # stone coping
    box(m, -1.35, .02, -.05, .5, 19.3, 21.05, 'tint', .02, True, (.70, .69, .65)); box(m, -8.9, -7.9, -.02, .55, 20.4, 23.4, 'tint', .02, True, (.60, .56, .47))
    for u0, u1, z, l, k in ((0, h.ln, 16.6, 2.4, 1.), (0, h.ln, 13.6, 1.4, .6), (0, h.ln, 8.8, 1.6, 1.), (0, h.ln, 5.1, 1.2, 1.1), (6, h.ln, 16.2, 4.5, .7), (0, 2.6, 12.5, 4., .7)): h.ops += [('drip', u0, u1, z, l, k * .55), ('soot', u0, u1, z, l * .4, k * .35)]
    inside(h)
    return h

L = 45.84; Z = 17.70; RAMP = ((5.84, Z), (40.3, 20.3)); LAND = [(-6.2, 40.3), (-6.2, L), (-10.86, L), (-9.82, 43.55), (-8.95, 41.76), (-8.29, 40.39)]      # o, u of the landing, whose outer edge is the terrace of the Carmo church
def garden(w2):
    """Roof walk on the arcade: paving, worn lawn between two kerbed paths, stone boxes, ramp to the church terrace (43, 149)"""
    h = E.House('W2'); h.k, h.key, h.ln = 'G', 'W2', L; h.a = w2.a - w2.t * L; m = h.m
    def flat(mt, pts, size):      # looks up; picture laid on in metres
        n = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0])); pts = pts if n[2] > 0 else pts[::-1]; m.add(pts, [list(range(len(pts)))], mt, uv=[(p[1] / size, p[0] / size) for p in pts])
    q = lambda o0, o1, u0, u1, z: [(o0, u0, z), (o0, u1, z), (o1, u1, z), (o1, u0, z)]; S = (.52, .50, .46)
    flat('pave', q(-.35, -2.0, 0, L, Z), 6.1); m.add([(-2., 2.2, Z + .05), (-2., L - 2.2, Z + .05), (-4.6, L - 2.2, Z + .05), (-4.6, 2.2, Z + .05)], [[0, 1, 2, 3]], 'lawn', uv=[(0, 0), (0, (L - 4.4) / 5.2), (1, (L - 4.4) / 5.2), (1, 0)]); [flat('pave', q(-2.0, -4.6, a, b, Z), 6.1) for a, b in ((0, 2.2), (L - 2.2, L))]; flat('pave', q(-4.6, -6.2, 0, L, Z), 6.1); flat('pave', q(-6.2, -8.35, 0, RAMP[0][0], Z), 6.1)
    for o in (-2.0, -4.6): box(m, o - .07, o + .07, 2.13, L - 2.13, Z - .02, Z + .10, 'tint', .01, tint=S)
    for u in (2.2, L - 2.2): box(m, -4.53, -2.07, u - .07, u + .07, Z - .02, Z + .10, 'tint', .01, tint=S)
    for u in (1.1, L - 1.3): box(m, -4.3, -2.3, u - .28, u + .28, Z, Z + .46, 'tint', .02, tint=(.66, .65, .61))
    (u0, z0), (u1, z1) = RAMP; flat('pave', [(-6.2, u0, z0), (-6.2, u1, z1), (-8.29, u1, z1), (-8.29, u0, z0)], 6.1); flat('pave', [(o, u, z1) for o, u in LAND], 6.1)
    white = (.68, .66, .61); m.add([(-6.2, u0, Z), (-6.2, L, Z), (-6.2, L, z1), (-6.2, u1, z1)], [[0, 1, 2, 3]], 'render', tint=(.84, .81, .74), uv=[(0, .85), (5, 0), (5, 1), (4.3, 1)]); m.add([(-8.3, 0, Z), (-8.3, u1, Z), (-8.3, u1, z1 + .2), (-8.3, 0, z1 + .2)], [[0, 1, 2, 3]], 'render', tint=(.74, .68, .57), uv=[(0, 0), (u1 / 8, 0), (u1 / 8, 1), (0, 1)])
    box(m, -8.42, -8.20, 0, u1, z1 + .2, z1 + .28, 'tint', .012, True, tint=(.46, .44, .40))      # coping
    def bars(o, a, b, za, zb):      # plain railing, straight or climbing
        [tube(h.air, [(o, a, za + z), (o, b, zb + z)], .018 if z > .5 else .011, 'iron', 4) for z in (1.0, .08)]; k = np.linspace(0, 1, max(2, round((b - a) / .18) + 1)); [tube(h.air, [(o, a + (b - a) * t, za + (zb - za) * t), (o, a + (b - a) * t, za + (zb - za) * t + 1)], .018 if i % 12 == 0 else .008, 'iron', 3) for i, t in enumerate(k)]
    bars(-.60, 0, L, Z, Z); bars(-6.27, u0, u1, z0, z1)
    bars(-6.27, u1, L, z1, z1); box(m, -8.3, -.35, -.12, .12, Z, Z + 1.1, 'tint', .02, tint=white)      # end wall towards W4
    return h

# ------------------------------------------------ pictures
W_, HT_ = 2048, 2048; OLD = dict(W1=.5, W2=.55, W5=.3)
def layout(HS, up=100, st=171):
    X.W, X.HT, X.UP, X.ST = W_, HT_, up, st; x = 4; y = 4
    for h in HS: X.UPPER[h.k] = (x, 4, h.zs, h.top + .4 - h.zs); x += int(h.ln * up) + 5; z0 = min(h.z) - .9; X.STREET[h.k] = (4, y, z0, h.zs - z0); y += int((h.zs - z0) * st) + 6
    X.UPPER['G'], X.STREET['G'] = X.UPPER[HS[-1].k], X.STREET[HS[-1].k]; print('pictures end at', x, y, 'of', W_, HT_)
def paint(HS, SH, tag='west'):
    store = {}; tex.PH = HERE.parent / 'buildings/cache/ph'; tex.save = lambda a, n, q=0: store.__setitem__(n, np.asarray(a, 'f4')); P = {z: np.full((HT_, W_, 3), .5, 'f4') for z in ('up', 'st')}
    for i, h in enumerate(HS):
        for z, (x, y, z0, ht), k in (('up', X.UPPER[h.k], X.UP), ('st', X.STREET[h.k], X.ST)):
            w, hh = int(h.ln * k), int(ht * k); store.clear(); tex.facade('x', 0, h.ln, z0, z0 + ht, w, hh, h.plaster, h.ops, 60 + i); c = store['facade_x_c'][..., :3]; s = SH[h.k, z][:hh, :w]; s = np.pad(s, ((0, hh - s.shape[0]), (0, w - s.shape[1])), 'edge')
            old = OLD[h.k]; big, fine = tex.fbm(hh, w, 1.5, 1, 20 + i), tex.fbm(hh, w, 1.0, 8, 30 + i); c = c * (np.clip(s, .16, 1.06) ** .85)[..., None]; g = np.clip(.10 * big + .05 * fine, -.10, .45) * old; c = c * (1 - g[..., None] * np.array((.92, 1., 1.10)))
            c = c * (1 - (np.clip(.75 - s, 0, .5) * old)[..., None] * np.array((.35, .42, .5))); y1 = min(HT_, y + hh); x1 = min(W_, x + w); P[z][y:y1, x:x1] = c[:y1 - y, :x1 - x]; P[z][max(0, y - 3):y, x:x1] = c[0, :x1 - x]; P[z][y1:y1 + 3, x:x1] = c[y1 - y - 1, :x1 - x]
    for z, a in P.items(): X.save(a, f'{tag}_{z}', 74); print(z, 'mean', a.mean((0, 1)).round(3))
def grounds():
    """The lawn between its kerbs (2.6 m across, 5.2 m long, closes lengthwise): thin dry grass, worn to the soil along the paths (43, 149). The render of the roof walk's walls (8 m, top to foot): run-off below the coping, damp foot, mended places"""
    r = np.random.default_rng(12); n, k = 1024, 512; w = tex.fbm(n, n, 1.3, 2, 41)[:, :k]; f = tex.fbm(n, n, .7, 12, 42)[:, :k]; fade = np.clip(np.arange(n) / 120, 0, 1)[:, None]; w = w * fade + np.roll(w, n // 2, 0) * (1 - fade); f = f * fade + np.roll(f, n // 2, 0) * (1 - fade); x = np.linspace(0, 1, k)[None]
    im = bpy.data.images.load(str(HERE.parent / 'carmo/tex/grass_c.webp')); g = np.empty(len(im.pixels), 'f4'); im.pixels.foreach_get(g); g = g.reshape(im.size[1], im.size[0], -1)[..., :3]; g = g[(np.arange(n) * g.shape[0] * 2 // n) % g.shape[0]][:, (np.arange(k) * g.shape[1] // k) % g.shape[1]]; l = g.mean(-1, keepdims=True); l = l / l.mean()
    dry = np.clip(.45 + .32 * w + .12 * f, 0, 1)[..., None]; c = l ** .8 * (np.array((.40, .45, .24)) * (1 - dry) + np.array((.60, .56, .38)) * dry); edge = np.minimum(x, 1 - x) * 2.6; bare = np.clip((.30 + .16 * w + .07 * f - edge) / .16, 0, 1); spot = np.clip((w - 1.35) / .5, 0, .9); bare = np.maximum(bare, spot)[..., None]; c = c * (1 - bare) + np.array((.56, .49, .38)) * (1 + .10 * f)[..., None] * bare; X.save(c.astype('f4'), 'west_lawn', 78)
    y = np.linspace(0, 1, 512)[:, None]; n = 1024; b, f = tex.fbm(n, n, 1.4, 1, 51)[:512], tex.fbm(n, n, .8, 10, 52)[:512]; run_ = tex.fbm(n, n, 1.0, 14, 53)[:1]; long = np.clip(.55 + .3 * tex.fbm(n, n, 1.2, 4, 54)[:1], .1, 1.2); s = .92 + .035 * b + .025 * f; s = s * (1 - .42 * np.clip(run_ - .1, 0, 1.3) * np.clip(1 - (1 - y) / long, 0, 1) ** 1.3) * (1 - .30 * np.exp(-(1 - y) / .05)) * (1 - .34 * np.clip(1 - (y - .05 * b) / .24, 0, 1))
    for _ in range(7): a, q, u, v = r.uniform(40, 960), r.uniform(120, 420), r.uniform(20, 70), r.uniform(14, 46); d = np.maximum(abs(np.arange(n)[None] - a) - u, abs(np.arange(512)[:, None] - q) - v) + 5 * f; m = np.clip(.5 - d / 4, 0, 1); s = s * (1 - m) + m * r.uniform(.84, 1.0)
    e = np.minimum(np.arange(n), n - 1 - np.arange(n)) / 60; s = s * np.clip(e, 0, 1)[None] + s[:, :1] * (1 - np.clip(e, 0, 1))[None]; X.save((s[..., None] * np.array((1., .985, .955)) ** (1 + 2 * (1 - s[..., None]))).astype('f4'), 'west_render', 78)
def materials(tag='west'):
    pic = X.pic; X.pic = lambda nt, f, *a, **k: pic(nt, f.replace('east_', tag + '_') if isinstance(f, str) and f[5:].split('.')[0] in ('up', 'st') + (('rooms', 'goods') if tag != 'west' else ()) else f, *a, **k); M = {}
    try: M = X.materials()
    finally: X.pic = pic
    for n, m in M.items(): m.name = m.name.replace('east', 'west')
    M['lampglass'].name = 'west_lamp'; M['pane'].name = 'west_panes'      # the room pictures; the mirror pane of near.js stands 1 cm before them
    for n, f in (('lawn', 'west_lawn.webp'), ('pave', 'light_color.webp'), ('render', 'west_render.webp')): m, nt, b = X.material('west_' + n, .92); q = pic(nt, f).outputs[0]; X.tinted(nt, b, q) if n == 'render' else nt.links.new(q, b.inputs['Base Color']); n == 'pave' and X.bump(nt, b, 'light_normal.webp', 1., 'UVMap'); m.use_backface_culling = True; M[n] = m      # near.js lends west_pave the pavement's own pictures
    return M
def main(HS=None, tag='west', size=(100, 171), shops=()):
    G = [] if HS else None; HS = HS or [W1(), W2()]; G = [garden(HS[1])] if G is None else G; G and grounds(); layout(HS, *size); X.C = HERE / 'cache/west'; X.C.mkdir(parents=True, exist_ok=True); paint(HS, X.shades(HS, QUICK), tag)      # own cache folder: the east row may be built at the same moment
    if shops: save = X.save; X.save = lambda a, n, q: save(a, n.replace('east', tag), q); X.rooms(shops, QUICK); X.save = save
    X.empty(); M = materials(tag); parts = {k: [] for k in ('wall', 'iron', 'joinery', 'paint', 'roof', 'garden', 'render')}
    for h in HS + G:
        for k in (h.m, h.air):
            for n, m in k.split(lambda mt, c: 'wall' if mt in ('stone', 'wall') else 'garden' if mt in ('lawn', 'pave') else 'render' if mt == 'render' else 'roof' if mt == 'clay' else 'paint' if mt.startswith('tint') else 'iron' if mt.startswith('iron') else 'joinery').items(): parts[n].append((h, m))
    B = lambda n, q, *a, **k: X.build(n.replace('west', tag), q, *a, **k) if any(m.f for _, m in q) else None; B('west_wall', parts['wall'], M, light=True, col=False); B('west_iron', parts['iron'], M, uvs=False, col=False); B('west_joinery', parts['joinery'], M, uvs=False, col=False); B('west_paint', parts['paint'], M, uvs=False); B('west_roof', parts['roof'], M); B('west_garden', parts['garden'], M, col=False); B('west_render', parts['render'], M)
    for h in HS: h.glass.m = ['pane'] * len(h.glass.m)
    front = []
    for h in HS: k = Mesh(); k.join(h.glass, (.010, 0, 0)); k.m = ['glass'] * len(k.m); front.append((h, k))
    B('west_panes', [(h, h.glass) for h in HS], M, col=False); B('west_glass', front + [(h, h.shop) for h in HS if h.shop.f], M, uvs=False, col=False)
    if shops: B('west_rooms', X.boxes(shops), M, col=False)
    for h in HS: [B(n, [(h, m)], M, uvs=False) for n, m in h.sign.items()]
    s = bpy.context.scene
    for o in s.objects: o.data.set_sharp_from_angle(angle=math.radians(40)) if o.name in (tag + '_iron', tag + '_roof') else None
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'{tag}.blend'), compress=True); bpy.ops.export_scene.gltf(filepath=str(HERE / f'{tag}.glb'), export_format='GLB', export_yup=True, export_image_format='WEBP', export_image_quality=80, export_vertex_color='MATERIAL', export_tangents=False)
    slim(HERE / f'{tag}.glb'); t = {}
    for o in s.objects: o.data.calc_loop_triangles(); t[o.name] = len(o.data.loop_triangles)
    print('TRIANGLES', t, 'sum', sum(t.values()), round((HERE / f'{tag}.glb').stat().st_size / 1e6, 2), 'MB')
if __name__ == '__main__': main()
