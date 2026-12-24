# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Clay previews of one figure: blender -b --factory-startup -P preview.py -- <figure[,figure]> <out prefix> [voxel mm] [views, e.g. face:3,hands:3,skirt:0,tail:0,photos:0] [photo folder]
Writes <prefix><figure>.png (six sides) and <prefix><figure>_<view>.png for each view the figure names with Sculpt.view: rebuilt in a ball at its own voxel size
(the face without the shell, so nothing covers it), or with 0 mm a view of the whole model as built (skirt, tail).
Angles: 0 is the front, 90 the figure's left side, 180 the back, 270 its right side; a close-up angle is (turn, degrees from above).
photos:0 (or one key of PHOTO, e.g. 231S:0) renders the clay through the fitted camera of each photo, standing where the fountain puts it: <prefix><figure>_<key>.png, transparent, no photo in it.
With a photo folder (reference/refs) it also writes <prefix><figure>_<key>_cmp.jpg: photo crop, clay at the same scale, our outline and landmarks on the photo. Those hold photo pixels
and are refused inside the project. With them it prints OFF: how far each landmark is from where TARGET has it in that photo, in cm."""
import math, pathlib, sys, time
import bpy, numpy as np
from mathutils import Matrix
sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.dont_write_bytecode = True
a = sys.argv[sys.argv.index('--') + 1:]; h = float(a[2]) / 1000 if len(a) > 2 else .008; t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; import figures
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.location = (0, -20, 0); cam.rotation_euler = (math.pi / 2, 0, 0)
s.render.engine = 'BLENDER_WORKBENCH'; d = s.display.shading; d.light = 'STUDIO'; d.show_cavity = True; d.cavity_type = 'BOTH'; d.show_shadows = True; d.shadow_intensity = .35; s.display.light_direction = (-.5, .5, .7); s.world = bpy.data.worlds.new('w')
d.color_type = 'SINGLE'; d.single_color = (.62, .62, .60)

def shot(b, path, az, c=None, size=None, cols=3, px=640):
    P = b.parts(); n = np.cumsum([0] + [len(v) for v, _ in P]); v = np.vstack([v for v, _ in P]); q = np.vstack([q + k for (_, q), k in zip(P, n)])
    if c is not None and not b.ball and len(az) > 1: q = q[(np.linalg.norm(v[q] - np.asarray(c), axis=2) < size * .5).all(1)]      # a close-up of the whole model shows a ball of it
    print('MESH', path, len(q), 'quads', v.min(0).round(2), v.max(0).round(2), round(time.time() - t0, 1), 's', flush=True)
    me = bpy.data.meshes.new('f'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype(np.int32).ravel())
    me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(55))
    if c is None: c, size = (v.min(0) + v.max(0)) / 2, (v.max(0) - v.min(0)).max() * 1.04
    rows = math.ceil(len(az) / cols); obs = []
    for o in s.objects: o.hide_render = o is not cam
    for i, z in enumerate(az):
        z, el = z if isinstance(z, tuple) else (z, 0); o = bpy.data.objects.new('o', me); s.collection.objects.link(o); obs.append(o); r, e = math.radians(-z), math.radians(el)
        R = np.array([[1, 0, 0], [0, math.cos(e), -math.sin(e)], [0, math.sin(e), math.cos(e)]]) @ np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
        o.rotation_mode = 'ZYX'; o.rotation_euler = (e, 0, r); o.location = np.array([(i % cols - (cols - 1) / 2) * size, 0, ((rows - 1) / 2 - i // cols) * size]) - R @ np.asarray(c)
    cam.data.ortho_scale = size * cols; s.render.resolution_x, s.render.resolution_y = cols * px, rows * px; s.render.filepath = path; bpy.ops.render.render(write_still=True)
    for o in obs: bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me)

from quick import PHOTO, PLACE, CX, CY, RAD, TOP, MARK, TARGET      # the photos' cameras, where the figures stand, and where the landmarks are in the photos

def pixels(img): w, h = img.size; a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1]
def resize(c, h, w):
    yy = (np.arange(h) + .5) * c.shape[0] / h - .5; xx = (np.arange(w) + .5) * c.shape[1] / w - .5; y0 = np.clip(np.floor(yy).astype(int), 0, c.shape[0] - 2); x0 = np.clip(np.floor(xx).astype(int), 0, c.shape[1] - 2)
    fy = np.clip(yy - y0, 0, 1)[:, None, None]; fx = np.clip(xx - x0, 0, 1)[None, :, None]; return (c[y0][:, x0] * (1 - fx) + c[y0][:, x0 + 1] * fx) * (1 - fy) + (c[y0 + 1][:, x0] * (1 - fx) + c[y0 + 1][:, x0 + 1] * fx) * fy

def photo(b, name, keys, pre, refs=None):
    """The clay seen by the camera of a photo, cropped round the figure; with refs also the sheet photo / clay / outline and landmarks on the photo."""
    P = b.parts(); n = np.cumsum([0] + [len(v) for v, _ in P]); v = np.vstack([v for v, _ in P]); q = np.vstack([q + k for (_, q), k in zip(P, n)])
    me = bpy.data.meshes.new('f'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype(np.int32).ravel())
    me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(55))
    for o in s.objects: o.hide_render = True
    o = bpy.data.objects.new('o', me); s.collection.objects.link(o); pc = bpy.data.objects.new('p', bpy.data.cameras.new('p')); s.collection.objects.link(pc); r = s.render; keep = s.camera; s.camera = pc; r.film_transparent = True
    for key in keys:
        ph, W, H, x, y, z, hd, pt, f = PHOTO[name][key]; t = math.radians(dict(E=0, N=90, W=180, S=270)[key[-1]]); rz = t - math.pi / 2 + math.radians(PLACE[name]); at = np.array([CX + RAD * math.cos(t), CY + RAD * math.sin(t), TOP])
        hd, pt = math.radians(hd), math.radians(pt); d = np.array([math.cos(hd) * math.cos(pt), math.sin(hd) * math.cos(pt), math.sin(pt)]); rt = np.array([math.sin(hd), -math.cos(hd), 0]); up = np.cross(rt, d); eye = np.array([x, y, z])
        def px(p): w = np.asarray(p, float) - eye; return np.array([W / 2 + f * (w @ rt) / (w @ d), H / 2 - f * (w @ up) / (w @ d)])
        Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]]); o.location = at; o.rotation_euler = (0, 0, rz)
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = rt, up, -d, eye; pc.matrix_world = Matrix(M); pc.data.sensor_fit = 'HORIZONTAL'; pc.data.sensor_width = 36; pc.data.lens = f * 36 / W; pc.data.clip_start = .5; pc.data.clip_end = 200
        base, top = px(at), px(at + (0, 0, 1.65)); m = (base[1] - top[1]) / 1.65; box = [int(base[0] - 1.15 * m), int(top[1] - .35 * m), int(base[0] + 1.15 * m), int(base[1] + .25 * m)]; zoom = max(1, round(1000 / (box[3] - box[1])))      # m: px per metre at the figure
        r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, zoom * 100; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0] / W, box[2] / W, 1 - box[3] / H, 1 - box[1] / H
        r.filepath = f'{pre}_{key}.png'; r.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True); mk = {k: (px(at + Rz @ np.asarray(p)) - box[:2]) * zoom for k, p in b.land.items()}
        print('PHOTO', name, key, 'px per m', round(m * zoom), 'zoom', zoom, 'crop', box, {k: (p / zoom + box[:2]).round(0) for k, p in mk.items()}, flush=True)
        print('OFF cm', name, key, {k: round(float(np.linalg.norm(mk[k] / zoom + box[:2] - t)) / m * 100) for k, t in TARGET[name].get(key, {}).items()}, flush=True)
        if refs:
            out = pathlib.Path(r.filepath[:-4] + '_cmp.jpg').resolve(); assert pathlib.Path(__file__).resolve().parents[2] not in out.parents, 'sheets with photo pixels stay out of the project'
            im = bpy.data.images.load(r.filepath); c = pixels(im); bpy.data.images.remove(im); h, w = c.shape[:2]; im = bpy.data.images.load(str(pathlib.Path(refs) / f'{ph:03d}.jpg')); pp = pixels(im)[box[1]:box[3], box[0]:box[2], :3]; bpy.data.images.remove(im); pp = resize(pp, h, w)
            al = c[..., 3] > .5; inner = al.copy()
            for ax in (0, 1):
                for sh in (-2, 2): inner &= np.roll(al, sh, ax)
            clay = c[..., :3] * c[..., 3:] + .16 * (1 - c[..., 3:]); over = pp.copy(); over[al & ~inner] = (1, .9, 0)
            for k, p in mk.items():
                i, j = int(p[1]), int(p[0])
                for pan in (clay, over): pan[max(i - 7, 0):i + 8, max(j - 1, 0):j + 2] = MARK[k]; pan[max(i - 1, 0):i + 2, max(j - 7, 0):j + 8] = MARK[k]
            tick = (np.arange(h) % max(int(m * zoom / 10), 1) < 2)[:, None] & (np.arange(w) < 10)[None]; over[tick] = (1, 1, 1)      # ticks every 10 cm down the left edge
            sheet = np.hstack([pp, clay, over]); im = bpy.data.images.new('s', sheet.shape[1], h, alpha=False); im.pixels.foreach_set(np.dstack([sheet, np.ones(sheet.shape[:2])])[::-1].astype(np.float32).ravel())
            im.filepath_raw = str(out); im.file_format = 'JPEG'; im.save(); bpy.data.images.remove(im)
    r.use_border = r.use_crop_to_border = r.film_transparent = False; r.resolution_percentage = 100; r.image_settings.color_mode = 'RGB'; s.camera = keep; bpy.data.objects.remove(o); bpy.data.objects.remove(pc); bpy.data.meshes.remove(me)

for name in a[0].split(','):
    pre = a[1] + name; b = getattr(figures.module(name), name)(h); shot(b, pre + '.png', [0, 60, 120, 180, 240, 300])
    print('MARKS', {k: np.round(v, 3) for k, v in b.marks.items()}, 'LAND', {k: np.round(v, 3) for k, v in b.land.items()})
    for spec in (a[3].split(',') if len(a) > 3 else []):      # 0 mm: a view of the model as built; otherwise rebuilt in a ball at that voxel size
        nm, mm = spec.split(':')
        if nm == 'photos' or nm in PHOTO[name]: photo(b, name, list(PHOTO[name]) if nm == 'photos' else [nm], pre, a[4] if len(a) > 4 else None); continue
        if nm not in b.views: continue
        *c, size, az = b.views[nm]; shot(getattr(figures.module(name), name)(float(mm) / 1000, crop=(*c, size), bare=nm == 'face', like=b) if float(mm) else b, f'{pre}_{nm}.png', az, c, size, cols=min(3, len(az)), px=640 if len(az) > 1 else 1280)
print('DONE', round(time.time() - t0, 1), 's')
