# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All wings of the square, as pieces and their places; plain meshes, no Blender. Frame of a piece as in bay.py; place = (x, y, z, turn in degrees, stretch along the front, mirrored), turn 0 looks to +X.
Pillars, corners and house lines from OpenStreetMap (every pillar of the arcades is drawn there), fronts and heights from the laser scan and photos 1240, 116, 142, 1144."""
from bay import *
FLOOR = -6.40; W0 = 3.30; LOW = 2.0         # arcade floor; a white corner as wide as in photo 1240; top of the pedestals
CAP = [(0, 14.06), (.035, 14.08), (.035, 14.18), (0, 14.20), (0, 14.50), *ogee(.01, 14.52, .10, 14.66), (.12, 14.67), (.12, 14.85)]
PED = [(.07, FOOT), (.07, .5), (.05, .53), (.05, 1.78), (.09, 1.82), (.11, 1.90), (.02, 1.98), (0, LOW)]
PARA = [(.05, 16.2), (.05, 16.86), (.02, 16.88), (.02, 17.74), (.05, 17.76), (.07, 17.81), (.10, 17.82), (.10, 17.94), (.07, TOP - .01), (-.1, TOP)]

def shaft(m, path, f, top=True):
    """White pier of full height round the given outline, with pedestal, capital, broken-out cornice and parapet block."""
    c = (lambda p: p) if f else COARSE; sweep(m, path, c(PED), 'wall', False); sweep(m, path, [(0, LOW), (0, 14.06)], 'wall', False); sweep(m, path, c(CAP), 'stone', False)
    if top: sweep(m, path, c(CORNICE), 'crown', False); sweep(m, path, c(PARA), 'crown', False)
def corner(w, f, street=1.19):
    """Outer corner of a block at y = w - .2 of the front; the side street's front lies in the plane y = w - .2 and its first bay starts `street` m behind the corner. Two stepped pilasters to the square, one to the street. The arcade runs on behind it to the side street."""
    m = Mesh(); s = w - .2; path = [(0, 0), (0, .22), (.09, .22), (.09, w * .5), (.20, w * .5), (.20, w), (-street, w), (-street, s)]; shaft(m, path, f); m.add([(o, y, TOP) for o, y in ((-2.2, 0), (.1, 0), (.1, w - .1), (-2.2, w - .1))], [[0, 1, 2, 3]], 'crown')
    moulding(m, STRING if f else COARSE(STRING), 0, .22, 'stone', -1); m.add([(-street, s + d, z) for d, z in STRING], [list(range(len(STRING)))], 'stone'); m.add([(-.45, 0, 16.3), (-.45, s - .45, 16.3), (-.45, s - .45, TOP), (-.45, 0, TOP)], [[3, 2, 1, 0]], 'crown')
    L = s - T; inner = Mesh(); inner.add([(-T, 0, FOOT), (-T, L, FOOT), (-T, L, 7.2), (-T, 0, 7.2)], [[3, 2, 1, 0]], 'wall'); sweep(inner, [(BACK, 0), (BACK, L)], [(.05, FOOT), (.05, .95), (0, PLINTH)], 'wall', False); quad(inner, BACK, 0, L, PLINTH, 7.2, 'wall'); sweep(inner, [(BACK, 0), (BACK, L)], IMPOST if f else COARSE(IMPOST), 'stone', False); sweep(inner, [(-T, L), (-T, 0)], IMPOST if f else COARSE(IMPOST), 'stone', False)
    for a_, b_ in ((-T - PIL, -T), (BACK, BACK + PIL)): inner.add([(a_, .001, FOOT), (b_, .001, FOOT), (b_, .001, ZS), (a_, .001, ZS)], [[3, 2, 1, 0]], 'wall')                                                    # the cut side of the last half pier and its arch
    n = 24 if f else 8; k_ = lambda r: [(CO + r * math.cos(t), .001, ZS + r * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; strip(inner, k_(R), k_(2.2), 'wall')
    n = 20 if f else 8; a = np.linspace(0, math.pi, n + 1); q = lambda y: [((BACK - T) / 2 + 2.205 * math.cos(t), y, ZS + 2.08 * math.sin(t)) for t in a]; strip(inner, q(0), q(L), 'plaster', True); inner.add([(BACK - .4, 0, 0), (.6, 0, 0), (.6, w + .4, 0), (BACK - .4, w + .4, 0)], [[0, 1, 2, 3]], 'arcade'); m.join(inner); turret(m, f, (-1.35, w - 1.60, TOP)); return m
def turret(m, f, at):
    """Ornament of the corners: block with scrolled cheeks and a round eye on every side, bent hood, vase (photos 1144, 1240). 4.9 m."""
    t = Mesh(); c = 'crown'; sq = lambda r: [(r, -r), (r, r), (-r, r), (-r, -r)]; sweep(t, sq(1.45), [(.07, 0), (.07, .18), (0, .24), (0, .44), (-.30, .52)], c)
    half = [(1.36, .48), (1.31, .66), (1.12, .84), (1.03, 1.04), (1.10, 1.17), (1.30, 1.19), (1.43, 1.28), (1.47, 1.43), (1.40, 1.60), (1.24, 1.68), (1.13, 1.72), (1.08, 1.90), (.92, 2.12), (.66, 2.30), (.34, 2.41), (0, 2.45)]; half = half if f else half[::3]; sh = lambda k, h=half: [(y + k * (y > .1), z + k * (z > 2)) for y, z in h] + [(-y - k, z + k * (z > 2)) for y, z in h[::-1] if y > .1]
    prism(t, sh(0), -.95, .95, c, .03 if f else 0); prism(t, [(-y, z) for y, z in sh(0)[::-1]], -.95, -.94, c, front=False); t.add([(-.95, y, z) for y, z in sh(0)], [list(range(len(sh(0))))[::-1]], c)
    if f: [prism(t, sh(.06), a, b, c, .03) or t.add([(a, y, z) for y, z in sh(.06)], [list(range(len(sh(0))))[::-1]], c) for a, b in ((-.62, -.24), (.24, .62))]                  # the ribs of the scrolls
    for g in SIDES:                                                                                                                             # a round eye and a bent hood on the front and the back
        p = Mesh(); n = 20 if f else 6; eye = lambda q: np.array([(q * math.cos(a), 1.42 + q * math.sin(a)) for a in np.linspace(math.tau, 0, n + 1)]); p.add([(.955, *q) for q in eye(.30)[:-1]], [list(range(n))[::-1]], 'hollow')
        if f: ring(p, lambda q: eye(.34 + q), [(-.05, .95), (-.04, 1.0), (.04, 1.04), (.10, 1.03), (.14, .95)], c)
        up = [(y, z) for y, z in half if z > 1.68]; up = up + [(-y, z) for y, z in up[-2::-1]]; q = [[(o, y * k, z + dz) for y, z in up] for o, k, dz in ((.95, .90, -.16), (1.05, .92, -.12), (1.12, 1.0, -.02), (1.12, 1.03, .06), (.95, 1.03, .07))]; [strip(p, a_, b_, c) for a_, b_ in zip(q[1:], q)]
        paste(t, p, lambda v, g=g: v * (g, g, 1))
    k = 8 if not f else 16; lathe(t, [(1.0, 2.40), (.86, 2.70), (.52, 2.88), (.40, 2.98), (.36, 3.10), (.44, 3.18), (.62, 3.30), (.66, 3.42), (.52, 3.56), (.34, 3.72), (.24, 3.92), (.20, 4.10), (.22, 4.30), (.27, 4.46), (.26, 4.62), (.15, 4.78), (0, 4.90)][:: 1 if f else 2] + ([] if f else []), (0, 0, 0), c, k); m.join(t, at)
def pilaster(f):
    """White strip of full height over the joint of two bays (side streets, outer blocks), 1.1 m wide."""
    m = Mesh(); shaft(m, [(-.02, -.55), (.10, -.55), (.10, .55), (-.02, .55)], f); m.add([(.0, -.55, TOP), (.17, -.55, TOP), (.17, .55, TOP), (0, .55, TOP)], [[0, 1, 2, 3]], 'crown'); return m
def infill(m, f, kind):
    """Closed arch of the side streets: big green window with a fan, or a door with an iron fan (photo 1144)."""
    n = 20 if f else 8; o = -.42; z0 = PLINTH + .25 if kind == 'window' else 0; rim = lambda r, o_: [(o_, -A + r, z0 + r * (kind == 'window')), *[(o_, y, z) for y, z in arc_pts(0, ZS, A - r, n)], (o_, A - r, z0 + r * (kind == 'window'))]
    strip(m, rim(.11, o + .10), rim(0, o + .10), 'green'); strip(m, rim(.11, o), rim(.11, o + .10), 'green'); g = arc_pts(0, ZS, A - .1, n); poly = [(-A + .1, z0), (A - .1, z0), *g[::-1].tolist()]
    if kind == 'window':
        box(m, o - .5, .06, -A, A, FOOT, z0, 'wall'); prism(m, poly, o - .02, o, 'pane'); bar = [(-.06, .06, z0, ZS)] + [(s * A * .5 - .03, s * A * .5 + .03, z0, ZS) for s in SIDES]; lev = [z0 + .1, 2.4, 3.6, ZS - .05]
        for a, b, c, d in bar: box(m, o, o + .05, a, b, c, d, 'white')
        for z in lev: box(m, o, o + (.05 if z < ZS - .1 else .12), -A + .1, A - .1, z - .03, z + (.03 if z < ZS - .1 else .08), 'white' if z < ZS - .1 else 'green')
        if f:
            for a in (45, 90, 135): t = math.radians(a); d = np.array([math.cos(t), math.sin(t)]); q = np.array([-d[1], d[0]]) * .025; m.add([(o + .04, *(p + (0, ZS))) for p in (d * .1 + q, d * .1 - q, d * (A - .1) - q, d * (A - .1) + q)], [[0, 1, 2, 3]], 'white')
    else:
        prism(m, poly, o - .02, o, 'green'); box(m, o, o + .1, -A + .1, A - .1, ZS - .1, ZS + .06, 'green')
        if f: [box(m, o, o + .035, *sorted((s * .03, s * (A - .22))), a, b, 'green', .02) for s in SIDES for a, b in ((.2, 1.3), (1.5, 4.7))]; handles(m, o + .035, .09)          # on the flat of the board, not on its bevelled edge
def closed(f, kind='window', cell=1): m = Mesh(); front(m, f); infill(m, f, kind); upper(m, f, cell); crown(m, f); return m
def mouth(f, cell=1): m = Mesh(); front(m, f); upper(m, f, cell); crown(m, f); m.add([(-2.6, -H, 0), (.6, -H, 0), (.6, H, 0), (-2.6, H, 0)], [[0, 1, 2, 3]], 'arcade'); return m
def stop(w, f):
    """Plain end of a wing against the tower, w wide; a glazed iron gate closes the arcade, daylight behind it (photo 342)."""
    m = Mesh(); c = (lambda p: p) if f else COARSE; path = [(0, 0), (0, w)]; sweep(m, path, [(.05, FOOT), (.05, .95), (.0, PLINTH)], 'wall', False); quad(m, 0, 0, w, PLINTH, 7.24, 'wall'); sweep(m, path, c(STRING), 'stone', False); quad(m, 0, 0, w, 7.72, 8.2, 'wall'); quad(m, -.02, 0, w, 8.2, 14.86, 'wall'); sweep(m, path, c(CORNICE), 'crown', False); sweep(m, path, c(PARA), 'crown', False); m.add([(-.45, 0, TOP), (.0, 0, TOP), (0, w, TOP), (-.45, w, TOP)], [[0, 1, 2, 3]], 'crown')
    g = Mesh(); arched_wall(g, -2.4, 2.4, FOOT, 7.3, 0, 1.5, 4.9, 'wall', 14, deep=.4); n = 14; poly = [(-1.5, 0), (1.5, 0), *arc_pts(0, 4.9, 1.5, n)[::-1].tolist()]; prism(g, poly, -.42, -.40, 'day'); quad(g, -.36, -1.5, 1.5, 0, .9, 'green'); [prism(g, [(math.cos(t) * r + s * math.sin(t) * .025, 4.9 + math.sin(t) * r - s * math.cos(t) * .025) for r, s in ((.1, 1), (.1, -1), (1.48, -1), (1.48, 1))], -.40, -.35, 'green') for t in np.radians((45, 90, 135))]; [box(g, -.40, -.33, y - .05, y + .05, 0, 4.9, 'green') for y in (-1.45, -.5, .5, 1.45)]; [box(g, -.40, -.31, -1.5, 1.5, z, z + .12, 'green') for z in (0, .9, 2.6, 4.8)]
    paste(m, g, lambda p: np.c_[CO - p[:, 1], w - .02 + p[:, 0], p[:, 2]]); m.add([(BACK - .4, 0, 0), (.6, 0, 0), (.6, w, 0), (BACK - .4, w, 0)], [[0, 1, 2, 3]], 'arcade'); return m
def niche(f):
    """End of the arcade in the outer blocks: yellow wall, white niche with a figure over a basin (photo 268, seen through the arch). Looks along +y."""
    g = Mesh(); a = .85; hole = (1.30, 4.25, a); n = 14 if f else 6; pierced(g, 0, -2.3, 2.3, FOOT, 7.2, a, [hole], 'field', n); lining(g, a, *hole, -.75, .10, 'wall', n); quad(g, -.75, -a, a, 1.3, 4.25, 'wall'); box(g, 0, .13, -2.3, 2.3, 4.88, 5.2, 'stone', .02 if f else 0); box(g, 0, .55, -1.15, 1.15, FOOT, 1.15, 'wall', .03 if f else 0); box(g, 0, .62, -1.25, 1.25, 1.15, 1.30, 'stone', .02 if f else 0)
    for z, r, h in ((1.45, .30, .18), (1.85, .22, .42), (2.45, .25, .40), (2.95, .13, .17)): ball(g, (-.32, .03 * h, z), (r, r, h), 'stone', 14 if f else 8, 10 if f else 6)
    return paste(Mesh(), g, lambda p: np.c_[CO - p[:, 1], p[:, 0], p[:, 2]])
def sag(y):
    """The west wing sinks half a metre towards the river, with the ground (laser: its top 11.4 in the north, 10.9 at the tower)."""
    return -.5 * np.clip((-726 - np.asarray(y, float)) / 54, 0, 1)
def hip(y0, y1, depth, ends, tile='tile', rd=10., rise=4.9, gables=True):
    """Tiled roof behind the parapets, ridge rd metres behind the front (laser), flat behind it. ends: at which short sides (left, right) the block turns the corner; there the ridge runs on along the side street. gables=False beside the arch, whose roof goes on there: that wall, unseen, drew a dark strip 1.4 m wide on the sunny tiles."""
    m = Mesh(); z = 16.78; e = -.75; u = z + rise; g = rd - .75; r = -rd; bb = r - g; bk = -depth + .6; assert bk < bb, (bk, bb)
    a0, a1 = y0 + .75 * ends[0], y1 - .75 * ends[1]; q0, q1 = a0 + g * ends[0], a1 - g * ends[1]; n0, n1 = q0 + g * ends[0], q1 - g * ends[1]; up = lambda q: m.add(q, [list(range(len(q)))], tile)
    up([(e, a0, z), (e, a1, z), (r, q1, u), (r, q0, u)]); up([(r, q0, u), (r, q1, u), (bb, n1, z), (bb, n0, z)]); up([(bb, n0, z), (bb, n1, z), (bk, n1, z), (bk, n0, z)])
    if ends[1]: up([(e, a1, z), (bk, a1, z), (bk, q1, u), (r, q1, u)]); up([(r, q1, u), (bk, q1, u), (bk, n1, z), (bb, n1, z)]); m.add([(bk, a1, z), (bk, n1, z), (bk, q1, u)], [[0, 1, 2]], 'plaster')
    if ends[0]: up([(bk, a0, z), (e, a0, z), (r, q0, u), (bk, q0, u)]); up([(bk, q0, u), (r, q0, u), (bb, n0, z), (bk, n0, z)]); m.add([(bk, n0, z), (bk, a0, z), (bk, q0, u)], [[0, 1, 2]], 'plaster')
    [m.add([(e, y, z - 1), (bb, y, z - 1), (bb, y, z), (r, y, u), (e, y, z)], [[0, 1, 2, 3, 4][::g_]], 'plaster') for y, g_, h in ((y0, -1, ends[0]), (y1, 1, ends[1])) if gables and not h]
    for f, t in zip(m.f, m.m): p = np.array([m.v[k] for k in f]); assert t != tile or np.cross(p[1] - p[0], p[2] - p[0])[2] > 0, 'roof looks down'
    m.add([(-.40, y0, 16.45), (-.40, y1, 16.45), (e, y1, 16.45), (e, y0, 16.45), (e, y0, z), (e, y1, z)], [[0, 1, 2, 3], [3, 2, 5, 4]], 'plaster'); return m

# ---------------------------------------------------------------- places
class Front:
    """A straight front: a point on it, the turn (0 looks to +X), the level of its floor. at(s): the place of a piece whose axis is s metres to the right of the point."""
    def __init__(s, x, y, turn, z=FLOOR): s.p, s.turn, s.z = (x, y), turn, z
    def at(s, y, stretch=1., mirror=False): a = math.radians(s.turn); return (round(s.p[0] - math.sin(a) * y, 4), round(s.p[1] + math.cos(a) * y, 4), s.z, round(s.turn, 4), stretch, mirror)
KINDS = 'glass door window door door glass window door glass door door window door glass glass door window glass door window door'.split()
def layout():
    """[(piece, place)]: bay_door ... = bay with that back wall; corners by their width; every second pier carries a lion. Also the runs of the roofs."""
    out, roofs, runs = [], [], []; n_ = [0]          # runs: (front, from, to, pitch, kind) with from < to, for the light version
    def bays(F, y, n, pitch=P, step=1, lions=True):
        for i in range(n):
            kind = KINDS[(n_[0] * 5 + i) % len(KINDS)]; out.append((f'bay_{kind}', F.at(y + step * i * pitch, round(pitch / P, 4))))
            if i % 4 == 1 and i < n - 1: out.append(('lantern', F.at(y + step * (i + .5) * pitch)))          # every fourth arch (268)
            if i % 5 == 2 and kind != 'window': out.append(('notice_door' if kind == 'door' else 'notice_wall', F.at(y + step * i * pitch)))
            if lions and i % 2 == 0 and i < n - 1: out.append(('lion', F.at(y + step * (i + .5) * pitch)))
        runs.append((F, *sorted((y - step * pitch / 2, y + step * (n - .5) * pitch)), pitch, 'front')); n_[0] += 1
    def side(F, right, w, n):
        """The street round the corner: the arcade's mouth, a white strip, closed bays."""
        a = math.radians(F.turn); sg = 1 if right else -1; cy = F.at(sg * w)[:2]                       # the corner on the line of the front
        G = Front(cy[0] - sg * .2 * -math.sin(a), cy[1] - sg * .2 * math.cos(a), F.turn + sg * 90, F.z); k = sg                 # its plane lies .2 behind the corner; from the corner it runs to the right (right corner) or left
        out.append(('mouth', G.at(k * (1.19 + H)))); out.append(('pilaster', G.at(k * (1.19 + P)))); [out.append((('closed_window', 'closed_window', 'closed_door')[i % 3], G.at(k * (1.19 + P * 1.5 + i * P)))) for i in range(n)]; out.append(('pilaster', G.at(k * (1.19 + P * (n + 1))))); runs.append((G, *sorted((k * 1.19, k * (1.19 + P))), P, 'mouth')); runs.append((G, *sorted((k * (1.19 + P), k * (1.19 + P * (n + 1)))), P, 'side')); return G
    t = -math.degrees(math.atan2(2.9, 118.1)); w = Front(-70.24, -655.83, t); p = 4.542; bays(w, 0, 28, p, -1); e = p / 2; f = Front(*w.at(e)[:2], t); out.append(('corner', f.at(0, round(3.87 / W0, 4)))); side(f, True, 3.87, 5); out.append(('stop', Front(*w.at(-27.5 * p)[:2], t).at(-1.35))); roofs.append((w, -27.5 * p - 1.3, e + 3.6, 28.5, (0, 1), 'tile', 13.9, 4.9))
    t = 180 - math.degrees(math.atan2(1.8, 117.9)); q = Front(122.72, -659.10, t); p = 4.533; bays(q, 0, 28, p); f = Front(*q.at(-p / 2)[:2], t); out.append(('corner', f.at(0, round(3.80 / W0, 4), True))); G = side(f, False, 3.80, 5); s = -(1.19 + P * 6); p2 = 4.21; out += [(k, G.at(s - (i + .5) * p2, round(p2 / P, 4))) for i, k in enumerate(('closed_door', 'closed_window'))] + [('pilaster', G.at(s - 2 * p2))]; runs.append((G, s - 2 * p2, s, p2, 'side')); out.append(('stop', Front(*q.at(27.5 * p)[:2], t).at(1.35, 1., True)))          # two bays more to Rua da Alfandega: the ministry goes on there, our block ends at x 159.6; roofs.append((q, -p / 2 - 3.6, 27.5 * p + 1.3, 37.5, (1, 0), 'tile', 9.8, 5.0))
    A_ = lambda u, v=-4.2: (26.37 + u * math.cos(math.radians(1)) + v * math.sin(math.radians(1)), -633.75 - u * math.sin(math.radians(1)) + v * math.cos(math.radians(1)))          # frame of the arch
    N = Front(*A_(0), -91., -6.35); U = 16.5; end = U + 10 * P
    bays(N, U + H, 10); f = Front(*N.at(end)[:2], -91., -6.35); out.append(('corner', f.at(0, round(3.25 / W0, 4)))); side(f, True, 3.25, 5); roofs.append((N, U, end + 3.0, 29, (0, 1), 'tile_new', 10., 4.85, False))
    bays(N, -U - H, 10, P, -1); f = Front(*N.at(-end)[:2], -91., -6.35); out.append(('corner', f.at(0, round(3.9 / W0, 4), True))); side(f, False, 3.9, 5); roofs.append((N, -end - 3.6, -U, 29, (1, 0), 'tile_old', 10., 4.85, False))
    f = Front(106.3 + 3.8, -639.55, -90.6, -6.3); bays(f, 4.35 / 2, 3, 4.35, lions=False); out.append(('corner', f.at(0, round(3.8 / W0, 4), True))); side(f, False, 3.8, 3); runs.append((f, 13.05, 13.05 + P, P, 'side')); out.append(('pilaster', f.at(13.05))); out.append(('niche', f.at(13.0, 1., True))); out.append(('closed_door', f.at(13.05 + H))); out.append(('pilaster', f.at(13.05 + P))); roofs.append((f, -3.5, 13.05 + P, 21, (1, 0), 'tile', 9., 6.0))
    f = Front(-53.3 - 3.8, -636.75, -89.4, -6.3); bays(f, -4.45 / 2, 3, 4.45, -1, False); out.append(('corner', f.at(0, round(3.8 / W0, 4)))); side(f, True, 3.8, 8); runs.append((f, -13.35 - 5 * P, -13.35, P, 'side')); out.append(('pilaster', f.at(-13.35))); out.append(('niche', f.at(-13.3))); [out.append((('closed_door', 'closed_window', 'closed_window')[i % 3], f.at(-13.35 - H - i * P))) for i in range(5)]; out.append(('pilaster', f.at(-13.35 - 5 * P))); roofs.append((f, -13.35 - 5 * P, 3.5, 43.5, (0, 1), 'tile', 9., 3.9))
    return out, roofs, runs
def pieces(f):
    """Every shape once."""
    return {**{f'bay_{k}': (lambda k=k, c=c: near_bay(f, k, c)) for c, k in enumerate(('glass', 'door', 'window'))}, 'corner': lambda: corner(W0, f), 'mouth': lambda: mouth(f, 5), 'closed_window': lambda: closed(f, 'window', 6), 'closed_door': lambda: closed(f, 'door', 9), 'pilaster': lambda: pilaster(f), 'stop': lambda: stop(1.35, f), 'niche': lambda: niche(f), 'lantern': lambda: lantern(f), 'notice_door': lambda: notice(f, 'door'), 'notice_wall': lambda: notice(f, 'wall')}
def near_bay(f, kind, cell): m = shell(f, cell * 3 + 1); back(m, f, kind, cell * 3 + 3); floor(m); return m
def lantern(f):
    """The wrought-iron lantern of the small objects session (parts/props), hung from the crown of an arch across the arcade (photos 268, 122)."""
    sys.path.append(str(ARCH.parent / 'props')); import street_props as sp
    me = sp.arcade_lantern(far=not f); kind = ['lamp' if 'glass' in q.name else '' if 'paint' in q.name else 'iron' for q in me.materials]; v = [(CO + p.co.x, p.co.y, ZS + R + p.co.z) for p in me.vertices]; m = Mesh()          # '': the bulb, hidden by our solid milky panes
    for k in ('iron', 'lamp'): m.add(v, [list(p.vertices) for p in me.polygons if kind[p.material_index] == k], k, True)
    return m.split(lambda k, c: 0)[0]          # without the corners nobody uses
def notice(f, kind):
    """Paper without names: two sheets taped to a closed door, or a framed sheet on the yellow strip beside the opening."""
    m = Mesh(); line = lambda o, y, w, z, n: [box(m, o, o + .001, y, y + w * (.62 if i % 4 == 3 else 1), z - .032 * i - .005, z - .032 * i, 'iron') for i in range(n)] if f else None
    if kind == 'door':
        o = BACK - .28 + .042
        for y, z in ((.24, 1.60), (-.50, 1.52)): box(m, o, o + .002, y, y + .21, z, z + .297, 'white'); line(o + .002, y + .03, .15, z + .26, 7)
    else: box(m, BACK, BACK + .025, 1.31, 1.69, 1.42, 1.94, 'iron', .004 if f else 0); box(m, BACK + .025, BACK + .027, 1.335, 1.665, 1.445, 1.915, 'white'); line(BACK + .027, 1.38, .24, 1.86, 12)
    return m
def placed(m, part, place):
    x, y, z, turn, k, mirror = place; a = math.radians(turn); c, s = math.cos(a), math.sin(a); k = -k if mirror else k; west = x < -60 and y < -650
    def put(v): Y = y + s * v[:, 0] + c * v[:, 1] * k; return np.c_[x + c * v[:, 0] - s * v[:, 1] * k, Y, z + v[:, 2] + (sag(Y) if west else 0)]
    return paste(m, part, put, mirror)
def whole(f=False, only=None):
    lib = {k: g() for k, g in pieces(f).items()}; lib['lion'] = lion(); m = Mesh(); L, R_, _ = layout()
    for n, p in L: placed(m, lib[n], p)
    for F, *q in R_: placed(m, hip(*q), F.at(0))
    return m, lib, L
if __name__ == '__main__':
    from collections import Counter
    for f in (True, False): lib = {k: g() for k, g in pieces(f).items()}; print('fine' if f else 'coarse', {k: tris(m) for k, m in lib.items()}, sum(tris(m) for m in lib.values()))
    L, *_ = layout(); print(len(L), Counter(n for n, _ in L)); at = np.array([p[:2] for n, p in L if n.startswith('bay')]); d = np.linalg.norm(at[:, None] - at[None], axis=2) + 99 * np.eye(len(at)); assert d.min() > 4.3, d.min()             # no bay on top of another
