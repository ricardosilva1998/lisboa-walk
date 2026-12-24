# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The monument as tables of measured sizes -> named closed meshes. Heights are metres above the foot of the marble base
(build.py adds the paving and apron height). +Y = north (theatre), the king faces south (-Y). Numbers and how sure: NOTES.md.
architecture() is what goes into part.glb; fine relief (arms, victories, garlands, letters ...) is made in relief.py and build.py."""
import numpy as np
from geo import *
import carve, solids

H_TOTAL = 27.5
# --- 1. marble base (grey-blue): walls between four corner piers that stand on the diagonals
MB = dict(wall=3.10, cap=0.10,                             # axis to the wall just under the cap slab; cap overhang
          pier_front=5.23, pier_half=0.605, pier_back=3.0,   # pier die: front face distance on the diagonal, half width (259, solved camera, C3: shaft +-0.605, plinth +-0.97, slab +-0.705)
          z_pl1=0.385, z_pl2=0.80, z_fil=0.733, z_cap=1.545, z_top=1.79, z_top2=1.82,      # z_top: upper edge of the slab's face; its top rises 3 cm from there to the foot of the limestone, on piers and walls (204: seen from 23 cm below it)
          pl=0.62, scurve=0.38, fillet=0.34,                # wall, measured out from the wall top: plinth, top of the S-curve course, the fillet the tall hollow sweep runs out to
          ppl1=0.367, pfront=.845, scourse=[(.330, .387), (.322, .42), (.302, .455), (.262, .490), (.205, .530), (.145, .575), (.095, .620), (.052, .670), (.022, .712), (.010, .733)])      # pier: plinth stands this far out; the one S-curved course between plinth and shaft, read off its left edge in 259. pfront: towards the front all this stands out less: plinth face at 5.54 (237: corner at 519.9 px; 259: midway between 5.48 and 5.60)
# --- 2. lower pedestal (limestone): square die whose corners disappear in the diagonal piers behind the women
LP = dict(A=2.25,                                           # axis to the die face (triangulated from 237 and 234: 2.05 to 2.3)
          z_foot2=2.25, z_foot3=2.60, z_die=3.555, z_corn=4.00, corn=0.25,      # joints of the foot, top of the panel, cornice: read in 204, 203 and 237 with their solved cameras, all three within 3 cm (C3)
          pier_front=3.27, pier_half=0.45, pier_back=1.9, z_pier=4.04,      # z_pier: top of the pier body, just above the cornice (204, 203, 237: 4.00 to 4.06; the scroll top on it reaches 4.57)
          rod_z0=2.69, rod_z1=3.515,
          seat_front=5.22, seat_half=0.605, seat_back=3.0, z_seat=1.975,
          roll_lo=(0.085, 0.107, 0.372), roll_up=(0.048, 0.290, 0.302), top_back=2.40)   # scroll top of the piers (281, 203): lower and upper roll (radius, axis height above the pier, offset to the side); how far everything runs back
# --- 3. upper pedestal: octagon, wide faces N E S W (2.68 wide), narrow faces on the diagonals (0.68 wide)
#    (C3) each wide face stands forward of the diagonals: step = how deep the upright notch beside it is, half = where it ends sideways, both growing a little with every moulding (237, 246)
UP = dict(a=1.83, b=2.24, half=1.36, step=0.10, grow=0.55, z_ledge=5.05, z_die1=6.50, z_egg=6.712, z_fr=6.865, z_top=7.22, corn=0.40,
          pil_w=0.40, pil_x=1.125, pil_out=0.05, cap_h=.250, panel_w=1.75, panel_h=1.05, panel_z=5.955, frame=0.10, plate=.040,      # (C3, 240 and 237) capital with its necking 0.25 of the pilaster's 1.38; the frame nearly touches the architrave and the pilasters; plate: how far the raised inscription plate stands out
          gable=0.275, gable_back=0.07)      # the recessed field of a gable stands this far out from the die face, its back edge this far
UP['bn'] = (UP['half'] + UP['a'] - UP['step']) / np.sqrt(2)      # axis to the diagonal faces
# --- 4. column, turned profile: (height above foot, radius). From the joint fit of the sky outlines of photos 219, 237, 217 (234 as first guess)
PLINTH = [(7.20, 1.95), (7.215, 1.91), (7.25, 1.83), (7.28, 1.77), (7.34, 1.65), (7.42, 1.555), (7.53, 1.49), (7.70, 1.452), (8.04, 1.44), (8.07, 1.42)]      # (C3) flares out at the foot in a hollow curve
TORUS = [(8.1815 - .1365 * float(np.cos(a)), 1.385 + .120 * float(np.sin(a)) ** .8) for a in np.linspace(0, np.pi, 9)]      # (C4) a full round roll: a flat arc read as a painted band (246)
FILLET = [(8.31, 1.40), (8.322, 1.425), (8.338, 1.425), (8.365, 1.388), (8.42, 1.297), (8.43, 1.27)]; SCOTIA = [(8.405, 1.317), (8.46, 1.245), (8.51, 1.178), (8.555, 1.132), (8.61, 1.104), (8.64, 1.100), (8.69, 1.100)]      # smooth fillet, then the hollow with the upright flutes
COL = [(8.67, 1.08), (8.678, 1.142), (8.70, 1.152), (8.828, 1.150), (8.842, 1.138), (8.905, 1.066), (8.912, 1.055), (8.950, 1.052), (8.985, 1.014), (9.602, 1.008),      # lip with the leaf string on its sloping top; band with garlands and wreaths
       (9.615, 1.060), (9.670, 1.062), (9.68, .962),                                                     # crisp ledge the victories stand on
       (11.99, .945), (12.01, .985), (12.085, .990), (12.095, .960),                                                                     # drum with the four victories (refitted in C2: 1.3 times taller), small fillet
       (12.41, .960), (12.418, .982), (12.442, .980), (12.48, .947), (12.525, .920), (12.54, .913), (12.585, .912)]       # core of the laurel ring, a fillet, the plain band the flutes run down to
VIC = dict(z0=9.68, z1=11.99, r0=.962, r1=.945); LEAF = dict(z0=12.10, z1=12.41, r=.965); BAND = dict(z0=8.985, z1=9.600, r=1.011); STRING = dict(z=(8.846, 8.902), r=(1.1345, 1.0735))
SHAFT = dict(z0=12.57, r0=0.909, z1=19.35, r1=0.812, flutes=24, depth=0.032, strip=.10, f1=19.245)      # strip: flat strip between two flutes, share of the pitch; f1: crown of the round arches
NECK = [(19.30, .80), (19.338, .812), (19.342, .838), (19.40, .842), (19.50, .820), (19.57, .808), (19.69, .808), (19.73, .832), (19.752, .872), (19.758, .888), (19.79, .894), (19.825, .891), (19.848, .868), (19.90, .860)]      # lip over the flutes, plain neck, hollow, crisp ring (237, 236)
# capital: sizes in ornament.CAP (read again from photos 237 and 236 in step C1b)
DRUM = [(21.90, .70), (21.96, .727), (22.02, .738), (22.09, .732), (22.118, .714), (22.122, .690), (22.165, .686), (22.172, .676), (22.684, .672),
        (22.686, .698), (22.715, .713), (22.750, .702), (22.758, .686), (22.80, .694), (22.850, .725), (22.885, .782), (22.910, .815), (22.910, .824), (22.880, .826),      # ring on the drum, deep hollow with a drip edge
        (22.880, .846), (22.972, .846), (22.978, .815), (22.994, .815), (22.998, .869), (23.086, .869), (23.11, .856), (23.18, .838), (23.24, .795), (23.28, .742), (23.30, .66)]      # (C3) lip of two flat steps, its top falling away to the dome (237, 288)
GLOBE = dict(zc=23.34, r=0.672, z0=23.28, top=23.93)      # bronze dome: part of a ball, clearly narrower than the stone roll (0.865)
KING = dict(feet=23.90, top=H_TOTAL)

def diag(k): t = np.radians(45 + 90 * k); return np.array([np.cos(t), np.sin(t)])
def box(x0, x1, y0, y1, z0, z1): return sweep((np.arange(4) * np.pi / 2, np.array([x1, y1, -x0, -y0], float)), [(0, z0), (0, z1)])

def wall_profile():
    """Marble wall between the piers, bottom to top (259): plain plinth, a shallow S-curve course (rounded above, hollow below), a small set-off, a narrow upright fillet,
    then one tall hollow sweep up to the cap slab."""
    m = MB; s0 = m['scurve']; mid = (m['pl'] - .02 + s0) / 2; zm = (m['z_pl1'] + .02 + m['z_fil']) / 2
    return [(m['pl'], 0), (m['pl'], m['z_pl1']), (m['pl'] - .02, m['z_pl1'] + .02)] + quarter(m['pl'] - .02, m['z_pl1'] + .02, mid, zm, 'z', 5) + quarter(mid, zm, s0, m['z_fil'], 'o', 5) \
        + [(m['fillet'], m['z_fil']), (m['fillet'], m['z_pl2'])] + quarter(m['fillet'], m['z_pl2'], 0, m['z_cap'] - .02, 'o', 9) + [(0, m['z_cap']), (m['cap'], m['z_cap']), (m['cap'], m['z_top'])]

def base():
    m = MB; out = []; wp = wall_profile(); rng = np.random.RandomState(3)
    core = [(o - .03, z) for o, z in wp]; core[0] = (core[0][0], -.02); core.append((-.42, m['z_top2']))
    out.append(('marble_core', 'marble', *sweep((*plan_oct(m['wall'], m['wall'] * np.sqrt(2) - .05)[:2], np.array([1., np.sqrt(2)] * 4)), core)))     # 3 cm behind the facing blocks, so the joints are real gaps; the cut corners stay just inside the crossing of the walls (further out the outline crossed itself: loose triangles in front of the cap slab)
    courses = [0, m['z_pl1'], m['z_fil'], m['z_cap'], m['z_top']]      # the same heights as on the piers; joints faint and upright, not a brick pattern (259)
    for k in range(4):
        js = [sorted(rng.uniform(-.5, .5) + np.arange(-3, 4) * rng.uniform(1.35, 1.9)) for i in range(4)]
        half = (m['pier_front'] - .20) * np.sqrt(2) - m['wall'] - .35
        out.append((f'marble_wall{k}', 'marble', *wall_blocks(m['wall'], 90 * k - 90, wp, courses, lambda i: js[i], half, gap=.003, jog=lambda i: (rng.uniform(-.004, .004), rng.uniform(-.004, .003) if i == 3 else 0.))))
    # pier (259): plinth, one S-curved course, plain die in one piece, cap slab; on its front a small dark plate just under the slab
    p1 = m['ppl1']; pier = [(p1, 0), (p1, m['z_pl1'] - .006), (p1 - .006, m['z_pl1'])] + m['scourse'] + [(0, m['z_fil'] + .002), (0, m['z_cap']), (m['cap'], m['z_cap']), (m['cap'], m['z_top']), (0, m['z_top2'])]
    for k in range(4):
        out.append((f'plate{k}', 'bronze', turn(box(m['pier_front'] - .01, m['pier_front'] + .008, -.085, .085, 1.440, 1.492)[0], 45 + 90 * k), box(0, 1, 0, 1, 0, 1)[1]))
        v, f = sweep(plan_box(m['pier_front'], m['pier_back'], m['pier_half'], 45 + 90 * k), pier); e = diag(k); out_ = np.where(v[:, 2] < m['z_fil'] + .01, np.maximum(v[:, :2] @ e - m['pier_front'], 0), 0); v[:, :2] -= (1 - m['pfront']) * out_[:, None] * e
        out.append((f'marble_pier{k}', 'marble', v, f))
    return out

def foot_profile():
    """Foot of the lower pedestal, bottom to top, read off its edge against the corner piers in 204 and 203 (solved cameras): plinth; two tall soft S-curved courses, rounded at the
    top and running out in a hollow; the foot of the panel, a plain band and a long hollow. One thin dark joint (a real groove) between the courses."""
    p = LP; z2, z3 = p['z_foot2'], p['z_foot3']
    return [(.430, MB['z_top'] - .02), (.430, 1.990), (.416, 1.998), (.372, 2.022), (.338, 2.058), (.315, 2.100), (.302, 2.150), (.293, 2.200), (.283, 2.232), (.268, z2 - .003), (.254, z2 - .002), (.254, z2 + .002)] \
        + [(.264, z2 + .003), (.258, 2.278), (.240, 2.300), (.206, 2.335), (.172, 2.378), (.146, 2.432), (.128, 2.500), (.118, 2.555), (.106, 2.584), (.092, z3 - .003), (.082, z3 - .002), (.082, z3 + .002)] \
        + [(.112, z3 + .003), (.112, 2.684), (.094, 2.694), (.068, 2.742), (.043, 2.805), (.021, 2.885), (.007, 2.985), (0, 3.100), (0, p['z_die'])]
def die_offset(z): o, h = np.array(foot_profile()).T; return np.interp(z, h, o)      # how far the wall stands out at height z (the coats of arms sit on it)

def bar(m): return [(a * m + i, a * m + i + 1, (a + 1) % 4 * m + i + 1, (a + 1) % 4 * m + i) for a in range(4) for i in range(m - 1)] + [(0, m, 2 * m, 3 * m), (4 * m - 1, 3 * m - 1, 2 * m - 1, m - 1)]      # closed faces of a bar with four rows of m points

A_ = lambda *x: np.array(x, float)
def outward_front(v, f, e):      # open pieces lying on a front: most of their area faces e
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])[:, :2].sum(0) @ np.asarray(e)[:2]; return [tuple(int(i) for i in t) for t in (f if n > 0 else f[:, ::-1])]

def lower():
    p = LP; zt = MB['z_top']; out = []; A = p['A']
    prof = foot_profile() + [(.018, 3.557), (.018, 3.650), (.034, 3.654)] + quarter(.034, 3.654, .100, 3.722, 'z', 4) + [(.132, 3.727), (.147, 3.742), (.151, 3.760), (.144, 3.777), (.125, 3.785)] \
        + [(.085, 3.786), (.085, 3.802), (.146, 3.803), (.146, 3.822)] + quarter(.146, 3.822, .230, 3.912, 'z', 5) + [(p['corn'], 3.914), (p['corn'], p['z_corn'])]      # (C3) flat band, small hollow, round moulding, sharp dark groove, hollow, face
    out.append(('lower_die', 'stone', *sweep(plan_oct(A, p['pier_front'] - .10, False), prof)))
    # between cornice and octagon (204, 203, 205), an octagon all the way down: plain course, tall hollow, joint, soft round roll, sloping face, sharp ledge. Offsets from the octagon's wide face
    u = UP; att = [(.480, p['z_corn'] - .02), (.480, 4.222), (.462, 4.232), (.410, 4.278), (.355, 4.345), (.310, 4.430), (.278, 4.520), (.262, 4.602), (.238, 4.604), (.238, 4.611), (.262, 4.613), (.270, 4.645), (.264, 4.690), (.243, 4.735), (.208, 4.768), (.165, 4.788), (.116, 4.825), (.084, 4.872), (.066, 4.925), (.062, 4.952), (.074, 4.954), (.074, 4.964)] \
        + quarter(.076, 4.965, .108, 5.000, 'z', 3) + [(.116, 5.002), (.116, 5.040), (.106, u['z_ledge'])]
    out.append(('attic', 'stone', *sweep(plan_oct(u['a'], (u['half'] + u['a']) / np.sqrt(2)), att)))
    for k in range(4):
        t = 45 + 90 * k; e = diag(k); n = np.array([-e[1], e[0]])
        out.append((f'seat{k}', 'stone', *sweep(plan_box(p['seat_front'], p['seat_back'], p['seat_half'], t), [(0, zt - .02), (0, p['z_seat'])])))
        rc, rw, rd = p['pier_front'] - .062, .040, .048; hw = p['pier_half']      # upright slot for the rod in each side face, near the front edge
        rings = [np.array([e * f_ + n * s_ for f_, s_ in [(p['pier_back'], -hw), (rc - rw, -hw), (rc - rw, d - hw), (rc + rw, d - hw), (rc + rw, -hw), (p['pier_front'], -hw), (p['pier_front'], hw), (rc + rw, hw), (rc + rw, hw - d), (rc - rw, hw - d), (rc - rw, hw), (p['pier_back'], hw)]]) for d in (0, 0, rd, rd, 0, 0)]
        out.append((f'cpier{k}', 'stone', *sweep_rings(rings, [zt, p['rod_z0'] - .008, p['rod_z0'] - .008, p['rod_z1'] + .008, p['rod_z1'] + .008, p['z_pier']])))
        # scroll top (281, 283 from the front, 203, 204 from the side): a barrel with a round top behind the woman's head whose sides sweep down and out in a hollow curve; the band
        # along its front edge ends below in a spiral; a second, smaller spiral stands above and inside it with a pointed leaf; both spirals run back as rolls to the stepped block
        zs, f0, hw = p['z_pier'], p['pier_front'], p['pier_half']; P3 = lambda f_, s_, z_: (*(e * f_ + n * s_), zs + z_); fb = p['top_back']
        half = [(.405, 0), (.335, .055), (.272, .150), (.232, .235), (.212, .30)]; arc = [(.212 * np.cos(a), .298 + .212 * np.sin(a)) for a in np.linspace(0, np.pi, 13)]
        line = half[:-1] + arc + [(-x, z) for x, z in half[:-1]][::-1]
        def slab(outline, f_a, f_b):      # upright slab across the diagonal, from f_a (front) back to f_b
            v, f = prism(outline, 0, 1); d = f_a + (f_b - f_a) * v[:, 1]; w_ = np.column_stack([e[0] * d + n[0] * v[:, 0], e[1] * d + n[1] * v[:, 0], zs + v[:, 2]]); return w_, outward(w_, f)
        out.append((f'pslab{k}', 'stone', *slab(line + [(-.405, -.05), (.405, -.05)], f0 - .02, fb)))
        band = [(.392, .008)] + half[1:-1] + arc + [(-x, z) for x, z in [(.392, .008)] + half[1:-1]][::-1]; L_ = np.array(band); T_ = np.gradient(L_, axis=0); N_ = np.column_stack([T_[:, 1], -T_[:, 0]]); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); m = len(band); inner = L_ - np.interp(L_[:, 1], [0, .2, .51], [.066, .056, .050])[:, None] * N_      # raised band along the front edge
        v = np.array([P3(f0 + d, *q) for d, ring_ in ((-.028, L_ + .002 * N_), (.022, L_ + .002 * N_), (.022, inner), (-.028, inner)) for q in ring_]); out.append((f'pband{k}', 'stone', v, outward(v, bar(m))))
        for s in (-1, 1):
            for nm, (r_, z_, off) in (('lo', p['roll_lo']), ('up', p['roll_up'])):
                out.append((f'roll{nm}{k}{s}', 'stone', *tube([P3(f0 + .004, s * off, z_), P3((f0 + fb) / 2, s * off, z_), P3(fb, s * off, z_)], r_, 14)))
                out.append((f'collar{nm}{k}{s}', 'stone', *tube([P3(fb + .10, s * off, z_), P3(fb + .06, s * off, z_)], r_ + .012, 12)))
            c = solids.Solids()      # front of the scroll (283, 264): each roll ends in a clean spiral with a button, a flat ribbon joins the upper to the lower one
            for r_, z_, off, way in ((*[p['roll_lo'][q] for q in (0, 1, 2)], 1), (*[p['roll_up'][q] for q in (0, 1, 2)], -1)):
                t = np.linspace(0, 1, 15); q = np.pi * (1.5 if way > 0 else .5) + way * t * 3.0 * np.pi; rr = r_ * (.86 - .56 * t); c.strip(np.column_stack([off + rr * np.cos(q), z_ + rr * np.sin(q)]), r_ * .13 * (1 - .35 * t), r_ * .20, -.002, 'ridge', 4, 15, n=1); c.dome(off, z_, r_ * .22, r_ * .22, r_ * .34, 0, nl=6)
            c.strip([(.256, .292), (.262, .215), (.286, .130), (.325, .050), (.366, .020)], A_(.012, .015, .017, .015, .010), .024, -.004, 'flat', 4, 8)
            cv, cf, _ = c.mesh(True); out.append((f'scroll{k}{s}', 'stone', np.array([P3(f0 + .004 + h_, s * x_, z_) for x_, z_, h_ in cv]), outward_front(np.array([P3(f0 + h_, s * x_, z_) for x_, z_, h_ in cv]), cf, e)))
            stem = [(.296, .336), (.274, .326), (.258, .290), (.253, .245), (.258, .190), (.274, .136), (.300, .092), (.340, .045), (.380, .030), (.372, .110), (.326, .118), (.300, .155), (.288, .200), (.286, .245), (.300, .262)]      # C-curve that joins the upper spiral to the lower one (264, 283)
            out.append((f'pstem{k}{s}', 'stone', *slab([(s * x, z) for x, z in stem], f0 + .012, f0 - .10)))
            out.append((f'pleaf{k}{s}', 'stone', *slab([(s * x, z) for x, z in [(.262, .165), (.228, .215), (.216, .300), (.222, .370), (.246, .450), (.262, .370), (.262, .300), (.262, .215)]], f0 + .016, f0 - .07)))
            # rod in the slot: seven short round-ended pieces one on the other (204, 203)
            c = e * rc + s * (hw - .016) * n; zr, rr = [], []
            for i in range(7): d_ = (p['rod_z1'] - p['rod_z0']) / 7; z0_ = p['rod_z0'] + d_ * i; zr += [z0_ + .003, z0_ + .014, z0_ + d_ - .014, z0_ + d_ - .003]; rr += [.022, .031, .031, .022]
            out.append((f'rod{k}{s}', 'stone', *tube([(*c, z) for z in zr], rr, 8)))
    return out

def pilaster(x, z0, z1, w, out_, flutes=7):
    """Fluted pilaster on the south wide face (turned for the others), 240: seven shallow flutes with round tops between narrow flat strips, a plain foot; roll, capital block and top slab."""
    u = UP; y0 = -u['a']; parts = []; zc = z1 - u['cap_h']; f1 = zc - .036; pitch = .86 * w / flutes; r = pitch * .41; H = .020; rings, zs = [], []
    for z, e_, d in [(z0 + .10, 1., 0.), (z0 + .10, 1., 1.), (f1 - H, 1., 1.), (f1 - H * .35, .75, 1.), (f1, .30, 0.), (zc, .30, 0.)]:      # e_: width of the flute, d: 1 where it is cut
        sec = [(-w / 2, 0)] + [((i - (flutes - 1) / 2) * pitch + r * e_ * q, -.013 * d * (abs(q) < 1)) for i in range(flutes) for q in (-1, -.55, .55, 1)] + [(w / 2, 0), (w / 2, -out_ - .02), (-w / 2, -out_ - .02)]; rings.append(np.array([(x + a, y0 - out_ - b) for a, b in sec])[::-1]); zs.append(z)
    parts.append(sweep_rings(rings, zs))
    parts.append(box(x - w / 2 - .02, x + w / 2 + .02, y0 - out_ - .02, y0, z0, z0 + .10))
    for q, h0, h1 in ((.010, 0, .008), (.022, .008, .030), (.012, .030, .037)): parts.append(box(x - w / 2 - q, x + w / 2 + q, y0 - out_ - q, y0, zc + h0, zc + h1))      # necking: a roll between two fillets
    parts.append(box(x - w / 2 + .012, x + w / 2 - .012, y0 - out_ - .004, y0, zc + .03, z1 - .03)); parts.append(box(x - w / 2 - .052, x + w / 2 + .052, y0 - out_ - .058, y0, z1 - .031, z1))      # ground of the carved capital (relief.pilaster_cap), top slab
    parts[0] = (parts[0][0], outward(*parts[0])); return join(parts)

def oct_ring(o):
    """Outline of the octagon grown by o: sixteen corners, each wide face standing forward of the diagonals with a short return beside it."""
    u = UP; x1 = u['half'] + (1 - u['grow'] * .6) * o; y0 = u['a'] + o; y1 = (u['bn'] + o) * np.sqrt(2) - x1; assert .02 < y0 - y1 < .3
    return np.vstack([turn(np.array([(-x1, -y1, 0), (-x1, -y0, 0), (x1, -y0, 0), (x1, -y1, 0)]), 90 * k)[:, :2] for k in range(4)])
def oct_face(o): r = oct_ring(o); return 2 * r[2, 0], float(np.linalg.norm(r[4] - r[3]))      # length of a wide and of a narrow face at offset o

def upper():
    u = UP; c = u['corn']; zt, zf = u['z_top'], u['z_fr']; out = []
    prof = [(.06, u['z_ledge'] - .03), (.06, u['z_ledge'] + .07)] + quarter(.06, u['z_ledge'] + .07, 0, u['z_ledge'] + .12, 'o', 3) \
        + [(0, u['z_die1']), (.04, u['z_die1']), (.04, 6.608), (.028, 6.610), (.028, 6.617), (.054, 6.619), (.054, 6.780), (.080, 6.782), (.080, 6.800), (.122, 6.802), (.122, 6.853), (.106, 6.855), (.106, zf), (.206, zf + .10), (.216, zf + .101), (.216, zf + .112)] \
        + quarter(.216, zf + .112, .335, 7.066, 'z', 4) + [(.335, 7.072), (.372, 7.073), (.372, 7.142), (.330, 7.144), (.330, 7.157), (c, 7.158), (c, zt), (.30, zt + .006), (-.06, zt + .07)]      # two bands with a line between, egg band, lip, palmette band, deep hollow, and the cornice: two thin steps with a dark line between them
    out.append(('upper', 'stone', *sweep_rings([oct_ring(o) for o, _ in prof], [z for _, z in prof])))
    pv, pf = pilaster(-u['pil_x'], u['z_ledge'] + .07, u['z_die1'], u['pil_w'], u['pil_out']); qv, qf = pilaster(u['pil_x'], u['z_ledge'] + .07, u['z_die1'], u['pil_w'], u['pil_out'])
    fw, fh, fz, fb = u['panel_w'], u['panel_h'], u['panel_z'], u['frame']; y0 = -u['a']; pw_, ph_ = fw / 2 - fb - .056, fh / 2 - fb - .056
    def slope(hx, hz, d0, w_, d1):      # low pyramid stump: d0 proud at its edge, d1 after w_
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; v = np.array([(a * hx, y0, fz + b * hz) for a, b in q] + [(a * hx, y0 - d0, fz + b * hz) for a, b in q] + [(a * (hx - w_), y0 - d1, fz + b * (hz - w_)) for a, b in q]); f = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)] + [(3, 2, 1, 0), (8, 9, 10, 11)]; return v, outward(v, f)
    frame = join([box(-fw / 2, fw / 2, y0 - .03, y0, fz + fh / 2 - fb, fz + fh / 2), box(-fw / 2, fw / 2, y0 - .03, y0, fz - fh / 2, fz - fh / 2 + fb),
                  box(-fw / 2, -fw / 2 + fb, y0 - .03, y0, fz - fh / 2 + fb, fz + fh / 2 - fb), box(fw / 2 - fb, fw / 2, y0 - .03, y0, fz - fh / 2 + fb, fz + fh / 2 - fb),
                  slope(fw / 2 - fb, fh / 2 - fb, .010, .028, .034), box(-pw_, pw_, y0 - u['plate'], y0, fz - ph_, fz + ph_)])      # raised band (the braid goes on it); inside it a bevel that rises to a flat strip, and on that the inscription plate, one fine step higher (240)
    nw = oct_face(0)[1]
    def ring_(w0, h0, w1, h1, d):      # frame between an inner and an outer rectangle, d proud of the narrow face
        y1 = -u['bn']; return [box(-w1 / 2, w1 / 2, y1 - d, y1, pz + h0 / 2, pz + h1 / 2), box(-w1 / 2, w1 / 2, y1 - d, y1, pz - h1 / 2, pz - h0 / 2), box(-w1 / 2, -w0 / 2, y1 - d, y1, pz - h0 / 2, pz + h0 / 2), box(w0 / 2, w1 / 2, y1 - d, y1, pz - h0 / 2, pz + h0 / 2)]
    pz = (u['z_ledge'] + .12 + u['z_die1']) / 2; H1 = u['z_die1'] - u['z_ledge'] - .13; pw, ph = nw - .26, H1 - .34
    sunk = join(ring_(pw + .06, ph + .06, nw - .01, H1, .012) + ring_(pw + .02, ph + .02, pw + .06, ph + .06, .008) + ring_(pw - .03, ph - .03, pw + .02, ph + .02, .004))      # sunk panel in three fine steps of 4 mm (240, 264)
    for k in range(4):
        t = 90 * k
        out += [(f'pilaster{k}a', 'stone', turn(pv, t), pf), (f'pilaster{k}b', 'stone', turn(qv, t), qf), (f'frame{k}', 'stone', turn(frame[0], t), frame[1]), (f'npanel{k}', 'stone', turn(sunk[0], t + 45), sunk[1])]
        # gable (246, 204, 237): slab 20 cm thick standing on the cornice; its front is carved (carve.gable_tile, laid on in build.step_relief). Behind it a half-barrel of nearly the same
        # outline runs back to the plinth of the column (237 shows it from the side, on the middle of the face); at mid-slope a round roll with a ball on its end lies on each flank, a pointed leaf beside it
        yf, yb = -(u['a'] + u['gable']), -(u['a'] + u['gable_back']); E_ = carve.GABLE_END; H_ = solids.FAN_X; xs = np.unique(np.concatenate([np.linspace(0, .30, 9), np.linspace(.30, .96, 13), H_ + np.array([-.165, -.154, -.146, -.120, -.084, -.044, -.016, 0, .016, .044, .084, .120, .146, .154, .165]), np.linspace(1.35, E_, 6)])); xs = np.concatenate([-xs[:0:-1], xs])
        v, f = prism([(-E_, -.01)] + [(x, float(z)) for x, z in zip(xs, solids.gable_z(xs))] + [(E_, -.01)], yf, yb); v[:, 2] += zt; out.append((f'gable{k}', 'stone', turn(v, t), f))
        xs = np.concatenate([np.linspace(-.80, -.30, 9)[:-1], np.linspace(-.30, .30, 13), np.linspace(.30, .80, 9)[1:]]); v, f = prism([(-.80, -.01)] + [(x, float(z) - .015) for x, z in zip(xs, np.interp(np.abs(xs), *carve.GABLE.T))] + [(.80, -.01)], yb - .01, -1.25); v[:, 2] += zt; out.append((f'barrel{k}', 'stone', turn(v, t), f))
        for s in (-1, 1):
            xr, zr, r_ = carve.ROLL; ys = [-.108, -.098, -.078, -.054, -.050, -.046, yb - yf + .03, yb - yf + .034]; rs = [.008, .024, .033, .028, .052, r_, r_, .030]
            v, f = tube([(s * xr, yf + y, zt + zr) for y in ys], rs, 11); out.append((f'groll{k}{s}', 'stone', turn(v, t), outward(v, f)))
            v, f = prism([(s * x, z) for x, z in ((.335, .40), (.358, .455), (.396, .522), (.402, .455), (.420, .400), (.445, .345), (.42, .26), (.35, .33))], yf - .030, yf + .09); v[:, 2] += zt; out.append((f'gleaf{k}{s}', 'stone', turn(v, t), f))
    return out

def split(n, xs):
    """Angles of n equal parts of the circle, each with its own points at the places xs (share of the part, 0..1)."""
    return ((np.arange(n)[:, None] + np.asarray(xs)) * 2 * np.pi / n).ravel()
def turned(prof, th, dr=None):
    """Turned body from [(z, r)], corner points at the angles th; dr(share-of-part function's angles, z) is added to the radius."""
    R = [r + (dr(th, z) if dr else 0) for z, r in prof]; return sweep_rings([np.column_stack([r * np.cos(th), r * np.sin(th)]) for r in R], [z for z, _ in prof])

def column():
    out = [('col_plinth', 'stone', *turned(PLINTH, split(64, [0])))]
    th = split(60, [0, .05, .95]); x = np.tile([1., 0, 0], 60)      # big roll at the column foot (237, 246): cut by 60 narrow upright grooves into slightly swollen pieces
    out.append(('col_foot', 'stone', *turned(TORUS, th, lambda th, z: -.030 * x * np.clip(min(z - 8.045, 8.318 - z) / .03, 0, 1))))
    th = split(60, [0, .20, .5, .80]); side, cen = (np.tile(q, 60) for q in ([0, 1, 0, 1], [0, 0, 1, 0]))      # the hollow above it with 60 short flutes, round at the top, running out at the foot
    def fl(th, z): d = np.clip((z - 8.41) / .10, 0, 1); return -.020 * d * (cen * (z < 8.64) + side * (z < 8.61))
    out.append(('col_fillet', 'stone', *turned(FILLET, split(64, [0])))); out.append(('col_flutes', 'stone', *turned(SCOTIA, th, fl)))
    out.append(('col_drums', 'stone', *turned(COL, split(64, [0]))))
    # shaft: 24 wide shallow hollows with a thin flat strip between them; the edges of a hollow close in a clean half-round arch at the top, below they run straight down to the plain band
    s = SHAFT; nf = s['flutes']; pitch = 2 * np.pi / nf; W = (1 - s['strip']) / 2; H = W * pitch * s['r1']; T = np.cos(np.pi * np.arange(7) / 6)[::-1]; rings, zs = [], []
    for z, e in [(s['z0'], 1.), (s['f1'] - H, 1.)] + [(s['f1'] - H + H * np.sin(a), max(np.cos(a), .02)) for a in np.radians([18, 36, 52, 66, 78, 87])] + [(s['f1'] + .004, 0.), (s['z1'], 0.)]:
        r = np.interp(z, [s['z0'], s['z1']], [s['r0'], s['r1']]); w = W * max(e, .02); th = split(nf, np.concatenate([[0], .5 + w * T])); R = r - s['depth'] * np.tile(np.concatenate([[0], np.clip(1 - T * T, 0, 1) ** .75 * e]), nf); rings.append(np.column_stack([R * np.cos(th), R * np.sin(th)])); zs.append(z)
    out.append(('shaft', 'stone', *sweep_rings(rings, zs)))
    out.append(('neck', 'stone', *turned(NECK, split(56, [0]))))
    # the capital (19.88 to 21.84) is sculpted in ornament.capital(); the foot ring of the drum on the abacus comes with it
    out.append(('drum', 'stone', *turned(DRUM, split(56, [0]))))
    g = GLOBE; zs = np.linspace(g['z0'], g['top'], 9); prof = [(np.sqrt(max(g['r'] ** 2 - (z - g['zc']) ** 2, 1e-4)), z) for z in zs]
    out.append(('globe', 'bronze', *sweep(plan_round(0, 40), prof)))
    return out

def architecture(): return base() + lower() + upper() + column()      # the bronze wreath is sculpted: ornament.wreath()

def woman(k):
    """Stand-in mass of a seated woman on diagonal k (0 = NE, 1 = NW, 2 = SW, 3 = SE): back against the corner pier, knees and feet out to the block edge.
    Free space for step D: from the pier front (3.27 on the diagonal) to the block front (5.10), 1.24 wide, seat at 2.05, head top level with the rolls (4.35)."""
    t = 45 + 90 * k; z = LP['z_seat']; f0 = LP['pier_front']
    blobs = [((f0 + .30, 0, z + 1.22), (.33, .46, .74)),     # trunk leaning on the pier
             ((f0 + .28, 0, z + 2.04), (.22, .21, .27)),     # head, top at about 4.35
             ((f0 + .90, 0, z + .74), (.74, .54, .38)),      # lap and thighs
             ((f0 + 1.48, 0, z + .40), (.33, .52, .46)),     # shins and feet under the mantle, out to the block edge
             ((f0 + .28, 0, z + .36), (.50, .56, .40))]      # mantle heaped on the seat
    return [(f'woman{k}_{i}', 'stone', turn(ellipsoid(c, r, 12, 8)[0], t), ellipsoid(c, r, 12, 8)[1]) for i, (c, r) in enumerate(blobs)]

def king():
    z = KING['feet']; h = KING['top'] - z; s = h / 3.66
    blobs = [((-.17, .0, z + .95 * s), (.20, .22, .98 * s)), ((.17, -.04, z + .95 * s), (.20, .22, .98 * s)),     # legs in boots
             ((0, .02, z + 2.42 * s), (.46, .34, .78 * s)),                                                         # coat and chest
             ((0, -.03, z + 3.40 * s), (.19, .21, .27 * s)),                                                        # head
             ((-.52, -.05, z + 2.25 * s), (.15, .17, .62 * s)), ((.50, .0, z + 2.3 * s), (.15, .17, .60 * s)),    # arms (his right is at -X as he faces south)
             ((-.60, -.22, z + 1.52 * s), (.12, .22, .38 * s)),                                                     # charter scroll in the right hand
             ((.22, .30, z + 1.75 * s), (.46, .22, 1.62 * s))]                                                      # cloak down the back from the left shoulder
    return [(f'king_{i}', 'bronze', *ellipsoid(c, r, 12, 8)) for i, (c, r) in enumerate(blobs)]

def standins(): return sum([woman(k) for k in range(4)], []) + king()
def everything(): return architecture() + standins()

def groups(bodies):
    """Triangle count per group of bodies (name up to the first digit or underscore)."""
    import re; out = {}
    for n, _, v, f in bodies: g = re.match(r'[a-z]+', n).group(0); out[g] = out.get(g, 0) + tri_count(f)
    return out

if __name__ == '__main__':
    P = everything(); v, f = join([(a, b) for _, _, a, b in P]); print(len(P), 'bodies', len(v), 'verts', tri_count(f), 'triangles', 'z', v[:, 2].min(), v[:, 2].max())
    print(groups(architecture()))
