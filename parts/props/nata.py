# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pastel de nata on its blue-rimmed plate, for the loading page (menu/ renders it): saves nata.blend (collections `pastel_de_nata`,
`pastel_de_nata_steam`; `test_studio` is only for our own test picture) and a picture shots/pastel-de-nata.jpg. Metres, z up, origin under the plate's middle.
lockf -k <scratch>/blender.lock env SLOT_FIRST=1 python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/nata.py -- <percent> <samples> [name]"""
import bpy, math, sys, pathlib, numpy as np
from mathutils import Vector
D = pathlib.Path(__file__).resolve().parent; A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
PCT, SMP, NAME = int(A[0]) if A else 40, int(A[1]) if len(A) > 1 else 48, A[2] if len(A) > 2 else 'pastel-de-nata'
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
rng = np.random.default_rng(11); TAU = 2 * math.pi

def vnoise(x, y, seed, px=256):                 # value noise on a lattice; px = period in x
    r = np.random.default_rng(seed).random((256, 256)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); a, b, c, d = xi % px % 256, (xi + 1) % px % 256, yi % 256, (yi + 1) % 256
    return (r[a, c] * (1 - fx) + r[b, c] * fx) * (1 - fy) + (r[a, d] * (1 - fx) + r[b, d] * fx) * fy
def fbm(x, y, seed, oct=4, px=256):
    return sum(vnoise(x * 2 ** i, y * 2 ** i, seed + i, px * 2 ** i) * .5 ** i for i in range(oct)) / (2 - .5 ** (oct - 1))
def ramp(t, stops):                             # colour ramp: stops = [(t, (r, g, b)), ...] in sRGB 0..255
    t = np.clip(t, 0, 1); xs = [s[0] for s in stops]; return np.stack([np.interp(t, xs, [s[1][k] / 255 for s in stops]) for k in range(3)], -1)
def smooth(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def image(name, rgb, data=False):
    h, w = rgb.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    px = np.ones((h, w, 4), np.float32); px[..., :3] = rgb if rgb.ndim == 3 else rgb[..., None]; im.pixels.foreach_set(px.ravel()); im.pack(); return im

# ---- custard: spots, blisters, cinnamon. One field gives colour, roughness and height, so they agree
N = 2048; gy, gx = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1
wx = gx + .16 * (fbm(gx * 5 + 9, gy * 5 + 9, 3) - .5) + .05 * (fbm(gx * 19, gy * 19, 5) - .5); wy = gy + .16 * (fbm(gx * 5 + 40, gy * 5 + 40, 4) - .5) + .05 * (fbm(gx * 19 + 7, gy * 19, 6) - .5)
spot = np.zeros((N, N))
for cx, cy, rad, k in ((-.34, .30, .34, 1.0), (.38, .12, .27, .95), (.02, -.38, .30, .9), (.46, -.45, .17, .8), (-.55, -.20, .15, .85), (.10, .52, .19, .75), (-.10, .02, .11, .7), (.64, .42, .12, .9), (-.62, .55, .10, .8), (.22, -.08, .08, .65), (-.30, -.62, .13, .7), (.72, -.08, .09, .75)):
    d = np.hypot((wx - cx) * (1 + .3 * math.sin(cx * 9)), wy - cy) / rad; spot = np.maximum(spot, k * np.clip(1.25 - d, 0, 1) ** .8)
spot = np.clip(spot * (.55 + .9 * fbm(gx * 11, gy * 11, 8)), 0, 1)
r = np.hypot(gx, gy); tone = fbm(gx * 7 + 3, gy * 7, 9, 5)
col = ramp(tone, [(.25, (238, 148, 24)), (.5, (253, 178, 34)), (.75, (255, 200, 66))])
burn = ramp(spot, [(0, (245, 160, 28)), (.25, (222, 116, 14)), (.45, (164, 68, 8)), (.66, (94, 34, 6)), (.9, (42, 16, 5))])
m = smooth(.01, .52, spot)[..., None]; col = col * (1 - m) + burn * m
edge = smooth(.84, 1.0, r + .10 * (fbm(gx * 8, gy * 8, 12) - .5))[..., None]; col = col * (1 - edge * .8) + ramp(fbm(gx * 30, gy * 30, 13), [(.3, (130, 62, 10)), (.7, (206, 122, 28))]) * edge * .8
col *= (1 + .10 * (fbm(gx * 90, gy * 90, 14, 3) - .5))[..., None]
cin = ((vnoise(gx * 260, gy * 260, 15) > .80) & (fbm(gx * 4 + 1, gy * 4, 16) > .55))
col[cin] = col[cin] * .35 + np.array((.36, .11, .02)) * .65
blister = smooth(.25, .75, spot) * (.6 + fbm(gx * 24, gy * 24, 17)) ; bubbles = np.clip(vnoise(gx * 46, gy * 46, 18) - .72, 0, 1) * 3
custard_col = image('custard_col', np.clip(col, 0, 1))
BL = ((-.30, -.22, .11), (.34, .46, .085), (.50, -.14, .07))
boil = sum(np.sqrt(np.clip(1 - ((gx - x) ** 2 + (gy - y) ** 2) / r_ ** 2, 0, 1)) * r_ / .11 for x, y, r_ in BL)
col = col + (np.array((1.0, .80, .36)) - col) * (.45 * np.clip(boil, 0, 1))[..., None]; custard_col.pixels.foreach_set(np.dstack([np.clip(col, 0, 1), np.ones((N, N))])[..., :4].astype(np.float32).ravel()); custard_col.pack()
height = .75 * boil + .50 * blister + .22 * bubbles + .35 * fbm(gx * 6, gy * 6, 19) + .06 * fbm(gx * 60, gy * 60, 20, 3)
custard_rough = image('custard_rough', np.clip(.09 + .18 * smooth(.3, .8, spot) + .3 * cin + .06 * fbm(gx * 30, gy * 30, 21), 0, 1), data=True)
custard_h = image('custard_h', np.clip(height, 0, 1), data=True)

# ---- pastry: u round the cup, v up the wall; v above 1 is the burnt edge of the rim sheets
def layers(u, v): return v * 8 + u * 3 + 4.2 * (fbm(u * 9, v * 2.5, 30, 4, 9) - .5) + 1.1 * (fbm(u * 46, v * 9, 31, 3, 46) - .5)        # a spiral of thin sheets, well broken
W, H = 4096, 1024; pv, pu = np.mgrid[0:H, 0:W]; pu = pu / W; pv = pv / (H - 1) * 1.25
ph = layers(pu, pv) % 1
base = ramp(fbm(pu * 24, pv * 9, 32, 5, 24), [(.25, (196, 112, 34)), (.5, (228, 156, 62)), (.75, (246, 192, 104))])
line = smooth(.82, .98, ph)[..., None]; base = base * (1 - .5 * line) + np.array((.42, .20, .05)) * .5 * line
lip = smooth(.0, .25, ph)[..., None] * (1 - smooth(.3, .6, ph))[..., None]; base = base * (1 - .3 * lip) + np.array((.99, .82, .52)) * .3 * lip
toast = smooth(.78, 1.25, pv + .95 * (fbm(pu * 30, pv * 7, 33, 4, 30) - .5))
base = base * (1 - toast[..., None]) + ramp(toast * (.5 + fbm(pu * 70, pv * 22, 34, 4, 70)), [(.2, (206, 122, 36)), (.55, (150, 72, 16)), (.85, (84, 34, 8)), (1, (46, 20, 8))]) * toast[..., None]
foot = (1 - smooth(.02, .22, pv))[..., None]; base = base * (1 - .45 * foot) + np.array((.45, .23, .07)) * .45 * foot
base *= (1 + .18 * (fbm(pu * 300, pv * 90, 35, 3, 300) - .5))[..., None]
pastry_col = image('pastry_col', np.clip(base, 0, 1))

# ---- materials
def mat(name, col=None, rough=.4, coat=0, sss=0, img=None, rimg=None, himg=None, bump=None, bumpd=.0002, spec=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; p = T.nodes['Principled BSDF']; put = lambda n, s: T.links.new(n.outputs[0], p.inputs[s])
    def tex(im): n = T.nodes.new('ShaderNodeTexImage'); n.image = im; n.extension = 'EXTEND' if im.name.startswith('custard') else 'REPEAT'; return n
    if col: p.inputs['Base Color'].default_value = (*col, 1)
    p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = .07
    if sss: p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Scale'].default_value = .003; p.inputs['Subsurface Radius'].default_value = (1, .55, .2)
    if img: put(tex(img), 'Base Color')
    if rimg: put(tex(rimg), 'Roughness')
    last = None
    if himg: last = T.nodes.new('ShaderNodeBump'); last.inputs['Strength'].default_value = .8; last.inputs['Distance'].default_value = .0012; T.links.new(tex(himg).outputs[0], last.inputs['Height'])
    if bump:
        n = T.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bump; n.inputs['Detail'].default_value = 3; c = T.nodes.new('ShaderNodeTexCoord'); T.links.new(c.outputs['Object'], n.inputs['Vector'])
        b = T.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .6; b.inputs['Distance'].default_value = bumpd; T.links.new(n.outputs[0], b.inputs['Height'])
        if last: T.links.new(last.outputs[0], b.inputs['Normal'])
        last = b
    if last: put(last, 'Normal')
    return m
PASTRY = mat('nata_pastry', rough=.40, coat=.12, sss=.12, img=pastry_col, bump=1100, bumpd=.0004)
CUSTARD = mat('nata_custard', coat=.45, sss=.35, img=custard_col, rimg=custard_rough, himg=custard_h, bump=900, bumpd=.00012)
PORC = mat('nata_porcelain', (.80, .79, .76), rough=.09, coat=.4, bump=60, bumpd=.00012)
BLUE = mat('nata_blue_glaze', (.012, .060, .24), rough=.09, coat=.5, bump=60, bumpd=.00012)

def collection(name): c = bpy.data.collections.new(name); S.collection.children.link(c); return c
TART, STEAM, STUDIO = collection('pastel_de_nata'), collection('pastel_de_nata_steam'), collection('test_studio')
def obj(name, verts, faces, uvs, materials, into, which=None, smooth_=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces); me.update()
    if uvs is not None:
        lay = me.uv_layers.new(name='uv')
        for poly in me.polygons:
            for li, uv in zip(poly.loop_indices, uvs[poly.index]): lay.data[li].uv = uv
    for q in materials: me.materials.append(q)
    for poly in me.polygons:
        poly.use_smooth = smooth_
        if which is not None: poly.material_index = which[poly.index]
    o = bpy.data.objects.new(name, me); into.objects.link(o); return o
def grid(P, UV):                                # P, UV: (rows, cols, _) with the columns closing on themselves; the last UV column is u = 1
    R, C = P.shape[:2]; verts = P.reshape(-1, 3); faces, uvs = [], []
    for i in range(R - 1):
        for j in range(C):
            k = (j + 1) % C; faces.append((i * C + j, i * C + k, (i + 1) * C + k, (i + 1) * C + j))
            uvs.append((UV[i, j], UV[i, j + 1], UV[i + 1, j + 1], UV[i + 1, j]))
    return verts, faces, uvs

# ---- the cup: flaky wall with real ledges, the thin uneven sheets of the rim, custard inside
Z = .0043; HW = .0245; NT, NZ = 720, 150                                          # Z: the plate's floor
u = np.arange(NT + 1) / NT; th = u[:NT] * TAU; v = np.linspace(0, 1, NZ)[:, None]
uu, vv = np.broadcast_to(u, (NZ, NT + 1)), np.broadcast_to(v, (NZ, NT + 1))
R = .0270 + .0095 * np.clip(v, 0, 1) ** .8 + .0008 * np.sin(v * math.pi)          # a tin's shape: narrow foot, open top
ph = layers(uu[:, :NT], vv[:, :NT])
lift = smooth(.56, .72, fbm(uu[:, :NT] * 26, vv[:, :NT] * 11, 42, 3, 26))
disp = .0009 * lift * (ph % 1) + .00048 * ((ph % 1) ** 2.2 - .35) * smooth(.04, .2, vv[:, :NT]) + .0009 * (fbm(uu[:, :NT] * 18, vv[:, :NT] * 4, 40, 4, 18) - .5) + .00035 * (fbm(uu[:, :NT] * 110, vv[:, :NT] * 26, 41, 3, 110) - .5)
rad = R + disp - .0016 * (1 - smooth(0, .09, vv[:, :NT]))                         # the foot turns in
P = np.stack([rad * np.cos(th), rad * np.sin(th), Z + vv[:, :NT] * HW], -1)
UV = np.stack([uu, vv * .88], -1); obj('nata_cup', *grid(P, UV), [PASTRY], TART)
def disc(name, radius, z, mats, nr, uvf):
    q = np.linspace(.001, 1, nr)[:, None]; th2 = np.arange(NT + 1) / NT * TAU
    X, Y = q * radius * np.cos(th2), q * radius * np.sin(th2); ZZ = z(X[:, :NT], Y[:, :NT], q)
    P = np.stack([X[:, :NT], Y[:, :NT], ZZ], -1); v_, f_, t_ = grid(P, uvf(X, Y, q)); return obj(name, v_, f_, t_, mats, TART)
disc('nata_base', .0256, lambda x, y, q: np.full_like(x, Z + .0001), [PASTRY], 4, lambda x, y, q: np.stack([x * 14, np.broadcast_to(.1 + .2 * q, x.shape)], -1))
# rim: five paper-thin sheets, each with its own ragged edge, fanned a little outwards
for i in range(5):
    seed = 50 + i * 3; t = u[:NT]
    out = .0362 + .00036 * i + .0034 * (fbm(t * 13, t * 0 + i, seed, 4, 13) - .5) + .0016 * (fbm(t * 70, t * 0 + 2 * i, seed + 1, 3, 70) - .5)
    out -= .0026 * np.clip(fbm(t * 8, t * 0 + 5 * i, seed + 2, 3, 8) - .56, 0, 1) * 4 * (i > 1)          # the top sheets are broken in places
    zc = Z + HW - .0009 + .00095 * i + (.0008 if i == 0 else .0026) * (fbm(t * 8, t * 0 + 3 * i, seed + 2, 4, 8) - .5) + (.0004 if i == 0 else .0011) * (fbm(t * 40, t * 0 + i, seed + 3, 3, 40) - .5)
    rise = .0004 + .0022 * np.clip(fbm(t * 17, t * 0 + 7 * i, seed + 4, 3, 17) - .35, 0, 1)
    inner = np.full(NT, .0334); thick = .00042
    loop = [(inner, zc - thick, .60), (out - .0009, zc + .6 * rise - thick, .82), (out, zc + rise - .00015, 1.16), (out - .0007, zc + rise + .00018, .98), (inner + .0012, zc + .00014, .74), (inner, zc - .00005, .60), (inner, zc - thick, .60)]
    P = np.stack([np.stack([a * np.cos(th), a * np.sin(th), np.broadcast_to(b, NT)], -1) for a, b, _ in loop])
    UV = np.stack([np.stack([u * 1.0 + .13 * i, c + .5 * (fbm(u * 19, u * 0 + i, 60 + i, 4, 19) - .5)], -1) for *_, c in loop])
    obj(f'nata_rim_{i}', *grid(P, UV), [PASTRY], TART)
RC = .0347; ZC = Z + HW + .0008
def top(x, y, q):
    ix, iy = np.clip(((x / RC + 1) / 2 * (N - 1)).astype(int), 0, N - 1), np.clip(((y / RC + 1) / 2 * (N - 1)).astype(int), 0, N - 1)
    return ZC + .0017 * (height[iy, ix] - .35) + .0023 * (1 - q ** 2) - .0014 * np.clip((q - .86) / .14, 0, 1) ** 2
disc('nata_custard', RC, top, [CUSTARD], 150, lambda x, y, q: np.stack([(x / RC + 1) / 2, (y / RC + 1) / 2], -1))
def shard(name, a, r0, z0, w, up, out, curl, tint):          # a thin torn leaf of pastry, rooted at (angle a, radius r0, height z0)
    n, m_ = 7, 5; P = np.zeros((m_, n, 3)); UV = np.zeros((m_, n, 2))
    for i in range(m_):
        q = i / (m_ - 1)
        for j in range(n):
            t = j / (n - 1) - .5; aa = a + t * w / r0 * (1 - .55 * q ** 2); tear = 1 + .45 * (rng.uniform() - .5) * (i == m_ - 1) * 2
            rr = r0 + out * q * tear + curl * q * q; zz = z0 + up * q * tear * (1 - .6 * abs(t)) + .00025 * rng.uniform()
            P[i, j] = rr * math.cos(aa), rr * math.sin(aa), zz; UV[i, j] = a / TAU * 3 + t * .1, tint[0] + (tint[1] - tint[0]) * q
    faces = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m_ - 1) for j in range(n - 1)]
    o = obj(name, P.reshape(-1, 3), faces, [[tuple(UV.reshape(-1, 2)[v]) for v in f] for f in faces], [PASTRY], TART, smooth_=False)
    mo = o.modifiers.new('t', 'SOLIDIFY'); mo.thickness = .00028
for k in range(34):                                                              # on the rim: here and there, not a ring
    a = rng.uniform(0, TAU); shard(f'nata_tuft_{k}', a, rng.uniform(.0352, .0372), Z + HW + rng.uniform(-.0006, .0024), rng.uniform(.004, .011), rng.uniform(.0008, .0036), rng.uniform(-.0006, .0018), rng.uniform(-.0006, .0012), (.55, 1.12))
for k in range(46):                                                              # on the side: layers that lift and break off
    a = rng.uniform(0, TAU); vq = rng.uniform(.12, .9); r0 = .0270 + .0095 * vq ** .8 + .0008 * math.sin(vq * math.pi)
    shard(f'nata_lift_{k}', a, r0 + .0001, Z + vq * HW, rng.uniform(.005, .013), rng.uniform(.0006, .0022), rng.uniform(.0008, .0021), 0.0, (.3, .7))
# loose flakes on the plate
for k in range(38):
    a, d = rng.uniform(0, TAU), .0385 + abs(rng.normal(0, .008)); n = 7; s = rng.uniform(.0005, .0022) * (1.7 if k < 4 else 1)
    pts = [(d * math.cos(a) + s * rng.uniform(.4, 1) * math.cos(j * TAU / n + a), d * math.sin(a) + s * rng.uniform(.4, 1) * math.sin(j * TAU / n + a), Z + .00025 + rng.uniform(0, .0004)) for j in range(n)]
    obj(f'nata_flake_{k}', pts, [tuple(range(n))], [[(rng.uniform(0, 1), rng.uniform(.25, .75))] * n], [PASTRY], TART, smooth_=False)

# ---- plate: white porcelain, a blue band and a thin blue line
prof = [(0.0005, .0043), (.050, .0043), (.058, .0047), (.064, .0058), (.080, .0103), (.0838, .0118), (.0855, .0114), (.0852, .0100), (.082, .0088), (.064, .0034), (.052, .0016), (.049, .0016), (.047, 0), (.043, 0), (.041, .0018), (.0005, .0018)]
fine = []
for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
    n = max(2, int(math.hypot(r1 - r0, z1 - z0) / .0006)); fine += [(r0 + (r1 - r0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
fine.append(prof[-1]); fine = np.array(fine); NP = 360; t = np.arange(NP) / NP * TAU
P = np.stack([np.stack([rr * np.cos(t), rr * np.sin(t), np.full(NP, zz)], -1) for rr, zz in fine])
verts, faces, _ = grid(P, np.zeros((len(fine), NP + 1, 2)))
def blue(i): (r0, z0), (r1, z1) = fine[i], fine[i + 1]; r_ = (r0 + r1) / 2; return int(r1 > r0 - 1e-6 and ((.0765 < r_ < .0825 and z0 > .0085) or (.0712 < r_ < .0728 and z0 > .007)))
obj('nata_plate', verts, faces, None, [PORC, BLUE], TART, which=[blue(i) for i in range(len(fine) - 1) for _ in range(NP)])

# ---- steam: a thin volume, wisps that thin out upwards
def cube(name, lo, hi, m, into):
    v_ = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    return obj(name, v_, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], None, [m], into, smooth_=False)
def steam_mat():
    m = bpy.data.materials.new('nata_steam'); m.use_nodes = True; T = m.node_tree; T.nodes.remove(T.nodes['Principled BSDF']); new = T.nodes.new; L = T.links.new
    def math_(op, a, b=None):
        n = new('ShaderNodeMath'); n.operation = op
        for i, q in enumerate((a, b)):
            if q is None: continue
            if isinstance(q, (int, float)): n.inputs[i].default_value = q
            else: L(q, n.inputs[i])
        return n.outputs[0]
    g = new('ShaderNodeNewGeometry').outputs['Position']; sep = new('ShaderNodeSeparateXYZ'); L(g, sep.inputs[0]); X, Y, Zs = sep.outputs
    mapping = new('ShaderNodeMapping'); L(g, mapping.inputs['Vector']); mapping.inputs['Scale'].default_value = (48, 48, 17); mapping.inputs['Location'].default_value = (3.7, 1.9, .4)
    noise = new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 1; noise.inputs['Detail'].default_value = 3; noise.inputs['Distortion'].default_value = 1.9; L(mapping.outputs[0], noise.inputs['Vector'])
    wisp = math_('MAXIMUM', math_('SUBTRACT', noise.outputs['Fac'], .545), 0); wisp = math_('MULTIPLY', wisp, wisp)
    round_ = math_('MAXIMUM', math_('SUBTRACT', 1, math_('DIVIDE', math_('ADD', math_('MULTIPLY', X, X), math_('MULTIPLY', Y, Y)), .030 ** 2)), 0)
    rise = math_('MAXIMUM', math_('SUBTRACT', 1, math_('DIVIDE', math_('SUBTRACT', Zs, .045), .085)), 0); start = math_('MINIMUM', math_('MAXIMUM', math_('DIVIDE', math_('SUBTRACT', Zs, .034), .02), 0), 1)
    dens = math_('MULTIPLY', math_('MULTIPLY', math_('MULTIPLY', wisp, round_), math_('MULTIPLY', rise, start)), 9000)
    vol = new('ShaderNodeVolumePrincipled'); vol.inputs['Color'].default_value = (.95, .93, .90, 1); vol.inputs['Anisotropy'].default_value = .5; L(dens, vol.inputs['Density']); L(vol.outputs[0], T.nodes['Material Output'].inputs['Volume'])
    return m
cube('nata_steam_box', (-.032, -.032, .034), (.032, .032, .130), steam_mat(), STEAM)

zs = [v.co.z for o in TART.objects for v in o.data.vertices]; assert min(zs) > -1e-6 and .030 < max(zs) < .040, ('height', min(zs), max(zs))

# ---- test picture only: marble café table, low warm sun from the left and behind, cool sky
def marble():
    m = bpy.data.materials.new('nata_marble'); m.use_nodes = True; T = m.node_tree; p = T.nodes['Principled BSDF']; new = T.nodes.new; L = T.links.new
    c = new('ShaderNodeTexCoord'); n = new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 8; n.inputs['Distortion'].default_value = 2.4; L(c.outputs['Object'], n.inputs['Vector'])
    r_ = new('ShaderNodeValToRGB'); e = r_.color_ramp.elements; e[0].position, e[0].color = .40, (.55, .52, .47, 1); e[1].position, e[1].color = .60, (.63, .60, .55, 1); x = e.new(.50); x.color = (.20, .19, .18, 1)
    L(n.outputs['Fac'], r_.inputs[0]); L(r_.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .12; return m
TAB = .29
obj('table', [(TAB * math.cos(i / 96 * TAU), TAB * math.sin(i / 96 * TAU) + .02, -.0002) for i in range(96)], [tuple(range(96))], None, [marble()], STUDIO, smooth_=False)
def dot(name, pos, size, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = strength; p.inputs['Base Color'].default_value = (0, 0, 0, 1)
    return cube(name, [q - size for q in pos], [q + size for q in pos], m, STUDIO)
for k in range(70): dot(f'bokeh{k}', (rng.uniform(-1.3, 1.3), rng.uniform(1.6, 3.2), rng.uniform(-.5, .45)), rng.uniform(.008, .035), [(1, .55, .2), (1, .75, .42), (.55, .35, .2), (.3, .45, .55)][k % 4], rng.uniform(.4, 3.0))
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; T = w.node_tree; bg = T.nodes['Background']
c = T.nodes.new('ShaderNodeTexCoord'); n = T.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.5; T.links.new(c.outputs['Generated'], n.inputs['Vector']); r_ = T.nodes.new('ShaderNodeValToRGB'); e = r_.color_ramp.elements
e[0].position, e[0].color = .38, (.05, .035, .03, 1); e[1].position, e[1].color = .68, (.55, .36, .24, 1); x = e.new(.52); x.color = (.16, .13, .14, 1); T.links.new(n.outputs['Fac'], r_.inputs[0]); T.links.new(r_.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .9
def light(kind, name, energy, col, pos, to, size=None, angle=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = col
    if size: l.size = size
    if angle: l.angle = angle
    o = bpy.data.objects.new(name, l); STUDIO.objects.link(o); o.location = pos; o.rotation_euler = (Vector(to) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o
light('SUN', 'sun', 3.6, (1.0, .66, .36), (-.6, .35, .28), (0, 0, 0), angle=math.radians(2))
light('AREA', 'sky', 1.6, (.62, .74, 1.0), (.45, -.35, .45), (0, 0, .02), size=.6)
light('AREA', 'window', .06, (1.0, .9, .8), (.05, .42, .34), (0, 0, .03), size=.12)      # the soft glint across the custard
light('AREA', 'bounce', .35, (1.0, .82, .62), (-.2, -.45, .10), (0, 0, .02), size=.3)
cam = bpy.data.cameras.new('cam'); cam.lens = 105; co = bpy.data.objects.new('cam', cam); STUDIO.objects.link(co); S.camera = co
eye, at = Vector((.012, -.395, .225)), Vector((0, 0, .030)); co.location = eye; co.rotation_euler = (at - eye).to_track_quat('-Z', 'Y').to_euler()
cam.dof.use_dof = True; cam.dof.focus_distance = (Vector((0, -.018, .032)) - eye).length; cam.dof.aperture_fstop = 3.2
S.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for q in pr.devices: q.use = True
S.cycles.device = 'GPU'; S.cycles.samples = SMP; S.cycles.use_denoising = True; S.cycles.volume_bounces = 2
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1920, 1200, PCT
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92
bpy.ops.wm.save_as_mainfile(filepath=str(D / 'nata.blend'), compress=True)
S.render.filepath = str(D / 'shots' / f'{NAME}.jpg'); bpy.ops.render.render(write_still=True)
print('DONE', S.render.filepath, 'triangles', sum(len(p.vertices) - 2 for o in TART.objects for p in o.data.polygons), flush=True)
