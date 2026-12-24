# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 141, the pink corner hotel house south of the war memorial, with its dark zinc roof, as in 2022. Measures, sources, guesses: no141.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no141.py -- --shot photo,front,close --ev .5        no141.blend, .glb, _far.glb and pictures
Frame: o metres out from the line u = -40.70 + o, y = s - 232.15 (northwards), z up. The whole front is drawn flat: t = metres from the south end of the avenue front (t = y there), round the corner (from TA), along the side street (to TC), round the second corner and back along Travessa do Salitre (from TD)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from houses3 import *
start('no141', 'west', 232.15, 40.7); iron('no141')
END = (-26.29, -.44); LEN = line('f', [(.04, 0), *turn((-3.29, 33.66), 3.15, 0, PI / 2, L(.7, 1.7)), *turn((-13.43, 34.1), 2.6, PI / 2, 2.86, L(.8, 2.)), END]); go = lambda m, draw: round_(m, 'f', draw); F_ = lambda t: ground('f', t)
TA = float(LEN[1]); i_ = int(np.argmin(abs(LINE['f'][0][:, 0] + 13.43))); TC, TD, TE = float(LEN[i_]), float(LEN[-2]), float(LEN[-1]); TB = TA + 4.95
PINK, ROSE, LIME, SASH, DARK, IRO, ZINC, BLACK = (.60, .365, .335), (.50, .250, .220), (.53, .515, .485), (.74, .74, .72), (.085, .105, .125), (.34, .35, .36), (.105, .118, .124), (.016, .017, .02); S = dict(tint=LIME)
FOOT = 12.6; KS = [(18.53, 19.0), (22.85, 23.12), (26.87, 27.12), (30.77, 31.02)]; FL = [(19.18, 21.80), (23.25, 25.90), (27.20, 29.88), (31.10, 33.70)]; CO = (34.25, 35.30); ATT, ZT = 37.20, 43.80; ZO, AO = -1.15, -.5
ONE_, TRI, GAB, NOR, COR = (1.45, 31.5), (4.6, 7.6, 10.6, 22.0, 25.0, 28.0), (13.9, 16.3, 18.7), tuple(TB + x for x in (1.45, 4.75, 8.05)), (TA + 2.45,)
REAR = [TD + 1.8 + 3.05 * i for i in range(int((TE - TD - 1.5) / 3.05))]
PIL = [(.0, .42), (2.5, 3.3), (11.8, 12.6), (20.0, 20.8), (29.3, 30.1), (32.9, 33.66), (TB - .85, TB), (TC - .75, TC + .05)]
OP = [(k, c, w, j) for j in range(4) for k, cs, w in (('one', ONE_, 1.15), ('tri', TRI, 1.15), ('gab', GAB, 1.15), ('one', NOR, 1.15), ('cor', COR, 1.25)) for c in cs]       # kind, middle, width, floor
SEG = ('tri', 'cor'); ARCH = [(1.45, 1.35), (31.5, 1.75), *[(c, 1.75) for c in GAB], (COR[0], 2.1), *[(c, 1.95) for c in NOR]]; SHOP = [(7.55, 7.7), (25.05, 7.7)]
def seg(c, w, z0, z1, r=.20): return [(c - w / 2, z0), (c + w / 2, z0)] + [(c + w / 2 * math.cos(a), z1 - r + r * math.sin(a)) for a in np.linspace(0, PI, L(9, 5))]
def arch(c, w, z0=None, g=0.): return bow(c, w + 2 * g, F_(c) + .08 if z0 is None else z0, 18.0 - w / 2)
def out(k, c, w, j, g=0., d=0.): a, b = FL[j]; return (seg if k in SEG else rect)(c, w + 2 * g, a - d, b + g)
def rears(): return [(c, 1.15, a + (0 if j else .1), b) for j, (a, b) in enumerate(FL) for c in REAR]
def wall(m):
    def f(t):
        if FAR:
            pane(t, [(0, FOOT), (TE, FOOT), (TE, KS[0][1]), (0, KS[0][1])], [], 0, 'plain', mul(LIME, .95))
            for a, b, c in ((0, TA, PINK), (TA, TB, ROSE), (TB, TE, PINK)): face(t, 0, a, b, KS[0][1], CO[0] + .1, 'plain', c)
            return
        low = [arch(c, w) for c, w in ARCH] + [rect(c, w, F_(c) + .05, 18.0) for c, w in SHOP] + [rect(c, 1.5, F_(c) + .05, 17.2) for c in REAR]
        pane(t, [(0, FOOT), (TE, FOOT), (TE, KS[0][0] + .1), (0, KS[0][0] + .1)], low, 0, 'plain', mul(LIME, .97)); g = [(c - w / 2 - .05, c + w / 2 + .05, FOOT, 18.05) for c, w in ARCH + SHOP] + [(c - .8, c + .8, FOOT, 17.3) for c in REAR]
        grooves(t, 0, 0, TE, np.arange(14.2, 18.5, .46), g, LIME, .026, 1.3, .40)
        zs = [KS[0][0] + .1, *[a + .1 for a, _ in KS[1:]], CO[0] + .1]
        for j, (a, b) in enumerate(zip(zs, zs[1:])):
            for x0, x1, tint in ((0, TA, PINK), (TA, TB, ROSE), (TB, TE, PINK)): pane(t, [(x0, a), (x1, a), (x1, b), (x0, b)], [out(k, c, w, i) for k, c, w, i in OP if i == j and x0 < c < x1] + [rect(c, w, p, q) for c, w, p, q in rears() if x0 < c < x1 and a < p < b], 0, 'plain', mul(tint, RND.uniform(.97, 1.03)))
    go(m, f)
def frames(m):
    """Stone round every window, its crown by bay and floor, dark outer frame and white casements."""
    def f(t):
        for k, c, w, j in OP:
            a, b = FL[j]; q = out(k, c, w, j); zt = b - .72
            if FAR: pane(t, rect(c, w + .44, a, b + .22), [], .012, 'stone', LIME); pane(t, rect(c, w, a, b), [], .02, 'paint', SASH); face(t, .03, c - w * .41, c + w * .41, a + .5, zt - .05, 'glass'); face(t, .03, c - w * .41, c + w * .41, zt + .05, b - .08, 'glass')
            else:
                ring(t, q, out(k, c, w, j, .21), 0, .055, **S); reveal(t, q, -.20, LIME); glass(t, q, -.20, (int(RND.integers(4)), int(RND.integers(4)))); border(t, q, -.20, .07, .09, DARK); bar(t, -.20, -.10, c - w / 2, c + w / 2, zt - .05, zt + .05, 'paint', DARK); leaves(t, c, w - .14, a + .03, zt - .05, -.20, SASH, (.45,), .06, .12, .50, .055)
                bar(t, -.2, .02, c - w / 2, c + w / 2, a - .08, a + .005, tint=mul(LIME, .9))
            if FAR: face(t, .12, c - w / 2 - .3, c + w / 2 + .3, b + .28, b + (.62 if k == 'one' and j in (0, 2) else .45), tint=mul(LIME, 1.05)); continue
            if k in SEG:
                if not FAR: bar(t, 0, .13, c - .12, c + .12, b - .02, b + .32, tint=LIME, b=.015); t.add([(o, y, z + h) for h in (0, .10) for y, z in seg(c, w + .62, b, b + .21)[2:] for o in (.0, .14)], [[2 * i + 1, 19 + 2 * i, 21 + 2 * i, 2 * i + 3] for i in range(8)] + [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(8)] + [[18 + 2 * i, 18 + 2 * i + 1, 18 + 2 * i + 3, 18 + 2 * i + 2] for i in range(8)], 'stone', tint=LIME)
            elif k == 'one' and j in (0, 2): FAR or bar(t, 0, .05, c - w / 2 - .21, c + w / 2 + .21, b + .2, b + .36, tint=mul(LIME, .95)); pediment(t, c, w + .66, b + .34, .42, .20, LIME, base=.11)
            else: hoodmould(t, c, w + .66, b + .30, .20, .17, LIME); FAR or bar(t, 0, .06, c - w / 2 - .21, c + w / 2 + .21, b + .2, b + .31, tint=mul(LIME, .95)); FAR or j == 1 and bar(t, 0, .16, c - .13, c + .13, b - .02, b + .32, tint=LIME, b=.015)
        for c, w, a, b in rears():
            q = rect(c, w, a, b)
            if FAR: pane(t, q, [], .012, 'glass'); continue
            ring(t, q, rect(c, w + .32, a - .16, b + .16), 0, .04, **S); reveal(t, q, -.16, LIME); shut(t, c, w, a, b, -.16, SASH, b - .72, (.5,))
    go(m, f)
def bands(m):
    def f(t):
        for j, (a, b) in enumerate(KS):
            o = .24 if j == 0 else .13; moulding(t, [(0, 0), (0, TE)], [(0, a), (o * .4, a + .02), (o * .4, a + .08), (o, a + .15), (o, b - .03), (0, b)] if not FAR else [(0, a), (o, a + .15), (0, b)], tint=LIME, caps=False)
            e = sorted([(c - w / 2 - .22, c + w / 2 + .22) for _, c, w, i in OP if i == j] + [p for p in PIL] + [(TC, TE)]); x = 0            # pale strip above the string course
            for p, q in e:
                if p - x > .05: face(t, .02, x, p, b, b + .78, tint=mul(LIME, 1.06)); FAR or bar(t, 0, .05, x, p, b + .76, b + .84, tint=LIME)
                x = max(x, q)
        for a, b in PIL:
            if FAR: face(t, .06, a, b, FOOT, CO[0], tint=LIME); continue
            zs = [FOOT, *[k[1] for k in KS]]; ze = [*[k[0] for k in KS], CO[0]]
            for z0, z1 in zip(zs, ze): bar(t, 0, .07, a, b, z0, z1, tint=mul(LIME, RND.uniform(.95, 1.04)), b=.01); joints(t, .071, a, b, np.arange(z0 + .8, z1 - .3, .8), (), LIME, .008)
            [bar(t, 0, .13, a - .03, b + .03, z, z + .14, tint=LIME, b=.02) for z in (22.45, 26.47, 30.37, 33.85)]
        z = CO[0]; prof = [(0, z), (.07, z + .03), (.07, z + .32), (.14, z + .40), (.20, z + .55), (.50, z + .62), (.50, z + .78), (.58, z + .86), (.62, z + .98), (.62, CO[1] - .03), (ZO - .05, CO[1])]; moulding(t, [(0, 0), (0, TE)], prof if not FAR else [prof[0], prof[5], prof[8], prof[10]], tint=LIME)
    go(m, f)
def ground_(m):
    """Arched openings and the two wide shop fronts, dark glass without words."""
    def f(t):
        for c, w in ARCH:
            if FAR: pane(t, arch(c, w), [], .02, 'glass'); continue
            q = arch(c, w); ring(t, q, arch(c, w, FOOT, .24), 0, .07, **S); reveal(t, q, -.45, LIME); glass(t, q, -.45, (1, 2), .8); border(t, q, -.45, .07, .08, BLACK); zs = 18.0 - w / 2; bar(t, -.45, -.32, c - w / 2, c + w / 2, zs - .28, zs + .04, 'paint', BLACK); bar(t, -.45, -.37, c - .035, c + .035, F_(c) + .08, zs - .25, 'paint', BLACK); bar(t, 0, .14, c - .16, c + .16, 17.97, 18.42, tint=LIME, b=.02); bar(t, -.5, .10, c - w / 2, c + w / 2, FOOT, F_(c) + .085, tint=mul(LIME, .82))
        for c, w in SHOP:
            z0 = F_(c) + .05; q = rect(c, w, z0, 18.0)
            if FAR: pane(t, q, [], .02, 'glass'); face(t, .035, c - w / 2, c + w / 2, 17.3, 18.0, 'paint', BLACK); continue
            ring(t, q, rect(c, w + .30, FOOT, 18.15), 0, .06, **S); reveal(t, q, -.40, LIME); glass(t, q, -.40, (1, 2), .9); border(t, q, -.40, .07, .09, BLACK); bar(t, -.40, -.16, c - w / 2, c + w / 2, 17.3, 18.0, 'paint', BLACK, b=.02); [bar(t, -.40, -.30, c + y - .04, c + y + .04, z0, 17.3, 'paint', BLACK) for y in (-2.55, -.8, .8, 2.55)]; bar(t, -.40, -.32, c - w / 2, c + w / 2, z0 + 2.35, z0 + 2.43, 'paint', BLACK); bar(t, -.40, -.18, c - w / 2, c - .8, z0, z0 + .35, tint=mul(LIME, .7)); bar(t, -.40, -.18, c + .8, c + w / 2, z0, z0 + .35, tint=mul(LIME, .7)); bar(t, -.5, .08, c - w / 2, c + w / 2, FOOT, z0 + .005, tint=mul(LIME, .82))
        for c in REAR:
            q = rect(c, 1.5, F_(c) + .05, 17.2); pane(t, q, [], L(-.15, .02), 'paint', (.10, .10, .10)); FAR or (ring(t, q, rect(c, 1.8, FOOT, 17.35), 0, .04, **S), reveal(t, q, -.15, LIME))
        e = [0.]
        for c, w in sorted(ARCH + SHOP + [(c, 1.5) for c in REAR]): e += [c - w / 2 - .25, c + w / 2 + .25]
        FAR or [bar(t, 0, .10, a, b, FOOT, F_((a + b) / 2) + .62, tint=mul(LIME, .84), b=.015) for a, b in zip(e[::2], [*e[1::2], TE]) if b - a > .06]
    go(m, f)
def rails_():
    """Balconies: (from, to, how far out, floor); out 0: rail in the opening only."""
    r = []
    for k, c, w, j in OP:
        if k == 'tri' and j in (1, 3) or k == 'gab' and j == 0: continue
        r.append((c - w / 2, c + w / 2, 0., j) if k == 'tri' and j == 0 else (c - w / 2 - .32, c + w / 2 + .32, .32 if k == 'tri' else .62, j))
    return r + [(c - 4., c + 4., .66, j) for c in (7.6, 25.0) for j in (1, 3)] + [(12.95, 19.65, .66, 0)]
def balconies(m):
    def f(t):
        for a, b, o, j in rails_():
            z = FL[j][0]
            if FAR:
                p = max(o, .05); face(t, p, a, b, z - .1, z + .92, 'paint', mul(IRO, .55))
                if o: t.add([(0, a, z - .1), (0, b, z - .1), (p, b, z - .1), (p, a, z - .1)], [[0, 1, 2, 3]], 'stone', tint=LIME); [t.add([(0, y, z - .1), (p, y, z - .1), (p, y, z + .92), (0, y, z + .92)], [[0, 1, 2, 3][::s]], 'paint', tint=mul(IRO, .55)) for y, s in ((a, 1), (b, -1))]
            elif o: n = max(2, round((b - a) / 1.5) + 1); slabs(t, a, b, o, z - .22, z - .01, LIME, [a + .22 + (b - a - .44) * i / (n - 1) for i in range(n)] if o > .4 else (), .42)
    go(m, f)
def rails(m):
    if FAR: return
    def f(t):
        for a, b, o, j in rails_():
            z = FL[j][0] + .01; panel(t, a + .04, b - .04, z, .90, max(o - .05, .03), 1.2, IRO); [side(t, y, 0, o - .05, z, .90, IRO) for y in (a + .04, b - .04) if o]
        g = [(a, b) for a, b, _ in gables()]; x = .1
        for a, b in [*g, (TC, TC)]: a - x > .5 and panel(t, x, a - .05, CO[1] + .02, .66, .42, 1.2, IRO); x = b + .05
    go(m, f)
def gables():
    """Gables over the cornice: from, to, middles of their windows."""
    return [(.1, 2.8, ONE_[:1]), (11.9, 20.7, GAB), (30.05, 32.95, ONE_[1:]), (TB - .55, TC - .1, NOR)]
def attic(m):
    """Wall behind the terrace rail with square windows, gables in front of it."""
    def f(t):
        g = gables(); cs = [*TRI, *COR]; w_ = [rect(c, 1.30, 35.62, 37.08) for c in cs + ([] if FAR else REAR)]; z0, z1 = CO[1] - .02, ATT + .05
        pane(t, [(0, z0), (TE, z0), (TE, z1), (0, z1)], [] if FAR else w_, AO, 'plain', PINK)
        for q in w_:
            if FAR: pane(t, q, [], AO + .02, 'glass'); continue
            hole(t, q, AO, AO - .16, tint=LIME); glass(t, q, AO - .16); border(t, q, AO - .16, .07, .07, DARK); c = (q[0][0] + q[1][0]) / 2; bar(t, AO - .16, AO - .09, c - .035, c + .035, q[0][1], q[2][1], 'paint', SASH)
        for i, (a, b, cs) in enumerate(g):
            big = len(cs) > 1; top = 38.40 if big else 37.05; mid = (a + b) / 2; h = [bow(c, 1.2, 35.75, 37.15) for c in cs] if big else [[(cs[0] + .30 * math.cos(x), 36.35 + .44 * math.sin(x)) for x in np.arange(L(16, 6)) * 2 * PI / L(16, 6)]]
            pane(t, rect(mid, b - a, CO[1] - .02, top), [] if FAR else h, .0, 'plain', PINK); [t.add([(0, y, CO[1]), (0, y, top), (ZO, y, top), (ZO, y, CO[1])], [[0, 1, 2, 3][::s]], 'plain', tint=PINK) for y, s in ((b, -1), (a, 1))]
            for q in h:
                if FAR: pane(t, q, [], .02, 'glass'); continue
                n = len(q); hole(t, q, 0, -.18, tint=LIME); glass(t, q, -.18); border(t, q, -.18, .06, .06, SASH if big else DARK); c = sum(y for y, _ in q) / n
                if big: ring(t, q, bow(cs[int(np.argmin([abs(c - x) for x in cs]))], 1.5, 35.62, 37.15), 0, .06, **S); bar(t, -.18, -.11, c - .03, c + .03, 35.78, 37.7, 'paint', SASH); bar(t, -.18, -.11, c - .58, c + .58, 37.1, 37.18, 'paint', SASH)
                else: ring(t, q, [(cs[0] + .44 * math.cos(x), 36.35 + .60 * math.sin(x)) for x in np.arange(16) * 2 * PI / 16], 0, .07, **S)
            for y in ([a + .28, *[(p + q) / 2 for p, q in zip(cs, cs[1:])], b - .28] if big else [a + .22, b - .22]): face(t, .07, y - .24, y + .24, CO[1], top, tint=LIME) if FAR else (bar(t, 0, .08, y - (.24 if big else .16), y + (.24 if big else .16), CO[1], top, tint=LIME, b=.012), big and bar(t, 0, .13, y - .28, y + .28, top - .24, top - .08, tint=LIME, b=.02))
            FAR or bar(t, ZO, .10, a - .04, b + .04, top, top + .22, tint=LIME, back=True); bar(t, ZO, .24, a - .14, b + .14, top + L(.22, 0), top + .38, tint=LIME, back=True, b=0 if FAR else .02); z = top + .38; pediment(t, mid, 3.4 if big else b - a - .3, z - .12, .95 if big else .85, .22, LIME, True, .12)
            if not FAR and big: ball(t, (.10, mid, z + .42), (.12, .55, .26), 'stone', 12, 7, LIME); [ball(t, (.09, mid + s * .85, z + .22), (.09, .32, .14), 'stone', 10, 6, LIME) for s in (-1, 1)]
            for y, dz in () if FAR else ((mid, 1.05 if big else .95), *(((a + .3, 0), (b - .3, 0)) if big else ())): bar(t, -.35, .05, y - .2, y + .2, z - .02, z + dz + .14, tint=LIME, back=True); urn(t, y, -.15, z + dz + .13, 1.05, LIME)
            if FAR: [bar(t, -.35, .02, y - .16, y + .16, z, z + dz + 1., tint=LIME) for y, dz in ((mid, .95), *(((a + .3, 0), (b - .3, 0)) if big else ()))]
            for y in () if big or FAR else (a - .28, b + .28): 0 < y < TA + .1 and (bar(t, -.40, .02, y - .2, y + .2, CO[1], CO[1] + .85, tint=LIME, back=True), urn(t, y, -.19, CO[1] + .84, .85, LIME))
    go(m, f)
def zinc(m):
    """Dark zinc storey with standing seams, set back, its windows, the flat roof with a thin rail, the steel flue."""
    def f(t):
        cs = [*ONE_, *TRI, *GAB, *COR, *NOR, *([] if FAR else REAR)]; w_ = [rect(c, 1.35, 38.55, 40.75) for c in cs]; pane(t, [(0, ATT), (TE, ATT), (TE, ZT), (0, ZT)], [] if FAR else w_, ZO, 'paint', ZINC); bar(t, ZO, AO + .06, 0, TE, ATT, ATT + .10, 'paint', mul(ZINC, .8), True)
        for c, q in zip(cs, w_):
            if FAR: pane(t, q, [], ZO + .02, 'glass'); continue
            hole(t, q, ZO, ZO - .35, 'paint', mul(ZINC, .6)); glass(t, q, ZO - .35); border(t, q, ZO - .35, .06, .06, BLACK); bar(t, ZO - .35, ZO - .28, c - .67, c + .67, 39.45, 39.51, 'paint', BLACK); bar(t, ZO - .35, ZO - .28, c - .03, c + .03, 38.55, 39.45, 'paint', BLACK)
        if not FAR:
            for y in np.arange(.3, TE, .56):
                hit = any(abs(y - c) < .72 for c in cs); [bar(t, ZO, ZO + .035, y - .012, y + .012, a, b, 'paint', mul(ZINC, RND.uniform(.9, 1.5))) for a, b in (((ATT + .1, 38.5), (40.8, ZT)) if hit else ((ATT + .1, ZT),))]
            bar(t, ZO, ZO + .05, 0, TE, 40.98, 41.04, 'paint', mul(ZINC, .7))
        bar(t, ZO - .3, ZO + .12, 0, TE, ZT, ZT + .14, 'paint', mul(ZINC, .9), True)
        if not FAR: [tube(t, [(ZO - .9, y, z) for y in np.arange(0, TE + .1, 1.2)], .018, 'paint', 4, tint=(.25, .26, .27)) for z in (ZT + .75, ZT + 1.2)]; [tube(t, [(ZO - .9, y, ZT + .1), (ZO - .9, y, ZT + 1.2)], .02, 'paint', 4, tint=(.25, .26, .27)) for y in np.arange(.3, TE, 2.4)]
    go(m, f); P_, _, Q = LINE['f']; r = [tuple(p + q * (ZO - .28)) for p, q in zip(P_, Q)]; plate(m, r, ZT + .10, 'matt', (.20, .20, .19)); on(m, END, tuple(P_[0]), lambda t, n: (pane(t, rect(n / 2, n, FOOT, CO[1]), [], 0, 'plain', mul(PINK, .9)), pane(t, rect(n / 2, n - 2.3, CO[1], ZT + .1), [], 0, 'paint', ZINC)))
    tube(m, [(-6., 26.5, ZT), (-6., 26.5, 47.6)], .22, 'paint', L(12, 5), True, (.50, .51, .52)); tube(m, [(-6., 26.5, 47.55), (-6., 26.5, 47.75)], .34, 'paint', L(12, 5), True, (.12, .12, .12))
def things(m):
    if FAR: return
    go(m, lambda t: [tube(t, [(.13, y, a), (.13, y, b)], .055, 'paint', 7, tint=mul(c, .8)) for y, c, a, b in ((TB + .10, LIME, FOOT, CO[0] + .3), *((y, *q) for y in (3.42, 29.18) for q in ((LIME, FOOT, KS[0][0]), (PINK, KS[0][0], CO[0] + .3))))])
def stains(m):
    def f(t):
        for a, _ in KS: runs(t, .009, 0, TC, a, .8)
        runs(t, .009, 0, TC, CO[0], 1.0); runs(t, .012, 0, TE, 17.9, 1.0)
        for a, b, o, j in rails_(): o > .4 and runs(t, .012, a, b, FL[j][0] - .22, .7)
        for a, b in PIL: runs(t, .078, a, b, CO[0], 1.4)
    go(m, f)

PARTS = dict(wall=[wall], frames=[frames], bands=[bands, balconies], ground=[ground_], rails=[rails], top=[attic, zinc], things=[things], runs=[stains]); FARPARTS = dict(far=[wall, frames, bands, balconies, ground_, attic, zinc]); BRANDS = {}
CAMS = dict(front=((36., 22., 16.), (-2., 19., 27.5), 24), close=((9., 43., 16.5), (-2., 31., 21.5), 22), north=((14., 62., 17.), (-6., 34., 27.), 24), roofs=((60., 40., 30.), (-3., 24., 34.), 30))
PHOTOS = dict(photo=(42.7976, 82.0841, 18.9062, -.6693, .0816, .0132, 1632.966, 1920, 1245), photo2=(48.4175, 82.1164, 17.2884, -.7157, .0677, -.0128, 1582.93, 1618, 1173)); BLOCKS = [(-26, .2, -40., -.1, 12, 40., (.42, .41, .36)), (-30, 0., 47., 74., 14, 31., (.52, .55, .45))]
EYES = ((9., 43., 16.5), (36., 22., 16.), (3., 16., 15.6), (14., 62., 17.), (43., 82., 19.), (60., 40., 30.), (24., 2., 15.6))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(8., 33., 15.6, 34.))
