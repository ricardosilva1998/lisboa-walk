# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""West facade of Rossio, y -76.5 to -28. blender -b --factory-startup -P parts/buildings/build.py [-- --noexport] [--trial]    (--trial writes part.blend, part.glb and tex/ to cache/trial/buildings/ and leaves the real files alone)
Units, south to north: C cream house, N Cafe Nicola house, M Hotel Metropole (pediment), R start of the next house.
Bay positions and heights were solved from photos 298, 123 and 111 (camera fit on the map's plot edges)."""
import hashlib, inspect, math, pathlib, sys, time, types, bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import tex; import mats; from mats import materials, autouv, THIN; from mesh import *; from elements import *; import fronts, hill, nicola, public, roomlight
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
TERRACE = False                                         # chairs, tables, parasols and menu stands come from parts/props (23 December)
X = -46.7; F1, F4 = 4.66, 15.92                         # facade plane; first and fourth floor slab tops, shared by the row
BAYS = {'C': [-74.41, -71.76, -69.10], 'N': [-66.49, -63.83, -61.16, -57.17, -54.30, -51.51], 'M': [-48.55, -44.91, -43.03, -39.86, -37.93, -34.37], 'R': [-30.75]}

B = {}                                                  # painted sheets: name -> its y and z range
OUT = HERE / 'cache/trial/buildings' if '--trial' in ARGS else HERE; TEX = OUT / 'tex'

# ---------------------------------------------------------------- the four houses
def upper_floors(b, key, floors):
    """Two plain floors every house in the row shares: square-headed, then segmental-arched."""
    for y in BAYS[key]:
        if 2 in floors: window(b, y, 9.47, 11.44, 1.14, rows=2)
        if 3 in floors: window(b, y, 13.16, 14.97, 1.14, .20, rows=2, trans=.38)

def house_N():
    y0, y1 = -67.8, -50.3; b = B['N'] = Building('N', y0, y1, 20.3); pc = -59.17
    pilaster(b, pc, 1.22, F1, 15.0); pilaster(b, pc, 1.22, F4, 18.2)
    for y, w in zip([-66.40, -63.86, -61.36, -56.95, -54.30, -51.57], [1.71, 1.71, 1.71, 1.79, 2.05, 1.79]):     # tall first-floor French windows, green frames; not under the bays above
        window(b, y, F1, 7.62, w, surround='plain', t=.22, sill=False, leaves=3, rows=3, trans=.24, panel=.5)
        b.block(0, .06, y - w / 2 - .46, y + w / 2 + .46, 7.9, 8.12, .01, STONE)
    for p in (-65.13, -62.61, -55.60, -52.93): b.block(0, .075, p - .13, p + .13, F1, 7.40, .012, GREYP); b.block(0, .10, p - .16, p + .16, 7.40, 7.47, .01, STONE); b.block(0, .13, p - .19, p + .19, 7.47, 7.62, .02, STONE); ball(b.m, (.08, p, 7.28), (.03, .06, .07), 'stone', 8, 5, (.85, .82, .78))
    upper_floors(b, 'N', (2, 3)); b.ops += []; run(b.m, [(0, 8.12), (.05, 8.12), (.09, 8.2), (.13, 8.24), (.13, 8.29), (0, 8.31)], y0, y1, b.fac); b.ops.append(('stone', (y0, y1, 8.12, 8.31), STONE, (.5, 1.7))); b.dirt('drip', y0, y1, 8.12, .7, .4); b.dirt('drip', y0, y1, 8.4, .1, .4)
    for y in BAYS['N']:
        window(b, y, F4, 18.24, 1.08, sill=False, rows=3, trans=.2, panel=.32)
        for s in (-1, 1): corbel(b, y + s * .82, 15.68)
        hy = y + 1.35; tube(b.iron, [(1.0, hy, F4 + 1), (1.0, hy, F4 + 1.75), (.98, hy + .06, F4 + 1.95), (.95, hy + .16, F4 + 2.0), (.92, hy + .24, F4 + 1.9)], .012, 'iron', 4)
    p = slab(b, y0 + .02, y1, F4, .24, .88); railing(b.iron, p, F4, 1.0, 'lace', 'greeniron', .125)
    b.dirt('drip', y0, y1, 15.6, 1.6, .28); p = slab(b, y0 + .02, y1, F1, .28, 1.5, rgb=PALE, drip=.3); railing(b.iron, p, F1, .93, 'turned', 'greeniron', .235)
    cornice(b, y0, y1, 18.86, .36, .34); g = []
    for a, c in ((y0, pc - .6), (pc + .6, y1)): w = (c - a - 4 * .42) / 3; g += [(a + .42 + i * (w + .42), a + .42 + i * (w + .42) + w) for i in range(3)]
    balustrade(b, y0, y1, 18.86, 1.42, g, base=.52); wall(b.m, y0, y1, F1 - .3, 19.0, b.holes, b.fac)
    tile_roof(b.m, y0 + .1, y1, -1.0, 19.35, -4.8, 22.95, .1, .26, .58, ends=False)
    for y in (-65.5, -60.3, -56.7, -51.65): dormer(b, y, 20.62, 1.26, 1.80, -1.95, 2.9)      # fitted on photos 123 and 180 together (about 1.5 px)
    box(b.m, -9, -.24, y0, y0 + .12, 15.5, 19.4, 'plaster', tint=(.86, .84, .8)); prism(b.m, [(0, 0)] * 3, 0, 0, 'plaster') if 0 else None
    back_roof(b, y0, y1, [(-4.8, 22.95), (-9.3, 21.75), (-13.5, 21.9), (-17.4, 22.75), (-20.5, 21.5)], [(-.24, 19.4), (-.9, 19.5)], 19.3, (y0,), (.84, .82, .78))      # no chimneys on this ridge in 123 or 180
    drainpipe(b.m, y1 - .13, F1, 18.8); cable(b.m, [(y0, 8.4), (-64, 8.36), (-59.9, 8.4), (-55.7, 8.36), (y1, 8.42)]); cable(b.m, [(-59.8, 8.4), (-59.82, 12.6), (-59.78, 15.4)], 0)
    text(b.m, 'NESTA CASA VIVEU\nEÇA DE QUEIROZ', pc, 7.35, .1, .125, 'rubber', 'Times New Roman.ttf'); b.block(.09, .12, pc - .42, pc + .42, 7.0, 7.6, .006, 'ddd9cf'); return b

def back_roof(b, y0, y1, ridge, front, z0, ends, tint):
    """Plain tiled slopes behind the front ridge and the end walls under them. ridge, front: (o, z) from the street inwards, heights from the laser scan (tools/height.py)."""
    for (o0, za), (o1, zb) in zip(ridge, ridge[1:]): b.m.add([(o1, y0, zb), (o0, y0, za), (o0, y1, za), (o1, y1, zb)], [[0, 1, 2, 3]], 'clay', tint=(.72, .66, .62))
    side = [(front[0][0], z0), *front, *ridge, (ridge[-1][0], z0)]
    for y in ends: b.m.add([(o, y, z) for o, z in side], [list(range(len(side)))[::1 if y == y0 else -1]], 'plaster', tint=tint)

def house_C():
    y0, y1 = -76.5, -67.8; b = B['C'] = Building('C', y0, y1, 16.2)
    for y in BAYS['C']:
        window(b, y, F1 + .1, 7.35, 1.16, sill=False, rows=3, trans=.22, panel=.45); p = slab(b, y - .98, y + .98, F1 + .1, .2, .62); railing(b.iron, p, F1 + .1, .98)
    upper_floors(b, 'C', (2, 3)); pilaster(b, y0 + .34, .68, F1, 14.95, .06); pilaster(b, y1 - .2, .4, F1, 14.95, .05); cornice(b, y0, y1, 15.82, .62, .5)
    wall(b.m, y0, y1, F1 - .3, 15.4, b.holes, b.fac); tile_roof(b.m, y0 - .05, y1, .42, 15.84, -1.5, 18.0, .55, ends=False); tile_roof(b.m, y0 - .05, y1, -1.5, 18.0, -5.2, 19.6, .55, ends=False)
    for y, w, h in ((-74.6, .95, 1.25), (-71.75, 1.5, 1.75), (-69.2, 1.05, 1.5)): dormer(b, y, 16.25, w, h, -.35, 2.4, False, 'plaster')
    tile_roof(b.m, -72.65, -70.85, -.1, 18.05, -1.6, 18.55, .4, .2, .32, ends=False)
    back_roof(b, y0, y1, [(-5.2, 19.6), (-8, 19.25), (-11.2, 21.85), (-15, 19.9)], [(0, 15.8), (-1.5, 18)], 0, (y0,), (.88, .84, .76))
    chimney(b.m, -3.4, -73.3, 18.5, 20.6); ac_unit(b.m, -73.1, 8.55); drainpipe(b.m, y1 - .08, F1, 15.3, .08); cable(b.m, [(y0, 8.5), (-73, 8.3), (-69.9, 8.3), (y1, 8.4)]); cable(b.m, [(-73.1, 8.5), (-73.05, 12.2)], 0)
    run(b.m, [(0, 8.05), (.05, 8.05), (.08, 8.14), (0, 8.18)], y0, y1, b.fac); b.ops.append(('stone', (y0, y1, 8.05, 8.18), STONE)); b.dirt('drip', y0, y1, 8.05, .7, .4); return b

def putti():
    """Two chubby children in belted tunics holding up a deep bowl hung with a garland, a horn of fruit between them (photo 003). Used three times.
    Bodies and heads are fused one by one, bowl, fruit and leaves stay separate shapes: where they meet the edge is sharp and dark, as in carved stone."""
    out, q, Z0 = Mesh(), random.Random(4), .10; V3 = lambda p: np.array(p, float)
    def fruit(c, r, n=8, k=1.0, squash=1.0):
        """Ball that is paler in front and on top than underneath, with its share of the group's shade."""
        i0 = len(out.v); ball(out, c, (r, r, r * squash), 'stone', n, max(4, n * 2 // 3)); v = (np.array(out.v[i0:]) - c) / r; f = k * np.clip(.62 + .26 * v[:, 0] + .24 * v[:, 2], .25, 1); out.t[i0:] = [(a, a * .985, a * .95) for a in f]
    def child(o, y, yaw, lean, k, legs, arms, look, nod, seed):
        """Pelvis over (o, y), turned by yaw (0 faces the square), spine leaning by lean, size k. legs: knee and ankle of each leg in the body's own frame (forward, left, up);
        arms: elbow, hand and the way the fingers point, in the group's frame, right arm first; look, nod: how the head is turned and tipped."""
        m = Mesh(); B_ = lambda c, r, n=10, m=m: ball(m, c, r if isinstance(r, tuple) else (r, r, r), 'stone', n, max(5, n * 2 // 3))
        def limb(pts, r, n=12):
            P = V3(pts); t = np.linspace(0, len(P) - 1, n * (len(P) - 1) + 1); [B_(tuple(np.interp(j, range(len(P)), P[:, a]) for a in range(3)), float(np.interp(j, range(len(P)), np.broadcast_to(r, len(P)))), 9) for j in t]
        c, s = math.cos(yaw), math.sin(yaw); F = lambda a, b, z: (o + k * (a * c - b * s), y + k * (a * s + b * c) + lean * k * (z - .45), Z0 + k * z); R = lambda *r: tuple(k * x for x in r); g = random.Random(seed); hem = .235
        limb([F(0, 0, .86), F(.02, 0, 1.0)], (k * .064, k * .054), 6); limb([F(0, -.12, .885), F(0, .12, .885)], k * .060, 6)
        rings = []                          # tunic from the chest to below the knees: round folds with sharp valleys between them, bloused over a belt
        for z, r in ((hem + .001, .003), (hem, .218), (hem + .02, .222), (.32, .206), (.42, .188), (.55, .178), (.66, .172), (.715, .150), (.745, .150), (.775, .174), (.82, .168), (.88, .142), (.925, .095), (.945, .003)):
            A = .17 * max(0, (.69 - z) / .455) ** .8 + (.05 if .76 < z < .87 else 0); fold = lambda w: 1.6 * abs(math.sin(4.5 * w + seed + .9 * z)) ** .75 - 1; rings.append([F(.01 + r * (1 + A * fold(w)) * math.cos(w), r * (1 + A * fold(w)) * math.sin(w), z) for w in np.arange(63) * math.tau / 63])
        for a, b in zip(rings, rings[1:]): strip(m, a + a[:1], b + b[:1], 'stone')
        [B_(F(.01 + .156 * math.cos(w), .156 * math.sin(w), .730), k * .019, 7) for w in np.arange(26) * math.tau / 26]; B_(F(.165, .06, .73), k * .034, 8); limb([F(.17, .06, .72), F(.205, .085, .60), F(.20, .075, .50)], (k * .022, k * .022, k * .016), 6)      # cord with a knot
        for b, (knee, ankle) in zip((-1, 1), legs):
            K, A = F(*knee), F(*ankle); limb([F(0, b * .07, .44), K], (k * .085, k * .062), 8); limb([K, V3(K) * .45 + V3(A) * .55, A], (k * .060, k * .058, k * .040), 7); w = yaw + b * .3; toe = lambda d, e=0, z=.026: (A[0] + k * (d * math.cos(w) - e * math.sin(w)), A[1] + k * (d * math.sin(w) + e * math.cos(w)), Z0 + k * z)
            limb([toe(-.02, 0, .035), toe(.085)], (k * .040, k * .036), 5); [B_(toe(.128 - .008 * abs(e), e * .015, .020), k * .0125, 6) for e in (-2, -1, 0, 1, 2)]
        for b, (el, hand, up) in zip((-1, 1), arms):
            sh = V3(F(0, b * .135, .885)); el, hand, up = V3(el), V3(hand), V3(up) / np.linalg.norm(up); d = (el - sh) / np.linalg.norm(el - sh); limb([sh, sh + d * k * .115], (k * .070, k * .078), 6); limb([sh, el], (k * .056, k * .048), 8); limb([el, el * .6 + hand * .4, hand], (k * .050, k * .049, k * .031), 7)      # sleeve, then a round bare arm
            e = np.cross(up, (1, 0, 0)); e /= np.linalg.norm(e); B_(tuple(hand + up * k * .035), R(.024, .040, .040), 9); [limb([hand + up * k * .05 + e * k * j * .019, hand + up * k * (.118 - .008 * abs(j - .3)) + e * k * j * .026 + V3((.008, 0, 0))], (k * .0145, k * .011), 4) for j in (-1.5, -.5, .5, 1.5)]; limb([hand + e * k * .03, hand + e * k * .068 + up * k * .045], (k * .015, k * .012), 4)
        body = fuse(m, .0095, 2600, .85, 1); out.join(body)
        h = Mesh(); H_ = lambda c, r, n=10: B_(c, r, n, h); hc = F(.025, 0, 1.105); ch, sh_ = math.cos(yaw + look), math.sin(yaw + look); H = lambda a, b, z: (hc[0] + k * (a * ch - b * sh_ + nod * z), hc[1] + k * (a * sh_ + b * ch), hc[2] + k * (z - nod * a))
        H_(H(-.014, 0, .020), R(.106, .104, .118), 16); [H_(H(-.004, b * .108, -.012), R(.022, .014, .030), 7) for b in (-1, 1)]      # skull and ears
        for i in range(46):                 # curls: short rolls that lie over each other, on the crown, the sides and the nape
            u, v = g.uniform(-math.pi, math.pi), g.uniform(-.45, 1.5)
            if abs(u) < 1.12 and v < .80: continue
            t = g.uniform(0, math.tau); [H_(H(-.012 + (.112 + .012 * math.sin(j)) * math.cos(v + .13 * j * math.sin(t)) * math.cos(u + .15 * j * math.cos(t)), (.110 + .012 * math.sin(j)) * math.cos(v + .13 * j * math.sin(t)) * math.sin(u + .15 * j * math.cos(t)), .022 + .124 * math.sin(v + .13 * j * math.sin(t))), k * r_, 6) for j, r_ in ((0, .024), (1, .030), (2, .026), (3, .016))]
        [H_(H(.088 - .02 * abs(b) / .06, b, .098 - .012 * j), k * .021, 7) for b in (-.06, -.025, .012, .05) for j in (0, 1)]
        out.join(fuse(h, .0070, 700, .95, 1))
        A_, E_ = np.meshgrid(np.radians(np.arange(-66, 67, 5.5)), np.radians(np.arange(-64, 50, 5))); bump = lambda a, e, sa, se, h_: h_ * np.exp(-((np.degrees(A_) - a) / sa) ** 2 - ((np.degrees(E_) - e) / se) ** 2)      # the face: one skin with its features drawn as heights (azimuth, elevation, two widths, height)
        big = bump(0, 38, 40, 22, .006) + bump(0, -50, 14, 10, .010) + sum(bump(b * 30, -20, 17, 15, .013) for b in (-1, 1)); fine = bump(0, -9, 7, 6.5, .025) + bump(0, 5, 6, 12, .008) + bump(0, -25, 11, 3.6, .009) + bump(0, -30, 13, 3.0, -.008) + bump(0, -35.5, 9, 4, .008) + bump(0, -42, 12, 4, -.005) + sum(bump(b * 21, 3, 11, 8, -.023) + bump(b * 21, 2, 7, 4.5, .013) + bump(b * 21, 15, 13, 4, .008) + bump(b * 7.5, -13, 4, 4, .008) for b in (-1, 1))
        d = np.stack([np.cos(E_) * np.cos(A_), np.cos(E_) * np.sin(A_), np.sin(E_)], -1); p = d * (.112, .103, .120) + d * (big + fine)[..., None]; t = np.clip(.93 + 34 * fine - .18 * np.clip(-d[..., 2], 0, 1), .38, 1.05); nr, nc = A_.shape
        out.add([H(x - .004, y_, z + .012) for x, y_, z in p.reshape(-1, 3)], [[r_ * nc + j, r_ * nc + j + 1, (r_ + 1) * nc + j + 1, (r_ + 1) * nc + j] for r_ in range(nr - 1) for j in range(nc - 1)], 'stone', True, [(k_, k_ * .985, k_ * .95) for k_ in t.ravel()])
    child(.33, -.37, .30, -.04, 1.0, (((.01, -.085, .27), (-.01, -.10, .05)), ((.10, .07, .28), (.03, .115, .05))), (((.32, -.60, 1.10), (.30, -.50, 1.38), (.1, .15, 1)), ((.52, -.13, 1.10), (.50, -.10, 1.36), (-.1, .12, 1))), -.15, .16, 3)      # stands square, both arms up to the bowl
    child(.31, .40, -.55, -.10, .93, (((.10, -.07, .28), (.07, -.09, .05)), ((-.02, .07, .27), (-.05, .10, .05))), (((.52, .13, 1.02), (.49, .16, 1.29), (-.1, -.1, 1)), ((.30, .62, 1.06), (.27, .52, 1.34), (0, -.2, 1))), .15, .12, 8)      # smaller, striding in from the right
    half = np.linspace(-1.75, 1.75, 25); prof = [(.02, 1.00), (.16, 1.04), (.30, 1.15), (.40, 1.30), (.465, 1.46), (.50, 1.60), (.515, 1.635), (.565, 1.65), (.585, 1.69), (.575, 1.735), (.53, 1.755), (.40, 1.745)]; tone = (.40, .42, .46, .50, .52, .50, .62, .95, 1, 1, .95, .7)      # deep bowl against the wall, black with soot under its rim
    for (r0, z0), (r1, z1), t0, t1 in zip(prof, prof[1:], tone, tone[1:]): strip(out, [(r0 * math.cos(w), r0 * math.sin(w), z0) for w in half], [(r1 * math.cos(w), r1 * math.sin(w), z1) for w in half], 'stone', True, [(t0, t0 * .98, t0 * .94)] * 25 + [(t1, t1 * .985, t1 * .95)] * 25)
    for i in range(17): w = -1.4 + 2.8 * i / 16; r = q.uniform(.30, .46); fruit((r * math.cos(w), r * math.sin(w), 1.77 + q.uniform(.0, .05)), q.uniform(.055, .10), 8)
    knots = [(.565 * math.cos(w), .565 * math.sin(w), 1.635) for w in (-1.45, -.72, 0, .72, 1.45)]      # swags of leaves under the rim, from knot to knot
    for j, (a, b) in enumerate(zip(knots, knots[1:])):
        p = []
        for i in range(13): u = i / 12; d = math.sin(math.pi * u); x, y = [a[n] + (b[n] - a[n]) * u for n in (0, 1)]; e = (.535 - .055 * d) / math.hypot(x, y); p.append((x * e, y * e, 1.625 - .15 * d))
        fronts.rope(out, p, [.022 + .022 * math.sin(math.pi * i / 12) for i in range(13)], 'stone', 20 + j, (.86, .85, .81), .062, .026)
    for kx, ky, kz in knots: fruit((kx * .98, ky * .98, kz - .005), .034, 7)
    spine = V3([(.30, .02, 1.20, .07), (.36, .02, 1.02, .145), (.39, .03, .80, .165), (.41, .035, .56, .145), (.42, .03, .36, .09), (.42, .03, .22, .03)]); tube(out, spine[:, :3], spine[:, 3] * .82, 'stone', 9, tint=(.30, .29, .27))      # horn of fruit: rows of grapes, apples and leaves (photo 003)
    row = lambda z: [float(np.interp(z, spine[::-1, 2], spine[::-1, a])) for a in (0, 1, 3)]
    for z, kind in ((1.16, 'l'), (1.12, 'g'), (1.065, 'g'), (1.01, 'g'), (.94, 'a'), (.86, 'l'), (.83, 'a'), (.75, 'l'), (.735, 'g'), (.68, 'g'), (.625, 'g'), (.56, 'a'), (.48, 'l'), (.45, 'a'), (.36, 'g'), (.31, 'l')):
        o_, y_, r = row(z)
        for w in np.linspace(-1.35, 1.35, {'g': max(3, round(r * 56)), 'a': max(2, round(r * 27)), 'l': max(3, round(r * 38))}[kind]) + q.uniform(-.12, .12):
            p = (o_ + r * .92 * math.cos(w), y_ + r * math.sin(w), z + q.uniform(-.008, .008)); n = (math.cos(w), math.sin(w), .15)
            if kind == 'g': fruit(p, q.uniform(.032, .037), 6)
            elif kind == 'a': rr = q.uniform(.058, .070); fruit(p, rr, 9, q.uniform(.88, 1), q.uniform(.86, 1.05))
            else: fronts.blade(out, (p[0] - .03 * n[0], p[1] - .03 * n[1], z + .04), (.55 * n[0], .55 * n[1], -.8), n, .13, .085, 'stone', (.88, .87, .83), .12)
    fronts.blade(out, (.42, .03, .30), (.12, 0, -1), (1, 0, 0), .19, .10, 'stone', (.9, .89, .85), -.05); m = out
    v = np.array(m.v); nrm = lambda f: np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]]); keep = [j for j, f in enumerate(m.f) if (n := nrm(f))[0] > -.35 * np.linalg.norm(n) and v[f, 0].max() > .02 and v[f, 2].max() > Z0 + .015]; m.f = [m.f[j] for j in keep]; m.m = [m.m[j] for j in keep]; m.s = [m.s[j] for j in keep]      # nobody sees the back
    plan = [(0, -.67)] + [(.40 + .27 * max(0, math.cos(math.pi * y / 1.34)) ** .8, y) for y in np.linspace(-.67, .67, 19)] + [(0, .67)]; lv = [(-.11, .80, .74), (-.08, .815, .70), (-.035, .92, .80), (0, .985, .95), (.03, 1, 1), (.068, 1, .96), (.095, .985, .90), (Z0 + .012, .955, .97)]      # console: cavetto, ovolo, fillet
    R_ = [[(a * e, y * e, z) for a, y in plan] for z, e, _ in lv]
    for (a, b), (_, _, t0), (_, _, t1) in zip(zip(R_, R_[1:]), lv, lv[1:]): strip(m, a, b, 'stone', False, [(t0, t0 * .985, t0 * .95)] * len(a) + [(t1, t1 * .985, t1 * .95)] * len(b))
    m.add(R_[-1], [list(range(len(plan)))], 'stone', tint=(.90, .885, .85)); m.add(R_[0], [list(range(len(plan)))[::-1]], 'stone', tint=(.66, .65, .62)); return m

def shield(m, o, y, z):
    """Ornamental middle of the hotel railings (photo 003): wine-red shield, rings and scrolls."""
    s = [(-.17, .26), (-.06, .24), (0, .18), (.06, .24), (.17, .26), (.15, .36), (.17, .48), (.15, .60), (.17, .70), (.06, .72), (0, .78), (-.06, .72), (-.17, .70), (-.15, .60), (-.17, .48), (-.15, .36)]; prism(m, [(y + a, z + b) for a, b in s], o - .012, o + .012, 'wine', .006); prism(m, [(y + a, z + b) for a, b in s][::-1], o - .013, o - .012, 'wine')
    tube(m, [(o + .014, y + a * .72, z + .48 + (b - .48) * .70) for a, b in s + s[:1]], .006, 'greeniron', 4)
    for g in (-1, 1):
        for zc, up in ((.62, 1), (.30, -1)): tube(m, [(o, y + g * (.285 - .085 * (1 - k / 12) * math.cos(k * .62)), z + zc + up * .085 * (1 - k / 14) * math.sin(k * .62)) for k in range(12)], .007, 'rediron', 4)
        tube(m, [(o, y + g * .19, z + .08), (o, y + g * .20, z + .46), (o, y + g * .19, z + .86)], .008, 'rediron', 4); tube(m, [(o, y + g * .38, z + .08), (o, y + g * .38, z + .86)], .008, 'rediron', 4); [tube(m, [(o, y + g * .38, z + .2 + i * .16), (o, y + g * .34, z + .25 + i * .16), (o, y + g * .38, z + .30 + i * .16)], .006, 'rediron', 3) for i in range(4)]

def capital():
    """Head of the giant pilasters (photo 003): scrolls at the corners, a leaf in the middle, garlands between."""
    m = Mesh(); t = (.97, .94, .85)
    for s in (-1, 1):
        k = np.linspace(0, 1, 20); tube(m, [(.27 + .05 * u, s * (.47 + .135 * (1 - .82 * u) * math.cos(4.2 * math.pi * u + 1.6)), .24 + .165 * (1 - .82 * u) * math.sin(4.2 * math.pi * u + 1.6)) for u in k], [.040 - .018 * u for u in k], 'stone', 6, True, t); ball(m, (.31, s * .47, .24), (.05, .035, .04), 'stone', 8, 5, t)
        for i in range(9): u = i / 8; ball(m, (.27, s * (.10 + .25 * u), .30 - .10 * math.sin(math.pi * u)), .030 + .016 * math.sin(math.pi * u), 'stone', 7, 5, t)
    for i in range(5): w = (i - 2) * .42; tube(m, [(.24, .02 * (i - 2), .06), (.29, .10 * math.sin(w), .06 + .17 * math.cos(w)), (.27, .19 * math.sin(w), .06 + .33 * math.cos(w))], [.030, .042, .010], 'stone', 5, True, t)
    return m
def scallop():
    """Shell on the pedestals under the cherubs."""
    m = Mesh()
    for i in range(9): w = (i - 4) * .33; R = .30 - .05 * abs(i - 4) / 4; tube(m, [(0, .03 * math.sin(w), 0), (.030, .6 * R * math.sin(w), .02 + .6 * R * math.cos(w)), (.012, R * math.sin(w), .02 + R * math.cos(w))], [.014, .036, .030], 'stone', 5, True, (.95, .93, .88))
    ball(m, (.02, 0, .02), (.03, .07, .05), 'stone', 8, 5, (.95, .93, .88)); return m

def house_M():
    PALE = 'e2dcca'                                             # hotel mouldings are painted with the wall (photo 003)
    y0, y1 = -50.3, -32.4; b = B['M'] = Building('M', y0, y1, 24.9); yc = -41.4; ATL = [-46.62, yc, -36.18]; TOP = 21.95
    b.ops += [('stone', (y0, y1, 4, F1), PALE)]
    pairs = ((BAYS['M'][1], BAYS['M'][2]), (BAYS['M'][3], BAYS['M'][4])); singles = (BAYS['M'][0], BAYS['M'][5]); kw = dict(surround='thin', sill=False, rows=2, trans=.3)
    for y in singles:
        window(b, y, F1, 7.75, 1.12, panel=.3, **kw); window(b, y, 8.9, 11.6, 1.12, panel=.3, **kw); window(b, y, 12.5, 14.7, 1.10, panel=.3, **kw); window(b, y, F4, 18.12, 1.10, panel=.3, **kw); window(b, y, 18.92, 21.36, 1.10, panel=.3, **kw)
        for z in (8.9, 12.5): p = slab(b, y - .78, y + .78, z, .2, .5, bow=.1); railing(b.iron, p, z, .95, mat='rediron', top='greeniron', gap=.105)
        p = slab(b, y - 1.5, y + 1.5, 18.92, .24, .75); railing(b.iron, p, 18.92, .98, mat='rediron', top='greeniron', gap=.11)
        for s in (-1, 1): b.block(0, .10, y + s * .82 - .13, y + s * .82 + .13, 18.92, 21.42, .012, PALE); b.block(0, .06, y + s * .98 - .19, y + s * .98 + .19, F1 + .05, 14.55, .02, 'e4deca'); [b.block(.06, .1, y + s * .98 - .11, y + s * .98 + .11, z, z + .34, .03, 'e4deca') for z in (6.3, 9.8, 10.4, 11.0, 13.2, 13.8)]
        b.shape([(y - 1.1, 21.5), (y + 1.1, 21.5), (y + 1.1, 21.62), (y, 22.42), (y - 1.1, 21.62)], 0, .42, .03, PALE); run(b.m, [(0, 21.42), (.44, 21.46), (.48, 21.58), (0, 21.64)], y - 1.18, y + 1.18, b.fac)
        for i in range(14): b.block(.1, .36, y - 1.02 + i * .152, y - .95 + i * .152, 21.36, 21.44, 0, PALE)
        run(b.m, [(0, 14.85), (.12, 14.9), (.16, 15.0), (.34, 15.22), (.36, 15.4), (0, 15.45)], y - 1.35, y + 1.35, b.fac); b.ops.append(('stone', (y - 1.35, y + 1.35, 14.85, 15.45), PALE)); b.dirt('soot', y - 1.3, y + 1.3, 14.85, .5, .4)
    for a, c in pairs:
        m = (a + c) / 2
        for z, h, w3 in ((F1, 7.75, 1.0), (8.9, 11.6, 1.0)):
            for k in (-1, 0, 1): window(b, m + k * w3, z, h, w3, surround='none', sill=False, rows=2, trans=.3, panel=.3)
        for y in (a, c): window(b, y, 12.5, 14.7, 1.10, panel=.3, **kw); window(b, y, F4, 18.12, 1.10, panel=.3, **kw); window(b, y, 19.64, 21.3, 1.10, surround='thin', rows=1, trans=.36); [tube(b.iron, [(-.02, y - .52, z), (.13, y - .52, z), (.13, y + .52, z), (-.02, y + .52, z)], .010, 'iron', 4) for z in (19.70, 19.80, 19.93)]; [tube(b.iron, [(.13, y - .52 + i * .13, 19.70), (.13, y - .52 + i * .13, 19.93)], .006, 'iron', 4) for i in range(9)]
        for z, bow in ((8.9, .42), (12.5, .42)): p = slab(b, m - 2.0, m + 2.0, z, .26, .45, bow=bow); railing(b.iron, p, z, .98, mat='rediron', top='greeniron', gap=.11); [b.block(0, .34 + .1 * i, m - .5 - .05 * i, m + .5 + .05 * i, z - .56 + .1 * i, z - .46 + .1 * i, .02, PALE) for i in range(3)]
        for y in (m - 1.72, m + 1.72): [b.block(0, .07, y - .14, y + .14, z, z + .3, .03, 'e4deca') for z in np.arange(9.3, 14.6, .46)]
        for i in range(7): y = m - 1.65 + i * .56; b.block(.1, .56, y - .15, y + .15, 15.50, 15.57, .015, PALE); b.block(.1, .50, y - .12, y + .12, 15.38, 15.50, .025, PALE); b.block(.1, .34, y - .12, y + .12, 15.30, 15.38, .025, PALE)
        for k in (-1, 0, 1): b.block(0, .05, m + k * 1.15 - .48, m + k * 1.15 + .48, 14.98, 15.24, .03, 'e4deca')
        [shield(b.iron, .845, m, z) for z in (12.5, 8.9)]
    cap, shell = capital(), scallop()
    for y in ATL:                                                                    # giant pilasters, pedestals; the cherubs are instances
        b.block(0, .16, y - .48, y + .48, F1, 14.85, .025, 'e4deca'); b.block(0, .24, y - .55, y + .55, F1, 5.5, .02, 'e4deca'); b.block(0, .30, y - .58, y + .58, 14.85, 15.0, .03, PALE); b.block(0, .24, y - .5, y + .5, 15.0, 15.45, .05, PALE); b.block(0, .34, y - .62, y + .62, 15.45, 15.62, .03, PALE)
        b.inst.append((cap, 'capital', y, 15.0, 0))
        b.block(0, .58, y - .53, y + .53, F4, F4 + .10, .02, PALE); b.block(0, .50, y - .47, y + .47, F4 + .10, 16.6, .02, PALE); b.inst.append((shell, 'shell', y, 16.05, .50))
    ed = [y0 + .04, ATL[0] - .70, ATL[0] + .70, yc - .70, yc + .70, ATL[2] - .70, ATL[2] + .70, y1 - .04]; p = slab(b, y0, y1, F4, .27, .82)     # one long fourth-floor balcony between pedestals
    for i, (a, c) in enumerate(zip(ed[::2], ed[1::2])):
        n = 11; bow = .12; q = [(.03, a)] + [(.72 + bow * (1 - (2 * k / (n - 1) - 1) ** 2), a + (c - a) * k / (n - 1)) for k in range(n)] + [(.03, c)]; railing(b.iron, q, F4, .98, mat='rediron', top='greeniron', gap=.112); shield(b.iron, .845, (a + c) / 2, F4)
    p = slab(b, y0, y1, F1, .26, .95, drip=.3); railing(b.iron, p[:-1], F1, 1.0, mat='iron', gap=.115); (oa, ya), (ob_, yb) = p[-2:]; [tube(b.iron, [(oa, ya, F1 + h), (ob_, yb, F1 + h)], r, 'iron', 4) for h, r in ((1.0, .016), (.90, .009), (.07, .012))]; [tube(b.iron, [(oa * k, yb, F1), (oa * k, yb, F1 + 1.0)], .0075, 'iron', 4) for k in (.34, .67)]      # short return: few bars, or they close up into a sheet from the square
    mid = (ATL[0] - .3, ATL[2] + .3); run(b.m, [(0, 18.62), (.05, 18.64), (.09, 18.74), (.2, 18.8), (.2, 18.88), (0, 18.92)], mid[0], mid[1], b.fac); b.ops.append(('stone', (*mid, 18.62, 18.92), PALE)); b.dirt('drip', *mid, 18.62, .7, .4)
    tops = [y for pr in pairs for y in pr]; ys = np.arange(mid[0], mid[1] + .01, .19); swell = [max(max(0, math.cos(min(1., abs(y - c) / .98) * math.pi / 2)) ** 1.4 for c in tops) for y in ys]      # string course that swells into a sill under every top window (photo 003)
    rows = [[(o + g * .30 * k, y, z) for y, k in zip(ys, swell)] for o, g, z in ((0, 0, 19.30), (.04, .35, 19.33), (.07, .85, 19.44), (.11, 1, 19.51), (.13, 1, 19.57), (.12, 1, 19.60), (0, 0, 19.615))]
    for a_, c_ in zip(rows, rows[1:]): strip(b.m, a_, c_, b.fac, True)
    for k in (0, -1): b.m.add([r[k] for r in rows], [list(range(7))[::-1 if k else 1]], b.fac)
    b.ops.append(('stone', (*mid, 19.30, 19.62), PALE)); b.dirt('drip', *mid, 19.30, .5, .35)
    for a, c in pairs:                                                                # a small cartouche on the wall under each hollow of that course
        for y in (a - .95, (a + c) / 2, c + .95): b.shape([(y + .21 * math.cos(w), 19.02 + (.12 if math.sin(w) > 0 else .15) * math.sin(w)) for w in np.arange(10) * math.tau / 10], 0, .07, .035, PALE); ball(b.m, (.07, y, 19.03), (.05, .075, .055), 'stone', 7, 5, (.97, .94, .85)); [ball(b.m, (.06, y + g * .19, 19.05), (.035, .04, .04), 'stone', 5, 3, (.97, .94, .85)) for g in (-1, 1)]
    cornice(b, y0, mid[0], TOP, .4, .4); cornice(b, mid[1], y1, TOP, .4, .4); cornice(b, mid[0] - .1, mid[1] + .1, TOP + .12, .52, .52, dentils=.27); a0, a1 = mid[0] - .1, mid[1] + .1; apex, zb = 24.7, TOP + .12     # pediment
    b.shape([(a0 + .3, zb), (a1 - .3, zb), (yc, apex - .22)], 0, .03, 0, 'ddd7c5')
    for s, a in ((1, a0), (-1, a1)):
        t = [(a - s * .05, zb), (a + s * .75, zb), (yc, apex - .42), (yc, apex)]; t = t if s > 0 else t[::-1]; b.shape(t, 0, .34, .03, PALE); t = [(a - s * .05, zb + .02), (a + s * .2, zb), (yc, apex - .12), (yc, apex + .06)]; b.shape(t if s > 0 else t[::-1], 0, .54, .03, PALE)
        n = 19; [b.block(.1, .45, y - .07, y + .07, z - .56, z - .40, .004, PALE) for i in range(1, n) for y, z in [(a + (yc - a) * (i + .4) / n, zb + (apex - zb) * (i + .4) / n)] if z - .56 > zb + .05]
    b.dirt('drip', a0, a1, apex, 1.6, .5); circle = lambda r: [(yc + r * math.cos(w), 23.32 + r * math.sin(w)) for w in np.arange(24) * math.tau / 24]
    b.shape(circle(.62), 0, .12, .05, PALE); b.shape(circle(.5), .12, .14, .0, 'e2ddd0'); b.block(0, .1, yc - .55, yc + .55, 22.42, 22.62, .02, PALE)
    mono = lambda pts, w, o, mat, t=(1, 1, 1): fronts.stroke(fronts.brand('metropole'), [(yc + p * .95, 23.34 + r * .95) for p, r in pts], w, .13, o, mat, t)      # interlaced HM (photos 298, 180): thin black M, dark red H standing lower, each passing once over the other
    for pts in (((-.37, -.27), (-.31, .36)), ((.31, .36), (.37, -.27))): mono(pts, .058, .166, 'rubber')
    for pts in (((-.31, .36), (0, -.04)), ((0, -.04), (.31, .36))): mono(pts, .052, .178, 'rubber')
    mono(((-.155, -.40), (-.155, .25)), .062, .184, 'matte', (.40, .03, .02)); mono(((.155, -.40), (.155, .25)), .062, .172, 'matte', (.40, .03, .02)); mono(((-.155, -.02), (.155, -.02)), .058, .172, 'matte', (.40, .03, .02))
    wall(b.m, y0, y1, F1 - .3, 21.7, b.holes, b.fac); tile_roof(b.m, y0 + .3, mid[0], -.2, 21.98, -3.2, 22.9, .5, ends=False); tile_roof(b.m, mid[1], y1 - .3, -.2, 21.98, -3.2, 22.9, .5, ends=False)
    for s, a in ((1, a0), (-1, a1)): b.m.add([(0, a, zb), (0, yc, apex - .05), (-14, yc, apex - .05), (-14, a, zb)], [[0, 1, 2, 3]], 'clay', tint=(.8, .75, .7))
    back_roof(b, y0, y1, [(-3.2, 22.9), (-7.6, 24.65), (-14, 23.6)], [(0, 22.0), (-.6, 22.35)], 14, (y0, y1), (.82, .80, .74))
    for y, s in ((y0, 1), (y1, -1)): b.block(-.02, .1, min(y, y + s * .32), max(y, y + s * .32), 15.7, 21.55, .01, 'e4deca')
    chimney(b.m, -3.4, -49.3, 22.7, 24.0, .5, .5, 'lead')
    railing(b.iron, [(-1.6, -50.0), (-1.6, -46.9), (-5, -46.9)], 22.6, 1.1, gap=.9)
    for y, h in ((-49.6, 2.4), (-34.0, 3.0)): tube(b.iron, [(-3, y, 22.6), (-3, y, 22.6 + h)], .015, 'iron', 4); [tube(b.iron, [(-3, y - .5 + .06 * i, 22.5 + h - .16 * i), (-3, y + .5 - .06 * i, 22.5 + h - .16 * i)], .006, 'iron', 3) for i in range(4)]
    drainpipe(b.m, y0 + .42, F1, 21.4, .12); drainpipe(b.m, y1 - .42, F1, 21.4, .12); cable(b.m, [(y0, 8.3), (-46.6, 8.25), (yc, 8.3), (-36.2, 8.24), (y1, 8.3)]); p = fronts.figure('putti') or putti(); b.inst += [(p, 'putti', y, 16.6, 0) for y in ATL]; return b

def house_R():
    y0, y1 = -32.4, -28.0; b = B['R'] = Building('R', y0, y1, 17.5)
    window(b, BAYS['R'][0], F1, 7.4, 1.2, sill=False, rows=3, trans=.22, panel=.4); upper_floors(b, 'R', (2, 3)); p = slab(b, y0, y1, F1, .24, .8); railing(b.iron, p[1:], F1, 1.0, gap=.11); pilaster(b, y0 + .3, .5, F1, 14.95, .05)
    cornice(b, y0, y1, 15.95, .6, .48); balustrade(b, y0, y1, 15.95, 1.25, [(-31.75, -30.4), (-29.7, -28.35)]); wall(b.m, y0, y1, F1 - .3, 15.5, b.holes, b.fac); tile_roof(b.m, y0, y1, -1.4, 16.9, -6.5, 19.6, .7, ends=False)
    b.m.add([(o, y1, z) for o, z in ((-.24, 15.9), (-1.4, 16.85), (-6.5, 19.6), (-9, 19), (-9, 14))], [[0, 1, 2, 3, 4]], 'plaster'); cable(b.m, [(y0, 8.3), (y1, 8.35)]); run(b.m, [(0, 8.05), (.05, 8.05), (.08, 8.14), (0, 8.18)], y0, y1, b.fac); b.ops.append(('stone', (y0, y1, 8.05, 8.18), STONE)); return b

# ---------------------------------------------------------------- assemble
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); top = bpy.data.collections.new('buildings'); bpy.context.scene.collection.children.link(top); TEX.mkdir(parents=True, exist_ok=True); tex.TEX = TEX
    houses = [house_C(), house_N(), house_M(), house_R()]; fronts.ROUGH = True; street = fronts.all_fronts(TERRACE)
    src = (HERE / 'tex.py').read_text()                      # paint only what changed since the last build
    def paint(name, f, *a):
        stamp = OUT / ('' if OUT != HERE else 'cache') / f'{name}.key'; key = hashlib.md5((src + repr(a)).encode()).hexdigest()
        if not stamp.exists() or stamp.read_text() != key: t = time.time(); f(*a); stamp.write_text(key); print(f'painted {name} in {time.time() - t:.0f} s')
    for f in (tex.tiles, tex.interiors, tex.hill, tex.small, tex.pane, tex.wares, tex.masonry, tex.scales, tex.edge): paint(f.__name__, f)
    for b, w, col, seed in zip(houses, (1024, 2048, 2048, 512), ('e8e0c6', 'e8e0c7', 'ebe5d2', 'e8e2d2'), (11, 12, 13, 14)): paint(f'facade_{b.key}', tex.facade, b.key, b.y0, b.y1, b.z0, b.z1, w, 2048, col, b.ops, seed)
    paint('nicola_pictures', lambda *_: nicola.pictures(), inspect.getsource(nicola.pictures) + inspect.getsource(nicola.painting)); P = nicola.PAINT; B['Nicola'] = types.SimpleNamespace(y0=P[0], y1=P[1], z0=P[2], z1=P[3]); paint('facade_Nicola', tex.facade, 'Nicola', *P[:4], 2048, 512, 'd9d0be', P[4], 15)
    for i, (k, S) in enumerate(fronts.STREET.items()): B[f'st_{k}'] = S; paint(f'facade_st_{k}', tex.facade, f'st_{k}', S.y0, S.y1, S.z0, S.z1, S.w, 1024, S.base, S.ops, S.seed)
    for b in houses:                                         # back wall, floor and party walls: the sun stands behind the row
        m, y0, y1 = b.m, b.y0, b.y1; m.add([(-12, y0, 0), (-12, y1, 0), (-12, y1, 19), (-12, y0, 19)], [[3, 2, 1, 0]], 'matte', tint=(.3, .28, .25)); m.add([(-.02, y0, 4.41), (-12, y0, 4.41), (-12, y1, 4.41), (-.02, y1, 4.41)], [[0, 1, 2, 3]], 'matte', tint=(.3, .28, .25))
        for y in (y0 + .006, y1 - .006): m.add([(.02, y, 0), (-12, y, 0), (-12, y, 19), (-.05, y, 19)], [[0, 1, 2, 3]], 'matte', tint=(.3, .28, .25))
    M = materials(TEX, {f'facade_{k}': k not in BAYS for k in (*BAYS, 'Nicola', *(f'st_{k}' for k in fronts.STREET))}, fronts.STATUES / 'tex'); M['wood26'] = mats._material('wood26', img='wood26', rough=.33, tex=TEX); M['shopglass'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .10; room = TEX / 'nicola_room_c.webp'; room.exists() or tex.save(np.zeros((8, 8)), 'nicola_room_c'); nicola.materials(M, mats._material, TEX); uvs = autouv(B, X); shared = {}
    for b in houses:
        build(b.m, f'{b.key}_wall', top, M, uvs, (X, 0, 0), wob=True); build(b.iron, f'{b.key}_iron', top, M, uvs, (X, 0, 0), wob=True, lightmap=False); build(b.glass, f'{b.key}_glass', top, M, uvs, (X, 0, 0))
        for i, (m, name, y, z, *o) in enumerate(b.inst):
            if id(m) not in shared: ob = build(m, name, top, M, uvs); shared[id(m)] = ob.data
            else: ob = bpy.data.objects.new(name, shared[id(m)]); top.objects.link(ob)
            ob.name = f'{b.key}_{name}_{i}'; ob.location = (X + (o[0] if o else 0), y, z)
    # one lightmap sheet per kind of surface, none for thin metal and glass: strips under a pixel bake as dark streaks
    kind = lambda mat, c: '_metal' if mat in THIN | nicola.METAL else '' if mat == 'painting' else '_figures' if mat == 'scales' or mat.startswith('fig_') else '_inside' if c[0] < -.45 else ''
    parts = {name: m.split(kind) for name, (m, _) in street.items() if name.startswith('shop_')}; rooms = roomlight.Rooms(); [rooms.shine(street[k][0], p['_inside']) for k, p in parts.items()]; ped = street['nicola_poet_place'][0]; rooms.shine(ped, ped, 0, .7, nicola.LIGHT); rooms.save('shops_lit_c'); M['shops_lit'] = nicola.shining(mats._material, 'shops_lit', TEX, .11)
    for name, (m, places) in street.items():
        first = None
        if name == 'nicola_room':
            ob = build(m, name, top, M, uvs, (X, 0, 0)); nicola.bake_room(ob, M, OUT / ('' if OUT != HERE else 'cache') / 'nicola_room.key'); pic = next(n for n in M[name].node_tree.nodes if n.type == 'TEX_IMAGE').image; pic.reload(); nicola.dress_room(ob, M); continue
        if places == [(0, 0, 0, 0)]:
            for k, part in (parts.get(name) or m.split(kind)).items(): build(part, name + k, top, M, uvs, (X, 0, 0), lightmap=k not in ('_metal', '_inside'))      # rooms shine by themselves (roomlight.py)
            continue
        for i, (o, y, z, rot) in enumerate(places):
            if first is None: ob = build(m, name, top, M, uvs); first = ob.data
            else: ob = bpy.data.objects.new(f'{name}_{i}', first); top.objects.link(ob)
            ob.location = (X + o, y, z); ob.rotation_euler.z = rot
    (OUT / 'seats.json').write_text('[\n' + ',\n'.join(map(str, map(list, fronts.SEATS))) + '\n]\n')
    build(hill.make(), 'carmo_hill', top, M, uvs, lightmap=False)
    dg = [o for o in top.objects]; tri = lambda me: sum(len(p.vertices) - 2 for p in me.polygons); tot = 0
    for me in {o.data for o in dg}: n = sum(o.data == me for o in dg); t = tri(me); tot += t * n; print(f'{me.name:22s} {t:7d} x {n}') if t * n > 3000 else None
    bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'part.blend'), relative_remap=True, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    if '--noexport' not in ARGS:
        bpy.ops.export_scene.gltf(filepath=str(OUT / 'part.glb'), export_format='GLB', export_image_format='WEBP', export_image_quality=88, export_vertex_color='MATERIAL', export_apply=False); public.make(OUT)
    print('TRIANGLES', tot, 'objects', len(dg), 'glb MB', round((OUT / 'part.glb').stat().st_size / 1e6, 1) if (OUT / 'part.glb').exists() else '-')
    assert tot < 400_000, 'over the triangle budget'
if __name__ == '__main__': main()
