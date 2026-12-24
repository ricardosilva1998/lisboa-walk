# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tourist tuk-tuk, 3.95 x 1.52 x 2.06 m, wheelbase 3.10, six seats and driver. Origin under the middle of the wheelbase, front to -Y."""
import numpy as np
from surf import *

FY, RY, RF, RR, SINK = -1.55, 1.55, .292, .282, .007
LODS = 3; HALF = .71                    # half width of the rear body
SWAP = {1: dict(strip='polished', film=None, lens=None, vinyl='glass', checker='trim', lamp_head='bulb', lamp_indicator='amber', lamp_tail='red_in')}; SWAP[2] = dict(strip='polished', glass='glass_far+', vinyl='glass')
def cloth(part, u, v):
    """Place in the shared cloth picture (tex.py tuk_cloth). u, v: canvas in metres, seat and leather 0 to 1"""
    if part == 'canvas': return np.stack([(u + 1.4) / 3.6, .5 + np.clip(v, .01, 1.39) / 2.8], -1)
    return np.stack([(.5 if part == 'leather' else 0) + np.clip(u, .01, .99) / 2, np.clip(v, .01, .99) / 2], -1)

# ---------- front cowl: leg shield, nose and windscreen frame as one smooth body
cfront = Curve([(.38, -1.335), (.50, -1.375), (.70, -1.415), (.90, -1.450), (1.05, -1.462), (1.13, -1.445), (1.20, -1.40), (1.35, -1.285), (1.50, -1.172), (1.66, -1.050), (1.75, -.985)], .03)
crear = Curve([(.38, -1.20), (1.05, -1.20), (1.17, -1.20), (1.35, -1.105), (1.50, -1.005), (1.66, -.895), (1.75, -.83)], .03)
cwide = Curve([(.38, .425), (.60, .465), (.85, .495), (1.05, .505), (1.17, .495), (1.40, .465), (1.66, .435), (1.75, .425)], .05)
def body(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; k = x / .45
    f = cfront(z) + .10 * k ** 2.4 - .030 * bump(x / .13) * bump((z - .96) / .17) - y
    return rmax(rmax(rmax(f, y - crear(z), .02), x - cwide(z), .085), z - 1.70 - .02 * (1 - k ** 2), .03)

def cowl(M, B, fine):
    from kit import rbox, sweep, tube
    SF, e = View((.55, -.80, .22)), B.edge
    E = dict(foot=e(None, [(0, -1.338, .388), (.22, -1.328, .388), (.36, -1.28, .388), (.420, -1.207, .392)]), back=e(SIDE, [(-1.207, .392), (-1.222, .47), (-1.262, .70), (-1.292, .95), (-1.300, 1.10), (-1.262, 1.20), (-1.16, 1.34), (-1.05, 1.485), (-.955, 1.625)]),
             top=e(None, [(0, -1.04, 1.662), (.20, -1.03, 1.662), (.34, -1.00, 1.655), (.44, -.955, 1.625)]), win=e(FRONT, [(0, 1.245), (.36, 1.255), (.405, 1.30), (.372, 1.585), (.335, 1.617), (0, 1.622)], r=.03, poly=True))
    sm_ = lambda a, b: (lambda p: p * (0, 1, 1))(e(FRONT, [(0, a[2]), (0, b[2])])); E['s1'] = sm_(E['foot'][0], E['win'][0]); E['s2'] = sm_(E['win'][-1], E['top'][0]); E['sw'] = sm_(E['win'][0], E['win'][-1])
    J = lambda s: B.loop(*[E[n] for n in s.split()])
    B.panel(M, 'pink', SF, J('foot back top s2 win s1'), uvmap=uvpink, depth=.02, wall='black+'); W = J('win sw'); B.panel(M, 'glass', FRONT, W, off=-.006, turn=False, gap=.002, deg=6); B.seal(M, 'rubber+', W, FRONT, [(-.012, -.002), (-.009, .005), (.010, .006), (.017, .002), (.020, -.008)] if fine else [(-.013, .007), (.020, -.006)])      # +: also seen from the driver's seat
    if fine: P, t = B.fill(B.ring(B.orient(W, FRONT), .018), FRONT, off=-.005, tol=.004, deg=12); M.add(P, t, 'film', normal(B.F, P))
    k = E['back'][np.argsort(E['back'][:, 2])]; k = k[(k[:, 2] < 1.13) & (k[:, 2] > .46)]; k = np.vstack([k[0] + (k[0] - k[6]) * (k[0, 2] - .347) / (k[6, 2] - k[0, 2]), k[:: 12 if fine else 20], k[-1]])      # leg shield strip of brushed steel, follows the edge of the cowl; slightly bowed and not quite flat, so it mirrors road and sky
    a = np.array([0, .12, .5, .88, 1.] if fine else [0, .5, 1.]); q = k[:, None] + np.stack([.003 + .007 * (1 - (2 * a - 1) ** 2) + 0 * k[:, 2:], -.004 + .129 * a + 0 * k[:, 2:], 0 * a + 0 * k[:, 2:]], -1); q[..., 0] += .004 * np.sin(k[:, 2:] * 22); sheet(q, 'strip', M, .006, uv=np.stack([a + 0 * k[:, 2:], 0 * a + (k[:, 2:] - .30) / .9], -1))
    if fine:
        V = B.loop(e(FRONT, [(0, .56), (.15, .565), (.175, .60), (.165, .70), (.13, .725), (0, .73)], r=.02, poly=True), sm_((0, 0, .56), (0, 0, .73))); P, tr = B.fill(B.snap(V, .003), FRONT, off=.003, tol=.004, deg=12); M.add(P, tr, 'black', normal(B.F, P))
        for z in (.595, .62, .645, .67, .695): p = B.snap(np.array([(0, -1.42, z), (.07, -1.42, z), (.145, -1.41, z)]), .003); M.add(*sweep(p, [(-.006, 0), (-.004, .006), (.004, .003), (.006, 0)], (0, -1, 0))[:2], 'trim')
        k = E['back'] ; k = thin(k + normal(B.F, k) * .001, .002, .2); M.put(tube(k, .007, 5), 'rubber')
        for x, y, z in ((.47, -1.27, 1.12), (.48, -1.27, .78), (.44, -1.25, .50), (.30, -1.02, 1.64)): q = B.snap(np.array([[x, y, z]])); M.put(rbox((.012, .012, .012), .005, q[0]), 'steel')
    d = -.016 if fine else -.022; P, t = B.fill(B.orient(B.snap(J('foot back top s2 win s1'), d), SF), SF, off=d, tol=.015, deg=35); M.add(P, t, 'trim', normal(B.F, P), flip=True)

def uvpink(p, n): return np.stack([p[:, 1] * .5 + p[:, 0] * .37, p[:, 2] / 1.8], -1)      # v is the height above the road: dirt sits low

def sheet(P, mat, M, t=.004, inner=None, uv=None):
    """Curved plate from a grid of points [i, j, 3]: both faces and the rim"""
    from kit import quads, unit
    a, b = P.shape[:2]; du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); n = unit(np.cross(du, dv)); Q = P - n * t; F = [t_ for q in quads(a, b) for t_ in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))];      # triangles, so both faces fold along the same diagonal
    uv = None if uv is None else uv.reshape(-1, 2)
    M.add(P.reshape(-1, 3), F, mat, n.reshape(-1, 3), uv); M.add(Q.reshape(-1, 3), [q[::-1] for q in F], inner or mat, -n.reshape(-1, 3), uv)
    rim = [(i, 0) for i in range(a)] + [(a - 1, j) for j in range(1, b)] + [(i, b - 1) for i in range(a - 2, -1, -1)] + [(0, j) for j in range(b - 2, 0, -1)]; k = len(rim); r = np.array([P[i] for i in rim]); s = np.array([Q[i] for i in rim])
    M.add(np.vstack([r, s]), [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], mat)

def tub(M, fine):
    """White box over the rear axle (right half), arch lips, black skirt, lamps, bumper"""
    from kit import rbox, tube, sweep, lathe
    z0, z1, ye, yf, r = .505, .955, 2.045, 1.285, .07; arch = lambda y: np.where(np.abs(y - RY) < .325, .285 + np.sqrt(np.maximum(.325 ** 2 - (y - RY) ** 2, 0)), 0)
    ys = np.unique(np.r_[np.linspace(yf, ye - r, 5), RY + .325 * np.cos(np.linspace(.72, np.pi - .72, 11 if fine else 6))]); w = np.linspace(0, np.pi / 2, 5 if fine else 3)[1:]
    path = np.r_[np.c_[np.full(len(ys), HALF), ys], np.c_[HALF - r + r * np.cos(w), ye - r + r * np.sin(w)], [[0, ye]]]; lo = np.where(path[:, 0] > HALF - 1e-6, np.maximum(z0, arch(path[:, 1])), z0)
    side = path[:, 1] < ye - r + .02; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    P = np.stack([np.c_[path, lo], np.c_[path, np.full(len(path), z1)]], 1)
    i = int(np.nonzero(~side)[0][0]); sheet(P[:i + 1], 'white', M, .02, 'trim', np.stack([s[:i + 1, None] / s[i] + 0 * P[:i + 1, :, 2], (P[:i + 1, :, 2] - z0) / .94 + .005], -1)); sheet(P[i:], 'white', M, .02, 'trim', np.stack([.5 - P[i:, :, 0] / 1.5, .505 + (P[i:, :, 2] - z0) / .94], -1))
    M.add(*sweep([(HALF - .01, yf, z1), (HALF - .01, ye - r, z1), (HALF - .03, ye - .03, z1), (HALF - r, ye - .01, z1), (0, ye - .01, z1)], [(-.014, -.012), (.014, -.012), (.014, .004), (.008, .008), (-.008, .008), (-.014, .004)])[:2], 'steel')
    M.put(rbox((HALF, .02, .56), .004, (HALF / 2, yf + .01, .67)), 'black')
    a = np.linspace(-.20, np.pi + .02, 13 if fine else 7); M.add(*arch_lip(np.c_[np.full(len(a), HALF + .002), RY - .318 * np.cos(a), .285 + .318 * np.sin(a)], a, fine), 'gloss')
    for v in (((HALF - .01, 1.965, .44), (.02, .14, .14)), ((.35, 2.03, .44), (.70, .02, .14))): M.put(rbox(v[1], .004, v[0]), 'black')
    M.add(*rbox((.006, .075, .030), .002, (HALF + .003, 1.945, .585))[:2], 'red_far')
    for z, m, l in ((.835, 'red_in', 'lamp_tail'), (.700, 'lamp_indicator', 'lamp_indicator')):
        x = .575; M.add(*rbox((.125, .03, .125), .012, (x, ye + .012, z))[:2], 'trim'); M.add(*rbox((.105, .014, .105), .006, (x, ye + .026, z))[:2], m)
        for i in range(4):
            for j in range(4 if fine else 0): v, f, _ = lathe([(0, .0035), (.0095, 0)], 5, axis=1); M.add(v, f, l, at=(x - .036 + .024 * i, ye + .0331, z - .036 + .024 * j))
    p = spline([(0, 2.115, .355), (.10, 2.12, .36), (.19, 2.135, .42), (.27, 2.14, .475), (.40, 2.14, .485), (.60, 2.135, .485), (.68, 2.10, .485), (.695, 2.04, .485)], 2 if fine else 1); M.add(*tube(p, .019, 6 if fine else 4)[:2], 'chrome'); q = p[p[:, 0] > .235] - [0, 0, .085]; M.add(*tube(q, .016, 6 if fine else 4)[:2], 'chrome')
    for x in (.36, .60): M.put(tube([(x, 2.14, .485), (x, 2.14, .40)], .010, 6), 'chrome')
    M.put(rbox((.20, .008, .49), .002, (.56, 1.90, .375)), 'rubber')

def arch_lip(c, a, fine):
    """Moulded wheel-arch lip: section carried round the arch, (outwards along X, away from the axle)"""
    from kit import quads, unit
    S = np.array([(-.06, .0), (-.055, .040), (.012, .036), (.030, .024), (.036, .004), (.030, -.008)] if fine else [(-.06, .02), (.012, .036), (.034, .0)]); rad = np.stack([0 * a, -np.cos(a), np.sin(a)], -1)
    V = (c[:, None] + np.array([1., 0, 0]) * S[None, :, :1] + rad[:, None] * S[None, :, 1:]).reshape(-1, 3); return V, [q[::-1] for q in quads(len(a), len(S), 2)]

def chassis(M, fine):
    """Right half: floors, black boxes, aluminium edge, side guard, posts, rails, seats"""
    from kit import rbox, tube, sweep, strap, pillow, prism, unit
    bx = lambda m, size, at, r=.004: M.put(rbox(size, r, at), m)
    def deck(p):      # chequer plate on top, plain black edges: seen from the side the picture would be drawn out into streaks
        v, f, n = p; up = [n[list(q), 2].min() > .9 for q in f]; M.add(v, [q for q, u in zip(f, up) if u], 'checker', n, v[:, :2] * (1, 2)); M.add(v, [q for q, u in zip(f, up) if not u], 'black', n)
    fl = np.array([(.66, 1.29), (.66, .12), (.56, -.10), (.50, -.60), (.47, -1.30), (0, -1.30), (0, 1.29)]); deck(prism(fl, .300, .345, .004))
    bx('black', (.66, .93, .19), (.33, .80, .435)); deck(rbox((.64, .93, .012), 0, (.32, .80, .536))); bx('black', (.40, .46, .19), (.20, .02, .44)); 
    for y in (.44, .47): M.put(tube([(.660, y, .455), (.666, y, .455)], .009, 7), 'steel')
    for y, z in ((-.10, .43), (-.05, .455), (0, .43), (-.02, .47)) if fine else (): M.put(tube([(.40, y, z), (.406, y, z)], .010, 7), 'steel')
    p = spline([(.668, 1.285, .53), (.668, 1.25, .44), (.668, 1.20, .355), (.668, 1.13, .325), (.668, .80, .318), (.668, .30, .312)], 3 if fine else 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; v, f, _ = sweep(p, [(-.028, 0), (.028, 0), (.028, .006), (-.028, .006)], up=(1, 0, 0)); M.add(v, f, 'checker' if fine else 'steel', uv=np.stack([.9 + v[:, 2] * 0 + np.tile([-.028, .028, .028, -.028], len(p)), np.repeat(l, 4) * 2], -1))
    fairing(M, fine)
    # posts of the canopy, rails
    for y in (1.955, 1.640): bx('gloss', (.035, .080, .92), (.665, y, 1.385)); 
    bx('gloss', (.665, .035, .05), (.3325, 1.955, 1.80))
    r = lambda p, w=.011, m='chrome', c=False: M.put(tube(p, w, 4 if fine else 3, closed=c), m)
    for z in (1.005, 1.055): r(spline([(.665, 1.93, z), (.672, 1.60, z), (.672, 1.36, z), (.665, 1.295, z - .03 if z < 1.04 else z - .04)], 3), .009)
    r(spline([(.665, 1.295, 1.012), (.662, 1.280, .99), (.665, 1.30, .975)], 3), .009)
    a = np.linspace(0, 2 * np.pi, 16, endpoint=False); r(np.stack([np.full(16, .645), .095 + .150 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .55, 1.035 + .052 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .55], -1), .009, c=True)
    for y in (0, .19): r([(.645, y, .985), (.645, y, .93)], .008)
    # seats: a pair in each row
    for y, z in ((.93, .86), (1.72, .88)): seat(M, .335, y, z, .56, 0 if fine else 1)
    for y in (.60,): bx('black', (.36, .30, .25), (.335, y, .65), .02); bx('black', (.50, .50, .03), (.335, y, .785)); 
    bx('black', (.60, .30, .30), (.33, 1.48, .67)); 
    if fine: [M.put(tube(spline([(.585, y + .05, z + .190), (.64, y + .0, z + .240), (.645, y - .12, z + .275), (.64, y - .34, z + .30)], 2), np.interp(np.arange(7), [0, 2, 6], [.021, .019, .012]), 5), 'black') for y, z in ((.93, .86), (1.72, .88))]

def fairing(M, fine):
    """Moulded fairing behind the driver's seat: one bent sheet with a rolled top and returned edges, bolted to floor and seat box"""
    from kit import quads, lathe, rbox, unit
    Z = [.255, .42, .60, .80, .93]; back, fore, side = Curve(list(zip(Z, (.340, .288, .246, .224, .220))), .05), Curve(list(zip(Z, (.075, -.030, -.092, -.086, -.064))), .05), Curve(list(zip(Z, (.712, .706, .702, .694, .684))), .05)
    zs = np.r_[.262, .255, .262, np.linspace(.30, .895, 7 if fine else 4), .918, .930, .932]; sh = np.r_[.018, .006, 0, np.zeros(7 if fine else 4), .004, .014, .030]; r = .045; a = np.radians([90, 60, 30, 0] if fine else [90, 0]); R = []
    for z, s in zip(zs, sh):
        x, b, f = side(z) - s, back(z) - s, fore(z) + s; q = [(x - .050, b - .004), (x - .018, b), (x - .005, b - .006), (x, b - .022), (x, (b + f) / 2), (x + .004, f + r + .055), (x + .001, f + r + .030)]
        q += [(x - r + r * np.sin(w), f + r - r * np.cos(w)) for w in a[1:-1] if fine] + [(x - r, f), (x - .110, f + .012), (.560, f + .030)]; R.append([(*p, z) for p in q])
    P = np.array(R, float); n, m = P.shape[:2]; V = P.reshape(-1, 3); F = quads(n, m); N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))).reshape(-1, 3); N = N * np.sign((N * (V - [.60, .09, .6])).sum(1).mean()); M.add(V, F, 'pink', N, uvpink(V, None)); a, b = [*range(0, n - 1, 2), n - 1] if fine else [0, 3, 4, 5, 6, 9], [*range(0, m - 1, 2), m - 1]; o = [i * m + j for i in a for j in b]; M.add((V - N * .005)[o], quads(len(a), len(b)), 'black+', -N[o])
    top = P[-1]; k = len(top); M.add(np.vstack([top, [[.60, top[:, 1].mean(), .930]]]), [(i, (i + 1) % k, k) for i in range(k)], 'pink', np.tile([0, 0, 1.], (k + 1, 1)), uvpink(np.vstack([top, [[.6, .08, .93]]]), None))
    for y, z in ((.245, .40), (.20, .84), (.02, .84), (.05, .40)) if fine else (): v, f, _ = lathe([(.013, -.004), (.012, .003), (0, .008)], 7); M.add(v, [q[::-1] for q in f], 'steel', at=(side(z), y, z))
    for size, at in (((.20, .20, .035), (.602, .12, .55)), ((.12, .16, .03), (.632, .12, .80)), ((.05, .14, .05), (.655, .17, .33))): M.put(rbox(size, .003, at), 'black')

def seat(M, x, y, z, w, lod, tall=.60):
    """Passenger seat (017): white slab cushion and back with grey side panels, black shell, two flat belts that lie on the back, retractors on top, buckles at the sides. y, z: rear lower corner of the seat surface"""
    from kit import pillow, rot, rbox, quads
    from mathutils.bvhtree import BVHTree
    k = (4, 2, 1)[lod]; R = rot('X', -14); c = np.array([x, y + .055, z + tall / 2 + .03]); put = lambda q, m, u=None: M.add(q[0] @ R.T + c, q[1], m, q[2] @ R.T, u); bend = lambda V: V + np.stack([0 * V[:, 0], .020 * (2 * V[:, 0] / w) ** 2 * -1 + .018 * np.sin(V[:, 2] / tall * 5), 0 * V[:, 0]], -1)      # a little hollow across, fuller at the loins
    v, f, n = pillow((w, .50, .125), 5, k, at=(x, y - .25, z)); f = [q for q in f if v[list(q), 2].mean() > z - .05]; M.add(v, f, 'soft', n, cloth('seat', (v[:, 0] - x) / w + .5, (v[:, 1] - y) / .62 + .85))
    v, f, n = pillow((w * .97, .105, tall), 5, k, warp=bend); skin = BVHTree.FromPolygons(v.tolist(), f); f = [q for q in f if v[list(q), 1].mean() < .038]; put((v, f, n), 'soft', cloth('seat', v[:, 0] / w + .5, v[:, 2] / tall + .5))
    v, f, n = pillow((w * .95, .060, tall * .96), 5, min(k, 2), at=(0, .052, -.005)); f = [q for q in f if v[list(q), 1].mean() > .03]; put((v, f, n), 'trim')      # shell
    M.put(rbox((w * .9, .42, .03), 0, (x, y - .25, z - .068)), 'trim')
    if lod: return
    zz = np.array([-.252, -.212, -.10, 0, .10, .212, .262, .294])
    for s in (-1, 1):
        e = s * np.interp(zz, [-.25, .30], [.050, .078])[:, None] + np.array([-.019, .019]); q = np.stack([e, 0 * e, np.repeat(zz[:, None], 2, 1)], -1).reshape(-1, 3); q[:, 1] = [skin.ray_cast((a, -1, c_), (0, 1, 0))[0].y - .0025 for a, _, c_ in q]; put((q, quads(len(zz), 2), np.tile([0, -1., .05], (len(q), 1))), 'belt+')      # on the faces of the back itself
        put(rbox((.046, .012, .030), 0, (s * .058, -.064, -.12)), 'black'); M.put(rbox((.040, .030, .110), .007, (x + s * w * .49, y - .06, z + .0725)), 'black')
    put(rbox((.215, .065, .070), .014, (0, .034, tall / 2 + .010)), 'black')      # both retractors in one box
# ---------- canopy: vinyl over hoops, clear windows along both sides
ctop = Curve([(-1.30, 1.735), (-1.16, 1.757), (-1.0, 1.793), (-.55, 1.895), (0, 1.975), (.30, 2.010), (.8, 2.035), (1.4, 2.050), (2.2, 2.045)], .05); clow = Curve([(-1.30, 1.695), (-1.10, 1.668), (-.90, 1.660), (-.5, 1.678), (.2, 1.712), (1.2, 1.762), (2.2, 1.818)], .05); chalf = Curve([(-1.30, .50), (-1.0, .60), (-.5, .70), (0, .745), (2.2, .755)], .08)
HOOPS = [-1.16, -.60, .22, 1.22, 2.13]
def cloth_at(Y, t):
    """Point of the slack canopy: Y along the vehicle, t from the eave (0) to the ridge (1)"""
    hp = np.array(HOOPS); i = np.clip(np.searchsorted(hp, Y, 'right') - 1, 0, 3); span = hp[i + 1] - hp[i]; sag = np.maximum(1 - np.abs(2 * (Y - hp[i]) / span - 1) ** 2.2, 0) * (span / .9) ** 1.5; a = t * np.pi / 2; h, zl, zh = chalf(Y), clow(Y), ctop(Y); p = 2 / 2.7
    X = h * np.maximum(np.cos(a), 0) ** p; Z = zl + (zh - zl) * np.sin(a) ** p; X = X - .020 * sag * np.cos(a) * np.sin(2 * a + .4); return np.stack([np.where(t > .9999, 0, X), Y, Z - .038 * sag * np.sin(a)], -1), sag
def canopy(M, lod):
    """Slack cloth over five bows: it hangs between them and the eave is drawn up. Returns the middle of the rolled side curtain at y"""
    from kit import quads, unit, tube, ribbon
    fine = lod == 0; ys = np.unique(np.r_[HOOPS, [h + d for h in HOOPS for d in (-.06, .06)], np.linspace(-1.16, 2.13, 21 if fine else 8)]) if lod < 2 else np.array([-1.16, -.60, .13, .32, 1.15, 1.29, 2.13]); ys = ys[(ys >= -1.16) & (ys <= 2.13)]; ys = ys[np.r_[True, np.diff(ys) > .025]]; T = np.array([[0, .07, .18, .24, .32, .40, .48, .60, .75, .9, 1.0], [0, .18, .4, .55, .8, 1.0], [0, .18, .55, 1.0]][lod])
    Y, t = np.meshgrid(ys, T, indexing='ij'); P, sag = cloth_at(Y, t); P[..., 2] += .014 * sag * (t < .05); P[..., 0] += .012 * (t < .05) * np.sin(Y * 9) * (.4 + sag); e = .004
    n = unit(np.cross(cloth_at(Y + e, t)[0] - cloth_at(Y - e, t)[0], cloth_at(Y, np.minimum(t + e, 1))[0] - cloth_at(Y, np.maximum(t - e, 0))[0])); n = np.where((n * [1, 0, 1]).sum(-1, keepdims=True) < 0, -n, n); n[t == 1] = unit(n[t == 1] * [0, 1, 1])      # normals of the formula, not of the uneven net: a coarse net shades as smoothly
    F = quads(len(ys), len(T)); F = [q[::-1] for q in F]; b = len(T); lo, hi = ((2, 7), (1, 3), (1, 2))[lod]
    def clear(q):
        i, j = min(q) // b, min(q) % b; y = (ys[i] + ys[i + 1]) / 2; top = hi if y > .28 or lod == 2 else hi - 1; return lo <= j < top and min(abs(y - g) - (.10 if g == .22 else .03) for g in HOOPS) > 0 and y > -.85 and not (y < -.55 and j > hi - 3)
    c = [clear(q) for q in F]; V, N = P.reshape(-1, 3), n.reshape(-1, 3); L = np.cumsum(np.linalg.norm(np.diff(P, axis=1, prepend=P[:, :1]), axis=-1), axis=1); uv = cloth('canvas', Y, L).reshape(-1, 2); M.add(V, [q for q, k in zip(F, c) if not k], 'soft', N, uv); M.add(V, [q for q, k in zip(F, c) if k], 'vinyl', N, uv)
    def roll(p, r, k): v, f, n = tube(p, r, k); M.add(v, f, 'soft', n, cloth('canvas', v[:, 1], .3 + v[:, 2] * 0 + n[:, 2] * .05))
    side = lambda y: np.stack([np.interp(y, ys, P[:, 0, 0]) - .035, y, np.interp(y, ys, P[:, 0, 2]) - (.026 if fine else .012)], -1)
    if lod == 2: roll(side(np.array([-.80, .6, 2.05])), .030, 3); return
    r = P[-1]; roll(P[:: 1 if fine else 2, 0] + [0, 0, -.002], .0085, 3); roll(r, .009, 3); roll(P[0], .009, 3)
    x = np.minimum(P[0, :, 0] * .84, .425); lo_ = lambda a: np.interp(x, [0, .20, .34, .44], a); fr = np.stack([x, lo_([-1.050, -1.040, -1.012, -.968]), lo_([1.700, 1.700, 1.692, 1.664])], -1); q = np.stack([P[0], P[0] * .5 + fr * .5 - [0, 0, .006], fr, np.stack([x, lo_([-1.047, -1.037, -1.008, -.963]), lo_([1.655, 1.655, 1.648, 1.619])], -1)], 0); sheet(q, 'soft', M, .002, uv=cloth('canvas', q[..., 1], .5 + q[..., 0]))      # front hem, laced to the windscreen frame
    y = np.linspace(-.80, 2.05, 10 if fine else 4); roll(side(y), .027 + .0035 * np.sin(np.arange(len(y)) * 2.4), 7)      # side curtain rolled up under the eave (017, 050)
    M.put(tube(np.array([(0, -1.0, 1.690), (.20, -.998, 1.689), (.36, -.985, 1.682), (.432, -.955, 1.665), (.446, -.985, 1.58)]), .013, 7 if fine else 4), 'gloss')      # stays under the hem
    for g in HOOPS[1:]: k = np.abs(ys - g).argmin(); q = (P[k] - n[k] * .018)[1:]; M.put(tube(q, .011, 3), 'steel')
    e = P[:, 2 if fine else 1] - n[:, 2 if fine else 1] * .02; M.put(tube(e[::2 if fine else 4], .011, 3), 'steel')
    roll([(0, 2.09, 1.86), (.35, 2.10, 1.85), (.62, 2.09, 1.835)], .035, 8 if fine else 5); i = np.abs(P[-1, :, 0] - .46).argmin(); M.put(ribbon([(.46, 2.092, 1.86), (.46, 2.128, 1.89), P[-1, i] + [.46 - P[-1, i, 0], -.004, -.002]], (1, 0, 0), .022), 'belt')      # rear curtain rolled up, hung on the last bow by two straps
    return side
def straps(M, side):
    """Ties round the rolled curtains, not the same on both sides; three have a loose end"""
    from kit import tube, ribbon
    for s, y, l in ((1, -.55, 0), (1, .31, .055), (1, 1.12, 0), (1, 1.90, 0), (-1, -.42, .035), (-1, .52, 0), (-1, 1.33, 0), (-1, 1.86, .070)):
        c = side(np.array(y)) * (s, 1, 1); M.put(tube([c - [0, .012, 0], c + [0, .012, 0]], .034, 6), 'belt')
        if l: M.put(ribbon([c + [s * .030, .004, .016], c + [s * .036, .006, -.012], c + [s * .030, .014, -.034 - l * .4], c + [s * .036, .026, -.034 - l]], (0, 1, .25), .018), 'belt')
    for x in (-.46, -.05, .46): M.put(tube([(x - .011, 2.095, 1.85), (x + .011, 2.095, 1.85)], .038, 8), 'belt')

def stay(M, B, r, k):
    """Arm of the mirror, on a foot on the windscreen pillar"""
    from kit import rbox, tube; from mathutils import Vector
    q = B.snap(np.array([[.47, -1.185, 1.33]])); n = normal(B.F, q)[0]; q = q[0]; M.put(rbox((.022, .030, .062), .004), 'trim', R=np.array(Vector(n).to_track_quat('X', 'Z').to_matrix()), at=q + n * .004); M.put(tube([q, q + n * .035 + [.01, .02, 0], (.53, -1.05, 1.33), (.60, -1.0, 1.325)] if k > 3 else [q, (.60, -1.0, 1.325)], r, k), 'trim')

def front(M, B, fine):
    """Right half of what stands behind and on the cowl"""
    from kit import rbox, tube, pillow, lathe, sweep, unit, bowl, rot
    bx = lambda m, size, at, r=.004: M.put(rbox(size, r, at), m)
    bx('black', (.42, .15, .60), (.21, -1.115, .645), .006); bx('black', (.40, .10, .62), (.20, -1.205, .66), .01)
    # chromed torpedo lamp on each side
    k = 20 if fine else 8; pr = [(0, .165), (.026, .150), (.050, .085), (.058, -.10), (.063, -.106), (.062, -.118), (.054, -.120)]; v, f, n = lathe(pr if fine else pr[::2] + [pr[-1]], k, axis=1); M.add(v, f, 'chrome', at=(.555, -1.345, 1.030))
    v, f, n = lathe([(.058, -.117), (.040, -.135), (0, -.145)], k, axis=1); M.add(v, f, 'lamp_indicator', at=(.555, -1.345, 1.030)); M.put(tube([(.47, -1.345, 1.02), (.52, -1.345, 1.03)], .016, 6), 'chrome')
    M.put(rbox((.012, .05, .035), .004, B.snap(np.array([[.49, -1.33, .88]]))[0]), 'lamp_indicator')
    # mirror on an arm from the screen pillar
    M.put(pillow((.115, .06, .165), 3.0, 3 if fine else 2, at=(.60, -.985, 1.325)), 'trim'); M.put(rbox((.098, .004, .145), .0015, (.60, -.954, 1.325)), 'mirror'); stay(M, B, .010, 6)

def fender(M, lod):
    """Mudguard like a duck's bill, fixed to the cowl"""
    u = 1 - (1 - np.linspace(0, 1, (13, 7, 4)[lod])) ** 1.8; v = np.linspace(-1, 1, (13, 6, 5)[lod]);      # closer rows towards the round tip
    yc = np.interp(u, [0, 1], [-1.375, -1.875]); top = Curve([(-1.90, .700), (-1.80, .762), (-1.65, .825), (-1.5, .855), (-1.37, .860)], .04)(yc); w = .185 * (1 - np.clip((-1.60 - yc) / .275, 0, 1) ** 2.2) ** .62 + .004; drop = top - Curve([(-1.92, .720), (-1.875, .712), (-1.82, .703), (-1.74, .688), (-1.62, .667), (-1.50, .652), (-1.37, .645)], .03)(yc)
    P = np.stack([w[:, None] * v, yc[:, None] + 0 * v, top[:, None] - drop[:, None] * np.abs(v) ** 2.6], -1); sheet(P, 'pink', M, .006, 'black', uvpink(P.reshape(-1, 3), None) - [0, .17])      # its lower edge is as dirty as the foot of the cowl

def middle(M, fine):
    """Single things: head lamp, driver's seat, running gear, plate, wiper"""
    from kit import rbox, tube, pillow, lathe, bowl, plate, rot, sweep, strap, unit, prism, circle
    tb = lambda p, r, m, k=8, **a: M.put(tube(p, r, k if fine else max(4, k // 2 + 1), **a), m); bx = lambda m, size, at, r=.004: M.put(rbox(size, r, at), m)
    k = 24 if fine else 10; c = np.array([0, -1.53, 1.055]); v, f, n = lathe([(.050, .11), (.090, .055), (.102, -.012), (.107, -.022), (.106, -.032), (.094, -.036)], k, axis=1); M.add(v, f, 'chrome', at=c); bowl(M, c + [0, -.034, 0], (0, -1, 0), .094, .06, k=k); v, f, n = lathe([(.094, -.034), (.060, -.050), (0, -.058)], k, axis=1); M.add(v, f, 'lens', at=c)
    M.put(pillow((.86, .20, .22), 4, 5 if fine else 3, at=(0, -1.135, 1.045)), 'white_plain')      # pad under the handlebar
    # driver's seat on its box
    bx('trim', (.46, .50, .12), (0, -.22, .58), .02); R = rot('X', -8); k = 6 if fine else 3; lea = lambda v, a, b: cloth('leather', v[:, 0] / a + .5, b)
    v, f, n = pillow((.50, .54, .17), 3.4, k, at=(0, -.32, .70), warp=lambda V: V + np.stack([0 * V[:, 0], 0 * V[:, 0], .022 * (V[:, 0] / .25) ** 2 * (V[:, 2] > 0)], -1)); M.add(v, f, 'soft', n, lea(v, .52, (v[:, 1] + .60) / .56))
    bucket(M, R, fine)
    # running gear: all dark
    for x in (-.30, .30): bx('under', (.05, 3.0, .08), (x, .22, .285), 0)
    tb([(-.58, RY, RR), (.58, RY, RR)], .035, 'under'); tb([(-.10, RY, RR), (.12, RY, RR)], .10, 'under'); bx('under', (.60, .55, .16), (0, .85, .23), 0); bx('under', (1.05, .50, .02), (0, 1.74, .47), 0); bx('under', (1.36, .74, .02), (0, 1.66, .62), 0)
    for x in (-.42, .42): tb([(x, RY + .03, .26), (x, RY + .10, .60)], .028, 'under')
    plate(M, (0, 2.058, .595), (0, 1, .06), w=.24, h=.162, uv=(0, 1 - 510 / 512, 400 / 1024, 1 - 240 / 512)); bx('trim', (.10, .035, .025), (0, 2.061, .70))
    if fine: tb([(.02, -1.395, 1.225), (.02, -1.385, 1.27), (.14, -1.255, 1.42)], .006, 'trim', 5); M.add(*sweep([(.12, -1.375, 1.262), (.145, -1.262, 1.42), (.165, -1.175, 1.545)], [(-.007, 0), (-.003, .014), (.003, .014), (.007, 0)], (0, -.75, .6))[:2], 'rubber')

def bucket(M, R, fine):
    """Back of the driver's seat, one mesh: rings of a rounded section from the loins to the head rest. Cream cover in front, over the bolsters and all round the head rest, black shell behind; the border runs along the net, under a piping"""
    from kit import quads, tube, unit
    t = np.array([0, .015, .05, .13, .24, .36, .48, .58, .66, .73, .80, .88, .94, .98, 1.] if fine else [0, .05, .24, .48, .66, .80, .94, 1.]); g = np.radians(24); nf, nb = (11, 6) if fine else (6, 3); a = np.r_[np.linspace(np.pi - g, 2 * np.pi + g, nf), np.linspace(g, np.pi - g, nb)[1:-1]]; m = len(a)
    def at(t, a):
        cut = lambda q: np.maximum(1 - np.clip(q, 0, 1) ** 2.4, 0) ** (1 / 2.4); e = cut((t - .86) / .14) * cut((.07 - t) / .07); w = .25 * (1 - .10 * step(.45, .66, t) - .30 * step(.66, .80, t)) * (.35 + .65 * e) * np.where(e > 0, 1, 0); d = .085 * (1.12 - .30 * step(.10, .60, t)) * e; c, s = np.cos(a), -np.sin(a) * -1; r = (np.abs(c) ** 3 + np.abs(s) ** 3) ** (-1 / 3); x = w * c * r
        side = np.abs(c * r); return np.stack([x, d * s * r - .035 * side ** 2.5 * bump((t - .42) / .26) - .022 * bump((t - .22) / .15) - .030 * bump((t - .93) / .10), .86 * (t - .5)], -1)
    T, A = np.meshgrid(t, a, indexing='ij'); P = at(T, A); h = 1e-3; n = np.cross(at(T, A + h) - at(T, A - h), at(np.minimum(T + h, .999), A) - at(np.maximum(T - h, .001), A)); n[0], n[-1] = (0, 0, -1), (0, 0, 1); n = unit(n.reshape(-1, 3)); n *= np.sign((n * (P - P.mean(1, keepdims=True)).reshape(-1, 3)).sum(1).mean())
    V = P.reshape(-1, 3) @ R.T + [0, .02, 1.13]; N = n @ R.T; F = quads(len(t), m, 2); top = int(np.abs(t - .80).argmin()); shell = lambda q: min(q) // m < top and all(j % m >= nf - 1 or j % m == 0 for j in q)
    M.add(V, [q for q in F if not shell(q)], 'soft', N, cloth('leather', P[..., 0].ravel() / .54 + .5, P[..., 2].ravel() / .88 + .5)); M.add(V, [q for q in F if shell(q)], 'trim', N)
    if fine: G = V.reshape(len(t), m, 3) + N.reshape(len(t), m, 3) * .001; i = np.arange(1, top + 1); M.put(tube(np.vstack([G[i, 0], G[top, nf - 1:][::-1], G[i[::-1], nf - 1]]), .0045, 4), 'black')
def front_wheel(lod):
    """Wheel on the fork (017): deep black rim with a dull grey lip, drilled brake disc, hub. Both sides alike"""
    from kit import Mesh, tyre, turned, circle
    M, S = Mesh(), Mesh(); k = [44, 18, 14][lod]; h, r = .070, .178; tyre(M, lod, RF, .140, r, True)
    turned(S, [(r + .006, h * .86), (r + .004, h * .95), (r - .004, h * .95), (r - .012, h * .74), (r - .026, h * .68)] if lod == 0 else [(r + .004, h * .95), (r - .026, h * .68)], k, 'lip', True)
    turned(S, [(r - .026, h * .68), (r - .040, h * .20), (.105, h * .02), (.050, h * .20)] if lod == 0 else [(r - .026, h * .68), (r - .040, h * .10), (0, h * .10)], (28, 16, 7)[lod], 'barrel', True)
    if lod < 2: turned(S, [(.108, h * .40), (.108, h * .50), (.060, h * .50)] if lod == 0 else [(.108, h * .50), (.060, h * .50)], 28 if lod == 0 else 12, 'disc', True); turned(S, [(.062, h * .46), (.040, h * .62), (.036, h * 1.02), (0, h * 1.02)] if lod == 0 else [(.062, h * .5), (0, h * 1.02)], 14 if lod == 0 else 8, 'cap', True)
    for i in range(16) if lod == 0 else (): a = i * np.pi / 8; q = circle(.0055, 5) + (.090 + .008 * (i % 2 * 2 - 1)) * np.array([np.cos(a), np.sin(a)]); S.add(np.c_[np.full(5, h * .50 + .0004), q], [(0, 1, 2, 3, 4)], 'gap', np.tile([1., 0, 0], (5, 1)))
    M.join(S); return M.join(S, np.diag([-1., -1, 1, 1]))
def fork(M, lod):
    """Turns with the front wheel. Origin: wheel centre; local Z is the steering axis, leaning back 18 degrees"""
    from kit import tube, rbox, lathe, pillow
    fine = lod == 0; tb = lambda p, r, m, k=6, **a: M.put(tube(p, r, k if fine else 4, **a), m)
    if lod == 2:
        M.put(tube([(-.12, -.03, 0), (.12, -.03, 0)], .03, 3), 'steel')
        for s in (-1, 1): M.put(tube([(s * .112, -.040, -.02), (s * .112, -.040, .30)], .026, 3), 'steel'); M.put(tube([(0, 0, .885), (s * .28, .10, .93), (s * .345, .42, .795)], .016, 3), 'trim')
        return
    for s in (-1, 1):
        tb([(s * .112, -.040, -.03), (s * .112, -.040, .31)], .0235, 'steel', 9); tb([(s * .112, -.040, .285), (s * .112, -.040, .46)], .031, 'black', 8); tb([(s * .112, -.040, .280), (s * .112, -.040, .300)], .034, 'black', 8); M.put(rbox((.050, .070, .062), .012, (s * .110, -.018, 0)), 'steel'); tb([(s * .128, 0, 0), (s * .146, 0, 0)], .013, 'polished', 6)
        if fine: M.put(rbox((.046, .062, .110), .014, (s * .060, .086, .050), ), 'cap'); M.put(rbox((.030, .100, .024), .006, (s * .088, .030, .062)), 'cap'); tb(spline([(s * .072, .100, .105), (s * .090, .115, .20), (s * .095, .06, .32), (s * .085, .01, .46)], 3), .005, 'rubber', 4)
        p = spline([(0, .0, .885), (s * .12, .0, .90), (s * .24, .04, .93), (s * .31, .17, .90), (s * .345, .42, .795)], 4 if fine else 2); tb(p, .0125, 'trim'); g = p[-1] - p[-2]; g = g / np.linalg.norm(g); tb([p[-1] - g * .13, p[-1] + g * .02], .019, 'rubber'); tb([p[-1] - g * .15 + [0, 0, -.01], p[-1] - g * .06 + [s * .05, 0, -.01], p[-1] + g * .02 + [s * .055, 0, -.01]], .005, 'steel', 4); M.put(rbox((.05, .06, .05), .01, p[-1] - g * .17), 'trim')
    M.put(rbox((.29, .09, .035), .01, (0, -.03, .46)), 'trim'); tb([(0, 0, .44), (0, 0, .93)], .022, 'trim'); M.put(pillow((.13, .05, .09), 4, 3, at=(0, -.01, .955)), 'trim'); tb([(-.11, 0, 0), (.11, 0, 0)], .012, 'steel')

def inner(M, mat, to):
    """Second face 2 mm behind an open sheet, for its inner side"""
    f = [q for q, m in zip(M.f, M.m) if m == mat]; k = sorted({i for q in f for i in q}); at = {i: j for j, i in enumerate(k)}; n = np.concatenate(M.n)[k]; M.add(np.concatenate(M.v)[k] - n * .002, [[at[i] for i in q] for q in f], to, -n)

def far(H, M, B):
    """Farthest level by hand: the same places and colours, boxes instead of parts. H: right half"""
    from kit import rbox, tube, lathe, pillow, plate, rot, quads
    bx = lambda C, m, size, at: C.put(rbox(size, 0, at), m); cowl(H, B, False); canopy(H, 2)
    y = RY + np.array([-.265, -.29, -.20, 0, .20, .29, .425]); lo = np.where(np.abs(y - RY) < .28, .285 + np.sqrt(np.maximum(.325 ** 2 - (y - RY) ** 2, 0)), .505); s = y - y.min(); k = len(y); V = np.vstack([np.c_[np.full(k, HALF), y, lo], np.c_[np.full(k, HALF), y, np.full(k, .955)]]); o = np.argsort(y); y = y[o]; V = V[np.r_[o, o + k]]; s = (y - y[0]) / (y[-1] - y[0])
    H.add(V, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], 'white', np.tile([1., 0, 0], (2 * k, 1)), np.stack([np.r_[s, s], (V[:, 2] - .505) / .94 + .005], -1))
    q = np.array([(HALF, 1.975), (HALF - .03, 2.030), (0, 2.045)]); V = np.array([(*p, z) for z in (.505, .955) for p in q]); H.add(V, [(0, 1, 4, 3), (1, 2, 5, 4)], 'white', np.tile([(1, .2, 0), (.5, 1, 0), (0, 1, 0)], (2, 1)), np.stack([.5 - V[:, 0] / 1.5, .505 + (V[:, 2] - .505) / .94], -1))
    for m, size, at in (('black', (.70, .74, .03), (.35, 1.66, .78)), ('black', (.66, .10, .14), (.35, 1.98, .44)), ('trim', (.66, 1.40, .045), (.33, .60, .322)), ('trim', (.48, 1.24, .045), (.24, -.70, .322)), ('black', (.66, .93, .19), (.33, .80, .435)), ('black', (.40, .46, .19), (.20, .02, .44)), ('black', (.36, .30, .22), (.335, .60, .67)), ('gloss', (.035, .08, .92), (.665, 1.955, 1.385)), ('gloss', (.035, .08, .92), (.665, 1.64, 1.385)), ('gloss', (.665, .035, .05), (.3325, 1.955, 1.80)), ('trim', (.115, .06, .165), (.60, -.985, 1.325)), ('white_plain', (.43, .20, .22), (.215, -1.135, 1.045)), ('black', (.41, .16, .60), (.205, -1.13, .645))): bx(H, m, size, at)
    stay(H, B, .012, 3); H.put(tube([(.43, -.95, 1.60), (.42, -1.0, 1.758)], .014, 3), 'gloss')      # carries the front of the canopy
    for z, m in ((.835, 'red_far'), (.700, 'amber')): H.add(np.array([(.515, 2.052, z - .06), (.635, 2.052, z - .06), (.635, 2.052, z + .06), (.515, 2.052, z + .06)]), [(0, 1, 2, 3)], m, np.tile([0, 1., 0], (4, 1)))
    H.put(tube([(0, 2.115, .36), (.27, 2.14, .475), (.68, 2.10, .485)], .022, 3), 'chrome'); v, f, n = rbox((.14, .35, .68), 0); H.add(v, f, 'pink', n, uvpink(v + [.62, .09, .59], None), R=rot('X', 9), at=(.62, .09, .59)); H.put(tube([(.645, 0, .92), (.645, .02, 1.03), (.645, .17, 1.03), (.645, .19, .92)], .02, 3), 'chrome')
    a = np.linspace(-.1, np.pi - .05, 6); c = np.c_[np.full(6, HALF + .002), RY - .318 * np.cos(a), .285 + .318 * np.sin(a)]; H.add(*arch_lip(c, a, False), 'gloss')
    v, f, n = lathe([(0, .165), (.055, .05), (.060, -.11)], 6, axis=1); H.add(v, f, 'chrome', at=(.555, -1.345, 1.03)); v, f, n = lathe([(.060, -.11), (0, -.145)], 6, axis=1); H.add(v, f, 'amber', at=(.555, -1.345, 1.03))
    for y, z in ((.93, .86), (1.72, .88)): seat(H, .335, y, z, .56, 2)
    inner(H, 'white', 'trim')
    M.both(H); lettering(M); fender(M, 2); bx(M, 'under', (1.0, 3.1, .10), (0, .20, .25)); bx(M, 'trim', (.44, .46, .30), (0, -.22, .53)); plate(M, (0, 2.058, .595), (0, 1, .06), w=.24, h=.162, uv=(0, 1 - 510 / 512, 400 / 1024, 1 - 240 / 512))
    v, f, n = pillow((.50, .54, .17), 3.4, 1, at=(0, -.32, .70)); M.add(v, f, 'soft', n, cloth('leather', v[:, 0] / .52 + .5, (v[:, 1] + .60) / .56)); v, f, n = pillow((.44, .15, .86), 3.6, 1); M.add(v, f, 'soft', n, cloth('leather', v[:, 0] / .54 + .5, v[:, 2] / .88 + .5), R=rot('X', -8), at=(0, .02, 1.13))
    v, f, n = lathe([(.05, .11), (.100, -.012), (.094, -.036)], 8, axis=1); M.add(v, f, 'chrome', at=(0, -1.53, 1.055)); v, f, n = lathe([(.094, -.036), (0, -.055)], 8, axis=1); M.add(v, f, 'bulb', at=(0, -1.53, 1.055))

def lettering(M):
    """The mirrored side would show the firm's name backwards: turn its picture round"""
    i = len(M.v) - 1; o = M.count - len(M.v[i]); w = np.unique([j - o for q, m in zip(M.f, M.m) if m == 'white' and min(q) >= o for j in q]); M.uv[i][w, 0] = 1 - M.uv[i][w, 0]

def materials():
    from kit import mat, base_materials
    base_materials(); mat('white', tex='tuk_c.webp', orm='tuk_orm.webp', coat=.6); mat('pink', ior=1.35, coat=1, coat_rough=.04, tex='pink_c.webp', orm='pink_orm.webp'); mat('strip', tex='strip_c.webp', orm='strip_orm.webp'); mat('soft', tex='soft_c.webp', nrm='soft_n.webp', rough=.55, two=True, k=.7)
    mat('vinyl', (.75, .76, .76), .08, alpha=.24, ior=2.0, two=True, nrm='soft_n.webp', k=.5); mat('checker', tex='checker_c.webp', nrm='checker_n.webp', orm='checker_orm.webp')

def film(M):
    """The windscreen's share of the dust picture"""
    from kit import Mesh
    v, uv = np.concatenate(M.v), np.concatenate(M.uv); k = np.array(sorted({j for q, m in zip(M.f, M.m) if m == 'film' for j in q}), int)
    if len(k): uv[k] = np.stack([.25 + v[k, 0] * 1.5 / 2.8, .5 + .5 * (v[k, 2] - 1.24) / .39], -1); M.uv, M.v, M.n = [uv], [v], [np.concatenate(M.n)]

def build(col, lod):
    import kit; from kit import Mesh, wheel, empty
    fine = lod == 0; B = kit.Body(body, **[dict(tol=.002, deg=9, turn=16, bev=0), dict(tol=.008, deg=18, longest=.6, bev=0, turn=45), dict(tol=.02, deg=34, longest=1., bev=0, turn=60)][lod]); H, M = Mesh(), Mesh(); p = kit.squash(.175, .045, .18)
    if lod == 2: far(H, M, B)
    else:
        cowl(H, B, fine); tub(H, fine); chassis(H, fine); side = canopy(H, lod); front(H, B, fine); M.both(H); lettering(M); film(M); fender(M, lod); middle(M, fine)
        if fine: straps(M, side)
    for x in (.625, -.625) if fine else (): M.add(p[0], p[1], 'tyre', p[2], np.tile([.30, .27], (len(p[0]), 1)), at=(x, RY, 0))      # tyres swell where they stand
    print('tuk', lod, M.count_by()); M.obj(f'tuk_body_{lod}', col)
    w = wheel(lod, RR, .165, .168, spokes=16, twin=.50, bar=.0085); f = front_wheel(lod); first = None
    for n, x in (('rl', 1), ('rr', -1)): o = w.obj(f'tuk_wheel_{n}_{lod}', col, (x * .625, RY, RR - SINK), share=first, ground=None); first = first or o; o.rotation_euler = (.4 * x, 0, 0 if x > 0 else np.pi); o['wheel_radius'] = RR
    s = empty(f'tuk_steer_{lod}', col, (0, FY, RF - SINK)); s.rotation_euler = (np.radians(-18), 0, 0); k = Mesh(); fork(k, lod); g = np.radians(18)
    if fine: p = kit.squash(.148, .045, .18); T = kit.rot('X', 18); k.add(p[0] @ T.T, p[1], 'tyre', p[2] @ T.T, np.tile([.30, .27], (len(p[0]), 1)), at=(0, np.sin(g) * (RF - SINK), -np.cos(g) * (RF - SINK)))      # on the road, upright although the fork leans
    k.obj(f'tuk_fork_{lod}', col, parent=s, ground=RF - SINK); o = f.obj(f'tuk_wheel_f_{lod}', col, parent=s, ground=None); o.rotation_euler = (.7, 0, 0); o['wheel_radius'] = RF
    kit.facing(col); bad = kit.loose(col, (.005, .005, .05)[lod]); assert not bad, bad      # far level: 5 cm, seen from 30 m
