# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""River side of the square: the port authority (OSM r9423896) with the Hora Legal clock house and its annex in front (w678738096, 97, 98), and the modern white agency (r3282334).
Photos cache/h/apl-1 and 5 (1913: windows, balconies, clock gable, brackets, clock house), apl-2 (longer, with the roof floor), apl-4 (today: light walls, slate mansard). Plans from OSM, heights from the city's data.
Guessed: number of single windows (today's front is longer than in 1913), south side, annex; of the agency everything but plan, height, white colour, flat roof, 3 floors. No name on it."""
import math
import numpy as np
from base import *
from base import K
import palace as P
from palace import rect, window, PALE, STONE, LOW, SLATE
Z0 = FLOOR = -6.05; FLOOR_AT = [(-640, -800), (-490, -800), (-490, -660), (-640, -660)]
C = [(-518.58, -697.87), (-555.85, -697.29), (-556.12, -713.10), (-518.72, -713.70)]      # street side left to right as seen from the street, then round
N, S = math.dist(C[0], C[1]), math.dist(C[1], C[2]); BELT, CORN, EAVE, HIP, TOP = 4.75, 8.85, 9.55, 12.2, 14.5; WALLC, IRONC = (.60, .60, .62), (.05, .055, .05)
def on(a, b, *fs, z=Z0):
    def g(m):
        t = Mesh(); [f(t) for f in fs]; t.v = [(o, y, h + z) for o, y, h in t.v]; stand(m, t, a, b)
    return g
def trim(m, y, w, z0, z1):
    """Stone frame with ears at the top, a panel over it and a sill (photo apl-5)."""
    a, b = y - w / 2, y + w / 2; box(m, 0, .12, a - .22, b + .22, z0 - .14, z0, 'stone', tint=PALE); box(m, 0, .08, a - .20, b + .20, z1, z1 + .42, 'stone', tint=PALE)
    if FAR: return
    box(m, 0, .13, a - .30, b + .30, z1 + .42, z1 + .50, 'stone', tint=PALE); [box(m, 0, .08, c - .13, c + .13, z1 - .35, z1 + .1, 'stone', tint=PALE) for c in (a - .1, b + .1)]; [box(m, 0, .05, c - .07, c + .07, z0, z1 - .35, 'stone', tint=PALE) for c in (a - .07, b + .07)]
def balcony(m, y, w):
    box(m, 0, .85, y - w / 2, y + w / 2, BELT + .55, BELT + .75, 'stone', b=.04, tint=PALE); [box(m, 0, .6, c - .12, c + .12, BELT + .1, BELT + .55, 'stone', b=.09, tint=PALE) for c in (y - w / 2 + .35, y + w / 2 - .35)]; z = BELT + .75
    q = [(.02, y - w / 2 + .06), (.78, y - w / 2 + .06), (.78, y + w / 2 - .06), (.02, y + w / 2 - .06)]; [tube(m, [(*p, z + h) for p in q], .022, 'paint', 4, tint=IRONC) for h in (.08, .95)]
    for (o0, y0), (o1, y1) in zip(q, q[1:]): n = L(max(2, round(math.dist((o0, y0), (o1, y1)) / .13)), 1); [tube(m, [(o0 + (o1 - o0) * i / n, y0 + (y1 - y0) * i / n, z + .08), (o0 + (o1 - o0) * i / n, y0 + (y1 - y0) * i / n, z + .95)], .009, 'paint', 3, tint=IRONC) for i in range(n + 1)]
def side(l, groups, doors=(), balc=(), seed=0):
    """One front: groups = [(middle, number of windows side by side)]."""
    def f(m):
        W, H = [], []
        for i, (y, n) in enumerate(groups):
            for j in range(n):
                c = y + (j - (n - 1) / 2) * 1.35
                for up in (0, 1):
                    q = (c, *((6.0 if (y not in balc) else BELT + .78, 8.05) if up else (.35, 3.55) if y in doors else (1.45, 3.75))); W.append((*q, .95 if n > 1 or y not in doors else 1.5, y in doors and not up, i + j + up + seed)); H.append(rect(c - W[-1][3] / 2, c + W[-1][3] / 2, q[1], q[2]))
            for up in (0, 1): z0, z1 = (6.0 if y not in balc else BELT + .78, 8.05) if up else (.35, 3.55) if y in doors else (1.45, 3.75); trim(m, y, (n - 1) * 1.35 + (.95 if y not in doors or up else 1.5), z0, z1)
        pane(m, rect(0, l, 0, EAVE), [] if FAR else H, 0, 'plaster', WALLC)
        for y, z0, z1, w, door, k in W:
            window(m, y, z0, z1, w, k * 7 % 5 == 1, -.22)
            if door: box(m, -.2, .02 if FAR else -.12, y - w / 2, y + w / 2, z0, z1 - .55, 'paint', tint=(.035, .07, .05)); FAR or [K.box(m, -.12, -.09, y + s * w / 4 - w / 5, y + s * w / 4 + w / 5, a, b, 'paint', b=.012, tint=(.05, .095, .07)) for s in (-1, 1) for a, b in ((.5, 1.1), (1.25, 2.85))]
        [balcony(m, y, 3.3 if dict(groups)[y] > 1 else 2.3) for y in balc]
        for y in (0, l): box(m, 0, .07, *sorted((y, y + (.55 if y == 0 else -.55))), .9, CORN, 'stone', tint=PALE)
        if not FAR: [box(m, 0, .42, y - .10, y + .10, CORN - .02, CORN + .36, 'stone', tint=PALE) for y in np.arange(.45, l - .3, .82)]; [tube(m, [(.08, y, .2), (.08, y, CORN)], .05, 'paint', 7, tint=(.62, .62, .64)) for y in (1.0, l - 1.0)]
    return f
def gable(m):
    """Middle bay with the clock, rising over the eave (photo apl-1)."""
    c = N / 2; w = 2.0; box(m, 0, .16, c - w, c - w + .42, 0, CORN, 'stone', b=.02, tint=PALE); box(m, 0, .16, c + w - .42, c + w, 0, CORN, 'stone', b=.02, tint=PALE); k = [(c - w, CORN), (c + w, CORN), (c + w, 11.5), (c + 1.35, 11.7)] + arc(c - 1.25, c + 1.25, 12.0, .85, L(12, 5))[::-1] + [(c - 1.35, 11.7), (c - w, 11.5)]; prism(m, k, -.7, .22, 'plaster', tint=WALLC)
    e = k[2:]; strip(m, [(.34, *p) for p in e], [(.34, p[0] * 1.0 + (.12 if p[0] > c else -.12) * (abs(p[0] - c) > .1), p[1] + .22) for p in e], 'stone', tint=PALE); strip(m, [(-.75, p[0], p[1] + .22) for p in e], [(.34, p[0], p[1] + .22) for p in e], 'stone', tint=PALE); strip(m, [(.34, *p) for p in e], [(.2, *p) for p in e], 'stone', tint=LOW)
    for s in (-1, 1): box(m, 0, .34, c + s * w - .24, c + s * w + .24, 10.9, 11.95, 'stone', b=.04, back=True, tint=PALE)
    box(m, -.3, .4, c - .55, c + .55, 12.95, 13.25, 'stone', b=.05, back=True, tint=PALE); clock(m, c, 10.6, .78, .24)
def clock(m, y, z, r, o, legal=False):
    ring = lambda r, o: [(o, y + r * math.sin(t), z + r * math.cos(t)) for t in np.linspace(0, math.tau, L(33, 13))]; n = L(32, 12)
    for a, b in ((ring(r * 1.32, o - .06), ring(r * 1.25, o + .10)), (ring(r * 1.25, o + .10), ring(r * 1.02, o + .12)), (ring(r * 1.02, o + .12), ring(r, o + .02))): strip(m, a, b, 'stone', tint=PALE)
    m.add(ring(r, o + .02)[:-1][::-1], [list(range(n))], 'paint', tint=(.70, .68, .60))
    if FAR: return
    for i in range(12): t = i * math.tau / 12; u, v = np.array((math.sin(t), math.cos(t))), np.array((math.cos(t), -math.sin(t))); q = [u * r * a + v * r * b for a, b in ((.76, -.025), (.76, .025), (.93, .035), (.93, -.035))]; m.add([(o + .027, y + p[0], z + p[1]) for p in q], [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', tint=(.02, .02, .02))
    for t, l, w in ((math.tau * (18 + 1 / 6) / 12, .52, .05), (math.tau / 6, .82, .035)): u, v = np.array((math.sin(t), math.cos(t))), np.array((math.cos(t), -math.sin(t))); q = [u * r * a + v * r * b for a, b in ((-.12, -w), (-.12, w), (l, w * .4), (l, -w * .4))]; m.add([(o + .04, y + p[0], z + p[1]) for p in q], [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', tint=(.015, .015, .015))
def inset(d, z, c=C):
    r = []
    for i in range(len(c)): p, a, b = (np.array(c[(i + k) % len(c)]) for k in (0, -1, 1)); u, v = (a - p) / math.dist(a, p), (b - p) / math.dist(b, p); r.append((*(p + (u + v) * d), Z0 + z))
    return r
def body(m):
    q = [p[:2] for p in inset(0, 0)]; up = lambda prof: [(o, Z0 + z) for o, z in prof]
    for prof, t in (([(0, -.5), (.14, -.5), (.14, .82), (.08, .92), (0, .92)], LOW), ([(0, BELT), (.12, BELT + .05), (.12, BELT + .26), (0, BELT + .32)], PALE), ([(0, CORN + .3), (.46, CORN + .36), (.52, CORN + .55), (.58, CORN + .62), (.58, EAVE), (-.5, EAVE + .02)], PALE)): skirt(m, q, up(prof), 'stone', t, closed=True)
    close = lambda r: r + r[:1]; strip(m, close(inset(.4, EAVE)), close(inset(1.05, HIP)), 'black', tint=SLATE); skirt(m, [p[:2] for p in inset(1.05, 0)], up([(0, HIP - .04), (.12, HIP), (.12, HIP + .14), (-.1, HIP + .18)]), 'concrete', (.34, .35, .36), closed=True)
    e = inset(1.0, HIP + .1); a, b = np.array(e[0]) * .5 + np.array(e[3]) * .5, np.array(e[1]) * .5 + np.array(e[2]) * .5; d = (b - a) / math.dist(a, b) * 6.6; a, b = a + d, b - d; a[2] = b[2] = Z0 + TOP; m.add([*e, tuple(a), tuple(b)], [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]], 'black', tint=SLATE)
def dorm(ys):
    def f(m): t = Mesh(); [P.dormer(t, y, i % 3 == 1) for i, y in enumerate(ys)]; m.join(t, (0, 0, EAVE - P.EAVE - .05))
    return f
# clock house and annex on the square
H = [(-563.91, -700.39), (-566.33, -703.04), (-564.01, -705.17), (-561.58, -702.52)]; ANNEX = [(-555.95, -697.29), (-558.07, -697.42), (-560.46, -698.17), (-563.91, -700.39), (-561.58, -702.52), (-564.01, -705.17), (-566.33, -703.04), (-568.22, -705.78), (-569.15, -708.48), (-558.78, -708.71), (-556.1, -708.8)]; PORCH = [(-558.78, -708.71), (-569.15, -708.48), (-569.19, -712.83), (-558.87, -713.05)]
def house(m, line, h, wins=(), roof_='concrete'):
    q = [(x, y) for x, y in line]; q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]; n = len(q); z = Z0 - .5; m.add([(*p, z) for p in q] + [(*p, Z0 + h) for p in q], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'plaster', tint=WALLC)
    up = lambda prof: [(o, Z0 + z) for o, z in prof]; skirt(m, q, up([(0, -.5), (.08, -.5), (.08, .7), (0, .75)]), 'stone', LOW, closed=True); skirt(m, q, up([(0, h - .35), (.16, h - .22), (.22, h), (-.2, h + .02)]), 'stone', PALE, closed=True); plate(m, q, Z0 + h - .02, roof_, (.55, .55, .54))
    for a, b in zip(q, q[1:] + q[:1]):
        l = math.dist(a, b)
        if l > 2.6 and (a in wins): t = Mesh(); k = max(1, round(l / 2.7)); [(t.add([(.01, *p) for p in rect(y - .42, y + .42, 1.35, 3.0)], [[0, 1, 2, 3]], 'glass'), trim_low(t, y)) for y in (l * (i + .5) / k for i in range(k))]; t.v = [(o, y, v + Z0) for o, y, v in t.v]; stand(m, t, a, b)
def trim_low(t, y): FAR or [box(t, 0, .07, *q, 'stone', tint=PALE) for q in ((y - .58, y - .42, 1.2, 3.1), (y + .42, y + .58, 1.2, 3.1), (y - .58, y + .58, 3.0, 3.25), (y - .62, y + .62, 1.2, 1.35))] + [box(t, .01, .05, *q, 'paint', tint=(.75, .75, .72)) for q in ((y - .03, y + .03, 1.35, 3.0), (y - .42, y + .42, 2.4, 2.46))]
DOWN = -.45      # the paving before the clock lies up to 18 cm below Z0
def legal(m):
    """The clock house: two leaning piers, round clock under an arch, HORA LEGAL (photo apl-5)."""
    w = math.dist(H[0], H[1]); c = w / 2; k = [(.0, DOWN), (w, DOWN), (w, 3.75), (0, 3.75)]; prism(m, k, -3.0, 0, 'stone', tint=STONE)
    for s in (-1, 1): a, b = sorted((c + s * (c - .75), c + s * (c + .12))); prism(m, [(a - (.12 if s < 0 else 0), DOWN), (b + (.12 if s > 0 else 0), DOWN), (b, .95), (b, 3.4), (a, 3.4), (a, .95)], 0, .38, 'stone', b=.03, tint=PALE); box(m, -.6, .5, a - .06, b + .06, 3.4, 3.75, 'stone', b=.05, tint=PALE); box(m, -.6, .34, a + .08, b - .08, 3.75, 4.75, 'stone', b=.09, back=True, tint=PALE); FAR or [box(m, .37, .383, a, b, z, z + .025, 'stone', tint=P.GROOVE) for z in (1.4, 1.85, 2.3, 2.75)]
    e = arc(c - 1.12, c + 1.12, 3.75, .75, L(12, 5)); prism(m, [(c - 1.12, 3.4), (c + 1.12, 3.4), *e[::-1]], -2.9, .14, 'stone', tint=PALE); f = arc(c - 1.2, c + 1.2, 3.85, .8, L(12, 5)); strip(m, [(.30, *p) for p in f], [(.30, p[0], p[1] + .2) for p in f], 'stone', tint=PALE); strip(m, [(-2.9, p[0], p[1] + .2) for p in f][::-1], [(.30, p[0], p[1] + .2) for p in f][::-1], 'stone', tint=STONE)
    prism(m, [(c - .95, 3.72), (c + .95, 3.72), *arc(c - .95, c + .95, 3.92, .42, L(10, 4))[::-1]], .14, .17, 'paint', tint=(.05, .06, .07)); FAR or K.text(m, 'HORA LEGAL', c, 3.86, .24, .176, 'paint', 'Georgia Bold.ttf', tint=(.70, .62, .38)); clock(m, c, 2.62, .74, .06)
    box(m, 0, .10, c - .72, c + .72, .25, 1.35, 'stone', b=.02, tint=STONE)
# the agency: white, flat, long bands of windows; a court in its middle
A = [(-595.09, -781.46), (-551.87, -781.87), (-551.66, -756.61), (-554.50, -756.69), (-554.25, -729.72), (-559.30, -729.65), (-574.55, -724.11)]; ZA, HA, WHITE = -7.3, 13.6, (1.02, 1.02, 1.0)
def modern(a, b, k):
    l = math.dist(a, b)
    def f(m):
        if l < 4: m.add([(0, *q) for q in rect(0, l, -.6, HA)], [[0, 1, 2, 3]], 'plaster', tint=WHITE); return
        e, d = min(1.6, l * .12), -.55; low = rect(e, l - e, .15 + max(0, -ZA - 6.4 if k in (3, 4, 5, 6) else 0), 4.1); bands = [rect(e, l - e, z, z + 1.75) for z in (6.1, 10.1)]
        pane(m, rect(0, l, -.6, HA), [low, *bands], 0, 'plaster', WHITE)
        for q in (low, *bands):
            y0, y1, z0, z1 = q[0][0], q[1][0], q[0][1], q[2][1]; r = [*q, q[0]]; strip(m, [(d, *p) for p in r], [(0, *p) for p in r], 'plaster', tint=(.80, .80, .79)); m.add([(d, *p) for p in q], [[0, 1, 2, 3]], 'glass'); n = max(2, round((y1 - y0) / (1.35 if q is not low else 2.6)))
            if FAR: continue
            [box(m, d, d + .09, y - .035, y + .035, z0, z1, 'paint', tint=(.42, .43, .44)) for y in np.linspace(y0 + .04, y1 - .04, n + 1)]; [box(m, d, d + .08, y0, y1, z, z + .06, 'paint', tint=(.42, .43, .44)) for z in (z0, z1 - .06, *((2.7,) if q is low else ()))]
            g = np.random.default_rng(k * 7 + int(z0)); ys = np.linspace(y0 + .04, y1 - .04, n + 1)
            if q is not low: [m.add([(d + .03, *p) for p in rect(u + .05, v - .05, z1 - h, z1 - .06)], [[0, 1, 2, 3]], 'paint', tint=(.70, .70, .67)) for u, v in zip(ys, ys[1:]) if (h := g.choice((0, 0, .5, .9, 1.6)))]
            else: [box(m, d - .02, -.12, y - .22, y + .22, z0 - .2, z1, 'concrete', tint=(.9, .9, .88)) for y in ys[2:-1:2]]
        if k == 5 and not FAR:      # the door to the square: photo-less guess, between two window posts
            z = low[0][1]; ys = np.linspace(low[0][0] + .04, low[1][0] - .04, max(2, round((low[1][0] - low[0][0]) / 2.6)) + 1); y0, y1 = ys[2] + .25, ys[3] - .06; DARK = (.10, .105, .11)
            [box(m, d, .02, y - .06, y + .06, z - .3, z + 2.45, 'paint', tint=DARK) for y in (y0, (y0 + y1) / 2, y1)]; box(m, d, .02, y0, y1, z + 2.4, z + 2.52, 'paint', tint=DARK); m.add([(-.04, *p) for p in rect(y0, y1, z, z + 2.4)], [[0, 1, 2, 3]], 'glass')
            [box(m, 0, .09, (y0 + y1) / 2 + s * .16 - .02, (y0 + y1) / 2 + s * .16 + .02, z + .7, z + 1.6, 'paint', tint=(.6, .6, .6)) for s in (-1, 1)]; box(m, -.3, 1.5, y0 - .4, y1 + .4, z + 2.62, z + 2.78, 'plaster', tint=(.86, .86, .85))
        if not FAR: [box(m, 0, .012, y, y + .015, z0, z1, 'plaster', tint=(.62, .62, .61)) for y in np.arange(5.4, l - 2, 5.4) for z0, z1 in ((4.1, 6.1), (7.85, 10.1), (11.85, HA))]
    return f
def flat(m):
    c = np.mean(A, 0); q = [tuple(c + (np.array(p) - c) * .985) for p in A]; o = [np.array(p) for p in A]; court = [(-582, -768), (-566, -768.2), (-565.8, -745), (-578, -745)]; z = ZA + HA; n = len(A)
    m.add([(*p, z) for p in A] + [(*p, z) for p in q] + [(*p, z - .5) for p in q], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i] for i in range(n)], 'plaster', tint=WHITE); plate(m, q, z - .5, 'concrete', (.60, .60, .59)); K_ = [(*p, z - .45) for p in court]; m.add(K_ + [(*p, z + .5) for p in court], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'plaster', tint=WHITE); plate(m, court, z + .5, 'glass')
WALLS = [(*b, *a, Z0 - .8, Z0 + 6) for L_ in (A, C, [p for p in ANNEX if p not in H], PORCH) for a, b in zip(L_, L_[1:] + L_[:1])] + [(*b, *a, Z0 - .8, Z0 + 6) for a, b in zip(H, H[1:] + H[:1])]
worn = lambda *a: P.worn(*a, bands=((3.2, BELT, .20), (7.1, CORN, .28), (.9, 2., .14)), z=Z0)
def pieces(b):
    c = N / 2; long_ = [(4.2, 2), (9.6, 1), (13.9, 1), (c, 1), (23.4, 1), (27.7, 1), (N - 4.2, 2)]; short = [(2.6, 1), (S / 2, 3), (S - 2.6, 1)]; ax = [y for y, _ in long_]
    worn(b, 'port_north', on(C[0], C[1], side(N, long_, (c,), (4.2, c, N - 4.2)), gable, dorm([y for y in ax if y != c]))); worn(b, 'port_west', on(C[1], C[2], side(S, short, seed=2), dorm([3.3, S / 2, S - 3.3]))); worn(b, 'port_south', on(C[2], C[3], side(N, [(y, 1) for y in ax], (9.6,), seed=5), dorm(ax))); worn(b, 'port_east', on(C[3], C[0], side(S, short, seed=1), dorm([3.3, S / 2, S - 3.3]))); b.piece('port_body', body, cell=4.)
    b.piece('port_annex', lambda m: house(m, ANNEX, 3.7, ANNEX), lambda m: house(m, PORCH, 3.1, PORCH), on(H[0], H[1], legal), cell=4.)
    q = A; P.worn(b, 'agency_walls', *[on(a, e, modern(a, e, i), z=ZA) for i, (a, e) in enumerate(zip(q, q[1:] + q[:1]))], bands=((HA - 1.2, HA, .10),), z=ZA, cell=2.5, clouds=False); b.piece('agency_roof', flat, cell=0)
