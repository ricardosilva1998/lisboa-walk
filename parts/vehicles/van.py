# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Parked white panel van, 4.90 x 1.92 x 1.95 m, wheelbase 3.06. Own design, no maker. Origin under the middle of the wheelbase, front to -Y.
Stands still: the wheels belong to the body. Sliding door and rail on the right (x < 0), filler flap on the left. Textures: tex_van.py"""
import numpy as np
from surf import *

AX, R_WHEEL, TRACK, R_ARCH = 1.53, .335, .812, .392      # axles at y = +-AX, half track
WZ = R_WHEEL - .007                                      # wheel centre: the tyre sinks 7 mm

# ---------- body surface
half = Curve([(-2.45, .80), (-2.2, .862), (-1.9, .912), (-1.53, .943), (-1.0, .956), (0, .960), (1.4, .958), (2.0, .948), (2.5, .930)], .12)
sect = Curve([(0, -.075), (.18, -.050), (.28, -.030), (.40, -.014), (.55, -.004), (.70, 0), (.90, 0), (1.02, -.004), (1.12, -.014), (1.40, -.045), (1.70, -.090), (1.90, -.135), (2.05, -.18)], .03)
hood = Curve([(-2.6, .55), (-2.42, .80), (-2.3, .935), (-2.15, 1.02), (-1.95, 1.09), (-1.7, 1.155), (-1.5, 1.20), (-1.2, 1.24), (0, 1.3)], .05)
nose = Curve([(0, -2.30), (.18, -2.345), (.28, -2.385), (.40, -2.415), (.52, -2.420), (.62, -2.412), (.665, -2.395), (.70, -2.372), (.80, -2.345), (.90, -2.30), (1.0, -2.23), (1.15, -2.1)], .016)
tail = Curve([(0, 2.36), (.2, 2.42), (.28, 2.455), (.36, 2.478), (.46, 2.480), (.505, 2.476), (.545, 2.446), (.60, 2.440), (1.0, 2.432), (1.3, 2.415), (1.6, 2.385), (1.8, 2.355), (1.95, 2.33)], .012)
roof = Curve([(-2.2, .62), (-1.55, 1.205), (-1.2, 1.505), (-.95, 1.708), (-.80, 1.805), (-.62, 1.872), (-.4, 1.910), (0, 1.937), (.6, 1.949), (1.4, 1.950), (2.0, 1.942), (2.5, 1.925)], .05)
PRESSED = ((.14, .97), (1.15, 2.22)); Z0, Z1, SLOPE = 1.17, 1.66, .026      # two shallow fields pressed into each side, where other vans have windows
def pressed(y, z, a, b, r=.06):
    """0 outside, 1 on the floor of the field: distance to a rounded rectangle"""
    q = np.stack([np.abs(y - (a + b) / 2) - (b - a) / 2 + r, np.abs(z - (Z0 + Z1) / 2) - (Z1 - Z0) / 2 + r], -1); return step(0, -SLOPE, np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r)
def body(p, deep=.008):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; k = x / .85; r = np.hypot(np.abs(y) - AX, z - WZ)
    w = half(y) + sect(z) + .010 * bump((r - R_ARCH - .008) / .04) * step(.2, .4, z) - deep * (pressed(y, z, *PRESSED[0]) + pressed(y, z, *PRESSED[1]))
    top = rmin(z - (hood(y) - .050 * k ** 2.6 - .012 * step(.46, .58, x + .12 * (y + 2)) * step(-1.6, -1.8, y)), z - (roof(y - .16 * k ** 2 * step(.3, -.4, y)) - .045 * k ** 2), .03)
    return rmax(rmax(rmax(x - w, top, .09), nose(z) + .10 * k ** 2.6 - y, .20), y - tail(z) + .035 * k ** 3, .075)
def plain(p): return body(p, 0)      # levels 1 and 2: without the pressed fields, their few triangles cannot follow 8 mm and the light would smear

# ---------- lines the panels are cut along (x > 0 half), as in hatch.py
OBL_F, OBL_R, OBL_Q, ROOF, WING, SCREEN = View((.62, -.75, .22)), View((.62, .75, .10)), View((.86, .28, .42)), View((0, .45, .9), up=(0, 1, 0)), View((.9, -.25, .35)), View((0, -.6, .8), up=(0, 1, 0))
YA, YB, YS, LOW = -1.065, .02, 1.05, .30                  # front door from YA to YB, sliding door from YB to YS, lower edge of the doors
def arc(c, a0, a1, n=12): a = np.radians(np.linspace(a0, a1, n)); return [(c + R_ARCH * np.cos(t), WZ + .010 + R_ARCH * np.sin(t)) for t in a]
def lines(B):
    e = B.edge; E = {}
    # headlamp and tail lamp: smooth closed curves, cut where the panels meet them
    lamp = B.snap(spline(B.snap([(.53, -2.30, .865), (.62, -2.235, .915), (.72, -2.13, .965), (.80, -2.02, 1.005), (.862, -1.905, 1.030), (.893, -1.885, 1.005), (.902, -1.945, .930), (.897, -2.04, .835), (.868, -2.135, .758), (.80, -2.22, .715), (.70, -2.30, .698), (.60, -2.345, .700), (.53, -2.37, .712), (.505, -2.365, .740), (.512, -2.335, .81)]), 14, closed=True))
    E['lamp_top'], E['lamp_out'], E['lamp_low'], E['lamp_in'] = B.cut(lamp, (.53, -2.30, .865), (.80, -2.02, 1.005), (.868, -2.135, .758), (.53, -2.37, .712))
    tl = B.snap(spline(B.snap([(.842, 2.405, 1.262), (.875, 2.375, 1.272), (.912, 2.322, 1.262), (.928, 2.292, 1.225), (.936, 2.285, 1.10), (.938, 2.285, .95), (.936, 2.292, .82), (.925, 2.322, .782), (.885, 2.395, .770), (.848, 2.428, .778), (.834, 2.434, .81), (.834, 2.433, .95), (.834, 2.424, 1.10), (.832, 2.415, 1.22)]), 14, closed=True))
    E['tail_out'], E['tail_in'] = B.cut(tl, (.842, 2.405, 1.262), (.848, 2.428, .778))
    # bonnet, mask, bumper
    E['hood_rear'] = e(TOP, [(0, -1.66), (.35, -1.64), (.60, -1.575), (.76, -1.475), (.82, -1.40)])
    E['hood_side'] = e(None, [E['hood_rear'][-1], (.838, -1.6, 1.15), (.828, -1.83, 1.08), E['lamp_top'][-1]])
    E['hood_nose'] = e(FRONT, [(0, .880), (.3, .877), (.53, .865)])
    E['bump_top'] = e(FRONT, [(0, .668), (.30, .670), (.45, .688), (.53, .712)])
    E['arch_f1'] = e(SIDE, arc(-AX, 141, 194)); E['arch_f2'] = e(SIDE, arc(-AX, 141, -14, n=30))
    E['bump_side'] = e(SIDE, [SIDE.to2(E['lamp_out'][-1]), (-2.02, .672), arc(-AX, 141, 141, 1)[0]])
    E['lip_f'] = e(None, [(0, -2.35, .225), (.4, -2.33, .225), (.65, -2.25, .225), (.82, -2.08, .23), E['arch_f1'][-1]])
    E['grille'] = e(FRONT, [(0, .836), (.25, .834), (.40, .826), (.442, .806), (.446, .775), (.436, .742), (.40, .724), (.25, .717), (0, .716)]); E['intake'] = e(FRONT, [(0, .392), (.30, .390), (.46, .380), (.52, .350), (.52, .315), (.46, .290), (.30, .283), (0, .283)])
    # front door
    E['a_foot'] = e(None, [E['hood_rear'][-1], (.89, -1.26, 1.16), (.938, -1.09, 1.075)]); d0 = SIDE.to2(E['a_foot'][-1])
    E['door_f'] = e(SIDE, [d0, (YA - .012, .85), (YA - .003, .60), (YA, LOW)])
    E['sill_f'] = e(SIDE, [(YA, LOW), SIDE.to2(E['arch_f2'][-1])], n=6)
    E['door_low'] = e(SIDE, [(YA, LOW), (YB, LOW)]); E['s_low'] = e(SIDE, [(YB, LOW), (YS, LOW)]); E['b1'] = e(SIDE, [(YB, LOW), (YB, 1.0), (YB + .012, 1.79)])
    E['rail1'] = e(SIDE, [d0, (-1.03, 1.225), (-.86, 1.465), (-.67, 1.648), (-.48, 1.748), (-.25, 1.784), (YB + .012, 1.79)])
    E['s_top'] = e(SIDE, [(YB + .012, 1.79), (YS, 1.79)]); E['s_rear'] = e(SIDE, [(YS, 1.79), (YS, 1.0), (YS, LOW)])
    E['win'] = e(SIDE, [*(w := spline([(-.985, 1.150), (-.93, 1.262), (-.80, 1.430), (-.63, 1.592), (-.46, 1.688), (-.25, 1.722)], 6)), (-.045, 1.727), (-.050, 1.160), w[0]], r=.035, poly=True)
    # sill, side, rear
    E['sill_r'] = e(SIDE, [(YS, LOW), arc(AX, 194, 194, 1)[0]], n=6)
    E['arch_r1'] = e(SIDE, arc(AX, 194, 37, n=30)); E['arch_r2'] = e(SIDE, arc(AX, 37, -14))
    f, r = SIDE.to2(E['arch_f2'][-1]), SIDE.to2(E['arch_r1'][0]); E['sill_low'] = e(SIDE, [f - (0, .045), (-.5, .195), (.5, .195), r - (0, .045)]); E['sill_e1'] = e(SIDE, [f, f - (0, .045)], n=2); E['sill_e2'] = e(SIDE, [r, r - (0, .045)], n=2)
    C = (.762, 2.325, 1.850)
    E['screen_top'] = e(TOP, [(.700, -.62), (.5, -.695), (.25, -.742), (0, -.757)])
    E['roof_side'] = e(None, [E['screen_top'][0], (.750, -.30, 1.89), (.772, .3, 1.90), (.774, 1.2, 1.90), (.768, 2.0, 1.89), C])
    E['roof_rear'] = e(None, [E['roof_side'][-1], (.70, 2.345, 1.866), (.40, 2.36, 1.872), (.0015, 2.365, 1.873)])
    E['gate_side'] = e(None, [E['roof_side'][-1], (.796, 2.355, 1.65), (.822, 2.385, 1.42), E['tail_out'][0]])
    E['gate_low'] = e(REAR, [(-.850, .546), (-.4, .543), (-.0015, .543)]); E['gate_side2'] = e(None, [E['tail_out'][-1], (.852, 2.43, .66), E['gate_low'][0]])
    c = e(REAR, [(-.0015, 1.873), (-.0015, .543)]); c[:, 0] = .0015; E['gate_c'] = c
    E['bump_side_r'] = e(SIDE, [SIDE.to2(E['gate_low'][0]), (2.2, .553), SIDE.to2(E['arch_r1'][-1])])
    E['lip_r'] = e(None, [E['arch_r2'][-1], (.88, 2.18, .245), (.76, 2.36, .25), (.4, 2.43, .25), (0, 2.44, .25)])
    E['back'] = e(REAR, [(-.115, 1.135), (-.705, 1.135), (-.675, 1.690), (-.115, 1.690), (-.115, 1.135)], r=.055, poly=True)
    # windscreen
    E['screen_side'] = e(TOP, [(.700, -.62), (.742, -.90), (.772, -1.15), (.788, -1.335)]); E['screen_low'] = e(TOP, [(.788, -1.335), (.66, -1.425), (.45, -1.49), (.2, -1.523), (0, -1.53)]); E['cowl'] = e(TOP, [(.788, -1.335), (.82, -1.40)], n=8)
    seam = lambda v, a, b: (lambda p: p * (0, 1, 1))(e(v, [v.to2(a), v.to2(b)])); F0 = lambda n, i: E[n][i] * (0, 1, 1)
    E['seam_hood'] = seam(TOP, F0('hood_nose', 0), F0('hood_rear', 0)); E['seam_f1'] = seam(FRONT, F0('hood_nose', 0), F0('grille', 0)); E['seam_f2'] = seam(FRONT, F0('grille', -1), F0('bump_top', 0)); E['seam_f3'] = seam(FRONT, F0('bump_top', 0), F0('intake', 0)); E['seam_f4'] = seam(FRONT, F0('intake', -1), F0('lip_f', 0))
    E['seam_grille'] = seam(FRONT, F0('grille', 0), F0('grille', -1)); E['seam_intake'] = seam(FRONT, F0('intake', 0), F0('intake', -1)); E['seam_roof'] = seam(ROOF, F0('roof_rear', -1), F0('screen_top', -1)); E['seam_screen'] = seam(TOP, F0('screen_low', -1), F0('screen_top', -1)); E['seam_cowl'] = seam(TOP, F0('hood_rear', 0), F0('screen_low', -1)); E['seam_r'] = seam(REAR, F0('gate_low', -1), F0('lip_r', -1)); E['seam_mask'] = seam(FRONT, F0('hood_nose', 0), F0('bump_top', 0)); E['seam_bump'] = seam(FRONT, F0('bump_top', 0), F0('lip_f', 0))
    E['rail'] = e(SIDE, [(1.085, 1.022), (2.235, 1.022), (2.235, .982), (1.085, .982), (1.085, 1.022)], r=.012, poly=True)
    return E

ARCHES = 'arch_f1 arch_f2 arch_r1 arch_r2'; ROUND = {ARCHES: (.45, 7), 'lamp_top lamp_out lamp_low lamp_in tail_out tail_in': (.5, 12), 'win back grille intake': (.6, 15)}

def uvside(p, n): return np.stack([(p[:, 1] + 2.55) / 5.1, .5 + p[:, 2] / 4.2], -1)      # places in the picture of tex_van.py
def uvrear(p, n): return np.stack([.005 + np.abs(p[:, 0]) * .33, .004 + p[:, 2] / 4.3], -1)
def uvfront(p, n): return np.stack([.36 + np.abs(p[:, 0]) * .22, .004 + p[:, 2] / 4.3], -1)
def uvtop(p, n): return np.stack([.60 + np.abs(p[:, 0]) * .14, .004 + (p[:, 1] + 2.55) / 5.1 * .48], -1)
PLATE = (.76, .010, .99, .0586)
def uvgrille(z0, h, half): return lambda p, n: np.stack([.06 + np.abs(p[:, 0]) / .55, half + .5 * np.clip((p[:, 2] - z0) / h, .02, .98)], -1)
WINDOWS = (('screen_top screen_side screen_low seam_screen', SCREEN, .045), ('win', SIDE, 0), ('back', REAR, 0))
SKIN = (('hood_rear hood_side lamp_top hood_nose seam_hood', TOP, uvtop, 1), ('hood_side lamp_out bump_side arch_f2 sill_f door_f a_foot', WING, uvside, 1), ('door_f door_low b1 rail1', SIDE, uvside, 1), ('sill_f door_low s_low sill_r sill_e2 sill_low sill_e1', SIDE, uvside, 1),
        ('roof_side roof_rear seam_roof screen_top', ROOF, uvtop, 1), ('gate_c roof_rear gate_side tail_in gate_side2 gate_low', REAR, uvrear, 1))
QUARTER = ' sill_r arch_r1 bump_side_r gate_side2 tail_out gate_side roof_side screen_side cowl'

def zone(B, L, lo, hi):
    """The part of the tail lamp's outline L between two heights; the cuts follow the skin round the corner"""
    L = resample(np.vstack([L, L[:1]]), .008)[:-1]; keep = (L[:, 2] >= lo) & (L[:, 2] <= hi); i = next(i for i in range(len(L)) if keep[i] and not keep[i - 1]) if not keep.all() else 0; L = np.roll(L, -i, 0); keep = np.roll(keep, -i); out = []; n = len(L)
    def at(a, b, z): t = (z - a[2]) / (b[2] - a[2]); return a + (b - a) * t
    j = 0
    while j < n:
        if keep[j]: out.append(L[j]); j += 1; continue
        k = j
        while k < n and not keep[k]: k += 1
        a, b = L[j - 1], L[k % n]; z = lo if L[j][2] < lo else hi; p, q = at(a, L[j], z), at(L[k - 1], b, z); m = p + np.linspace(0, 1, 7)[:, None] * (q - p); m = OBL_R.lift(B.F, OBL_R.to2(m)); m[0], m[-1] = p, q; out += [*m]; j = k
    out = np.array(out); return out[np.linalg.norm(out - np.roll(out, 1, 0), axis=1) > .0015]
def lamps(B, M, E, fine):
    from kit import pocket, unit; from hatch import cup, lens
    J = lambda names: B.loop(*[E[n] for n in names.split()]); H = B.orient(J('lamp_top lamp_out lamp_low lamp_in'), OBL_F)
    if fine: H = thin(H, .0010, .1, closed=True, turn=21); lens(B, M, 'lens', OBL_F, H)
    else: B.panel(M, 'lens', OBL_F, H, off=-.001, gap=.005, turn=False, tol=.006, deg=14)
    ins, out = unit([-.30, .92, -.05]), unit([.20, -1, .08]); pocket(M, B.ring(H, .0015), ins, .070, 'bezel+', 'bezel', .10, OBL_F)
    for c, r, b in (((.660, -2.27, .795), .071, 'bulb'), ((.800, -2.10, .862), .060, 'bulb'), ((.864, -1.965, .945), .034, 'amber'))[:3 if fine else 2]: cup(B, M, OBL_F, OBL_F.to2(B.snap(np.array([c])))[0], r, out, b, 18 if fine else 9)
    T = B.orient(J('tail_out tail_in'), OBL_R); ins, out = -unit([.55, .83, 0]), unit([.45, .89, 0])
    for lo, hi, c, back, bulb in ((1.075, 9, 1.165, 'red_glow', 'red_in'), (.945, 1.071, 1.008, 'reflector', 'amber'), (0, .941, .865, 'red_glow', 'red_in')):
        L = zone(B, T, lo, hi); red = back != 'reflector'
        if not fine: B.panel(M, 'red_far' if red else 'cap', OBL_R, thin(L, .003, .4, closed=True, turn=40), off=.002, gap=.002, turn=False, tol=.008, deg=16, wall='gap'); continue
        lens(B, M, 'lens_red' if red else 'lens', OBL_R, L); pocket(M, B.ring(B.orient(thin(L, .0012, .1, closed=True, turn=24), OBL_R), .0015), ins, .042, 'red_in+' if red else 'bezel+', back, .06, OBL_R); q = L.mean(0); cup(B, M, OBL_R, OBL_R.to2(B.snap(np.array([[q[0], q[1], c]])))[0], .040, out, bulb, 12, back, 'red_in' if red else 'chrome', .4, -.030)

def outer(B, p): d = B.F(p[0]); return p[0], [q for q in p[1] if d[list(q)].max() > -.0005]      # a strip without the faces behind the skin
def strip(B, M, y0, z0, y1, z1, fine, h=.030, mat='trim'):
    """Black rubbing strip along the side"""
    s = thin(B.edge(SIDE, [(y0, z0), ((y0 + y1) / 2, (z0 + z1) / 2), (y1, z1)], n=10), B.tol * .4, .4); d = (s[-1] - s[0]) / np.linalg.norm(s[-1] - s[0]) * .012; s = np.vstack([s[:1], s[0] + d, s[1:-1], s[-1] - d, s[-1:]])
    from kit import sweep; M.add(*outer(B, sweep(s, [(.004, -h), (-.007, -h * .86), (-.0105, 0), (-.007, h * .86), (.004, h)] if fine else [(0, -h), (-.009, 0), (0, h)], scale=np.r_[.6, .92, np.ones(len(s) - 4), .92, .6])), mat)
def handle(B, M, y, z, fine, view=SIDE, x=.95):
    """Black pull handle over a dark hollow"""
    from kit import sweep; t = np.array([-1, -.72, .72, 1]) if not fine else np.array([-1, -.85, -.6, 0, .6, .85, 1]); a = view.r; p = B.snap(np.array([[x, y, z]]))[0]; P = B.snap(p + a * (t * .092)[:, None]); n = normal(B.F, P); P = P + n * np.interp(np.abs(t), [0, .6, .85, 1], [.030, .028, .016, .001])[:, None]
    M.add(*sweep(P, [(-.007, -.013), (.006, -.010), (.006, .010), (-.007, .013)] if not fine else [(-.007, -.012), (-.004, -.015), (.004, -.013), (.007, -.007), (.007, .007), (.004, .013), (-.004, .015), (-.007, .012)])[:2], 'trim')
    q = B.snap(np.array([p + a * u + np.array([0, 0, v]) for u, v in rounded(.150, .062, .024, 4 if fine else 2)]), .0014); M.add(q, [tuple(range(len(q)))], 'gap', normal(B.F, q))
def rounded(w, h, r, k):
    from kit import rrect; return rrect(w, h, r, k)

def shell(B, M, R, L_, E, lod):
    """Right half in M; R and L_: what only the right side (sliding door, rail) and only the left side has"""
    from kit import pocket, rbox, sweep, tube, unit
    J = lambda names: B.loop(*[E[n] for n in names.split()]); fine = lod == 0; bare = np.concatenate([E[n] for n in 'win back screen_top screen_side screen_low'.split()])
    P = lambda M, mat, view, names, holes=(), **k: B.panel(M, mat, view, J(names), [J(h) for h in holes], bare=bare, **k)
    for names, view, uv, _ in SKIN: P(M, 'van_paint', view, names, ['win'] if 'rail1' in names else ['back'] if 'gate_c' in names else [], uvmap=uv, gap=.007 if view is TOP else None, deg=3.2 if view is WING and fine else None)
    P(M, 'van_paint', OBL_F, 'hood_nose lamp_in bump_top seam_f2 grille seam_f1', uvmap=uvfront)
    P(M, 'trim', OBL_F, 'bump_top lamp_low bump_side arch_f1 lip_f seam_f4 intake seam_f3'); P(M, 'trim', OBL_R, 'gate_low bump_side_r arch_r2 lip_r seam_r')
    P(M, 'trim+', TOP, 'hood_rear cowl screen_low seam_cowl', off=-.010, wall='gap+')
    P(L_, 'van_paint', OBL_Q, 'a_foot rail1 b1 s_low' + QUARTER, uvmap=uvside)
    P(R, 'van_paint', OBL_Q, 'a_foot rail1 s_top s_rear' + QUARTER, ['rail'] if fine else [], uvmap=uvside); P(R, 'van_paint', SIDE, 'b1 s_low s_rear s_top', uvmap=uvside)
    # glass 4 mm behind the skin, rubber round it, black border, dust
    for i, (names, view, frit) in enumerate(WINDOWS):
        L = J(names); B.panel(M, 'glass', view, L, off=-.0045, turn=False, gap=.002, tol=max(B.tol, .0012), deg=max(B.deg, 4)); B.seal(M, 'rubber+', thin(L, .0017, .3, closed=True, turn=25) if fine else L, view, [(-.0055, -.002), (-.0015, .0032), (.0140, -.0045)] if fine else [(-.0055, 0), (.0140, 0)])
        if frit: B.band(M, 'frit+', L, view, .002, frit, -.007)
        P_, t_ = B.fill(B.ring(B.orient(thin(L, .003 if fine else .012, .5 if fine else 1.2, closed=True), view), .009), view, off=-.0038, tol=.004 if fine else .012, deg=12 if fine else 25); M.add(P_, t_, 'film', normal(B.F, P_), np.full((len(P_), 2), i))
    q = B.snap(np.array([(x, 2.45, z) for x, z in ((.76, .400), (.60, .400), (.60, .440), (.76, .440))]), .003); M.add(np.vstack([q, q - (0, .008, 0)]), [(0, 1, 2, 3)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], 'red_far')
    lamps(B, M, E, fine); fwd = np.array([0, 1., 0])
    for n, dep, uv in (('grille', .05, uvgrille(.716, .120, .5)), ('intake', .07, uvgrille(.283, .109, 0))):
        L = B.ring(B.orient(J(f'{n} seam_{n}'), FRONT), -.001); pocket(M, L, fwd, dep if fine else .018, 'gap+', 'gap' if fine else 'slats', .04, FRONT, uv)
    if fine:
        for z, x1 in ((.800, .425), (.775, .432), (.750, .425), (.362, .505), (.336, .515), (.310, .505)): p = B.snap(np.array([(x, -2.36, z) for x in np.linspace(0, x1, 4)])) + (0, .016, 0); M.add(*sweep(p, [(-.012, -.006), (.010, -.004), (.010, .003), (-.012, .006)], caps=False)[:2], 'trim')
        for z in (.775, .336): M.put(rbox((.02, .02, .055), 0, (0, B.snap(np.array([[0, -2.38, z]]))[0, 1] + .035, z)), 'trim')
        pocket(R, B.ring(B.orient(J('rail'), SIDE)[::1], -.001), np.array([-1., 0, 0]), .022, 'gap+', 'gap', .02, SIDE); p = B.snap(np.array([(.95, y, .996) for y in (1.09, 1.4, 1.8, 2.23)])) - (.010, 0, 0); R.add(*sweep(p, [(-.012, -.004), (.004, -.004), (.004, .004), (-.012, .004)])[:2], 'steel')
    else: q = B.snap(np.array([(.95, y, z) for y in np.linspace(1.085, 2.235, 9) for z in (.982, 1.022)]), .004); R.add(q, [(j, j + 2, j + 3, j + 1) for j in range(0, 16, 2)], 'gap', normal(B.F, q))
    # strips, handles, gutter, hinges
    strip(B, M, YA + .02, .600, YB - .02, .604, fine); strip(B, M, YB + .02, .604, YS - .02, .606, fine); strip(B, M, 1.965, .612, 2.300, .612, fine)
    handle(B, M, -.115, 1.010, fine); handle(B, R, .160, 1.010, fine)
    g = E['roof_side']; g = g[(g[:, 1] > -.45) & (g[:, 1] < 2.25)]; g = thin(g, B.tol * .5, .8); M.add(*outer(B, sweep(g, [(-.009, -.002), (-.007, .005), (.007, .005), (.009, -.002)] if fine else [(-.009, 0), (0, .006), (.009, 0)], scale=np.ones(len(g)))), 'trim')
    if fine:
        for z in (.70, 1.02, 1.62): r = B.edge(None, [(.80, 2.41, z), (.83, 2.40, z)], n=2)[0]; i = np.abs(E['gate_side'][:, 2] - z).argmin(); r = (E['gate_side'] if z > 1.25 else E['tail_in'] if z > .78 else E['gate_side2']); r = r[np.abs(r[:, 2] - z).argmin()]; M.put(rbox((.075, .016, .040), .005, r - (.045, -.004, 0)), 'van_paint', uv=np.tile([[.2, .3]], (24, 1)))
        c = B.snap(np.array([[.93, -1.03 - .30, .84]]))[0]; from kit import pillow; M.put(pillow((.014, .070, .030), 2.6, 2, at=(B.snap(np.array([[.93, -1.10, .93]]))[0] * (1, 0, 0)) + (0, -1.115, .93)), 'amber')
        c = np.array([.36, .83]); L = B.snap(np.array([(.95, c[0] + a, c[1] + b) for a, b in rounded(.17, .17, .035, 8)])); n = normal(B.F, L); o = L + n * .0016; i = o + unit(L.mean(0) - L) * .0045; k = len(L); L_.add(np.vstack([o, i]), [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)], 'gap', np.vstack([n, n]))
    mirror(B, M, fine)

def mirror(B, M, fine, k=None):
    from kit import pillow, prism, sweep, rot
    c = np.array([1.095, -.985, 1.235]); R = rot('Z', -8); far = k is not None; k = k or (4 if fine else 3); Q = R @ np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
    v, f, n = pillow((.190, .125, .270), 3.2, k, warp=lambda V: V * (1 - .22 * np.clip(-V[:, 1:2] / .07, 0, 1) * [[1, 0, 1]])); f = [q for q in f if v[list(q), 1].mean() < .050]; M.add(v, f, 'trim', n, R=R, at=c)
    m = 18 if fine else 6 if far else 8; w = np.arange(m) * 2 * np.pi / m + .2; o = np.stack([np.cos(w), np.sin(w)], -1); o /= (np.abs(o) ** 3.2).sum(1, keepdims=True) ** (1 / 3.2)
    if not far: M.put(prism(o * (.090, .130), -.02, 0), 'black', R=Q, at=c + R @ [0, .0435, 0]); M.put(prism(o * (.080, .119), 0, .001), 'mirror', R=Q, at=c + R @ [0, .044, 0])
    M.add(*sweep([(.86, -1.000, 1.165), (.96, -.995, 1.165), (1.04, -.985, 1.180)], [(-.040, -.022), (.040, -.022), (.034, .024), (-.034, .024)])[:2], 'trim')
    if far: M.add(np.c_[o * (.092, .132), np.full(m, .002)] @ Q.T + c + R @ [0, .044, 0], [tuple(range(m))], 'mirror', np.tile(Q @ [0, 0, 1.], (m, 1))); return
    q = B.snap(np.array([(.9, y, z) for y, z in ((-1.045, 1.105), (-.900, 1.115), (-.900, 1.215), (-.955, 1.215))]), .006); M.add(np.vstack([q, q - (.010, 0, 0)]), [(0, 1, 2, 3)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], 'trim+')

def interior(B, M, E, fine):
    """Cab, right half: sheets inside the doors and the roof, bulkhead behind the seats, dashboard. Behind the bulkhead a black room"""
    from kit import quads, rbox
    J = lambda names: B.loop(*[E[n] for n in names.split()]); C = type(B)(B.F, *(.03, 40, 1.), B.gap, B.bev, B.depth); slim = lambda L: thin(L, .004, .3, closed=True, turn=32); yb = E['b1'][-1][1]
    W = [C.orient(J(n), v) for n, v, _ in WINDOWS[:2]]; D = np.concatenate([C.ring(L, .0145, -.017 if fine else -.024) for L in W]); W = np.concatenate(W)
    g = E['roof_side']; i = np.abs(g[:, 1] - yb).argmin(); E['roof_a'] = g[:i + 1]; E['b_up'] = B.snap(np.linspace(E['b1'][-1], g[i], 6)); E['b_roof'] = B.snap(np.linspace(g[i], (0, yb, 1.937), 12)); E['b_roof'][-1, 0] = 0; E['seam_a'] = ROOF.lift(B.F, ROOF.to2(np.linspace((0, yb, 1.937), E['screen_top'][-1], 20))) * (0, 1, 1)
    for m, view, names, hole, off in (('trim_in', SIDE, 'door_f door_low b1 rail1', 'win', -.035), ('lining', OBL_Q, 'a_foot rail1 b_up roof_a screen_side cowl', '', -.03), ('lining', ROOF, 'roof_a b_roof seam_a screen_top', '', -.03)):
        P, tri = C.fill(C.orient(C.snap(slim(J(names)), off), view), view, [C.orient(C.snap(slim(J(hole)), off), view)[::-1]] if hole else (), off=off); g = np.linalg.norm(P[:, None] - W[None], axis=2); P = np.where(g.min(1)[:, None] < .006 - off, D[g.argmin(1)], P); M.add(P, tri, m + '+', normal(B.F, P), flip=True)
    def wide(y, z, d=-.022): x = np.linspace(.3, .97, 135); v = B.F(np.stack([x, 0 * x + y, 0 * x + z], -1)); return x[v < d][-1]
    zs = (.38, .80, 1.10, 1.45, 1.75, 1.86); V = [(x, .020, z) for z in zs for x in (0, wide(.02, z))] + [(0, .020, 1.905), (.70, .020, 1.905)]; M.add(V, quads(len(V) // 2, 2), 'trim+')
    y = [(-1.10, .40), (-1.115, .80), (-1.50, 1.10), (-1.555, 1.3), (-1.25, 1.180), (-1.03, 1.185), (-.945, 1.160), (-.935, 1.07), (-.99, .96), (-1.03, .72), (-1.09, .66)]; f = lambda a, b: b[0] + (.16 * a ** 2 if b[0] < -1.2 else 0); V = np.array([(a * wide(f(1, b), min(b[1], 1.10), -.05 if b[1] > 1.25 else -.03), f(a, b), b[1]) for a in (0, .4, .8, 1) for b in y]); V[:, 2] = np.where(V[:, 2] > 1.25, TOP.lift(B.F, V[:, :2])[:, 2] - .016, V[:, 2]); M.add(V, quads(4, len(y)), 'trim_in+')      # its front edge stands right under the cowl
    # black room for the load, seen through the rear windows and the gaps
    ys, zs = (.06, 1.2, 2.10, 2.27), (.79, 1.10, 1.50, 1.78, 1.87); V = np.array([(x, a, z) for a in ys for x, z in [(0, .79)] + [(min(wide(a, z, -.05), .80 if a > 2.2 else 1), z) for z in zs] + [(0, 1.88)]]); m = len(zs) + 2; M.add(V, quads(len(ys), m), 'gap+'); M.add(V[-m:], [tuple(range(m))], 'gap+')
    for x, y0, y1, z0, z1 in ((.87, -1.085, 1.110, .215, .40), (.87, .05, 1.110, .40, .80), (.45, 1.11, 2.36, .225, .80), (.80, 1.965, 2.30, .235, .80), (.45, -2.20, -1.085, .225, .85), (.72, -2.12, -1.965, .235, .66)): M.put(rbox((x, y1 - y0, z1 - z0), 0, (x / 2, (y0 + y1) / 2, (z0 + z1) / 2)), 'under')
def fields(B):
    """Points along the slopes of the pressed fields, so their edges are whole"""
    B.flow = [(d, p[~np.any([(p[:, 1] > a - .03) & (p[:, 1] < b + .03) & (p[:, 2] > Z0 - .03) & (p[:, 2] < Z1 + .03) for a, b in PRESSED], axis=0)]) for d, p in B.flow]; u = []
    for a, b in PRESSED:
        for i in (-.001, SLOPE * .3, SLOPE * .7, SLOPE + .001): w, h = b - a - 2 * i, Z1 - Z0 - 2 * i; q = rounded(w, h, max(.06 - i, .02), 5) + ((a + b) / 2, (Z0 + Z1) / 2); n = len(q); u += [q[j] + (q[(j + 1) % n] - q[j]) * t for j in range(n) for t in np.arange(0, 1, 1 / max(1, round(np.linalg.norm(q[(j + 1) % n] - q[j]) / .18)))]
    B.flow.append((SIDE.d, SIDE.lift(B.F, np.array(u))))
def housings(M, k, both=''):
    from kit import lathe, tube
    if k > 8:
        for y in (-AX, AX): M.put(tube([(.40, y, WZ), (.70, y, WZ), (.846, y, WZ)], [.035, .035, .108], 6), 'under')      # axle up to the wheel
    for y in (-AX, AX): v, f, _ = lathe([(R_ARCH + .018, .90), (R_ARCH + .026, .46), (0, .46)], k, a0=-.27, a1=np.pi + .27); v = v + [0, y, WZ + .012]; o = v[:k]; p, hit = cast(body, o * [0, 1, 1], SIDE.d); o[:, 0] = np.minimum(np.where(hit, p[:, 0], .85) - .009, .93); M.add(v, f, 'under' + both, np.where(np.hypot(v[:, 1:2] - y, v[:, 2:] - WZ) > .2, (0, y, WZ) - v * [0, 1, 1], 0) + [.05, 0, 0])

def middle(B, M, fine):
    """Things that are not the same on both sides: seats, wheel, plates, wipers, rear handle"""
    from kit import pillow, rbox, rot, sweep, tube
    plates(B, M)
    def seat(x, y, z, wd, tall, heads):
        ln = np.radians(12); M.add(*(pillow((wd, .50, .16), 5, 2, at=(x, y - .22, z)) if fine else rbox((wd, .50, .16), 0, (x, y - .22, z)))[:2], 'cloth'); M.add(*rbox((wd * .8, .40, .28), 0, (x, y - .20, z - .20))[:2], 'trim_in')
        M.add(*pillow((wd, .14, tall), 4, 2, warp=lambda V: np.c_[V[:, 0] * (1 - .10 * (V[:, 2] / tall + .5) ** 3), V[:, 1] + (V[:, 2] + tall / 2) * np.tan(ln), V[:, 2]], at=(x, y + .02, z + tall / 2))[:2], 'cloth')
        for h in heads: hy = y + .03 + (tall + .10) * np.tan(ln); M.add(*pillow((.25, .10, .18), 3, 2, at=(h, hy, z + tall + .085))[:2], 'cloth'); M.add(*rbox((.10, .03, .2), 0, (h, hy, z + tall))[:2], 'trim_in')
    seat(.47, -.22, .72, .50, .60, (.47,)); seat(-.29, -.22, .72, .88, .60, (-.10, -.52))
    R = rot('X', -58); n = 16 if fine else 9; w = np.arange(n) * 2 * np.pi / n; c = np.array([.47, -.80, 1.150]); M.put(tube(np.stack([.195 * np.cos(w), .195 * np.sin(w), 0 * w], -1) @ R.T + c, .015, 5 if fine else 3, closed=True), 'trim_in'); M.put(rbox((.36, .05, .03), 0), 'trim_in', R=R, at=c); M.put(rbox((.14, .13, .06), 0), 'trim_in', R=R, at=c); M.put(tube([c, c + R @ [0, 0, -.26]], .045, 5), 'trim_in')
    # rear doors: handle and lamp bar over the plate; stop lamp over the doors
    handle(B, M, 2.44, .985, fine, REAR, -.125); s = B.snap(np.array([[.40, 2.44, .868]]))[0]; M.put(rbox((.36, .034, .034), .008, s + (0, .008, 0)), 'trim'); s = B.snap(np.array([[0, 2.36, 1.893]]))[0]; M.put(rbox((.22, .030, .022), .005, s), 'red_in')
    if not fine: return
    for a, b, c in (((.16, -1.585), (.50, -1.440), (.73, -1.33)), ((-.58, -1.50), (-.22, -1.505), (.06, -1.500))):      # wipers, parked
        a, b, c = (np.array(q) for q in (a, b, c)); p = B.snap(np.array([(*a, 1.21), (*(a + b) / 2, 1.23), (*b, 1.25)])); M.add(*tube(p + [0, -.006, .016], .007, 4)[:2], 'trim'); d = c - b; q = B.snap(np.array([(*(b + d * t), 1.27) for t in (-1.2, 0, 1)])); M.add(*sweep(q, [(-.007, 0), (-.003, .016), (.003, .016), (.007, 0)], (0, -.6, .8))[:2], 'rubber')
    r = B.snap(np.array([[.45, -.45, 1.9]]))[0]; M.put(pillow((.05, .08, .03), 2.4, 2, at=r + (0, 0, .008)), 'trim'); M.put(tube([r + (0, .01, .015), r + (0, .22, .30)], [.004, .0025], 5), 'trim')      # aerial
    M.put(rbox((.22, .035, .065), 0, (0, -.735, 1.745)), 'trim_in'); M.put(tube([(0, -.735, 1.77), (0, -.72, 1.86)], .012, 4), 'trim_in'); M.put(tube([(-.55, 1.98, .25), (-.57, 2.25, .215), (-.57, 2.42, .205)], .026, 8, caps=False), 'exhaust')
def plates(B, M):
    """White, blue strip at the edge, nothing written"""
    from kit import plate, rbox
    for x, y, z in ((0, -2.42, .490), (.40, 2.44, .775)): q = B.snap(np.array([[x, y, z]])); n = normal(B.F, q)[0] * (0, 1, 1); M.put(rbox((.46, .06, .08), 0, q[0] - n * .024), 'trim'); plate(M, q[0] + n * .010, n, uv=PLATE)

def wheel(lod):
    """Steel wheel with ten holes, nuts and a plain black cap; local X points out"""
    from kit import Mesh, tyre, lathe, turned, tube, prism, circle, quads, unit; from mathutils import Vector; from mathutils.geometry import delaunay_2d_cdt
    M = Mesh(); rim = .203; X = Curve([(0, .052), (.045, .052), (.075, .053), (.10, .066), (.125, .063), (.150, .052), (.178, .040)], .006)
    if lod == 2:
        a = np.arange(10) * np.pi / 4.5; p = lambda r, x: np.c_[np.full(10, x), r * np.cos(a), r * np.sin(a)]; N = np.vstack([p(1, .5)] * 2 + [p(.2, 1)]); M.add(np.vstack([p(R_WHEEL, -.02), p(R_WHEEL - .01, .080), p(.21, .095)]), quads(3, 10), 'rubber', unit(np.vstack([p(1, 0), p(1, .7), p(.2, 1)])))
        for r0, r1, x, m in ((.21, .165, .085, 'lip'), (.165, .125, .058, 'black'), (.125, 0, .062, 'lip')): M.add(np.vstack([p(r0, x + .004), p(max(r1, .001), x)]), quads(2, 10), m, np.tile([1., 0, 0], (20, 1)))
        return M
    tyre(M, lod, R_WHEEL, .205, rim); l = 1 - M.uv[-1][:, 1]; M.uv[-1][:, 1] = 1 - np.where(l < .33, .215 + l * .35, l)      # the sidewall leaves out the lettering of the tyre picture
    k = 26 if lod == 0 else 14; h = .1025; add = lambda p, m, n=k: (lambda v, f, _: M.add(v, [q[::-1] for q in f], m))(*lathe(p, n)); add([(rim + .010, h * .86), (rim - .002, h * .93), (rim - .011, h * .80), (.178, .036)] if lod == 0 else [(rim + .010, h * .90), (rim - .009, h * .84), (.176, .036)], 'lip')
    holes = [np.stack([.143 * np.cos(b) + .0135 * np.cos(t) * np.cos(b) - .021 * np.sin(t) * np.sin(b), .143 * np.sin(b) + .0135 * np.cos(t) * np.sin(b) + .021 * np.sin(t) * np.cos(b)], -1) for b in np.arange(10) * np.pi / 5 for t in [np.arange(8 if lod == 0 else 6) * 2 * np.pi / (8 if lod == 0 else 6)]]
    up = lambda q, d=0.: np.c_[X(np.hypot(*q.T)) + d, q]; rings = [circle(r, n) for r, n in (((.178, k), (.118, k), (.100, 20), (.078, 20), (.046, 14)) if lod == 0 else ((.178, k), (.100, 10), (.046, 8)))]; V, E = [], []
    for r in rings + (holes if lod == 0 else []): E += [(len(V) + i, len(V) + (i + 1) % len(r)) for i in range(len(r))]; V += [*r]
    r = delaunay_2d_cdt([Vector(v) for v in V], E, [], 0, 1e-7); q = np.array([v[:] for v in r[0]]); tri = np.array([list(t) for t in r[2]]); mid = q[tri].mean(1); ok = (np.hypot(*mid.T) > .044) & ~np.any([inside(o, mid) for o in holes] if lod == 0 else [np.zeros(len(mid), bool)], axis=0); s = np.hypot(*q.T); g = (X(s + .001) - X(s - .001)) / .002; M.add(up(q), tri[ok], 'lip', np.c_[np.ones(len(q)), -g[:, None] * q / np.maximum(s, .01)[:, None]])
    for o in holes:
        n = len(o)
        if lod: M.add(up(o, .0015), [tuple(range(n))], 'gap', np.tile([1., 0, 0], (n, 1))); continue
        M.add(np.vstack([up(o), up(o, -.016)]), [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], 'cap+', np.vstack([np.c_[np.zeros(n), o.mean(0) - o]] * 2))
    if lod == 0:
        add([(.186, .020), (.105, .036)], 'gap', 16)
        for b in np.arange(5) * 2 * np.pi / 5 + .3: M.put(tube([(.050, .061 * np.cos(b), .061 * np.sin(b)), (.066, .061 * np.cos(b), .061 * np.sin(b))], .0095, 5), 'steel')
    add([(.047, .050), (.045, .069), (.034, .075), (0, .077)] if lod == 0 else [(.047, .050), (.044, .071), (0, .077)], 'trim', 12 if lod == 0 else 8); return M

def film(W):
    """Places in the picture of the dust on the windows (tex.py film), drawn for the hatchback: windscreen, side, rear"""
    v, uv = np.concatenate(W.v), np.concatenate(W.uv); k = np.array(sorted({j for q, m in zip(W.f, W.m) if m == 'film' for j in q}), int); x, y, z = v[k].T; w = uv[k, :1]
    uv[k] = np.where(w < .5, np.stack([.25 + x / 3.3, .5 + np.clip((y + 1.54) / 1.9, .01, .49)], -1), np.where(w > 1.5, np.stack([.45 + x / 3, np.clip((z - 1.12) / 1.2, .01, .49)], -1), np.stack([.02 + (y + 1.0) / 2.5, np.clip((z - 1.14) / 1.24, .01, .49)], -1))); W.uv = [uv]; W.v = [v]; W.n = [np.concatenate(W.n)]

LODS = 3; DETAIL = [dict(tol=.0035, deg=5.2, turn=17, bev=0, longest=.50), dict(tol=.010, deg=13, longest=.9, bev=0, turn=45, depth=.010), dict(tol=.018, deg=30, longest=1.6, bev=0, turn=60)]
SWAP = {0: dict(plate='van_paint', lens_red='van_lens_red'), 1: dict(plate='van_paint'), 2: dict(plate='van_paint')}
def materials():
    import kit; kit.base_materials(); kit.mat('van_paint', tex='van_c.webp', orm='van_orm.webp', coat=1, coat_rough=.03); kit.mat('van_lens_red', (.24, .002, .004), .03, alpha=.8, ior=1.5)      # not the shared lens_red: that one shows the house through the corner of the van, and mirrors it
def far(B, M, R, L_, E):
    """Farthest level: large sheets without gaps, windows and lamps sheets of their own"""
    from kit import unit
    J = lambda names: B.loop(*[E[n] for n in names.split()]); P = lambda M, mat, view, names, holes=(), uv=None, **k: B.panel(M, mat, view, J(names), [J(h) for h in holes], uvmap=uv, turn=False, gap=0, **k)
    for names, view, uv, _ in SKIN: P(M, 'van_paint', view, names, ['win'] if 'rail1' in names else ['back'] if 'gate_c' in names else [], uv)
    P(M, 'van_paint', OBL_F, 'hood_nose lamp_in bump_top seam_mask', uv=uvfront); P(M, 'trim', OBL_F, 'bump_top lamp_low bump_side arch_f1 lip_f seam_bump'); P(M, 'trim', OBL_R, 'gate_low bump_side_r arch_r2 lip_r seam_r'); P(M, 'trim', TOP, 'hood_rear cowl screen_low seam_cowl'); P(M, 'van_paint', OBL_Q, 'a_foot rail1 b1 s_low' + QUARTER, uv=uvside)
    for names, view, _ in WINDOWS: P(M, 'glass_far', view, names)
    P(M, 'housing', OBL_F, 'lamp_top lamp_out lamp_low lamp_in'); T = B.orient(J('tail_out tail_in'), OBL_R); [B.panel(M, m, OBL_R, thin(zone(B, T, lo, hi), .012, .6, closed=True), turn=False, gap=0) for lo, hi, m in ((1.073, 9, 'red_far'), (.943, 1.073, 'cap'), (0, .943, 'red_far'))]; q = B.snap(np.array([(x, -2.36, z) for x, z in ((0, .72), (.42, .725), (.44, .775), (.42, .825), (0, .832))]), .004); M.add(q, [(0, 1, 2, 3, 4)], 'gap', normal(B.F, q))
    for X, y, z0, z1 in ((M, YA, .30, 1.05), (M, YB, .30, 1.78), (R, YS, .30, 1.78)): p = B.snap(np.array([(.95, y, z) for z in np.linspace(z0, z1, 3)])); g = normal(B.F, p); w = np.array([0, .004, 0]); X.add(np.vstack([p - w, p + w]) + np.vstack([g, g]) * .004, [(i, i + 1, 4 + i, 3 + i) for i in range(2)], 'trim', np.vstack([g, g]))
    for X, y0, y1, z0, z1 in ((M, YA + .02, YS - .02, .572, .632), (M, 1.965, 2.30, .610, .670), (R, 1.085, 2.235, .982, 1.022)): q = B.snap(np.array([(.95, y, z) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]), .008); X.add(q, [(0, 1, 2, 3)], 'trim', normal(B.F, q))
    mirror(B, M, False, 2); M.add([(0, -2.34, .225), (.65, -2.24, .225), (.86, -1.1, .215), (.86, 1.1, .215), (.74, 2.35, .24), (0, 2.43, .24)], [(0, 1, 2, 3, 4, 5)], 'under+', np.tile([0, 0, -1.], (6, 1))); housings(M, 5, '+')

def build(col, lod):
    import kit; from kit import Mesh
    fine = lod == 0; B = kit.Body(body if fine else plain, **DETAIL[lod]); E = lines(B); M, R, L_, W = Mesh(), Mesh(), Mesh(), Mesh()
    if lod == 2: far(B, M, R, L_, E)
    else:
        B.round = {id(E[n]): v for k, v in (ROUND if fine else {ARCHES: (.3, 13)}).items() for n in k.split()}
        d, t = ((.35, 9), (.8, 15))[lod]; B.add_flow(SIDE, -2.0, 2.3, .25, 1.84, t, d); fine and (fields(B), B.add_flow(SIDE, -1.90, -1.15, .55, 1.25, 7, .15)); shell(B, M, R, L_, E, lod); interior(B, M, E, fine); housings(M, 12 if fine else 8, '+')
    W.both(M); W.join(L_); W.join(R, mirror=True); n = W.tris()
    if lod < 2: film(W)
    if lod < 2: middle(B, W, fine)
    else:
        plates(B, W)
        for x, z, w_, h, m in ((-.125, .985, .17, .035, 'black'), (.40, .868, .36, .034, 'trim'), (0, 1.885, .22, .024, 'red_in'), (.68, .42, .16, .04, 'red_far'), (-.68, .42, .16, .04, 'red_far')): q = B.snap(np.array([(x + a * w_ / 2, 2.44, z + b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), .012); W.add(q, [(0, 1, 2, 3)], m, normal(B.F, q))
    w = wheel(lod)
    for x, y in ((1, -AX), (-1, -AX), (1, AX), (-1, AX)):
        T = np.diag([x, x, 1., 1.]); T[:3, 3] = x * TRACK, y, WZ; W.join(w, T)
        if fine: p = kit.squash(.217); W.add(p[0], p[1], 'tyre', p[2], np.tile([.30, .27], (len(p[0]), 1)), at=(x * TRACK, y, 0))
        o = kit.empty(f'wheelspot_{x}_{y}_{lod}', col, (x * TRACK, y, WZ)); o['wheel_radius'] = R_WHEEL      # for kit.stand on the test stage only, not in the glb
    print('van', lod, 'skin', n, 'wheel', w.tris(), 'all', W.tris(), W.count_by()); o = W.obj(f'van_body_{lod}', col); v = np.array([q.co for q in o.data.vertices]); print('SIZE', lod, v.min(0).round(3), v.max(0).round(3))
    kit.facing(col, .0025); bad = kit.loose(col, (.012, .08, .05)[lod]); assert not bad, bad
