# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Igreja de São Paulo. Drawn as (o out of the front, y to the right from the front's left end, z up) and stood on its map line; carved pieces come from parts/chiado/churches.py.
Sizes: map outline (front 20.5 m, its middle at y = 14.0; left of it a low annex), heights from photo 662 (44.5 pixels a metre) and the laser (church_laser.py): cornice 9.5, ridge 14, tower tips 22. Photos 626, 627, 633, 662."""
import base
from base import *
_a = sys.argv; sys.argv = [*_a, *([] if '--' in _a else ['--'])]; sys.path.insert(0, str(HERE.parent / 'chiado')); import churches as Q; sys.argv = _a; sys.path.remove(str(HERE.parent / 'chiado'))
sys.path.append(str(HERE.parent / 'carved')); import sao_paulo as S      # the carved stone of front, gable and towers: hoods, frames, portal, beams, columns, lanterns
A, B = (-693.5, -478.2), (-677.3, -460.2); C, Y0, Y1, P0, P1, OC, G0 = 14.0, 3.75, 24.22, 7.79, 20.25, .48, -7.2          # front from Y0 to Y1, its middle part P0..P1 stands OC further out
Y, Z = lambda px: C + (px - 643) / 44.5, lambda py: -6.75 + (1425 - py) / 44.5
ST, PINK, YEL, DEEP, BROWN, TILE, IR = (1.18, 1.15, 1.11), (1.14, 1.06, 1.01), (.92, .83, .62), (.93, .72, .30), (.21, .105, .045), (1, 1, 1), (.012, .013, .014)
WALLS, POSTS = [], []
def opening(m, o, pts, nx=2, zs=(), deep=.30, surround=.2, tint=ST, white=(.80, .80, .77)):
    """Glazed window in a stone frame; the wall must have the hole pts."""
    Q.reveal(m, pts, o, o - deep, 'stone', tint); Q.joinery(m, o - deep + .05, pts, nx, zs, 'paint', white, glass='glass', gt=(1, 1, 1), arch=len(pts) > 4)
    if surround: Q.frame(m, pts, [(0, o - .02), (0, o + .05), (surround * .8, o + .05), (surround, o + .03), (surround, o - .02)], True, 'stone', tint)
def flatwin(m, o, pts): pane(m, pts, [], o + .02, 'glass')
def wall(m, o, line, wins, tint, mat='stone', doors=(), **kw):
    """Wall with windows wins [(pts, nx, bars)...]; far away they are only dark panes."""
    if FAR: pane(m, line, [], o, mat, tint); [flatwin(m, o, w[0]) for w in wins]; [pane(m, Q.rect(*d), [], o + .02, 'paint', BROWN) for d in doors]; return
    pane(m, line, [*[w[0] for w in wins], *[Q.rect(*d) for d in doors]], o, mat, tint); [door(m, o, *d) for d in doors]; [opening(m, o, *w, **kw) for w in wins]
def pilaster(m, y0, y1, o, z0, z1, d=.13, cap=True):
    """Flat pilaster with a plinth and a moulded capital that carries on into the beam above."""
    box(m, -.1, o + d, y0, y1, z0, z1, 'stone', .01, tint=ST); box(m, -.1, o + d + .10, y0 - .10, y1 + .10, G0, z0 + .95, 'stone', .02, tint=ST)
    if cap and not FAR: Q.wrap(m, y0, y1, o + d, [(0, z1 - .75), (.05, z1 - .70), (.05, z1 - .62), (0, z1 - .58), (.0, z1 - .38), (.09, z1 - .28), (.09, z1 - .18), (.17, z1 - .06), (.17, z1)], -.3, 'stone', ST)
def hood(m, o, c, w, z, h, kind):
    """Moulded gable over an opening: 'ogee' swings up to a point, 'round' is a low bow with turned-up ends, 'gable' is nearly straight."""
    if FAR: prism(m, [(c - w / 2, z), (c + w / 2, z), (c, z + h)], o - .02, o + .18, 'stone', tint=ST); return
    half = {'ogee': [(1, 0), (.82, .02), (.62, .13), (.42, .34), (.22, .58), (.09, .82), (0, 1.0)], 'round': [(1, 0), (.86, .04), (.72, .22), (.52, .62), (.28, .92), (0, 1.0)], 'gable': [(1, 0), (.72, .22), (.36, .60), (.0, 1.0)]}[kind]
    pts = Q.sym(c, [(a * w / 2, z + b * h) for a, b in half]); pts = [p for i, p in enumerate(pts) if not i or p != pts[i - 1]]
    Q.frame(m, pts, [(0, o - .02), (0, o + .10), (.05, o + .13), (.07, o + .22), (.14, o + .30), (.19, o + .32), (.21, o - .02)], False, 'stone', ST)
    pane(m, kit.ccw(pts + [(c - w * .42, z - .32), (c + w * .42, z - .32)]), [], o + .05, 'stone', ST); Q.shell(m, o + .05, c, z + h * .30, min(.24, w * .11), n=5, tint=(1.0, .97, .92))
    for s in (-1, 1): Q.scroll(m, o + .10, c + s * w * .40, z - .14, .11, -s, math.pi / 2, .07, 1.2, tint=(1.0, .97, .92))
def door(m, o, c, w, z0, z1, top=None, frame=True):
    """Panelled double door set back in its stone frame."""
    pts = Q.rect(c, w, z0, z1); Q.reveal(m, pts, o, o - .42, 'stone', ST); pane(m, pts, [], o - .42, 'paint', BROWN); zt = top or z1; frame and Q.frame(m, [pts[0], pts[1], pts[2], pts[3]], [(0, o - .02), (0, o + .06), (.18, o + .09), (.24, o + .09), (.26, o - .02)], False, 'stone', ST)
    for i in (0, 1):
        y0, y1 = c - w / 2 + w * i / 2 + .05, c - w / 2 + w * (i + 1) / 2 - .05
        for a, b in ((.03, .20), (.24, .60), (.64, .97)): h = zt - z0; k = Mesh(); panel(k, o - .42, y0 + .07, y1 - .07, z0 + h * a, z0 + h * b, .07, 'paint', BROWN); panel(k, o - .40, y0 + .18, y1 - .18, z0 + h * a + .12, z0 + h * b - .12, .05, 'paint', tuple(1.25 * x for x in BROWN)); m.join(k)
        Q.disc(m, o - .42, (y0 + y1) / 2, z0 + (zt - z0) * .42, [(.15, 0), (.15, .07), (.08, .11), (.001, .11)], 12, 'paint', tuple(1.4 * x for x in BROWN))
    if top: box(m, o - .42, o - .30, c - w / 2, c + w / 2, top, top + .16, 'paint', .02, tint=BROWN); panel(m, o - .42, c - w / 2 + .15, c + w / 2 - .15, top + .28, z1 - .12, .06, 'paint', tuple(1.3 * x for x in BROWN))
def saintly(m, o, c, z, kind):
    if FAR: return
    k = Q.saint(2.05, kind, 3200); m.join(k, (o, c, z))
def front(m):
    z1 = 7.35; small = [(Z(1295), Z(1228)), (Z(1112), Z(1042)), (Z(928), Z(860))]
    for a, b, c in ((Y0, P0, Y(304)), (P1, Y1, Y(979))): wall(m, 0, [(a, G0), (b, G0), (b, 8.9), (a, 8.9)], [(Q.rect(c, .82, *z), 2, [sum(z) / 2]) for z in small], PINK, surround=.22)
    big = [(Q.rect(Y(480), 1.62, Z(1013), Z(885)), 2, [Z(949)]), (S.HOLE['middle'], 2, [Z(949)]), (S.HOLE['arch'], 2, []), (Q.rect(Y(805), 1.62, Z(1013), Z(885)), 2, [Z(949)])]
    sides = [(Y(481), 1.72, Z(1420), Z(1258)), (Y(805), 1.72, Z(1420), Z(1258))]; main = (C, 2.7, Z(1420), Z(1195)); niches = [Q.arched(Y(c), 1.12, Z(1168), Z(1085), .56) for c in (481, 803)]
    line = [(P0, G0), (P1, G0), (P1, 8.9), (P0, 8.9)]
    if FAR: pane(m, line, [], OC, 'stone', ST); [flatwin(m, OC, w[0]) for w in big]; [pane(m, Q.rect(*d), [], OC + .02, 'paint', BROWN) for d in (*sides, main)]; [pane(m, n, [], OC + .02, 'stone', (.55, .53, .5)) for n in niches]
    else:
        pane(m, line, [*[w[0] for w in big], *[Q.rect(*d) for d in (*sides, main)], *niches], OC, 'stone', ST); [opening(m, OC, *w, surround=0) for w in big]; [door(m, OC, *d, frame=False) for d in sides]; door(m, OC, *main, top=Z(1245), frame=False)
        for (c, w), kind in zip(((Y(481), 1.12), (Y(803), 1.12)), ('peter', 'paul')):
            Q.niche(m, c, w, Z(1168), Z(1085), OC, .52, tuple(.5 * v for v in ST)); saintly(m, OC - .22, c, Z(1166), kind)
    for y, q in ((P0, 1), (P1, -1)): f = [(0, y, G0), (OC, y, G0), (OC, y, 8.9), (0, y, 8.9)]; m.add(f[::q], [[0, 1, 2, 3]], 'stone', tint=ST)      # where the middle steps forward
    for a, b in ((Y0 + .05, Y0 + 1.25), (Y1 - 1.25, Y1 - .05)): pilaster(m, a, b, 0, G0 + .1, z1, cap=False)
    for a, b in ((P0 + .03, P0 + 1.23), (P1 - 1.23, P1 - .03)): pilaster(m, a, b, OC, G0 + .1, z1, cap=False)
    m.join(S.front(2 if FAR else 0)); FAR or saul(m)
    for a, b in ((Y0 + 1.5, P0 - .35), (P1 + .35, Y1 - 1.5)):            # stone benches between the pilasters
        if not FAR: box(m, 0, .48, a, b, -6.42, -6.30, 'stone', .02, tint=ST); [box(m, .02, .40, y - .13, y + .13, G0, -6.42, 'stone', .02, tint=ST) for y in (a + .3, (a + b) / 2, b - .3)]
def saul(m):
    """The oval relief over the main door: Saul struck by the light, only as rough shapes."""
    o = OC; rr = np.random.default_rng(3)
    for a in np.radians(np.arange(215, 330, 14)): tube(m, [(o + .25, C + .05, Z(1072)), (o + .29, C + .05 + .55 * math.cos(a), Z(1072) + .62 * math.sin(a))], [.05, .03], 'plaster', 4, tint=Q.OS)
    for y, z, r in ((-.2, .52, .16), (.05, .58, .19), (.28, .5, .15), (-.1, -.38, .2), (.15, -.42, .22), (.3, -.25, .13), (-.32, -.3, .13), (.0, -.12, .12)): Q.ell(m, (o + .26, C + y, Z(1092) + z), (.09, r, r * .7), rr.uniform(-40, 40), 8, 6)
def pediment(m):
    a, b, z0, za = Y(362), Y(924), 9.55, 13.75; pane(m, kit.ccw([(a, z0), (b, z0), (C, za)]), [], OC - .05, 'stone', ST)
    pane(m, kit.ccw([(a, z0), (b, z0), (C, za)]), [], -1.55, 'stone', ST, True); box(m, -1.2, OC, C - .62, C + .62, za + .1, za + 1.1, 'stone', .03, True, ST); Q.wrap(m, C - .62, C + .62, OC, [(0, za + 1.0), (.12, za + 1.12), (.14, za + 1.22), (0, za + 1.3)], -1.2, 'stone', ST); box(m, -1.0, OC - .1, C - .5, C + .5, za + 1.25, za + 1.42, 'stone', tint=ST)
    k = Mesh(); FAR or Q.ironcross(k, -.4, C, za + 1.42, 3.4, .035); k.m = ['iron'] * len(k.m); k.t = [(1, 1, 1)] * len(k.t); m.join(k)
    if FAR: tube(m, [(-.4, C, za + 1.4), (-.4, C, za + 4.7)], .05, 'iron', 4); tube(m, [(-.4, C - .9, za + 3.7), (-.4, C + .9, za + 3.7)], .05, 'iron', 4)
def tower(m, c, time):
    """Plain walls, dark room and bell; the carved stone, dial, columns, lantern and dome are parts/carved/sao_paulo.py."""
    IN = tuple(v * .4 for v in ST)                                 # the page draws no shade inside the openings: painted
    cx, h, z0, z1, z2 = -2.72, 2.33, 9.5, Z(588), Z(345)
    def face():
        k = Mesh(); wall(k, h, [(-h, z0), (h, z0), (h, z1), (-h, z1)], [], ST); w = 1.08; hole = Q.arched(0, w, Z(543), Z(440), .54, L(12, 6)); b = h - .10
        if FAR: pane(k, [(-b, z1), (b, z1), (b, z2), (-b, z2)], [], b, 'stone', ST); flatwin(k, b, hole)
        else: pane(k, [(-b, z1), (b, z1), (b, z2), (-b, z2)], [hole], b, 'stone', ST); Q.reveal(k, hole, b, b - 1.13, 'stone', IN); pane(k, Q.rect(0, 2.2, z1, z2), [], b - 1.13, 'plaster', (.17, .155, .13))
        return k
    for d in range(4): kit.out(m, face(), (cx, c), 90 * d)
    t = S.tower(2 if FAR else 1, time); t.t = [(.15, .125, .09) if max(abs(a - b) for a, b in zip(q, (.40, .33, .22))) < 1e-6 else q for q in t.t]; m.join(t, (cx, c, 0))      # the ovals of the lantern are open: darker than the wall in the page
    if not FAR: lathe(m, [(.46, Z(526)), (.40, Z(521)), (.27, Z(505)), (.20, Z(488)), (.05, Z(484))], (cx + h - .62, c, 0), 'paint', 16, (.035, .075, .062)); box(m, cx + h - .75, cx + h - .5, c - .5, c + .5, Z(484), Z(476), 'paint', tint=(.035, .075, .062)); prism(m, [(c - .16, Z(476)), (c + .16, Z(476)), (c + .1, Z(444)), (c - .1, Z(444))], cx + h - .72, cx + h - .54, 'paint', tint=(.035, .075, .062))
def side(m, right):
    """The flank of the front block and everything behind it; u runs from the front to the back."""
    k = Mesh(); s = 1 if right else -1; f = lambda u: s * (3.1 - u) if right else u - 3.1                                    # block 6.2 m deep, its middle at u = 3.1
    wall(k, 0, [(-3.1, G0), (3.1, G0), (3.1, 8.9), (-3.1, 8.9)], [(Q.rect(.1, .82, *z), 2, [sum(z) / 2]) for z in ((-3.9, -2.4), (.2, 1.75), (4.4, 5.9))], PINK, surround=.18); [pilaster(k, a, b, 0, G0 + .1, 7.35) for a, b in ((-3.05, -2.1), (2.1, 3.05))]
    kit.out(m, k, (-3.1, Y1 if right else Y0), 90 if right else -90)
def nave(m):
    e, zl, ze, zr, y0, y1 = 24.05, 3.3, 9.0, 13.9, 5.0, 22.0; u0, u1, u2, u3 = 6.2, 30.2, 44.5, 52.2                         # aisle front, its eave, nave eave and ridge
    def flank(L_, wins, line_z, tint, low=None, doors=()):
        k = Mesh(); wall(k, 0, [(0, G0), (L_, G0), (L_, line_z), (0, line_z)], wins, tint, 'plaster', doors, surround=.16, deep=.25)
        if low: pane(k, [(0, G0), (L_, G0), (L_, low[0]), (0, low[0])], [] if FAR else [*[w[0] for w in wins if min(p[1] for p in w[0]) < low[0]], *[Q.rect(*d) for d in doors]], .012, 'plaster', low[1])
        run(k, [(-.1, line_z - .35), (.08, line_z - .3), (.12, line_z - .1), (.30, line_z), (.30, line_z + .1), (-.1, line_z + .14)], 0, L_, 'stone', ST); run(k, [(-.1, G0), (.06, G0), (.06, -6.1), (-.1, -6.05)], 0, L_, 'stone', PINK); return k
    # right: along Rua de São Paulo. The long side is seen from outside with the back on its right hand
    lr = u3 - u0; wr = [(Q.rect(x, .95, -4.9, -3.55), 2, [-4.2]) for x in np.arange(8.4, lr - 1, 3.9)] + [(Q.rect(x, 1.05, .0, 1.95), 2, [.65, 1.3]) for x in np.arange(4.5, lr - 1, 3.9)]; k = flank(lr, wr, zl, YEL, (-3.05, DEEP), [(2.4, 1.35, -6.75, -3.6)]); hood(k, .02, 2.4, 2.0, -3.25, .6, 'ogee')
    kit.stand(m, k, (-u0, e), (-u3, e))
    lu = u1 - u0; k = flank(lu, [(Q.rect(x, .95, 5.3, 6.9), 2, [6.1]) for x in np.arange(3, lu - 1, 4.6)], ze, YEL); k.v = [(o, y, max(z, 2.5)) for o, y, z in k.v]; kit.stand(m, k, (-u0, y1), (-u1, y1)); kit.stand(m, k, (-u1, y0), (-u0, y0))
    # left: annex with a door to the square
    la = u3 - .05; k = flank(la, [(Q.rect(x, 1.0, z, z + 1.7), 2, [z + .85]) for z in (-4.6, .2) for x in np.arange(2.5, la - 1, 4.4)], 3.0, (.80, .76, .68)); kit.stand(m, k, (-u3, .55), (-.05, 0))
    k = Mesh(); wall(k, 0, [(0, G0), (Y0, G0), (Y0, 2.4), (0, 2.4)], [(Q.rect(2.6, 1.05, -1.15, .75), 2, [-.2])], PINK, doors=[(2.55, 1.7, -6.75, -3.65)], surround=.2)
    run(k, [(-.1, 2.1), (.08, 2.15), (.14, 2.35), (.36, 2.45), (.36, 2.6), (-.1, 2.7)], -.1, Y0, 'stone', ST); run(k, [(-.1, 2.6), (.02, 2.6), (.02, 3.3), (-.3, 3.35)], 0, Y0, 'stone', ST); m.join(k, (-.05, 0, 0))
    # back
    wb = [(Q.rect(x, 1.0, z, z + 1.7), 2, [z + .85]) for z in (-4.4, .3) for x in np.arange(2.5, e - 1.5, 3.6)]; k = flank(e - .3, wb, 3.2, (.80, .76, .68)); kit.stand(m, k, (-u3, e), (-u3, .3))
    def r(*q, mat='tile', t=TILE):
        f = list(range(len(q))); n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); m.add(list(q), [f[::-1] if n[2] < -1e-6 else f], mat, tint=t)      # roofs look up, upright faces as given
    c = 13.5; w = u0 - .1
    r((-w, y1 + .28, ze + .1), (-w, c, zr), (-u1 - .3, c, zr), (-u1 - .3, y1 + .28, ze + .1)); r((-w, y0 - .28, ze + .1), (-u1 - .3, y0 - .28, ze + .1), (-u1 - .3, c, zr), (-w, c, zr))                       # nave roof
    r((-u1, y0, 2.6), (-u1, y0, ze), (-u1, c, zr), (-u1, y1, ze), (-u1, y1, 2.6), mat='plaster', t=(.80, .76, .68)); r((-u0, y0, 9), (-u0, y1, 9), (-u0, c, zr), mat='plaster', t=(.80, .76, .68)); r((0, Y0, 9.52), (0, Y1, 9.52), (-u0, Y1, 9.52), (-u0, Y0, 9.52), mat='stone', t=(.75, .73, .7))
    r((-u0, Y0, 2.), (-u0, Y1, 2.), (-u0, Y1, 9.5), (-u0, Y0, 9.5)[:3], mat='stone', t=(.95, .92, .88)); m.f[-1] = m.f[-1][::-1]
    a, b, zc, zd = 8.7, 18.0, 7.9, 10.2                                                                                             # choir, lower
    for p, q in (((-u1, b), (-u2, b)), ((-u2, a), (-u1, a))): k = Mesh(); n = abs(p[0] - q[0]); wall(k, 0, [(0, 2.6), (n, 2.6), (n, zc), (0, zc)], [(Q.rect(x, 1.1, 4.4, 6.4), 2, [5.4]) for x in (3.5, n - 3.5)], YEL, 'plaster', surround=.16); kit.stand(m, k, p, q)
    r((-u2, b, 2.6), (-u2, a, 2.6), (-u2, a, zc), (-u2, c, zd), (-u2, b, zc), mat='plaster', t=(.80, .76, .68)); r((-u1, b + .03, zc), (-u1, c, zd), (-u2 - .3, c, zd), (-u2 - .3, b + .03, zc)); r((-u1, a - .03, zc), (-u2 - .3, a - .03, zc), (-u2 - .3, c, zd), (-u1, c, zd))
    # low roofs lean against the walls
    r((-u0, e + .2, zl + .1), (-u0, y1, 4.6), (-u1, y1, 4.6), (-u1, e + .2, zl + .1)); r((-u1, e + .2, zl + .1), (-u1, b, 4.4), (-u3, b, 4.4), (-u3 - .2, e + .2, zl + .1)); r((-.3, .1, 3.1), (-u1, .1, 3.1), (-u1, y0, 4.2), (-.3, y0, 4.2)); r((-u1, .1, 3.1), (-u3 - .2, .1, 3.1), (-u3, a, 4.2), (-u1, a, 4.2)); r((-u2, b, 4.4), (-u2, a, 4.2), (-u3 - .2, a, 4.2), (-u3 - .2, b, 4.4)); r((-u3 - .15, .1, 3.1), (-u3 - .15, a, 4.2), (-u3 - .15, b, 4.4), (-u3 - .15, e + .2, 3.4), mat='plaster', t=(.80, .76, .68)); m.f[-1] = m.f[-1][::-1]
    r((-.3, .1, 2.6), (-.3, y0, 2.6), (-.3, y0, 4.2), (-.3, .1, 3.1), mat='plaster', t=(.80, .76, .68)); r((-u1, e + .2, zl + .1), (-u1, y1, 2.6), (-u1, y1, 4.6), mat='plaster', t=YEL)      # their open ends
def church(m):
    k = Mesh(); [f(k) for f in (front, pediment)]; [tower(k, y, t) for y, t in S.TOWERS]; side(k, True); side(k, False); nave(k); box(k, -3.2, -.2, 8.5, 19.4, 9.5, Z(588), 'stone', .02, True, ST)
    kit.stand(m, k, A, B)
def pieces(b):
    b.piece('sao_paulo_church', church, cell=2.5); loc = lambda o, y: Q.loc((A, B), o, y); W = [(-52.3, .3), (-.5, 0), (-.05, Y0), (0, P0), (OC, P0), (OC, P1), (0, P1), (0, Y1), (-52.3, 24.1), (-52.3, .3)]
    for p, q in zip(W, W[1:]): WALLS.append((*loc(*q), *loc(*p), -8., 5.))
    for s in (-1, 1): POSTS.append((*loc(OC + .4, C + s * 2.), .45, -8., -2.))
