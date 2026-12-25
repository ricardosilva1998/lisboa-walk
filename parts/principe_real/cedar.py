# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The giant cedar (Cupressus lusitanica, 1872) of Jardim do Príncipe Real on its round iron trellis -> glb/cedar.glb, glb/cedar_far.glb. Origin at the trunk's foot (-661.6, 499.1), z 0 = ground there.
Build, needs no Blender:  uv run -q --with numpy --with pillow python parts/principe_real/cedar.py [tex]      (tex: draw the leaf picture again)
Pictures with Blender:    /usr/bin/lockf -k parts/principe_real/cache/.blender.lock python3 tools/slot.py blender -b --factory-startup -P parts/principe_real/cedar.py -- --shot [169 176 37 163]
Quick look, no Blender:   parts/principe_real/cache/garden/look.py
Shapes: photos 169, 176 (trunk, trellis, benches), 37 (outline), crown height from data/scan.npz. Leaves, limbs and bark: parts/props/trees.py; tools for iron: parts/avenida/things.py. fig.py and things.py import the helpers of the first half."""
import importlib.util, json, math, pathlib, struct, sys, types
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; TEX = HERE / 'cache/garden/tex'; GLB = HERE / 'glb'; sys.dont_write_bytecode = True
try: import bpy
except ImportError:                                          # plain Python: the shared scripts import Blender's modules but only need them to make objects
    sys.path.insert(0, str(ROOT / 'tools')); import guard; bpy = None
    for n in ('bpy', 'bmesh', 'mathutils'): sys.modules[n] = types.ModuleType(n)
    sys.modules['mathutils'].Matrix = sys.modules['mathutils'].Vector = object
import numpy as np
def load(name, path): s = importlib.util.spec_from_file_location(name, ROOT / 'parts' / path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
trees = load('shared_trees', 'props/trees.py'); av = load('avenida_things', 'avenida/things.py'); T, Quads, rel, unit = trees.T, trees.Quads, trees.rel, trees.unit; Mesh, tube, turn, block = av.Mesh, av.tube, av.turn, av.block
tau, Z = math.tau, np.array([0, 0, 1.]); PT = ROOT / 'parts/props/tex'
SCAN = np.load(HERE / 'data/scan.npz')
def ground(x, y): return float(SCAN['ground'][round(y - 360), round(x + 860)])
def height(cx, cy, k=16):
    """Laser heights over the ground round a tree, as points (x, y, h) from its foot"""
    j, i = np.meshgrid(np.arange(-k, k + 1), np.arange(-k, k + 1)); r, c = i + round(cy - 360), j + round(cx + 860); return np.c_[j.ravel(), i.ravel(), (SCAN['surface'] - SCAN['ground'])[r, c].ravel()]

# ---------------------------------------------------------------- from shapes to parts: dict(mat, v, n, uv, c, f)
def noise(p, f, seed=0): a = np.random.default_rng(seed).normal(0, f, (4, 3)); q = np.asarray(p, float); return sum(np.sin(q @ a[i] + 2.1 * i + 1.7 * np.sin(q @ a[i - 1])) for i in range(4)) / 2
def solid(mat, P, uv, c, angle=45.):
    """Triangles (n, 3, 3) to an indexed part; edges flatter than `angle` are smooth (0: every face flat)"""
    P = np.asarray(P, float); raw = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ok = np.linalg.norm(raw, axis=1) > 1e-9; P, uv, c, raw = P[ok], np.asarray(uv, float)[ok], np.asarray(c, float)[ok], raw[ok]; e = unit(raw); angle = np.broadcast_to(angle, len(ok))[ok]
    _, at, many = np.unique(np.round(P.reshape(-1, 3), 4), axis=0, return_inverse=True, return_counts=True); at = at.reshape(-1); o = np.argsort(at, kind='stable'); first = np.r_[0, np.cumsum(many)[:-1]]; k = many[at[o]]; i = np.repeat(o, k); j = o[np.repeat(first[at[o]], k) + np.arange(k.sum()) - np.repeat(np.r_[0, np.cumsum(k)[:-1]], k)]; fi, fj = i // 3, j // 3; near = (e[fi] * e[fj]).sum(1) > np.cos(np.radians(angle[fi])) - 1e-6; N = unit(np.stack([np.bincount(i[near], raw[fj[near], a], len(P) * 3) for a in range(3)], 1))
    row = np.c_[np.round(P.reshape(-1, 3), 4), np.round(N, 3), np.round(uv.reshape(-1, 2), 4), np.round(c.reshape(-1, 3), 4)]; q, one, back = np.unique(row, axis=0, return_index=True, return_inverse=True); q = row[one]; return dict(mat=mat, v=q[:, :3], n=q[:, 3:6], uv=q[:, 6:8], c=q[:, 8:], f=back.reshape(-1, 3))
def kit(m, dirt=.35, foot=.4, size=1., wear=.22, angle=45.):
    """A mesh of parts/buildings/mesh.py to one part per material: pictures laid on by the side a face looks to, dust at the foot, uneven paint"""
    V, C = np.array(m.v, float), np.array(m.t, float); d = dirt * np.clip(1 - V[:, 2] / foot, 0, 1)[:, None]; C = (C * (1 - d) + np.array([.14, .125, .10]) * d) * (1 + wear * noise(V, 3.) + .5 * wear * noise(V, 11., 1))[:, None]; by = {}
    for i, (f, mt, s) in enumerate(zip(m.f, m.m, m.s)): by.setdefault(mt, []).extend((f[0], f[k], f[k + 1], angle if s else 0., i) for k in range(1, len(f) - 1))
    out = []
    for mt, t in by.items():
        t = np.array(t); f = t[:, :3].astype(int); P = V[f]; k = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])).argmax(1); uv = np.stack([P[np.arange(len(P)), :, a] for a in (np.array([1, 0, 0])[k], np.array([2, 2, 1])[k])], -1) / size; out.append(solid(mt, P, uv, np.clip(C[f], 0, 1), t[:, 3]))
    return out
def wood(M, mat, angle=60., shade=None):
    """Tubes of trees_lamps/trees.py with a colour per point (trees.Wood)"""
    V, C = np.concatenate(M.v), np.concatenate(M.col); f, u, n = [], [], 0
    for q in M.f: f += [(q[0], q[k], q[k + 1]) for k in range(1, len(q) - 1)]; u += [(M.uv[n], M.uv[n + k], M.uv[n + k + 1]) for k in range(1, len(q) - 1)]; n += len(q)
    C = C * (1 + .16 * noise(V, 2.2, 3) + .10 * noise(V, 7., 4))[:, None] * (1 - .35 * np.exp(-np.maximum(V[:, 2], 0) / .18))[:, None]; p = solid(mat, V[np.array(f)], u, np.clip(C, 0, 1)[np.array(f)], angle)
    if shade: p['c'] = p['c'] * shade(p['v'], p['n'])[:, None]
    return p
def leaves(Q, mat): v, n, uv, c = (np.concatenate(k) for k in (Q.v, Q.n, Q.uv, Q.c)); k = np.arange(len(v))[:, None] * 4; return dict(mat=mat, v=v.reshape(-1, 3), n=unit(n.reshape(-1, 3)), uv=uv.reshape(-1, 2), c=np.clip(c.reshape(-1, 3), 0, 1), f=np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]))
def tris(parts): return sum(len(p['f']) for p in parts)
def join(parts):
    """Parts of one material become one"""
    by = {}; [by.setdefault(p['mat'], []).append(p) for p in parts]; return [dict(mat=k, f=np.concatenate([p['f'] + o for p, o in zip(q, np.r_[0, np.cumsum([len(p['v']) for p in q])])]), **{a: np.concatenate([p[a] for p in q]) for a in ('v', 'n', 'uv', 'c')}) for k, q in by.items()]

# ---------------------------------------------------------------- materials and glb
S, L = ROOT / 'parts/street/tex', ROOT / 'parts/calcada_square/tex'
LOOKS = {'trees_leaf_cypress': dict(c=TEX / 'trees_cypress_leaf.webp', leaf=[.5, .87, .725, .435]), 'trees_leaf_fig': dict(c=TEX / 'trees_fig_leaf.webp', leaf=[.5, .87, .725, .435], rough=.85), 'trees_olive': dict(c=PT / 'trees_olive_bark.webp', n=PT / 'trees_olive_bark_n.webp', deep=1.4, rough=.92), 'trees_nettle': dict(c=PT / 'trees_nettle_bark.webp', n=PT / 'trees_nettle_bark_n.webp', deep=1.4, rough=.8),
    'iron': dict(n=S / 'paint_n.webp', deep=.6, rough=.42), 'stone': dict(c=L / 'lioz_color.webp', rough=.8), 'soil': dict(c=TEX / 'soil.webp', rough=1.), 'av_leaf': dict(rough=.6, both=True), 'bronze': dict(rough=.42, metal=.55), 'white': dict(rough=.25, glow=[.10, .095, .08]), 'water': dict(n=ROOT / 'parts/avenida/tex/water_n.webp', deep=.15, rough=.04)}
def save(name, meshes, nodes):
    """meshes: {key: parts}; nodes: [(name, key, (x, y, z), turn in radians)], several may share a mesh. Axes: x east, y north, z up here; y up in the file."""
    J = dict(asset=dict(version='2.0', generator='parts/principe_real/cedar.py'), scene=0, scenes=[dict(nodes=[*range(len(nodes))])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp']); B = bytearray(); pics, mats, at = {}, {}, {}
    def view(b, **k): B.extend(bytes(-len(B) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **k)); B.extend(b); return len(J['bufferViews']) - 1
    def acc(a, comp, kind, target, **k): a = np.ascontiguousarray(a); J['accessors'].append(dict(bufferView=view(a.tobytes(), target=target), componentType=comp, count=len(a), type=kind, **k)); return len(J['accessors']) - 1
    def pic(f):
        if f not in pics: J['images'].append(dict(bufferView=view(f.read_bytes()), mimeType='image/webp', name=f.stem)); J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); pics[f] = len(J['textures']) - 1
        return pics[f]
    def mat(n):
        if n not in mats:
            q = LOOKS[n]; b = dict(metallicFactor=q.get('metal', 0.), roughnessFactor=q.get('rough', 1.)); m = dict(name=n, pbrMetallicRoughness=b)
            if 'c' in q: b['baseColorTexture'] = dict(index=pic(q['c']))
            if 'n' in q: m['normalTexture'] = dict(index=pic(q['n']), scale=q.get('deep', 1.))
            if 'leaf' in q: m.update(alphaMode='MASK', alphaCutoff=.42, doubleSided=True, extras=dict(leaf_light=q['leaf']))
            if 'both' in q: m['doubleSided'] = True
            if 'glow' in q: m['emissiveFactor'] = q['glow']
            J['materials'].append(m); mats[n] = len(J['materials']) - 1
        return mats[n]
    up = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype('f4'); total = 0
    for key, parts in meshes.items():
        prims = []                                         # colours: 8 bits for the light tree colours, 16 for dark paint, which shows bands in 8
        for p in parts:
            assert all(np.isfinite(p[k]).all() for k in 'vn') and p['f'].max() < len(p['v']), (name, key); v = up(p['v']); big = len(v) > 65535; uv = np.c_[p['uv'][:, 0], 1 - p['uv'][:, 1]].astype('f4'); prims.append(dict(material=mat(p['mat']), indices=acc(p['f'].ravel().astype('u4' if big else 'u2'), 5125 if big else 5123, 'SCALAR', 34963), attributes=dict(POSITION=acc(v, 5126, 'VEC3', 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=acc(up(p['n']), 5126, 'VEC3', 34962), TEXCOORD_0=acc(uv, 5126, 'VEC2', 34962), COLOR_0=acc((np.c_[np.clip(p['c'], 0, 1), np.ones(len(v))] * (255 if p['mat'].startswith('trees_') else 65535) + .5).astype('u1' if p['mat'].startswith('trees_') else 'u2'), 5121 if p['mat'].startswith('trees_') else 5123, 'VEC4', 34962, normalized=True))))
        J['meshes'].append(dict(name=key, primitives=prims)); at[key] = len(J['meshes']) - 1
    for n, key, (x, y, z), a in nodes: J['nodes'].append(dict(name=n, mesh=at[key], translation=[x, z, -y], **(dict(rotation=[0, math.sin(a / 2), 0, math.cos(a / 2)]) if a else {}))); total += tris(meshes[key])
    B.extend(bytes(-len(B) % 4)); J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps({k: v for k, v in J.items() if v != []}, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); GLB.mkdir(exist_ok=True); f = GLB / f'{name}.glb'; f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(B), len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + B); load('noshine', 'trees_lamps/noshine.py').patch(f)      # leaves without gloss, else grey and white against the sky
    print(f.name, round(f.stat().st_size / 1e6, 2), 'MB', total, 'triangles', len(mats), 'materials,', {k: tris(p) for k, p in meshes.items()}, flush=True); return total
def sheet(kind, draw, bark, seed):
    """Leaf picture by the tools of parts/props/trees_tex.py: four sprays, below them bark and closed foliage for the far version"""
    from PIL import Image
    X = load('trees_tex', 'props/trees_tex.py'); X.TEX = TEX; TEX.mkdir(parents=True, exist_ok=True); Image.open(ROOT / 'parts/trees_lamps/tex/soil.webp').convert('RGB').resize((512, 512)).save(TEX / 'soil.webp', quality=82, method=6); setattr(X, kind, lambda r: draw(X, r)); X.sheet(kind, np.random.default_rng(seed), [X.lin(np.asarray(Image.open(PT / f'trees_{bark}_bark.webp').convert('RGB').resize((1024, 1024)), np.float32) / 255)])
    if kind == 'cypress':      # sky between the sprays: the cords alone are so fine that from 10 m on every card closed to one soft patch
        from scipy import ndimage as nd
        f = TEX / 'trees_cypress_leaf.webp'; q = np.asarray(Image.open(f)).copy(); h, r = 960, np.random.default_rng(8); g = nd.gaussian_filter(r.normal(size=(h, 1024)), 9, mode='wrap'); g /= g.std(); k = np.clip((g + .35) * 3, 0, 1); q[:h, :, 3] = q[:h, :, 3] * k; light = np.clip(1 + .22 * nd.gaussian_filter(r.normal(size=(h, 1024)), 14, mode='wrap') * 40, .6, 1.4); q[:h, :, :3] = np.clip(q[:h, :, :3] * light[..., None], 0, 255); Image.fromarray(q).save(f, quality=82, exact=True); print('cover with gaps', round(float((q[:h, :, 3] > 107).mean()), 2))

# ---------------------------------------------------------------- pictures with Blender
def shot(files, views, at, z0, floor=lambda x, y: 0 * x):
    """files: glb names; views: {photo: (position, look at, mm, width, height, ev)} from the origin of the piece; floor: height of the ground from there; the light of tools/render.py"""
    from mathutils import Vector
    want = [a for a in sys.argv[sys.argv.index('--shot') + 1:] if not a.startswith('-')] or list(views); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    for f in files: bpy.ops.import_scene.gltf(filepath=str(GLB / f'{f}.glb'))
    trees.let_light_through()
    for m in bpy.data.materials:
        if m.name.startswith('water'): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .02
    m = bpy.data.materials.new('floor'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.30, .27, .23, 1); b.inputs['Roughness'].default_value = .9
    g = np.linspace(-60, 60, 121); X, Y = np.meshgrid(g, g, indexing='ij'); i = np.arange(120 * 121).reshape(120, 121)[:, :120].ravel(); me = bpy.data.meshes.new('floor'); me.from_pydata(np.stack([X + at[0], Y + at[1], floor(X, Y) + z0 - .01], -1).reshape(-1, 3).tolist(), [], np.stack([i, i + 121, i + 122, i + 1], 1).tolist()); me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('floor', me))
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(json.loads((ROOT / 'layout.json').read_text())['sun']['to_sun_xyz']).normalized(); sky.sun_elevation, sky.sun_rotation = math.asin(d.z), math.atan2(d.x, d.y); nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .06
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy, sun.data.angle, sun.data.color = 4.2, .0093, (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for q in p.devices: q.use = q.type == 'METAL'
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 64; s.cycles.time_limit = 60; s.cycles.use_denoising = True; s.cycles.transparent_max_bounces = 64; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90; v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 1000
    for k in want: pos, look, mm, r.resolution_x, r.resolution_y, v.exposure = views[k]; o = Vector((*at, z0)); cam.location = o + Vector(pos); cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm; r.filepath = str(HERE / f'cache/garden/{files[0]}-{k}.jpg'); bpy.ops.render.render(write_still=True); print('SHOT', r.filepath, flush=True)

# ================================================================ the cedar
LEAF, BARK = (.046, .092, .027), np.array([.145, .108, .080]); GREEN, RUST, SLAT, BLACK = (.032, .054, .042), (.075, .040, .022), (.105, .030, .016), (.012, .012, .013)
AT = (-661.6, 499.1); VIEWS = {'169': ((-1.2, -11.6, 1.6), (.35, 0, 2.25), 25, 1280, 853, .6), '176': ((.2, -5.0, 1.5), (0, 0, 1.45), 28, 1280, 960, .6), '37': ((-1.5, -21.5, 1.65), (-.6, 0, 2.2), 28, 1280, 834, 0), '163': ((-32, 3.0, 1.9), (0, 0, 3.2), 45, 1280, 853, 0), 'under': ((4.5, -6.5, 1.6), (-2, 1, 3.0), 24, 1280, 853, .8)}
RINGS = (3.3, 4.7, 6.1, 7.6, 9.2, 10.8, 12.3); N = 16                                 # iron rings (m from the trunk) and radial bars
def deck(r): return 2.75 + .42 * np.clip((np.asarray(r) - 7.6) / 4.7, 0, 1)           # height of the trellis: level, then a little up to the rim (photo 37)
def cypress(X, r):
    """Sprays of a Mexican cypress (0.62 m = 512 px): thin brown twig, side shoots that fork twice into cords of scale leaves 2 to 3 mm thick, tips paler; loose, with sky between. Photos 169, 37"""
    c = X.Cell(512, 480); cords = []
    def shoot(q, a, L, lev):
        q = np.asarray(q, float); n = max(3, int(L / (15 - 3.0 * lev))); s = 1 if r.random() < .5 else -1; w = (5.5, 3.6, 3.0, 2.8)[lev]
        for k in range(n):
            t = k / n; p = q + L / n * np.array([np.cos(a), np.sin(a)])
            if not (5 < p[1] < 475 and -1 < p[0] < 507): return
            cords.append((lev, q, p, w * (1 - .45 * t), t))
            if lev < 3 and (k or lev): shoot(p, a + s * r.uniform(.45, .85), L * (.50 if lev == 0 else .44) * (1 - .62 * t) * r.uniform(.65, 1.2), lev + 1); s = -s
            q = p; a += r.normal(0, .07) + (.02 if lev else 0) * s
    shoot((0, 240), r.uniform(-.06, .06), 470, 0); [shoot((r.uniform(20, 200), 240 + r.uniform(-12, 12)), g * r.uniform(.35, .75), r.uniform(230, 320), 1) for g in (-1, 1, -1, 1)]
    dead = r.random(3)
    for lev, a, b, w, t in sorted(cords, key=lambda q: q[0] + .9 * r.random()): c.line(a, b, w, X.STEM * r.uniform(.8, 1.2) if lev == 0 and t < .7 else (.62 + .20 * lev + .30 * t) * r.uniform(.75, 1.2) * np.array([1.05 + .12 * t, 1, .92]))
    return c.out()

def top():
    """Height of the crown's upper side from the laser: the higher half of the points round each place; the tall neighbours in the south and north-east are cut off"""
    p = height(*AT); r = np.hypot(p[:, 0], p[:, 1]); p = p[(p[:, 2] > 1.8) & (p[:, 2] < np.interp(r, (0, 4, 8, 13), (7.2, 6.6, 5.1, 4.2)))]
    def H(x, y):
        x, y = np.atleast_1d(x), np.atleast_1d(y); w = np.exp(-((x[:, None] - p[:, 0]) ** 2 + (y[:, None] - p[:, 1]) ** 2) / 7.); m = (w * p[:, 2]).sum(1) / w.sum(1); u = w * (p[:, 2] > m[:, None]); return np.maximum((u * p[:, 2]).sum(1) / np.maximum(u.sum(1), 1e-9), deck(np.hypot(x, y)) + .55)
    return H
def limbs(rng, H):
    """Fourteen limbs, each its own stem down to the ground: together they are the fluted trunk (photo 176). Points and radii"""
    out = []
    for i in range(14):                                      # two giants opposite each other, stems of all sizes between them, some set back: deep folds
        a = i * tau / 14 + rng.normal(0, .07); giant = i % 7 == 0; high = i % 3 == 1 and not giant and i != 13; back = i % 7 in (2, 5); r0 = .33 if giant else rng.uniform(.13, .17) if back else rng.uniform(.185, .245); rho = .50 if giant else .40 if back else rng.uniform(.52, .60); h = rng.uniform(.95, 1.1) if giant else rng.uniform(1.25, 1.85); far = rng.uniform(10.2, 11.8); ph = rng.uniform(0, 6.28, 4)
        P, R = [], []
        for z in np.r_[-.3, 0, .15, .4, np.arange(.75, h, .35)]: b = a - .55 * (1 - z / h) ** 1.2 if z > 0 else a - .55; q = rho * (1.08 + .12 * math.exp(-max(z, 0) / .2) - .20 * min(1, max(z, 0) / 1.1)) + .025 * math.sin(4 * z + ph[0]); P.append((q * math.cos(b), q * math.sin(b), z)); R.append(r0 * (1. + .28 * math.exp(-max(z, 0) / .16)))
        s = np.arange(.25, far, .34); q = rho * .94 + s; out_ = np.array([math.cos(a), math.sin(a)]); side = np.array([-out_[1], out_[0]]); k = np.minimum(1, s / 1.5); calm = .25 if i == 13 else 1; w = calm * k * (.44 * np.sin(1.45 * s + ph[1]) + .27 * np.clip(1 - (s - 2) / 3, .15, 1) * np.sin(2.9 * s + ph[2])); xy = q[:, None] * out_ + w[:, None] * side; rr = np.maximum(r0 * (1 - .84 * (s / far) ** .75) * (1 + .10 * np.sin(2.6 * s + ph[0])), .028)
        level = deck(q) + .05 + rr; crest = H(xy[:, 0], xy[:, 1]) - .75; bump = calm * (np.maximum(0, np.sin(1.1 * s + ph[3])) * .80 + .14 * np.sin(3.3 * s + ph[0]))      # calm: this one runs over the bench of photo 169 towards the visitor, its waves looked like a sawn end from below
        z = np.where(q > 2.6, level + k * bump * np.clip(crest - level, .15, 1), level + .1) if not high else level + np.clip(crest - level, .1, 9) * (.80 + .16 * np.sin(1.3 * s + ph[3]))
        go = 1 - np.exp(-(s / (.78 if giant else .92 if not high else 1.35)) ** (1.15 if not high else 1.3)); z = h + (z - h) * go; m = q > 2.9; z[m] = np.maximum(z[m], level[m])
        P = np.r_[P, np.c_[xy, z]]; R = np.r_[R, rr]
        for _ in range(2): P[3:-1] = .5 * P[3:-1] + .25 * (P[2:-2] + P[4:]); 
        out.append((P, R))
    return out
def near():
    rng = np.random.default_rng(1872); H = top(); M = trees.Wood(); L = limbs(rng, H); bones = []
    def bough(P, R, sides, tile=1., lump=.0, col=1.): M.tint = rel(BARK * col, rng.uniform(.88, 1.10)); ph = rng.uniform(0, 6, 3); P, R = T.spline(np.asarray(P), np.asarray(R), 13, 3); c = tau * R.max() / tile; T.tube(M, P, R, sides, tile, max(1, round(c)) if sides > 5 else max(.15, c), 0, rng.random(), (lambda th, d: 1 + lump * (np.sin(2 * th + ph[0] + 1.1 * d) + .7 * np.sin(3 * th + ph[1] - 1.6 * d) + .5 * np.sin(5 * th + ph[2] + .6 * d))) if lump else None)
    bough([(0, 0, -.3), (0, 0, .8), (.03, 0, 1.5), (.05, .02, 1.75)], [.42, .40, .36, .2], 8, col=.3)
    for P, R in L:
        bough(P, R, 12 if R[1] > .3 else 9, lump=.085); bones.append(P[8:]); q = np.hypot(P[:, 0], P[:, 1]); last = 1.3 + rng.uniform(0, .5); g = rng.choice((-1, 1))
        for j in range(6, len(P) - 2):                       # side branches, left and right in turn, to the upper side of the crown
            if q[j] < last: continue
            last += rng.uniform(1.2, 1.9); d = unit((P[j + 1] - P[j - 1]) * [1, 1, 0]); a = g * rng.uniform(.5, 1.15); g = -g; e = np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a)]); reach = rng.uniform(1.3, 2.6); b = P[j, :2] + e * reach
            if np.hypot(*b) > 12.6: b *= 12.6 / np.hypot(*b)
            z = float(H(*b)[0]) - rng.uniform(.25, .7); B = np.r_[[P[j]], trees.crook(rng, P[j], [*b, max(z, deck(np.hypot(*b)) + .12)], rng.uniform(-.12, .10), .07, .5)]; r = min(.55 * R[j], .10); rr = np.linspace(r, .02, len(B)); bough(B, rr, 4); bones.append(B)
            for k in (len(B) - 1,): a = rng.uniform(0, tau); c = B[k] + [.8 * math.cos(a), .8 * math.sin(a), rng.uniform(.05, .45)]; W = np.r_[[B[k]], trees.crook(rng, B[k], c, 0, .06, .4)][::2]; T.tube(M, W, np.linspace(.016, .006, len(W)), 3, 1., .1, 0, rng.random()); bones.append(W)
    stems = [(P[:14], R[:14]) for P, R in L]
    def shade(v, n):
        """Dark folds where two stems meet; everything under 2.6 m only"""
        out = np.ones(len(v)); i = np.flatnonzero((v[:, 2] < 2.6) & (np.hypot(v[:, 0], v[:, 1]) < 2.2)); p = v[i] + n[i] * .07; near = np.full((len(i), len(stems)), 9.)
        for k, (P, R) in enumerate(stems):
            for a, b, ra, rb in zip(P, P[1:], R, R[1:]): t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); near[:, k] = np.minimum(near[:, k], np.linalg.norm(p - a - t[:, None] * (b - a), axis=1) - ra - t * (rb - ra))
        out[i] = .30 + .70 * np.clip((near.min(1) + .015) / .08, 0, 1) ** .8; return out
    # leaves: flat clouds under the laser's surface, with open wells; a few hang through the trellis and over the rim (photo 37)
    n = 330; a, q = trees.spiral(rng, n); q = q * 12.7 * (1 + .05 * np.sin(3 * a + 1)); x, y = q * np.cos(a) + rng.normal(0, .25, n), q * np.sin(a) + rng.normal(0, .25, n); s = rng.uniform(.72, 1.12, n); h = H(x, y); c = np.c_[x, y, h - .30 * s - np.abs(rng.normal(0, .22, n))]; r = np.c_[s, s, s * rng.uniform(.36, .55, n)]
    well = noise(np.c_[x, y, 0 * x], .95, 8) < np.interp(q, (0, 5, 12), (-1.05, -.85, -.80)); c, r = c[~well], r[~well]
    m = 90; a, q = trees.spiral(rng, m); q *= 11.2; x, y = q * np.cos(a), q * np.sin(a); s = rng.uniform(.45, .75, m); low = np.c_[x, y, deck(q) + rng.uniform(.25, .9, m)]; keep = (q > 1.8) & (H(x, y) - low[:, 2] > .7); c, r = np.r_[c, low[keep]], np.r_[r, np.c_[s, s, s * .4][keep]]
    a = np.arange(66) * tau / 66 + rng.normal(0, .03, 66); q = 12.5 + rng.normal(0, .35, 66); s = rng.uniform(.5, .9, 66); c, r = np.r_[c, np.c_[q * np.cos(a), q * np.sin(a), 3.10 + rng.uniform(-.42, .35, 66)]], np.r_[r, np.c_[s, s, s * .62]]
    Q = Quads(); W = np.concatenate(bones); k = trees.crown(Q, rng, (c, r), 9., 9200, .48, LEAF, W, -9., up=.30, radial=.42, inside=.10, gaps=.10, holes=.9, droop=.25, dry=.05, shade=.3, snap=.5, grow=1.15, base=lambda h: deck(h) + np.interp(h, (0, 6, 10.5), (.75, .45, -.30)))
    w = W[(W[:, 2] > 2.7) & (np.hypot(W[:, 0], W[:, 1]) > 1.6)]; w = w[rng.permutation(len(w))[:350]]; d = unit(rng.normal(0, .8, (len(w), 3)) * [1, 1, .3] - [0, 0, .75]); f = unit(np.cross(d, rng.normal(0, 1, d.shape))); l = rng.uniform(.35, .62, len(w)); Q.cards(w, d, f, l, l * .9, rng.integers(0, 4, len(w)), rel(LEAF)[None] * rng.uniform(.6, 1., (len(w), 1)), unit(f + Z), rng.random(len(w)) < .5)      # sprays that hang from the limbs
    return dict(wood=[wood(M, 'trees_olive', shade=shade)], leaves=[leaves(Q, 'trees_leaf_cypress')], trellis=join(kit(trellis(), angle=125.)), bench=kit(bench(), wear=.3), earth=[earth()])
def bar(m, a, b, w=.045, h=.055, tint=GREEN):
    a, b = np.asarray(a, float), np.asarray(b, float); s = unit(np.cross(b - a, Z)) * w / 2; u = Z * h / 2; m.add([tuple(p + x * s + y * u) for p in (a, b) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i][::-1] for i in range(4)], 'iron', w < .02, tint)
def post(m, p, out, z, arms):
    """Slim post on a stone foot; arms: directions (radians from `out`) of its curved brackets with scrolls (photo 169, 176)"""
    x, y = p; turn(m, [(.17, -.2), (.165, .03), (.09, .10)], 7, 'stone', (.80, .77, .70), c=p); turn(m, [(.072, .07), (.066, .15), (.034, .27), (.030, 1.56), (.050, 1.60), (.046, 1.67), (.025, 1.70), (.022, z)], 5, tint=GREEN, c=p, smooth=True)
    for a in arms:
        d = np.array([math.cos(out + a), math.sin(out + a), 0]); s = (-d[1], d[0], 0); at = lambda u, h: (x + d[0] * u, y + d[1] * u, h); tube(m, [at(.02, 1.70), at(.05, z - .72), at(.17, z - .42), at(.42, z - .17), at(.88, z - .03)], [.015, .015, .014, .013, .012], 'iron', 3, tint=GREEN, up=s)
        for u, h, r, w0, turns in ((.50, z - .245, .105, 1.2, 1.35), (.15, z - .16, .085, -.3, -1.2)): k = np.linspace(0, 1, 8); w = w0 + turns * tau * k; q = r * (1 - .72 * k); tube(m, [at(u + e * math.cos(b), h + e * math.sin(b)) for e, b in zip(q, w)], .010, 'iron', 3, tint=GREEN, up=s)
def trellis():
    m = Mesh(); at = lambda r, k, dz=0.: (r * math.cos(k * tau / N), r * math.sin(k * tau / N), float(deck(r)) + dz); rng = np.random.default_rng(4)
    for k in range(N):
        for r0, r1 in ((RINGS[0], RINGS[3]), (RINGS[3], RINGS[6])): bar(m, at(r0, k, .03), at(r1 + .05, k, .03), .05, .065)
        for r in RINGS: bar(m, at(r, k, -.025 if r != 7.6 else -.03), at(r, k + 1, -.025), .04, .05 if r in (3.3, 7.6, 12.3) else .035, GREEN if rng.random() > .12 else RUST)
        for r in (7.6, 12.3) if k % 2 == 0 else (12.3,): post(m, at(r, k)[:2], k * tau / N, float(deck(r)) - .05, (tau / 4 + .2, -tau / 4 - .2, math.pi) if r > 12 else (tau / 4 + .2, -tau / 4 - .2, 0, math.pi))
        if k % 2: post(m, at(3.3, k)[:2], k * tau / N, 2.70, (tau / 4 + .2, -tau / 4 - .2))
    hoops = 112; R = 3.22; w = .27 / R / 2; c = np.linspace(0, math.pi, 5)                                          # hoops of thin rod, each reaching over the next (photo 176)
    for i in range(hoops):
        b = i * tau / hoops; dr = .006 * (-1) ** i; p = [(b - w, .04), *[(b - w * math.cos(t), .50 + .135 * math.sin(t)) for t in c], (b + w, .04)]; tube(m, [((R + dr) * math.cos(u), (R + dr) * math.sin(u), z) for u, z in p], .0065, 'iron', 3, tint=GREEN, up=(math.cos(b), math.sin(b), 0))
    for z in (.10, .40): [bar(m, (R * math.cos(i * tau / 48), R * math.sin(i * tau / 48), z), (R * math.cos((i + 1) * tau / 48), R * math.sin((i + 1) * tau / 48), z), .012, .012) for i in range(48)]
    prof = [(3.28, -.2), (3.28, .05), (3.31, .075), (3.46, .075), (3.48, .055), (3.48, -.2)]; a = np.arange(48) * tau / 48; m.add([(r * math.cos(w), r * math.sin(w), z) for r, z in prof for w in a], [[j * 48 + i, (j + 1) * 48 + i, (j + 1) * 48 + (i + 1) % 48, j * 48 + (i + 1) % 48] for j in range(5) for i in range(48)], 'stone', False, (.72, .69, .62)); return m
def bench():
    """Garden bench, 1.75 m along x, one sits towards +y: a broad red-brown back board, slats, black iron ends (photos 169, 176)"""
    m = Mesh(); L_ = .875; wob = [.95, 1.1, .85, 1.05, .9]
    for i, (y, z, dy, dz) in enumerate(((.40, .435, .055, .016), (.27, .435, .055, .016), (.13, .430, .05, .016), (-.02, .425, .04, .016), (-.185, .78, .018, .085))): block(m, -L_, L_, y - dy, y + dy, z - dz, z + dz, tint=tuple(np.array(SLAT) * wob[i]))
    for x in (-.70, .70):
        t = lambda p, r=.016: tube(m, [(x, *q) for q in p], r, 'iron', 4, tint=BLACK, up=(1, 0, 0)); t([(.44, .41), (.46, .30), (.36, .20), (.38, .08), (.45, 0)], .019); t([(-.29, 0), (-.20, .12), (-.10, .25), (-.12, .41), (-.17, .60), (-.215, .87)], .019); t([(-.10, .40), (.20, .405), (.44, .41)], .017); t([(.36, .20), (.12, .30), (-.12, .22)], .013); k = np.linspace(0, 1.3 * tau, 9); t([(.13 + (.085 - .007 * a) * math.cos(a), .20 + (.085 - .007 * a) * math.sin(a)) for a in k], .010); t([(-.16, .60), (.12, .64), (.36, .62), (.42, .54), (.40, .43)], .015)
    return m
def earth():
    r = np.linspace(0, 3.29, 6); a = np.linspace(0, tau, 33); X, Y = np.outer(r, np.cos(a)), np.outer(r, np.sin(a)); Zz = .035 + .07 * np.exp(-(np.hypot(X, Y) / 1.4) ** 2) + .012 * noise(np.stack([X, Y, 0 * X], -1), 2.) * (np.hypot(X, Y) < 3.2); P = np.stack([X, Y, Zz], -1); q = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3); t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); return solid('soil', t, t[..., :2] / 1.5, np.broadcast_to([1.0, .86, .72], t.shape) * (1 + .1 * noise(t, 1.5))[..., None], 60)
BENCHES = [(6.0 + .5 * math.sin(3 * i), i * tau / 9 + .28, i % 3 == 1) for i in range(9)]      # distance, direction, facing the tree
def far():
    """One mesh, one material: the leaf sheet; plain colours come from its closed corner"""
    rng = np.random.default_rng(5); H = top(); Q = Quads(); Q.lift = .3; bark = rel(BARK)
    Q.trunk([(0, 0, -.3), (0, 0, .5), (0, 0, 1.4), (0, 0, 2.2)], [.95, .84, .82, 1.0], 8, bark, step=9)
    for i in range(8): a = i * tau / 8 + .2; d = np.array([math.cos(a), math.sin(a), 0]); Q.trunk([d * .4 + Z * 1.2, d * 1.8 + Z * 2.5, d * 7 + Z * 3.2], [.36, .26, .10], 4, bark, step=9)
    n = 130; a, q = trees.spiral(rng, n); q *= 12.6; x, y = q * np.cos(a), q * np.sin(a); s = rng.uniform(1.0, 1.6, n); trees.mid_crown(Q, rng, (np.c_[x, y, H(x, y) - .5 * s], np.c_[s, s, s * .42]), 585, 1.75, np.array(LEAF) * 1.05, -9., droop=.15, stand=.3, inside=.05)
    at = lambda r, k, z: np.array([r * math.cos(k * tau / N), r * math.sin(k * tau / N), z]); g = rel(GREEN)
    for k in range(N): Q.tube([at(12.3, k, -.2), at(12.3, k, 3.0)], [.045, .045], 3, g); d = at(1, k + .5, 0); a_, b_ = at(12.3, k, 3.0), at(12.3, k + 1, 3.0); Q.add([a_, b_, b_ + Z * .08, a_ + Z * .08], d, trees.FLAT, g); k % 2 or Q.tube([at(7.6, k, -.2), at(7.6, k, 2.7)], [.045, .045], 3, g)
    return dict(far=[leaves(Q, 'trees_leaf_cypress')])
def main():
    if 'tex' in sys.argv or not (TEX / 'trees_cypress_leaf.webp').exists(): sheet('cypress', cypress, 'olive', 3)
    P = near(); nodes = [(f'cedar_{k}', k, (0, 0, 0), 0) for k in P if k != 'bench'] + [(f'cedar_bench_{i}', 'bench', (r * math.cos(a), r * math.sin(a), 0), a - tau / 4 + (math.pi if inward else 0)) for i, (r, a, inward) in enumerate(BENCHES)]; n = save('cedar', P, nodes); F = far(); m = save('cedar_far', F, [('cedar_far', 'far', (0, 0, 0), 0)]); w = P['wood'][0]['v']; under = P['leaves'][0]['v'][:, 2].min()
    print('trunk 1.2 m up:', np.ptp(w[(abs(w[:, 2] - 1.0) < .25) & (np.hypot(w[:, 0], w[:, 1]) < 1.3)], axis=0).round(2), 'crown', [np.ptp(P['leaves'][0]['v'], axis=0).round(1), P['leaves'][0]['v'][:, 2].max().round(1)], 'lowest leaf', under.round(2)); assert n <= 60000 and m <= 1500, (n, m)
if __name__ == '__main__': shot(['cedar'], VIEWS, (0, 0), 0) if bpy and '--shot' in sys.argv else main()
