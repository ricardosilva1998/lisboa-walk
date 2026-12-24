# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The shared boats: seven kinds, three levels each, by plain code, no Blender.   uv run -q --with numpy --with shapely --with scipy --with pillow python parts/boats/build.py      -> boats.glb, data/kinds.json
Bow to +y, middle at 0 0, water at z 0. Colours and gear change per boat in the shader (addBoats.js): every corner carries _LOOK = (paint, roughness, metal, gear).
paint: which of the boat's colours tints the corner; gear: which loose thing it belongs to, a boat shows only some. Pieces of the Santo Amaro boats (parts/docas/near_harbour.py) are used, not copied."""
import json, math, pathlib, sys
from unittest.mock import MagicMock
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
for k in ('bpy', 'bmesh', 'mathutils', 'mathutils.geometry', 'mathutils.bvhtree'): sys.modules[k] = MagicMock()
sys.path[:0] = [str(HERE.parent / 'docas'), str(HERE.parent / 'buildings')]
import near_harbour as NH
from kit import Mesh, aged, bar, bx, face, grid, mul, pipe, turned
sys.path.insert(0, str(HERE.parent / 'bica')); import glb
LINE = .12      # metres of dark bottom paint above the water: without them a white hull seems to float over it (browser, 23 Dec)
PAINT = dict(own=0, hull=1, cover=2, trim=3, furl=4, foul=5); GEAR = dict(always=0, hood=1, bow_ropes=2, stern_ropes=3, flag=4, buoy=5, engine=6, awning=7, tent=8, side_ropes=9, sun=10)
LOOK = dict(hull=('hull', .22, 0), stripe=('trim', .3, 0), foul=('foul', .8, 0), cover=('cover', .88, 0), furl=('furl', .85, 0), tube=('hull', .55, 0), gel=('own', .32, 0), deck=('own', .62, 0), glass=('own', .06, 0), steel=('own', .28, .85), alu=('own', .42, .55), rope=('own', .9, 0), matte=('own', .7, 0), plank=('own', .62, 0), cloth=('own', .9, 0))
W, ALU, DARK, ROPE = (.80, .79, .755), (.62, .63, .64), (.012, .016, .020), (.42, .40, .34); L = 0                      # L: level now built, 0 whole, 1 middle, 2 thin
def lv(*q): return q[L]
class Hull(NH.Hull):
    """scoop: share of the length by which the foot of the stern stands behind the deck; lift: height of that foot above the water, the bottom rises to it (yachts, photos 2008, 2208)."""
    def __init__(s, *a, scoop=0., lift=None, **k): super().__init__(*a, **k); s.scoop, s.lift = scoop, lift
    def at(s, t, z):
        zs, zk = s.sheer(t), -s.deep*(1 - .75*float(NH.smooth(.75, 1, t)))
        if s.lift is not None: zk += (s.lift + s.deep)*max(0, 1 - t/.40)**1.7; z = max(z, zk); z_ = z; z = -s.deep + (z - zk)/(zs - zk)*(zs + s.deep) if t < .40 else z      # the same round section, squeezed into what is left
        else: z_ = z
        x, y, _ = super().at(t, z); zk = -s.deep*(1 - .75*float(NH.smooth(.75, 1, t))); u = min(1, max(0, (z - zk)/(zs - zk))); return x, y - (s.scoop + .03*(1 - s.vee)*(s.scoop > 0))*s.l*(1 - u)*(1 - t)**6, z_
    def skin(s, m, stripes=(), stern='hull', n=None):
        """stripes: (height below the edge or, negative, above the water; width). A thin tide mark, clean above it."""
        n = n or lv(22, 12, 7); T = [1 - (1 - i/n)**1.25 for i in range(n + 1)]
        def cuts(t):
            zs = s.sheer(t); q = [(-s.deep*(1 - .75*float(NH.smooth(.75, 1, t))), 'foul')] + ([(-.10, 'foul')] if L < 2 else []) + [(LINE, 'foul'), (LINE, 'hull')]; q += [(LINE + .08, 'hull')] if L < 1 else []; q += [(zs*k, 'hull') for k in lv((.35, .55, .78), (.55,), ())]
            for d, w in stripes if L < 2 else stripes[:1]: z = -d if d < 0 else zs - d; q += [(z, 'hull'), (z, 'stripe'), (z + w, 'stripe'), (z + w, 'hull')]
            return sorted(q + [(zs, 'hull')], key=lambda a: a[0])
        R = [cuts(t) for t in T]; K = len(R[0]); shade = lambda z: tuple(1 - .30*math.exp(-max(0, z - LINE)/.06)*k for k in (.55, .62, .85))
        for j in range(K - 1):
            if abs(R[0][j][0] - R[0][j + 1][0]) < 1e-6: continue
            zs = [(r[j][0], r[j + 1][0]) for r in R]; mat = 'foul' if R[0][j + 1][0] < LINE + .001 else 'stripe' if R[0][j][1] == 'stripe' == R[0][j + 1][1] and any(abs(R[0][j][0] - ((-d) if d < 0 else s.sheer(0) - d)) < 1e-6 for d, _ in stripes) else 'hull'
            for g in (1, -1): grid(m, [[(g*x, y, z) for x, y, z in (s.at(t, a), s.at(t, b))] for t, (a, b) in zip(T, zs)], mat, lambda p: shade(p[2]) if mat == 'hull' else (1, 1, 1), None, True, g < 0)
            a, b = s.at(0, zs[0][0]), s.at(0, zs[0][1]); q = np.linspace(-1, 1, lv(7, 3, 2)); grid(m, [[(k*c[0], c[1] - .012*s.l*(1 - k*k)*(L < 2), c[2]) for c in (a, b)] for k in q], mat if mat != 'hull' else stern, (1, 1, 1), None, True, False)
AFT = 0.                                                       # how far this kind reaches behind its stern: engine, rudder, sloping stern; set for each kind, addBoats.js reads it from data/kinds.json by build
def ropes(H, a, end):
    """Two lines from the cleats at one end down to the jetty: its edge is .4 m from the end of the boat, its deck .55 above the water."""
    m = Mesh(); t = .93 if end > 0 else .05; y = H.l*(t - .5); z = H.sheer(t) + .07; out = .75 if end > 0 else AFT + .60
    for g in (1, -1):
        p, q = np.array((g*(H.half(t) - .1), y, z)), np.array((g*(.5*a), end*(H.l/2 + out), .60)); k = lv(8, 3, 1); pipe(m, [tuple(p*(1 - u) + q*u - np.array((0, 0, .22*4*u*(1 - u)))) for u in np.linspace(0, 1, k + 1)], .012, 'rope', ROPE, 4 if L < 1 else 3)
    return m
def fend(m, H, g, t, z, c, r=.11, h=.6, rail=.55):
    """Fender against the skin, its line to the rail or, rail 0, to the edge of the boat."""
    x, y = H.at(t, z + h*.6)[0] + r*.95, H.l*(t - .5); turned(m, lv([(.015, 0), (r*.7, .04), (r, .12), (r, h - .12), (r*.7, h - .04), (.03, h), (.03, h + .06)], [(.02, 0), (r, .10), (r, h - .10), (.02, h)], []), (g*x, y, z), 'gel', c, lv(8, 6, 3)); pipe(m, [(g*x, y, z + h), (g*(H.half(t) + .01), y, H.sheer(t) + .02), (g*(H.half(t) - .05), y, H.sheer(t) + rail)][:3 if rail else 2], .008*lv(1, 1.4, 2), 'rope', (.4, .42, .45), 3)
def hatch(m, y, z, s): bx(m, -s, s, y - s, y + s, z - .02, z + .045, 'glass', (.02, .026, .03), .015 if L < 1 else 0); L < 1 and bx(m, -s - .03, s + .03, y - s - .03, y + s + .03, z - .03, z + .015, 'alu', ALU)
def rig(G, H, mast, top, boom, seed, spread, wood=False):
    """Mast with wind gear, spreaders, shrouds and stays, the front sail furled on its stay, the main folded on the boom in a cover that climbs the mast (photos 1940, 2008)."""
    m = G['always']; y, l = mast, H.l; tm = .5 + y/l; z0 = H.sheer(tm) + .25; e = .058 + .003*l; mat, tint = ('plank', (.34, .17, .075)) if wood else ('alu', ALU); wire = lambda *p, r=.0075: pipe(m, p, r*lv(1, 1.35, 1.8), 'steel', (.42, .43, .44), 3); tip = (0, y - .006*l, top - .1)
    pipe(m, [(0, y, z0 - .4), (0, y, top*.6), (0, y - .006*l, top)], [e, e*.95, e*.72] if L < 1 else e*.9, mat, tint, lv(8, 4, 3)); c = (H.half(tm) - .10, y - .12, H.sheer(tm)); s, zf = 0, 0
    for f in spread:
        z = z0 + (top - z0)*f; w = c[0]*(.72 if f > .5 else .9); s, zf = w, z
        for g in (1, -1): bar(m, (0, y, z), (g*w, y - .18, z + .06), .07, .022, mat, tint, caps=False)
    for g in (1, -1): wire((g*c[0], c[1], c[2]), (g*s, y - .18, zf + .06), tip); L < 2 and wire((g*c[0], c[1] - .35, c[2]), (0, y, zf - .1), r=.006); L < 1 and wire((g*c[0], c[1] + .3, c[2]), (0, y, z0 + (top - z0)*spread[0]), r=.006)
    bow = np.array((0, l*.487, H.sheer(1) + .12)); on = lambda k: tuple(bow*(1 - k) + np.array(tip)*k); wire(tuple(bow), tip); w = H.half(0)*.8; fork = (0, -l*.40, H.sheer(0) + 2.6); wire(fork, tip); [wire((g*w, -l*.49, H.sheer(0) + .05), fork) for g in (1, -1)]
    q = lv((.035, .05, .16, .45, .78, .90, .91), (.04, .2, .9), (.05, .9)); r = lv((.035, .050, .062, .055, .042, .030, .010), (.045, .062, .03), (.065, .035)); pipe(m, [on(k) for k in q], list(r), 'furl', aged((1, 1, 1), .10, seed) if L < 1 else (1, 1, 1), lv(10, 5, 3)); L < 1 and turned(m, [(.09, 0), (.09, .1)], on(.03), 'steel', (.05, .05, .05), 8)
    bz = z0 + .85; end = (0, y - .12 - boom, bz + .10); pipe(m, [(0, y - .1, bz), end], .055, mat, tint, lv(6, 4, 3), L < 2)
    n, k_ = lv(26, 9, 4), lv(10, 6, 4); P = []
    for i in range(n):
        u = i/(n - 1); h = .20 + .30*(1 - u)**1.3 + .85*math.exp(-u*13); wd = (.07 + .10*(1 - u)**.8)*(min(1, 8*u + .55)); sag = 1 - .10*abs(math.sin(math.pi*(u*6 + .3)))*(L < 1); yy = y - .13 - (boom - .1)*u + (.07*0); base = bz + .10*u - .10
        P.append([(wd*sag*math.cos(a)*(1 - .42*max(0, math.sin(a))**2) + .012*math.sin(5*a + 9*u + seed)*(L < 1), yy, base + h*(.5 + .5*math.sin(a))) for a in np.linspace(-math.pi/2, 1.5*math.pi, k_ + 1)])
    grid(m, P, 'cover', aged((1, 1, 1), .10, seed) if L < 1 else (1, 1, 1), None, True, False); face(m, P[0][:-1], 'cover', (.9, .9, .9)); face(m, P[-1][:-1][::-1], 'cover', (.9, .9, .9))
    if L < 2: q = lv(1, 1.8); turned(m, [(.012*q, 0), (.012*q, .75)], (.03, y, top), 'steel', (.6, .6, .6), lv(4, 3)); bar(m, (-.02, y - .22, top + .28), (-.02, y + .30, top + .28), .010*q, .010*q, 'matte', (.04, .04, .04)); bar(m, (-.02, y, top - .02), (-.02, y, top + .28), .010*q, .010*q, 'matte', (.04, .04, .04)); wire(end, tip, r=.004); pipe(m, [(0, end[1] + .5, bz + .04), (0, end[1] + .7, H.sheer(.2) + .12)], .02, 'rope', (.5, .48, .42), 3)
    if L < 1:
        for u in np.linspace(.12, .95, 6): i = round(u*(n - 1)); pipe(m, [(a*1.04, b, c_ + (.006 if c_ > bz else -.01)) for a, b, c_ in P[i]], .008, 'rope', (.55, .54, .5), 3)
        for g, c_ in ((1, (.45, .10, .08)), (-1, (.10, .14, .34)), (.4, (.5, .5, .48))): pipe(m, [(g*.09, y + .03, top*.97), (g*.13, y - .02, z0 + .1)], .005, 'rope', c_, 3)
        face(m, [(-.02, y - .34, top + .36), (-.02, y - .14, top + .30), (-.02, y - .34, top + .22)], 'matte', (.05, .05, .05), both=True); turned(m, [(.05, 0), (.06, .05), (.02, .09)], (0, y + .02, top), 'gel', (.7, .7, .7), 6)
        turned(m, [(.02, 0), (.20, .02), (.21, .10), (.14, .17), (.02, .18)], (0, y + .28, z0 + (top - z0)*.34), 'gel', W, 10) if l > 9 else None
def window(m, S, z0, z1, g, y0, y1, e, slant=.0, out=.012):
    """As NH.pane, bent with the wall in both directions, else the round wall sticks out through the flat glass."""
    def on(y, z): a, lo, hi = [np.interp(y, [s[0] for s in S], [s[k] for s in S]) for k in (1, 2, 3)]; u = min(.999, max(0, (z - lo)/(hi - lo)))**(1/e); return g*(a*(1 - u*u)**(e/2) + out), y, z
    r = lv(4, 2, 1); grid(m, [[on(y0 + (y1 - y0)*i/r + slant*(1 - 2*i/r)*j/r, z0 + (z1 - z0)*j/r) for j in range(r + 1)] for i in range(r + 1)], 'glass', DARK, None, True, g < 0)
def deckhouse(m, S, l, k, z, panes):
    NH.loft(m, S, 'gel', W, .42, lv(12, 6, 4), smooth=True)
    if L < 2:
        Y = np.linspace(panes[0], panes[1], k + 1)
        for g in (1, -1): [window(m, S, z[0], z[1], g, p + .06, q - .06, .42, .05, lv(.012, .03, .03)) for p, q in zip(Y, Y[1:])]
def lines(m, H, a, b, posts):
    """Rails of a yacht: whole, or in the middle version the top wire and the bow and stern tubes only."""
    if L < 1: NH.pulpit(m, H); NH.pushpit(m, H); NH.rails(m, H, a, b, posts); return
    if L > 1: return
    P = [(H.half(t) - .05, H.l*(t - .5), H.sheer(t) + .62) for t in (0, .15, .4, .65, .86, .965)]
    for g in (1, -1): pipe(m, [(g*x, y, z) for x, y, z in P], .011, 'steel', ALU, 3); [pipe(m, [(g*x, y, z - .62), (g*x, y, z)], .012, 'steel', ALU, 3) for x, y, z in P]
    pipe(m, [(-P[-1][0], *P[-1][1:]), (0, H.l*.5 + .1, P[-1][2]), P[-1]], .013, 'steel', ALU, 3); pipe(m, [(-P[0][0], *P[0][1:]), P[0]], .013, 'steel', ALU, 3)
def wheel_cover(m, y, z, r):
    """Cloth over the wheel, bulged, its edge drawn in behind."""
    k = lv(18, 12, 6); ring = lambda q, d: [(r*q*(1 + .025*math.sin(5*a)*(q > .9))*math.cos(a), y + d, z + r*q*math.sin(a)) for a in np.linspace(0, math.tau, k + 1)]; grid(m, [ring(q, d) for q, d in ((.02, -.05), (.6, -.045), (.93, -.02), (1, .04), (.90, .10), (.02, .10))], 'cover', (.95, .95, .95), None, True)
def flag(m, p, h):
    """The national flag on a leaning staff, green and red with a plain yellow disc."""
    x, y, z = p; a = np.array((x, y - .28*h, z + h)); pipe(m, [p, tuple(a)], .013, 'plank', (.5, .33, .18), lv(5, 3, 3)); s = np.linspace(0, 1, lv(8, 4, 2)); at = lambda u, v: (x + .05*math.sin(6*u + v), a[1] - .62*u*.55 + .08*v, a[2] - .06 - .42*v - .30*u*(1 + .1*v))
    for lo, hi, c in ((0, .4, (.0, .11, .03)), (.4, 1, (.50, .006, .01))): grid(m, [[at(lo + (hi - lo)*u, v) for v in (0, .5, 1)] for u in s], 'cloth', c, None, True)
    if L < 1: [face(m, [tuple(np.array(at(.4 + .13*math.cos(q), .5 + .2*math.sin(q))) + (o, 0, 0)) for q in np.linspace(0, math.tau, 9)[:-1]][::1 if o > 0 else -1], 'cloth', (.75, .5, .02)) for o in (.006, -.006)]
def yacht(l, b, seed, trunk, spread, big):
    G = {g: Mesh() for g in GEAR}; m = G['always']; h = .1*l + (.10 if big else .02); H = Hull(l, b, h, .80 if big else .66, .42, .22, 0, .07, .42, scoop=.075 if big else .022, lift=.10 if big else .03); H.skin(m, ((.13, .045), (-.17, .05))); Y = lambda t: l*(t - .5); a, c, w = trunk
    n = lv(18, 9, 5); H.deck(m, mul(W, .93), (.05, a - .01, .60), 'deck', n=n, seat=(.50, .33, .19) if big else (.62, .61, .57)) if L < 2 else H.deck(m, mul(W, .93), None, 'deck', n=n); H.edge(m, .022, 'alu', ALU, n=lv(16, 7, 5)) if L < 2 else None
    z = h - .05; S = [(Y(a), b*w*.50, z, h + .52), (Y(a + .10), b*w*.52, z, h + .53), (Y((a + c)/2 + .03), b*w*.48, z, h*1.02 + .45), (Y(c - .06), b*w*.36, z, h*1.04 + .26), (Y(c), b*w*.22, z, h*1.06 + .06)]; deckhouse(m, S if L < 2 else S[::2] + [], l, 3 if big else 2, (h + .20, h + .37), (Y(a) + .25, Y(c - .13)))
    if L < 2:
        bx(m, -.32, .32, Y(a) - .02, Y(a) + .75, h + .45, h + .57, 'gel', mul(W, .95), .02 if L < 1 else 0); bx(m, -.27, .27, Y(a) - .035, Y(a) - .005, h - .30, h + .47, 'plank', (.36, .16, .07)); hatch(m, Y(c + .06), H.sheer(c + .06) + .045, .26); hatch(m, Y(c - .105), h*1.035 + .36, .20)
        wheel_cover(m, Y(.115), h + .52, .46 if big else .3) if big else bar(m, (0, Y(.02), h + .22), (.12, Y(.17), h + .36), .035, .045, 'plank', (.48, .26, .13)); bx(m, -.09, .09, Y(.12), Y(.15), h - .4, h + .55, 'gel', W) if big else bx(m, -.03, .03, -l/2 - .24, -l/2 - .02, -.35, h + .20, 'gel', W)
    if L == 2: q = H.half(.2)*.55; face(m, [(-q, Y(.05), h + .06), (q, Y(.05), h + .06), (q, Y(a - .02), h + .06), (-q, Y(a - .02), h + .06)], 'deck', (.16, .13, .10)); [face(m, [(g*(b*w*.51 + .02), Y(a) + .25, h + .20), (g*(b*w*.47 + .02), Y(c - .13), h + .20), (g*(b*w*.42 + .02), Y(c - .13), h + .37), (g*(b*w*.46 + .02), Y(a) + .25, h + .37)], 'glass', DARK) for g in (1, -1)]
    lines(m, H, .18, .84, 6 if big else 5); rig(G, H, (.09 if big else .07)*l, h + (1.32 if big else 1.18)*l, .37*l, seed, spread)
    if L < 1:
        NH.anchor(m, H); bx(m, -.10, .10, Y(.93), Y(.96), H.sheer(.94), H.sheer(.94) + .14, 'alu', ALU)
        for g in (1, -1):
            for t in (.20, .29): NH.winch(m, g*(H.half(t)*.60 + .10), Y(t), h + .13)
            [bar(m, (g*(H.half(t) - .13), Y(t) - .11, H.sheer(t) + .07), (g*(H.half(t) - .13), Y(t) + .11, H.sheer(t) + .07), .025, .025, 'steel', (.6, .6, .6)) for t in (.05, .93)]; pipe(m, [(g*b*w*.33, Y(a + .06), h + .60), (g*b*w*.33, Y(a + .12), h + .64), (g*b*w*.27, Y(c - .16), h + .56), (g*b*w*.27, Y(c - .15), h + .46)], .014, 'plank', (.38, .19, .09), 5)
            [pipe(m, [(g*(.10 + .05*i), Y(a + .10), h + .57), (g*(.08 + .02*i), .09*l, h + .52)], .006, 'rope', q, 3) for i, q in enumerate(((.50, .49, .45), (.10, .14, .36), (.42, .09, .07)))]
        s_ = b*.17; [bar(m, (g*.17, Y(0) - .10 - k*.05, h*.95 - .25*k), (-g*.17, Y(0) - .10 - k*.05, h*.95 - .25*k), .03, .03, 'steel', ALU) for g in (1,) for k in range(3)]; [pipe(m, [(g*.17, Y(0) - .02, h + .02), (g*.17, Y(0) - .13, h*.95), (g*.17, Y(0) - .22, h*.95 - .55)], .012, 'steel', ALU, 4) for g in (1, -1)]
        if big:
            on_ = lambda x, z: (x, H.at(0, z)[1] - .012*l*(1 - (x/H.half(0))**2) - .035, z); [pipe(m, [on_(x, .30), on_(x, h*.96), (x, Y(0) + .05, h + .34)], .013, 'steel', ALU, 5) for x in (.38, .66)]; [pipe(m, [on_(.38, z), on_(.66, z)], .012, 'steel', ALU, 4) for z in (.42, .66, .90)]
        for i, x in enumerate((-.32, .28)): pipe(m, [(x + .16*math.cos(q)*(1 - .02*q), Y(.10 + .1*i) + .16*math.sin(q), h - .03 + .012*q) for q in np.linspace(0, 12, 26)], .010, 'rope', ((.55, .52, .45), (.12, .18, .42))[i], 3)
    for g, t in ((1, .30), (1, .52), (-1, .33), (-1, .55), (-1, .74), (1, .72)) if L < 1 else ((1, .4), (-1, .4)) if L < 2 else (): fend(m, H, g, t, .30 + .15*((t*7) % 1), W if (t*100) % 3 else (.05, .09, .26))
    if L < 2:
        k = G['hood']; y0, y1, r, z1, up = Y(a) - .40, Y(a) + .85, b*w*.47, h + .46, .66; A = np.linspace(0, math.pi, lv(13, 7)); hoop = lambda y, q, u: [(r*q*math.copysign(abs(math.cos(t))**.55, math.cos(t)), y, z1 + up*u*math.sin(t)**.6) for t in A]
        P = [hoop(y0, 1, .97), hoop(y0 + .25*(y1 - y0), 1, 1.0), hoop(y0 + .52*(y1 - y0), .98, .82), hoop(y1, .92, .10)]; grid(k, P, 'cover', (1, 1, 1), None, True, True); grid(k, [[(x*.93, y + .01, q - .04) for x, y, q in R] for R in P], 'cover', (.45, .45, .45), None, True)
        n_ = len(A); mid = lambda i, q: tuple(np.array(P[3][i])*(1 - q) + np.array(P[2][i])*q + (0, .014, .014)); [face(k, [mid(i, .18), mid(i, .85), mid(i + 1, .85), mid(i + 1, .18)][::-1], 'glass', (.10, .12, .13), both=True) for i in range(2, n_ - 3) if L < 1 or i % 2 == 0]
        k = G['buoy']; q = np.linspace(-.3, math.pi + .3, lv(13, 6)); pipe(k, [(-H.half(0)*.55 + .27*math.cos(t), -l/2 + .0, h + .44 + .27*math.sin(t)) for t in q], .06, 'gel', (.70, .20, .02), lv(7, 4), True)
        k = G['sun']; [pipe(k, [(g*b*.30, Y(.0) + .1, h), (g*b*.30, Y(.0) + .05, h + 1.72)], .018, 'steel', ALU, lv(5, 3)) for g in (1, -1)]; bx(k, -b*.24, b*.24, Y(0) - .28, Y(0) + .28, h + 1.72, h + 1.76, 'glass', (.012, .02, .05)); bar(k, (-b*.31, Y(0) + .05, h + 1.70), (b*.31, Y(0) + .05, h + 1.70), .03, .03, 'steel', ALU)
        k = G['awning']; P = [[(b*.38*u, Y(t), h + 1.95 - .10*u*u - .06*(abs(t - .13) > .1)) for u in (-1, -.5, 0, .5, 1)] for t in (.01, .07, .13, .19, .25)]; grid(k, P, 'cover', (1, 1, 1), None, True, True); [pipe(k, [(g*b*.38, Y(.13), h + .2), (g*b*.38, Y(t), h + 1.84)], .014, 'steel', ALU, lv(5, 3)) for g in (1, -1) for t in (.01, .13, .25)]
        flag(G['flag'], (b*.26, -l/2 + .05, h + .15), 1.25)
    if not big and L < 2:                                      # small yachts: engine on the stern; a tent over the boom in place of the open cockpit (photo 1940, blue)
        engine(G['engine'], H, .42, .85); k = G['tent']; N = lv(12, 5); P = []
        for i in range(N): t = .03 + .47*i/(N - 1); wd, r_ = H.half(t)*.97, h + 1.22; P.append([(wd*u, Y(t), H.sheer(t) + .30 - .22*(abs(u) > .99) + (r_ - H.sheer(t) - .30)*(1 - abs(u))**1.25 - .05*math.sin(math.pi*((t*7) % 1))*(1 - abs(u))) for u in np.linspace(-1, 1, lv(11, 5))])
        grid(k, P, 'cover', (1, 1, 1), None, True, True)
    G['bow_ropes'], G['stern_ropes'] = ropes(H, b, 1), ropes(H, b, -1); return G
def engine(m, H, x=0., s=1.):
    """Outboard: closed rounded cowl with a pale band, leg, plate, bracket, tiller."""
    y, z = -H.l/2 - .06, H.h*.72 + .16; n = lv(14, 6, 4); S = lv(((-.62, .03, .46, .54), (-.60, .11, .34, .66), (-.50, .165, .26, .76), (-.28, .185, .22, .82), (-.08, .17, .24, .78), (-.01, .10, .32, .68), (0, .02, .46, .54)), ((-.60, .08, .34, .62), (-.3, .185, .22, .82), (0, .10, .32, .68)), ((-.6, .1, .3, .7), (0, .17, .22, .8)))
    P = [[(x + s*w*math.copysign(abs(math.cos(q))**.7, math.cos(q)), y + s*u, z + s*((lo + hi)/2 + (hi - lo)/2*math.copysign(abs(math.sin(q))**.7, math.sin(q)))) for q in np.linspace(0, math.tau, n + 1)] for u, w, lo, hi in S]; black = (.020, .022, .026); grid(m, P, 'gel', black, None, True, True); [face(m, R[:-1][::g], 'gel', black) for R, g in ((P[0], -1), (P[-1], 1))]
    if L > 1: return
    bx(m, x - .065*s, x + .065*s, y - .42*s, y - .16*s, z - .95*s, z + .30*s, 'gel', black, .02 if L < 1 else 0); bx(m, x - .13*s, x + .13*s, y - .16*s, y + .10*s, z - .34*s, z + .16*s, 'steel', (.16, .16, .17), .01 if L < 1 else 0)
    if L < 1: bx(m, x - .11*s, x + .11*s, y - .58*s, y - .10*s, z - .60*s, z - .57*s, 'gel', black); pipe(m, [(x, y - .02*s, z + .40*s), (x + .04, y + .42*s, z + .50*s)], .022*s, 'matte', (.03, .03, .03), 6, True); [face(m, [(x + g*.188*s, y - .48*s, z + .46*s), (x + g*.194*s, y - .14*s, z + .46*s), (x + g*.194*s, y - .14*s, z + .52*s), (x + g*.188*s, y - .48*s, z + .52*s)][::g], 'gel', (.62, .62, .62)) for g in (1, -1)]
def covered(l, b, seed):
    """Small motor boat under its cover: cloth over a ridge line and the windscreen, sagging between the props, its hem drawn over the edge and tied down every 60 cm (photo 2208)."""
    G = {g: Mesh() for g in GEAR}; m = G['always']; h = .125*l; H = Hull(l, b, h, .86, .45, .32, .85, .13, .34); H.skin(m, ((.13, .05),)); H.edge(m, .032, 'matte', (.07, .07, .075), .02, lv(14, 7, 5)); H.deck(m, W, n=lv(14, 8, 5)); Y = lambda t: l*(t - .5); N, K = lv(37, 11, 5), lv(25, 9, 5); P, t0, t1 = [], .02, .87; props = (.10, .36, .55, .80); top = (.46, .92, 1.02, .30)
    for i in range(N):
        t = t0 + (t1 - t0)*i/(N - 1); k = np.interp(t, props, range(4)); u_ = k - math.floor(k); ridge = float(np.interp(t, (t0, *props, t1), (.24, *top, .10))) - .17*math.sin(math.pi*u_)**2*(props[0] < t < props[-1]); wd = H.half(t) + .035; zs = H.sheer(t); row = []; tie = abs(math.sin(math.pi*t*l/.6))
        for j in range(K):
            u = -1 + 2*j/(K - 1); a = abs(u); f = min(1, a/.90); body = (1 - f)**1.12*(1 + .55*f*(1 - .4*math.sin(math.pi*u_)))          # from the ridge a hollow curve down to the edge
            fold = (.022*math.sin(2*math.pi*t*l/.6 + 2.2*u)*f**2 + .012*math.sin(7*u + 5*t*l + seed)*(1 - f))*(L < 1); drop = 0 if a <= .90 else (a - .90)/.10; row.append((math.copysign(wd*min(1, f + .02*f) + .012*drop + .010*math.sin(2*math.pi*t*l/.6)*(f > .8)*(L < 1), u) if a > 1e-9 else 0, Y(t), zs + .035 + ridge*body + fold - drop*(.20 - .055*tie*(L < 1))))
        P.append(row)
    P = [[(x*(1.0), Y(0) - .03, max(.30, H.sheer(0) - .16 + .02*math.sin(9*x))) for x, y, z in P[0]]] + P          # the cloth hangs over the stern
    dirt = lambda p: tuple((1 - .10*NH.smooth(.25, 0, p[2] - h) + .09*math.sin(1.7*p[1] + seed)*math.sin(2.3*p[0] + 1))*k for k in (1, .99, .96)); grid(m, P, 'cover', dirt if L < 1 else (1, 1, 1), None, True, True)
    for R, g in ((P[-1], -1),): c = np.mean([R[0], R[-1]], 0); y = R[0][1]; q = [(x, y, z) for x, _, z in R]; face(m, q[::g], 'cover', (.82, .82, .82))
    if L < 1:
        for i in range(2, N - 1, 3):
            for g, j in ((-1, 0), (1, K - 1)): x, y, z = P[i][j]; pipe(m, [(x + g*.01, y, z + .03), (x*.985, y, z - .13), (x*.93, y + .05, max(.10, z - .30))], .006, 'rope', (.62, .60, .54), 3)
        for t in (.36, .55): i = 1 + round((t - t0)/(t1 - t0)*(N - 1)); pipe(m, [(x*1.006, y, z + .010) for x, y, z in P[i]], .008, 'rope', (.55, .53, .46), 3)
        NH.pulpit(m, H, .88, .30); [fend(m, H, g, t, .25, W if t < .5 else (.05, .09, .26), h=.45, rail=0) for g, t in ((1, .3), (-1, .42), (1, .66), (-1, .18))]
    engine(m, H, 0, .95); G['bow_ropes'], G['stern_ropes'] = ropes(H, b, 1), ropes(H, b, -1); return G
def cabin(l, b, seed):
    """Fishing cruiser with a wheelhouse (photos of Santo Amaro)."""
    if L < 1:
        old = NH.Hull.skin, NH.outboard; NH.Hull.skin = NH.outboard = lambda *a, **k: None          # its deck, house and gear; skin and engine are ours
        try: m = NH.cabin_boat(l, b, seed)
        finally: NH.Hull.skin, NH.outboard = old
        G = {g: Mesh() for g in GEAR}; G['always'] = m; H = Hull(l, b, .13*l, .84, .45, .34, .8, .13, .34); H.skin(m, ((.18, .08),)); engine(m, H, 0, 1.05)
    else:
        G = {g: Mesh() for g in GEAR}; m = G['always']; h = .13*l; H = Hull(l, b, h, .84, .45, .34, .8, .13, .34); H.skin(m, ((.18, .08),)); H.deck(m, mul(W, .9), (.05, .37, .76) if L < 2 else None, 'deck', n=lv(0, 9, 5), floor=.62); y0, y1 = -.16*l, .15*l; S = [(y0, b*.37, h - .02, h + 1.14), (y1 - .3, b*.32, h - .02, h + 1.14), (y1 + .1, b*.31, h - .02, h + .40), (.35*l, b*.10, h - .02, h + .16)]; NH.loft(m, S, 'gel', W, .25, 6)
        for g in (1, -1): window(m, S, h + .46, h + 1.0, g, y0 + .1, y1 - .4, .25, 0, .03)
        face(m, [(-b*.27, y1 - .20, h + 1.02), (b*.27, y1 - .20, h + 1.02), (b*.28, y1 + .05, h + .50), (-b*.28, y1 + .05, h + .50)][::-1], 'glass', DARK, both=True); engine(m, H, 0, 1.05)
    flag(G['flag'], (-b*.3, -l/2 + .1, .13*l + .1), 1.0) if L < 2 else None; G['bow_ropes'], G['stern_ropes'] = ropes(H, b, 1), ropes(H, b, -1); return G
def open_boat(l, b, seed):
    """Small open boat, white or painted, with benches, a little engine, oars."""
    G = {g: Mesh() for g in GEAR}; m = G['always']; h = .115*l + .06; H = Hull(l, b, h, .74, .44, .42, .25, .10, .22); H.skin(m, ((.09, .05),)); Y = lambda t: l*(t - .5); n = lv(16, 8, 5); T = np.linspace(0, .93, n + 1); f = .10; inn = lambda t, k: (max(0, H.half(t) - .055)*(1 if k == 2 else .97 if k == 1 else .66), Y(t) + (.05 if t == 0 else 0), (H.sheer(t), H.sheer(t)*.55, f)[2 - k])
    for g in (1, -1): grid(m, [[(g*x, y, z) for x, y, z in (inn(t, 2), inn(t, 1), inn(t, 0))] for t in T], 'gel', mul(W, .82), None, True, g > 0)
    grid(m, [[(k*inn(t, 0)[0], inn(t, 0)[1], f) for k in (-1, 0, 1)] for t in T], 'deck', (.42, .40, .36), None, True, True)
    for g in (1, -1): Q = [((H.half(t), Y(t), H.sheer(t) + .012), (H.half(t) - .07, Y(t), H.sheer(t) + .012)) for t in np.linspace(0, .97, n + 1)]; grid(m, [[(g*x, y, z) for x, y, z in q] for q in Q], 'plank', (.40, .21, .10), None, False, g > 0)
    H.edge(m, .028, 'plank', (.36, .18, .08), .01, lv(16, 8, 5)); q = [inn(0, k) for k in (2, 1, 0)]; q = [(x, Y(0) + .05, z) for x, _, z in q]; face(m, [(-x, y, z) for x, y, z in q] + q[::-1], 'gel', mul(W, .82), both=True); a = q[0][0]; bx(m, -a, a, Y(0) - .02, Y(0) + .06, H.sheer(0) - .01, H.sheer(0) + .02, 'plank', (.40, .21, .10))
    for t in (.14, .42, .68): w = min(H.at(q, .36*h + .12)[0] for q in (t - .03, t + .03)) - .06; bx(m, -w, w, Y(t) - .13, Y(t) + .13, .36*h + .12, .36*h + .16, 'plank', (.44, .26, .14))
    p = [(0, Y(.93), H.sheer(.93) + .01), (H.half(.8), Y(.8), H.sheer(.8) + .01), (-H.half(.8), Y(.8), H.sheer(.8) + .01)]; face(m, [p[2], p[1], p[0]], 'plank', (.42, .24, .12)); engine(m, H, 0, .62)
    if L < 1:
        for g in (1, -1): pipe(m, [(g*.34, Y(.12), .36*h + .19), (g*.22, Y(.80), .36*h + .24)], .022, 'plank', (.55, .38, .20), 6); bx(m, g*.34 - .07, g*.34 + .07, Y(.12) - .02, Y(.12) + .42, .36*h + .17, .36*h + .20, 'plank', (.55, .38, .20)); fend(m, H, g, .4, .12, W, .08, .34, 0)
        pipe(m, [(.1 + .2*math.cos(q)*(1 - .02*q), Y(.86) + .15*math.sin(q), f + .30 + .010*q) for q in np.linspace(0, 14, 30)], .011, 'rope', (.10, .20, .45), 3); bx(m, -.18, .18, Y(.24), Y(.24) + .30, f, f + .24, 'gel', (.45, .05, .03), .02)
    G['bow_ropes'], G['stern_ropes'] = ropes(H, b, 1), ropes(H, b, -1); return G
def rib(l, b, seed):
    """Rubber boat with engine, console and bench (photo 1940, in front). It may lie along a jetty: side_ropes go to port."""
    from types import SimpleNamespace as NS
    G = {g: Mesh() for g in GEAR}; m = G['always']; r = .235; x0 = b/2 - r; y1 = .14*l; A = np.linspace(0, math.pi/2, lv(9, 6, 3)); half = [(x0*math.cos(a)**.8 if a < 1.57 else 0., y1 + (l/2 - r - y1)*math.sin(a), .30 + .24*math.sin(a)**2) for a in A]; aft = [(x0, -l/2 + d, .30) for d in lv((0, .10, .34, .9, 1.7), (0, .30, 1.2), (0, .30))]; R = aft + half; path = [(-x, y, z) for x, y, z in R] + R[:-1][::-1]; k = len(aft); rr = lv((.05, .15, r, r, r), (.06, r, r), (.08, r)) ; rad = list(rr) + [r]*len(half); rad = rad + rad[:-1][::-1]
    pipe(m, path, rad, 'tube', aged((1, 1, 1), .06, seed) if L < 1 else (1, 1, 1), lv(14, 8, 5), True); off = lambda q, d, up=0: [(x + d*(1 if x > 0 else -1 if x < 0 else 0)*min(1, abs(x)/x0), y + d*max(0, 1 - abs(x)/x0), z + up) for x, y, z in q]
    if L < 2: pipe(m, off(path[lv(2, 1):-lv(2, 1)], r), .032, 'matte', (.05, .05, .055), 4)
    if L < 1: pipe(m, [(x, y, z - .035*(i % 2)) for i, (x, y, z) in enumerate(off(path[2:-2], r*.72, r*.70))], .010, 'rope', (.10, .10, .11), 3)
    keel = lambda y: -.16 + .42*max(0, (y - .1*l)/(.4*l))**2; Q = R[lv(1, 1, 1):]; [grid(m, [[(g*x, y, z - .08), (0, y, min(z - .08, keel(y)))] for x, y, z in Q], 'gel', (.50, .50, .48), None, True, g > 0) for g in (1, -1)]
    grid(m, [[(-x, y, .20 + .5*max(0, z - .30)), (x, y, .20 + .5*max(0, z - .30))] for x, y, z in Q], 'deck', (.40, .41, .41), None, False, False); yt = -l/2 + .30; bx(m, -x0, x0, yt - .03, yt + .03, -.10, .60, 'gel', (.62, .62, .60)); E = NS(l=l - .6, h=.46); engine(m, E, 0, .85)
    bx(m, -.27, .27, -.05, .30, .20, .92, 'gel', (.70, .69, .65), .03 if L < 1 else 0); bx(m, -.36, .36, -.95, -.50, .20, .58, 'gel', (.66, .65, .61), .03 if L < 1 else 0)
    if L < 2: face(m, [(-.25, .26, .92), (.25, .26, .92), (.21, .12, 1.22), (-.21, .12, 1.22)], 'glass', DARK, both=True); bx(m, -.34, .34, -.93, -.52, .58, .66, 'cloth', (.045, .05, .06), .02 if L < 1 else 0)
    if L < 1: pipe(m, [(.16*math.cos(a), -.10 + .05*math.sin(a), .86 + .15*math.sin(a)) for a in np.linspace(0, math.tau, 13)], .014, 'matte', (.03, .03, .03), 5); bx(m, -.20, .20, yt + .08, yt + .36, .20, .44, 'gel', (.42, .04, .03), .02); [pipe(m, [(g*.62, yt + .1, .30), (g*.60, yt - .02, 1.25), (0, yt - .04, 1.36)], .020, 'steel', ALU, 6) for g in (1, -1)]
    if L < 2:
        for y in (-.30*l, .26*l): pipe(G['side_ropes'], [(-x0 + .1, y, .56), (-x0 - .45, y + .1, .46), (-x0 - .75, y + .25, .60)], .012, 'rope', ROPE, 3)
    G['bow_ropes'], G['stern_ropes'] = Mesh(), Mesh(); [pipe(G[q], [(g*.3*(q == 'stern_ropes'), e*(l/2 - .2), .55), (g*.4, e*(l/2 + (.75 if e > 0 else .95)), .60)], .012, 'rope', ROPE, 3) for q, e in (('bow_ropes', 1), ('stern_ropes', -1)) for g in (1, -1)]; return G
def tagus(l, b, seed):
    """Old wooden Tagus boat (varino): broad, flat, black tarred hull with a painted band, high curved stem, one leaning mast with the long yard and its brown sail tied to it."""
    G = {g: Mesh() for g in GEAR}; m = G['always']; h = .085*l; H = Hull(l, b, h, .62, .46, 1.15, .15, .10, .35); H.skin(m, ((.16, .13), (.42, .05)), n=lv(26, 13, 8)); H.deck(m, (.40, .27, .16), (.16, .62, .70) if L < 2 else None, 'plank', n=lv(20, 10, 6), floor=.55, seat=None); H.edge(m, .055, 'plank', (.30, .13, .05), .0, lv(20, 9, 6)); Y = lambda t: l*(t - .5)
    s = H.sheer(1); pipe(m, [(0, l*.5 - .10, s - .5), (0, l*.5 + .10, s + .05), (0, l*.5 + .13, s + .55), (0, l*.5 - .02, s + .80)], [.12, .12, .10, .05] if L < 1 else .1, 'stripe', (1, 1, 1), lv(8, 5, 4), True); top = np.array((0, .02*l, h + .80*l)); foot = np.array((0, .12*l, .3)); pipe(m, [tuple(foot), tuple(top)], [.13, .06], 'plank', (.42, .24, .11), lv(10, 6, 4), True)
    a, c = np.array((.18, .40*l, h + .16*l)), np.array((.18, -.24*l, h + .98*l)); on = lambda u: tuple(a*(1 - u) + c*u + np.array((0, 0, -.02*l*math.sin(math.pi*u)))); U = np.linspace(0, 1, lv(26, 9, 5)); pipe(m, [on(u) for u in U], .055, 'plank', (.42, .24, .11), lv(6, 4, 3), True); pipe(m, [tuple(np.array(on(u)) + (.03, 0, -.12)) for u in U], [(.05 + .12*math.sin(math.pi*min(1, u*1.05))**.6)*(1 + .10*math.sin(u*70)*(L < 1)) for u in U], 'furl', (1, 1, 1), lv(9, 5, 4), True)
    for g in (1, -1): pipe(m, [(g*(H.half(.55) - .05), .0, H.sheer(.55)), tuple(top - (0, 0, .4))], .014*lv(1, 1.3, 1.8), 'rope', (.16, .13, .10), 3)
    pipe(m, [(0, .49*l, s + .2), tuple(top - (0, 0, .2))], .016*lv(1, 1.3, 1.8), 'rope', (.16, .13, .10), 3); [face(m, [(g*.05, -l/2 - .62, -.3), (g*.05, -l/2 + .10, -.3), (g*.05, -l/2 + .02, h + .40), (g*.05, -l/2 - .22, h + .40), (g*.05, -l/2 - .36, .5)][::g], 'stripe', (1, 1, 1)) for g in (1, -1)]; bx(m, -.05, .05, -l/2 - .24, -l/2 + .02, h + .36, h + .41, 'stripe', (1, 1, 1)); face(m, [(-.05, -l/2 - .62, -.3), (.05, -l/2 - .62, -.3), (.05, -l/2 - .36, .5), (-.05, -l/2 - .36, .5)], 'stripe'); face(m, [(-.05, -l/2 - .36, .5), (.05, -l/2 - .36, .5), (.05, -l/2 - .22, h + .40), (-.05, -l/2 - .22, h + .40)], 'stripe'); bar(m, (0, -l/2 - .1, h + .42), (.15, -l/2 + 1.6, h + .62), .06, .07, 'plank', (.42, .24, .11))
    if L < 2:
        bx(m, -b*.24, b*.24, Y(.70), Y(.84), H.sheer(.72) - .05, H.sheer(.72) + .42, 'plank', (.34, .19, .09), .03 if L < 1 else 0); bx(m, -.3, .3, Y(.72), Y(.80), H.sheer(.72) + .42, H.sheer(.72) + .47, 'stripe', (1, 1, 1))
        for g in (1, -1): turned(m, [(.02, 0), (.17, .02), (.20, .3), (.17, .58), (.02, .6)], (g*.5, Y(.40), h - .55), 'plank', (.36, .22, .12), lv(12, 6)); [fend(m, H, g, t, .35, (.05, .04, .035), .14, .7, 0) for t in ((.3, .6) if L < 1 else ())]
    flag(G['flag'], (0, -l/2 + .1, h + .3), 1.5) if L < 2 else None; G['bow_ropes'], G['stern_ropes'] = ropes(H, b, 1), ropes(H, b, -1); return G
KINDS = dict(sail_11=(yacht, (11., 3.6), 21, dict(trunk=(.33, .74, .60), spread=(.36, .68), big=True)), sail_8=(yacht, (8., 2.75), 25, dict(trunk=(.38, .76, .64), spread=(.52,), big=False)), cabin=(cabin, (7.4, 2.75), 26, {}), covered=(covered, (6.4, 2.45), 27, {}), open=(open_boat, (4.8, 1.85), 28, {}), tagus=(tagus, (14., 4.2), 29, {}), rib=(rib, (4.9, 2.05), 30, {}))
def soup(G):
    """Triangles of one boat: corners, colour, normal, look."""
    V, C, N, K = [], [], [], []
    for g, m in G.items():
        if not m.f: continue
        seen = {}
        for f, x in zip(m.f, m.m):      # two layers of different colour in one place would flicker: both sides are drawn
            c = np.mean([m.t[i] for i in f], 0); old = seen.setdefault(frozenset(tuple(np.round(m.v[i], 3)) for i in f), (x, c)); assert old[0] == x and abs(old[1] - c).max() < .15, ('double layer', g, x)
        v, t = np.array(m.v, float), np.clip(np.array(m.t, float).reshape(-1, 3), 0, 1)
        for f, x in zip(m.f, m.m):
            if x == 'glass': t[[a for a in f if t[a].min() > .9]] = (.030, .042, .046)          # panes of the borrowed wheelhouse have no colour of their own
        F = [(f[0], f[i], f[i + 1], k) for k, f in enumerate(m.f) for i in range(1, len(f) - 1)]; F = np.array(F); I, k = F[:, :3], F[:, 3]; T = v[I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(n, axis=1) > 1e-8; I, k, T, n = I[ok], k[ok], T[ok], n[ok]
        s = np.array(m.s, bool)[k]; q = np.repeat(n[:, None], 3, 1); f = q[s].reshape(-1, 3)
        if s.any(): _, i = np.unique(np.round(T[s].reshape(-1, 3), 3), axis=0, return_inverse=True); i = i.ravel(); u = f / np.linalg.norm(f, axis=1)[:, None]; a = np.zeros((i.max() + 1, 3)); np.add.at(a, i, f); b = a[i]; good = (b*u).sum(1) > .5*np.linalg.norm(b, axis=1); q[s] = np.where(good[:, None], b, f).reshape(-1, 3, 3)
        look = np.array([(PAINT[LOOK[x][0]]/8, LOOK[x][1], LOOK[x][2], GEAR[g]/16) for x in m.m])[k]; V.append(T); C.append(t[I]); N.append(q); K.append(np.repeat(look[:, None], 3, 1))
    N = np.concatenate(N); return np.concatenate(V), np.concatenate(C), N/(np.linalg.norm(N, axis=2, keepdims=True) + 1e-20), np.concatenate(K)
class Glb(glb.Glb):
    def boat(s, name, T, C, N, K):
        turn = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).reshape(-1, 3); rows = np.c_[np.round(turn(T), 4), np.round(turn(N)*127), np.round(C.reshape(-1, 3)**(1/1)*255), np.round(K.reshape(-1, 4)*255)].astype('f4'); V, ix = np.unique(rows, axis=0, return_inverse=True)
        at = dict(POSITION=s.acc(V[:, :3], 'VEC3', 5126, min=V[:, :3].min(0).tolist(), max=V[:, :3].max(0).tolist()), NORMAL=s.acc(np.c_[V[:, 3:6], np.zeros(len(V))].astype('i1'), 'VEC3', 5120, normalized=True), COLOR_0=s.acc(np.c_[V[:, 6:9], np.full(len(V), 255)].astype('u1'), 'VEC4', 5121, normalized=True), _LOOK=s.acc(V[:, 9:13].astype('u1'), 'VEC4', 5121, normalized=True)); s.J['bufferViews'][glb.at_view(s, at['NORMAL'])]['byteStride'] = 4
        if not s.J['materials']: s.J['materials'].append(dict(name='boats', doubleSided=True, pbrMetallicRoughness=dict(roughnessFactor=1., metallicFactor=1.)))
        s.J['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=s.acc(ix.reshape(-1).astype('u4'), 'SCALAR', 5125), material=0)])); s.J['nodes'].append(dict(name=name, mesh=len(s.J['meshes']) - 1)); s.J['scenes'][0]['nodes'].append(len(s.J['nodes']) - 1)
REACH = dict(sail_11=.96, sail_8=.59, cabin=.71, covered=.65, open=.44, tagus=.62, rib=.29)      # AFT of each kind, checked against the corners
def main():
    global L, AFT
    out, facts = Glb(), {}
    for name, (f, size, seed, more) in KINDS.items():
        count, AFT = [], REACH[name]
        for L, tag in enumerate(('whole', 'middle', 'thin')): t = soup(f(*size, seed, **more)); assert np.isfinite(t[0]).all() and np.isfinite(t[2]).all(), name; out.boat(f'{tag}_{name}', *t); count.append(len(t[0]))
        L = 0; v = np.concatenate([np.array(m.v) for g, m in f(*size, seed, **more).items() if m.f and 'ropes' not in g and g != 'flag']); aft, fore = -v[:, 1].min() - size[0]/2, v[:, 1].max() - size[0]/2; assert abs(aft - AFT) < .02 and fore < .25, (name, aft, fore); print('behind', round(aft, 2), 'before', round(fore, 2), end=' ')
        facts[name] = dict(length=size[0], width=size[1], aft=AFT, triangles=count, gear=[g for g in GEAR if g != 'always' and f(*size, seed, **more)[g].f or g in ('hood',) and f is yacht]); print(name, size, 'triangles', count, 'height', v[:, 2].max().round(1)); assert count[0] <= 9000 and count[1] <= 2600 and count[2] <= 700, (name, count)
    out.save(HERE/'boats.glb'); (HERE/'data').mkdir(exist_ok=True); (HERE/'data/kinds.json').write_text(json.dumps({k: {a: b for a, b in v.items() if a != 'gear'} for k, v in facts.items()})); print('boats.glb', round((HERE/'boats.glb').stat().st_size/1e6, 2), 'MB')
if __name__ == '__main__': main()
