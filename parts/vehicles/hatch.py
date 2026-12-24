# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small five-door hatchback, 4.05 x 1.73 x 1.47 m, wheelbase 2.51. Own design. Origin under the middle of the wheelbase, front to -Y."""
import numpy as np
from surf import *

AX, WZ, R_WHEEL, TRACK = 1.255, .308, .315, .722      # axles at y = +-AX, wheel centre height (tyre sinks 7 mm: the flat spot), half track

# ---------- body surface
half = Curve([(-2.1, .735), (-1.9, .775), (-1.6, .815), (-1.255, .842), (-.7, .857), (0, .863), (.7, .862), (1.255, .852), (1.6, .826), (1.85, .790), (2.05, .75)], .14)
sect = Curve([(.0, -.085), (.17, -.066), (.24, -.040), (.32, -.026), (.42, -.018), (.52, -.010), (.62, -.002), (.70, .0), (.78, -.004), (.86, -.016), (.94, -.040), (1.02, -.078), (1.12, -.14)], .03)
line = Curve([(-2.1, .70), (-1.3, .755), (-.6, .785), (.3, .815), (1.2, .855), (2.0, .895)], .2)                    # shoulder crease
hood = Curve([(-2.3, .56), (-2.05, .690), (-1.9, .765), (-1.7, .832), (-1.45, .890), (-1.2, .930), (-1.0, .957), (-.8, .972), (-.4, .985), (.2, 1.005), (.9, 1.03), (1.5, 1.045), (2.0, 1.04)], .06)
nose = Curve([(0, -1.90), (.17, -1.955), (.25, -2.005), (.34, -2.040), (.46, -2.058), (.56, -2.060), (.64, -2.050), (.72, -2.022), (.80, -1.965), (.90, -1.85)], .025)
tail = Curve([(0, 1.85), (.2, 1.905), (.28, 1.945), (.40, 1.975), (.52, 1.983), (.60, 1.978), (.68, 1.962), (.85, 1.947), (1.0, 1.918), (1.15, 1.87)], .022)
gside = Curve([(.0, .012), (.88, .012), (.95, 0), (1.05, -.030), (1.15, -.066), (1.25, -.108), (1.35, -.156), (1.45, -.212), (1.55, -.28)], .03)
gplan = Curve([(-1.3, .60), (-1.0, .700), (-.75, .750), (-.4, .780), (.1, .791), (.6, .786), (1.1, .764), (1.5, .728), (1.9, .670)], .12)
roof = Curve([(-1.9, -.3), (-1.3, .75), (-1.15, .885), (-1.02, .965), (-.7, 1.135), (-.45, 1.262), (-.28, 1.338), (-.1, 1.398), (.1, 1.437), (.35, 1.460), (.6, 1.464), (.9, 1.452), (1.2, 1.425), (1.5, 1.385), (1.8, 1.332), (2.0, 1.295)], .06)
screen = Curve([(1.5, 1.50), (1.4, 1.585), (1.3, 1.655), (1.2, 1.715), (1.1, 1.768), (1.0, 1.822), (.9, 1.85), (.8, 1.85), (0, 1.85)], .06)

def under_windows(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    l = z - line(y); r = np.hypot(np.abs(y) - AX, z - WZ)
    w = half(y) + sect(z) - .16 * soft(l, .007) + .006 * bump((l + .015) / .035) - .012 * bump((z - .40 - .035 * y) / .055) * step(-1.0, -.6, y) * step(1.0, .6, y)
    w = w + .010 * bump((r - .352) / .055) * step(.2, .4, z)
    k = x / .75
    side = x - w; top = z - (hood(y) - .058 * k ** 2.6 + .010 * step(.40, .52, x + .10 * (y + 1.9)) * step(-.7, -1.2, y))
    front = nose(z) + .115 * k ** 2.6 - y; rear = y - tail(z) + .33 * soft(z - .855 - .02 * k ** 2, .006) + .085 * k ** 2.6
    return rmax(rmax(rmax(side, top, .055), front, .30), rear, .20)
def cabin(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; k = x / .75
    c = .15 * k ** 2
    gs = x - (gplan(y) + gside(z)); gt = z - (roof(y - c * step(.2, -.4, y)) - .050 * k ** 2); gr = y - screen(z) + .085 * k ** 2.4
    return rmax(rmax(gs, gt, .105), gr, .085)
def base(p): return rmin(under_windows(p), cabin(p), .022)

# ---------- lines the panels are cut along (x > 0 half). uv of the views: SIDE (y, z), TOP (x, y), FRONT (x, z), REAR (-x, z); None: rough 3D points
R_ARCH = .344
def arc(c, a0, a1, r=R_ARCH, n=12): a = np.radians(np.linspace(a0, a1, n)); return [(c + r * np.cos(t), WZ + .009 + r * np.sin(t)) for t in a]
def lines(B):
    e = B.edge; E = {}
    def egg(view, u, v, a, b, p, lean=0.): w = np.arange(48) * np.pi / 24; q = np.stack([np.cos(w), np.sin(w)], -1); q /= (np.abs(q) ** p).sum(1, keepdims=True) ** (1 / p); q = q * (a, b); q[:, 0] += lean * q[:, 1]; return e(view, np.vstack([q, q[:1]]) + (u, v), poly=True)
    # rear lamp: one smooth closed curve, cut where tailgate, bumper and side panel meet it
    tail_ = B.snap(spline(B.snap([(.590, 1.905, .740), (.592, 1.885, .80), (.603, 1.855, .90), (.622, 1.80, .962), (.660, 1.755, .986), (.710, 1.69, .982), (.755, 1.650, .950), (.785, 1.640, .895), (.798, 1.655, .84), (.800, 1.69, .775), (.790, 1.735, .728), (.755, 1.79, .708), (.70, 1.845, .701), (.64, 1.885, .700), (.603, 1.903, .712)]), 14, closed=True))
    E['tail_side'], E['tail_low'], E['tail_in'] = B.cut(tail_, (.622, 1.80, .962), (.790, 1.735, .728), (.603, 1.903, .712))
    # front: bonnet, lamp, bumper
    E['hood_rear'] = e(TOP, [(0, -1.105), (.30, -1.088), (.50, -1.03), (.62, -.955), (.70, -.875)])
    lamp = B.snap(spline(B.snap([(.432, -1.915, .704), (.53, -1.82, .750), (.635, -1.70, .790), (.71, -1.595, .822), (.752, -1.505, .838), (.777, -1.488, .826), (.790, -1.52, .795), (.787, -1.60, .752), (.772, -1.715, .697), (.742, -1.79, .667), (.68, -1.87, .644), (.58, -1.95, .629), (.475, -1.995, .630), (.432, -1.985, .648), (.418, -1.955, .672)]), 14, closed=True))
    E['lamp_top'], E['lamp_out'], E['lamp_low'] = B.cut(lamp, (.432, -1.915, .704), (.635, -1.70, .790), (.772, -1.715, .697))      # one closed curve, cut where bonnet, wing and bumper meet it
    E['hood_side'] = e(None, [(.70, -.875, .925), (.703, -1.10, .905), (.685, -1.35, .86), (.655, -1.58, .82), (.635, -1.70, .79)])
    E['hood_nose'] = e(FRONT, [(0, .722), (.2, .720), (.34, .712), (.432, .704)])
    E['bump_side'] = e(SIDE, [(-1.715, .697), (-1.62, .616), arc(-AX, 141, 141, n=1)[0]])
    E['arch_f1'] = e(SIDE, arc(-AX, 141, 193.8)); E['arch_f2'] = e(SIDE, arc(-AX, 141, -13.8, n=30))
    E['lip_f'] = e(None, [(0, -1.98, .235), (.3, -1.975, .235), (.52, -1.93, .235), (.66, -1.84, .235), (.75, -1.72, .235), E['arch_f1'][-1]])
    # doors
    ya, yb, yc = -.735, .392, .862; belt = lambda y: .966 + .022 * (y + .6)
    E['a_foot'] = e(None, [(.70, -.875, .925), (.745, -.845, .925), (.77, -.822, .915)])
    d0 = SIDE.to2(E['a_foot'][-1])
    E['door_f'] = e(SIDE, [d0, (-.795, .80), (-.762, .60), (-.742, .40), (ya, .235)])
    E['sill_f'] = e(SIDE, [(ya, .235), SIDE.to2(E['arch_f2'][-1])], n=6)
    E['door_low1'] = e(SIDE, [(ya, .235), (yb, .235)]); E['door_low2'] = e(SIDE, [(yb, .235), (yc, .235)])
    E['b1'] = e(SIDE, [(yb, .235), (yb + .004, .60), (yb + .012, belt(yb))]); E['b2'] = e(SIDE, [(yb + .012, belt(yb)), (yb + .024, 1.18), (yb + .033, 1.319)]); E['b3'] = e(SIDE, [(yb + .033, 1.319), (yb + .036, 1.366)], n=4)
    E['rail1'] = e(SIDE, [d0, (-.70, .996), (-.50, 1.118), (-.25, 1.242), (0, 1.325), (.22, 1.359), (yb + .036, 1.366)])
    E['rail2'] = e(SIDE, [(yb + .036, 1.366), (.70, 1.362), (.92, 1.343), (1.06, 1.31), (1.15, 1.235), (1.20, 1.12), (1.215, 1.02), (1.20, .90), (1.13, .765)] + [(AX - .415 * np.cos(np.radians(a)), WZ + .012 + .415 * np.sin(np.radians(a))) for a in (58, 40, 22)] + [(.846, .38), (yc, .235)])
    yf, yg = .330, .472
    E['belt1'] = e(SIDE, [(-.685, belt(-.685)), (-.3, belt(-.3)), (yf, belt(yf))]); E['belt1b'] = e(SIDE, [(yf, belt(yf)), (yb + .012, belt(yb))], n=4); E['belt2b'] = e(SIDE, [(yb + .012, belt(yb)), (yg, belt(yg))], n=4); E['belt2'] = e(SIDE, [(yg, belt(yg)), (.8, belt(.8)), (1.06, belt(1.06))])
    E['win1'] = e(SIDE, [(-.685, belt(-.685)), (-.50, 1.066), (-.25, 1.190), (0, 1.275), (.22, 1.311), (yf, 1.317)]); E['win1b'] = e(SIDE, [(yf, 1.317), (yb + .033, 1.319)], n=4); E['win2b'] = e(SIDE, [(yb + .033, 1.319), (yg, 1.3195)], n=4); E['post1'] = e(SIDE, [(yf, belt(yf)), (yf, 1.317)]); E['post2'] = e(SIDE, [(yg, belt(yg)), (yg, 1.3195)])
    E['win2'] = e(SIDE, [(yg, 1.3195), (.70, 1.316), (.92, 1.296)], n=10); E['win3'] = e(SIDE, [(.92, 1.296), (1.02, 1.268), (1.085, 1.19), (1.118, 1.08), (1.10, 1.015), (1.06, belt(1.06))])
    # sill, rear
    E['sill_r'] = e(SIDE, [(yc, .235), arc(AX, 193.8, 193.8, n=1)[0]], n=4)
    E['arch_r1'] = e(SIDE, arc(AX, 193.8, 37, n=30)); E['arch_r2'] = e(SIDE, arc(AX, 37, -13.8))
    E['sill_low'] = e(SIDE, [SIDE.to2(E['arch_f2'][-1]) - (0, .062), (-.5, .170), (.5, .170), SIDE.to2(E['arch_r1'][0]) - (0, .062)])
    E['sill_e1'] = e(SIDE, [SIDE.to2(E['arch_f2'][-1]), SIDE.to2(E['arch_f2'][-1]) - (0, .062)], n=2); E['sill_e2'] = e(SIDE, [SIDE.to2(E['arch_r1'][0]), SIDE.to2(E['arch_r1'][0]) - (0, .062)], n=2)
    E['bump_side_r'] = e(SIDE, [SIDE.to2(E['arch_r1'][-1]), (1.60, .60), (1.66, .672), (1.735, .728)])
    E['gate_low'] = e(REAR, [(-.603, .712), (-.585, .652), (-.535, .614), (-.40, .600), (0, .596)])
    E['gate_side'] = e(None, [(.622, 1.80, .962), (.628, 1.765, 1.05), (.600, 1.70, 1.17), (.562, 1.62, 1.29), (.545, 1.52, 1.355), (.540, 1.455, 1.37)])
    E['roof_rear'] = e(TOP, [(.540, 1.455), (.3, 1.475), (0, 1.480)])
    E['roof_side'] = e(TOP, [(.540, 1.455), (.560, 1.0), (.566, .5), (.560, .1), (.540, -.155)])
    E['screen_top'] = e(TOP, [(.540, -.155), (.40, -.185), (.2, -.205), (0, -.212)])
    E['screen_side'] = e(TOP, [(.540, -.155), (.605, -.42), (.650, -.66), (.672, -.80)])
    E['screen_low'] = e(TOP, [(.672, -.80), (.60, -.865), (.45, -.945), (.25, -.992), (0, -1.008)])
    E['cowl'] = e(TOP, [(.672, -.80), (.70, -.875)], n=8)
    E['lip_r'] = e(None, [E['arch_r2'][-1], (.79, 1.66, .24), (.72, 1.80, .27), (.60, 1.885, .285), (.35, 1.935, .285), (0, 1.95, .285)])
    E['back_glass'] = e(REAR, [(0, 1.325), (-.40, 1.318), (-.505, 1.30), (-.535, 1.24), (-.568, 1.12), (-.585, 1.045), (-.55, 1.018), (-.40, 1.008), (0, 1.004)])
    E['grille'] = e(FRONT, [(0, .690), (.20, .688), (.32, .6825), (.375, .675), (.396, .664), (.383, .650), (.345, .640), (.27, .634), (.15, .631), (0, .630)]); E['intake'] = e(FRONT, [(0, .440), (.20, .439), (.36, .434), (.440, .417), (.474, .380), (.468, .335), (.430, .302), (.36, .288), (.20, .284), (0, .284)])
    E['fog'] = egg(FRONT, .612, .368, .074, .050, 2.7, .10)
    E['lip_f2'] = e(None, [(0, -1.945, .172), (.3, -1.94, .172), (.52, -1.90, .172), (.66, -1.81, .175), (.76, -1.68, .18), arc(-AX, 193.8, 193.8, n=1)[0] and (.79, -1.597, .182)]); E['lip_fe'] = e(None, [E['arch_f1'][-1], E['lip_f2'][-1]], n=4)
    E['lip_r2'] = e(None, [(.785, 1.597, .20), (.72, 1.77, .205), (.60, 1.855, .205), (.35, 1.905, .205), (0, 1.918, .205)]); E['lip_re'] = e(None, [E['arch_r2'][-1], E['lip_r2'][0]], n=4)
    E['plate_r'] = e(REAR, [(0, .550), (-.300, .545), (-.345, .50), (-.325, .405), (-.27, .385), (0, .380)], r=.02, poly=True)
    for n in ('tail_in', 'tail_side'): p = E[n]; i = np.abs(p[:, 2] - .795).argmin(); E[n + '_a'], E[n + '_b'] = p[:i + 1], p[i:]; B.J.append(p[i])
    E['tail_mid'] = e(None, [E['tail_in_b'][0], (.71, 1.835, .786), E['tail_side_b'][0]])
    seam = lambda v, a, b: (lambda p: p * (0, 1, 1))(e(v, [v.to2(a[0] if abs(a[0][0]) < 1e-6 else a[-1]), v.to2(b[0] if abs(b[0][0]) < 1e-6 else b[-1])]))
    E['seam_hood'] = seam(TOP, E['hood_nose'], E['hood_rear']); E['seam_f1'] = seam(FRONT, E['hood_nose'], E['grille'][:1]); E['seam_f2'] = seam(FRONT, E['grille'][-1:], E['intake'][:1]); E['seam_f3'] = seam(FRONT, E['intake'][-1:], E['lip_f']); E['seam_fl'] = seam(FRONT, E['lip_f'], E['lip_f2']); E['seam_roof'] = seam(TOP, E['roof_rear'], E['screen_top']); E['seam_screen'] = seam(TOP, E['screen_low'], E['screen_top'])
    E['seam_g1'] = seam(View((0, .7, .7), up=(0, -1, 1)), E['roof_rear'], E['back_glass'][:1]); E['seam_g2'] = seam(REAR, E['back_glass'][-1:], E['gate_low']); E['seam_r1'] = seam(REAR, E['gate_low'], E['plate_r'][:1]); E['seam_r2'] = seam(REAR, E['plate_r'][-1:], E['lip_r']); E['seam_rl'] = seam(REAR, E['lip_r'], E['lip_r2'])
    for n in ('grille', 'intake', 'plate_r'): E['seam_' + n.replace('_r', '')] = seam(REAR if n == 'plate_r' else FRONT, E[n][:1], E[n][-1:])
    E['seam_x'] = seam(FRONT, E['lip_f'], E['hood_nose']); E['seam_glass'] = seam(REAR, E['back_glass'][:1], E['back_glass'][-1:]); E['seam_cowl'] = seam(TOP, E['hood_rear'], E['screen_low'])
    E['refl'] = B.edge(REAR, [(-.46, .330), (-.60, .330), (-.60, .366), (-.46, .366), (-.46, .330)], r=.008, poly=True)
    for i, (y, z) in enumerate(HANDLES): E[f'scoop{i}'] = egg(SIDE, y, z, .056, .029, 2.6)
    E['quarter'] = B.edge(SIDE, np.array([(1.40, 1.025), (1.50, 1.028), (1.552, 1.043), (1.572, 1.075), (1.548, 1.122), (1.485, 1.172), (1.40, 1.213), (1.31, 1.238), (1.245, 1.246), (1.217, 1.232), (1.221, 1.195), (1.243, 1.12), (1.258, 1.055), (1.272, 1.031), (1.305, 1.024), (1.40, 1.025)]))      # small fixed window in the rear pillar
    return E
ROUND = {'arch_f1 arch_f2 arch_r1 arch_r2': (.38, 9), 'lamp_top lamp_out lamp_low': (.45, 11), 'grille intake win1 win2 win3 back_glass quarter': (.55, 14), 'tail_side tail_low tail_in': (.45, 11), 'fog': (.6, 13), 'door_f b1 rail1 rail2 gate_low gate_side bump_side bump_side_r': (.45, 9), 'scoop0 scoop1': (1.2, 24)}

OBL_F, OBL_R, OBL_Q = View((.62, -.75, .22)), View((.62, .75, .18)), View((.80, .34, .50))
def uvpaint(p, n):
    """Upper half of the atlas: belt right round the car (u along the side and round the corners)"""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; return np.stack([(y + np.tanh(y * 1.2) * np.clip(.86 - x, 0, 1) + 3) / 6, .5 + z / 3], -1)
def uvgrille(p, n): return np.stack([.06 + np.abs(p[:, 0]) / .46, .5 + .5 * np.clip((p[:, 2] - .630) / .060, .02, .98)], -1)      # upper and lower half of the picture 'slats'
def uvintake(p, n): return np.stack([.06 + np.abs(p[:, 0]) / .55, .5 * np.clip((p[:, 2] - .284) / .156, .02, .98)], -1)
def uvlamp(p, n):
    """Head lamp for far away: u from its inner to its outer end, v across"""
    q = np.stack([(p[:, 0] - .604) * .58 + (p[:, 1] + 1.742) * .815, p[:, 2] - .735], -1); return np.clip(np.stack([.5 + q[:, 0] / .62, .5 + (q[:, 1] - .30 * q[:, 0]) / .16], -1), .04, .96)
def uvtop(p, n): return np.stack([(p[:, 1] + 2.2) / 4.4, .02 + .46 * np.abs(p[:, 0])], -1)

HANDLES = ((.262, .862), (1.005, .882))
body = base

def outer(B, p):
    """A strip without the faces that lie behind the skin"""
    d = B.F(p[0]); return p[0], [q for q in p[1] if d[list(q)].max() > -.0005]

def shell(B, M, E, lod):
    """All sheets of the right half, glass, lamps"""
    from kit import pocket, bowl, rbox, sweep, tube, strap, pillow, prism, rrect, unit, lathe, quads, Vector
    J = lambda names: B.loop(*[E[n] for n in names.split()]); bare = np.concatenate([E[n] for n in 'belt1 belt2 win1 win2 win3 screen_top screen_side screen_low back_glass quarter'.split()])      # edges under a window seal
    P = lambda mat, view, names, holes=(), **k: B.panel(M, mat, view, J(names), [J(h) for h in holes], uvmap=uvtop if view is TOP else uvpaint, bare=bare, **k)
    W, PF = View((.9, -.25, .35)), View((.12, .9, .4)); fine = lod == 0
    P('paint', TOP, 'hood_rear hood_side lamp_top hood_nose seam_hood', gap=.0075)
    P('paint', W, 'hood_side lamp_out bump_side arch_f2 sill_f door_f a_foot')
    P('paint', OBL_F, 'hood_nose lamp_low bump_side arch_f1 lip_f seam_f3 intake seam_f2 grille seam_f1', ['fog'] if fine else [], gap=.0065)
    P('paint', SIDE, 'door_f door_low1 b1 belt1b belt1 win1 win1b b3 rail1', ['scoop0'] if fine else []); P('paint', SIDE, 'b1 door_low2 rail2 b3 win2b win2 win3 belt2 belt2b', ['scoop1'] if fine else [])
    P('paint', SIDE, 'sill_f door_low1 door_low2 sill_r sill_e2 sill_low sill_e1')
    P('paint', OBL_Q, 'a_foot rail1 rail2 sill_r arch_r1 bump_side_r tail_side gate_side roof_side screen_side cowl', ['quarter'])
    P('paint', TOP, 'roof_side roof_rear seam_roof screen_top')
    P('paint', PF, 'gate_side tail_in gate_low seam_g2 back_glass seam_g1 roof_rear')
    P('paint', OBL_R, 'gate_low tail_low bump_side_r arch_r2 lip_r seam_r2 plate_r seam_r1')
    P('trim', OBL_F, 'lip_f lip_fe lip_f2 seam_fl'); P('trim', OBL_R, 'lip_r lip_re lip_r2 seam_rl')
    P('gloss+', SIDE, 'belt1b post1 win1b b2', off=-.0015, wall='gap+'); P('gloss+', SIDE, 'belt2b post2 win2b b2', off=-.0015, wall='gap+')      # +: also seen from inside, through the other windows
    P('trim+', TOP, 'hood_rear cowl screen_low seam_cowl', off=-.012, wall='gap+')
    # glass a few millimetres behind the skin, rubber seal round it, printed black border, dust (uv: which window, see film)
    for i, (names, view, frit) in enumerate((('screen_top screen_side screen_low seam_screen', View((0, -.6, .8), up=(0, 1, 0)), .036), ('back_glass seam_glass', REAR, .034), ('belt1 post1 win1', SIDE, 0), ('belt2 post2 win2 win3', SIDE, 0), ('quarter', SIDE, 0))):
        L = J(names); t = dict(tol=max(B.tol, .0012), deg=max(B.deg, 4)); B.panel(M, 'glass', view, L, off=-.0045, turn=False, gap=.002, **t); B.seal(M, 'rubber+', thin(L, .0017, .3, closed=True, turn=25) if fine else L, view, [(-.0055, -.002), (-.0015, .0032), (.0125, -.0045)] if fine else [(-.0055, 0), (.0125, 0)])
        if frit: B.band(M, 'frit+', L, view, .002, frit, -.007)
        if fine: P_, t_ = B.fill(B.ring(B.orient(thin(L, .003, .5, closed=True), view), .009), view, off=-.0040, tol=.004, deg=12); M.add(P_, t_, 'film', normal(B.F, P_), np.full((len(P_), 2), min(i, 2)))
    s = np.vstack([E[n] if E[n][0, 1] < E[n][-1, 1] else E[n][::-1] for n in ('belt1', 'belt1b', 'belt2b', 'belt2')]); s = thin(s[np.r_[True, np.diff(s[:, 1]) > .002]], .002, .4); M.add(*outer(B, sweep(s - [0, 0, .003], [(.001, -.010), (-.0068, -.004), (-.0068, .003), (-.003, .007), (.002, .007)] if fine else [(0, -.010), (-.006, 0), (0, .007)], scale=np.interp(s[:, 1], [.99, 1.055], [1, .30]))), 'trim+')      # belt strip; its rear end runs out under the rubber of the window
    def lamp(c, d, *a, **k):
        """Bowl pushed in until its rim lies 30 mm (rear lamps: 7) behind the skin"""
        for _ in range(12):
            q = type(M)(); bowl(q, c, *a, **k); m = B.F(np.concatenate(q.v)).max() + (.016 if len(a) and a[0][1] < 0 else .007)
            if m <= 0: break
            c = c + d * (m * 1.1 + .001)
        M.join(q)
    # head lamp: thin black bezel, fluted reflector with three bowls, clear lens with a rolled edge
    n = 10; ins = unit([-.30, .92, -.02]); H = J('lamp_top lamp_out lamp_low'); H = thin(H, .0010, .1, closed=True, turn=21) if fine else H; R = B.ring(B.orient(H, OBL_F), .0015); R = pocket(M, R, ins, .012, 'bezel+', None, .03, OBL_F)
    if fine: lens(B, M, 'lens', OBL_F, H); reflector(B, M, B.orient(H, OBL_F), R)
    else:
        B.panel(M, 'lens', OBL_F, H, off=-.001, gap=.005, turn=False, tol=.006, deg=14); pocket(M, R, ins, .22, 'housing+', 'housing', .10, OBL_F)
        for x, y, z, r, b in ((.500, -1.935, .674, .050, 'lamp_day'), (.612, -1.835, .712, .070, 'lamp_head'), (.712, -1.70, .760, .040, 'lamp_indicator')): lamp(B.snap([x, y, z]) + ins * .03, ins, (.12, -1, .08), r, .045, 'reflector+', bulb=b, k=n, bulb_r=r * .45)
    # tail lamp: red upper lens over tail and stop chamber, clear lower one over indicator and reverse
    ins = -unit([.42, .90, 0]); L1, L2 = J('tail_in_b tail_side_a tail_mid'), J('tail_in_a tail_mid tail_side_b tail_low'); T = J('tail_in tail_side tail_low'); T = B.ring(B.orient(thin(T, .0010, .1, closed=True, turn=21) if fine else T, OBL_R), .0015)
    if fine: lens(B, M, 'lens_red', OBL_R, L1); lens(B, M, 'lens', OBL_R, L2); chambers(B, M, T, E['tail_mid'])
    else:
        pocket(M, T, ins, .05, 'red_in+', 'red_in', .12, OBL_R)
        for m, L in (('lens_red', L1), ('housing', L2)): B.panel(M, m, OBL_R, L, off=.003, gap=.004, turn=False, tol=.006, deg=14)
    q = OBL_R.to2(thin(T, .01, .4, closed=True, turn=45)); M.add(deep(B, OBL_R, q, np.full(len(q), -.044 if fine else -.055)), [tuple(range(len(q)))], 'trim_in', np.tile(-OBL_R.d, (len(q), 1)))      # hides the back of the tail lamp from the cabin
    # openings of the bumpers
    fwd = np.array([0, 1., 0])
    for n, dep in (('grille', .05), ('intake', .09), ('fog', .060)) if fine else (('grille', .018), ('intake', .022)):
        L = B.ring(B.orient(J(n if n == 'fog' else n + ' seam_' + n), FRONT)[::1], -.001); pocket(M, L, fwd, dep, 'gap+', 'gap' if fine else 'slats', .04, FRONT, uvgrille if n == 'grille' else uvintake)
    L = B.ring(B.orient(J('plate_r seam_plate'), REAR), -.001); pocket(M, L, -fwd, .030, 'trim+', 'trim+', .06, REAR)
    g = E['grille']; g = thin(g + normal(B.F, g) * .001, .0013 if fine else .003, .2, turn=19 if fine else 40); v, f, n = tube(g, .0045, 3); M.add(v, outer(B, (v, f))[1], 'chrome', n)
    if fine:
        for z, x1 in ((.672, .37), (.652, .345)): p = resample(spline([(0, -1.985, z), (.2, -1.978, z), (x1, -1.955, z)], 6), .12); M.add(*sweep(p + [0, .012, 0], [(-.012, -.004), (.004, -.003), (.004, .003), (-.012, .004)], caps=False)[:2], 'gloss')
        for z, x1 in ((.405, .425), (.362, .450), (.319, .405)): M.add(*sweep(resample(spline([(0, -2.02, z), (.25, -2.01, z), (x1, -1.975, z)], 6), .15) + [0, .02, 0], [(-.02, -.006), (.02, -.004), (.02, .004), (-.02, .006)], caps=False)[:2], 'black')
        M.put(rbox((.016, .12, .11), 0, (0, -1.955, .362)), 'black')      # holds the three bars
        q = B.snap(np.array([[.612, -1.93, .368]])); o = unit(normal(B.F, q)[0] + (0, -1.2, 0)); c = q[0] - o * .017; bowl(M, c, o, .034, .022, k=22, rim='polished', bulb='bulb', bulb_r=.010); v, f, n = lathe([(.0345, .001), (.022, .008), (0, .010)], 22); M.add(v, [q[::-1] for q in f], 'lens', R=np.array(Vector(o).to_track_quat('X', 'Z').to_matrix()), at=c)      # round fog lamp behind its own glass
    # small parts along the side
    for y0, y1 in ((-.700, .372), (.412, .845)):
        s = B.edge(SIDE, [(y0, .468), ((y0 + y1) / 2, .474), (y1, .478)], n=10); s = thin(s, B.tol * .4, .3); s = np.vstack([s[:1], s[0] + (s[1] - s[0]) * .012 / np.linalg.norm(s[1] - s[0]), s[1:-1], s[-1] + (s[-2] - s[-1]) * .012 / np.linalg.norm(s[-2] - s[-1]), s[-1:]]); M.add(*outer(B, sweep(s, [(.004, -.021), (-.006, -.018), (-.0095, 0), (-.006, .018), (.004, .021)] if fine else [(0, -.018), (-.007, 0), (0, .018)], scale=np.r_[.45, .85, np.ones(len(s) - 4), .85, .45])), 'trim')
    for i, (y, z) in enumerate(HANDLES):
        if fine:
            L = B.ring(B.orient(J(f'scoop{i}'), SIDE), .002); c = L.mean(0); k = len(L); V = np.vstack([c + (L - c) * s - np.array([1, 0, .12]) * d for s, d in ((1, 0), (.90, .013), (.62, .021), (.25, .023))]); N = unit(np.vstack([(c - L) * (0, 1, 1) * w + (1, 0, 0) for w in (40, 26, 8, 2)])); u = np.tile(uvpaint(L[:1], None), (len(V), 1)); M.add(V, quads(4, k, 2) + [tuple(range(3 * k, 4 * k))], 'paint', N, u)      # hollow for the fingers
            t = np.array([-1, -.86, -.6, 0, .6, .86, 1]); p = B.snap(np.stack([np.full(7, .86), y + .090 * t, z + .003 + .003 * t], -1)); p[:, 0] += np.interp(np.abs(t), [0, .6, .86, 1], [.027, .024, .009, -.006]); w = np.arange(8) * np.pi / 4; o = np.stack([np.cos(w), 0 * w, np.sin(w)], -1); s = np.interp(np.abs(t), [0, .7, 1], [1, .95, .7])[:, None, None]
            M.add((p[:, None] + o * (.0075, 1, .0125) * s).reshape(-1, 3), quads(7, 8, 2), 'paint', np.tile(unit(o / (.0075, 1, .0125)), (7, 1)), np.tile(uvpaint(p[:1], None), (56, 1)))      # bar bent out of the skin, both ends run into it
            continue
        t = np.array([-1, -.72, .72, 1]); p = B.snap(np.stack([np.full(len(t), .86), y + .086 * t, z + .009 + .003 * t], -1)); p[:, 0] = np.interp(np.abs(t), [0, .75, 1], p[[0, -1], 0].mean() + np.array([.012, .009, .001]))
        v, f, n = sweep(p, [(-.010, -.012), (.007, -.009), (.007, .009), (-.010, .012)], scale=np.interp(np.abs(t), [0, .72, 1], [1, .95, .55])); M.add(v, f, 'paint', n, np.tile(uvpaint(p[:1], None), (len(v), 1)))
        q = B.snap([[.86, y + a, z + b] for a, b in ((-.066, -.026), (.066, -.022), (.066, .020), (-.066, .016))], .0015); M.add(q, [(0, 1, 2, 3)], 'trim', normal(B.F, q))      # the recess behind it
    mirror(B, M, fine)
    refl = J('refl'); B.panel(M, 'red_far', OBL_R, refl, off=.002, gap=0, depth=.006)

def mirror(B, M, fine, k=None):
    from kit import pillow, prism, rrect, sweep, rot
    c = np.array([.930, -.600, 1.030]); R = rot('Z', -8); both = '' if k else '+'; k = k or (4 if fine else 3); Q = R @ np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)      # Q turns a flat drawing to face the driver
    v, f, n = pillow((.204, .124, .142), 2.9, k, warp=lambda V: V * (1 - .22 * np.clip(-V[:, 1:2] / .07, 0, 1) * [[1, 0, 1]])); f = [q for q in f if v[list(q), 1].mean() < .048]; M.add(v, f, 'paint', n, uvpaint(v @ R.T + c, n), R=R, at=c)
    w = np.arange(18 if fine else 8) * 2 * np.pi / (18 if fine else 8); o = np.stack([np.cos(w), np.sin(w)], -1); o /= (np.abs(o) ** 2.9).sum(1, keepdims=True) ** (1 / 2.9)      # same outline as the shell
    M.put(prism(o * (.0955, .0655), -.02, 0), 'trim', R=Q, at=c + R @ [0, .0435, 0]); M.put(prism(o * (.086, .057), 0, .001), 'mirror', R=Q, at=c + R @ [0, .044, 0])
    M.add(*sweep([(.735, -.632, .972), (.80, -.622, .972), (.875, -.61, .985)], [(-.030, -.012), (.030, -.012), (.026, .014), (-.026, .014)])[:2], 'trim')
    B.panel(M, 'trim' + both, SIDE, B.loop(B.edge(SIDE, [(-.690, .962), (-.530, .968), (-.530, 1.040), (-.600, 1.000), (-.690, .962)], r=.01, poly=True)), off=.001, gap=0, depth=.006, wall='gap' + both)
    if fine: r = B.snap([.86, -.840, .715]); M.put(pillow((.014, .062, .026), 2.6, 2, at=r), 'amber')

def interior(B, M, E, fine):
    """Right half: door cards, headlining, seats, floor. All dark and matt"""
    from kit import pillow, rbox, sweep, strap, prism, quads
    J = lambda names: B.loop(*[E[n] for n in names.split()]); C = type(B)(B.F, *(.03, 40, 1.), B.gap, B.bev, B.depth); C.J = B.J; slim = lambda L: thin(L, .004, .3, closed=True, turn=32)
    W = [C.orient(J(n), v) for n, v in (('screen_top screen_side screen_low seam_screen', View((0, -.6, .8), up=(0, 1, 0))), ('back_glass seam_glass', REAR), ('belt1 post1 win1', SIDE), ('belt2 post2 win2 win3', SIDE), ('quarter', SIDE))]; D = np.concatenate([C.ring(L, .013, -.017 if fine else -.024) for L in W]); W = np.concatenate(W)
    O = M; M = type(M)()      # its own collector, so that it can be tested against the body at the end
    for m, view, names, off in (('trim_in', SIDE, 'door_f door_low1 b1 belt1b belt1 win1 win1b b3 rail1', -.04), ('trim_in', SIDE, 'b1 door_low2 rail2 b3 win2b win2 win3 belt2 belt2b', -.04), ('trim_in', SIDE, 'belt1b post1 win1b b2', -.03), ('trim_in', SIDE, 'belt2b post2 win2b b2', -.03),
                                ('lining', OBL_Q, 'a_foot rail1 rail2 sill_r arch_r1 bump_side_r tail_side gate_side roof_side screen_side cowl', -.03), ('lining', TOP, 'roof_side roof_rear seam_roof screen_top', -.03), ('trim_in', View((.12, .9, .4)), 'gate_side tail_in gate_low seam_g2 back_glass seam_g1 roof_rear', -.03)):
        P, tri = C.fill(C.orient(C.snap(slim(J(names)), off), view), view, [C.orient(C.snap(slim(J('quarter')), off), view)[::-1]] if 'arch_r1' in names else (), off=off)
        if 'arch_r1' in names: P[:, 2] = np.maximum(P[:, 2], .72); tri = tri[P[tri, 2].max(1) > .80]
        c = P[tri]; c = np.concatenate([c, (c + np.roll(c, 1, 1)) / 2, c.mean(1, keepdims=True)], 1); tri = tri[(np.hypot(np.abs(c[..., 1]) - AX, c[..., 2] - WZ) > .37).all(1)]      # nothing light inside the wheel housings, it would shine through the arch
        g = np.linalg.norm(P[:, None] - W[None], axis=2); P = np.where(g.min(1)[:, None] < .006 - off, D[g.argmin(1)], P)      # round the windows the sheets come up to the seal, so nobody looks behind them
        M.add(P, tri, m + '+', normal(B.F, P), flip=True)
    k = 2
    def seat(x, y, z, wd, tall):
        lean = np.radians(23); M.add(*rbox((wd * .94, .47, .14), 0, (x, y - .20, z - .02))[:2], 'cloth')
        def back(V): t = V[:, 2:] / tall + .5; V = V * np.hstack([1 - .16 * t ** 3, 1 - .35 * t, np.ones_like(t)]); return np.c_[V[:, 0], V[:, 1] + (V[:, 2] + tall / 2) * np.tan(lean) - .03 * np.cos(np.clip(V[:, 0] / wd, -.5, .5) * np.pi), V[:, 2]]
        M.add(*pillow((wd, .15, tall), 3.4, k, warp=back, at=(x, y + .04, z + tall / 2 - .02))[:2], 'cloth')
        hy = y + .055 + (tall + .10) * np.tan(lean); M.add(*pillow((.25, .10, .17), 2.8, k + fine, at=(x, hy, z + tall + .095))[:2], 'cloth')
        if fine: M.add(*rbox((.11, .030, .22), 0, (x, hy - .058, z + tall - .01))[:2], 'trim_in'); M.add(*rbox((.30, .36, .17), 0, (x, y - .20, .32))[:2], 'trim_in')      # head rest on its posts, seat on its frame
    seat(.365, .13, .47, .50, .60); M.add(*rbox((1.24 / 2, .42, .15), 0, (.31, .70, .51))[:2], 'cloth')
    M.add(*pillow((.60, .13, .50), 5, k, warp=lambda V: V + np.c_[0 * V[:, 0], (V[:, 2] + .25) * .45, 0 * V[:, 0]], at=(.31, .92, .80))[:2], 'cloth'); M.add(*pillow((.24, .09, .13), 2.8, k, at=(.36, 1.245, 1.115))[:2], 'cloth'); M.add(*rbox((.30, .06, .10), 0, (.22, .90, .57))[:2], 'cloth'); M.add(*rbox((.10, .030, .14), 0, (.36, 1.190, 1.05))[:2], 'trim_in')
    M.add(*rbox((.02, .55, .26), 0, (0, -.15, .36))[:2], 'trim_in')
    # dashboard with the wall below it, shelf, floor
    def wide(y, z): x = np.linspace(.4, .84, 111); return x[B.F(np.stack([x, 0 * x + y, 0 * x + z], -1)) < -.018][-1]      # as far as the skin allows
    y = [(-.78, .24), (-.78, .60), (-1.0, .935), (-.80, .945), (-.62, .945), (-.555, .915), (-.55, .84), (-.62, .74), (-.66, .52), (-.75, .50)]; V = np.array([(a * wide(b[0] + .05, b[1] - .012), b[0] + .05 * a * a, b[1] - .012 * a ** 4) for a in (0, .43, .86, 1) for b in y]); M.add(V, quads(4, len(y)), 'trim_in+')
    w = B.snap([(.8, y, .945) for y in (1.13, 1.27, 1.42, 1.54)], -.030); M.put(prism([(0, 1.13), (.60, 1.13), (.60, .90), (.76, .90), *w[:, :2], (.715, 1.675), (.61, 1.79), (.39, 1.85), (0, 1.868)], .925, .945), 'trim_in'); M.add([(.60, .90, .245), (.76, .90, .245), (.76, .90, .935), (.60, .90, .935)], [(0, 1, 2, 3)], 'trim_in+'); M.put(rbox((.775, 1.78, .02), 0, (.3875, 0, .235)), 'under')
    M.add(*strap([(.684, .335, 1.17), (.664, .30, .92), (.64, .26, .62)], .045, (1, 0, 0))[:2], 'belt')
    v = np.concatenate(M.v); q = np.array([v[list(f)[a:a + 3]] if a + 3 <= len(f) else v[[f[0], f[-2], f[-1]]] for f in M.f for a in range(max(1, len(f) - 2))]); q = np.concatenate([q.reshape(-1, 3), q.mean(1), (q + np.roll(q, 1, 1)).reshape(-1, 3) / 2]); d = B.F(q); k = d.argmax(); assert d[k] < -.010, f'cabin part reaches the skin at {q[k].round(3)}: {d[k]:.3f}'      # nothing of the cabin may come through the body
    k = (np.hypot(np.abs(q[:, 1]) - AX, q[:, 2] - WZ) < .345) & (np.abs(q[:, 0]) > .47); assert not k.any(), f'cabin part in a wheel housing at {q[k][0].round(3)}'; O.join(M)

def underside(M, fine):
    """Right half: floor, wheel housings. Everything dark"""
    from kit import lathe, rbox, tube
    for y0, y1, x, z in ((-1.86, -1.62, .60, .20), (-1.62, -.90, .46, .19), (-.90, .90, .74, .175), (.90, 1.61, .46, .21), (1.61, 1.88, .60, .23)): M.put(rbox((x, y1 - y0, .02), 0, (x / 2, (y0 + y1) / 2, z)), 'under')
    housings(M, 10 if fine else 8, '+')      # seen from the road and from the cabin
    for y in (-AX, AX) if fine else (): M.put(tube([(0, y, .25), (.62, y, WZ), (.739, y, WZ)], [.03, .03, .072], 5), 'under')      # the axle reaches the brake disc
def housings(M, k, both=''):
    from kit import lathe
    for y in (-AX, AX):
        v, f, _ = lathe([(.362, .845), (.372, .46), (0, .46)], k, a0=-.28, a1=np.pi + .28); v = v + [0, y, WZ + .012]; o = v[:k]; p, hit = cast(base, o * [0, 1, 1], SIDE.d); o[:, 0] = np.minimum(np.where(hit, p[:, 0], .80) - .009, .845)      # its outer edge stays behind the skin, which narrows towards the bumpers
        M.add(v, f, 'under' + both, np.where(np.hypot(v[:, 1:2] - y, v[:, 2:] - WZ) > .2, (0, y, WZ) - v * [0, 1, 1], 0) + [.05, 0, 0])      # seen from below and outside only

def middle(B, M, fine):
    """Things that are not the same on both sides"""
    from kit import rbox, sweep, tube, plate, prism, rrect, strap, rot, pillow, lathe
    plates(M)
    for size, y, z in (((.16, .03, .018), 1.955, .537), ((.30, .022, .020), 1.968, .640)): M.put(rbox(size, .004, (0, y, z)), 'trim')
    spoiler(B, M, 9 if fine else 5, 1 if fine else 2)
    # wipers
    for (a, b, c) in (((.10, -1.00), (.40, -.80), (.58, -.72)), ((-.50, -.93), (-.18, -.88), (.04, -.86))) if fine else ():
        p = B.snap(np.array([(*a, .98), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .02, 1.0), (*b, 1.03)])); M.add(*tube(p + [0, -.006, .016], .006, 4)[:2], 'trim'); d = np.array(c) - b; q = B.snap(np.array([(b[0] + d[0] * t, b[1] + d[1] * t, 1.05) for t in (-1.3, 0, 1)])); M.add(*sweep(q, [(-.006, 0), (-.003, .016), (.003, .016), (.006, 0)], (0, -.5, .85))[:2], 'rubber')
    if fine: p = B.snap(np.array([(0, 1.86, 1.03), (-.15, 1.80, 1.09), (-.27, 1.76, 1.13)])); M.add(*tube(p + [0, .016, .006], .007, 5)[:2], 'trim'); M.put(rbox((.05, .04, .035), .012, (0, 1.835, 1.035)), 'trim')
    # aerial, exhaust, silencer, fuel flap, inspection stickers
    r = B.snap(np.array([[0, 1.30, 1.41]]))[0]; M.put(pillow((.045, .075, .03), 2.4, 2, at=r + [0, 0, .008]), 'trim'); M.put(tube([r + [0, .01, .015], r + [0, .16, .19]], [.004, .0025], 5), 'trim')
    p = tube([(-.48, 1.45, .24), (-.50, 1.80, .185), (-.50, 1.905, .175)], .024, 8, caps=False); M.put(p, 'exhaust'); M.add(p[0][-8:], [tuple(range(8))], 'gap', np.tile([0, 1., 0], (8, 1)), at=(0, -.02, 0))
    M.put(rbox((.36, .28, .12), 0, (-.35, 1.66, .27)), 'under')
    if fine:
        c = np.array([1.425, .815]); L = B.snap((View((-1, 0, 0))).c + np.array([(-.83, c[0] + a, c[1] + b) for a, b in rrect(.155, .145, .045, 10)])); n = normal(B.F, L); o = L + n * .0024; i = o + unit3(L.mean(0) - L) * .0045; k = len(L); M.add(np.vstack([o, i]), [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)], 'gap', np.vstack([n, n]), flip=False)
    # steering wheel, column, mirror inside
    R = rot('X', -65); w = np.linspace(0, 2 * np.pi, 10 if fine else 8, endpoint=False); c = np.array([.365, -.36, .885]); ring = np.stack([.183 * np.cos(w), .178 * np.sin(w), 0 * w], -1) @ R.T + c; M.put(tube(ring, .015, 4 if fine else 3, closed=True), 'trim_in'); M.put(rbox((.34, .05, .03), 0), 'trim_in', R=R, at=c); M.put(rbox((.14, .13, .06), 0), 'trim_in', R=R, at=c); M.put(tube([c, c + R @ [0, 0, -.28]], .045, 5), 'trim_in')
    M.put(rbox((.24, .035, .065), 0, (0, -.303, 1.281)), 'trim_in'); M.put(rbox((.10, .30, .22), 0, (0, -.30, .42)), 'trim_in'); M.put(tube([(0, -.33, .52), (0, -.35, .64)], .018, 6), 'trim_in')
def plates(M):
    from kit import plate, rbox
    M.put(rbox((.46, .07, .085), 0, (0, -2.028, .535)), 'black')      # foot of the front plate: the bumper curves away behind it
    for c, o in (((0, -2.071, .535), (0, -1, .03)), ((0, 1.960, .465), (0, 1, .05))): plate(M, c, o, uv=(0, 1 - 217 / 512, 1, 1))
def spoiler(B, M, n, skip):
    """With the third brake light"""
    from kit import rbox, sweep
    x = np.linspace(-.505, .505, n); y = 1.505 - .10 * (x / .5) ** 2; z = B.snap(np.stack([x, y - .02, np.full(len(x), 1.40)], -1))[:, 2] + .002
    M.add(*sweep(np.stack([x, y, z], -1), [(-.030, -.010), (-.020, .002), (.05, .004), (.115, -.012), (.150, -.030), (.152, -.037), (.138, -.040), (.02, -.032)][::skip])[:2], 'paint')
    if n > 3: M.put(rbox((.24, .012, .014), .003, (0, 1.505 + .146, z.max() - .046)), 'lamp_brake')
BOWLS = ((.500, -1.925, .680, .052, 'lamp_day'), (.612, -1.835, .714, .070, 'lamp_head'), (.716, -1.700, .762, .044, 'lamp_indicator'))
def lens(B, M, mat, view, L):
    """Lens with a rolled edge: the edge turns through many directions, so sun or sky always finds one crisp line on it"""
    from kit import unit; from mathutils import Vector; from mathutils.geometry import delaunay_2d_cdt
    L = thin(B.orient(L, view), .0010, .10, closed=True, turn=20); o = view.to2(B.ring(L, .0022)); k = len(o); S = resample(np.vstack([o, o[:1]]), .002); near = lambda q: np.linalg.norm(q[:, None] - S[None], axis=2)
    X = [q[near(q).min(1) > .85 * d] for d in (.0045, .016) for q in [view.to2(B.ring(L, .0022 + d))]]; g = np.stack(np.meshgrid(*(np.arange(a, b, .05) for a, b in zip(o.min(0), o.max(0)))), -1).reshape(-1, 2); g = g[inside(o, g)]; X.append(g[near(g).min(1) > .025]); q = np.vstack([o, *(x[inside(o, x)] for x in X)])
    r = delaunay_2d_cdt([Vector(v) for v in q], [(i, (i + 1) % k) for i in range(k)], [], 0, 1e-7); q = np.array([v[:] for v in r[0]]); tri = np.array([list(t) for t in r[2]]); tri = tri[inside(o, q[tri].mean(1))]
    n = near(q); d = n.min(1); e = q - S[n.argmin(1)]; m = unit(np.roll(o, -1, 0) - np.roll(o, 1, 0)); b = d < 1e-5; e[b] = np.stack([-m[:, 1], m[:, 0]], -1)[np.linalg.norm(q[b][:, None] - o[None], axis=2).argmin(1)]; e = unit(e); out = -(e[:, :1] * view.r + e[:, 1:] * view.u); f = np.exp(-d / .0045); g = np.exp(-d / .035)      # a tight roll at the edge, a slight dome over all
    P = view.lift(B.F, q); N = normal(B.F, P); M.add(P + N * (.0055 - .0090 * f - .0035 * g)[:, None], tri, mat, unit(N + out * (1.8 * f + .34 * g)[:, None]))
def deep(B, view, q, off):
    """Points off behind the skin, straight along the view"""
    return view.lift(B.F, q) + np.broadcast_to(off, len(q))[:, None] * view.d
def inlay(B, M, view, L, cuts, rings, cell, look):
    """Inside of a lamp: the outline L (in the picture of a view), cut along straight lines and round holes, so every edge is whole. cell(q): which cell a point is in; look(cell, q): colour, depth behind the skin and normals there. Steps between cells are closed"""
    from mathutils import Vector; from mathutils.geometry import delaunay_2d_cdt
    V = [*L]; E = [(i, (i + 1) % len(L)) for i in range(len(L))]
    for r in rings: E += [(len(V) + i, len(V) + (i + 1) % len(r)) for i in range(len(r))]; V += [*r]
    for a, b in cuts: E.append((len(V), len(V) + 1)); V += [a, b]
    r = delaunay_2d_cdt([Vector(v) for v in V], E, [], 0, 1e-6); q = np.array([v[:] for v in r[0]]); tri = [t for t in r[2]]; mid = np.array([q[list(t)].mean(0) for t in tri]); ok = inside(np.array(L), mid)
    for c in rings: ok &= ~inside(c, mid)
    side = {}
    for t, m, k in zip(tri, mid, ok):
        if not k: continue
        c = cell(m); col, off, n = look(c, q[list(t)]); M.add(deep(B, view, q[list(t)], off), [(0, 1, 2)], col + '+' * (col == 'reflector'), n)
        for i in range(3): side[t[i], t[(i + 1) % 3]] = c
    for (a, b), c in side.items():
        d = side.get((b, a))
        if d is None or a > b or c == d: continue
        e = q[[a, b]]; o, p = look(c, e)[1], look(d, e)[1]
        if np.abs(np.asarray(o) - p).max() > 5e-4: s = q[[a, b]]; s = np.array([-(s[1] - s[0])[1], (s[1] - s[0])[0]]) * np.sign(np.mean(np.asarray(o) - p)); s = -view.r * s[0] - view.u * s[1]; M.add(np.vstack([deep(B, view, e, o), deep(B, view, e, p)]), [(0, 1, 3, 2)], 'reflector+', np.tile(unit3(s), (4, 1)))
def cup(B, M, view, c, r, out, bulb, k, mat='reflector', rim='chrome', b=.36, off=-.034):
    """Round bowl at c (picture of the view) with a whole raised ring and a bulb"""
    from kit import lathe, quads, unit; from mathutils import Vector
    w = np.arange(k) * 2 * np.pi / k; ring = np.stack([np.cos(w), np.sin(w)], -1); up = lambda s, o: deep(B, view, c + ring * r * s, o); p = up(1, off); m = p.mean(0); p = p - out * ((p - m) @ out)[:, None] * .6; c3 = p.mean(0); d = r * .95; e = unit(p - c3)
    V = np.concatenate([c3 + (p - c3) * t - out * d * (1 - t * t) for t in (1, .34)]); M.add(V, quads(2, k, 2), mat + '+', unit(np.concatenate([out * g - e * h for g, h in ((1, 1.5), (1, .45))])))
    R = [up(1.10, off - .005), up(1.06, off + .009), p]; t = np.roll(p, -1, 0) - np.roll(p, 1, 0); n = [unit(np.cross(t, R[i + 1] - R[i])) for i in (0, 1)]; n = [q * np.sign((n[0] * e).sum()) for q in n]; M.add(np.concatenate(R), quads(3, k, 2), rim, unit(np.concatenate([n[0], n[0] + n[1], n[1]])))      # one sheet over the ridge, its outer side in front: where the lamp leans back the bowl stands out of its ring
    b = b * r; v, f, _ = lathe([(b * .95, 0), (b * .9, b * 1.1), (0, b * 1.8)], 12); M.add(v, [q[::-1] for q in f], bulb, R=np.array(Vector(out).to_track_quat('X', 'Z').to_matrix()), at=c3 - out * d * .92)
def room(rim, c, r, wide=1.10):
    """Largest free place for a ring near c: at most 25 mm away, clear of the points rim"""
    g = np.linspace(-.025, .025, 21); q = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2); f = np.linalg.norm((c + q)[:, None] - rim[None], axis=2).min(1) - .003; f = np.minimum(f, r * wide) - .05 * np.linalg.norm(q, axis=1); i = f.argmax(); return c + q[i], min(r, (f[i] + .05 * np.linalg.norm(q[i])) / wide)
def reflector(B, M, H, edge):
    """Inside of the head lamp, 3 cm behind the lens: upright hollow flutes in steps, three whole bowls sunk into them. edge: inner edge of the bezel"""
    from kit import unit
    L = OBL_F.to2(H); m = L.mean(0); ax = np.linalg.svd(L - m)[2]; ax = ax * np.sign(ax[:, :1]); a = (L - m) @ ax[0]; lo, w = a.min(), np.ptp(a) / 9; out = unit([.14, -1, .12]); along = OBL_F.r * ax[0, 0] + OBL_F.u * ax[0, 1]; k = len(H)
    M.add(np.vstack([edge, deep(B, OBL_F, L, -.040)]), [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'housing+'); rim = resample(np.vstack([L, L[:1]]), .004); C = [(*room(rim, OBL_F.to2(B.snap(np.array([c[:3]])))[0], c[3]), c[4]) for c in BOWLS]; at = lambda q: ((q - m) @ ax[0] - lo) / w
    def look(c, q): f = np.clip(at(q) - c, 0, 1); n = unit(normal(B.F, OBL_F.lift(B.F, q)) * .5 + out); return 'reflector', -.031 - .008 * f, unit(n - along * (.50 * (f - .5))[:, None])
    cuts = [(m + ax[0] * (lo + w * i) - ax[1] * .3, m + ax[0] * (lo + w * i) + ax[1] * .3) for i in range(1, 9)]; g = np.arange(18) * np.pi / 9; inlay(B, M, OBL_F, L, cuts, [c + r * 1.04 * np.stack([np.cos(g), np.sin(g)], -1) for c, r, _ in C], lambda q: int(at(q) // 1), look)
    for c, r, bulb in C: cup(B, M, OBL_F, c, r, out, bulb, 23 if r > .05 else 18)
def chambers(B, M, T, mid):
    """Inside of the rear lamp: tail light with cross ribs on top, stop light with a red bowl, below them indicator (outside) and reverse (inside), dark walls between them"""
    from kit import unit, sweep
    L = OBL_R.to2(T); z = OBL_R.to2(mid); s = np.argsort(z[:, 0]); low = lambda u: np.interp(u, z[s, 0], z[s, 1]); u0, u1 = L[:, 0].min() - .02, L[:, 0].max() + .02; v0 = low((u0 + u1) / 2); v1 = v0 + .095; top = L[:, 1].max(); h = (top - v1) / 4; um = (L[:, 0].min() + L[:, 0].max()) / 2 - .004; out = unit([.45, .90, .02]); k = len(T); P = lambda F, q, o=0.: deep(B, OBL_R, q, o)
    M.add(np.vstack([T, P(B.F, L, -.040)]), [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'bezel+')
    def cell(q): return ('tail', int((q[1] - v1) // h)) if q[1] > v1 else ('stop', int((q[0] - u0) // .030)) if q[1] > low(q[0]) else ('low', int((q[0] - u0) // .026))
    def look(c, q):
        n = unit(normal(B.F, P(B.F, q)) * .5 + out)
        if c[0] == 'tail': f = np.clip((q[:, 1] - v1) / h - c[1], 0, 1); return ('lamp_tail', 'red_glow')[c[1] % 2], -.016 - .010 * f, unit(n + OBL_R.u * (1.1 * (f - .5))[:, None])
        f = np.clip((q[:, 0] - u0) / (.030 if c[0] == 'stop' else .026) - c[1], 0, 1); return ('red_glow' if c[0] == 'stop' else 'housing'), -.030 - .004 * f, unit(n - OBL_R.r * (.7 * (f - .5))[:, None])
    grid = lambda a, b, d: np.arange(a, b, d); line = np.stack([np.linspace(u0, u1, 7), low(np.linspace(u0, u1, 7))], -1); cuts = [((u0, v1 + h * i), (u1, v1 + h * i)) for i in range(4)] + [*zip(line[:-1], line[1:])] + [((u, low(u)), (u, v1)) for u in grid(u0 + .030, u1, .030)] + [((u, 0), (u, low(u))) for u in grid(u0 + .026, u1, .026)]
    dense = lambda a: resample(np.asarray(a), .004); wall = np.vstack([dense(np.vstack([L, L[:1]])), dense(line), dense([(u0, v1), (u1, v1)]), dense([(um, L[:, 1].min()), (um, low(um))])]); vl = L[:, 1].min() * .5 + v0 * .5
    C = [(*room(wall, np.array(c), r), b, m, q) for c, r, b, m, q in (((um, (v0 + v1) / 2), .042, 'lamp_brake', 'red_glow', .40), ((um - .055, vl), .034, 'lamp_indicator', 'reflector', .45), ((um + .055, vl), .034, 'lamp_reverse', 'reflector', .45))]; g = np.arange(14) * np.pi / 7
    inlay(B, M, OBL_R, L, cuts, [c + r * 1.04 * np.stack([np.cos(g), np.sin(g)], -1) for c, r, *_ in C], cell, look)
    for c, r, b, m, q in C: cup(B, M, OBL_R, c, r, out, b, 16, m, 'chrome' if m == 'reflector' else 'red_in', q)
    for q in (np.array([(u0, v1), (u1, v1)]), line, np.array([(um, L[:, 1].min() - .02), (um, low(um))])):      # dark walls between the chambers
        q = resample(q, .02); q = q[inside(L, q)]; a, b = P(B.F, q, -.036), P(B.F, q, -.006); d = np.gradient(q, axis=0); e = unit(OBL_R.r * -d[:, 1:] + OBL_R.u * d[:, :1]) * .0016; n = len(q); F = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]; M.add(np.vstack([a - e, b - e]), F, 'bezel', np.vstack([-e, -e])); M.add(np.vstack([a + e, b + e]), F, 'bezel', np.vstack([e, e])); M.add(np.vstack([b - e, b + e]), F, 'bezel', np.tile(out, (2 * n, 1)))
def film(W):
    """Picture of the dust on the windows (tex.py film), laid over both sides at once, so it is not symmetrical"""
    v, uv = np.concatenate(W.v), np.concatenate(W.uv); k = np.array(sorted({j for q, m in zip(W.f, W.m) if m == 'film' for j in q}), int); x, y, z = v[k].T; w = uv[k, :1]
    uv[k] = np.where(w < .5, np.stack([.25 + x / 2.8, .5 + (y + 1.06) / 1.8], -1), np.where(w < 1.5, np.stack([.75 - x / 2.8, .5 + (z - .98) / .74], -1), np.stack([(y + .8) / 2.5, (z - .93) / .84], -1))); W.uv = [uv]; W.v = [v]; W.n = [np.concatenate(W.n)]
def unit3(v): return v / np.linalg.norm(v, axis=-1, keepdims=True)

LODS = 3; DETAIL = [dict(tol=.0022, deg=2.85, turn=16, bev=0), dict(tol=.009, deg=11, longest=.7, bev=0, turn=45, depth=.010), dict(tol=.016, deg=24, longest=1.1, bev=0, turn=48)]
SWAP = {1: dict(film=None, lamp_head='bulb', lamp_day='bulb', lamp_reverse='bulb', lamp_indicator='amber', lamp_tail='red_in', lamp_brake='red_in')}
def materials():
    import kit; from kit import mat
    kit.base_materials(); mat('paint', tex='hatch_c.webp', orm='hatch_orm.webp', coat=1, coat_rough=.02, flake=('flake_n.webp', (12, 6), .06))

def flows(B, lod):
    d, t = ((.17, 8), (.4, 13))[lod]; low = under_windows; B.add_flow(SIDE, -1.80, 1.80, .19, 1.05, t, d, low); B.add_flow(SIDE, -.75, 1.6, 1.0, 1.42, t, d, cabin); B.add_flow(REAR, -.55, .01, .30, 1.0, t, d * .7, low); B.add_flow(FRONT, .02, .42, .25, .70, t, d * .7, low)
    for v, y in ((OBL_F, -1), (OBL_R, 1)):          # round the corners of the bumpers
        a, b, lo, hi = (v.to2(np.array([q]))[0] for q in ((.42, y * 2.0, .5), (.82, y * 1.60, .5), (.70, y * 1.85, .26), (.70, y * 1.85, .64))); B.add_flow(v, lo[1], hi[1], min(a[0], b[0]), max(a[0], b[0]), t, d * .45, low, across=True)

def far(B, M, E):
    """Farthest level, right half: large sheets between the same outlines, without gaps. Windows, lamps and grille are sheets of their own, so nothing is painted across an edge"""
    from kit import unit
    J = lambda names: B.loop(*[E[n] for n in names.split()]); wins = 'belt1 win1 win1b win2b win2 win3 belt2 belt2b belt1b'
    def P(mat, view, names, holes=(), uv=uvpaint): B.panel(M, mat, view, J(names), [J(h) for h in holes], uvmap=uvtop if view is TOP and mat == 'paint' else uv, turn=False, gap=0)
    P('paint', TOP, 'hood_rear hood_side lamp_top hood_nose seam_hood'); P('paint', View((.9, -.25, .35)), 'hood_side lamp_out bump_side arch_f2 sill_f door_f a_foot'); P('paint', OBL_F, 'hood_nose lamp_low bump_side arch_f1 lip_f seam_f3 intake seam_f2 grille seam_f1')
    P('paint', SIDE, 'door_f door_low1 door_low2 rail2 rail1', [wins]); P('paint', SIDE, 'sill_f door_low1 door_low2 sill_r sill_e2 sill_low sill_e1'); P('paint', OBL_Q, 'a_foot rail1 rail2 sill_r arch_r1 bump_side_r tail_side gate_side roof_side screen_side cowl', ['quarter']); P('paint', TOP, 'roof_side roof_rear seam_roof screen_top')
    P('paint', View((.12, .9, .4)), 'gate_side tail_in gate_low seam_g2 back_glass seam_g1 roof_rear'); P('paint', OBL_R, 'gate_low tail_low bump_side_r arch_r2 lip_r seam_r2 plate_r seam_r1'); P('trim', OBL_F, 'lip_f lip_fe lip_f2 seam_fl'); P('trim', OBL_R, 'lip_r lip_re lip_r2 seam_rl'); B.panel(M, 'trim', REAR, J('plate_r seam_plate'), off=-.03, turn=False, gap=0); P('trim', TOP, 'hood_rear cowl screen_low seam_cowl')
    P('glass_far', SIDE, wins); P('glass_far', SIDE, 'quarter'); P('glass_far', View((0, -.6, .8), up=(0, 1, 0)), 'screen_top screen_side screen_low seam_screen'); P('glass_far', REAR, 'back_glass seam_glass')
    P('slats', FRONT, 'grille seam_grille', uv=uvgrille); P('slats', FRONT, 'intake seam_intake', uv=uvintake); P('lamp_far', OBL_F, 'lamp_top lamp_out lamp_low', uv=uvlamp); P('red_far', OBL_R, 'tail_in_b tail_side_a tail_mid'); P('housing', OBL_R, 'tail_in_a tail_mid tail_side_b tail_low')
    for n in ('door_f', 'b1', 'rail2'): p = thin(E[n], .02, .9); g = normal(B.F, p); w = unit(np.cross(g, np.gradient(p, axis=0))) * .004; k = len(p); M.add(np.vstack([p - w, p + w]) + np.vstack([g, g]) * .004, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], 'trim', np.vstack([g, g]))      # door gaps, twice as wide as they are
    s = B.snap([[.86, y, z] for y, z in ((-.700, .447), (.845, .457), (.845, .499), (-.700, .489))], .006); M.add(s, [(0, 1, 2, 3)], 'trim', normal(B.F, s)); mirror(B, M, False, k=2)
    M.add([(0, -1.86, .20), (.60, -1.86, .20), (.74, -.9, .185), (.74, .9, .185), (.60, 1.88, .23), (0, 1.88, .23)], [(0, 1, 2, 3, 4, 5)], 'under', np.tile([0, 0, -1.], (6, 1))); housings(M, 7)

def build(col, lod):
    import kit; from kit import Mesh
    B = kit.Body(body, **DETAIL[lod]); E = lines(B); M, W = Mesh(), Mesh()
    if lod == 2: far(B, M, E); W.both(M); plates(W); spoiler(B, W, 3, 3); W.obj('hatch_body_2', col); print('hatch', 2, W.tris(), W.count_by())
    else:
        if lod == 0: B.round = {id(E[n]): v for k, v in ROUND.items() for n in k.split()}
        flows(B, lod); shell(B, M, E, lod); a = M.tris(); underside(M, lod == 0); interior(B, M, E, lod == 0); W.both(M); film(W); middle(B, W, lod == 0)
        def still(M, x, front, at): p = kit.squash(.207); M.put(kit.caliper(x, WZ, front), 'caliper', at=at); M.add(p[0], p[1], 'tyre', p[2], np.tile([.30, .27], (len(p[0]), 1)), at=at)      # tyre swelling and caliper do not turn with the wheel
        if lod == 0: [still(W, x, False, (x * TRACK, AX, 0)) for x in (1, -1)]
        print('hatch', lod, 'shell', 2 * a, 'body', W.tris(), W.count_by()); W.obj(f'hatch_body_{lod}', col)
    w, wf = (kit.wheel(lod, R_WHEEL, rim=.211, alloy=a) for a in ('alloy', 'alloy_front')); print('wheel', w.tris()); first = {}
    for n, x, y in (('fl', 1, -AX), ('fr', -1, -AX), ('rl', 1, AX), ('rr', -1, AX)):
        at = (x * TRACK, y, WZ); par = kit.empty(f'hatch_steer_{n}_{lod}', col, at) if n[0] == 'f' else None
        o = (wf if par else w).obj(f'hatch_wheel_{n}_{lod}', col, (0, 0, 0) if par else at, par, share=first.get(n[0]), ground=None); first[n[0]] = o; o.rotation_euler = (y + x, 0, 0 if x > 0 else np.pi); o['wheel_radius'] = R_WHEEL
        if lod == 0 and par: b = Mesh(); still(b, x, True, (0, 0, 0)); b.obj(f'hatch_bulge_{n}_{lod}', col, (0, 0, -WZ), par, ground=0)
    kit.facing(col, .0025 if lod == 1 else .002); bad = kit.loose(col, (.012, .08, .05)[lod]); assert not bad, bad      # 12 mm: trims and floor stay that far behind their neighbours, out of sight; coarser levels leave out axles and seat frames
