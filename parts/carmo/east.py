# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""East half of the ruin: apse, side chapels, clock front, bell tower, transept with its free arches. Church frame, measures from cams.py (NOTES.md)."""
from kit import *
STONE, WARM, GREY, DARK, SOOT = (1, 1, 1), (1.03, 1.0, .95), (.80, .80, .79), (.62, .62, .61), (.40, .39, .37)
CREAM, CLAY, LEAD = (.90, .79, .58), L((1, 1, 1), (.55, .24, .15)), (.20, .19, .175)
FOOT = 20.0
PIERS, PIER = [], Mesh()        # (u, v, foot, height) of every pier; PIER marks the one that is really drawn
LEAN = []          # runs without a ledge above them, or on sloping faces: four corners each, bottom left first, and how much of the picture (1 = with the black line at the top)
def soft(a, b, y, z, w, h):
    """A run that fades in at the top, on the wall a-b."""
    a, b = np.array(a, float), np.array(b, float); e = (b - a) / math.dist(a, b); n = np.array((e[1], -e[0])) * .013; LEAN.append(([(*(a + e * t + n), q) for t, q in ((y - w / 2, z - h), (y + w / 2, z - h), (y + w / 2, z), (y - w / 2, z))], .94))
STAINS = []        # (a, b, y, z, width, height) of the water runs, drawn by build.py
def string(z, o=.12): return [(-.02, z - .13), (o, z - .03), (o, z + .02), (-.02, z + .17)] if not FAR else [(0, z - .1), (o, z), (0, z + .15)]
def coping(z, o=.12, back=-.35): return [(-.02, z - .12), (o * .5, z - .07), (o, z - .02), (o, z + .10), (back, z + .17)] if not FAR else [(0, z - .1), (o, z), (o, z + .1), (back, z + .15)]
JAMB = [(0, .50), (-.05, .48), (-.05, .42), (-.13, .40), (-.18, .34), (-.13, .29), (-.18, .25), (-.32, .23), (-.37, .17), (-.32, .12), (-.38, .08), (-.54, .06), (-.58, .02), (-.54, -.01), (-.74, 0)]
SLIM = [(0, .24), (-.06, .21), (-.12, .17), (-.24, .15), (-.27, .10), (-.23, .07), (-.27, .035), (-.40, .02), (-.52, .0)]

def lights(s, c, w, z0, zs, za, o=-.40, mat='dressed'):
    """Two lights under a small rose: mullion, two pointed heads, a ring and two mouchettes."""
    t = .042; q = [(-t, o - .07), (t, o - .07), (t, o + .07), (-t, o + .07)]; box(s, o - .08, o + .08, c - t, c + t, z0, zs + .25, mat, .02, True)
    if FAR: return
    for k in (-1, 1): sweep(s, arch(c + k * w / 4, w / 2 - t, zs - .15, zs + .42, 5), q, mat)
    q = [(a * .75, b) for a, b in q]; r = w * .115          # three-lobed head, small pointed cusps in the lights (photo 104)
    for t in (90, 210, 330): y, z = c + r * 1.15 * math.cos(math.radians(t)), zs + .74 + r * 1.15 * math.sin(math.radians(t)); sweep(s, [(y + r * math.cos(a), z + r * math.sin(a)) for a in np.radians(np.linspace(t - 125, t + 125, 9))], q, mat)
    for k in (-1, 1): sweep(s, arch(c + k * w / 4, w / 4, zs - .35, zs + .02, 3), q, mat); sweep(s, [(c + k * w * z, zs + e) for z, e in ((.47, .34), (.36, .50), (.27, .66), (.24, .84))][::k], q, mat)
def gargoyle(m, c, deg, z, o0=.6, o1=1.75, r=.12, tint=STONE):
    s = Mesh(); tube(s, [(o0, 0, z), (o1 - .1, 0, z - .06), (o1, 0, z - .08)], [r, r, r * 1.15], 'dressed', L(10, 5), True, tint)
    if not FAR: tube(s, [(o1 - .16, 0, z - .07), (o1 - .08, 0, z - .075)], r * 1.25, 'dressed', 10, True, tint)
    out(m, s, c, deg)
def buttress(m, c, deg, hw, prof, tint=STONE, cap=True, mat='ashlar'):
    s = Mesh(); run(s, prof, -hw, hw, mat, tint, 1e9)
    for (oa, za), (ob, zb) in zip(prof[1:], prof[2:]):          # weathered set-offs throw a small drip edge
        if not FAR and .3 < zb - za < 1.8 and oa - ob > .15: box(s, 0, oa + .06, -hw - .05, hw + .05, za - .10, za, 'dressed', .02, True, tint)
    if cap: o, z = prof[-2]; box(s, -.35, o + .09, -hw - .09, hw + .09, z - .02, z + .20, 'dressed', .03, True, tint)
    out(m, s, c, deg)
def chapel(m, cor, butts, wins, foot, top, strings, tint=STONE, wet=.7, dry=0):
    """Polygonal wall with buttresses, windows {side: [(y, w, z0, spring, apex, jamb, hood, two lights)...]} and strings running round everything."""
    for i, (a, b) in enumerate(zip(cor, cor[1:])):
        ln = math.dist(a, b); s = Mesh(); holes = []
        for y, w, z0, zs, za, jamb, hd, two in wins.get(i, []):
            holes.append(opening(s, y, w, z0, zs, za, jamb, 'worn')); two and lights(s, y, w, z0, zs, za)
            if hd:
                hood(s, y, w, zs, za, jamb[0][1] + .02, drop=.10)
                if jamb is JAMB and not FAR: [(loft(s, -.20 - .22 * i, y + k * (w / 2 + .30 - .18 * i), [(.06, -.20), (.11, -.05), (.11, .04)], zs, 6), tube(s, [(-.20 - .22 * i, y + k * (w / 2 + .30 - .18 * i), z0 + .12), (-.20 - .22 * i, y + k * (w / 2 + .30 - .18 * i), zs - .19)], .055, 'worn', 6)) for k in (-1, 1) for i in (0, 1)]
        pane(s, [(0, foot), (ln, foot), (ln, top), (0, top)], holes, 0, 'ashlar', tint); stand(m, s, a, b)
        for z in strings:
            if z > dry and not any(q[4] > z - .9 and q[2] < z for q in wins.get(i, [])): w = min(RND.uniform(.7, 1.5), ln - .1); STAINS.append((a, b, RND.choice((w / 2 + .05, ln - w / 2 - .05)), z - .02, w, min([z - q[4] - .4 for q in wins.get(i, []) if q[2] < z] + [RND.uniform(2.0, 6.0)])))          # dirt collects in the corners beside the pillars
            for _ in range(int(ln * 1.2)):
                if RND.random() < wet and z > dry:
                    w = min(RND.uniform(1.0, 3.), ln - .1); y = RND.uniform(w / 2 + .05, max(ln - w / 2 - .05, w / 2 + .06)); h = RND.uniform(2.5, 7.5)
                    for q in wins.get(i, []):
                        if q[4] > z - h and q[2] < z and abs(q[0] - y) < q[1] / 2 + .4 + w / 2: h = min(h, z - q[4] - .5)
                    if h > .9: (STAINS.append((a, b, y, z - .02, w, h)) if RND.random() < .4 else soft(a, b, y, z - .02, w, h))
    for i, (g, hw, prof) in butts.items():
        buttress(m, cor[i], g, hw, prof, tint); w = math.radians(g); n, P = np.array((math.cos(w), math.sin(w))), sorted((z, o) for o, z in prof if o > 0)
        for z in (*strings, P[-1][0] - .1):
            if z > P[-1][0] or RND.random() < .35: continue
            at = lambda q: np.interp(q, [p[0] for p in P], [p[1] for p in P]); o = at(z - .3); h = min([RND.uniform(.8, 4.0)] + [e for e in np.arange(.3, 4., .1) if abs(at(z - .15 - e) - o) > .07])
            if h < .6: continue          # never a sheet in the air where the buttress steps back
            c = np.array(cor[i]) + n * o; t = np.array((-n[1], n[0])); STAINS.append((tuple(c - t * hw), tuple(c + t * hw), hw, z - .15, 2 * hw - .04, h))
    for i, (a, b) in enumerate(zip(cor, cor[1:])):                    # long runs beside the windows, in the corners of the buttresses
        for y, w, z0, zs, za, jamb, *_ in wins.get(i, []):
            for k in (-1, 1): RND.random() < .6 and soft(a, b, y + k * (w / 2 + jamb[0][1] + .22), za - RND.uniform(-.3, .8), RND.uniform(.5, .8), RND.uniform(2.5, 5.))
    for z in strings: skirt(m, trace(cor, butts, z - .05), string(z), tint=tint)
def corbels(m, a, b, z, skip=.55, tint=STONE):
    ln = math.dist(a, b); n = max(2, round((ln - 2 * skip) / .40)); s = Mesh()
    for y in np.linspace(skip, ln - skip, n):
        run(s, [(-.02, z - .52), (.06, z - .50), (.14, z - .36), (.19, z - .12), (.20, z), (-.02, z)] if not FAR else [(0, z - .5), (.2, z - .1), (.2, z)], y - .085, y + .085, 'dressed', tint)
    stand(m, s, a, b)

def apse(m):
    C, R = (72.1, -2.4), 5.6; cor = [(59.0, -8.0)] + [(C[0] + R * math.cos(math.radians(a)), C[1] + R * math.sin(math.radians(a))) for a in (-90, -54, -18, 18, 54, 90)] + [(59.0, 3.2)]
    prof = [(-.6, FOOT), (1.42, FOOT), (1.42, 28.3), (1.36, 28.5), (1.36, 31.4), (1.30, 31.6), (1.30, 40.1), (1.24, 40.3), (1.24, 43.75), (.80, 44.65), (.80, 46.30), (-.6, 46.30)]
    butts = {i + 1: (a, .60, prof) for i, a in enumerate((-90, -54, -18, 18, 54, 90))}
    up = (1.78, 1.02, 40.95, 42.55, 43.75, JAMB, False, False); low = (1.78, 1.15, 32.2, 35.55, 36.95, JAMB, True, False)
    wins = {i: [up, low] for i in range(1, 6)}; wins[0] = [(11.05, .95, 41.0, 42.5, 43.6, SLIM, False, False), (6.5, 2.4, 42.9, 43.15, 44.36, SLIM, False, False), (2.6, 1.9, 42.9, 42.98, 43.94, SLIM, False, False)]; wins[6] = [(2.05, .95, 41.0, 42.5, 43.6, SLIM, False, False)]
    chapel(m, cor, butts, wins, FOOT, 46.05, (28.4, 31.5, 40.2))
    r_ = np.random.default_rng(104)
    for a_, b_ in zip(cor, cor[1:]):
        ln_ = math.dist(a_, b_); STAINS.extend((a_, b_, float(r_.uniform(.6, max(.7, ln_ - .6))), float(z), float(r_.uniform(.7, 1.8)), float(r_.uniform(4, 11))) for z in (45.9, 40.1, 40.1, 31.4))
    s = Mesh(); box(s, -.7, -.42, 1.27, 2.29, 40.8, 41.62, 'ashlar', 0, tint=WARM); stand(m, s, cor[2], cor[3])        # this window is walled up at the bottom (photo 104)
    for i, (a, b) in enumerate(zip(cor, cor[1:])): s = Mesh(); skirt(s, [a, b], coping(46.05)); m.join(s)
    plate(m, cor, 46.1, 'lead', LEAD); s = Mesh(); pane(s, [(0, 41), (11.2, 41), (11.2, 46.1), (0, 46.1)], [], 0, 'ashlar', GREY); stand(m, s, (59., 3.2), (59., -8.))
    for v, g in ((-8., -90), (3.2, 90)): buttress(m, (68.2, v), g, 1.1, [(-.6, 41), (.45, 41), (.45, 46.3), (-.6, 46.3)])
    for i, a in enumerate((-90, -54, -18, 18, 54, 90)): gargoyle(m, cor[i + 1], a, 45.95, .5, 1.85)

def south_chapels(m):
    # inner chapel: tall windows with a stone band across
    cor = [(59.2, -14.3), (68.9, -15.4), (70.4, -12.5), (70.9, -9.2), (70.9, -7.9)]; up = 39.65; prof = [(-.6, FOOT), (1.12, FOOT), (1.12, 28.4), (1.06, 31.4), (1.0, 31.6), (1.0, 39.45), (.58, 40.05), (.58, 43.05), (-.6, 43.05)]
    butts = {2: (-18, .60, prof)}
    tall = lambda y: (y, .85, 32.35, 39.7, 40.9, SLIM, True, False); chapel(m, cor, butts, {0: [(3.6, 1.5, 39.7, 41.0, 41.7, SLIM, False, False)], 1: [tall(1.72)], 2: [tall(1.75)]}, FOOT, 43.0, (28.5, 31.6), dry=30)          # side 0 runs straight back to the transept, above the sheet roof (photo 110)
    for i in (1, 2):
        corbels(m, cor[i], cor[i + 1], 41.85); s = Mesh(); box(s, -.45, -.28, 1.3, 2.2, 35.45, 35.72, 'dressed', .02, True); box(s, -.45, -.28, 1.3, 2.2, 35.95, 36.15, 'dressed', .02, True)
        if not FAR:
            for y in (1.55, 1.95): box(s, -.42, -.30, y - .05, y + .05, 35.7, 36.0, 'dressed', .01, True)
            sweep(s, arch(1.75, .80, 34.95, 35.45, 5), [(-.05, -.42), (.05, -.42), (.05, -.30), (-.05, -.30)], 'dressed')
        stand(m, s, cor[i], cor[i + 1])
    skirt(m, trace(cor, butts, 42.0), string(41.95)); skirt(m, trace(cor, butts, 42.9), coping(43.0)); plate(m, [*cor, (59.2, -7.9)], 42.95, 'lead', LEAD)
    gargoyle(m, cor[2], -18, 42.25, .4, 1.25); gargoyle(m, cor[1], -60, 42.1, .3, 1.1)
    # outer chapel: two lights under tracery
    cor = [(59.6, -21.9), (62.85, -21.9), (67.4, -21.9), (69.3, -19.1), (69.3, -15.6), (68.6, -15.0)]; prof = [(-.6, FOOT), (1.25, FOOT), (1.20, 28.6), (1.12, 31.4), (1.05, 31.6), (1.05, 36.85), (.34, 37.75), (.34, 39.45), (-.6, 39.45)]
    butts = {1: (-90, .70, prof), 2: (-57, .62, prof), 3: (-20, .62, prof), 4: (8, .62, prof)}; two = lambda y: (y, 1.02, 32.35, 35.75, 37.1, SLIM, False, True)
    chapel(m, cor, butts, {2: [two(1.75)], 3: [two(1.70)]}, FOOT, 39.4, (28.6, 31.6), dry=30)
    s = Mesh(); pane(s, [(.72, 32.85), (1.72, 32.85), (1.72, 36.2), (.72, 36.2)], [], .02, 'leaded', L((1, 1, 1), (.045, .045, .05))); [box(s, -.02, .12, a, b, c, d, 'dressed', .02) for a, b, c, d in ((.46, .72, 32.7, 36.4), (1.72, 1.98, 32.7, 36.4), (.46, 1.98, 36.2, 36.45), (.38, 2.06, 32.45, 32.85))]; q = ragged([(.74, 28.76), (.72, 30.35)], .05, .3, seed=61) + ragged([(.80, 30.45), (1.60, 30.40)], .10, .25, seed=62) + ragged([(1.66, 30.3), (1.62, 28.76)], .05, .3, seed=63); pane(s, q[::-1], [], .015, 'rubble', (.26, .17, .13))          # broken hole with bricks
    stand(m, s, cor[0], cor[1])
    s = Mesh(); box(s, -.02, .015, 2.45, 2.95, 32.4, 35.6, 'dressed', 0, False, DARK); stand(m, s, cor[1], cor[2])
    for i in range(1, 4): corbels(m, cor[i], cor[i + 1], 38.2, .75)
    skirt(m, trace(cor, butts, 38.4), string(38.32)); skirt(m, trace(cor, butts, 39.3), coping(39.4)); roof = lambda u, v: 39.60 + .022 * (v + 21.9); plate(m, [*cor, (59.2, -14.3)], roof, 'lead', LEAD); skirt(m, cor, [(-.45, 39.42), (.10, 39.47), (.12, 39.60), (0, 39.63), (-.45, 39.64)], 'lead', LEAD)          # seamed sheet roof (photo 110)
    if not FAR: [tube(m, [(u, -21.8, roof(u, -21.8) + .01), (u, v1, roof(u, v1) + .01)], .025, 'lead', 4, tint=LEAD) for u in np.arange(60., 67.3, .62) for v1 in (-14.35 - .113 * (u - 59.2),)]
    for i, g in ((1, -90), (2, -57), (3, -20), (4, 8)): gargoyle(m, cor[i], g, 37.95, .25, 1.1)
    # the foot of the outer chapel leans on a slope of masonry
    fold = -17.5; P = lambda u, v, e=0: (u + .9 * e, v, 23.2 + min(0, .17 * (v - fold)) + 2.06 * (71 - u) + .44 * e)          # two flat planes that meet in a fold; the pillars cut into it. Measured in photo 110 with cams.on
    m.add([(71, -20.9, FOOT), (71, fold, FOOT), (71, -12.4, FOOT), P(71, -12.4), P(71, fold), P(71, -20.9)], [[0, 1, 4, 5], [1, 2, 3, 4]], 'ashlar', tint=(.93, .94, .88)); m.add([P(71, -20.9), P(71, fold), P(68.0, fold), P(67.4, -21.9), P(68.5, -22.0)], [[0, 1, 2, 3, 4]], 'ashlar', tint=(.90, .95, .84)); m.add([P(71, fold), P(71, -12.4), P(68.8, -12.4), P(68.0, fold)], [[0, 1, 2, 3]], 'ashlar', tint=(.93, .94, .89))
    m.add([(68.5, -22.0, FOOT), (71, -20.9, FOOT), P(71, -20.9), P(68.5, -22.0)], [[0, 1, 2, 3]], 'ashlar', tint=(.90, .90, .85)); m.add([(67.4, -21.9, FOOT), (68.5, -22.0, FOOT), P(68.5, -22.0), P(67.4, -21.9)], [[0, 1, 2, 3]], 'ashlar', tint=GREY)
    SOOTY.extend([(70.3, -18.0, 24.6, .9, 1.1, 1.1, .45), (70.9, -15.0, 23.6, .8, 2.2, 1.0, .70)])
    if not FAR:
        r = np.random.default_rng(64)
        for u0, v0, ru, rv in ((70.30, -17.9, .46, .62), (70.02, -18.55, .20, .42), (70.55, -17.35, .22, .40)):          # the skin has fallen off here: a ragged patch along the joints
            w = np.linspace(0, math.tau, 41)[:-1]; k = 1 + .16 * np.sin(3 * w + r.uniform(0, 6)) + .10 * np.sin(7 * w + r.uniform(0, 6)) + r.uniform(-.07, .07, 40); m.add([P(u0 + ru * a * math.sin(t), v0 + rv * a * math.cos(t), .03 + .002 * ru) for a, t in zip(k, w)], [list(range(40))], 'rubble', tint=(.36, .35, .33))
        for v in (-20.3, -19.2, -18.1, -17.2, -16.2, -15.4, -14.6, -13.7):
            a, q = r.uniform(.8, 1.4), r.uniform(69.1, 69.9); LEAN.append(([P(71, v - a / 2, .035), P(71, v + a / 2, .035), P(q, v + a / 2, .035), P(q, v - a / 2, .035)], .94)); soft((71, -20.9), (71, -12.4), v + 20.9, 23.2, a, r.uniform(1.0, 2.6))


def north_chapels(m):
    # mirror image of the inner south chapel
    cor = [(70.9, 2.6), (70.9, 3.9), (70.4, 7.2), (68.9, 10.1), (68.6, 10.6)]; prof = [(-.6, FOOT), (1.12, FOOT), (1.12, 28.4), (1.06, 31.4), (1.0, 31.6), (1.0, 39.45), (.58, 40.05), (.58, 43.05), (-.6, 43.05)]; corner = [(-.6, FOOT), (.80, FOOT), (.75, 31.6), (.75, 41.2), (.30, 41.9), (.30, 43.05), (-.6, 43.05)]
    butts = {2: (18, .60, prof), 3: (32, .50, corner)}; tall = lambda y: (y, .85, 32.35, 39.7, 40.9, SLIM, True, False); chapel(m, cor, butts, {1: [tall(1.59)], 2: [tall(1.60)]}, FOOT, 43.0, (28.5, 31.6))
    for i in (1, 2): corbels(m, cor[i], cor[i + 1], 41.85); s = Mesh(); [box(s, -.45, -.28, 1.15, 2.05, z, z + .22, 'dressed', .02, True) for z in (35.45, 35.95)]; stand(m, s, cor[i], cor[i + 1])
    skirt(m, trace(cor, butts, 42.0), string(41.95)); skirt(m, trace(cor, butts, 42.9), coping(43.0)); plate(m, [(59.2, 3.1), *cor, (59.2, 11.2)], 42.95, 'lead', LEAD); gargoyle(m, cor[2], 18, 42.25, .4, 1.25)
    # clock front (rays of photos 102 and 123 cross there): old stone below, plaster above
    a, b = (68.7, 9.8), (68.45, 16.55); ln = math.dist(a, b); s = Mesh(); y = lambda v: v - 9.8; ck, z0 = y(14.39), 41.31
    h1 = opening(s, y(11.3), .95, 33.0, 37.0, 38.15, SLIM); pane(s, [(0, FOOT), (ln, FOOT), (ln, 33.5), (4.4, 36.2), (3.1, 39.0), (0, 39.0)], [h1], 0, 'ashlar', WARM); pane(s, [(0, 39.0), (3.1, 39.0), (4.4, 36.2), (ln, 33.5), (ln, 43.7), (0, 43.7)], [], 0, 'plaster', CREAM); sash(s, y(11.25), .95, 40.2, 41.55)
    k = np.linspace(0, math.tau, L(40, 16), endpoint=False); disc = lambda r, o: [(o, ck + r * math.cos(q), z0 + r * math.sin(q)) for q in k]; s.add(disc(1.36, .05), [list(range(len(k)))], 'plaster', tint=(.50, .50, .48)); s.add(disc(1.24, .07), [list(range(len(k)))], 'clock', uv=[(.5 + .5 * math.cos(q), .5 + .5 * math.sin(q)) for q in k], tint=L((1, 1, 1), (.20, .20, .19)))
    if not FAR: sweep(s, [(q[1], q[2]) for q in disc(1.24, 0)], [(0, 0), (.12, 0), (.09, .12), (0, .10)], 'dressed', (.80, .79, .76), closed=True)
    else: s.add(disc(1.10, .08), [list(range(len(k)))], 'plaster', tint=(.86, .85, .81)); s.add([(.09, ck - .05, z0), (.09, ck + .05, z0), (.09, ck + .05, z0 + .85), (.09, ck - .05, z0 + .85), (.09, ck, z0 - .05), (.09, ck + .55, z0 + .20), (.09, ck + .5, z0 + .30), (.09, ck, z0 + .05)], [[0, 1, 2, 3], [4, 5, 6, 7]], 'plaster', tint=(.05, .05, .05))
    for v in (10.25, 13.0): run(s, [(0, FOOT), (.85, FOOT), (.85, 36.9), (.2, 38.0), (0, 38.0)], y(v) - .32, y(v) + .32, 'ashlar', STONE, 1e9); box(s, 0, .72, y(v) - .44, y(v) + .44, 37.95, 38.45, 'dressed', .08, tint=GREY)
    if not FAR:
        for e in (-1.75, 1.75): ladder(s, ck + e, 40.5, 45.4)
        tube(s, [(.10, y(13.7), 30.), (.10, y(13.7), 38.6), (.10, y(13.4), 39.4)], .035, 'iron', 6)
    stand(m, s, a, b); skirt(m, [(66, 9.8), a, b, (62.8, 16.55)], coping(43.72, .22), 'dressed'); q = Mesh(); pane(q, [(0, 43.7), (ln, 43.7), (ln, 44.42), (0, 44.42)], [], -.1, 'plaster', CREAM); stand(m, q, a, b); plate(m, [(66, 9.8), a, b, (59.2, 16.55), (59.2, 9.8)], 44.3, 'lead', LEAD)
    for p, q_ in ((b, (59.2, 16.55)), ((66, 9.8), a)): s = Mesh(); w = math.dist(p, q_); pane(s, [(0, 40.5), (w, 40.5), (w, 44.42), (0, 44.42)], [], 0, 'plaster', CREAM); stand(m, s, p, q_)
    # lower part with the big arched window
    a, b = (67.55, 16.5), (67.5, 21.4); s = Mesh(); y = lambda v: v - 16.5; h = opening(s, y(19.55), 1.95, 28.9, 34.0, 36.0, SLIM, fill='glass', sill=.1); pane(s, [(0, FOOT), (4.9, FOOT), (4.9, 38.2), (0, 38.2)], [h], 0, 'ashlar', WARM); pane(s, [(0, 38.2), (4.9, 38.2), (4.9, 42.3), (0, 42.3)], [], 0, 'plaster', CREAM); bars(s, y(19.55), 1.95, 28.9, 34.0, 36.0, -.45)
    [sash(s, y(v), .95, 39.7, 41.05) for v in (18.45, 20.55)]; [box(s, 0, .42, y(v) - .5, y(v) + .5, 37.85, 38.3, 'dressed', .12, tint=GREY) for v in (18.7, 21.0)]; stand(m, s, a, b); skirt(m, [a, b, (60, 21.4)], coping(42.33, .14), 'dressed')
    buttress(m, (67.0, 22.0), 0, .75, [(-.6, FOOT), (1.7, FOOT), (1.7, 36.1), (1.25, 36.8), (1.25, 38.0), (.75, 38.65), (.75, 41.5), (-.6, 41.5)]); s = Mesh(); pane(s, [(0, FOOT), (1.6, FOOT), (1.6, 42.25), (0, 42.25)], [], 0, 'ashlar', WARM); stand(m, s, (67.45, 21.4), (67.45, 23.)); plate(m, [a, (67.5, 23.), (59.2, 23.), (59.2, 16.5)], 42.25, 'lead', LEAD)
    s = Mesh(); pane(s, [(0, FOOT), (8.3, FOOT), (8.3, 42.25), (0, 42.25)], [], 0, 'plaster', CREAM); stand(m, s, (67.5, 23.), (59.2, 23.))

def sash(s, c, w, z0, z1, tint=(.80, .78, .72)):
    """Small white window with a stone frame."""
    box(s, 0, .05, c - w / 2 - .17, c + w / 2 + .17, z0 - .17, z1 + .17, 'dressed', .01, tint=STONE); s.add([(.055, c - w / 2, z0), (.055, c + w / 2, z0), (.055, c + w / 2, z1), (.055, c - w / 2, z1)], [[0, 1, 2, 3]], 'glass', tint=(.16, .17, .18))
    if FAR: [box(s, .055, .07, *q, 'white') for q in ((c - .05, c + .05, z0, z1), (c - w / 2, c + w / 2, (z0 + z1) / 2 - .05, (z0 + z1) / 2 + .05))]; return
    for y in (c - w / 2 + .03, c, c + w / 2 - .03): box(s, .055, .085, y - .03, y + .03, z0, z1, 'white')
    for z in np.linspace(z0 + .03, z1 - .03, 4): box(s, .055, .08, c - w / 2, c + w / 2, z - .02, z + .02, 'white')
def bars(s, c, w, z0, zs, za, o):
    if FAR: return
    for y in (c - w / 6, c + w / 6): box(s, o - .02, o + .04, y - .025, y + .025, z0, zs + .9, 'iron', 0, True)
    for z in np.arange(z0 + .9, zs + .5, .95): box(s, o - .02, o + .035, c - w / 2, c + w / 2, z - .02, z + .02, 'iron', 0, True)
def ladder(s, y, z0, z1, w=.42, o=.22):
    for k in (-1, 1): tube(s, [(o, y + k * w / 2, z0), (o, y + k * w / 2, z1)], .018, 'iron', 4); [tube(s, [(0, y + k * w / 2, z), (o, y + k * w / 2, z)], .012, 'iron', 4) for z in (z0 + .3, z0 + 2.2)]
    for z in np.arange(z0 + .2, z1, .3): tube(s, [(o, y - w / 2, z), (o, y + w / 2, z)], .010, 'iron', 4)

def tower(m):
    """Bell tower of the convent church: cream plaster between stone corners, open belfry, curved red roof."""
    u0, u1, v0, v1, z0, zm, ze, za = 59.4, 64.7, 14.2, 17.1, 42.2, 50.3, 54.35, 57.55; cor = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for i in range(4):
        a, b = cor[i], cor[(i + 1) % 4]; ln = math.dist(a, b); s = Mesh(); big = ln > 4; ys = (ln * .30, ln * .665) if big else (ln * .5,); hi = []; lo = []
        for y in ys: hi.append(opening(s, y, .86, 50.95, 52.85, 53.28, [(0, 0), (-.55, 0)], 'plaster', L(None, 'glass'), 0, CREAM)); lo.append(opening(s, y, .95, 47.35, 48.5, 48.98, [(0, 0), (-.35, 0)], 'plaster', 'plaster', 0, CREAM))
        pane(s, [(0, zm), (ln, zm), (ln, ze), (0, ze)], hi, 0, 'plaster', CREAM); pane(s, [(0, z0), (ln, z0), (ln, zm), (0, zm)], lo, 0, 'plaster', CREAM); pane(s, [(.55, zm), (ln - .55, zm), (ln - .55, ze), (.55, ze)], hi, -.55, 'plaster', (.10, .09, .08), True)
        for y in (0, ln): box(s, 0, .05, y + (.0 if y else -.05), y + .55, z0, ze, 'dressed', .01) if not y else box(s, 0, .05, y - .55, y + .05, z0, ze, 'dressed', .01)
        for y in ys:
            if not FAR: hood(s, y, .86, 52.85, 53.28, .0, .05, .05, drop=1.9); sweep(s, arch(y, .95, 48.5, 48.98), [(0, 0), (.14, 0), (.14, .05), (0, .05)], 'dressed')
            sash(s, y, .80, 45.6, 47.0)
            if not FAR: bell(s, y, 52.55)
        stand(m, s, a, b)
    plate(m, cor, zm + .3, 'plaster', GREY); skirt(m, cor, [(0, zm - .12), (.10, zm - .05), (.16, zm + .05), (.16, zm + .12), (0, zm + .22)], closed=True); skirt(m, cor, [(0, ze - .35), (.10, ze - .28), (.14, ze - .1), (.42, ze + .10), (.42, ze + .22), (.0, ze + .22)], closed=True)
    c = ((u0 + u1) / 2, (v0 + v1) / 2); hu, hv = (u1 - u0) / 2 + .5, (v1 - v0) / 2 + .5; prof = [(1, 0), (.72, .62), (.44, 1.42), (.18, 2.35), (0, za - ze - .25)]                 # the roof swings up
    rings = [[(c[0] + s * hu * k * (1 if j else 1), c[1] + t * hv * k, ze + .25 + z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)) for j in (0,)] for k, z in prof]
    ridge = max(0, hu - hv) * .35
    for (ra, (ka, _)), (rb, (kb, _)) in zip(zip(rings, prof), zip(rings[1:], prof[1:])):
        for i in range(4):
            j = (i + 1) % 4; q = [ra[i], ra[j], rb[j], rb[i]]; ln = math.dist(ra[i], ra[j]); hgt = math.dist(((ra[i][0] + ra[j][0]) / 2, (ra[i][1] + ra[j][1]) / 2, ra[i][2]), ((rb[i][0] + rb[j][0]) / 2, (rb[i][1] + rb[j][1]) / 2, rb[i][2])); e = (ln - math.dist(rb[i], rb[j])) / 2; v = ra[i][2] * 1.2
            m.add(q if kb else q[:3], [[0, 1, 2, 3]] if kb else [[0, 1, 2]], 'tile', tint=CLAY, uv=[(x / 3.44, y / 4.) for x, y in ([(0, v), (ln, v), (ln - e, v + hgt), (e, v + hgt)] if kb else [(0, v), (ln, v), (ln / 2, v + hgt)])])
        if not FAR:
            for i in range(4): tube(m, [ra[i], rb[i]], .09, 'tile', 6, tint=(.9, .85, .8))
    for u, v in cor:
        k = (u + (.12 if u > c[0] else -.12), v + (.12 if v > c[1] else -.12)); q = Mesh(); box(q, -.28, .28, -.28, .28, 0, .55, 'dressed', .03, True); lathe(q, [(.30, .55), (.16, .75), (.10, .95), (.08, 1.05), (.17, 1.18), (.17, 1.28), (.0, 1.42)] if not FAR else [(.25, .55), (.08, 1.0), (.17, 1.2), (0, 1.42)], (0, 0, 0), 'dressed', L(10, 5)); m.join(q, (*k, ze + .2))
    tube(m, [(*c, za - .1), (*c, za + 1.1)], .025, 'iron', 4)
def bell(s, y, z): lathe(s, [(.27, -.62), (.25, -.55), (.17, -.35), (.14, -.08), (.05, 0), (0, .02)], (-.30, y, z), 'bronze', 12); box(s, -.36, -.24, y - .40, y + .40, z, z + .12, 'iron', .01, True)

def free(m, a, b, zs, za, depth=.72, thick=1.0, tint=STONE, inset_=.55, mat='worn', cap=-99):
    """One of the bare vault arches between the piers a and b. cap: height of the capital; the curve begins lower (zs), which gives the sharp point of photos 104 and 110."""
    ln = math.dist(a, b); s = Mesh(); d, t = depth, thick / 2; sec = [(0, -.11), (.03, -.17), (.10, -.15), (.13, -.24), (.21, -.27), (.23, -.35), (.31, -t), (d, -t), (d, t), (.31, t), (.23, .35), (.21, .27), (.13, .24), (.10, .15), (.03, .17), (0, .11)] if not FAR else [(0, -.2), (.25, -t), (d, -t), (d, t), (.25, t), (0, .2)]
    sweep(s, [q for q in arch(ln / 2, ln - 2 * inset_, zs, za, L(18, 8)) if q[1] > cap], sec, mat, tint); return stand(m, s, a, b)
def wedge(m, a, b, zs, za, inset_, z1, zl, seed, thick=.95, tint=GREY, reach=.45, depth=.52):
    """What is left of the vault filling, leaning on the back of an arch at its end a: highest at the arch, falling outwards (photo 110)."""
    ln = math.dist(a, b); back = [q for q in arch(ln / 2, ln - 2 * inset_, zs, za, L(18, 8), depth)[::-1] if q[0] < ln / 2 and 45.3 < q[1] < z1]; e = back[-1]; s = Mesh()
    slab(s, [(-reach, 45.3), *back, *ragged([(e[0] - .05, e[1] + .02), ((e[0] - reach) * .5, (e[1] + zl) / 2 - .2), (-reach, zl)], .26, .38, seed=seed)], (), -thick / 2, thick / 2, 'rubble', tint); stand(m, s, a, b)

def transept(m):
    y0 = 47.8; T = 1.35; W = 11.4; Y = lambda u: u - y0; s = Mesh()
    hole = opening(s, Y(53.65), 2.6, 38.75, 46.35, 48.6, [(0, .62), (-.10, .58), (-.14, .46), (-.30, .42), (-.36, .28), (-.55, .24), (-.62, .08), (-.75, 0), (-T, 0)], 'worn', fill=None, sill=.35, n=L(10, 6)); box(s, -.2, .22, Y(53.65) - 2.1, Y(53.65) + 2.1, 38.12, 38.36, 'worn', .05, tint=GREY)
    if not FAR: q = arch(Y(53.65), 2.6, 46.35, 48.6, 10, .62); sweep(s, [(q[0][0], 38.4)] + q + [(q[-1][0], 38.4)], [(0, -.02), (.16, -.02), (.12, .10), (.03, .10)], 'worn')
    ring = arch(Y(53.65), 2.6, 46.35, 48.6, L(10, 6), .78); hi = [p for p in ring if p[1] > 47.3]; face = [(0, 26.6), (W, 26.6), (W, 46.0), (Y(57.3), 46.05), *ragged([(Y(57.2), 46.2), (Y(56.6), 47.1), (hi[0][0] + .15, 47.35)], .14, .4, seed=4), *hi, *ragged([(hi[-1][0] - .15, 47.35), (Y(50.7), 47.1), (Y(50.1), 46.2)], .14, .4, seed=5), (Y(50.0), 46.05), (0, 46.0)]
    h = portal_side(s, Y); slab(s, face, [hole, h], -T, 0, 'ashlar', STONE, back=False); pane(s, face, [hole], -T, 'ashlar', GREY, True); stand(m, s, (y0, -21.), (y0 + W, -21.)); skirt(m, [(47.8, -19.7), (47.8, -21.), (50.1, -21.)], [(.22, 26.4), (.22, 28.05), (.08, 28.30), (-.02, 28.34)] if not FAR else [(.2, 26.4), (.2, 28.05), (0, 28.3)], 'ashlar'); skirt(m, [(57.0, -21.), (58.5, -21.)], string(31.0, .10))
    # east wall of the south arm: black with rain, one square window
    s = Mesh(); q = [(1.85, 39.72), (2.75, 39.72), (2.75, 42.9), (1.85, 42.9)]; box(s, -.5, .10, 1.6, 3.0, 42.9, 43.1, 'dressed', .02, tint=SOOT); slab(s, [(0, FOOT), (5.56, FOOT), *ragged([(5.56, 46.25), (0, 46.1)], .06, .9, seed=6)], [q], -1.2, 0, 'ashlar', (.60, .60, .58)); STAINS.extend(((59.2, -19.66), (59.2, -14.1), y, z, w, h) for y, z, w, h in ((.95, 46.0, 1.8, 6.), (4.4, 46.0, 2.2, 5.9), (2.6, 46.0, 2.2, 3.), (1.2, 43.4, 1.2, 3.2), (4.0, 43.8, 2.0, 3.4))); stand(m, s, (59.2, -19.66), (59.2, -14.1))
    STAINS.extend(((47.8, -14.1), (47.8, -19.66), y, z, w, h) for y, z, w, h in ((.8, 45.8, 1.1, 9.), (2.4, 45.6, 2.0, 5.), (4.4, 45.9, 1.4, 11.), (3.2, 36., 1.6, 6.)))
    buttress(m, (59.12, -21.), -90, .58, [(-.5, FOOT), (1.45, FOOT), (1.45, 30.9), (1.12, 31.2), (1.08, 42.2), (.75, 43.6), (-.5, 43.7)], cap=False)
    s = Mesh(); slab(s, [(0, 26.6), (5.56, 26.6), *ragged([(5.56, 46.0), (0, 46.3)], .12, .8, seed=7)], (), -1.2, 0, 'ashlar', GREY); stand(m, s, (47.8, -14.1), (47.8, -19.66))
    # walls between the cells, and the arches that carried the vaults
    for v, z in ((-14.15, 51.05), (-7.6, 51.05), (2.3, 51.05), (8.7, 51.2)): free(m, (48.6, v), (58.6, v), 43.8, z, .58, .84, cap=45.3)
    free(m, (48.5, -7.7), (48.5, 2.3), 43.4, 51.05, .70, .95, inset_=1.25, cap=45.3)
    for v, turn in ((1.42, -90), (-6.82, 90)): lobe(m, 48.5, v, 27.85, 46.35, .28, .46, turn=turn)      # shafts under it, in front of the piers
    for i, (v, z) in enumerate(((-14.15, 49.0), (-7.6, 48.9), (2.3, 48.8), (8.7, 48.7))): wedge(m, (58.6, v), (48.6, v), 43.8, 51.05, .55, z, 46.7, 20 + i); wedge(m, (48.6, v), (58.6, v), 43.8, 51.05, .55, 47.7, 46.3, 30 + i)
    for u in (48.5, 58.4):
        for v in (-14.15, -7.65, 2.25, 8.7): pier(m, u, v, 27.85, 45.55)
    # inner chapels: tall arch open to the sky above the chapel roof
    for c, ends, sd in ((-10.45, (-14.15, -7.6), 8), (5.15, (2.3, 8.7), 9)):
        s = Mesh(); a, b = ends; y = c - a; ln = b - a; hole = opening(s, y, 2.35, 27.85, 46.1, 48.85, [(0, .34), (-.08, .30), (-.16, .20), (-.36, .16), (-.42, 0), (-.9, 0)], fill=None, sill=0); ring = [p for p in arch(y, 2.35, 46.1, 48.85, L(8, 4), .62) if p[1] > 47.75]
        slab(s, [(0, 27.8), (ln, 27.8), *ragged([(ln, 48.6), (ln - .7, 47.9), (ring[0][0] + .1, 47.7)], .18, .4, seed=sd), *ring, *ragged([(ring[-1][0] - .1, 47.75), (.9, 47.85), (0, 48.3)], .10, .5, seed=sd + 40)], [hole], -.9, 0, 'rubble', GREY); pane(s, hole, [], -.55, 'rubble', WARM)
        q = arch(y, 2.35, 46.1, 48.85, L(10, 5)); sweep(s, [(q[0][0], 27.9)] + q + [(q[-1][0], 27.9)], [(0, -.5), (.16, -.5), (.16, -.34), (.06, -.26), (0, -.26)], 'worn', GREY)
        if not FAR: ball(s, (-.50, y, 43.2), (.10, .42, .55), 'dressed', 10, 6); box(s, -.58, -.44, y - .28, y + .28, 43.72, 43.92, 'dressed', .05); [ball(s, (-.45, y + e, 44.02), (.07, .08, .12), 'dressed', 6, 4) for e in (-.2, 0, .2)]
        stand(m, s, (58.95, a), (58.95, b))
    # wall over the main apse with the round window, only its ring left at the top
    s = Mesh(); a, b = -7.6, 2.3; ln = b - a; c = -2.55 - a; cz, ri = 49.85, 1.95; circ = lambda r, t0=0, t1=math.tau, n=L(36, 14), e=False: [(c + r * math.cos(t), cz + r * math.sin(t)) for t in np.linspace(t0, t1, n, endpoint=e)]
    top = [(ln, 48.6), *ragged([(ln - .3, 48.5), (c + 3.1, 50.2), (c + 2.35, 50.45)], .22, .4, seed=11), *circ(ri + .24, .12, math.pi - .12, L(24, 9), True), *ragged([(c - 2.35, 50.4), (c - 3.0, 50.3), (.5, 48.5)], .25, .4, seed=12), (0, 48.5)]
    c2 = 5.1; big = arch(9.9 - c2, 8.6, 40.8, 45.9, L(10, 5)); slab(s, [(0, 27.8), (ln, 27.8), *top], [circ(ri), [(9.9 - c2 + 4.3, 27.85), *big, (9.9 - c2 - 4.3, 27.85)]], -1.0, 0, 'rubble', GREY)
    sweep(s, circ(ri), [(0, -1.02), (.24, -1.06), (.24, .06), (0, .02), (-.08, -.2), (-.08, -.8)], 'dressed', closed=True); stand(m, s, (59.0, a), (59.0, b)); screen(m, a, c)
def screen(m, a, c):
    """The wall that closes the apse towards the nave (seen from the west): big arch, twin window, door."""
    s = Mesh(); y = 5.1; holes = []; box_ = lambda y0, y1, z0, z1, o, e=.04, t=(1, 1, 1): box(s, -.02, o, y + y0, y + y1, z0, z1, 'dressed', e, tint=t)
    for k in (-1, 1): holes.append(opening(s, y + k * .60, 1.02, 34.95, 37.35, 37.9, [(0, .06), (-.06, .02), (-.35, 0)], fill='leaded', sill=.1))
    d = [(y + 1.0, 27.85), (y + 1.0, 30.5), (y - 1.0, 30.5), (y - 1.0, 27.85)]; pane(s, d, [], -.95, 'iron', L((1, 1, 1), (.015, .013, .012))); [s.add([(o_, y + e, z) for o_, z in ((-.95, 27.85), (0, 27.85), (0, 29.6), (-.95, 29.6))], [[0, 1, 2, 3][::1 if e < 0 else -1]], 'rubble', tint=(.35, .31, .27)) for e in (-1.0, 1.0)]; box(s, -.38, -.12, y - 1.0, y + 1.0, 29.6, 30.5, 'door', .02, tint=L((1, 1, 1), (.17, .045, .035))); s.add([(-.4, *q) for q in d] + [(0, *q) for q in d], [[i + 1, i, 4 + i, 5 + i] for i in range(3)], 'dressed')
    pane(s, [(0, 27.8), (9.9, 27.8), (9.9, 46), (0, 46)], [*holes, d], 0, 'rubble', (1.02, .96, .84))
    for q in ((-1.45, -1.0, 27.85, 30.5, .14), (1.0, 1.45, 27.85, 30.5, .14), (-1.5, 1.5, 30.5, 30.92, .20)): box_(*q)
    for q in ((-3.3, -1.75, 30.1, 30.6, .06), (1.75, 3.3, 30.1, 30.6, .06), (2.1, 2.8, 28.1, 29.5, .06), (-2.9, -2.0, 28.0, 29.4, .06), (-.3, .3, 32.4, 32.95, .12)): box_(*q, .01, (1.02, .98, .92))
    s.join(carving.window(L(0, 2)), (0, y, 34.95))          # frame of the Manueline window (photo 298)
    # crowned shield over the arch: far plain masses, near the carved one (CARVED) on a block that holds it to the wall
    if FAR: ball(s, (.90, y, 46.75), (.24, .62, .85), 'dressed', L(12, 6), L(8, 4)); sweep(s, [(y + .74 * math.cos(t), 46.75 + 1.0 * math.sin(t) * (1 if math.sin(t) > 0 else 1.15)) for t in np.linspace(0, math.tau, L(18, 8), endpoint=False)], [(0, .86), (.14, .86), (.14, 1.08), (0, 1.12)], 'dressed', closed=True); ball(s, (1.12, y, 46.8), (.08, .28, .42), 'dressed', 8, 6); box(s, .70, 1.15, y - .36, y + .36, 47.6, 47.95, 'dressed', .08); [ball(s, (.92, y + e, 48.1), (.16, .16, .22), 'dressed', L(8, 4), L(6, 3)) for e in (-.28, 0, .28)]
    else: box(s, -.3, .74, y - .3, y + .3, 45.9, 47.8, 'dressed', .03); CARVED.append(('arms', 58.75 - .72, 2.3 - y, 47.0, 180, 1.))
    stand(m, s, (58.75, 2.3), (58.75, -7.6))
    s = Mesh(); q = arch(y, 7.6, 40.8, 45.35, L(12, 5)); sweep(s, q, [(0, .0), (.80, 0), (.80, .70), (.62, .74), (.50, .56), (.40, .54), (.30, .36), (.18, .36), (.10, .16), (0, .14)] if not FAR else [(0, 0), (.8, 0), (.8, .7), (0, .14)], 'dressed')
    for k in (-1, 1):                                                # shafts with capitals under it
        for e, o in ((.10, .10), (.36, .34), (.66, .58)): tube(s, [(o, y + k * (3.8 + e), 28.9), (o, y + k * (3.8 + e), 40.4)], L(.12, .16), 'dressed', L(8, 3), True)
        a_, b_ = sorted((y + k * 3.72, y + k * 4.7)); box(s, 0, .74, a_, b_, 40.35, 40.82, 'dressed', .08, True); box(s, 0, .80, a_ - .04, b_ + .04, 27.8, 28.95, 'dressed', .06)
    stand(m, s, (58.75, 2.3), (58.75, -7.6))

def lobe(m, u, v, z0, z1, r=.27, R=.40, tint=STONE, turn=0):
    """One shaft of a pier: eight-sided pedestal, round base, leafy capital with its own eight-sided top (photos 357, 269)."""
    h = z1 - z0
    if FAR: loft(m, u, v, [(R * 1.15, 0), (R, .55), (R, 2.0), (R * 1.2, 2.25), (r, 2.6), (r, h - .85), (r + .2, h - .1), (r + .2, h)], z0, 6, tint=tint); return
    loft(m, u, v, [(R * 1.20, 0), (R * 1.20, .40), (R * 1.08, .44), (R * 1.08, .50), (R, .54), (R, 2.02)], z0, mat='worn', tint=tint); loft(m, u, v, [(R, 0), (R * 1.12, .05), (R * 1.12, .09), (R * 1.36, .15), (R * 1.38, .22), (R * 1.12, .27), (R * 1.12, .31)], z0 + 1.98, mat='worn', tint=(.40, .39, .36))
    lathe(m, [(r + .10, 0), (r + .11, .05), (r + .05, .08), (r + .04, .17), (r + .08, .20), (r + .07, .26), (r + .01, .29), (r, .38)], (u, v, z0 + 2.29), 'dressed', 14, (.50, .49, .46)); tube(m, [(u, v, z0 + 2.67), (u, v, z1 - .86)], r, 'worn', 14, tint=tint); zc = z1 - .92
    lathe(m, [(r, 0), (r + .05, .03), (r + .05, .09), (r + .01, .12)], (u, v, zc), 'dressed', 14, SOOT)
    m.join(carving.pier_leaves(r, 0, turn), (u, v, zc))
    loft(m, u, v, [(r + .05, .60), (r + .10, .66), (r + .10, .72), (r + .16, .80)], zc, tint=(.45, .43, .39)); box(m, u - r - .19, u + r + .19, v - r - .19, v + r + .19, zc + .80, zc + .92, 'worn', .008, True, (.66, .63, .56))
def pier(m, u, v, z0, z1, tint=STONE):
    """Four shafts with a thin roll between each two."""
    if not FAR and m is not PIER: PIERS.append((u, v, z0, z1 - z0)); return          # near: build.py places copies of one shape
    if FAR: loft(m, u, v, [(.98, 0), (.86, .5), (.86, 2.0), (.98, 2.24), (.66, 2.55), (.66, z1 - z0 - .85), (.94, z1 - z0 - .1), (.94, z1 - z0)], z0, tint=tint); return
    for i in range(4): a = i * math.pi / 2; lobe(m, u + .40 * math.cos(a), v + .40 * math.sin(a), z0, z1, tint=tint, turn=90 * i)
    loft(m, u, v, [(.44, 0), (.44, z1 - z0 - .01)], z0, tint=DARK)
    for i in range(4): a = (i + .5) * math.pi / 2; tube(m, [(u + .47 * math.cos(a), v + .47 * math.sin(a), z0 + 2.3), (u + .47 * math.cos(a), v + .47 * math.sin(a), z1 - .3)], .085, 'worn', 8, tint=tint)

def portal_side(s, Y):
    """South portal: gable, five mouldings, trefoil door (photo 470)."""
    c = Y(53.55); t = STONE
    o = .62; g, sh = [(o, 1.37), (o, 1.25)], [1.1]          # four rolls, each with a deep hollow behind it: white outside, black between (photo 478)
    for i, tone in enumerate((1.1, .98, .40, .34)): a, b, w = o - .25 * i, 1.25 - .288 * i, .288; g += [(a + .03, b - .16 * w), (a + .01, b - .46 * w), (a - .06, b - .60 * w), (a - .13, b - .50 * w), (a - .15, b - .22 * w), (a - .25, b - .30 * w), (a - .25, b - w)]; sh += [tone, tone, tone * .7, .24, .10, .10, tone * .7]
    g += [(o - 1.06, 0), (o - 1.35, 0)]; sh += [.5, .7]
    h = opening(s, c, 3.65, 27.75, 31.4, 33.45, g, 'worn', fill='lime', sill=0, back=(.72, .66, .55), n=L(22, 5), shade=sh); face = [(Y(50.1), 26.6), (Y(57.0), 26.6), (Y(57.0), 32.9), (c, 37.1), (Y(50.1), 32.9)]; slab(s, face, [h], 0, o, 'ashlar', back=False)
    d = [(c + 1.24, 27.75), (c + 1.24, 31.9)] + [(c + .66 + .58 * math.cos(t), 31.95 + .75 * math.sin(t)) for t in np.linspace(0, 1.9, L(6, 3))] + [(c + .56 * math.cos(t), 32.6 + .72 * math.sin(t)) for t in np.linspace(.35, math.pi - .35, L(8, 4))]
    d += [(2 * c - y, z) for y, z in d[1 + L(6, 3):0:-1]] + [(c - 1.24, 27.75)]; e = o - 1.35; s.add([(e + .06, *q) for q in d], [list(range(len(d)))], 'door', tint=L((1, 1, 1), (.17, .045, .035)), uv=[((y - c) / 2.3, (z - 27.75) / 2.3) for y, z in d]); sweep(s, d, [(-.02, e), (.13, e), (.13, e + .16), (-.02, e + .16)], 'door', L((.8, .8, .8), (.13, .035, .03)))
    box(s, e - .4, o + .02, c - 3.2, c + 3.2, 26.9, 27.79, 'worn', .01, tint=GREY); [box(s, o - .1, o + .42 + e, c + y0, c + y1, 26.9, 27.58 + z, 'worn', .05, tint=(t_, t_, t_ * .96)) for y0, y1, e, z, t_ in ((-1.45, -.62, .02, 0, .92), (-.60, .31, -.03, .02, .80), (.33, 1.45, .04, -.03, .88))]; FAR or [box(s, o - .1, o + .10 + e, c + k * 2.35 + y0, c + k * 2.35 + y1, 26.9, 27.36 + z, 'worn', .07, tint=(t_, t_, t_ * .93)) for k in (-1, 1) for y0, y1, e, z, t_ in ((-.85, -.28, .06, .05, .82), (-.26, .25, .0, -.06, .95), (.27, .85, .09, .02, .78))]          # sill and step
    if FAR: return h
    f = e + .06; box(s, f, f + .06, c - .05, c + .05, 27.8, 32.2, 'door', .015); box(s, f, f + .05, c - 1.2, c + 1.2, 30.40, 30.55, 'door', .015)
    for k in (-1, 1):
        for a, b in ((.09, .60), (.64, 1.15)):
            y0, y1 = sorted((c + k * a, c + k * b)); [panel(s, f, y0, y1, z, z + q) for z, q in ((27.92, .56), (28.53, .56), (29.14, .56), (29.75, .56), (30.63, .66), (31.33, .34))]; studs(s, f, [(y, z) for y in (y0 - .02, y1 + .02) for z in np.arange(27.95, 31.9, .305)], .034)
    for k in (-1, 1): panel_poly(s, f, [(c + k * .10, 31.80), (c + k * 1.10, 31.80)] + [(c + k * (.66 + .46 * math.cos(a)), 31.95 + .58 * math.sin(a)) for a in np.linspace(.1, 2.3, 8)] + [(c + k * .14, 32.05)])
    panel_poly(s, f, [(c, 32.02)] + [(c + .42 * math.cos(a), 32.66 + .52 * math.sin(a)) for a in np.linspace(-.25, math.pi + .25, 12)])          # three curved panels that meet, as in photo 470
    for q in ([(Y(57.15), 32.8), (c - .02, 37.12)], [(c + .02, 37.12), (Y(49.95), 32.8)]): sweep(s, q, [(0, 0), (.20, 0), (.20, o + .16), (.12, o + .18), (0, o + .06)], 'soot', (.62, .61, .58))          # dark, and broken at the top (photo 470)
    for y in (Y(50.28), Y(56.82)): tube(s, [(o + .03, y, 27.8), (o + .03, y, 32.4)], .08, 'dressed', 8); lathe(s, [(.08, 0), (.12, .04), (.08, .08), (.11, .20), (.19, .34)], (o + .03, y, 32.3), 'dressed', 8, SOOT); lathe(s, [(.17, 0), (.17, .10), (.11, .16), (.13, .22), (.08, .28)], (o + .03, y, 27.8), 'dressed', 8, GREY); box(s, o - .1, o + .2, y - .16, y + .16, 32.62, 32.88, 'dressed', .04)
    A = lambda i: (o - .13 - .25 * i, 3.65 / 2 + (1.62 - .40 * i) * .72)     # four shafts on each side, on the splay
    prof_c = [(-.02, 31.28), (.17, 31.33), (.20, 31.47), (-.02, 31.55)]
    for k in (-1, 1):
        path = [(A(i)[0], c + k * A(i)[1]) for i in (0, 1, 2, 3)][::-k]; skirt(s, path, prof_c, tint=WARM); skirt(s, path, [(.42, 26.9), (.42, 27.42), (.34, 27.46), (.34, 27.80), (-.02, 27.82)], 'ashlar', WARM); skirt(s, path, [(.10, 27.8), (.10, 28.5), (-.02, 28.52)], 'worn', GREY)
        for i in range(4):
            oo, y = A(i); y = c + k * y; loft(s, oo + .05, y, [(.25, 0), (.25, .16), (.20, .19), (.20, .25), (.26, .29), (.26, .36), (.18, .42), (.18, .56), (.215, .60), (.15, .70)], 27.80, mat='worn'); [loft(s, oo + .05, y, [(a, 0), (a, .025)], z, tint=SOOT) for a, z in ((.206, 27.995), (.186, 28.225))]; lathe(s, [(.17, 0), (.17, .05), (.13, .10), (.15, .16), (.10, .24)], (oo + .05, y, 28.50), 'dressed', 10); tube(s, [(oo + .05, y, 28.7), (oo + .05, y, 30.7)], .095, 'worn', 10); lathe(s, [(.095, 30.66), (.13, 30.72), (.10, 30.78), (.13, 31.0), (.20, 31.3)], (oo + .05, y, 0), 'dressed', 10, (.60, .57, .50))
            for j in range(10): a = j * math.tau / 10; leaf(s, oo + .05 + .10 * math.cos(a), y + .10 * math.sin(a), 30.82 + .20 * (j % 2), a, .62, tint=(.70, .66, .57))
            if i < 3: y1 = c + k * (A(i)[1] + A(i + 1)[1]) / 2; [ball(s, ((A(i)[0] + A(i + 1)[0]) / 2, y1, z), (.05, .06, .09), 'dressed', 5, 4, WARM) for z in np.arange(28.9, 30.7, .24)]
    return h
