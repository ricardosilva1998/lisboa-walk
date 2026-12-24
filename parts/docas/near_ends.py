# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Near version, steps 4 and 7: glass gables with trusses, stair tower and link at the east end (photos 11, 18, 21, 34); back side to the railway road (30)."""
import math, random
import numpy as np
from kit import *
import build as B
from near_row import BAYS, BACK, FLOOR, FOOT, GE, GLASS, GR, S, ZE, ZR, frame, glazed, gable_line, roof, room, sign, soot, under
from near_quay import rail
def truss(m, y0, y1, o, r):
    """The open gable truss before the glass, with its roof of clear sheets on purlins (photo 34)."""
    ym = (y0 + y1)/2; g = aged((.43, .435, .42), .16, y0); line = gable_line(y0, y1, GE, GR); b = lambda p, q, w=.11, h=.13: bar(m, p, q, w, h, 'steel', g); P = lambda t, z: (o, y0 + (y1 - y0)*t, z)
    b((o, y0, GE), (o, y1, GE)); [b((o, *line[k]), (o, *line[k + 1])) for k in (0, 1)]
    for t in (.17, .33, .5, .67, .83): h = under(line, y0 + (y1 - y0)*t); b(P(t, GE), P(t, h), .10, .10)
    for a, c in ((.17, .33), (.33, .5), (.67, .5), (.83, .67)): b(P(c, GE + .03), P(a, under(line, y0 + (y1 - y0)*a) - .05), .08, .08)
    for y, z in ((y0 + .06, GE), (y1 - .06, GE)):               # short trusses back to the house over the valleys
        b((o, y, z), (-.7, y, z)); b((o, y, z - .02), (-.5, y, z - .85), .08, .08); [b((o - 1.75*k, y, z), (o - 1.75*k, y, z - .85*k), .06, .06) for k in (.35, .7)]
    for (a, za), (c, zc) in zip(line, line[1:]):
        f = c < a; d = np.array((c - a, zc - za)); L = np.hypot(*d); d /= L; up = np.array((-d[1], d[0]))*(1 if d[0] > 0 else -1)
        for k in np.linspace(.04, .98, 5): y, z = np.array((a, za)) + d*L*k - up*(-.10); b((o + .12, y, z), (-.75, y, z), .06, .09)
        n = 5
        for k in range(n):                                     # sheets, dirty along the laps
            p, q = np.array((a, za)) + d*L*k/n + up*.155, np.array((a, za)) + d*(L*(k + 1)/n + .05) + up*.165; t = r.uniform(.8, 1.); grid(m, [[(x, *(p + (q - p)*j)) for j in (0, .12, .88, 1)] for x in np.linspace(-.75, o + .22, 4)], 'sheetglass', lambda v, t=t, p=p, q=q: mul((.62, .59, .50), t*(.62 if min(np.hypot(v[1] - p[0], v[2] - p[1]), np.hypot(v[1] - q[0], v[2] - q[1])) < .1 else 1 + .12*noise(v, 3))))
        p, q = np.array((a, za)) + up*.16, np.array((a, za)) + d*L + up*.16; bar(m, (o + .23, *p), (o + .23, *q), .03, .16, 'steel', (.62, .62, .58))
    [stain(m, 4, o + .056, y0 + (y1 - y0)*t, y0 + (y1 - y0)*t + .5, GE - .06, GE + .06) for t in (.1, .55, .8)]
def slanted(m, k, dep, r):
    """Back of a glass gable: it runs slanting (map), brick with a window band and a door, the tiles run on over it. Nobody has a photo of it: guessed after the other backs."""
    y0, y1 = GLASS[k:k + 2]; ym = (y0 + y1)/2; back = lambda y: -(dep[k] + (dep[k + 1] - dep[k])*(y - y0)/(y1 - y0)); n = len(m.v); f = soot(T['brick2'], 70 + k); holes = [(y0 + 2.4, y0 + 5.2, -2.4, -1.2), (y1 - 4.6, y1 - 1.8, -2.4, -1.2), (ym - .5, ym + .5, FLOOR + .04, FLOOR + 2.15)]
    wall(m, 0, [(y0, GE - .02), (ym, GR - .02), (y1, GE - .02)], FOOT, holes, 'brick', f, flip=True)
    for h in holes[:2]: window(m, .10, *h, 4, 2, T['steel'], r, thick=2); dark(m, 0, *h)
    door(m, 0, *holes[2], r); y = y0 + .3; pipe(m, [(-.12, y, GE - .3), (-.12, y, FLOOR + .1)], .055, 'steel', (.60, .58, .54), 7); bx(m, -.02, .0, y0, y1, -3.42, -3.26, 'steel', T['steel']); [stain(m, 3, -.016, q, q + 1.4, FLOOR - .05, FLOOR + .7, back=True) for q in np.arange(y0 + .2, y1 - 1.4, 1.7)]
    m.v[n:] = [(o + back(y), y, z) for o, y, z in m.v[n:]]; o1 = -min(dep[k:k + 2]) - .3
    for a, za, b, zb, flip in ((y0, GE, ym, GR, False), (y1, GE, ym, GR, True)):
        L = math.hypot(b - a, zb - za); Y = [(a + (b - a)*t, za + (zb - za)*t, t*L) for t in np.linspace(0, 1, 4)]; O = [[min(o1 + .01, back(y) - .3)*q + (o1 + .01)*(1 - q) for y, _, _ in Y] for q in (1, .5, 0)]
        grid(m, [[(o, y, z + .035) for o, (y, z, _) in zip(row, Y)] for row in O], 'tile', T['tile2'], [[(o/SIZE['tile'], l/SIZE['tile']) for o, (_, _, l) in zip(row, Y)] for row in O], True, flip); bar(m, (O[0][0], a, za - .1), (O[0][-1], b, zb - .1), .04, .24, 'steel', T['steel'])
    pipe(m, [(o1 + .02, ym, GR + .01), (back(ym) - .3, ym, GR + .01)], .115, 'tile', T['tile2'], 5)
def gables():
    m = Mesh(); r = random.Random(41); dep = [13.3, 10.1, 6.9]; tr = (.20, .205, .20); st = aged((.40, .405, .39), .16, 7); mid = -3.35
    for k in (0, 1):
        y0, y1 = GLASS[k:k + 2]; ym = (y0 + y1)/2; line = gable_line(y0, y1, GE - .1, GR - .1); ys = np.linspace(y0, y1, 9); cols = np.linspace(y0, y1, 5)[k:]; low = FLOOR + (.95 if k else .02)
        roof(m, y0, y1, r, 'tile2', GE, GR, -.72, -min(dep[k:k + 2]) - .3); truss(m, y0, y1, 1.15, r); slanted(m, k, dep, r)
        glazed(m, -.6, line, mid + .15, ys, (-1.3, -.35, GE - .1, 1.35), tr, r, .08, .12, lambda y, z, k=k: k == 0 and -2.9 < z < -1.3 and 229.2 < y < 236.5)
        glazed(m, -.6, [(y0, mid - .15), (y1, mid - .15)], low, ys, (low + 2.05,), tr, r, .08, .12, lambda y, z, k=k: k == 0 and z < low + 2 and int((y - y0)/1.31) % 3 == 1)
        if k: [bx(m, -.68, -.52, y + .05, y + 1.26, FLOOR - .1, low, 'concrete', aged((.62, .62, .59), .16, y, (FLOOR, FLOOR + .4)), .01) for y in ys[:-1]]; [stain(m, 3, -.51, y + .05, y + 1.26, FLOOR, FLOOR + .5) for y in ys[:-1]]
        bx(m, -.7, -.5, y0, y1, mid - .15, mid + .15, 'steel', st)
        if k:                                                    # port offices: pale blinds, each drawn to another height
            for a, b in zip(ys, ys[1:]):
                for z0, z1 in ((low + .05, mid - .2), (mid + .2, -1.35), (-1.25, GE - .15)):
                    e = z0 + (z1 - z0)*r.choice((0, 0, 0, .2, .55)); n = 7; Y = np.linspace(a + .06, b - .06, 2*n + 1); cloth_sheet(m, [[(-.82 + .03*(j % 2), y, z) for j, y in enumerate(Y)] for z in (z1, e)], aged((.60, .68, .64), .1, a))
        room(m, y0 + .1, y1 - .1, FLOOR + .01, mid - .1, r, 5.5, 4); room(m, y0 + .1, y1 - .1, mid + .1, -.5, r, 5.5, 4)
        for y in cols:                                           # columns that lean forward to the truss
            y = min(max(y, y0 + .1), y1 - .1); bar(m, (.0, y, FLOOR - .05), (1.0, y, GE), .16, .24, 'steel', st, (1, 0, 0)); bx(m, -.2, .2, y - .17, y + .17, FLOOR - .02, FLOOR + .03, 'rust', (.9, .85, .8)); bar(m, (.12, y, -2.9), (-.55, y, -2.9), .08, .12, 'steel', st)
        if k == 0:                                               # reed blinds under the windows, a glass roof over the door
            n = 5
            for i in range(n): p, q = y0 + .3 + 2*i, y0 + .25 + 2*(i + 1); g = r.uniform(.35, .7); cloth_sheet(m, [[(.15 + x, y, z) for y in np.linspace(p, q, 5)] for x, z in ((0, -1.32), (g*.6, -1.75), (g, -2.05))], aged((.34, .26, .17), .25, p)); bar(m, (.15 + g, p, -2.05), (.15 + g, q, -2.05), .03, .04, 'steel', st); [bar(m, (-.5, y, -1.4), (.15 + g, y, -2.02), .02, .02, 'steel', st) for y in (p + .05, q - .05)]
            v = [(-.5, 231, -3.75), (1.9, 231, -3.95), (1.9, 235, -3.95), (-.5, 235, -3.75)]; face(m, v[::-1], 'glass', both=True); [bar(m, v[a], v[b], .06, .12, 'steel', st) for a, b in ((0, 1), (1, 2), (2, 3))]; bar(m, (-.6, 233, -3.72), (1.9, 233, -3.92), .05, .08, 'steel', st)
            bx(m, -1.6, -1.0, 229, 231.5, FLOOR, FLOOR + 1.1, 'plank', (1.1, .7, .45), .01); bx(m, -1.7, -.9, 228.9, 231.6, FLOOR + 1.1, FLOOR + 1.15, 'plank', (1., .8, .6), .01)
    a, b = GLASS[0] - 3, GLASS[2] + 5; bx(m, -.6, 1.55, a, b, mid - .10, mid + .10, 'concrete', aged((.62, .60, .55), .18, 5)); bx(m, 1.55, 1.63, a, b, mid - .14, mid + .14, 'steel', st); rail(m, [(1.5, a), (1.5, b)], mid + .1, r, 1.05, 1.75, 5, (.33, .34, .33)); [stain(m, r.choice((0, 1, 4)), 1.64, y, y + 1.1, mid - .14, mid + .12) for y in np.arange(a + 1, b - 2, 3.1)]
    y = GLASS[0]; grid(m, [[(o, y, z) for z in np.linspace(FOOT, GE, 9)] for o in np.linspace(-13.3, -.7, 9)], 'brick', soot(T['brick2'], 51))          # its side wall behind the link
    y = GLASS[2]                        # brick end wall with an outside stair
    O = np.linspace(-6.9, -.6, 7); Z = np.linspace(FOOT, GE, 9); grid(m, [[(o, y + .02, z) for z in Z] for o in O], 'brick', soot(T['brick2'], 50), flip=True)
    for i in range(18): z = -.8 - i*.31; q = y + .25 + i*.34; bx(m, -6.6, -5.4, q, q + .36, z - .06, z, 'concrete', (.7, .67, .6)); bx(m, -5.42, -5.36, q, q + .36, z - .30, z + .02, 'steel', st)
    rail(m, [(-5.4, y + .4), (-5.4, y + 6.3)], [-.85, -6.2], r, 1., 1.5, 3); bx(m, -5.0, -.7, y + .05, y + 5, FOOT, -3.5, 'concrete', aged((.50, .50, .47), .2, 9, (FLOOR, FLOOR + .6)), .02); window(m, -.66, y + .7, y + 4.4, FLOOR + 1, -4., 5, 1, tr, r)
    tower(m, r, st); link(m, r); out = dict(gables=m); out.update(sign('skysports', 224.2, 227.3, -3.05, -2.55, (.035, .035, .04), [('SKY SPORTS BAR', 225.75, -2.9, .28, (.80, .79, .76), 'Times New Roman Bold.ttf')], r, 1.72)); return out
def tower(m, r, st):
    """Twelve-sided glass drum with a spiral stair inside and a seamed metal cone."""
    c, R, n = (-1., 221.8), 2., 12; P = lambda k, q=R: (c[0] + q*math.cos(k*math.tau/n), c[1] + q*math.sin(k*math.tau/n)); Z = [FLOOR + .3, -4.6, -2.9, -1.2, .4, 1.4]
    for k in range(n):
        a, b = P(k), P(k + 1); bar(m, (*a, FLOOR - .1), (*a, 1.4), .09, .09, 'steel', st, (a[0] - c[0], a[1] - c[1], 0)); face(m, [(*a, FOOT), (*b, FOOT), (*b, FLOOR + .3), (*a, FLOOR + .3)], 'concrete', (.42, .41, .38))
        for z0, z1 in zip(Z, Z[1:]): e = 1 + r.uniform(-.004, .004); p, q = P(k, R*.985*e), P(k + 1, R*.985); face(m, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], 'glass'); bar(m, (*a, z0), (*b, z0), .06, .08, 'steel', st)
        a, b = P(k, 2.32), P(k + 1, 2.32); t = mul((.46, .47, .45), r.uniform(.85, 1.1)); face(m, [(*a, 1.38), (*b, 1.38), (*c, 2.88)], 'steel', t); face(m, [(*b, 1.36), (*a, 1.36), (*c, 1.36)], 'steel', (.12, .12, .11)); bar(m, (*a, 1.40), (*c, 2.90), .03, .05, 'steel', (.40, .41, .40)); bar(m, (*a, 1.37), (*b, 1.37), .05, .10, 'steel', st)
    turned(m, [(.09, 2.82), (.05, 3.0), (.01, 3.2)], (*c, 0), 'steel', st, 6); turned(m, [(.12, FLOOR), (.12, 1.3)], (*c, 0), 'steel', (.35, .35, .34), 8)
    for i in range(30):
        w = i*.42; z = FLOOR + .25*(i + 1); e = lambda q, s: (c[0] + q*math.cos(w + s), c[1] + q*math.sin(w + s)); v = [(*e(.12, 0), z), (*e(1.5, -.2), z), (*e(1.5, .24), z), (*e(.12, .1), z)]; m.add(v + [(x, y, z - .05) for x, y, _ in v], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3]], 'steel', False, (.36, .35, .33)); i % 2 or bar(m, (*e(1.48, 0), z), (*e(1.48, 0), z + .95), .025, .025, 'steel', T['rail'])
    pipe(m, [(c[0] + 1.48*math.cos(i*.42), c[1] + 1.48*math.sin(i*.42), FLOOR + .25*(i + 1) + .95) for i in range(30)], .022, 'steel', T['rail'], 5)
def link(m, r):
    """Low grey building between tower and gables: metal sheets in courses, a tilted window (photos 11, 21)."""
    y0, y1 = 223.4, GLASS[0] - .05; top = -1.6; t = aged((.36, .375, .385), .2, 4, (FLOOR, FLOOR + .5)); bx(m, -9, -1., y0, y1, FOOT, top - .04, 'steel', t)
    for i, z in enumerate(np.arange(FLOOR, top - .3, .46)):
        for y in np.arange(y0, y1 - .2, 1.4): q = min(y1, y + 1.4); (224.3 < (y + q)/2 < 227.4 and (FLOOR - .1 < z < -4.0 or -2.7 < z < -1.95)) or bx(m, -1., -.94 + r.uniform(0, .008), y + .006, q - .006, z + .008, z + .452, 'steel', mul((.36, .375, .385), r.uniform(.88, 1.1)), .006, False)
    window(m, -.95, 224.2, 227.3, FLOOR + .05, -4.0, 4, [0, .7, 1], T['steel'], r); window(m, -.93, 224.2, 227.3, -2.75, -1.95, 3, 1, T['steel'], r, open_=.5); bx(m, -9.1, -.8, y0 - .1, y1, top - .05, top + .08, 'steel', T['steel'])
# ---------- back side ----------
def back():
    """To the railway road: brick in its steel frame, painted pink from below, louvres or glass in the gables, big signs (photo 30, 2022)."""
    m = Mesh(); r = random.Random(59); o = -BACK; pink = T['pink']
    for i in range(20):
        y0, y1 = BAYS[i], BAYS[i + 1]; w = y1 - y0; ym = (y0 + y1)/2
        if i == 3: butter_back(m, y0, y1, r); continue
        for p, q, zr in (((y0, y0 + 5.2, 1.05), (y0 + 5.2, y1 - 5.2, ZR), (y1 - 5.2, y1, 1.05)) if i == 11 else ((y0, y1, ZR),)):
            k = S.get(i, {}).get('back', 'pinklow' if i in (11, 19) else 'plain'); L = [(p, ZE - .06), ((p + q)/2, zr - .06), (q, ZE - .06)]; c = (p + q)/2; h = q - p; line = -3.6 if k in ('pinklow', 'louvre') else 9 if k == 'pink' else -9; raw = T['brick'] if i % 3 else T['brick2']
            holes = [(p + h*.3, q - h*.3, -2.35, -1.05)] + ([(p + 1.0, p + 1.95, FLOOR + .06, FLOOR + 2.15)] if i % 2 else []) + ([(q - 2.4, q - 1.5, -5.1, -4.3)] if i % 3 == 0 else []); base = raw if line < 0 else pink; mat = 'brick' if line < 0 else 'paint'; f = soot(base, 60 + i)
            wall(m, o, L, FOOT, holes, mat, f, flip=True)
            if -5 < line < 0:                                    # the paint ends in an uneven line, one post field higher than the next
                n = 5
                for e in range(n): a, b = p + h*e/n, p + h*(e + 1)/n; z = line + r.choice((0, 0, .55, -.5)); cs = [x for x in holes if x[2] < z and x[0] < b and x[1] > a]; Y = sorted({a, b, *[min(max(v, a), b) for x in cs for v in x[:2]]}); [any(x[0] < (u + v)/2 < x[1] for x in cs) or grid(m, [[(o - .008, y, s) for s in np.linspace(FOOT, z, 5)] for y in (u, v)], 'paint', soot(pink, 80 + i), flip=True) for u, v in zip(Y, Y[1:])]
            window(m, o + .10, *holes[0], 6, 2, T['steel'], r, thick=2); dark(m, o, *holes[0])
            for x in holes[1:]: door(m, o, *x, r) if x[2] < FLOOR + .5 else (window(m, o + .1, *x, 2, 1, T['steel'], r), dark(m, o, *x))
            frame(m, p, q, r, 'steel', [(p, ZE), (c, zr), (q, ZE)], o, True, (-.85, -2.5, -4.0), 5); s = (zr - ZE)/(h/2)
            if k == 'louvre' or k == 'glazed':
                g = h*.30; Z = np.arange(ZE - .5, zr - .35, .15)
                for z in Z:
                    e = min(g, (zr - .30 - z)/s); e > .15 and bar(m, (o - .05, c - e, z), (o - .05, c + e, z), .09, .018, 'steel', aged((.17, .15, .13), .25, z), (.75, 0, 1))
                face(m, [(o - .015, c + g, ZE - .55), (o - .015, c - g, ZE - .55), (o - .015, c - g, zr - s*g - .3), (o - .015, c, zr - .3), (o - .015, c + g, zr - s*g - .3)], 'steel', (.05, .045, .04)); [bx(m, o - .13, o, c + d - .03, c + d + .03, ZE - .55, zr - .32 - s*abs(d), 'steel', T['steel']) for d in (-g, 0, g)]
            y = p + .3; pipe(m, [(o - .32, y - .2, ZE - .12), (o - .12, y, ZE - .5), (o - .12, y, FLOOR + .1)], .055, 'steel', (.60, .58, .54), 7); [stain(m, r.randrange(3), o - .014, y, y + r.uniform(.9, 1.6), -4, -2.4, back=True) for y in (p + .7, c, q - 2.2)]; [stain(m, 3, o - .016, y, y + 1.4, FLOOR - .05, FLOOR + .7, back=True) for y in np.arange(p + .1, q - 1.4, 1.5)]
            if i % 2 == 0: z = r.uniform(-3.2, -2.9); bx(m, o - .42, o - .04, q - 2.3, q - 1.45, z, z + .62, 'steel', (.62, .61, .57), .02); [bx(m, o - .435, o - .42, q - 2.2, q - 1.55, z + .08 + d*.07, z + .10 + d*.07, 'steel', (.2, .2, .2), 0, False) for d in range(7)]; pipe(m, [(o - .06, q - 1.4, z + .1), (o - .06, q - 1.3, z - .4), (o - .06, q - 1.3, FLOOR + .3)], .02, 'steel', (.6, .6, .57), 4)
    out = dict(back=m); out.update(backsigns(r)); return out
def dark(m, o, a, b, p, q):
    """What one sees through the back windows: a shallow store room, shelves with boxes."""
    r = random.Random(a*7); d = o + 1.7; z0, z1 = p - .7, q + .3; a, b = a - .5, b + .5; face(m, [(d, b, z0), (d, a, z0), (d, a, z1), (d, b, z1)], 'concrete', (.20, .18, .15)); face(m, [(o + .15, a, z0), (o + .15, a, z1), (d, a, z1), (d, a, z0)], 'concrete', (.17, .15, .13)); face(m, [(o + .15, b, z0), (d, b, z0), (d, b, z1), (o + .15, b, z1)], 'concrete', (.17, .15, .13)); flat(m, o + .2, d, a, b, z0, 'concrete', (.16, .15, .13), 9.); flat(m, o + .2, d, a, b, z1, 'concrete', (.14, .13, .12), 9., False)
    for y in np.arange(a + .1, b - .4, .5): h = r.uniform(.2, .75); bx(m, d - .5, d - .05, y, y + r.uniform(.3, .45), z0 + .55, z0 + .55 + h, 'matte', r.choice([(.20, .13, .07), (.14, .15, .16), (.24, .22, .18), (.05, .09, .15)]), .01)
def door(m, o, a, b, p, q, r):
    c = mul(r.choice([(.30, .32, .31), (.10, .16, .14), (.36, .13, .08)]), r.uniform(.8, 1.1)); bx(m, o + .06, o + .12, a, b, p, q, 'steel', aged(c, .15, a, (p, p + .5))); [bx(m, o + .03, o + .06, a + .12, b - .12, z, z + .72, 'steel', mul(c, .92), .008) for z in (p + .18, p + 1.05)]; pipe(m, [(o + .01, b - .12, p + .98), (o + .01, b - .24, p + .98)], .012, 'steel', T['alu'], 5)
    bx(m, o - .35, o, a - .1, b + .1, p - .16, p - .01, 'concrete', (.6, .57, .5), .015); bx(m, o - .18, o - .02, (a + b)/2 - .12, (a + b)/2 + .12, q + .12, q + .24, 'steel', T['black'], .02)
def butter_back(m, y0, y1, r):
    """Back of the upturned roof: glass above, brick fields and tall posts below (photo 30)."""
    o = -BACK; ym = 36.6; line = [(y0, 2.45), (ym, .42), (y1, 2.45)]; tr = T['steel']; wall(m, o, [(y0, -1.9), (y1, -1.9)], FOOT, [], 'brick', soot(T['brick2'], 33), flip=True); glazed(m, o, line, -1.9, list(np.linspace(y0, ym, 4)) + list(np.linspace(ym, y1, 5))[1:], (-.6,), tr, r, .09, .12, flip=True); room_back(m, o, y0, y1)
    for y in (y0 + .1, ym - 1.2, ym, ym + 1.2, y1 - .1): bx(m, o - .10, o, y - .09, y + .09, FLOOR - .1, under(line, y) - .1, 'steel', aged(tr, .15, y))
    bx(m, o - .05, o, y0, y1, -4.45, -4.25, 'steel', tr); [bx(m, o - .5, o - .1, y, y + .8, -.4, .25, 'steel', (.6, .59, .55), .02) for y in (y0 + 3.5, y1 - 4)]
def room_back(m, o, y0, y1): d = o + 3; face(m, [(d, y1, -2.6), (d, y0, -2.6), (d, y0, 2.2), (d, y1, 2.2)], 'room', (.45, .45, .45), [(0, .26), (1, .26), (1, .49), (0, .49)]); flat(m, o + .1, d, y0, y1, -2.6, 'concrete', (.2, .19, .17), 5.)
def backsigns(r):
    """Signs of 2022, seen in photo 30. The lettering runs the other way, so it is written for the front and turned round."""
    out = {}; o = BACK + .16
    def add(name, y0, y1, z0, z1, board, words): m = sign(name, -y1, -y0, z0, z1, board, [(s, -y, z, h, t, f) for s, y, z, h, t, f in words], r, o)['brand_' + name]; m.v = [(-a, -b, c) for a, b, c in m.v]; out['brand_' + name] = m
    w, n = (.80, .79, .76), (.035, .045, .11); A, AB = 'Arial.ttf', 'Arial Bold.ttf'
    add('terraincognita', 3.2, 8.4, -5.3, -2.4, (.62, .61, .58), [('TERRA INCÓGNITA', 5.8, -4.15, .44, n, AB), ('Sailing Academy', 5.8, -4.7, .44, (.2, .2, .22), 'Brush Script.ttf')]); add('garraio', 13.0, 18.6, -4.2, -1.6, (.045, .06, .20), [('GARRAIO', 17.0, -2.5, .40, w, AB), ('desde 1860', 17.0, -3.0, .26, w, 'Times New Roman Italic.ttf'), ('EQUIPAMENTOS', 17.0, -3.7, .28, w, AB), ('CARTOGRAFIA', 14.4, -2.2, .2, w, AB), ('MATERIAL NÁUTICO', 14.4, -2.6, .2, w, AB)])
    add('dck', 34.6, 36.2, -5.9, -2.3, (.03, .27, .38), [('DCK', 35.4, -3.5, .5, w, AB)]); add('descarado', 0, 0, 0, 0, None, [('Descarado', 48.3, -3.6, 1.05, w, 'Brush Script.ttf')]); add('5oceanos_back', 65.4, 70.2, -4.0, -1.7, (.05, .055, .06), [('5 OCEANOS', 67.6, -2.85, .52, w, 'Times New Roman.ttf'), ('mar e brasa', 67.6, -3.3, .2, w, A)]); return out
