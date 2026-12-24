# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Draws the cast iron of the lift by formula (no photo pixels): six arcade panels and six belts with relief and real holes, the far pictures of the railings (strokes from iron.py), plain painted iron, riveted posts, soffit, concrete, wood.
uv run -q --with numpy --with pillow --with scipy python parts/lift/draw.py      writes tex/*.webp and cache/plates.npz (outlines for build.py)"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw
from iron import CAST, bend
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE/'tex'; CACHE = HERE/'cache'; TEX.mkdir(exist_ok=True); CACHE.mkdir(exist_ok=True)
W, PX = 2.9, 290.; B = W/4                      # panel width, pixels per metre, one bay between two columns
rng = np.random.default_rng(1902)
def blur(a, r):
    k = max(1, round(r)); a = a.astype(np.float32)      # three box blurs: Pillow cannot blur float pictures
    for ax in (0, 1)*3: c = np.cumsum(np.pad(a, [(k + 1, k) if i == ax else (0, 0) for i in (0, 1)], mode='edge'), ax, dtype=np.float64); a = ((np.take(c, range(2*k + 1, c.shape[ax]), ax) - np.take(c, range(c.shape[ax] - 2*k - 1), ax))/(2*k + 1)).astype(np.float32)
    return a
def noise(h, w, cells, seed, octaves=4):
    g = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); s = 1
    for o in range(octaves):
        n = cells*2**o; t = g.random((n, n)).astype(np.float32); t = np.pad(t, 2, mode='wrap'); im = Image.fromarray(t, 'F').resize((round(w*(n + 4)/n), round(h*(n + 4)/n)), Image.BICUBIC); a, b = round(2*h/n), round(2*w/n); out += np.asarray(im)[a:a + h, b:b + w]*s; s *= .5
    return (out - out.mean())/out.std()
class Plate:
    """x from 0 to w, z from 0 (capitals) to h. d: distance to the nearest hole (negative inside), up: relief in metres."""
    def __init__(s, h, w=W): s.h, s.w = h, w; s.Z, s.X = np.mgrid[h:0:-1/PX, 0:w:1/PX].astype(np.float32); s.d = np.full_like(s.X, 9.); s.up = np.zeros_like(s.X)
    def hole(s, f): s.d = np.minimum(s.d, f); return s
    def rib(s, f, w=.018, t=.016, keep=True): r = t*np.sqrt(np.clip(1 - (f/w)**2, 0, 1)); s.up = np.maximum(s.up, np.where(keep, r, 0)); return s
    def dot(s, x, z, r=.012, t=.012): return s.rib(np.hypot(s.X - x, s.Z - z), r, t)
    def disc(s, x, z, r): return np.hypot(s.X - x, s.Z - z) - r
    def foil(s, x, z, r, n, turn=0.):
        k = r*.5; return np.minimum.reduce([s.disc(x + k*math.sin(turn + i*math.tau/n), z + k*math.cos(turn + i*math.tau/n), r*(.5 if n > 3 else .54)) for i in range(n)])
    def ogive(s, x, a, z0, R):
        """Pointed arch of half width a, sides with radius R; straight below z0."""
        up = np.maximum(np.hypot(s.X - (x + a - R), s.Z - z0), np.hypot(s.X - (x - a + R), s.Z - z0)) - R; return np.where(s.Z > z0, up, np.abs(s.X - x) - a)
    def scalloped(s, x, a, z0, R, r=.018):
        """Opening whose edge is a row of small round bites."""
        f = s.ogive(x, a - r, z0, R); T = math.acos((R - a + r)/R)
        for t in np.arange(0, T, 1.92*r/R):
            for e in (-1, 1): f = np.minimum(f, s.disc(x - e*(R - a + r) + e*R*math.cos(t), z0 + R*math.sin(t), r))
        return f
    def saw(s, x, a, z0, h, r, bow=.03):
        """Lancet with clear teeth (110, 112): nearly straight sides from half width a to a point h higher, cut out of round bites of radius r that only just touch."""
        c = math.hypot(a, h); R = (c*c/4 + bow*bow)/(2*bow); m = np.array((a/2, h/2)); n = np.array((h, a))/c; o = m + n*(bow - R); t0, t1 = (math.atan2(q[1] - o[1], q[0] - o[0]) for q in ((a, 0), (0, h))); k = max(3, round(R*abs(t1 - t0)/(2.02*r))); T = np.linspace(t0, t1, 2*k + 1)[1::2]
        body = np.where(s.Z > z0, np.maximum(np.hypot(s.X - x - o[0], s.Z - z0 - o[1]), np.hypot(s.X - x + o[0], s.Z - z0 - o[1])) - R + r*1.05, np.abs(s.X - x) - a + r*1.05)
        return np.minimum.reduce([body] + [s.disc(x + g*(o[0] + (R - r)*math.cos(t)), z0 + o[1] + (R - r)*math.sin(t), r) for t in T for g in (-1, 1)])
    def lobes(s, x, z0, z1, a, b, r=.013):
        """Three-lobed head (110, 112): round middle of radius a on z1, two shoulders of radius b on z0, straight below, edge of small round bites."""
        f = np.minimum(np.maximum(np.hypot(s.X - x, np.maximum(s.Z - z1, 0)) - a, z0 - .02 - s.Z), np.minimum.reduce([np.hypot(s.X - x - g*(a + b*.42), np.maximum(s.Z - z0, 0)) - b for g in (-1, 1)] + [np.maximum(np.abs(s.X - x) - a, s.Z - z1)]))
        for c, z, q, t0, t1 in ((x, z1, a, .15, math.pi - .15), (x + a + b*.42, z0, b, 0, 1.9), (x - a - b*.42, z0, b, math.pi - 1.9, math.pi)):
            for t in np.linspace(t0, t1, max(3, round((t1 - t0)*q/(2*r)))): f = np.minimum(f, s.disc(c + q*math.cos(t), z + q*math.sin(t), r))
        return f
    def arcs(s, xs, z0, R, zmax=9, w=.016, t=.014):
        """Rings that cross each other, the ground of every Gothic pattern here."""
        for x in xs: s.rib(np.hypot(s.X - x, s.Z - z0) - R, w, t, (s.Z > z0) & (s.Z < zmax))
        return s
    def ring(s, x, z, r, w=.016, t=.02): return s.rib(s.disc(x, z, r), w, t)
    def flower(s, x, z, r=.05): 
        for i in range(6): s.dot(x + r*.5*math.sin(i*math.pi/3), z + r*.5*math.cos(i*math.pi/3), r*.42, .02)
        return s.dot(x, z, r*.3, .03)
    def poly(s, pts):
        """Distance to a broken line."""
        d = np.full_like(s.X, 9.)
        for (a, b), (c, e) in zip(pts, pts[1:]): u, v = c - a, e - b; t = np.clip(((s.X - a)*u + (s.Z - b)*v)/(u*u + v*v + 1e-9), 0, 1); d = np.minimum(d, np.hypot(s.X - a - t*u, s.Z - b - t*v))
        return d
    def line(s, pts, w=.014, t=.016): return s.rib(s.poly(bend(np.array(pts)*100)/100 if len(pts) > 3 else pts), w, t)
    def leaf(s, x, z, r):
        """Leafy rosette over a hole, iron again where it stands: four long pointed leaves over the lobes, four shorter ones between them that hold it, a flower in the middle (112)."""
        a = np.arctan2(s.X - x, s.Z - z); q = np.hypot(s.X - x, s.Z - z); t = np.abs((a/(math.pi/4)) % 1 - .5)*2; t = 1 - t; t = np.where(np.isfinite(t), t, 0)            # t: 0 on the middle of a leaf, 1 between two
        edge = r*(1.02 - .46*t**.85)*(1 - .07*np.abs(np.sin(20*a))*(t > .15)); f = q - edge; s.d = np.where(q < r*1.1, np.maximum(s.d, -f), s.d); up = .034 - .014*q/r - .016*np.clip((t - .72)/.28, 0, 1)*np.clip(q/(.3*r), 0, 1) - .007*np.clip(1 - t/.14, 0, 1)*(q > .25*r) - .010*np.clip(1 + f/(.10*r), 0, 1)
        s.up = np.where(f < 0, up, s.up)
        return s.dot(x, z, r*.10, .046)
    def lily(s, x, z, k=1.):
        """Fleur-de-lis, the bar at z, about 24 cm high."""
        f = np.maximum(s.disc(x - .060*k, z + .075*k, .088*k), s.disc(x + .060*k, z + .075*k, .088*k)); s.up = np.maximum(s.up, .028*np.sqrt(np.clip(-f/(.028*k), 0, 1))); s.dot(x, z + .150*k, .014*k, .024); s.line([(x - .042*k, z), (x + .042*k, z)], .012*k, .030)
        for g in (-1, 1): s.line([(x + g*a*k, z + b*k) for a, b in ((.012, 0), (.022, .055), (.045, .095), (.075, .100), (.090, .070), (.078, .045))], .016*k, .024); s.line([(x + g*a*k, z + b*k) for a, b in ((.010, 0), (.020, -.040), (.045, -.065), (.070, -.050))], .012*k, .020)
        return s.line([(x, z), (x, z - .080*k)], .013*k, .022)
col, mid = [i*B for i in range(5)], [(i + .5)*B for i in range(4)]; six = np.arange(6)*math.pi/3
def rad(a, h): return (a*a + h*h)/(2*a)           # side radius of a pointed arch, half width a, height h
def frame(p): return p.rib(np.abs(p.Z - p.h + .03), .014, .012).rib(np.minimum(p.X, p.w - p.X), .02, .012)
def panel(k):
    """Bottom to top, after 110, 112 and 302; x over the columns is col, between them mid."""
    p = Plate((1.65, 1.49, 1.58, 1.56, 1.57, 1.49)[k])
    def og(x, a, z0, h): return p.ogive(x, a, z0, rad(a, h))
    def bold(f, keep=True): p.rib(f, .034, .012, keep); return p.rib(f, .011, .024, keep)
    def arcade(n, z, foot, h=.12, keep=True):                  # blind arcade under the upper edge: crossing arches on thin columns
        for j in range(4*n + 1):
            x = j*B/n; p.rib(og(x, B/n, z, h), .010, .013, (p.Z > z) & keep); d = abs((x/B + .5*(k != 0)) % 1 - .5) if k != 2 else abs((x/B/2) % 1 - .5)
            p.rib(np.abs(p.X - x), .009, .013, (p.Z < z) & (p.Z > foot(d)) & keep); p.dot(x, z, .022, .02)
    if k == 0:
        for x in mid:
            p.hole(p.foil(x, .59, .095, 4)); p.ring(x, .59, .118); bold(og(x, .335, .14, .71)); p.rib(og(x, .30, .14, .28), .014, .016); p.dot(x, .185, .045, .03); p.dot(x, .185, .02, .045)
            for g in (-1, 1):
                p.line([(x, .42), (x + g*.03, .31), (x + g*.10, .22), (x + g*.17, .17)], .012, .014)
                for a in (.45, .95, 1.4): q, z = x + g*.235*math.sin(a), .13 + .25*math.cos(a); [p.dot(q + .02*math.sin(t), z + .02*math.cos(t), .015, .02) for t in (0, 2.1, 4.2)]
        for x in np.arange(B/4, W, B/2):
            f = np.minimum.reduce([p.ogive(x, .056, .045, rad(.056, .092)), np.where(p.Z < .06, p.disc(x - .082, -.018, .066), 9), np.where(p.Z < .06, p.disc(x + .082, -.018, .066), 9), np.maximum(np.abs(p.X - x) - .10, p.Z - .012)]); p.hole(f); p.rib(f - .022, .013, .015); p.rib(og(x, .165, 0, .215), .010, .013); [p.dot(x + g*.158, .125 + d, r, .02) for g in (-1, 1) for d, r in ((0, .017), (.028, .012))]
        for x in mid: [p.dot(x, .010 + .045*j, .030 - .004*j, .032) for j in range(3)]                    # drop between the twin openings
        for x in col:
            for g, z in ((-.088, .845), (.088, .845), (0, .70)): p.hole(p.foil(x + g, z, .072, 3, math.pi*(g == 0))); p.rib(p.foil(x + g, z, .092, 3, math.pi*(g == 0)), .010, .012)
            p.ring(x, .80, .195, .020, .024); p.lily(x, 1.43, 1.15)
            for g in (-1, 1): bold(p.poly([(x + g*B/2*t, .85 + .49*(1 - t)**1.8) for t in np.linspace(0, 1, 9)]))
            for g in (-1, 1): [p.dot(x + g*q_, z_, r_, .018) for q_, z_, r_ in ((.075, 1.26, .020), (.115, 1.16, .017), (.165, 1.06, .015), (.235, .965, .013))]            # crockets on the gables
        arcade(6, 1.47, lambda d: .88 + .49*(2*d)**1.8)
    if k in (1, 5):                                 # pendants between small lancets, crossing arches, roses over the columns
        z, r, zt, rt, top = ((.93, .225, .74, .095, 1.44), (1.05, .205, .48, .080, 1.44))[k == 5]
        for i in range(8): x = (i + .5)*B/2; p.hole(p.saw(x, .150, 0, (.46, .385)[k == 5], (.017, .0195)[k == 5], .022)); p.rib(og(x, .150, 0, (.50, .47)[k == 5]), .010, .014); p.rib(og(x, .172, 0, (.56, .53)[k == 5]), .007, .010)
        for x in mid:
            p.hole(p.foil(x, zt, rt, 3)); p.ring(x, zt, rt + .022, .014, .016); p.rib(p.foil(x, zt, rt + .016, 3), .008, .012); [p.dot(x, -.01 + .04*j, .026 - .004*j, .03) for j in range(3)]
            if k == 5:
                p.hole(np.minimum.reduce([p.disc(x, .82 + z_, r_) for z_, r_ in ((.075, .024), (-.075, .022))] + [p.disc(x + g*.018, .82, .028) for g in (-1, 1)] + [np.maximum(np.abs(p.X - x) - .013, np.abs(p.Z - .82) - .12)])); p.rib(np.maximum(p.disc(x - .16, .82, .225), p.disc(x + .16, .82, .225)), .012, .016)
                for g in (-1, 1): p.line([(x + g*.30, .15), (x + g*.24, .42), (x + g*.13, .58), (x + g*.13, .62), (x + g*.03, .645), (x, .66)], .012, .015); p.line([(x + g*q, z_) for q, z_ in ((.13, .62), (.155, .66), (.10, .72), (.115, .80), (.05, .98), (0, 1.02))], .009, .013); p.rib(p.foil(x + g*.13, 1.40, .15, 3, math.pi), .009, .012, np.abs(p.X - x) > .02); [p.dot(x + g*.07 + e, 1.34 + d, .022, .018) for e, d in ((-.022, 0), (.022, 0), (0, .03), (0, -.03))]
            else:
                p.rib(p.foil(x, 1.24, .20, 4), .012, .014); p.line([(x + g*q, z_) for g in (-1, 1) for q, z_ in ((0, 1.02), (.07, 1.09), (.10, 1.17), (.055, 1.22), (0, 1.225))][:5], .010, .013); p.line([(x - q, z_) for q, z_ in ((0, 1.02), (.07, 1.09), (.10, 1.17), (.055, 1.22), (0, 1.225))], .010, .013); [p.dot(x + e, 1.27 + d, .020, .02) for e, d in ((0, 0), (.03, .02), (-.03, .02), (0, .045))]; p.rib(og(x, .30, 0, .60), .012, .014)
        for x in col:
            p.ring(x, z, r + .030, .022, .024); bold(og(x, B, 0, top))
            if k == 5:                              # four round lobes in a ring, iron between them, a leafy rosette that joins them (112)
                four = np.minimum.reduce([p.disc(x + .143*math.sin(a), z + .143*math.cos(a), .074) for a in np.arange(4)*math.pi/2]); p.hole(four); p.hole(np.maximum.reduce([p.disc(x, z, r + .008), .022 - four, .165 - np.hypot(p.X - x, p.Z - z)])); p.rib(four - .011, .010, .018); p.leaf(x, z, .118)
            else:
                net = np.minimum.reduce([np.abs(p.disc(x, z, .058))] + [np.maximum(np.abs((p.X - x)*math.cos(a) - (p.Z - z)*math.sin(a)), .058 - np.hypot(p.X - x, p.Z - z)) + 9*(np.hypot(p.X - x, p.Z - z) > .125) for a in six[:3]] + [np.abs(p.disc(x + (.150 + .035*(i % 2))*math.sin(a), z + (.150 + .035*(i % 2))*math.cos(a), .040)) for i, a in enumerate(np.arange(12)*math.pi/6)])
                p.hole(p.disc(x, z, r)); p.d = np.where(p.disc(x, z, r) < 0, np.maximum(p.disc(x, z, r), .010 - net), p.d); p.rib(net, .010, .012, p.disc(x, z, r) < 0)
    if k == 4:                                      # two great arches; rose: three trefoils in a ring, a six-pointed interlaced star round them, cusped lobes outside (112)
        zc, r = .83, .275
        for x in mid: p.hole(p.saw(x, .285, 0, .585, .024, .055)); p.rib(og(x, .315, 0, .64), .012, .016); p.rib(og(x, .345, 0, .70), .008, .012)
        for x in (B, 3*B):
            bold(og(x, B - .02, 0, 1.24)); p.ring(x, zc, r + .030, .022, .024); p.ring(x, zc, r + .062, .009, .014); p.hole(np.maximum(np.maximum(-(p.Z - .26), p.Z - .39), np.abs(p.X - x) - (p.Z - .26)*.45)); s = p.disc(x, zc, r) < 0; T = np.arctan2(p.X - x, p.Z - zc); q_ = np.hypot(p.X - x, p.Z - zc)
            net = np.minimum.reduce([np.abs(p.foil(x + .068*math.sin(a), zc + .068*math.cos(a), .062, 3, a)) for a in six[1::2]] + [np.abs(q_ - .140)] + [np.abs(q_ - .190 - e*.048*np.cos(3*T)) for e in (-1, 1)] + [np.abs(p.foil(x + .205*math.sin(a), zc + .205*math.cos(a), .072, 3, a)) for a in six])
            p.hole(p.disc(x, zc, r)); p.d = np.where(s, np.maximum(p.disc(x, zc, r), .009 - net), p.d); p.rib(net, .010, .015, s)
        arcade(4, 1.18, lambda d: 0, .32, np.minimum.reduce([og(x, B - .02, 0, 1.24) for x in (B, 3*B)]) > .03)
    if k == 2:                                      # fourth storey and top room (110, 112): three-lobed openings, rose of four circles, drops, blind clusters of four-leaf circles between the arches
        for x in mid:
            p.hole(p.lobes(x, .085, .215, .108, .108))
            for e, w_, t_ in ((.035, .009, .013), (.058, .009, .013)): p.rib(p.lobes(x, .085, .215, .108 + e, .108 + e*.8, .0005), w_, t_)
            p.rib(p.disc(x, .02, .372), .012, .017, p.Z > .10)
        for x in (B, 3*B):
            bold(og(x, B - .02, .06, .95)); p.rib(og(x, B - .055, .06, .905), .010, .015); p.rib(og(x, B - .10, .06, .64), .014, .019); p.rib(og(x, B - .13, .06, .60), .008, .012)
            p.ring(x, .465, .225, .020, .024); four = [p.disc(x + .143*math.sin(a), .465 + .143*math.cos(a), .072) for a in np.arange(4)*math.pi/2]; diag = np.minimum(np.abs(p.X - x - p.Z + .465), np.abs(p.X - x + p.Z - .465))*.707
            for c_ in four: p.hole(c_); p.rib(c_ - .012, .011, .018)
            p.hole(np.maximum.reduce([p.disc(x, .465, .205)] + [.024 - c_ for c_ in four] + [.012 - diag, .10 - np.hypot(p.X - x, p.Z - .465)])); p.rib(diag, .012, .016, np.hypot(p.X - x, p.Z - .465) < .21); p.leaf(x, .465, .092)
            for g in (-1, 1):
                p.hole(p.foil(x + g*.128, .83, .060, 4)); p.ring(x + g*.128, .83, .078, .012, .018)
                for (x0, z0, r0), (x1, z1), real in (((.262, .765, .045), (.55, .44), True), ((.265, .625, .040), (.13, .690), False), ((.42, .455, .042), (.57, .315), False)):            # drops: a round head that runs out to a point
                    u, v = x1 - x0, z1 - z0; t_ = np.clip(((g*(p.X - x) - x0)*u + (p.Z - z0)*v)/(u*u + v*v), 0, 1); f = np.hypot(g*(p.X - x) - x0 - t_*u, p.Z - z0 - t_*v) - r0*(1 - t_)**.8; p.rib(f - .008, .010, .016); real and p.hole(f)
        for x in (0, 2*B, 4*B):
            p.rib(np.maximum(p.disc(x - .13, .93, .475), p.disc(x + .13, .93, .475)), .018, .022)
            for q_, z_ in ((0, .93), (-.215, .93), (.215, .93), (-.108, 1.112), (.108, 1.112), (-.108, .748), (.108, .748)): p.ring(x + q_, z_, .100, .012, .020); p.rib(p.foil(x + q_, z_, .088, 4), .009, .014)
            for g in (-1, 1): bold(p.poly([(x + g*B*t_, 1.03 + .46*(1 - t_)**1.7) for t_ in np.linspace(0, 1, 11)]))
        arcade(3, 1.49, lambda d: 1.04 + .46*(1 - np.clip(d, 0, 1))**1.7, .07)
    if k == 3:                                      # fifth from the street (110): toothed lancets, trefoils over the columns, one long wave, hearts with a shield
        for x in mid:
            p.hole(p.saw(x, .275, .05, .60, .019, .075)); p.rib(og(x, .305, .05, .67), .010, .014)
            for g in (-1, 1): bold(np.where(p.Z > 1.33, p.disc(x + g*.168, 1.33, .182), 9), (p.X - x)*g > 0); bold(p.poly([(x + g*q_, z_) for q_, z_ in ((0, .985), (.10, 1.05), (.22, 1.15), (.31, 1.25), (.35, 1.33))])); p.rib(np.where(p.Z > 1.24, p.disc(x + g*.155, 1.33, .135), 9), .010, .014, (p.X - x)*g > .02); p.line([(x + g*.27, 1.21), (x + g*.13, 1.19), (x + g*.13, 1.13), (x + g*.07, 1.05), (x, 1.02)], .010, .013)
            p.lily(x, 1.24, .95)
        for x in col:
            p.hole(p.foil(x, .70, .118, 3)); p.ring(x, .70, .142, .018, .022); p.rib(p.foil(x, .70, .130, 3), .008, .012); bold(og(x + B/2, B/2, .05, .77)); bold(og(x - B/2, B/2, .05, .77))
            for g in (-1, 1): bold(p.poly([(x + g*t_*B/2, .885 + .065*(1 - math.cos(math.pi*t_))/2) for t_ in np.linspace(0, 1, 9)])); p.rib(p.poly([(x + g*t_*B/2, .87 - .06*t_*t_) for t_ in np.linspace(0, 1, 7)]), .011, .016)
            p.line([(x - .19, .93), (x - .05, .935), (x, .975), (x + .05, .935), (x + .19, .93)], .009, .013); p.line([(x, 1.26), (x - .11, 1.10), (x - .24, .97)], .009, .012); p.line([(x, 1.26), (x + .11, 1.10), (x + .24, .97)], .009, .012)
    return frame(p)
def belt(k):
    p = Plate(.66); q = p.Z - .33
    def lens(x, z, a, l, w): c, s = math.cos(a), math.sin(a); u, v = (p.X - x)*c + (p.Z - z)*s, -(p.X - x)*s + (p.Z - z)*c; R = rad(w, l); return np.maximum(np.hypot(u, v - w + R), np.hypot(u, v + w - R)) - R
    if k == 0:                                      # 110: a closed row of four-leaf flowers, twigs between the leaves
        for x in col + mid:
            hit = x in mid
            for g in (-1, 1):
                for e in (-1, 1):
                    if hit: a = g*e*.72; X, Z = x + g*.155, .33 + e*.135; p.rib(lens(X, Z, a, .205, .078), .014, .019); p.rib(lens(X, Z, a, .15, .034), .009, .012)
                    else: p.line([(x, .33 + e*.255), (x + g*.045, .33 + e*.16), (x + g*.03, .33 + e*.07), (x + g*.10, .33)], .011, .014); p.dot(x + g*.05, .33 + e*.15, .018, .017)
            p.dot(x, .33, .024, .02)
    elif k == 1:                                    # 110: upright ovals with four cusps under crossing round arches
        for x in np.arange(0, W + .1, B/3):
            f = (np.hypot((p.X - x)/.098, (p.Z - .33)/.150) - 1)*.115; p.rib(f, .012, .017); p.rib(f + .022, .006, .010); [p.line([(x + g*.092, .33 + e*.060), (x + g*.070, .33 + e*.045), (x + g*.082, .33 + e*.022)], .008, .014) for g in (-1, 1) for e in (-1, 1)]
            for g in (-1, 1): h_ = (p.Z - .33)*g; p.rib(np.hypot(p.X - x, h_ - .045) - .186, .010, .015, (f > .004) & (h_ > .06)); p.rib(np.hypot(p.X - x, h_ - .045) - .206, .006, .010, (f > .004) & (h_ > .06)); p.dot(x + B/6, .33 + g*.232, .012, .012)
    elif k == 2:                                    # 110: three long waves that touch, a cusped foil under every crest
        for z, s in ((.475, 1), (.33, -1), (.185, 1)):
            c, w_ = np.cos(p.X*math.tau/B), math.tau/B; f = np.abs(p.Z - z - s*.072*c)/np.sqrt(1 + (.072*w_*np.sin(p.X*w_))**2); p.rib(f, .013, .020); p.rib(np.abs(f - .021), .006, .011)
            for x in (col if s > 0 else mid): [p.rib(p.disc(x + e*q_, z + .072 - d_, r_), .009, .015, p.Z > z + .072 - d_ - .01) for e in (-1, 1) for q_, d_, r_ in ((0, .085, .052), (.112, .118, .040), (.205, .128, .034))]
            for x in (mid if s > 0 else col): [p.rib(p.disc(x + e*q_, z - .072 + d_, r_), .009, .015, p.Z < z - .072 + d_ + .01) for e in (-1, 1) for q_, d_, r_ in ((.112, .118, .040), (.205, .128, .034))]
    elif k == 3:                                    # 110: a round arch on thin shafts over every lily, crossing arches above
        for x in np.arange(B/4, W, B/2):
            for g in (-1, 1): p.line([(x + g*q_, z_) for q_, z_ in ((.13, .07), (.155, .13), (.158, .24), (.14, .33), (.10, .335), (.112, .39), (.09, .44), (.05, .475), (0, .487))], .010, .017); p.line([(x + g*q_, z_) for q_, z_ in ((.181, .07), (.176, .30), (.13, .42), (.06, .52), (-.06, .575))], .011, .018)
            p.lily(x, .205, 1.12)
    elif k == 4:                                    # 112: pointed lozenges side by side, each with four cusps
        h = B/6
        for x in np.arange(h, W, B/3):
            for g in (-1, 1):
                for e in (-1, 1): p.line([(x + e*h*q_, .33 + g*z_) for q_, z_ in ((1, 0), (.98, .055), (.86, .105), (.55, .15), (.24, .19), (0, .245))], .013, .018); p.line([(x + e*h*q_, .33 + g*z_) for q_, z_ in ((.80, 0), (.78, .05), (.42, .075), (.44, .115), (0, .185))], .008, .012)
            p.line([(x + h, .33), (x + h, .33)], .02, .02)
        for x in np.arange(0, W + .1, B/3): [p.line([(x + e*h*.45, .33 + g*.262), (x, .33 + g*.16)], .010, .013) for g in (-1, 1) for e in (-1, 1)]
    else:                                           # 112 laid flat: two rows of long pointed lenses, their arcs run on and cross between them, a heart in every lens; the band is .56 m high here and .66 on the sheet
        t = lambda z_: (z_ - 30.64)/.56*.66
        for x in [-B/2] + mid + [W + B/2]:
            for z0, g, R in ((31.10, -1, .52), (30.94, 1, .40), (30.90, -1, .40), (30.77, 1, .52)):
                f = np.hypot(p.X - x, (p.Z - t(z0 + g*R))/1.18) - R; keep = (np.abs(p.X - x) < .46) & (np.abs(q) < .262) & ((p.Z - t(z0 + g*R))*g < 0); p.rib(f, .015, .026, keep); p.rib(f + .024, .006, .012, keep)
            for z0, g in ((31.066, 1), (30.80, -1)): [p.line([(x + e*.075, t(z0) + g*.022), (x + e*.030, t(z0) + g*.018), (x, t(z0) - g*.012)], .009, .018) for e in (-1, 1)]
            for z0, g in ((30.962, 1), (30.875, -1)): [p.line([(x + e*.040, t(z0) - g*.010), (x, t(z0) + g*.016)], .009, .016) for e in (-1, 1)]
        for x in col: [p.line([(x + e*.10, t(30.935)), (x + e*.045, t(30.935) + g*.02), (x, t(30.935) + g*.075)], .009, .016) for e in (-1, 1) for g in (-1, 1)]
    for x in np.arange(.06, W, .139): p.dot(x, .032, .020, .012); p.dot(x, .628, .020, .012)
    return p.rib(np.abs(np.abs(q) - .268), .010, .012)
def trace(d, step):
    """Outlines of d = 0 by marching squares; returns closed rings (n, 2) in pixels."""
    a = d[::step, ::step]; a = np.where(np.abs(a) < 1e-5, 1e-5, a); H, Wd = a.shape; nxt = {}
    def cut(p, q): t = a[p]/(a[p] - a[q]); return (p[0] + t*(q[0] - p[0]), p[1] + t*(q[1] - p[1]))
    s = a < 0; cells = np.argwhere((s[:-1, :-1].astype(int) + s[1:, :-1] + s[:-1, 1:] + s[1:, 1:]) % 4 > 0)
    for i, j in cells:
        c = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; e = [(c[k], c[(k + 1) % 4]) for k in range(4)]; inn = [k for k in range(4) if s[c[k]] and not s[c[(k + 1) % 4]]]; out = [k for k in range(4) if not s[c[k]] and s[c[(k + 1) % 4]]]
        for k in inn:                               # hole on the left
            o = min(out, key=lambda o: (k - o) % 4); nxt[tuple(sorted(e[k]))] = (tuple(sorted(e[o])), cut(*sorted(e[k])))
    rings = []
    while nxt:
        k0, (k, p) = nxt.popitem(); r = [p]
        while k != k0 and k in nxt: k, p = nxt.pop(k); r.append(p)
        rings.append(np.array(r)*step)
    return rings
def thin(r, tol):
    """Douglas-Peucker on a ring."""
    def dp(p):
        if len(p) < 3: return p[:1]
        a, b = p[0], p[-1]; n = b - a; L = np.hypot(*n); d = np.abs((p[:, 0] - a[0])*n[1] - (p[:, 1] - a[1])*n[0])/L if L > 1e-9 else np.hypot(*(p - a).T); i = int(d.argmax())
        return np.vstack([dp(p[:i + 1]), dp(p[i:])]) if d[i] > tol else p[:1]
    i = int(np.hypot(*(r - r[0]).T).argmax()); return np.vstack([dp(r[:i + 1]), dp(np.vstack([r[i:], r[:1]]))])
def area(r): return abs(np.sum(r[:, 0]*np.roll(r[:, 1], -1) - r[:, 1]*np.roll(r[:, 0], -1)))/2
PAINT = np.array((.285, .287, .268))                # linear, clean mid grey as in 110, 112 and 302, a touch warm for the light that comes back from the street in the shade
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a*12.92, 1.055*a**(1/2.4) - .055)
def save(name, a, q=82): Image.fromarray((np.clip(a, 0, 1)*255 + .5).astype(np.uint8)).save(TEX/f'{name}.webp', quality=q, method=5, alpha_quality=90)
def normal(up, px): gy, gx = np.gradient(up*px); n = np.stack([-gx, gy, np.ones_like(up)], -1); return n/np.linalg.norm(n, axis=-1, keepdims=True)*.5 + .5
def iron(h, w, seed, up=None, px=512., old=1.):
    """Old gloss paint on cast iron: colour, relief, roughness. Greasy and chalky fields, rain streaks, dirt in the hollows, rust that runs down from rivets and edges."""
    n, f = noise(h, w, 3, seed), noise(h, w, 40, seed + 1, 3); field = np.clip(.5 + .75*noise(h, w, 5, seed + 13, 4), 0, 1); c = (1 + .03*n + .02*f)*(.93 + .14*field); u = f*.00012 + noise(h, w, 9, seed + 2, 2)*.00015            # field: 1 chalky and pale, 0 greasy and darker
    if up is not None: k = blur(up, .022*px) - up; c *= np.clip(1 - 26*np.clip(k, 0, .02) + 6*np.clip(-k, 0, .02), .45, 1.18); u = u + up
    s = noise(h, w, 60, seed + 8, 2)[:1]*.7 + noise(h, w, 25, seed + 9, 2)[1:2]*.5; s = np.clip(s*np.clip(.5 + noise(h, w, 4, seed + 10, 3)*.6, 0, 1.5), -1.6, 1.6); c *= 1 + .06*s            # rain streaks and dust, upright
    rust = (np.clip(1.5*noise(h, w, 18, seed + 5, 4) - 3.2, 0, 1) + .8*(noise(h, w, 70, seed + 11, 2) > 3.0)*(n > -.2))[..., None].clip(0, 1)*old; col = PAINT*c[..., None]; col = col*(1 - .7*rust) + np.array((.150, .074, .030))*.7*rust; wet = 0
    if up is not None:                              # runs: every rivet that lost its paint bleeds downwards, 4 to 16 cm, thinner as it goes
        lip = np.clip(up/max(up.max(), 1e-6) - .45, 0, 1)*(np.clip(1.4*noise(h, w, 12, seed + 7, 2) - .55, 0, 1)); run = np.zeros((h, w), np.float32); a = lip*1.8; keep = .5**(1/(.045*px)); g = np.clip(.5 + .5*noise(h, w, 90, seed + 14, 2)[:1], 0, 1)
        for i in range(2*h): run[i % h] = np.maximum(a[i % h], run[(i - 1) % h]*(keep - .012*(1 - g[0])))
        run = np.clip(blur(run, .0025*px)*1.1, 0, 1)*np.clip(1 - up/.02, .45, 1); wet = run; run = .85*old*run[..., None]; col = col*(1 - run) + np.array((.150, .070, .030))*run
    grime = np.clip(noise(h, w, 6, seed + 12, 5) - .7, 0, 1)[..., None]; col = col*(1 - .17*grime) + np.array((.125, .100, .072))*.17*grime            # brown dirt in patches
    return col, u, np.clip(.30 + .30*field + .05*n + .03*f + .3*rust[..., 0] + .22*wet + .22*grime[..., 0], .20, .92)            # greasy fields shine, chalky ones do not
def orm(r, m=0.): return np.stack([np.ones_like(r), r, np.full_like(r, m)], -1)
def plates():
    A = 2048; col, nor, rgh = np.tile(PAINT, (A, A, 1)).astype(np.float32), np.full((A, A, 3), .5, np.float32), np.full((A, A), .5, np.float32); nor[..., 2] = 1; out = {}; y = [8, 8]
    items = [(f'P{k}', panel(k)) for k in range(6)] + [(f'B{k}', belt(k)) for k in range(6)]
    for n, (name, p) in enumerate(items):
        c = 0 if y[0] <= y[1] else 1; x0, y0 = 12 + c*1020, y[c]; h, w = p.X.shape; y[c] += h + 16; assert y[c] < A, 'sheet full'
        co, u, r = iron(h, w, 50 + n, p.up*(2.5 if name[0] == 'B' else 1.9), PX, .6); edge = np.clip(p.d/.02, 0, 1)[..., None]; co = co*(.62 + .38*edge); g = 6; sl = (slice(y0 - g, y0 + h + g), slice(x0 - g, x0 + w + g)); pad = lambda a: np.pad(a, ((g, g), (g, g)) + ((0, 0),)*(a.ndim - 2), mode='edge')
        col[sl], nor[sl], rgh[sl] = pad(co), pad(normal(u, PX)), pad(r); out[name + '_rect'] = np.array((x0/A, 1 - (y0 + h)/A, w/A, h/A, p.w, p.h))
        for lod, step, tol, least in (('n', 2, .9, 40), ('f', 4, 7, 600)):
            d = np.pad(p.d, 0); d[0], d[:, 0], d[:, -1] = np.maximum(d[0], .01), np.maximum(d[:, 0], .01), np.maximum(d[:, -1], .01); d[-step*2:] = np.maximum(d[-step*2:], .01) if name[0] == 'B' else d[-step*2:]
            low = p.d[-1] < 0                       # openings that run out at the capitals: closed along the bottom, build.py leaves them open below
            q = d.copy(); q[-1 - (h - 1) % step:] = .01; rings = [thin(r_, tol) for r_ in trace(q, step) if area(r_) > least]; rings = [r_ for r_ in rings if len(r_) > 2]
            out[f'{name}_{lod}'] = np.vstack([np.c_[np.full(len(r_), i), r_[:, 1]/PX, p.h - r_[:, 0]/PX] for i, r_ in enumerate(rings)]) if rings else np.zeros((0, 3))
    L_ = np.array((-.45, .55, .70)); lit = col*np.clip((nor*2 - 1) @ (L_/np.linalg.norm(L_))/.7, .25, 1.9)[..., None]; save('orn_f', srgb(lit.reshape(A//2, 2, A//2, 2, 3).mean((1, 3))), 80)            # light version: relief painted in
    save('orn_c', srgb(col)); save('orn_n', nor, 84); save('orn_r', orm(rgh)[::2, ::2], 75); np.savez(CACHE/'plates.npz', **out); print('plates', {k: len(v) for k, v in out.items() if k.endswith(('_n', '_f'))})
def lace():
    """Far pictures of every casting in iron.py: one row each, endless sideways over 4.2 m. cache/lace.npz: name -> lower v, height in v, low and high edge in m, width in m, repeats."""
    H, Wd, PZ, S = 2816, 1024, 1.76, 4; al, up, dark, row, y = *(np.zeros((H, Wd), np.float32) for _ in range(3)), {}, 2
    for name, c in CAST.items():
        q = np.vstack([a for a, _ in c['s']]); lo, hi = min(0, math.floor(q[:, 1].min() - 1)), math.ceil(max(c['h'], q[:, 1].max() + .5)); w = c['p'] if q[:, 0].max() < c['p'] + 5 else q[:, 0].max() + 1; n = round(420/w); h = round((hi - lo)*PZ); sx, sz = Wd*S/n/w, h*S/(hi - lo)
        im = Image.new('L', (Wd*S, h*S)); d = ImageDraw.Draw(im); im2 = Image.new('L', im.size); ink = ImageDraw.Draw(im2); oval = lambda x, z, r: d.ellipse((x - r*sx, z - r*sz, x + r*sx, z + r*sz), 255)
        for k in range(-1, n + 1):
            T = lambda a: ((a[0] + k*w)*sx, (hi - a[1])*sz)
            for p, b in c['s']:
                g = np.gradient(p, axis=0); g /= np.maximum(np.hypot(*g.T), 1e-9)[:, None]; g = np.c_[-g[:, 1], g[:, 0]]*b[:, None]/2
                for i in range(len(p) - 1): d.polygon([T(p[i] + g[i]), T(p[i + 1] + g[i + 1]), T(p[i + 1] - g[i + 1]), T(p[i] - g[i])], 255)
                for a, r in zip(p, b/2): oval(*T(a), r)
            for x, z, r in c['b']: oval(*T((x, z)), r)
            for q, b in c.get('v', ()): [ink.line([T(q[i]), T(q[i + 1])], 255, max(1, round((b[i] + b[i + 1])/2*sx))) for i in range(len(q) - 1)]
            for x, z, r, m in c['f']: [oval(*T((x + r*.55*math.cos(i*math.tau/m), z + r*.55*math.sin(i*math.tau/m))), r*.4) for i in range(m)]
        a = np.asarray(im, np.float32).reshape(h, S, Wd, S).mean((1, 3))/255; al[y:y + h] = a; e = np.asarray(im2, np.float32).reshape(h, S, Wd, S).mean((1, 3))/255; dark[y:y + h] = e; up[y:y + h] = .010*np.sqrt(np.clip(blur(a, 1)*1.6 - .6, 0, 1))*(1 - .7*e); row[name] = (1 - (y + h)/H, h/H, lo/100, hi/100, w/100, n); y += h + 8; assert y <= H, 'sheet full'
    co, u, r = iron(H, Wd, 90, up, 244, .45); co = co*(1 - .42*dark)[..., None]; save('lace_c', np.dstack([srgb(co*.92), al]), 86); save('lace_n', normal(up, 244)[::2, ::2], 78); k = np.dstack([co*.9, al]).reshape(H//2, 2, Wd//2, 2, 4).mean((1, 3)); save('lace_f', np.dstack([srgb(k[..., :3]), k[..., 3]]), 86); np.savez(CACHE/'lace.npz', **{k: np.array(v) for k, v in row.items()}); print('lace', y)
    n = 512; yy, xx = np.mgrid[0:n, 0:n]/n*4; w = np.zeros((n, n)); lit = np.ones((n, n))            # chain link: four by four straight diamonds, 13 x 9 cm (112, 322)
    for e in (1, -1): d = np.abs((xx + e*yy + .5) % 1 - .5); a = np.clip((.017 - d)*n/4/1.4 + .5, 0, 1); lit = np.where(a > w, 1 + .25*(1 - d/.03), lit); w = np.maximum(w, a)
    save('wire_c', np.dstack([srgb(PAINT*1.1*lit[..., None]), w]), 90)
def rivet_field(h, w, px, cols, pitch, r=.020, up_=.015):
    y, x = np.mgrid[0:h, 0:w]/px; up = np.zeros((h, w), np.float32)
    for c in cols: d = np.hypot(x - c, (y + pitch/2) % pitch - pitch/2); up = np.maximum(up, up_*np.clip(1 - (d/r)**2, 0, 1))
    return up
def domed(co, up, px): d = up/up.max(); return co*(1 + .22*d - .70*np.clip(blur(d, .010*px) - d, 0, 1))[..., None]            # rivets stay visible in even light
def tiles():
    def put(name, col, u, r, px, q=80, m=0.): save(name + '_c', srgb(col), q); save(name + '_n', normal(u, px), q); save(name + '_r', orm(r, m)[::2, ::2], 72)
    co, u, r = iron(1024, 1024, 3, px=512); put('iron', co, u, r, 512)
    n, m_, f = noise(1024, 1024, 4, 41, 5), noise(1024, 1024, 13, 42, 5), noise(1024, 1024, 70, 43, 3); dirt = np.clip(.45*n + .5*m_ - .15, 0, 1.3)[..., None]; bare = np.clip((noise(1024, 1024, 34, 44, 5) - 2.15)*4, 0, 1)[..., None]; pale = np.clip((noise(1024, 1024, 34, 45, 4) - 2.0)*5, 0, 1)[..., None]
    co = PAINT*(1 + .03*f)[..., None]; co = co*(1 - .42*dirt) + np.array((.115, .078, .050))*.42*dirt; co = co*(1 - .8*pale) + np.array((.44, .43, .39))*.8*pale; co = co*(1 - .85*bare) + np.array((.20, .085, .032))*.85*bare; put('cast', co, f*.0002 - .0006*(bare + pale)[..., 0], np.clip(.42 + .16*m_ + .35*bare[..., 0], .18, .9), 1024)            # brackets: brown dirt, pale chips, bare rusty patches (112)
    n = noise(1024, 1024, 3, 6, 3); put('core', np.array((.043, .034, .030))*(1 + .025*n)[..., None], u*.4, np.clip(.40 + .02*n, 0, 1), 512)            # brown-grey paint of the closed middle
    px = 512/.55
    for name, cols in (('post', (.065, .485)), ('postr', (.065, .205, .345, .485))): up = rivet_field(1024, 512, px, cols, 1.1/8); co, u, r = iron(1024, 512, 11, up, px, .8); put(name, domed(co, up, px), u, r, px)            # post face .55 m wide, 1.1 m high, endless upwards; postr: four rows as on the lower floors and at the belts
    up = rivet_field(1024, 256, 1024, (.040, .210), 1/8, .020, .015).T; co, u, r = iron(256, 1024, 13, up, 1024, .8); put('flange', domed(co, up, 1024), u, r, 1024); up = rivet_field(1024, 256, 1024, (.026, .078, .172, .224), 1/12, .017, .015).T; put('bridge', domed(np.array((.078, .047, .034))*np.clip(1 + .30*noise(256, 1024, 6, 24, 5), .4, 1.7)[..., None], up, 1024)*(1 + .15*up/up.max())[..., None], u*0 + up, np.full((256, 1024), .62), 1024)            # flange seen from below: 1 m long, both edges riveted
    up = rivet_field(512, 1024, 512, (), 1); y, x = np.mgrid[0:512, 0:1024]/1024.; rows = np.zeros_like(up)
    for i, c in enumerate((.022, .056, .444, .478)): d = np.hypot((x + (i in (1, 2))/40 + 1/40) % (1/20) - 1/40, y - c); rows = np.maximum(rows, .014*np.clip(1 - (d/.0092)**2, 0, 1))            # double rows, 10 cm apart, staggered (231)
    rows += .006*((y < .06) | (y > .44)); co, u, r = iron(512, 1024, 21, rows, 512, .8); put('plate', domed(co, rows, 512), u, r, 512); red = np.array((.115, .050, .030))*(1 + .12*noise(512, 1024, 6, 22, 5))[..., None]; put('rust', domed(red*(co/PAINT), rows, 512), u, np.clip(r + .25, 0, 1), 512)               # riveted girder: whole height of the picture = depth of the girder, 2 m long
    y, x = np.mgrid[0:256, 0:1024]/512.; up = np.zeros((256, 1024), np.float32)
    for c, k in ((.46, 5), (.54, 5), (1.46, 3), (1.54, 3)):
        for j in range(k): up = np.maximum(up, .015*np.clip(1 - (np.hypot(x - c, y - (j + .5)*.5/k)/.019)**2, 0, 1))
    co, u, r = iron(256, 1024, 23, up, 512, .5); put('deck', domed(co, up, 512), u, r, 512)            # edge of the upper decks: upright double rows (085), 2 m long
    S = 2048; n = noise(S, S, 5, 31, 5); s = noise(S, S, 30, 32, 4); area = np.clip(.5 + .55*noise(S, S, 9, 34, 4), 0, 1.3); f = noise(S, S, 560, 33, 1); g = np.clip((f*(.75 + .35*area) - 1.95)*2.2, 0, 1); warm = np.clip(.5 + .5*noise(S, S, 4, 35, 3), 0, 1)[..., None]
    co = (np.array((.80, .70, .50))*(1 - warm) + np.array((.79, .63, .44))*warm)*(1 + .03*n + .025*s)[..., None]*(1 - .07*area)[..., None]*(1 - g[..., None]*np.array((.30, .36, .42))); u, r = (s*.0002).reshape(S//4, 4, S//4, 4).mean((1, 3)), np.clip(.50 + .04*n, 0, 1).reshape(S//4, 4, S//4, 4).mean((1, 3)); save('soffit_c', srgb(co), 84); save('soffit_n', normal(u, 63)); save('soffit_r', orm(r)[::2, ::2], 72)            # cream to peach paint, fine dark damp specks all over, a little thicker in places (112); 8.1 m wide: no two bays alike
    y, x = np.mgrid[0:1024, 0:1024]/512.; n, f, wet = noise(1024, 1024, 3, 81, 6), noise(1024, 1024, 70, 82, 3), noise(1024, 1024, 4, 83, 5); seam = np.minimum(np.abs((x + .5) % 1 - .5), np.abs((y + .5*np.floor(x) + .5) % 1 - .5)); sx, sy = np.abs((x + .5) % 1 - .5), (y + .5*np.floor(x)) % 1      # floors: steel sheets 1 x 1 m with screwed seams
    screw = np.hypot(sx - .035, (sy % .2) - .1); lines = np.clip(noise(1024, 1024, 90, 84, 1)*noise(1024, 1024, 5, 85, 3) - 2.2, 0, 1); dirt = np.exp(-seam/.03)
    for name, tint in (('floor', (.155, .185, .205)), ('cheq', (.150, .158, .160))):            # smooth blue-grey paint of the big platform (360), chequer plate of the open decks (321)
        up = -.0015*np.clip(1 - seam/.004, 0, 1) + .0022*np.sqrt(np.clip(1 - (screw/.008)**2, 0, 1)); wear = np.clip(.5 + .35*n, 0, 1.3)
        if name == 'cheq': a, b = x*18, y*18; odd = (np.floor(a) + np.floor(b)) % 2; u_, v_ = a % 1 - .5, b % 1 - .5; u_, v_ = (u_ + v_)*.707, (u_ - v_)*.707; u_, v_ = np.where(odd > 0, u_, v_), np.where(odd > 0, v_, u_); bump = np.clip(1 - (u_/.50)**2 - (v_/.13)**2, 0, 1); up = up + .0016*np.sqrt(bump)*(seam > .02)
        else: bump = 0
        co = np.array(tint)*(1 + .10*n + .05*f + .30*wear*(bump if name == 'cheq' else .3) - .45*dirt - .5*(screw > .008)*(screw < .012))[..., None]; co = co*(1 - .6*lines[..., None]) + np.array((.33, .33, .32))*.6*lines[..., None]; r_ = np.clip(noise(1024, 1024, 8, 86, 4) - 1.8, 0, 1)[..., None]; co = co*(1 - .6*r_) + np.array((.12, .06, .03))*.6*r_
        worn = np.clip((noise(1024, 1024, 5, 87, 5) - .2)*1.2, 0, 1)[..., None]*(.55 + .45*(bump if name == 'cheq' else np.clip(noise(1024, 1024, 60, 88, 2), 0, 1)))[..., None]; co = co*(1 - .55*worn) + np.array((.34, .33, .31))*.55*worn            # paint walked off to bare steel in broad patches
        grime = np.clip(noise(1024, 1024, 8, 89, 5) - .8, 0, 1.2)[..., None]; co = co*(1 - .45*grime) + np.array((.09, .075, .055))*.45*grime; co *= 1 - .55*(noise(1024, 1024, 110, 90, 1) > 3.1)[..., None]            # trodden-in dirt, dark dots
        put(name, co, up, np.clip(.42 + .06*f + .10*dirt - .16*np.clip(wet - .3, 0, 1.2) + .2*grime[..., 0] - .12*worn[..., 0], .12, .9), 512)
    n = noise(1024, 1024, 3, 41, 6); s = noise(1024, 1024, 60, 42, 3); X = (np.arange(1024) + .5)/1024*32; b = np.floor(X).astype(int); g = np.random.default_rng(5); tone, lift = g.normal(0, 1, 32), g.normal(0, .0009, 32); gap = np.exp(-(np.minimum(X % 1, 1 - X % 1)/.045)**2)[None]; rows = np.minimum(np.arange(1024) % 512, 512 - np.arange(1024) % 512)[:, None]; pour = np.exp(-(rows/2.2)**2)*np.clip(.6 + .5*noise(1024, 1024, 12, 43, 3), 0, 1); pore = np.clip(noise(1024, 1024, 150, 44, 1) - 2.6, 0, 1)            # cast between upright boards 12.5 cm wide, a pour every 2 m, small air holes
    run = blur(np.repeat(np.clip(g.normal(0, 1, (1, 1024)), 0, 3).astype(np.float32), 1024, 0), 2); co = np.array((.56, .545, .50))*(1 + .07*n + .03*s - .035*run + .035*tone[b][None] - .20*gap*np.clip(.7 + .4*n, .2, 1) - .22*pour - .45*pore)[..., None]; put('concrete', co, s*.0005 + n*.0008 + lift[b][None] - .0022*gap - .0022*pour - .003*pore, np.clip(.82 + .03*n, 0, 1), 256)
    n = noise(1024, 1024, 5, 61, 6); s = noise(1024, 1024, 90, 62, 2); g = np.clip(noise(1024, 1024, 11, 63, 5) - .4, 0, 1.5); co = np.array((.40, .345, .275))*(np.clip(1 + .05*n + .06*s, .4, 1.5)*(1 - .05*g))[..., None]; put('stone', co, s*.0006 + n*.0016, np.clip(.68 + .06*n + .1*g, 0, 1), 512)            # worn limestone
    n = noise(512, 512, 5, 71, 6); s = noise(512, 512, 50, 72, 2); x = np.mgrid[0:512, 0:512][1]/256.; j = np.abs(x % .9 - .45) > .443; co = np.array((.20, .17, .135))*(np.clip(1 + .10*n + .10*s, .4, 1.6)*(1 - .55*j))[..., None]; put('riser', co, s*.0008 + n*.0015 - .004*j, np.clip(.78 + .05*n, 0, 1), 256)            # dark worn step fronts with joints
    y, x = np.mgrid[0:512, 0:512]/512.; g = noise(512, 512, 5, 51, 4); gr = np.sin((x*46 + g*1.1)*math.tau)*.5; b = np.floor(x*8); co = np.array((.17, .075, .032))*(1 + .18*np.sin(b*12.9)[..., None])*(1 + .14*gr + .06*g)[..., None]; j = np.abs((x*8) % 1 - .5) > .47; co[j] *= .4; put('wood', co, -.003*j.astype(np.float32), np.full((512, 512), .34), 256)
def notice():
    """Paper notices behind plastic: a dark heading, rows of small print too small to read."""
    im = Image.new('RGB', (256, 256), (226, 226, 220)); d = ImageDraw.Draw(im); g = np.random.default_rng(4); d.rectangle((0, 8, 256, 40), (38, 62, 92)); d.rectangle((16, 18, 150, 28), (226, 226, 220)); d.rectangle((170, 60, 236, 126), (196, 150, 44))
    for y in range(58, 240, 11):
        x = 16
        while x < (150 if y < 130 else 232): w = int(g.integers(6, 26)); d.rectangle((x, y, min(x + w, 236), y + 4), (92, 92, 90)); x += w + 5
    im.save(TEX/'notice_c.webp', quality=85)
def office():
    """Glass front of the ticket office (110): left half the lit screen (pale, a stripe of sea and town), right half warning sign, notice, lettering."""
    from PIL import ImageFont
    im = Image.new('RGB', (512, 512), (20, 24, 27)); d = ImageDraw.Draw(im); g = np.random.default_rng(9); font = lambda z: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf', z); d.rectangle((0, 0, 255, 511), (196, 198, 240)); d.rectangle((0, 0, 255, 14), (150, 140, 214)); d.rectangle((0, 118, 255, 160), (120, 178, 232)); d.rectangle((0, 160, 255, 282), (58, 92, 158))
    for _ in range(420): x, y = int(g.integers(0, 250)), int(g.triangular(150, 215, 282)); w = int(g.integers(3, 20)); d.rectangle((x, y, min(255, x + w), y + int(g.integers(2, 7))), [(214, 206, 190), (188, 120, 84), (84, 122, 176), (232, 232, 226), (46, 64, 104)][int(g.integers(5))])
    d.rectangle((264, 8, 384, 200), (236, 178, 28)); d.polygon([(324, 26), (374, 112), (274, 112)], (24, 22, 18)); d.polygon([(324, 46), (356, 102), (292, 102)], (236, 178, 28)); d.rectangle((320, 62, 328, 86), (24, 22, 18)); d.rectangle((320, 90, 328, 96), (24, 22, 18)); [d.rectangle((276, y, 372, y + 7), (60, 48, 20)) for y in (128, 146, 164, 182)]
    d.rectangle((392, 8, 504, 200), (224, 224, 220)); d.ellipse((418, 34, 478, 94), outline=(190, 30, 34), width=8); d.line((428, 44, 468, 84), (190, 30, 34), 8); [d.rectangle((404, y, 492, y + 5), (110, 110, 108)) for y in (118, 134, 150, 166, 182)]; d.text((384, 300), 'bilhetes', (206, 208, 204), font(46), 'mm'); im.save(TEX/'office_c.webp', quality=88)
def plaque():
    """The two brass plates (words after photos 110 and 273, without the name of the company: the owner wants no real company names), one above the other, each .66 x .50 m."""
    from PIL import ImageFont
    w, h = 1024, 776; im = Image.new('L', (w, 2*h)); d = ImageDraw.Draw(im); font = lambda z: ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', z)
    A = ((130, 66, 'ELEVADOR DE SANTA JUSTA'), (250, 44, 'INAUGURADO EM 10 DE JULHO DE 1902'), (400, 44, 'HOMENAGEM AO'), (480, 44, 'ENG.º RAOUL MESNIER DE PONSARD,'), (560, 44, 'NASCIDO NO PORTO EM 1848'))
    C = ((120, 80, '1902 - 2002'), (270, 50, 'ELEVADOR DE SANTA JUSTA'), (355, 50, 'CENTENÁRIO'), (540, 70, 'MONUMENTO NACIONAL'), (650, 40, 'EM 19.02.2002'))
    for k, rows in enumerate((A, C)): [d.text((w/2, k*h + y), t, 255, font(z), 'mm') for y, z, t in rows]
    ink = np.asarray(im, np.float32)/255; px = w/.66; Y, X = np.mgrid[0:2*h, 0:w]; Y = Y % h; bolt = np.minimum.reduce([np.hypot(X - a, Y - b) for a in (50, w - 50) for b in (50, h - 50)])/px; up = -.0012*ink + .006*np.sqrt(np.clip(1 - (bolt/.014)**2, 0, 1)); n, f = noise(2*h, w, 4, 71, 5), noise(2*h, w, 60, 72, 2)
    co = np.array((.50, .27, .065))*(1 + .10*n + .03*f)[..., None]; co = co*(1 - .85*ink[..., None]); co = np.where((bolt < .014)[..., None], np.array((.42, .34, .22)), co); fit = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS))/255.
    save('plaque_c', fit(srgb(co)), 84); save('plaque_n', fit(normal(up, px)), 84); save('plaque_r', fit(orm(.36 + .06*n + .4*ink, .8))[::2, ::2], 75)
if __name__ == '__main__': plates(); lace(); tiles(); notice(); office(); plaque()
