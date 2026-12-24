# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Goods and rooms of the open shops N1 to N18 and the hat shop, as rendered pictures: tex/stock_c.webp (two see-through layers per opening) and tex/rooms_c.webp (the room behind).
blender -b --factory-startup -P parts/east/east_stock.py [-- --only N100,N101] [--px 256] [--sheet] [--tees]      build.py calls ensure(), which renders only when this file has changed.
Each opening is a real small scene: cloth with folds, shoes, jars, pastry, shelves, in the light of the walk (same sun and sky as tools/render.py) falling in through the opening, plus a few weak lamps.
The camera stands DCAM before the wall at eye height; east_goods.stocked() puts each layer back at its depth and lays the room picture over a real box, so things shift against each other when one walks past.
Frame of a scene: x to the right seen from outside, y into the house from the wall face, z up; the floor is the door sill."""
import hashlib, inspect, math, pathlib, random, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
import bpy, json
from mathutils import Vector
import tex; tex.TEX, tex.PH = HERE / 'tex', HERE / 'cache/ph'
from east_houses import G, UNITS, FRONTS, TRANSOM, ROOT
import east_goods
from east_goods import STOCKED, KEYS, CW, CH, DCAM, ZB, LAYERS, DEPTH, CEIL, TEES, TEE_AT, frame, motif
from east_unit import openings
OUT = HERE / 'cache/stock'; F0 = G + .02; TOP = [3.38]; SUN_IN = 1.0; LAMPS = .6      # floor; share of the sun that comes in (1: clean glass, open door)
SUN = json.loads((ROOT / 'layout.json').read_text())['sun']['to_sun_xyz']
CLOTH = ('2c3038', '6a5a44', '4c5a4a', 'c8bca4', '6e3030', '3a4a5e', '8a6a48', '1c1c20', '8a8f86', 'd6d0c2', '5b4a3a', '9a7b5a', '3d4a5c', 'b9a58c', '6e2f3a', '747c63', '2c3038', 'a39a88')      # muted and mixed, as clothes are; one dull red and one rust among greys, navy, olive and sand
LEATHER = ('2a1a10', '4a2a18', '15130f', '7a4a2a', 'a88454', '5a1f1f', 'c8b898', '2b3242', '8a8a86', '3a2f28')
hexl = lambda s: tuple(((int(s[i:i + 2], 16) / 255) ** 2.2) for i in (0, 2, 4))

# ---------------------------------------------------------------- materials and shapes
_M = {}
def mat(col, rough=.7, metal=0, vary=.10, sheen=0, coat=0, emit=0, bump=0, scale=60, stripes=0):
    """Plain surface whose colour drifts a little, so nothing is one flat tone. col: hex (as seen) or linear rgb."""
    key = (col, rough, metal, vary, sheen, coat, emit, bump, scale, stripes)
    if key in _M: return _M[key]
    c = hexl(col) if isinstance(col, str) else tuple(col); m = _M[key] = bpy.data.materials.new('m'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; I = n['Principled BSDF'].inputs
    I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Sheen Weight'].default_value = sheen; I['Coat Weight'].default_value = coat
    co = n.new('ShaderNodeTexCoord'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 3; l.new(co.outputs['Object'], no.inputs['Vector'])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1; mix.inputs[6].default_value = (*c, 1)
    ramp = n.new('ShaderNodeMapRange'); ramp.inputs[1].default_value, ramp.inputs[2].default_value, ramp.inputs[3].default_value, ramp.inputs[4].default_value = .25, .75, 1 - vary, 1 + vary; l.new(no.outputs[0], ramp.inputs[0]); l.new(ramp.outputs[0], mix.inputs[7]); src = mix.outputs[2]
    if stripes:      # woven stripes across the cloth
        w = n.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = stripes; w.inputs['Distortion'].default_value = 0; l.new(co.outputs['Object'], w.inputs['Vector']); s = n.new('ShaderNodeMix'); s.data_type = 'RGBA'; s.blend_type = 'MULTIPLY'; s.inputs[0].default_value = .45; l.new(src, s.inputs[6]); l.new(w.outputs[0], s.inputs[7]); src = s.outputs[2]
    l.new(src, I['Base Color'])
    if bump: b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .002; f = n.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 900; l.new(co.outputs['Object'], f.inputs['Vector']); l.new(f.outputs[0], b.inputs['Height']); l.new(b.outputs[0], I['Normal'])
    if emit: I['Emission Color'].default_value = (*c, 1); I['Emission Strength'].default_value = emit
    return m
def cloth(col, rnd=None, **k): return mat(col, .88, vary=.12, sheen=.12, bump=.10, **k)
def patterned(kind, a, b, size, rough=.5, mortar=.02):
    """Floors and tiled walls: planks or slabs (brick pattern), or a chequer."""
    key = (kind, a, b, size, rough)
    if key in _M: return _M[key]
    m = _M[key] = bpy.data.materials.new('floor'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; I = n['Principled BSDF'].inputs; I['Roughness'].default_value = rough; co = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); l.new(co.outputs['Object'], mp.inputs[0])
    if kind == 'chequer': t = n.new('ShaderNodeTexChecker'); t.inputs['Scale'].default_value = 1 / size; t.inputs[1].default_value = (*hexl(a), 1); t.inputs[2].default_value = (*hexl(b), 1)
    else:
        t = n.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value = 1; t.inputs[1].default_value = (*hexl(a), 1); t.inputs[2].default_value = (*hexl(b), 1); t.inputs[3].default_value = tuple(.25 * v for v in hexl(a)) + (1,); t.inputs['Mortar Size'].default_value = mortar * size[1]; t.inputs['Brick Width'].default_value = size[0]; t.inputs['Row Height'].default_value = size[1]; t.inputs['Bias'].default_value = 0
        if kind == 'planks': mp.inputs['Rotation'].default_value = (0, 0, math.pi / 2)      # boards run into the room
    l.new(mp.outputs[0], t.inputs[0]); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 9; l.new(co.outputs['Object'], no.inputs['Vector']); mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = .35; l.new(t.outputs[0], mix.inputs[6]); l.new(no.outputs[0], mix.inputs[7]); l.new(mix.outputs[2], I['Base Color']); return m

SCENE = []      # (object, layer) of the scene in work
def put(verts, faces, m, L, smooth=True, sub=0, bevel=0, at=(0, 0, 0), turn=0, tilt=0):
    """Mesh object in layer L (A at the glass, B mid-room, R room, X only throws shadows). turn: about z, tilt: about x."""
    me = bpy.data.meshes.new('g'); me.from_pydata([tuple(map(float, v)) for v in verts], [], [list(f) for f in faces]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); ob = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(ob); ob.location = at; ob.rotation_euler = (tilt, 0, turn)
    if bevel: b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    if sub: s = ob.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    SCENE.append((ob, L)); return ob
def surf(fn, nu, nv, loop=False, cap=False):
    """Grid over u, v in 0..1; loop closes u; cap closes both ends with a fan."""
    us = np.arange(nu) / nu if loop else np.linspace(0, 1, nu); v = [fn(u, w) for w in np.linspace(0, 1, nv) for u in us]; k = nu; f = [[j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(nv - 1) for i in range(k if loop else k - 1)]
    if cap and loop: f += [list(range(k))[::-1], [(nv - 1) * k + i for i in range(k)]]
    return v, f
def box(x0, x1, y0, y1, z0, z1, m, L, bevel=.004, sub=0, turn=0, smooth=False):
    c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); a, b, h = (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2; v = [(sx * a, sy * b, sz * h) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    return put(v, [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]], m, L, smooth or bool(sub), sub, min(bevel, .45 * min(a, b, h)), c, turn)
def turned(prof, at, m, L, n=28, sub=0, turn=0, squash=1.):
    """Lathe: profile [(radius, height)...] from the foot up."""
    k = len(prof); v = [(r * math.cos(w), r * math.sin(w) * squash, z) for r, z in prof for w in np.arange(n) * math.tau / n]; f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)] + [list(range(n))[::-1], [(k - 1) * n + i for i in range(n)]]
    return put(v, f, m, L, True, sub, at=at, turn=turn)
def tube(pts, r, m, L, n=8):
    p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; up = np.where(np.abs(d[:, 2:3]) > .9, [[1, 0, 0]], [[0, 0, 1]]); a = np.cross(d, up); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a)
    v = [q + r * (math.cos(w) * e + math.sin(w) * g) for q, e, g in zip(p, a, b) for w in np.arange(n) * math.tau / n]; k = len(p); return put(v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)], m, L)

CHROME = lambda: mat((.6, .6, .6), .22, 1, 0); WOOD = lambda c='5a3a22', r=.45: mat(c, r, vary=.22, scale=(25))
def garment(rnd, col, at, L, kind='jacket', length=.74, width=.46, turn=0, hook=True):
    """Hangs from the point 'at' (neck): a flattened tube with sloping shoulders, folds that grow towards the hem, two sleeves, and what the kind adds (lapels and buttons, a collar, stripes)."""
    x0, y0, z0 = at; m = cloth(col, stripes=rnd.choice((0, 0, 0, 0, 90, 140)) if kind == 'shirt' else 0); n = [rnd.choice((5, 7, 8, 9, 11, 13)) for _ in range(4)]; ph = [rnd.uniform(0, 6.3) for _ in range(8)]; amp = rnd.uniform(.5, 1.2); deep = rnd.uniform(.055, .085) * (1.25 if kind in ('coat', 'jacket') else 1); flare = rnd.uniform(-.06, .10) + .12 * (kind == 'dress')
    def body(u, v):
        v = 1 - (1 - v) ** 1.6; t = u * math.tau; top = min(1, (1 - v) * length / .095); a = (width / 2) * (.20 + .72 * top ** .75) * (1 + flare * (1 - v) - .05 * math.sin(math.pi * min(1, (1 - v) * 1.6))); b = deep * (.45 + .55 * top); g = (1 - v) ** 1.3 * amp      # folds: none at the shoulders
        r = 1 + .07 * g * (math.sin(n[0] * t + ph[0] + 2 * v) + .7 * math.sin(n[1] * t + ph[1] - 3 * v)); x = a * math.cos(t) * r; return x, b * math.sin(t) * r + .022 * g * math.sin(n[2] * x / width * 3 + ph[2] + 2 * v) + .010 * g * math.sin(n[3] * x / width * 5 + ph[3]), -length * (1 - v) - .012 * g * math.sin(n[1] * t + ph[4])
    parts = [put(*surf(body, 40, 26, True), m, L, sub=1)]      # open at hem and cuffs: a closed end is rounded off by the subdivision and looks melted
    sl = dict(tee=.19, dress=.0, vest=.0).get(kind, rnd.uniform(.56, .62)); out = rnd.uniform(.35, .55) if kind == 'tee' else rnd.uniform(.0, .04)
    for s in (-1, 1) if sl else ():
        def sleeve(u, v, s=s, q=rnd.uniform(0, 6)):
            t = u * math.tau; r = (.060 - .016 * v) * math.sqrt(1 - (1 - min(1, .12 + v / .16)) ** 2) * (1 + .07 * math.sin(17 * v + q) * (v > .25) + .04 * math.sin(3 * t + q)); return s * (width / 2 - .075 + .028 * min(1, v / .2) + out * sl * v) + .45 * r * math.cos(t), r * .80 * math.sin(t) + .012 * math.sin(5 * v + q), -.052 - sl * v * math.cos(out)
        parts.append(put(*surf(sleeve, 14, 12, True), m, L, sub=1))
    dark = cloth(tuple(.35 * c for c in (hexl(col) if isinstance(col, str) else col)))
    if kind in ('jacket', 'coat'):
        inner = cloth(rnd.choice(('d6d0c2', '8a8f86', '1c1c20', '1c1c20', '3d4a5c', '2c3038'))); v = length * rnd.uniform(.26, .36); parts.append(put([(-.04, -deep * .78, -.04), (.04, -deep * .78, -.04), (0, -deep - .012, -v)], [[0, 2, 1]], inner, L, False))      # what shows in the V
        for s in (-1, 1): parts.append(put([(s * .058, -deep * .72, -.03), (s * .135, -deep * .80, -.10), (s * .012, -deep - .022, -v - .02), (s * .03, -deep - .016, -.10)], [[0, 1, 2, 3][::s]], m, L, False))      # lapels
        parts += [turned([(0, 0), (.007, .002), (.009, .007), (.007, .012), (0, .014)], (.018, -deep - .014 - .004 * i, -v - .08 - i * .105), dark, L, 10) for i in range(rnd.choice((2, 3)) if kind == 'jacket' else 4) if v + .08 + i * .105 < length - .08]
    if kind not in ('tee', 'dress', 'vest'): parts.append(put(*surf(lambda u, v: ((.058 + .020 * v) * math.cos(u * math.tau), (.045 + .014 * v) * math.sin(u * math.tau) - .01, .014 - .05 * v), 16, 4, True), m, L))      # collar
    if kind in ('shirt', 'polo'): parts.append(box(-.011, .011, -deep - .014, -deep, -length * (.30 if kind == 'polo' else .95), -.04, dark if kind == 'polo' else m, L, .003))
    if hook: parts.append(tube([(0, 0, -.01), (0, 0, .045), (.012, 0, .075), (.034, 0, .082), (.05, 0, .066), (.05, 0, .05)], .0028, CHROME(), L, 5))
    root = bpy.data.objects.new('garment', None); bpy.context.scene.collection.objects.link(root); root.location = at; root.rotation_euler = (0, 0, turn)
    for ob in parts: ob.parent = root
    return root
def rail(rnd, x0, x1, y, z, L, kinds, cols, legs=True, n=None, long=(.62, .86), side=True):
    """A rail with clothes. side: they hang across it, as on every shop rack, so one sees sleeves and shoulders edge on; else they face the street."""
    tube([(x0 - .04, y, z), (x1 + .04, y, z)], .013, CHROME(), L)
    for x in (x0, x1) if legs else (): tube([(x, y, F0), (x, y, z)], .013, CHROME(), L); tube([(x, y - .25, F0 + .015), (x, y + .25, F0 + .015)], .012, CHROME(), L, 6)
    step = rnd.uniform(.045, .07) if side else .50; x = x0 + (.03 if side else .26)
    while x < x1 - (.02 if side else .22):
        col = rnd.choice(cols); garment(rnd, tuple(.62 * c for c in hexl(col)) if side else col, (x, y + rnd.uniform(-.01, .01), z - .075), L, rnd.choice(kinds), rnd.uniform(*long), rnd.uniform(.42, .50), (math.pi / 2 + rnd.uniform(-.22, .22)) if side else rnd.uniform(-.12, .12)).scale = (1, .5 if side else 1, 1); x += step * rnd.uniform(.7, 1.5) if side else rnd.uniform(.46, .56)
def stack(rnd, x, y, z, L, cols=CLOTH, n=None, w=.27, d=.33):
    """Folded jumpers or shirts: soft slabs with a round fold to the front, sagging over the one below, never square on it."""
    base = rnd.choice(cols)
    for _ in range(n or rnd.randint(2, 6)):
        h = rnd.uniform(.032, .052); m = cloth(base if rnd.random() < .45 else rnd.choice(cols)); q = [rnd.uniform(0, 6.3) for _ in range(3)]; ww, dd = w * rnd.uniform(.92, 1.06), d * rnd.uniform(.92, 1.04); po = lambda c, e: math.copysign(abs(c) ** e, c)
        for k in (0, 1):      # upper and lower half of the fold
            def slab(u, v, k=k):
                t = u * math.tau; e = max(.0, 1 - abs(2 * v - 1) ** 7) ** .4; x = (v - .5) * ww; hh = h * .29 * e * (1 + .16 * math.sin(9 * v + q[k])); yy = dd / 2 * (.90 + .10 * e) * (1 + .012 * math.sin(14 * v + q[2])) - .008 * k
                return x, yy * po(math.cos(t), .45), h * (.26 + .48 * k) + hh * po(math.sin(t), .75) + .0035 * math.sin(7 * v + q[2]) - .004 * abs(2 * v - 1) ** 3
            put(*surf(slab, 20, 13, True, True), m, L, sub=1, at=(x + rnd.uniform(-.002, .002), y + rnd.uniform(-.015, .015) * (k == 0), z), turn=rnd.uniform(-.02, .02) + (tt := rnd.uniform(-.09, .09) if k == 0 else tt))
        z += h * .97
    return z
def shoe(rnd, at, L, turn=0, kind=None, col=None):
    """One shoe, toe towards +x before turning: upper as a loft of rounded sections, a dark opening, sole and heel."""
    kind = kind or rnd.choice(('shoe', 'shoe', 'boot', 'sneaker', 'loafer')); Ln = rnd.uniform(.26, .29); W = .048; Hc = dict(boot=rnd.uniform(.13, .19), sneaker=.075, loafer=.055).get(kind, .065); col = col or rnd.choice(LEATHER if kind != 'sneaker' else ('d8d4cc', '2b3242', '8a8f86', 'b9a58c', '4c5a4a', '1c1c20'))
    def up(u, v):      # u round the section from the right sole edge over the top to the left, v from heel to toe
        s = .02 + .96 * v; w = W * (.74 + .26 * math.sin(math.pi * min(1, max(0, (s - .2) / .8)) ** .8)) * math.sqrt(max(.03, 1 - max(0, (s - .62) / .38) ** 2.2)) * math.sqrt(max(.2, 1 - max(0, (.14 - s) / .14) ** 2)); h = Hc * (1 - .55 * min(1, max(0, s - .40) / .22) ** 1.2) * (.88 + .12 * min(1, s / .1)); h = h * (1 - .45 * max(0, (s - .62) / .38) ** 1.5) * math.sqrt(max(.05, 1 - max(0, (s - .9) / .1) ** 2))
        a = math.pi * u; return s * Ln, w * math.cos(a) * (1 + .12 * math.sin(a)), h * math.sin(a) ** .75
    leather = mat(col, .38 if kind != 'sneaker' else .75, vary=.10, coat=.3 * (kind in ('shoe', 'loafer', 'boot'))); sole = mat(rnd.choice(('e4e0d6', 'c9b48a')) if kind == 'sneaker' else rnd.choice(('15120f', '2a1c12', '6a4a2a')), .6); t = .028 if kind == 'sneaker' else .011
    v, f = surf(up, 13, 16); parts = [put(v, f, leather, L, sub=1, at=(0, 0, t)), turned([(.0, 0), (W * .62, .002), (W * .50, .010), (0, .012)], (Ln * .25, 0, t + Hc - .009), mat('0c0a08', .9), L, 14, squash=1)]
    parts[1].scale = (1.9 if kind != 'boot' else 1.3, 1, 1); edge = [up(u, v)[:2] for v in np.linspace(0, 1, 16) for u in (0,)] + [up(1, v)[:2] for v in np.linspace(1, 0, 16)]; n = len(edge)
    parts.append(put([(x, y * 1.06, z) for z in (0, t) for x, y in edge], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n))[::-1], list(range(n, 2 * n))], sole, L, False))
    if kind in ('shoe', 'boot', 'loafer'): parts.append(box(.0, Ln * .27, -W * .7, W * .7, -.016, .002, sole, L, .004))
    if kind == 'sneaker': parts += [box(Ln * (.42 + .07 * i), Ln * (.445 + .07 * i), -W * .5, W * .5, t + Hc * (.78 - .13 * i), t + Hc * (.80 - .13 * i) + .004, mat('e8e4da', .8), L, .001) for i in range(4)]
    root = bpy.data.objects.new('shoe', None); bpy.context.scene.collection.objects.link(root); root.location = (at[0], at[1], at[2] + (.016 if kind in ('shoe', 'boot', 'loafer') else 0)); root.rotation_euler = (0, 0, turn)
    for ob in parts: ob.parent = root
    return root
def pair(rnd, x, y, z, L, **k):
    """Two shoes as shops show them: one in profile, the other turned towards the street or leaning on it."""
    kind = k.pop('kind', None) or rnd.choice(('shoe', 'shoe', 'boot', 'sneaker', 'loafer')); col = rnd.choice(LEATHER if kind != 'sneaker' else ('d8d4cc', '2b3242', '8a8f86', 'b9a58c', '4c5a4a')); a = rnd.choice((0, math.pi)) + rnd.uniform(-.3, .3)
    shoe(rnd, (x - .13 * math.cos(a), y - .13 * math.sin(a), z), L, a, kind, col); shoe(rnd, (x + .02, y - .09, z), L, -math.pi / 2 + rnd.uniform(-.5, .5), kind, col)
def label(r, z0, z1, at, col, L, wide=.9): put(*surf(lambda u, v: ((r + .0012) * math.sin((u - .5) * 2 * wide), -(r + .0012) * math.cos((u - .5) * 2 * wide), z0 + (z1 - z0) * v), 9, 2), mat(col, .7, vary=.05), L, at=at)
def jar(rnd, x, y, z, L, kind=None):
    """Tea tin, glass jar with a cork or metal lid, bottle or paper packet, with its label; returns its width."""
    kind = kind or rnd.choice(('tin', 'tin', 'jar', 'jar', 'packet', 'bottle')); at = (x, y, z)
    if kind == 'tin': r, h = rnd.uniform(.04, .06), rnd.uniform(.13, .22); c = rnd.choice(('7a1f1a', '1f4a38', 'b08a3a', '26303f', '5a3a22', 'c8b890', '1c1c20', '6e2f3a', '3d4a5c')); turned([(r, 0), (r, h * .86), (r * 1.03, h * .86), (r * 1.03, h), (0, h)], at, mat(c, .32, .6, .06), L, 24); label(r, h * .22, h * .66, at, rnd.choice(('e6dcc0', 'd8c48c', '1c1c1a', 'efeae0')), L, .7)
    elif kind == 'jar': r, h = rnd.uniform(.045, .065), rnd.uniform(.16, .26); turned([(r * .9, 0), (r, .01), (r, h * .78), (r * .74, h * .86), (r * .74, h * .9)], at, mat(rnd.choice(('2a1a10', '3c2616', '1c2416', '6a4a22', '8a6a3a', '241410')), .12, 0, .25, coat=1, scale=220), L, 24); turned([(r * .8, 0), (r * .8, .022), (0, .024)], (x, y, z + h * .9), mat(rnd.choice(('a8804a', '8a8a86', '2a2a2a', 'b89040')), .5, 0), L, 20); label(r, h * .25, h * .58, at, rnd.choice(('efe6cc', 'e0c890', 'd8d2c4')), L, .6)
    elif kind == 'bottle': r, h = rnd.uniform(.032, .04), rnd.uniform(.26, .31); turned([(r, 0), (r, h * .58), (r * .45, h * .76), (r * .36, h * .96), (r * .42, h * .97), (r * .42, h), (0, h)], at, mat(rnd.choice(('14261a', '2a160c', '0f1612', '5a3a12', '3a0c10')), .08, 0, .05, coat=1), L, 20); label(r, h * .14, h * .42, at, rnd.choice(('e6dfc8', 'd8c48c', '8a2020', 'efeae0')), L, .8)
    else: r = rnd.uniform(.045, .06); h = rnd.uniform(.16, .24); box(x - r, x + r, y - .035, y + .035, z, z + h, mat(rnd.choice(('b89868', 'a8804a', '5a3a22', 'd8ccb0', '2c3038', '7a2a2a')), .85, vary=.12), L, .012, 1, rnd.uniform(-.25, .25)); box(x - r * .6, x + r * .6, y - .040, y - .034, z + h * .3, z + h * .62, mat(rnd.choice(('efe6cc', '1c1c1a', 'e0c890')), .8), L, .001, 0)
    return 2 * r
def row(rnd, x0, x1, y, z, L, make, gap=(.01, .05), deep=.0, half=.05):
    """Fills a shelf from x0 to x1 with what make(rnd, x, y, z, L) puts there; it returns the width it used."""
    x = x0 + rnd.uniform(0, .04)
    while x < x1 - .1:
        if rnd.random() < .93: x += make(rnd, x + half, y + rnd.uniform(-deep, deep), z, L)
        else: x += .1
        x += rnd.uniform(*gap)
def shoebox(rnd, x, y, z, L):
    n = rnd.randint(1, 4); c = rnd.choice(('d8d2c4', 'b9a58c', '2c3038', '7a2a2a', '8a8f86', '5b4a3a', '34506e', 'c8b490'))
    for i in range(n): cc = c if rnd.random() < .7 else rnd.choice(('d8d2c4', '2c3038', 'b9a58c')); box(x - .16, x + .16, y - .09, y + .09, z + i * .115, z + i * .115 + .11, mat(cc, .8, vary=.07), L, .004, 0, rnd.uniform(-.04, .04)); box(x - .163, x + .163, y - .093, y - .087, z + i * .115 + .075, z + i * .115 + .112, mat(cc, .7, vary=.03), L, .002); box(x - .05, x + .05, y - .0945, y - .092, z + i * .115 + .02, z + i * .115 + .06, mat('e8e2d2', .8), L, .001)
    return .34
def pastry(rnd, x, y, z, L, kind=None):
    kind = kind or rnd.choice(('nata', 'nata', 'croissant', 'bolo', 'roll', 'slice'))
    if kind == 'nata': turned([(.026, 0), (.036, .024), (.034, .027), (.028, .022), (0, .024)], (x, y, z), mat('b07830', .55, vary=.45, scale=160), L, 18); turned([(.029, 0), (0, .004)], (x, y, z + .021), mat('d8a838', .35, vary=.7, scale=110, coat=.5), L, 16); return .078
    if kind == 'croissant':
        a0 = rnd.uniform(0, 6); v, f = surf(lambda u, w: ((lambda s, r: ((.045 * math.cos(s) + r * math.cos(u * math.tau) * math.cos(s)), (.045 * math.sin(s) + r * math.cos(u * math.tau) * math.sin(s)) * .9, r * math.sin(u * math.tau) + .02))((w - .5) * 2.6, .024 * (math.sin(math.pi * w) ** .7 + .08) * (1 + .12 * math.sin(w * 34)))), 12, 22, True, True); put(v, f, mat('b8803a', .5, vary=.4, scale=140, coat=.3), L, sub=1, at=(x, y, z), turn=a0); return .12
    if kind == 'bolo': turned([(.026, 0), (.034, .035), (.04, .04), (.036, .062), (.018, .074), (0, .076)], (x, y, z), mat('c8963c', .6, vary=.3, scale=120), L, 16, 1); turned([(.0275, 0), (.0355, .036)], (x, y, z), mat('e8e0cc', .8), L, 16); return .085
    if kind == 'roll': put(*surf(lambda u, w: (.055 * math.sin(math.pi * w) * math.cos(u * math.tau) , .038 * math.sin(math.pi * w) * math.sin(u * math.tau), .028 - .028 * math.cos(math.pi * w)), 14, 9, True), mat(rnd.choice(('c89848', 'a87030', 'd8b468')), .7, vary=.35, scale=90), L, sub=1, at=(x, y, z), turn=rnd.uniform(0, 3)); return .12
    c = rnd.choice(('e8d8b0', '6a3a1c', 'd8a0a0', 'e0c070')); turned([(.05, 0), (.05, .045), (0, .047)], (x, y, z), mat(c, .5, vary=.2), L, 3, turn=rnd.uniform(0, 6)); turned([(.05, 0), (.05, .008), (0, .009)], (x, y, z + .045), mat(rnd.choice(('f0e8d8', '4a2412', 'c03a30')), .4, vary=.2, coat=.4), L, 3); return .1
def tray(rnd, x0, x1, y, z, L, kinds=None, deep=.2):
    box(x0, x1, y - deep / 2, y + deep / 2, z, z + .008, mat((.55, .55, .54), .3, 1, .05), L, .003); box(x0 + .01, x1 - .01, y - deep / 2 + .01, y + deep / 2 - .01, z + .008, z + .010, mat('e8e2d4', .8), L, .001); k = rnd.choice(kinds or ('nata', 'croissant', 'bolo', 'roll', 'slice'))
    for yy in (y - deep * .25, y + deep * .25): row(rnd, x0 - .02, x1 + .03, yy, z + .01, L, lambda r, *a: pastry(r, *a, kind=k), (.004, .02), half=.045)
def form(rnd, x, y, L, col='b8ac94', wear=None, z=1.52):
    """Dress form on a wooden stand, with or without a garment over it."""
    def torso(u, v): t = u * math.tau; a = np.interp(v, (0, .25, .45, .7, .88, .95, 1), (.155, .165, .125, .17, .185, .07, .055)); b = np.interp(v, (0, .25, .45, .7, .88, .95, 1), (.10, .11, .085, .115, .10, .055, .05)); return a * math.cos(t), b * math.sin(t) * (1 + .12 * (math.sin(t) < 0) * (.55 < v < .85)), (v - 1) * .68
    if not wear: put(*surf(torso, 24, 20, True, True), cloth(col), L, sub=1, at=(x, y, z))
    turned([(.03, 0), (.036, .012), (.012, .03), (0, .032)], (x, y, z), WOOD('3a2616'), L, 14); tube([(x, y, z - .68), (x, y, F0 + .02)], .014, WOOD('3a2616'), L); turned([(.17, 0), (.16, .015), (.03, .03)], (x, y, F0), WOOD('3a2616'), L, 20)
    if wear: garment(rnd, wear[1], (x, y - .005, z - .03), L, wear[0], rnd.uniform(.66, .86), .50, rnd.uniform(-.2, .2), hook=False)
def hat(rnd, x, y, z, L):
    k = rnd.choice(('fedora', 'fedora', 'cap', 'boater', 'bowler')); c = rnd.choice(('2b2b2b', '5a4632', '8a7a60', '3a3f38', 'c8b890', '4a4f58', '6a2a22', 'a89878')); felt = mat(c, .95, vary=.1, sheen=.5, bump=.2); band = mat(rnd.choice(('15130f', '3a2616', '6e2f3a', 'c8b890')), .6)
    if k == 'cap': put(*surf(lambda u, w: (.10 * math.sin(math.pi * w * .5) * math.cos(u * math.tau) - .01, .12 * math.sin(math.pi * w * .5) * math.sin(u * math.tau), .075 * math.cos(math.pi * w * .5) ** .8), 20, 8, True), felt, L, sub=1, at=(x, y, z), turn=rnd.uniform(-1.9, -1.2)); box(x - .05, x + .05, y - .19, y - .08, z, z + .012, felt, L, .005, 2, rnd.uniform(-.3, .3)); return .26
    cr, ch = (.085, .11) if k != 'boater' else (.09, .075); br = rnd.uniform(.14, .165) if k != 'bowler' else .125; dip = .012 * (k == 'fedora')
    turned([(br, .012 if k == 'fedora' else 0), (br - .01, 0), (cr + .01, .004), (cr, .012), (cr * (.94 if k != 'boater' else 1), ch * .8), (cr * (.82 if k != 'boater' else .98), ch - dip * .3), (cr * .5, ch + (.008 if k == 'bowler' else -dip * .5)), (0, ch + (.012 if k == 'bowler' else -dip))], (x, y, z), felt if k != 'boater' else mat('d8c488', .8, vary=.15, bump=.5), L, 28, 1, squash=1.12, turn=rnd.uniform(0, 3)); turned([(cr + .003, .012), (cr + .002, .042)], (x, y, z), band, L, 28, squash=1.12); return 2 * br + .02
def lampshade(x, y, z, L, col='15130f', r=.16, watts=14, warm=(1, .78, .52)):
    """Pendant: smooth shade, a glowing bulb seen from below, its cord, and a weak light that pools under it."""
    turned([(r, 0), (r * .96, .01), (r * .72, .07), (r * .2, .15), (.02, .16), (.02, .19)], (x, y, z), mat(col, .5, vary=.05), L, 28, 1); turned([(.045, .0), (.05, .03), (.03, .07), (0, .075)], (x, y, z + .02), mat((1, .72, .42), .5, emit=2.2, vary=0), L, 14); tube([(x, y, z + .18), (x, y, CEIL)], .004, mat('0c0c0c', .6), L, 4); light(x, y, z - .02, watts, warm, 150)
def light(x, y, z, watts, col=(1, .85, .66), cone=120, kind='SPOT'):
    l = bpy.data.lights.new('l', kind); l.energy = watts * LAMPS; l.color = col; l.shadow_soft_size = .05
    if kind == 'SPOT': l.spot_size = math.radians(cone); l.spot_blend = .6
    ob = bpy.data.objects.new('l', l); ob.location = (x, y, z); bpy.context.scene.collection.objects.link(ob); return ob
def spot(x, y, L='R', watts=10, col=(1, .86, .68)): turned([(.05, 0), (.05, .004)], (x, y, CEIL - .006), mat(col, .5, emit=3, vary=0), L, 16); turned([(.062, 0), (.062, .008)], (x, y, CEIL - .007), mat('c8c8c4', .4), L, 16); light(x, y, CEIL - .03, watts, col, 110)
def strip(x0, x1, y, L='R', watts=16, col=(.92, .96, 1)): box(x0, x1, y - .02, y + .02, CEIL - .03, CEIL - .005, mat(col, .5, emit=2.5, vary=0), L, 0); o = light((x0 + x1) / 2, y, CEIL - .06, watts, col, kind='AREA'); o.data.shape = 'RECTANGLE'; o.data.size = x1 - x0; o.data.size_y = .04
def card(x, y, z, L, w=.07, h=.05): box(x - w / 2, x + w / 2, y - .002, y + .002, z, z + h, mat('e8e4d8', .8, vary=.03), L, .0005)
def shelves(x0, x1, y0, y1, zs, m, L, sides=True, thick=.022):
    for z in zs: box(x0, x1, y0, y1, z - thick, z, m, L, .003)
    for x in (x0, x1) if sides else (): box(x - .012, x + .012, y0, y1, F0, max(zs) + .3, m, L, .003)

# ---------------------------------------------------------------- the room and its light
def room(w, depth, kind, floor, walls, ceil='d8d2c4', lamps=(), wall_m=None):
    """Closed box behind the opening, the wall round the opening with its joinery (they only throw shadows), pavement and sun outside."""
    a = w / 2 + .18; b = .355 + depth; R = 'R'; wm = wall_m or mat(walls, .9, vary=.08, scale=6)
    put([(-a, .30, F0), (a, .30, F0), (a, b, F0), (-a, b, F0)], [[0, 1, 2, 3]], floor, R, False); put([(-a, .30, CEIL), (a, .30, CEIL), (a, b, CEIL), (-a, b, CEIL)], [[3, 2, 1, 0]], mat(ceil, .9, vary=.05), R, False)
    put([(-a, b, F0), (a, b, F0), (a, b, CEIL), (-a, b, CEIL)], [[1, 0, 3, 2]], wm, R, False)
    for s in (-1, 1): put([(s * a, .30, F0), (s * a, b, F0), (s * a, b, CEIL), (s * a, .30, CEIL)], [[0, 1, 2, 3][::s]], wm, R, False)
    stone = mat((.5, .48, .44), .9, vary=0); X = 'X'; top = TOP[0]; h = w / 2
    for x0, x1, z0, z1 in ((-9, -h, -1, 9), (h, 9, -1, 9), (-h, h, top, 9), (-h, h, -1, F0)): box(x0, x1, 0, .34, z0, z1, stone, X, 0)
    box(-9, 9, .34, .36, CEIL, 9, stone, X, 0); box(-9, -a, .34, .36, -1, CEIL, stone, X, 0); box(a, 9, .34, .36, -1, CEIL, stone, X, 0)      # closes the room round the opening
    fr = mat('0a140f', .4, vary=0); f0, f1 = .13, .20; t0, t1 = TRANSOM
    for x0, x1, z0, z1 in ((-h, -h + .10, F0, top), (h - .10, h, F0, top), (-h, h, top - .10, top), (-h, h, t0, t1)): box(x0, x1, f0, f1, z0, z1, fr, X, 0)
    if kind == 'W': box(-h, h, f0, f1, F0, F0 + .16, fr, X, 0)
    if kind == 'D':
        box(-.03, .03, f0, f1, F0, t0, fr, X, 0); box(-h, h, f0, f1, F0, F0 + .78, fr, X, 0)
        for s in (-1, 1): box(*sorted((s * .03, s * .125)), f0, f1, F0, t0, fr, X, 0); box(*sorted((s * (h - .195), s * (h - .10))), f0, f1, F0, t0, fr, X, 0); box(*sorted((s * .03, s * h)), f0, f1, t0 - .1, t0, fr, X, 0)
    box(-40, 40, -40, 0, G - .1, G, mat((.35, .34, .31), .9, vary=0), X, 0)
    for l in lamps: l()
def world(front):
    """Sun and sky of tools/render.py, turned into the frame of this front."""
    F = FRONTS[front]; d = Vector((SUN[0] * F.u[0] + SUN[1] * F.u[1], -(SUN[0] * F.n[0] + SUN[1] * F.n[1]), SUN[2])).normalized(); s = bpy.context.scene
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
    grey = nt.nodes.new('ShaderNodeRGBToBW'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], grey.inputs[0]); nt.links.new(sky.outputs[0], mix.inputs[6]); nt.links.new(grey.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], bg.inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2 * SUN_IN; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
def awning(w):      # the café's blind over its door and south window: shade down to about 2 m at the wall
    put([(-3, 0, 3.98), (3, 0, 3.98), (3, -1.45, 3.23), (-3, -1.45, 3.23)], [[0, 1, 2, 3]], mat('0c1024', .9), 'X', False)

# ---------------------------------------------------------------- the shops: what stands at the glass (A), in the room (B), on its walls (R)
def shoes(i, k, w, rnd):
    h = w / 2; oak = patterned('planks', 'a88a62', '967850', (1.6, .14), .45); lin = cloth('b8ac98'); sage = mat(('6f7466', '7a6a58', '5d6670')[i], .9, vary=.06, scale=8)
    room(w, 2.6, k, oak, '8c8474', lamps=[lambda: spot(-.35, 1.6), lambda: spot(.4, 2.4, watts=8)])
    back = .355 + 2.6; wd = WOOD('7a5c3c'); shelves(-h - .1, h + .1, back - .34, back, (.5, .95, 1.4, 1.85, 2.3, 2.72), wd, 'R', False)
    for z in (.5, .95, 1.4, 1.85, 2.3): row(rnd, -h - .1, h + .1, back - .17, z, 'R', shoebox, (.0, .04), half=.17)
    if k == 'W':
        box(-h + .08, h - .08, .42, .98, F0, .50, lin, 'A', .01); box(-h + .08, h - .08, .74, .98, .50, .78, lin, 'A', .01); box(-h - .1, h + .1, 1.0, 1.03, F0, 2.36, sage, 'A', .002)
        for z, y, n in ((.50, .57, 3), (.78, .86, 3)): [pair(rnd, x, y, z, 'A') or card(x + .12, y - .12, z, 'A') for x in np.linspace(-h + .32, h - .32, n) + rnd.uniform(-.04, .04)]
        for z in (1.22, 1.68, 2.12): box(-h + .14, h - .14, .76, 1.0, z - .03, z, WOOD('d8d0bc', .3), 'A', .004); [pair(rnd, x, .88, z, 'A') for x in np.array(np.linspace(-h + .36, h - .36, 3) if z < 2 else (-.25, .3)) + rnd.uniform(-.03, .03)]
        bag = mat(rnd.choice(LEATHER), .45, vary=.12, coat=.2); x = (h - .34) * (1 if i else -1); box(x - .15, x + .15, .5, .6, .50, .72, bag, 'A', .03, 2, .25); tube([(x - .09, .55, .72), (x - .07, .55, .86), (x + .07, .55, .86), (x + .09, .55, .72)], .008, bag, 'A', 6)
        light(0, .55, CEIL - .05, 9, (1, .88, .72), 100)
    else:
        box(-.6, .1, 1.5, 1.95, F0, .46, mat('6a5a44', .6, vary=.15), 'B', .04, 2); [shoebox(rnd, x, 1.7 + rnd.uniform(-.05, .05), .46, 'B') for x in (-.42, -.05)]; box(.35, .85, 1.45, 1.85, F0, .78, WOOD('8a6a48'), 'B', .01); [pair(rnd, x, 1.62, .78, 'B') for x in (.48, .74)]
        box(-h - .1, -h - .05, .5, 1.3, F0, 2.4, sage, 'R', .002); [box(-h - .08, -h + .12, .5, 1.3, z - .02, z, wd, 'R', .003) and [shoe(rnd, (-h + .02, y, z), 'R', math.pi / 2 + rnd.uniform(-.3, .3)) for y in (.62, .8, .98, 1.16)] for z in (.9, 1.3, 1.7, 2.1)]
def tea(i, k, w, rnd):
    h = w / 2; fl = patterned('planks', '4a3423', '3c2a1c', (1.4, .11), .35); dk = WOOD('3a2616', .4); back = .355 + 2.6
    room(w, 2.6, k, fl, '5a4634', '3a3028', lamps=[lambda: lampshade(-.3, 1.7, 2.35, 'R', '6a4a22', .14, 10), lambda: lampshade(.35, 2.3, 2.3, 'R', '6a4a22', .14, 8)])
    shelves(-h - .15, h + .15, back - .3, back, (1.05, 1.42, 1.80, 2.18, 2.56), dk, 'R', False); [row(rnd, -h - .15, h + .15, back - .15, z, 'R', lambda r, *a: jar(r, *a, kind=r.choice(('tin', 'tin', 'jar', 'packet')))) for z in (1.05, 1.42, 1.80, 2.18, 2.56)]
    box(-h - .15, h + .15, back - .5, back, F0, .98, dk, 'R', .004); [box(x + .01, x + .24, back - .515, back - .5, z + .01, z + .19, WOOD('4a3020', .4), 'R', .004) and turned([(.012, 0), (.012, .012), (0, .014)], (x + .125, back - .515, z + .1), mat((.6, .45, .2), .3, 1), 'R', 10).rotation_euler.__setitem__(0, math.pi / 2) for x in np.arange(-h - .15, h + .1, .25) for z in (.16, .36, .56, .76)]
    def sack(x, y, s=1.): c = rnd.choice(('a88a5a', '9a7a4a', 'b89a6a')); put(*surf(lambda u, v: (.17 * s * (.75 + .25 * math.sin(math.pi * v) + .04 * math.sin(5 * u * math.tau)) * math.cos(u * math.tau), .15 * s * (.75 + .25 * math.sin(math.pi * v)) * math.sin(u * math.tau), .42 * s * v + .012 * math.sin(7 * u * math.tau + 3 * v) * v), 20, 8, True), mat(c, .95, vary=.2, bump=.8, scale=90), 'A' if y < 1 else 'B', sub=1, at=(x, y, F0)); turned([(.0, 0), (.13 * s, .0), (.10 * s, .03), (0, .045)], (x, y, F0 + .40 * s), mat(rnd.choice(('2a160c', '3a2212', '1c1a12')), .5, vary=.6, scale=300), 'A' if y < 1 else 'B', 18)
    if k == 'W':
        shelves(-h + .08, h - .08, .50, .84, (.86, 1.30, 1.74, 2.18), dk, 'A', True); [row(rnd, -h + .1, h - .1, .66, z, 'A', jar, deep=.05) for z in (.86, 1.30, 1.74, 2.18)]; sack(-.38, .62); sack(.05, .58, .85); sack(.42, .66, .95)
        [card(x, .5, z + .0, 'A', .06, .04) for z in (.86, 1.30, 1.74) for x in rnd.sample(list(np.linspace(-h + .2, h - .2, 6)), 3)]; [lampshade(x, .62, 2.62, 'A', '2a1c10', .15, 10) for x in (-.36, .36)]
    else:
        s = 1 if i else -1; box(*sorted((s * .1, s * (h + .1))), 1.35, 1.95, F0, .96, dk, 'B', .006); box(*sorted((s * .06, s * (h + .12))), 1.32, 1.98, .96, 1.0, mat('8a8478', .25, vary=.2), 'B', .004)
        [jar(rnd, s * x, 1.6 + rnd.uniform(-.1, .1), 1.0, 'B') for x in (.3, .48, .7)]; turned([(.1, 0), (.1, .02), (.02, .03), (.02, .16), (.12, .17), (.12, .18)], (s * .58, 1.48, 1.0), mat((.62, .46, .2), .3, 1), 'B', 20); sack(-s * .45, 1.55, 1.1); sack(-s * .72, 1.8)
def cafe(i, k, w, rnd):
    h = w / 2; fl = patterned('chequer', 'cfc6b0', '5a6258', .30, .3); back = .355 + 2.6; marble = mat('c8c2b6', .2, vary=.12, scale=5); dk = WOOD('3a2418', .35); tiles = patterned('slabs', 'aebdc4', 'a2b4bc', (.15, .075), .2, .03)
    room(w, 2.6, k, fl, 'c8bca4', 'd8d0c0', lamps=[lambda: lampshade(-.4, 1.5, 2.3, 'R', '8a4a22', .13, 9), lambda: lampshade(.4, 2.2, 2.3, 'R', '8a4a22', .13, 9)], wall_m=None)
    if i: awning(w)
    put([(-h - .18, back - .004, .98), (h + .18, back - .004, .98), (h + .18, back - .004, 2.2), (-h - .18, back - .004, 2.2)], [[1, 0, 3, 2]], tiles, 'R', False); box(-h - .18, h + .18, back - .55, back, F0, .94, dk, 'R', .004); box(-h - .18, h + .18, back - .58, back, .94, .98, marble, 'R', .004)
    shelves(-h - .18, h + .18, back - .22, back, (1.55, 1.92), WOOD('6a4a2c'), 'R', False); [row(rnd, -h - .15, h + .15, back - .11, z, 'R', lambda r, *a: jar(r, *a, kind='bottle'), (.0, .03)) for z in (1.55, 1.92)]
    x = (.3, -.2, .1)[i]; box(x - .3, x + .3, back - .5, back - .12, .98, 1.38, mat((.62, .62, .62), .22, 1, .03), 'R', .02); box(x - .26, x + .26, back - .51, back - .5, 1.22, 1.33, mat('15130f', .3), 'R', .002); [turned([(.03, 0), (.04, .05), (.038, .052)], (x - .2 + .08 * j, back - .3, 1.38), mat('e8e4dc', .3), 'R', 14) for j in range(6)]
    box(-x - .45, -x + .25, back - .012, back, 2.28, 2.86, mat('1a1e1c', .9), 'R', .002); [box(-x - .4 + .04 * (j % 2), -x - .4 + rnd.uniform(.25, .55), back - .016, back - .012, 2.76 - .075 * j, 2.785 - .075 * j, mat('d8d4c4', .9), 'R', 0) for j in range(6)]
    if k == 'W':
        box(-h + .06, h - .06, .42, .98, F0, .90, dk, 'A', .006); box(-h + .04, h - .04, .40, 1.0, .90, .93, marble, 'A', .005)
        for z, y in ((.93, .56), (.93, .82)): tray(rnd, -h + .1, -.02, y, z, 'A'); tray(rnd, .02, h - .1, y, z, 'A')
        box(-h + .1, h - .1, .66, .96, 1.24, 1.25, mat((.7, .78, .76), .05, 0, 0), 'A', .001); [tray(rnd, a, b, .8, 1.25, 'A') for a, b in ((-h + .12, -.02), (.02, h - .12))]; [tube([(x, .96, .93), (x, .96, 1.56)], .008, CHROME(), 'A', 6) for x in (-h + .1, h - .1)]; box(-h + .1, h - .1, .64, .97, 1.56, 1.57, mat((.7, .78, .76), .05, 0, 0), 'A', .001)
        x = (-.3 if i else .28); turned([(.08, 0), (.02, .012), (.02, .10), (.15, .115), (.15, .125)], (x, .8, 1.57), mat('e8e4dc', .25), 'A', 24); turned([(.12, 0), (.12, .07), (0, .075)], (x, .8, 1.695), mat(rnd.choice(('6a3a1c', 'e0d0a8', 'c8963c')), .5, vary=.25, coat=.3), 'A', 24); [pastry(rnd, -x + dx, .8, 1.57, 'A', 'roll') for dx in (-.12, .02, .15)]
        [lampshade(xx, .7, 2.45, 'A', '8a4a22', .13, 10) for xx in (-.35, .35)]
    else:
        def table(x, y): turned([(.20, 0), (.19, .012), (.03, .03), (.03, .70), (.30, .715), (.30, .74), (0, .742)], (x, y, F0), mat('2a2a2a', .4), 'B', 24); turned([(.305, 0), (.305, .02), (0, .022)], (x, y, F0 + .74), marble, 'B', 28); turned([(.03, 0), (.036, .07), (.034, .072)], (x + .08, y - .05, F0 + .762), mat('e8e4dc', .3), 'B', 12)
        def chair(x, y, a):
            c = WOOD('3a2416', .3); sx, sy = math.cos(a), math.sin(a); turned([(.19, 0), (.2, .012), (.19, .024), (0, .026)], (x, y, F0 + .45), mat('a88458', .5, vary=.2), 'B', 20)
            for q in range(4): b = a + math.pi / 4 + q * math.pi / 2; tube([(x + .16 * math.cos(b), y + .16 * math.sin(b), F0 + .45), (x + .2 * math.cos(b), y + .2 * math.sin(b), F0)], .012, c, 'B', 6)
            tube([(x + .17 * math.cos(a + t), y + .17 * math.sin(a + t), F0 + .45 + .44 * math.sin(max(0, math.pi * (t + 1.2) / 2.4)) ** .5) for t in np.linspace(-1.2, 1.2, 13)], .012, c, 'B', 6)
        table(-.25, 1.75); chair(-.72, 1.9, 2.8); chair(.2, 2.05, .6); table(.62, 2.2); chair(.5, 1.7, -1.3)
def clothes(i, k, w, rnd):
    h = w / 2; fl = mat('8a8880', .35, vary=.18, scale=3); back = .355 + 2.6; pale = mat('a09a8e', .8, vary=.08); DARK = ('2c3038', '4c5a4a', '3a4a5e', '8a6a48', '1c1c20', '5b4a3a', '4a2428', '6a5a44', 'a39a88')
    room(w, 2.6, k, fl, '5f5b55', '7a766e', lamps=[lambda: spot(-.4, 1.2, watts=7, col=(1, .93, .82)), lambda: spot(.3, 2.3, watts=9, col=(1, .93, .82)), lambda: strip(-.5, .5, 2.75, watts=6)])
    rail(rnd, -h - .05, h + .05, back - .12, 1.92, 'R', ('jacket', 'shirt', 'coat', 'dress', 'polo'), CLOTH, False, side=False); shelves(-h - .1, h + .1, back - .36, back, (.55, .85, 2.25), pale, 'R', False); [stack(rnd, x, back - .18, z, 'R') for z in (.55, .85, 2.25) for x in np.arange(-h + .05, h, .33)]
    if k == 'W':
        box(-h + .06, h - .06, .42, 1.0, F0, .36, pale, 'A', .006); n = (3, 2)[i > 0]
        s = -1 if i else 1; a, b = sorted((-s * (h - .1), s * .36)); [tube([(x, .72, 2.14), (x, .72, CEIL)], .006, CHROME(), 'A', 5) for x in (a + .04, b - .04)]; rail(rnd, a, b, .72, 2.14, 'A', ('jacket', 'coat', 'shirt') if not i else ('dress', 'jacket', 'shirt'), DARK, False, side=False)
        form(rnd, s * (h - .3), .62, 'A', wear=(rnd.choice(('jacket', 'coat')), rnd.choice(DARK)), z=1.78); [stack(rnd, x, .66 + rnd.uniform(-.05, .08), .36, 'A') for x in (np.linspace(-h + .28, h - .9, 3) if s > 0 else np.linspace(-h + .9, h - .28, 3))]
        b = mat(rnd.choice(LEATHER), .45, coat=.2); x = -s * (h - .3); box(x - .16, x + .16, .78, .9, .36, .6, b, 'A', .03, 2, -.2 * s); tube([(x - .1, .84, .6), (x - .06, .84, .76), (x + .06, .84, .76), (x + .1, .84, .6)], .008, b, 'A', 6)
        light(0, .6, CEIL - .05, 8, (1, .92, .8), 110)
    else:
        rail(rnd, -h - .1, -.22, 1.05, 1.62, 'A', ('jacket', 'coat', 'shirt', 'polo'), DARK); rail(rnd, .2, h + .12, 1.2, 1.46, 'A', ('shirt', 'polo', 'tee'), DARK, long=(.55, .7))
        box(-.55, .45, 1.75, 2.3, F0 + .68, F0 + .72, WOOD('b8a078', .4), 'B', .005); [tube([(x, y, F0), (x, y, F0 + .68)], .02, mat('2a2a2a', .4), 'B', 6) for x in (-.5, .4) for y in (1.8, 2.25)]; [stack(rnd, x, 1.9 + rnd.uniform(-.04, .1), F0 + .72, 'B') for x in (-.38, -.05, .28)]; form(rnd, .78, 2.1, 'B', wear=('coat', rnd.choice(CLOTH)))
def shirts(i, k, w, rnd):
    h = w / 2; back = .355 + DEPTH.get(f'N16{i}', 2.6)
    if i == 2:      # money exchange: counter behind a glass screen, blue walls, a cold strip light
        room(w, 2.0, k, mat('5a6068', .4, vary=.15, scale=4), '1c2c50', 'b8bcc0', lamps=[lambda: strip(-.6, .6, 1.3, watts=22), lambda: strip(-.6, .6, 2.05, watts=10)])
        blue = mat('16244a', .5, vary=.06); box(-h - .18, h + .18, 1.35, 1.8, F0, 1.12, blue, 'B', .006); box(-h - .18, h + .18, 1.33, 1.82, 1.12, 1.15, mat('c8c8c4', .3, vary=.05), 'B', .004); box(-h - .18, h + .18, 1.53, 1.58, 2.17, 2.21, CHROME(), 'B', .003); [box(x - .02, x + .02, 1.53, 1.58, 1.15, 2.2, CHROME(), 'B', .003) for x in (-.5, .5)]
        box(-.2, .2, 1.62, 1.7, 1.15, 1.45, mat('15171a', .3), 'B', .01); turned([(.2, 0), (.2, .03), (.03, .05), (.03, .45), (.19, .47), (.19, .52), (0, .53)], (.1, .95, F0), mat('2a2c30', .5), 'B', 20)
        bk = back - .004; box(-.72, .02, bk - .04, bk, 1.75, 2.5, mat('0c0d10', .35, vary=0), 'R', .004); [box(-.68 + .42 * c, -.42 + .42 * c, bk - .044, bk - .04, 2.40 - .085 * j, 2.44 - .085 * j, mat((1, .22, .08) if c else 'd8d4cc', .6, emit=1.1 if c else 0, vary=0), 'R', 0) for j in range(8) for c in (0, 1)]      # rates board
        box(.18, .7, bk - .02, bk, 1.7, 2.45, mat('b8bcc0', .5, vary=.1), 'R', .002); box(.22, .66, bk - .024, bk - .02, 2.1, 2.4, mat('2f5a8a', .5, vary=.3, scale=6), 'R', 0); [box(.24, .24 + rnd.uniform(.2, .38), bk - .024, bk - .02, 2.03 - .05 * j, 2.045 - .05 * j, mat('2a2c30', .8), 'R', 0) for j in range(6)]; box(-h - .1, h + .1, back - .4, back, F0 + .1, 1.02, mat('2a3350', .6, vary=.08), 'R', .004); return
    fl = patterned('planks', '2e2a28', '26221f', (1.2, .19), .3); blk = mat('141414', .6, vary=.05); COL = ('c4c0b6', '7a2c26', '34506e', '2b2b2b', '44604a', '9a8248', 'b8b4aa', '6f8798', '8a8f86', '5e3440')
    room(w, 2.6, k, fl, '3a3836', '1c1c1c', lamps=[lambda: spot(-.4, 1.0, watts=8), lambda: spot(.4, 1.9, watts=8), lambda: spot(0, 2.6, watts=8)])
    [garment(rnd, rnd.choice(COL), (x, back - .08, z), 'R', 'tee', .62, .5, rnd.uniform(-.05, .05)) for z in (2.82, 2.1) for x in np.arange(-h + .1, h + .1, .56)]; shelves(-h - .1, h + .1, back - .36, back, (.5, .85, 1.2), blk, 'R', False); [stack(rnd, x, back - .18, z, 'R', COL, w=.25) for z in (.5, .85, 1.2) for x in np.arange(-h + .05, h, .31)]
    if k == 'W': box(-h + .06, h - .06, .5, 1.02, F0, .42, blk, 'A', .006); [stack(rnd, x, .78 + rnd.uniform(-.06, .06), .42, 'A', COL, rnd.randint(3, 9), .25) for x in np.arange(-h + .24, h - .15, .31)]; rail(rnd, -h + .1, h - .1, 1.5, 1.6, 'B', ('tee', 'tee', 'polo'), COL, long=(.58, .68))
    else:      # no rail in this door (N10 has two): a low table of folded shirts to the left, a stand of shelves to the right, the counter further in
        box(-h + .02, -.12, .85, 1.35, F0 + .56, F0 + .60, blk, 'A', .005); [box(x - .02, x + .02, y - .02, y + .02, F0, F0 + .56, blk, 'A', .002) for x in (-h + .06, -.16) for y in (.89, 1.31)]; [stack(rnd, x, y, F0 + .60, 'A', COL, rnd.randint(3, 8), .25) for x in np.linspace(-h + .18, -.28, 2) for y in (1.0,)]; box(-h + .06, -.16, .89, 1.31, F0 + .20, F0 + .22, blk, 'A', .003); [stack(rnd, x, 1.08, F0 + .22, 'A', COL, rnd.randint(3, 5), .25) for x in np.linspace(-h + .18, -.28, 2)]
        for z in (.45, .85, 1.25, 1.65): box(.38, h + .12, 1.8, 2.2, z - .02, z, blk, 'B', .003); [stack(rnd, x, 1.98, z, 'B', COL, rnd.randint(2, 5), .25) for x in (.52, .80)]
        [box(x - .015, x + .015, 1.8, 2.2, F0, 1.9, blk, 'B', .003) for x in (.38, h + .12)]
def hats(i, k, w, rnd):
    h = w / 2; dk = WOOD('2e1e12', .35); room(w, .9, k, patterned('planks', '3a2a1c', '33241a', (1.2, .1), .4), '4a3626', '2a2018', lamps=[lambda: lampshade(0, .9, 2.5, 'R', '1c140c', .13, 14), lambda: light(-.3, .42, 2.9, 26, (1, .84, .64), 130), lambda: light(.35, .42, 2.9, 26, (1, .84, .64), 130)], wall_m=WOOD('4a3422', .45))
    shelves(-h + .1, h - .1, .46, .84, (.64, 1.16, 1.66, 2.14), dk, 'A', True)
    for z in (.64, 1.16, 1.66, 2.14): row(rnd, -h + .16, h - .2, .66, z, 'A', hat, (.04, .12), half=.16)
    [turned([(.06, 0), (.02, .02), (.02, .22), (.07, .25), (.085, .3), (.05, .34), (0, .345)], (x, .7, .64), WOOD('6a4a2c'), 'A', 18) for x in (-.5,)]
SHOP = dict(N01=shoes, N04=tea, N07=cafe, N10=clothes, N16=shirts, NN1=hats)

# ---------------------------------------------------------------- pictures
def shoot(wide, high, samples):
    """Cycles on the graphics chip, plain numbers out."""
    s = bpy.context.scene; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for dev in p.devices: dev.use = dev.type == 'METAL'
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 4; r.resolution_x, r.resolution_y, r.resolution_percentage = wide, high, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
    v = s.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; v.gamma = 1      # the picture holds the light itself: east_goods shows it as glow of strength 1, and the walk's own tone curve comes after
def render(key, px):
    """Builds the scene of one opening and renders its three layers to cache/stock/<key>_<layer>.png."""
    unit, i = key[:3], int(key[3]); u = UNITS[unit]; k = STOCKED[unit][i]; w = openings(u)[i][1]; bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear(); SCENE.clear(); s = bpy.context.scene; rnd = random.Random(key)
    op = openings(u)[i]; TOP[0] = min(op[2], 3.44) - op[3] / 2; world(u['front']); SHOP[unit](i, k, w, rnd); Wf, Hf = frame(w); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.location = (0, -DCAM, ZB + Hf / 2); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = 36 * DCAM / Wf; cam.data.clip_start = .5
    shoot(px, px * CH // CW, 160 if px >= 512 else 48); r = s.render
    def kids(ob): return [ob] + [c for k in ob.children for c in kids(k)]
    obs = [(c, L) for ob, L in SCENE for c in kids(ob)]
    for L in 'ABR':
        for ob, l in obs: ob.visible_camera = l == L
        r.film_transparent = L != 'R'; r.filepath = str(OUT / f'{key}_{L}.png'); bpy.ops.render.render(write_still=True)
    print('STOCK', key, len(obs), 'objects')

SHIRTS = 'ddd9cf', '20242c', 'a03028', 'ddd9cf', '2c4f70', 'd2cec2', '3a6048', 'c89c3c', 'cfa2aa', '15171a', '6a8298', '2b2b2b', 'ddd9cf', 'aeaaa0', '46305a', '1c3a34'
def tees():
    """The 16 printed T-shirts that are pinned up behind the glass (east_goods.tee): cloth with real folds in the light of the walk, no two hang alike. One picture, cache/stock/tees.png."""
    bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear(); SCENE.clear(); east_goods._fonts.clear(); s = bpy.context.scene; world('N'); n = 384
    for i, col in enumerate(SHIRTS):
        rnd = random.Random(f'tee{i}'); c = np.zeros((n, n, 3), np.float32) + tex.hexc(col); motif(c, i, tex.hexc(col)); c *= .9; im = bpy.data.images.new(f'tee{i}', n, n); im.pixels.foreach_set(np.concatenate([c, np.ones((n, n, 1), np.float32)], 2).ravel()); im.pack()
        m = cloth(col, scale=61 + i).copy(); N, l = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = im; l.new(N.new('ShaderNodeUVMap').outputs[0], t.inputs[0]); l.new(t.outputs[0], N['Principled BSDF'].inputs['Base Color'])
        f = [(rnd.uniform(.006, .016), rnd.uniform(9, 30), rnd.uniform(-.7, .7), rnd.uniform(0, 6.3)) for _ in range(5)]; skew, hem = rnd.uniform(-.03, .03), rnd.uniform(0, 6.3); wide = rnd.uniform(.94, 1.04)
        def fold(x, z): return -.02 - sum(a * math.sin(q * ((x - .5) * math.cos(b) + (z - .5) * math.sin(b) * .5) + p) * (1.15 - z) ** .8 for a, q, b, p in f) - .012 * math.sin(26 * abs(x - .5) + 34 * z) * max(0, 1 - abs(z - .80) / .2)      # long folds that open towards the hem, short ones pulled from the armpits
        def body(u, v): d = abs(u - .5) * 2; top = np.interp(d, (0, .12, .22, .30, .34, 1), (.905, .915, .945, .985, .988, .925)); half = np.interp(v, (0, .55, .8, 1), (.285, .275, .27, .285)) * wide; z = .03 + v * (top - .03) + (1 - v) ** 3 * (.008 * math.sin(7 * u + hem)); x = .5 + (u - .5) * 2 * half + skew * (1 - v); return x, fold(x, z) - .035 * math.sqrt(max(0, 1 - d ** 4)), z
        droop = rnd.uniform(-.02, .05)
        def sleeve(u, v, s):      # from the shoulder (v 0) to the cuff, u from its upper edge to the armpit side
            q = [(1 - v) * np.array(a) + v * np.array(b) for a, b in (((.255, .93), (.475, .73 - droop)), ((.265, .64), (.40, .55 - droop)))]; x, z = (1 - u) * q[0] + u * q[1]; return .5 + s * x, -.012 - .030 * math.sqrt(max(0, math.sin(math.pi * min(1, u)))) - .010 * math.sin(9 * u + 5 * v + f[0][3]), z
        def lay(fn, nu, nv, flip=False): v, q = surf(fn, nu, nv); return [(.5 * x, .5 * y, .5 * z) for x, y, z in v], [k[::-1] for k in q] if flip else q, [(x, z) for x, _, z in v]
        at = (.55 * i, 0, 0)
        for v, q, uv in (lay(body, 48, 48), lay(lambda u, w: sleeve(u, w, -1), 14, 14, True), lay(lambda u, w: sleeve(u, w, 1), 14, 14)):
            ob = put(v, q, m, 'A', True, 1, at=at); u_ = ob.data.uv_layers.new(name='UVMap').data
            for k in ob.data.loops: u_[k.index].uv = uv[k.vertex_index]
        dark = cloth(tuple(.55 * k for k in hexl(col))); put([(.5 * (.5 + a * math.cos(w)), .012, .5 * (.955 + b * math.sin(w))) for a, b in ((.115, .045),) for w in np.arange(20) * math.tau / 20], [list(range(20))], dark, 'A', False, at=at)      # the inside of its back, seen through the neck
        tube([(.5 * (.5 + .104 * q), -.031 + .006 * abs(q), .5 * (.906 + .082 * q * q)) for q in np.linspace(-1, 1, 21)], .0045, cloth(col), 'A', 8).location = at      # ribbed neckband
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 16 * .55; cam.location = (.55 * 15 / 2 + .25, -3, .25); cam.rotation_euler = (math.pi / 2, 0, 0); shoot(16 * TEES, TEES, 160); r = s.render; r.film_transparent = True; r.filepath = str(OUT / 'tees.png'); bpy.ops.render.render(write_still=True)

def pixels(f):
    im = bpy.data.images.load(str(f)); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)
def bleed(a, n=12):
    """Colour of the rim runs out into the empty part, so that no dark seam shows where the browser blends texels."""
    c, m = a[..., :3] * (a[..., 3:] > .02), (a[..., 3] > .02).astype(np.float32)
    for _ in range(n):
        s = sum(np.roll(np.roll(c, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)); k = sum(np.roll(np.roll(m, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)); new = (m == 0) & (k > 0); c[new] = s[new] / k[new, None]; m[new] = 1
    a[..., :3] = c; return a
def write(a, name, q):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=a.shape[2] == 4); im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(np.clip(a if a.shape[2] == 4 else np.concatenate([a, np.ones((h, w, 1), np.float32)], 2), 0, 1).astype(np.float32).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(tex.TEX / f'{name}.webp'), quality=q); bpy.data.images.remove(im)
def sheets():
    """Lays the pictures of all openings into the two sheets; a missing one stays empty (dark room, nothing at the glass)."""
    S = np.zeros((4096, 4096, 4), np.float32); R = np.zeros((2048, 4096, 3), np.float32) + .02
    for n, key in enumerate(KEYS):
        x, y = n % 8 * CW, n // 8 * CH
        for L, y0 in (('A', y), ('B', y + 2 * CH)):
            if (OUT / f'{key}_{L}.png').exists(): a = pixels(OUT / f'{key}_{L}.png'); assert a.shape[:2] == (CH, CW), (key, a.shape); S[y0:y0 + CH, x:x + CW] = bleed(a)
        if (OUT / f'{key}_R.png').exists(): R[y:y + CH, x:x + CW] = pixels(OUT / f'{key}_R.png')[..., :3]
    if (OUT / 'tees.png').exists(): S[TEE_AT:TEE_AT + TEES] = bleed(pixels(OUT / 'tees.png'))
    write(S, 'stock_c', 82); write(R, 'rooms_c', 82)

def key(): return hashlib.md5((pathlib.Path(__file__).read_text() + inspect.getsource(motif) + repr(SUN)).encode()).hexdigest()
def ensure():
    """For build.py: render everything again only when this file or the sun has changed."""
    f = tex.TEX / 'keys_stock.txt'
    if f.exists() and f.read_text() == key() and (tex.TEX / 'stock_c.webp').exists() and (tex.TEX / 'rooms_c.webp').exists(): return
    OUT.mkdir(parents=True, exist_ok=True); [render(k, CW) for k in KEYS]; tees(); sheets(); f.write_text(key())
if __name__ == '__main__':
    a = sys.argv; OUT.mkdir(parents=True, exist_ok=True); px = int(a[a.index('--px') + 1]) if '--px' in a else CW
    for k in () if '--sheet' in a or '--only' not in a and '--tees' in a else a[a.index('--only') + 1].split(',') if '--only' in a else KEYS:
        try: render(k, px)
        except Exception:      # a small trial goes on with the next scene and shows every slip at once
            if px == CW: raise
            import traceback; print('SLIP', k, traceback.format_exc())
    if '--tees' in a or '--only' not in a and '--sheet' not in a: tees()
    if px == CW: sheets()
    if '--only' not in a and '--sheet' not in a and px == CW: (tex.TEX / 'keys_stock.txt').write_text(key())
