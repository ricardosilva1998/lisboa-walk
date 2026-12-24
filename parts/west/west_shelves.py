# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Back and side walls of the shops as rendered pictures: real small shelves with goods, seen straight on. Writes tex/cards_c.webp, tex/cards2_c.webp and tex/cards3_c.webp (one wall), laid out as west_tex.SHELF says (each wall 4.0 x 2.4 m, 1024 x 512).
SLOT_HERE=1 python3 tools/slot.py blender -b --factory-startup -P parts/west/west_shelves.py [-- --only books,linen --samples 16 --out folder]      needs assets/blender-user (shoes and clothes, CC0), so it runs on the Mac that has it; build.py only reads the pictures"""
import math, pathlib, random, sys
import bpy, numpy as np
from mathutils import Vector, Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
CLOTH = HERE.parents[1] / 'assets/blender-user/extensions/.user/user_default/mpfb/data/clothes'; A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; arg = lambda k, d: A[A.index(k) + 1] if k in A else d
SMP, OUT, TMP = int(arg('--samples', 128)), pathlib.Path(arg('--out', HERE / 'tex')).resolve(), HERE / 'cache/shelves'
from west_tex import SHELF
ROWS = dict(trainers=6, leather=6, linen=4, bottles=5, books=6, optics=5, cakes=5, perfume=6, hosiery=5)      # as card() in west_shops.py sets its light strips
MEAN = dict(trainers=.085, leather=.045, linen=.20, bottles=.09, books=.15, optics=.27, cakes=.19, perfume=.20, hosiery=.21)      # mean brightness of each wall, close to the painted ones before: the lamps in build.dress are tuned to it
BACK = dict(trainers=('23272d', .6), leather=('5a3a22', .5), linen=('d2cbc0', .8), bottles=('4a2d1a', .5), books=('4a2c1a', .5), optics=('dcdedd', .5), cakes=('b8a78a', .6), perfume=('d8d0c6', .5), hosiery=('d9d5ce', .6))
WARM = ('leather', 'bottles', 'books', 'cakes'); W, HT, DEEP = 4., 2.4, .30; L = lambda s: tuple((int(s[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)); M, MESH = {}, {}

def mat(col, rough=.6, metal=0, glass=0, pic=None, emit=0, sole=None):
    """Plain, or a picture turned grey and dyed (pic): the drawing of seams and wear stays, the colour is ours."""
    key = (col, rough, metal, glass, str(pic), emit, sole)
    if key in M: return M[key]
    m = M[key] = bpy.data.materials.new('m'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; I = N['Principled BSDF'].inputs; I['Base Color'].default_value = (*L(col), 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Transmission Weight'].default_value = glass
    if emit: I['Emission Color'].default_value = (*L(col), 1); I['Emission Strength'].default_value = emit
    if pic:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(pic), check_existing=True); g = N.new('ShaderNodeRGBToBW'); r = N.new('ShaderNodeMapRange'); r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .25, .35, 1.25; x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[6].default_value = (*L(col), 1)
        K.new(t.outputs[0], g.inputs[0]); K.new(g.outputs[0], r.inputs[0]); K.new(r.outputs[0], x.inputs[7]); K.new(x.outputs[2], I['Base Color'])
    if sole:      # trainers: a pale rubber sole up to 26 mm, higher at the heel
        g, z, a, k, y = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeMath'), N.new('ShaderNodeMath'), N.new('ShaderNodeMix'); K.new(g.outputs['Object'], z.inputs[0]); a.operation = 'MULTIPLY_ADD'; K.new(z.outputs[1], a.inputs[0]); a.inputs[1].default_value, a.inputs[2].default_value = .035, .026; k.operation = 'LESS_THAN'; K.new(z.outputs[2], k.inputs[0]); K.new(a.outputs[0], k.inputs[1]); y.data_type = 'RGBA'; K.new(k.outputs[0], y.inputs[0]); K.new(x.outputs[2], y.inputs[6]); y.inputs[7].default_value = (*L(sole), 1); K.new(y.outputs[2], I['Base Color'])
    return m
def put(me, at, m, turn=0, size=1., lean=0):
    ob = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(ob); ob.location = at; ob.rotation_euler = (0, lean, turn); ob.scale = size if isinstance(size, tuple) else (size,) * 3
    if not me.materials: me.materials.append(None)
    for i, s in enumerate(ob.material_slots): s.link = 'OBJECT'; s.material = m[i] if isinstance(m, tuple) else m
    return ob
def mesh(key, v, f, smooth=True, mats=None):
    me = MESH[key] = bpy.data.meshes.new(str(key)); me.from_pydata([tuple(map(float, q)) for q in v], [], f); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); return me
def block():
    """Unit box, foot at z 0, a little rounded."""
    if 'block' not in MESH: mesh('block', [(x, y, z) for z in (0, 1) for y in (-.5, .5) for x in (-.5, .5)], [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]], False)
    return MESH['block']
def box(x, y, z, w, d, h, m, lean=0, turn=0, bevel=.002): ob = put(block(), (x, y, z), m, turn, (w, d, h), lean); b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; return ob
def turned(key, prof, n=20):
    if key not in MESH: k = len(prof); mesh(key, [(r * math.cos(w), r * math.sin(w), z) for r, z in prof for w in np.arange(n) * math.tau / n], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)] + [list(range(n))[::-1], [(k - 1) * n + i for i in range(n)]])
    return MESH[key]
def model(name, keep, turn=0, base=True):
    """Part of a clothing model: keep(middle, low, high) picks its loose pieces; standing on z 0, centred, metres, toes or buttons to the viewer (-Y)."""
    key = (name, turn, keep.__name__)
    if key in MESH: return MESH[key]
    old = set(bpy.data.objects); bpy.ops.wm.obj_import(filepath=str(next((CLOTH / name).glob('*.obj')))); ob = (set(bpy.data.objects) - old).pop(); bpy.context.view_layer.update(); v = np.array([ob.matrix_world @ q.co for q in ob.data.vertices]) * .1; up = list(range(len(v)))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for e in ob.data.edges: up[root(e.vertices[0])] = root(e.vertices[1])
    R = np.array([root(i) for i in range(len(v))]); ok = {r: keep(v[R == r].mean(0), v[R == r].min(0), v[R == r].max(0)) for r in set(R)}; use = np.array([ok[r] for r in R]); assert use.any(), (name, [(v[R == r].min(0).round(2), v[R == r].max(0).round(2)) for r in ok]); c, s = math.cos(turn), math.sin(turn); lo, hi = v[use].min(0), v[use].max(0); v -= [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]; v = np.c_[v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, v[:, 2]]
    import bmesh; me = ob.data.copy(); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not use[q.index]], context='VERTS'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.clear(); me.materials.append(None); bpy.data.objects.remove(ob); print('MODEL', name, use.sum(), (hi - lo).round(2)); MESH[key] = me; return me
def leftshoe(c, lo, hi): return c[0] > 0 and hi[2] - lo[2] < .17
def top(c, lo, hi): return hi[2] > .33 and lo[2] > -.35      # the model stands with its middle near 0
def pic(name): return next((CLOTH / name).glob('*diffuse.png'))

def fold(x, y, z, w, d, h, col):
    """One folded garment: a soft slab with a round front."""
    if 'fold' not in MESH:
        n, k = 24, 15; v = []
        for j in range(k):
            for i in range(n): t = i * math.tau / n; e = max(0, 1 - abs(2 * j / (k - 1) - 1) ** 7) ** .4; c, s = math.cos(t), math.sin(t); v.append(((j / (k - 1) - .5), .5 * (.92 + .08 * e) * math.copysign(abs(c) ** .45, c), .5 + .5 * e * math.copysign(abs(s) ** .75, s) + .06 * math.sin(9 * j / k + 2 * t)))
        mesh('fold', v, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)] + [list(range(n)), [(k - 1) * n + i for i in range(n)][::-1]])
    return put(MESH['fold'], (x, y, z), mat(col, .9), 0, (w, d, h))
def shelf(kind, z, h, R):
    """Goods of one shelf; z its top, h the room up to the next."""
    c = R.choice; x = -W / 2 - .1; front = -DEEP + .15
    if kind in ('trainers', 'leather'):
        cols = ('e8e6e0', 'e8e6e0', '1e2024', '8d9096', '2c4478', 'b03a34', '4f8f86', 'd8a8a0', '1e2024', '6a86a8') if kind == 'trainers' else ('5a3018', '2a1a12', '17161a', '8a5a34', 'b08a5c', '4a1c1a', '2c3040', '6b6258')
        while x < W / 2 + .1:      # pairs: one from the side, one turned to the street
            g, n = c(cols), 'shoes06' if kind == 'trainers' else c(('shoes01', 'shoes03')); s = R.uniform(.92, 1.03); m = mat(g, .55 if kind == 'trainers' else .32, pic=pic(n), sole=(c(('ecebe6', 'ecebe6', 'd8d2c2', '1c1c1e')) if kind == 'trainers' else None)); me = model(n, leftshoe)
            if R.random() < .10: x += R.uniform(.25, .5); continue
            a = R.uniform(-.12, .12); put(me, (x + .12, front - .02, z), m, math.pi / 2 + a, s); R.random() < .6 and put(me, (x + .15, front + .11, z), m, math.pi / 2 + a + .1, s); x += R.uniform(.33, .40)
    elif kind == 'linen':
        cols = ('d8d2c6', '2a282c', 'b98f92', '5b6c84', '8a4a4a', 'c9b394', '7f8f84', 'e6e2da', '3a4256')
        if round(z / h) % 2:      # tops on hangers, face to the street
            box(0, front + .06, z + h - .075, W + .2, .02, .02, mat('9a9c9e', .3, 1))
            while x < W / 2 + .2:
                g = c(cols)
                if R.random() < .22: me = model(c(('female_casualsuit01', 'male_casualsuit04')), top); q = .44 / max(v.co.z for v in me.vertices); put(me, (x + .20, front - .02, z + h - .54), mat(g, .9), R.uniform(-.15, .15), (q, q * .5, q)); x += .44; continue      # one shown to the street
                for _ in range(R.randint(4, 11)):      # the others hang edge on, as on every rail
                    me = model(c(('female_casualsuit01', 'female_elegantsuit01', 'male_casualsuit04')), top); q = R.uniform(.40, .46) / max(v.co.z for v in me.vertices); put(me, (x, front + .06, z + h - .10 - q * max(v.co.z for v in me.vertices)), mat(g if R.random() < .7 else c(cols), .9), math.pi / 2 + R.uniform(-.22, .22), (q * .62, q * .34, q)); x += R.uniform(.038, .062)
                x += R.uniform(.06, .22)
        else:
            while x < W / 2 + .1:
                g, y = c(cols), z; w = R.uniform(.24, .30)
                for i in range(R.randint(2, 7)): t = R.uniform(.030, .046); fold(x + w / 2 + R.uniform(-.006, .006), front + .03, y, w * R.uniform(.96, 1.03), .26, t, g if R.random() < .7 else c(cols)); y += t * .95
                x += w + R.uniform(.03, .16)
    elif kind == 'books':
        while x < W / 2 + .1:
            if R.random() < .07: g = c(('7a2a26', 'd6cdb8', '2f4a5c', 'c9a44a', '3d4a3a')); w = R.uniform(.15, .21); box(x + w / 2, front - .02, z, w, .02, R.uniform(.22, .28), mat(g, .4), 0); box(x + w / 2, front - .032, z + .13, w * .7, .004, R.uniform(.02, .06), mat('e2dcc8')); x += w + .03; continue
            g, n, hh = c(('6e2422', '24364e', '2f4a38', 'cfc6b0', '1e1e22', '9a7a3a', 'b8b2a4', '4a2f45', 'c2b89e', '7b3a1e', '56606a', 'a84a2a')), R.randint(1, 6), R.uniform(.18, .27)
            for i in range(n):
                w, h1, d = R.uniform(.014, .042), hh * R.uniform(.93, 1.05), R.uniform(-.012, .02); le = R.uniform(.05, .16) if i == n - 1 and R.random() < .2 else 0; box(x + w / 2, front + .06 + d, z, w, .17, min(h1, h - .05), mat(g if R.random() < .5 else c(('d8d0bc', '2a2c34', '8a3a2c', '37506a', 'b49a62', '4c5a48')), .55), le); box(x + w / 2, front + .06 + d - .0862, z + h1 * R.uniform(.55, .75), w * .8, .001, h1 * R.uniform(.05, .16), mat(c(('d9c88e', 'e6e0d0', '20201f'))), bevel=0) if not le else None; x += w + .001 + le * h1
            x += .0 if R.random() < .8 else R.uniform(.05, .2)
    elif kind == 'bottles':
        P = dict(bordeaux=((.036, 0), (.037, .01), (.037, .19), (.030, .215), (.014, .235), (.013, .29), (.015, .292), (.015, .30)), burgundy=((.040, 0), (.041, .01), (.041, .15), (.030, .20), (.014, .245), (.013, .285), (.015, .288), (.015, .295)), short=((.045, 0), (.046, .01), (.046, .13), (.040, .155), (.016, .175), (.016, .205), (.020, .207), (.020, .235)))
        while x < W / 2 + .1:
            k = c(list(P)); g, la, ca = c(('1c2a18', '1c2a18', '3a1210', '2a1a0c', '8a7a4a', 'a8b0a0')), c(('d8cfb4', 'e4dfd2', 'c8b070', '22201e', '7a2a24')), c(('6a1c1c', '1c1c1e', 'a8843c', '2c3a2a')); r = P[k][1][0]
            for i in range(R.randint(2, 6)): y = front + R.uniform(-.006, .006); put(turned(k, P[k]), (x, y, z), mat(g, .08)); q = P[k][2][1]; put(turned(k + 'l', [(r + .0006, q * .25), (r + .0006, q * .85)]), (x, y, z), mat(la, .7)); put(turned(k + 'c', [(.0162 if k != 'short' else .021, P[k][-1][1] - .05), (.0162 if k != 'short' else .021, P[k][-1][1] + .001)]), (x, y, z), mat(ca, .4)); x += 2 * r + R.uniform(.004, .016)
            x += R.uniform(.01, .10)
    elif kind == 'optics':
        while x < W / 2 + .1:
            if R.random() < .08: x += .2; continue
            g = c(('17171a', '3a2414', '5a3a20', '2a3044', '6a6c70', '7a2c2c', 'b09a6a')); lens = mat(c(('2a2c2e', '3a3024', 'c8d0d2', 'c8d0d2', 'c8d0d2')), .05); s = R.uniform(.95, 1.1); y, zz = front, z + .055; m = mat(g, .25)
            for e in (-1, 1): put(rim(), (x + e * .034 * s, y, zz), m, 0, (s, 1, s * R.uniform(.80, 1.0))); put(turned('lens', [(.0245, 0), (.0245, .001)]), (x + e * .034 * s, y + .001, zz), lens, 0, (s, s, 1)).rotation_euler = (math.pi / 2, 0, 0); box(x + e * .062 * s, y + .06, zz + .004, .003, .12, .005, m, bevel=0)
            box(x, y, zz + .004, .018, .004, .004, m, bevel=0); box(x, y + .05, z, .07, .05, .03, mat('e4e4e0', .3)); x += R.uniform(.19, .24)
        for q in np.arange(-1.6, 1.7, .8): R.random() < .5 and box(q, front + .1, z, .16, .02, .19, mat(c(('9ab0b8', 'c8c0b0', '5a6a74')), .3))
    elif kind == 'cakes':
        P = dict(tart=((.030, 0), (.040, .022), (.036, .026), (.034, .021), (.02, .024)), roll=((.030, 0), (.044, .012), (.042, .030), (.024, .042), (.004, .045)), ball=((.018, 0), (.034, .012), (.037, .030), (.026, .050), (.004, .060)), loaf=((.05, 0), (.075, .03), (.070, .06), (.04, .085), (.005, .09)))
        while x < W / 2 + .1:
            k = c(list(P)); w = R.uniform(.34, .52); box(x + w / 2, front + .02, z, w, .26, .014, mat(c(('c9c9c6', '3a2a1e', 'e0ddd4')), .3, 0)); r = P[k][1][0]; g = dict(tart='c98a34', roll='9a5a22', ball=c(('8a4a1c', 'e6dcc4', '3a1e12')), loaf='a4672c')[k]
            for lay in range(1 if k == 'tart' else 2):
                for yy in np.arange(front - .08, front + .12, 2.05 * r):
                    for xx in np.arange(x + r + .01 + lay * r, x + w - r - lay * r, 2.05 * r): put(turned(k, P[k]), (xx + R.uniform(-.003, .003), yy, z + .014 + lay * P[k][-1][1] * .72), mat(g, .5), R.uniform(0, 6), R.uniform(.92, 1.05)); k == 'tart' and lay == 0 and put(turned('custard', [(.033, .021), (.018, .0235), (.002, .024)]), (xx, yy, z + .015), mat(c(('e0a838', 'd89428', '7a3a10')), .25))
            box(x + w * .5, front - .125, z + .004, .07, .002, .045, mat('ece8dc')); x += w + R.uniform(.05, .22)
    elif kind == 'perfume':
        while x < W / 2 + .1:
            g, g2 = c(('d8c8bc', '2a2a30', 'b98a90', '6f8f8a', 'c8b06a', 'e4e0d8', '6a2434', '8aa0b0')), c(('c8b06a', 'e4e0d8', '2a2a30')); w, hh = R.uniform(.055, .10), R.uniform(.10, .19)
            for i in range(R.randint(1, 4)): box(x + w / 2, front + R.uniform(0, .01), z, w, .05, hh, mat(g, .35)); box(x + w / 2, front - .026, z + hh * .45, w * .6, .001, hh * .16, mat(g2, .3), bevel=0); x += w + R.uniform(.004, .012)
            if R.random() < .8: x += .035; q = R.uniform(.8, 1.1); box(x, front - .03, z, .055 * q, .03, .075 * q, mat(c(('d8a878', 'c8d4d8', 'd8b0b4', 'c8b878')), .05)); put(turned('cap', [(.012, 0), (.012, .028)]), (x, front - .03, z + .076 * q), mat(c(('b8964a', '1a1a1c', 'c8c8ca')), .25, 1)); x += .05
            x += R.uniform(.01, .09)
    elif kind == 'hosiery':
        i = round(z / h)
        while x < W / 2 + .1:
            g = c(('1c1c20', '1c1c20', '6a2434', '3a4256', '8a7a6c', 'c9b394', '5a6a60', 'b98f92')); lab = c(('ece8e0', 'ece8e0', 'd8c8b8')); w = R.uniform(.115, .135)
            if i in (0, 3):      # folded socks and jumpers, in low piles
                y = z; w = R.uniform(.12, .20)
                for _ in range(R.randint(2, 5)): t = R.uniform(.028, .040); fold(x + w / 2, front + .02, y, w, .18, t, g if R.random() < .6 else c(('1c1c20', 'd8d2c6', '6a2434', '7f8f84', '3a4256'))); y += t * .95
                x += w + R.uniform(.02, .10); continue
            for _ in range(R.randint(2, 6)):      # flat packs side by side: the leg shows in a slim window over a pale label
                hh = R.uniform(.215, .225); d = R.uniform(0, .015); tilt = R.uniform(-.02, .02); box(x + w / 2, front + d, z + .02, w, .018, hh, mat(lab, .35), tilt); box(x + w / 2, front + d - .0095, z + .02 + hh * .34, w * .84, .001, hh * .60, mat(g, .5), tilt, bevel=0); box(x + w * .5, front + d - .0100, z + .02 + hh * .10, w * .55, .001, hh * .05, mat(g, .5), tilt, bevel=0); box(x + w / 2, front + d + .02, z + .02 + hh, .012, .06, .006, mat('9a9c9e', .3, 1), bevel=0); x += w + R.uniform(.008, .02)
            x += R.uniform(.02, .12)
def rim():
    if 'rim' not in MESH: n, k = 28, 6; mesh('rim', [((.026 + .0028 * math.cos(b)) * math.cos(a), .0028 * math.sin(b), (.026 + .0028 * math.cos(b)) * math.sin(a)) for a in np.arange(n) * math.tau / n for b in np.arange(k) * math.tau / k], [[i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k] for i in range(n) for j in range(k)])
    return MESH['rim']
def scene(kind):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    R = random.Random(kind); n = ROWS[kind]; h = HT / n; back, rough = BACK[kind]; b = mat(back, rough); warm = (1, .80, .58) if kind in WARM else (1, .95, .88); box(0, .02, -.1, W + 1, .03, HT + .2, b); s = bpy.context.scene
    for i in range(n + 1):
        box(0, -DEEP / 2, i * h - .022, W + 1, DEEP, .022, mat(back if kind != 'trainers' else '3a3e44', rough))
        if i: l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = W, .02, 9 * (1 if kind != 'leather' else .8), warm; o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = (0, -DEEP + .03, i * h - .03); o.rotation_euler = (.5, 0, 0)
        if i < n: shelf(kind, i * h, h, R)
    l = bpy.data.lights.new('room', 'AREA'); l.size, l.energy, l.color = 2.5, 60, warm; o = bpy.data.objects.new('room', l); s.collection.objects.link(o); o.location = (0, -2.6, 3.0); o.rotation_euler = (Vector((0, 0, 1)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; d = 4.2; eye = 1.35; o.location = (0, -DEEP - d, eye); o.rotation_euler = (math.pi / 2, 0, 0); c.sensor_width = 36; c.lens = 36 * d / W; c.shift_y = (HT / 2 - eye) / W      # the front edge of the shelves fills the picture exactly
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = SMP; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1024, 512; s.render.pixel_aspect_y = 1.2; s.view_settings.view_transform = 'Standard'; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[1].default_value = .05
P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'METAL'; P.get_devices(); [setattr(x, 'use', True) for x in P.devices]; s.cycles.device = 'GPU'
TMP.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
for kind in arg('--only', ','.join(ROWS)).split(','): scene(kind); s.render.filepath = str(TMP / f'{kind}.png'); bpy.ops.render.render(write_still=True); print('WALL', kind, len(bpy.data.objects), flush=True)
S = np.zeros((2560, 2048, 3), np.float32)
for k, (x, y) in SHELF.items():
    if not (TMP / f'{k}.png').exists(): print('missing', k); continue
    im = bpy.data.images.load(str(TMP / f'{k}.png')); im.colorspace_settings.name = 'Non-Color'; a = np.empty(1024 * 512 * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(512, 1024, 4)[..., :3] ** 2.2; g = MEAN[k] / a.mean()
    a = a * g; a = a / (1 + .25 * np.maximum(a - .6, 0)); print('GAIN', k, round(float(g), 2)); S[y:y + 512, x:x + 1024] = np.clip(a, 0, 1) ** (1 / 2.2)
for name, q in (('cards_c', S[:1024]), ('cards2_c', S[1024:2048]), ('cards3_c', S[2048:, :1024])):
    im = bpy.data.images.new(name, q.shape[1], q.shape[0]); im.pixels.foreach_set(np.concatenate([q, np.ones((*q.shape[:2], 1), np.float32)], 2).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(OUT / f'{name}.webp'), quality=84); print('SAVED', name)
