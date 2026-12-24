# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the hand-built houses lambertini.py, no65.py and no102.py share: one frame per house, materials, windows, cast-iron railings, mouldings, export with checks, pictures.
Frame of every house: o metres out from the house line, y to the right seen from the avenue, z up (true height). Colours are written as the share of light the finished surface gives back; the mean of each picture is taken out in tones().
Options after --: --far (only the light version), --shot front,photo (pictures of the exported file, shots/<name>-<nn>-<view>.jpg), --glb (only pictures), --round 1, --res 1280, --seconds 14, --ev 0."""
import math, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / 'parts/carmo'), str(ROOT / 'parts/buildings'), str(HERE)]
from kit import FAR, L, Mesh, box, tube, lathe, ball, pane, slab, sweep, ccw          # noqa: F401
import mesh as K, mats, map as M
TEX = HERE / 'tex'; ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = lambda k, d=None: ARG[ARG.index(k) + 1] if k in ARG else d
RND = np.random.default_rng(1902); ONE = (1, 1, 1); PI = math.pi; H = {}
STONE, IRON, WOOD, WHITE, DARK, BRASS = (.60, .575, .52), (.022, .025, .024), (.075, .030, .018), (.72, .72, .69), (.012, .012, .013), (.42, .30, .10)
mul = lambda t, k: tuple(x * k for x in t)

# ---- where the house stands
def start(name, side, s, u):
    """The left end of the front is at s, the house line at u (metres from the middle of the avenue, both sides positive)."""
    e = 1 if side == 'east' else -1; x, y = M.xy(s, e * u); H.update(name=name, e=e, s=s, u=u, place=Matrix(((-e * M.R[0], -e * M.A[0], 0, float(x)), (-e * M.R[1], -e * M.A[1], 0, float(y)), (0, 0, 1, 0), (0, 0, 0, 1)))); z = np.load(HERE / 'cache/height.npz'); H['z'], H['c'] = z['z'], z['corner']
    assert (P(2, 5, 0).xy - Vector(M.xy(s - e * 5, e * (u - 2)))).length < 1e-3 and H['place'].determinant() > .999, 'the frame does not lie on the map'
def P(o, y, z): return H['place'] @ Vector((o, y, z))
def pav(y, o=1.): c = H['c']; return float(H['z'][int((H['s'] - H['e'] * y - c[0]) / c[2]), int((H['e'] * (H['u'] - o) - c[1]) / c[2])]) + .12

# ---- materials
MEAN = dict(plain=(.84,) * 3, stone=(.84,) * 3, rough=(.84,) * 3); SIZE = dict(plain=2., stone=2., rough=1.6); FARTINT = dict(glass=(.035, .038, .042), mosaic=(.42, .30, .13))
def cutout(m, soft):
    nt = m.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); a = nt.nodes['Principled BSDF'].inputs['Alpha']; t.image.alpha_mode = 'CHANNEL_PACKED'
    if soft: nt.links.new(t.outputs['Alpha'], a); m.surface_render_method = 'BLENDED'
    else: g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .42; nt.links.new(t.outputs['Alpha'], g.inputs[0]); nt.links.new(g.outputs[0], a); m.use_backface_culling = False
def materials(also=()):
    p = H['name'][:2] + H['name'][-2:] + '_'; o = {}
    def m(n, **k): o[n] = mats._material(p + n, **k); o[n].use_backface_culling = True; return o[n]
    m('bulb', col=(.95, .90, .80), rough=.4, emit=(1, .82, .58, 1.))
    if FAR: m('wall', rough=.75, tint=True); return o
    m('plain', img='houses_plain', rough=.85, tint=True, tex=TEX); m('stone', img='houses_stone', rough=.75, tint=True, tex=TEX); m('paint', rough=.42, tint=True); m('matt', rough=.85, tint=True); m('metal', rough=.3, metal=1, tint=True); m('glass', img='interiors', rough=.05, ior=1.5, tint=True)
    cutout(m('lace', img='houses_rail', rough=.5, tex=TEX), False); cutout(m('runs_decal', img='tivoli_runs', rough=.95, tex=TEX), True)
    if 'rough' in also: m('rough', img='houses_rough', rough=.9, tint=True, tex=TEX)
    if 'mosaic' in also: m('mosaic', img='houses_mosaic', rough=.35, tex=TEX)
    return o
def autouv(mat):
    s = SIZE.get(mat, 1.)
    def f(c, n): u = np.where(np.abs(n[:, 0]) >= np.abs(n[:, 1]), c[:, 1], c[:, 0]); return np.where((np.abs(n[:, 2]) > .93)[:, None], c[:, [1, 0]], np.c_[u, c[:, 2]]) / s
    return f
def tones(m):
    """Near: the mean of the picture is taken out of the colour. Far: one plain material, glass and mosaic get their mean."""
    k = {i: a for f, a in zip(m.f, m.m) for i in f}
    m.t = [tuple(min(1, c * (d if FAR else 1 / d)) for c, d in zip(t, (FARTINT if FAR else MEAN).get(k.get(i), ONE))) for i, t in enumerate(m.t)]
    if FAR: m.m = ['bulb' if a == 'bulb' else 'wall' for a in m.m]; m.uv = {}
    m.uv.update({i: [(0, 0)] * len(f) for i, (f, a) in enumerate(zip(m.f, m.m)) if a in ('paint', 'matt', 'metal', 'bulb') or FAR})

# ---- small vocabulary
def bar(m, o0, o1, y0, y1, z0, z1, mat='stone', tint=STONE, back=False, b=0.): return box(m, o0, o1, y0, y1, z0, z1, mat, 0 if FAR else b, back, tint)
def face(m, o, y0, y1, z0, z1, mat='stone', tint=STONE, uv=None): return m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat, tint=tint, uv=uv)
def on(m, a, b, draw):
    """Draws a wall seen from outside along the plan line a to b (left to right); draw(mesh, length)."""
    a, b = np.array(a, float), np.array(b, float); n = float(np.hypot(*(b - a))); d = (b - a) / n; t = Mesh(); draw(t, n); t.v = [(a[0] + d[0] * y + d[1] * o, a[1] + d[1] * y - d[0] * o, z) for o, y, z in t.v]; m.join(t); return m
def plate(m, p, z, mat='stone', tint=STONE, down=False):
    """Level face; z: one height or one for each corner."""
    z = np.broadcast_to(z, len(p)); f = []
    for a, b, c in tessellate_polygon([[Vector((*q, 0)) for q in p]]):
        s = (p[b][0] - p[a][0]) * (p[c][1] - p[a][1]) - (p[b][1] - p[a][1]) * (p[c][0] - p[a][0])
        if abs(s) > 1e-9: f.append([a, b, c] if (s > 0) != down else [a, c, b])
    return m.add([(*q, float(h)) for q, h in zip(p, z)], f, mat, tint=tint)
def rect(c, w, z0, z1): return [(c + w / 2, z0), (c + w / 2, z1), (c - w / 2, z1), (c - w / 2, z0)]
def bow(c, w, z0, zs, n=None): n = n or L(16, 5); return [(c + w / 2, z0)] * (z0 < zs) + [(c + w / 2 * math.cos(a), zs + w / 2 * math.sin(a)) for a in np.linspace(0, PI, n + 1)] + [(c - w / 2, z0)] * (z0 < zs)
def segment(c, w, z0, zs, rise, n=None): n = n or L(8, 3); r = ((w / 2) ** 2 + rise ** 2) / 2 / rise; k = math.asin(w / 2 / r); return [(c + w / 2, z0)] + [(c + r * math.sin(a), zs + rise - r + r * math.cos(a)) for a in np.linspace(k, -k, n + 1)] + [(c - w / 2, z0)]
def hole(m, line, o0, o1, mat='stone', tint=STONE, foot=True):
    """Inner faces of an opening from depth o0 (outside) to o1."""
    n = len(line); m.add([(o0, *p) for p in line] + [(o1, *p) for p in line], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n - (not foot))], mat, tint=[tint] * n + [mul(tint, .72)] * n)
def ring(m, inner, outer, o0, o1, mat='stone', tint=STONE): return slab(m, outer, [inner], o0, o1, mat, tint, back=False)
def border(m, line, o, w, t, tint, mat='paint'):
    """Frame of width w along the inside of an outline."""
    if not FAR: line = ccw(line); q = [tuple(p) for p in K.inset(line, w)]; slab(m, line, [q], o, o + t, mat, tint, back=False)
def glass(m, line, o, cell=None, k=1.):
    """Dark pane with a room or curtain behind it: one of the 4 x 4 pictures of interiors_c."""
    y, z = np.array(line).T; i, j = cell or (int(RND.integers(4)), int(RND.integers(4))); n = len(m.v); f = len(m.f); pane(m, line, [], o, 'glass', (k,) * 3)
    U = [((i + .03 + .94 * (a - y.min()) / np.ptp(y)) / 4, (j + .03 + .94 * (b - z.min()) / np.ptp(z)) / 4) for a, b in line]
    for q in range(f, len(m.f)): m.uv[q] = [U[v - n] for v in m.f[q]]
def leaves(m, c, w, z0, z1, o, tint, rows=(), edge=.055, mid=.09, foot=.14, t=.045, mat='paint'):
    """Pair of casements: rails, stiles, glazing bars at the heights rows (share of the height)."""
    if FAR: return
    a, b = c - w / 2, c + w / 2; [bar(m, o, o + t, *q, z0, z1, mat, tint) for q in ((a, a + edge), (b - edge, b))]; bar(m, o, o + t + .015, c - mid / 2, c + mid / 2, z0, z1, mat, tint)
    for p, q in ((a + edge, c - mid / 2), (c + mid / 2, b - edge)): bar(m, o, o + t * .9, p, q, z0, z0 + foot, mat, tint); bar(m, o, o + t * .9, p, q, z1 - edge, z1, mat, tint); [bar(m, o, o + t * .7, p, q, z0 + (z1 - z0) * r - .014, z0 + (z1 - z0) * r + .014, mat, tint) for r in rows]
def moulding(m, path, prof, mat='stone', tint=STONE, caps=True):
    """Profile [(out, z) ...] from bottom to top along a plan line (o, y), left to right seen from outside, mitred at corners."""
    p = np.array(path, float); d = np.diff(p, axis=0); d /= np.hypot(*d.T)[:, None]; e = np.c_[d[:, 1], -d[:, 0]]; q = [e[0]] + [(a + b) / (1 + a @ b) for a, b in zip(e, e[1:])] + [e[-1]]; k = len(prof)
    m.add([(*(a + b * r), z) for a, b in zip(p, q) for r, z in prof], [[j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1] for j in range(len(p) - 1) for i in range(k - 1)], mat, False, tint)
    if caps: [m.add([(*(a + b * r), z) for r, z in prof], [list(range(k))[::s]], mat, False, tint) for a, b, s in ((p[0], q[0], 1), (p[-1], q[-1], -1))]
def railing(m, path, z0, h, row, behind=STONE, knobs=()):
    """Cast iron along a plan line (o, y): picture row 0 (no. 65) or 1 (no. 102), handrail, corner posts with buds."""
    p = np.array(path, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = len(p); f = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]; v = [(*q, z) for z in (z0, z0 + h) for q in p]
    if FAR: m.add(v, f, 'paint', tint=tuple(.45 * a + .55 * b * .8 for a, b in zip(IRON, behind))); return
    b = .5 if row == 0 else 0; m.add(v, f, 'lace', tint=ONE, uv=[(a / 1.8, b + .004 + k * .492) for k in (0, 1) for a in s]);
    tube(m, [(*q, z0 + h + .012) for q in p], .021, 'paint', 6, tint=IRON); tube(m, [(*q, z0 + .015) for q in p], .014, 'paint', 4, tint=IRON)
    for q in knobs: tube(m, [(*q, z0 - .06), (*q, z0 + h + .02)], .016, 'paint', 6, tint=IRON); lathe(m, [(.016, 0), (.030, .02), (.018, .045), (.034, .085), (.022, .135), (.002, .175)], (*q, z0 + h + .02), 'paint', 8, IRON)
def console(m, y, w, z0, z1, o0, o1, tint=STONE, leaf=True):
    """Scrolled bracket under a balcony or cornice."""
    h, d = z1 - z0, o1 - o0; c = [(0, 0), (.16, .02), (.30, .12), (.34, .26), (.40, .42), (.58, .55), (.86, .64), (.98, .76), (1, .90), (1, 1)] if not FAR else [(0, 0), (.33, .2), (1, .7), (1, 1)]
    p = [(o0 + a * d, z0 + b * h) for a, b in c] + [(o0, z1)]; k = len(p); v = [(o, q, z) for q in (y - w / 2, y + w / 2) for o, z in p]; m.add(v, [[i, k + i, k + (i + 1) % k, (i + 1) % k] for i in range(k - 1)], 'stone', False, tint); m.add(v[:k], [list(range(k))], 'stone', tint=mul(tint, .9)); m.add(v[k:], [list(range(k))[::-1]], 'stone', tint=mul(tint, .9))
    if leaf and not FAR: q = [(o0 + a * d + .012, z0 + b * h) for a, b in c[1:-1]]; [tube(m, [(o, y + s * w * .32 * (1 - .4 * i / len(q)), z) for i, (o, z) in enumerate(q[::-1])], [w * .14 * (1 - .06 * i) for i in range(len(q))], 'stone', 5, tint=tint) for s in (-1, 0, 1)]
def joints(m, o, y0, y1, zs, gaps=(), tint=STONE, w=.012, course=0.):
    """Dark joints at the heights zs, left out inside gaps (y0, y1, z0, z1); course: upright joints this far apart."""
    if FAR: return
    t = mul(tint, .45)
    for i, z in enumerate(zs):
        c = sorted(g[:2] for g in gaps if g[2] < z < g[3]); a = y0
        for p, q in [*c, (y1, y1)]:
            if p - a > .04: face(m, o + .002, a, p, z - w / 2, z + w / 2, 'stone', t)
            a = max(a, q)
        if course and i + 1 < len(zs):
            for y in np.arange(y0 + course * (.5 if i % 2 else 1.), y1 - .15, course):
                if not any(g[0] - .05 < y < g[1] + .05 and g[2] < zs[i + 1] and g[3] > z for g in gaps): face(m, o + .002, y - w / 2.4, y + w / 2.4, z, zs[i + 1], 'stone', t)
def ashlar(m, o, y0, y1, z0, z1, h=.55, tint=STONE, back=0., mat='stone'):
    """Pier of stone courses, every course its own tone; its sides reach back to depth back."""
    n = L(max(1, round((z1 - z0) / h)), 1); z = np.linspace(z0, z1, n + 1)
    for a, b in zip(z, z[1:]): k = mul(tint, 1 + (0 if FAR else RND.uniform(-.06, .06))); m.add([(back, y0, a), (o, y0, a), (o, y1, a), (back, y1, a), (back, y0, b), (o, y0, b), (o, y1, b), (back, y1, b)], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]], mat, tint=k)
    joints(m, o, y0, y1, z[1:-1], (), tint)
def lettering(m, s, y, z, wide, o, font='Arial.ttf', tint=WHITE, space=1., mat='paint'):
    """Flat letters, wide metres long, middle at y, baseline z (set small and stretched: far fewer triangles)."""
    if FAR: return
    t = Mesh(); K.text(t, s, 0, 0, .06, 0, mat, font, 0, 2, 'CENTER', space, tint); q = np.array(t.v); k = wide / np.ptp(q[:, 1]); c = (q[:, 1].min() + q[:, 1].max()) / 2; t.v = [(o, y + (b - c) * k, z + a * k) for _, b, a in t.v]; m.join(t)
def runs(m, o, y0, y1, z, h):
    """Dirt washed down under a ledge."""
    n = max(1, round((y1 - y0) / 1.3)); w = (y1 - y0) / n
    for i in range(n): k = RND.integers(8); e = ((k + .03) / 8, (k + .97) / 8)[::RND.choice((-1, 1))]; a = y0 + i * w; t = h * RND.uniform(.6, 1.1); face(m, o, a, a + w, z - t, z, 'runs_decal', ONE, [(e[0], 0), (e[1], 0), (e[1], 1), (e[0], 1)])

# ---- building and export
MADE = []
def build(parts, far, brands, also=(), eyes=(), look=(0, 10, 10, 30), limit=(150000, 7e6)):
    """parts, far, brands: {object name: [functions that draw into a mesh]}; eyes: points (o, y, z) from which no back of a face may show inside look = (y0, y1, z0, z1)."""
    if '--glb' not in ARG:
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        n = H['name']; top = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(top); MA = materials(also)
        def piece(name, fns, lm=True):
            m = Mesh(); [f(m) for f in fns]
            if not m.f: return
            tones(m); ob = K.build(m, name, top, MA, autouv, lightmap=False); lm and not FAR and K.unwrap(ob); me = ob.data; me.transform(H['place']); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(28)); me.update(); MADE.append(ob)
        for k, f in (far if FAR else parts).items(): piece(f'{n}_{k}', f, 'runs' not in k)
        for k, f in brands.items(): piece(f'brand_{n}_{k}', f)
        bpy.context.view_layer.update(); tri = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in MADE}; t = sum(tri.values()); nm = {s.material.name for o in MADE for s in o.material_slots}; print('TRIS', t, tri); print('MATERIALS', len(nm), sorted(nm))
        back = seen(eyes, look); f = HERE / f'{n}{"_far" if FAR else ""}.glb'; assert all(max(i.size) & (max(i.size) - 1) == 0 for i in bpy.data.images if i.size[0]), 'picture size'; assert FAR or all('lightmap' in o.data.uv_layers for o in MADE if 'runs' not in o.name), 'no lightmap layer'
        FAR or bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'{n}.blend'), compress=True)
        bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); from tivoli import pack; pack(f); size = f.stat().st_size; print('GLB', f.name, round(size / 1e6, 3), 'MB')
        assert t <= (2500 if FAR else limit[0]), 'too heavy'; assert len(nm) <= 12, 'too many materials'; assert size <= (250e3 if FAR else limit[1]), 'file too big'; assert back < .004, 'faces seen from behind'
def seen(eyes, look):
    from mathutils.bvhtree import BVHTree
    B = [(o.name, BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())) for o in MADE if 'runs' not in o.name]; lace = {o.name: {i for i, s in enumerate(o.material_slots) if 'lace' in s.material.name} for o in MADE}; me = {o.name: o.data for o in MADE}; bad = {}; n = 0; I = H['place'].inverted(); y0, y1, z0, z1 = look
    for eye in eyes:
        e = P(*eye)
        for y in np.arange(y0, y1, .23):
            for z in np.arange(z0, z1, .29):
                d = (P(0., y, z) - e).normalized(); h = [(q[3], q[1].dot(d), k, q[0]) for k, t in B for q in [t.ray_cast(e, d)] if q[0] and me[k].polygons[q[2]].material_index not in lace[k]]
                if not h: continue
                n += 1; a = min(h, key=lambda q: q[0])
                if a[1] > 1e-4: bad.setdefault(a[2], []).append((eye, tuple(round(c, 2) for c in I @ a[3])))
    print('SEEN FROM BEHIND', sum(map(len, bad.values())), 'of', n); [print('  ', k, len(v), v[:: max(1, len(v) // 8)][:8]) for k, v in bad.items()]; return sum(map(len, bad.values())) / max(n, 1)

# ---- pictures: the light, sky and view settings of tools/render.py
def shots(names, cams, photos, blocks):
    """cams: name: (eye, target, lens); photos: name: solved camera (o, y, z, yaw, pitch, roll, focal, width, height); blocks: plain neighbours (o0, o1, y0, y1, z0, z1, colour)."""
    import json
    s = bpy.context.scene; W = int(opt('--res', 1280)); LY = json.loads((ROOT / 'layout.json').read_text()); n = H['name']; order = [*cams, *photos]
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; bpy.ops.import_scene.gltf(filepath=str(HERE / f'{n}{"_far" if FAR else ""}.glb'))
    def plain(q, col): m = bpy.data.materials.new(q); m.use_nodes = True; i = m.node_tree.nodes['Principled BSDF'].inputs; i['Base Color'].default_value = (*col, 1); i['Roughness'].default_value = .9; return m
    def mesh(q, v, f, col): me = bpy.data.meshes.new(q); me.from_pydata([tuple(a) for a in v], [], f); me.materials.append(plain(q, col)); s.collection.objects.link(bpy.data.objects.new(q, me))
    def ground(q, inside, dz, col): Y, O = np.arange(-50, 60, 1.), np.arange(-9.5, 84., 1.); k = len(O); mesh(q, [P(b, a, pav(a, max(b, 1.)) - .12 + dz) for a in Y for b in O], [[i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j] for i in range(len(Y) - 1) for j in range(k - 1) if inside(O[j])], col)
    ground('road', lambda b: b >= 5.5, 0, (.075, .075, .078)); ground('pavement', lambda b: b < 5.5, .12, (.36, .345, .31))
    for o0, o1, y0, y1, z0, z1, col in [*blocks, (84, 110, -60, 70, 5, 30, (.5, .46, .38))]: mesh('b', [P(a, b, q) for q in (z0, z1) for a, b in ((o0, y0), (o1, y0), (o1, y1), (o0, y1))], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], col)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(LY['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06
    grey = nt.nodes.new('ShaderNodeRGBToBW'); mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], grey.inputs[0]); nt.links.new(sky.outputs[0], mix.inputs[6]); nt.links.new(grey.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], bg.inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); print('sun on the front', round(d.dot((P(1, 0, 0) - P(0, 0, 0)).normalized()), 2))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 1000; cam.data.sensor_width = 36
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for q in pr.devices: q.use = q.type == 'METAL'
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 128; s.cycles.time_limit = float(opt('--seconds', 14)); s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 64; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20; v.exposure = -.05 + float(opt('--ev', 0))
    for q in names:
        r.resolution_x = W; r.resolution_y = round(W * 2 / 3)
        if q in photos:
            oc, yc, zc, yaw, pit, rol, f, w0, h0 = photos[q]; fw = Vector((-math.cos(yaw) * math.cos(pit), math.sin(yaw) * math.cos(pit), math.sin(pit))); rt = Vector((math.sin(yaw), math.cos(yaw), 0)); up = rt.cross(fw); a, b = math.cos(rol), math.sin(rol)
            mt = Matrix((a * rt + b * up, a * up - b * rt, -fw)).transposed().to_4x4(); mt.translation = (oc, yc, zc); cam.matrix_world = H['place'] @ mt; cam.data.lens = f / max(w0, h0) * 36; r.resolution_y = round(W * h0 / w0)
        else: a, b, mm = cams[q]; cam.location = P(*a); cam.rotation_euler = (P(*b) - P(*a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm
        no = 10 * int(opt('--round', 1)) + order.index(q) + 1; r.filepath = str(HERE / f'shots/{n}-{no}-{q}{"-far" if FAR else ""}.jpg'); bpy.ops.render.render(write_still=True); print('SHOT', r.filepath, flush=True)
def run(file, parts, far, brands, cams, photos, blocks, **k):
    build(parts, far, brands, **k)
    if opt('--shot'): shots(opt('--shot').split(','), cams, photos, blocks)
    if not FAR and '--glb' not in ARG: import subprocess; sys.exit(subprocess.call([bpy.app.binary_path, '-b', '--factory-startup', '-P', file, '--', '--far', *(['--shot', 'front', '--round', opt('--round', '1'), '--seconds', '8', '--ev', opt('--ev', '0')] if opt('--shot') else [])]))
