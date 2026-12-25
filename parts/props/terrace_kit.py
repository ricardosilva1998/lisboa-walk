# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Terraces of the viewpoints: parapet, railings, round bench, kiosk, tile panel, tiled wall, telescope.

    import sys; sys.path.insert(0, '<repo>/parts/props'); import terrace_kit as tk
    me = tk.pier(); me = tk.panel(1.5)      # a bpy mesh; same arguments give the same mesh; far=True: light form

Origin on the ground, walker's side towards +Y, length along x and centred, metres. Or take terrace_kit.glb (nodes <name> and <name>_far; made by terrace_kit_build.py).
Photos: docs/city/photos bairro-alto-bica 643 (piers and cast iron), 713 (round bench); graca 270 (pickets), 369 (frame railing), 370, 372 (tile panel); principe-real 181 (kiosk); alfama-castle 1017, 1030 (tiled wall). No photo: telescope."""
import math, random
import numpy as np
from mathutils import Matrix, Vector
import cafe, avenida_river as ar
from cafe import bend
from details import BLACK, DARK, STEEL, Bag, Rot, T, finish, piece
cafe.SPEC.update({'view': dict(col='props_view', rough=.28)})
STONE, IRON, GREEN, RED = np.array((.60, .56, .49)), (.016, .024, .024), (.020, .058, .040), (.40, .030, .018)
VIEW, TILES, SHUTTER, GLAZE = (.002, .503, .998, .997), (.0, .0, .25, .5), (.252, .004, .498, .496), (.502, .004, .748, .496)
I = Matrix.Identity(4)

def stone(g, boxes, seed=0, k=1.25):
    """Boxes (size, middle, chamfer) in limestone, one metre of picture on every side, each stone its own tone and part of the picture"""
    r = random.Random(seed)
    for size, at, b in boxes: s = Bag(); s.box(size, T(at), 'stone', STONE * k * r.uniform(.90, 1.06), b); o = np.array((r.random(), r.random())); s.uv = [np.array([p[[i for i in range(3) if i != int(np.argmax(np.abs(q)))]] for p, q in zip(v, n)]) + o for v, n in zip(s.v, s.n)]; g.put(s, I)
def rod(g, a, b, r, col, n=4): g.tube([a, b], r, n, 'plain', col, False)

@piece
def pier(height=1.12, wear=.7, seed=0, level='near'):
    """Stone pier of the parapet, .62 wide, .50 deep, sunk panels on both sides; stand one at every joint and bend of the line."""
    g = Bag(); near = level == 'near'; h = height
    if not near: g.box((.66, .54, h), T((0, 0, h / 2)), 'plain', STONE * .95, 0); return finish(g, 'pier', level, wear, seed)
    stone(g, [((.86, .78, .24), (0, 0, .12), .03), ((.62, .50, h - .34), (0, 0, .24 + (h - .34) / 2), .012), ((.68, .56, .05), (0, 0, h - .115), .012), ((.76, .64, .09), (0, 0, h - .045), .018)], seed)
    for s in (-1, 1):      # raised frame leaves a sunk panel
        for size, x, z in (((.44, .022, .05), 0, .36), ((.44, .022, .05), 0, h - .22), ((.05, .022, h - .53), -.195, .24 + (h - .34) / 2), ((.05, .022, h - .53), .195, .24 + (h - .34) / 2)): stone(g, [(size, (x, s * .258, z), .006)], seed, 1.15)
    return finish(g, 'pier', level, wear, seed)

@piece
def panel(length=1.5, height=1.02, wear=.7, seed=0, level='near'):
    """Between two piers: stone base .40 high, cast-iron openwork above, both sides alike. length = clear width between the pier shafts, so pier centres stand length + .62 apart."""
    g = Bag(); near = level == 'near'; L, z0, z1 = length, .43, height
    if near: stone(g, [((L + .06, .66, .22), (0, 0, .11), .02), ((L + .06, .44, .20), (0, 0, .31), .015)], seed + 3)
    else: g.box((L + .06, .60, .40), T((0, 0, .20)), 'plain', STONE * .95, 0)
    for z, t in ((z0 + .03, .035), (z1 - .02, .045)): g.box((L, .06, t), T((0, 0, z)), 'plain', IRON, .008 if near else 0)
    n = max(2, round(L / .25)); w = L / n; lo, hi = z0 + .045, z1 - .04; m = (lo + hi) / 2
    for i in range(n if near else 0):
        x = (i + .5) * w - L / 2
        for s in (-1, 1):
            g.tube([(x + s * q * w * .5, 0, lo + (hi - lo) * t) for t, q in ((0, .06), (.06, .34), (.15, .62), (.27, .85), (.4, .96), (.5, .98), (.6, .96), (.73, .85), (.85, .62), (.94, .34), (1, .06))], .013, 4, 'plain', IRON, False)      # pointed oval
            g.tube([(x + s * q * w * .5, 0, m + z) for z, q in ((-.15, 0), (-.11, .30), (-.05, .54), (0, .60), (.05, .54), (.11, .30), (.15, 0))], .009, 3, 'plain', IRON, False)
        g.box((.014, .016, hi - lo), T((x, 0, m)), 'plain', IRON, 0)      # holds the inner oval
        for z in (lo + .05, hi - .05): g.box((w * .5, .022, .022), T((x, 0, z)), 'plain', IRON, 0)
        g.box((.07, .04, .07), T((x, 0, m)) @ Rot(45, 'Y'), 'plain', IRON, .008); g.box((.05, .035, .05), T((x + w / 2, 0, m)) @ Rot(45, 'Y'), 'plain', IRON, 0) if i < n - 1 else 0
    for i in range(0 if near else 2 * n): x = (i + .5) * L / (2 * n) - L / 2; g.box((.028, .02, hi - lo), T((x, 0, m)) @ Rot(20 * (-1) ** i, 'Y'), 'plain', IRON, 0)
    return finish(g, 'panel', level, wear, seed)

@piece
def railing(kind='frame', length=2., height=1.05, wear=.5, seed=0, level='near', colour=None):
    """One bay with the post at its left end; put bay after bay, close with railing_post(). 'frame': steel frame with wire (Senhora do Monte); 'pickets': upright bars (Graca 270; not Sao Pedro's lower garden, that fence is taller and pointed)."""
    assert kind in ('frame', 'pickets'); g = Bag(); near = level == 'near'; c = colour or (GREEN if kind == 'frame' else IRON); L, h = length, height; X = -L / 2
    g.box((.06, .06, h), T((X, 0, h / 2)), 'plain', c, .006 if near else 0); g.box((L, .055, .035), T((0, 0, h - .018)), 'plain', c, .006 if near else 0)
    if near: g.box((.14, .14, .012), T((X, 0, .006)), 'plain', c, 0)
    if kind == 'frame':
        a, b, lo, hi = X + .08, L / 2 - .05, .10, h - .10
        for p, q in (((a, lo), (b, lo)), ((a, hi), (b, hi)), ((a, lo), (a, hi)), ((b, lo), (b, hi))): g.box((abs(q[0] - p[0]) + .03, .03, abs(q[1] - p[1]) + .03), T(((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2)), 'plain', c, 0)
        n = round((b - a) / (.055 if near else .16)); r = .0028 if near else .005
        for i in range(1, n): x = a + (b - a) * i / n; rod(g, (x, 0, lo), (x, 0, hi), r, c, 3)
        for i in range(1, 9 if near else 4): z = lo + (hi - lo) * i / (9 if near else 4); rod(g, (a, 0, z), (b, 0, z), r, c, 3)
    else:
        g.box((L, .04, .012), T((0, 0, .12)), 'plain', c, 0); n = round(L / (.115 if near else .23))
        for i in range(1, n): x = X + L * i / n; g.box((.016 if near else .02, .016, h - .15), T((x, 0, .12 + (h - .15) / 2)), 'plain', c, 0)
    return finish(g, 'railing_' + kind, level, wear, seed)
@piece
def railing_post(height=1.05, colour=GREEN, wear=.5, seed=0, level='near'):
    """Closes the last bay."""
    g = Bag(); near = level == 'near'; g.box((.06, .06, height), T((0, 0, height / 2)), 'plain', colour, .006 if near else 0); g.box((.14, .14, .012), T((0, 0, .006)), 'plain', colour, 0); return finish(g, 'railing_post', level, wear, seed)

@piece
def round_bench(radius=3.5, angle=80, colour=(.012, .100, .062), wear=.5, seed=0, level='near'):
    """Slatted bench on an arc, one sits on the inside. Origin = middle of the front edge, circle's centre at (0, radius)."""
    g = Bag(); near = level == 'near'; n = max(3, round(angle / (6 if near else 16))); A = np.radians(np.linspace(-angle / 2, angle / 2, n + 1)); at = lambda a, r, z: (math.sin(a) * r, radius - math.cos(a) * r, z)
    seat = [(.03, .425), (.13, .440), (.23, .435), (.33, .425), (.42, .420)] if near else [(.22, .43)]; back = [(.475, .52, 72), (.505, .62, 74), (.535, .72, 76), (.565, .82, 80)] if near else [(.52, .67, 74)]
    for r, z, tilt, w in [(r, z, 0, .085 if near else .44) for r, z in seat] + [(r, z, t, .078 if near else .38) for r, z, t in back]:
        u = np.array([math.cos(math.radians(tilt)), math.sin(math.radians(tilt))]); v = np.array([-u[1], u[0]]); q = [np.array([r, z]) + u * s * w / 2 + v * k * .013 for s, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; c = np.array(colour) * (.9 + .2 * ((r * 37) % 1))
        for (p0, p1) in zip(q, q[1:] + q[:1]):      # four sides of the slat, each with its own normal
            e = p1 - p0; nr, nz = e[1], -e[0]; l = math.hypot(nr, nz) + 1e-9; V = [at(a, radius + p[0], p[1]) for a in A for p in (p0, p1)]; N = [(math.sin(a) * nr / l, -math.cos(a) * nr / l, nz / l) for a in A for _ in (0, 1)]
            g.add(V, N, [(a * radius, i * .1) for a in A for i in (0, 1)], c, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)], 'plain')
    k = max(2, round(math.radians(angle) * radius / 1.25)) + 1
    for a in np.radians(np.linspace(-angle / 2 + 2, angle / 2 - 2, k)):
        P = lambda pts: [at(a, radius + r, z) for r, z in pts]
        if near:
            g.tube(P(bend([(.06, 0), (.10, .20), (.05, .40), (.25, .41), (.44, .40), (.50, .55), (.58, .88)], 25)), .017, 5, 'plain', IRON); g.tube(P(bend([(.52, 0), (.42, .18), (.44, .40)], 25)), .017, 5, 'plain', IRON); g.tube(P([(.10, .20), (.26, .26), (.42, .18)]), .011, 4, 'plain', IRON, False)
        else: g.tube(P([(.08, 0), (.44, .40)]), .02, 3, 'plain', IRON, False); g.tube(P([(.50, 0), (.10, .40)]), .02, 3, 'plain', IRON, False)
    return finish(g, 'round_bench', level, wear, seed)

@piece
def kiosk(colour=RED, shut=(3, 4, 5), wear=.4, seed=0, level='near'):
    """Eight-sided refreshment kiosk, 2.5 m wide, canopy 4.4 m, 3.9 m high, no name. Counter towards +Y; shut = sides (0 = front, counting round) that are closed."""
    g = Bag(); near = level == 'near'; c = np.array(colour); R0, H = 1.25, 2.52; half = R0 * math.tan(math.pi / 8); C8 = R0 / math.cos(math.pi / 8); cream = (.62, .58, .46)
    ring = lambda r, z: [(r / math.cos(math.pi / 8) * math.cos(math.pi / 8 + i * math.pi / 4), r / math.cos(math.pi / 8) * math.sin(math.pi / 8 + i * math.pi / 4), z) for i in range(8)]
    def band(r0, z0, r1, z1, col, under=False):
        a, b = ring(r0, z0), ring(r1, z1)
        for i in range(8): j = (i + 1) % 8; p = [a[i], a[j], b[j], b[i]]; g.quad(p[::-1] if under else p, col)
    if near: band(1.42, 0, 1.42, .10, STONE * .9); band(1.42, .10, 1.36, .12, STONE * .9); band(1.36, .12, 1.0, .12, STONE * .9)
    for i in range(8):
        f = Bag(); M = Rot(i * 45, 'Z'); closed = i in shut; y = R0
        if near:
            f.box((2 * half, .05, .90), T((0, y, .57)), 'plain', c, 0); f.box((2 * half - .22, .02, .62), T((0, y + .028, .58)), 'plain', c * .72, .006); f.box((2 * half - .34, .02, .50), T((0, y + .038, .58)), 'plain', c * .95, .006)
            f.box((.13, .13, H - .1), T((half, y - .01, H / 2 + .06)) @ Rot(-22.5, 'Z'), 'plain', c * .92, .012); f.box((2 * half, .07, .16), T((0, y, H - .08)), 'plain', c, .008)
            z0 = 1.06 if closed else 1.78; f.quad([(half - .05, y - .01, z0), (-half + .05, y - .01, z0), (-half + .05, y - .01, H - .14), (half - .05, y - .01, H - .14)], cream, SHUTTER, 'view', both=True)
            for s in (-1, 1):      # arched corners over the shutter
                pts = [(s * (half - .06), y + .012, H - .16), (s * (half - .06), y + .012, H - .50), (s * (half - .09), y + .012, H - .36), (s * (half - .20), y + .012, H - .24), (s * (half - .36), y + .012, H - .16)]; g_ = [[0, k, k + 1] for k in range(1, 4)]; f.add(pts, [(0, 1, 0)] * 5, [(0, 0)] * 5, c, g_, 'plain')
            if not closed:
                f.box((2 * half + .10, .42, .045), T((0, y + .14, 1.07)), 'plain', (.50, .47, .40), .010); f.box((2 * half - .1, .03, .05), T((0, y, 1.77)), 'plain', c, 0)
                r = random.Random(seed * 9 + i)
                for q in range(5): x = -.36 + q * .18 + r.uniform(-.03, .03); b = r.uniform(.20, .30); f.box((.055, .055, b), T((x, .42, 1.44 + b / 2)), 'plain', r.choice(((.03, .10, .03), (.16, .06, .02), (.45, .38, .22), (.30, .03, .02), (.05, .14, .20))), 0)
                f.box((.95, .20, .02), T((0, .42, 1.43)), 'plain', (.20, .15, .10), 0)
            a = i * 45 + 22.5; f.tube([(half * .98, y - .02, 2.30), (half * 1.22, y + .32, 2.36), (half * 1.30, y + .42, 2.28)], .010, 4, 'plain', IRON, False); f.lathe([(0, -.11), (.078, -.078), (.11, 0), (.078, .078), (0, .11)], (half * 1.30, y + .42, 2.16), 'plain', (.86, .84, .78), 8)
        else:
            f.quad([(half, y, 0), (-half, y, 0), (-half, y, 1.06), (half, y, 1.06)], c * .9); f.quad([(half, y, 1.06), (-half, y, 1.06), (-half, y, 1.8), (half, y, 1.8)], cream if closed else (.05, .04, .035)); f.quad([(half, y, 1.8), (-half, y, 1.8), (-half, y, H), (half, y, H)], np.array(cream) * .8)
        g.put(f, M)
    if near:      # dark core with the shelves in front of it, floor and ceiling: nobody looks through
        g.box((.62, .62, 2.3), T((0, 0, 1.25)), 'plain', (.055, .045, .040), 0); g.lathe([(1.2, .13), (0, .13)], (0, 0, 0), 'plain', (.10, .09, .08), 8); band(1.24, 2.45, .30, 2.45, (.30, .27, .22), True)
    band(1.22, 2.62, 2.2, 2.44, np.array(cream) * .85, True); band(2.2, 2.46, 1.10, 2.72, c * .55)      # canopy below and above
    a = ring(2.2, 2.46)
    for i in range(8):      # scalloped edge
        p, q = np.array(a[i]), np.array(a[(i + 1) % 8]); k = 9 if near else 1; n = np.array([*((p + q) / 2)[:2], 0]); n /= np.linalg.norm(n); down = np.array([0, 0, 1.])
        g.quad([p - down * .06, q - down * .06, q + down * .03, p + down * .03], cream, both=True)
        for j in range(k if near else 0):
            u, v = p + (q - p) * j / k, p + (q - p) * (j + 1) / k; m = (u + v) / 2; V = [u - down * .06, v - down * .06, (v * .8 + m * .2) - down * .13, m - down * .17, (u * .8 + m * .2) - down * .13]
            for s in (1, -1): g.add(V, [n * s] * 5, [(0, 0)] * 5, np.array(cream) * .95, [[0, 1, 2, 3, 4][::s]], 'plain')
    band(1.05, 2.70, 1.05, 3.02, c); band(1.05, 3.02, 1.18, 3.06, np.array(cream)); band(1.18, 3.06, 1.0, 3.12, c * .6)
    prof = ((1.0, 3.12), (.86, 3.34), (.60, 3.52), (.30, 3.64), (.10, 3.72)) if near else ((1.0, 3.12), (.60, 3.52), (.10, 3.72))
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): band(r0, z0, r1, z1, c * .6)
    g.lathe([(.10, 3.70), (.05, 3.76), (.08, 3.82), (0, 3.95)], (0, 0, 0), 'plain', cream, 8 if near else 4)
    return finish(g, 'kiosk', level, wear, seed)

@piece
def view_panel(length=3.2, wear=.5, seed=0, level='near'):
    """Low stone wall with the view painted on sloping tiles: .74 high in front, .98 behind, .82 deep. The picture is an invented town."""
    g = Bag(); near = level == 'near'; L, D, a, b = length, .82, .74, .98; y0, y1 = D / 2, -D / 2
    if near: stone(g, [((L, D, a - .06), (0, 0, (a - .06) / 2), .012), ((L + .06, .10, .10), (0, y0 - .03, a - .02), .014), ((L + .06, .12, .10), (0, y1 + .04, b - .02), .014)] + [((.10, D, .12), (s * (L / 2 - .02), 0, a - .02), .012) for s in (-1, 1)], seed); stone(g, [((L, .06, b - .1), (0, y1 + .04, (b - .1) / 2), .01)], seed + 1)
    else: g.box((L, D, a - .06), T((0, 0, (a - .06) / 2)), 'plain', STONE, 0); g.box((L, .08, b), T((0, y1 + .04, b / 2)), 'plain', STONE, 0)
    p, q = (y0 - .07, a + .032), (y1 + .09, b + .012); X = L / 2 - .03; g.quad([(X, p[0], p[1]), (-X, p[0], p[1]), (-X, q[0], q[1]), (X, q[0], q[1])], (.95, .95, .95), VIEW, 'view')
    for s in (-1, 1): n = (s, 0, 0); g.add([(s * X, y1 + .05, a - .1), (s * X, p[0], a - .1), (s * X, p[0], p[1]), (s * X, q[0], q[1])], [n] * 4, [(0, 0), (.7, 0), (.7, .1), (0, .3)], STONE, [[0, 1, 2, 3]], 'stone' if near else 'plain')
    return finish(g, 'view_panel', level, wear, seed)

@piece
def tiled_wall(length=2.4, height=.92, depth=.50, wear=.5, seed=0, level='near'):
    """Low wall in blue and white tiles on both sides, stone foot and coping (Santa Luzia). Put pieces end to end; tiles are 15 cm, so lengths of .6 m meet without a cut tile."""
    g = Bag(); near = level == 'near'; L, h = length, height; n = max(1, round(L / .6)); w = L / n
    if near: stone(g, [((L, depth + .04, .13), (0, 0, .065), .010), ((L, depth + .14, .10), (0, 0, h - .05), .018)], seed)
    else: g.box((L, depth + .04, .13), T((0, 0, .065)), 'plain', STONE, 0); g.box((L, depth + .14, .10), T((0, 0, h - .05)), 'plain', STONE, 0)
    z0, z1 = .13, h - .10; u0, v0, u1, v1 = TILES; rows = [(z0, min(z1, z0 + .6))] + ([(z0 + .6, z1)] if z1 - z0 > .601 else [])
    for s in (1, -1):
        for i in range(n):
            for a, b in rows: x0, x1 = (-L / 2 + i * w) * s, (-L / 2 + (i + 1) * w) * s; y = s * depth / 2; g.quad([(x1, y, a), (x0, y, a), (x0, y, b), (x1, y, b)], (1, 1, 1), (u0 + .001, v0 + .002, u1 - .001, v0 + (v1 - v0) * (b - a) / .6 - .002), 'view')
    for s in (-1, 1): g.quad([(s * L / 2, s * depth / 2, z0), (s * L / 2, -s * depth / 2, z0), (s * L / 2, -s * depth / 2, z1), (s * L / 2, s * depth / 2, z1)][::-1], (.9, .9, .9), GLAZE, 'view')
    return finish(g, 'tiled_wall', level, wear, seed)

@piece
def telescope(colour=(.050, .075, .085), wear=.5, seed=0, level='near'):
    """Coin telescope on a post, 1.55 m, looks towards -Y; the visitor stands on the +Y side. No photo."""
    g = Bag(); near = level == 'near'; c = np.array(colour); n = 14 if near else 6; M = T((0, 0, 1.44)) @ Rot(4, 'X')
    g.lathe([(.17, 0), (.17, .03), (.10, .07), (.055, .12), (.055, 1.02), (.085, 1.06), (.085, 1.12), (.05, 1.16)] if near else [(.17, 0), (.06, .10), (.06, 1.14)], (0, 0, 0), 'plain', c, n)
    g.box((.17, .15, .22), T((0, 0, 1.24)), 'plain', c * 1.1, .02 if near else 0)
    def tube(y0, y1, r, col, x=0., z=0.): f = Bag(); f.lathe([(0, 0), (r, 0), (r, y0 - y1), (0, y0 - y1)] if not near else [(0, 0), (r * .9, 0), (r, .012), (r, y0 - y1 - .012), (r * .9, y0 - y1), (0, y0 - y1)], (0, 0, 0), 'plain', col, n); g.put(f, M @ T((x, y0, z)) @ Rot(90, 'X'))
    tube(.20, -.30, .095, c * 1.25)
    if near:
        tube(-.28, -.42, .105, (.03, .03, .032)); tube(.30, .19, .035, BLACK, 0, .02); g.box((.05, .05, .14), M @ T((.115, 0, -.02)), 'plain', c, .008); g.box((.05, .05, .14), M @ T((-.115, 0, -.02)), 'plain', c, .008)
        g.box((.09, .012, .11), T((0, .080, 1.25)), 'plain', np.array(STEEL) * .8, .004); g.box((.030, .010, .005), T((0, .088, 1.28)), 'plain', (.01, .01, .01), 0)      # coin slot
        for s in (-1, 1): g.tube([(s * .12, .04, 1.36), (s * .17, .10, 1.34), (s * .17, .15, 1.34)], .010, 6, 'plain', STEEL); g.tube([(s * .17, .14, 1.34), (s * .17, .24, 1.34)], .017, 8, 'plain', BLACK)
    return finish(g, 'telescope', level, wear, seed)

SET = dict(pier=pier, panel=panel, railing_frame=lambda **k: railing('frame', **k), railing_pickets=lambda **k: railing('pickets', **k), railing_post=railing_post, round_bench=round_bench, kiosk=kiosk, kiosk_green=lambda **k: kiosk(colour=(.020, .085, .050), **k), view_panel=view_panel, tiled_wall=tiled_wall, telescope=telescope)
