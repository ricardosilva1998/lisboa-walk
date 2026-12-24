# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Views of the near trees for the far sheet: python3 tools/slot.py blender -b --factory-startup -P parts/props/trees_bake.py -- [kinds], then trees_tex.py far
Colour times how much sky each leaf sees (even white light from everywhere, no sun): the browser's own light comes on top. Writes cache/far/*.npy and tex/trees_far.json."""
import json, pathlib, sys
import bpy, numpy as np
D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); import trees
OUT = D / 'cache/far'; OUT.mkdir(parents=True, exist_ok=True); info = D / 'tex/trees_far.json'; J = json.loads(info.read_text()) if info.exists() else {}
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 48; s.cycles.use_denoising = False; s.cycles.transparent_max_bounces = 64; r.film_transparent = True; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.filepath = str(OUT / 'view.exr'); s.view_settings.view_transform = 'Raw'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 200
def wood(a, kind):
    """Undo the FAR tint on bark (redder than any leaf): the tint is for the crown, on trunks it made an olive green foot"""
    w = np.clip((a[..., 0] / np.maximum(a[..., 1], 1e-6) - .9) / .1, 0, 1)[..., None]; a[..., :3] *= 1 + w * (.7 / np.array(trees.FAR[kind], np.float32) - 1); return a
def shoot(name, res, kind, aspect=1.):
    r.resolution_x, r.resolution_y = res; r.pixel_aspect_y = aspect; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); a = np.empty(res[0] * res[1] * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a = wood(a.reshape(res[1] // 4, 4, res[0] // 4, 4, 4).mean((1, 3)), kind); np.save(OUT / f'{name}.npy', a); return a      # four times finer than the sheet, averaged
want = sys.argv[sys.argv.index('--') + 1:] or trees.KINDS
for kind in want:
    for k in range(3):
        obs = [bpy.data.objects.new('t', m) for m in getattr(trees, kind)(shape=k)]; [s.collection.objects.link(o) for o in obs]; i = trees.KINDS.index(kind) * 3 + k; row = trees.SHAPES[kind][k]
        v = np.concatenate([np.array([q.co for q in o.data.vertices]) for o in obs]); hi = v[:, 2].max(); half = np.abs(v[:, 0]).max(); top = np.abs(v[:, :2]).max(); full = max(hi, 2 * half * 256 / 170) * 1.05; half = min(full * 170 / 256 / 2, half * 1.04); aspect = max(1., 680 / 1024 * full / (2 * half)); up = v[v[:, 2] > hi * .25]; q = np.histogram(up[:, 2], 40, weights=np.hypot(up[:, 0], up[:, 1])); shelf = float(np.quantile(up[:, 2], .55))
        cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = full; cam.location = (0, -60, full / 2); cam.rotation_euler = (np.pi / 2, 0, 0); whole = shoot(f'side-{i}', (680, 1024), kind, aspect); split = None
        if kind == 'washingtonia':      # its crown is a twentieth of the picture: a second view of the crown alone gets three quarters of the cell (trees.far)
            z0 = row['height'] - 2.4; z1 = v[:, 2].max() + .1; cam.data.ortho_scale = z1 - z0; cam.location = (0, -60, (z0 + z1) / 2); n = 192; crown = shoot(f'side-{i}', (680, n * 4), kind, max(1., 680 / (n * 4) * (z1 - z0) / (2 * half)))
            low = whole[:int(round(len(whole) * z0 / full))]; low = low[(np.arange(256 - n) + .5) .__mul__(len(low) / (256 - n)).astype(int)]; np.save(OUT / f'side-{i}.npy', np.concatenate([low, crown])); split = (z0, (256 - n) / 256); full = z1
        cam.data.sensor_fit = 'AUTO'; top *= 1.05; cam.data.ortho_scale = 2 * top; cam.location = (0, 0, 80); cam.rotation_euler = (0, 0, 0); shoot(f'top-{i}', (340, 340), kind)
        J[f'{kind}-{k}'] = dict(height=row['height'], spread=row.get('spread', row.get('length', 3)), half=round(float(half), 3), lo=0., hi=round(float(full), 3), top=round(float(top), 3), shelf=round(shelf, 2), **({'split': split} if split else {})); print('BAKED', kind, k, J[f'{kind}-{k}'], flush=True); [bpy.data.objects.remove(o) for o in obs]
(OUT / 'view.exr').unlink(missing_ok=True); info.write_text(json.dumps(J, indent=1))
