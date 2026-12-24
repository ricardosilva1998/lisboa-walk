# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The hall inside (photos 30, 31): octagon floor, eight free piers of grey marble with lit brackets, white coffers with 15 skylights, side walls with ticket openings and tile pictures, benches, bins."""
from base import *
from station import DOORS, circle, ring, clock, R, ZC
US, VS = (8.75, 16.55), (6.7, 12.85, 19.0, 25.15); HI = 7.95; CREAM = (1.0, .97, .90)
def lay(m, src):
    """Local (u, v, h) to the place."""
    src.v = [(*at(u, v), h + G0) for u, v, h in src.v]; src.f = [f[::-1] for f in src.f]; m.join(src)      # v runs to the river: a mirrored frame
def cube(s, u0, u1, v0, v1, h0, h1, mat, tint=(1, 1, 1), top=True, foot=True):
    v = [(u, w, h) for h in (h0, h1) for u, w in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]] + ([[4, 5, 6, 7]] if top else []) + ([[3, 2, 1, 0]] if foot else []); s.add(v, f, mat, tint=tint)
def floor(m):
    s = Mesh(); a = .45; q = lambda u0, u1, v0, v1, h, mat, t: s.add([(u0, v0, h), (u1, v0, h), (u1, v1, h), (u0, v1, h)], [[0, 1, 2, 3]], mat, tint=t, uv=[(u / 1.8, v / 1.8) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
    q(-.05, W + .05, -.35, DEEP + .35, .024, 'octagon' if not FAR else 'stone', (1, 1, 1))
    if not FAR:
        for u in US: q(u - .62, u + .62, .5, DEEP - .5, .027, 'stone', (1.0, .92, .84)); [q(u + e - .05, u + e + .05, .5, DEEP - .5, .029, 'paint', (.045, .055, .07)) for e in (-.62, .62)]
        for v in VS: q(.5, W - .5, v - .55, v + .55, .031, 'stone', (1.0, .92, .84)); [q(.5, W - .5, v + e - .05, v + e + .05, .033, 'paint', (.045, .055, .07)) for e in (-.55, .55)]
    lay(m, s)
def column(s, u, v, sides_=(0, 1, 2, 3)):
    """Square pier with cut corners, black foot and head, half-round brackets with a lamp behind."""
    r, c = .50, .13; oct_ = lambda r, c: [(r - c, -r), (r, -r + c), (r, r - c), (r - c, r), (-r + c, r), (-r, r - c), (-r, -r + c), (-r + c, -r)]
    for r_, c_, h0, h1, mat, t in ((.54, .13, .0, .62, 'paint', (.035, .036, .04)), (.50, .13, .62, 7.0, 'greymarble', (1, 1, 1)), (.56, .13, 7.0, 7.4, 'paint', (.03, .03, .033))):
        p = oct_(r_, c_); n = len(p); s.add([(u + a, v + b, h) for h in (h0, h1) for a, b in p], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n, 2 * n))], mat, tint=t)
    for k in sides_:
        d = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]; e = (-d[1], d[0]); P = lambda a, b, h: (u + d[0] * a + e[0] * b, v + d[1] * a + e[1] * b, h)
        prof = [(.50, 4.95), (.66, 4.98), (.78, 5.10), (.82, 5.26), (.82, 5.42), (.50, 5.42)]; n = len(prof)
        for q0, q1, z0 in ((-.27, .27, None),): s.add([P(a, q0, h) for a, h in prof] + [P(a, q1, h) for a, h in prof], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))], 'greymarble', tint=(1.05, 1.05, 1.05))
        cube_ = [P(a, b, h) for h in (4.45, 5.0) for a, b in ((.5, -.10), (.57, -.10), (.57, .10), (.5, .10))]; s.add(cube_, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 2, 1, 0]], 'greymarble'); s.add([P(.505, b, h) for b, h in ((-.24, 5.43), (.24, 5.43), (.17, 5.95), (-.17, 5.95))], [[0, 1, 2, 3]], 'paint', tint=[(1.5, .85, .30), (1.5, .85, .30), (.62, .55, .45), (.62, .55, .45)])
def piers(m):
    s = Mesh(); [column(s, u, v) for u in US for v in VS]
    if not FAR: [column(s, e, v, (k,)) for v in VS for e, k in ((.62, 0), (W - .62, 2))]
    lay(m, s)
def ceiling(m):
    """Coffers: main beams on the piers, two ribs between, a skylight in the middle of each bay."""
    s = Mesh(); u_, v_ = [.45, *US, W - .45], [.45, *VS, DEEP - .45]; t = (1.12, 1.11, 1.08); q = lambda u0, u1, v0, v1, h, mat, c: s.add([(u0, v0, h), (u1, v0, h), (u1, v1, h), (u0, v1, h)], [[3, 2, 1, 0]], mat, tint=c)
    q(.3, W - .3, .3, DEEP - .3, HI, 'plaster', t)
    if not FAR:
        [cube(s, u - .22, u + .22, .3, DEEP - .3, 7.35, HI, 'plaster', t, False) for u in US]; [cube(s, .3, W - .3, v - .22, v + .22, 7.35, HI, 'plaster', t, False) for v in VS]
        for a, b in zip(u_, u_[1:]): [cube(s, a + (b - a) * k - .08, a + (b - a) * k + .08, .3, DEEP - .3, 7.6, HI, 'plaster', t, False) for k in (.31, .69)]
        for a, b in zip(v_, v_[1:]): [cube(s, .3, W - .3, a + (b - a) * k - .08, a + (b - a) * k + .08, 7.6, HI, 'plaster', t, False) for k in (.29, .71)]
        for a, b in zip(u_, u_[1:]):
            for c, d in zip(v_, v_[1:]):
                cu, cv = (a + b) / 2, (c + d) / 2; h = 1.25; q(cu - h, cu + h, cv - h, cv + h, HI - .02, 'skylight', (1, 1, 1)); [cube(s, cu - h, cu + h, cv + e - .02, cv + e + .02, HI - .08, HI - .02, 'iron', (1, 1, 1), False) for e in (-.75, -.25, .25, .75)]
    lay(m, s)
def wall_(m, east):
    """Side wall seen from inside: y runs along the hall."""
    a, b = (at(W - .46, 0), at(W - .46, DEEP)) if east else (at(.46, DEEP), at(.46, 0)); s = Mesh(); v_ = [.45, *VS, DEEP - .45]; bays = list(zip(v_, v_[1:])) if east else [(DEEP - q, DEEP - p) for p, q in list(zip(v_, v_[1:]))[::-1]]; holes = []
    for i, (p, q) in enumerate(bays): c = (p + q) / 2; w = 1.75; holes += [[(y - w / 2, .02), (y + w / 2, .02), (y + w / 2, 2.55), (y - w / 2, 2.55)] for y in ((c - 1.15, c + 1.15) if i % 2 == 0 else (c,))]
    pane(s, [(0, 0), (DEEP, 0), (DEEP, HI), (0, HI)], holes, 0, 'plaster', (1.05, 1.03, .98))
    for (y0, h0), (y1, _), (_, h1), _ in holes: strip(s, [(-.42, y0, h0), (-.42, y0, h1), (-.42, y1, h1), (-.42, y1, h0)], [(0, y0, h0), (0, y0, h1), (0, y1, h1), (0, y1, h0)], 'paint', tint=(.05, .05, .055)); s.add([(-.42, y0, h0), (-.42, y1, h0), (-.42, y1, h1), (-.42, y0, h1)], [[0, 1, 2, 3]], 'paint', tint=[(.10, .09, .08), (.10, .09, .08), (.42, .33, .20), (.42, .33, .20)]); box(s, -.12, -.06, y0, y1, .02, 1.0, 'paint', 0, tint=(.04, .04, .045)); FAR or [box(s, -.12, -.06, p, q, 1.0, 2.55, 'iron', 0, True) for p, q in ((y0, y0 + .06), ((y0 + y1) / 2 - .025, (y0 + y1) / 2 + .025), (y1 - .06, y1))]; FAR or [box(s, -.12, -.06, y0, y1, p, p + .05, 'iron', 0, True) for p in (1.95, 2.50)]      # -.42: the outer wall stands at -.46
    if not FAR:
        for i in range(24): y0, y1 = DEEP * i / 24, DEEP * (i + 1) / 24; any(h[0][0] - .7 < (y0 + y1) / 2 < h[1][0] + .7 for h in holes) or box(s, 0, .03, y0, y1, 0, .62, 'paint', 0, tint=(.035, .036, .04))
        box(s, 0, .10, 0, DEEP, 2.66, 2.80, 'stone', .01, tint=(1.05, 1.03, 1.0)); box(s, 0, .07, 0, DEEP, 7.05, 7.38, 'paint', 0, tint=(.03, .03, .033))
        for i, (p, q) in enumerate(bays):
            c = (p + q) / 2; k = i if east else 9 - i; u, v = k % 5 / 5, k // 5 / 2; box(s, 0, .05, c - 1.62, c + 1.62, 2.80, 6.05, 'plaster', .01, tint=(1.08, 1.07, 1.03)); s.add([(.056, c + a_, h) for a_, h in ((-1.42, 3.0), (1.42, 3.0), (1.42, 5.84), (-1.42, 5.84))], [[0, 1, 2, 3]], 'towns', uv=[(u, v), (u + .2, v), (u + .2, v + .5), (u, v + .5)])
    face(m, s, a, b)
def ends(m, north):
    """Inner face of the two fronts, with the clock's back."""
    a, b = (at(0, .56), at(W, .56)) if north else (at(W, DEEP - .56), at(0, DEEP - .56)); s = Mesh(); d = list(DOORS) if north else [(W - q, W - p) for p, q in DOORS[::-1]]; line = [(.46, 0)] + [p for x, y in d for p in ((x, 0), (x, 2.93), (y, 2.93), (y, 0))] + [(W - .46, 0), (W - .46, HI), (.46, HI)]
    pane(s, line, [circle((x + y) / 2, R, ZC, 3.45) for x, y in d], 0, 'plaster', CREAM)
    if not FAR: [ring(s, (x + y) / 2, ZC, R, R + .10, .03, 3.45, tint=(1.08, 1.07, 1.04)) for x, y in d]; clock(s, sum(d[1]) / 2, 5.15, .28); box(s, 0, .07, 0, W, 7.05, 7.38, 'paint', 0, tint=(.03, .03, .033))
    face(m, s, a, b)
def bench(m):
    """Grey upholstered bench with black feet, 1.9 long, along x."""
    c = (.10, .115, .125); K = (.03, .03, .032)
    box(m, -.95, .95, -.30, .30, .34, .48, 'paint', .03, True, tint=c); box(m, -.95, .95, .22, .33, .48, .86, 'paint', .03, True, tint=c); [box(m, x - .05, x + .05, -.28, .32, 0, .34, 'paint', .01, True, tint=K) for x in (-.85, .85)]
def pieces(b):
    b.piece('hall_inside_floor', floor, cell=0, weather=False, lightmap=False); b.piece('hall_inside_walls', lambda m: wall_(m, True), lambda m: wall_(m, False), lambda m: ends(m, True), lambda m: ends(m, False), ceiling, cell=0, weather=False); b.piece('hall_inside_piers', piers, cell=0, weather=False)
    if not FAR: b.copies('hall_bench', bench, [(*at(u, v), ZF, 2.3 + r) for u, v, r in ((12.65, 8.6, 180), (12.65, 11.0, 0), (12.65, 21.0, 180), (12.65, 23.4, 0), (4.4, 15.9, 90), (20.6, 15.9, -90), (5.6, 9.8, 0), (19.6, 22.1, 180))], weather=False)
