# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Palacete Ribeiro da Cunha (EmbaiXada), Praça do Príncipe Real 26: glb/palace.glb, glb/palace_far.glb. Always one Blender job of this place at a time:
/usr/bin/lockf -k parts/principe_real/cache/.blender.lock python3 tools/slot.py blender -b --factory-startup -P parts/principe_real/palace.py [-- --noexport | --shot 24,67,win,... [--scale .75] [--samples 64] [--far]]
Shape: palace_shape.py, pictures: palace_paint.py, tests without Blender: palace_test.py. The kit of parts/north and parts/buildings is imported, never changed.
Without arguments: paints what is missing, builds, checks (triangles, doubled faces, light sheets, file size), writes cache/palace/palace.blend and both glb files. --shot only draws the saved blend: cache/palace/shot-<view>.png"""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE.parent / 'north'), str(HERE.parent / 'buildings'), str(HERE)]; sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Matrix, Vector
import mesh, mats, skin
import palace_shape as S, palace_paint as K, palace_draw as D
OUT = HERE / 'cache/palace'; TEX = OUT / 'tex'; GLB = HERE / 'glb'; BLEND = OUT / 'palace.blend'
LIMIT, FAR, MB, FAR_MB = 90_000, 3_000, 6.0, .4
PLAN = Matrix(((S.EX[0], S.EY[0], 0, S.ORIGIN[0]), (S.EX[1], S.EY[1], 0, S.ORIGIN[1]), (0, 0, 1, 0), (0, 0, 0, 1)))
DEEP = ('window', 'towerwin', 'triple', 'entrance', 'balcony', 'balcony_tower', 'mouldings', 'column', 'turret', 'pier')      # dirt gathers in their hollows

def materials():
    own = lambda k, *a, **q: mats._material('pr_' + k, *a, tex=TEX, **q); M = {'walls': own('walls', rough=.9, img='walls', tint=True), 'stone': own('stone', rough=.84, img='pale', tint=True), 'crust': own('crust', rough=.95, img='crust', tint=True), 'dome': own('dome', rough=.85, img='dome'),
        'rooms': own('rooms', rough=.9, img='rooms'), 'roof': own('roof', rough=.92, img='roof', tint=True), 'wood': own('wood', rough=.48, tint=True), 'glass': own('glass', (.05, .06, .065), .03, ior=2.1, alpha=.30)}
    M['glass'].node_tree.nodes['Principled BSDF'].inputs['Specular Tint'].default_value = (.999, .999, .999, 1)      # or the exporter leaves the ior out
    n, l = M['crust'].node_tree.nodes, M['crust'].node_tree.links; t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(TEX / 'pale_n.webp'), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; k = n.new('ShaderNodeNormalMap'); l.new(t.outputs[0], k.inputs['Color']); l.new(k.outputs[0], n['Principled BSDF'].inputs['Normal']); return M
def uv(mat):
    def f(c, n): a = np.abs(n).argmax(1)[:, None]; return np.where(a == 0, c[:, [1, 2]], np.where(a == 1, c[:, [0, 2]], c[:, [1, 0]])) / 2.4
    return f
def round_off(me):
    """The tower's wall is a true cylinder to the light, however its triangles run round the windows."""
    n = len(me.loops); i = np.empty(n, int); me.loops.foreach_get('vertex_index', i); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)[i, :2] - S.C; nr = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)
    r = np.linalg.norm(v, axis=1); u = np.c_[v / np.maximum(r, 1e-6)[:, None], np.zeros(n)]; k = (np.abs(r - S.RW - .025) < .03) & (np.abs((np.degrees(np.arctan2(-v[:, 1], -v[:, 0])) - 45)) < S.AS + .1) & ((u * nr).sum(1) > .8); nr[k] = u[k]; me.normals_split_custom_set(nr.tolist()); print('ROUND', int(k.sum()), 'corners of the tower')
def put(name, m, places, coll, M):
    big = max(np.ptp(np.array(m.v), axis=0)) > 1 and not set(m.m) <= {'glass', 'rooms', 'far'}; ob = mesh.build(m, 'pr_' + name, coll, M, uv, lightmap=big); me = ob.data
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=.71); me.update(); me.calc_loop_triangles(); obs = [ob]
    if name == 'walls': round_off(me)
    for i, (X, Y, z, a) in enumerate(places):
        if i: ob = bpy.data.objects.new(f'pr_{name}_{i + 1}', me); coll.objects.link(ob); obs.append(ob)
        ob.matrix_world = PLAN @ Matrix.Translation((X, Y, z)) @ Matrix.Rotation(a, 4, 'Z')
    return obs, len(me.loop_triangles)
def pixels(f): im = bpy.data.images.load(str(f)); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); w, h = im.size; bpy.data.images.remove(im); return a.reshape(h, w, 4)[..., :3]
def build(write=True):
    from build import doubled, export, sheet      # the kit's checks and its safe export
    bpy.ops.wm.read_factory_settings(use_empty=True); near, far = (bpy.data.collections.new(k) for k in ('palace', 'palace_far')); [bpy.context.scene.collection.children.link(c) for c in (near, far)]
    K.paint(TEX); pieces = S.build(); M = materials(); obs, total = [], 0
    for name, m, _ in pieces:
        if name in DEEP: skin.hollows(m, reach=.25, dark=.55, rays=14)
    for name, m, places in pieces: o, n = put(name, m, places, near, M); obs += o; total += n * len(places); print(f'{name:16}{n:7} x{len(places):3} ={n * len(places):7}')
    used = {s.material.name for o in obs for s in o.material_slots}; print('TRIANGLES', total, 'of', LIMIT, 'MATERIALS', len(used), 'of 12'); assert total <= LIMIT and len(used) <= 12
    K.far(TEX, pieces, {k: pixels(TEX / f'{f}_c.webp') for k, f in K.FILES.items()}); F = {'far': mats._material('pr_far', rough=.9, img='far', tex=TEX)}; f, n = put('far', S.light(), [(0, 0, 0, 0)], far, F); print('FAR', n, 'of', FAR); assert n <= FAR
    bpy.context.view_layer.update(); two = doubled(obs); print('IN ONE PLANE', round(sum(q[0] for q in two), 2), 'm2', *two[:20], sep='\n  '); sheets = {o.data.name: sheet(o.data) for o in obs if 'lightmap' in o.data.uv_layers}; print('LIGHT SHEETS', len(sheets), 'overlapping', {k: round(float(v[1]), 4) for k, v in sheets.items() if v[1] > .001 or not v[2]})
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True)
    if write:
        GLB.mkdir(exist_ok=True)
        for coll, file, mb in ((near, 'palace.glb', MB), (far, 'palace_far.glb', FAR_MB)):      # the exporter takes the whole file: leave the other one out
            other = far if coll is near else near; bpy.context.scene.collection.children.unlink(other); export(GLB / file, mb); bpy.context.scene.collection.children.link(other)
def shot(views, scale, samples, far):
    """The views of the photos (fitted cameras) and free ones (palace_test.VIEWS), in the light of tools/render.py."""
    bpy.ops.wm.open_mainfile(filepath=str(BLEND)); s = bpy.context.scene; cams = json.loads((OUT / 'cams.json').read_text()); [setattr(bpy.data.collections[k], 'hide_render', (k == 'palace') == far) for k in ('palace', 'palace_far')]
    g = S.street(); me = bpy.data.meshes.new('street'); me.from_pydata(g.v, [], g.f); o = bpy.data.objects.new('street', me); o.matrix_world = PLAN; s.collection.objects.link(o); m = bpy.data.materials.new('street'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.27, .255, .23, 1); me.materials.append(m)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(json.loads((ROOT / 'layout.json').read_text())['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); nt.nodes['Background'].inputs[1].default_value = .06
    grey, mix = nt.nodes.new('ShaderNodeRGBToBW'), nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[0].default_value = .4; nt.links.new(sky.outputs[0], grey.inputs[0]); nt.links.new(sky.outputs[0], mix.inputs[6]); nt.links.new(grey.outputs[0], mix.inputs[7]); nt.links.new(mix.outputs[2], nt.nodes['Background'].inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(q, 'use', q.type == 'METAL') for q in p.devices]
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = samples; s.cycles.time_limit = 45; s.cycles.use_denoising = True; v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.sensor_width = 36; cam.data.clip_end = 1000; A = np.array(PLAN)[:3, :3]
    for k in views:
        if k in cams: (eye, R), f, sh, cx, (W, H) = D.axes(cams[k]), 1000 * cams[k][6], 1000 * cams[k][7], 1000 * cams[k][8], S.PHOTOS[k]
        else: (eye, R, f, sh, cx), (W, H) = S.VIEWS[k]
        e = A @ eye + (*S.ORIGIN, 0); right, down, fwd = (A @ q for q in R); cam.matrix_world = Matrix([[right[i], -down[i], -fwd[i], e[i]] for i in range(3)] + [[0, 0, 0, 1]]); cam.data.lens = f * 36 / W; cam.data.shift_x = -cx / W; cam.data.shift_y = sh / W; r.resolution_x, r.resolution_y = int(W * scale), int(H * scale)
        r.filepath = str(OUT / f"shot-{k}{'-far' if far else ''}.png"); bpy.ops.render.render(write_still=True); print('SHOT', r.filepath, flush=True)

if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; value = lambda k, d: arg[arg.index(k) + 1] if k in arg else d
    if '--shot' in arg: shot(value('--shot', '24').split(','), float(value('--scale', .75)), int(value('--samples', 64)), '--far' in arg)
    else: build('--noexport' not in arg)
