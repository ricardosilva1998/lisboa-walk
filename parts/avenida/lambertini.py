# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Palacete Lambertini (Nicola Bigaglia, 1901), Avenida da Liberdade 166, as in 2022. Measures, sources, guesses: lambertini.md. Shared tools and options: houses.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/lambertini.py -- --shot photo,front,avenue        lambertini.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = 48.15 - o), y = 300.5 - s (southwards, to the right seen from the avenue), z up."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses import *
start('lambertini', 'east', 300.5, 48.15)
E, FOOT, C1, C3 = 12.3, 14.9, 1.68, 10.79                                    # width, foot of the walls under the pavement, middle of the side bays
GREY, ROUGH, PLA, OAK = (.56, .555, .535), (.55, .545, .525), (.66, .60, .46), (.115, .048, .019)
PIER = ((2.75, 3.85), (8.40, 9.48)); TRI = (4.66, 6.11, 7.56); COLS = (5.385, 6.835)      # wide piers, middles of the three windows, columns between them
BAL = (3.03, 3.67, 5.48, 6.88, 8.60, 9.20); LOG = (3.0, 3.62, 5.40, 6.86, 8.55, 9.17)     # posts of the balcony, columns of the loggia
ARC = [(0, -.02), (.36, -.02), (.36, .05), (.30, .10), (.24, .10), (.20, .06), (.03, .06), (0, .03)]
S = dict(tint=GREY)

def serliana():      # one opening: two side lights and the arched middle
    a = bow(6.10, 1.86, 20.5, 20.85); return [(8.10, 17.92), (8.10, 20.5), *a, (4.10, 20.5), (4.10, 17.92)]
def triple():
    q = [(8.145, 22.9)]
    for c in TRI[::-1]: q += bow(c, 1.17, 26.1, 26.1, L(14, 5))
    return q + [(4.075, 22.9)]
G1, G3, F1, F3 = bow(C1, 1.46, 18.87, 20.78), bow(C3, 1.46, 20.36, 20.92), bow(C1, 1.16, 23.9, 26.1), bow(C3, 1.16, 23.9, 26.1)
DOOR = rect(C3, 1.5, 15.96, 19.5); T1, T3 = rect(C1, 1.05, 28.1, 29.95), rect(C3, 1.05, 28.1, 29.95); T2 = [rect(c, 1.10, 28.1, 29.95) for c in TRI]
def walls(m):
    pane(m, [(0, FOOT), (2.8, FOOT), (2.8, 30.6), (0, 30.6)], [G1, F1, T1], 0, 'stone', GREY); pane(m, [(3.8, 17.4), (8.45, 17.4), (8.45, 30.6), (3.8, 30.6)], [serliana(), triple(), *T2], 0, 'stone', GREY); pane(m, [(9.4, FOOT), (E, FOOT), (E, 30.6), (9.4, 30.6)], [DOOR, G3, F3, T3], 0, 'stone', GREY)
    for h, d in ((G1, .34), (G3, .30), (F1, .30), (F3, .30), (T1, .22), (T3, .22), (serliana(), .42), (triple(), .36), (DOOR, .42), *[(t, .22) for t in T2]): hole(m, h, 0, -d, 'stone', GREY)
    for y0, y1 in PIER: ashlar(m, .12, y0, y1, 17.9, 21.62, .52, GREY); ashlar(m, .12, y0, y1, 22.4, 27.0, .52, GREY); ashlar(m, .10, y0 + .03, y1 - .03, 27.85, 30.6, .55, GREY)
    lo = [18.42, 18.95, 19.48, 20.0, 21.35, 21.9]; hi = [23.35, 23.62, 24.2, 24.75, 25.3, 25.85, 26.45]
    joints(m, 0, 0, 2.75, lo, [(.55, 2.8, 20.7, 22.2), (.93, 2.43, 18, 20.8)], GREY); joints(m, 0, 9.48, E, lo[4:], [(9.6, 12., 20, 22.3)], GREY); joints(m, 0, 11.85, E, lo[:4], (), GREY)
    for c, a, b in ((C1, 0, 2.75), (C3, 9.48, E)): joints(m, 0, a, b, hi, [(c - .95, c + .95, 23.1, 23.95), (c - .82, c + .82, 23.9, 25.9), (c - .9, c + .9, 25.8, 27.1)], GREY, .022); joints(m, 0, a, b, [28.5, 29.1, 29.7], [(c - .8, c + .8, 27, 31)], GREY)
    ends = lambda t, n: (pane(t, [(0, 13.6), (n, 13.6), (n, 31.2), (0, 31.2)], [], 0, 'plain', PLA)); on(m, (-28.3, .12), (0, 0), ends); face(m, 0, E - .001, E, FOOT, 31.)
def plinth(m):
    side, mid = rect(4.32, .68, 16.38, 17.06), segment(6.16, 1.56, 16.38, 16.84, .18); right = rect(7.95, .70, 16.38, 17.06)
    pane(m, [(0, FOOT), (9.6, FOOT), (9.6, 17.45), (0, 17.45)], [side, mid, right], .05, 'stone', mul(GREY, .92)); [(hole(m, h, .05, -.22, 'stone', mul(GREY, .8)), pane(m, h, [], -.22, 'matt', DARK)) for h in (side, mid, right)]
    for y0, y1 in ((0, .92), (2.45, 3.92), (4.78, 5.30), (7.02, 7.52), (8.40, 9.60), (.92, 2.45)):
        for z0, z1 in L(((FOOT, 16.73), (16.77, 17.42)), ((FOOT, 17.42),)): bar(m, 0, .15 if y0 != .92 else .10, y0 + .008, y1 - .008, z0, z1, 'rough', mul(ROUGH, 1 + RND.uniform(-.05, .05)), b=.018)
    for h in (side, mid, right): y = [p[0] for p in h]; bar(m, 0, .13, min(y) - .02, max(y) + .02, 16.10, 16.37, b=.02, **S); n = L(round((max(y) - min(y)) / .115), 0); [tube(m, [(-.02, q, z) for z in (16.38, 16.6, 16.8, 17.0)], .011, 'paint', 5, tint=IRON) for q in np.linspace(min(y), max(y), n + 1)[1:-1]]; FAR or [bar(m, -.03, 0, min(y), max(y), z, z + .02, 'paint', IRON) for z in (16.5, 16.82)]
    moulding(m, [(0, 0), (0, 9.72)], [(.05, 17.40), (.22, 17.44), (.22, 17.54), (.15, 17.60), (.15, 17.86), (0, 17.92)], **S)
    for s in (-1, 1): q = ccw([(6.14 + s * a, z) for a, z in ((.22, 17.03), (.56, 16.98), (.78, 17.94), (.25, 17.94))]); slab(m, q, (), .02, .25, 'rough', ROUGH, back=False)
    console(m, 6.14, .40, 17.02, 17.92, .05, .52, GREY); bar(m, 0, .50, 5.88, 6.40, 17.90, 18.02, b=.02, **S); bar(m, 0, .42, 5.95, 6.33, 18.02, 18.93, b=.015, **S); FAR or bar(m, 0, .47, 5.91, 6.37, 18.93, 19.06, b=.03, **S)
    if not FAR:
        bar(m, .42, .432, 6.0, 6.28, 18.12, 18.85, tint=mul(GREY, .82)); [tube(m, [(.435, 6.14, 18.2 + .13 * i), (.455, 6.14 + s * .05, 18.25 + .13 * i), (.44, 6.14 + s * .10, 18.24 + .13 * i)], [.022, .03, .008], 'stone', 5, tint=GREY, up=(1, 0, 0)) for i in range(5) for s in (-1, 1)]; [lathe(m, [(0, -.05), (.05, -.03), (.055, .02), (0, .05)], (.38, y, 19.09), 'stone', 8, GREY) for y in (5.98, 6.06, 6.14, 6.22, 6.30)]
def keystone(m, c, z0, z1, head):
    """Bracket on top of an arch; head: a lion or a woman's face in rough shape."""
    console(m, c, .32, z0, z1, .02, .30, GREY, not head)
    if head and not FAR:
        z = (z0 + z1) / 2 + .06; ball(m, (.27, c, z), (.13, .115, .155), 'stone', 12, 9, GREY); ball(m, (.37, c, z - .02), (.045, .028, .06), 'stone', 8, 6, GREY); ball(m, (.34, c, z - .09), (.06, .06, .035), 'stone', 8, 5, mul(GREY, .85)); [ball(m, (.355, c + s * .05, z + .03), (.03, .03, .018), 'stone', 7, 5, mul(GREY, .55)) for s in (-1, 1)]
        for a in np.arange(-40, 221, 26): w = math.radians(a); ball(m, (.24, c + .145 * math.cos(w), z + .17 * math.sin(w)), (.08, .055, .06), 'stone', 7, 5, mul(GREY, .92))
def arches(m):
    for c, w, zs in ((C1, 1.46, 20.78), (C3, 1.46, 20.92), (6.10, 1.86, 20.85)): FAR and ring(m, bow(c, w, zs, zs, 4), bow(c, w + .7, zs, zs, 4), 0, .08, **S) or FAR or sweep(m, bow(c, w, zs, zs, 28), ARC, 'stone', GREY)
    for c in (C1, C3, *TRI): FAR and ring(m, bow(c, 1.16, 26.1, 26.1, 4), bow(c, 1.70, 26.1, 26.1, 4), 0, .08, **S) or FAR or sweep(m, bow(c, 1.16, 26.1, 26.1, 24), [(a * .78, b) for a, b in ARC], 'stone', GREY)
    keystone(m, C1, 21.42, 22.26, False); keystone(m, C3, 21.52, 22.34, False); keystone(m, 6.10, 21.72, 22.46, True); [keystone(m, c, 26.62, 27.24, True) for c in L((C1, C3, *TRI), ())]
    imp = [(0, 20.58), (.05, 20.60), (.05, 20.68), (.13, 20.74), (.13, 20.80), (0, 20.84)]; [moulding(m, [(0, a), (0, b)], imp, **S) for a, b in ((0, .95), (2.41, 2.75))]
    ent = [(0, 20.46), (.10, 20.47), (.10, 20.60), (.13, 20.62), (.13, 20.70), (.22, 20.76), (.22, 20.83), (0, 20.87)]; [moulding(m, [(0, a), (0, b)], ent, **S) for a, b in ((3.86, 5.19), (7.01, 8.39))]
def mosaics(m):
    up = lambda r, a0, a1, c, zs, n=L(12, 4): [(c + r * math.cos(t), zs + r * math.sin(t)) for t in np.linspace(a0, a1, n + 1)]
    def put(line, f):
        n, k = len(m.v), len(m.f); pane(m, ccw(line), [], .012, 'mosaic'); [m.uv.__setitem__(i, [f(*m.v[v][1:]) for v in m.f[i]]) for i in range(k, len(m.f))]
    v = lambda z: 1 - (22.16 - z) / 1.29 * 610 / 1024
    put([(3.88, 20.86), *up(1.12, PI, PI / 2, 6.10, 20.86), (6.10, 22.16), (3.88, 22.16)], lambda y, z: (.5 * (y - 3.88) / 1.12, v(z))); put([(8.38, 20.86), *up(1.12, 0, PI / 2, 6.10, 20.86), (6.10, 22.16), (8.38, 22.16)], lambda y, z: (1 - .5 * (8.38 - y) / 1.12, v(z)))
    line = [(3.88, 26.2)]
    for c in TRI: line += up(.74, math.radians(172), math.radians(8), c, 26.1)
    put(line + [(8.37, 26.2), (8.37, 27.18), (3.88, 27.18)], lambda y, z: ((y - 3.88) / 4.49, 1 - (640 + 253 * (27.18 - z) / 1.1) / 1024)); bar(m, 0, .03, 3.88, 8.37, 22.15, 22.2, **S)
def windows(m):
    def sash(c, w, z0, z1, o, rows=(), tint=WOOD): glass(m, rect(c, w, z0, z1), o, k=.8); leaves(m, c, w, z0, z1, o, tint, rows, .075, .13, .12)
    for c in (C1, *TRI, C3):
        w = 1.16; sash(c, w, 23.9 if c in (C1, C3) else 22.95, 25.5, -.28); bar(m, -.32, -.10, c - w / 2 - .02, c + w / 2 + .02, 25.5, 25.92, tint=mul(GREY, .95), b=.02); a = bow(c, w, 25.92, 26.1); pane(m, a, [], -.26, 'glass', (.25,) * 3); FAR or bar(m, -.26, -.2, c - .55, c + .55, 26.10, 26.16, 'paint', WOOD); border(m, a, -.26, .06, .05, WOOD)
        sash(c, 1.10 if c in TRI else 1.05, 28.1, 29.95, -.2)
    for y in COLS: bar(m, -.34, -.24, y - .15, y + .15, 22.9, 26.12, 'paint', WOOD)
    glass(m, rect(C1, 1.46, 18.87, 20.4), -.32, (1, 3)); border(m, rect(C1, 1.46, 18.87, 20.4), -.32, .07, .06, WOOD); bar(m, -.34, -.10, .94, 2.42, 20.4, 20.72, tint=mul(GREY, .95), b=.02); a = bow(C1, 1.46, 20.72, 20.78); pane(m, a, [], -.30, 'glass', (.3,) * 3); border(m, a, -.30, .05, .05, WOOD)
    bar(m, -.02, .09, .90, 2.46, 18.76, 18.88, b=.02, **S); FAR or [slab(m, rect(C1, 1.5, 17.98, 18.72), [rect(C1, 1.26, 18.1, 18.6)], 0, .045, 'stone', GREY, back=False)]
    a = [(8.10, 17.92), (8.10, 20.5), (4.10, 20.5), (4.10, 17.92)]; [glass(m, rect(c, w, 18.86, 20.42), -.40, q) for c, w, q in ((4.50, .80, (1, 0)), (6.10, 1.90, (1, 2)), (7.70, .80, (1, 3)))]; [border(m, rect(c, w, 18.86, 20.42), -.40, .08, .08, WOOD) for c, w in ((4.50, .80), (6.10, 1.90), (7.70, .80))]
    for c, w in ((4.50, .80), (6.10, 1.90), (7.70, .80)): bar(m, -.42, -.26, c - w / 2, c + w / 2, 17.92, 18.74, tint=mul(GREY, .9)); FAR or slab(m, rect(c, w - .06, 18.0, 18.68), [rect(c, w - .3, 18.12, 18.56)], -.26, -.23, 'stone', GREY, back=False); bar(m, -.42, -.18, c - w / 2, c + w / 2, 18.74, 18.86, b=.02, **S)
    for y in (5.02, 7.18): bar(m, -.42, -.24, y - .13, y + .13, 17.92, 20.5, tint=mul(GREY, .9))
    bar(m, -.42, -.12, 5.16, 7.04, 20.42, 20.66, b=.02, **S); a = bow(6.10, 1.88, 20.66, 20.85); pane(m, a, [], -.38, 'glass', (.25,) * 3); border(m, a, -.38, .06, .06, WOOD)
def column(m, o, y, z0, z1, r, ionic=False, tint=GREY):
    n = L(16, 5); h = z1 - z0; lathe(m, [(0, 0), (r * 1.55, 0), (r * 1.55, .05), (r * 1.4, .09), (r * 1.15, .11), (r * 1.25, .14), (r, .17), (r, h * .4), (r * .86, h - .24), (r * .98, h - .23), (r * .98, h - .20)] if not FAR else [(r, 0), (r * .9, h)], (o, y, z0), 'stone', n, tint)
    if FAR: return
    if ionic:
        lathe(m, [(r * .9, h - .20), (r * 1.2, h - .13)], (o, y, z0), 'stone', n, tint); bar(m, o - r * 1.4, o + r * 1.4, y - r * 1.5, y + r * 1.5, z1 - .06, z1, b=.012, tint=tint, back=True)
        for s in (-1, 1): tube(m, [(o - r * 1.3, y + s * r * 1.35, z1 - .13), (o + r * 1.3, y + s * r * 1.35, z1 - .13)], .055, 'stone', 12, True, tint, up=(0, 0, 1)); tube(m, [(o + r * 1.3, y + s * r * 1.35, z1 - .13), (o + r * 1.42, y + s * r * 1.35, z1 - .13)], .02, 'stone', 8, True, tint, up=(0, 0, 1))
    else: capital(m, o, y, z1 - .20, z1, r, tint)
def capital(m, o, y, z0, z1, r, tint=GREY):
    """Leafy capital: a bell, two rings of leaves that bend out, a plate."""
    if FAR: return
    h = z1 - z0; lathe(m, [(r * .85, 0), (r * .95, h * .6), (r * 1.4, h * .84)], (o, y, z0), 'stone', 10, mul(tint, .8)); bar(m, o - r * 1.5, o + r * 1.55, y - r * 1.55, y + r * 1.55, z1 - h * .16, z1, tint=tint, back=True)
    for k, (a, b, q) in enumerate(((0, .48, 0), (.18, .84, .5))):
        for i in range(8): w = (i + q) * PI / 4; c, s = math.cos(w), math.sin(w); tube(m, [(o + c * r * f, y + s * r * f, z0 + h * z) for f, z in ((.70, a), (1.08, (a + b) / 2), (1.38, b), (1.52, b - .10))], [r * .30, r * .34, r * .26, r * .08], 'stone', 4, tint=tint)
def orders(m):
    cap = lambda *a, **k: FAR or bar(m, *a, **k)
    for y in (5.02, 7.18): column(m, -.04, y, 17.90, 20.47, .115, True)
    for y in COLS: column(m, .0, y, 22.87, 26.12, .105)
    for c in (C1, C3): [(cap(0, .07, c + s * .69 - .10, c + s * .69 + .10, 23.9, 25.82, **S), bar(m, 0, .10, c + s * .69 - .12, c + s * .69 + .12, 25.80, 26.12, b=.02, tint=mul(GREY, .9)), FAR or [tube(m, [(.10, c + s * .69 + q, 25.84), (.13, c + s * .69 + q * 1.1, 25.95), (.17, c + s * .69 + q * 1.3, 26.05)], [.03, .034, .015], 'stone', 5, tint=GREY) for q in (-.075, 0, .075)]) for s in (-1, 1)]
    for y in (3.95, 8.27): bar(m, 0, .07, y - .09, y + .09, 22.87, 25.82, **S); cap(0, .11, y - .11, y + .11, 25.80, 26.12, b=.02, tint=mul(GREY, .9))
    for y in (C1 - .67, C1 + .67, 3.98, *COLS, 8.24, C3 - .67, C3 + .67):
        bar(m, 0, .07, y - .13, y + .13, 27.85, 30.18, **S); cap(0, .09, y - .14, y + .14, 30.16, 30.20, **S); FAR or [tube(m, [(.06, y + q, 30.2), (.10, y + q * 1.1, 30.32), (.15, y + q * 1.35, 30.42), (.13, y + q * 1.4, 30.38)], [.034, .04, .03, .01], 'stone', 5, tint=GREY) for q in (-.10, -.033, .033, .10)]; cap(0, .13, y - .18, y + .18, 30.44, 30.52, b=.01, **S)
    for c in (C1, C3): moulding(m, [(0, c - .98), (0, c + .98)], [(0, 23.66), (.08, 23.68), (.08, 23.76), (.16, 23.80), (.16, 23.88), (0, 23.92)], **S); [console(m, c + s * .70, .18, 23.18, 23.68, 0, .13, GREY, False) for s in (-1, 1)]
    for c in L((C1, C3), ()): moulding(m, [(0, c - .5), (0, c + .5)], [(0, 30.02), (.04, 30.03), (.04, 30.14), (0, 30.16)], **S)
    FAR or moulding(m, [(0, 4.1), (0, 8.1)], [(0, 30.02), (.04, 30.03), (.04, 30.14), (0, 30.16)], **S); [moulding(m, [(0, a), (0, b)], [(0, 22.68), (.05, 22.70), (.07, 22.80), (0, 22.83)], **S) for a, b in ((0, 2.75), (9.48, E))]
    cap = [(0, 21.60), (.06, 21.62), (.06, 21.72), (.03, 21.74), (.03, 21.96), (.10, 22.02), (.16, 22.12), (.16, 22.22), (0, 22.25)]; cap2 = [(0, 26.92), (.05, 26.94), (.05, 27.02), (.02, 27.04), (.02, 27.14), (.08, 27.2), (.08, 27.26), (0, 27.28)]
    for y0, y1 in PIER: [moulding(m, [(0, y0), (.12, y0), (.12, y1), (0, y1)], q if not FAR else [q[0], q[-3], q[-1]], **S) for q in (cap, cap2)]; ashlar(m, .12, y0, y1, 22.2, 22.45, 1, GREY)
def door(m):
    y0, y1 = C3 - .75, C3 + .75; o = -.36; bar(m, -.42, .32, y0 - .1, y1 + .1, FOOT, 15.96, **S)
    for s in (-1, 1):
        bar(m, 0, .16, C3 + s * .92 - .17, C3 + s * .92 + .17, FOOT, 19.96, b=.02, **S); FAR or bar(m, .16, .20, C3 + s * .92 - .11, C3 + s * .92 + .11, 16.6, 19.7, b=.02, tint=mul(GREY, .95)); FAR or bar(m, 0, .24, C3 + s * .92 - .20, C3 + s * .92 + .20, FOOT, 16.42, b=.03, **S); c = C3 + s * 1.02
        if not FAR: tube(m, [(.0, c - s * .20, 20.45), (.26, c - s * .20, 20.45)], .115, 'stone', 14, True, GREY, up=(0, 0, 1)); tube(m, [(.0, c + s * .20, 20.50), (.26, c + s * .20, 20.50)], .16, 'stone', 16, True, GREY, up=(0, 0, 1)); tube(m, [(.26, c + s * .20, 20.50), (.30, c + s * .20, 20.50)], .07, 'stone', 10, True, GREY, up=(0, 0, 1)); bar(m, 0, .22, c - .22, c + .24, 20.34, 20.50, **S)
        l = C3 + s * .375; bar(m, o - .05, o, l - .365, l + .365, 15.98, 19.18, 'paint', OAK)
        if FAR: continue
        for z0, z1 in ((16.32, 16.92), (17.02, 17.60), (17.70, 18.28), (18.40, 18.98)): slab(m, rect(l, .56, z0, z1), [rect(l, .46, z0 + .05, z1 - .05)], o, o + .025, 'paint', mul(OAK, 1.15), back=False); bar(m, o, o + .02, l - .19, l + .19, z0 + .09, z1 - .09, 'paint', mul(OAK, RND.uniform(.85, 1.2)), b=.015)
        bar(m, o, o + .012, l - .355, l + .355, 15.98, 16.22, 'paint', mul(OAK, .4)); lathe(m, [(.0, -.05), (.045, -.03), (.045, .03), (0, .05)], (o + .03, l, 17.42), 'metal', 10, BRASS); tube(m, [(o + .06, l + .06 * math.sin(a), 17.34 - .07 * math.cos(a)) for a in np.linspace(0, math.tau, 13)], .011, 'metal', 6, tint=BRASS, up=(1, 0, 0))
    bar(m, o - .05, o + .03, y0, y1, 19.18, 19.28, 'paint', mul(OAK, .7)); pane(m, rect(C3, 1.5, 19.28, 19.5), [], o, 'matt', DARK); FAR or bar(m, o, o + .03, C3 - .025, C3 + .025, 15.98, 19.18, 'paint', OAK)
    bar(m, 0, .16, y0 - .34, y1 + .34, 19.62, 19.96, **S); moulding(m, [(0, y0 - .42), (.12, y0 - .42), (.12, y1 + .42), (0, y1 + .42)], [(0, 19.94), (.06, 19.98), (.06, 20.08), (.18, 20.18), (.18, 20.28), (0, 20.34)], **S); console(m, C3, .52, 19.62, 20.16, .1, .34, GREY, False)
    pane(m, G3, [], -.28, 'glass', (.3,) * 3)
    if not FAR:
        for y in np.linspace(C3 - .60, C3 + .60, 8): h = 20.92 + math.sqrt(max(0, .73 ** 2 - (y - C3) ** 2)); tube(m, [(-.06, y, 20.36), (.02, y, 20.55), (.05, y + .02, h - .30), (.10, y - .02, h - .12), (.05, y - .045, h - .04)], .011, 'paint', 5, tint=IRON)
        [bar(m, -.01, .01, C3 - .72, C3 + .72, z, z + .022, 'paint', IRON) for z in (20.52, 20.90)]
def balcony(m):
    a, b, o, z0, z1 = 2.74, 9.50, 1.0, 22.52, 22.87; p = [(0, a), (o, a), (o, b), (0, b)]; prof = [(-.16, z0), (-.12, z0 + .10), (-.03, z0 + .16), (0, z0 + .20), (0, z1), (-.05, z1 + .01)] if not FAR else [(-.12, z0), (0, z0 + .16), (0, z1)]
    moulding(m, p, prof, **S, caps=False); plate(m, [(0, a), (o, a), (o, b), (0, b)], z1, **S); plate(m, [(0, a + .16), (o - .16, a + .16), (o - .16, b - .16), (0, b - .16)], z0 + .02, tint=mul(GREY, .8), down=True); [console(m, y, .30, 21.86, 22.54, .10, .84, GREY) for y in (3.13, 3.70, 5.50, 6.90, 8.55, 9.14)]
    r = .87; t = [(0, .0), (.045, .0), (.045, .05), (.03, .07), (.058, .16), (.062, .22), (.035, .36), (.026, .44), (.04, .47), (.04, .52), (0, .52)]
    for q in ([(.12, a + .13), (r, a + .13), (r, b - .13), (.12, b - .13)],): moulding(m, q, [(-.10, 23.55), (.09, 23.56), (.11, 23.62), (.11, 23.68), (.07, 23.73), (-.10, 23.73)], **S, caps=False); moulding(m, q, [(-.09, 22.87), (.09, 22.87), (.09, 22.99), (-.09, 23.0)], **S, caps=False); moulding(m, [(x, y) for x, y in q][::-1], [(-.10, 23.55), (.10, 23.55), (.10, 23.73)], **S, caps=False)
    if FAR: s = [(.12, a + .13), (r, a + .13), (r, b - .13), (.12, b - .13)]; moulding(m, s, [(0, 22.99), (0, 23.55)], tint=mul(GREY, .6), caps=False)
    for y in BAL: bar(m, r - .12, r + .12, y - .12, y + .12, 22.87, L(23.56, 23.77), b=.01, back=True, **S); FAR or bar(m, r - .14, r + .14, y - .14, y + .14, 23.55, 23.77, b=.02, back=True, **S); ball(m, (r, y, 23.93), .125, 'stone', L(14, 4), L(10, 3), GREY); FAR or lathe(m, [(.08, 0), (.05, .03), (.05, .06)], (r, y, 23.77), 'stone', 10, GREY)
    if not FAR:
        for p, q in zip(BAL, BAL[1:]): n = max(2, round((q - p - .24) / .19)); [lathe(m, t, (r, y, 23.02), 'stone', 10, mul(GREY, RND.uniform(.94, 1.03))) for y in p + .12 + (q - p - .24) * (np.arange(n) + .5) / n]
        for y in (a + .13, b - .13): [lathe(m, t, (x, y, 23.02), 'stone', 10, GREY) for x in (.22, .40, .58)]
def step(q=.12): return [(0, 0), (0, 2.68), (q, 2.68), (q, 3.92), (0, 3.92), (0, 8.33), (q, 8.33), (q, 9.55), (0, 9.55), (0, E)]
def cornices(m):
    a = [(0, 27.24), (.05, 27.26), (.05, 27.34), (.10, 27.38), (.10, 27.56), (.40, 27.58), (.40, 27.68), (.48, 27.76), (.48, 27.84), (0, 27.92)]; b = [(0, 30.52), (.05, 30.54), (.05, 30.66), (.10, 30.72), (.22, 30.80), (.42, 30.88), (.42, 30.98), (.48, 31.04), (.48, 31.12), (0, 31.18)]
    for q in (a, b): moulding(m, step(), q if not FAR else [q[0], q[4], q[5], q[-2], q[-1]], **S)
    if not FAR:
        for y in np.arange(.22, E, .40): o = .12 if any(p - .05 < y < q + .05 for p, q in ((2.68, 3.92), (8.33, 9.55))) else 0; console(m, y, .13, 27.38, 27.57, .08 + o, .36 + o, GREY, False)
def loggia(m):
    face(m, -.02, 0, E, 31.1, 32.18, tint=mul(GREY, .97)); moulding(m, [(-.02, 0), (-.02, E)], [(0, 32.05), (.06, 32.08), (.06, 32.22), (0, 32.26), (-.24, 32.26), (-.24, 31.2)], **S); face(m, 0, 0, .001, 31, 31.2); on(m, (-7., .05), (-.02, .0), lambda t, n: face(t, 0, 0, n, 31.1, 32.2, 'plain', PLA))
    FAR or [slab(m, rect((p + q) / 2, q - p, 31.34, 31.98), [rect((p + q) / 2, q - p - .16, 31.42, 31.90)], -.02, .015, 'stone', GREY, back=False) for p, q in ((.75, 2.55), (9.7, 11.5), (3.95, 5.1), (5.7, 6.55), (7.15, 8.25))]
    plate(m, [(-.2, 0), (-.2, E), (-9.5, E), (-9.5, 0)][::-1], 31.25, 'plain', (.33, .29, .25))
    for i, y in enumerate(LOG): bar(m, -.24, .10, y - .17, y + .17, 31.1, 32.34, b=.015, back=True, **S); FAR or bar(m, -.27, .13, y - .20, y + .20, 32.26, 32.42, b=.02, back=True, **S); column(m, -.08, y, 32.42, 34.02, .10); FAR or bar(m, -.2, .04, y - .13, y + .13, 33.96, 34.04, back=True, **S)
    a, b, d = 2.86, 9.32, -5.6; back = -3.2; p = [(d, a), (.04, a), (.04, b), (d, b)]; q = [(0, 34.02), (0, 34.20), (.03, 34.21), (.03, 34.38), (.10, 34.44), (.10, 34.50), (.32, 34.62), (.32, 34.78), (.38, 34.90), (.38, 35.0), (.3, 35.03)]
    moulding(m, p, q if not FAR else [q[0], q[4], q[6], q[-2], q[-1]], **S); plate(m, [(d, a - .3), (.34, a - .3), (.34, b + .3), (d, b + .3)], 35.03, 'plain', (.45, .42, .38)); plate(m, [(d, a), (.04, a), (.04, b), (d, b)], 34.02, 'plain', (.50, .48, .44), down=True)
    face(m, back, a, b, 31.2, 34.05, 'plain', (.55, .50, .42)); [face(m, back + .01, c - .55, c + .55, 31.3, 33.4, 'glass', (.4,) * 3) for c in TRI]; on(m, (d, a + .1), (back, a + .1), lambda t, n: face(t, 0, 0, n, 31.2, 34.1, 'plain', PLA)); on(m, (back, b - .1), (d, b - .1), lambda t, n: face(t, 0, 0, n, 31.2, 34.1, 'plain', PLA))
    for y in (a + .14, b - .14): column(m, -1.7, y, 32.42, 34.02, .10); bar(m, -3.2, -.2, y - .1, y + .1, 31.2, 32.4, back=True, **S)
    bar(m, -9.5, d - .01, 0, E, 31.2, 35.5, 'plain', PLA); bar(m, -28.3, -9.5, .12, E, 13.6, 38.5, 'plain', PLA)
def pipe(m):
    if FAR: return
    tube(m, [(.10, E - .12, 31.0), (.10, E - .12, 27.95), (.56, E - .12, 27.8), (.56, E - .12, 27.6), (.10, E - .12, 27.1), (.10, E - .12, 15.6)], .05, 'paint', 10, tint=(.52, .51, .48)); [bar(m, 0, .165, E - .19, E - .05, z, z + .04, 'paint', (.45, .44, .42)) for z in (17., 19.6, 22.1, 24.8, 29.2)]
    for y in (.45, 11.6): lathe(m, [(.34, 0), (.36, .5), (.28, 1.1), (.14, 1.8), (.02, 2.5)], (-1.6, y, 31.3), 'matt', 9, (.020, .042, .016))      # clipped cypresses on the terrace (photo la-01)
def stains(m):
    for a, b in ((0, 2.7), (9.6, E)): runs(m, .006, a, b, 27.2, 1.1); runs(m, .006, a, b, 30.5, .7); runs(m, .006, a, b, 22.66, .8)
    for a, b in PIER: runs(m, .126, a, b, 26.9, 1.3); runs(m, .126, a, b, 21.55, .9); runs(m, .106, a, b, 30.5, .8)
    runs(m, 1.004, 2.8, 9.45, 22.86, .16); runs(m, .156, 0, 9.5, 17.40, .7); runs(m, -.012, .1, E, 32.04, .7)
def sign(m):
    bar(m, .15, .19, 8.42, 9.46, 16.80, 17.40, 'paint', (.03, .024, .022))
    lettering(m, 'Casa do Passadiço', 8.94, 17.08, .80, .195, 'Times New Roman Italic.ttf', (.62, .61, .58)); lettering(m, 'INTERIORES', 8.94, 16.93, .30, .195, tint=(.55, .54, .51), space=1.5)
def plaques(m):
    if not FAR: bar(m, .12, .15, 8.55, 9.33, 18.36, 18.72, 'metal', mul(BRASS, .55)); bar(m, .12, .15, 8.55, 9.33, 18.76, 19.34, 'paint', (.10, .085, .06)); bar(m, 0, .03, .28, .66, 18.98, 19.15, 'metal', (.3, .29, .27))

PARTS = dict(walls=[walls], plinth=[plinth, plaques], arches=[arches, mosaics], windows=[windows], orders=[orders], door=[door], balcony=[balcony], cornices=[cornices], loggia=[loggia, pipe], runs=[stains])
FARPARTS = dict(far=[walls, plinth, arches, mosaics, windows, orders, door, balcony, cornices, loggia]); BRANDS = dict(sign=[sign])
CAMS = dict(front=((26., 6.2, 17.6), (0, 6.2, 25.2), 32), avenue=((9., -9., 17.6), (0, 6., 23.4), 26), close=((5.5, 4.2, 17.5), (0, 6.4, 20.3), 24), door=((4.5, 9.2, 17.4), (0, 10.8, 18.8), 26))
PHOTOS = dict(photo=(10.314, 6.219, 16.971, -.012, .388, .002, 1085.8, 1280, 2276)); BLOCKS = [(-28, -.1, 12.35, 23.7, 8, 38.6, (.55, .52, .54)), (-26, -.9, -19., -2.6, 8, 35.5, (.62, .55, .47))]
EYES = ((3., 3., 17.5), (3., 10., 17.4), (12., 6., 17.5), (20., 22., 17.), (18., -10., 17.8), (50., 4., 18.), (34., 30., 38.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, also=('rough', 'mosaic'), eyes=EYES, look=(.1, 12.2, 16.2, 35.))
