# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground round both buildings: quay down into the water, promenade, front steps, ramp, forecourt, boundary wall, footbridge."""
from common import *
import maat
line = lambda *p: (lambda u: float(np.interp(u, *zip(*p))))
PATH = line((-114, 23), (-104, 27), (-86, 32), (-67, 38), (-52, 41), (-23, 45), (1, 47.6), (38, 48.5), (52, 48.3))            # v of the slab path behind the station: map, and photo 156 laid flat with its camera
EDGE, ROAD = line((-52, 47.2), (-20, 51.3), (10, 54), (38, 55.9), (84, 57.2)), line((-114, 44.6), (-90, 47.6), (-50, 52), (-35, 53.8), (4, 58.2), (38, 61), (84, 65.5), (111, 68))          # low white wall of the garden; kerb of the avenue (photo 156, map)
BEDS = dict(grass=[(-113, -54.8, lambda u: 11, lambda u: PATH(u) - .95), (-113, -54.8, lambda u: PATH(u) + .95, lambda u: ROAD(u) - 3.2), (53.5, 72, line((53.5, 46.4), (60, 45), (72, 44)), line((53.5, 47.1), (72, 45.4)))],
            soil=[(-35, 37.5, lambda u: 39.8, lambda u: PATH(u) - .95), (-50, 37.7, lambda u: PATH(u) + .95, lambda u: EDGE(u) - .3), (47.2, 53.4, lambda u: 50, lambda u: EDGE(u) - .3)])          # (from u, to u, lower, upper edge v)
PITS = [(-90, 45.9), (-70.5, 48.2), (-53.5, 49.8), (-35, 52), (-42, 50.6), (3.5, 56.3), (10, 56.9), (24, 58), (34.4, 59)]          # street trees between the garden wall and the avenue
BLOCKS = [(-31, -7, 3.2, 2.0), (-22, -12.5, 4.0, 1.6), (-27.5, -1.5, 2.6, 1.4), (-14.5, -3.5, 3.0, 1.8), (-38, -5, 2.2, 2.2)]          # square: middle u, v, length, width of the pale stone blocks
SQUARE_BEDS = [(-20, -5.5, 3.6, 3.0), (-33.5, -13, 3.2, 3.2), (-41, -17, 3.0, 2.6), (-18.5, -18, 3.0, 3.0)]
P0, TOP, WATER, YARD = -6.65, -4.65, -11.5, -6.42; BANK = line((52.3, YARD + .03), (57, -6.12), (77.2, -3.95), (80, -3.95))                                        # promenade, top of the front steps, how deep the quay goes
_c = np.array(CUR['quay'], float); _q = np.r_[[(-114, -61.5, 0), (-96, -57, 0), (-80, -53, 0), (-60, -48, 0)], _c[_c[:, 0] < 117], [(118, -10.2, 0), (180, 3.5, 0), (245, 17.8, 0)], _c[_c[:, 0] > 246]]; QU = lambda u: np.interp(u, _q[:, 0], _q[:, 1]) if u <= _q[-1, 0] else _q[-1, 1] + .22 * (u - _q[-1, 0])          # v where the slope to the river begins
S0, S1 = (np.array(HGT['steps'][k])[:, :2] for k in ('-6.45', '-4.9'))
_a, _b = np.polyfit(S0[(S0[:, 0] > 118)][:, 0], S0[(S0[:, 0] > 118)][:, 1], 3), np.polyfit(S1[(S1[:, 0] > 116)][:, 0], S1[(S1[:, 0] > 116)][:, 1], 3)
def _first(u): return float(np.polyval(_a, np.clip(u, 100, 240)) + (.23 * (u - 240) if u > 240 else 0)) - .3 + float(np.interp(u, [203, 220, 246, 262], [0, .9, 1., .3]))      # line of the first riser
def _last(u): return max(float(np.polyval(_b, np.clip(u, 100, 228)) + (.55 * (u - 228) if u > 228 else 0)), _first(u) + 3.9)      # line of the last riser
def _soft(f): U = np.arange(196, 262.1, .5); V = np.array([np.mean([f(u + d) for d in np.linspace(-5, 5, 21)]) for u in U]); k = np.clip((U - 198) / 6, 0, 1); V = V * k + np.array([f(u) for u in U]) * (1 - k); s = (np.interp(236, U, V) - np.interp(224, U, V)) / 12; V = np.where(U > 230, np.interp(230, U, V) + s * (U - 230), V); return lambda u: float(np.interp(u, U, V)) if u > 196 else f(u)          # the steps run out in long calm curves (photo 062)
def last(u): return min(_last(u), skinfoot(u) - float(np.interp(u, [84, 118, 135, 150], [.9, 1.2, .8, .5])))
def first(u): return min(_first(u), last(u) - float(np.interp(u, [84, 118, 150], [1.6, 2.6, 3.])))        # next to the ramp the steps squeeze in before the wall
FALL = [(205, TOP), (213, -4.68), (222, -4.78), (228, -5.02), (234, -5.38), (240, -5.76), (246, -6.12), (251, -6.4), (256, P0)]           # the plaza sinks to the promenade in the east
_f = table(FALL); _u = np.linspace(205, 256, 500); _z = _f(_u)[:, 0]
def plaza(u): return float(np.interp(u, _u, _z))
RAMP = [(79.5, -3.95), (84, -3.95), (90, -4.75), (117, P0)]
def ramp(u): return float(np.interp(u, *zip(*RAMP)))
def skinfoot(u):
    """v of the wall behind the steps."""
    t = np.linspace(79.5, 210, 200); a = np.r_[maat.foot(t), maat.east(np.linspace(211, 251, 60))]; return float(np.interp(u, a[:, 0], a[:, 1]))
first, last = _soft(first), _soft(last)
def sheet(m, U, lo, hi, z, mat, k=1., n=1):
    """Ground between two lines v = lo(u) and hi(u)."""
    grid(m, [[(u, lo(u) + (hi(u) - lo(u)) * i / n, z(u) if callable(z) else z) for u in U] for i in range(n + 1)], mat, L((1, 1, 1), tuple(k * a for a in COL[mat])), False)
def bed(u0, u1, lo, hi, step=8.): U = np.linspace(u0, u1, max(2, round((u1 - u0) / step) + 1)); return [(u, lo(u)) for u in U] + [(u, hi(u)) for u in U[::-1]]
def rng(a, b, step): return np.linspace(a, b, max(2, round((b - a) / step) + 1))
N = 10; RISE = (TOP - P0) / N
def level(i, u):
    """Height of the ground on step i (0: promenade, N: plaza). In the west the ramp climbs past the steps, in the east the plaza sinks into them."""
    return max(P0 + RISE * i, ramp(u)) if u < 118 else min(P0 + RISE * i, plaza(u))
_w, _e = (lambda z: float(np.interp(-z, [-RAMP[0][1], -RAMP[1][1]], [RAMP[0][0], RAMP[1][0]]))), (lambda z: float(np.interp(-z, -_z, _u)))
NODES = np.unique(np.round(np.r_[rng(-114, 300, L(2., 14.)), rng(205, 256, L(1., 17.)), 74, 79.5, 84, 90, 100, 116.3, 117, 118, 148, 205, 212, 245, 256, [f(P0 + RISE * i) for i in range(0, N, L(1, 2)) for f in (_w, _e)]], 3))
def cols(a, b): return NODES[(NODES >= a - 1e-6) & (NODES <= b + 1e-6)]      # every sheet of ground uses the same columns, so no gaps open between them
def steps(m):
    line = lambda i: (lambda u: first(u) + (last(u) - first(u)) * i / (N - 1)); k = L(1, 2); end = lambda u: skinfoot(u) + (.3 if u < 148 else 9 if u < 211 else .6)
    for i in range(0, N, k):
        t = min(i + k, N); f = line(i); g = line(t) if t < N else end; U = [u for u in cols(84, 256) if level(t, u) - level(i, u) > 1e-4 or level(t, u + .01) - level(i, u + .01) > 1e-4 or level(t, u - .01) - level(i, u - .01) > 1e-4]
        grid(m, [[(u, f(u), level(i, u)) for u in U], [(u, f(u), level(t, u)) for u in U]], 'step', L((1, 1, 1), tuple(.92 * c for c in COL['step'])), False); a, b = _w(P0 + RISE * t), _e(P0 + RISE * t); q = lambda u: level(t, u)
        for c, d, mat in ((84, max(a, 84), 'step'), (max(a, 84), b, 'step'), (b, 256, 'calcada')): U = NODES[(NODES > c + 1e-6) & (NODES < d - 1e-6)]; d - c > .01 and sheet(m, [c, *U, d], f, g, q, mat)
    U = cols(79.5, 116.3); w = lambda u: float(np.interp(u, [79.5, 90, 100, 116.3], [-9.2, -6.6, -4.2, -.9])); t = lambda u: float(np.interp(u, [79.5, 116.3], [-3.9, -5.85]))           # ramp and its stone wall
    sheet(m, U, w, first, ramp, 'step', .97);
    for s, d in ((-1, -.15), (1, .15)): grid(m, [[(u, w(u) + d, P0 - .1) for u in U], [(u, w(u) + d, t(u)) for u in U]][::-s], 'step', L((1, 1, 1), COL['step']), False)
    sheet(m, U, lambda u: w(u) - .15, lambda u: w(u) + .15, t, 'step', 1.05); e = U[-1]; m.add([(e, w(e) - .15, P0 - .1), (e, w(e) + .15, P0 - .1), (e, w(e) + .15, t(e)), (e, w(e) - .15, t(e))], [[0, 1, 2, 3]], 'step', tint=L((1, 1, 1), COL['step']))
    return w
SPAN = ((-18, -13.1), (-8.5, -4.2), (3.9, 46.4), (50.2, 69.8))                # boundary wall between its gates (photo 218 with its camera)
def fence(u): return -26.9 + .196 * u                                          # boundary wall of the power station along the promenade
def quay(m):
    U = NODES; back = lambda u: fence(u) if u < 74 else np.interp(u, [74, 79.5, 90, 100, 116.3], [-12.4, -9.1, -6.5, -4.1, -.8]) if u < 116.3 else first(u)
    grid(m, [[(u, QU(u) + 1.1, P0) for u in U], [(u, back(u), YARD if u <= 74 else P0) for u in U]], 'calcada', L((1, 1, 1), COL['calcada']), False); sheet(m, U, QU, lambda u: QU(u) + 1.1, P0, 'step', 1.05)
    K, a, b = 9, 118, 245; h = 3.55 / K
    for i in range(L(12, 12)):                                                 # stone steps into the river
        c = 'step' if i < 6 else 'wet'; V = cols(a, b); o0, o1 = .92 * i, .92 * (i + 1); z = P0 - h * i; f = lambda d: (lambda u: QU(u) - d); grid(m, [[(u, QU(u) - o0, z - h) for u in V], [(u, QU(u) - o0, z) for u in V]], c, L((1, 1, 1), tuple(.85 * x for x in COL[c])), False); sheet(m, V, f(o1), f(o0), z - h, c)
    prof = [(0, P0), (3, -7.9), (5.6, -8.9), (7.5, -9.7), (9.3, -10.5), (12, WATER)]; kz = [1.1, 1.1, .8, .4, .3, .3]
    for u, s in ((a, 1), (b, -1)):                                             # cheeks between the steps and the stone slopes
        for q, w in (([(d, z) for d, z in prof], s), ([(.92 * j, P0 - h * n) for i in range(12) for j, n in ((i, i), (i, i + 1))] + [(11.04, WATER)], -s)): m.add([(u, QU(u) + .3, WATER), (u, QU(u) + .3, P0), *[(u, QU(u) - d, z) for d, z in q]], [list(range(len(q) + 2))[::w]], 'rock', tint=L((1, 1, 1), tuple(.8 * c for c in COL['rock'])))
    for r in (cols(-114, a), cols(b, 300)):                  # rough stone slopes on both sides
        g = np.random.default_rng(5); A = [[(u, QU(u) - d, z + (g.uniform(-.09, .09) if 0 < d else 0)) for u in r] for d, z in prof]; grid(m, A[::-1], 'rock', L((1, 1, 1), [tuple(k * x for x in COL['rock' if k > .5 else 'wet']) if k > .5 else COL['wet'] for k in kz[::-1] for _ in r]), False)
def jetty(m, u0, u1, v0, v1, z, h=.9, pu=3.2, pv=4.):
    """Old coal jetty of dark concrete: deck, piles, crossed braces. Drawn (across, along from the land)."""
    c = L((1, 1, 1), tuple(1.5 * a for a in COL['dark'])); box(m, u0, u1, v0, v1, z - h, z, 'jetty', back=True, tint=L((1, 1, 1), tuple(.45 * a for a in COL['concrete']))); d = .28; A, B = rng(u0 + d, u1 - d, pu), rng(v0 + d, v1 - d, pv); low, b = WATER, z - h
    for i, u in enumerate(A):
        for j, v in enumerate(B):
            if FAR and 0 < i < len(A) - 1 and j < len(B) - 1: continue
            box(m, u - d, u + d, v - d, v + d, low, b, 'jetty', back=True, tint=c)
    for v in (B[-1],):
        for a, e in zip(A, A[1:]): [m.add([(a, v + .3, p), (a, v + .3, p + .4), (e, v + .3, q + .4), (e, v + .3, q)], [[0, 1, 2, 3]], 'jetty', tint=c) for p, q in ((-10.1, b - .5), (b - .5, -10.1))]
    for u, s in ((A[0] - .3, 1), (A[-1] + .3, -1)):
        for a, e in zip(B, B[1:]): [m.add([(u, a, p), (u, a, p + .4), (u, e, q + .4), (u, e, q)], [[0, 1, 2, 3][::-s]], 'jetty', tint=c) for p, q in ((-10.1, b - .5), (b - .5, -10.1))]
# middle of the land end, middle of the river end, width, deck height, depth of the edge beams: plan from the map, heights from photo 012
JETTIES = [((-105.4, -63.6), (-101, -82), 5.4, -4.9, 1.), ((-100.9, -82.4), (-99.4, -91), 11.2, -4.88, 1.), ((-5.9, -39.2), (-.5, -62.5), 15.2, -6.6, .7), ((34.4, -33.6), (36.6, -57.5), 9., -7.95, .5)]
def jetties(m):
    for a, b, w, z, h in JETTIES: s = Mesh(); jetty(s, -w / 2, w / 2, 0, math.dist(a, b), z, h); stand(m, s, a, b)
def yard(m):
    """Forecourts, lawn and the wall along the promenade."""
    [plate(m, bed(*q), YARD + .06, 'grass' if k == 'grass' else 'shrub', L((1, 1, 1), COL['grass' if k == 'grass' else 'shrub'])) for k, l in BEDS.items() for q in l]
    N = HGT['north']; plate(m, [(-114, fence(-114)), (74, fence(74)), (79.5, -9.1), (79.5, -4.6), *N[:9], (84, 57.2), (84, ROAD(84)), *[(u, ROAD(u)) for u in (38, 4, -35, -50, -90, -114)]], YARD, 'calcada', L((1, 1, 1), tuple(.62 * c for c in COL['calcada'])))          # the avenue from ROAD(u) on is parts/belem_river's
    plate(m, [(111, 68), (84, ROAD(84)), (84, 55), *N[9:], (251, 37.2), (256, 37.2), (256, first(256)), (300, first(300)), (300, 68)], P0, 'calcada', L((1, 1, 1), tuple(.8 * c for c in COL['calcada'])))
    for a, b in SPAN:
        A, B = (a, fence(a)), (b, fence(b)); n = math.dist(A, B); s = Mesh(); block = lambda o0, o1, y0, y1, z0, z1, c, k=1.: box(s, o0, o1, y0, y1, z0, z1, c, back=True, tint=L((1, 1, 1), tuple(k * x for x in COL[c])))
        block(-.2, .2, 0, n, P0, -6.0, 'white', .95); block(-.17, .17, 0, n, -6.0, -3.95, 'brick'); block(-.22, .22, 0, n, -3.95, -3.8, 'white'); N = max(1, round(n / 3.7))
        for i in range(N + 1):
            y = n * i / N; block(-.3, .3, y - .3, y + .3, P0, -3.55, 'brick'); block(-.42, .42, y - .42, y + .42, -3.55, -3.3, 'white')
            if i < N: d = n / N; [s.add([(.19, y + p, -5.75), (.19, y + q, -5.75), (.19, y + q, -4.3), (.19, y + p, -4.3)], [[0, 1, 2, 3]], 'cream', tint=L((1, 1, 1), COL['cream'])) for p, q in ((.55, d / 2 - .22), (d / 2 + .22, d - .55))]
        stand(m, s, A, B)
BRIDGE, BRIDGE_Z = 112.3, (-1.25, -.75, -.1, .35, .5, .35, .1, -.12, -.35, -.6)      # length and deck heights: it ends level with the hill's street (laser: parapet tops at 0.3 there)
def bridge(m):
    c = np.array(HGT['bridge'], float); z = np.array([maat.roof(*c[0]) + .05, *BRIDGE_Z]); q = np.c_[c, z]; f = table(np.c_[np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))], q]); t = np.linspace(0, BRIDGE, L(100, 25)); p = f(t); w = 1.75
    out = [(-w - .35, 1.0), (-w - .35, .2), (-w - .1, -.35), (-.7, -1.05), (.7, -1.05), (w + .1, -.35), (w + .35, .2), (w + .35, 1.0), (w + .2, 1.0), (w + .2, 0), (-w - .2, 0), (-w - .2, 1.0)]; ribbon(m, p, out, 'lip', L((1, 1, 1), COL['lip'])); ribbon(m, p + (0, 0, .012), [(-w - .2, 0), (w + .2, 0), (w + .2, -.004), (-w - .2, -.004)], 'ochre', L((1, 1, 1), COL['ochre']))
    for s, d in ((36, .32), (74, .32)): x = f(s); n = left(f(np.array([s - 1, s, s + 1])))[1]; a = math.degrees(math.atan2(n[1], n[0])); s_ = Mesh(); box(s_, -.3, .3, -.85, .85, -7.1, x[2] - .8, 'lip', back=True, tint=L((1, 1, 1), COL['lip'])); r = math.radians(a - 90); s_.v = [(x[0] + o * math.cos(r) - y * math.sin(r), x[1] + o * math.sin(r) + y * math.cos(r), h) for o, y, h in s_.v]; m.join(s_)
def all_(m):
    if FAR: jetties(m); steps(m); quay(m); yard(m); bridge(m)
    else: import quay_near; quay_near.all_(m)
