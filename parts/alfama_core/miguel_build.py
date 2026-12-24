# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds the church São Miguel: miguel.glb, miguel_far.glb, data/miguel.json, cache/miguel.blend, and checks triangles, wall feet and steps. Shapes: miguel.py.
uv run -q --with numpy --with pillow python parts/alfama_core/miguel_build.py --paint      once: the two tile pictures -> cache/miguel_azulejo_c.webp
/usr/bin/lockf -k parts/alfama/cache/.blender.lock python3 tools/slot.py blender -b --factory-startup -P parts/alfama_core/miguel_build.py -- [--shots front,side,corner,portal,steps,top,far] [--no-build]
python3 parts/alfama_core/miguel_build.py --pack      last: smaller number formats, size check"""
import json, math, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; PIC = HERE / 'cache/miguel_azulejo_c.webp'
if '--pack' in sys.argv:
    for n, big in (('miguel', 6), ('miguel_far', .3)):
        f, a, b = HERE / f'{n}.glb', HERE / f'cache/{n}.a.glb', HERE / f'cache/{n}.b.glb'; tool = str(ROOT / 'node_modules/.bin/gltf-transform')
        if b'KHR_mesh_quantization' not in f.read_bytes()[:400000]:
            for c in (['weld', f, a], ['quantize', a, b, '--quantize-position', '16', '--quantize-normal', '8', '--quantize-texcoord', '14']): subprocess.run([tool, *map(str, c)], check=True, capture_output=True)
            b.replace(f); a.unlink()
        mb = f.stat().st_size / 1e6; print(f.name, round(mb, 2), 'MB', 'OK' if mb <= big else 'OVER BUDGET')
    sys.exit()
import numpy as np
if '--paint' in sys.argv:                                       # left: ochre rococo frame round a blue scene; right: yellow light between blue angels. Own drawing after photo 12, nothing copied
    from PIL import Image, ImageDraw, ImageFilter
    r = np.random.default_rng(5); im = Image.new('RGB', (1024, 1024), (186, 140, 84)); d = ImageDraw.Draw(im)
    def curl(x, y, s, c, w, flip): a = np.linspace(0, 9, 40); q = s * (1 - a / 10.5); d.line([(x + flip * u * math.cos(t), y + u * math.sin(t)) for u, t in zip(q, a)], fill=c, width=w)
    OCH, BLU = ((214, 176, 112), (120, 74, 58), (238, 222, 186), (150, 96, 50), (104, 66, 74)), ((62, 98, 156), (108, 142, 190), (212, 222, 232), (40, 70, 128), (160, 184, 214))
    for i in range(260): x, y, s, c = r.uniform(0, 256), r.uniform(0, 1024), r.uniform(12, 46), OCH[r.integers(5)]; w = int(r.integers(3, 9)); curl(x, y, s, c, w, 1); curl(512 - x, y, s, c, w, -1)
    def blue(box, n):
        t = Image.new('RGB', (1024, 1024), (138, 166, 204)); e = ImageDraw.Draw(t); x0, y0, x1, y1 = box; cx, w, h = (x0 + x1) / 2, x1 - x0, y1 - y0
        for i in range(n):
            x, y = r.uniform(0, w / 2), r.uniform(y0, y1); s = r.uniform(.03, .11) * w; c = BLU[r.integers(5)]
            for q in (cx - x, cx + x): e.ellipse((q - s, y - s * .6, q + s, y + s * .6), fill=c)
        for sx in (-1, 1):                                      # two kneeling robes under a brighter figure on clouds
            for k in range(9): g = cx + sx * w * (.12 + .03 * k); e.line([(cx + sx * w * .20, y0 + h * .52), (g, y0 + h * .90)], fill=BLU[(2, 0, 4, 3)[k % 4]], width=9)
            e.ellipse((cx + sx * w * .2 - 13, y0 + h * .45, cx + sx * w * .2 + 13, y0 + h * .53), fill=BLU[2])
        for k in range(8): e.line([(cx, y0 + h * .16), (cx + (k - 3.5) * w * .035, y0 + h * .42)], fill=BLU[(2, 4, 0)[k % 3]], width=8)
        e.ellipse((cx - 14, y0 + h * .09, cx + 14, y0 + h * .17), fill=BLU[2]); return t
    m = Image.new('L', (1024, 1024), 0); ImageDraw.Draw(m).polygon([(256 + 165 * math.cos(a) * (1 + .06 * math.cos(3 * a)), 410 + 190 * math.sin(a)) for a in np.linspace(0, math.tau, 60)], fill=255); ImageDraw.Draw(m).ellipse((206, 800, 306, 920), fill=255)
    im.paste((108, 66, 52), (0, 0), m.filter(ImageFilter.MaxFilter(21))); im.paste((232, 208, 160), (0, 0), m.filter(ImageFilter.MaxFilter(11))); im.paste(blue((91, 220, 421, 600), 150), (0, 0), m)
    m = Image.new('L', (1024, 1024), 0); ImageDraw.Draw(m).rounded_rectangle((556, 90, 980, 975), 90, fill=255); im.paste((112, 70, 78), (0, 0), m.filter(ImageFilter.MaxFilter(15))); t = blue((556, 90, 980, 975), 260); e = ImageDraw.Draw(t)
    for i in range(420): y = r.uniform(80, 990); w = 92 + 26 * math.sin(y / 60) + (30 if y < 330 else 0); x = 768 + r.uniform(-1, 1) * w; s = r.uniform(8, 30); e.ellipse((x - s, y - s * .5, x + s, y + s * .5), fill=((226, 186, 88), (236, 212, 140), (214, 166, 66), (240, 228, 178))[r.integers(4)])
    im.paste(t, (0, 0), m); im = im.filter(ImageFilter.GaussianBlur(1.6)); a = np.asarray(im, np.float32); g = np.zeros((1024, 1024), np.float32); g[::54] = 1; g[:, ::54] = 1; k = r.uniform(.93, 1.05, (19, 19))[np.arange(1024)[:, None] // 54, np.arange(1024)[None] // 54]
    a = (a * .65 + a.mean(2, keepdims=True) * .32) * k[..., None] * (1 - .28 * g[..., None]) + r.normal(0, 5, (1024, 1024, 1)); Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(PIC, quality=84); print(PIC); sys.exit()
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
argv = sys.argv[:]; sys.path.insert(0, str(ROOT / 'parts/alfama')); sys.dont_write_bytecode = True
import church_build as B                                        # noqa: E402    the materials, the weather and the far colours of the other churches
sys.path.insert(0, str(HERE)); import miguel as G              # noqa: E402
(X, Y), TURN = G.FRAME; PLACE = Matrix.Translation((X, Y, 0)) @ Matrix.Rotation(math.radians(TURN), 4, 'Z'); world = lambda u, v, z=0: PLACE @ Vector((u, v, z)); Mesh = G.Mesh
PAINT = dict(iron=(.02, .021, .023), wood=(.030, .034, .034), white=(.62, .62, .59), dark=(.016, .017, .019), bell=(.07, .13, .115), plain=None); PANE = dict(glass=(.03, .036, .04), curtain=(.10, .125, .135))
def materials():
    new = B.mats._material; return {**B.materials(), 'paint': new('miguel_paint', rough=.5, tint=True), 'glass': new('miguel_glass', rough=.07, tint=True), 'azulejo': new('miguel_azulejo', tex=PIC.parent, img='miguel_azulejo', rough=.18), 'far': new('miguel_far', rough=.85, tint=True)}
def merge(m):
    """Few draw calls: everything without a picture becomes one painted material, every pane one glass, the colour goes into the corners."""
    for f, a in zip(m.f, m.m):
        c = PAINT.get(a) or PANE.get(a)
        if c:
            for i in f: m.t[i] = c
    m.m = ['paint' if a in PAINT else 'glass' if a in PANE else a for a in m.m]; return m
def make(m, name, M, much, cell=2.4):
    ob = B.K.build(m, name, bpy.context.scene.collection, M, B.cb.autouv, lightmap=False)
    if much: B.cb.weather(ob, cell, much)
    ob.data.transform(PLACE); ob.data.update(); return ob
def count(obs):
    for o in obs: o.data.calc_loop_triangles()
    return sum(len(o.data.loop_triangles) for o in obs)
def floor(sunk=True):
    """The lanes within 75 m, world metres, sunk under the stair as the ground code will do it."""
    f = np.load(HERE / 'cache/floors.npz'); T, uv = f['T'], f['uv']; c = T.mean(1); k = np.hypot(c[:, 0] - X - 9, c[:, 1] - Y - 5) < 75; T, uv = T[k].astype(float), uv[k]
    q = np.array([local(p) for p in T.reshape(-1, 3)]).reshape(-1, 3, 2); near = (q.max((1, 2)) < 30) & (q[..., 0].max(1) > -1) & (q[..., 0].min(1) < 19) & (q[..., 1].max(1) > -8) & (q[..., 1].min(1) < 1); A, U = T[near], uv[near]
    for _ in range(3): A, U = (np.concatenate([np.stack(k, 1) for k in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))]) for a, b, c in ((x[:, 0], x[:, 1], x[:, 2]) for x in (A, U)) for ab, bc, ca in (((a + b) / 2, (b + c) / 2, (c + a) / 2),))
    if sunk:
        for t in A.reshape(-1, 3): t[2] -= .7 * inside(local(t), G.STAIR)
    T, uv = np.concatenate([T[~near], A]), np.concatenate([uv[~near], U])
    return T, uv
def inside(p, poly):
    x, y = p; r = False
    for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: r = not r
    return r
def local(p): q = PLACE.inverted() @ Vector((float(p[0]), float(p[1]), 0)); return q.x, q.y
def tree(ob): return BVHTree.FromPolygons([v.co[:] for v in ob.data.vertices], [list(p.vertices) for p in ob.data.polygons])
def drop(t, x, y, top): h = t.ray_cast(Vector((x, y, top)), Vector((0, 0, -1)))[0]; return h.z if h else None
RING = [(0, 0), (G.PW, 0), (G.PW, G.MID), (G.W - G.PW, G.MID), (G.W - G.PW, 0), (18.71, 0), *G.ANNEX, (1.1, 23.6), (1.1, 5.1), (0, 5.1)]
def check(church, steps):
    """Every 0.4 m round the church: is there wall 0.55 m under the ground? Every 0.1 m on the stair: how high is the next step?"""
    ground = lambda T: BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(len(T) * 3).reshape(-1, 3).tolist()); g = ground(floor(False)[0]); w, bad, n, low = tree(church), [], 0, {}
    for i, (a, b) in enumerate(zip(RING, RING[1:] + RING[:1])):
        a, b = np.array(a), np.array(b); l = np.linalg.norm(b - a); d = (b - a) / l; o = np.array([d[1], -d[0]])
        for s in np.arange(.15, l, .4):
            p = a + d * s; q = world(*(p + o * .7)); z = drop(g, q.x, q.y, 9)
            if z is None: continue
            low[i] = min(low.get(i, 99), z); n += 1; back = (world(*p) - q).normalized()
            for dz in (.55, .3, -.1):
                if w.ray_cast(Vector((q.x, q.y, z - dz)), back, 1.6)[0] is None: bad.append((i, round(float(s), 1), round(z, 2), dz))
    print('WALLS', n, 'points round the church; no wall found at', len(bad), bad[:12]); t = tree(steps); H = {}
    for i in range(-10, 200):
        for j in range(-80, -3): u, v = i / 10, j / 10; p = world(u, v); hs = [drop(t, p.x, p.y, 3.6), None if inside((u, v), G.STAIR) else drop(g, p.x, p.y, 9)]; H[i, j] = max((h for h in hs if h is not None), default=None)
    jumps = sorted((round(abs(h - H[k]), 2), i / 10, j / 10) for (i, j), h in H.items() if h is not None for k in ((i + 1, j), (i, j + 1)) if H.get(k) is not None); print('STEPS highest', jumps[::-1][:6], 'more than 0.2 m:', sum(q[0] > .2 for q in jumps), 'holes', sum(h is None for h in H.values())); return low
def build():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    M = materials(); m = Mesh()
    for f in G.PARTS: f(m)
    s = Mesh(); G.stair(s); near = [make(merge(m), 'miguel', M, .55), make(s, 'miguel_steps', M, .6, 0), make(B.cb.runs(G.STAINS), 'miguel_dirt', M, 0)]; n = count(near)
    f = Mesh(); G.far(f); far = make(B.flat(f), 'miguel_far', M, 0); k = count([far]); print('TRIS near', n, 'OK' if n <= 60000 else 'OVER', 'far', k, 'OK' if k <= 1500 else 'OVER')
    for obs, name in ((near, 'miguel'), ([far], 'miguel_far')):
        for o in bpy.data.objects: o.select_set(o in obs)
        p = HERE / f'{name}.glb'; bpy.ops.export_scene.gltf(filepath=str(p), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=80, export_tangents=False); print('GLB', p.name, round(p.stat().st_size / 1e6, 2), 'MB before --pack')
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'cache/miguel.blend'), compress=True); low = check(near[0], near[1]); xy = lambda p: [round(c, 2) for c in world(*p)[:2]]
    walls = [[*xy(a), *xy(b), round(low.get(i, 3.) - .6, 2), 12.1 if 5 < i < 10 else 18.1] for i, (a, b) in enumerate(zip(RING, RING[1:] + RING[:1]))]
    (HERE / 'data/miguel.json').write_text(json.dumps(dict(walls=walls, steps='miguel_steps', stairTop=G.Z0, sills=3.28, stairOutline=[xy(p) for p in G.STAIR], note='inside stairOutline the ground must lie at least 0.7 m under the stair')).replace('], [', '],\n [') + '\n')
VIEWS = {'front': (None, None, 0, 1.), 'side': ((-13.5, 17, 6.9), (1.0, 7.0, 13.4), 24, 0), 'corner': ((29, -11, 1.35), (13.5, 1.5, 11.0), 24, .8), 'portal': ((13.5, -8.5, 2.9), (8.6, .4, 5.4), 30, 1.), 'steps': ((20.5, -7.5, 2.4), (10.5, -1.5, 2.6), 28, 1.), 'top': ((-22, 34, 17), (6, 6, 19), 45, 0), 'far': (None, None, 0, 1.)}
def shots(names):
    tool = ROOT / 'tools/render.py'; sys.argv = argv[:argv.index('--') + 1] + ['--out', 'x.png', '--parts', '', '--samples', '64']; code, _ = tool.read_text().split('bpy.ops.render.render(write_still=True)'); E = {'__file__': str(tool)}; exec(compile(code, 'render.py', 'exec'), E); s = E['s']      # light of all parts; takes .render.lock itself
    for o in [o for o in bpy.data.objects if o.type == 'MESH']: bpy.data.objects.remove(o)
    with bpy.data.libraries.load(str(HERE / 'cache/miguel.blend')) as (src, dst): dst.objects = [n for n in src.objects if n.startswith('miguel')]
    for o in dst.objects: s.collection.objects.link(o)
    T, uv = floor(); me = bpy.data.meshes.new('floor'); me.from_pydata(T.reshape(-1, 3).tolist(), [], np.arange(len(T) * 3).reshape(-1, 3).tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel()); me.materials.append(B.mats._material('floor', tex=ROOT / 'parts/alfama/tex', img='cubes', rough=.85)); s.collection.objects.link(bpy.data.objects.new('floor', me)); cam, ev = s.camera, s.view_settings.exposure
    for n in names:
        pos, look, mm, e = VIEWS[n]; s.view_settings.exposure = ev + e; cam.data.clip_end = 2000; cam.data.shift_x = cam.data.shift_y = 0
        for o in dst.objects: o.hide_render = o.name.startswith('miguel_far') != (n == 'far')
        if pos: cam.location = world(*pos); cam.rotation_euler = (world(*look) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.sensor_fit = 'AUTO'; cam.data.lens = mm; s.render.resolution_x, s.render.resolution_y = (1000, 1280) if n == 'side' else (1280, 853)
        else:
            u, v, z, h, p, r, f, dx, dy = G.CAM14; h, p, r = (math.radians(a) for a in (h, p, r)); F = Vector((math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p))); S = Vector((math.sin(h), -math.cos(h), 0)); D = F.cross(S); right, down = S * math.cos(r) + D * math.sin(r), D * math.cos(r) - S * math.sin(r)
            cam.matrix_world = PLACE @ Matrix.Translation((u, v, z)) @ Matrix((right, -down, -F)).transposed().to_4x4(); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = 36 * f / 960; cam.data.shift_x, cam.data.shift_y = -dx / 960, dy / 960; s.render.resolution_x, s.render.resolution_y = 853, 1280
        s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.render.filepath = str(HERE / f'shots/miguel-{n}.jpg'); bpy.ops.render.render(write_still=True); print('RENDERED', s.render.filepath, flush=True)
if '--no-build' not in argv: build()
if '--shots' in argv: shots(argv[argv.index('--shots') + 1].split(','))
