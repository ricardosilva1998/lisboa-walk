# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Monumento ao Marquês de Pombal (Adães Bermudes, António do Couto, Francisco Santos; 1934), as in April 2022: pale lioz, bronze statue. Measures and sources: marques.md.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/marques.py                    marques.blend, marques.glb, marques_far.glb
... -- --sculpt rope,horse                                                                        only sculpts these figures anew and stores them in marques.blend (15 figures, 2 to 25 s each)
... -- --keep                                                                                    takes the stored figures out of marques.blend, sculpts only what is missing; --plain: no figures at all, to look at the stone
... -- --shot 719,eye [--shotfar 719,avenue] [--glb] [--old] [--nn 1] [--res 1280] [--seconds 20]      also pictures, shots/marques-<nn>-<name>.jpg; --glb draws the exported file, --shotfar the distant one, --old skips the building
... -- --nofigs                                                                                  leaves every fig_* out of both files: the sculpted ones of parts/pombal stand there instead
... -- --to <folder>                                                                              writes marques.blend, both GLB files and the pictures there, to try something out
Frame: x = metres right (east) of the monument's axis, y = metres north of its centre, z = true height. A face is drawn as (o out, y to the right, z up) and stood on side 0 S, 1 E, 2 N, 3 W."""
import json, math, pathlib, struct, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = lambda k, d=None: ARG[ARG.index(k) + 1] if k in ARG else d; FARSHOT = False; OUT = pathlib.Path(opt('--to', HERE)).resolve(); OUT.mkdir(parents=True, exist_ok=True); BARE = '--nofigs' in ARG
sys.path[:0] = [str(ROOT / 'parts/king_jose'), str(ROOT / 'parts/carmo'), str(ROOT / 'parts/buildings'), str(HERE)]
from kit import Mesh, box, tube, lathe, ball, skirt, loft, sweep, pane, inset
import mesh as K, mats, map as M
TEX = HERE / 'tex'; RND = np.random.default_rng(1934); CX, CY = -1.68, 1060.35                     # axis (u) and centre (s) in the avenue's frame
WORLD = Matrix(((M.R[0], M.A[0], 0, M.O[0]), (M.R[1], M.A[1], 0, M.O[1]), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Translation((CX, CY, 0))
STONE, WARM, FOOT = (.985, .98, .97), (.955, .945, .92), 43.95                                     # walls reach 0.9 m below the lowest ground
PANEL = dict(W=(0., .315), E=(.315, .63), S=(.63, .815), N=(.815, 1.)); PZ = (57.55, 66.95)       # as in marques_tex.py
A = lambda *p: np.array(p, float)
def materials():
    o = {}; m = lambda n, **k: o.setdefault(n, mats._material('mar_' + n, tex=TEX, **k))
    m('ashlar', img='marques_ashlar', rough=.78, tint=True); m('stone', img='marques_lioz', rough=.78, tint=True); m('panel', img='marques_panel', rough=.78, tint=True); m('frieze', img='marques_frieze', rough=.8, tint=True); m('floor', img='marques_floor', rough=.6, tint=True)
    m('bronze', rough=.44, metal=.35, tint=True); m('iron', col=(.013, .017, .017), rough=.45); m('globe', col=(.80, .79, .74), rough=.16)
    r = m('runs', img='tivoli_runs', rough=.95); nt = r.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t.image.alpha_mode = 'CHANNEL_PACKED'; nt.links.new(t.outputs['Alpha'], nt.nodes['Principled BSDF'].inputs['Alpha']); r.surface_render_method = 'BLENDED'
    m('far', rough=.8, tint=True); return o
def autouv(mat):
    s = dict(ashlar=3.28, stone=2.4, floor=3.1, frieze=1.2).get(mat, 1.); dz = .17 if mat == 'ashlar' else 0.       # joints of the shaft at 57.57 + .41 k
    def f(c, n): h = np.hypot(n[:, 0], n[:, 1]); t = np.c_[-n[:, 1], n[:, 0]] / np.maximum(h, 1e-6)[:, None]; return np.where((np.abs(n[:, 2]) > .8)[:, None], c[:, :2], np.c_[(c[:, :2] * t).sum(1), c[:, 2] - dz]) / s
    return f

# ---- small vocabulary
Q_ = math.sqrt(.5); SIDE = [((0, -1), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)), ((Q_, -Q_), (Q_, Q_)), ((Q_, Q_), (-Q_, Q_)), ((-Q_, Q_), (-Q_, -Q_)), ((-Q_, -Q_), (Q_, -Q_))]      # outwards, to the right seen from outside; 4 SE, 5 NE, 6 NW, 7 SW
def P(side, y, o): (a, b), (c, d) = SIDE[side]; return a * o + c * y, b * o + d * y
def face(m, src, side, D=0.):
    t = Mesh(); t.join(src); t.v = [(*P(side, y, o + D), z) for o, y, z in t.v]; m.join(t)
def moved(m, src, mt): t = Mesh(); t.join(src); t.v = [tuple(mt @ Vector(p)) for p in t.v]; m.join(t)
def at(x, y, z, deg=0., axis='Z', k=1.): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Scale(k, 4)
def rect(a, b, cx=0., cy=0.): return [(cx - a, cy - b), (cx + a, cy - b), (cx + a, cy + b), (cx - a, cy + b)]
def cap(m, path, z, mat='stone', tint=STONE):
    t = Mesh(); pane(t, path, [], z, mat, tint); m.add([(y, zz, o) for o, y, zz in t.v], t.f, mat, tint=tint)
def solid(m, path, prof, mat='ashlar', tint=STONE, top=True):
    """A stone body: moulding profile [(out, z)...] round a closed plan, with its top."""
    skirt(m, path, prof, mat, tint, True); top and cap(m, inset(path, -prof[-1][0]), prof[-1][1], 'far' if mat == 'far' else 'stone', tint)
def bx(m, x0, x1, y0, y1, z0, z1, mat='stone', tint=STONE): v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; m.add(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]], mat, tint=tint)
def band(m, path, prof, tint=STONE, L=1.2, closed=True):
    """Carved garland: the frieze sheet laid along a plan line."""
    p = [tuple(q) for q in path] + ([tuple(path[0])] if closed else []); pp = np.array(p); d = np.r_[0, np.cumsum(np.hypot(*np.diff(pp, axis=0).T))]; h = np.r_[0, np.cumsum([math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(prof, prof[1:])])]; h /= h[-1]; k = len(prof); s = round(d[-1] / L) / d[-1]
    t = Mesh(); skirt(t, path, prof, 'frieze', tint, closed); n = len(path); t.uv = {}
    for i, f in enumerate(t.f):
        if len(f) == 4: j = i // (k - 1); t.uv[i] = [((d[j + (1 if q in (1, 2) else 0)]) * s, h[i % (k - 1) + (1 if q > 1 else 0)]) for q in range(4)]
    m.join(t)
def soft(src, voxel, faces): return K.fuse(src, voxel, faces, .35, 2)                                # a pile of round shapes becomes one carved skin
def roll(o, z, r, n=7): return [(o + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, n)]
DIRT = []; TONE = np.random.default_rng(77)
def stone(lo=.93, hi=1.01): t = TONE.choice(3, p=(.6, .2, .2)); return tuple(np.array(STONE) * TONE.uniform(lo, hi) * A((1, 1, 1), (1.01, .975, .925), (.95, .965, .975))[t])      # most blocks alike, some warmer, some greyer (856, 859)
def drip(path, o, z, h, closed=True, least=.5):
    """Rain runs under a ledge, along every edge of a plan line that turns left (walls look outwards)."""
    for a, b in zip(path, path[1:] + ([path[0]] if closed else [])):
        d = A(*b) - A(*a); L = np.linalg.norm(d); d /= L; L > least and DIRT.append((A(*a) + A(d[1], -d[0]) * o, d, L, z, h))
def stains(m, seed=3):
    r = np.random.default_rng(seed)
    for q in DIRT:
        if len(q) == 5: a, d, L, z, h = q; at_ = lambda y: a + d * y
        else: side, y0, y1, z, h, o = q; L = y1 - y0; at_ = lambda y: P(side, y0 + y, o)
        n = max(1, round(L / 1.3)); w = L / n
        for i in range(n): k = r.integers(8); e = ((k + .03) / 8, (k + .97) / 8)[::r.choice((-1, 1))]; H = h * r.uniform(.5, 1.1); m.add([(*at_(y), zz) for y, zz in ((i * w, z - H), (i * w + w, z - H), (i * w + w, z), (i * w, z))], [[0, 1, 2, 3]], 'runs', uv=[(e[0], 0), (e[1], 0), (e[1], 1), (e[0], 1)])
        if r.random() < .3:                                                                          # here and there one narrow, much darker run (pedestal of the west group in 859)
            w = min(L, r.uniform(.25, .55)); y = r.uniform(0, L - w); k = r.integers(8); H = h * r.uniform(.8, 1.4); o = 0
            for _ in range(3): m.add([(*at_(yy), zz) for yy, zz in ((y, z - H), (y + w, z - H), (y + w, z), (y, z))], [[0, 1, 2, 3]], 'runs', uv=[(u, v) for u, v in (((k + .1) / 8, 0), ((k + .6) / 8, 0), ((k + .6) / 8, 1), ((k + .1) / 8, 1))])
def weather(m):
    """Dirt in the vertex colours: undersides dark, ledges grey, every stone body a little cloudy."""
    v = np.array(m.v); t = np.array(m.t, float); acc = np.zeros(len(v))
    for f in m.f: p = v[f]; n = np.cross(p[1] - p[0], p[2] - p[0]) if len(f) == 3 else np.cross(p[2] - p[0], p[3] - p[1]); acc[f] += n[2] / (np.linalg.norm(n) + 1e-9) / 2
    k = 1 - .24 * np.clip(-acc, 0, 1) - .10 * np.clip(acc, 0, 1); k *= 1 + .03 * np.sin(v[:, 0] * 1.7 + v[:, 2]) * np.sin(v[:, 1] * 1.3 - v[:, 2] * .8); m.t = (t * k[:, None] * np.stack([0 * k + 1, .99 + .01 * k, .96 + .04 * k], 1)).tolist()

# ---- terrace: floor, three stairs, walls with railings, posts, lamp columns
S0, E0 = 15.05, 11.25; GATE = 4.4; LAMPS = [(sx * 10.87, sy * 11.35) for sy in (-1, 1) for sx in (-1, 1)]
WALLS = [[(4.4, -15.05), (6.2, -14.35), (10.87, -11.35), (11.25, -9.9), (11.25, -7.85)], [(11.25, 7.15), (11.25, 9.9), (10.87, 11.35), (5.6, 11.95)]]; WALLS += [[(-x, y) for x, y in w[::-1]] for w in WALLS]
STAIRS = [(0, 15.05, 0., 4.4, .271, .443, 1.10, .614, (46., 45.79, 45.62, 45.48, 45.35, 45.19, 45.06, 44.92), 44.84), (1, 11.25, -.35, 7.5, .10, .30, 2.55, .44, (46., 45.83, 45.66, 45.50, 45.35), 45.2), (2, 11.95, 0., 5.6, .10, .45, .85, .68, (46., 45.87, 45.75), 45.62), (3, 11.25, .35, 7.5, .10, .30, 2.55, .44, (46., 45.83, 45.66, 45.50, 45.35), 45.2)]
def bow(st, k, back=.9):
    """Front edge of step k, left to right seen from outside, with its two returns under the wall."""
    side, c, mid, w, dw, dd, rise, run, zs, g = st; W, d0 = w + dw * k, c + dd * k; a = [(y, z) for y, z in K.arc(-W, W, d0, c + rise + run * k - d0, 18)]; a = ([(-W, c - back)] if k else []) + a + ([(W, c - back)] if k else []); return [P(side, y + mid, o) for y, o in a]
def terrace(m):
    line = bow(STAIRS[0], 0) + WALLS[0][1:-1] + bow(STAIRS[1], 0) + WALLS[1][1:-1] + bow(STAIRS[2], 0) + WALLS[3][1:-1] + bow(STAIRS[3], 0) + WALLS[2][1:-1]; cap(m, line, 46., 'floor', (.95, .95, .95))
    for st in STAIRS:
        zs, g = st[8], st[9]; old = bow(st, 0)
        for k, z in enumerate(zs):
            q = bow(st, k); lo = (zs[k + 1] - .01) if k + 1 < len(zs) else g - .9; n = len(q); t = tuple(np.array(WARM) * RND.uniform(.94, 1.)); m.add([(*p, h) for h in (lo, z) for p in q], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'stone', tint=t)
            if k: o = [old[0]] + old + [old[-1]] if len(old) < n else old; m.add([(*p, z) for r in (q, o) for p in r], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'stone', tint=t)
            old = q
    for w in WALLS: skirt(m, w, [(.34, FOOT), (.34, 45.45), (.25, 45.55), (.22, 45.86), (.30, 45.92), (.30, 46.05), (-.10, 46.07), (-.10, 45.99)], 'stone', WARM)
def post():
    m = Mesh(); q = rect(.21, .21); solid(m, q, [(.12, -2.0), (.12, .14), (.05, .20), (0, .24), (0, .72), (.05, .76), (.07, .82), (.02, .86)], 'stone', WARM); lathe(m, [(.07, .86), (.09, .90), (.17, .97), (.19, 1.03), (.15, 1.10), (.05, 1.16), (.06, 1.19), (.02, 1.24)], (0, 0, 0), 'stone', 10, WARM); return m
def railpanel(w):
    """Cast iron: ring with a flower between four scrolls, two rails above (photo 697)."""
    m = Mesh(); c = (0, .43); i = lambda pts, r=.012, n=4: tube(m, [(0, *p) for p in pts], r, 'iron', n, up=(1, 0, 0)); b = lambda y0, y1, z0, z1, t=.014: box(m, -t, t, y0, y1, z0, z1, 'iron', back=True)
    b(-w / 2, w / 2, .05, .085); b(-w / 2, w / 2, .78, .81); b(-w / 2, w / 2, .90, .94, .022); b(-w / 2 - .022, -w / 2 + .022, 0, .98, .022); lathe(m, [(.03, .98), (.035, 1.02), (.008, 1.09)], (0, -w / 2, 0), 'iron', 6)
    a = np.linspace(0, math.tau, 17); i([(.235 * math.cos(t), c[1] + .235 * math.sin(t)) for t in a], .016); i([(.095 * math.cos(t), c[1] + .095 * math.sin(t)) for t in a[::2]], .016)
    for t in a[:-1:2]: i([(.095 * math.cos(t), c[1] + .095 * math.sin(t)), (.165 * math.cos(t + .25), c[1] + .165 * math.sin(t + .25)), (.23 * math.cos(t), c[1] + .23 * math.sin(t))], .011, 3)
    for sy in (-1, 1):
        for sz in (-1, 1): i([(sy * (.10 + .30 * u), c[1] + sz * (.31 - .16 * math.sin(u * 5.2) * (1 - .3 * u))) for u in np.linspace(0, 1, 7)], .012, 3)
        i([(sy * (.40 + .055 * math.cos(t)), c[1] + .055 * math.sin(t)) for t in a[::3]], .012, 3); i([(sy * .26, .81), (sy * .26, .90)], .010, 3)
    return m
def lamp():
    """Column on a square pedestal set corner-on, four arms with lanterns, a globe on top; heights from photos 719 and 866."""
    m = Mesh(); loft(m, 0, 0, [(1.36, FOOT), (1.36, 45.52), (1.30, 45.62), (1.22, 45.72), (1.20, 45.99), (1.20, 46.92), (1.25, 46.97), (1.25, 47.05), (1.36, 47.11), (1.36, 47.23), (1.02, 47.48), (.97, 47.58), (.74, 47.66), (.72, 48.03)], 0, 4, 0., 'stone', WARM)
    for a in range(4):
        t = Mesh(); d = 1.20 / math.sqrt(2)
        for i in range(9): y = (i - 4) * .185; box(t, d - .01, d + .07, y - .05, y + .05, 46.83, 46.93, 'stone', tint=WARM)
        box(t, d - .02, d + .035, -.58, .58, 46.12, 46.76, 'stone', .03, tint=STONE); moved(m, t, at(0, 0, 0, 45 + 90 * a))
    lathe(m, [(.50, 48.03), (.66, 48.12), (.675, 48.27), (.60, 48.48), (.47, 48.79), (.50, 48.86), (.45, 49.11)], (0, 0, 0), 'stone', 16, WARM); w = np.linspace(0, math.tau, 25); tube(m, [((.49 + .03 * (i % 2)) * math.cos(a), (.49 + .03 * (i % 2)) * math.sin(a), 48.98) for i, a in enumerate(w)], .075, 'iron', 6, up=(0, 0, 1))
    loft(m, 0, 0, [(.45, 49.08), (.53, 49.11), (.51, 49.20), (.51, 49.70), (.56, 49.76), (.50, 49.84), (.29, 49.93), (.27, 50.0), (.20, 51.72), (.26, 51.76), (.24, 51.84), (.25, 51.95), (.33, 52.30), (.38, 52.40), (.38, 52.50), (.2, 52.52)], 0, 8, .5, 'stone', STONE)
    gar = Mesh()
    for a in range(4):
        t = Mesh(); tube(t, [(.42, 0, 49.42), (.70, 0, 49.32), (1.02, 0, 49.36), (1.24, 0, 49.52), (1.27, 0, 49.72)], [.05, .04, .035, .035, .045], 'iron', 6, up=(0, 1, 0)); tube(t, [(.50, 0, 49.75), (.72, 0, 49.70), (.86, 0, 49.56), (.78, 0, 49.44), (.68, 0, 49.50)], .02, 'iron', 4, up=(0, 1, 0)); ball(t, (.34, 0, 52.12), (.05, .15, .15), 'iron', 8, 5) if a == 0 else None
        c = (1.27, 0, 0); lathe(t, [(.03, 49.70), (.12, 49.76), (.13, 49.82)], c, 'iron', 8); lathe(t, [(.10, 49.82), (.205, 50.26)], c, 'globe', 6); lathe(t, [(.20, 50.24), (.25, 50.27), (.24, 50.31), (.13, 50.44), (.10, 50.52), (.045, 50.57), (.055, 50.62), (.01, 50.72)], c, 'iron', 6)
        [tube(t, [(1.27 + r * math.cos(q), r * math.sin(q), z) for r, z in ((.10, 49.80), (.215, 50.27))], .014, 'iron', 3) for q in np.arange(6) * math.pi / 3]
        ball(t, (.50, 0, 49.45), (.06, .17, .17), 'iron', 8, 5); moved(m, t, at(0, 0, 0, 45 + 90 * a)); q = np.linspace(0, 1, 9); tube(gar, [(.33 * math.cos(p), .33 * math.sin(p), 52.24 - .22 * math.sin(math.pi * u)) for u in q for p in [math.radians(90 * a + 90 * u)]], .045 + .035 * np.sin(np.pi * q), 'stone', 7, True, WARM, up=(0, 0, 1)); tube(gar, [(.32 * math.cos(math.radians(90 * a)), .32 * math.sin(math.radians(90 * a)), z) for z in (52.28, 52.10, 51.86)], [.07, .06, .02], 'stone', 6, True, WARM)
    m.join(soft(gar, .025, 800)); lathe(m, [(.20, 52.50), (.23, 52.58), (.16, 52.62)], (0, 0, 0), 'iron', 8); ball(m, (0, 0, 52.90), .20, 'globe', 12, 8)
    for q in np.arange(8) * math.tau / 8: tube(m, [(.20 * math.cos(q), .20 * math.sin(q), 52.52), (.32 * math.cos(q), .32 * math.sin(q), 52.66), (.27 * math.cos(q), .27 * math.sin(q), 52.90)], [.035, .035, .008], 'iron', 3)
    return m

# ---- base with the pedestals of the groups
NOSE = [(4.12, -6.), (4.12, -9.35), (3.7, -10.35), (3.12, -10.95), (3.12, -11.3)] + [(2.75, -11.3)] + [(2.75 * math.cos(a), -11.35 - 1.6 * math.sin(a)) for a in np.linspace(.12, math.pi / 2, 7)]; NOSE = [(-x, y) for x, y in NOSE] + NOSE[-2::-1]
def base(m):
    skirt(m, NOSE, [(.12, 45.9), (.12, 46.06), (.03, 46.16), (-.05, 46.42), (.05, 46.49), (.05, 46.63), (-.36, 46.63), (-.36, 46.3)], 'stone', STONE); cap(m, NOSE, 46.42, 'stone', (.62, .60, .56))
    [solid(m, rect(.22, .22, sx * 2.93, -11.25), [(.05, 45.9), (.05, 46.06), (0, 46.1), (0, 46.6), (.05, 46.63), (.05, 46.70)], 'stone') for sx in (-1, 1)]
    for sx in (-1, 1):
        solid(m, rect(1.7, 3.28, sx * 4.16, 0.), [(.50, 45.9), (.50, 46.30), (.40, 46.42), (.36, 47.42), (.25, 47.52), (.10, 47.56), (0, 49.86), (.03, 49.95)]); DIRT.append((3 if sx < 0 else 1, -3.1, 3.1, 49.93, 1.5, 5.90))
        q = rect(1.15, 5.08, sx * 3.08, 0.); solid(m, q, [(1.10, 45.9), (1.10, 46.35), (.95, 46.45), (.72, 46.52), (.55, 48.55)], top=False); band(m, q, roll(.36, 48.88, .30), WARM); solid(m, q, [(.40, 49.16), (.22, 49.24), (.06, 49.45), (0, 49.7), (0, 49.88), (.03, 49.95)])
        solid(m, rect(.38, .75, sx * 2.25, -5.6), [(.22, 45.9), (.22, 46.7), (.05, 46.8), (0, 47.0), (0, 48.85), (.05, 48.95), (.05, 49.03), (.20, 49.15), (.22, 49.30), (.26, 49.33), (.26, 49.44)], 'stone')
        DIRT.extend([(0, sx * 3.1 - 1.1, sx * 3.1 + 1.1, 48.5, 1.6, 5.80), (2, -sx * 4.9 - .5, -sx * 4.9 + .4, 48.5, 1.6, 5.80), (3 if sx < 0 else 1, *sorted((sx * 4.3 - .8, sx * 4.3 + .8)), 48.5, 1.5, 4.95), (3 if sx < 0 else 1, *sorted((-sx * 4.3 - .8, -sx * 4.3 + .8)), 48.5, 1.5, 4.95)])
    solid(m, rect(3.8, 2.2, 0, 4.75), [(.30, 45.9), (.30, 46.35), (.14, 46.5), (0, 46.6), (0, 48.30), (.08, 48.36), (.08, 48.5)]); solid(m, rect(1.15, 1.2, 0, 7.55), [(.25, 45.9), (.25, 46.4), (.08, 46.55), (0, 46.6), (0, 48.42), (.10, 48.53), (.10, 48.7)])       # 48.7: Minerva's floor
    drip(rect(1.7, 3.28, -4.16, 0.), .38, 47.4, .9); drip(rect(1.7, 3.28, 4.16, 0.), .38, 47.4, .9); drip(rect(2.0, 2.2, 0, -5.1), .012, 49.72, .9)
    solid(m, rect(2.0, 2.2, 0, -5.1), [(0, 46.), (0, 49.70), (.06, 49.76), (.06, 49.87)]); solid(m, rect(1.5, 1.85, 0, -5.1), [(0, 49.8), (0, 50.02), (.05, 50.05), (.05, 50.10), (0, 50.12), (0, 50.50), (.08, 50.56)], 'stone')       # castle with battlements, Lisbon's arms
    for side, n, o in ((0, 5, 6.95), (1, 6, 1.5), (3, 6, 1.5)):
        for i in range(n): w = 3.0 if side == 0 else 3.7; y = (i + .5 - n / 2) * w / n; t = Mesh(); box(t, -.30, .08, y - .19, y + .19, 50.5, 50.78, 'stone', .02, True, STONE); face(m, t, side, o if side == 0 else o) if side == 0 else moved(m, t, Matrix.Translation((0, -5.1, 0)) @ Matrix(((SIDE[side][0][0], SIDE[side][1][0], 0, SIDE[side][0][0] * o), (SIDE[side][0][1], SIDE[side][1][1], 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
    for i in range(9): y = (i - 4) * .30; t = Mesh(); box(t, 0, .035, y - .115, y + .115, 50.18, 50.44, 'stone', .03, tint=WARM); face(m, t, 0, 6.95)
    solid(m, rect(.74, .80, 0, -5.1), [(.52, 50.5), (.52, 50.80), (.46, 50.88), (.46, 50.95), (.36, 51.02), (.26, 51.23), (.12, 51.42), (.05, 51.75), (0, 52.75), (.05, 52.80), (.05, 52.88), (.0, 52.92), (.02, 53.2), (.16, 53.55), (.16, 53.62), (.34, 53.70), (.38, 53.80), (.38, 53.95)], 'stone'); solid(m, rect(.84, .84, 0, -5.1), [(0, 53.9), (0, 54.36), (.03, 54.38), (.03, 54.44)], 'stone')
    for sx in (-1, 1):                                                                              # volutes of the capital, coat of arms with a crown (697)
        c = np.linspace(0, 4.4 * math.pi, 26); tube(m, [(sx * (.86 + (.24 - .015 * a) * math.cos(a + 1.57)), -6.02, 53.44 + (.24 - .015 * a) * math.sin(a + 1.57)) for a in c], .055, 'stone', 6, True, STONE, up=(0, 1, 0)); tube(m, [(sx * .86, -6.02, 53.44), (sx * .86, -4.2, 53.44)], .23, 'stone', 10, True, WARM); tube(m, [(sx * .80, -5.98, 53.2), (sx * .74, -6.0, 52.95), (sx * .77, -5.96, 52.7)], [.10, .07, .02], 'stone', 6, True)
    t = Mesh(); ball(t, (0, 0, 53.15), (.12, .34, .46), 'stone', 14, 9, STONE); sweep(t, [(.36 * math.cos(a), 53.15 + .5 * math.sin(a)) for a in np.linspace(0, math.tau, 21)[:-1]], [(-.05, 0), (.08, 0), (.08, .12), (-.05, .16)], 'stone', WARM, True, True); [box(t, -.05, .16, -.27 + i * .135 - .045, -.27 + i * .135 + .045, 53.72, 53.95 + .04 * (i % 2), 'stone', .02) for i in range(5)]; box(t, -.05, .14, -.33, .33, 53.62, 53.74, 'stone', .02); g = Mesh(); [tube(g, [(.04, s * .30, 53.15 + q * .52), (.12, s * .50, 53.15 + q * .40), (.13, s * .52, 53.15 + q * .16), (.06, s * .40, 53.15 + q * .10)], [.05, .09, .08, .04], 'stone', 7, True) for s in (-1, 1) for q in (-1, 1)]; tube(g, [(.05, .2 * math.sin(a), 52.60 - .12 * math.cos(a)) for a in np.linspace(-1.4, 1.4, 7)], .08, 'stone', 7, True); t.join(soft(g, .035, 700)); face(m, t, 0, 6.02)
OCT = [(-1.85, -3.85), (1.85, -3.85), (3.07, -2.65), (3.07, 2.65), (1.85, 3.85), (-1.85, 3.85), (-3.07, 2.65), (-3.07, -2.65)]       # four corner piers; between them the walls lie back, those of the sides gently round (856, 859)
_e = [(2.80 + .17 * (1 - (y / 2.38) ** 2), y) for y in np.linspace(-2.38, 2.38, 7)]; RING = [OCT[0], (-1.60, -3.62), (1.60, -3.62), *OCT[1:3], *_e, *OCT[3:7], *[(-x, -y) for x, y in _e], OCT[7]]
def drum(m):
    solid(m, RING, [(.12, 49.9), (.12, 50.25), (.04, 50.35), (0, 50.4), (0, 53.29), (.05, 53.30), (.05, 53.43), (.03, 53.44), (.04, 53.46), (.09, 53.51), (.09, 53.54), (0, 53.56), (0, 53.80), (.05, 53.82), (.13, 53.88), (.17, 53.95), (.19, 54.0), (.27, 54.0), (.27, 54.20), (-.06, 54.23), (-.06, 54.44), (-.15, 54.46), (-.15, 54.96)])
    drip(RING, .012, 53.29, 1.7); drip(RING, .015, 53.80, .25); drip(RING, .282, 54.19, .17); drip(OCT, -.13, 54.96, .5)
    core = [(1.75, -2.95), (2.45, -2.25), (2.45, 2.25), (1.75, 2.95), (-1.75, 2.95), (-2.45, 2.25), (-2.45, -2.25), (-1.75, -2.95)]; solid(m, rect(2.32, 2.92), [(-.9, 57.43), (0, 57.44), (0, 57.50), (-.03, 57.53), (-.2, 57.54)], 'stone', top=False)       # corners cut back: the trophies stand there
    solid(m, core, [(.32, 54.9)] + [q for z in (55.10, 55.52) for q in roll(.18, z, .13, 5)] + [(.12, 55.70), (.05, 55.95), (0, 56.1), (0, 56.28)] + [(.06, 56.32), (.14, 56.40), (.14, 56.50), (.06, 56.56)], 'stone', top=False); band(m, core, [(.03, 56.55), (.10, 56.66), (.13, 56.88), (.10, 57.12), (.03, 57.23)]); solid(m, core, [(.06, 57.22), (.12, 57.28), (.12, 57.36), (0, 57.42), (-.08, 57.50)], 'stone')
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = math.atan2(sy, sx); t = Mesh(); q = rect(.55, .84); solid(t, q, [(-.54, 54.95), (0, 54.95), (0, 55.0)], 'stone', top=False); band(t, q, roll(-.04, 55.18, .17), WARM, .8); solid(t, q, [(-.02, 55.34), (-.06, 55.38), (-.06, 55.72), (-.10, 55.76)], 'stone'); moved(m, t, at(2.22 * sx, 2.68 * sy, 0, 45 * sy if sx > 0 else 180 - 45 * sy))

# ---- shaft and head
lerp = lambda a, b: lambda z: a + (b - a) * (z - 57.45) / 9.55
XC, YC, SB, WB = lerp(2.30, 1.93), lerp(2.90, 2.62), lerp(1.47, 1.24), lerp(1.97, 1.84); D = lambda side, z: YC(z) if side in (0, 2) else XC(z)
def shaft(m):
    def plan(z): X, Y, b, c = XC(z), YC(z), SB(z), WB(z); k = .15; q = [(b, -Y), (b, -Y + k), (X - k, -Y + k), (X - k, -c), (X, -c)]; q += [(x, -y) for x, y in q[::-1]]; return q + [(-x, -y) for x, y in q]
    a, b = plan(57.40), plan(67.0); n = len(a); m.add([(*p, 57.40) for p in a] + [(*p, 67.0) for p in b], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], 'ashlar', tint=STONE)
    for k in range(0, 22):
        z0 = 57.57 + .41 * k + .018; z1 = z0 + .374; z = (z0 + z1) / 2; X, Y, b, c, g = XC(z), YC(z), SB(z), WB(z), .045
        for sx in (-1, 1):
            for sy in (-1, 1): bx(m, *sorted((sx * (X - .15 - .30), sx * (X - .15 + g))), *sorted((sy * (Y - .15 - .30), sy * (Y - .15 + g))), z0, z1, tint=stone())
        for side in range(4):
            w = b if side in (0, 2) else c
            for s in (-1, 1): t = Mesh(); y = s * (w - .165); box(t, -.06, g, y - .15, y + .15, z0, z1, 'stone', tint=stone()); face(m, t, side, D(side, z))
    for side, key in enumerate('SENW'):                                                             # written fields, gently rounded
        w = .95 if side in (0, 2) else 1.50; u0, u1 = PANEL[key]; ys = np.linspace(-w, w, 11); zs = np.linspace(57.72, 66.50, 5); v, uv = [], []
        for z in zs:
            ww = w * (1 - .10 * (z - 57.72) / 8.78 * (side in (0, 2))); o = D(side, z)
            for y in ys / w: v.append((*P(side, y * ww, o + .05 + .16 * math.cos(y * math.pi / 2)), z)); uv.append((u0 + (y + 1) / 2 * (u1 - u0), (z - PZ[0]) / (PZ[1] - PZ[0])))
        n = len(ys); m.add(v, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(4) for i in range(n - 1)], 'panel', True, STONE, uv)
        for s in (-1, 1): q = [(*P(side, s * (w * (1 - .10 * (z - 57.72) / 8.78 * (side in (0, 2))) + .045), D(side, z) + .035), z) for z in (57.68, 66.55)]; tube(m, q, .062, 'stone', 6, True, STONE)
        for z in (57.70, 66.53): ww = w * (1 - .10 * (z - 57.72) / 8.78 * (side in (0, 2))) + .1; t = Mesh(); box(t, -.05, .24, -ww, ww, z - .05, z + .05, 'stone', .02, True, STONE); face(m, t, side, D(side, z))
        for s in (-1, 1):                                                                           # runs below the shoulders, on the quoins and the corner piers
            b = SB(66) if side in (0, 2) else WB(66); X = (XC if side in (0, 2) else YC)(66) - .15; DIRT.append((side, *sorted((s * (b - .34), s * (b - .0))), 66.8, 3.2, D(side, 65.5) + .075)); DIRT.append((side, *sorted((s * (b + .03), s * (X + .03))), 66.8, 3.6, D(side, 65.3) - .15 + .075))
def head(m):
    q = rect(1.93, 2.62); solid(m, q, [(0, 66.75), (.06, 66.8), (.10, 66.88), (.10, 66.97), (.03, 67.03), (.03, 67.2), (.06, 67.7), (.16, 68.3), (.28, 68.78), (.30, 68.92), (.30, 69.86), (.05, 69.98)], 'stone')
    for sx in (-1, 1):
        for sy in (-1, 1): solid(m, rect(.42, .46, sx * 1.86, sy * 2.52), [(.0, 68.85), (.0, 69.10), (.07, 69.16), (.07, 69.32), (.12, 69.40), (.18, 69.52), (.20, 69.66), (.20, 69.80), (.05, 69.90)], 'stone')
    for side in range(4):
        L = 1.93 if side in (0, 2) else 2.62; o = 2.62 if side in (0, 2) else 1.93; t = Mesh(); wide = side in (1, 3)
        for i in range(3): [box(t, .30, .44, s * (L - .02 + (i - 1) * .27) - .07, s * (L - .02 + (i - 1) * .27) + .07, 68.94, 69.09, 'stone', tint=WARM) for s in (-1, 1)]
        a, h, cz = (1.66, 1.06, 68.22) if wide else (.98, 1.10, 68.20); e = [(a * math.cos(w), cz + h * math.sin(w)) for w in np.linspace(0, math.tau, 33)[:-1]]; sweep(t, e, [(-.10, .0), (.13, .0), (.15, .46), (.05, .56), (-.03, .50), (-.10, .40)], 'stone', STONE, True, True); pane(t, e, [], .40, 'stone', WARM)
        g = Mesh()
        for y, s in (((-.86, 1), (0, 1), (.86, -1)) if wide else ((0, 1),)):                         # portrait heads in profile
            z = cz + (.08 if y == 0 else -.05); k = 1.05 if y == 0 else .85; T = lambda dy, dz, r: ball(g, (.42, y + s * dy * k, z + dz * k), tuple(q * k for q in r), 'stone', 8, 5, STONE); T(0, .14, (.20, .27, .32)); T(-.10, .24, (.22, .28, .26)); T(-.22, -.02, (.16, .15, .30)); T(.25, .08, (.13, .09, .08)); T(.18, -.08, (.15, .11, .11)); T(-.02, -.30, (.16, .17, .22)); T(-.03, -.56, (.18, .42, .20))
        t.join(soft(g, .045, 1000 if wide else 420)); g = Mesh()
        w0, zs, za = (1.82, 69.22, 70.12) if wide else (1.16, 69.22, 70.14); arc = K.arc(-w0, w0, zs, za - zs, 14)[::-1]; sweep(t, arc, [(0, -.35), (.50, -.35), (.56, .64), (.50, .70), (.40, .70), (.34, .62), (.22, .60), (.14, .50), (0, .46)], 'stone', STONE); pane(t, [(w0, 69.0)] + arc + [(-w0, 69.0)], [], .32, 'stone', WARM); [tube(g, [(.30, y * w0 * .78, 69.36 + .42 * math.cos(y * 1.3)), (.40, y * w0 * .72, 69.50 + .42 * math.cos(y * 1.3)), (.34, y * w0 * .66, 69.62 + .40 * math.cos(y * 1.3))], [.10, .13, .05], 'stone', 7, True) for y in np.linspace(-1, 1, 9)]; tube(g, [(.36, y * w0 * .8, 69.30 + .44 * math.cos(y * 1.3)) for y in np.linspace(-1, 1, 11)], .085, 'stone', 7, True); t.join(soft(g, .045, 520)); face(m, t, side, o)
        for s in (-1, 1): t = Mesh(); lathe(t, [(.02, 0), (.13, .06), (.16, .2), (.08, .36), (.02, .42)], (0, s * (L - .1), 69.86), 'stone', 7, WARM); face(m, t, side, o - .1)
    solid(m, rect(1.90, 2.50), [(.06, 69.8), (.06, 70.0), (0, 70.12), (0, 70.60), (.07, 70.66), (.07, 70.77), (-.14, 70.82)], 'stone'); plinth(m)
TOP, BK, BY, BZ = 73.34, .914, .955, 1.15                                                                               # the block as the sculpted Marquês needs it. Four photos solved together say 72.69 and 1, 1, 1: see marques.md
def plinth(m):
    """Core with a garland in a slot, and on each side a panel standing out, its top sloping (692, 854, 697, 866). Plan and heights as measured, BK (east-west), BY (north-south) and BZ (heights) fit them between the capital and TOP."""
    k = BK; Z = lambda z: TOP - (72.69 - z) * BZ; X, Y = 1.40 * k, 2.17 * BY; core = rect(X, Y); lip = lambda z: [(0, 70.75), (0, Z(z) - .11), (.05, Z(z) - .07), (.05, Z(z)), (-.02, Z(z) + .02)]
    solid(m, rect(X + .06, Y + .06), lip(71.05), 'stone', top=False); solid(m, core, [(.08, Z(71.03)), (.02, Z(71.12)), (0, Z(71.22)), (0, Z(71.64)), (-.10, Z(71.66)), (-.10, Z(72.07)), (0, Z(72.09)), (0, TOP)], 'stone', tint=stone(.99, 1)); band(m, core, roll(-.085, Z(71.885), .15), STONE, .8)
    for side, p, o, c, zc, zl, q, e in ((0, .68, 2.59, 2.17, 72.40, 70.96, .97, 2.77), (2, .68, 2.59, 2.17, 72.40, 70.96, .97, 2.77), (1, 1.45, 1.80, 1.40, 72.42, 71.16, 1.68, 2.03), (3, 1.45, 1.80, 1.40, 72.42, 71.16, 1.68, 2.03)):
        p, o, c, q, e = (u * j for u, j in zip((p, o, c, q, e), (BY, k, k, BY, k) if side % 2 else (k, BY, BY, k, BY))); f = Z(71.27); d = .02 if side % 2 else .13; plan = lambda a, b: rect(a, b) if side in (0, 2) else rect(b, a); solid(m, plan(q - .05, e - .05), lip(zl) + [(-d, Z(zl) + .03), (-d, f)], 'stone', top=False, tint=stone(.97, 1.01))
        t = Mesh(); y = [(o + .09, f, p + .09), (o + .03, f + .07, p + .03), (o, f + .18, p), (o, Z(zc), p), (c - .02, TOP - .004, p)]; v = [(a, s * w, z) for s in (-1, 1) for a, z, w in y] + [(c - .05, s * w, z) for s in (-1, 1) for _, z, w in y]; n = len(y)
        t.add(v, [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)] + [[2 * n + i, i, i + 1, 2 * n + i + 1] for i in range(n - 1)] + [[n + i, 3 * n + i, 3 * n + i + 1, n + i + 1] for i in range(n - 1)], 'stone', tint=stone(.98, 1.01)); face(m, t, side)
        DIRT.extend([(side, -p, p, Z(zc) - .01, .6, o + .012), (side, -q + .06, q - .06, Z(zl) - .12, .6, e - .035)]); [DIRT.append((side, *sorted((s * (p + .02), s * (X if side in (0, 2) else Y))), Z(72.68), .5, c + .012)) for s in (-1, 1)]
def temple(m):
    """Porch on the north side: four columns, plain below and fluted above, entablature, pediment; widths and heights from 707 and 273."""
    DIRT.extend([(2, -1.1, 1.1, 48.40, 1.4, 8.77), (2, -3.7, -1.2, 48.28, 1.4, 6.97), (2, 1.2, 3.7, 48.28, 1.4, 6.97), (0, -.7, .7, 52.7, 1.2, 5.92), (2, -2.0, 2.0, 53.50, .35, 5.97)]); HW = 2.05; F_ = 5.95       # half width and front of the beam over the columns
    solid(m, rect(2.10, 1.35, 0, 3.9), [(0, 48.4), (0, 53.2)]); bx(m, -HW + .01, HW - .01, 5.2, F_ - .01, 53.105, 53.2, tint=WARM)
    for sx in (-1, 1): x = sx * 1.475; bx(m, x - .675, x + .675, 5.2, 6.02, 48.45, 49.50, tint=stone()); bx(m, x - .70, x + .70, 5.2, 6.05, 49.50, 49.53); bx(m, x - .74, x + .74, 5.2, 6.09, 49.53, 49.65); DIRT.append((2, *sorted((-x - .67, -x + .67)), 49.49, .8, 6.03))
    bx(m, -.62, .62, 5.0, 5.28, 48.6, 52.5, tint=(.42, .40, .37)); bx(m, -.78, .78, 5.0, 5.33, 52.5, 52.7); [bx(m, x - .09, x + .09, 5.0, 5.31, 48.6, 52.5, tint=WARM) for x in (-.69, .69)]
    for x in (-1.85, -1.15, 1.15, 1.85):
        c = (x, 5.65); t = stone(.97, 1.01); bx(m, x - .275, x + .275, 5.375, 5.925, 49.64, 49.70); lathe(m, [(.26, 49.70), (.275, 49.73), (.255, 49.77), (.225, 49.79), (.235, 49.82), (.205, 49.85), (.205, 50.74)], (*c, 0), 'stone', 16, t); n = 28; v = [(c[0] + r * (1 - .10 * (i % 2)) * math.cos(i * math.tau / n), c[1] + r * (1 - .10 * (i % 2)) * math.sin(i * math.tau / n), z) for r, z in ((.205, 50.74), (.197, 51.6), (.172, 52.72)) for i in range(n)]
        m.add(v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(2) for i in range(n)], 'stone', tint=t); lathe(m, [(.165, 52.71), (.195, 52.72), (.195, 52.75), (.175, 52.77), (.18, 52.90), (.235, 53.03)], (*c, 0), 'stone', 12, STONE); bx(m, x - .26, x + .26, 5.39, 5.91, 53.03, 53.11)
        for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)): ball(m, (x + sx * .20, 5.65 + sy * .20, 52.985), (.062, .062, .062), 'stone', 6, 4, WARM)       # rosettes at the corners of the capital
    solid(m, rect(HW, F_ / 2 - 1.2, 0, F_ / 2 + 1.2), [(0, 53.11), (0, 53.28), (.03, 53.29), (.03, 53.47), (.05, 53.48), (.05, 53.52), (0, 53.54), (0, 53.80), (.05, 53.83), (.05, 53.91), (.20, 53.96), (.25, 54.0), (.25, 54.20)], 'stone')
    def tooth(side, y, o, z, w=.030, d=.12, h=.095): m.add([(*P(side, y + a, o + b), z + c) for a, b, c in ((-w, 0, 0), (w, 0, 0), (w, d, 0), (-w, d, 0), (-w, 0, h), (w, 0, h), (w, d, h), (-w, d, h))], [[0, 1, 2, 3], [3, 2, 6, 7], [0, 3, 7, 4], [2, 1, 5, 6]], 'stone', tint=STONE)      # only the faces one can see
    [tooth(2, y, F_, 53.82) for y in np.linspace(-HW, HW, 36)]; [tooth(s, (y if s == 1 else -y), HW, 53.82) for s in (1, 3) for y in np.arange(4.0, F_, .117)]
    W_ = HW + .25; zr = 54.89; y0 = 2.4; t = Mesh(); pane(t, [(-2.2, 54.19), (2.2, 54.19), (0, 54.87)], [], F_ - .02, 'stone', WARM); sweep(t, [(W_, 54.10), (0, zr), (-W_, 54.10)], [(0, y0), (.13, y0), (.13, F_ + .25), (.04, F_ + .23), (-.01, F_ + .10), (-.05, F_ + .08), (-.05, F_ - .02)], 'stone', STONE); face(m, t, 2)
    [tooth(2, -x, F_ - .02, z - .07, .025, .08, .07) for x in np.linspace(-1.6, 1.6, 30) for z in [zr - .055 - (zr - 54.10) / W_ * abs(x)]]

# ---- the ship's bow, cart, ruin: made of plain shapes
def ship(m):
    ys = [-6.6, -7.4, -8.2, -9.0, -9.7, -10.3, -10.75, -11.05]; W = [1.95, 1.95, 1.90, 1.72, 1.40, 1.0, .58, .16]; gun = [49.55, 49.30, 49.15, 49.08, 49.08, 49.14, 49.22, 49.28]; keel = [46.4, 46.4, 46.4, 46.4, 46.42, 46.55, 46.9, 47.6]; sec = [(.06, 0), (.34, .16), (.66, .30), (.90, .46), (1., .64), (.97, .82), (.90, 1.)]; R = []
    for y, w, g, k in zip(ys, W, gun, keel): R.append([(w * a, y - .28 * b * (y < -10), k + (g - k) * b) for a, b in sec])
    n = len(sec)
    for s in (1, -1): v = [(s * x, y, z) for r in R for x, y, z in r]; m.add(v, [([j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1])[::-s] for j in range(len(R) - 1) for i in range(n - 1)], 'stone', True, STONE)
    A_ = np.array(R); at_ = lambda b: [tuple((A_[:, i] + (A_[:, i + 1] - A_[:, i]) * f)[j]) for j in range(len(R)) for i, f in [(int(b), b - int(b))]]
    for s in (1, -1):
        g = lambda p, d=0.: [(s * (x + d), y - d * .5, z) for x, y, z in p]
        for b, r in ((5.95, .09), (4.4, .05), (3.35, .055), (2.5, .05)): tube(m, g(at_(b), .02), r, 'stone', 6, True, STONE)
        lo, hi = g(at_(3.42), .055), g(at_(4.32), .055); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(lo), axis=0), axis=1))]; k = len(lo); m.add(lo + hi, [[i, i + 1, k + i + 1, k + i][::-s] for i in range(k - 1)], 'frieze', True, STONE, [(q / 1.2, 0) for q in d] + [(q / 1.2, 1) for q in d])
        for i in range(2):                                                                          # cloth hanging in swags from the rail
            for e in range(4): q = np.linspace(0, 1, 7); a, b = np.array(at_(5.9)[1 + 2 * i + i]), np.array(at_(5.9)[4 + 3 * i]); p = a + (b - a) * q[:, None]; p[:, 2] -= (.10 + .17 * e) * np.sin(np.pi * q); p[:, 0] += .10 - .012 * e; tube(m, [(s * x, y - .04, z) for x, y, z in p], .075 - .008 * e, 'stone', 5, True, STONE)
    tube(m, [(0, -10.55, 46.45), (0, -10.95, 47.1), (0, -11.2, 47.8), (0, -11.3, 48.5)], [.22, .17, .16, .16], 'stone', 8, True, STONE); cap(m, [(s * x, y) for s in (-1,) for (x, y, z) in [r[-1] for r in R]] + [(x, y) for x, y, z in [r[-1] for r in R][::-1]], 49.1, 'stone', WARM)
def barrel(m, mt):
    t = Mesh(); lathe(t, [(.0, -.60), (.28, -.60), (.31, -.62), (.40, -.28), (.42, 0), (.40, .28), (.31, .62), (.28, .60), (.0, .60)], (0, 0, 0), 'stone', 14, STONE); [lathe(t, [(r - .02, z - .05), (r + .018, z - .05), (r + .018, z + .05), (r - .02, z + .05)], (0, 0, 0), 'stone', 14, WARM) for r, z in ((.345, -.48), (.405, -.22), (.405, .22), (.345, .48))]; moved(m, t, mt)
def cart(m):
    t = Mesh(); bx(t, -.62, .62, -1.35, 1.35, .95, 1.10); [bx(t, x - .05, x + .05, -1.35, 1.35, 1.05, 1.72) for x in (-.62, .62)]; [bx(t, -.62, .62, y - .05, y + .05, 1.05, 1.62) for y in (-1.3, 1.3)]; [bx(t, x - .07, x + .07, y - .05, y + .05, .8, 1.76) for x in (-.66, .66) for y in (-1.2, -.4, .4, 1.2)]; [tube(t, [(x, -1.2, 1.05), (x, -3.6, 1.35)], .07, 'stone', 6, True, STONE) for x in (-.45, .45)]
    bx(t, -.52, .52, -1.2, 1.25, 0, .96, tint=WARM)                                                # the block below, rough stone in the original
    for y, z in ((-.85, 1.75), (.05, 1.72), (.9, 1.75), (-.4, 2.38)): barrel(t, at(0, y, z, 90, 'Y'))
    moved(m, t, at(-4.55, 1.75, 49.95))
def ruin(m):
    t = Mesh(); solid(t, rect(1.15, .55), [(0, 0), (0, .22), (.05, .25), (.05, .32), (.16, .40), (.20, .52)], 'stone', WARM); [bx(t, x - .06, x + .06, -.62, -.5, .24, .34) for x in np.linspace(-1.05, 1.05, 10)]; g = Mesh(); pane(g, [(-1.3, .52), (1.3, .52), (0, 1.05)], [], .66, 'stone', STONE); pane(g, [(-1.3, .52), (1.3, .52), (0, 1.05)], [], -.66, 'stone', STONE, True); sweep(g, [(1.38, .52), (0, 1.08), (-1.38, .52)], [(0, -.72), (.1, -.72), (.1, .74), (0, .72)], 'stone', WARM); face(t, g, 0)
    moved(m, t, Matrix.Translation((3.15, -8.3, 47.72)) @ Matrix.Rotation(math.radians(-14), 4, 'Y') @ Matrix.Rotation(math.radians(16), 4, 'X') @ Matrix.Rotation(math.radians(12), 4, 'Z')); c = Mesh(); n = 16
    lathe(c, [(.36, 0), (.36, .1), (.30, .16), (.30, 1.35)], (0, 0, 0), 'stone', n, STONE); cap(c, [(.30 * math.cos(a), .30 * math.sin(a)) for a in np.arange(n) * math.tau / n], 1.35); moved(m, c, Matrix.Translation((3.7, -9.3, 46.75)) @ Matrix.Rotation(math.radians(78), 4, 'X') @ Matrix.Rotation(.5, 4, 'Z')); moved(m, c, Matrix.Translation((2.0, -9.5, 46.55)) @ Matrix.Rotation(math.radians(24), 4, 'Y'))
def rocks(m, seed, n, x, y, z, r, faces):
    g = np.random.default_rng(seed); t = Mesh()
    for i in range(n): c = [g.uniform(*q) for q in (x, y, z)]; w = g.uniform(*r); e = Mesh(); q = w * .8; bx(e, -q, q, -q * g.uniform(.6, 1), q * g.uniform(.6, 1), -q * .6, q * .6); moved(t, e, at(*c) @ Matrix.Rotation(g.uniform(0, 6.3), 4, 'Z') @ Matrix.Rotation(g.normal(0, .45), 4, 'X') @ Matrix.Rotation(g.normal(0, .45), 4, 'Y'))
    m.join(K.fuse(t, .06, faces, .5, 2))

# ---- figures: posed CC0 bodies dressed as distance fields, in the size of a man (head at 1.68 m, feet on z = 0, facing -y); placed with their scale. Stand-ins for the statues session.
def sculptors():
    global sdf, person, tb, el, unit, cloth, curls, locks, wing, dskirt, H_, groups
    import people, cloth as C, horse as H_, groups; sdf, person = people.sdf, people.person; tb, el, unit, cloth, curls, locks, wing, dskirt = sdf.tube, sdf.ell, sdf.unit, C.cloth, C.curls, H_.locks, C.wing, C.skirt
def tilt(a, t=0.): return (math.sin(t) * math.cos(a), -math.cos(t) * math.cos(a), -math.sin(a)), (math.sin(t) * math.sin(a), -math.cos(t) * math.sin(a), math.cos(a))
class Fig:
    """hip, forward bend, twist, look = (turn, nod); arms {side: (wrist, elbow towards, hand, palm)}; legs {side: (ankle, knee towards, toe)}; side 1 = its left."""
    def __init__(s, lo, hi, sex='male', hip=(0, 0, .86), bend=0., twist=0., look=(0., 0.), arms={}, legs={}, h=.016, curl=(.6, .7, .5), fat=(), face=None, kneck=.5):
        s.F = sdf.Field(lo, hi, h); g = {d: dict(wrist=A(*w), pole=unit(A(*p)), hand=unit(A(*q)), palm=unit(A(*r)), curl=curl, thumb=(.5, .5), girdle=.35) for d, (w, p, q, r) in arms.items()}; l = {d: (A(*a), unit(A(*p)), unit(A(*t))) for d, (a, p, t) in legs.items()}
        q, s.b, s.W = person(sex, 1., hip, tilt(bend * .4, twist * .2), tilt(bend * .75, twist * .6), tilt(bend, twist), tilt(bend * kneck + look[1] * .5, twist * .5 + look[0] * .5), tilt(look[1], look[0]), g, l, face or groups.MAN, fat); [s.F.solid(v, f, .005) for v, f in q]
    def J(s, n): return s.W(s.b.head_of(n))
    def H(s, *p): return s.W(s.b.to('head', A(*p) + s.b.eye))
    def T(s, p, w, t=None, n=None, k=.02, fold=0., q=6., **kw): s.F.add(tb([A(*x) for x in p], w, t, n, 8, info=bool(fold)), k, disp=(lambda X, Y, Z, U: fold * (np.sin(U[1] * 5 + np.sin(U[0] * 21) * 1.5) + .7 * np.sin(U[0] * q * 9 + U[1] * 2))) if fold else None, **kw)
    def trousers(s, to=1., w=1.):
        for t in 'LR': a, k, f = s.J('thigh' + t), s.J('shin' + t), s.J('foot' + t); e = k + (f - k) * max(0, to * 2 - 1); s.T([a + (a - k) * .10, (a + k) / 2, k, (k + e) / 2, e], A(.115, .10, .078, .082, .070) * w, k=.03, fold=.006)
        a, c = (s.J('thighL') + s.J('thighR')) / 2, s.J('spine'); s.T([a - (c - a) * .4, a, c], [.13, .175, .155], [.11, .13, .115], s.b.rot_of('pelvis')[:, 1], .03, .004)
    def shirt(s, sleeve=.9, w=1.):
        R = s.b.rot_of('chest'); a, c, n = s.J('pelvis'), s.J('chest'), s.J('neck'); s.T([a, s.J('spine'), c + (n - c) * .35, n - (n - c) * .08], A(.165, .160, .195, .12) * w, A(.120, .115, .135, .085) * w, R[:, 1], .03, .006, 3.)
        for t in 'LR': u, f, h = s.J('upper' + t), s.J('fore' + t), s.J('hand' + t); e = f + (h - f) * max(0, sleeve * 2 - 1) if sleeve > .5 else u + (f - u) * sleeve * 2; s.T([u, u + (f - u) * .5, e if sleeve <= .5 else f, e], A(.082, .072, .062, .058) * w, k=.03, fold=.005); s.T([e, e + unit(e - u) * .025], [.070 * w, .066 * w], k=.01)
    def hair(s, n=70, r=.026, seed=1, wild=.6): groups.hair(s.F, s.b, s.W, seed, n, r, wild)
    def hat(s, brim=.19, dome=.105, tip=0.):
        R = s.b.rot_of('head'); u = R[:, 2]; c = s.H(0, .085, .105); s.F.add(el(c + u * .035, (dome, dome * 1.12, .085), R), .015); s.F.add(el(c, (brim, brim * 1.08, .016), R), .012, disp=lambda X, Y, Z, U: .012 * np.sin(X * 17 + Y * 9))
    def beard(s, L=.16, seed=2): g = np.random.default_rng(seed); a = [s.H(x, -.005 - .02 * (1 - abs(x) / .06), -.105) for x in np.linspace(-.06, .06, 9)]; locks(s.F, a, [p + s.b.rot_of('head') @ A(g.normal(0, .03), -.05, -L * g.uniform(.6, 1)) for p in a], .020, seed, .12)
def block(c, r, R):
    """Box with slightly rounded edges, half sizes r along the columns of R."""
    c, r, R = A(*c), A(*r), np.asarray(R); e = np.abs(R * r).sum(1) + .01
    def fn(X, Y, Z): q = [np.abs((X - c[0]) * R[0, i] + (Y - c[1]) * R[1, i] + (Z - c[2]) * R[2, i]) - r[i] + .012 for i in range(3)]; return (np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - .012).astype(np.float32)
    return c - e, c + e, fn
FACES = .66                                                                                          # share of the sculptors' own numbers that fits in the 8 MB
def skin(F, faces):
    """Field -> triangles: decimated in Blender, hollows darkened by how near the next surface is."""
    v, q = F.mesh(); me = bpy.data.meshes.new('f'); me.from_pydata(v.tolist(), [], q.tolist()); ob = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(ob); a = ob.modifiers.new('d', 'DECIMATE'); a.ratio = min(1, FACES * faces / (2 * len(q))); r = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.array([p.co[:] for p in r.vertices]); f = [list(p.vertices) for p in r.polygons]; bpy.data.objects.remove(ob); n = F.grad(v); ao = np.mean([np.clip(F.at(v + n * d) / d, 0, 1) for d in (F.h * 1.6, F.h * 3)], 0); return v, f, np.clip(.28 + .72 * ao ** .8, 0, 1) * (1 - .15 * np.clip(-n[:, 2], 0, 1)), n
def s_marques():
    """Long wig, open embroidered coat, breeches and stockings; the left hand with a paper on the lion's head, a cloak behind (photos 854, 697)."""
    f = Fig((-.62, -.72, -.32), (.66, .80, 1.80), hip=(-.01, .02, .87), look=(-.05, .03), h=.0105, curl=(.5, .6, .4), arms={1: ((.235, -.27, 1.035), (1, .3, -.2), (-.3, -1, -.25), (0, 0, -1)), -1: ((-.258, -.17, .925), (-1, .8, -.1), (-.1, -1, -.7), (.6, 0, -.8))}, legs={1: ((.085, -.20, .075), (.1, -1, 0), (.12, -1, -.22)), -1: ((-.115, .07, .075), (-.2, -1, 0), (-.6, -1, -.18))}, fat=(('spine', 1.1, 1.12),)); F, b = f.F, f.b; J = f.J
    f.trousers(.52, 1.02); [f.T([J('shin' + t) + A(0, 0, .0), J('shin' + t) - A(0, 0, .03)], [.074, .070], k=.01) for t in 'LR']
    for t in 'LR': a = J('foot' + t); d = b.rot_of('foot' + t) @ unit(b.bones['foot' + t][1] - b.bones['foot' + t][0]); d = unit(d * (1, 1, .25)); f.T([a + d * -.06 - A(0, 0, .035), a + d * .06 - A(0, 0, .040), a + d * .17 - A(0, 0, .055)], [.044, .050, .040], [.035, .034, .022], (0, 0, 1), .012); F.add(el(a + d * .085 + A(0, 0, .0), (.034, .020, .016)), .006); F.add(el(a - d * .05 - A(0, 0, .065), (.03, .03, .022)), .006)
    f.shirt(1., 1.0); c = lambda z, y=0.: A(-.01, .01 + y, z); f.T([c(1.12), c(.98), c(.84), c(.72)], [.165, .162, .175, .18], [.13, .128, .135, .13], (0, 1, 0), .02)      # waistcoat
    ring = lambda z, rx, ry, a0, a1, y=.0, n=11: [(-.01 + rx * math.sin(a), y - ry * math.cos(a), z) for a in np.linspace(a0, a1, n)]
    cloth(F, [ring(1.30, .15, .10, .55, 5.73, .03), ring(1.15, .205, .155, .50, 5.78, .02), ring(1.0, .190, .150, .42, 5.86, .02), ring(.82, .225, .19, .40, 5.88, .02), ring(.64, .255, .22, .42, 5.86, .03), ring(.47, .28, .25, .45, 5.83, .04)], .012, lines=[(v, v, .030, .030, .45) for v in (.12, .26, .33, .40, .5, .60, .67, .74, .88)], flip=-1, k=.010, hem=.004, edge=.1)
    for q in (.44, 5.84):                                                                            # embroidered edges and buttons
        e = [ring(z, rx + .008, ry + .008, q, q, y, 1)[0] for z, rx, ry, y in ((1.28, .16, .11, .03), (1.15, .205, .155, .02), (1.0, .19, .15, .02), (.82, .225, .19, .02), (.64, .255, .22, .03), (.48, .28, .25, .04))]; F.add(tb(e, .016, .008, (0, -1, 0), 8, info=True), .006, disp=lambda X, Y, Z, U: .004 * np.sin(U[0] * 160)); [F.add(el(p, .013), .003) for p in sdf.spline(e, 4)[2:-3:2] + A(-.03 if q > 3 else .03, -.004, 0)]
    for t, s in (('L', 1), ('R', -1)):
        u, e, h = J('upper' + t), J('fore' + t), J('hand' + t); d = unit(h - e); f.T([e + d * .02, e + d * .10, e + d * .17], [.078, .092, .100], k=.012, fold=.004); f.T([e + d * .165, e + d * .195], [.106, .106], k=.006); f.T([e + d * .17, h + d * .01], [.05, .062], k=.012, fold=.010, q=2.)      # wide cuff, lace
    [F.add(tb([(-.01 - w, y + .015, z), (-.01, y, z - .012), (-.01 + w, y + .015, z)], [.010, .030, .010], [.010, .016, .010], (0, -1, 0), 8, info=True), .008, disp=lambda X, Y, Z, U: .006 * np.sin(X * 210 + Z * 60)) for w, y, z in ((.035, -.105, 1.375), (.050, -.125, 1.33), (.055, -.138, 1.285), (.052, -.146, 1.24), (.042, -.150, 1.195), (.028, -.150, 1.155))]      # jabot
    R = b.rot_of('head'); F.add(el(f.H(0, .105, .075), (.098, .108, .085), R), .02)
    for i, a in enumerate(np.linspace(-1.75, 1.75, 17)):                                             # wig: waves from the parting, long ringlets on back and shoulders
        s = 1 if a >= 0 else -1; o = A(math.sin(a) * .105, .09 + math.cos(a) * .125, 0); p = [f.H(.012 * s, .06 + .012 * abs(i - 8), .170), f.H(o[0] * .75, .06 + (o[1] - .06) * .7, .135), f.H(o[0] * 1.08, o[1], .04), f.H(o[0] * 1.22, o[1] + .005, -.07), f.H(o[0] * 1.35, o[1] + .0, -.17), f.H(o[0] * 1.40, o[1] - .03 * abs(math.sin(a)), -.235)]
        F.add(tb(p, [.018, .028, .034, .036, .034, .014], [.012, .020, .028, .032, .030, .012], R @ unit(A(math.sin(a), math.cos(a), .1)), 8, info=True), .008, disp=lambda X, Y, Z, U, i=i: .008 * np.sin(U[0] * 95 + 2 * U[1] + i))
    for s in (-1, 1): [F.add(tb([f.H(s * .02, -.005, .150 - .01 * j), f.H(s * (.07 + .008 * j), .01, .13 - .035 * j), f.H(s * .105, .055, .085 - .05 * j)], [.014, .020, .014], [.010, .014, .010], None, 6), .006) for j in range(3)]
    cloth(F, [[(-.17, .10, 1.31), (-.05, .15, 1.32), (.08, .15, 1.32), (.19, .10, 1.31)], [(-.23, .13, 1.0), (-.08, .22, 1.0), (.06, .22, 1.0), (.20, .14, 1.0)], [(-.27, .13, .55), (-.10, .27, .55), (.03, .27, .55), (.13, .20, .55)], [(-.30, .08, .10), (-.16, .28, .08), (-.02, .30, .08), (.09, .24, .1)], [(-.335, .05, -.24), (-.31, .20, -.20), (-.05, .32, .01), (.08, .28, .01)]], .014, folds=8, amp=.05, width=.055, seed=9, flip=1, ripple=.02)
    h = J('handL'); F.add(el(h + A(.0, -.11, .035), (.10, .13, .006), sdf.frame(A(-.4, -1, -.35), A(.1, -.3, 1))), .004); F.add(tb([h + A(-.12, -.10, .03), h + A(.09, -.16, .06)], .018), .004)
    lion(F, .245); F.add(block((.075, .02, -.004), (.285, .47, .018), np.eye(3)), .01); return F, 22000
def lion(F, x):
    T = lambda p, w, t=None, n=(1, 0, 0), k=.03: F.add(tb([(x + a, b, c) for a, b, c in p], w, t, n, 8), k); E = lambda c, r, k=.03, R=None, **kw: F.add(el((x + c[0], c[1], c[2]), r, R), k, **kw)
    T([(0, .50, .52), (0, .30, .55), (0, .05, .57), (0, -.16, .62)], [.105, .118, .135, .14], [.13, .135, .16, .16], (0, 0, 1), .08)
    for s in (-1, 1):
        y = .06 * s; T([(s * .07, .46 + y, .50), (s * .09, .38 + y, .33), (s * .09, .47 + y, .19), (s * .09, .43 + y, .05)], [.075, .070, .038, .040], [.12, .085, .044, .042], (0, 1, 0), .05); E((s * .09, .385 + y, .035), (.052, .08, .034), .015); [E((s * .09 + (i - 1) * .030, .315 + y, .032), (.017, .026, .024), .006) for i in range(3)]
        T([(s * .09, -.14, .52), (s * .10, -.19, .36), (s * .10, -.20, .20), (s * .10, -.21, .05)], [.085, .066, .050, .052], k=.04); E((s * .10, -.255, .036), (.058, .085, .038), .015); [E((s * .10 + (i - 1) * .034, -.325, .034), (.018, .028, .026), .006) for i in range(3)]
        E((s * .060, -.545, .755), (.022, .02, .013), .004, sub=True); T([(s * .02, -.565, .772), (s * .06, -.560, .792), (s * .10, -.520, .775)], [.010, .016, .012], k=.012); E((s * .036, -.605, .685), (.040, .045, .036), .015)
        c = A(x + s * .105, -.42, .875); F.add(el(c, (.036, .022, .042), sdf.frame(A(s * .4, -1, .2), A(s * .5, 0, 1))), .01); E((s * .110, -.445, .880), (.018, .014, .024), .008, sub=True)
    E((0, -.44, .77), (.105, .13, .115), .03); T([(0, -.50, .80), (0, -.575, .745), (0, -.625, .705)], [.052, .042, .040], [.04, .036, .030], (0, 0, 1), .02); E((0, -.648, .718), (.026, .014, .016), .006); E((0, -.590, .628), (.042, .050, .022), .012); T([(-.05, -.60, .655), (0, -.645, .660), (.05, -.60, .655)], .010, k=.008) if 0 else E((0, -.62, .655), (.045, .05, .008), .006, sub=True)
    g = np.random.default_rng(7); a, b = [], []
    for ring, (r0, y0, r1, y1, dz) in enumerate(((.105, -.47, .185, -.40, -.05), (.12, -.40, .215, -.27, -.10), (.13, -.30, .21, -.12, -.16), (.12, -.20, .185, .04, -.20))):
        for t in np.linspace(0, 2 * math.pi, 17)[:-1] + ring * .2: u = A(math.sin(t), 0, math.cos(t)); a.append(A(x, y0, .77 - .05 * ring) + u * r0); b.append(A(x, y1 + g.normal(0, .015), .77 - .06 * ring + dz * (1 + .6 * (math.cos(t) < 0))) + u * (r1, 0, r1 * (1.0 if math.cos(t) > 0 else 1.25)))
    E((0, -.30, .70), (.155, .15, .19), .04); locks(F, a, b, .034, 5, .10, .014); T([(0, .58, .56), (0, .68, .50), (0, .71, .36), (.01, .66, .24), (.02, .70, .14)], [.030, .024, .022, .022, .034])
def s_lisboa():
    """Woman with both arms raised over her head, holding a veil that falls behind her; cloth from the hips down (697, 862)."""
    f = Fig((-.42, -.42, -.03), (.46, .46, 2.12), 'female', (0, 0, .86), -.06, .05, (.25, .15), {1: ((.055, .06, 1.90), (1, -.3, .3), (-1, -.1, .5), (0, -1, -.4)), -1: ((-.075, .04, 1.90), (-1, -.3, .3), (1, -.1, .5), (0, -1, -.4))}, {1: ((.07, -.10, .07), (.1, -1, 0), (.1, -1, -.2)), -1: ((-.07, .06, .07), (-.2, -1, 0), (-.3, -1, -.2))}, face=groups.FAME); F = f.F
    c = lambda z, y=0., x=0.: (x, y, z); dskirt(F, [(c(.93, .01), .165, .12), (c(.80, .01), .19, .155), (c(.5, .0), .20, .18), (c(.2, .03, .02), .235, .22), (c(.0, .06, .05), .30, .29)], 2.4, folds=13, amp=.055, width=.03, seed=5, start=.3, th=.012); f.T([c(.94 + .012 * math.sin(3 * a), .01 - .135 * math.cos(a), .18 * math.sin(a)) for a in np.linspace(0, 6.28, 13)], .026, k=.015, fold=.008)
    cloth(F, [[(-.16, .05, 1.96), (-.05, .0, 2.02), (.06, .0, 2.02), (.15, .05, 1.95)], [(-.20, .10, 1.80), (-.07, .12, 1.86), (.08, .12, 1.86), (.22, .10, 1.78)], [(-.19, .13, 1.60), (-.07, .17, 1.62), (.08, .17, 1.62), (.25, .12, 1.52)], [(-.12, .14, 1.36), (-.03, .17, 1.34), (.10, .17, 1.28), (.27, .13, 1.24)]], .012, folds=6, amp=.045, width=.06, seed=6, ripple=.02); f.hair(50, .022, 5, .4); F.add(el((-.10, -.10, .04), (.16, .14, .09)), .03, disp=lambda X, Y, Z, U: .012 * np.sin(X * 40) * np.sin(Y * 33)); return F, 6500
def s_push():
    """Bare back, leaning with straight arms and all his weight."""
    f = Fig((-.46, -.98, -.02), (.46, 1.06, 1.52), hip=(0, .26, .79), bend=1.05, look=(.25, 1.0), arms={1: ((.17, -.62, .93), (1, 0, -.5), (0, -1, .1), (0, -.5, -1)), -1: ((-.16, -.60, .86), (-1, 0, -.5), (0, -1, .1), (0, -.5, -1))}, legs={1: ((.10, .20, .075), (.1, -1, .2), (.1, -1, -.3)), -1: ((-.10, .80, .11), (-.1, -1, 0), (-.1, -1, -.7))}); f.trousers(.75, 1.05); f.hair(60, .024, 3); return f.F, 4600
def s_hood():
    f = Fig((-.62, -.46, -.02), (.40, .42, 2.10), hip=(0, 0, .85), bend=.25, look=(.2, .35), arms={1: ((.13, -.24, 1.0), (1, .2, -.4), (-.5, -1, .2), (0, 0, -1)), -1: ((-.30, -.06, 1.56), (-1, -.4, -.4), (-.2, .1, 1), (.8, .3, 0))}); F = f.F; f.shirt(.9, 1.1); f.trousers(1.)
    R = f.b.rot_of('head'); F.add(el(f.H(0, .09, .05), (.115, .135, .135), R), .02); F.add(tb([f.H(0, .10, .14), f.H(0, .13, .20), f.H(0, .16, .23)], [.06, .035, .012]), .03); F.add(el(f.H(0, -.03, -.01), (.070, .06, .085), R), .01, sub=True); [F.solid(v, q, .004) for v, q in f.b.skin()[:0]]; f.T([f.H(0, .06, -.12), f.J('neck'), f.J('chest') + A(0, 0, .12)], [.12, .16, .20], [.12, .13, .14], (0, 1, 0), .03, .008)
    R = sdf.frame(A(0, -1, 0), A(-.35, 0, 1)); F.add(block((-.17, .06, 1.80), (.26, .17, .135), R), .008); [F.add(tb([A(-.17, .06, 1.80) + R @ A(x, .178 * a, .143 * b) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))], .011, None, None, 1), .003) for x in (-.13, .13)]; return F, 4200
def s_rope(sheaf=False):
    """Broad hat, rolled sleeves, short apron, legs apart, pulling a rope across his knees (856, 862)."""
    f = Fig((-.55, -.72, -.02), (.55, .48, 1.62), hip=(0, .10, .80), bend=.72, look=(0, .95), arms={1: ((.25, -.36, .70), (1, .3, .2), (-.5, -.3, -1), (-1, 0, 0)), -1: ((-.27, -.34, .74), (-1, .3, .2), (.3, -.3, -1), (1, 0, 0))}, legs={1: ((.27, .06, .075), (.5, -1, 0), (.5, -1, -.25)), -1: ((-.30, -.02, .075), (-.5, -1, 0), (-.5, -1, -.25))}, curl=(1.1, 1.2, .8)); F = f.F; f.shirt(.5, 1.08); f.trousers(.86, 1.08); f.hat(.17, .10)
    w = f.J('spine'); cloth(F, [[(-.17, w[1] - .10, w[2] + .02), (0, w[1] - .16, w[2] + .01), (.17, w[1] - .10, w[2] + .02)], [(-.20, w[1] - .13, w[2] - .16), (0, w[1] - .20, w[2] - .18), (.20, w[1] - .13, w[2] - .16)], [(-.21, w[1] - .12, w[2] - .34), (0, w[1] - .20, w[2] - .37), (.21, w[1] - .12, w[2] - .34)]], .010, folds=4, amp=.018, width=.09, seed=3, flip=-1)
    a, b = f.J('handR') + A(.02, -.02, -.09), f.J('handL') + A(-.02, -.02, -.09); F.add(tb([a - (b - a) * .25 - A(0, 0, .05), a, (a + b) / 2 + A(0, 0, -.015), b, b + (b - a) * .2 - A(0, 0, .10)], .017, None, None, 8, info=True), .004, disp=lambda X, Y, Z, U: .004 * np.sin(U[0] * 190 + U[1])); return F, 5200
def s_apron():
    """Tall man against the wall, bare chest, long apron, one hand before his breast, head bowed."""
    f = Fig((-.42, -.44, -.02), (.42, .36, 1.78), hip=(0, 0, .86), bend=.05, look=(-.35, .35), arms={1: ((.03, -.22, 1.12), (1, .1, -.6), (-1, -.2, .4), (0, 1, -.2)), -1: ((-.24, -.12, .84), (-1, .4, 0), (.3, -.4, -1), (1, 0, 0))}, legs={1: ((.12, -.06, .075), (.1, -1, 0), (.35, -1, -.25)), -1: ((-.11, .03, .075), (-.1, -1, 0), (-.35, -1, -.25))}, curl=(1., 1., .7)); F = f.F
    f.trousers(1.); c = lambda z, y=0.: (0, y, z); dskirt(F, [(c(1.02), .165, .125), (c(.85), .195, .16), (c(.5, -.01), .215, .185), (c(.17, -.02), .25, .22)], 3.4, folds=8, amp=.03, width=.04, seed=8, start=.4, th=.011); f.T([c(1.02 + .008 * math.sin(3 * a), -.128 * math.cos(a)) if 0 else (.17 * math.sin(a), -.128 * math.cos(a), 1.02) for a in np.linspace(0, 6.28, 13)], .016, k=.008); f.hair(60, .024, 9, .5); return F, 5000
def s_basket():
    """Peasant woman: kerchief, blouse, wide skirt with an apron, a basket on her shoulder (697, 719)."""
    f = Fig((-.62, -.46, -.02), (.52, .46, 2.02), 'female', (0, 0, .86), .06, .1, (.35, .1), {1: ((.33, -.16, .86), (1, .4, 0), (.2, -.6, -1), (-1, 0, 0)), -1: ((-.31, -.10, 1.50), (-1, -.5, -.3), (.1, .1, 1), (.9, .3, 0))}, {1: ((.09, -.08, .07), (.1, -1, 0), (.2, -1, -.2)), -1: ((-.09, .05, .07), (-.1, -1, 0), (-.2, -1, -.2))}, face=groups.FAME); F = f.F; f.shirt(.6, 1.0)
    c = lambda z, y=0.: (0, y, z); dskirt(F, [(c(1.0), .150, .115), (c(.86), .21, .175), (c(.5), .26, .235), (c(.05), .33, .31)], 2.8, folds=15, amp=.05, width=.03, seed=2, start=.2, th=.012); cloth(F, [[(-.11, -.135, 1.0), (0, -.15, 1.0), (.11, -.135, 1.0)], [(-.17, -.22, .75), (0, -.26, .75), (.17, -.22, .75)], [(-.22, -.28, .36), (0, -.34, .34), (.22, -.28, .36)]], .010, folds=4, amp=.02, width=.08, seed=4, flip=-1)
    f.T([(.158 * math.sin(a), -.122 * math.cos(a), 1.0) for a in np.linspace(0, 6.28, 13)], .02, k=.01); R = f.b.rot_of('head'); F.add(el(f.H(0, .10, .055), (.092, .11, .10), R), .02); cloth(F, [[f.H(-.09, .06, .06), f.H(0, .20, .08), f.H(.09, .06, .06)], [f.H(-.12, .10, -.08), f.H(0, .20, -.06), f.H(.12, .10, -.08)], [f.H(-.12, .10, -.22), f.H(0, .18, -.24), f.H(.12, .10, -.22)]], .010, folds=4, amp=.02, width=.08, seed=5)
    F.add(H_.cone((-.24, .02, 1.60), (-.25, .02, 1.88), .15, .27, 1., None, .012), .008, disp=lambda X, Y, Z, U: .007 * np.sin(Z * 150) * np.sin(np.arctan2(Y - .02, X + .245) * 16)); F.add(H_.cone((-.25, .02, 1.83), (-.25, .02, 1.96), .22, .22, 1., None, .01), .006, sub=True); [F.add(el((-.25 + .13 * math.cos(i * 2.4), .02 + .13 * math.sin(i * 2.4), 1.87), .065), .01) for i in range(7)]; F.add(tb([(-.25 + .27 * math.cos(a), .02 + .27 * math.sin(a), 1.885) for a in np.linspace(0, 6.28, 19)], .022), .006); return F, 5600
def s_giant():
    """The old sea god of the earthquake: on his knees and one hand, beard and wild hair, the right arm flung out with a broken staff (697)."""
    f = Fig((-.95, -.85, -.03), (.62, 1.30, .95), hip=(.05, .38, .25), bend=1.62, twist=-.2, look=(-.25, .45), arms={1: ((.32, -.42, .09), (1, .4, .5), (.1, -1, -.2), (0, -.2, -1)), -1: ((-.63, -.24, .52), (-.4, 0, -1), (-1, -.2, .2), (0, -.4, -1))}, legs={1: ((.25, 1.05, .10), (.3, -.6, -.4), (.1, 1, -.2)), -1: ((-.10, 1.12, .10), (-.2, -.6, -.4), (-.1, 1, -.2))}, curl=(1.2, 1.2, .9), fat=(('upper', 1.15), ('fore', 1.12))); F = f.F
    f.hair(170, .042, 6, 1.5); f.beard(.11); h = f.J('handR') + A(-.08, -.03, 0); F.add(tb([h + A(-.05, -.02, .22), h, h + A(.12, .02, -.36)], .028), .006); cloth(F, [[(-.17, .06, .56), (.02, .02, .60), (.24, .08, .52)], [(-.20, .30, .46), (.04, .28, .50), (.28, .30, .40)], [(-.22, .56, .30), (.04, .56, .36), (.30, .56, .26)], [(-.24, .84, .06), (.05, .88, .10), (.34, .84, .04)]], .014, folds=6, amp=.05, width=.06, seed=3, flip=-1); return F, 6500
def s_figurehead():
    """Helmeted woman on the prow with the shield of the five shields; only the upper half is seen."""
    f = Fig((-.40, -.36, .55), (.40, .30, 1.90), 'female', (0, 0, .86), -.1, 0., (0, .05), {1: ((.20, -.14, .95), (1, .5, 0), (-.7, -.5, -.6), (-1, 0, 0)), -1: ((-.20, -.14, .95), (-1, .5, 0), (.7, -.5, -.6), (1, 0, 0))}, face=groups.FAME); F = f.F; f.shirt(.8, .98); R = f.b.rot_of('head'); F.add(el(f.H(0, .095, .085), (.095, .115, .085), R), .01); F.add(tb([f.H(0, -.03, .13), f.H(0, .06, .185), f.H(0, .17, .15), f.H(0, .22, .02)], [.012, .016, .018, .01], [.03, .04, .04, .02], (0, 0, 1)), .008); f.hair(60, .024, 3, .9)
    F.add(tb([(0, -.20, 1.12), (0, -.215, 1.0), (0, -.215, .84), (0, -.20, .68)], [.165, .165, .145, .03], [.030, .032, .032, .02], (0, 1, 0)), .006); [F.add(el((x, -.245, z), (.026, .012, .034)), .003) for x, z in ((0, .92), (-.07, .92), (.07, .92), (0, 1.02), (0, .82))]; F.add(tb([(0, -.12, .80), (0, -.10, .56)], [.17, .11], [.10, .09], (0, 1, 0), info=True), .03, disp=lambda X, Y, Z, U: .010 * np.sin(U[1] * 11)); return F, 3400
def s_minerva():
    """Seated Minerva of bronze: crested helmet, spear in the raised right hand, round shield at her left (866, 273). Feet at z = 0, seat behind her."""
    f = Fig((-.50, -.66, -.03), (.52, .42, 2.25), 'female', (0, .10, .50), .0, 0., (0, .05), {1: ((.33, -.12, .68), (1, .4, 0), (.2, -1, -.5), (0, -.2, -1)), -1: ((-.34, -.20, 1.22), (-1, 0, -.6), (0, -.4, 1), (.4, -1, 0))}, {1: ((.12, -.34, .075), (.15, -1, .5), (.15, -1, -.2)), -1: ((-.12, -.26, .075), (-.15, -1, .5), (-.15, -1, -.2))}, curl=(1.1, 1.1, .8), face=groups.FAME); F = f.F; f.shirt(.45, .98)
    F.add(tb([(0, .12, -.03), (0, .12, .42)], [.27, .27], [.20, .20], (0, 1, 0)), .02); F.add(tb([(0, .26, .42), (0, .28, .80)], [.25, .20], [.05, .05], (0, 1, 0)), .02); cloth(F, [[(-.17, -.04, .62), (0, -.06, .60), (.17, -.04, .62)], [(-.22, -.30, .56), (0, -.33, .50), (.22, -.36, .56)], [(-.24, -.36, .30), (0, -.40, .26), (.24, -.44, .30)], [(-.27, -.36, .01), (0, -.44, .0), (.27, -.44, .01)]], .012, folds=9, amp=.05, width=.045, seed=3, start=.3, flip=-1)
    R = f.b.rot_of('head'); F.add(el(f.H(0, .095, .085), (.098, .118, .09), R), .01); F.add(tb([f.H(0, -.05, .15), f.H(0, .06, .235), f.H(0, .18, .19), f.H(0, .23, .02), f.H(0, .20, -.12)], [.016, .020, .022, .018, .008], [.04, .055, .055, .045, .02], (0, 0, 1)), .008); h = f.J('handR') + A(.03, -.05, .06); F.add(tb([(h[0], h[1], -.02), (h[0], h[1], 2.02)], .021), .004); F.add(tb([(h[0], h[1], 2.0), (h[0], h[1], 2.08), (h[0], h[1], 2.20)], [.022, .040, .006], [.018, .018, .006], (0, 1, 0)), .004); F.add(el((.36, -.10, .34), (.05, .27, .31)), .008); F.add(el((.41, -.10, .34), (.03, .09, .10)), .01); return F, 5200
def s_horse():
    """Heavy draught horse straining, head drawn down to its chest, collar and traces (859, 862); true size, hoofs on z = 0, facing -y."""
    F = sdf.Field((-.75, -2.55, -.03), (.75, 2.35, 2.95), .030); T = lambda p, w, t=None, n=(1, 0, 0), k=.1, **kw: F.add(tb(p, w, t, n, 10), k, **kw); E = lambda c, r, k=.1: F.add(el(c, r), k)
    T([(0, 1.75, 1.72), (0, 1.35, 1.86), (0, .75, 1.72), (0, .1, 1.68), (0, -.45, 1.72), (0, -.80, 1.66)], [.36, .47, .50, .50, .46, .34], [.38, .48, .50, .52, .52, .42], (0, 0, 1), .15); [E((s * .24, 1.45, 1.78), (.27, .42, .42), .15) for s in (-1, 1)]; [E((s * .25, -.50, 1.62), (.23, .34, .44), .15) for s in (-1, 1)]; T([(0, -.35, 2.20), (0, .1, 2.18), (0, .9, 2.24)], [.14, .10, .16], k=.15)
    T([(0, -.45, 2.02), (0, -.95, 2.36), (0, -1.38, 2.46), (0, -1.66, 2.34)], [.24, .20, .17, .15], [.50, .44, .35, .26], (0, -.5, 1), .14); H_.head(F, (0, -1.62, 2.44), (0, -1.90, 1.22), (1, 0, 0), .01, .05)
    H_.foreleg(F, (.27, -.55, 1.38), (.27, -1.12, 1.02), (.27, -.88, .34), (.27, -1.12, .0), (1, 0, 0), 1.24); H_.foreleg(F, (-.27, -.42, 1.35), (-.27, -.42, .82), (-.27, -.18, .24), (-.27, -.42, .0), (1, 0, 0), 1.24); H_.hindleg(F, (.30, 1.10, 1.30), (.28, 1.75, .92), (.28, 1.62, .26), (.28, 1.36, .0), (1, 0, 0), 1.24); H_.hindleg(F, (-.30, .95, 1.26), (-.28, 1.25, .82), (-.28, .92, .26), (-.28, .66, .0), (1, 0, 0), 1.24)
    r = np.random.default_rng(1); a = [(s * .06, -.45 - 1.15 * q, 2.55 + .24 * math.sin(q * 2.4) - .02) for q in np.linspace(0, 1, 13) for s in (-1, 1)]; locks(F, a, [(x * 4.6, y + r.normal(-.05, .05), z - r.uniform(.28, .50)) for x, y, z in a], .055, 3, .08, .02); locks(F, [(.04 * i, 2.02, 1.88) for i in range(-3, 4)], [(.07 * i, 2.12, .85 + .06 * abs(i)) for i in range(-3, 4)], .07, 4, .06, .03)
    c = [(.44 * math.sin(a), -.72 + .22 * math.cos(a), 1.82 + .62 * math.cos(a)) for a in np.linspace(0, 6.28, 19)]; F.add(tb(c, .085, .085, None, 4), .02); F.add(tb([(x * 1.08, y - .09, z * 1.0) for x, y, z in c], .035, None, None, 4), .012); [F.add(tb([(s * .47, -.66, 1.62), (s * .55, .2, 1.52), (s * .56, 1.2, 1.46), (s * .52, 2.2, 1.40)], .035, None, None, 8, info=True), .01, disp=lambda X, Y, Z, U: .008 * np.sin(U[0] * 75 + U[1])) for s in (-1, 1)]
    for p in ([(.17, -1.66, 2.05), (.0, -1.92, 2.0), (-.17, -1.66, 2.05)], [(.13, -1.76, 1.52), (0, -1.98, 1.50), (-.13, -1.76, 1.52)], [(.17, -1.55, 2.3), (.18, -1.68, 1.9), (.14, -1.78, 1.5)], [(-.17, -1.55, 2.3), (-.18, -1.68, 1.9), (-.14, -1.78, 1.5)]): F.add(tb(p, .03, .02, None, 6), .008)
    return F, 9500
def s_ox():
    """Plough ox, seen from the south as one round rump (697); true size, facing -y."""
    F = sdf.Field((-.85, -2.35, -.03), (.85, 2.10, 2.75), .032); T = lambda p, w, t=None, n=(0, 0, 1), k=.12: F.add(tb(p, w, t, n, 10), k); E = lambda c, r, k=.12, **kw: F.add(el(c, r), k, **kw)
    T([(0, 1.45, 1.82), (0, .9, 1.90), (0, .2, 1.72), (0, -.5, 1.76), (0, -.95, 1.78)], [.40, .56, .60, .56, .38], [.50, .62, .62, .66, .52], k=.2); [E((s * .30, 1.05, 1.85), (.27, .48, .56)) for s in (-1, 1)]; [E((s * .30, -.60, 1.62), (.24, .36, .50)) for s in (-1, 1)]; T([(0, -.8, 1.95), (0, -1.25, 2.02), (0, -1.60, 1.98)], [.30, .26, .20], [.48, .40, .28]); T([(0, -.85, 1.35), (0, -1.15, 1.45), (0, -1.45, 1.65)], [.06, .06, .05], [.22, .18, .1])
    T([(0, -1.55, 2.10), (0, -1.80, 1.85), (0, -2.02, 1.50), (0, -2.10, 1.38)], [.24, .20, .14, .13], [.17, .18, .13, .11], (0, -1, .5), .06); E((0, -2.12, 1.36), (.14, .10, .10), .04)
    for s in (-1, 1):
        T([(s * .16, -1.58, 2.18), (s * .45, -1.62, 2.26), (s * .66, -1.72, 2.46), (s * .66, -1.80, 2.66)], [.075, .065, .045, .01], k=.03); T([(s * .20, -1.56, 2.04), (s * .42, -1.52, 1.98), (s * .52, -1.54, 1.90)], [.05, .09, .02], [.03, .03, .01], (0, -1, .3), .03); E((s * .17, -1.80, 1.96), (.045, .05, .04), .015); E((s * .06, -2.19, 1.40), (.03, .03, .025), .01, sub=True)
        a = -.18 * s; H_.foreleg(F, (s * .30, -.55 + a, 1.25), (s * .28, -.62 + a, .72), (s * .28, -.58 + a, .22), (s * .28, -.80 + a, .0), (1, 0, 0), 1.3); H_.hindleg(F, (s * .32, .85 - a, 1.30), (s * .30, 1.36 - a, .80), (s * .30, 1.22 - a, .24), (s * .30, .96 - a, .0), (1, 0, 0), 1.3)
    T([(0, 1.72, 2.25), (.04, 1.94, 1.9), (.05, 1.90, 1.3), (.05, 1.84, .85)], [.07, .05, .045, .07], (1, 0, 0) and None, k=.04); F.add(tb([(-.75, -1.22, 2.42), (0, -1.22, 2.50), (.75, -1.22, 2.42)], .085, None, None, 8), .02); return F, 6500
def s_seahorse():
    """Neck and head of a sea horse among the rocks, mane flying; true size, facing -y."""
    F = sdf.Field((-.60, -1.75, -.25), (.60, 1.0, 1.75), .030); F.add(tb([(0, .75, .05), (0, .15, .62), (0, -.45, 1.02), (0, -.80, 1.05)], [.34, .26, .19, .16], [.62, .50, .36, .27], (0, -.6, 1), 10), .1); H_.head(F, (0, -.72, 1.18), (.05, -1.25, .12), (1, 0, 0), .02, .05); r = np.random.default_rng(3); a = [(s * .05, .55 - 1.2 * q, .85 + .50 * math.sin(q * 1.9)) for q in np.linspace(0, 1, 11) for s in (-1, 1)]; locks(F, a, [(x * 5 + r.normal(0, .05), y + r.uniform(.1, .35), z - r.uniform(.15, .42)) for x, y, z in a], .06, 5, .12, .02); [H_.foreleg(F, (s * .26, .1, .35), (s * .30, -.62, .30), (s * .32, -.70, -.05), (s * .32, -.95, -.15), (1, 0, 0), .8) for s in (-1, 1)]; return F, 4300
def s_trophy():
    """Cuirass with a plumed helmet, flags, shields and cannon (697, 862); true size, facing -y."""
    F = sdf.Field((-1.12, -.85, -.03), (1.12, .60, 2.62), .028); T = lambda p, w, t=None, n=(0, 1, 0), k=.03, **kw: F.add(tb(p, w, t, n, 8), k, **kw); E = lambda c, r, k=.03, R=None, **kw: F.add(el(c, r, R), k, **kw)
    T([(0, -.05, .55), (0, -.08, .85), (0, -.10, 1.25), (0, -.05, 1.48)], [.36, .31, .42, .24], [.30, .27, .33, .22], k=.05); [E((s * .17, -.36, 1.22), (.17, .10, .15), .05) for s in (-1, 1)]; [T([(s * .38, -.05, 1.42), (s * .55, -.08, 1.22), (s * .56, -.10, .98)], [.16, .15, .10], k=.03) for s in (-1, 1)]; [T([(x, -.32 + abs(x) * .3, .62), (x * 1.1, -.36 + abs(x) * .3, .36)], [.075, .06], [.04, .03], k=.01) for x in np.linspace(-.32, .32, 5)]
    E((0, -.08, 1.80), (.21, .26, .25), .03); E((0, -.34, 1.72), (.13, .14, .12), .02, sub=True); T([(-.2, -.20, 1.86), (0, -.36, 1.90), (.2, -.20, 1.86)], [.05, .05, .05], [.025, .025, .025], (0, 0, 1), .01); T([(0, -.20, 2.08), (0, .02, 2.22), (0, .26, 2.14), (0, .36, 1.88)], [.09, .12, .12, .05], [.12, .15, .14, .06], (0, 0, 1), .03)
    for s in (-1, 1):
        for a, r in ((.52, .24), (.84, .20)): x = s * a; F.add(tb([(s * .35, .10, .4), (x, .12, 2.0 + .25 * (a < .8)), (x * 1.03, .12, 2.25 + .28 * (a < .8))], [.03, .03, .005]), .01); cloth(F, [[(x - s * .02, .08, 2.02), (x - s * .10, .02, 2.0), (x - s * .22, .05, 1.92)], [(x + s * .04, .0, 1.5), (x - s * .10, -.10, 1.5), (x - s * .26, .0, 1.42)], [(x + s * .06, -.05, .9), (x - s * .08, -.18, .88), (x - s * .24, -.05, .85)]], .03, folds=4, amp=.07, width=.11, seed=int(9 * a) + s, flip=-s, k=.02)
        F.add(H_.cone((s * .40, .05, .20), (s * .86, -.52, .30), .15, .12, 1., None, .02), .01); F.add(H_.cone((s * .82, -.47, .29), (s * .88, -.55, .305), .16, .15, 1., None, .01), .01); E((s * .885, -.56, .305), (.07, .07, .07), .01, sub=True); E((s * .30, -.45, .14), .14, .02); E((s * .62, -.20, .62), (.24, .08, .30), .015, sdf.frame(A(s * .5, -1, .2), A(s * .3, 0, 1)))
    [E((x, -.55, .11), .11, .02) for x in (-.12, .1)]; E((0, .0, .05), (.85, .42, .09), .04); return F, 5200
def s_eagle():
    """Eagle on a corner of the head, wings half open along both faces; true size, facing -y."""
    F = sdf.Field((-1.35, -.75, -.03), (1.35, 1.35, 2.15), .028); T = lambda p, w, t=None, n=(1, 0, 0), k=.05, **kw: F.add(tb(p, w, t, n, 8), k, **kw); T([(0, .12, .35), (0, -.05, .85), (0, -.10, 1.25), (0, -.14, 1.52)], [.18, .29, .26, .15], [.17, .27, .25, .15], (0, 1, 0), .08); F.add(el((0, -.24, 1.70), (.14, .19, .15)), .05); T([(0, -.38, 1.72), (0, -.52, 1.70), (0, -.56, 1.60)], [.065, .05, .015], k=.02); [F.add(el((s * .12, -.33, 1.74), (.02, .03, .025)), .01, sub=True) for s in (-1, 1)]
    for s in (-1, 1): wing(F, (s * .22, -.05, 1.35), (s * .62, .22, 1.72), (s * 1.12, .85, .55), unit(A(s * .7, -.7, .1)), .13, (-s * .2, -.2, -1), (6, 6), .01, 3, .35); T([(s * .13, -.05, .5), (s * .15, -.18, .28), (s * .15, -.22, .10)], [.12, .08, .05]); [T([(s * .15, -.20, .10), (s * .15 + d, -.36, .08), (s * .15 + d * 1.2, -.42, .02)], [.035, .03, .01], k=.015) for d in (-.08, 0, .08)]
    [T([(x, .20, .45), (x * 1.3, .22, .05)], [.07, .09], [.03, .025], (0, 1, 0), .02) for x in (-.14, 0, .14)]; return F, 3200
SCULPT = dict(marques=s_marques, lisboa=s_lisboa, push=s_push, hood=s_hood, rope=s_rope, apron=s_apron, basket=s_basket, giant=s_giant, figurehead=s_figurehead, minerva=s_minerva, horse=s_horse, ox=s_ox, seahorse=s_seahorse, trophy=s_trophy, eagle=s_eagle); FIG = {}
def figures():
    """Sculpt, or take back from the last marques.blend."""
    redo = opt('--sculpt', '').split(','); keep = [n for n in SCULPT if ('--keep' in ARG or redo[0]) and n not in redo and (HERE / 'marques.blend').exists()]
    if '--plain' in ARG: FIG.update({n: (A((0, 0, 0), (.1, 0, 0), (0, .1, 0), (0, 0, .1)), [[0, 2, 1], [0, 1, 3], [1, 2, 3], [2, 0, 3]], np.ones(4), np.ones((4, 3))) for n in SCULPT}); return
    if keep:
        with bpy.data.libraries.load(str(HERE / 'marques.blend')) as (a, b): b.meshes = ['sculpt_' + n for n in keep if 'sculpt_' + n in a.meshes]
        for me in b.meshes: v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); t = lambda n, k: (lambda q: (me.attributes[n].data.foreach_get('value' if k == 1 else 'vector', q), q.reshape(-1, k) if k > 1 else q)[1])(np.empty(len(me.vertices) * k, np.float32)); FIG[me.name[7:]] = (v.reshape(-1, 3), [list(p.vertices) for p in me.polygons], t('ao', 1), t('nr', 3)); me.use_fake_user = True
    import time; todo = [n for n in SCULPT if n not in FIG and (not redo[0] or n in redo)]
    if todo: sculptors()
    for n in todo:
        t = time.time(); F, faces = SCULPT[n](); FIG[n] = v, f, ao, nr = skin(F, faces); old = bpy.data.meshes.get('sculpt_' + n); old and bpy.data.meshes.remove(old); me = bpy.data.meshes.new('sculpt_' + n); me.from_pydata(v.tolist(), [], f); me.attributes.new('ao', 'FLOAT', 'POINT').data.foreach_set('value', ao.astype(np.float32)); me.attributes.new('nr', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', nr.astype(np.float32).ravel()); me.use_fake_user = True; print('FIG', n, len(f), v.min(0).round(2), v.max(0).round(2), round(time.time() - t, 1), 's', flush=True)
def place(m, name, k, x, y, z, yaw=0., mirror=False, mat='stone', tone=1.):
    """yaw 0 looks south, 90 east."""
    v, f, ao, n = FIG[name]; g = A(-1 if mirror else 1, 1, 1); v, n = v * g, n * g; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); R = A((c, -s, 0), (s, c, 0), (0, 0, 1)); v = v @ R.T * k + (x, y, z); up = np.clip((n @ R.T)[:, 2], 0, 1)[:, None]; ao = ao[:, None]
    if mat == 'bronze': r = np.random.default_rng(5); q = np.clip(.15 + .75 * up + .25 * np.sin(v[:, :1] * 2.1 + v[:, 2:] * 1.3), 0, 1) * ao; t = (A(.030, .036, .032) * (1 - q) + A(.115, .185, .160) * q) * (.35 + .65 * ao)
    else: t = A(*STONE) * tone * ao * (1 - .07 * up) * np.array([1, 1, 1]) * (A(1, .985, .95) * (1 - ao) + ao)
    m.add(v.tolist(), [q[::-1] for q in f] if mirror else f, mat, True, t.tolist(), ((v @ A((1, -.3), (.6, .5), (0, 1))) / 2.4).tolist())

# ---- putting it together
MADE = []
def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    figures(); top = bpy.data.collections.new('marques'); bpy.context.scene.collection.children.link(top); MA = materials(); shared = {}
    def piece(name, fns, lm=True, dirty=True, sharp=True):
        m = Mesh(); [f(m) for f in fns]
        if dirty: weather(m)
        ob = K.build(m, name, top, MA, autouv, lightmap=lm); ob.data.transform(WORLD); finish(ob, sharp); MADE.append(ob); return ob
    def put(key, make, mat, lm=False, sharp=True):
        if key not in shared: ob = K.build(make(), 'mar_' + key, top, MA, autouv, lightmap=lm); finish(ob, sharp); shared[key] = ob.data
        else: ob = bpy.data.objects.new(f'mar_{key}_{shared[key].users}', shared[key]); top.objects.link(ob)
        ob.matrix_world = WORLD @ mat; MADE.append(ob)
    piece('mar_terrace', [terrace]); piece('mar_base', [base]); piece('mar_drum', [drum, temple]); piece('mar_shaft', [shaft]); piece('mar_head', [head]); piece('mar_runs', [stains], False, False)
    [put('lamp', lamp, at(x, y, 0), True) for x, y in LAMPS]
    for w in WALLS:
        for p in (w[0], w[-1]): put('post', post, at(p[0] - (.0 if abs(p[1]) > 11 else math.copysign(.02, p[0])), p[1], 46.0))
        for a, b in zip(w, w[1:]):
            a, b = A(*a), A(*b); L = np.linalg.norm(b - a); d = (b - a) / L; o = A(d[1], -d[0]) * .10; e0, e1 = [(1.42 if any(np.hypot(*(p - q)) < .1 for q in LAMPS) else .34 if any(np.allclose(p, q) for q in (w[0], w[-1])) else .02) for p in (a, b)]; n = round((L - e0 - e1) / .95)
            if n < 1: continue
            s = (L - e0 - e1) / n; [put('rail', lambda: railpanel(.95), Matrix.Translation((*(a + d * (e0 + s * (i + .5)) + o), 46.06)) @ Matrix(((d[1], d[0], 0, 0), (-d[0], d[1], 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Diagonal((1, s / .95, 1, 1))) for i in range(n)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = math.degrees(math.atan2(sx * .72, -sy * .70)); put('trophy', lambda: (lambda m: (place(m, 'trophy', .94, 0, 0, 0), m)[1])(Mesh()), at(sx * 2.27, sy * 2.82, 55.74, a), True, False); put('eagle', lambda: (lambda m: (place(m, 'eagle', 1, 0, 0, 0), m)[1])(Mesh()), at(sx * 1.98, sy * 2.68, 67.05, a), True, False)
    fig = lambda name, *fns: piece('fig_' + name, fns, dirty=False, sharp=False); W = lambda *a, **k: lambda m: place(m, *a, **k)
    if BARE: fig = lambda *a: None
    fig('marques', W('marques', 4.47, -.33, .10, TOP + .10, mat='bronze')); fig('woman', W('lisboa', 2.42, .02, -5.1, 54.42)); fig('minerva', W('minerva', 2.64, 0, 6.9, 48.7, 180., mat='bronze'))
    plain = lambda f: lambda m: (lambda t: (f(t), weather(t), m.join(t)))(Mesh())
    fig('group_west', W('horse', 1., -4.98, -2.15, 49.95), plain(cart), W('push', 1.95, -3.85, 4.15, 49.95, 0.), W('push', 1.92, -5.25, 2.35, 49.95, 38., mirror=True), W('hood', 1.98, -3.62, .55, 50.75, -55.), W('rope', 1.95, -3.72, -4.62, 49.95, -12.), W('push', 1.80, -3.35, -3.3, 50.25, 12., mirror=True), W('apron', 1.95, -2.72, -4.45, 49.95, -20.))
    fig('group_east', W('ox', 1., 4.95, -.70, 49.95, 180.), W('basket', 1.93, 3.72, -4.45, 49.95, 8.), W('rope', 1.88, 2.75, -4.75, 49.95, 18., mirror=True), sheaf, W('apron', 1.93, 3.62, 1.6, 49.95, 70., mirror=True), W('push', 1.93, 4.1, 4.5, 49.95, 25.))
    fig('ship', plain(ship), W('figurehead', 1.6, 0, -11.20, 47.33), W('giant', 2.8, -3.0, -9.75, 46.5, -22.), W('seahorse', 1., -1.45, -9.75, 45.95, -10.), plain(ruin), W('giant', 1.95, 3.0, -9.0, 46.5, 62.), lambda m: rocks(m, 2, 46, (-3.7, 3.7), (-10.3, -6.8), (46.35, 46.75), (.35, .75), 2600), lambda m: rocks(m, 5, 16, (-2.0, 2.0), (-12.0, -10.2), (46.3, 46.5), (.3, .55), 900), lambda m: rocks(m, 9, 10, (1.6, 3.6), (-8.4, -7.0), (46.9, 47.5), (.4, .7), 700))
    near = out(top, 'marques'); return near, far(MA)
def sheaf(m):
    """Bundle of corn between the reaper's hands."""
    t = Mesh(); r = np.random.default_rng(2)
    for i in range(34): a, q = r.uniform(0, 6.28), r.uniform(.2, 1); d = A(math.cos(a), math.sin(a), 0) * q; p = [d * .30 + A(0, 0, .05), d * .13 + A(0, 0, .72), d * .30 + A(0, 0, 1.25), d * .46 + A(0, 0, 1.52)]; tube(t, p, [.035, .03, .045, .012], 'stone', 4, True, tuple(np.array(STONE) * r.uniform(.7, 1.)))
    tube(t, [(.17 * math.cos(a), .17 * math.sin(a), .72) for a in np.linspace(0, math.tau, 11)], .05, 'stone', 5, tint=STONE, up=(0, 0, 1)); moved(m, t, at(2.62, -4.95, 49.95, 9, 'Y'))
def finish(ob, sharp=True):
    me = ob.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); sharp and me.set_sharp_from_angle(angle=math.radians(28)); me.update(); a = me.color_attributes.get('Col')
    if a: c = np.empty(len(me.vertices) * 4, np.float32); a.data.foreach_get('color', c); me.color_attributes.remove(a); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.clip(c, 0, 1)); me.color_attributes.active_color = a
def pack(p):
    """Blender writes vertex colours and lightmap positions as floats: store them as whole numbers (plain glTF, no extension), a third of the file."""
    b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); B = b[28 + n:]; views = [B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in g['bufferViews']]; done = set()
    for q in (q for m in g['meshes'] for q in m['primitives']):
        for k in ('COLOR_0', 'TEXCOORD_1'):
            i = q['attributes'].get(k); a = g['accessors'][i] if i is not None else {}
            if i in done or a.get('componentType') != 5126: continue
            done.add(i); v = np.frombuffer(views[a['bufferView']], '<f4', a['count'] * (w := int(a['type'][3])), a.get('byteOffset', 0)).reshape(-1, w); assert sum(x.get('bufferView') == a['bufferView'] for x in g['accessors']) == 1 and v.min() > -1e-3 and v.max() < 1.001, k
            if k == 'COLOR_0' and w == 3: v = np.hstack([v, np.ones((len(v), 1), 'f4')])
            fine = k != 'COLOR_0' or v[:, :3].max() < .4                                               # dark bronze needs the finer steps
            views[a['bufferView']] = np.round(np.clip(v, 0, 1) * (65535 if fine else 255)).astype('<u2' if fine else 'u1').tobytes(); a.update(componentType=5123 if fine else 5121, normalized=True, type=f'VEC{v.shape[1]}'); a.pop('min', 0); a.pop('max', 0)
    o = bytearray()
    for v, d in zip(g['bufferViews'], views): o += b'\0' * (-len(o) % 4); v.update(byteOffset=len(o), byteLength=len(d)); o += d
    o += b'\0' * (-len(o) % 4); g['buffers'][0]['byteLength'] = len(o); j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    p.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(o)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(o), b'BIN\0') + o)
def out(top, nm):
    """Count, save, export."""
    bpy.context.view_layer.update(); obs = list(top.objects); tri = lambda d: sum(len(p.vertices) - 2 for p in d.polygons); grp = {}
    for o in obs: b = o.data.name; grp[b] = grp.get(b, 0) + tri(o.data)
    n, k = sum(grp.values()), len({s.material.name for o in obs for s in o.material_slots}); print('TRIS', nm, n, 'unique', sum(tri(d) for d in {o.data for o in obs}), 'objects', len(obs), 'materials', k, grp)
    if nm == 'marques': bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'marques.blend'), compress=True)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; f = OUT / f'{nm}.glb'
    bpy.ops.export_scene.gltf(filepath=str(f), use_selection=True, export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); pack(f); print('GLB', nm, round(f.stat().st_size / 1e6, 3), 'MB', flush=True); return n, k, f.stat().st_size
def far(MA):
    """The distant one: plain bodies in one vertex-coloured material, the figures thinned out."""
    m = Mesh(); S, G = (.70, .665, .585), (.56, .53, .47); Q = lambda p, prof, t=S: solid(m, p, prof, 'far', t); inv = np.array(WORLD.inverted())
    cap(m, bow(STAIRS[0], 0)[::3] + WALLS[0][1:-1] + bow(STAIRS[1], 0)[::6] + WALLS[1][1:-1] + bow(STAIRS[2], 0)[::6] + WALLS[3][1:-1] + bow(STAIRS[3], 0)[::6] + WALLS[2][1:-1], 46., 'far', (.52, .46, .42))
    for st in STAIRS:                                                                               # closed bodies: nothing to look through
        n = len(st[8]) - 1; e = 3 if st[0] == 0 else 6
        for k in (0, n // 2, n) if n > 2 else (0, n): q = bow(st, k); q = q[::e] if k == 0 else [q[0]] + q[1:-1:e] + [q[-1]]; skirt(m, q, [(0, st[9] - .9), (0, st[8][k])], 'far', G); k and cap(m, q, st[8][k], 'far', G)
    for w in WALLS: skirt(m, w, [(.3, FOOT), (.3, 46.05), (.1, 46.05)], 'far', G); pass
    skirt(m, NOSE[::3] if len(NOSE) % 3 == 1 else NOSE[::2], [(.1, 45.9), (0, 46.6)], 'far', S)
    for sx in (-1, 1): Q(rect(1.7, 3.28, sx * 4.16, 0.), [(.45, 45.9), (.3, 47.5), (0, 49.95)]); Q(rect(1.15, 5.08, sx * 3.08, 0.), [(1., 45.9), (.6, 48.6), (.62, 49.1), (0, 49.95)])
    Q(rect(3.8, 2.2, 0, 4.75), [(.2, 45.9), (0, 48.5)]); Q(rect(1.8, 2.1, 0, -5.1), [(.2, 46.), (0, 50.7)]); Q(rect(.74, .80, 0, -5.1), [(.4, 50.7), (0, 51.8), (0, 53.1), (.3, 53.8), (.1, 54.44)]); Q(rect(2.08, 1.75, 0, 4.2), [(0, 48.5), (0, 53.4), (.22, 54.0), (.22, 54.2)]); m.add([(-.85, 5.96, 48.7), (.85, 5.96, 48.7), (.85, 5.96, 53.1), (-.85, 5.96, 53.1)], [[1, 0, 3, 2]], 'far', tint=(.30, .28, .25)); m.add([(-2.35, 6.2, 54.2), (2.35, 6.2, 54.2), (0, 6.2, 55.05), (-2.35, 2.4, 54.2), (2.35, 2.4, 54.2), (0, 2.4, 55.05)], [[1, 0, 2], [0, 3, 5, 2], [4, 1, 2, 5]], 'far', tint=S)
    Q(rect(1.2, 1.25, 0, 7.55), [(.1, 45.9), (0, 48.7)]); Q(OCT, [(0, 49.9), (0, 53.75), (.27, 54.0), (.27, 54.2), (-.1, 54.25), (-.15, 54.96)]); Q([(sx * x, sy * y) for x, y, sx, sy in ((1.65, 3.12, -1, -1), (1.65, 3.12, 1, -1), (2.69, 2.04, 1, -1), (2.69, 2.04, 1, 1), (1.65, 3.12, 1, 1), (1.65, 3.12, -1, 1), (2.69, 2.04, -1, 1), (2.69, 2.04, -1, -1))], [(0, 54.9), (0, 55.7), (-.15, 57.45)]); a, b = [(x, y, 54.9) for x, y in rect(2.20, 2.80)], [(x, y, 67.) for x, y in rect(1.84, 2.53)]; m.add(a + b, [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)], 'far', tint=S)
    Q(rect(1.93, 2.62), [(-.4, 66.95), (.06, 66.95), (.1, 67.8), (.35, 69.), (.56, 69.6), (.56, 69.8), (0, 69.9)]); Q(rect(1.9, 2.3), [(0, 69.8), (0, 70.7), (-.14, 70.8), (-.14, 71.84), (-.30, 71.95), (-.30, 73.05), (-.62, TOP)])
    def oval(t, a, h, cz, o0, o1, n=12):                                                            # medallion: raised ring round a darker, sunk field
        e = [(math.cos(w), math.sin(w)) for w in np.arange(n) * math.tau / n]; R = [[(o, a * k * y, cz + h * k * z) for y, z in e] for o, k in ((o0, 1.12), (o1, 1.06), (o1, .86), (o1 - .12, .82))]
        t.add([p for q in R for p in q], [[b * n + i, b * n + (i + 1) % n, b * n + n + (i + 1) % n, b * n + n + i] for b in range(3) for i in range(n)], 'far', tint=S); t.add(R[3], [list(range(n))], 'far', tint=(.60, .565, .49))
    for side in range(4):
        wide = side % 2; o = 1.93 if wide else 2.62; t = Mesh(); oval(t, *((1.66, 1.06, 68.22) if wide else (.98, 1.10, 68.20)), .0, .52); w0 = 2.25 if wide else 1.60; e = [(w0 * math.cos(w), 69.3 + 1.46 * math.sin(w)) for w in np.linspace(0, math.pi, 8)]; k = len(e)      # arch over it
        t.add([(q, y * f, 69.3 + (z - 69.3) * f) for q, f in ((-.4, 1), (.62, 1), (.62, .72), (.46, .72)) for y, z in e], [[b * k + i, b * k + i + 1, b * k + k + i + 1, b * k + k + i] for b in range(3) for i in range(k - 1)], 'far', tint=S); t.add([(.46, y * .72, 69.3 + (z - 69.3) * .72) for y, z in e], [list(range(k))], 'far', tint=(.62, .585, .51)); face(m, t, side, o)
        w = .95 if side in (0, 2) else 1.50; b = SB(60) if side in (0, 2) else WB(60)               # the shaft's relief: written field and the two rusticated edges
        for y0, y1, p, c in ((-w * .95, w * .95, .13, (.655, .62, .54)), (-b, -b + .33, .07, S), (b - .33, b, .07, S)): m.add([(*P(side, y, D(side, z) + q), z) for z in (57.5, 67.02) for y, q in ((y0, -.3), (y0 + .03, p), (y1 - .03, p), (y1, -.3))], [[i, i + 1, i + 5, i + 4] for i in range(3)], 'far', tint=c)
    for sx in (-1, 1):
        for sy in (-1, 1): Q(rect(.42, .46, sx * 1.86, sy * 2.52), [(0, 68.8), (.08, 69.3), (.20, 69.6), (.20, 69.8), (.02, 69.92)])
    t = Mesh(); oval(t, .40, .54, 53.15, -.05, .22, 10); face(m, t, 0, 5.98)
    for x, y in LAMPS:                                                                              # 124 triangles each: foot, shaft, globe, four arms with pale lanterns
        loft(m, x, y, [(1.36, FOOT), (1.28, 47.2), (.74, 47.65), (.68, 48.35)], 0, 4, 0., 'far', S); loft(m, x, y, [(.52, 48.3), (.50, 49.7), (.27, 50.0), (.21, 51.7), (.38, 52.5)], 0, 4, .5, 'far', S); IR, PALE = (.10, .11, .11), (.86, .85, .80)
        def lantern(cx, cy, r, zs, cap): q = [(cx + r * math.cos(a), cy + r * math.sin(a), zs[1]) for a in np.arange(4) * math.pi / 2]; m.add([(cx, cy, zs[0])] + q, [[0, 1 + (i + 1) % 4, 1 + i] for i in range(4)], 'far', tint=PALE); m.add([(cx, cy, zs[2])] + q, [[0, 1 + i, 1 + (i + 1) % 4] for i in range(4)], 'far', tint=cap)
        lantern(x, y, .25, (52.45, 52.86, 53.11), PALE)
        for a in np.arange(4) * math.pi / 2 + math.pi / 4:
            d, e = A(math.cos(a), math.sin(a)), A(-math.sin(a), math.cos(a)); m.add([(*(A(x, y) + d * u + e * w), z + h) for u, z in ((.40, 49.42), (1.27, 49.66)) for w, h in ((-.05, .03), (.05, .03), (0, -.05))], [[0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]], 'far', tint=IR); lantern(*(A(x, y) + d * 1.27), .25, (49.62, 50.28, 50.72), IR)
    for x, y in [p for w in WALLS for p in (w[0], w[-1])]: loft(m, x, y, [(.50, FOOT), (.42, 47.2)], 0, 4, .5, 'far', S)
    cap(m, NOSE, 46.58, 'far', G)
    if not BARE:                                                                                    # the ship, its rocks and the fallen gable belong to the figures
        rib = [[(sx * w * a, y, k + (g - k) * b) for sx, a, b in ((1, 1.0, 1), (1, 1.12, .6), (1, .25, 0), (-1, .25, 0), (-1, 1.12, .6), (-1, 1.0, 1))] for y, w, g, k in ((-6.6, 2.0, 49.6, 46.4), (-9.0, 1.8, 49.15, 46.4), (-10.35, 1.05, 49.2, 46.5), (-11.35, .16, 49.4, 47.4))]      # the ship's hull, closed: thinning the real one leaves splinters
        m.add([p for q in rib for p in q], [[i * 6 + j, i * 6 + j + 1, i * 6 + j + 7, i * 6 + j + 6][::-1] for i in range(3) for j in range(5)] + [[i * 6 + 5, i * 6, i * 6 + 6, i * 6 + 11][::-1] for i in range(3)] + [[18, 19, 20, 21, 22, 23][::-1]], 'far', tint=S); lantern(0, -11.2, .42, (47.9, 49.2, 50.2), S)
        t = Mesh(); solid(t, rect(1.3, .66), [(-.6, 0), (-.1, 0), (-.1, .3), (0, .52)], 'far', S); t.add([(x, y, z) for y in (-.72, .72) for x, z in ((-1.38, .52), (1.38, .52), (0, 1.12))], [[0, 1, 2], [4, 3, 5], [1, 4, 5, 2], [3, 0, 2, 5]], 'far', tint=S); moved(m, t, Matrix.Translation((3.15, -8.3, 47.72)) @ Matrix.Rotation(math.radians(-14), 4, 'Y') @ Matrix.Rotation(math.radians(16), 4, 'X') @ Matrix.Rotation(math.radians(12), 4, 'Z'))      # fallen gable
        for x, y, w, h in ((-1.3, -10.3, .75, .75), (1.4, -10.2, .8, .7), (3.2, -8.2, 1.0, 1.3), (-3.3, -7.6, .9, .7), (3.5, -9.4, .5, .5), (0, -11.6, .6, .5)): loft(m, x, y, [(w, 46.5), (w * .7, 46.5 + h * .35), (w * .2, 46.5 + h * .6)], 0, 5, w, 'far', G)
    def thin(name, tris, m=m, tone=S, shell=.09):
        if name == 'giants': g = Mesh(); place(g, 'giant', 2.8, -3.0, -9.75, 46.5, -22.); place(g, 'giant', 1.95, 3.0, -9.0, 46.5, 62.); c = bpy.data.meshes.new(name); c.from_pydata(g.v, [], g.f); ob = bpy.data.objects.new(name, c); ob.matrix_world = WORLD; MADE.append(ob)
        ob = bpy.data.objects[name]; c = ob.data.copy()
        o = bpy.data.objects.new('thin', c); bpy.context.scene.collection.objects.link(o); e = o.modifiers.new('w', 'REMESH'); e.mode = 'VOXEL'; e.voxel_size = shell                   # one closed shell first: loose pieces cannot be thinned
        see = lambda: o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); k = sum(len(p.vertices) - 2 for p in see().polygons); g = see(); near = BVHTree.FromPolygons([v.co[:] for v in g.vertices], [list(p.vertices) for p in g.polygons]); e = o.modifiers.new('d', 'DECIMATE'); e.ratio = min(1, tris / k); r = see(); got = sum(len(p.vertices) - 2 for p in r.polygons)
        if got > tris * 1.03: e.ratio *= tris / got * .97; r = see()
        up = Vector((.0123, .0321, 1)).normalized()
        def inside(p):
            n = 0
            while (hit := near.ray_cast(p, up))[0]: n += 1; p = hit[0] + up * 1e-4
            return n % 2
        F_ = [list(p.vertices) for p in r.polygons]; back = {i for i, p in enumerate(r.polygons) if inside(p.center + p.normal * shell) and not inside(p.center - p.normal * shell)}; F_ = [q[::-1] if i in back else q for i, q in enumerate(F_)]      # a folded triangle has the stone in front of it: turn it
        print('THIN', name, tris, sum(len(q) - 2 for q in F_), 'turned', len(back)); mt = np.array(ob.matrix_world)
        for ob2 in [x for x in MADE if x.data == ob.data]: t = inv @ np.array(ob2.matrix_world); vv = np.array([p.co[:] for p in r.vertices]) @ t[:3, :3].T + t[:3, 3]; m.add(vv.tolist(), F_, 'far', True, tone)
        bpy.data.objects.remove(o)
    man = Mesh()
    if not BARE: thin('fig_marques', 660, man, (.050, .070, .062)); thin('fig_group_west', 450, shell=.12); thin('fig_group_east', 400, shell=.12); thin('giants', 300, shell=.10); thin('fig_woman', 180, shell=.11); thin('fig_minerva', 80, tone=(.06, .08, .07), shell=.10)
    thin('mar_trophy', 80, shell=.13); thin('mar_eagle', 60, shell=.13)
    c = bpy.data.collections.new('marques_far'); bpy.context.scene.collection.children.link(c); near = bpy.data.objects.get('fig_marques')
    if near: near.name = 'near'                                                                     # the statue carries the same name in both files
    for q, n in ((m, 'mar_far'), (man, 'fig_marques'))[:1 if BARE else 2]: ob = K.build(q, n, c, MA, autouv, lightmap=False); ob.data.transform(WORLD); ob.data.uv_layers.remove(ob.data.uv_layers[0]); finish(ob)
    N = out(c, 'marques_far')
    if not BARE: ob.name = 'fig_marques_far'
    if near: near.name = 'fig_marques'
    return N

# ---- pictures: the light, sky and view settings of tools/render.py
PHOTO = {'719': (-4.714, 1004.6177, 45.4458, .0654, .249, .0095, 892.93, 325.55, 1280, 577), '866': (-56.6824, 1052.7163, 46.6868, 1.2785, .2863, .0006, 938.71, 325.53, 1280, 720), '273': (-6.0654, 1254.0377, 134.8931, 3.1012, -.1938, -.0306, 1620.78, 627.67, 1920, 1280), '697': (-4.2745, 997.9887, 45.4975, .0549, .2621, -.0003, 3082.64, 1449.95, 1920, 2880)}      # solved from the photos: marques.md
PHOTO |= {'859': (-60.3642, 1036.8144, 46.8099, 1.16933, 0.08262, 0.00726, 7507.94, 368.0, 1280, 736), '856': (-18.7212, 1023.3568, 46.7892, 0.38042, 0.13928, -0.04075, 9695.26, 611.0, 1280, 1222), '862': (-15.2957, 1057.8040, 47.0223, 1.72234, 0.51336, 0.00506, 2774.88, 853.5, 1280, 1707), '692': (-100.1601, 1037.9977, 46.5954, 1.37505, 0.23533, -0.03752, 7971.43, 853.5, 1280, 1707), '854': (2.6555, 944.4950, 46.5954, -0.03607, 0.25373, -0.01157, 21628.14, 960.0, 1280, 1920), '707': (-1.3510, 1083.2280, 47.2950, 3.17280, 0.74200, -0.01300, 1301.95, 986.0, 1280, 1972)}      # near photos, solved in parts/pombal/measure; 707 flipped back, solved with 273
VIEW = {'eye': ((-13.5, -21.5, 46.45), (-2.2, -6.5, 49.3), 24), 'west': ((-19., -2.5, 47.0), (-4., -1.2, 51.2), 30), 'south': ((-3., -24., 46.6), (-.3, -8., 49.0), 34), 'statue': ((-9., -34., 60.), (0, 0, 76.6), 85), 'top': ((-22., -26., 62.), (0, 0, 66.), 50), 'eagles': ((-22., -26., 70.), (0, 0, 69.), 110), 'east': ((19., -10., 47.0), (3.5, -2., 51.), 30), 'north': ((-7., 21., 47.2), (0, 5., 50.6), 28), 'lamp': ((-16.5, -17.5, 46.6), (-10.8, -11.3, 49.0), 30), 'drum': ((-12., -16., 52.), (-.8, -2., 56.), 45), 'd170': ((-1., -170., 41.11), (0, 0, 61.8), 86)}      # d170: 1.7 m over the avenue (cache/height.npz)
def shots(names):
    s = bpy.context.scene; Wd = int(opt('--res', 1280)); L = json.loads((ROOT / 'layout.json').read_text())
    if '--glb' in ARG: [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; bpy.ops.import_scene.gltf(filepath=str(OUT / ('marques_far.glb' if FARSHOT else 'marques.glb')))
    else: [bpy.data.objects.remove(o) for o in [x for x in bpy.data.objects if x.name.endswith('_far') != FARSHOT]]
    def plain(n, col): m = bpy.data.materials.new(n); m.use_nodes = True; i = m.node_tree.nodes['Principled BSDF'].inputs; i['Base Color'].default_value = (*col, 1); i['Roughness'].default_value = .9; return m
    def disc(n, col, r0, r1, dz): me = bpy.data.meshes.new(n); g = lambda x, y: float(np.interp(y, [-300, -240, -170, -110, -60, -18, 14, 60, 100], [33.98, 36.32, 39.41, 42.11, 43.79, 44.85, 45.64, 46.84, 49.17])) + dz; q = [(r * math.cos(a), r * math.sin(a)) for r in np.linspace(r0, r1, 24) for a in np.arange(72) * math.tau / 72]; me.from_pydata([tuple(WORLD @ Vector((x, y, g(x, y)))) for x, y in q], [], [[j * 72 + i, j * 72 + (i + 1) % 72, (j + 1) * 72 + (i + 1) % 72, (j + 1) * 72 + i] for j in range(23) for i in range(72)]); me.materials.append(plain(n, col)); s.collection.objects.link(bpy.data.objects.new(n, me))
    disc('road', (.085, .085, .088), 5., 400., -.03); disc('grass', (.075, .11, .035), 24., 32., .05)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
    grey = nt.nodes.new('ShaderNodeRGBToBW'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], grey.inputs[0]); nt.links.new(sky.outputs[0], mix.inputs[6]); nt.links.new(grey.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], bg.inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 3000; cam.data.sensor_width = 36
    if '--backs' in ARG:                                                                            # faces seen from behind glow red
        for mm in {x.material for o in bpy.data.objects if o.name.startswith(('mar_', 'fig_')) for x in o.material_slots}:
            t = mm.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); g, e, x = t.nodes.new('ShaderNodeNewGeometry'), t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeMixShader'); e.inputs[0].default_value = (1, 0, 0, 1); e.inputs[1].default_value = 3; old = o.inputs[0].links[0].from_socket; t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(old, x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for q in pr.devices: q.use = q.type == 'METAL'
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 128; s.cycles.time_limit = float(opt('--seconds', 9)); s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 64; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05 + float(opt('--ev', 0)); v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20; nn = int(opt('--nn', 1)); U = WORLD @ Matrix.Translation((-CX, -CY, 0))
    for k, n in enumerate(names):
        r.resolution_x = Wd; r.resolution_y = round(Wd * 2 / 3); cam.data.shift_y = 0
        if n in PHOTO:
            uc, sc, zc, yaw, pit, rol, f, cy, pw, ph = PHOTO[n]; fw = Vector((math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit))); rt = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = rt.cross(fw); a, b = math.cos(rol), math.sin(rol); X, Yv = a * rt + b * up, a * up - b * rt; mt = Matrix((X, Yv, -fw)).transposed().to_4x4(); mt.translation = (uc, sc, zc)
            cam.matrix_world = U @ mt; big = max(pw, ph); cam.data.lens = f / big * 36; cam.data.shift_y = (cy - ph / 2) / big; r.resolution_y = round(Wd * ph / pw)
        else: a, b, mm = VIEW[n]; a, b = WORLD @ Vector(a), WORLD @ Vector(b); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm
        r.use_border = r.use_crop_to_border = n == '273'
        if n == '273': r.resolution_x, r.resolution_y = Wd * 5, round(Wd * 10 / 3); r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .42, .62, .14, .44      # the monument is a fifth of that photo
        r.filepath = str((HERE / 'shots' if OUT == HERE else OUT) / f'marques-{nn + k:02d}-{n}{"-far" if FARSHOT else ""}.jpg'); bpy.ops.render.render(write_still=True); print('SHOT', r.filepath, flush=True)

if __name__ == '__main__' and opt('--sculpt'):
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; figures(); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'marques.blend'), compress=True)
elif __name__ == '__main__':
    N = main() if '--old' not in ARG else None
    if opt('--shot'): shots(opt('--shot').split(','))
    if opt('--shotfar'): FARSHOT = True; ARG.append('--glb'); shots(opt('--shotfar').split(','))
    if N: assert N[0][0] <= 170000 and N[1][0] <= 5000, 'too heavy'; assert N[0][1] <= 10 and N[1][1] == 1, 'too many materials'; assert N[0][2] <= 8e6, 'file too big'
