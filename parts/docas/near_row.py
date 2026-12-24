# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Near version, steps 2, 4, 7: the warehouse row. Fronts to the water (photos 5, 11, 17, 28, 37), glass gables and stair tower (11, 18, 21, 34), back side (30).
Steel frame with brick between, as built: posts every 2.1 m, rails, bricks behind them. Every bay has its own windows, doors and wear (table S)."""
import math, random
import numpy as np
from kit import *
import build as B
FOOT, ZR, ZE, BACK, BAND, BAYS, GLASS, GR, GE = B.FOOT, B.ZR, B.ZE, B.BACK, B.BAND, B.BAYS, B.GLASS, B.GR, B.GE
FLOOR, HEAD = -6.37, -3.55
# wall and its tint, frame tint, upper window: (columns, lines, thick), g: glazed gable, eye, awn: cloth over the band, low: ground floor from west to east, B wall, W window, D glazed doors, O open, H bar hatch, P panel
S = {0: dict(wall='brick', trim='steel', band=(15, 3, 3), awn=('grey', 'long'), low='WBDDB', back='pinklow'), 1: dict(wall='brick', trim='steel', band=(8, 2, 2), low='BOWWB', back='louvre'), 2: dict(wall='brick2', trim='steel', band=(8, 2, 2), awn=('canvas', 'long'), low='DDBW', back='louvre'),
     4: dict(wall='brick', trim='steel', band=(16, 3, 4), low='BOOWB', lowawn='dark', roof=('chimney', 'boxes'), back='glazed'), 5: dict(wall='brick', trim='steel', band=(8, 2, 2), awn=('dark', 'pair'), low='WOOB', roof=('boxes',), back='louvre'), 6: dict(wall='brick2', trim='rail', band=(8, 2, 0), awn=('white', 'flaps'), low='BWOB', back='pink'),
     7: dict(wall='brick2', trim='steel', band=(12, 3, 3), low='OOWB', lowawn='grey', roof=('pipe',), back='pink'), 8: dict(wall='brick', trim='steel', band=(12, 3, 3), eye=True, low='BDDDP', lowawn='three', roof=('pipe',), back='pink'), 9: dict(wall='brick', trim='steel', band=(8, 2, 2), eye=True, low='PHHHB', roof=('boxes',), tile='tile2', back='pink'),
     10: dict(wall='brick2', trim='rail', band=(6, 2, 0), awn=('white', 'flaps'), low='WDDWB', roof=('skylight',), back='pink'), 12: dict(wall='brick', trim='steel', gable=True, low='WDDDW', back='plain'), 13: dict(wall='brick2', trim='steel', band=(16, 4, 4), low='BOOOW', back='pinklow'),
     14: dict(wall='orange', trim='rail', band=(8, 2, 2), low='BOOOB', back='pinklow'), 15: dict(wall='orange', trim='white', band=(16, 4, 4), eye=True, awn=('white', 'strip'), low='WBOBW', lowawn='red', back='pinklow'), 16: dict(wall='orange', trim='white', band=(4, 2, 1), eye=True, low='BDDBB', awn=('canvas', 'strip'), back='plain'),
     17: dict(wall='orange', trim='steel', band=(5, 2, 1), low='DDOB', lowawn='grey', roof=('cowl',), back='louvre'), 18: dict(wall='orange', trim='steel', band=(10, 2, 2), tall=True, tile='slate', low='WDDW', back='plain')}
WALL = dict(brick=('brick', 'brick'), brick2=('brick', 'brick2'), orange=('paint', 'orange'), white=('paint', 'offwhite'), pink=('paint', 'pink'))
def soot(c, s, top=ZE + 1.6): return aged(c, .17, s, (FLOOR - .1, FLOOR + .75), (.55, .47, .40), (top + 1.4, top - .6))
def room(m, y0, y1, z0, z1, r, deep=5.2, busy=3, dark=1., upper=False):
    """A real room behind the glass: painted back wall, floor, ceiling, laid tables, lamps."""
    b, f, k = -deep, -.24, r.randrange(4); t = lambda p: mul((1, 1, 1), dark*(.20 + .42*min(1, max(0, (p[0] - b)/(f - b)))**1.5)); u0 = r.random()*.3; u1 = u0 + (y1 - y0)/10.5*.7
    face(m, [(b, y0, z0), (b, y1, z0), (b, y1, z1), (b, y0, z1)], 'room', mul((1, 1, 1), dark*r.uniform(.34, .5)), [(u0, 1 - (k + .98)/4), (u1, 1 - (k + .98)/4), (u1, 1 - (k + .02)/4), (u0, 1 - (k + .02)/4)])
    c = r.choice([(.62, .52, .42), (.50, .36, .26), (.66, .64, .58), (.42, .46, .42)]); s = lambda p: mul(c, t(p)); o = (b + f)/2
    grid(m, [[(b, y0, z0), (b, y0, z1)], [(o, y0, z0), (o, y0, z1)], [(f, y0, z0), (f, y0, z1)]], 'lit', s, flip=True); grid(m, [[(b, y1, z0), (b, y1, z1)], [(o, y1, z0), (o, y1, z1)], [(f, y1, z0), (f, y1, z1)]], 'lit', s)
    fl = lambda p: mul((.8, .7, .62), t(p)); flat(m, b, f, y0, y1, z0, 'plank', fl, 2.6); flat(m, b, f, y0, y1, z1, 'lit', lambda p: mul((.46, .42, .36), t(p)), 2.6, False)
    for y in np.arange(y0 + 1.2, y1 - .5, 2.1): bx(m, b, f, y - .06, y + .06, z1 - .22, z1, 'lit', mul((.20, .16, .12), dark), 0, False)          # joists
    if upper:                                                  # what one sees from below: rows of lamps, a duct, pictures, curtains
        c = r.choice([(.08, .08, .08), (.45, .10, .05), (.55, .50, .40)]); k = z1 - r.uniform(.45, .75)
        for y in np.arange(y0 + .9, y1 - .5, r.uniform(1.5, 2.3)): o = -1.1 - .9*(r.random() < .4); pipe(m, [(o, y, z1), (o, y, k)], .008, 'matte', (.03, .03, .03), 3); turned(m, [(.015, .13), (.12, .02), (.135, -.06)], (o, y, k), 'matte', c, 7); ball(m, (o, y, k - .06), .06, 'glow', 5, 3)
        r.random() < .6 and pipe(m, [(-2.6, y0 + .1, z1 - .3), (-2.6, y1 - .1, z1 - .3)], .17, 'steel', (.42, .43, .43), 8)
    for i in range(busy):
        y = y0 + (y1 - y0)*(i + .5 + r.uniform(-.2, .2))/busy; o = r.uniform(-1.9, -1.0); w = .38; q = t((o, y, 0)); c = r.choice([(.80, .78, .74), (.80, .78, .74), (.32, .17, .09), (.45, .05, .04)]); bx(m, o - w, o + w, y - w, y + w, z0 + .46 if c[0] > .7 else z0 + .70, z0 + .75, 'cloth', mul(c, q), 0, False)
        for g in (-1, 1): e = y + g*(w + .22); cc = mul(r.choice([(.20, .11, .06), (.05, .05, .055), (.34, .22, .12)]), q); d = r.uniform(-.06, .06); bx(m, o - .2 + d, o + .2 + d, e - .2, e + .2, z0 + .41, z0 + .45, 'matte', cc); bx(m, o - .2 + d, o + .2 + d, e + g*.18 - .012, e + g*.18 + .012, z0 + .62, z0 + .90, 'matte', cc); [bar(m, (o + d + x, e + h*.18, z0), (o + d + x, e + h*.18, z0 + (.90 if h == g else .41)), .032, .032, 'matte', cc, caps=False) for x in (-.18, .18) for h in (-1, 1)]
        if r.random() < .75: k = z1 - r.uniform(.5, .9); pipe(m, [(o, y, z1), (o, y, k)], .008, 'matte', (.03, .03, .03), 3); turned(m, [(.015, .13), (.10, .02), (.115, -.05)], (o, y, k), 'matte', mul(r.choice([(.08, .08, .08), (.5, .1, .05), (.6, .55, .45)]), .9), 7); ball(m, (o, y, k - .06), .055, 'glow', 5, 3)
def blinds(m, a, b, r, n):
    """Roller blinds and curtains behind the upper windows, every one drawn differently."""
    w = (b - a)/n
    for i in range(n):
        if r.random() < .45: z = BAND[1] - .06; h = r.choice((.35, .55, .8, 1.2, 1.7))*r.uniform(.9, 1.1); face(m, [(-.21, a + w*i + .06, z - h), (-.21, a + w*(i + 1) - .06, z - h), (-.21, a + w*(i + 1) - .06, z), (-.21, a + w*i + .06, z)], 'cloth', aged(r.choice([(.62, .58, .50), (.62, .58, .50), (.40, .38, .34), (.34, .20, .14)]), .12, i + a), both=True)
def gable_line(y0, y1, z0=ZE, zr=ZR, z1=None): return [(y0, z0), ((y0 + y1)/2, zr), (y1, z0 if z1 is None else z1)]
def under(line, y):
    k = max(i for i, (a, _) in enumerate(line[:-1]) if a <= y + 1e-6); a, b = line[k], line[k + 1]; return a[1] + (b[1] - a[1])*(y - a[0])/(b[0] - a[0])
def glazed(m, o, line, z0, ys, zs, trim, r, w=.07, deep=.09, skip=lambda y, z: False, flip=False):
    """Glass up to a sloping roof line: uprights ys, rails zs, panes cut to the slope, a frame along the line."""
    g = -1 if flip else 1; up = max(z for _, z in line); Z = [z0] + [z for z in zs if z > z0 + .02] + [up + .1]; Y = sorted(set([line[0][0]] + list(ys) + [y for y, _ in line] + [line[-1][0]]))
    for y in Y: h = under(line, y); h > z0 + .1 and bx(m, o - deep/2, o + deep/2, max(line[0][0], y - w/2), min(line[-1][0], y + w/2), z0, h, 'steel', trim)
    for a, b in zip(line, line[1:]): bar(m, (o, a[0], a[1] - w/2), (o, b[0], b[1] - w/2), deep, w*1.2, 'steel', trim)
    for a, b in zip(Y, Y[1:]):
        k = max(i for i, (y, _) in enumerate(line[:-1]) if y <= (a + b)/2); L = line[k], line[k + 1]
        for p, q in zip(Z, Z[1:]):
            c = clipped([(a, p), (b, p), (b, q), (a, q)], *L)
            if len(c) < 3: continue
            e = [y for y, z in c if z > q - 1e-6]
            if q <= up and e and max(e) - min(e) > .1: lo, hi = min(e), max(e); bx(m, o - deep*.3, o + deep*.3, lo, hi, q - .022, q + .022, 'steel', trim)
            if skip((a + b)/2, (p + q)/2): continue
            e = r.uniform(-.005, .005), r.uniform(-.004, .004); v = [(o + e[0] + e[1]*(z - p), y, z) for y, z in c]; face(m, v[::-1] if flip else v, 'glass')
def roof(m, y0, y1, r, tint, z0=ZE, zr=ZR, o0=.46, o1=-BACK - .35, z1=None, trim='steel'):
    """Tiled slopes with a thick edge, ridge tiles, steel edge boards, dark boarding under the overhang."""
    z1 = z0 if z1 is None else z1; ym = (y0 + y1)/2; t = aged(T[tint], .20, y0)
    for (a, za), (b, zb), f in (((y0, z0), (ym, zr), False), ((y1, z1), (ym, zr), True)):
        L = math.hypot(b - a, zb - za); O = np.linspace(o1, o0, 11); K = np.linspace(0, 1, 4); d = .012*math.sin(y0*7); grid(m, [[(o, a + (b - a)*k, za + (zb - za)*k + .05 - .03*math.sin(k*3.14) + .012*math.sin(o*1.1 + y0)) for k in K] for o in O], 'tile', t, [[(o/SIZE['tile'], k*L/SIZE['tile']) for k in K] for o in O], True, f)
        for o, g in ((o0, 1), (o1, -1)):                 # board, and the row of tile ends over it
            bar(m, (o - g*.02, a, za - .12), (o - g*.02, b, zb - .12), .04, .26, 'steel', aged(T[trim], .15, 3))
            if g > 0:                                          # round tiles lying over the edge, each a little out of line
                P, R_, C = [], [], []; n = round(L/.40)
                for i in range(n):
                    e = r.uniform(-.010, .010); c = mul(T[tint], r.uniform(.62, 1.05))
                    for k, w in ((i/n, .098), ((i + 1)/n - .002, .080)): P.append((o - .035 + e, a + (b - a)*k, za + (zb - za)*k + .055 + e)); R_.append(w); C += [c]*5
                q = len(m.v); tube(m, P, R_, 'tile', 5, True, up=(1, 0, 0)); m.t[q:] = C
        for p, q in ((0, o0), (o1, -BACK)):
            if p < q: v = [(p, a, za - .06), (q, a, za - .06), (q, b, zb - .06), (p, b, zb - .06)]; face(m, v if f else v[::-1], 'plank', T['soffit'])
        for k in (.18, .42, .66, .9) if o0 > 0 else (): y, z = a + (b - a)*k, za + (zb - za)*k; bx(m, 0, o0 - .04, y - .04, y + .04, z - .24, z - .06, 'plank', mul(T['soffit'], .8), 0, False)
    q = [o0 - .02 - i*.42 for i in range(12)]; pts, rad = [], []
    for a, b in zip(q, q[1:]): pts += [(a, ym, zr + .015), (b + .01, ym, zr + .015)]; rad += [.125, .105]
    k = len(m.v); tube(m, pts, rad, 'tile', 6); m.t[k:] = [mul(T[tint], .9 + .1*math.sin(p[0]*9)) for p in m.v[k:]]; pipe(m, [(q[-1], ym, zr + .01), (o1, ym, zr + .01)], .115, 'tile', T[tint], 5)
def frame(m, y0, y1, r, trim, line, o=0., flip=False, rails=(), posts=5, bottom=FLOOR - .1):
    """The steel skeleton that shows in the brick: posts at the borders and between, rails."""
    g = -1 if flip else 1; c = aged(T[trim], .16, y0, (FLOOR, FLOOR + .5), (.62, .45, .35)); s = lambda d0, d1: (min(o + g*d0, o + g*d1), max(o + g*d0, o + g*d1))
    for i, y in enumerate(np.linspace(y0, y1, posts + 1)):
        e = i in (0, posts); w = .10 if e else .045; h = under(line, min(max(y, line[0][0]), line[-1][0])) - .12; bx(m, *s(-.02, .085 if e else .03), y - w, y + w, bottom, h, 'steel', c)
    for z in rails: bx(m, *s(-.02, .035), y0 + .1, y1 - .1, z - .05, z + .05, 'steel', c)
def lowpart(m, y0, y1, code, r, wallmat, trim):
    """Openings of the ground floor. Gives their holes in the wall; draws doors, windows, hatches."""
    a, b = y0 + .42, y1 - .42; w = (b - a)/len(code); holes, i = [], 0; tr = T[trim]
    while i < len(code):
        k = code[i]; j = i
        while j < len(code) and code[j] == k and k not in 'WP': j += 1
        j = max(j, i + 1); p, q = a + w*i + .06, a + w*j - .06; g = r.uniform(-.08, .08)
        if k == 'B': i = j; continue
        z0, z1 = {'W': (FLOOR + .92, HEAD + .1), 'H': (FLOOR + 1.02, HEAD - .1), 'P': (FLOOR + .1, HEAD - .25)}.get(k, (FLOOR, HEAD)); holes.append((p, q, z0, z1))
        if k == 'W': window(m, -.13, p, q, z0, z1, max(2, round((q - p)/.62)), [0, .72, 1], tr, r, open_=.12); bx(m, -.2, .09, p - .05, q + .05, z0 - .06, z0 + .004, 'concrete', mul(T['stone'], .8)); stain(m, r.choice((0, 1, 2)), .013, p, q, z0 - .8, z0 - .05)
        if k == 'D':
            n = max(2, 2*round((q - p)/1.9)); L = (q - p)/n; fan = z1 - .55; window(m, -.12, p, q, fan, z1, n, 1, tr, r)
            for d in range(n):
                y = p + L*d; inn = r.random() < .22
                if inn: e = y if d % 2 else y + L; s = 1 if d % 2 else -1; ang = r.uniform(1.1, 1.45); c = (math.cos(ang), math.sin(ang)); P = lambda t, z: (-.14 - c[1]*L*t, e + s*c[0]*L*t, z); v = [P(0, FLOOR + .03), P(1, FLOOR + .03), P(1, fan), P(0, fan)]; [bar(m, v[x], v[z], .055, .05, 'steel', tr) for x, z in ((0, 1), (1, 2), (2, 3), (3, 0))]; face(m, v, 'glass', both=True)
                else: window(m, -.12, y + .006, y + L - .006, FLOOR + .02, fan - .01, 1, [0, .36, 1] if d % 3 else [0, 1], tr, r, .075, .05); pipe(m, [(-.05, y + (L - .09 if d % 2 == 0 else .09), FLOOR + .9), (-.05, y + (L - .09 if d % 2 == 0 else .09), FLOOR + 1.35)], .013, 'steel', T['alu'], 5)
        if k == 'O':
            for y in (p + .05, q - .05): bx(m, -.2, .02, y - .05, y + .05, FLOOR, z1, 'steel', tr)
            bx(m, -.2, .03, p, q, z1 - .22, z1, 'steel', tr)
            for s, e in ((1, p + .12), (-1, q - .12)):           # leaves folded back into the opening
                for d in range(2): y = e + s*(.06 + .09*d); v = [(-.22, y, FLOOR + .03), (-1.05, y + s*.03, FLOOR + .03), (-1.05, y + s*.03, z1 - .3), (-.22, y, z1 - .3)]; [bar(m, v[x], v[z], .05, .05, 'steel', tr) for x, z in ((0, 1), (1, 2), (2, 3), (3, 0))]; face(m, v, 'glass', both=True)
        if k == 'H':
            bx(m, -.45, .22, p - .04, q + .04, z0 - .05, z0 + .012, 'plank', (1.0, .85, .7), .008); n = max(2, round((q - p)/1.5)); window(m, -.14, p, q, z1 - .62, z1, n*3, 1, tr, r)
            for y in np.linspace(p, q, n + 1)[1:-1]: bx(m, -.18, -.10, y - .03, y + .03, z0, z1 - .6, 'steel', tr)
            for d in range(7): y = r.uniform(p + .2, q - .2); h = r.uniform(.12, .30); turned(m, [(.035, 0), (.036, h*.62), (.013, h*.8), (.013, h)], (-.05 - .2*r.random(), y, z0 + .012), 'gel', r.choice([(.05, .12, .05), (.35, .16, .04), (.5, .48, .42), (.1, .02, .02)]), 6)
        if k == 'P':
            c = mul(r.choice([(.36, .38, .37), (.10, .12, .12), (.42, .33, .25)]), r.uniform(.8, 1.1)); face(m, [(-.10, p, z0), (-.10, q, z0), (-.10, q, z1), (-.10, p, z1)], 'steel', aged(c, .15, y0, (z0, z0 + .5))); n = 3
            for y in np.linspace(p, q, n + 1): bx(m, -.11, -.07, y - .02, y + .02, z0, z1, 'steel', c)
            h = z0 + r.uniform(1.0, 1.2); yy = p + .25; [bx(m, -.095, -.065, yy + d*.62, yy + d*.62 + .46, h, h + .66, 'matte', t, .004) for d, t in enumerate([(.72, .70, .64), (.045, .05, .05), (.42, .05, .035)][:max(1, int((q - p - .3)/.62))])]
        i = j
    return holes
def awning(m, y0, y1, z, out, drop, tint, r, arms=2, sag=.035, valance=.20, o=.06, striped=None):
    """Cloth from a roller box out to a bar on folding arms; hangs a little between them, faded where the sun stands."""
    n = max(3, round((y1 - y0)/.55)); Y = np.linspace(y0, y1, n + 1); K = (0, .33, .66, 1.); f = aged(tint, .13, y0*3); g = lambda p: mul(f(p), 1.12 if p[2] > z - drop*.4 else .94)
    P = [[(o + out*k, y, z - drop*k - sag*math.sin(k*3.14)*(1 + .5*math.sin((y - y0)*2.7)) + .012*math.sin(y*11)*k) for y in Y] for k in K]; cloth_sheet(m, P, g); e = o + out; h = z - drop
    cloth_sheet(m, [[(e + .012*math.sin(y*9 + k), y, h - valance*k - .02*(k == 1)*(j % 2)) for j, y in enumerate(Y)] for k in (0, 1)], mul(tint, .92)); bx(m, o - .05, o + .10, y0 - .05, y1 + .05, z - .06, z + .09, 'steel', T['rail'], .015); pipe(m, [(e, y0, h), (e, y1, h)], .022, 'steel', T['rail'], 6, True)
    for y in np.linspace(y0 + .25, y1 - .25, arms): s = 1 if y < (y0 + y1)/2 else -1; k = (o + out*.45, y + s*.35, z - .22 - drop*.5); bar(m, (o, y, z - .20), k, .03, .045, 'steel', T['rail']); bar(m, k, (e, y + s*.1, h - .03), .03, .04, 'steel', T['rail'])
def lampwall(m, y, z, r, k=0):
    """Outdoor lamps by the doors: bulkhead or a floodlight on an arm (photos 5, 28)."""
    if k % 2: bar(m, (.02, y, z), (.42, y, z + .12), .025, .025, 'steel', T['steel']); bx(m, .36, .50, y - .11, y + .11, z + .02, z + .17, 'steel', T['black'], .01); face(m, [(.505, y - .09, z + .04), (.505, y + .09, z + .04), (.505, y + .09, z + .15), (.505, y - .09, z + .15)], 'glow')
    else: bx(m, .0, .05, y - .06, y + .06, z - .09, z + .09, 'steel', T['black'], .01); ball(m, (.10, y, z), (.055, .055, .085), 'globe', 8, 5)
def sign(name, y0, y1, z0, z1, board, words, r, o=.13, edge=(.04, .04, .045), frame_=True):
    """A shop sign: its own object, brand_<shop>. words: (text, y, z, size, tint, font)."""
    m = Mesh(); board is not None and bx(m, o - .05, o, y0, y1, z0, z1, 'steel', aged(board, .06, y0), .008)
    if frame_ and board is not None: [bx(m, o - .055, o + .012, a, b, p, q, 'steel', edge) for a, b, p, q in ((y0 - .03, y0, z0 - .03, z1 + .03), (y1, y1 + .03, z0 - .03, z1 + .03), (y0, y1, z0 - .03, z0), (y0, y1, z1, z1 + .03))]
    for s, y, z, size, tint, font in words: text(m, s, y, z, size, o + .008, 'matte', font, 0, 1, tint=tint)
    return {'brand_' + name: m}
def roofthings(m, what, y0, y1, r):
    """Fans, flues, skylights on the tiles (photos 5, 28, 30)."""
    ym = (y0 + y1)/2; at = lambda y: ZE + (ZR - ZE)*(1 - abs(y - ym)/((y1 - y0)/2)); g = aged((.50, .50, .46), .2, y0)
    for w in what:
        if w == 'boxes':
            for i in range(2):
                y, o = y1 - 1.5 - i*.1, -3.2 - i*1.7; z = at(y) + .25; bx(m, o - .7, o + .7, y - .65, y + .65, z + .15, z + 1.15, 'steel', mul((.42, .38, .28), r.uniform(.8, 1.1)), .03); [bx(m, o + .702, o + .72, y - .58, y + .58, z + .24 + d*.11, z + .28 + d*.11, 'steel', (.16, .15, .12), 0, False) for d in range(8)]; [bar(m, (o + a, y + b, z - .5), (o + a, y + b, z + .15), .05, .05, 'steel', T['rail']) for a in (-.6, .6) for b in (-.55, .55)]
        if w == 'chimney': turned(m, [(.13, 0), (.13, 1.0), (.17, 1.02), (.17, 1.08), (.11, 1.1), (.11, 1.18), (.19, 1.22), (.02, 1.3)], (-1.2, ym + .25, ZR - .1), 'rust', (1.0, .95, .9), 9)
        if w == 'pipe': y = y0 + 2.2; z = at(y); pipe(m, [(-3, y, z - .1), (-3, y, z + .75), (-2.85, y, z + 1.0), (-2.4, y, z + 1.1)], .24, 'steel', g, 9); turned(m, [(.27, 0), (.27, .06)], (-3, y, z + .6), 'steel', g, 9)
        if w == 'cowl': y = y1 - 2.3; z = at(y); turned(m, [(.26, 0), (.26, .9), (.42, 1.1), (.42, 1.25), (.2, 1.45), (.2, 1.9), (.3, 1.95), (.02, 2.1)], (-4, y, z - .05), 'steel', (.55, .56, .55), 10)
        if w == 'skylight':
            for i in range(3): a, b, o = y0 + 1.6, y0 + 3.4, -2 - i*1.6; v = [(o, a, at(a) + .16), (o, b, at(b) + .16), (o - 1.3, b, at(b) + .16), (o - 1.3, a, at(a) + .16)]; face(m, v[::-1], 'glass'); [bar(m, v[p], v[q], .07, .09, 'steel', T['steel']) for p, q in ((0, 1), (1, 2), (2, 3), (3, 0))]
def house(m, i, s, r):
    """One bay to the water."""
    y0, y1 = BAYS[i], BAYS[i + 1]; line = gable_line(y0, y1); mat, tn = WALL[s['wall']]; tint = soot(T[tn], i); trim = s['trim']; tr = T[trim]; a, b = y0 + .30, y1 - .30; holes = lowpart(m, y0, y1, s['low'], r, mat, trim); L = [(y0, ZE - .06), ((y0 + y1)/2, ZR - .06), (y1, ZE - .06)]
    if s.get('gable'):                                         # glass up to the ridge, an open gallery below it (photos 17, 28)
        w = 1.75; holes += [(a + w, b - w, -2.9, BAND[1])]; top = [(y, z) for y, z in L]; wall(m, 0, [(y0, -.62), (y1, -.62)], FOOT, holes, mat, tint); glazed(m, -.02, [(y0 + .1, ZE - .1), ((y0 + y1)/2, ZR - .12), (y1 - .1, ZE - .1)], -.58, np.linspace(y0 + .1, y1 - .1, 9), (.35, 1.3), tr, r)
        window(m, -.16, a + w, b - w, -1.75, BAND[1], 10, 2, tr, r, thick=5); bx(m, -.12, .16, a + w - .1, b - w + .1, -3.02, -2.86, 'steel', tr); [pipe(m, [(.10, a + w, z), (.10, b - w, z)], .014, 'steel', tr, 5) for z in (-2.6, -2.35, -2.1)]; pipe(m, [(.10, a + w, -1.86), (.10, b - w, -1.86)], .024, 'steel', tr, 6); [bar(m, (.10, y, -2.9), (.10, y, -1.86), .012, .05, 'steel', tr) for y in np.linspace(a + w, b - w, 7)]
        posts = 0
    else:
        band = (a, b, *BAND); holes += [band]
        if s.get('eye'): e = ((y0 + y1)/2, 1.05)
        if s.get('tall'): c = (y0 + y1)/2; holes += [(c - 1.0, c + 1.0, -.35, 1.45)]; window(m, -.12, c - 1.0, c + 1.0, -.35, 1.45, 2, 2, tr, r); [bx(m, .0, .03, c + q - .95, c + q + .95, -.4, .72 if abs(q) > 1 else 1, 'steel', aged((.30, .33, .36), .1, q), 0, False) for q in (-2.05, 2.05)]
        wall(m, 0, L, FOOT, holes, mat, tint); c, l, k = s['band']; window(m, -.12, a, b, *BAND, c, l, tr, r, thick=k, open_=.10 if s['band'][0] < 9 else .03); blinds(m, a, b, r, 4); bx(m, -.02, .07, y0 + .1, y1 - .1, BAND[0] - .14, BAND[0], 'steel', tr); bx(m, -.02, .09, y0 + .1, y1 - .1, BAND[1], BAND[1] + .13, 'steel', tr); posts = 5
        if s.get('eye'):
            y, z = e; ring = [(math.cos(t), math.sin(t)) for t in np.arange(20)*math.tau/20]; pipe(m, [(.03, y + .43*p, z + .43*q) for p, q in ring + ring[:1]], .045, 'steel', tr, 5); face(m, [(.012, y + .42*p, z + .42*q) for p, q in ring], 'matte', (.03, .034, .036)); [bx(m, .012, .035, y - math.sqrt(max(.01, .16 - d*d)), y + math.sqrt(max(.01, .16 - d*d)), z + d - .022, z + d + .012, 'steel', mul(tr, .8), 0, False) for d in np.linspace(-.34, .34, 9)]
    frame(m, y0, y1, r, trim, line, 0, False, (HEAD + .17,), 5, HEAD + .15 if not s.get('gable') else BAND[1]); [bx(m, -.02, .085, y - .10, y + .10, FLOOR - .1, HEAD + .2, 'steel', aged(tr, .16, y, (FLOOR, FLOOR + .5), (.62, .45, .35))) for y in (y0, y1)]
    y = y0 + .24; pipe(m, [(.30, y - .15, ZE - .12), (.12, y, ZE - .5), (.12, y, FLOOR + .15), (.24, y, FLOOR + .03)], .05, 'steel', mul(T['rail'], r.uniform(.6, 1.1)), 7); [bx(m, 0, .17, y - .065, y + .065, z, z + .035, 'steel', T['steel']) for z in (-1.4, -3.3, -5.2)]
    busy = 3 if s['low'].count('B') < 3 else 2; room(m, y0 + .12, y1 - .12, FLOOR + .01, HEAD + .12, r, busy=busy); room(m, y0 + .12, y1 - .12, -3.2, BAND[1] + .25, r, busy=2, upper=True)
    if 'awn' in s:
        c, kind = s['awn']; c = T[c]; n = {'long': 1, 'pair': 2, 'strip': 1, 'flaps': 4}[kind]; w = (b - a)/n
        for d in range(n):
            p, q = a + w*d + .05, a + w*(d + 1) - .05
            if kind == 'flaps':                                 # stiff white flaps, each at another angle, one or two shut
                g = r.choice((.35, .6, .75, .85)); z = BAND[1] - .02; v = [(.08, p, z), (.08, q, z), (.08 + .85*math.sin(g), q, z - .85*math.cos(g)), (.08 + .85*math.sin(g), p, z - .85*math.cos(g))]; cloth_sheet(m, [v[:2], v[3:1:-1]], aged(T['offwhite'], .12, p)); [bar(m, v[x], v[y], .035, .035, 'steel', T['white']) for x, y in ((1, 2), (2, 3), (3, 0))]; bar(m, (.03, p + .05, BAND[0] + .75), v[3], .025, .025, 'steel', T['white']); bar(m, (.03, q - .05, BAND[0] + .75), v[2], .025, .025, 'steel', T['white'])
            else: awning(m, p, q, BAND[1] + .16, *{'long': (1.15, .62), 'pair': (1.0, .5), 'strip': (.45, .30)}[kind], c, r, 4 if kind == 'long' else 3 if kind == 'pair' else 5, valance=.16)
    if 'lowawn' in s:
        cs = [T['red'], T['yellow'], T['green']] if s['lowawn'] == 'three' else [T[s['lowawn']]]*2; n = len(cs); w = (b - a - 1.6)/n
        for d, c in enumerate(cs): awning(m, a + .8 + w*d + .05, a + .8 + w*(d + 1) - .05, HEAD + .42, 1.5, .5, c, r, 2)
    roofthings(m, s.get('roof', ()), y0, y1, r)
    for d in range(3): y = r.uniform(y0 + .8, y1 - 1.8); stain(m, r.randrange(3), .014, y, y + r.uniform(.8, 1.5), HEAD - .1 if d else ZE - .5, (BAND[0] - .16) if d else (under(line, y) - .25 if under(line, y) > ZE + .4 else ZE + .1), r.random() < .5)
    for y in np.arange(y0 + .1, y1 - 1.2, 1.3): any(h[0] < y + .6 < h[1] and h[2] < FLOOR + .3 for h in holes) or stain(m, 3, .015, y, y + 1.3, FLOOR - .03, FLOOR + .55, r.random() < .5)
    for d, y in enumerate((y0 + 1.0, y1 - 1.0)): lampwall(m, y, HEAD - .25, r, i + d)
    if r.random() < .7: y = y1 - .75; bx(m, .0, .10, y - .11, y + .11, FLOOR + 1.3, FLOOR + 1.6, 'steel', (.55, .54, .50), .008); pipe(m, [(.03, y, FLOOR + 1.6), (.03, y, HEAD - .1), (.03, y - .5, HEAD - .02)], .012, 'steel', (.35, .35, .34), 4)
def butterfly(m, r):
    """Bay 3: glass from floor to an upturned roof with a deep rusty-brown edge (photo 5)."""
    y0, y1 = BAYS[3], BAYS[4]; ym, lo, hi = 36.6, 1.6, 2.75; tr = T['steel']; line = [(y0, 2.45), (ym, .42), (y1, 2.45)]; ys = list(np.linspace(y0, ym, 4)) + list(np.linspace(ym, y1, 5))[1:]
    glazed(m, 0, line, FLOOR + .55, ys, (-4.9, -3.25, -1.75, -.25, 1.2), tr, r, .10, .14); bx(m, -.2, .06, y0, y1, FOOT, FLOOR + .55, 'concrete', aged((.36, .35, .33), .2, 3, (FLOOR, FLOOR + .5)))
    for z in (-3.25, -.25): bx(m, -.14, .12, y0, y1, z - .13, z + .09, 'steel', tr)
    for y in ys: bx(m, -.18, .10, y - .08, y + .08, FLOOR - .1, under(line, y), 'steel', aged(tr, .15, y))
    room(m, y0 + .1, y1 - .1, FLOOR + .01, -3.35, r, 6.5, 4); room(m, y0 + .1, ym, -3.1, .3, r, 6.5, 3, .8); room(m, ym, y1 - .1, -3.1, .3, r, 6.5, 3, .8)
    brown = aged(T['brown'], .28, 2.); th = lambda y: 1.4 if abs(y - ym) < .1 else .45; e = [(y0 - .5, hi), (ym, lo), (y1 + .5, hi)]; o0, o1 = 1.5, -BACK - 1
    for (a, za), (b, zb) in zip(e, e[1:]):
        Y = np.linspace(a, b, 6); Z = np.linspace(za, zb, 6); D = np.linspace(th(a), th(b), 6); O = np.linspace(o1, o0, 7); grid(m, [[(o, y, z) for y, z in zip(Y, Z)] for o in O], 'steel', brown); grid(m, [[(o, y, z - d) for y, z, d in zip(Y, Z, D)] for o in O], 'steel', mul(T['brown'], .7), flip=True)
        for o, f in ((o0, False), (o1, True)): grid(m, [[(o, y, z - d*k) for k in (1, .5, 0)] for y, z, d in zip(Y, Z, D)], 'steel', brown, flip=f)
        for y, z, d in list(zip(Y, Z, D))[1:-1]: bx(m, o0, o0 + .012, y - .015, y + .015, z - d, z, 'steel', mul(T['brown'], .55), 0, False)          # joints of the sheets
        for k in range(4): y = min(a, b) + (abs(b - a) - 1.3)*(k + r.random()*.6)/4; z = za + (zb - za)*(y + .6 - a)/(b - a); stain(m, r.choice((0, 2, 4)), o0 + .02, y, y + 1.3, z - .5, z - .03)
    for y, z, f in ((e[0][0], hi, False), (e[2][0], hi, True)): grid(m, [[(o, y, z - .45), (o, y, z)] for o in np.linspace(o1, o0, 7)], 'steel', brown, flip=not f)
    bx(m, .5, .9, 33.6, 34.3, 1.0, 1.5, 'steel', T['black'], .02)                 # a loudspeaker under the edge
    awning(m, y0 + .6, ym - .5, -3.05, 1.5, .5, T['dark'], r, 3)
def white_house(m, r):
    """Bay 11: three white gables on one front, small, large, small; flaps over the windows, a long blind below (photos 28, 37)."""
    y0, y1 = BAYS[11], BAYS[12]; a, b = y0 + 5.2, y1 - 5.2; tr = T['white']; w = aged((.92, .91, .86), .07, 11, (FLOOR - .1, FLOOR + .6), (.70, .64, .55), (ZE + 3, ZE + 1))
    for p, q, zr, n in ((y0, a, 1.05, 3), (a, b, ZR, 5), (b, y1, 1.05, 3)):
        L = [(p, ZE - .06), ((p + q)/2, zr - .06), (q, ZE - .06)]; band = (p + .22, q - .22, -2.5, -.75); low = (p + .22, q - .22, FLOOR + .02, -3.75); wall(m, 0, L, FOOT, [band, low], 'paint', w, .9, reveal=('paint', mul(T['offwhite'], .85))); window(m, -.10, *band, n, [0, .82, 1], tr, r, .09, .09); window(m, -.12, *low, n*2 if n == 3 else 8, [0, .30, 1], tr, r, .07, .05, 2)
        roof(m, p, q, r, 'tile', ZE, zr, trim='white'); W = (band[1] - band[0])/n; c, z = (p + q)/2, zr - 1.0
        for d in range(n):
            f, g = band[0] + W*d + .06, band[0] + W*(d + 1) - .06; bx(m, -.02, .07, f - .11, f, -2.6, -.6, 'steel', tr)
            if (d + int(p)) % 4: k = r.choice((.45, .6, .7)); z0 = -.72; v = [(.09, f, z0), (.09, g, z0), (.09 + .8*math.sin(k), g, z0 - .8*math.cos(k)), (.09 + .8*math.sin(k), f, z0 - .8*math.cos(k))]; cloth_sheet(m, [v[:2], v[3:1:-1]], aged(T['offwhite'], .1, f)); [bar(m, v[x], v[y], .03, .03, 'steel', tr) for x, y in ((1, 2), (2, 3), (3, 0))]; bar(m, (.05, f + .04, -1.95), v[3], .02, .02, 'steel', tr); bar(m, (.05, g - .04, -1.95), v[2], .02, .02, 'steel', tr)
        ring = [(math.cos(t), math.sin(t)) for t in np.arange(16)*math.tau/16]; pipe(m, [(.02, c + .27*u, z + .27*v) for u, v in ring + ring[:1]], .03, 'steel', tr, 4) if zr < 2 else None; [bx(m, .005, .03, c - .2, c + .2, z + d - .012, z + d + .012, 'steel', mul(tr, .6), 0, False) for d in np.linspace(-.18, .18, 6)] if zr < 2 else None
        bx(m, -.02, .10, p, q, -2.66, -2.52, 'steel', tr); bx(m, -.02, .06, p, q, -3.5, -3.4, 'steel', tr); [bx(m, -.02, .09, y - .08, y + .08, FLOOR - .1, ZE - .1, 'steel', aged(tr, .1, y, (FLOOR, FLOOR + .5))) for y in (p, q)]
        for y in np.arange(p + .5, q - .6, .62): t = r.uniform(-.02, .02); [bx(m, .0, .022, y + d, y + d + .06, -3.32, -2.78, 'steel', mul(tr, .9), 0, False) for d in (0, .2)]; bx(m, .0, .03, y - .02, y + .30, -3.08, -3.02, 'steel', mul(tr, .9), 0, False)          # carved border between the floors
        stain(m, r.randrange(3), .013, p + .3, p + 1.7, -3.4, -2.7); room(m, p + .12, q - .12, FLOOR + .01, -3.55, r, busy=3); room(m, p + .12, q - .12, -3.3, -.45, r, busy=2, upper=True)
    n = 6
    for k in range(n): W = (y1 - y0 - .3)/n; awning(m, y0 + .15 + W*k + .03, y0 + .15 + W*(k + 1) - .03, -3.5 + r.uniform(-.01, .01), 1.55, .62, T['canvas'], r, 2)
def punched(m, r):
    """Bay 19: a painted brick front with single windows, letters down its corner (photo 11)."""
    y0, y1 = BAYS[19], BAYS[20]; L = [(y0, ZE - .06), ((y0 + y1)/2, ZR - .06), (y1, ZE - .06)]; tint = soot(T['orange'], 19); c = (y0 + y1)/2; holes = [(c - 1.2, c + 1.2, -.95, .75), (c - 2.6, c - 1.7, -.7, .55), (y0 + .5, y0 + 3.6, -3.1, -1.75), (y0 + 4.4, y1 - 2.0, -3.1, -1.75), *lowpart(m, y0, y1 - 1.2, 'BDDDW', r, 'paint', 'steel')]
    wall(m, 0, L, FOOT, holes, 'paint', tint); [window(m, -.13, *h, max(2, round((h[1] - h[0])/.8)), 1, T['steel'], r, open_=.2) for h in holes[:4]]
    for h in holes[:4]: bx(m, -.18, .07, h[0] - .06, h[1] + .06, h[2] - .07, h[2], 'concrete', mul(T['stone'], .85)); stain(m, r.randrange(3), .013, h[0], h[1], h[2] - .75, h[2] - .06)
    awning(m, y0 + .4, y0 + 3.7, -1.6, .9, .55, T['canvas'], r, 2); awning(m, y0 + 4.3, y1 - 1.9, -1.6, .9, .55, T['canvas'], r, 3); awning(m, c - 1.3, c + 1.3, .92, .8, .3, T['canvas'], r, 2); awning(m, y0 + 1.5, y1 - 2.4, HEAD + .3, 1.9, .55, T['red'], r, 3)
    ring = [(math.cos(t), math.sin(t)) for t in np.arange(18)*math.tau/18]; pipe(m, [(.03, c + .36*p, 1.45 + .36*q) for p, q in ring + ring[:1]], .04, 'steel', T['rail'], 5); face(m, [(.012, c + .35*p, 1.45 + .35*q) for p, q in ring], 'glass')
    room(m, y0 + .12, y1 - .12, FLOOR + .01, HEAD + .1, r); room(m, y0 + .12, y1 - .12, -3.4, -1.3, r); room(m, c - 3, c + 3, -1.1, .9, r, 4, 1); [bx(m, -.02, .085, y - .09, y + .09, FLOOR - .1, ZE - .1, 'steel', T['steel']) for y in (y0, y1)]; bx(m, -.02, .04, y0, y1, -3.42, -3.32, 'steel', T['steel']); [lampwall(m, y, HEAD - .3, r, k) for k, y in enumerate((y0 + .9, y1 - 1.0))]
def ends(m, r):
    """Side walls at both ends of the row and the small ones between the bays at the roof."""
    y = BAYS[0]
    for (y, f, t, mat) in ((BAYS[0], 1, T['brick2'], 'brick'), (BAYS[-1], 0, T['orange'], 'paint')): grid(m, [[(o, y, z) for z in np.linspace(FOOT, ZE + .05, 7)] for o in np.linspace(-BACK, 0, 12)], mat, soot(t, 40 + f), flip=not f)
SIGNS = lambda r: {**sign('docapeixe', 48.0, 50.6, .15, 1.25, (.16, .012, .016), [('doca', 49.0, .72, .42, (.80, .78, .74), 'Arial Rounded Bold.ttf'), ('peixe', 49.05, .32, .40, (.80, .78, .74), 'Arial Rounded Bold.ttf')], r), **sign('donpomodoro', 57.2, 60.6, -.35, .75, (.02, .02, .02), [('Don', 58.8, .22, .56, (.80, .78, .74), 'Times New Roman Bold.ttf'), ('POMODORO', 58.9, -.16, .30, (.80, .78, .74), 'Times New Roman.ttf')], r),
    **sign('5oceanos', 67.6, 70.2, .25, 1.0, (.70, .69, .65), [('5 OCEANOS', 68.9, .5, .36, (.03, .10, .22), 'Arial Bold.ttf')], r), **sign('espacodocas', 95.9, 98.8, -3.35, -2.72 - .02, (.74, .73, .70), [('ESPAÇO DOCAS', 97.35, -3.12, .30, (.09, .09, .10), 'Arial.ttf')], r), **sign('capricciosa', 0, 0, 0, 0, None, [('Capricciosa', 126.2, .05, .95, (.02, .02, .022), 'Brush Script.ttf'), ('pizza & pasta', 127.6, -.32, .24, (.25, .24, .23), 'Arial.ttf')], r, .04),
    **sign('havana', 197.4, 199.4, HEAD - 1.0, HEAD - .45, (.30, .035, .025), [('HAVANA', 198.4, HEAD - .85, .36, (.80, .72, .52), 'Times New Roman Bold.ttf')], r), **sign('nasdocas', 0, 0, 0, 0, None, [(c, 220.5, -.55 - i*.56, .46, (.72, .44, .10), 'Arial Bold.ttf') for i, c in enumerate('NAS DOCAS') if c != ' '], r, .05)}
def front():
    out = {}; r = random.Random(77)
    for name, ids in (('row_a', range(0, 7)), ('row_b', range(7, 14)), ('row_c', range(14, 20))):
        m = out[name] = Mesh()
        for i in ids:
            if i == 3: butterfly(m, r)
            elif i == 11: white_house(m, r)
            else: roof(m, BAYS[i], BAYS[i + 1], r, S.get(i, {}).get('tile', 'tile' if i % 3 else 'tile2')); punched(m, r) if i == 19 else house(m, i, S[i], r)
    ends(out['row_c'], r); out.update(SIGNS(r)); return out
def steps():
    out = front(); from near_ends import gables, back; out.update(gables()); out.update(back()); return out
def walk():
    """Fronts, back and ends stop one; the open doors do too, the rooms are only to look into."""
    e = GLASS[-1]; return [], [(.02, 1.4, .02, 223.4, -8, 3), (-.55, 223.4, -.55, e, -8, 3), (-BACK, 1.4, -BACK, 227.6, -8, 3), (-13.3, 227.6, -6.9, e, -8, 3), (0, 1.4, -BACK, 1.4, -8, 3), (-6.9, e, -.6, e, -8, 3), (-5, e + 5, -.7, e + 5, -8, 3), (-.7, e, -.7, e + 5, -8, 3)]
