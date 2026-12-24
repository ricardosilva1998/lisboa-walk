# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version of the special fronts: every one photographed straight on from its finished model, all on one sheet with holes where the sky is.
python3 tools/slot.py blender -b --factory-startup -P parts/sao_domingos/far.py [-- church palace ...]   -> tex/far.webp (2048 x 1024), data/far.json [a, b, z0, z1, u0, v0, u1, v1] for near.js
Lit evenly from all sides without a sun, so the sheet holds colour and corner shade only; the page's sun does the rest."""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import place as P
HERE = P.HERE; W, H = 2048, 1024; PART = {95408993: 'church', 96299617: 'palace'}
only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['church', 'palace', 'houses', 'street']
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; parts = {}
for part in only:
    f = HERE / f'cache/{part}.blend'
    if not f.exists(): print('missing', part); continue
    with bpy.data.libraries.load(str(f)) as (src, dst): dst.collections = [part]
    parts[part] = dst.collections[0]; s.collection.children.link(parts[part])
for o in s.collection.all_objects: o.hide_render = o.hide_render or o.name.startswith('brand_')      # this sheet goes online as it is: no real names (23 December, feels like home and G & L stood on it)
bpy.context.view_layer.update(); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.
pts = {k: np.array([o.matrix_world @ v.co for o in c.objects if o.type == 'MESH' for v in list(o.data.vertices)[::3]] or [(0, 0, 0)]) for k, c in parts.items()}
fronts = []
for g in json.loads((HERE / 'data/gone.json').read_text()):
    if not g['own']: continue
    p = np.array(g['p'])
    for i in g['front']:
        a, b = p[i], p[(i + 1) % len(p)]; L = np.hypot(*(b - a))
        if L < 3: continue
        u = (b - a) / L; n = np.array([u[1], -u[0]])
        for k, q in pts.items():                             # the module that has a wall here
            t, o = (q[:, :2] - a) @ u, (q[:, :2] - a) @ n; near = (t > .5) & (t < L - .5) & (np.abs(o) < 1.2)
            if near.sum() > 150: z0 = float(np.percentile(q[near, 2], 1)); fronts.append(dict(a=a, b=b, L=L, n=n, part=k, z0=max(z0, g['z']), z1=float(q[(t > 0) & (t < L) & (o < 2) & (o > -4), 2].max()) + .2)); break
        else: print('no front built yet:', a, b, round(L, 1))
def pack(k):
    """Shelves, highest first, k pixels a metre."""
    x = y = row = 0
    for f in sorted(fronts, key=lambda f: f['z0'] - f['z1']):
        w_, h_ = math.ceil(f['L'] * k) + 4, math.ceil((f['z1'] - f['z0']) * k) + 4
        if x + w_ > W: x, y, row = 0, y + row, 0
        if y + h_ > H or w_ > W: return False
        f['at'] = (x + 2, y + 2, w_ - 4, h_ - 4); x += w_; row = max(row, h_)
    return True
k = next(k for k in range(40, 4, -1) if pack(k)); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = .01; r = s.render; r.engine = 'CYCLES'; r.film_transparent = True; s.cycles.samples = 24; s.cycles.use_denoising = True; s.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
q = bpy.context.preferences.addons['cycles'].preferences; q.compute_device_type = 'METAL'; q.get_devices(); s.cycles.device = 'GPU'
for dev in q.devices: dev.use = dev.type == 'METAL'
sheet = np.zeros((H, W, 4), np.float32); out = []
for i, f in enumerate(fronts):
    for name, c in parts.items(): c.hide_render = name != f['part']
    x, y, w_, h_ = f['at']; D = 6.; mid = (f['a'] + f['b']) / 2 + f['n'] * D; r.resolution_x, r.resolution_y = w_, h_; cam.location = (*mid, (f['z0'] + f['z1']) / 2); cam.data.clip_end = D + 12; cam.data.ortho_scale = max(f['L'], (f['z1'] - f['z0']))
    if w_ < h_: cam.data.ortho_scale = h_ / k
    else: cam.data.ortho_scale = w_ / k
    cam.rotation_euler = Vector((*-f['n'], 0)).to_track_quat('-Z', 'Y').to_euler(); r.filepath = str(HERE / 'cache/far_one.png'); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath, check_existing=False); px = np.array(im.pixels[:], np.float32).reshape(h_, w_, 4); bpy.data.images.remove(im); sheet[y:y + h_, x:x + w_] = px
    out.append([*map(float, np.round([*f['a'], *f['b'], f['z0'], f['z0'] + h_ / k], 2)), *[round(v, 5) for v in (x / W, y / H, (x + w_) / W, (y + h_) / H)]]); print('FRONT', f['part'], np.round(f['a'], 1), np.round(f['b'], 1), round(f['z0'], 1), round(f['z1'], 1), flush=True)
hole = sheet[..., 3] < .5; sheet[hole, :3] = sheet[~hole, :3].mean(0); im = bpy.data.images.new('far', W, H, alpha=True); im.pixels.foreach_set(sheet.ravel()); im.file_format = 'WEBP'; r.image_settings.file_format = 'WEBP'; r.image_settings.quality = 82; im.filepath_raw = str(HERE / 'tex/far.webp'); im.save()
(HERE / 'data/far.json').write_text(json.dumps(out)); print('SHEET', len(out), 'fronts,', k, 'pixels a metre', flush=True)
