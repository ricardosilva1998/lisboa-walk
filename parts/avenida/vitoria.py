# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Former Hotel Vitória (Cassiano Branco, 1936), Avenida da Liberdade 170, as in 2022 without flags, party letters or posters. Measures and sources: vitoria.md.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/vitoria.py                 vitoria.blend, vitoria.glb, vitoria_far.glb
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/vitoria.py -- --far        only vitoria_far.glb
... -- [--far] [--glb] --shot 03,front,05,avenue [--round 1] [--res 1280] [--seconds 14]      also pictures of the exported file, shots/vitoria-<nn>-<name>.jpg; --glb: only the pictures, nothing is built
Everything is drawn in one frame: o metres out from the house line (u = 48 - o), y = 320 - s (southwards, to the right seen from the avenue), z up."""
import math, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / 'parts/carmo'), str(ROOT / 'parts/buildings'), str(HERE)]
from kit import FAR, L, Mesh, box, tube, lathe
import mesh as K, mats, map as M
TEX = HERE / 'tex'; ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = lambda k, d=None: ARG[ARG.index(k) + 1] if k in ARG else d
RND = np.random.default_rng(1936)

# ---- measures, metres (solved from eight photos against map and laser: vitoria.md)
F, R, N, E = .29, -.91, -.1, 7.46                                   # block face, wall behind the balconies, ends of the block
FOOT, Z0 = 15.2, 20.42                                              # walls reach 0.9 m or more under the pavement; underside of the block
BB, BT = (21.19, 24.59, 28.04, 31.52), (22.09, 25.49, 28.91, 32.39) # balconies: underside, top of the parapet
RH = (23.65, 27.06, 30.50, 33.98)                                   # window heads behind them
FB, FT = (22.09, 25.54, 28.98, 32.46), (23.76, 27.19, 30.65, 34.13) # stone frames in the block
TZ = ((.30, .43, .55), (.30, .44, .58), (.31, .45, .60), (.25, .39, .56))                          # three tubes on each parapet
ATT, DR0, DR1, TOP = 36.38, 35.01, 36.47, 35.5                      # attic wall, roof drum, terrace
CB, CS, CT = 34.85, 39.75, 40.05                                    # crown: underside, underside of its cornice, top
BALC, DRUM = (.71, (-.50, 16.08), 1.93), (R, (-.55, 16.13), 2.0)    # straight face, circle
SL = .0776; south = lambda o: 16.98 + SL * (R - o)                  # the south wall is not square to the front
BLUE, WHITE, DARK, STEEL, PLA = (.055, .125, .30), (.74, .75, .75), (.030, .030, .032), (.60, .60, .59), (.66, .60, .50)
dark = lambda t, k: tuple(x * k for x in t); ONE = (1, 1, 1)
_z = np.load(HERE / 'cache/height.npz'); _Z, _c = _z['z'], _z['corner']
pav = lambda y, o=1.: float(_Z[int((320 - y - _c[0]) / _c[2]), int((48 - o - _c[1]) / _c[2])]) + .12

def materials():
    o = {}
    def m(n, **k): o[n] = mats._material('vt_' + n, **k); o[n].use_backface_culling = True
    m('bulb', col=(.95, .90, .80), rough=.4, emit=(1, .86, .66, .8))                                # lamp glasses, switched on: the only thing that gives off light
    if FAR: m('wall', rough=.7, tint=True); return o
    m('pink', img='vitoria_pink', rough=.55, tint=True, tex=TEX); m('grey', img='vitoria_grey', rough=.42, tint=True, tex=TEX); m('wall', img='plaster', rough=.85, tint=True); m('paint', rough=.42, tint=True)
    m('metal', rough=.26, metal=1, tint=True); m('glass', img='interiors', rough=.05, ior=1.5, tint=True); m('print', img='vitoria_print', rough=.5, tex=TEX); m('blind', img='vitoria_print', rough=.06, tex=TEX)
    m('runs', img='tivoli_runs', rough=.95, tex=TEX); r = o['runs']; nt = r.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t.image.alpha_mode = 'CHANNEL_PACKED'; nt.links.new(t.outputs['Alpha'], nt.nodes['Principled BSDF'].inputs['Alpha']); r.surface_render_method = 'BLENDED'
    return o
SIZE = dict(pink=4., grey=2., wall=4.)
def autouv(mat):
    s = SIZE.get(mat, 1.)
    def f(c, n): u = np.where(np.abs(n[:, 0]) >= np.abs(n[:, 1]), c[:, 1], c[:, 0]); return np.where((np.abs(n[:, 2]) > .93)[:, None], c[:, [1, 0]], np.c_[u, c[:, 2]]) / s
    return f

# ---- small vocabulary
def bar(m, o0, o1, y0, y1, z0, z1, mat='grey', tint=ONE, back=False): return box(m, o0, o1, y0, y1, z0, z1, mat, 0, back, tint)
def face(m, o, y0, y1, z0, z1, mat='pink', tint=ONE, uv=None): return m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat, tint=tint, uv=uv)
def on(m, a, b, draw):
    """Draws a wall seen from outside along the plan line a to b (left to right); draw(mesh, length)."""
    a, b = np.array(a, float), np.array(b, float); n = float(np.hypot(*(b - a))); d = (b - a) / n; t = Mesh(); draw(t, n); t.v = [(a[0] + d[0] * y + d[1] * o, a[1] + d[1] * y - d[0] * o, z) for o, y, z in t.v]; m.join(t); return m
def slabs(m, y0, y1, z0, z1, hs=(), mat='pink', o=0., w=1.55, h=.86, tint=ONE, vary=.05, joint=.90, z_=None):
    """Stone facing cut into slabs of w x h, each with its own tone and its own piece of the picture, with hairline joints; hs: openings (y0, y1, z0, z1)."""
    if FAR: w = h = 99
    base = z0 if z_ is None else z_; zs = [z0, *[z for z in base + h * np.arange(1, 60) if z0 + .06 < z < z1 - .06], z1]; S = SIZE[mat]
    for r, (a, b) in enumerate(zip(zs, zs[1:])):
        ys = [y0, *[y for y in y0 - w + w * (.5 if r % 2 else 0) + w * np.arange(1, 60) if y0 + .12 < y < y1 - .12], y1]
        for c, d in zip(ys, ys[1:]):
            k = 1 + (RND.uniform(-vary, vary) if not FAR else 0); t = tuple(x * k for x in tint); p = RND.uniform(0, 1, 2) if not FAR else (0, 0); C = sorted({c, d, *[q for g in hs for q in g[:2] if c < q < d]}); Z = sorted({a, b, *[q for g in hs for q in g[2:4] if a < q < b]})
            free = [[not any(g[0] < (q + s) / 2 < g[1] and g[2] < (u + v) / 2 < g[3] for g in hs) for u, v in zip(Z, Z[1:])] for q, s in zip(C, C[1:])]
            for i, (q, s) in enumerate(zip(C, C[1:])):
                j = 0
                while j < len(Z) - 1:
                    if not free[i][j]: j += 1; continue
                    e = j
                    while e < len(Z) - 1 and free[i][e]: e += 1
                    face(m, o, q, s, Z[j], Z[e], mat, t, [(p[0] + x / S, p[1] + z / S) for x, z in ((q, Z[j]), (s, Z[j]), (s, Z[e]), (q, Z[e]))]); g = .004
                    if not FAR and j == 0 and r: face(m, o + .003, q, s, a - g / 2, a + g / 2, mat, dark(t, joint))
                    if not FAR and i == 0 and c > y0: face(m, o + .003, c - g / 2, c + g / 2, Z[j], Z[e], mat, dark(t, joint))
                    j = e
def reveal(m, o, h, deep, mat='pink', tint=ONE, skip=()):
    """Inner faces of an opening; skip: sides left out (0 foot, 1 right, 2 head, 3 left)."""
    a, b, c, d = h; q = [(a, c), (b, c), (b, d), (a, d)]; m.add([(o, *p) for p in q] + [(o - deep, *p) for p in q], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4) if i not in skip], mat, tint=[dark(tint, .97)] * 4 + [dark(tint, .85)] * 4)
def plate(m, p, z, mat='pink', tint=ONE, down=False):
    f = []
    for a, b, c in tessellate_polygon([[Vector((*q, 0)) for q in p]]):
        s = (p[b][0] - p[a][0]) * (p[c][1] - p[a][1]) - (p[b][1] - p[a][1]) * (p[c][0] - p[a][0])
        if abs(s) > 1e-9: f.append([a, b, c] if (s > 0) != down else [a, c, b])
    m.add([(*q, z) for q in p], f, mat, tint=tint)
def sheet(m, p, q, z0, z1, mat='pink', tint=ONE, vary=0.):
    """Upright strip from plan line p at z0 to plan line q at z1; its face looks to the right of the direction of travel turned out (as in on); vary: every facet is its own stone."""
    n = len(p)
    if FAR or not vary: return m.add([(*a, z0) for a in p] + [(*a, z1) for a in q], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], mat, False, tint)
    for i in range(n - 1): k = 1 + RND.uniform(-vary, vary); u = RND.uniform(0, 1, 2); w = math.dist(p[i], p[i + 1]) / SIZE[mat]; h = (abs(z1 - z0) + math.dist(p[i], q[i])) / SIZE[mat]; m.add([(*p[i], z0), (*p[i + 1], z0), (*q[i + 1], z1), (*q[i], z1)], [[0, 1, 2, 3]], mat, False, dark(tint, k), [(u[0], u[1]), (u[0] + w, u[1]), (u[0] + w, u[1] + h), (u[0], u[1] + h)])
def disc(m, c, r, z0, z1, mat, tint=ONE): n = L(40, 14); lathe(m, [(r, z0), (r, z1)], (*c, 0), mat, n, tint); p = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.arange(n) * math.tau / n]; m.add([(*q, z1) for q in p], [list(range(n))], mat, tint=tint); m.add([(*q, z0) for q in p], [list(range(n))[::-1]], mat, tint=dark(tint, .95))
def post(m, c, r, z0, z1, mat, tint=ONE): lathe(m, [(r, z0), (r, z1)], (*c, 0), mat, L(24, 8), tint)
def glass(m, o, y0, y1, z0, z1, cell=(2, 1), k=1.): a, b = cell[0] / 4, cell[1] / 4; face(m, o, y0, y1, z0, z1, 'glass', (k, k, k) if not FAR else (.03, .033, .036), [(a + .005, b + .005), (a + .245, b + .005), (a + .245, b + .245), (a + .005, b + .245)])
def shutter(m, o, y0, y1, z0, z1): h = (z1 - z0) / .055 / 48; face(m, o, y0, y1, z0, z1, 'print', ONE, [(.02, 1 - h), (.19, 1 - h), (.19, 1), (.02, 1)]); L(1, 0) and bar(m, o - .01, o + .012, y0, y1, z0 - .035, z0, 'paint', WHITE)
def blinds(m, o, y0, y1, z0, z1, y_=0.): a = .232 + ((y0 - y_) / 3.45 % .5) * .76; b = min(a + (y1 - y0) / 3.45 * .76, .995); face(m, o, y0, y1, z0, z1, 'blind', ONE, [(a, .02), (b, .02), (b, .99), (a, .99)])
def frame(m, o, y0, y1, z0, z1, w, t, tint=BLUE, ys=(), zs=()):
    """Window frame standing t in front of o, with bars at ys and zs."""
    if FAR: return
    [bar(m, o, o + t, a, b, z0, z1, 'paint', tint) for a, b in ((y0, y0 + w), (y1 - w, y1), *[(y - w / 2, y + w / 2) for y in ys])]; [bar(m, o, o + t * .9, y0 + w, y1 - w, a, b, 'paint', tint) for a, b in ((z0, z0 + w), (z1 - w, z1), *[(z - w / 2, z + w / 2) for z in zs])]
def leaf(m, o, y0, y1, z0, z1, down, cell):
    """One window: roller shutter let down by the share down, dark glass in a blue frame under it."""
    z = z1 - (z1 - z0) * down
    if down < 1: glass(m, o, y0, y1, z0, z, cell); frame(m, o, y0, y1, z0, z + .04, .04, .03)
    if down > 0: shutter(m, o + (.05 if not FAR else .02), y0, y1, max(z, z0 + (.036 if down >= 1 else 0)), z1)

def bent(p, r):
    """The line p with its corners rounded to radius r or so."""
    p = np.asarray(p, float); q = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): u, v = b + (a - b) * min(.5, r / np.linalg.norm(a - b)), b + (c - b) * min(.5, r / np.linalg.norm(c - b)); q += [(1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * v for t in np.linspace(0, 1, 6)]
    return q + [p[-1]]
# ---- plan of the balconies and of the roof drum: a straight face that runs into a circle
def ring(kind, d=0.):
    """Outer line of a balcony or of the attic and drum, moved out by d, from the block round to the south wall."""
    B, c, r = kind; r += d; o = B + d; kink = -math.acos((o - c[0]) / r)
    if kind is BALC: n = L(6, 2); q = [(F - .02, 6.47 - d)] + [(.33 + (.38 + d) * math.sin(a), 6.85 - (.38 + d) * math.cos(a)) for a in np.linspace(0, math.pi / 2, n + 1)]
    else: q = [(o, E - .02)]
    y0, y1 = q[-1][1], c[1] + r * math.sin(kink); q += [(o, y) for y in np.linspace(y0, y1, L(9, 1) + 1)[1:-1]]
    t = next(a for a in np.arange(math.pi / 2, math.pi * 1.2, .005) if c[1] + r * math.sin(a) < south(c[0] + r * math.cos(a))) + .02
    return q + [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(kink, t, L(24, 8) + 1)]
def at(p, y=None, deg=None, c=None):
    """Point of the line p at height y on its straight part, or in the direction deg from the centre c."""
    if y is not None: i = next(i for i in range(len(p) - 1) if p[i][1] <= y <= p[i + 1][1] and p[i + 1][0] > p[0][0] - .3); k = (y - p[i][1]) / max(p[i + 1][1] - p[i][1], 1e-6); return tuple(np.array(p[i]) * (1 - k) + np.array(p[i + 1]) * k)
    w = math.radians(deg); r = math.dist(p[-8], c); return c[0] + r * math.cos(w), c[1] + r * math.sin(w)
def rails(m, kind, z0, tubes, top, hand):
    """Chrome tubes on short brackets round the parapet, handrail on thin posts above it."""
    if FAR: return
    p, w, h = ring(kind, .115), ring(kind, 0), ring(kind, -.07); c = kind[1]; sp = [dict(y=y) for y in ((9.1, 11.58, 13.9) if kind is BALC else (7.9, 10., 12., 13.6))] + [dict(deg=a, c=c) for a in (-38, 5, 48, 92)]
    for z in tubes: tube(m, [(*q, z) for q in p], .027, 'metal', 8, tint=STEEL)
    tube(m, [(*q, hand) for q in h], .022, 'metal', 8, tint=STEEL)
    for s in sp + ([dict(y=6.86)] if kind is BALC else []):
        a, b, e = at(p, **s), at(w, **s), at(h, **s); [tube(m, [(*b, z - .03), (*a, z)], .010, 'metal', 4, tint=dark(STEEL, .6)) for z in tubes]; tube(m, [(*e, top - .02), (*e, hand)], .011, 'metal', 5, tint=STEEL)
def parapet(m, kind, z0, z1, floor, back, tubes):
    """Slab with a solid parapet; back: rest of its outline (o, y) from the south wall back to the start."""
    p, q = ring(kind), ring(kind, -.14)
    if FAR: a, b = tubes[0] - .06, tubes[-1] + .06; sheet(m, p, p, z0, a); sheet(m, p, p, a, b, tint=(.70, .71, .73)); sheet(m, p, p, b, z1)
    else: sheet(m, p, p, z0, z1, vary=.075)
    m.add([(*a, z1) for a in p] + [(*a, z1) for a in q], [[i, i + 1, len(p) + i + 1, len(p) + i] for i in range(len(p) - 1)], 'pink', tint=dark(ONE, .95)); sheet(m, q[::-1], q[::-1], floor, z1, tint=dark(ONE, .9)); plate(m, p + back, z0, down=True, tint=dark(ONE, .93)); plate(m, q + back, floor, tint=(.72, .72, .70))
def balconies(m):
    for k in range(4):
        i = R if k else -1.6; parapet(m, BALC, BB[k], BT[k], BB[k] + .24, [(R, 16.98), *([(i, 16.98), (i, E)] if not k else []), (R, E), (F - .02, E)], [BB[k] + t for t in TZ[k]])
        if not FAR:                                                 # joints of the slabs under the balcony
            for y in np.arange(8.4, 16, 1.27): m.add([(R, y, BB[k] - .003), (.70, y, BB[k] - .003), (.70, y + .005, BB[k] - .003), (R, y + .005, BB[k] - .003)], [[3, 2, 1, 0]], 'pink', tint=dark(ONE, .78))
        post(m, (-.55, 16.19), .375, BB[k] + .2, (BB[k + 1] if k < 3 else DR0) + .02, 'pink')
def balcony_rails(m): [rails(m, BALC, BB[k], [BB[k] + t for t in TZ[k]], BT[k], BT[k] + .24) for k in range(4)]
def attic(m):
    tz = (35.40, 35.62, 35.84, 36.05); p = ring(DRUM); i = next(j for j, q in enumerate(p) if q[0] > R + .01); d = p[i - 1:]; q = ring(DRUM, -.2); back = [(-3.2, south(-3.2)), (-3.2, 14.)]
    if FAR: a, b = tz[0] - .06, tz[-1] + .06; sheet(m, d, d, DR0, a); sheet(m, d, d, a, b, tint=(.70, .71, .73)); sheet(m, d, d, b, DR1); face(m, R + .01, E, d[0][1], a, b, tint=(.70, .71, .73))
    else: sheet(m, d, d, DR0, DR1, vary=.075); rails(m, DRUM, DR0, tz, DR1, 36.72)
    e = [(o, y) for o, y in q[i - 1:]]; k = len(d); m.add([(*a, DR1) for a in d] + [(*a, DR1) for a in e], [[j, j + 1, k + j + 1, k + j] for j in range(k - 1)], 'pink', tint=dark(ONE, .95)); sheet(m, e[::-1], e[::-1], TOP, DR1, tint=dark(ONE, .9)); plate(m, d + [(-3.2, 16.9), (R - .1, 14.)], DR0, down=True, tint=dark(ONE, .93)); plate(m, e + [(-3.2, 16.9), (R - .3, 14.2)], TOP + .01, tint=(.6, .6, .6))
    m.add([(R, E, ATT), (R, d[0][1], ATT), (R - .2, d[0][1] + .2, ATT), (R - .2, E, ATT)], [[0, 1, 2, 3]], 'pink'); m.add([(R - .2, E, TOP), (R - .2, d[0][1] + .2, TOP), (R - .2, d[0][1] + .2, ATT), (R - .2, E, ATT)], [[3, 2, 1, 0]], 'pink')
    disc(m, (-.51, 16.14), 2.08, 38.69, 39.03, 'pink'); bar(m, -.705, -.395, 15.975, 16.285, TOP, 38.7, 'pink', back=True)            # round roof over the drum on one post, and the strip that ties it to the terrace behind
    s = [(-2.0, 17.0), (-4.4, 17.12), (-17.4, 18.1), (-17.8, 17.2), (-17.2, 16.15), (-6.5, 15.2), (-2.5, 14.9), (-1.6, 14.85)][::-1]; plate(m, s, 39.02); plate(m, s, 38.70, down=True, tint=dark(ONE, .93)); g = s if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(s, s[1:] + s[:1])) < 0 else s[::-1]; g = g[::-1]; sheet(m, g + g[:1], g + g[:1], 38.70, 39.02)
    for o in (-5.2, -8.6, -12., -15.5): FAR or tube(m, [(o, 16.4, TOP), (o, 16.4, 38.72)], .035, 'paint', 6, tint=(.05, .14, .10))        # thin green props

# ---- wall behind the balconies, with the windows round the south corner
DOWN = (((1, 1), (1, 1)), ((.45, 0), (.6, .4)), ((.9, .9), (1, 1)), ((.8, .8), (.9, .9)))                # share of each roller shutter that is let down
def holes(k): lo = BT[k] - .4; return [(8.23, 10.96, lo, RH[k]), (11.56, 12.61, BB[k] + .24, RH[k]), (13.18, 15.85, lo, RH[k]), (16.30, 16.98, BB[k] + .24, RH[k])]
def recess(m):
    slabs(m, E, 16.98, BB[0] - .02, ATT, [h for k in range(4) for h in holes(k)], o=R, z_=BB[0] - .42)
    for k in range(4):
        a, d, b, c = holes(k)
        for (y0, y1, z0, z1), dn, ce in ((a, DOWN[k][0], (2, 1)), (b, DOWN[k][1], (0, 0))):
            reveal(m, R, (y0, y1, z0, z1), .28); y = (y0 + y1) / 2; [leaf(m, R - .24, p, q, z0, z1, s, ce) for p, q, s in ((y0, y - L(.02, 0), dn[0]), (y + L(.02, 0), y1, dn[1]))]; FAR or bar(m, R - .24, R - .14, y - .025, y + .025, z0, z1, 'paint', WHITE)
        reveal(m, R, d, .24); glass(m, R - .20, *d, (2, 3)); frame(m, R - .20, *d, .06, .05, BLUE, zs=(d[3] - .55,))
        reveal(m, R, c, .30, skip=(1,)); face(m, R - .28, c[0], 16.98 - .24, c[2], c[3], 'paint', dark(BLUE, .8)); FAR or [bar(m, R - .28, R - .268, y, y + .012, c[2], c[3], 'paint', dark(BLUE, .5)) for y in np.arange(16.36, 16.7, .055)]
    on(m, (F, E), (R, E), lambda t, n: slabs(t, 0, n, Z0, CB + .02, z_=BB[0] - .42))
def sidewall(m):
    """South wall: marble round the corner windows, plain plaster behind, small windows; it stands on lower ground at the back."""
    a, b = (R, south(R)), (-26.1, south(-26.1)); W = [(6.3, 7.2), (9.15, 10.5), (12.4, 13.9)]; h = [(p, q, z - 1.5, z) for z in (23.7, 27.1, 30.5, 34.0) for p, q in W] + [(9.15, 10.5, 18.8, 20.8)]
    def f(t, n):
        c = [(0, 2.13, BB[k] + .24, RH[k]) for k in range(4)]; slabs(t, 0, 2.29, BB[0] - .75, ATT, c, w=1.2, z_=BB[0] - .42); slabs(t, 0, 2.29, FOOT - 1., BB[0] - .75, mat='grey', w=1.2, h=.62)
        for k in range(4): z0, z1 = c[k][2:]; reveal(t, .0, (0, 2.13, z0, z1 - .004), .30, skip=(3,)); face(t, -.27, .27, 2.13, z0, z1, 'print', ONE, [(.02, .1), (.19, .1), (.19, .98), (.02, .98)]); FAR or bar(t, -.30, -.22, .24, .30, z0, z1, 'paint', WHITE)
        slabs(t, 2.29, n, 9.8, ATT, h, 'wall', w=99, h=99, tint=PLA)
        for y0, y1, z0, z1 in h: reveal(t, 0, (y0, y1, z0, z1), .16, 'wall', PLA); leaf(t, -.15, y0, y1, z0, z1, float(RND.choice([0, 0, 0, .45])) if z0 > 21 else 0, (2, 1)); FAR or bar(t, 0, .06, y0 - .06, y1 + .06, z0 - .06, z0, 'grey')
        if not FAR: tube(t, [(.055, 6.0, 35.6), (.055, 11.5, 34.55), (.055, 11.75, 34.3), (.055, 11.75, 12.)], .05, 'paint', 8, tint=(.55, .52, .46)); [bar(t, 0, .38, y, y + .82, z, z + .58, 'paint', (.62, .61, .57)) for y, z in ((7.9, 31.4), (7.8, 27.9), (11.95, 24.6))]
    on(m, a, b, f)

# ---- the closed block on the left and its crown
PANE = [(1.02, 2.22), (2.26, 3.52), (3.79, 5.06), (5.10, 6.15)]; BLK = ((.65, .45, 1, .5), (1, 1, 1, .72), (.75, .6, 1, 1), (1, 1, 1, .55))
def block(m):
    hs = [(1.0, 6.17, FB[k] + .16, FT[k] - .16) for k in range(4)]; slabs(m, N, E, Z0, CB + .02, hs, o=F, z_=Z0 - .34, w=1.7)
    on(m, (-1., N + .03), (F, N), lambda t, n: slabs(t, 0, n, FOOT, CB + .02, w=9)); m.add([(-1.75, N, Z0), (-1.75, E, Z0), (F, E, Z0), (F, N, Z0)], [[0, 1, 2, 3]], 'pink', tint=dark(ONE, .9))
    for k in range(4):
        a, b, f = FB[k], FT[k], F + .12; [bar(m, 0, f, *q) for q in ((.78, 6.34, a, a + .17), (.78, 6.34, b - .17, b), (.78, 1.02, a + .17, b - .17), (6.15, 6.34, a + .17, b - .17))]
        for (y0, y1), s in zip(PANE, BLK[k]): leaf(m, .03, y0, y1, a + .17, b - .17, s, (2, 1) if k % 2 else (2, 3))
        post(m, (.20, 3.655), .14, a + .16, b - .16, 'grey'); m.add([(.02, 1.0, a + .1), (.02, 6.2, a + .1), (.02, 6.2, b - .1), (.02, 1.0, b - .1)], [[0, 1, 2, 3]], 'paint', tint=DARK)
        FAR or [bar(m, .03, .13, y - .02, y + .02, a + .17, b - .17, 'paint', WHITE) for y in (2.24, 5.08)]
arc = lambda y: .33 + .67 * ((y - 3.6) / 3.85) ** 2
def curved(m, y0, y1, d0, d1, z0, z1, mat='grey', tint=ONE, vary=0., back=False, cap=True):
    """Bar that follows the hollow curve of the crown, from depth d0 to d1 (measured from its face)."""
    ys = np.linspace(y0, y1, max(1, round((y1 - y0) / L(.55, 1.3))) + 1); a, b = [(arc(y) + d1, y) for y in ys], [(arc(y) + d0, y) for y in ys]; n = len(ys); sheet(m, a, a, z0, z1, mat, tint, vary); m.add([(*q, z) for z in (z0, z1) for l in (b, a) for q in l], [f for i in range(n - 1) for f in ([i, i + 1, n + i + 1, n + i], [2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1])], mat, tint=dark(tint, .95)); back and sheet(m, b[::-1], b[::-1], z0, z1, mat, tint)
    if cap: m.add([(*l[i], z) for i in (0, -1) for l in (b, a) for z in (z0, z1)], [[0, 2, 3, 1], [4, 5, 7, 6]], mat, tint=tint)
WL, WR, CW = (.60, 3.42), (3.66, 6.40), (36.14, 37.26)
def crown(m):
    for a, b in ((N, WL[0]), (WR[1], E)): curved(m, a, b, -.25, 0, CB, CS + .01, 'pink', vary=.04, cap=False)
    for a, b in (WL, WR): curved(m, a, b, -.25, 0, CB, CW[0] + .02, 'pink', vary=.04, cap=False); curved(m, a, b, -.25, 0, CW[1] - .02, CS + .01, 'pink', vary=.04, cap=False)
    ys = np.linspace(N, E, L(14, 6) + 1); n = len(ys); m.add([(F - .02, y, CB) for y in ys] + [(arc(y), y, CB) for y in ys], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'pink', tint=dark(ONE, .93)); curved(m, N - .02, E + .12, -.3, .15, CS, CT, 'pink', back=True); q = [(arc(y) - .29, y) for y in ys][::-1]; sheet(m, q, q, 39.05, CS + .02, 'wall', PLA); m.add([(o, N + .02, z) for z in (39.05, CS + .02) for o in (-5.4, arc(N))], [[1, 0, 2, 3]], 'wall', tint=PLA); bar(m, -5.4, arc(E) - .28, E - .25, E + .12, CS, CT, 'pink')
    for (a, b), mu in ((WL, (1.25, 1.90, 2.62)), (WR, (4.31, 4.91, 5.52))):
        curved(m, a, b, -.25, .06, CW[0], CW[0] + .1); curved(m, a, b, -.25, .06, CW[1] - .1, CW[1]); [bar(m, arc(y) - .25, arc(y) + .06, y, y + .12, CW[0] + .1, CW[1] - .1) for y in (a, b - .12)]; y = np.linspace(a + .1, b - .1, 5); g = [(arc(q) - .2, q) for q in y]; [m.add([(*g[i], CW[0]), (*g[i + 1], CW[0]), (*g[i + 1], CW[1]), (*g[i], CW[1])], [[0, 1, 2, 3]], 'glass', tint=L(ONE, (.03, .033, .036)), uv=[(.505 + .06 * (i + u), .26 + .235 * v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]) for i in range(4)]
        FAR or [bar(m, arc(q) - .2, arc(q) - .13, q - .025, q + .025, CW[0] + .1, CW[1] - .1, 'paint', (.10, .10, .11)) for q in mu]
    bar(m, -1.25, .77, 3.40, 3.68, 34.16, 43.0, 'pink', back=True); on(m, (arc(E), E), (-5.4, E), lambda t, n: slabs(t, 0, n, CB, CS + .01, z_=CB - .3)); on(m, (-5.4, N), (arc(N), N), lambda t, n: slabs(t, 0, n, CB, CS + .01, w=9))
    m.add([(-5.4, N, 39.1), (.1, N, 39.1), (.1, E - .2, 39.1), (-5.4, E - .2, 39.1)], [[0, 1, 2, 3]], 'wall', tint=(.34, .32, .30)); m.add([(-5.4, y, z) for z in (TOP - .1, 39.1) for y in (N, E)], [[1, 0, 2, 3]], 'wall', tint=PLA); m.add([(-5.4, E - .25, z) for z in (39.1, CT)] + [(.6, E - .25, z) for z in (39.1, CT)], [[0, 2, 3, 1]], 'wall', tint=PLA)
def roof(m):
    """The rest of the house as the laser scan shows it: terrace, taller parts, walls down to the lower ground behind."""
    P = [(F - .3, .06), (-25.96, 2.31), (-25.86, 5.45), (-31.14, 5.66), (-31.22, 9.91), (-26.04, 9.76), (-26.1, south(-26.1))]; RO = (.36, .33, .31)
    plate(m, [(R - .1, .1), (-25.96, 2.31), (-26.1, south(-26.1) - .1), (-2.5, south(-2.5) - .1), (R - .1, 14.)], TOP, 'wall', RO); g = P[::-1]; hi = [CT if a in (P[2], P[3], P[4], P[5]) else 0 for a in g]
    for a, b in zip(g, g[1:]): t = 37.7 if min(a[0], b[0]) < -31 else TOP; on(m, a, b, lambda u, n: face(u, 0, 0, n, 9.8, t, 'wall', dark(PLA, .97)))
    plate(m, P[2:6], 37.7, 'wall', RO); on(m, P[5], P[2], lambda u, n: None); a, b = (-26.1, south(-26.1) - .2), (-2.6, south(-2.6) - .2); on(m, a, b, lambda u, n: face(u, 0, 0, n, TOP, ATT, 'wall', PLA)); m.add([(*a, ATT), (*b, ATT), (b[0], b[1] + .2, ATT), (a[0], a[1] + .2, ATT)], [[0, 1, 2, 3]], 'wall', tint=PLA)
    for o0, o1, y0, y1, z in ((-12.5, -5.42, 1., 6., 40.5), (-25., -23., 10.6, 18.0, 38.1), (-25.6, -21.5, 2.4, 9.6, 38.8)): bar(m, o0, o1, y0, y1, TOP - .05, z, 'wall', dark(PLA, .97), True)
    bar(m, -31., -26.05, 11., 19., 9.8, 19.8, 'wall', dark(PLA, .9), True)

# ---- ground floor in grey marble
BAY = [(-.31, 5.65), (-.16, 5.86), (-.05, 6.08), (-.01, 6.35), (-.04, 6.62), (-.16, 6.92), (-.38, 7.22), (-.79, 7.47)]; SILL = 18.60
LAND, DOOR = 17.42, -1.70; GB = (10.60, 11.49, 12.32, 13.12, 13.97); GO = -.25; GZ, GT = 18.36, 19.70
WALL = -.22; CEL = [(8.19, 10.57, 16.72, 17.20), (11.85, 12.80, 16.70, 17.10)]                    # cellar openings, lifted 0.25 m with the pavement: vitoria.md
def upright(m, p, z0, z1, mat='grey', tint=ONE): sheet(m, p, p, z0, z1, mat, tint, .06)
def entrance(m):
    upright(m, [(.25, N), (.25, .37), (.18, .56), (.05, .72), (-.15, .86), (-.50, 1.0), (DOOR, 1.05)], FOOT, Z0); post(m, (-.40, 3.22), .39, FOOT, Z0, 'grey'); disc(m, (.30, 2.57), 1.42, 19.86, 20.09, 'grey')
    for o, z in ((-.05, 17.10), (-.40, 17.26), (-.75, LAND)): bar(m, DOOR, o, .30, 3.70, FOOT, z, 'grey', dark(ONE, 1.05))
    ys = (1.05, 1.75, 2.62, 3.66)
    for a, b, c in zip(ys, ys[1:], ((2, 3), (0, 0), (2, 1))): glass(m, DOOR, a, b, LAND, Z0, c, 1.5)
    frame(m, DOOR, 1.05, 3.66, LAND, Z0, .07, .06, (.045, .042, .040), ys[1:-1], (19.62,)); FAR or [tube(m, [(DOOR + .05, y, 18.1), (DOOR + .12, y, 18.12), (DOOR + .12, y, 19.0), (DOOR + .05, y, 19.02)], .016, 'metal', 6, tint=STEEL, up=(0, 1, 0)) for y in (1.88, 2.50)]
def lamps(m):
    for o, y in ((-1.15, 1.55), (-1.15, 2.45), (-1.15, 3.3)): FAR or lathe(m, [(.105, 0), (.105, -.02), (.075, -.02)], (o, y, Z0), 'metal', 12, STEEL); lathe(m, [(0, -.035), (.05, -.03), (.075, -.012)], (o, y, Z0), 'bulb', L(12, 5))
    for y in L((8.4, 9.8), ()): FAR or lathe(m, [(.105, 0), (.105, -.02), (.075, -.02)], (-1.0, y, BB[0]), 'metal', 12, STEEL); lathe(m, [(0, -.035), (.05, -.03), (.075, -.012)], (-1.0, y, BB[0]), 'bulb', L(12, 6))
def base(m):
    upright(m, [(DOOR, 3.66), (-.86, 3.66)], FOOT, Z0); a, b = (-.86, 3.66), BAY[0]                 # flat windows beside the entrance
    def flat(t, n): slabs(t, 0, n, FOOT, 18.87, mat='grey', w=1.1, h=.62); blinds(t, L(-.06, 0), 0, n, 18.87, Z0); frame(t, -.05, 0, n, 18.87, Z0, .06, .07, BLUE, (.78, 1.33)); FAR or bar(t, 0, .035, 0, n, 18.83, 18.87, 'grey')
    on(m, a, b, flat); upright(m, BAY, FOOT, SILL - .03); c = np.mean(BAY, 0) - (.6, 0); wide = lambda k, d: [tuple(np.array(q) + (np.array(q) - c) / np.hypot(*(np.array(q) - c)) * d) for q in BAY]     # rounded bay
    s = wide(0, .05); n = len(s); sheet(m, s, s, SILL - .04, SILL + .02, 'grey'); m.add([(*q, z) for z in (SILL + .02, SILL - .04) for l in (s, wide(0, -.1)) for q in l], [f for i in range(n - 1) for f in ([i, i + 1, n + i + 1, n + i], [2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1])], 'grey')
    for i in range(n - 1): on(m, BAY[i], BAY[i + 1], lambda t, w: (glass if i == 2 else blinds)(t, L(-.05, 0), 0, w, SILL, Z0))
    if not FAR:
        for i in (0, 2, 3, 5, 7): q = wide(0, -.02)[i]; tube(m, [(*q, SILL), (*q, Z0)], .038, 'paint', 6, tint=BLUE)
        for z, r in ((SILL + .05, .035), (20.17, .03), (Z0 - .04, .04)): tube(m, [(*q, z) for q in wide(0, -.02)], r, 'paint', 6, tint=BLUE)
    upright(m, [BAY[-1], (-.80, 7.87), (-1.55, 7.87)], FOOT, BB[0] + .02)
def loggia(m):
    slabs(m, 7.87, GB[0], 20.30, BB[0], mat='grey', o=-1.55, tint=dark(ONE, .9)); z0 = 17.75; ys = (7.87, 8.50, 9.18, 9.86, GB[0])
    for i, (a, b) in enumerate(zip(ys, ys[1:])): (blinds if i == 1 else glass)(m, -1.55, a, b, z0, 20.30)
    frame(m, -1.55, ys[0], ys[-1], z0, 20.30, .07, .07, BLUE, ys[1:-1]); FAR or bar(m, -1.55, -1.46, ys[0], ys[-1], 19.65, 19.71, 'metal', STEEL)
    p = [(-.80, 7.52), (-.62, 7.58), (-.44, 7.72), (-.30, 7.92), (WALL, 8.17)]; w = 18.03; upright(m, p, FOOT, w); q = p + [(WALL, GB[0])]; i = [(o - .28, y + .0) for o, y in q]; n = len(q)
    s = [(o + .03, y - .01) for o, y in q]; sheet(m, s, s, w - .01, w + .06, 'grey', dark(ONE, 1.1)); m.add([(*a, w + .06) for a in s] + [(*a, w + .06) for a in i], [[k, k + 1, n + k + 1, n + k] for k in range(n - 1)], 'grey', tint=dark(ONE, 1.1)); sheet(m, i[::-1], i[::-1], z0, w + .06, 'grey'); on(m, (-1.55, GB[0]), (WALL, GB[0]), lambda t, k: slabs(t, 0, k, z0 - .05, GZ + .01, mat='grey')); m.add([(-1.55, 7.6, z0), (-.4, 7.6, z0), (-.4, GB[0], z0), (-1.55, GB[0], z0)], [[0, 1, 2, 3]], 'grey')
    if not FAR:
        r = bent([(-.58, 7.66, w + .05), (-.58, 7.66, 18.27), (-.33, 7.95, 18.27), (-.33, GB[0] + .02, 18.27)], .16); tube(m, r, .024, 'metal', 8, tint=STEEL); [tube(m, [(-.33, y, w + .05), (-.33, y, 18.27)], .012, 'metal', 6, tint=STEEL) for y in (8.45, 9.55)]
def plinth(m):
    """Stone composition under the glazed box: grooves, flat panel, long block, stepped pier, cellar openings behind steel tubes."""
    e = 14.85; slabs(m, 8.17, GB[0], FOOT, 18.03, CEL[:1], 'grey', WALL, 1.25, .74); slabs(m, GB[0], e, FOOT, GZ, CEL[1:], 'grey', WALL, 1.25, .74)
    for h, y in zip(CEL, (.9, .5)): reveal(m, WALL, h, .24, 'grey', dark(ONE, .9)); face(m, WALL - .23, *h, 'paint', (.33, .30, .24))
    bar(m, WALL, -.10, 11.58, 12.84, 17.15, 18.28); bar(m, R, .04, 13.17, 16.19, 17.52, 18.56, back=True); on(m, (WALL, e), (R, e), lambda t, n: slabs(t, 0, n, FOOT, 17.6, mat='grey')); slabs(m, e, 16.2, FOOT, 17.6, mat='grey', o=R)
    bar(m, R, .01, 15.45, 16.18, FOOT, 17.26); bar(m, R, -.05, 16.18, 17.62, FOOT, 18.62, back=True); bar(m, R - .05, -.12, 17.61, 18.35, FOOT, 18.27, back=True)
    m.add([(R - .1, GB[0], GZ), (WALL, GB[0], GZ), (WALL, GB[-1], GZ), (R - .1, GB[-1], GZ)], [[0, 1, 2, 3]], 'grey')
    bar(m, -1.06, -1.0, 17.0, 20.1, 14.6, 18.45, 'paint', (.10, .115, .105), True); FAR or [bar(m, -1.0, -.97, y, y + .06, 14.6, 18.45, 'paint', (.085, .10, .09)) for y in (18.55, 19.1, 19.65)]        # plain gate in the gap to the Palacete
    if FAR: return
    IN = (.055, .056, .058)                                         # dark inlaid grooves
    for z in (17.76, 17.46): face(m, WALL + .004, 8.17, 11.56, z - .022, z + .022, 'paint', IN); sheet(m, [(-.44, 7.72), (-.30, 7.92), (WALL + .004, 8.17)], [(-.436, 7.716), (-.296, 7.916), (WALL + .004, 8.17)], z - .022, z + .022, 'paint', IN)
    for z in (17.24, 16.95, 16.66): face(m, WALL + .004, 12.95, e, z - .02, z + .02, 'paint', IN); face(m, .014, 15.45, 16.18, z - .12, z - .08, 'paint', IN)
    T = lambda p, r, up=None: tube(m, p, r, 'metal', 10, tint=STEEL, up=up)
    for (a, b, c, d), ex in zip(CEL, (.10, .16)): [T(bent([(WALL - .03, a - ex, z), (WALL + .12, a - ex, z), (WALL + .12, b + ex, z), (WALL - .03, b + ex, z)], .09), .028) for z in (c + .13, d - .10)]
    for y, z1 in ((8.97, 17.30), (9.25, 17.42), (9.53, 17.30), (12.3, 17.22)): T(bent([(WALL - .02 if y < 12 else -.12, y, z1), (WALL + .19, y, z1), (WALL + .19, y, 16.65), (WALL - .02, y, 16.65)], .10), .032, (0, 1, 0))
def glazed(m):
    """Glazed box over the plinth: blue frames, steel transom, cream vertical blinds behind the glass."""
    w = .075; side = [((-1.55, GB[0]), (GO, GB[0]), GZ), ((GO, GB[-1]), (R, GB[-1]), 18.5)]
    for i, (a, b) in enumerate(zip(GB, GB[1:])): z = GZ if i < 3 else 18.54; blinds(m, GO, a, b, z, BB[0], GB[0]); frame(m, GO, a - (w / 2 if i else 0), b + (w / 2 if i < 3 else 0), z, BB[0], w, .05)
    FAR or bar(m, GO, GO + .075, GB[0] - .02, GB[-1] + .02, GT - .035, GT + .035, 'metal', STEEL)
    for a, b, z in side: on(m, a, b, lambda t, n: (blinds(t, 0, 0, n, z, BB[0]), frame(t, 0, 0, n, z, BB[0], w, .03, BLUE), FAR or bar(t, 0, .06, 0, n, GT - .035, GT + .035, 'metal', STEEL)))
    h = (14.2, 15.62, 18.68, 20.55); slabs(m, GB[-1], 16.98, 18.4, BB[0], [h], 'grey', R, 1.1, .62); reveal(m, R, h, .16, 'grey'); blinds(m, R - .14, *h); frame(m, R - .14, *h, .06, .05, BLUE, (14.68,), (20.05,)); disc(m, (-.50, 16.03), 1.94, 20.47, 20.82, 'grey'); post(m, (-.50, 16.10), .40, 18.5, BB[0] + .02, 'grey')
def stains(m):
    def run(o, y0, y1, z, h, m=m):
        n = max(1, round((y1 - y0) / 1.3)); w = (y1 - y0) / n
        for i in range(n): k = RND.integers(8); e = ((k + .03) / 8, (k + .97) / 8)[::RND.choice((-1, 1))]; a = y0 + i * w; H = h * RND.uniform(.6, 1.1); face(m, o, a, a + w, z - H, z, 'runs', ONE, [(e[0], 0), (e[1], 0), (e[1], 1), (e[0], 1)])
    for k in range(4): run(.714, 6.95, 14.4, BT[k], .5); run(F + .006, .8, 6.3, FB[k], .8)
    run(R + .006, 7.6, 14., ATT, 1.2); run(WALL + .006, 8.3, 10.5, 18.0, .45); run(.046, 13.2, 16.1, 18.55, .5); on(m, (R, south(R)), (-26.1, south(-26.1)), lambda t, n: [run(.006, a, a + 2.6, ATT, 3., t) for a in np.arange(2.5, 22, 2.6)])

# ---- putting it together
WORLD = Matrix(((-M.R[0], -M.A[0], 0, M.O[0]), (-M.R[1], -M.A[1], 0, M.O[1]), (0, 0, 1, 0), (0, 0, 0, 1))); PLACE = WORLD @ Matrix.Translation((-48, -320, 0))
P = lambda o, y, z: PLACE @ Vector((o, y, z))
assert (P(0, 0, 0).xy - Vector(M.xy(320, 48))).length < 1e-3 and (P(2, 5, 0).xy - Vector(M.xy(315, 46))).length < 1e-3 and PLACE.determinant() > .999, 'the frame does not lie on the map'
PARTS = dict(balconies=[balconies], rails=[balcony_rails], attic=[attic], recess=[recess], side=[sidewall], block=[block], crown=[crown], entrance=[entrance, lamps, base], ground=[loggia, plinth], glazed=[glazed], roof=[roof])
FARPARTS = dict(far=[balconies, attic, recess, sidewall, block, crown, entrance, lamps, base, loggia, plinth, glazed, roof]); MADE = []
FARTINT = dict(pink=(.726, .632, .552), grey=(.393, .405, .42), print=(.70, .71, .71), blind=(.255, .245, .22), metal=(.8, .8, .8))
def tones(m):
    """Colours of the plaster are written as seen: near, the share of its picture (.72, .66, .52) is taken out, and the marbles leave room for lighter slabs; far, the mean tone of every picture goes in and one plain material is left."""
    m.t = [tuple(t) for t in m.t]; k = {i: a for f, a in zip(m.f, m.m) for i in f}; g = FARTINT if FAR else dict(wall=(1 / .72, 1 / .66, 1 / .52), pink=(.93,) * 3, grey=(.93,) * 3); m.t = [tuple(min(1, x * y) for x, y in zip(t, g.get(k.get(i), ONE))) for i, t in enumerate(m.t)]
    if FAR: m.m = ['bulb' if a == 'bulb' else 'wall' for a in m.m]; m.uv = {}
    m.uv.update({i: [(0, 0)] * len(f) for i, (f, a) in enumerate(zip(m.f, m.m)) if a in ('paint', 'metal', 'bulb') or FAR})             # no picture: neighbours share their corners, a smaller file
def finish(ob): me = ob.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(28)); me.update()
def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    top = bpy.data.collections.new('vitoria'); bpy.context.scene.collection.children.link(top); MA = materials()
    def piece(name, fns, lm=True): m = Mesh(); [f(m) for f in fns]; tones(m); ob = K.build(m, name, top, MA, autouv, lightmap=lm and not FAR); ob.data.transform(PLACE); finish(ob); MADE.append(ob); return ob
    for k, f in (FARPARTS if FAR else PARTS).items(): piece('vitoria_' + k, f)
    FAR or piece('vitoria_runs', [stains], False); return out(top)
def seen():
    """Nothing may be seen from behind: from the pavement, the road and over the roofs, no ray may meet the back of a face first."""
    from mathutils.bvhtree import BVHTree
    B = [(o.name, o, BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())) for o in MADE if 'runs' not in o.name]; bad = {}; n = 0; I = PLACE.inverted()
    for eye in ((3., 3., 18.4), (3., 9.5, 18.2), (3.5, 15., 18.), (20.5, 27.8, 17.5), (24.4, -16.7, 18.8), (54., 9., 18.), (30., 34., 45.)):
        e = P(*eye)
        for y in np.arange(-.6, 19.6, .23):
            for z in np.arange(16.8, 43., .29):
                d = (P(0., y, z) - e).normalized(); h = [(q[3], q[1].dot(d), k, q[0]) for k, o, t in B for q in [t.ray_cast(e, d)] if q[0]]
                if h: n += 1; a = min(h, key=lambda q: q[0]); 
                if h and a[1] > 1e-4: bad.setdefault(a[2], []).append((eye, tuple(round(c, 2) for c in I @ a[3])))
    print('SEEN FROM BEHIND', sum(map(len, bad.values())), 'of', n); [print('  ', k, len(v), v[:: max(1, len(v) // 8)][:8]) for k, v in bad.items()]; return sum(map(len, bad.values())) / n
def out(top):
    bpy.context.view_layer.update(); tri = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in MADE}; n = sum(tri.values()); nm = {s.material.name for o in MADE for s in o.material_slots}; print('TRIS', n, tri); print('MATERIALS', len(nm), sorted(nm)); f = HERE / ('vitoria_far.glb' if FAR else 'vitoria.glb')
    back = seen(); assert all(max(i.size) & (max(i.size) - 1) == 0 for i in bpy.data.images if i.size[0]), 'picture size'; assert FAR or all('lightmap' in o.data.uv_layers for o in MADE if 'runs' not in o.name), 'no lightmap layer'
    FAR or bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'vitoria.blend'), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); a = f.stat().st_size; from tivoli import pack; pack(f); print('GLB', round(a / 1e6, 3), 'MB, packed', round(f.stat().st_size / 1e6, 3), 'MB'); return n, len(nm), f.stat().st_size, back

# ---- pictures: the light, sky and view settings of tools/render.py
SOLVED = {'03': (20.4778, 27.8399, 17.4554, -.6377, .1293, -.0013, 786.24, 113.52, 1.53, 800, 1000), '05': (2.796, 6.584, 17.745, 1.171, .122, -.007, 866.5, -9.03, -.73, 750, 1000), '06': (54.295, 40.9481, 17.9195, -.526, .1239, -.0047, 2016.2, 39.43, .45, 667, 1000), '01': (24.4304, -16.7369, 18.7678, .7693, .3206, -.0137, 1233.4, 2.9, 1.43, 750, 1000)}        # cameras of photos vt-03, vt-05 ..., solved: vitoria.md
CAMS = {'front': ((40., 9., 18.6), (0, 8.6, 27.4), 36), 'avenue': ((13., -26., 18.7), (0, 7., 26.5), 30), 'door': ((5.2, 1.2, 18.55), (-1., 3.4, 18.9), 24), 'far': ((75., 65., 18.5), (0, 9., 28.), 70)}
NO = ('03', 'front', '05', 'avenue', 'door', '06', '01', 'far')
def shots(names):
    import json
    s = bpy.context.scene; W = int(opt('--res', 1280)); LY = json.loads((ROOT / 'layout.json').read_text())
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; bpy.ops.import_scene.gltf(filepath=str(HERE / ('vitoria_far.glb' if FAR else 'vitoria.glb')))
    def plain(n, col, r=.9): m = bpy.data.materials.new(n); m.use_nodes = True; i = m.node_tree.nodes['Principled BSDF'].inputs; i['Base Color'].default_value = (*col, 1); i['Roughness'].default_value = r; return m
    def mesh(n, v, f, col): me = bpy.data.meshes.new(n); me.from_pydata([tuple(q) for q in v], [], f); me.materials.append(plain(n, col)); s.collection.objects.link(bpy.data.objects.new(n, me))
    def ground(name, inside, dz, col): Y, O = np.arange(-60, 70, 1.), np.arange(-1.5, 86., 1.); n = len(O); mesh(name, [P(b, a, pav(a, max(b, 1.)) - .12 + dz) for a in Y for b in O], [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j][::1] for i in range(len(Y) - 1) for j in range(n - 1) if inside(O[j])], col)
    ground('road', lambda b: b >= 5.5, 0, (.075, .075, .078)); ground('pavement', lambda b: b < 5.5, .12, (.36, .345, .31))
    def block_(o0, o1, y0, y1, z0, z1, col): mesh('b', [P(a, b, q) for q in (z0, z1) for a, b in ((o0, y0), (o1, y0), (o1, y1), (o0, y1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], col)
    block_(-20, -.05, -31, -.12, 8, 46.7, (.5, .49, .46)); block_(-28, -.2, 20.05, 31.7, 8, 33., (.46, .43, .38)); block_(84, 110, -60, 70, 8, 44, (.5, .46, .38))
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(LY['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
    grey = nt.nodes.new('ShaderNodeRGBToBW'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], grey.inputs[0]); nt.links.new(sky.outputs[0], mix.inputs[6]); nt.links.new(grey.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], bg.inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 1000; cam.data.sensor_width = 36
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for q in pr.devices: q.use = q.type == 'METAL'
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 128; s.cycles.time_limit = float(opt('--seconds', 14)); s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 64; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
    for n in names:
        r.resolution_x = W; r.resolution_y = round(W * 2 / 3); cam.data.shift_x = cam.data.shift_y = 0; v.exposure = -.05 + float(opt('--ev', 0))
        if n in SOLVED:
            oc, yc, zc, yaw, pit, rol, f, dy, dx, w0, h0 = SOLVED[n]; big = max(w0, h0); fw = Vector((-math.cos(yaw) * math.cos(pit), math.sin(yaw) * math.cos(pit), math.sin(pit))); rt = Vector((math.sin(yaw), math.cos(yaw), 0)); up = rt.cross(fw); a, b = math.cos(rol), math.sin(rol)
            mt = Matrix((a * rt + b * up, a * up - b * rt, -fw)).transposed().to_4x4(); mt.translation = (oc, yc, zc); cam.matrix_world = PLACE @ mt; cam.data.lens = f / big * 36; cam.data.shift_x, cam.data.shift_y = -dx / big, dy / big; r.resolution_y = round(W * h0 / w0)
        else: a, b, mm = CAMS[n]; cam.location = P(*a); cam.rotation_euler = (P(*b) - P(*a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm
        no = 10 * int(opt('--round', 1)) + NO.index(n) + 1; r.filepath = str(HERE / f'shots/vitoria-{no}-{n}{"-far" if FAR else ""}.jpg'); bpy.ops.render.render(write_still=True); print('SHOT', r.filepath, flush=True)

if __name__ == '__main__':
    if '--glb' not in ARG:
        got = main(); assert got[0] <= (2500 if FAR else 100000), 'too heavy'; assert got[1] <= 12, 'too many materials'; assert got[2] <= (250e3 if FAR else 5e6), 'file too big'; assert got[3] < .004, 'faces seen from behind'
    if opt('--shot'): shots(opt('--shot').split(','))
    if not FAR and '--glb' not in ARG: import subprocess; sys.exit(subprocess.call([bpy.app.binary_path, '-b', '--factory-startup', '-P', __file__, '--', '--far', *(['--shot', 'front,far', '--round', opt('--round', '1'), '--seconds', '8', '--ev', opt('--ev', '0')] if opt('--shot') else [])]))
