# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bakes the indirect light of one part (sky and lamp light plus sun that has bounced; no direct sun) for the browser. All parts are loaded.
blender -b --factory-startup -P tools/bake.py -- --part buildings [--light sky|sun] [--samples 256] [--density 12] [--size 4096]
Run it once with --light sky and once with --light sun (about a minute each, same GPU lock as render.py). Order does not matter:
the run that finds the other one's result in parts/<part>/cache/ writes
  lightmap.webp  one atlas for the part, sRGB coded, 1.0 = `max`
  lightmap.json  {"max": brightest irradiance / pi, "tiles": {object name: [x, y, width, height] in 0..1, y from the top}}
Every opaque object over 1 m with a `lightmap` UV layer gets its own tile, so copies that share a mesh each get their own light.
Bake again after a part changes shape or colour; delete the two files to go back to plain sky light."""
import argparse, json, math, pathlib, sys, time
import bpy, numpy as np, OpenImageIO as oiio
ROOT = pathlib.Path(__file__).resolve().parent.parent
a = argparse.ArgumentParser(); a.add_argument('--part', required=True); a.add_argument('--light', choices=['sky', 'sun'], default='sky')
a.add_argument('--samples', type=int, default=256); a.add_argument('--density', type=float, default=12, help='most texels per metre'); a.add_argument('--size', type=int, default=4096, help='largest sheet')
o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
part = ROOT / 'parts' / o.part; cache = part / 'cache'; cache.mkdir(exist_ok=True)

# Same scene as render.py: run its first half (GPU lock, held until this script ends; parts, stand-ins, sky, sun). This part goes first so its object names stay as exported.
others = sorted(p.parent.name for p in ROOT.glob('parts/*/part.blend') if p.parent.name != o.part)
setup, camera_half = (ROOT / 'tools/render.py').read_text().split("\nc = L['cameras']"); argv = sys.argv
sys.argv = ['render.py', '--', '--out', '-', '--parts', ','.join([o.part, *others])]
R = {'__file__': str(ROOT / 'tools/render.py')}; exec(compile(setup, 'render.py', 'exec'), R); sys.argv = argv
s, sun, background = R['s'], R['sun'], R['bg']; bpy.context.view_layer.update()

def clear(m):                 # glass, water, leaves
    return any(n.type == 'BSDF_TRANSPARENT' or n.type == 'BSDF_PRINCIPLED' and (n.inputs['Alpha'].is_linked or n.inputs['Alpha'].default_value < 1 or n.inputs['Transmission Weight'].default_value > 0) for n in m.node_tree.nodes)
def see_through(ob):          # all of it: a shopfront with panes still gets its light
    ms = [x.material for x in ob.material_slots if x.material and x.material.node_tree]; return bool(ms) and all(map(clear, ms))
def inside_out(me):           # a watertight shell too small to stand in, whose faces look inwards: a figure with the wrong winding, not a room. Cycles would bake the dark inside of it
    v = np.empty(len(me.vertices) * 3, 'f8'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v -= v.mean(0); dx, dy, dz = np.ptp(v, 0)
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
    e = np.sort(t[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); holes = (np.unique(e[:, 0].astype('i8') << 32 | e[:, 1], return_counts=True)[1] != 2).mean()
    return holes < .002 and (min(dx, dy) < 1.5 or dz < 1.9) and (np.cross(v[t[:, 0]], v[t[:, 1]]) * v[t[:, 2]]).sum() < 0
with bpy.data.libraries.load(str(part / 'part.blend')) as (src, _): names = set(src.objects)
obs = [ob for ob in s.objects if ob.name in names and ob.type == 'MESH' and 'lightmap' in ob.data.uv_layers and max(ob.dimensions) > 1 and not ob.hide_render and not see_through(ob)]
assert obs, f'no object over 1 m with a lightmap UV in {o.part}'
obs.sort(key=lambda ob: ob.name); dg = bpy.context.evaluated_depsgraph_get(); parts = []
for ob in obs:
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); me.transform(ob.matrix_world)
    if ob.matrix_world.determinant() < 0: me.flip_normals()
    if inside_out(me): print('WARNING faces point inwards (wrong winding), baked from outside all the same; fix it in the part:', ob.name); me.flip_normals()
    n = len(me.loops); uv = np.empty(n * 2, 'f4'); me.uv_layers['lightmap'].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2)
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('loops', t); A, B, C = uv[t.reshape(-1, 3)].transpose(1, 0, 2)
    flat = abs((B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1]) * (C[:, 0] - A[:, 0])).sum() / 2; area = sum(p.area for p in me.polygons)
    if flat < .001: print('WARNING lightmap UV is empty, not baked:', ob.name); continue      # one of these would take the whole sheet
    if uv.min() < -.001 or uv.max() > 1.001: print('WARNING lightmap UV outside 0..1:', ob.name)
    uv = np.clip(uv, 0, 1); lo, hi = uv.min(0), uv.max(0); used = hi - lo      # many unwraps fill only a strip of the square: only that part gets pixels
    parts.append((ob, me, uv, math.sqrt(area / max(flat, 1e-6)), math.sqrt(len(me.loop_triangles) / used.prod()), lo, hi))   # 4 and 5: metres across the whole 0..1 square; triangles along one side, if they were a square grid

GAP = 4
def pack(density, each):   # each: least pixels per triangle side, keeps small islands apart.           # shelves, tallest first; None when it does not fit
    tiles, x, y, row = {}, 0, 0, 0; full = [max(p[3] * density, p[4] * each, 12) for p in parts]      # pixels along the whole 0..1 square
    full = [min(f, (o.size - GAP) / max(p[6] - p[5])) for f, p in zip(full, parts)]; box = [np.ceil((p[6] - p[5]) * f).astype(int) for f, p in zip(full, parts)]
    for i in sorted(range(len(parts)), key=lambda i: -box[i][1]):
        w, h = map(int, box[i])
        if x + w + GAP > o.size: x, y, row = 0, y + row, 0
        if y + h + GAP > o.size: return None
        tiles[i] = (float(x + GAP // 2 - parts[i][5][0] * full[i]), float(y + GAP // 2 - (1 - parts[i][6][1]) * full[i]), float(full[i])); x += w + GAP; row = max(row, h + GAP)      # where the whole square would lie, from the top left
    return tiles
density, biggest, each = o.density, o.size, 8
for o.size in [n for n in (1024, 2048) if n < biggest] + [biggest]:      # smallest sheet that holds the wanted sharpness
    if pack(density, each): break
while not (tiles := pack(density, each)):
    if each > 3: each -= .25
    else: density *= .95; each *= .98
    assert density > .1, f'{len(parts)} objects do not fit in {o.size} px'
print(f'{len(parts)} objects, {density:.1f} texels per metre, {each:.1f} per triangle side, {o.size} px')

# one joined copy of them all, with the atlas as its UV
img = bpy.data.images.new('lightmap', o.size, o.size, float_buffer=True); img.pixels.foreach_set(np.full(o.size * o.size * 4, -1, 'f4')); done = {}   # -1 stays where nothing is baked
for m in {m for _, me, *_ in parts for m in me.materials if m}:
    c = m.copy(); done[m] = c; nt = c.node_tree; node = nt.nodes.new('ShaderNodeTexImage'); node.image = img; nt.nodes.active = node
    for n in nt.nodes:
        if n.type == 'BSDF_PRINCIPLED':        # flat normals: the viewer adds the bumps; metal has no diffuse light to record
            for k in ('Normal', 'Metallic'):
                for l in list(n.inputs[k].links): nt.links.remove(l)
            n.inputs['Metallic'].default_value = 0
copies = []
for i, (ob, me, uv, *_) in enumerate(parts):
    x, y, w = tiles[i]; uv = (uv * w + [x, o.size - y - w]) / o.size
    for l in [l for l in me.uv_layers if l.name != 'lightmap' and l.name.startswith('atlas')]: me.uv_layers.remove(l)
    layer = me.uv_layers['lightmap']; layer.uv.foreach_set('vector', uv.astype('f4').ravel()); me.uv_layers.active = layer
    if not me.materials: me.materials.append(None)
    for k, m in enumerate(me.materials):
        if m is None:
            if None not in done: g = bpy.data.materials.new('plain'); g.use_nodes = True; nd = g.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img; g.node_tree.nodes.active = nd; done[None] = g
        me.materials[k] = done[m]
    c = bpy.data.objects.new('bake', me); s.collection.objects.link(c); copies.append(c); ob.hide_render = True
bpy.ops.object.select_all(action='DESELECT')
for c in copies: c.select_set(True)
bpy.context.view_layer.objects.active = copies[0]
if len(copies) > 1: bpy.ops.object.join()
ob = bpy.context.object; ob.data.uv_layers.active = ob.data.uv_layers['lightmap']; s.render.engine = 'CYCLES'

p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dev in p.devices: dev.use = dev.type == 'METAL'
s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.diffuse_bounces = 4; s.cycles.sample_clamp_indirect = 10
s.render.bake.margin = 0; s.render.bake.use_clear = False
if o.light == 'sky': sun.hide_render = True; what = {'DIRECT', 'INDIRECT'}
else:
    background.inputs[1].default_value = 0; what = {'INDIRECT'}
    for m in bpy.data.materials:      # lamps are already in the sky pass, direct and bounced; lit here too, their bounced light would count twice
        for n in m.node_tree.nodes if m.node_tree else ():
            if n.type in ('BSDF_PRINCIPLED', 'EMISSION'):
                k = n.inputs['Emission Strength' if n.type == 'BSDF_PRINCIPLED' else 'Strength']; k.default_value = 0
                for l in list(k.links): m.node_tree.links.remove(l)
t = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter=what); print(f'baked {o.light} in {time.time() - t:.0f} s')
def fill(c, w):               # spreads the light into the empty pixels between islands (weight 0), so none of their black bleeds in
    here = c / np.maximum(w, 1e-6)
    if len(c) <= 4: return here
    half = lambda x: x.reshape(len(x) // 2, 2, -1, 2, x.shape[-1]).sum((1, 3)); up = fill(half(c), half(w)).repeat(2, 0).repeat(2, 1)
    for ax in (0, 1): q = np.pad(up, [(1, 1) if k == ax else (0, 0) for k in range(3)], 'edge'); up = (q.take(range(len(up)), ax) + 2 * up + q.take(range(2, len(up) + 2), ax)) / 4      # smooth, or filled places show as squares
    return np.where(w > 0, here, up)
px = np.empty(o.size * o.size * 4, 'f4'); img.pixels.foreach_get(px); px = px.reshape(o.size, o.size, 4)[::-1]; w = (px[..., :1] >= 0).astype('f4'); print(f'{w.mean():.0%} of the sheet used'); px = fill(px[..., :3] * w, w)   # top row first
boxes = {parts[i][0].name: [int(x + parts[i][5][0] * f), int(y + (1 - parts[i][6][1]) * f), int(np.ceil((parts[i][6][0] - parts[i][5][0]) * f)), int(np.ceil((parts[i][6][1] - parts[i][5][1]) * f))] for i, (x, y, f) in tiles.items()}   # x, y, width, height in pixels of what each object really covers
layout = json.dumps({parts[i][0].name: [x / o.size, y / o.size, w / o.size, w / o.size] for i, (x, y, w) in sorted(tiles.items())})
np.savez(cache / f'lightmap-{o.light}.npz', px=px, layout=layout)

def denoise(a):               # bakes ignore Cycles' own denoiser, so the finished sheet goes through the compositor's
    n = len(a); d = bpy.data.scenes.new('denoise'); bpy.context.window.scene = d; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); d.collection.objects.link(cam); d.camera = cam
    im = bpy.data.images.new('noisy', n, n, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
    im.pixels.foreach_set(np.concatenate([a, np.ones_like(a[..., :1])], -1)[::-1].ravel()); im.update()
    tree = d.compositing_node_group = bpy.data.node_groups.new('denoise', 'CompositorNodeTree'); tree.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    i, f, out = (tree.nodes.new(k) for k in ('CompositorNodeImage', 'CompositorNodeDenoise', 'NodeGroupOutput')); i.image = im
    tree.links.new(i.outputs[0], f.inputs[0]); tree.links.new(f.outputs[0], out.inputs[0])
    r = d.render; r.engine = 'CYCLES'; d.cycles.samples = 1; r.resolution_x = r.resolution_y = n; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = str(cache / 'denoised.exr')
    bpy.ops.render.render(write_still=True); b = oiio.ImageBuf(r.filepath).get_pixels(oiio.FLOAT)[..., :3]
    assert .9 < b.sum() / a.sum() < 1.1, 'denoising changed the light'; return np.maximum(b, 0)      # all of it: pixels that no sample reached are noise too, kept black they show as specks

other = cache / f'lightmap-{"sun" if o.light == "sky" else "sky"}.npz'
if other.exists() and str((z := np.load(other))['layout']) == layout:
    total = denoise(px + z['px'])
    lum = total @ np.array([.2126, .7152, .0722], 'f4'); got = {n: float(lum[y:y + h, x:x + ww][w[y:y + h, x:x + ww, 0] > 0].mean()) for n, (x, y, ww, h) in boxes.items() if w[y:y + h, x:x + ww].any()}; usual = float(np.median(list(got.values())))
    for n, v in sorted(got.items()):      # an inside-out, buried or doubled mesh comes out black; do not let it pass unseen
        if v < .08 * usual: print(f'WARNING nearly black after baking ({v / usual:.0%} of the usual light), look at it before using this lightmap: {n}')
    top = min(float(np.percentile(total.max(-1)[total.max(-1) > 0], 99.95)), 2.);   # lamps inside shops may clip: 8 bits must serve the shade
    v = np.clip(total / top, 0, 1)
    v = np.where(v < .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055); b = oiio.ImageBuf(np.ascontiguousarray((v * 255 + .5).astype('u1'))); b.specmod().attribute('Compression', 'webp:92')
    assert b.write(str(part / 'lightmap.webp')), b.geterror()
    (part / 'lightmap.json').write_text(json.dumps({'max': top, 'tiles': json.loads(layout)})); print('WROTE', part / 'lightmap.webp', 'max', round(top, 3))
else: print(f'now run it with --light {"sun" if o.light == "sky" else "sky"}')
