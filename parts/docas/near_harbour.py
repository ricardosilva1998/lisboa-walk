# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Near version, steps 5, 6, 8: boats (one rich mesh per kind of the far version, same names and places), pontoons with fingers, floats, piles and gangways, the canopy. Photos 5, 17, 33, 36, 37, 42. Boats: bow to +y, middle at 0, 0, water at z 0."""
import math, random
import numpy as np
from kit import *
import build as B
from near_quay import rowed
WATER, TOP = B.WATER, B.TOP
LINES = B.pontoons()[1]; P_ = B.quay_line()[0]; BERTHS, FINGERS = B.berths(LINES, B.offset(P_, np.full(len(P_), -1.2)))          # as in build.main()
WHITE, GEL, DARK, ANTIF = (.80, .79, .75), (.70, .69, .65), (.012, .016, .020), (.10, .020, .018)
def smooth(a, b, x): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
# ---------- pieces of boats
class Hull:
    """Shape of a hull. t: 0 stern to 1 bow. tw: width of the stern, tm: widest place, vee: 0 round (sails), 1 hard (motor boats), rake: how far the stem leans out."""
    def __init__(s, l, b, h, tw=.72, tm=.42, rise=.30, vee=0., rake=.09, deep=.38): s.l, s.b, s.h, s.tw, s.tm, s.rise, s.vee, s.rake, s.deep = l, b, h, tw, tm, rise, vee, rake, deep
    def half(s, t): return s.b/2*(s.tw + (1 - s.tw)*math.sin(math.pi/2*min(1, t/s.tm)) if t < s.tm else max(.004, (1 - ((t - s.tm)/(1 - s.tm))**2.15)**.92))
    def sheer(s, t): return s.h*(1 + s.rise*max(0, (t - .3)/.7)**2 + .05*max(0, (.3 - t)/.3)**2)
    def at(s, t, z):
        """Point of the skin at station t and height z, on the right side."""
        zs, zk = s.sheer(t), -s.deep*(1 - .75*smooth(.75, 1, t)); u = min(1, max(0, (z - zk)/(zs - zk))); f = (1 - (1 - u)**2.3)**.5*(1 - s.vee) + s.vee*min(1, .55*(u/.30) if u < .30 else .55 + .45*((u - .30)/.70)**.8); g = float(smooth(.55, 1, t)); f = f*(1 - g) + u**.75*g
        return s.half(t)*f, s.l*(t - .5) - s.rake*s.l*(1 - u)*t**5 + .03*s.l*(1 - u)*(1 - t)**6*(1 - s.vee), z
    def skin(s, m, tint, stripes=(), stern=None, n=14):
        """stripes: (height below the sheer or, negative, above the water; width; tint)."""
        T_ = [1 - (1 - i/n)**1.25 for i in range(n + 1)]
        def rows(t):
            zs = s.sheer(t); cut = [(-s.deep*(1 - .75*float(smooth(.75, 1, t))), ANTIF), (.045, ANTIF), (.05, None), (.55*zs, None)]
            for d, w, c in stripes: z = -d if d < 0 else zs - d; cut += [(z - .004, None), (z, c), (z + w, c), (z + w + .004, None)]
            return sorted(cut + [(zs, None)], key=lambda q: q[0])
        for g in (1, -1):
            P, C = [], []
            for t in T_: R = rows(t); P.append([(g*x, y, z) for x, y, z in (s.at(t, z) for z, _ in R)]); C += [c if c else tint((g, *p[1:])) if callable(tint) else tint for (z, c), p in zip(R, P[-1])]
            k = len(m.v); grid(m, P, 'gel', (1, 1, 1), None, True, g < 0); m.t[k:] = C
        R = rows(0); a = [s.at(0, z) for z, _ in R]; k = len(m.v); grid(m, [[(-x, y, z) for x, y, z in a], a], 'gel', (1, 1, 1), None, False); m.t[k:] = [c if c else (stern or (tint(p) if callable(tint) else tint)) for (z, c), p in zip(R + R, a + a)]
    def deck(s, m, tint, well=None, mat='gel', n=14, floor=.45, seat=(.62, .60, .55)):
        """Deck with a little camber; well = (from, to, share of the width) is the cockpit: coaming, benches, floor."""
        T_ = sorted({round(i/n, 4) for i in range(n + 1)} | ({well[0], well[1]} if well else set())); X = lambda t, k: s.half(t)*(.985 if abs(k) == 2 else well[2] if well else .5)*(np.sign(k) if k else 0)
        P = [[(X(t, k), s.l*(t - .5), s.sheer(t) + .045*(1 - (X(t, k)/max(.01, s.half(t)))**2)) for k in (-2, -1, 1, 2)] for t in T_]
        for a, b, t, u in zip(P, P[1:], T_, T_[1:]):
            for j in range(3):
                if j == 1 and well and well[0] <= (t + u)/2 <= well[1]: continue
                face(m, [a[j], a[j + 1], b[j + 1], b[j]], mat, tint)
        if not well: return
        S = [t for t in T_ if well[0] <= t <= well[1]]; w = lambda t: s.half(t)*well[2]; Y = lambda t: s.l*(t - .5); f = s.h - floor; bench = f + .38
        for g in (1, -1):
            for a, b in zip(S, S[1:]):
                q = lambda t, k, z: (g*k, Y(t), z); C = [(w(a) + .03, w(b) + .03, s.sheer(a) + .03, s.sheer(b) + .03), (w(a) + .02, w(b) + .02, s.sheer(a) + .15, s.sheer(b) + .15), (w(a) - .05, w(b) - .05, s.sheer(a) + .15, s.sheer(b) + .15), (w(a) - .08, w(b) - .08, bench, bench), (w(a) - .48, w(b) - .48, bench, bench), (w(a) - .50, w(b) - .50, f, f), (0, 0, f, f)]
                for i, (e, h) in enumerate(zip(C, C[1:])): v = [q(a, max(0, e[0]), e[2]), q(b, max(0, e[1]), e[3]), q(b, max(0, h[1]), h[3]), q(a, max(0, h[0]), h[2])]; face(m, v[::g], 'gel' if i != 3 else 'plank' if seat is None else 'gel', (.70, .52, .36) if i == 3 and seat is None else mul(tint, .92) if i != 3 else seat)
        for t, g in ((S[0], 1), (S[-1], -1)): k = w(t); v = [(-k, Y(t), f), (-k, Y(t), s.sheer(t) + .1), (k, Y(t), s.sheer(t) + .1), (k, Y(t), f)]; face(m, v[::g], 'gel', mul(tint, .9)); face(m, [(a, b - .04*g, c) for a, b, c in v[::-g]], 'gel', tint)
    def edge(s, m, r=.022, mat='steel', tint=T['alu'], drop=0., n=12):
        """Rail or rubber along the edge of the deck."""
        for g in (1, -1): pipe(m, [(g*s.half(t)*1.0, s.l*(t - .5), s.sheer(t) + .015 - drop) for t in np.linspace(0, .995, n)], r, mat, tint, 4)
def loft(m, S, mat, tint=(1, 1, 1), e=.5, n=8, ends=True, smooth=True):
    """Rounded body along y: stations (y, half width, foot, top[, middle x]); e: 1 = half circle, near 0 = square."""
    A = [math.pi*i/n for i in range(n + 1)]; P = [[((q[4] if len(q) > 4 else 0) + q[1]*math.copysign(abs(math.cos(a))**e, math.cos(a)), q[0], q[2] + (q[3] - q[2])*abs(math.sin(a))**e) for a in A] for q in S]; grid(m, P, mat, tint, None, smooth, True)
    if ends: face(m, P[0], mat, tint); face(m, P[-1][::-1], mat, tint)
def pane(m, S, z0, z1, g, y0, y1, e=.5, mat='gel', tint=DARK, out=.006, slant=.0):
    """Dark window lying on the side of a loft S."""
    def on(y, z): q = [np.interp(y, [s[0] for s in S], [s[k] for s in S]) for k in (1, 2, 3)]; u = min(.999, max(0, (z - q[1])/(q[2] - q[1])))**(1/e); return (g*(q[0]*(1 - u*u)**(e/2) + out), y, z)
    k = max(2, round((y1 - y0)/.35) + 1); Y = np.linspace(y0, y1, k); grid(m, [[on(y, z0), on(y + slant*(1 if i == 0 else -1 if i == k - 1 else 0), z1)] for i, y in enumerate(Y)], mat, tint, None, False, g < 0)
def fender(m, x, y, z, c=WHITE, r=.11, h=.6): turned(m, [(.015, 0), (r*.7, .04), (r, .12), (r, h - .12), (r*.7, h - .04), (.03, h), (.03, h + .06)], (x, y, z), 'gel', c, 8); pipe(m, [(x, y, z + h), (x*.97, y, z + h + .55)], .008, 'matte', (.4, .42, .45), 3)
def outboard(m, y, z, x=0., s=1., tint=(.02, .022, .026), up=False):
    """Outboard engine: rounded cowl, leg, bracket."""
    k = len(m.v); loft(m, [(y - .64*s, .07*s, z + .36*s, z + .52*s, x), (y - .60*s, .13*s, z + .26*s, z + .68*s, x), (y - .48*s, .175*s, z + .21*s, z + .78*s, x), (y - .28*s, .19*s, z + .20*s, z + .82*s, x), (y - .10*s, .18*s, z + .21*s, z + .77*s, x), (y - .02*s, .13*s, z + .26*s, z + .64*s, x)], 'gel', tint, .72, 10); bx(m, x - .11*s, x + .11*s, y - .50*s, y - .12*s, z - .10*s, z + .24*s, 'gel', tint, .02); bx(m, x - .055*s, x + .055*s, y - .46*s, y - .22*s, z - 1.0*s, z - .08*s, 'gel', tint, .01); bx(m, x - .14*s, x + .14*s, y - .14*s, y + .06*s, z - .30*s, z + .12*s, 'steel', (.18, .18, .19), .01); bx(m, x - .10*s, x + .10*s, y - .62*s, y - .10*s, z - .62*s, z - .59*s, 'gel', tint); face(m, [(x + .193*s, y - .5*s, z + .42*s), (x + .195*s, y - .12*s, z + .42*s), (x + .19*s, y - .12*s, z + .47*s), (x + .188*s, y - .5*s, z + .47*s)], 'matte', (.62, .62, .62)); face(m, [(x - .193*s, y - .5*s, z + .42*s), (x - .188*s, y - .5*s, z + .47*s), (x - .19*s, y - .12*s, z + .47*s), (x - .195*s, y - .12*s, z + .42*s)], 'matte', (.62, .62, .62))
    if up:                                                     # tilted out of the water
        c, s_ = math.cos(.95), math.sin(.95)
        for i in range(k, len(m.v)): a, b, h = m.v[i]; u, w = b - (y - .05), h - (z + .05); m.v[i] = (a, y - .05 + u*c + w*s_*.9, z + .05 - u*s_ + w*c)
def rails(m, H, a, b, posts, h=.62, wire=True, inside=.05):
    """Posts and two wires along both sides from a to b."""
    for g in (1, -1):
        Q = [(g*(H.half(t) - inside), H.l*(t - .5), H.sheer(t)) for t in np.linspace(a, b, posts)]
        for x, y, z in Q: pipe(m, [(x, y, z), (x*1.01, y, z + h)], .012, 'steel', T['alu'], 4)
        for k in (.5, .98): pipe(m, [(x*1.005, y, z + h*k) for x, y, z in Q], .005 if wire else .012, 'steel', (.5, .5, .5) if wire else T['alu'], 3)
def pulpit(m, H, a=.86, h=.64):
    """Bent tube round the bow."""
    t = [a, .92, .965]; R = [(H.half(q) - .03, H.l*(q - .5), H.sheer(q)) for q in t]; top = [(x + .02, y + .10, z + h) for x, y, z in R] + [(.10, H.l*.5 + .14, H.sheer(1) + h + .03)]
    for k in (1, .5): pipe(m, [(x, y, z - h*(1 - k)) for x, y, z in top] + [(-x, y, z - h*(1 - k)) for x, y, z in top[::-1]], .015, 'steel', T['alu'], 5)
    for (x, y, z), q in zip(R, top): [pipe(m, [(g*x, y, z), (g*q[0], q[1], q[2])], .014, 'steel', T['alu'], 4) for g in (1, -1)]
def pushpit(m, H, h=.62):
    w, y, z = H.half(0) - .06, -H.l/2 + .06, H.sheer(0); L = .085*H.l
    for g in (1, -1): [pipe(m, [(g*w, y + L, z + h*k), (g*w, y + .05, z + h*k), (g*(w - .08), y, z + h*k), (g*w*.35, y - .02, z + h*k)], .015, 'steel', T['alu'], 4) for k in (1, .5)]; [pipe(m, [(g*u, v, z), (g*u, v, z + h)], .015, 'steel', T['alu'], 4) for u, v in ((w, y + L), (w, y + .03), (w*.35, y - .01))]
def rig(m, H, mast, top, boom, cover, seed, tint=T['alu'], furl=T['blue'], spread=(.52,), hoist=None):
    """Mast with spreaders, boom under its cover, stays, a furled front sail, ropes led aft."""
    r = random.Random(seed); y, l = mast, H.l; z0 = H.sheer(.6) + .25; e = .055 + .003*l; pipe(m, [(0, y, z0 - .4), (0, y, top*.6), (0, y - .02*l*.3, top)], [e, e*.95, e*.72], 'steel', tint, 8); c = (H.half(.5 + y/l) - .10, y - .12, H.sheer(.5 + y/l)); s = 0
    for f in spread:
        z = z0 + (top - z0)*f; w = c[0]*(.78 if f > .5 else .92)
        for g in (1, -1): bar(m, (0, y, z), (g*w, y - .18, z + .06), .07, .022, 'steel', tint)
        s = w
    tip = (0, y - .006*l, top - .1); f = max(spread); zf = z0 + (top - z0)*f
    for g in (1, -1): pipe(m, [(g*c[0], c[1], c[2]), (g*s, y - .18, zf + .06), tip], .0075, 'steel', (.42, .42, .42), 3); pipe(m, [(g*c[0], c[1] - .35, c[2]), (0, y, zf - .1)], .006, 'steel', (.42, .42, .42), 3); bar(m, (g*c[0], c[1], c[2] - .02), (g*c[0], c[1], c[2] + .24), .022, .03, 'steel', (.5, .5, .5))
    bow = (0, l*.487, H.sheer(1) + .12); pipe(m, [bow, tip], .007, 'steel', (.42, .42, .42), 3); pipe(m, [(0, -l*.49, H.sheer(0) + .1), tip], .007, 'steel', (.42, .42, .42), 3)
    if furl: q = lambda k: tuple(np.array(bow)*(1 - k) + np.array(tip)*k); pipe(m, [q(.035), q(.05), q(.16), q(.45), q(.78), q(.90), q(.91)], [.05, .075, .088, .078, .055, .038, .012], 'cloth', aged(furl, .22, seed, (1.2, 3.2), (.8, .8, .75)), 12); turned(m, [(.09, 0), (.09, .1)], q(.03), 'steel', (.05, .05, .05), 8)
    n = 11; bz = z0 + .95; B_ = [(0, y - .12 - boom*i/(n - 1), bz + .05*i/(n - 1)) for i in range(n)]; pipe(m, [B_[0], B_[-1]], .055, 'steel', tint, 6, True)                    # boom and the sail folded on it
    if cover:                                                  # laced round the folded sail: full at the mast, thin at the end, a soft waist under every tie
        K = 34; S_ = []
        for i in range(K): k = i/(K - 1); fat = min(1, 6*k + .35)*min(1, 7*(1 - k) + .30); tie = 1 - .05*math.exp(-((k*4.3 + .35*math.sin(5*k + seed)) % 1 - .5)**2/.02); S_.append((y - .12 - boom*k, (.055 + .135*(1 - .55*k))*fat*tie*(1 + .07*math.sin(4.1*k*math.pi + seed)), bz + .05*k - .10 - .025*fat, bz + .05*k + (.44 - .24*k)*fat*tie*(1 + .035*math.sin(2.6*k*math.pi + seed*2)) + .22*math.exp(-k*16)))
        loft(m, S_[::-1], 'cloth', aged(cover, .2, seed), .85, 10)
    pipe(m, [B_[-1], tip], .004, 'steel', (.6, .6, .58), 3); pipe(m, [(0, B_[-3][1], bz - .05), (.0, B_[-3][1] + .1, H.sheer(.2) + .15)], .02, 'matte', (.5, .48, .42), 4); [pipe(m, [(g*.09, y + .02, top*.96), (g*.10, y - .03, z0 + .1)], .005, 'matte', c_, 3) for g, c_ in ((1, (.55, .10, .08)), (-1, (.50, .50, .48)))]
    turned(m, [(.012, 0), (.012, .7)], (.03, y, top), 'steel', (.6, .6, .6), 4); bar(m, (-.16, y - .02, top + .12), (.18, y - .02, top + .12), .012, .012, 'steel', (.3, .3, .3)); turned(m, [(.05, 0), (.06, .05), (.02, .09)], (0, y + .02, top), 'gel', (.7, .7, .7), 6)
def arch(m, y0, y1, w, z, h, tint, seed=0, mat='cloth'):
    """Spray hood: cloth over hoops, open to the stern, with a clear window in front."""
    n = 9; A = np.linspace(0, math.pi, n); hoop = lambda y, k, u: [(w*k*math.copysign(abs(math.cos(a))**.6, math.cos(a)), y, z + h*u*math.sin(a)**.6) for a in A]; P = [hoop(y1, .92, .12), hoop(y1 - .45*(y1 - y0), .97, .80), hoop(y0 + .2*(y1 - y0), 1, 1), hoop(y0, 1, .97)]; grid(m, P[::-1], mat, aged(tint, .15, seed), None, True, True); grid(m, [[(x*.985, y, q - .012) for x, y, q in R] for R in P[::-1]], mat, mul(tint, .5), None, True)
    a, b = P[0], P[1]; mid = lambda i, k: tuple(np.array(a[i])*(1 - k) + np.array(b[i])*k + (0, .012, .012)); [face(m, [mid(i, .18), mid(i, .85), mid(i + 1, .85), mid(i + 1, .18)][::-1], 'gel', (.10, .12, .13), both=True) for i in (2, 3, 4, 5)]
def wheel(m, y, z, r=.42):
    """Steering wheel on its stand."""
    A = np.linspace(0, math.tau, 15); pipe(m, [(r*math.cos(a), y - .05, z + r*math.sin(a)) for a in A], .014, 'steel', (.6, .6, .6), 4); [bar(m, (0, y - .05, z), (r*math.cos(a), y - .05, z + r*math.sin(a)), .012, .012, 'steel', (.6, .6, .6)) for a in (.5, 1.76, 3.0, 4.3, 5.5)]; bx(m, -.10, .10, y - .02, y + .14, z - .75, z + .12, 'gel', WHITE, .02); turned(m, [(.09, 0), (.10, .05), (.05, .11)], (0, y + .06, z + .12), 'gel', (.05, .05, .05), 8)
def winch(m, x, y, z): turned(m, [(.075, 0), (.06, .04), (.05, .10), (.07, .15), (.03, .16)], (x, y, z), 'steel', (.55, .55, .55), 8)
def anchor(m, H): y, z = H.l/2, H.sheer(1); bar(m, (0, y - .35, z + .06), (0, y + .14, z + .05), .10, .04, 'steel', (.55, .55, .54)); bar(m, (0, y - .3, z + .11), (0, y + .20, z + .02), .03, .05, 'steel', (.40, .40, .39)); bar(m, (0, y + .18, z + .03), (0, y - .02, z - .20), .03, .06, 'steel', (.38, .38, .37)); [face(m, [(0, y + .13, z - .02), (0, y - .06, z - .22), (g*.14, y - .10, z - .14)], 'steel', (.36, .36, .35), both=True) for g in (1, -1)]
def yacht(l, b, seed, hull=WHITE, cover=T['blue'], furl=T['blue'], mast=1.28, stripes=(), hood=T['blue'], steer='wheel', teak=False, tw=.72, spread=(.52,), wood=False, soft=False, trunk=(.36, .72, .60), dodger=True):
    """Sailing yacht. trunk: from, to (of the length), share of the width; the sizes follow the far version."""
    m = Mesh(); r = random.Random(seed); h = .1*l + .05; H = Hull(l, b, h, tw, .44, .30, 0, .10); H.skin(m, aged(hull, .05, seed, (.05, .34), (.80, .76, .60)), stripes); H.deck(m, GEL, (.07, trunk[0] - .01, .60), 'plank' if teak else 'gel', seat=None if teak or wood else (.62, .60, .55)); H.edge(m, .02, 'plank' if wood else 'steel', (.42, .24, .13) if wood else T['alu']); Y = lambda t: l*(t - .5)
    a, c, w = trunk; z = h - .05; S = [(Y(a), b*w*.50, z, h + .50), (Y(a + .10), b*w*.52, z, h + .52), (Y((a + c)/2 + .03), b*w*.49, z, h + .47), (Y(c - .05), b*w*.36, z, h*1.02 + .30), (Y(c), b*w*.24, z, h*1.04 + .10)]; loft(m, S, 'gel', aged(WHITE, .05, seed + 1), .42, 10)
    k = 3 if l > 10 else 2; Q = np.linspace(Y(a) + .25, Y(c - .12), k + 1)
    for g in (1, -1): [pane(m, S, h + .20, h + .38, g, p + .06, q - .10, .42, slant=.05) for p, q in zip(Q, Q[1:])]
    bx(m, -.32, .32, Y(a) - .02, Y(a) + .75, h + .44, h + .56, 'gel', GEL, .02); bx(m, -.27, .27, Y(a) - .035, Y(a) - .005, h - .30, h + .46, 'plank', (.55, .30, .16), 0); [bx(m, -.27, .27, Y(a) - .04, Y(a) - .03, h - .30 + .25*i, h - .29 + .25*i, 'steel', (.05, .04, .03)) for i in (1, 2)]
    for t in ((c + .06, .26), (c - .17, .22)): y = Y(t[0]); q = (H.sheer(t[0]) + .045) if t[0] > c else h + .455; bx(m, -t[1], t[1], y - t[1], y + t[1], q - .02, q + .045, 'gel', (.035, .045, .05), .015); bx(m, -t[1] - .03, t[1] + .03, y - t[1] - .03, y + t[1] + .03, q - .03, q + .015, 'steel', T['alu'])
    if dodger: arch(m, Y(a) - .35, Y(a) + .85, b*w*.47, h + .46, .62, hood, seed)
    pulpit(m, H); pushpit(m, H); rails(m, H, .18, .84, 6 if l > 9 else 5); anchor(m, H); rig(m, H, .1*l, h + mast*l, .40*l, cover, seed, (.42, .20, .09) if wood else T['alu'], furl, spread)
    if steer == 'wheel': wheel(m, Y(.13), h + .38, .40 + .02*(l - 10))
    else: bar(m, (0, Y(.03), h + .22), (.12, Y(.17), h + .36), .035, .045, 'plank', (.48, .26, .13)); bx(m, -.025, .025, -l/2 - .30, -l/2 - .02, -.4, h + .22, 'gel', WHITE)
    for g in (1, -1): winch(m, g*(H.half(.2)*.60 + .10), Y(.20), h + .13); winch(m, g*(H.half(.28)*.60 + .10), Y(.29), h + .13); [bar(m, (g*(H.half(t) - .13), Y(t) - .11, H.sheer(t) + .07), (g*(H.half(t) - .13), Y(t) + .11, H.sheer(t) + .07), .025, .025, 'steel', (.6, .6, .6)) for t in (.05, .93)]
    for g, t in ((1, .30), (1, .52), (-1, .33), (-1, .60), (-1, .20)): t += r.uniform(-.04, .04); fender(m, g*(H.half(t) + .09), Y(t), r.uniform(.40, .60), r.choice((WHITE, WHITE, (.05, .10, .30), (.60, .60, .56))), .10)
    if soft: a = np.linspace(-.3, math.pi + .3, 11); pipe(m, [(-H.half(0)*.5 + .27*math.cos(q), -l/2 + .02, H.sheer(0) + .42 + .27*math.sin(q)) for q in a], .055, 'gel', (.70, .30, .03), 6, True)          # horseshoe buoy on the stern rail
    for i in range(3): x = r.uniform(-.5, .5)*b*.3; y = Y(.07 + .25*r.random()); pipe(m, [(x + .16*math.cos(q)*(1 - .02*q), y + .16*math.sin(q), h - .04 + .012*q) for q in np.linspace(0, 12, 30)], .010, 'matte', r.choice(((.55, .52, .45), (.10, .16, .40), (.45, .08, .06))), 3)      # coils of rope
    return m
def seat(m, x, y, z, tint=(.60, .58, .52), w=.24): bx(m, x - w, x + w, y - .22, y + .24, z, z + .42, 'gel', WHITE, .03); bx(m, x - w, x + w, y - .20, y + .22, z + .42, z + .52, 'cloth', tint, .03); bx(m, x - w, x + w, y - .28, y - .19, z + .46, z + .92, 'cloth', tint, .03)
def cabin_boat(l, b, seed):
    """Small fishing cruiser with a wheelhouse and real glass (photos 5, 17)."""
    m = Mesh(); h = .13*l; H = Hull(l, b, h, .84, .45, .34, .8, .13, .34); H.skin(m, aged(WHITE, .05, seed, (.05, .30), (.80, .76, .60)), ((.16, .07, (.03, .07, .22)), (.27, .02, (.03, .07, .22)))); H.deck(m, GEL, (.05, .37, .76), floor=.62); H.edge(m, .030, 'matte', (.06, .06, .065)); Y = lambda t: l*(t - .5); y0, y1 = -.16*l, .15*l; w0, w1, z, t = b*.37, b*.31, h - .02, h + 1.12
    S = [(y1 - .1, w1, z, h + .36), (.24*l, b*.27, z, h + .36), (.30*l, b*.20, z, h + .30), (.35*l, b*.10, z, h + .16)]; loft(m, S, 'gel', WHITE, .4, 10); bx(m, -.24, .24, .2*l - .22, .2*l + .24, h + .34, h + .40, 'gel', (.04, .05, .055), .015)
    R = [(-w0, y0), (w0, y0), (w1, y1), (-w1, y1)]; up = lambda p, q: (p[0]*(1 - .10*q), p[1] - (.36*q if p[1] > 0 else -.04*q), h + q*1.10)      # corner posts lean in
    for i, j, kind in ((1, 2, 's'), (2, 3, 'f'), (3, 0, 's')):
        a, c = R[i], R[j]; L = lambda u, q: tuple(np.array(up(a, q))*(1 - u) + np.array(up(c, q))*u); n = 3 if kind == 'f' else 2
        for q0, q1 in ((0, .40), (.93, 1)): face(m, [L(0, q0), L(1, q0), L(1, q1), L(0, q1)], 'gel', WHITE, both=True)
        for k in range(n + 1): u = min(.97, max(.03, k/n)); bar(m, L(u, .40), L(u, .94), .07, .04, 'gel', WHITE)
        for k in range(n): u, v = k/n + .03, (k + 1)/n - .03; face(m, [L(u, .42), L(v, .42), L(v, .92), L(u, .92)], 'glass', both=True); [bar(m, L(e, f), L(g_, d), .02, .02, 'matte', (.02, .02, .02)) for e, f, g_, d in ((u, .42, v, .42), (u, .92, v, .92))]
    loft(m, [(y0 - .45, w0*.98, t - .03, t + .05), (y0 + .1, w0*1.02, t - .03, t + .10), (y1 - .5, w1*1.05, t - .03, t + .10), (y1 - .22, w1*.95, t - .03, t + .03)], 'gel', aged(WHITE, .06, 3), .35, 8); face(m, [(-w0, y0 - .4, t - .03), (-w1, y1 - .25, t - .03), (w1, y1 - .25, t - .03), (w0, y0 - .4, t - .03)], 'gel', GEL)
    for g in (1, -1): pipe(m, [(g*w0*.9, y0 - .35, h + .1), (g*w0*.9, y0 - .38, t - .02)], .018, 'steel', T['alu'], 5); pipe(m, [(g*.42, y0 + .1, t + .10), (g*.42, y0 + .1, t + .20), (g*.38, y1 - .6, t + .20), (g*.38, y1 - .6, t + .10)], .012, 'steel', T['alu'], 4)
    f = h - .62; bx(m, -.18, w0*.86, y1 - .62, y1 - .34, f, h + .42, 'gel', GEL, .02); wheel(m, y1 - .66, h + .40, .19); seat(m, .34, y0 + .55, f + .3); seat(m, -.36, y0 + .42, f + .3); bx(m, -.45, .45, -l/2 + .30, -l/2 + .62, f, f + .42, 'gel', WHITE, .03); bx(m, -.43, .43, -l/2 + .31, -l/2 + .61, f + .42, f + .50, 'cloth', (.06, .11, .30), .02)
    pulpit(m, H, .74, .52); rails(m, H, .42, .74, 3, .52, False); anchor(m, H); outboard(m, -l/2 - .02, h*.72, 0, 1.05); pipe(m, [(-.5, y0 + .3, t + .1), (-.62, y0 - .3, t + 1.9)], .010, 'gel', WHITE, 4); pipe(m, [(.55, y0 + .2, t + .1), (.60, y0 - .1, t + 1.2)], .008, 'gel', (.1, .1, .1), 4); turned(m, [(.10, 0), (.24, .03), (.25, .14), (.18, .20), (.03, .22)], (0, y1 - .9, t + .08), 'gel', WHITE, 10)
    for g in (1, -1): [pipe(m, [(g*b*.36, -l/2 + .75, h - .2), (g*(b*.36 + .1), -l/2 + .55, h + 1.9 + .3*g)], .010, 'matte', (.04, .04, .05), 4)]; fender(m, g*(H.half(.25) + .10), Y(.27), .42, (.05, .10, .30)); fender(m, g*(H.half(.55) + .10), Y(.52 + .04*g), .50, WHITE)
    return m
def covered_boat(l, b, seed, cover, hull=WHITE, humps=((.38, 1.0),), stripes=(), up=False):
    """Motor boat under its winter cover: cloth over the windscreen, pulled down over the edge with cords, folds (photos 17, 42)."""
    m = Mesh(); r = random.Random(seed); h = .13*l; H = Hull(l, b, h, .86, .45, .32, .85, .14, .34); H.skin(m, aged(hull, .06, seed, (.05, .30), (.80, .76, .60)), stripes); H.edge(m, .032, 'matte', (.07, .07, .075), .02); H.deck(m, GEL); Y = lambda t: l*(t - .5); N, K = 17, 13; P = []; ph = [r.uniform(0, 6) for _ in range(5)]
    for i in range(N):
        t = .035 + .80*i/(N - 1); ridge = sum(a*math.exp(-((t - c)/.17)**2) for c, a in humps)*.95 + .16; w = H.half(t)*1.025 + .02; zs = H.sheer(t); row = []
        for j in range(K):
            u = -1 + 2*j/(K - 1); fold = .016*math.sin(9*u + ph[0] + 7*t) + .012*math.sin(23*t*l/6 + 5*u + ph[1]) + .02*math.sin(31*t + ph[2])*abs(u)**3; s_ = 1 - abs(u)**(1.7 + .7*math.sin(5*t + ph[3])); hem = abs(u) == 1; z = zs - (.10 + .03*math.sin(17*t + ph[4])) if hem else zs + .02 + ridge*max(0, s_)*(.93 if j != K//2 else 1) + fold*(1 - .4*abs(u)); row.append((w*(1.0 if hem else u*1.0 + .03*math.copysign(1, u)*(abs(u) > .8)) if u >= 0 else -w*(1.0 if hem else -u + .03*(abs(u) > .8)), Y(t) + .02*math.sin(4*u + ph[0]), z))
        P.append(row)
    c = aged(cover, .22, seed, None, None, None); grid(m, P, 'cloth', c, None, True, True); face(m, P[0], 'cloth', mul(cover, .8)); face(m, P[-1][::-1], 'cloth', mul(cover, .8))
    for i in range(1, N - 1, 2):
        for j, g in ((0, -1), (K - 1, 1)): p = P[i][j]; pipe(m, [p, (p[0]*1.0 + g*.01, p[1] + .1, p[2] - .16)], .006, 'matte', (.55, .55, .5), 3)
    for t in (.24, .56): i = round((t - .035)/.80*(N - 1)); pipe(m, [(x*1.008, y, z + .012) for x, y, z in P[i]], .009, 'matte', (.50, .48, .42), 3)
    outboard(m, -l/2 - .02, h*.74, 0, .95, r.choice(((.02, .022, .026), (.05, .06, .07))), up); pulpit(m, H, .88, .30)
    for g, t in ((1, .3), (-1, .42), (1, .62)): fender(m, g*(H.half(t) + .10), Y(t), .42, r.choice((WHITE, (.05, .10, .30))))
    return m
def tour_boat(l, b, seed):
    """White boat of two decks for trips on the river (photos 27, 36, 42)."""
    m = Mesh(); h = 1.7; H = Hull(l, b, h, .90, .40, .26, .55, .08, .5); H.skin(m, aged(WHITE, .05, seed, (.05, .5), (.80, .76, .60)), ((.34, .10, (.02, .035, .09)), (.50, .025, (.02, .035, .09))), n=18); H.deck(m, GEL, n=16); H.edge(m, .05, 'matte', (.05, .05, .055), .06, 16); Y = lambda t: l*(t - .5)
    S = [(-.42*l, b*.43, 1.6, 3.52), (-.10*l, b*.43, 1.6, 3.55), (.10*l, b*.40, 1.6, 3.52), (.20*l, b*.36, 1.6, 2.95), (.28*l, b*.28, 1.6, 2.0)]; loft(m, S, 'gel', aged(WHITE, .04, 2), .16, 12, smooth=False)
    Q = np.linspace(-.40*l, .13*l, 8)
    for g in (1, -1): [pane(m, S, 2.35, 3.10, g, p + .07, q - .07, .16, slant=0) for p, q in zip(Q, Q[1:])]; [pane(m, S, 2.32, 2.35, g, p + .07, q - .07, .16, 'steel', T['alu'], .012) for p, q in zip(Q, Q[1:])]
    A, C = S[2], S[3]
    for i in range(4):                                         # slanted front windows
        u, v = -1 + .5*i + .04, -1 + .5*(i + 1) - .04; q = lambda k, f: (k*(A[1]*(1 - f) + C[1]*f)*.93, A[0]*(1 - f) + C[0]*f + .015, A[3]*(1 - f) + C[3]*f + .03); face(m, [q(u, .92), q(v, .92), q(v, .15), q(u, .15)], 'gel', DARK)
    bx(m, -.45, .45, -.42*l - .02, -.42*l + .02, 1.75, 3.35, 'gel', DARK); D = [(-.40*l, b*.36, 5.28, 5.42), (-.1*l, b*.37, 5.30, 5.48), (.10*l, b*.32, 5.28, 5.40)]; loft(m, D, 'gel', WHITE, .3, 8)
    W = [(-.36*l + .06*l*i, b*.345) for i in range(8)]
    for g in (1, -1):
        for i, (y, w) in enumerate(W): i % 2 or bar(m, (g*w, y, 3.5), (g*w*.97, y, 5.32), .06, .06, 'gel', WHITE)
        for z in (3.95, 4.25, 4.55): pipe(m, [(g*b*.40, -.41*l, z), (g*b*.40, .05*l, z), (g*b*.33, .10*l, z), (0, .115*l, z)], .018, 'steel', T['alu'], 5)
        for y in np.linspace(-.41*l, .05*l, 7): pipe(m, [(g*b*.40, y, 3.5), (g*b*.40, y, 4.55)], .018, 'steel', T['alu'], 4)
        for y in np.linspace(-.34*l, -.02*l, 5): bx(m, g*b*.12 - .5, g*b*.12 + .5, y - .18, y + .20, 3.92, 3.97, 'plank', (.75, .55, .38)); bx(m, g*b*.12 - .5, g*b*.12 + .5, y - .24, y - .20, 3.97, 4.35, 'plank', (.75, .55, .38)); [bx(m, g*b*.12 + e - .02, g*b*.12 + e + .02, y - .2, y + .18, 3.53, 3.92, 'steel', T['alu']) for e in (-.42, .42)]
    pipe(m, [(b*.40, -.41*l, 4.55), (-b*.40, -.41*l, 4.55)], .018, 'steel', T['alu'], 5); bx(m, -.75, .75, .04*l, .065*l, 3.5, 4.5, 'gel', GEL, .03); wheel(m, .03*l, 4.45, .28); pulpit(m, H, .80, .85); rails(m, H, .60, .80, 5, .85, False); anchor(m, H); pipe(m, [(0, -.12*l, 5.45), (0, -.13*l, 7.6)], .05, 'gel', WHITE, 6); bx(m, -.7, .7, -.13*l - .06, -.13*l + .06, 6.3, 6.42, 'gel', WHITE, .02); turned(m, [(.1, 0), (.28, .05), (.3, .22), (.18, .34), (.02, .38)], (.0, -.05*l, 5.48), 'gel', WHITE, 10)
    for g in (1, -1):                                          # life rings and tyres as fenders
        for y in (-.30*l, .02*l): a = np.linspace(0, math.tau, 13); pipe(m, [(g*(b*.40 + .06), y + .34*math.cos(q), 4.2 + .34*math.sin(q)) for q in a], .055, 'gel', (.72, .16, .03), 5)
        for t in (.2, .42, .62): fender(m, g*(H.half(t) + .17), Y(t), .35, (.03, .03, .035), .18, 1.0)
    return m
def boats():
    S = B.SIZE; C = T['blue']
    return dict(sail_a=yacht(*S['sail_a'], 21, stripes=((-.16, .05, (.03, .07, .24)), (-.25, .02, (.03, .07, .24)), (.10, .03, (.03, .07, .24))), spread=(.36, .68), soft=True), sail_b=yacht(*S['sail_b'], 22, hull=(.012, .022, .065), cover=T['navy'], furl=T['navy'], hood=T['navy'], mast=1.35, stripes=((-.17, .06, WHITE), (.12, .025, (.6, .5, .25))), teak=True, tw=.86, spread=(.36, .68), trunk=(.34, .68, .54)),
        sail_c=yacht(*S['sail_c'], 23, hull=(.68, .61, .45), cover=T['canvas'], furl=(.74, .72, .66), hood=(.42, .36, .26), stripes=((.16, .06, (.05, .16, .10)),), steer='tiller', wood=True, tw=.55, trunk=(.34, .70, .56)), sail_d=yacht(*S['sail_d'], 24, hull=(.095, .105, .115), cover=T['red'], furl=(.76, .74, .70), hood=T['red'], mast=1.2, stripes=((-.16, .07, (.70, .69, .65)), (.10, .03, (.50, .05, .03))), tw=.78, trunk=(.38, .76, .62)), sail_e=yacht(*S['sail_e'], 25, hull=(.30, .43, .53), stripes=((.10, .06, WHITE),), steer='tiller', tw=.66, dodger=False, trunk=(.40, .74, .64)),
        motor_a=cabin_boat(*S['motor_a'], 26), motor_b=covered_boat(*S['motor_b'], 27, C, (.31, .035, .028), stripes=((.12, .05, WHITE),)), motor_c=covered_boat(*S['motor_c'], 28, (.34, .345, .34), (.035, .115, .085), ((.30, .75), (.52, .85)), ((.02, .10, WHITE),), True), cruiser=tour_boat(*S['cruiser'], 29))
# ---------- pontoons, in project metres (home() brings them to the row frame)
def home(m): v = np.array(m.v, float); q = rowed(v); m.v = [(float(a), float(b), float(z)) for (a, b), z in zip(q, v[:, 2])]; return m
def frame(p, d): n = np.array((-d[1], d[0])); return lambda s, g, z: (*(np.array(p) + d*s + n*g), z)
def slab(m, F, s0, s1, g0, g1, z0, z1, mat, tint, under=False, uv=None):
    """Block along a pontoon; uv 'across' lays the boards across."""
    c = [(s0, g0), (s1, g0), (s1, g1), (s0, g1)]; lo, hi = [F(*q, z0) for q in c], [F(*q, z1) for q in c]; face(m, hi, mat, tint, uv=[(g/SIZE['plank'], s/SIZE['plank']) for s, g in c] if uv else None)
    for i in range(4): j = (i + 1) % 4; face(m, [lo[i], lo[j], hi[j], hi[i]], mat, tint)
    if under: face(m, lo[::-1], mat, tint)
def walkway(m, a, b, w, r, fl=3.8, thin=False):
    """Pontoon of sections: boards across, pale planks along both edges, waling with bolts, concrete floats with gaps (photos 33, 36, 37)."""
    a, b = np.array(a, float), np.array(b, float); ln = np.hypot(*(b - a)); d = (b - a)/ln; F = frame(a, d); k = max(1, round(ln/fl)); e = .10 if thin else .17
    for i in range(k):
        s, q = i*ln/k + .012, (i + 1)*ln/k - .012; dz = r.uniform(-.012, .012); t = r.uniform(.80, 1.12); z = TOP + dz; grey = mul((.60, .55, .50), t); g = w/2 - e; o = r.random()*3
        P = [[F(x, y, z - .012) for y in (-g, 0, g)] for x in np.linspace(s, q, 3)]; grid(m, P, 'plank', aged(grey, .20, 3, None), [[(y/SIZE['plank'] + o, x/SIZE['plank']) for y in (-g, 0, g)] for x in np.linspace(s, q, 3)])
        for y in (-1, 1):
            u = sorted((y*g, y*w/2)); slab(m, F, s, q, *u, z - .10, z + .012, 'plank', mul((1.0, .93, .80), r.uniform(.84, 1.05))); u = sorted((y*(w/2 - .06), y*(w/2 + .015))); slab(m, F, s, q, *u, z - .30, z - .105, 'plank' if not thin else 'concrete', mul((.62, .54, .45), t))
            if not thin: [face(m, [F(x - .03, y*(w/2 + .02), z - .23), F(x + .03, y*(w/2 + .02), z - .23), F(x + .03, y*(w/2 + .02), z - .17), F(x - .03, y*(w/2 + .02), z - .17)][::-y], 'rust', (.8, .7, .6)) for x in (s + .25, (s + q)/2, q - .25)]
        c = aged((.70, .68, .62), .18, i, (WATER + .05, WATER + .26), (.30, .32, .22)); slab(m, F, s + (q - s)*.14, q - (q - s)*.14, -w/2 + .10, w/2 - .10, WATER - .35, z - .13, 'concrete', c)
def pontoons():
    r = random.Random(61); m = Mesh(); f = Mesh()
    for a, b, w in LINES: walkway(m, a, b, w, r)
    ends = [a for a, _, _ in LINES] + [b for _, b, _ in LINES]; done = []
    for p in ends:                                             # rusty plates over the joints of the corners (photo 36)
        if any(np.hypot(*(p - q)) < 1 for q in done): continue
        done.append(p); L = [(a, b) for a, b, _ in LINES if min(np.hypot(*(p - a)), np.hypot(*(p - b))) < .5]
        if len(L) < 2: continue
        d = L[0][1] - L[0][0]; d = d/np.hypot(*d); F = frame(p, d); slab(m, F, -1.32, 1.32, -1.32, 1.32, TOP - .16, TOP + .008, 'plank', (.62, .57, .50), uv=True); slab(m, F, -.95, 1.0, -.9, .95, TOP + .008, TOP + .022, 'rust', (.62, .50, .46)); slab(m, F, -1.0, 1.0, -1.0, 1.0, WATER - .35, TOP - .16, 'concrete', (.5, .48, .42))
    for a, b in FINGERS:
        d = np.subtract(b, a); ln = np.hypot(*d); d = d/ln; walkway(f, a, b, .62, r, 3.1, True); F = frame(a, d)
        for g in (1, -1): q = [F(.0, g*.30, TOP - .004), F(.0, g*1.05, TOP - .004), F(.95, g*.30, TOP - .004)][::-g]; face(f, q, 'plank', (.72, .66, .56)); face(f, [F(.0, g*1.05, TOP - .20), F(.95, g*.30, TOP - .20), F(.95, g*.30, TOP - .004), F(.0, g*1.05, TOP - .004)][::g], 'plank', (.50, .44, .38))
    return home(m), home(f)
def pile(seed, rusty):
    """Steel pile: rust that runs, weed at the water line, yellow cap, the guide frame of the pontoon round it."""
    m = Mesh(); r = random.Random(seed); n = 14; Z_ = [-2., -.1, .12, .40, .9, 1.7, 2.8, 4.3]; R = .32
    def tint(p):
        if p[2] < .14: return (.05, .065, .03)
        k = .5 + .5*noise((p[0]*5, p[1]*5, p[2]*.7), seed); u = min(1., max(0., (k - .35)/.4)); return mix((.17, .24, .42), (.95, .62, .46), u*u*(3 - 2*u)) if rusty else mul((.26, .27, .29), .8 + .5*k)
    grid(m, [[(R*(1.04 if .0 < z < .3 else 1)*math.cos(a), R*(1.04 if .0 < z < .3 else 1)*math.sin(a), z) for z in Z_] for a in np.linspace(0, math.tau, n + 1)], 'rust' if rusty else 'steel', tint, [[(i/n*2.0, z) for z in Z_] for i in range(n + 1)], True)
    turned(m, [(R + .025, 3.84), (R + .04, 3.86), (R + .04, 4.46), (R + .036, 4.475), (R + .02, 4.49), (R - .01, 4.495), (.02, 4.58)], (0, 0, 0), 'gel', aged(T['yellow'], .14, seed, (3.9, 4.2), (.6, .5, .4)), n)
    if not rusty: [mark(m, 4 + (seed + i) % 2, [((R + .006)*math.cos(a + e), (R + .006)*math.sin(a + e), z) for e, z in ((-.35, .6), (.35, .6), (.35, 3.4), (-.35, 3.4))]) for i, a in enumerate((.4, 2.6, 4.4))]
    for a, b in (((-.46, -.44), (-.46, .46)), ((.46, .46), (.46, -.44)), ((-.52, .46), (.52, .46))): bar(m, (*a, .46), (*b, .46), .09, .12, 'steel', (.42, .43, .42))
    [turned(m, [(.07, 0), (.075, .22)], (x, y, .42), 'gel', (.04, .04, .045), 8) for x, y in ((-.38, 0), (.38, 0), (0, .38))]; return m
def service():
    """Post with water and power, white and blue (photos 17, 36)."""
    m = Mesh(); bx(m, -.13, .13, -.11, .11, 0, .78, 'gel', WHITE, .015); bx(m, -.14, .14, -.12, .12, .78, 1.02, 'gel', (.02, .16, .50), .02); loft(m, [(-.13, .15, 1.02, 1.09), (.13, .15, 1.02, 1.09)], 'gel', WHITE, .7, 6)
    for g in (1, -1): [bx(m, x - .04, x + .04, *sorted((g*.11, g*.135)), .50, .60, 'gel', (.02, .10, .40), .008) for x in (-.06, .06)]; pipe(m, [(0, g*.11, .32), (0, g*.17, .32), (0, g*.18, .27)], .014, 'steel', (.6, .5, .25), 5)
    a = np.linspace(0, 13, 24); pipe(m, [(.17 + .002*q, .13*math.cos(q), .42 + .15*math.sin(q)) for q in a], .012, 'matte', (.05, .20, .10), 4); return m
def extinguisher(): m = Mesh(); loft(m, [(-.15, .17, 0, 1.0), (.15, .17, 0, 1.0)], 'gel', (.42, .03, .02), .35, 8); face(m, [(-.09, .153, .45), (-.09, .153, .75), (.09, .153, .75), (.09, .153, .45)], 'gel', (.7, .7, .68)); return m
def locker(seed): m = Mesh(); c = (.62, .55, .44); bx(m, -.75, .75, -.36, .36, .04, .74, 'gel', aged(c, .06, seed, (.02, .25)), .03); bx(m, -.78, .78, -.39, .39, .74, .86, 'gel', mul(c, 1.12), .03); [bx(m, x - .04, x + .04, .36, .40, .66, .80, 'steel', T['alu']) for x in (-.4, .4)]; return m
def cleat(): m = Mesh(); bar(m, (-.13, 0, .07), (.13, 0, .07), .03, .03, 'steel', (.50, .50, .49)); [bar(m, (x, 0, 0), (x, 0, .07), .035, .03, 'steel', (.45, .45, .44), caps=False) for x in (-.05, .05)]; pipe(m, [(-.09, .03, .06), (0, -.045, .085), (.09, .03, .06), (0, .045, .085), (-.09, -.03, .06)], .012, 'matte', (.62, .60, .54), 4); return m
def moor():
    """Two ropes from every boat to cleats on its pontoon."""
    r = random.Random(7); m = Mesh(); C = []
    for kind, q, a, _ in BERTHS:
        l, b = B.SIZE[kind]; d = np.array((-math.sin(a), math.cos(a))); n = np.array((d[1], -d[0])); near = lambda p: min(((abs((p - u) @ np.array((-(v - u)[1], (v - u)[0]))/np.hypot(*(v - u))), u, v, w) for u, v, w in LINES if -.5 < (p - u) @ (v - u)/((v - u) @ (v - u)) < 1.5), key=lambda t: t[0], default=None)
        A, Z = near(q + d*l/2), near(q - d*l/2)
        if not A or not Z: continue
        g, (dist, u, v, w) = (1, A) if A[0] < Z[0] else (-1, Z)
        if dist > 4.5: continue
        t = (v - u)/np.hypot(*(v - u)); h = (.1*l + .05 if 'sail' in kind else 1.7 if kind == 'cruiser' else .13*l)*(1.25 if g > 0 else 1.02); c = b*(.10 if g > 0 else .34); col = r.choice(((.60, .58, .52), (.60, .58, .52), (.08, .12, .30), (.05, .05, .055)))
        for k in (1, -1):
            p = q + d*g*l*(.44 if g > 0 else .47) + n*k*c; o = p + n*k*r.uniform(.5, 1.1); s = (o - u) @ t; s = min(np.hypot(*(v - u)) - .3, max(.3, s)); f = u + t*s; e = np.array((-t[1], t[0])); e = e if e @ (p - f) > 0 else -e; f = f + e*(w/2 - .10); C.append((*map(float, f), TOP + .012, math.atan2(t[1], t[0]), 0)); L = np.hypot(*(f - p)); sag = r.uniform(.06, .22)*min(1, L/2)
            pipe(m, [(*(p*(1 - x) + f*x), (WATER + h + .06)*(1 - x) + (TOP + .08)*x - sag*4*x*(1 - x)) for x in (0, .4, 1)], .013, 'matte', col, 3)
    return home(m), C
def gangs():
    """Gangways as one can walk them: from the edge of the quay or of the deck (the map draws them from further inland) to the near edge of the pontoon."""
    p, mid, top = B.quay_line(); E = B.offset(p, mid + 1.6); D_ = B.DECK; out = []
    for k, (a, b, za, _) in enumerate(B.bridges()):
        a, b = np.array(a, float), np.array(b, float); d = b - a; best = None
        for i in range(len(E) - 1):
            e = E[i + 1] - E[i]; q = d[0]*e[1] - d[1]*e[0]; f = E[i] - a; t, u = (f[0]*e[1] - f[1]*e[0])/q, (f[0]*d[1] - f[1]*d[0])/q
            if 0 <= u <= 1 and -.2 < t < .8 and (best is None or t > best[0]): best = t, top[i] + (top[i + 1] - top[i])*u
        if k == 0: best = (D_[3] - .12 - rowed(a)[0])/(rowed(b)[0] - rowed(a)[0]), D_[4]
        t, z = best or (0, za); u = d/np.hypot(*d); out.append((a + d*t, b - u*1.2, float(z), TOP + .03))
    return out
def gangway(m, a, b, za, zb, w=1.5):
    """White lattice bridge with a cage and gate at its foot (photos 36, 42)."""
    a, b = np.array(a, float), np.array(b, float); ln = np.hypot(*(b - a)); d = (b - a)/ln; F = frame(a, d); zz = lambda s: za + (zb - za)*s/ln; W = (.74, .75, .73); n = max(4, round(ln/1.35)); S = np.linspace(0, ln, n + 1)
    for s, q in zip(S, S[1:]): v = [F(s, -w/2, zz(s) + .03), F(q, -w/2, zz(q) + .03), F(q, w/2, zz(q) + .03), F(s, w/2, zz(s) + .03)]; face(m, v, 'plank', aged((.55, .50, .45), .15, s), [(y/SIZE['plank'], x/SIZE['plank']) for x, y in ((s, 0), (q, 0), (q, w), (s, w))]); face(m, [(x, y, z - .05) for x, y, z in v[::-1]], 'steel', (.4, .4, .4)); x = (s + q)/2; bar(m, F(x, -w/2, zz(x) + .045), F(x, w/2, zz(x) + .045), .05, .02, 'plank', (.8, .7, .6))
    for g in (-w/2 - .04, w/2 + .04):
        for h, t in ((0, .11), (1.08, .07), (.55, .035)): bar(m, F(0, g, zz(0) + h), F(ln, g, zz(ln) + h), t*.7, t, 'steel', aged(W, .08, g))
        for i, s in enumerate(S): bar(m, F(s, g, zz(s)), F(s, g, zz(s) + 1.08), .045, .045, 'steel', W); i < n and bar(m, F(S[i + i % 2], g, zz(S[i + i % 2]) + .04), F(S[i + 1 - i % 2], g, zz(S[i + 1 - i % 2]) + 1.05), .035, .035, 'steel', W)
    for g in (-1, 1): v = [F(ln*.12, g*(w/2 + .10), zz(ln*.12) + .30), F(ln*.62, g*(w/2 + .10), zz(ln*.62) + .30), F(ln*.62, g*(w/2 + .10), zz(ln*.62) + .95), F(ln*.12, g*(w/2 + .10), zz(ln*.12) + .95)]; face(m, v[::-g], 'gel', (.02, .16, .48), both=True)
    G = frame(b, d); z = TOP
    for s in (.08, 1.12):                                 # the cage: posts, frames, thin bars
        for g in (-.95, .95): bar(m, G(s, g, z), G(s, g, z + 2.35), .06, .06, 'steel', W)
        for h in (.01, 2.32): bar(m, G(s, -.95, z + h), G(s, .95, z + h), .05, .05, 'steel', W)
    for g in (-.95, .95):
        for h in (.05, 1.2, 2.32): bar(m, G(.08, g, z + h), G(1.12, g, z + h), .05, .05, 'steel', W)
        for s in np.arange(.20, 1.05, .125): bar(m, G(s, g, z + .05), G(s, g, z + 2.3), .012, .012, 'steel', W, caps=False)
    for g in np.arange(-.86, .9, .125): bar(m, G(1.12, g, z + (.05 if abs(g) > .8 else 2.05)), G(1.12, g, z + 2.3), .012, .012, 'steel', W, caps=False)
    # the gate stands open, back against the cage
    for h in (.08, 1.05, 2.02): bar(m, G(1.12, -.80, z + h), G(1.12 + .18, -1.72, z + h), .04, .04, 'steel', W)
    for u in np.linspace(0, .95, 8): bar(m, G(1.12 + .19*u, -.80 - .97*u, z + .08), G(1.12 + .19*u, -.80 - .97*u, z + 2.02), .014 if 0 < u < .95 else .04, .014 if 0 < u < .95 else .04, 'steel', W, caps=False)
# ---------- canopy
def spline(P, k):
    """Finer table of points along the first direction (Catmull-Rom)."""
    P = np.array(P, float); Q = np.concatenate([[2*P[0] - P[1]], P, [2*P[-1] - P[-2]]]); return np.array([.5*(2*Q[i] + (Q[i + 1] - Q[i - 1])*t + (2*Q[i - 1] - 5*Q[i] + 4*Q[i + 1] - Q[i + 2])*t*t + (3*Q[i] - Q[i - 1] - 3*Q[i + 1] + Q[i + 2])*t**3) for i in range(1, len(P)) for t in np.arange(k)/k] + [P[-1]])
def canopy():
    """Two roofs of pale sheet over arched lattice girders on leaning columns (photos 21, 36)."""
    m = Mesh(); A, S = (np.array(g, float) for g in B.roofs()); W = (.72, .73, .71); C = aged((.80, .79, .74), .10, 4)
    def cover(G, k, j):
        G = spline(G, k); G = np.swapaxes(spline(np.swapaxes(G, 0, 1), j), 0, 1); r = random.Random(8)
        for i in range(len(G) - 1): t = r.uniform(.90, 1.04); grid(m, G[i:i + 2] + (0, 0, .06), 'cloth', lambda p: mul(C(p), t), None, True, (np.cross(G[1, 0] - G[0, 0], G[0, 1] - G[0, 0])[2] < 0)); q = G[i] + (0, 0, .085); pipe(m, [tuple(v) for v in q[::2]], .035, 'steel', W, 3)
        for e in (0, -1): pipe(m, [tuple(v) for v in G[:, e]], .11, 'steel', W, 6); pipe(m, [tuple(v) for v in G[e, :]], .09, 'steel', W, 6)
        for q in range(1, G.shape[1] - 1, 2): pipe(m, [tuple(v) for v in G[:, q] - (0, 0, .07)], .05, 'steel', W, 4)          # purlins
        return G
    def girder(line, up, r0=.09, thin=.045):
        """Two chords with a zigzag; up: how far the second one stands off."""
        L = np.array(line); n = len(L); h = np.sin(np.linspace(0, math.pi, n))[:, None]**.5*np.array(up)*.999 + np.array(up)*.12; U_ = L + h; pipe(m, [tuple(p) for p in L], r0, 'steel', W, 6); pipe(m, [tuple(p) for p in U_], r0*.85, 'steel', W, 6)
        for i in range(n - 1): pipe(m, [tuple(U_[i] if i % 2 else L[i]), tuple(L[i + 1] if i % 2 else U_[i + 1])], thin, 'steel', W, 4); pipe(m, [tuple(L[i]), tuple(U_[i])], thin*.8, 'steel', W, 4)
    G = cover(A, 5, 2)
    for i in range(0, len(G), 5): girder(G[i] - (0, 0, .15), (0, 0, -1.15))                  # arches across
    fine = lambda e: spline(np.array([g[e] for g in A]), 4)
    girder(fine(0)[2:], (0, 0, 1.7), .13, .06); girder(fine(-1)[2:], (0, 0, 1.7), .13, .06); D = cover(S, 4, 2); [girder(D[i] - (0, 0, .15), (0, 0, -.7), .07, .04) for i in range(0, len(D), 4)]
    pipe(m, [tuple(A[-2][-1]), (-3764.8, -468., 7.5), tuple(S[-1][-1])], .16, 'steel', W, 6)
    for q, p in B.props(A.tolist(), S.tolist()):
        q, p = np.array(q, float), np.array(p, float); d = p - q; u = d/np.linalg.norm(d); pipe(m, [tuple(q), tuple(q + d*.5), tuple(p)], [.30, .34, .20], 'steel', aged(W, .10, q[0], (-7, -5), (.7, .65, .55)), 12); turned(m, [(.62, -.3), (.62, .22), (.58, .25), (.36, .25)], (*q[:2], -7.0 + .55), 'concrete', aged(T['stone'], .15, 2, (-6.8, -6.4)), 12); turned(m, [(.42, 0), (.42, .05), (.34, .05)], (*(q + u*.95)[:2], -6.2), 'steel', (.5, .5, .49), 12); [turned(m, [(.035, 0), (.035, .09), (.01, .1)], (q[0] + .42*math.cos(a), q[1] + .42*math.sin(a), -6.20), 'rust', (.8, .7, .6), 5) for a in np.arange(8)*math.pi/4]
        for g in (-1, 1): e = p + (0, 0, -1.6); pipe(m, [tuple(q + d*.72), tuple(p + np.array((g*2.2, g*.4, -.1)))], [.13, .09], 'steel', W, 6)
    return home(m)
def masts():
    """Tall light masts on the moles (photos 27, 28, 29)."""
    m = Mesh(); c = aged(T['pale'], .12, 3, (-7, -5), (.7, .6, .5))
    for x, y in B.MASTS:
        turned(m, [(.55, -7.3), (.55, -6.55), (.42, -6.5), (.42, -6.44), (.33, -6.42), (.30, -2), (.24, 5), (.19, 10.5), (.05, 10.6)], (x, y, 0), 'steel', c, 14); bx(m, x - .16, x + .16, y - .345, y - .28, -5.6, -4.9, 'steel', mul(T['pale'], .8), .01)
        for z in (10.1, 10.45): pipe(m, [(x - 1.5, y, z), (x + 1.5, y, z)], .045, 'steel', c, 6)
        for e in (-1.3, -.65, .65, 1.3):
            for g in (1, -1): bar(m, (x + e, y + g*.06, 10.55), (x + e, y + g*.30, 10.42), .42, .34, 'steel', T['dark'], (0, 0, 1)); q = [(x + e + a, y + g*.305, 10.42 + b) for a, b in ((-.17, -.13), (.17, -.13), (.17, .13), (-.17, .13))]; face(m, q[::-g], 'globe')
    return home(m)
PLACES = {}
def steps():
    m, f = pontoons(); r, C = moor(); g = Mesh(); PLACES['cleat'] = C
    for q in gangs(): gangway(g, *q)
    return dict(pontoons=m, fingers=f, ropes=r, gangways=home(g), canopy=canopy(), masts=masts())
def kinds():
    k = boats(); p = {n: [] for n in k}
    for kind, q, a, roll in BERTHS: p[kind].append((float(q[0]), float(q[1]), WATER, a, roll))
    r = random.Random(12); k.update(pile_rust=pile(3, True), pile_black=pile(4, False), service=service(), extinguisher=extinguisher(), locker=locker(5), cleat=cleat())
    for n in ('pile_rust', 'pile_black', 'service', 'extinguisher', 'locker'): p[n] = []
    for i, (q, d) in enumerate(B.piles(LINES)): p['pile_rust' if np.hypot(*(q - B.PILE)) < 1 or i % 4 == 1 else 'pile_black'].append((float(q[0]), float(q[1]), WATER, math.atan2(d[1], d[0]), 0))
    for a, b, w in LINES:
        ln = np.hypot(*(b - a)); d = (b - a)/ln; F = frame(a, d); t = math.atan2(d[1], d[0])
        for s in np.arange(7, ln - 4, 17.): p['service'].append((*map(float, F(s, .86*r.choice((-1, 1)), 0)[:2]), TOP, t, 0))
        for s in np.arange(15, ln - 6, 41.): p['extinguisher'].append((*map(float, F(s, -.88, 0)[:2]), TOP, t, 0))
        for s in np.arange(24, ln - 8, 57.): p['locker'].append((*map(float, F(s, .74, 0)[:2]), TOP, t, 0))
    p['cleat'] = PLACES.get('cleat') or moor()[1]; return k, {n: v for n, v in p.items() if v}
def walk():
    """Floors: pontoons, fingers, gangways. In the way: piles, posts, boxes, the sides of the boats, the railings of the gangways."""
    q = lambda *P: [tuple(map(float, (*rowed(np.array(p[:2])), p[2]))) for p in P]; f, w = [], []
    def block(a, b, wd, za, zb): d = np.subtract(b, a); d = d/np.hypot(*d); F = frame(a, d); G = frame(b, d); f.append(q(F(0, -wd/2, za), G(0, -wd/2, zb), G(0, wd/2, zb), F(0, wd/2, za))); return F, G
    def fence(a, b, z0, z1): (a0, a1, _), (b0, b1, _) = q((*a[:2], 0), (*b[:2], 0)); w.append((a0, a1, b0, b1, z0, z1))
    for a, b, wd in LINES: d = (b - a)/np.hypot(*(b - a)); block(a - d*wd/2, b + d*wd/2, wd, TOP, TOP)
    for a, b in FINGERS: d = np.subtract(b, a); block(np.array(a) - .3*d/np.hypot(*d), b, .7, TOP, TOP)
    for a, b, za, zb in gangs():
        d = (b - a)/np.hypot(*(b - a)); F, G = block(a, b, 1.6, za, zb); block(a - d*.8, a + d*.1, 1.6, za, za)
        for g in (-.79, .79): [fence(F(s, g, 0), F(s + ln/6, g, 0), za + (zb - za)*(s + ln/6)/ln, za + (zb - za)*s/ln + 1.1) for ln in (float(np.hypot(*(b - a))),) for s in np.arange(6)*ln/6]; fence(G(.08, g*1.2, 0), G(1.12, g*1.2, 0), zb, zb + 2.3); fence(G(1.12, g*1.2, 0), G(1.12, g*1.03, 0), zb, zb + 2.3)
    for kind, c, a, _ in BERTHS:
        l, b = B.SIZE[kind]; d = np.array((-math.sin(a), math.cos(a))); F = frame(c, d); R = [F(-l/2, -b*.36, 0), F(-l/2, b*.36, 0), F(.1*l, b/2, 0), F(l/2, 0, 0), F(.1*l, -b/2, 0)]; [fence(x, y, WATER, WATER + 2.2) for x, y in zip(R, R[1:] + R[:1])]
    k, p = {}, kinds()[1]
    for n in ('pile_rust', 'pile_black', 'service', 'extinguisher', 'locker'):
        for x, y, z, t, _ in p.get(n, []): e = .7 if n == 'locker' else .3 if 'pile' in n else .1; c, s = math.cos(t)*e, math.sin(t)*e; fence((x - c, y - s), (x + c, y + s), z, z + (1. if n in ('service', 'extinguisher', 'locker') else 5))
    for a, _ in B.props(*[g for g in B.roofs()]): fence((a[0] - .5, a[1]), (a[0] + .5, a[1]), -7.5, 5)
    return f, w
