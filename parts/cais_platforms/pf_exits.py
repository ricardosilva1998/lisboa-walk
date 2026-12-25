# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two side ways out of the concourse, just before the gates: north under the portal to Avenida 24 de Julho and the market, south through six glass doors to the ferry terminal.
Measured (OpenStreetMap, ways 39658638 and its entrances; photos 28, 215 from outside, 38, 41, 47 from inside): both places and widths, the open portal without doors, small stones on its floor, dark ceiling with round lamps, the signs' words. Guessed: walls, ceiling, columns, posters and lamps of the 17 m through the south hall, how the doors open.
The portal itself (beam, columns, first 7 m of walls and ceiling) and the wall with the six openings are parts/cais_do_sodre/station.py; its ground is cut out for our floors by plan.py --exits, which writes data/exits.json (threshold heights)."""
from frame import *
from pf_head import hang, poster
from pf_track import bar
import pf_hall as H
SILL = json.loads((HERE / 'data/exits.json').read_text())
P0, P1 = np.array((-34.04, 4.44)), np.array((-24.22, 3.89)); PU = (P1 - P0) / np.hypot(*(P1 - P0)); PN = np.array((PU[1], -PU[0]))      # the portal line, along it and into the building
port = lambda y, o: tuple(P0 + PU * y + PN * o)                                                          # o metres behind the portal's front
NW, NE = port(0, 7.), port(math.dist(P0, P1), 7.); NC, SC = -3.30, -3.22                                  # where the portal's own walls end; ceilings
S0, S1, SO = -34.0, -20.15, -42.70                                                                       # south passage: side walls, inner face of the outer wall
BAYS = [(-74.75 + 4.5552 * i + .35, -74.75 + 4.5552 * (i + 1) - .35) for i in (9, 10, 11)]               # station.py SIDE_DOORS
COLS_ = [(-28.4, -31.6), (-28.4, -37.2)]
back_n, back_s = H.TN + .46, H.TS - .46
WALLN = [[NW, (NW[0], back_n)], [NE, (NE[0], back_n), (H.WAY[1], back_n)]]                                # drawn; from the portal inwards
WALLS_ = [[(S0, SO), (S0, back_s)], [(S1, SO), (S1, -28.5), (H.WAY[1], -28.5), (H.WAY[1], back_s)]]
def tone(s, t):
    """Light that is left so far inside: day from the open side, an even share from the lamps."""
    d = abs(4.1 - t) if t > -16 else abs(-43. - t); return .50 + .75 * math.exp(-d / 4.5) + .16 * math.exp(-abs(t - (H.TN if t > -16 else H.TS)) / 3)
def shade(m, p, mat, eye, tint): see(m, p, mat, eye, [tuple(c * tone(s, t) for c in tint) for s, t, _ in p])
def side(m, line_, z1, eye, tint, low):
    """Side walls: painted concrete in plates 1.9 m long with dark joints, a skirting."""
    for a, b in zip(line_, line_[1:]):
        a, b = np.array(a), np.array(b); l = np.hypot(*(b - a)); u = (b - a) / l; n = max(1, round(l / 1.9)); at = lambda x, z, o=0.: (*(a + u * x + o * nrm), z); nrm = np.array((-u[1], u[0])); nrm = nrm if nrm @ (np.array(eye[:2]) - a) > 0 else -nrm
        for i in range(1 if FAR else n):
            x0, x1 = (0, l) if FAR else (l * i / n + .006, l * (i + 1) / n - .006); k = 1 + .05 * math.sin(7.3 * i + l)
            for z0, z in ((FLOOR - .1, z1),) if FAR else ((FLOOR - .1, FLOOR + 1.2), (FLOOR + 1.212, z1)): shade(m, [at(x0, z0), at(x1, z0), at(x1, z), at(x0, z)], 'concrete', eye, tuple(c * k for c in tint))
        if not FAR: shade(m, [at(0, FLOOR - .1, -.012), at(l, FLOOR - .1, -.012), at(l, z1, -.012), at(0, z1, -.012)], 'pf_dark', eye, (.05, .05, .048)); shade(m, [at(0, low, .02), at(l, low, .02), at(l, FLOOR + .13, .02), at(0, FLOOR + .13, .02)], 'slabs', eye, (.25, .25, .25)); shade(m, [at(0, FLOOR + .13, 0), at(l, FLOOR + .13, 0), at(l, FLOOR + .13, .02), at(0, FLOOR + .13, .02)], 'slabs', (*eye[:2], 99), (.32, .32, .32))
def grids():
    """Floors as rows of points: at the threshold the street's own heights, inside the concourse's level."""
    r = {}
    for n, inner in (('north', H.TN), ('south', H.TS)):
        T = np.array(SILL[n]); far_ = np.linspace(-34.7, -22.4, len(T)) if n == 'north' else T[:, 0]; k = np.linspace(0, 1, 9); r[n] = [[(a + (b - a) * u, t + (inner - t) * u, z + (FLOOR - z) * u) for (a, t, z), b in zip(T, far_)] for u in k]
    return r
GRID = grids()
def floors(m):
    for n, R in GRID.items():
        V = [p for r in R for p in r]; w = len(R[0]); f = [[i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j] for i in range(len(R) - 1) for j in range(w - 1)]; a, b, c = (np.array(V[k]) for k in f[0][:3]); f = f if np.cross(b - a, c - a)[2] > 0 else [g[::-1] for g in f]
        mat, tan, size = ('paving', (.92, .92, .92), 3.) if n == 'north' else ('pf_floor', (1., .81, .64), 5.); m.add(V, f, mat, tint=[tuple(c * min(1, tone(s, t)) * (1 + .10 * noise(s, t, 2.1)) for c in tan) for s, t, _ in V], uv=[(s / size, t / size) for s, t, _ in V])
    if not FAR: T = SILL['south']; V = [(s, t, z + .008) for s, _, z in T for t in (-42.99, -42.70)]; m.add(V, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(len(T) - 1)], 'pf_steel', tint=(.20, .205, .21))      # steel strip under the doors
def shells(m):
    mid = (-28.4, -1., FLOOR + 1.7), (-28.4, -35., FLOOR + 1.7)
    for l in WALLN: side(m, l, NC + .3, (l[0][0] + (4 if l is WALLN[0] else -4), -3. if len(l) < 3 else -5.8, FLOOR + 1.7), (.27, .262, .24), FLOOR - .1)
    for l in WALLS_: side(m, l, SC + .3, (-28.4, -30., FLOOR + 1.7), (.44, .435, .41), FLOOR - .1)
    for t, z, y in ((back_n, NC, 9.), (back_s, SC, -99.)): shade(m, [(-34.5, t, H.LOW), (-20., t, H.LOW), (-20., t, z + .3), (-34.5, t, z + .3)], 'concrete', (-28, y, z), (.30, .295, .28))                    # back of the lintel
    shade(m, [(S0, SO, SC - .02), (S1, SO, SC - .02), (S1, SO, SC + .3), (S0, SO, SC + .3)], 'concrete', mid[1], (.40, .395, .37)); [shade(m, [(a, SO, FLOOR - .2), (b, SO, FLOOR - .2), (b, SO, SC), (a, SO, SC)], 'concrete', mid[1], (.40, .395, .37)) for a, b in ((S0, BAYS[0][0]), (BAYS[0][1], BAYS[1][0]), (BAYS[1][1], BAYS[2][0]), (BAYS[2][1], S1))]
    c = (.13, .13, .124); shade(m, [(*NW, NC), (*NE, NC), (NE[0], back_n, NC), (NW[0], back_n, NC)], 'concrete', (-28, -4, -9), c); shade(m, [(NE[0], back_n, NC), (H.WAY[1], back_n, NC), (H.WAY[1], back_n - .01, NC), (NE[0], back_n - .01, NC)], 'concrete', (-28, -4, -9), c)
    ts = np.linspace(SO, back_s, 2 if FAR else 9); ss = np.linspace(S0, S1, 2 if FAR else 8); r = np.random.default_rng(3); shade(m, [(S0, SO, SC + .02), (S1, SO, SC + .02), (S1, back_s, SC + .02), (S0, back_s, SC + .02)], 'pf_dark', (-28, -35, -9), (.06, .06, .058))
    for a, b in zip(ss, ss[1:]):
        for t0, t1 in zip(ts, ts[1:]): k = 1 + r.normal(0, .06); shade(m, [(a + .012, t0 + .012, SC), (b - .012, t0 + .012, SC), (b - .012, t1 - .012, SC), (a + .012, t1 - .012, SC)], 'plaster', (-28, -35, -9), tuple(q * k for q in (.40, .40, .385)))
    for s, t in COLS_:
        w = .22
        for (a, b), e in ((((s - w, t - w), (s + w, t - w)), (s, t - 9)), (((s + w, t - w), (s + w, t + w)), (s + 9, t)), (((s + w, t + w), (s - w, t + w)), (s, t + 9)), (((s - w, t + w), (s - w, t - w)), (s - 9, t))): shade(m, [(*a, FLOOR - .1), (*b, FLOOR - .1), (*b, SC), (*a, SC)], 'concrete', (*e, -4), (.46, .45, .42))
LAMPS = [(-32. + 2.35 * i, t) for i in range(5) for t in (-41., -38.3, -35.6, -32.9, -30.2)] + [(-33.2 + 2.0 * i, -4.3) for i in range(4)]
def lamps(m):
    for s, t in LAMPS:
        z = (SC if t < -16 else NC) - .012; V = [(s + .11 * math.cos(a), t + .11 * math.sin(a), z) for a in np.arange(10) * math.tau / 10]; see(m, V, 'pf_lamp', (s, t, -9)); R = [(s + .135 * math.cos(a), t + .135 * math.sin(a), z + .006) for a in np.arange(10) * math.tau / 10]; see(m, R, 'pf_steel', (s, t, -9), (.20, .205, .21))
def doors(m):
    """Three bays with two pairs of glass doors each, all standing open inwards; glass above them."""
    D, G = (.20, .205, .21), 'clearglass'
    pane = lambda q: (quad(m, q, G), quad(m, q[::-1], G))
    for a, b in BAYS:
        c = (a + b) / 2; h = FLOOR + 2.32; t = -42.86
        for s in (a + .03, c, b - .03): bx(m, s - .04, s + .04, t - .06, t + .06, FLOOR - .1, SC, 'pf_steel', D)
        for z in (h, SC - .04): bx(m, a, b, t - .06, t + .06, z - .04, z + .04, 'pf_steel', D)
        for u, v in ((a, c), (c, b)): pane([(u + .04, t, h + .04), (v - .04, t, h + .04), (v - .04, t, SC - .08), (u + .04, t, SC - .08)])
        for s in (a + .10, c - .075, c + .075, b - .10):                                                 # a leaf .9 m wide, turned square to the wall
            t0, t1, z0, z1 = t + .07, t + .97, FLOOR + .03, h - .06; pane([(s, t0, z0 + .1), (s, t1, z0 + .1), (s, t1, z1), (s, t0, z1)])
            for q0, q1, y0, y1 in ((t0, t1, z0, z0 + .11), (t0, t1, z1 - .06, z1), (t0, t0 + .05, z0, z1), (t1 - .05, t1, z0, z1)): bx(m, s - .02, s + .02, q0, q1, y0, y1, 'pf_steel', D)
            for d in (-.05, .05): bar(m, (s + d, t1 - .10, FLOOR + .85), (s + d, t1 - .10, FLOOR + 1.35), .012, (.55, .555, .56), 'pf_steel')
def signs(m):
    for t, u, f, n in ((H.TN, -1, '-t', 'out_n'), (H.TS, 1, '+t', 'out_s')): w, z = 4.2, H.LOW + .22; h = w / SIGNS[n][4]; bx(m, -28.4 - w / 2 - .06, -28.4 + w / 2 + .06, t, t + u * .12, z - .06, z + h + .06, 'pf_steel', (.10, .10, .105), .01); sign(m, n, f, t + u * .123, -28.4, z, z + h, w)      # not lit: the page makes lit lettering pale; over both openings, seen from the whole concourse
    for t, zc, q in ((2.9, NC, (('+t', 'in_n', 3.84), ('-t', 'out_n', 2.24))), (-40.6, SC, (('-t', 'in_s', 3.84), ('+t', 'out_s', 2.24)))):                # hanging: into the station, out of it
        s = -28. if t > 0 else -27.; z1 = zc - .12; bx(m, s - 1.95, s + 1.95, t - .05, t + .05, z1 - .44, z1, 'pf_steel', (.80, .81, .79), .006); [bar(m, (s + x, t, z1), (s + x, t, zc), .015, (.2, .2, .2), 'pf_steel') for x in (-1.5, 1.5)]
        for f, n, w in q: sign(m, n, f, t + (.054 if f == '+t' else -.054), s, z1 - .42, z1 - .02, w)
    for s, t, z, f, u in [((a + b) / 2, SO + .10, FLOOR + 2.55, '+t', 1) for a, b in BAYS] + [(s, 2.2, NC - .24, '-t', -1) for s in (-32.4, -25.2)]: bx(m, s - .25, s + .25, t - .05, t + .05, z - .01, z + .23, 'pf_steel', (.10, .10, .105)); [sign(m, 'exitbox', g, t + v * .054, s, z, z + .21, .48, mat='pf_glow') for g, v in ((f, u), ('-t' if f == '+t' else '+t', -u))]
    for name, t in (('poster1', -30.4), ('poster3', -34.2), ('poster2', -38.)): poster(m, name, '+s', S0 + .001, t, FLOOR + .55, 1.2)
    for name, t in (('poster3', -32.), ('poster1', -36.)): poster(m, name, '-s', S1 - .001, t, FLOOR + .55, 1.2)
def dark(m):
    """Seen from far away, while the concourse is not drawn: the same shells and a dim end."""
    floors(m); shells(m)
    for t, z, y in ((H.TN, NC, 9), (H.TS, SC, -99)): see(m, [(-35, t, FLOOR - .1), (-20, t, FLOOR - .1), (-20, t, z + .3), (-35, t, z + .3)], 'concrete', (-28, y, -5), (.11, .108, .10))
    for a, b in BAYS: [bx(m, s - .04, s + .04, -42.92, -42.80, FLOOR - .1, SC, 'pf_steel', (.2, .2, .2)) for s in (a + .03, (a + b) / 2, b - .03)]; bx(m, a, b, -42.92, -42.80, FLOOR + 2.28, FLOOR + 2.36, 'pf_steel', (.2, .2, .2))
def _walls():
    r = []; both = lambda *p, z=2.6: [r.extend([(a, b, FLOOR - 1, FLOOR + z), (b, a, FLOOR - 1, FLOOR + z)]) for a, b in zip(p, p[1:])]; a, b = H.WAY
    both((a, H.TN), (a, back_n), (NW[0], back_n), NW, tuple(P0)); both((b, H.TN), (b, back_n), (NE[0], back_n), NE, tuple(P1)); both((a, H.TS), (S0, back_s), (S0, -43.)); both((b, H.TS), (b, -28.5), (S1, -28.5), (S1, -43.))
    for t0, t1 in ((H.TN, back_n), (H.TS, back_s)): both((-28.68, t0), (-28.12, t0), (-28.12, t1), (-28.68, t1), (-28.68, t0))
    for s, t in COLS_: both((s - .22, t - .22), (s + .22, t - .22), (s + .22, t + .22), (s - .22, t + .22), (s - .22, t - .22))
    for s in [(a + b) / 2 for a, b in BAYS] + [q for (a, b), (c, d) in zip(BAYS, BAYS[1:]) for q in (b - .1, c + .1)] + [BAYS[0][0] + .1, BAYS[2][1] - .1]: both((s, -42.95), (s, -41.88))      # the open leaves
    return r
W_N = math.dist(P0, P1); WALLS = _walls()
POSTS = [(*port(y, o), r, FLOOR - 1, FLOOR + 3) for y, o, r in ((.39 * W_N - .05, -.25, .10), (.39 * W_N + .30, .05, .24), (.90 * W_N + .18, .05, .24), (.90 * W_N - .22, -.25, .10), *[(a * W_N, o, .16) for a in (.40, .86) for o in (2.6, 4.7)])]      # columns of the portal, drawn by station.py
FEET = []
for R in GRID.values():
    for p, q in zip(R, R[1:]):
        for i in range(len(p) - 1): c = [(*W(s, t), z) for s, t, z in (p[i], p[i + 1], q[i + 1], q[i])]; FEET.append(c if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) > 0 else c[::-1])
def pieces(b):
    kw = dict(cell=0, weather=False)
    if FAR: b.piece('pv_exits', lay(dark), lightmap=False, **kw); return
    b.piece('ph_exits', lay(floors, shells, lamps), **kw); b.piece('ph_exit_doors', lay(doors, signs), **kw)
