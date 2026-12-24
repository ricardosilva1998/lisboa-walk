# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The power station from close by: the same fronts as station.py, drawn with real openings, steel glazing, moulded bands, pilasters, ornaments, plus what stands around. Replaces the building blocks of station.py."""
from common import *
import station as S
from maat_near import bar, unit, tone, UP
G = S.G; W1 = (1, 1, 1); P_ = 'greypaint'; RN = np.random.default_rng(44)
def w_(k=.05): return tone(RN, k)[0]
def ring(s, p, o0, o1, mat, tint=W1):
    """Sides of an opening, from depth o1 back to o0. p counterclockwise."""
    h = p[::-1]; n = len(h); s.add([(o0, *q) for q in h] + [(o1, *q) for q in h], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], mat, tint=tint)
def vbar(s, y, z0, z1, o, w=.042, d=.035, mat='sash'): s.add([(o - d, y - w / 2, z0), (o, y - w / 2, z0), (o, y + w / 2, z0), (o - d, y + w / 2, z0), (o - d, y - w / 2, z1), (o, y - w / 2, z1), (o, y + w / 2, z1), (o - d, y + w / 2, z1)], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]], mat)
def hbar(s, y0, y1, z, o, h=.03, d=.03, mat='sash'): s.add([(o - d, y0, z - h / 2), (o, y0, z - h / 2), (o, y0, z + h / 2), (o - d, y0, z + h / 2), (o - d, y1, z - h / 2), (o, y1, z - h / 2), (o, y1, z + h / 2), (o - d, y1, z + h / 2)], [[1, 0, 4, 5], [2, 1, 5, 6], [3, 2, 6, 7]], mat)
BLIND = 0.
def panes(s, p, c, w, z0, top, round_, o):
    """The glass in fields that each stand and shade a little differently, so each mirrors another bit of sky; a few are pale or cloudy (photos 214, 219)."""
    k = max(1, round((top - z0) / .9)); Z = np.linspace(z0, top, k + 1); Y = np.linspace(c - w / 2, c + w / 2, max(1, round(w / .65)) + 1)
    def put(q):
        g = RN.uniform(.5, 1.6); mat, t = ('pane', (RN.uniform(.4, .9),) * 3) if RN.random() < .025 else ('glass', (g, g, g)); s.add([(o + RN.uniform(-.006, .006), y, z) for y, z in q], [list(range(len(q)))], mat, tint=t)
    for a, b in zip(Z, Z[1:]):
        for u, v in zip(Y, Y[1:]): put([(u, a), (v, a), (v, b), (u, b)])
    if round_: put(p[1:-1])
def glazing(s, c, w, z0, zs, zt, o, round_, pw=.33, ph=.56):
    """Steel window as counted in photos 214, 219, 226: thin bars, a heavy cross bar every four rows, double frames where a part opens; in the round head two or three rings and rays."""
    tall = zt - z0 > 12; pw, ph = (.35, .83) if tall else (pw, ph); a_, b_ = (.055, .14) if tall else (.028, .085)
    p = ogive(c, w, z0, zs, zt, 9) if round_ else [(c + w / 2, z0), (c + w / 2, zt), (c - w / 2, zt), (c - w / 2, z0)]; panes(s, p, c, w, z0, zs if round_ else zt, round_, o - .035); f = np.array(p); m_ = f.mean(0); q = f + np.sign(m_ - f) * .05 if not round_ else np.array(ogive(c, w - .1, z0 + .05, zs, zt - .05, 9)); pane(s, p, [q.tolist()], o + .004, 'sash'); ring(s, q.tolist(), o - .035, o + .004, 'sash')
    if tall and len(getattr(s, 'pil', ())) > 5 and RN.random() < .7: b = zs - RN.uniform(.2, 2.4); t = RN.uniform(.62, .8); pane(s, ogive(c, w - .1, b, zs, zt - .05, 9), [], o - .03, 'lime_', (.58 * t, .57 * t, .52 * t))          # blinds behind the top panes, each let down to another height, some not at all (photo 214)
    if BLIND and not tall and RN.random() < BLIND: b = zt - (w / 2 if round_ else 0) - RN.uniform(.15, .7) * (zt - z0 - (w / 2 if round_ else 0)); t = RN.uniform(.55, .75); box(s, o - .032, o - .028, c - w / 2 + .05, c + w / 2 - .05, b, zt - (w / 2 if round_ else .05), 'sash', back=True, tint=(t, t * .98, t * .9))          # pale blinds (photo 013)
    n = max(2, round(w / pw)); top_ = zs if round_ else zt; k = max(1, round((top_ - z0) / ph)); k = k if k < 7 else 4 * round(k / 4); e = 4 if k > 6 else 9; Y = lambda i: c - w / 2 + w * i / n; Z = lambda j: z0 + (top_ - z0) * j / k; [vbar(s, Y(i), z0, top_, o, a_) for i in range(1, n)]
    for j in range(1, k + round_): big = j % e == 0 or j == k; hbar(s, c - w / 2, c + w / 2, Z(j), o + (.03 if big else -.004), b_ if big else a_, .06 if big else .03)
    if not tall and k > 6 and n > 4:
        for j in range(0, k, 8): z1, z2 = Z(j) + .05, Z(j + 4) - .05; [vbar(s, Y(i), z1, z2, o + .022, .062) for i in (1, n - 1)]; [hbar(s, Y(1) - .03, Y(n - 1) + .03, z, o + .02, .062) for z in (z1 + .03, z2 - .03)]          # the parts that open
    if round_:
        R = w / 2; rise = (zt - zs) / R; P = lambda r, a: (o - .002, c + r * math.cos(a), zs + r * rise * math.sin(a)); r1 = (.48 if tall else .34) * R; h = .022 if tall else .014; N = 7 if w > 1.1 else 5
        for i, a in enumerate(np.linspace(0, math.pi, N)[1:-1]): x, y = P(r1, a), P(R * .97, a); d = np.array([0, -math.sin(a), math.cos(a)]) * (h * 1.5 if tall and i % 2 == 0 else h); s.add([np.array(x) - d, np.array(y) - d, np.array(y) + d, np.array(x) + d], [[0, 1, 2, 3]], 'sash')
        for q_ in ((r1, .84 * R) if tall else (r1, .67 * R)): A = np.linspace(0, math.pi, 13); s.add([P(q_ - h, a) for a in A] + [P(q_ + h, a) for a in A], [[i, 13 + i, 14 + i, i + 1] for i in range(12)], 'sash')
        vbar(s, c, zs, zs + r1 * rise, o - .004, 2 * h, .03)
def surround(s, c, w, z0, zs, zt, o, wide):
    """White arch round a window head; its legs run down to z0, the lower edge of the band that joins it."""
    a = ogive(c, w, z0, zs, zt, 9); a = a if z0 < zs - .05 else a[1:-1]; sweep(s, a, [(-.015, o), (wide, o), (wide, o + .085), (wide - .03, o + .11), (.03, o + .11), (-.015, o + .08)], 'white', w_()); kz = zt + wide + (.55 if zt > 12 else .12); s.add([(o + q, c + y, z) for q, y, z in ((.17, -.11, zt - .04), (.17, .11, zt - .04), (.19, .17, kz), (.19, -.17, kz), (0, -.11, zt - .04), (0, .11, zt - .04), (0, .17, kz), (0, -.17, kz))], [[0, 1, 2, 3], [4, 5, 1, 0], [1, 5, 6, 2], [4, 0, 3, 7], [3, 2, 6, 7]], 'white')
def window(s, c, w, z0, zt, round_=True, hood=True, sill=True, o=0., depth=.26, wide=None):
    zs = zt - w / 2; p = ogive(c, w, z0, zs, zt, 9) if round_ else [(c + w / 2, z0), (c + w / 2, zt), (c - w / 2, zt), (c - w / 2, z0)]; H = getattr(s, 'holes', None); t = RN.uniform(.7, .78)
    if H is None: depth = -.03
    else: H.append(p); ring(s, p, o - depth, o, getattr(s, 'mat', 'brick'), (t, t, t))
    glazing(s, c, w, z0, zs, zt, o - depth, round_); wide = wide or (.42 if w > 1.2 else .22)
    if round_ and hood: a = (c, w, zs, zt, o, wide); surround(s, c, w, zs, *a[2:]) if H is None else s.arches.append(a)          # links() or wall() draws it: only they know how far its legs go down
    elif not round_ and hood: box(s, o, o + .1, c - w / 2 - .3, c + w / 2 + .3, zt, zt + .28, 'white', .015, tint=w_())
    if sill: a, b = c - w / 2 - .2, c + w / 2 + .2; s.add([(o - depth, a, z0 + .03), (o - depth, b, z0 + .03), (o + .15, b, z0 - .03), (o + .15, a, z0 - .03), (o + .15, a, z0 - .13), (o + .15, b, z0 - .13), (o + .1, a, z0 - .24), (o + .1, b, z0 - .24), (o, a, z0 - .24), (o, b, z0 - .24)], [[0, 3, 2, 1], [3, 4, 5, 2], [4, 6, 7, 5], [6, 8, 9, 7], [0, 8, 6, 4, 3], [1, 2, 5, 7, 9]], 'white', tint=(.93, .92, .9))
    if zt - z0 > 9: a, b, e, f = c - w / 2 + .1, c + w / 2 - .1, z0 - .95, z0 - .4; [box(s, o, o + .06, *r, 'brick', .01) for r in ((a, b, f - .09, f), (a, b, e, e + .09), (a, a + .09, e + .09, f - .09), (b - .09, b, e + .09, f - .09))]          # brick frame below the sill (photos 201, 214)
def pieces(s, y0, y1): return [(a, b, .0) for a, b in zip([y0, *[p[1] for p in getattr(s, 'pil', [])]], [*[p[0] for p in getattr(s, 'pil', [])], y1])] + [(a, b, .13) for a, b in getattr(s, 'pil', [])] if getattr(s, 'pil', None) else [(y0, y1, 0.)]
def band(s, y0, y1, z, h=.4, o=.18):
    """Moulded white string course; steps forward round the pilasters."""
    for a, b, e in pieces(s, y0, y1):
        if s.mat == 'brick' and b - a > .02: soot(s, [(e + .004, a, z - h / 2 - .32), (e + .004, b, z - h / 2 - .32), (e + .004, b, z - h / 2), (e + .004, a, z - h / 2)], .68)
        if b - a > .02: q = o + e; run(s, [(0, z - h / 2), (q * .45 + e * .5, z - h / 2), (q * .55 + e * .4, z - h * .2), (q * .8 + e * .1, z - h * .08), (q * .8 + e * .1, z + h * .2), (q, z + h * .28), (q, z + h * .46), (q - .03, z + h * .5), (0, z + h * .56)], a - e * .1, b + e * .1, 'white', w_(.03), 3.)
def soot(s, p, top=.55):
    """Grime washed down under a moulding: the same brick, darker at the top edge (p: four corners, the upper two last)."""
    s.add(p, [[0, 1, 2, 3]], 'brick', tint=[(1, 1, 1)] * 2 + [(top, top * 1.01, top * 1.03)] * 2)
def links(s, y0, y1, z, W, h=.45):
    """One white band all along: into the legs of every arch, over the brick strips, with small niches on it (photos 219, 226)."""
    X = [a for a in s.arches if any(abs(a[0] - c) < .01 for c, w in W)]; s.arches = [a for a in s.arches if a not in X]; [surround(s, a[0], a[1], z - h, *a[2:]) for a in X]
    e = [y0, *[t for c, w, _, _, _, k in sorted(X) for t in (c - w / 2 - k + .02, c + w / 2 + k - .02)], y1]
    for a, b in zip(e[::2], e[1::2]):
        if b < a + .06: continue
        box(s, 0, .085, a, b, z - h, z, 'white', tint=w_(.02)); P = [(c, d) for c, d in getattr(s, 'pil', []) if c < b and d > a]
        for c, d in P: box(s, .08, .2, max(a, c) - .03, min(b, d) + .03, z - h, z, 'white', tint=w_(.02))
        q = [((c + d) / 2 if d - c < 2.4 else c + (d - c) * f, .13) for c, d in P for f in ((.5,) if d - c < 2.4 else (.22, .78))] or ([((a + b) / 2, 0.)] if b - a > 1.3 else [])
        for y, o in q: sweep(s, ogive(y, .14, z - .02, z + .34, z + .42, 5), [(0, o), (.25, o), (.25, o + .095), (0, o + .095)], 'white', w_(.02)); box(s, o, o + .012, y - .07, y + .07, z - h - .5, z + .36, 'brick', tint=(.35, .33, .32))            # niche: a white head over a slot in the brick
def pilasters(s, C, n, zt):
    """Brick strips between the windows, each with two grooves (photo 201)."""
    e = [-.0, *[t for c in sorted(C) for t in (c - 1.6, c + 1.6)], n]; s.pil = [(max(a, .0), min(b, n)) for a, b in zip(e[::2], e[1::2]) if b - a > .9]
    for a, b in s.pil:
        for u, v in ([(a, b)] if b - a < 2.4 else [(a, a + (b - a) * .44), (a + (b - a) * .56, b)]):
            g = .13; m_ = (v - u) * .26; x = [u, u + m_, u + m_ + g, v - m_ - g, v - m_, v]
            for i, d in enumerate((.13, .045, .13, .045, .13)): t = .72 if d < .1 else 1.; box(s, 0, d, x[i], x[i + 1], -2.62, zt, 'brick', tint=(t, t, t))
def frames(s, C, w, z0, z1):
    for c in C: t = w_(); [box(s, 0, .07, *r, 'white', .012, tint=t) for r in ((c - w / 2 - .5, c + w / 2 + .5, z1, z1 + .3), (c - w / 2 - .2, c - w / 2, z0, z1), (c + w / 2, c + w / 2 + .2, z0, z1))]; box(s, 0, .035, c - w / 2 + .3, c + w / 2 - .3, z0 + .35, z1 - .3, 'brick', .01)
def wall(m, a, b, z0, z1, fn=None, mat='brick', top=None):
    n = math.hypot(b[0] - a[0], b[1] - a[1]); s = Mesh(); s.holes, s.mat, s.arches = [], mat, []; fn and fn(s, n); [surround(s, a_[0], a_[1], a_[2], *a_[2:]) for a_ in s.arches]; pane(s, [(0, z0), (n, z0), *(top or [(n, z1), (0, z1)])], s.holes, 0, mat)
    if top:
        zm = min(p[1] for p in top) - .02; pane(s, [(0, zm), (n, zm), *top], [], -.35, mat, flip=True)          # the gable's back and rim: no sky through it from behind
        q = [(0, zm), (n, zm), *top]; [s.add([(o, *p) for p in (u, v) for o in (-.35, 0)], [[0, 1, 3, 2], [2, 3, 1, 0]], mat) for u, v in zip(q, q[1:] + q[:1])]
    if top and mat == 'brick': [s.add([(o, *p) for p in (u, v) for o in (-.45, .15)] + [(o, p[0], p[1] - .3) for p in (u, v) for o in (-.45, .15)], [[2, 3, 1, 0], [3, 7, 5, 1], [5, 7, 6, 4], [0, 4, 6, 2], [1, 5, 4, 0], [2, 6, 7, 3]], 'white') for u, v in zip(top, top[1:]) if .05 < abs(u[0] - v[0])]          # stone coping on the gable, solid and stepped
    if mat in ('steel', 'dark'):                                                         # sheet metal: standing seams
        for y in np.arange(0, n + .01, n / max(1, round(n / 1.1))): box(s, 0, .05, y - .025, y + .025, z0, z1, mat, tint=(1.5, 1.5, 1.5) if mat == 'dark' else (1, 1, 1))
        box(s, 0, .07, 0, n, z1 - .14, z1, mat); box(s, 0, .07, 0, n, z0, z0 + .12, mat)
    stand(m, s, a, b)
def flat(s, o, y0, y1, z0, z1, c, k=1.):
    if c == 'glass': glazing(s, (y0 + y1) / 2, y1 - y0, z0, z1, z1, o + .04, False, .42, .55); [box(s, o, o + .06, *r, 'steel') for r in ((y0 - .07, y1 + .07, z1, z1 + .07), (y0 - .07, y1 + .07, z0 - .07, z0), (y0 - .07, y0, z0, z1), (y1, y1 + .07, z0, z1))]
    elif c == 'dark' and y1 - y0 > 2: s.add([(o + .01, y0, z0), (o + .01, y1, z0), (o + .01, y1, z1), (o + .01, y0, z1)], [[0, 1, 2, 3]], 'panel', tint=(.3, .32, .33)); [box(s, o, o + .035, y0, y1, z, z + .1, 'panel', tint=(.34, .36, .37)) for z in np.arange(z0, z1 - .1, .13)]; [box(s, o, o + .09, *r, 'steel') for r in ((y0 - .1, y0, z0, z1), (y1, y1 + .1, z0, z1), (y0 - .1, y1 + .1, z1, z1 + .12))]            # roller shutter
    elif c == 'dark': s.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], c)
    else: box(s, 0, o + .02, y0, y1, z0, z1, c, .012, tint=w_())
def block(m, o0, o1, y0, y1, z0, z1, c, k=1.): box(m, o0, o1, y0, y1, z0, z1, c, .02 if min(o1 - o0, y1 - y0, z1 - z0) > .15 else 0, back=o0 <= -.5, tint=w_(.03) if c == 'white' else W1)
def segment(c, w, a, b, rise=.3, g=0.): return [(c + w / 2 + g, a), *[(y, z) for y, z in arc(c - w / 2 - g, c + w / 2 + g, b - rise + g * .6, rise + g * .4, 8)[::-1]], (c - w / 2 - g, a)]
def plinth(s, n, z=-2.7, W=(), arched=False):
    """Whitewashed foot with a moulded ledge; its windows are holes in it. It runs on round the corners by its own thickness. arched: flat arches with wedge stones, a heavier ledge (photos 220, 227)."""
    H = [segment(*r) if arched else [(r[0] + r[1] / 2, r[2]), (r[0] + r[1] / 2, r[3]), (r[0] - r[1] / 2, r[3]), (r[0] - r[1] / 2, r[2])] for r in W]; pane(s, [(-.15, G - .3), (n + .15, G - .3), (n + .15, z - .12), (-.15, z - .12)], H, .15, 'lime_', (.97, .97, .97)); o = getattr(s, 'holes', None); d = .2 if arched else .06
    run(s, [(.15, z - .5), (.15 + .4 * d, z - .42), (.15 + .4 * d, z - .3), (.15 + d, z - .16), (.15 + d, z - .02), (0, z + .05)] if arched else [(.15, z - .3), (.21, z - .28), (.21, z - .02), (0, z + .05)], -.15 - d, n + .15 + d, 'lime_', step=4.); run(s, [(.15, G - .3), (.24, G - .3), (.24, G + .42), (.15, G + .5)], -.15, n + .15, 'lime_', (.86, .85, .83), 4.)
    if arched:
        for j, q in enumerate(np.arange(z - .55, G + .45, -.48)):          # joints of the white blocks (photo 220)
            e = [-.1, *[x for c, w, a, b in sorted(W) if q < b + .42 for x in (c - w / 2 - .45, c + w / 2 + .45)], n + .1]
            for p0, p1 in zip(e[::2], e[1::2]):
                if p1 - p0 < .05: continue
                box(s, .15, .153, p0, p1, q, q + .018, 'lime_', back=True, tint=(.55, .55, .55)); [box(s, .15, .153, y, y + .018, q - .48, q, 'lime_', back=True, tint=(.55, .55, .55)) for y in np.arange(p0 + .4 + .55 * (j % 2), p1 - .2, 1.1)]
    for (c, w, a, b), h in zip(W, H):
        o is not None and o.append([(y, min(max(q, a), b)) for y, q in h]); ring(s, h, -.16, .15, 'lime_', (.8, .8, .79))
        if arched:
            pane(s, h, [], -.155, 'glass'); u, v = (np.array(segment(c, w, a, b, .3, g)[1:-1]) for g in (.03, .42)); [prism(s, [tuple(q) for q in (u[i] + (u[i + 1] - u[i]) * .07, v[i] + (v[i + 1] - v[i]) * .07, v[i + 1] - (v[i + 1] - v[i]) * .07, u[i + 1] - (u[i + 1] - u[i]) * .07)], .15, .21, 'lime_', tint=w_(.05)) for i in range(8)]
            k = round(w / .33); [vbar(s, c - w / 2 + w * i / k, a, b - .3 * (2 * i / k - 1) ** 2 + .01, -.12, .032, .035, 'sash') for i in range(1, k)]; [hbar(s, c - w / 2, c + w / 2, a + e * (b - .3 - a), -.122, .032) for e in (.02, .5, 1.)]; box(s, .15, .24, c - w / 2 - .1, c + w / 2 + .1, a - .14, a, 'lime_', .01)
        else: glazing(s, c, w, a, b, b, -.12, False, .3, .42); [box(s, .15, .2, y - .17, y + .17, G + .5, z - .3, 'lime_', .012, tint=(.97, .97, .97)) for y in (c - w / 2 - .5, c + w / 2 + .5)]; box(s, .15, .19, c - w / 2 - .2, c + w / 2 + .2, b + .04, b + .2, 'lime_', .012)          # flat strips beside the windows, a brow over them (photos 201, 214)
def floods(s, Y, z, o=.12):
    """Black flood lights on the ledge, tilted up at the wall (photos 220, 226)."""
    for y in Y: run(s, [(o, z + .09), (o + .28, z + .05), (o + .36, z + .17), (o + .02, z + .27), (o, z + .09)], y - .21, y + .21, 'iron', step=1.); box(s, o + .08, o + .14, y - .04, y + .04, z - .02, z + .1, 'iron')
def top(m, u0, u1, v0, v1, z, c='slabs', k=.6): m.add([(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)], [[0, 1, 2, 3]], 'roofing' if c == 'slabs' else c)
def cornice(m, u0, u1, v0, v1, z, h=.5, o=.45, c='white'):
    R = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; D = [(0, -.005), (.005, 0), (0, .005), (-.005, 0)]
    for (a, b), (x, y) in zip(zip(R, R[1:] + R[:1]), D): soot(m, [(a[0] + x, a[1] + y, z - h - .8), (b[0] + x, b[1] + y, z - h - .8), (b[0] + x, b[1] + y, z - h), (a[0] + x, a[1] + y, z - h)], .5)
    box(m, u0 - o, u1 + o, v0 - o, v1 + o, z - h * .55, z, c, .03, back=True); box(m, u0 - o * .55, u1 + o * .55, v0 - o * .55, v1 + o * .55, z - h, z - h * .55, c, .02, back=True)
def gable(m, u0, u1, v0, v1, z, ridge, vr=None, c='tile'):
    r = (v0 + v1) / 2 if vr is None else vr; m.add([(u0, v0, z), (u1, v0, z), (u0, r, ridge), (u1, r, ridge), (u0, v1, z), (u1, v1, z)], [[0, 1, 3, 2], [2, 3, 5, 4], [1, 0, 2, 3], [3, 2, 4, 5]], 'corrugated' if c == 'steel' else c); tube(m, [(u0, r, ridge), (u1, r, ridge)], .07, c, n=6)
def cap(s, c, z, w):
    """White cap with sloping shoulders (photo 180)."""
    a, b = w * .5, w * .34; t = w_(.03); box(s, -.35, .22, c - a, c + a, z, z + .28, 'white', .015, back=True, tint=t); prism(s, [(c - a, z + .28), (c + a, z + .28), (c + b, z + .6), (c - b, z + .6)], -.32, .19, 'white', tint=t); box(s, -.3, .16, c - b, c + b, z + .6, z + .85, 'white', .012, back=True, tint=t); box(s, -.35, .22, c - b - .07, c + b + .07, z + .85, z + .95, 'white', .012, back=True, tint=t)
for k in ('cap', 'window', 'band', 'links', 'pilasters', 'frames', 'wall', 'plinth', 'flat', 'block', 'top', 'cornice', 'gable'): setattr(S, k, globals()[k])
def pipe(m, p, r=.06, mat='white'): tube(m, p, r, mat, n=8)
def ladder(m, a, h, d, w=.42):
    """Steel ladder standing at a, d: the way its rungs run."""
    a, d = np.array(a, float), np.array([*d, 0.]); [tube(m, [a + d * e * w / 2, a + d * e * w / 2 + UP * h], .022, 'steel', n=5) for e in (-1, 1)]; [tube(m, [a - d * w / 2 + UP * z, a + d * w / 2 + UP * z], .012, 'steel', n=4) for z in np.arange(.3, h, .3)]
def handrail(m, p, h=1., step=1.4, mat='rail', rails=(.5, 1.)):
    p = np.asarray(p, float); [tube(m, p + UP * h * z, .02, mat, n=5) for z in rails]; [tube(m, [q, q + UP * h], .02, mat, n=5) for q in along(p, step)]
def front(s, n):
    """River side of the tower: grooved brick strips, the big window, a lintel over the two ducts that swing out and run down behind the coal tower (photos 150, 180, 205, 214)."""
    s.pil = [(0, 2.15), (n - 2.15, n)]
    for a in (0, n - 2.15): [box(s, 0, d, a + x, a + y, -2.62, 26.95, 'brick', tint=(t, t, t)) for x, y, d, t in ((0, .95, .13, 1.), (.95, 1.1, .05, .72), (1.1, 2.15, .13, 1.))]
    window(s, n / 2, 2.9, 23.35, 26., False); band(s, 0, n, 17.9); band(s, 0, n, 14.7); plinth(s, n); box(s, 0, .16, n / 2 - 1.7, n / 2 + 1.7, 21.25, 21.55, 'white', .015)
    for y in (n / 2 - .98, n / 2 + .98): duct(s, y, 1.1, [(21.2, 0, 0), (20.3, .42, 0), (19.3, .86, 0), (18.3, 1.22, .32), (17.3, 1.45, .32), (16.2, 1.55, .32), *[(z, 1.55, .32) for z in np.arange(14.9, -1.4, -1.3)], (-1.5, 1.55, .32)])
    for y in (n / 2 - 1.2, n / 2 + 1.3): box(s, 0, 1.55, y - .02, y + .02, 26.42, 26.68, P_, back=True); [box(s, 0, 1.55, y - .08, y + .08, a, b, P_, back=True) for a, b in ((26.38, 26.42), (26.68, 26.72))]          # hoist beams
    tube(s, [(1.3, n / 2 - 1.2, 26.4), (1.3, n / 2 - 1.2, 26.05)], .05, 'iron', n=6, caps=True)
S.front = front
def weststair(m):
    """White stair to the raised west door: up behind an outer wall, back along the hall, a porch with a glazed door under the landing (photo 201)."""
    def slab(u0, u1, pts, mat='lime_'):      # upright wall between u0 and u1 with a convex (v, z) outline
        a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])); pts = pts if a > 0 else pts[::-1]; n = len(pts)
        m.add([(u, *p) for u in (u0, u1) for p in pts], [list(range(n))[::-1], list(range(n, 2 * n))] + [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)], mat)
    def wall_(u0, u1, top, v1):               # with a thin coping that stands out 4 cm
        slab(u0, u1, [(top[0][0], G), (v1, G), *top[::-1]]); [slab(u0 - .04, u1 + .04, [(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + .06), (a[0], a[1] + .06)], 'white') for a, b in zip(top, top[1:])]
    wall_(-55, -54.7, [(17.3, -5.05), (20, -3.38), (21.8, -3.38)], 21.8); wall_(-53.35, -53.1, [(18.4, -2.16), (20.75, -3.65)], 20.75); slab(-53.35, -53.1, [(17.8, G), (18.4, G), (18.4, -2.16), (17.8, -2.16)])
    box(m, -53.35, -53.1, 15.4, 17.8, -3.48, -2.16, 'lime_', back=True); box(m, -53.1, -50.1, 15.4, 15.65, -3.48, -2.16, 'lime_', back=True); box(m, -53.39, -53.06, 15.36, 18.4, -2.16, -2.1, 'white', back=True); box(m, -53.06, -50.1, 15.36, 15.69, -2.16, -2.1, 'white', back=True)
    slab(-53.35, -53.1, [(17.5, -3.48), (17.8, -3.78), (17.8, -3.48)]); box(m, -53.35, -52.95, 15.4, 15.82, G, -3.48, 'lime_', back=True)
    box(m, -53.1, -50.1, 15.65, 18.5, -2.95, -2.7, 'lime_', back=True); box(m, -53.1, -50.1, 18.7, 18.9, G, -3.3, 'lime_', back=True); box(m, -54.7, -50.1, 20.1, 21.55, G, -4.6, 'lime_', back=True); box(m, -54.7, -50.1, 21.55, 21.8, G, -3.6, 'lime_', back=True)
    for k in range(10): box(m, -54.7, -53.35, 17.4 + .27 * k, 20.1, G + .18 * k, G + .18 * (k + 1), 'lime_', back=True); box(m, -53.1, -50.1, 18.5, 20.6 - .21 * k, -4.6 + .19 * k, -4.6 + .19 * (k + 1), 'lime_', back=True)
    box(m, -53.55, -53.35, 17.25, 18.4, G, -5.05, 'lime_', back=True); s = Mesh(); glazing(s, 0, 1.7, G, -3.75, -3.75, .34, False); stand(m, s, (-50, 17.75), (-50, 16.75))
def hall(m):
    for u in (-42.85, -36.0, -26.05, -16.2): pipe(m, [(u, 14.08, -2.6), (u, 14.08, 21.0)], .055)
    for a, b in (((-50, 14.3), (-13.3, 14.3)), ((-50, 37), (-50, 14.3))): s = Mesh(); floods(s, np.arange(1.7, math.dist(a, b) - 1, 2.45), -2.66); stand(m, s, a, b)
    weststair(m)
    s = Mesh(); glazing(s, 0, 1.9, -2.7, -.3, -.3, .12, False); box(s, 0, .16, -1.3, 1.3, -.3, 0, 'white', .015); stand(m, s, (-50, 17.9), (-50, 16.9))
    V = S.CV; k = V - 25.9
    for i, c in enumerate(S.CHIM):
        for z in (20.5, 23.2, 25.9, 28.6, 31.3, 33.55): lathe(m, [(1.17, -.05), (1.23, -.05), (1.23, .05), (1.17, .05)], (c, V, z), 'steel', 24)
        for e in (-1.3, 1.3): [box(m, c + e - .05, c + e + .05, v, v + .08, 18.2, z, 'steel', back=True) for v, z in ((26.4, 25.1), (28.9, 23.2), (31.4, 21.3))]
        [tube(m, [(c + 1.2 * x, V + 1.2 * y, 32.2), (c + a_, V + b_, z)], .014, 'iron', n=4) for x, y, a_, b_, z in ((-.7, -.7, -4.6, -2.4, 24.4), (.7, -.7, 4.6, -2.4, 24.4 if i < 3 else 27.5), (-.7, .7, -4.4, 6., 18.4), (.7, .7, 4.4, 6., 18.4))]          # guy wires (photos 156, 214)
        if i == 0:                                                            # the ladder in its cage, outer chimney only (photos 012, 147, 214)
            x = c - 1.42; ladder(m, (x, V, 18.3), 15.6, (0, 1), .5); A = np.linspace(-.5 * math.pi, .5 * math.pi, 9); P = lambda t, z: (x - .75 * math.cos(t), V + .4 * math.sin(t), z); [tube(m, [P(t, z) for t in A], .02, 'steel', n=4) for z in np.arange(21, 34.1, .95)]; [tube(m, [P(t, 21), P(t, 33.9)], .016, 'steel', n=4) for t in A[1:-1:2]]; [bar(m, (x, V + e, z), (c - 1.1, V + e, z), (0, .02, 0), (0, 0, .02), 'steel') for z in np.arange(20, 34, 2.7) for e in (-.25, .25)]
    q = np.array([(-49.6, 14.7), (-49.6, 20.9), (-13.6, 20.9), (-13.6, 14.7), (-49.6, 14.7)]); p = np.c_[q, np.full(5, 21.75)]; [handrail(m, [x, y], .95, 2.4) for x, y in zip(p, p[1:])]; tube(m, [(-13.1, 13.75, 26.), (-13.1, 13.75, 34.5)], [.045, .02], P_, n=6); [bar(m, (-13.1, 13.72, z), (-13.1, 14.02, z), (.15, 0, 0), (0, 0, .02), P_, caps=True) for z in (26.1, 26.8)]          # the mast on the tower's corner
def low(m):
    u0, u1, v0, v1, z0, z1 = S.BOX; r = .42; A = np.linspace(0, math.pi / 2, 5); q = [(cu + r * math.cos(t + k), cv + r * math.sin(t + k)) for cu, cv, k in ((u0 + r, v0 + r, math.pi), (u1 - r, v0 + r, 1.5 * math.pi), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, .5 * math.pi)) for t in A]; k = len(q); m.add([(*p, z) for z in (z0, z1) for p in q], [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], P_, True); m.add([(*p, z1) for p in q] + [(*p, z0) for p in q], [list(range(k)), [k + i for i in range(k)][::-1]], P_)          # grey container with round corners on feet (photo 218)
    [box(m, u - .035, u + .035, v0 - .07, v0 + .01, z0, z1, P_, back=True) for u in np.linspace(u0 + r, u1 - r, 9)]; [box(m, *((u0 - .07, u0 + .01) if e else (u1 - .01, u1 + .07)), v - .035, v + .035, z0, z1, P_, back=True) for v in np.linspace(v0 + r, v1 - r, 4) for e in (0, 1)]; [box(m, u - .07, u + .07, v - .07, v + .07, S.ANNEX[3] + .1, z0, P_, back=True) for u in np.linspace(u0 + .7, u1 - .7, 4) for v in (v0 + .25, v1 - .3)]; [box(m, u0 + .3, u1 - .3, v - .08, v + .08, z0 - .14, z0 + .01, P_, back=True) for v in (v0 + .25, v1 - .3)]
    s = Mesh(); a, b, c_, z = S.ANNEX; n = b - a
    for c in np.arange(1.9, n, 3.8): [box(s, 0, .06, *r, 'brick2', .012) for r in ((c - 1.3, c + 1.3, z - .95, z - .72), (c - 1.3, c - 1.07, z - 2.6, z - .95), (c + 1.07, c + 1.3, z - 2.6, z - .95))]
    run(s, [(0, G - .3), (.12, G - .3), (.12, -5.2), (0, -5.1)], 0, n, 'lime_', step=4.); stand(m, s, (a, c_), (b, c_)); [(s := Mesh(), run(s, [(0, G - .3), (.12, G - .3), (.12, -5.2), (0, -5.1)], 0, y - x, 'lime_', step=4.), stand(m, s, (x, -15.5), (y, -15.5))) for x, y in ((-1.8, a), (b, 31))]; [pipe(m, [(u, -15.68, G if u > b else z + .2), (u, -15.68, 11.4)]) for u in (9.6, 18.2, 27.)]; u0, u1 = -2.1, 31.2
    for v, z in ((-9.7, 15.1), (7.5, 12.), (17.3, 12.), (25.45, 11.6), (33.25, 12.)): tube(m, [(u0, v, z), (u1, v, z)], .13, 'tile', n=6)
    for u in S.VENTS: gable(m, u - .45, u + 6.45, -12.1, -7.3, 15.4, 16.3); [box(m, x - .04, x + .04, v, v + .06, 14.2, 15.42, 'steel', back=True) for x in np.linspace(u + .1, u + 5.9, 7) for v in (-11.56, -7.9)]          # roof vents: tiled tops, plain grey sides (photo 231)
    entrance(m); steps(m, (-4.25, -13.7, G), (-4.25, -9.2, -3.4), .85, 15); box(m, -3.7, -1.65, -12.2, 1.2, -3.52, -3.4, 'steel', back=True); handrail(m, [(-3.65, -1.4, -3.4), (-3.65, -8.75, -3.4)], step=.5); handrail(m, [(-3.65, -9.65, -3.4), (-3.65, -12.15, -3.4), (-1.7, -12.15, -3.4)], step=.5); handrail(m, [(-3.65, 1.1, -3.4), (-1.7, 1.1, -3.4)])                 # stair and landing in front of the double door
    s = Mesh(); glazing(s, 1.6, 3.1, G, -3.6, -3.6, .05, False, .78, .86); stand(m, s, (-3.3, -5.4), (-3.3, -8.6)); [box(m, -3.36, -1.65, v - .04, v + .04, G, -3.52, 'glass', back=True) for v in (-5.4, -8.6)]; [box(m, -3.6, -3.45, v - .07, v + .07, G, -3.52, 'steel', back=True) for v in (-1.6, -5.2, -8.8, -12.1)]; [bar(m, (-1.85, v, -4.5), (-3.3, v, -3.55), (0, .05, 0), (0, 0, .06), P_) for v in (-3., -10.2)]          # glass porch of the way in
    [pipe(m, [(-1.95, v, -3.3), (-1.95, v, z)], .05, 'steel') for v, z in ((-3.85, 11.2), (2.75, 9.3), (12.2, 9.2))]
def ends(m):
    tube(m, [(44.5, -10, 11.5), (44.5, 36, 11.5)], .13, 'tile', n=6)
    for v, a, b in ((-10.5, (37, -10.5), (52, -10.5)), (36.4, (52, 36.4), (37, 36.4))):
        s = Mesh(); n = 15.; e = [(1.95, 8.6), (n / 2 - 1.8, 11.5)]
        for i in range(9): y = 2.2 + i * .45; z = 8.55 + (y - 1.95) * .59; [box(s, 0, .1, q - .14, q + .14, z - .55, z - .12, 'brick', .01) for q in (y, n - y)]           # stepped brick under the gable
        v > 0 and [lathe_disc(s, n / 2 + d, 9.6, .42) for d in (-2.9, 2.9)]; floods(s, (.8, 4.2, 7.5, 10.8, 14.2), -1.96, .2); [box(s, 0, .12, y, y + .5, -.6, 5.1, 'brick', .015) for y in (.45, 1.15, n - .95, n - 1.65)]; stand(m, s, a, b)
    for v in np.arange(-6, 33, 9.): pipe(m, [(52.12, v, 4.7), (52.12, v, 8.2)]); pipe(m, [(36.88, v, 6.), (36.88, v, 8.2)])
    c = (36.3, 41.0); lathe(m, [(.1, -3.5), (.34, -3.5), (.34, 7.4), (.28, 7.4), (.28, 6.9)], (*c, 0), P_, 20); [lathe(m, [(.34, -.05), (.43, -.04), (.43, .04), (.34, .05)], (*c, z), P_, 20) for z in (-3.3, -1.7, 1.4, 4.4, 6.6)]; [box(m, c[0] - .3, c[0] + .3, 40.35, 41.35, a, b, P_, back=True) for a, b in ((-3.62, -3.5),)]; [bar(m, (c[0] + e, 40.4, -4.4), (c[0] + e, 41.3, -3.6), (.03, 0, 0), (0, 0, .05), P_) for e in (-.25, .25)]; [bar(m, (c[0], 40.4, z), (c[0], 40.7, z), (.2, 0, 0), (0, 0, .03), P_) for z in (.5, 3.4)]          # thick flue pipe on the city side (photos 156, 227)
def lathe_disc(s, y, z, r):
    A = np.arange(16) * math.tau / 16; P = [[(o, y + q * math.cos(a), z + q * math.sin(a)) for a in [*A, 0]] for o, q in ((0, r), (.08, r), (.08, r * .72), (.03, r * .68))]; grid(s, np.array(P)[::-1], 'white', smooth=False); s.add([(.03, y + r * .68 * math.cos(a), z + r * .68 * math.sin(a)) for a in A], [list(range(16))], 'glass'); [s.add([(.045, y + math.cos(a + e) * q, z + math.sin(a + e) * q) for q, e in ((.02, 0), (r * .7, -.09), (r * .7, .09))], [[0, 1, 2]], 'sash') for a in A[::2]]          # spokes (photo 156)
def wing(m):
    s = Mesh(); n = 11.5; [box(s, 0, .1, a, b, G, 5.9, 'brick', .015) for a, b in ((0, .55), (n - .55, n))]; stand(m, s, (56.5, -10.3), (68, -10.3)); s = Mesh(); n = 47.1; [box(s, 0, .1, y - .28, y + .28, 0.3, 5.9, 'brick', .015) for y in (.28, 5.8, 9.4, 14.6, 27.5, 46.8)]; stand(m, s, (68, -10.3), (68, 36.8)); [pipe(m, [(68.1, v, .3), (68.1, v, 5.9)]) for v in (-.6, 12.3, 23)]; box(m, 56.6, 67.9, -10.2, 36.7, 6.1, 6.55, 'white', back=True); top(m, 57., 67.5, -9.8, 36.3, 6.56)
    for v in (9.2, 19.0): transformer(m, v)                                    # behind a green mesh fence, a concrete wall between them (photos 013, 139)
    box(m, 73.2, 76.6, 14.05, 14.35, G, .1, 'concrete', .02, back=True)
    F = 77.6; V = np.arange(2.2, 29.01, .13); [bar(m, (F, v, G), (F, v, G + 2.1), (.006, 0, 0), (0, .006, 0), 'green') for v in V]; [bar(m, (F, 2.2, z), (F, 29, z), (.012, 0, 0), (0, 0, .018), 'green', caps=True) for z in (G + .15, G + 1.1, G + 2.05)]; [box(m, F - .04, F + .04, v - .04, v + .04, G, G + 2.3, 'green', back=True) for v in np.arange(2.2, 29.1, 2.68)]
def transformer(m, v):
    """Grey oil transformer: tank, cooling ribs, round oil tank on its bracket, tall dark ribbed insulators and the wires between them."""
    P_ = 'greypaint'; k0 = len(m.v); z0 = G + .55; z1 = G + 3.0
    box(m, 72.9, 76.6, v - 2.8, v + 2.8, G - .05, G + .3, 'concrete', .03, back=True); [box(m, u - .1, u + .1, v - 2.6, v + 2.6, G + .3, z0, 'iron', back=True) for u in (73.6, 75.6)]
    box(m, 73.3, 75.5, v - 2.2, v + 2.2, z0, z1, P_, .08, back=True); box(m, 73.2, 75.6, v - 2.32, v + 2.32, z1, z1 + .14, P_, .02, back=True)
    for y in np.arange(-2.0, 2.01, .2): box(m, 75.7, 76.35, v + y - .03, v + y + .03, z0 + .25, z1 - .45, P_, back=True)          # cooling ribs towards the museum
    for z in (z0 + .35, z1 - .55): tube(m, [(76.0, v - 2.1, z), (76.0, v + 2.1, z)], .09, P_, n=8, caps=True); [tube(m, [(75.4, v + y, z), (76.0, v + y, z)], .08, P_, n=8) for y in (-2, 2)]
    for e in (-1, 1):
        for x in np.arange(73.5, 75.3, .22): box(m, x - .03, x + .03, v + e * 2.32 - .22, v + e * 2.32 + .22, z0 + .3, z1 - .5, P_, back=True)
    c = (v + 2.4, z1 + 1.15); tube(m, [(u, c[0], c[1]) for u in (74.2, 74.25, 75.55, 75.6)], [.5, .66, .66, .5], P_, n=20, caps=True); tube(m, [(75.61, c[0], c[1]), (75.66, c[0], c[1])], .2, 'iron', n=12, caps=True); [bar(m, (74.6, v + 2.0, z1), (74.6, c[0], c[1] - .5), (.06, 0, 0), (0, .05, 0), P_) for _ in (0,)]
    top = []
    for u, y, h in ((74.0, -1.8, 1.4), (74.0, -.65, 1.65), (74.0, .5, 1.4), (75.1, -1.4, .9), (75.1, -.2, .9), (75.1, 1.0, .9)):
        prof = [(.14, 0), (.11, .12)]; [prof.extend([(.17, a), (.085, a + .07)]) for a in np.arange(.14, h, .14)]; prof += [(.07, h + .12), (.03, h + .2)]; lathe(m, prof, (u, v + y, z1 + .14), 'iron', n=10); top.append((u, v + y, z1 + .14 + h + .2))
    for p, q in zip(top[:3], top[3:]): tube(m, [p, ((p[0] + q[0]) / 2, p[1], p[2] + .25), q], .022, 'steel', n=5)
    tube(m, [top[0], top[1], top[2]], .022, 'steel', n=5); [tube(m, [p, (p[0] - 1.6, p[1], p[2] + .5)], .015, 'iron', n=4) for p in top[:3]]
    [box(m, 75.52, 75.56, v + y - .2, v + y + .2, z0 + .1, z0 + .35, 'white', back=True) for y in (-.9, .9)]          # plates with their numbers left blank
    m.t[k0:] = [tuple(a * b for a, b in zip(c, (.80, .84, .76))) for c in m.t[k0:]]          # an olive grey, not the white-blue of the station's steelwork
def eastwall(s, rows, E, n):
    """East wall of the wing: window pairs, three recessed balconies under white lintels; the ground floor is the back of the open bays (photos 013, 139)."""
    for c in E:
        d, w = S.EPAIR[c]
        for y in (c - d, c + d): window(s, y, w, 3.0, 4.9, wide=d - w / 2 + .01); window(s, y, w, 0., 1.9, False, False, True)
        flat(s, .05, c - d - w / 2 - .2, c + d + w / 2 + .2, 1.9, 2.18, 'white')
    links(s, 0, n, 4.25, [(c + e * S.EPAIR[c][0], S.EPAIR[c][1]) for c in E for e in (-1, 1)]); band(s, 0, n, 6.15, .45, .22)
    for a, b in ((13.3, 16.8), (22.6, 25.9), (29.9, 33.4)):
        p = [(b, .45), (b, 2.75), (a, 2.75), (a, .45)]; s.holes.append(p); ring(s, p, -1.1, 0, 'brick', (.6, .6, .6)); pane(s, p, [], -1.1, 'brick', (.45, .45, .45))
        for y in (a + (b - a) * .28, a + (b - a) * .72): glazing(s, y, 1.0, .5, 2.35, 2.35, -1.06, False)
        box(s, 0, .34, a - .2, b + .2, 2.75, 2.98, 'white', .02); [box(s, 0, .26, y - .09, y + .09, 2.3, 2.75, 'white', .02) for y in (a + .02, b - .02)]; box(s, -.04, .0, a, b, 1.42, 1.47, 'iron', back=True)
S.eastwall = eastwall
def east(m):
    """The side towards the museum (photos 013, 139): a projecting storey by the river, the long terrace with its white edge over deep open bays, a flat cornice, downpipes."""
    X = 68.
    box(m, X, X + .95, -8.8, 1.8, .24, .5, 'white', .02, back=True); handrail(m, [(72.45, -8.7, .25), (72.45, 1.7, .25), (X + 1., 1.7, .25)], 1., 1.5, 'sash')
    for a, b in ((1.8, 15.4), (19.4, 29.3)): box(m, 71.3, 71.8, a, b, -.3, .42, 'white', .03, back=True); box(m, 71.3, 71.9, a, b, .42, .55, 'white', .02, back=True)
    for a, b in ((1.8, 14.2), (15.0, 23.6), (24.4, 28.2)): box(m, 71.3, 71.55, a, b, -2.05, -1.8, 'white', .015, back=True)          # lintels of the open bays
    m.add([(X, 1.8, -1.86), (71.5, 1.8, -1.86), (71.5, 29, -1.86), (X, 29, -1.86)], [[3, 2, 1, 0]], 'dark')
    quad = lambda u, a, b, z0, z1, mat, t=(1, 1, 1): m.add([(u, a, z0), (u, b, z0), (u, b, z1), (u, a, z1)], [[0, 1, 2, 3]], mat, tint=t)
    quad(X + .03, 1.8, 8.0, G, -1.86, 'panel', (.8, .8, .78)); quad(X + .03, 8.0, 29.0, G, -1.86, 'dark')
    for v in (3.3, 5.0): tube(m, [(X, v, -3.0), (X + .5, v, -3.0)], .62, 'steel', n=18, caps=True); tube(m, [(X + .5, v, -3.0), (X + .53, v, -3.0)], .46, 'iron', n=18, caps=True)          # two fans
    r = np.random.default_rng(13)
    for v in (2.6, 4.2, 12.4, 16.2, 17.6, 21.8, 25.0, 26.4): h = r.uniform(.6, 2.1); box(m, X + .1, X + r.uniform(.6, 1.3), v, v + r.uniform(.6, 1.1), G, G + h, 'greypaint' if v < 20 else 'panel', .03, back=True)
    for z in np.arange(G + .9, -2.2, .7): box(m, X + .05, X + .6, 24.6, 27.9, z, z + .05, 'steel', back=True)
    ladder(m, (70.9, 13.6, G), -1.9 - G, (0, 1), .5); [pipe(m, [(X + .2, v, -2.3), (X + .2, 29, -2.3)], .06, 'steel') for v in (9.,)]
    quad(73.08, 31.0, 35.0, G, -4.1, 'dark')          # the pavilion's shutter stands half open
    box(m, 67.6, 68.35, -10.5, 36.95, 6.3, 6.62, 'white', .03, back=True)          # flat cornice
    for y in (2.5, 6.5): box(m, X, X + .14, y - 10.55, y - 10.05, 4.6, 6.35, 'white', .015, back=True); box(m, X - .3, X + .42, y - 10.75, y - 9.85, 6.62, 6.8, 'white', .02, back=True); box(m, X - .2, X + .3, y - 10.6, y - 10.0, 6.8, 7.1, 'white', .02, back=True)
    for y in (17.0, 21.6, 34.0, 39.0): box(m, X - .1, X + .25, y - 10.8, y - 9.8, 6.62, 6.95, 'white', .02, back=True); box(m, X + .25, X + .27, y - 10.6, y - 10.0, 6.7, 6.87, 'dark', back=True)
    for v, z in ((-9.6, 6.1), (-7.3, 6.1), (-3.3, 6.1), (7.3, 6.1), (28.7, 6.1), (35.9, 6.1)): pipe(m, [(X + .22, v, z), (X + .22, v, .3 if -8.8 < v < 29 else G)], .075, 'white'); box(m, X, X + .34, v - .13, v + .13, z - .22, z, 'white', back=True)
def substation(m):
    global BLIND
    BLIND = .2; S.substation(m); east(m); BLIND = 0.
def strut(s, p, q, w=.12, o=.07, mat=P_): p, q = np.array(p, float), np.array(q, float); d = unit(q - p); bar(s, (o / 2, *p), (o / 2, *q), np.array([0, -d[1], d[0]]) * w / 2, (o / 2, 0, 0), mat)
def rivets(s, o, P, r=.021): [s.add([(o, y - r, z - r), (o, y + r, z - r), (o, y + r, z + r), (o, y - r, z + r), (o + r, y, z)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], P_) for y, z in P]
def beam(s, y0, y1, z0, z1, o=.07, e=.22):
    """Riveted flat steel, upright or lying; e: distance of the rivets, 0 for none."""
    box(s, 0, o, y0, y1, z0, z1, P_, .008); up = z1 - z0 > y1 - y0; a, b, c, d = (z0, z1, y0, y1) if up else (y0, y1, z0, z1)
    if e: rivets(s, o, [((k, t) if up else (t, k)) for t in np.arange(a + .08, b - .04, e) for k in (c + .04, d - .04)])
def casement(s, c, w, z0, z1, n=6):
    """One row of upright panes in a steel frame, a small vent in the middle (photos 205, 214)."""
    p = [(c + w / 2, z0), (c + w / 2, z1), (c - w / 2, z1), (c - w / 2, z0)]; s.holes.append(p); ring(s, p, -.1, 0, P_); g = RN.uniform(.8, 1.4); pane(s, p, [], -.1, 'glass', (g, g, g)); [box(s, 0, .045, *r, P_) for r in ((c - w / 2 - .06, c + w / 2 + .06, z1, z1 + .07), (c - w / 2 - .06, c + w / 2 + .06, z0 - .07, z0), (c - w / 2 - .06, c - w / 2, z0, z1), (c + w / 2, c + w / 2 + .06, z0, z1))]
    [vbar(s, c - w / 2 + w * i / n, z0, z1, -.04, .034, .06, P_) for i in range(1, n)]; h = z1 - z0; k = w / n; [box(s, -.1, -.02, *r, P_) for r in ((c - k - .03, c + k + .03, z0 + .5 * h, z0 + .5 * h + .06), (c - k - .03, c + k + .03, z0 + .82 * h, z0 + .82 * h + .05), (c - k - .03, c - k + .03, z0 + .5 * h, z1), (c + k - .03, c + k + .03, z0 + .5 * h, z1))]
def tin(m, u0, u1, v0, v1, ze, zr, south=False, o=.36):
    """Corrugated sheet gable roof with its underside, ridge cap, gutters and a downpipe. The ridge runs along u, or along v (south)."""
    a0, a1, c0, c1 = (v0, v1, u0, u1) if south else (u0, u1, v0, v1); r = (c0 + c1) / 2; k = (zr - ze) / (r - c0); A = np.arange(a0 - o, a1 + o + .01, .085); w = .02 * (-1.) ** np.arange(len(A)); P = lambda a, c, z: (c, a, z) if south else (a, c, z)
    for c in (c0 - o, c1 + o):
        for d in (.07, .04): grid(m, [[P(a, x, z + d + q) for a, q in zip(A, w)] for x, z in ((c, ze - k * o), (r, zr))], 'corrugated', flip=(c > r) ^ south ^ (d < .05))
        tube(m, [P(a0 - o, c, ze - k * o - .02), P(a1 + o, c, ze - k * o - .02)], .07, P_, n=8, caps=True)
        e = c0 - .07 if c < r else c1 + .07; tube(m, [P(a0 + .12, c, ze - k * o - .05), P(a0 + .12, c, ze - k * o - .16), P(a0 + .12, e, ze - .55), P(a0 + .12, e, G + .1)], .05, P_, n=8)
        [tube(m, [P(a, c, ze - k * o + .02), P(a, r, zr + .02)], .035, P_, n=4) for a in (a0 - o + .06, a1 + o - .06)]
    tube(m, [P(a0 - o, r, zr + .07), P(a1 + o, r, zr + .07)], .09, 'corrugated', n=8, caps=True)
def duct(s, y, w, Q, see=()):
    """Sheet metal duct in front of a wall, in pieces with a flange at every joint: Q = [(z, front, back)...] from top to bottom. see: heights between which it is glazed and shows its buckets (photos 205, 214)."""
    a, b = y - w / 2, y + w / 2
    for (z0, f0, b0), (z1, f1, b1) in zip(Q, Q[1:]):
        if see and see[0] >= z0 > z1 >= see[1]:
            s.add([(b1 + .04, a, z1), (b1 + .04, b, z1), (b0 + .04, b, z0), (b0 + .04, a, z0)], [[0, 1, 2, 3]], 'dark'); [box(s, o, o + .055, q, q + .055, z1, z0, P_, back=True) for o in (b1, f1 - .055) for q in (a, b - .055)]; [box(s, .3, .34, q, q + .03, z1, z0, 'iron', back=True) for q in (a + .2, b - .23)]
            for z in (z1 + .1, z1 + .1 + (z0 - z1) / 2): run(s, [(.2, z), (f1 - .34, z), (f1 - .1, z + .3), (f1 - .12, z + .36), (.2, z + .42), (.2, z)], a + .14, b - .14, 'steel', step=2.)
        else: V = [(o, q, z) for z, f, k in ((z1, f1, b1), (z0, f0, b0)) for o, q in ((k, a), (f, a), (f, b), (k, b))]; s.add(V, [[1, 2, 6, 5], [0, 1, 5, 4], [2, 3, 7, 6], [3, 0, 4, 7]], P_)
        if f1 > .1: box(s, max(b1 - .02, .0), f1 + .03, a - .03, b + .03, z1 - .025, z1 + .025, P_, back=True, tint=(.72, .72, .72))
        w < 1.02 and f0 > .2 and rivets(s, (f0 + f1) / 2, [(q, z1 + (z0 - z1) * t) for q in (a + .035, b - .035) for t in (.5,)], .015)
def base(m, u0, u1, v0, v1, z1, w=.3):
    for u in (u0, u1 - w): [(box(m, u, u + w, v, v + w, G + .06, z1, P_, back=True), box(m, u - .12, u + w + .12, v - .12, v + w + .12, G - .02, G + .06, 'concrete', back=True)) for v in (v0, v1 - w)]
def coal(m):
    """The coal tower: brick panels in riveted steel, two rows of windows, a black void with V braces under it, a bucket lift in a glazed duct in front (photos 180, 183, 201, 205, 214)."""
    u0, u1, v0, v1, zb, ze, zr = S.COAL; zg = zb - .97
    def face(s, n, k):
        w = n / 2 - 1.36
        if k: [casement(s, n / 2 + e * (w / 2 + .12), w, a, b) for a, b in ((8.98, 10.25), (5.6, 6.88)) for e in (-1, 1) if k == 'w' or a > 7 or e > 0]
        [beam(s, 0, n, z - h, z + h, .075, .3) for z, h in ((8., .08), (4.55, .1), (ze - .08, .08))]; [box(s, 0, .05, 0, n, z - .045, z + .045, P_) for z in (2.7, 1.23, .12, -.65, -1.26)]
        k and [box(s, 0, .055, y - .04, y + .04, 4.65, ze - .16, P_) for y in (1.2, n - 1.2)]; beam(s, n / 2 - .09, n / 2 + .09, zb, ze if k != 'w' else zr - .1, .09, .3); [beam(s, a, a + .19, zg - .02, ze, .085, .17) for a in (-.06, n - .13)]
        box(s, -.2, .04, 0, n, zg, zb, P_); [box(s, -.2, .15, .13, n - .13, a, b, P_) for a, b in ((zb - .07, zb), (zg, zg + .07))]; [box(s, .04, .12, y - .02, y + .02, zg + .07, zb - .07, P_) for y in np.linspace(.13, n - .13, 7)[1:-1]]; rivets(s, .04, [(y, z) for y in np.arange(.22, n - .15, .16) for z in (zg + .13, zb - .13)])
        if k == 'w':                                                          # open lattice in front of the gable
            h = lambda y: ze + (zr - ze) * (1 - abs(y / (n / 2) - 1)) - .12; [(strut(s, (n / 2, ze), (n / 2 + e * n * .24, h(n * .26)), .07), strut(s, (n / 2 + e * n * .24, ze), (n / 2 + e * n * .24, h(n * .26)), .07), strut(s, (n / 2 + e * n / 2, ze - .1), (n / 2, zr - .12), .09)) for e in (-1, 1)]
        if k == 's': box(s, 0, .03, 1.24, 3.1, 4.65, 7.92, P_); [box(s, .03, .045, *r, P_) for r in ((1.24, 3.1, 6.98, 7.02), (1.62, 1.65, 4.65, 7.), (2.75, 2.78, 7., 7.92))]
        if k:
            for e in (0, 1): f = lambda y: n - y if e else y; strut(s, (f(n / 2 - .12), zg), (f(.3), G + .25), .15, .13); strut(s, (f(.32), zg - .08), (f((n / 2 + .18) / 2), (zg + G + .25) / 2), .12, .11); s.add([(.1, f(.3), zg), (.1, f(.75), zg), (.1, f(.3), zg - .45)], [[0, 2, 1] if not e else [0, 1, 2]], P_)
            s.add([(.13, n / 2 - .45, zg), (.13, n / 2 - .2, zg - .4), (.13, n / 2 + .2, zg - .4), (.13, n / 2 + .45, zg)], [[0, 1, 2, 3]], P_); rivets(s, .13, [(n / 2 + y, zg - z) for y, z in ((-.22, .1), (-.08, .1), (.08, .1), (.22, .1), (-.12, .28), (.12, .28))])
    n = v1 - v0; [wall(m, a, b, zb, ze, lambda s, q, k=k: face(s, q, k), 'brick2', [(n, ze), (n / 2, zr), (0, ze)] if t else None) for a, b, k, t in (((u0, v0), (u1, v0), 's', 0), ((u1, v0), (u1, v1), '', 1), ((u1, v1), (u0, v1), '', 0), ((u0, v1), (u0, v0), 'w', 1))]
    tin(m, u0, u1, v0, v1, ze, zr); base(m, u0, u1, v0, v1, zg); a, b = u1 - .4, v1 - .4; m.add([(u0, b, G), (a, b, G), (a, b, zg + .02), (u0, b, zg + .02), (a, v0, G), (a, v0, zg + .02), (u0, v0, zg + .02)], [[0, 1, 2, 3], [1, 4, 5, 2], [6, 3, 2, 5]], 'dark'); m.add([(u1 - .05, v0, G), (u1 - .05, v1 - .05, G), (u0, v1 - .05, G), (u1 - .05, v0, zg), (u1 - .05, v1 - .05, zg), (u0, v1 - .05, zg)], [[0, 1, 4, 3], [1, 2, 5, 4]], 'lime_')
    for u in (-10.9, -8.2): loft(m, u, 9.6, [(.3, -4.9), (.34, -4.6), (1.5, zg)], 0, 4, .5, 'iron'); [box(m, u + e - .05, u + e + .05, 8.5, 8.6, G, zg, 'iron', back=True) for e in (-1.1, 1.1)]; box(m, u - 1.1, u + 1.1, 8.45, 8.6, -4.6, -4.45, 'iron', back=True)          # hoppers in the dark
    s = Mesh(); duct(s, 2.32, 1., [(7.05, 0, 0), (6.35, .30, 0), (5.6, .60, 0), (4.8, .84, 0), (4., .96, 0), (3.3, .98, 0), (1.9, .98, 0), (.5, .98, 0), (-.9, .98, 0), (-1.75, .98, .16), (-2.75, .98, .16), (-3.7, 1.0, .16), (-4.6, 1.12, .2), (-5.45, 1.36, .4), (G, 1.78, .75)], (3.3, -.9)); tube(s, [(.2, 3.15, 1.6), (.2, 3.15, -1.7)], .07, P_, n=8, caps=True); tube(s, [(.05, 3.2, 6.7), (.45, 3.2, 6.7)], .06, P_, n=6, caps=True); stand(m, s, (u0, v0), (u1, v0))
    box(m, u1, -1.85, v0, v0 + .22, zg, zb, P_, back=True); [box(m, u1 + .08, -1.85, v0 - .1, v0 + .22, a, b, P_, back=True) for a, b in ((zb - .07, zb), (zg, zg + .07))]; box(m, u1, -1.85, v0 + .22, v1, zb - .12, zb + .012, 'steel', back=True); handrail(m, [(u1 + .1, v0 + .1, zb), (-1.9, v0 + .1, zb)]); s = Mesh(); s.holes = []; casement(s, 2., 1.6, -.9, .6); pane(s, [(0, zb), (3.8, zb), (3.8, 1.2), (0, 1.2)], s.holes, 0, 'plaster'); stand(m, s, (-5.9, 7.), (-2.1, 7.)); box(m, -5.95, -2.05, 6.85, 11.9, 1.2, 1.35, 'white', back=True); m.add([(-2.1, 7, zb), (-2.1, 11.8, zb), (-2.1, 11.8, 1.2), (-2.1, 7, 1.2), (-5.9, 7, zb), (-5.9, 11.8, zb), (-5.9, 11.8, 1.2), (-5.9, 7, 1.2)], [[0, 1, 2, 3], [5, 4, 7, 6], [1, 5, 6, 2]], 'plaster')          # the girder runs on to the hall and carries a white cabin (photos 180, 205)
    box(m, -11.95, S.E - .05, v1 - .04, 13.9, G, -2.75, 'lime_', back=True); box(m, -12.1, S.E - .05, v1 - .04, 13.9, -2.75, -2.6, 'lime_', .02, back=True); box(m, -11.95, S.E - .05, v1 - .04, 13.9, -2.6, -1.62, 'brick', back=True); box(m, -12.45, S.E - .05, v1 - .02, 13.9, -1.62, -1.48, 'white', .02, back=True)          # what closes the gap to the tall hall
    z = -.95; box(m, -13.95, -12.2, v1 - .3, 13.75, z - .1, z, 'steel', back=True); [box(m, -13.95, -12.62, v, v + .1, z - .25, z - .1, P_, back=True) for v in (v1 - .3, 13.65)]; handrail(m, [(-13.0, v1 - .3, z), (-12.6, v1 - .3, z)]); handrail(m, [(-13.9, v1 - .3, z), (-13.9, 13.7, z), (-12.3, 13.7, z)]); steps(m, (-13.4, v1 - .3 - 5.2, G), (-13.4, v1 - .3, z), .85, 24)
def ticket(m):
    """The tower by the way in: brick in steel, glazed truss at its foot, plaster on two sides, a ladder, and the great leg of the coal conveyor (photos 150, 180, 217)."""
    u0, u1, v0, v1, zb, ze, zr = S.TICKET; zp = -.4
    def face(s, n, k):
        [beam(s, a, a + .2, G + .15, ze, .085, .2) for a in (-.06, n - .14)]; beam(s, .14, n - .14, 3.28, 3.52, .08, .25); box(s, 0, .06, 0, n, ze - .12, ze, P_)
        if k: c, w, a, b = (n / 2, 1.75, 4.55, 5.85) if k == 'w' else (n * .56, 2., 4.45, 5.7); casement(s, c, w, a, b); [box(s, 0, .05, c + e * (w / 2 + .1) - .035, c + e * (w / 2 + .1) + .035, 3.52, ze - .1, P_) for e in (-1, 1)]
        if k == 's':                                                          # ladder with hoops, a wire cage round its foot
            y = n * .56; [tube(s, [(.5, y + e, G + .1), (.5, y + e, 6.2)], .028, P_, n=6) for e in (-.36, .36)]; [tube(s, [(.5, y - .36, z), (.5, y + .36, z)], .014, P_, n=4) for z in np.arange(G + .4, 6.2, .3)]; [tube(s, [(0, y - .36 * e, z), (.85, y - .5 * e, z), (.85, y + .5 * e, z), (0, y + .36 * e, z)], .024, P_, n=5) for z, e in ((-2.4, 1.), (.4, 1.), (3.1, 1.), (4.9, 2.3), (6.2, 1.))]
            f = [(.05, y - .55), (.95, y - .55), (.95, y + .55), (.05, y + .55)]; [tube(s, [(*p, G), (*p, G + 2.4)], .03, P_, n=5) for p in f]; [tube(s, [(*p, z), (*q, z)], .02 if z in (G + .1, G + 2.4) else .007, P_, n=4) for p, q in zip(f, f[1:]) for z in (G + .1, G + 2.4, *np.arange(G + .3, G + 2.3, .2))]; [tube(s, [(*(np.array(p) + (np.array(q) - p) * t), G + .1), (*(np.array(p) + (np.array(q) - p) * t), G + 2.4)], .007, P_, n=3) for p, q in zip(f, f[1:]) for t in np.arange(.1, 1, .1)]
    def foot(s, n):
        z1, z2, e0 = zb - .1, -3.05, .18; pane(s, [(.1, G), (n - .1, G), (n - .1, zb), (.1, zb)], [], -.2, 'glass'); beam(s, .14, n - .14, z1 - .1, z1 + .1, .09, .2); beam(s, .14, n - .14, z2 - .1, z2 + .1, .09, .2); f = lambda y, e: n - y if e else y
        for e in (0, 1): strut(s, (f(e0, e), z1 - .1), (f(n / 2 - .08, e), z2 + .12), .13, .09); strut(s, (f(n * .27, e), (z1 + z2) / 2), (f(e0, e), z2 + .15), .1, .08); strut(s, (f(n * .3, e), z2 - .1), (f(e0, e), z2 - 2.1), .11, .08)
        beam(s, n / 2 - .06, n / 2 + .06, z2 + .1, z1 - .1, .085, .25); k = round(n / .5); [vbar(s, n * i / k, G, z2, -.1, .07 if i in (3, k - 3) else .035, .06, P_) for i in range(1, k)]; [hbar(s, .1, n - .1, z, -.102, .04, .06, P_) for z in np.linspace(G + .1, z2 - .1, 6)]
    n, q = u1 - u0, v1 - v0; g = lambda n: [(n, ze), (n / 2, zr), (0, ze)]; W_, S_, E_, N_ = ((u0, v1), (u0, v0)), ((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1))
    wall(m, *W_, zb, ze, lambda s, n: (face(s, n, 'w'), foot(s, n)), 'brick2'); wall(m, *N_, zb, ze, lambda s, n: (face(s, n, ''), foot(s, n)), 'brick2', g(n)); wall(m, *S_, zp, ze, lambda s, n: face(s, n, 's'), 'brick2', g(n)); wall(m, *E_, zp, ze, lambda s, n: face(s, n, ''), 'brick2'); [wall(m, *a, G, zp, None, 'plaster') for a in (S_, E_)]; m.add([(u0, v0, zb), (u1, v0, zb), (u1, v1, zb), (u0, v1, zb)], [[3, 2, 1, 0]], 'dark')
    tin(m, u0, u1, v0, v1, ze, zr, True); [box(m, u - .3, u + .3, v - .3, v + .3, G - .05, G + .15, 'concrete', .02, back=True) for u, v in ((u0 + .02, v1 - .02), (u0 + .02, v0 + .02), (u1 - .02, v0 + .02), (u1 - .02, v1 - .02))]
    a, b = np.array([u0 - .1, v1 + 4.2, -5.75]), np.array([u0 + .3, v1 + .45, 3.7]); d = unit(b - a); x = unit(np.cross(d, (1, 0, 0))); [bar(m, a + (e, 0, 0), b + (e, 0, 0), (.025, 0, 0), x * .17, P_, caps=True) for e in (-.27, .27)]; bar(m, a, b, (.25, 0, 0), x * .03, P_, caps=True); [bar(m, a + (b - a) * t - (.3, 0, 0), a + (b - a) * t + (.3, 0, 0), d * .05, x * .19, P_, caps=True) for t in np.linspace(.02, .98, 9)]
    A = np.linspace(0, math.pi / 2, 7); tube(m, [b - d * .1, *[(b[0], v1 + .45 - .5 * (1 - math.cos(t)), 3.7 + .5 * math.sin(t)) for t in A[1:]]], .24, P_, n=10, caps=True); c = a + (b - a) * .68; [bar(m, c + (e, 0, 0), (c[0] + e, v1, c[2] - .5), (.03, 0, 0), (0, 0, .06), P_) for e in (-.27, .27)]; box(m, u0 - .5, u0 + .3, a[1] - .3, a[1] + .35, G, -5.55, 'concrete', .03, back=True); ladder(m, (u1 - .8, v1 + .3, G), 9.6, (1, 0), .5); [bar(m, (u1 - .8 + e, v1 + .3, z), (u1 - .8 + e, v1, z), (.02, 0, 0), (0, 0, .02), P_) for z in (-4., -1., 2., 3.1) for e in (-.25, .25)]
def steps(m, a, b, w, n, posts=1.3, rails=(.5, 1.), rail_='rail', dark=.8):
    """Straight flight of steel steps from a up to b with treads the walk can stand on."""
    a, b = np.array(a, float), np.array(b, float); d = unit((b - a) * (1, 1, 0)); s_ = np.cross(UP, d); L_ = np.linalg.norm((b - a)[:2]); h = (b - a)[2] / n; t = unit(b - a); [bar(m, a + s_ * e * w / 2 - UP * .03, b + s_ * e * w / 2 - UP * .03, unit(np.cross(t, s_)) * .13, s_ * .022, P_, caps=True) for e in (-1, 1)]
    for i in range(n): c = a + d * (i + .5) * L_ / n + UP * h * (i + 1); bar(m, c - s_ * (w / 2 - .02) - UP * .02, c + s_ * (w / 2 - .02) - UP * .02, d * (L_ / n / 2 + .005), UP * .02, 'steel', (dark,) * 3, caps=True)
    [handrail(m, [a + s_ * e * w / 2, b + s_ * e * w / 2], step=posts, mat=rail_, rails=rails) for e in (-1, 1)]
def entrance(m):
    """The wide steel stair to the double door: two flights, a landing on one round post, five rails each side (photos 180, 205)."""
    v, w, zt = -.2, 2.2, -3.4; za = G + 7 * .1765; P = [(-10.3, G), (-8.2, za), (-6.75, za), (-3.7, zt)]; R = (.25, .42, .59, .76, .97)
    steps(m, (P[0][0], v, G), (P[1][0], v, za), w, 7, 1.05, R, dark=.42); steps(m, (P[2][0], v, za), (P[3][0], v, zt), w, 10, 1.05, R, dark=.42); box(m, P[1][0], P[2][0], v - w / 2, v + w / 2, za - .05, za, 'steel', back=True, tint=(.42, .42, .42)); [box(m, P[1][0], P[2][0], v + e * w / 2 - .022, v + e * w / 2 + .022, za - .28, za - .001, P_, back=True) for e in (-1, 1)]; [handrail(m, [(P[1][0], v + e * w / 2, za), (P[2][0], v + e * w / 2, za)], step=1.45, rails=R) for e in (-1, 1)]; lathe(m, [(.17, G), (.17, za - .3), (.45, za - .29), (.45, za - .06)], (-7.45, v, 0), 'iron', 16)
def wagon(m, u, v, turn=0.):
    """Tipping wagon: a V-shaped skip on a small frame with four wheels (photos 180, 205)."""
    t = Mesh(); L_ = .62; q = [(-.22, .52), (.22, .52), (.78, 1.12), (.78, 1.2), (-.78, 1.2), (-.78, 1.12)]; i_ = [(-.2, .55), (.2, .55), (.74, 1.19), (-.74, 1.19)]
    for k in (-1, 1): f = [(y, z) for y, z in q]; t.add([(k * (L_ + .14 * (z - .52) / .68), y, z) for y, z in f], [list(range(6)) if k > 0 else list(range(6))[::-1]], P_); t.add([(k * (L_ - .03 + .14 * (z - .52) / .68), y, z) for y, z in i_], [[3, 2, 1, 0] if k > 0 else [0, 1, 2, 3]], P_, tint=(.6, .6, .6))
    X = lambda z: L_ + .14 * (z - .52) / .68; t.add([(k * X(z), y, z) for y, z in q for k in (-1, 1)], [[2 * i, 2 * j, 2 * j + 1, 2 * i + 1][::-1] for i, j in ((0, 1), (1, 2), (2, 3), (4, 5), (5, 0))], P_); t.add([(k * (X(z) - .03), y, z) for y, z in i_ for k in (-1, 1)], [[2 * i, 2 * j, 2 * j + 1, 2 * i + 1] for i, j in ((0, 1), (1, 2), (3, 0))], P_, tint=(.6, .6, .6)); [tube(t, [(-X(1.2), y, 1.2), (X(1.2), y, 1.2)], .03, P_, n=6, caps=True) for y in (-.78, .78)]; [tube(t, [(k * X(1.2), -.78, 1.2), (k * X(1.2), .78, 1.2)], .03, P_, n=6) for k in (-1, 1)]
    [box(t, -.8, .8, y - .035, y + .035, .24, .34, P_, back=True) for y in (-.28, .28)]; [box(t, x - .04, x + .04, -.32, .32, .3, .5, P_, back=True) for x in (-.6, .6)]; [tube(t, [(x, y - .04, .16), (x, y + .04, .16)], .16, 'iron', n=12, caps=True) for x in (-.42, .42) for y in (-.3, .3)]; [t.add([(k * .72, -.3, .34), (k * .72, .3, .34), (k * .72, 0, .8)], [[0, 1, 2], [2, 1, 0]], P_) for k in (-1, 1)]
    c, d = math.cos(turn), math.sin(turn); t.v = [(u + x * c - y * d, v + x * d + y * c, G + .02 + z) for x, y, z in t.v]; m.join(t)
def conveyor(m, lo, hi, w=.62, r=.85, at=.5):
    """Coal conveyor on two spoked wheels: belt, side channels with rollers, head box, motor, stays (photos 201, 214)."""
    a, b = np.array(lo, float), np.array(hi, float); d = unit(b - a); s_ = unit(np.cross(UP, d)); n = np.cross(d, s_); n = n if n[2] > 0 else -n; L_ = np.linalg.norm(b - a); q = lambda t, x=0., h=0.: a + d * t + s_ * x + n * h; k = w / 2
    [bar(m, q(.1, e * k), q(L_, e * k), n * .1, s_ * .025, P_, caps=True) for e in (-1, 1)]; bar(m, q(0, 0, .1), q(L_ - .1, 0, .1), s_ * (k - .05), n * .02, 'iron', caps=True); bar(m, q(.2, 0, -.13), q(L_ - .1, 0, -.13), s_ * (k - .07), n * .012, 'iron', caps=True); [tube(m, [q(t, -k - .06), q(t, k + .06)], .11, 'iron', n=10, caps=True) for t in (.02, L_)]
    for t in np.arange(.7, L_ - .5, 1.05): [tube(m, [q(t, e * (k + .02), .13), q(t, e * (k + .14), .15)], .055, P_, n=8, caps=True) for e in (-1, 1)]; bar(m, q(t, -k, -.09), q(t, k, -.09), d * .03, n * .025, P_)
    [bar(m, q(L_ - 1.25, e * (k + .06), .08), q(L_ + .16, e * (k + .06), .02), n * .2, s_ * .02, P_, caps=True) for e in (-1, 1)]; bar(m, q(L_ - 1.2, 0, .27), q(L_ + .1, 0, .22), s_ * (k + .06), n * .015, P_, caps=True); bar(m, q(L_ * at + .8, k + .1, -.1), q(L_ * at + 1.35, k + .1, -.1), n * .2, s_ * .09, P_, caps=True); tube(m, [q(L_ * at - .6, -.2, -.34), q(L_ * at - .6, .2, -.34)], .17, P_, n=12, caps=True)
    c = q(L_ * at); hub = np.array([c[0], c[1], G + r + .01]); [wheel(m, hub + s_ * e * (k + .28), r, s_) for e in (-1, 1)]; tube(m, [hub - s_ * (k + .36), hub + s_ * (k + .36)], .04, P_, n=8, caps=True)
    for e in (-1, 1): h = hub + s_ * e * k; [bar(m, h, q(t, e * k, -.08), d * .035, s_ * .02, P_) for t in (L_ * at - .9, L_ * at + .1, L_ * at + 1.6)]; bar(m, h, q(L_ * .1, e * k, -.1), n * .025, s_ * .02, P_)
def house(m):
    """Small house by the gate: pale painted brick, smooth white arches and bands, a grille on the low windows, dark weathered roof with a white gutter (photos 012, 165, 218)."""
    u0, u1, v0, v1 = -4.2, 5, -27.8, -20.5
    def f(s, n):
        C = (n * .28, n * .72) if n > 8 else (n / 2,); w = 1.3
        for z0, z1 in ((-1.9, 1.2), (-5.4, -3.1)):
            zs = z1 - .28; e = [0, *[t for c in C for t in (c - w / 2 - .2, c + w / 2 + .2)], n]; [box(s, 0, .035, a, b, zs - .2, zs - .04, 'white') for a, b in zip(e[::2], e[1::2])]
            for c in C:
                p = segment(c, w, z0, z1, .28); s.holes.append(p); ring(s, p, -.2, 0, 'white'); pane(s, p, [], -.2, 'glass'); zb = z0 + (z1 - z0) * RN.uniform(.3, .62); pane(s, segment(c, w - .06, zb, z1 - .03, .27), [], -.19, 'lamp', tint=(.82, .85, .86)); [vbar(s, y, z0, z1 - (.1 if y == c else .22), -.15, .075, .045, 'lamp') for y in (c - w / 2 + .035, c, c + w / 2 - .035)]; [hbar(s, c - w / 2, c + w / 2, z, -.155, .075, .04, 'lamp') for z in (z0 + .04, z0 + (z1 - z0) * .36, zs - .12)]
                a, b = (np.array(segment(c, w, z0, z1, .28, g)[1:-1]) for g in (0., .2)); [prism(s, [tuple(q) for q in (a[i], b[i], b[i + 1], a[i + 1])], 0, .07, 'white') for i in range(8)]
                [box(s, 0, .06, *sorted((c + e * w / 2, c + e * (w / 2 + .2))), z0, zs + .06, 'white') for e in (-1, 1)]; box(s, -.2, .14, c - w / 2 - .22, c + w / 2 + .22, z0 - .17, z0 + .012, 'white', .02)
                if z0 < -4: [vbar(s, y, z0 + .06, zs, .11, .022, .022, 'iron') for y in np.linspace(c - w / 2 + .09, c + w / 2 - .09, 7)]; [hbar(s, c - w / 2 - .02, c + w / 2 + .02, z, .12, .03, .03, 'iron') for z in np.linspace(z0 + .14, zs - .06, 4)]
        box(s, 0, .08, 0, n, G - .3, G + .45, 'white', .02); box(s, 0, .06, 0, n, 1.86, 2.1, 'white', .015)
    for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))): wall(m, a, b, G - .3, 2.2, f, 'painted')
    box(m, u0 - .32, u1 + .32, v0 - .32, v1 + .32, 2.08, 2.2, 'white', back=True); E = [(u0 - .37, v0 - .37), (u1 + .37, v0 - .37), (u1 + .37, v1 + .37), (u0 - .37, v1 + .37)]; T = [(u0 + 3.2, -24.15), (u1 - 3.2, -24.15)]; m.add([*[(*p, 2.24) for p in E], *[(*p, 4.05) for p in T]], [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]], 'tile', tint=(.40, .36, .34)); [tube(m, [(*E[i], 2.27), (*T[j], 4.08)], .09, 'tile', n=6, tint=(.62, .55, .5)) for i, j in ((0, 0), (1, 1), (2, 1), (3, 0))]; tube(m, [(*T[0], 4.09), (*T[1], 4.09)], .09, 'tile', n=6, tint=(.62, .55, .5)); [tube(m, [(*a, 2.2), (*b, 2.2)], .075, 'lamp', n=8, caps=True) for a, b in zip(E, E[1:] + E[:1])]; [pipe(m, [(u, v0 - .5, 2.15), (u, v0 - .07, 1.7), (u, v0 - .07, G)], .05, 'lamp') for u in (u1 - .15,)]
def tank(m):
    c = (-74, -17.5, 0); lathe(m, [(15.1, G - .3), (15.1, .72), (15.15, .75), (15.15, 1.), (14.55, 1.), (14.55, -6.35), (.1, -6.35)], c, 'metal_', 96); lathe(m, [(11.2, -6.4), (11.2, 9.8), (11.28, 9.85), (11.28, 9.95), (11.1, 9.97), (.1, 11.2)], c, 'metal_', 80)
    for r, Z in ((15.105, np.arange(-4.4, .5, 1.85)), (11.205, np.arange(-4.4, 9.6, 1.85))):
        for z in Z: lathe(m, [(r - .01, -.012), (r + .012, 0), (r - .01, .012)], (c[0], c[1], z), 'metal_', 64)
    [bar(m, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z), (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z + 1.85), (-.02 * math.sin(a), .02 * math.cos(a), 0), (.012 * math.cos(a), .012 * math.sin(a), 0), 'metal_') for r, z0, k in ((15.1, -4.4, 2), (15.1, -6.25, 1), (11.2, .8, 5)) for l in range(k) for z in (z0 + 1.85 * l,) for a in (np.arange(15) + l % 2 * .5) * math.tau / 15 if z + 1.85 < 10]          # upright seams of the steel plates
    A = np.linspace(0, math.tau, 65); p = np.c_[c[0] + 11.15 * np.cos(A), c[1] + 11.15 * np.sin(A), np.full(65, 9.95)]; handrail(m, p, 1.05, 2.2)
    for i in range(46):                                                        # stair winding up the drum
        a = -.9 + i * .048; z = -6.2 + .35 * i; d = np.array([math.cos(a), math.sin(a), 0]); q = np.array([c[0], c[1], z]); bar(m, q + d * 11.22, q + d * 12.1, np.cross(UP, d) * .14, UP * .015, 'steel', caps=True); i % 4 == 0 and tube(m, [q + d * 12.08, q + d * 12.08 + UP], .018, 'steel', n=5)
    a = -.9 + np.arange(46) * .048; R = np.c_[c[0] + 12.08 * np.cos(a), c[1] + 12.08 * np.sin(a), -5.2 + .35 * np.arange(46)]; tube(m, R, .022, 'steel', n=5); tube(m, R - (0, 0, 1.05), .03, 'steel', n=5)
def stairtower(m):
    """White steel stair tower in the middle of the platform at the end of the western jetty (its deck is Q.JETTIES[1], -4.88): five storeys of open boxes, each turned a little (photos 012, 149)."""
    H = 2.42; W_ = 'steelwhite'
    for u, v, side in ((-102.2, -86.2, 0), (-99., -85.8, 1)):
        for l, turn in enumerate((.05, -.10, .12, -.04, .16) if side else (-.06, .10, -.12, .08, -.03)):
            z = -4.9 + H * l; c, d = math.cos(turn), math.sin(turn); P = lambda x, y, h: np.array([u + x * c - y * d, v + x * d + y * c, z + h]); X, Y = np.array([c, d, 0]), np.array([-d, c, 0]); k = 1.25; e = .055
            for x in (-k, k):
                for y in (-k, k): bar(m, P(x, y, .02), P(x, y, H), X * e, Y * e, W_)
            for h in (.06, H - .06): [bar(m, P(-k, y, h), P(k, y, h), Y * e, UP * e, W_, caps=True) for y in (-k, k)]; [bar(m, P(x, -k, h), P(x, k, h), X * e, UP * e, W_, caps=True) for x in (-k, k)]
            if side: [bar(m, P(x, y, .1), P(x, y, H - .1), X * .03, Y * .03, W_) for x in (-.75, -.25, .25, .75) for y in (-k, k)]; [bar(m, P(x, y, .1), P(x, y, H - .1), X * .03, Y * .03, W_) for y in (-.6, .1, .7) for x in (-k, k)]; bar(m, P(-k, 0, .04), P(k, 0, .04), Y * k, UP * .03, W_, caps=True)
            else: [bar(m, P(-1.15, y, h), P(1.15, y, h), Y * .14, UP * .025, W_, caps=True) for i in range(11) for h, y in ((H * (i + 1) / 11, (-1.) ** l * (-1. + .2 * i)),)]; [bar(m, P(x, (-1.) ** l * -1.1, .9), P(x, (-1.) ** l * 1.1, .9 + H * .9), Y * .03, UP * .03, W_) for x in (-1.2, 1.2) if l < 4]
def yard(m):
    coal(m); ticket(m); house(m); tank(m); stairtower(m); wagon(m, -9.7, -7.3, 1.45); wagon(m, -5.2, 2.4, .1)
    conveyor(m, (-35., 7.2, G + .2), (-25.5, 8.6, -3.35)); conveyor(m, (-22.6, 5.2, G + .2), (-24.6, 10.2, -4.35), .7, .62, .62)          # photos 201, 214
    shed(m)
def shed(m):
    """The white shed beside the gate with the ticket window: tiled gable roof, a screen wall towards the square, an air conditioner on the gable (photos 165, 186)."""
    u0, u1 = -18.8, -15.8; u = (u0 + u1) / 2; v0 = fence_(u) + 1.3; v1 = v0 + 6.; ze = G + 2.75; zr = G + 3.85
    box(m, u0, u1, v0, v1, G, ze, 'white', .02, back=True); box(m, u0 - .04, u1 + .04, v0 - .04, v1 + .04, G - .05, G + .22, 'concrete', .02, back=True)
    t = Mesh(); L_, w = v1 - v0 + .6, (u1 - u0) / 2 + .35; gable(t, -L_ / 2, L_ / 2, -w, w, ze - .06, zr, c='tileorange'); t.v = [(u - y, (v0 + v1) / 2 + x, z) for x, y, z in t.v]; m.join(t)          # ridge along v
    for v, o in ((v0, -1), (v1, 1)): m.add([(u0, v, ze), (u1, v, ze), (u, v, zr - .14)], [[0, 1, 2][::-o]], 'white')
    for x in (u0 - .33, u1 + .33): tube(m, [(x, v0 - .3, ze - .08), (x, v1 + .3, ze - .08)], .05, 'greypaint', n=8, caps=True)          # gutters
    pipe(m, [(u1 + .33, v1 - .1, ze - .08), (u1 + .04, v1 - .1, ze - .45), (u1 + .04, v1 - .1, G)], .04, 'greypaint')
    s = Mesh(); s.mat = 'white'; x0 = u0 - .28; box(m, x0, x0 + .16, v0 - 1., v1 + .1, G - .05, G + 2.45, 'white', .015, back=True); box(m, x0 - .03, x0 + .19, v0 - 1.02, v1 + .12, G + 2.45, G + 2.52, 'greystone', .01, back=True)          # screen wall to the fence
    box(m, u - .8, u + .8, v0 - .03, v0, G + 1.0, G + 2.1, 'sash', back=True); [box(m, u + x - .36, u + x + .36, v0 - .037, v0 - .02, G + 1.06, G + 2.04, 'glass', back=True) for x in (-.39, .39)]; box(m, u - .9, u + .9, v0 - .28, v0, G + .93, G + .98, 'steel', .01, back=True)          # ticket window and shelf, river side
    box(m, u - .45, u + .45, v1, v1 + .28, G + 2.0, G + 2.6, 'greypaint', .03, back=True); tube(m, [(u + .12, v1 + .28, G + 2.3), (u + .12, v1 + .3, G + 2.3)], .22, 'iron', n=16, caps=True); pipe(m, [(u - .45, v1 + .06, G + 2.1), (u - .7, v1 + .06, G + 2.1), (u - .7, v1 + .06, G + .2)], .018, 'iron')          # air conditioner
    box(m, u - .55, u + .45, v1, v1 + .04, G, G + 1.95, 'greypaint', back=True)                                  # north door
    door_y = v0 + 1.1; box(m, u1, u1 + .05, door_y, door_y + 1.0, G, G + 2.1, 'greypaint', back=True); box(m, u1 + .05, u1 + .09, door_y + .82, door_y + .9, G + .98, G + 1.04, 'steel', back=True)          # door and two windows towards the house
    for y in (v0 + 3.0, v0 + 4.5): box(m, u1, u1 + .04, y - .5, y + .5, G + 1.0, G + 2.1, 'sash', back=True); box(m, u1 + .02, u1 + .05, y - .43, y + .43, G + 1.06, G + 2.04, 'glass', back=True); box(m, u1, u1 + .1, y - .58, y + .58, G + .93, G + 1.0, 'greystone', .01, back=True)
def fence_(u): return -26.9 + .196 * u
def wheel(m, c, r, ax):
    x = unit(np.cross(UP, ax)); P = [c + r * (x * math.cos(a) + UP * math.sin(a)) for a in np.linspace(0, math.tau, 25)]; q = [i for i in range(25)]; n = len(P); s_ = np.asarray(ax) * .035; m.add([p + e * s_ * 1 + (p - c) * k for p in P for e, k in ((-1, 0), (1, 0), (1, -.07), (-1, -.07))], [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j][::-1] for i in range(24) for j in range(4)], P_, True); [bar(m, c, p, np.asarray(ax) * .011, unit(np.cross(p - c, ax)) * .011, P_) for p in P[:-1:2]]; tube(m, [c - np.asarray(ax) * .09, c + np.asarray(ax) * .09], .09, P_, n=10, caps=True)
def tall(m): S.hall(m); hall(m)
def annex(m): S.low(m); low(m)
def turbines(m): S.turbines(m); ends(m)
PIECES = (tall, annex, turbines, substation, wing, yard)
def all_(m): [f(m) for f in PIECES]
