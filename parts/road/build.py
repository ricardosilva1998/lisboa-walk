# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rossio test corner: sett road, inlaid limestone markings, gully grates, covers, gutter litter.
blender -b --factory-startup -P parts/road/build.py [-- --textures]   (textures are remade when missing or asked for)
Colour and wear at road scale live in the vertex colour `wear`: it multiplies the base colour. The attribute `_ROUGH` multiplies the roughness."""
if __name__ != '__main__': raise SystemExit('build.py writes part.blend and part.glb: run it, never exec or import it')
import ast
import math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
D = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(D))
OUT = D / 'cache' if '--try' in sys.argv else D; OUT.mkdir(exist_ok=True)      # --try: a test build, part.glb stays as it is
import stones as st
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0
rng = np.random.default_rng(1755); P, SH = st.P, st.P * 9
W_KERB, SQ_W, SQ_S, SQ_E, E_KERB = -33.4, -22.4, -74.8, 23.2, 34.7        # layout.json
CH = P * 3                                                                 # three gutter rows along the west kerb

# ---------- textures
TEX = D / 'tex'; TEX.mkdir(exist_ok=True)
def save(name, rgb, q):
    h, w = rgb.shape[:2]; im = bpy.data.images.new(name, w, h); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.concatenate([np.clip(rgb, 0, 1), np.ones((h, w, 1))], -1).astype(np.float32).ravel())
    im.file_format = 'WEBP'; im.save(filepath=str(TEX / f'{name}.webp'), quality=q); bpy.data.images.remove(im)
def textures():
    for name, (c, h, r), px, q in [('sett', st.road_tile(), st.PX, 64), ('white', st.white_cells(), .00095, 85), ('iron', st.grain('iron', 3), .001, 85), ('mortar', st.grain('mortar', 4), .001, 80)]:
        save(name + '_base', st.srgb(c), q); save(name + '_normal', st.normal(h, px), q + 4)
        save(name + '_orm', np.stack([np.ones_like(r), r, np.full_like(r, .55 if name == 'iron' else 0)], -1), q - 12)
if '--textures' in sys.argv or len(list(TEX.glob('*.webp'))) < 12: textures()

mats = {}
def material(name):
    m = bpy.data.materials.new('road_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def img(kind, cs):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(TEX / f'{name}_{kind}.webp'), check_existing=True); n.image.colorspace_settings.name = cs; return n
    c, n, r = img('base', 'sRGB'), img('normal', 'Non-Color'), img('orm', 'Non-Color')
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; nt.links.new(n.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0], sep.inputs[0]); nt.links.new(sep.outputs['Green'], b.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], b.inputs['Metallic'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
    at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'wear'
    col = [s for s in mx.inputs if s.type == 'RGBA']; out = [s for s in mx.outputs if s.type == 'RGBA'][0]
    nt.links.new(c.outputs[0], col[0]); nt.links.new(at.outputs['Color'], col[1]); nt.links.new(out, b.inputs['Base Color'])
    if name == 'sett':      # in shade the walk's sky light turned the road navy: a faint warm light of its own, like the bounce off sunny fronts
        em = nt.nodes.new('ShaderNodeMix'); em.data_type = 'RGBA'; em.blend_type = 'MULTIPLY'; em.inputs['Factor'].default_value = 1
        a, f = [s for s in em.inputs if s.type == 'RGBA']; nt.links.new(c.outputs[0], a); f.default_value = (*WARM, 1)
        nt.links.new([s for s in em.outputs if s.type == 'RGBA'][0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    mats[name] = (m, sep, b); return m
WARM = (.030, .015, 0)
M = [material('sett'), material('white'), material('mortar'), material('iron')]
SETT, WHITE, MORTAR, IRON = range(4)

# ---------- smooth random fields over the ground
def field(seed, wl, n=26):
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, n); k = 2 * np.pi / (wl * r.uniform(.7, 1.6, n)); kx, ky, ph = k * np.cos(a), k * np.sin(a), r.uniform(0, 6.283, n)
    def f(x, y): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return np.cos(x[..., None] * kx + y[..., None] * ky + ph).sum(-1) * math.sqrt(2 / n)
    return f
def sm(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
bow, bow2, settle, blot, blot2, fineb, edge, dustn, broad = (field(s, w) for s, w in [(1, 6), (2, 15), (3, 2.6), (4, 6), (5, 1.7), (6, .55), (7, .9), (8, 2.2), (9, 9)])

# ---------- where each laying direction applies
SEAM = [(-18.5, -70.0), (-22.4, -73.0), (-22.8, -77.8), (-26.8, -80.6), (-30.7, -90.0), (-31.2, -110.0)]     # passes south of the crossing
ESEAM = [(18, -70), (23.6, -77.5), (26.5, -88), (28, -110)]
TOOTH = 2 * P
def line_x(L, y):      # a toothed seam: two rows at a time end on a whole stone, never a ruled line
    q = (np.floor(np.asarray(y, float) / TOOTH) + .5) * TOOTH; return np.round(np.interp(-q, [-p[1] for p in L], [p[0] for p in L]) / .125) * .125
def zone(x, y):
    """0 rows across the west road, 1 rows across the south road, 2 rows across the east road"""
    return np.where(x < line_x(SEAM, y), 0, np.where(x > line_x(ESEAM, y), 2, 1))
def delta(z, a, b): return .008 * bow(a + 50 * z, b) + .028 * bow2(a, b + 40 * z)        # the rows wander
def to_st(z, x, y): return (y, -x + delta(1, y, x)) if z == 1 else (x, y - delta(z, x, y))
def from_st(z, s, t):
    o = np.asarray(t, float) * (-1 if z == 1 else 1); v = o.copy()
    for _ in range(6): v = o + delta(z, s, v)
    return (v, s) if z == 1 else (s, v)
def strip_of(z, k):
    r = np.random.default_rng([z, int(k) + 5000]); return int(r.integers(3)), r.uniform(0, st.TW)

LANES = [-31.55, -27.95, -24.5]; TRACKS = [c + o for c in LANES for o in (-.88, .88)]; S_LANES = [-77.0, -80.6]; PAVE_S = -78       # PAVE_S: where the west pavement ends
def square_kerb():      # the square's kerb rounds its corners; the calcada's own outline() is run, so dirt and litter cannot drift from it
    fn = [n for n in ast.parse((D.parent / 'calcada/build.py').read_text()).body if isinstance(n, ast.FunctionDef) and n.name == 'outline']
    env = dict(np=np, ast=ast, HERE=D.parent / 'calcada', SX0=SQ_W, SX1=SQ_E, SY0=SQ_S, SY1=74.); exec(compile(ast.Module(fn, []), 'calcada outline', 'exec'), env); return env['outline']()
RIM = square_kerb(); WEST_RIM = RIM[RIM[:, 0] < -5]; WEST_RIM = WEST_RIM[np.argsort(WEST_RIM[:, 1])]
def sq_x(y): return np.interp(y, WEST_RIM[:, 1], WEST_RIM[:, 0])      # x of the square's kerb on the west side
def rim_dist(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); far = (y > 54) | (x > 48)
    d = np.where(far, line_dist(x, y, REAL), line_dist(x, y, [RIM])) if far.any() else line_dist(x, y, [RIM])
    return np.minimum(d, line_dist(x, y, [EAST, SOUTH]))      # the outer kerbs of the east and south roads
def square_lines():
    want = ('dense', 'soft', 'NORTH', 'WEST', 'EAST', 'SOUTH')
    body = [n for n in ast.parse((D.parent / 'calcada_square/build.py').read_text()).body if isinstance(n, ast.FunctionDef) and n.name in want or isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in want]
    env = dict(np=np, math=math); exec(compile(ast.Module(body, []), 'calcada_square kerbs', 'exec'), env); return [env[k] for k in want[2:]]
NORTH, WEST, EAST, SOUTH = square_lines()
# beyond the corner the square's outline and the straight west line are not where the kerbs are
REAL = [NORTH, EAST[(EAST[:, 1] > 64) & (EAST[:, 0] < 36)], WEST[WEST[:, 1] > 54], EAST[(EAST[:, 0] > 45) & (EAST[:, 1] < -80)], SOUTH[SOUTH[:, 0] > 45]]
def line_dist(x, y, lines):
    p = np.stack(np.broadcast_arrays(x, y), -1).astype(float); d = np.full(p.shape[:-1], 9.)
    for c in lines:
        for a, b in zip(c[:-1], c[1:]):
            e = b - a; t = np.clip((p - a) @ e / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(p - a - t[..., None] * e, axis=-1))
    return d
def kerb_dist(x, y):
    d = np.where(y > PAVE_S, np.abs(x - W_KERB), np.where(x < W_KERB, PAVE_S - y, np.hypot(x - W_KERB, y - PAVE_S)))       # the west kerb turns the corner at PAVE_S: no kerb, gutter or dirt line south of it
    return np.minimum(np.where((y > 83) | (x > 48), 9., d), rim_dist(x, y))      # north of y 83 the west kerb turns away
def off_south(x, y):      # metres from the south kerb as built, negative under its paving (on the line's left)
    p = np.stack(np.broadcast_arrays(x, y), -1).astype(float); d = np.full(p.shape[:-1], 1e9); side = np.ones(p.shape[:-1])
    for a, b in zip(SOUTH[:-1], SOUTH[1:]):
        e = b - a; q = p - a; far = np.linalg.norm(q - np.clip(q @ e / (e @ e), 0, 1)[..., None] * e, axis=-1); near = far < d
        d = np.where(near, far, d); side = np.where(near, np.where(e[0] * q[..., 1] - e[1] * q[..., 0] > 0, -1, 1), side)
    return d * side
def height(x, y):
    """Camber: 0 at the kerbs, 5.5 cm in the middle, plus slight settling and wheel ruts"""
    x, y = np.asarray(x, float), np.asarray(y, float)
    hw = .055 * np.clip(1 - ((x - (W_KERB + SQ_W) / 2) / 5.5) ** 2, 0, 1); he = .055 * np.clip(1 - ((x - (SQ_E + E_KERB) / 2) / 5.75) ** 2, 0, 1)
    hs = .045 * np.clip(1 - ((y + 79.2) / 4.4) ** 2, 0, 1) * sm(-33, -24, x) * sm(35, 26, x); south = sm(-73, -79, y)
    h = np.where(x < 0, hw, he) * (1 - south) + south * np.maximum(hs, .6 * np.where(x < 0, hw, 0))
    rut = sum(np.exp(-((x - c) / .3) ** 2) for c in TRACKS) * (y > -74)
    h = h * np.where(y < -76, sm(0, .8, off_south(x, y)), 1)      # the kerb comes north at the south-east tip, and is let down there
    return h + sm(.25, 1.6, kerb_dist(x, y)) * (.006 * settle(x, y) + .006 * bow2(y, x) - .007 * rut)
DRIPS = [(x + rng.normal(0, .22), y + rng.normal(0, 2.4), rng.uniform(.16, .36), rng.uniform(.07, .22)) for x, y, n in [(-31.55, -39, 16), (-31.6, -42.5, 45), (-31.5, -46, 20), (-31.55, -70, 12), (-27.95, -70.5, 14), (-27.95, -55, 7), (-24.5, -66, 8), (-27.95, -36, 6)] for _ in range(n // 2 + 1)]      # oil where vehicles stand; wide enough for the mesh to show
RELAID = [(-30.2, -28.6, -52.4, -48.9, .13), (-26.6, -24.0, -41.0, -38.3, -.12), (-33.0, -31.4, -60.5, -57.8, -.10), (-25.6, -23.6, -66.5, -63.0, .10), (-10, -6, -81, -77, .10)]     # opened and laid again
_p = np.random.default_rng(77)      # groups of setts opened and laid again, a shade off their neighbours: what still shows from 10 m
PATCHES = [(x, x + w, y, y + h, k) for x, y, w, h, k in [(_p.uniform(-22, 20), _p.uniform(-83.5, -77), _p.uniform(2, 6), _p.uniform(1, 2.6), _p.choice([-.085, -.065, .065, .085])) for _ in range(30)]
           + [(_p.uniform(-33, -28), _p.uniform(-74, -30), _p.uniform(1.5, 3), _p.uniform(2, 5), _p.choice([-.07, -.05, .05, .07])) for _ in range(12)]]
PATCHES += [(x, x + w, y, y + h, k) for x, y, w, h, k in [(_p.uniform(23.8, 31.5), _p.uniform(-66, 68), _p.uniform(1.4, 3), _p.uniform(2, 5.5), _p.choice([-.08, -.06, .06, .08])) for _ in range(16)]
            + [(_p.uniform(-18, 17), _p.uniform(72.5, 80), _p.uniform(2, 5), _p.uniform(1.2, 2.6), _p.choice([-.08, -.06, .06, .08])) for _ in range(8)]]
_q = np.random.default_rng(83)      # oil before the other stop lines; along the south road the stains are longer in x
DRIPS += [(x + _q.normal(0, .22), y + _q.normal(0, 2.2), _q.uniform(.16, .36), _q.uniform(.07, .2)) for x, y, n in [(25.05, -8, 14), (28.9, -8.5, 10), (32.5, -9.5, 8), (28.9, 9, 6), (-27.95, 8, 8), (-24.5, 7, 6)] for _ in range(n)]
DRIPS += [(x + _q.normal(0, 1.6), y + _q.normal(0, .22), _q.uniform(.16, .34), _q.uniform(.07, .2)) for x, y, n in [(10.5, -77.0, 9), (9.5, -80.6, 9)] for _ in range(n)]
BASE = .84      # vertex colour is clipped at 1: the room above BASE is what paler patches and wheel paths use (stones.LUM makes up for it)
def wear(x, y):
    calm = 1 - .67 * np.exp(-((x + 24.2) / 1.6) ** 4) * (y > -74)      # nothing blotchy under the shadow edge: it read as a wavy shadow
    v = BASE * (1 + calm * (.09 * broad(x, y * 1.6) + .055 * blot(x, y) + .05 * blot2(x, y) + .03 * fineb(x, y))); r = 1 + .02 * blot2(y, x); warm = .006 * blot(y, x)
    west = sm(-20, -23, x) * sm(-86, -74, y)
    tr = sum(np.exp(-((x - c + .10 * bow2(y, np.full_like(y, c))) / .34) ** 2) for c in TRACKS) * west * (.75 + .25 * blot2(x * .2, y * .5))
    tr = np.maximum(tr, sm(-22, -19, x) * sm(23, 19, x) * .7 * sum(np.exp(-((y - c - o) / .34) ** 2) for c in S_LANES for o in (-.88, .88)) * (y < -75))
    for lane, south, xe in ((LANES[0], S_LANES[1], -20.5), (LANES[1], S_LANES[0], -19.5)):      # round the corner: a quarter circle from a west lane into a south lane
        R = xe - lane; y0 = south + R; inside = (x <= xe) & (y <= y0)
        tr = np.maximum(tr, .55 * inside * sum(np.exp(-((np.hypot(x - xe, y - y0) - R - o) / .34) ** 2) for o in (-.88, .88)))
    tr = tr * calm; v *= 1 + .13 * tr; r *= 1 - .18 * tr                                   # wheel paths: polished paler; the oil stays between them
    oil = sum(np.exp(-((x - c) / .30) ** 2) for c in LANES) * west + sum(np.exp(-((y - c) / .30) ** 2) for c in S_LANES) * sm(-22, -19, x) * sm(23, 19, x) * (y < -75)
    v *= 1 - .13 * oil * calm * np.clip(1 + .6 * blot2(x, y * .3), 0, 2)
    lane = sum(np.exp(-((y - c - .3 * bow2(x, np.full_like(x, c))) / .9) ** 2) for c in S_LANES) * sm(-22, -19, x) * sm(23, 19, x) * (y < -74)      # seen from afar each lane is a shade darker, unevenly
    v *= 1 - .10 * lane * np.clip(.7 + .9 * blot(x * .8, y * .4), 0, 1.6)
    for a, b, c, d, k in RELAID + PATCHES:
        m = sm(-.04, .04, x - a) * sm(-.04, .04, b - x) * sm(-.04, .04, y - c) * sm(-.04, .04, d - y); v *= 1 + 1.6 * k * m * calm; r += .06 * m; warm = warm + .08 * k * m
    for a, b, s, k in DRIPS: g = k * calm * np.exp(-((x - a) ** 2 + ((y - b) * .7) ** 2) / s ** 2); v *= 1 - g; r *= 1 - .35 * g
    dk = kerb_dist(x, y); g = np.exp(-(dk / np.clip(.36 + .12 * dustn(x, y), .08, 1)) ** 2) * np.clip(.75 + .45 * edge(x, y), .2, 1.3)     # dirt that collects by the kerbs: darker, never paler
    damp = np.exp(-((dk - .16) / .10) ** 2) * np.clip(.35 * dustn(y, x) + .1, 0, 1)
    band = np.exp(-((dk - .45) / .22) ** 2)                      # smooth dark strip where water runs
    silt = sm(.40, .22, dk + .07 * dustn(x * 1.7, y * 1.7)) * np.clip(.75 + .4 * edge(y, x), .25, 1)     # what the rain leaves along the foot of the kerb
    v = v * (1 - .30 * g) * (1 - .25 * damp) * (1 - .10 * band) * (1 - (.22 + .24 * sm(.8, .4, rim_dist(x, y))) * silt); r += .12 * g - .12 * band + .15 * silt; warm = warm + .10 * silt
    return np.concatenate([np.clip(np.stack([v * (1 + warm), v, v * (1 - warm)], -1), .05, 1), np.clip(r, .3, 1)[..., None]], -1)

# ---------- plan: points, constraint lines and labelled faces for one triangulation
V, E, F, FI = [], [], [], []            # FI: what each input face is
def poly(pts, info):
    b = len(V); V.extend(pts); F.append(list(range(b, b + len(pts)))); FI.append(info)
def chain(xs, ys, keep):
    b = len(V); V.extend(zip(xs, ys)); E.extend((b + i, b + i + 1) for i in range(len(xs) - 1) if keep[i] or keep[i + 1])
rect = lambda x, y, w, l: [(x - w / 2, y - l / 2), (x + w / 2, y - l / 2), (x + w / 2, y + l / 2), (x - w / 2, y + l / 2)]
yk, rows = st.layout(); A0 = [0, st.TH / 4, st.TH / 2]; D0 = st.TH * .75
def in_plan(x, y):
    """Reaches under the paving where the real kerb bends, so either kerb shape closes"""
    west = (x > np.where(y < -50, -40, W_KERB - .06)) & (x < SQ_W + .15) | (x > -46.7) & (x < -33) & (y < -76)
    corner = (y < -58) & ((x < -10) & (x + y < -76) | (x > 12) & (y - x < -76))
    east = (x > SQ_E - .15) & (x < E_KERB + .06) | (y < SQ_S + .15) & (x > SQ_W) & (x < 48)
    return (west | east | corner & (x > SQ_W) & (x < SQ_E)) & (y > -101.8) & (y < 90)

def betesga(x, y):      # south of y -99.2 the walk drops every triangle with all its corners there: a row line may not rest in that band before the kerb (-99.4 to -99.7)
    return np.where((x > 40) & (y < -99.15) & (y > -99.6), -99.15, y)
for z, (s0, s1), (t0, t1) in [(0, (-46.7, -17), (-101.8, 90)), (2, (17, 48), (-101.8, 90)), (1, (-101.8, -70), (-28.5, 31.5))]:
    for k in range(math.floor(t0 / SH), math.ceil(t1 / SH) + 1):
        s = np.linspace(s0, s1, int((s1 - s0) / (.36 if z != 2 and k * SH < -27 else 1.0)) + 1); x, y = from_st(z, s, np.full_like(s, k * SH))
        y = betesga(x, y); chain(x, y, in_plan(x, y) & (zone(x, y) == z))
def seam_joint(L, y0, y1):              # a real joint where the laying directions meet
    ys = np.arange(math.ceil(y0 / TOOTH), math.floor(y1 / TOOTH)) * TOOTH; xs = line_x(L, ys + P)
    for a, (y, x) in enumerate(zip(ys, xs)):
        poly(rect(x, y + TOOTH / 2, .009, TOOTH - .009), ('joint', 0))
        if a and abs(x - xs[a - 1]) > .05: poly(rect((x + xs[a - 1]) / 2, y, abs(x - xs[a - 1]) + .009, .009), ('joint', 0))
for L in (SEAM, ESEAM): seam_joint(L, -101.8, -70)
chx = W_KERB + CH; ys = np.arange(-101.8, 90.1, .7); every = np.ones(len(ys), bool)
ys_g = ys; gx = chx + .004 * bow(ys * 9, ys * 0); gw = .0045 + .0012 * bow2(ys * 9, ys * 0)
for a in np.nonzero(ys[:-1] > PAVE_S - .05)[0]: poly([(gx[a] - gw[a], ys[a]), (gx[a] + gw[a], ys[a]), (gx[a + 1] + gw[a + 1], ys[a + 1]), (gx[a + 1] - gw[a + 1], ys[a + 1])], ('joint', 0))      # joint beside the gutter rows
for x in (W_KERB, W_KERB - .06, SQ_W, SQ_W + .15, SQ_E - .15, E_KERB + .06): chain(np.full_like(ys, x), ys, every)
sy = np.arange(PAVE_S, -27.9, .5); chain(np.full_like(sy, W_KERB + .27), sy, sy > PAVE_S - 1); chain(sq_x(sy) - .27, sy, sy > SQ_S)      # vertices for the silt band
_l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(RIM, axis=0), axis=1))]; _t = np.arange(0, _l[-1], .55); FINE_RIM = np.c_[np.interp(_t, _l, RIM[:, 0]), np.interp(_t, _l, RIM[:, 1])]
def road_side(c, off):      # off metres from the kerb line c, on the road side (the paving is on its left)
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return c + np.c_[t[:, 1], -t[:, 0]] * off
for off in (.10, .30): q = road_side(FINE_RIM, off); chain(q[:, 0], q[:, 1], (q[:, 1] < PAVE_S + 50) & ((q[:, 1] < -58) | (q[:, 0] > 0)))
b = len(V); V += [(-46.7, -101.8), (48, -101.8), (48, 90), (-46.7, 90)]; E += [(b + i, b + (i + 1) % 4) for i in range(4)]
chain([-46.7, 48], [-28, -28], [1, 1]); chain([-17, -17], [-101.8, -28], [1, 1]); chain([SQ_W, SQ_E], [SQ_S + .15] * 2, [1, 1])
def grid(x0, x1, y0, y1, step):
    X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step * .92)); X = X + (np.arange(X.shape[0])[:, None] % 2) * step / 2
    return X.ravel(), Y.ravel()
GX, GY = map(np.concatenate, zip(*[grid(-33.3, -21.0, -84, -28, .34), grid(-21, -8, -84, -73.5, .33), grid(-8, 27, -84, -74, .5), grid(-46, 47, -101.5, -84.3, 1.3), grid(-33.2, -22.4, -27, 89, 1.7), grid(23.4, 34.8, -74, 89, 1.7), grid(27, 47, -84, -76, 1.3)]))
ok = in_plan(GX, GY) & ((GY > -99.15) | (GX < 40)); GX, GY = GX[ok], GY[ok]; taken = np.zeros(len(GX), bool)

# ---------- holes for ironwork
_ek = EAST[(EAST[:, 0] > 30) & (EAST[:, 1] > -76) & (EAST[:, 1] < 64)]; _ek = _ek[np.argsort(_ek[:, 1])]
GRATES = [(W_KERB + .17, -45.6), (W_KERB + .17, -69.3), (SQ_W - .17, -58.6), (W_KERB + .17, -30.6),      # hard against the kerb (184)
          (SQ_E + .17, -38.0), (SQ_E + .17, 37.0), *[(float(np.interp(y, _ek[:, 1], _ek[:, 0])) - .2, y) for y in (-55.0, -19.0, 22.0)], (-6.0, SQ_S - .17), (9.5, SQ_S - .17)]
TURN = [math.pi / 2 if abs(y - SQ_S + .17) < .01 else 0 for x, y in GRATES]      # the south kerb runs along x
COVERS = [(-27.35, -50.6, .33), (-29.1, -66.2, .33), (-25.2, -36.3, .33), (-14.0, -79.0, .33), (-30.6, -55.2, .12),      # x, y, radius
          (26.8, -48.0, .33), (30.3, -12.5, .33), (27.4, 31.0, .33), (31.2, 52.0, .12), (2.5, -79.6, .33), (19.0, -76.3, .12), (25.0, -63.0, .12), (41.5, -95.6, .33)]
COVERS_REST = [(4.0, 77.4, .33), (-9.0, 80.8, .12), (15.0, 75.2, .33)]
GW, GL = .33, .56
ring = lambda x, y, r, n: [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def holes(grates, covers):
    global taken
    for (x, y), a in zip(grates, TURN):
        w, l = (GL, GW) if a else (GW, GL); poly(rect(x, y, w, l), ('hole', 0)); poly(rect(x, y, w + (.06 if a else .05), l + (.05 if a else .06)), ('mortar', 0)); taken |= (abs(GX - x) < w / 2 + .085) & (abs(GY - y) < l / 2 + .08)
    for x, y, r in covers:
        n = 40 if r > .2 else 16; poly(ring(x, y, r + .02, n), ('hole', 0)); a = 2 * np.pi * np.arange(n) / n; w = r + .06 + .010 * np.sin(2 * a + rng.uniform(0, 6)) + .006 * np.sin(5 * a + rng.uniform(0, 6)) + rng.normal(0, .0015, n)
        poly(list(zip(x + w * np.cos(a), y + w * np.sin(a))), ('mortar', 0)); taken |= np.hypot(GX - x, GY - y) < r + .1
holes(GRATES, COVERS)

# ---------- inlaid markings: white setts that take whole places in the rows
def inlay(z, t0, t1, spans, tint=0, limit=None, stone=.125, straight=False):
    """spans(t) gives the (s0, s1) stretches that are white in the row centred on t.
    tint 3: no new stones, the road's own setts are made white, ends on their joints: a fraction of the triangles"""
    for k in range(math.floor(t0 / SH), math.floor(t1 / SH) + 1):
        a, off = strip_of(z, k)
        for r in range(9):
            R = a * 9 + r; tc = k * SH + (r + .5) * P
            if not t0 <= tc < t1: continue
            c = rows[R][0]; curve = lambda q, s: k * SH + float(np.interp((s + off) % st.TW, np.arange(st.W) * st.PX, yk[q])) - A0[a]
            for span in spans(tc):
                ends = []
                for s in span:              # end on a joint that is already there when one is close: no slivers of grey stone
                    s = s + rng.normal(0, .002 if straight else .008 if tint < 2 else .004); g = (c - (s + off) % st.TW + st.TW / 2) % st.TW - st.TW / 2; g = g[np.abs(g).argmin()]; ends.append(s + (g if tint == 3 or abs(g) < (.006 if straight else .035 if tint < 2 else .012) else 0))      # letters keep their shape
                if tint == 3 and ends[1] - ends[0] < .05: continue
                n = max(1, round((ends[1] - ends[0]) / stone)); cut = np.linspace(*ends, n + 1); cut[1:-1] += rng.normal(0, .011, n - 1) * (tint != 3); lean = rng.normal(0, .005, n + 1) * (tint != 3)
                for i in range(n):
                    s = np.array([cut[i] - lean[i], cut[i + 1] - lean[i + 1], cut[i + 1] + lean[i + 1], cut[i] + lean[i]]); t = np.array([curve(R, s[0]), curve(R, s[1]), curve(R + 1, s[2]), curve(R + 1, s[3])]); x, y = from_st(z, s, t)
                    if limit and not limit(x.mean(), y.mean()): continue
                    tone = rng.uniform(.86, .95) if tint == 2 else rng.uniform(.72, .92) * (.75 if rng.random() < .125 else 1) * (1 - .3 * min(1, sum(math.exp(-((x.mean() - c) / .3) ** 2) for c in TRACKS)))      # some dashes worn, more under the tyres; the lettering stays whole
                    if tint == 3: poly(list(zip(x, y)), ('zebra', tone * (1 - .12 * (rng.random() < .15)))); continue
                    poly(list(zip(x, y)), ('white', (np.stack([x, y], 1), int(rng.integers(64)), tint, tone))); taken[(np.abs(GX - x.mean()) < .08) & (np.abs(GY - y.mean()) < .075)] = True
def dashes(y1, y0, on, period, x, width, tint, z=0):
    for y in np.arange(y1, y0 + on, -period): inlay(z, y - on, y, lambda t: [(x(t) - width / 2, x(t) + width / 2)], tint)
LET = {k: [r for r, n in rows for _ in range(n)] for k, rows in {      # crossbars two sett rows thick: one row vanishes at a walker's angle
    'B': [('11110', 2), ('10001', 3), ('11110', 2), ('10001', 3), ('11110', 2)], 'U': [('10001', 10), ('11111', 2)],
    'S': [('01111', 2), ('10000', 3), ('01110', 2), ('00001', 3), ('11110', 2)]}.items()}
def bus(top):
    """Read by a driver heading towards -Y: letter tops point to -Y, B is the farthest from the kerb. Narrow letters well apart, as in photo 187."""
    for ch, xl in zip('BUS', (-30.05, -31.17, -32.29)):                      # xl: the letter's +X edge
        def spans(t):
            line = '0' + LET[ch][min(int((t - top) / P), 11)] + '0'; on = [j for j in range(6) if line[j] != line[j + 1]]
            return [(xl - b * .13 - .035, xl - a * .13 + .035) for a, b in zip(on[::2], on[1::2])]
        inlay(0, top, top + 12 * P, spans, 2, stone=.095)
dashes(-3.9, -72.0, 1.5, 3.05, lambda t: -29.75, .16, 1); dashes(-4.6, -72.0, 2.6, 6.2, lambda t: -26.15, .13, 0)
dashes(-57.0, -72.6, .95, 1.95, lambda t: np.interp(-t, [57, 66, 74], [-23.9, -24.4, -25.0]), .27, 0)      # splits the turn from the way ahead (photo 184)
bus(-34.4); bus(-64.2)
inlay(0, -72.75, -72.52, lambda t: [(chx + .15, -24.75)], straight=True)                              # stop line
for i in range(8):                                                                                          # crossing: bars along the traffic
    x0 = -32.75 + i * 1.02; inlay(0, -77.4, -74.2, lambda t: [(x0, x0 + .50)], straight=True)
# the other sides: the crossings of the map (the south and west ones have their signal poles in the signs part), a stop line before each, lane lines (photo 82)
on_road = lambda x, y: bool(in_plan(x, y) & (kerb_dist(x, y) > .3))
bars = lambda a, b: [(c, c + .5) for c in np.arange(a, b, 1.02)]      # zebra bars lie along the traffic
inlay(1, -17.4, -14.2, lambda t: bars(-82.6, -74.9), 3, on_road, .5)      # south road at x 15.8
inlay(1, -13.23, -13.0, lambda t: [(-82.45, -75.1)], 3, on_road, .5)
inlay(2, -2.6, .6, lambda t: bars(23.5, 34.2), 3, on_road, .5)      # east road at y -1
inlay(2, -4.45, -4.2, lambda t: [(23.45, 34.4)], 3, on_road, .5)
inlay(0, -1.4, 1.8, lambda t: bars(-33.0, -22.9), 3, on_road, .5)      # west road at y 0
inlay(0, 3.2, 3.45, lambda t: [(chx + .15, -22.6)], 3, on_road, .5)
for y0 in np.arange(-98.3, -88.0, 1.02): inlay(2, y0, y0 + .5, lambda t: [(36.0, 39.2)], 3, on_road, .5)      # Betesga, at the corner
dashes(69.0, 5.0, 1.5, 3.05, lambda t: -29.75, .16, 1); dashes(68.3, 5.0, 2.6, 6.2, lambda t: -26.15, .13, 0)
inlay(0, -98.4, -95.6, lambda t: bars(-39.0, -32.4), 3, on_road, .5)      # the map's crossing at Rua Aurea's mouth
for x in (27.0, 30.75):
    for y1, y0 in ((-6.4, -70.9), (69.0, 3.0)): dashes(y1, y0, 1.5, 3.05, lambda t: x, .14, 0, z=2)
for x0 in np.arange(-15.0, 10.5, 3.05): inlay(1, -x0 - 1.5, -x0, lambda t: [(-78.92, -78.78)], limit=on_road)      # south road
for a in np.arange(-1.5, -.1, .39):      # round the south-east corner
    b = a + .19; m = (a + b) / 2; cx, cy, R = 19.0, -71.0, 7.9
    if m < -math.pi / 4: inlay(1, -(cx + R * math.cos(b)), -(cx + R * math.cos(a)), lambda t: [(cy - math.sqrt(R * R - (-t - cx) ** 2) - .07, cy - math.sqrt(R * R - (-t - cx) ** 2) + .07)], limit=on_road)
    else: inlay(2, cy + R * math.sin(a), cy + R * math.sin(b), lambda t: [(cx + math.sqrt(R * R - (t - cy) ** 2) - .07, cx + math.sqrt(R * R - (t - cy) ** 2) + .07)], limit=on_road)
for c in (EAST, SOUTH):      # vertices for the dirt along the outer kerbs
    for off in (.12, CH): q = road_side(c, off)[::2]; q[:, 1] = betesga(*q.T); chain(q[:, 0], q[:, 1], in_plan(q[:, 0], q[:, 1]))

# wheel paths of the north street: the map's lane, and one 3.3 m to each side; they end before the corners
N_LANE = np.array([(-27.1, 58.6), (-22.8, 66.6), (-17.4, 71.1), (-11.9, 73.3), (3.2, 77.5), (11.1, 77.6), (18.4, 76.), (23.7, 72.8), (26.2, 69.6)])
wear_corner = wear
def wear(x, y):
    w = wear_corner(x, y); x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); d = line_dist(x, y, [N_LANE]); f = sm(22, 17, np.abs(x)) * (y > 40) * np.clip(.8 + .3 * blot2(x * .5, y * .2), 0, 1.3)
    tr = f * sum(np.exp(-((d - o) / .34) ** 2) for o in (.88, 2.42, 4.18)); oil = f * sum(np.exp(-((d - o) / .3) ** 2) for o in (0, 3.3))
    tr_n, oil_n = tr, oil      # the north lanes keep their strength, the new ones are a little stronger: they lie in full sun
    g = np.clip(1.15 + .3 * blot2(x * .3, y * .5), 0, 1.6)
    for p in LANE_PATHS:
        d = line_dist(x, y, [p]); tr = np.maximum(tr, g * np.exp(-((d - .88) / .34) ** 2)); oil = np.maximum(oil, g * np.exp(-(d / .3) ** 2))
    far = np.maximum.reduce([sm(92, 100, y) * sm(-20, -26, x), sm(64, 71, x) * sm(-84, -90, y), sm(-92, -99, y) * sm(-28, -34, x)])      # the setts die away towards the next street's plain ground
    w[..., :3] = np.clip(w[..., :3] * (1 + .15 * tr - .15 * oil + .06 * (tr - tr_n) - .04 * (oil - oil_n))[..., None] * (1 - far[..., None] * np.array([.21, .31, .43])), .05, 1); w[..., 3] = np.clip(w[..., 3] * (1 - .18 * tr) * (1 + .1 * far), .3, 1); return w
_a = np.linspace(-math.pi / 2, 0, 20)
LANE_PATHS = [np.array([(c, -71.0), (c, 70.0)]) for c in (25.05, 28.9)] + [np.array([(32.5, -76.0), (32.5, 70.0)])] + [np.c_[19 + r * np.cos(_a), -71 + r * np.sin(_a)] for r in (6.05, 9.85)] + [np.array([(27.0, -81.0), (33.0, -88.0), (39.0, -93.6), (46.0, -96.3), (72.0, -96.8)])]
def track_points(paths):      # points along both wheel paths and between them, or the mesh is too coarse to carry them
    out = [np.zeros((0, 2))]
    for p in paths:
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.arange(0, L[-1], 1.8); q = np.c_[np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])]
        out += [road_side(q, o) for o in (-1.25, -.88, -.44, 0, .44, .88, 1.25)]
    return np.concatenate(out)
def with_tracks(paths, inside):
    global GX, GY, taken
    q = track_points(paths); q = q[inside(q[:, 0], q[:, 1])]; GX, GY, taken = np.r_[GX, q[:, 0]], np.r_[GY, q[:, 1]], np.r_[taken, np.zeros(len(q), bool)]

def mesh_plan(inside, zone):
    """triangulates V, E, F (filled above) and keeps what is inside; zone(x, y) picks the laying direction"""
    CELL = .5; near_pts = {}
    for i in np.nonzero(~taken)[0]: near_pts.setdefault((int(GX[i] // CELL), int(GY[i] // CELL)), []).append(i)
    for a, b in E + [(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))]:
        (ax, ay), (bx, by) = V[a], V[b]; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy or 1
        for cx in range(int((min(ax, bx) - .03) // CELL), int((max(ax, bx) + .03) // CELL) + 1):
            for cy in range(int((min(ay, by) - .03) // CELL), int((max(ay, by) + .03) // CELL) + 1):
                for i in near_pts.get((cx, cy), ()):
                    t = min(max(((GX[i] - ax) * dx + (GY[i] - ay) * dy) / L2, 0), 1)
                    if (GX[i] - ax - t * dx) ** 2 + (GY[i] - ay - t * dy) ** 2 < .03 ** 2: taken[i] = True
    V.extend(zip(GX[~taken], GY[~taken])); print('triangulating', len(V), 'points', len(F), 'inlaid faces', flush=True)
    ov, _, of, _, _, oface = delaunay_2d_cdt([Vector((float(a), float(b))) for a, b in V], E, F, 0, 1e-6, True)
    co = np.array([v[:] for v in ov]); tri = np.array(of); mid = co[tri].mean(1)
    e1, e2 = co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]]; area = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; tri[area < 0] = tri[area < 0][:, ::-1]
    lo, hi = (np.array([f([V[j] for j in q], axis=0) for q in F]) for f in (np.min, np.max)); lo, hi = lo - .02, hi + .02      # the triangulation sometimes floods a face's name far outside it: only its own box counts
    RANK = ('hole', 'mortar', 'white', 'zebra', 'joint'); kind = [min((FI[i] for i in o if (lo[i] <= m).all() and (m <= hi[i]).all()), key=lambda i: RANK.index(i[0]), default=('', 0)) for o, m in zip(oface, mid)]
    good = inside(mid[:, 0], mid[:, 1]) & (np.abs(area) > 1e-9) & np.array([k[0] != 'hole' for k in kind])

    k = EAST[(EAST[:, 0] > 30) & (EAST[:, 1] > -30) & (EAST[:, 1] < 70)]; k = k[np.argsort(k[:, 1])]      # the east kerb bends out north of y -1: the edge goes 5 cm under it
    m = np.abs(co[:, 0] - E_KERB - .06) < 1e-4; co[m, 0] = np.maximum(co[m, 0], np.interp(co[m, 1], k[:, 1], k[:, 0]) + .05)

    # ---------- UVs, one strip of the tile per band of nine rows
    uv = np.zeros((len(tri), 3, 2)); mat = np.zeros(len(tri), int); zf = zone(mid[:, 0], mid[:, 1]); tints = np.zeros(len(tri), int); tone = np.ones(len(tri))
    for z in (0, 1, 2):
        s, t = to_st(z, co[:, 0], co[:, 1]); k = np.floor(to_st(z, mid[:, 0], mid[:, 1])[1] / SH).astype(int)
        for kk in np.unique(k[(zf == z) & good]):
            a, off = strip_of(z, kk); m = np.nonzero((zf == z) & (k == kk))[0]; uv[m] = np.stack([(s[tri[m]] + off) / st.TW, (A0[a] + np.clip(t[tri[m]] - kk * SH, 0, SH)) / st.TH], -1)
    m = np.nonzero((mid[:, 0] < np.interp(mid[:, 1], ys_g, gx)) & (mid[:, 0] > W_KERB - .06) & (mid[:, 1] > PAVE_S - .05) & (mid[:, 1] < 83))[0]; q = co[tri[m]]; uv[m] = np.stack([(q[..., 1] + 110) / st.TW, (D0 + np.clip(chx - q[..., 0], 0, CH)) / st.TH], -1)
    for line in (EAST[(EAST[:, 0] > 30) & (EAST[:, 1] > -76) & (EAST[:, 1] < 62)], SOUTH[(SOUTH[:, 0] > -12.5) & (SOUTH[:, 0] < 40)]):      # the same rows along the outer kerbs
        m = np.nonzero(good & (mat == SETT) & (line_dist(mid[:, 0], mid[:, 1], [line]) < CH))[0]; q = co[tri[m]].reshape(-1, 2); best = np.full(len(q), 9.); at = np.zeros(len(q)); paved = np.zeros(len(q), bool); run = 0
        for a, b in zip(line[:-1], line[1:]):
            e = b - a; L = math.hypot(*e); t = np.clip((q - a) @ e / (L * L), 0, 1); d = np.linalg.norm(q - a - t[:, None] * e, axis=1); near = d < best; best[near] = d[near]; at[near] = run + t[near] * L; run += L; paved[near] = (e[0] * (q[:, 1] - a[1]) - e[1] * (q[:, 0] - a[0]))[near] > 0
        off = np.where(paved, -best, best).reshape(-1, 3); ok = (off <= CH + .03).all(1)      # signed: unsigned folds the rows back under the kerb and stretches the stones
        uv[m[ok]] = np.stack([at.reshape(-1, 3)[ok] / st.TW, (D0 + np.clip(CH - off[ok], 0, CH + .12)) / st.TH], -1)
    for i in np.nonzero(good)[0]:
        q = co[tri[i]]; what, inf = kind[i]
        if what == 'joint': uv[i] = np.stack([q[:, 1] / st.TW, np.full(3, 18 * P / st.TH)], -1)
        elif what == 'mortar': uv[i] = q / .512; mat[i] = MORTAR
        elif what == 'zebra': tints[i], tone[i] = 3, inf
        elif what == 'white':
            c, cell, tints[i], tone[i] = inf; mat[i] = WHITE; ex, ey = (c[1] + c[2] - c[0] - c[3]) / 2, (c[2] + c[3] - c[0] - c[1]) / 2
            uv[i] = (np.clip((q - c.mean(0)) @ np.linalg.inv(np.stack([ex, ey], 1)).T + .5, 0, 1) + [cell % 8, cell // 8]) / 8
    return co, tri, mid, good, uv, mat, tints, tone

col = bpy.data.collections.new('road'); bpy.context.scene.collection.children.link(col)
def rough(me, values): me.attributes.new('_ROUGH', 'FLOAT', 'POINT').data.foreach_set('value', np.broadcast_to(np.asarray(values, np.float32), len(me.vertices)))
def add(name, co3, tris, uvs, mi, colors, box):
    """box (x0, y0, x1, y1): the ground that the lightmap UV covers"""
    used, inv = np.unique(tris, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(co3[used].tolist(), [], inv.reshape(tris.shape).tolist()); assert len(me.polygons) == len(tris)
    L = co3[tris].reshape(-1, 3); lm = np.stack([(L[:, 0] - box[0]) / (box[2] - box[0]), (L[:, 1] - box[1]) / (box[3] - box[1])], -1)
    for n, d in (('UVMap', uvs), ('lightmap', lm)): me.uv_layers.new(name=n).data.foreach_set('uv', d.astype(np.float32).ravel())
    ca = me.color_attributes.new('wear', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.concatenate([colors[..., :3], np.ones_like(colors[..., :1])], -1).astype(np.float32).ravel()); me.color_attributes.active_color = ca
    rough(me, wear(co3[used, 0], co3[used, 1])[:, 3])
    c = co3[used]; gx_, gy_ = (height(c[:, 0] + .05, c[:, 1]) - height(c[:, 0] - .05, c[:, 1])) / .1, (height(c[:, 0], c[:, 1] + .05) - height(c[:, 0], c[:, 1] - .05)) / .1
    normals = np.stack([-gx_, -gy_, np.ones(len(c))], -1); normals /= np.linalg.norm(normals, axis=1)[:, None]      # from the ground itself: a sliver triangle cannot tilt them
    for m in M: me.materials.append(m)
    me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(tris), bool)); me.uv_layers.active_index = 0; me.uv_layers[0].active_render = True
    me.normals_split_custom_set_from_vertices(normals.tolist()); col.objects.link(bpy.data.objects.new(name, me))
def colours(co, tri, mat, tints, tone):
    co3 = np.concatenate([co, height(co[:, 0], co[:, 1])[:, None]], 1); wc = wear(co[:, 0], co[:, 1])[tri]
    lift = (co3[:, 1] < -99.0) & (co3[:, 0] > 39) & (co3[:, 0] < 50); co3[lift, 2] = np.maximum(co3[lift, 2], .035)      # Rua Augusta's street page paves from y -99.2 on the street's slope (.024 here): stay above it up to the kerb (-99.5)
    wm = mat == WHITE; wc[wm, :, :3] = np.clip(wc[wm][..., :3] * 1.32 * tone[wm][:, None, None], 0, 1); wc[wm & (tints == 1)] *= [1.0, .96, .88, 1]; l = wm & (tints == 2); wc[l, :, :3] = tone[l][:, None, None] * np.array([1.0, .98, .94]); wc[mat == MORTAR] *= [.92, .92, .92, 1]
    z3 = tints == 3; wc[z3, :, :3] *= (3.2 * tone[z3])[:, None, None] * np.array([1.0, .95, .86])      # above 1 on purpose: float colours, limestone on the sett texture
    return co3, wc
with_tracks(LANE_PATHS, in_plan)
co, tri, mid, good, uv, mat, tints, tone = mesh_plan(in_plan, zone)
co3, wc = colours(co, tri, mat, tints, tone)
near, left = mid[:, 1] < -28, mid[:, 0] < -17
for name, m, box in [('road_corner', near & left, (-46.7, -101.8, -17, -28)), ('road_south', near & ~left, (-17, -101.8, 48, -28)), ('road_north', ~near, (-34, -28, 35.3, 90))]:
    m = m & good; add(name, co3, tri[m], uv[m], mat[m], wc[m], box)

# ---------- ironwork
class Soup:
    def __init__(s): s.v, s.f, s.m = [], [], []
    def put(s, vs, fs, m): b = len(s.v); s.v += vs; s.f += [tuple(b + i for i in f) for f in fs]; s.m += [m] * len(fs)
    def prism(s, base, z0, z1, m=IRON, bev=0):
        """upright prism over a counter-clockwise outline, top edge bevelled by bev"""
        n = len(base); c = np.mean(base, 0); inn = [tuple(np.array(p) + (c - p) * min(.45, bev / np.linalg.norm(c - p))) for p in base]
        s.put([(*p, z0) for p in base] + [(*p, z1 - bev) for p in base] + [(*p, z1) for p in inn], [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in (0, 1) for i in range(n)] + [tuple(2 * n + i for i in range(n))], m)
    def band(s, a, b, za, zb, m=IRON):
        n = len(a); s.put([(*p, za) for p in a] + [(*p, zb) for p in b], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)
    def floor(s, a, z, m): s.put([(*p, z) for p in a], [tuple(range(len(a)))], m)
    def build(s, name, places, turn=(0,), hollow=(1.45, 1.2, .9), tone=1, ro=.85):
        """hollow: tint of the dust in the low parts; tone: overall brightness; ro: roughness multiplier"""
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f)
        for m in M: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m); me.update(); uvl = me.uv_layers.new(name='UVMap'); ca = me.color_attributes.new('wear', 'FLOAT_COLOR', 'CORNER')
        for p in me.polygons:
            n = p.normal; ax = (0, 1) if abs(n.z) > .5 else ((1, 2) if abs(n.x) > abs(n.y) else (0, 2))
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = (c[ax[0]] / .512 + .3, c[ax[1]] / .512 + .2)
                k = float(np.clip(1 + (c.z + .004) * 9, .06, 1))
                if c.z > -.0015: k *= rng.uniform(1.3, 2.4); tint = (1, .98, .95)        # tyres polish whatever stands proud
                else: k *= 1.15; tint = hollow                                   # dust in the hollows; darker down the shaft
                k *= tone; ca.data[li].color = (min(k * tint[0], 1.9), min(k * tint[1], 1.9), min(k * tint[2], 1.9), 1)
        me.color_attributes.active_color = ca; rough(me, ro)
        for i, (x, y) in enumerate(places): ob = bpy.data.objects.new(name, me); ob.location = (x, y, float(height(x, y)) + .001); ob.rotation_euler[2] = turn[i % len(turn)]; col.objects.link(ob)
s = Soup(); o, i = rect(0, 0, GW, GL), rect(0, 0, GW - .07, GL - .07); s.band(o, i, 0, 0); s.band(i, i, 0, -.05); s.band(i, i, -.05, -.45, MORTAR); s.floor(i, -.45, MORTAR)
w, n = (GW - .065) / 2, 11
for k in range(n): y = -(GL - .07) / 2 + (k + .5) * (GL - .07) / n; s.prism(rect(0, y, 2 * w, .023), -.035, -.002 + rng.normal(0, .0008), bev=.003)
s.prism(rect(0, 0, .024, .49), -.045, -.012)
for k in range(1, n):                                                                   # silt caught between the bars, more towards one end
    if rng.random() < .85 - .06 * k: s.floor(rect(rng.uniform(-.05, .05), -(GL - .07) / 2 + k * (GL - .07) / n, rng.uniform(.08, 2 * w - .02), .024), -.008 + rng.normal(0, .001), MORTAR)
s.build('gully_grate', GRATES, TURN, hollow=(1.08, 1.02, .94), tone=.75, ro=.8)
def cover(name, R, places, words):
    s = Soup(); n = 40 if R > .2 else 16; c = lambda r: ring(0, 0, r, n); s.band(c(R + .02), c(R), .001, .001); s.band(c(R + .02), c(R + .02), -.03, .001)
    s.band(c(R), c(R), .001, -.012); s.band(c(R), c(R - .005), -.012, -.012, MORTAR); s.band(c(R - .005), c(R - .007), -.012, -.0055); s.floor(c(R - .007), -.0055, IRON)
    if R > .2:
        s.band(c(R - .012), c(R - .012), -.0055, 0); s.band(c(R - .012), c(R - .03), 0, 0); s.band(c(R - .03), c(R - .03), 0, -.0055)
        for a in range(-9, 10):
            for b in range(-9, 10):
                x, y = a * .036, b * .036
                if math.hypot(x, y) < R - .05 and not (abs(y) < .06 and abs(x) < .215): s.prism(rect(x, y, *((.025, .010) if (a + b) % 2 else (.010, .025))), -.0055, 0, bev=.0015)
        for sx in (-1, 1): s.prism(ring(sx * (R - .075), 0, .013, 8), -.0045, -.0035, MORTAR, bev=.0003)
    for j, word in enumerate(words):
        t = bpy.data.curves.new('t', 'FONT'); t.body = word; t.size = .062; t.align_x = 'CENTER'; t.extrude = .003; t.space_character = 1.08; t.resolution_u = 2; t.offset = .0012; o = bpy.data.objects.new('t', t); col.objects.link(o); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); s.put([(v.co.x, v.co.y - .02 + (len(words) - 1) * .025 - j * .054, v.co.z - .0028) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], IRON); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    s.build(name, places, (.4, 2.2), (1.0, .99, .98), .95, .74)
BIG = [c[:2] for c in COVERS + COVERS_REST if c[2] > .2]; cover('cover_saneamento', .33, BIG[0::2], ['CML', 'SANEAMENTO']); cover('cover_epal', .33, BIG[1::2], ['EPAL']); cover('valve_box', .12, [c[:2] for c in COVERS + COVERS_REST if c[2] < .2], [])

# ---------- leaves, butts and paper that collect in the gutters
lv, lf, lc = [], [], []
def leaf(x, y, L, W, c, curl, big=True):
    """A curled leaf (4 triangles) or a flat scrap (2): small enough that nobody sees the difference"""
    a = rng.uniform(0, 6.283); ca, sa = math.cos(a), math.sin(a); z = float(height(x, y)) + .006 + rng.uniform(0, .004); b = len(lv); t = rng.normal(0, .25); bend = rng.normal(0, .25)
    pts = [(-.5, 0, 0), (0, -.45, 1), (.5, 0, .6), (0, .45, .8), (0, 0, 0)] if big else [(-.5, -.4, 0), (.5, -.4, .5), (.5, .4, 0), (-.5, .4, .5)]
    for u, v, w in pts:
        v += bend * u * u; w *= curl * rng.uniform(.5, 1.4); lv.append((x + ca * u * L - sa * v * W, y + sa * u * L + ca * v * W, z + w * W + t * u * L * .3 + abs(t) * L * .15))
    f = [(b + i, b + (i + 1) % 4, b + 4) for i in range(4)] if big else [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    lf.extend(f); lc.extend(c * rng.uniform(.8, 1.15) for _ in f)
def scrap(x, y, r, c):
    """A crumpled paper scrap: a ragged fan with its points at different heights, each fold its own shade"""
    n = 7; a0 = rng.uniform(0, 6.283); z = float(height(x, y)) + .006; b = len(lv); lv.append((x, y, z + r * rng.uniform(.3, .6)))
    for i in range(n):
        a = a0 + (i + rng.uniform(-.35, .35)) * 6.283 / n; q = r * rng.uniform(.4, 1.0); lv.append((x + q * math.cos(a), y + q * math.sin(a), z + r * rng.uniform(0, .5)))
    for i in range(n): lf.append((b, b + 1 + i, b + 1 + (i + 1) % n)); lc.append(c * rng.uniform(.65, 1.2))
DRY = np.array([[.38, .28, .08], [.30, .21, .08], [.15, .10, .045], [.20, .19, .07], [.42, .33, .13]])      # fallen jacaranda: yellow, tan, brown, olive
DRIFTS = [(W_KERB, y, rng.uniform(.5, 1.6)) for y in rng.uniform(-75, -29, 30)] + [(sq_x(y), y, rng.uniform(.4, 1.2)) for y in rng.uniform(-70, -29, 30)] + [(W_KERB, g[1] + .5, .7) for g in GRATES[:2]]
BEND = road_side(FINE_RIM, 0); BEND = BEND[(BEND[:, 1] < -61) & (BEND[:, 0] < 14)]
count = 0
while count < 1800:
    w = rng.random(); off = abs(rng.normal(0, .075)) + .015
    if w < .14:
        i = int(rng.integers(1, len(BEND) - 1)); d = BEND[i + 1] - BEND[i - 1]; x, y = BEND[i] + np.array([d[1], -d[0]]) / np.linalg.norm(d) * off + rng.normal(0, .04, 2) * (d != 0)
    elif w < .78: kx, y, sp = DRIFTS[int(rng.integers(len(DRIFTS)))]; y = y + rng.normal(0, sp); x = kx + off * (1 if kx == W_KERB else -1)      # heaps the wind and the water leave by the kerb
    elif w < .93: y = rng.uniform(-75, -28); x = (W_KERB + off * 1.5) if rng.random() < .5 else (sq_x(y) - off * 1.5)
    else: x, y = rng.uniform(-33, -23), rng.uniform(-75, -28)
    if not -76.5 < y < -28: continue
    count += 1; k = rng.random(); q = rng.uniform(.6, 1.2)
    if k < .45: leaf(x, y, rng.uniform(.014, .026), rng.uniform(.006, .010), DRY[int(rng.integers(5))] * q, .25, False)       # jacaranda leaflets
    elif k < .90: leaf(x, y, rng.uniform(.07, .13), rng.uniform(.018, .032), DRY[int(rng.integers(5))] * q, .3)                     # fallen pinnae
    elif k < .985: leaf(x, y, .027, .008, np.array([.55, .47, .36]) * q, .3, False)                                         # cigarette ends
    else: scrap(x, y, rng.uniform(.018, .032), np.array([.36, .34, .29]) * q)                                                      # paper, crumpled: a flat square read as a blank tile
KERBS2 = [road_side(c, 0) for c in (EAST[(EAST[:, 1] > -76) & (EAST[:, 1] < 70) & (EAST[:, 0] > 30)], SOUTH[(SOUTH[:, 0] > -12) & (SOUTH[:, 0] < 22)])]
for _ in range(110):      # small heaps along the outer kerbs
    c = KERBS2[0 if rng.random() < .6 else 1]; i = int(rng.integers(1, len(c) - 1)); d = c[i + 1] - c[i - 1]; d /= np.linalg.norm(d); n = np.array([d[1], -d[0]])
    for _ in range(int(rng.integers(3, 12))):
        x, y = c[i] + n * (abs(rng.normal(0, .07)) + .02) + d * rng.normal(0, .5); k = rng.random(); q = rng.uniform(.6, 1.2)
        if k < .5: leaf(x, y, rng.uniform(.014, .026), rng.uniform(.006, .010), DRY[int(rng.integers(5))] * q, .25, False)
        elif k < .92: leaf(x, y, rng.uniform(.07, .13), rng.uniform(.018, .032), DRY[int(rng.integers(5))] * q, .3, False)
        else: leaf(x, y, .027, .008, np.array([.55, .47, .36]) * q, .3, False)
me = bpy.data.meshes.new('gutter_litter'); me.from_pydata(lv, [], lf); lm = bpy.data.materials.new('road_litter'); lm.use_nodes = True
at = lm.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'wear'; pb = lm.node_tree.nodes['Principled BSDF']; pb.inputs['Roughness'].default_value = .8; lm.node_tree.links.new(at.outputs[0], pb.inputs['Base Color'])
ca = me.color_attributes.new('wear', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.repeat(np.concatenate([np.array(lc), np.ones((len(lc), 1))], 1), 3, 0).astype(np.float32).ravel()); me.materials.append(lm); me.color_attributes.active_color = ca
col.objects.link(bpy.data.objects.new('gutter_litter', me))

# ---------- the rest of the square: north street, north-west corner, Betesga up to Praca da Figueira (x 72)
rng = np.random.default_rng(1756)
def inpoly(p, x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); odd = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(p, np.roll(p, -1, 0)):
        if ay != by: odd ^= ((ay > y) != (by > y)) & (x < ax + (y - ay) / (by - ay) * (bx - ax))
    return odd
under = lambda c: road_side(c, -.15)                                          # 15 cm under the paving
bx = np.linspace(47.9, 62, 29)
kerb_y = lambda c: np.interp(bx, *c[(c[:, 0] > 45) & (c[:, 1] < -80)][np.argsort(c[(c[:, 0] > 45) & (c[:, 1] < -80), 0])].T)
AREAS = [np.r_[under(NORTH), under(EAST[(EAST[:, 0] > -23) & (EAST[:, 0] < 24) & (EAST[:, 1] > 60)])],
         np.r_[under(WEST[WEST[:, 1] > 82]), [(-58., 105.)], under(EAST[(EAST[:, 0] < -22) & (EAST[:, 1] > 80)]), [(-22.25, 82.)]],
         np.r_[np.c_[bx, kerb_y(SOUTH) - .15], [(62, -101.8), (72, -101.8), (72, -91.5), (62, -91.5)], np.c_[bx, kerb_y(EAST) + .15][::-1]]]      # past x 62 there is no paving yet: setts from wall to wall
in_rest = lambda x, y: np.logical_or.reduce([inpoly(p, x, y) for p in AREAS]) & ~in_plan(x, y)
SN, EN, BT = [(-22.25, 84), (-18.5, 71)], [(23.05, 81), (18, 71)], [(52, -91), (49, -102)]      # toothed seams, mitred like the south corners
zone_rest = lambda x, y: np.where(y < -50, np.where(x < line_x(BT, y), 2, 1), np.where(x < line_x(SN, y), 0, np.where(x > line_x(EN, y), 2, 1)))


V, E, F, FI = [], [], [], []
for z, (s0, s1), (t0, t1) in [(0, (-58, -17), (70, 105)), (1, (54, 92), (-23, 23)), (2, (17, 25), (54, 84)), (1, (-101.8, -90), (-72, -47)), (2, (47, 53), (-101.8, -90))]:
    for k in range(math.floor(t0 / SH), math.ceil(t1 / SH) + 1):
        q = np.linspace(s0, s1, int(s1 - s0) + 1); x, y = from_st(z, q, np.full_like(q, k * SH)); y = betesga(x, y); chain(x, y, in_rest(x, y) & (zone_rest(x, y) == z))
for L, y0, y1 in ((SN, 70, 90), (EN, 70, 82), (BT, -99.0, -90)): seam_joint(L, y0, y1)
for p in AREAS: q = np.r_[p, p[:1]]; chain(q[:, 0], q[:, 1], np.ones(len(q), bool))
for axis, val, lo, hi in [(0, SQ_W + .15, 45, 90), (0, SQ_E - .15, 45, 90), (0, W_KERB - .06, 80, 90), (1, 90, W_KERB - .06, SQ_W + .15), (0, 48, -101.8, -88)]:      # the accepted mesh's own points, so the two meet without a crack
    q = co[(np.abs(co[:, axis] - val) < 1e-4) & (co[:, 1 - axis] >= lo - 1e-4) & (co[:, 1 - axis] <= hi + 1e-4)]; q = q[np.argsort(q[:, 1 - axis])]; assert len(q) > 2, (axis, val); chain(q[:, 0], q[:, 1], np.ones(len(q), bool))
for c in (NORTH, EAST, WEST, SOUTH):      # vertices for the dirt by the kerbs
    q = road_side(c, .62 if c is SOUTH else .25)[::2]; q[:, 1] = betesga(*q.T); chain(q[:, 0], q[:, 1], in_rest(q[:, 0], q[:, 1]))
GX, GY = map(np.concatenate, zip(grid(-58, 25, 54, 105, 1.7), grid(48, 72, -101.8, -90, 1.5)))
ok = in_rest(GX, GY) & ((GY > -99.15) | (GX < 40)); GX, GY = GX[ok], GY[ok]; taken = np.zeros(len(GX), bool)
with_tracks([N_LANE, road_side(N_LANE, 3.3), road_side(N_LANE, -3.3)] + LANE_PATHS, in_rest)
holes([], COVERS_REST)
on_rest = lambda x, y: bool(in_rest(x, y) & (kerb_dist(x, y) > .3))
inlay(1, 15.6, 18.8, lambda t: bars(68.2, 89.0), 3, on_rest, .5)      # the crossing before the theatre (map, x -17)
inlay(1, 13.95, 14.2, lambda t: [(68.0, 89.0)], 3, on_rest, .5)
# the one worn line of the north-west street (photo 300, 2025); no photo shows a marking on the rest
inlay(0, 89, 96.6, lambda t: [(np.interp(t, [89, 96.6], [-28., -37.]) - .07, np.interp(t, [89, 96.6], [-28., -37.]) + .07)], limit=in_rest)
co, tri, mid, good, uv, mat, tints, tone = mesh_plan(in_rest, zone_rest)
co3, wc = colours(co, tri, mat, tints, tone)
for name, m, box in [('road_rest_north', mid[:, 1] > 0, (-58, 54, 25, 105)), ('road_rest_betesga', mid[:, 1] < 0, (47.9, -101.8, 72, -90))]:
    m = m & good; add(name, co3, tri[m], uv[m], mat[m], wc[m], box); print(name, int(m.sum()), 'triangles', flush=True)

# ---------- checks, then the two files. The glb leaves out the roughness multiply (glTF cannot say it); the viewer adds it
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects)
zs = [abs(v.co.z) for v in bpy.data.objects['road_corner'].data.vertices if abs(v.co.x - W_KERB) < .01 and v.co.y > PAVE_S or abs(v.co.x - SQ_W) < .01 and v.co.y > -58]; assert zs and max(zs) < .002, max(zs)
def white(o, p): return p.material_index == WHITE or o.data.color_attributes['wear'].data[p.loop_start].color[0] > 1.15
WHITE_AT = np.array([np.mean([o.data.vertices[v].co[:2] for v in p.vertices], 0) for o in col.objects if o.name.startswith('road_') for p in o.data.polygons if white(o, p)])
for x, y in ((15.8, -78.5), (-35.6, -97.0), (-29.75, 40.0), (28.9, -1.0), (-27.9, .2), (-17.2, 76), (37.6, -93.2), (27.0, -20), (-6, -78.85)): assert (np.hypot(WHITE_AT[:, 0] - x, WHITE_AT[:, 1] - y) < 2.5).any(), ('no marking', x, y)
bpy.ops.export_scene.gltf(filepath=str(OUT / 'part.glb'), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_attributes=True)
for m, sep, b in mats.values():
    nt = m.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = '_ROUGH'; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(sep.outputs['Green'], mu.inputs[0]); nt.links.new(at.outputs['Fac'], mu.inputs[1]); nt.links.new(mu.outputs[0], b.inputs['Roughness'])
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'part.blend'), compress=True, relative_remap=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
print('BUILT', tris, 'triangles', round((OUT / 'part.glb').stat().st_size / 1e6, 1), 'MB glb')
