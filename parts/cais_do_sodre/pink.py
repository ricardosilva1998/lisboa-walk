# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pink Street and Rua do Alecrim: two arches, ramp walls with iron railings, umbrellas, bar tables; the Duke's pedestal on the square.
Photos: c580, c565, c576 arch; c575, c543 umbrellas; c563, c538 street; c244, c478 pedestal."""
import json
import base
from base import *
from mathutils import Matrix
G = np.load(HERE / 'cache/ground.npz'); R = np.random.default_rng(1949)
AX0, AX = np.array([-580., -640.]), np.array([39., 120.]) / math.hypot(39, 120)                       # Rua do Alecrim's axis, as in plan.py
PINK = np.array([(-536.0,-596.4),(-552.0,-596.7),(-561.0,-596.6),(-567.5,-593.6),(-574.2,-588.8),(-600.5,-565.0),(-641.3,-527.3)])
YELLOW, OCHRE, GREY = (.86, .50, .085), (.80, .60, .33), (.55, .53, .48)
def rail(m, pts, h=1.0, gap=.13):
    """Iron railing on a line of (x, y, z): flat bars, a rail near the foot, a handrail, spear heads on every tenth bar (photo c538)."""
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; at = lambda t: np.array([np.interp(t, s, p[:, i]) for i in range(3)]); up = np.array([0, 0, 1.])
    line = [at(t) for t in np.linspace(0, s[-1], max(2, round(s[-1] / 1.5) + 1))]
    for z, r in ((.10, .014), (h - .14, .012), (h, .022)): tube(m, [q + up * z for q in line], r, 'iron', L(6, 3))
    if FAR: return
    for i, t in enumerate(np.arange(gap / 2, s[-1], gap)):
        q = at(t); big = i % 12 == 0; tube(m, [q, q + up * (h + (.10 if big else 0))], .020 if big else .0085, 'iron', 6 if big else 4)
        if big: loft(m, q[0], q[1], [(.02, 0), (.034, .05), (.028, .10), (.004, .20)], q[2] + h + .10, 6, mat='iron')
        elif i % 2: tube(m, [q + up * (h - .14) + np.array([*((at(min(t + gap, s[-1])) - q)[:2] * f), .055 * math.sin(math.pi * f)]) * 1. for f in (0, .5, 1)], .006, 'iron', 3)
    for t in np.arange(.55, s[-1] - .4, 1.04):                    # cast iron rings and hearts between the bars (photo c538)
        q = at(t); u = (at(t + .1) - q)[:2]; u = np.array((*u / np.hypot(*u), 0))
        for z, r in ((h - .30, .085), (.27, .085)): tube(m, [q + up * (z + r * math.sin(a)) + u * r * math.cos(a) for a in np.linspace(0, math.tau, 9)], .009, 'iron', 3)
def pier(m, q, h=1.0):
    """Heavy stone post at the end of a railing, with a cone on top (photo c538)."""
    x, y, z = q; c = (.58, .56, .50)
    for half, z0, z1 in ((.30, -.1, .22), (.24, .22, h + .12), (.32, h + .12, h + .26)): box(m, x - half, x + half, y - half, y + half, z + z0, z + z1, 'stone', .025, True, tint=c)
    loft(m, x, y, [(.08, 0), (.17, .10), (.12, .24), (.03, .36)], z + h + .26, 8, mat='stone')
def ellipse(c, w, zs, rise, n): return [(c + w / 2 * math.cos(t), zs + rise * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]
def arch_bridge(b, name, east, west, low, deck, span, spring, crown, wall, vault, key):
    """east, west: the two faces as (left end, right end) seen from outside."""
    n = L(28, 10); W = {}
    def side(m, face, dk):
        a, e = np.array(face[0]), np.array(face[1]); w = float(np.hypot(*(e - a))); c = w / 2; f = Mesh(); ring = ellipse(c, span, spring, crown - spring, n); lo = low - .25; hole = [(c + span / 2, lo)] + ring + [(c - span / 2, lo)]; top = dk + .16; W[id(face)] = (a, (e - a) / w, ring, c)
        line = [(0, lo), hole[-1], *ring[::-1], hole[0], (w, lo), (w, top), (0, top)]; pane(f, ccw(line), [], 0, 'plaster', wall)
        out_ = ellipse(c, span + 1.15, spring, crown - spring + .56, n); f.add([(.09, *q) for q in ring] + [(.09, *q) for q in out_], [[i, n + 1 + i, n + 2 + i, i + 1] for i in range(n)], 'stone', tint=GREY); f.add([(.09, *q) for q in out_] + [(0, *q) for q in out_], [[i, n + 1 + i, n + 2 + i, i + 1] for i in range(n)], 'stone', tint=(.42, .40, .36)); f.add([(.09, *q) for q in ring] + [(-.02, *q) for q in ring], [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], 'stone', tint=GREY)
        for s in (-1, 1):                                            # piers with foot and impost
            y0, y1 = sorted((c + s * span / 2, c + s * (w / 2 + .04))); box(f, -.02, .16, y0, y1, lo, spring - .30, 'stone', .015, tint=(.80, .74, .66)); box(f, -.02, .23, y0 - .03, y1 + .03, lo, low + .55, 'stone', .02, tint=(.66, .62, .55))
            for z0, z1, o in ((-.30, -.20, .19), (-.20, -.06, .25), (-.06, .02, .30)): box(f, -.02, o, y0 - (o - .16), y1 + (o - .16), spring + z0, spring + z1, 'stone', .012, tint=(.52, .49, .44))
        if key: prism(f, [(c - .24, crown - .10), (c + .24, crown - .10), (c + .36, crown + .72), (c - .36, crown + .72)], .05, .30, 'stone', .03, (.40, .385, .36)); prism(f, [(c - .13, crown + .10), (c + .13, crown + .10), (c + .17, crown + .52), (c - .17, crown + .52)], .30, .34, 'stone', .02, (.34, .33, .31)); ball(f, (.18, c, crown + .84), .11, 'stone', L(10, 6), L(7, 4), (.45, .43, .40))
        run(f, [(-.05, top - .30), (.10, top - .30), (.14, top - .22), (.14, top - .06), (.20, top), (.20, top + .16), (-.45, top + .16)], 0, w, 'stone', (.46, .445, .41), 1.2)
        f.add([(-.44, 0, top - .9), (-.44, w, top - .9), (-.44, w, top + .155), (-.44, 0, top + .155)], [[3, 2, 1, 0]], 'stone', tint=(.46, .445, .41))      # seen from the road, else the back of the yellow wall
        stand(m, f, a, e)
    def both(m): side(m, east, deck[0]); side(m, west, deck[1])
    def inside(m):
        (a, d, r, c), (a2, d2, r2, c2) = W[id(east)], W[id(west)]; k = L(8, 1); P = lambda q, s: np.array([*(a + d * q[0]), q[1]]) * (1 - s) + np.array([*(a2 + d2 * (2 * c2 - (q[0] - c + c2))), q[1]]) * s        # the west face is seen from the other side: mirrored
        rows = [[P(q, s) for q in r] for s in np.linspace(0, 1, k + 1)]; v = [tuple(q) for row in rows for q in row]; u = [(i / n, s) for s in np.linspace(0, 1, k + 1) for i in range(n + 1)]; m.add(v, [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(k) for i in range(n)], vault[0], True, vault[1], u if vault[0] == 'mural' else None)
        for q in (r[0], r[-1]):                                       # side walls with a door each
            e0, e1 = P((q[0], 0), 0)[:2], P((q[0], 0), 1)[:2]; f = Mesh(); l = float(np.hypot(*(e1 - e0))); box(f, -.3, 0, 0, l, low - .25, spring, 'stone', tint=(.74, .66, .60)); box(f, -.02, .10, 0, l, low - .25, low + .42, 'stone', .01, tint=(.60, .56, .50)); run(f, [(-.02, spring - .20), (.07, spring - .16), (.12, spring - .04), (.12, spring + .02), (-.02, spring + .02)], 0, l, 'stone', (.55, .51, .47))
            y = l * .36; box(f, -.02, .035, y - .62, y + .62, low, low + 2.25, 'planks', tint=(.20, .15, .12)); [box(f, 0, .09, y + s * .72 - .10, y + s * .72 + .10, low, low + 2.3, 'stone', .01, tint=(.70, .66, .60)) for s in (-1, 1)]; box(f, 0, .09, y - .82, y + .82, low + 2.25, low + 2.47, 'stone', .01, tint=(.70, .66, .60)); box(f, 0, .06, l * .74 - .38, l * .74 + .38, low + 1.0, low + 2.1, 'dark', .01)
            stand(m, f, e0, e1) if q is r[0] else stand(m, f, e1, e0)
    b.piece(name, both, inside, cell=1.2)
def on_ramp(pts, dz=0.): p = np.asarray(pts, float); z = np.interp((p - AX0) @ AX, RS, RZ); return np.c_[p, z + dz]
import ast; _t = (HERE / 'plan.py').read_text(); _v = {n.targets[0].id: n.value for n in ast.parse(_t.replace('RAMP_S = ', '\nRAMP_S = ').replace('; RAMP_Z', '\nRAMP_Z')).body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
RS, RZ, RAMP_W, RAMP_E, TRI = (ast.literal_eval(_v[k]) for k in ('RAMP_S', 'RAMP_Z', 'RAMP_W', 'RAMP_E', 'TRIANGLE'))                     # one source for the ramp: plan.py
def walls(m):
    """Retaining walls of the ramp: stone foot, plaster, coping."""
    for k, s in (('wall_w', -1), ('wall_e', 1), ('wall_e2', 1), ('wall_w2', -1)):
        w = G[k]
        for a, e in zip(w, w[1:]):
            q = [(a[0], a[1]), (e[0], e[1])]; za, ze = a[2], e[2]; ta, te = a[3] + .14, e[3] + .14
            if s < 0: q, (za, ze), (ta, te) = q[::-1], (ze, za), (te, ta)
            d = np.subtract(q[1], q[0]); l = float(np.hypot(*d)); f = Mesh(); f.add([(0, 0, za - .3), (0, l, ze - .3), (0, l, te), (0, 0, ta)], [[0, 1, 2, 3]], 'plaster', tint=YELLOW if k in ('wall_w', 'wall_e') else OCHRE)
            if ta - za > .35: f.add([(.06, 0, za - .3), (.06, l, ze - .3), (.06, l, min(ze + .5, te)), (.06, 0, min(za + .5, ta))], [[0, 1, 2, 3]], 'stone', tint=(.62, .59, .53)); f.add([(.06, 0, min(za + .5, ta)), (.06, l, min(ze + .5, te)), (0, l, min(ze + .5, te)), (0, 0, min(za + .5, ta))], [[0, 1, 2, 3]], 'stone', tint=(.62, .59, .53))
            v = [(o, y, z + h) for y, z in ((0, ta), (l, te)) for o, h in ((.10, -.16), (.10, .0), (-.34, .0), (-.34, -.14))]; f.add(v, [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [0, 1, 2, 3], [7, 6, 5, 4]], 'stone', tint=(.55, .53, .48)); stand(m, f, *q)
def rails(m):
    inset_ = lambda p, s: [tuple(np.array(q) - s * np.array([AX[1], -AX[0]]) * .13) for q in p]
    for p, s in ((RAMP_W[:4], -1), (RAMP_E[:4], 1), (RAMP_E[4:6], 1), ([RAMP_W[7], RAMP_W[8]], -1), ([RAMP_E[6], RAMP_E[7]], 1)):
        q = np.array(inset_(p, s)); k = max(1, round(float(np.hypot(*(q[-1] - q[0])) / 2))); d = np.linalg.norm(np.diff(q, axis=0), axis=1); c = np.r_[0, np.cumsum(d)]; t = np.linspace(0, c[-1], k + 1); pts = on_ramp(np.c_[np.interp(t, c, q[:, 0]), np.interp(t, c, q[:, 1])], .15 if s else 0); rail(m, pts); pier(m, pts[0]); pier(m, pts[-1])
RAINBOW = [(.72, .46, .02), (.42, .50, .03), (.08, .33, .04), (.02, .18, .07), (.02, .15, .17), (.03, .13, .30), (.02, .05, .18), (.012, .02, .07), (.09, .02, .09), (.22, .015, .07), (.42, .012, .03), (.55, .02, .015), (.62, .07, .012), (.68, .16, .012), (.72, .27, .012), (.74, .37, .015)]
def brolly(m):
    """Rainbow umbrella, 16 panels, 1.15 m wide, hanging from its tip (photo c575)."""
    k, r = 16, .575; w = np.arange(k) * math.tau / k; prof = L([(.004, .0), (.25, -.055), (.46, -.17), (.575, -.30)], [(.004, 0), (.575, -.28)])
    for i in range(k):
        a, e = w[i], w[i] + math.tau / k; mid = (a + e) / 2; col = np.array(RAINBOW[i]) * 1.15; v = [(q * math.cos(t), q * math.sin(t), z) for q, z in prof for t in (a, e)]
        if not FAR: v += [(.545 * math.cos(mid), .545 * math.sin(mid), -.275)]                # the edge is pulled in between the ribs
        n = len(prof); f = [[2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1] for j in range(n - 1)]
        if not FAR: f[-1] = [2 * n - 4, 2 * n - 2, 2 * n, 2 * n - 1, 2 * n - 3]
        m.add(v, f, 'paint', tint=tuple(col))
    if FAR: return
    tube(m, [(0, 0, .09), (0, 0, -.62)], .007, 'iron', 5); tube(m, [(0, 0, -.60), (0, 0, -.72), (.02, 0, -.775), (.06, 0, -.79), (.095, 0, -.76), (.10, 0, -.72)], .013, 'iron', 6, True, up=(0, 1, 0)); [tube(m, [(.30 * math.cos(t), .30 * math.sin(t), -.085), (0, 0, -.27)], .0025, 'metal', 3) for t in w[::2]]
def along(s, o=0.):
    """Point on the pink street, s metres from its east end, o metres to the left (north-east side is +)."""
    d = np.linalg.norm(np.diff(PINK, axis=0), axis=1); c = np.r_[0, np.cumsum(d)]; i = min(np.searchsorted(c, s, 'right') - 1, len(d) - 1); t = (PINK[i + 1] - PINK[i]) / d[i]; p = PINK[i] + t * (s - c[i]); return p[0] - t[1] * o, p[1] + t[0] * o, math.degrees(math.atan2(t[1], t[0]))
floor_z = lambda s: float(np.interp(s, [0, 50, 70, 90, 140], [-6.2, -6.25, -6.4, -6.6, -7.0]))
UMB = [(s, o) for i, s in enumerate(np.arange(45, 79, 1.75)) for o in np.arange(-3, 3.1, 1.25) + (.3 if i % 2 else -.3)]
def wires(m):
    if FAR: return
    for i, s in enumerate(np.arange(45, 79, 1.75)): a, e = along(s, -4.4), along(s, 4.4); z = floor_z(s) + 4.98 + .12 * math.sin(i * 2.1); tube(m, [(a[0], a[1], z + .12), ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2, z), (e[0], e[1], z + .12)], .003, 'dark', 3)
SHAFT = [(4.20, -.80), (4.20, .34), (4.18, .36), (2.40, .36), (2.40, .64), (2.36, .66), (2.27, .72), (2.17, .81), (2.10, .92), (2.07, .96), (2.03, .97), (2.00, 1.34), (2.03, 1.36), (2.07, 1.42), (2.14, 1.45), (2.14, 1.62), (2.10, 1.65), (1.29, 1.80), (1.27, 1.84), (1.25, 2.40), (1.23, 2.44), (1.17, 2.46), (1.17, 2.53), (1.11, 2.57), (1.09, 2.63), (1.00, 2.68), (.95, 2.76), (.94, 2.82), (.845, 4.60), (.88, 4.62), (.90, 4.66), (.88, 4.71), (.85, 4.73), (.85, 4.90), (.90, 4.95), (.95, 5.03), (1.04, 5.08), (1.11, 5.10), (1.12, 5.22), (1.08, 5.25), (.92, 5.29), (.82, 5.34), (.77, 5.42), (.75, 5.79), (.74, 5.80), (0, 5.80)]      # half width, height (photo c244)
DAMP = ((-.8, .02, .30, .36, .40, .9, .97, 1.30, 1.37, 1.46, 1.8, 2.44, 2.55, 2.8, 4.55, 4.61, 4.75, 5.05, 5.12, 5.3, 5.8), (.62, .70, 1., .97, .84, 1., .93, .97, .74, 1., .93, .97, .84, 1., .97, .88, .93, .74, 1., .92, 1.))      # a little darker under the ledges and at the foot
def pedestal(m):
    """Duke of Terceira, 1877, almost white lioz: low step, flared foot, plinth, tapering shaft, cornice. The bronze figure is the statue session's; it stands at PEDESTAL_TOP."""
    x, y, z, w = DUKE; t = Mesh(); lathe4(t, SHAFT, (1., .93, .80), DAMP)
    if not FAR:
        relief(t)
        for r, z0, z1, at in ((4.205, .0, .33, (-2.7, -.9, 1.0, 2.8)), (2.405, .37, .63, (-1.2, .1, 1.3)), (2.025, .98, 1.33, (-.7, .6))):      # joints between the blocks
            for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)): [t.add([(q * c + r * s, q * s - r * c, h) for q, h in ((p - .006, z0), (p + .006, z0), (p + .006, z1), (p - .006, z1))], [[0, 1, 2, 3]], 'concrete', tint=(.40, .37, .32)) for p in at]
        f = Mesh(); [K.text(f, s, 0, h, q, 0, 'iron', 'Times New Roman Bold.ttf', .03) for s, h, q in (('AO', 3.92, .15), ('DUQUE DA TERCEIRA', 3.70, .135), ('MDCCCLXXVII', 3.48, .125))]
        t.v += [(v[1], .015 - v[0] - np.interp(v[2], (2.82, 4.60), (.94, .845)), v[2]) for v in f.v]; n = len(t.v) - len(f.v); t.t += f.t; t.m += f.m; t.s += f.s; t.f += [[n + a for a in q] for q in f.f]
    a = math.radians(w); t.v = [(x + p[0] * math.cos(a) - p[1] * math.sin(a), y + p[0] * math.sin(a) + p[1] * math.cos(a), z + p[2]) for p in t.v]; m.join(t)
def relief(t):
    """Coat of arms in a carved wreath on the front of the die (photos c244, c478)."""
    y, cz, stone, S = -.858, 4.40, (1.2, 1.12, .98), .8      # over the lettering
    for k in range(44):
        a = math.tau * k / 44; u = np.array((math.cos(a), math.sin(a))); side = 1 if math.cos(a) > 0 else -1; d = np.array((-u[1], u[0])) * side      # leaves climb on both sides from the foot
        for off, turn in ((-.05, -.6), (.05, .6)):
            c = u * (.43 + off) * S; e = d * math.cos(turn) + u * math.sin(turn) * side * -1; n = np.array((-e[1], e[0])); q = [c - e * .075, c + n * .032, c + e * .075, c - n * .032]
            if math.sin(a) > .1: continue      # garlands below the shield only, no closed ring
            v = [(p[0], y - .02, cz + p[1]) for p in q] + [(c[0], y - .065, cz + c[1])]; t.add(v, [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]] if np.cross(q[1] - q[0], q[2] - q[0]) > 0 else [[1, 0, 4], [2, 1, 4], [3, 2, 4], [0, 3, 4]], 'stone', tint=stone)
    def plate_(pts, out, tint):      # a flat carving: points (x, height) seen from the front, anticlockwise
        n = len(pts); v = [(x * S, y + .02, cz + h * S) for x, h in pts] + [(x * S, y - out, cz + h * S) for x, h in pts]; t.add(v, [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)] + [list(range(n, 2 * n))], 'stone', tint=tint)
    plate_([(0, -.30), (.15, -.20), (.20, -.04), (.20, .12), (-.20, .12), (-.20, -.04), (-.15, -.20)], .06, stone)
    plate_([(0, -.21), (.12, -.09), (.13, .06), (-.13, .06), (-.12, -.09)], .085, (.60, .56, .50))
    plate_([(-.17, .14), (.17, .14), (.20, .28), (.09, .21), (0, .31), (-.09, .21), (-.20, .28)], .06, stone)
def lathe4(t, prof, tint, dark=None): v = [(s * r, u * r, z) for r, z in prof for s, u in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; tint = tint if dark is None else np.repeat(np.outer(np.interp([z for _, z in prof], *dark), tint), 4, 0); t.add(v, [[k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i] for k in range(len(prof) - 1) for i in range(4)], 'concrete', tint=tint)      # dark: (heights, shares of the tint)
DUKE = (-594.4, -656.0, -5.05, -18.); PEDESTAL_TOP = DUKE[2] + 5.80
def tables(b):
    """Bar tables in the street, pieces of the shared terrace kit (parts/props/cafe.py)."""
    sys.path.insert(0, str(HERE.parent / 'props')); import cafe
    chairs = [cafe.metal_chair(colour=c, tub=t, seed=i) for i, (c, t) in enumerate((((.60, .58, .52), False), ((.03, .03, .032), True), ((.60, .58, .52), True)))]; tab = [cafe.table(cloth=None, bare=c, round_=True, foot='pedestal', on=()) for c in ((.62, .60, .55), (.05, .05, .05))]; para = cafe.umbrella(size=2.6, edge=2.12, top=2.7); n = 0; tris = lambda me: sum(len(p.vertices) - 2 for p in me.polygons)
    def put(me, x, y, z, w): nonlocal n; ob = bpy.data.objects.new(f'cds_{me.name}_{n}', me); b.top.objects.link(ob); ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(w), 4, 'Z'); n += 1; return tris(me)
    total = 0; POSTS.clear(); front = [(np.array(f['a']), np.array(f['b'])) for f in json.loads((HERE / 'data/houses.json').read_text())]
    def wall(s, side):                                              # metres from the middle of the street to the houses
        p = np.array(along(s, 0)[:2]); u = np.array(along(s, side)[:2]) - p; r = [9.]
        for a, e in front:
            M = np.c_[u, a - e]
            if abs(np.linalg.det(M)) > 1e-6: t, v = np.linalg.solve(M, a - p); r += [t] if t > 0 and 0 <= v <= 1 else []
        return min(r)
    for side in (-1, 1):
        for i, s in enumerate(np.arange(44, 80, 2.7)):
            if R.random() < .12: continue
            free = min(wall(s + d, side) for d in (-.9, 0, .9)); o = min(3.15, free - .5)
            if o < 2.35: continue                                    # no room between the pink and the wall
            x, y, w = along(s, side * o); z = floor_z(s); k = int(i // 4 + (side > 0)) % 2; total += put(tab[k], x, y, z, 0); POSTS.append((x, y, .75, z, z + .8))
            for e in (-1, 1): p = along(s + e * .66, side * (o + R.uniform(-.08, .08))); total += put(chairs[int(R.integers(2)) if k == 0 else 1], p[0], p[1], z, w + (90 if e > 0 else -90) + R.uniform(-14, 14))
            if i % 4 == 1 and free > 3.5: p = along(s + 1.35, side * min(3.2, free - 1.4)); total += put(para, p[0], p[1], z, w); POSTS.append((p[0], p[1], .3, z, z + 2))
    b.tris['tables'] = [total, 1]
POSTS = []
WALLS = []
def _walls():
    for side, line in ((-1, RAMP_W), (1, RAMP_E)):                   # railing for who is up on the ramp, retaining wall for who is on the lane
        q = on_ramp(np.array(line)[np.array([(np.array(p) - AX0) @ AX < 96 for p in line])])
        for a, e in zip(q, q[1:]):
            z = max(a[2], e[2]); up, down = ((e, a), (a, e)) if side < 0 else ((a, e), (e, a)); WALLS.append((*up[0][:2], *up[1][:2], min(a[2], e[2]) - .2, z + 1.15)); open_ = any(np.hypot(*((a + e)[:2] / 2 - np.mean(f, 0))) < 2 for f in (((-565.6,-599.4), (-562.5,-591.8)), ((-569.5,-588.1), (-572.9,-595.9)), ((-551.9,-568.2), (-547.6,-558.2)), ((-554.2,-552.1), (-558.9,-562.5)))); open_ or WALLS.append((*down[0][:2], *down[1][:2], -8., z - .3))
    for (e, w), span in (((((-565.6,-599.4), (-562.5,-591.8)), ((-569.5,-588.1), (-572.9,-595.9))), 6.2), ((((-551.9,-568.2), (-547.6,-558.2)), ((-554.2,-552.1), (-558.9,-562.5))), 8.6)):      # piers left and right of the two passages, and their inner sides
        e, w = np.array(e), np.array(w); f = lambda p, q, k: p + (q - p) * k; le, lw = np.hypot(*(e[1] - e[0])), np.hypot(*(w[1] - w[0])); ke, kw = (le - span) / 2 / le, (lw - span) / 2 / lw; ea, eb, wa, wb = f(*e, ke), f(*e, 1 - ke), f(*w, kw), f(*w, 1 - kw)
        for a, b in ((e[1], eb), (eb, wa), (wa, w[0]), (w[1], wb), (wb, ea), (ea, e[0])): WALLS.append((*a, *b, -8., -3.4))
    x, y, z, a = DUKE; a = math.radians(a); c = [(x + s * math.cos(a) - u * math.sin(a), y + s * math.sin(a) + u * math.cos(a)) for s, u in ((-4.2, -4.2), (-4.2, 4.2), (4.2, 4.2), (4.2, -4.2))]; WALLS.extend((*p, *q, z, z + 6) for p, q in zip(c, c[1:] + c[:1]))
_walls()
def pieces(b):
    arch_bridge(b, 'arch_pink', ((-565.6,-599.4), (-562.5,-591.8)), ((-569.5,-588.1), (-572.9,-595.9)), -6.2, (-1.05, -.85), 6.2, -3.45, -1.75, YELLOW, ('mural', (1, 1, 1)), True)
    arch_bridge(b, 'arch_paulo', ((-551.9,-568.2), (-547.6,-558.2)), ((-554.2,-552.1), (-558.9,-562.5)), -6.35, (2.62, 2.72), 8.6, -2.9, 1.35, OCHRE, ('plaster', (.72, .66, .56)), False)
    b.piece('ramp_walls', walls, cell=1.6); FAR or b.piece('ramp_rails', rails, cell=0, weather=False, lightmap=False); b.piece('duke_pedestal', pedestal, cell=1.0)
    p = [(*along(s, o)[:2], floor_z(s) + 4.9 + R.uniform(-.06, .06), R.uniform(0, 360)) for s, o in UMB]; FAR or b.copies('umbrella', brolly, p, weather=False); b.piece('umbrella_wires', wires, cell=0, weather=False, lightmap=False)
    if not FAR: tables(b)
