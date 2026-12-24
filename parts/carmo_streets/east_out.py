# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""East row: paints the two wall pictures (tex.facade of parts/buildings plus a soft shade rendered straight on), pictures of the shop rooms, materials -> east.blend, east.glb. Started by east.py; `-- quick` small pictures, `-- walls` keeps the shop rooms of the last run.
A room is five plain faces that carry one picture taken from the pavement; the goods stand as a second, cut-out picture 30 cm behind the pane, taken from the same eye."""
import math, random, sys
import bpy, numpy as np, tex
from slim import slim, public
from mathutils import Vector
from mesh import Mesh, box, lathe, tube, ball
from pathlib import Path
CARD = -.30      # the goods stand this far behind the pane
HERE = Path(__file__).resolve().parent; T = HERE / 'tex'; C = HERE / 'cache'
NAME = 'east'      # first part of every file; east2.py sets its own
W, HT = 4096, 2048; UP, ST = 73, 111      # pixels per metre
UPPER, STREET, SLOT = {}, {}, {}      # house -> (x, y in pixels, z0, height in m)
SIZE = dict(stone=1.9, wall=2.4)
def layout(HS):
    x = 4
    for h in HS[1:5]: UPPER[h.k] = (x, 4, h.zs, h.top + (1.5 if h.k in ('E2', 'E3') else .3) - h.zs); x += int(h.ln * UP) + 5
    y = 4 + int(max(v[3] for v in UPPER.values()) * UP) + 6; UPPER['E1'] = (4, y, HS[0].zs, 16.0 - HS[0].zs); UPPER['E5s'] = (4 + int(23.5 * UP) + 8, y, 9.6, 12.7); y = 4      # E5s: cut to what fits
    for row in (('E1',), ('E2', 'E3'), ('E4', 'E5')):
        x = 4; hs = [h for h in HS if h.k in row]; t = max(h.zs - min(h.z) + .9 for h in hs)
        for h in hs: z0 = min(h.z) - .9; STREET[h.k] = (x, y, z0, h.zs - z0); x += int(h.ln * ST) + 5
        if row[0] == 'E1': STREET['E5s'] = (x, y, 4.9, 4.7)
        y += int(t * ST) + 5
    print('pictures end at', y, max(v[1] + v[3] * UP for v in UPPER.values()), 'of', HT)
def sheet_uv(h, c, n, zm):      # flat on the wall; faces that turn away read the picture by their depth
    a = np.abs(n); d = c[:, 0]; y = c[:, 1] + (a[:, 1] > .8) * d * np.where(c[:, 1] > h.ln / 2, -1, 1); z = c[:, 2] - (a[:, 2] > .8) * d * np.where(n[:, 2] > 0, 1, -1) * .5; up = zm > h.zs
    q = np.zeros((len(c), 2))
    for m, (x, yy, z0, ht), k in ((up, UPPER[h.k], UP), (~up, STREET[h.k], ST)):
        q[m, 0] = x + np.clip(y[m], .01, min(h.ln, (W - x) / k) - .01) * k; q[m, 1] = yy + np.clip(z[m] - z0, .01, ht - .01) * k
    return q / (W, HT)
def material(name, rough=.6, metal=0., col=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if col: b.inputs['Base Color'].default_value = (*col, 1)
    return m, m.node_tree, b
def pic(nt, f, data=False, uv='UVMap'):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = f if not isinstance(f, (str, Path)) else bpy.data.images.load(str(T / f) if isinstance(f, str) else str(f), check_existing=True); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; q = nt.nodes.new('ShaderNodeUVMap'); q.uv_map = uv; nt.links.new(q.outputs[0], n.inputs[0]); return n
def bump(nt, b, f, k, uv): q = nt.nodes.new('ShaderNodeNormalMap'); q.uv_map = uv; q.inputs['Strength'].default_value = k; nt.links.new(pic(nt, f, True, uv).outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal'])
def tinted(nt, b, src=None):
    v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; o = v.outputs[0]
    if src: x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(src, x.inputs[6]); nt.links.new(o, x.inputs[7]); o = x.outputs[2]
    nt.links.new(o, b.inputs['Base Color'])
PLAIN = dict(white=((.60, .60, .57), .42), iron=((.012, .013, .014), .62), green=((.012, .050, .036), .40), greeniron=((.010, .052, .037), .58), grey=((.36, .36, .34), .5), opal=((.75, .70, .58), .3), lampglass=((.55, .58, .56), .08))
def materials():
    M = {}
    for n, rough, f, k in (('stone', .78, 'stone2_normal.webp', .8), ('wall', .9, 'plaster_normal.webp', .8)):
        for z in ('up', 'st'): m, nt, b = material(f'east_{n}_{z}', rough); nt.links.new(pic(nt, f'{NAME}_{z}.webp').outputs[0], b.inputs['Base Color']); bump(nt, b, f, k, 'detail'); M[n, z] = m
    for n, rough in (('tile1', .22), ('tile2', .24), ('clay', .88)): m, nt, b = material('east_' + n, rough); tinted(nt, b, pic(nt, f'east_{n}.webp').outputs[0]); M[n] = m
    for n, (c, q) in PLAIN.items(): M[n] = material('east_' + n, q, col=c)[0]
    m, nt, b = material('east_paint', .5); tinted(nt, b); M['tint'] = m
    m, nt, b = material('east_pane', .05); b.inputs['IOR'].default_value = 1.75; nt.links.new(pic(nt, HERE.parent / 'buildings/tex/interiors_c.webp').outputs[0], b.inputs['Base Color']); M['pane'] = m
    m, nt, b = material('carmo_shopglass', .04); b.inputs['Base Color'].default_value = (.02, .025, .025, 1); b.inputs['Alpha'].default_value = .10; m.surface_render_method = 'BLENDED'; M['glass'] = m
    for n, e in (('rooms', .85), ('goods', .75)):
        m, nt, b = material('carmo_east_' + n, 1.); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; q = pic(nt, f'{NAME}_{n}.webp'); nt.links.new(q.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = e; M[n] = m
        if n == 'goods': t = nt.nodes.new('ShaderNodeMath'); t.operation = 'ROUND'; nt.links.new(q.outputs[1], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Alpha'])
    for n, m in M.items(): m.use_backface_culling = n != 'clay'      # eaves are seen from below
    for n in list(M):      # thin sheets seen from both sides
        if n in ('iron', 'greeniron', 'tint', 'white'): q = M[n].copy(); q.name = M[n].name + '_thin'; q.use_backface_culling = False; M[n + '+'] = q
    return M
def build(name, parts, M, shade=None, light=False, uvs=True, col=True, smooth=None):
    """parts: [(house, Mesh)] -> one object. shade: house -> (function of u, z) for the corner colours of tiled walls"""
    V, F, MT, S, UV, DE, CO = [], [], [], [], [], [], []; n0 = 0
    for h, k in parts:
        if not k.f: continue
        v = np.array(k.v, float); cnt = np.array([len(f) for f in k.f]); vi = np.concatenate([np.array(f) for f in k.f]); st = np.r_[0, np.cumsum(cnt)[:-1]]; pol = np.repeat(np.arange(len(cnt)), cnt); a = v[vi[st]]; nrm = np.zeros((len(cnt), 3))
        for i in range(max(cnt) - 2): w = cnt > i + 2; nrm[w] += np.cross(v[vi[st[w] + i + 1]] - a[w], v[vi[st[w] + i + 2]] - a[w])
        nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12; c = v[vi]; n = nrm[pol]; zm = (np.add.reduceat(c[:, 2], st) / cnt); mt = np.array(k.m)
        uv = sheet_uv(h, c, n, zm[pol]) if uvs else np.zeros((len(vi), 2)); ax = np.abs(n).argmax(1)[:, None]; de = np.where(ax == 0, c[:, [1, 2]], np.where(ax == 1, c[:, [0, 2]], c[:, [1, 0]])) + (sum(map(ord, h.k)) % 7) * .31; t = np.array(k.t, float)
        for q in ('tile1', 'tile2'): w = (mt == q)[pol]; uv[w] = c[w][:, [1, 2]] / .60; de[w] = 0
        if shade is not None: q = np.isin(mt, ('tile1', 'tile2')); vv = np.unique(np.concatenate([np.array(f) for f, z in zip(k.f, q) if z])) if q.any() else []; [t.__setitem__(i, shade[h.k](v[i, 1], v[i, 2])) for i in vv]
        for i, u in k.uv.items(): uv[st[i]:st[i] + cnt[i]] = u; de[st[i]:st[i] + cnt[i]] = u
        for q in ('stone', 'wall'): de[(mt == q)[pol]] /= SIZE[q]
        V.append(h.world(v)); F += [[n0 + i for i in f] for f in k.f]; MT += [(m, 'up' if z > h.zs else 'st') if m in ('stone', 'wall') else m for m, z in zip(k.m, zm)]; S += k.s; UV.append(uv); DE.append(de); CO.append(t); n0 += len(v)
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], F); names = list(dict.fromkeys(MT)); [me.materials.append(M[n]) for n in names]; ix = {n: i for i, n in enumerate(names)}; me.polygons.foreach_set('material_index', [ix[m] for m in MT]); me.polygons.foreach_set('use_smooth', S)
    if uvs: me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(UV).ravel())
    if light: me.uv_layers.new(name='detail').data.foreach_set('uv', np.concatenate(DE).ravel())
    if col: a = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER'); vi = np.concatenate([np.array(f) for f in F]); a.data.foreach_set('color', np.c_[np.concatenate(CO)[vi], np.ones(len(vi))].clip(0, 1).ravel())
    me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def cycles(samples, res, film=False):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; s.cycles.device = 'GPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = res; s.render.film_transparent = film; s.view_settings.view_transform = 'Raw' if not film and film is not None else 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; return s
def shot(f): s = bpy.context.scene; s.render.filepath = str(f); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(str(f)); im.colorspace_settings.name = 'Non-Color'; a = np.empty(len(im.pixels), 'f4'); im.pixels.foreach_get(a); w, h = im.size; bpy.data.images.remove(im); return a.reshape(h, w, 4)
def empty(): bpy.ops.wm.read_factory_settings(use_empty=True); w = bpy.data.worlds.new('w'); w.use_nodes = True; bpy.context.scene.world = w; return w.node_tree.nodes['Background'].inputs
def simple(name, m, col, cam=True, loc=(0, 0, 0)): me = bpy.data.meshes.new(name); me.from_pydata(m.v, [], m.f); me.materials.append(col); me.polygons.foreach_set('use_smooth', m.s); o = bpy.data.objects.new(name, me); o.location = loc; o.visible_camera = cam; bpy.context.scene.collection.objects.link(o); return o
def shades(HS, quick):
    """Soft shade of every front, looked at straight on: 1 = open wall"""
    out = {}
    for h in HS:
        bg = empty(); bg[0].default_value = (1, 1, 1, 1); white = material('w', 1., col=(.75, .75, .75))[0]; simple('m', h.m, white); simple('a', h.air, white, False); f = Mesh(); f.add([(0, -9, h.g(0) - .3), (0, h.ln + 9, h.g(h.ln) + .3), (9, h.ln + 9, h.g(h.ln) + .3), (9, -9, h.g(0) - .3)], [[0, 1, 2, 3][::-1]], 'x'); simple('f', f, material('g', 1., col=(.45, .45, .45))[0]); s0 = Mesh()
        [box(s0, -8, -.01, a, b, -5, h.top, 'x', back=True) for a, b in ((-9, 0), (h.ln, h.ln + 9))]; simple('s', s0, white)
        cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.scene.collection.objects.link(cam); cam.data.type = 'ORTHO'; bpy.context.scene.camera = cam; cam.rotation_euler = Vector((-1, 0, 0)).to_track_quat('-Z', 'Y').to_euler()
        for z, (x, y, z0, ht), k in (('up', UPPER[h.k], UP), ('st', STREET[h.k], ST)):
            q = 2 if quick else 1; res = (int(h.ln * k) // q, int(ht * k) // q); cam.location = (20, h.ln / 2, z0 + ht / 2); cam.data.ortho_scale = max(h.ln, ht); s = cycles(24 if quick else 64, res); a = shot(C / f'{NAME}_shade_{h.k}_{z}.png')[..., 0]; out[h.k, z] = np.repeat(np.repeat(a, q, 0), q, 1)
        ref = np.percentile(out[h.k, 'up'], 80); print(h.k, 'open wall', round(float(ref), 3)); out[h.k, 'up'] = out[h.k, 'up'] / ref; out[h.k, 'st'] = out[h.k, 'st'] / ref
    return out
def save(a, name, q):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=a.shape[2] == 4); im.alpha_mode = 'CHANNEL_PACKED' if a.shape[2] == 4 else 'NONE'; im.pixels.foreach_set((a if a.shape[2] == 4 else np.dstack([a, np.ones((h, w), 'f4')])).clip(0, 1).astype('f4').ravel()); im.filepath_raw = str(T / f'{name}.webp'); im.file_format = 'WEBP'; im.save(quality=q); bpy.data.images.remove(im)
def paint(HS, SH):
    store = {}; tex.PH = HERE.parent / 'buildings/cache/ph'; tex.save = lambda a, n, q=0: store.__setitem__(n, np.asarray(a, 'f4')); P = {z: np.full((HT, W, 3), .5, 'f4') for z in ('up', 'st')}; tones = {}
    for i, h in enumerate(HS):
        for z, (x, y, z0, ht), k in (('up', UPPER[h.k], UP), ('st', STREET[h.k], ST)):
            w, hh = int(h.ln * k), int(ht * k); store.clear(); tex.facade('x', 0, h.ln, z0, z0 + ht, w, hh, h.plaster, h.ops, 40 + i); c = store['facade_x_c'][..., :3]; s = SH[h.k, z]; s = s[:hh, :w]; s = np.pad(s, ((0, hh - s.shape[0]), (0, w - s.shape[1])), 'edge')
            old, soft = dict(E1=(.27, .5), E2=(1.0, .15), E3=(.12, 1), E4=(.4, .6), E5=(.5, .6), E5s=(.6, .8), E6=(.3, .5), E6n=(.4, .7), E8=(.12, 1), E8a=(.12, 1))[h.k];      # age, and how much of it is clouds: the photos show run-off under ledges, not clouds (REVIEW3, 5)
            big = tex.fbm(hh, w, 1.5, 1, 70 + i); fine = tex.fbm(hh, w, 1.0, 8, 90 + i); run_ = tex.fbm(hh, w, 1.4, 1, 95 + i); run_ = np.repeat(run_[:1], hh, 0) * (1.1 - .5 * soft) + .5 * soft * big
            old *= .5 if z == 'st' else 1; c = c * (np.clip(s, .16, 1.06) ** (.6 if z == 'st' else .85))[..., None]; g = np.clip(.10 * soft * big + .05 * fine + .10 * np.clip(run_ - .3, 0, 2), -.12, .5) * old; c = c * (1 - g[..., None] * np.array((.9, 1., 1.12)))
            hollow = np.clip(.75 - s, 0, .5) * old; c = c * (1 - hollow[..., None] * np.array((.35, .42, .5)))      # dirt stays where rain does not reach
            x1 = min(W, x + w); y1 = min(HT, y + hh); P[z][y:y1, x:x1] = c[:y1 - y, :x1 - x]; P[z][y - 3:y, x:x1] = c[0, :x1 - x]; P[z][y1:y1 + 3, x:x1] = c[y1 - y - 1, :x1 - x]
            if z == 'up': tones[h.k] = (lambda s, z0, k, h, big: lambda u, zz: tuple(float(np.clip(np.median(s[max(0, int((zz - z0) * k) - 5):int((zz - z0) * k) + 6, max(0, int(u * k) - 5):int(u * k) + 6]) if s[max(0, int((zz - z0) * k) - 5):int((zz - z0) * k) + 6, max(0, int(u * k) - 5):int(u * k) + 6].size else 1, .3, 1) * (.96 + .05 * math.sin(u * 1.3 + zz) - .10 * math.exp(-abs(zz - 19.6) / .8))) * v for v in (1., .99, .97)))(s, z0, k, h, big)
    for z, a in P.items(): save(a, NAME + '_' + z, 80); print(z, 'mean', a.mean((0, 1)).round(3))
    return tones
def tiles():
    n = 512; r = np.random.default_rng(5); y, x = np.mgrid[0:n, 0:n] / n * 4; i, j = x.astype(int) % 4, y.astype(int) % 4; u, v = x % 1 - .5, y % 1 - .5; e = np.minimum(.5 - abs(u), .5 - abs(v)); tone = r.normal(0, 1, (4, 4))[j, i][..., None]; f = tex.fbm(n, n, 1.2, 3, 8)[..., None]; sm = tex.smooth
    blue, pale = np.array((.225, .285, .43)), np.array((.62, .64, .66)); a = np.arctan2(v, u); q = np.hypot(u, v)      # tile1: from afar a blue-grey weave: a dark eight-leaved flower, corners that join into rings
    fl = np.maximum(sm(.03, -.03, q - .20 - .11 * np.cos(4 * a)), sm(.02, -.02, abs(np.hypot(abs(u) - .5, abs(v) - .5) - .29) - .055)); fl = np.maximum(fl, sm(.02, -.02, np.hypot(abs(u) - .5, abs(v) - .5) - .12)); fl = np.maximum(fl * (q > .055), sm(.01, -.01, abs(abs(u) - abs(v)) - .018) * (q > .30)); c = pale + fl[..., None] * (blue - pale); c = c * (1 + .035 * tone + .02 * f); c *= 1 - .30 * sm(.016, .006, e)[..., None]; save(c.astype('f4'), 'east_tile1', 84)
    d = abs(u) + abs(v); fl = np.maximum(sm(.02, -.02, abs(d - .40) - .035), sm(.02, -.02, d - .16)); fl = np.maximum(fl, sm(.02, -.02, np.hypot(abs(u) - .5, abs(v) - .5) - .13)); pale, blue = np.array((.70, .71, .69)), np.array((.40, .47, .53)); c = pale + fl[..., None] * (blue - pale); c = c * (1 + .03 * tone + .02 * f); c *= 1 - .28 * sm(.016, .006, e)[..., None]; save(c.astype('f4'), 'east_tile2', 84)
    # canal tiles: 8 columns, 4 courses of 40 cm
    y, x = np.mgrid[0:n, 0:n] / n; i, j = (x * 8).astype(int) % 8, (y * 4).astype(int) % 4; t = r.normal(0, 1, (4, 8))[j, i]; v = y * 4 % 1; u = x * 8 % 1; g = tex.fbm(n, n, 1.4, 2, 9); base = np.array((.60, .285, .185))[None, None] * (1 + .13 * t + .07 * g)[..., None]; dark = (r.random((4, 8)) < .16)[j, i]; base = np.where(dark[..., None], base * (.62, .74, .82), base)
    pan = np.clip(1 - np.minimum(u, 1 - u) / .20, 0, 1); base *= (1 - .55 * pan ** 1.5)[..., None]; base *= (1 - .55 * sm(.93, .99, v) - .18 * sm(.10, 0, v))[..., None]; lich = sm(1.3, 2.2, g + .4 * tex.fbm(n, n, .8, 10, 3)); base += lich[..., None] * .35 * (np.array((.62, .57, .47)) - base); save(base.astype('f4'), 'east_clay', 84)
# ------------------------------------------------ what stands in the shops: only for the pictures
def furnish(kind, w, ht, seed):
    """-> back [(Mesh, colour, glow)], goods [...] in a box 0..w wide, 0..ht high, depth 0 (pane) to -2.6"""
    r = random.Random(seed); B, G = {}, {}; hue = lambda *q: r.choice(q)
    def put(L, col, glow=0.): return L.setdefault((tuple(col), glow), Mesh())
    bx = lambda L, col, o0, o1, a, b, c, d, glow=0.: box(put(L, col, glow), o0, o1, a, b, c, d, 'x', back=True)
    look = dict(optics=((.82, .84, .86), (.55, .50, .42), (.70, .70, .68)), perfume=((.80, .78, .72), (.42, .27, .14), (.03, .03, .035)), souvenir=((.62, .55, .42), (.40, .33, .25), (.45, .30, .16)), gold=((.10, .075, .045), (.20, .12, .06), (.05, .035, .02)), clothes=((.74, .71, .65), (.45, .32, .20), (.60, .56, .50)), red=((.50, .035, .030), (.30, .24, .20), (.62, .60, .57)), bags=((.70, .62, .50), (.36, .22, .12), (.34, .20, .10)), tins=((.14, .22, .24), (.40, .28, .17), (.45, .30, .16)), shoes=((.66, .62, .56), (.38, .25, .15), (.62, .58, .52)), hats=((.30, .22, .16), (.32, .20, .12), (.26, .15, .08)), home=((.70, .70, .66), (.48, .36, .24), (.50, .36, .22)), books=((.42, .36, .27), (.34, .22, .13), (.22, .13, .07)))[kind]; wall_, floor, wood = look
    for a in ((-2.62, -2.6, 0, w, 0, ht), (-2.6, 0, -.02, 0, 0, ht), (-2.6, 0, w, w + .02, 0, ht)): bx(B, wall_, *a)
    bx(B, floor, -2.6, 0, 0, w, -.02, 0); bx(B, (.75, .74, .70), -2.6, 0, 0, w, ht, ht + .02); lamp = (1., .80, .55) if kind in ('gold', 'souvenir', 'bags', 'tins', 'hats', 'home', 'books') else (1., .95, .86)
    for i in range(max(2, round(w / .8))):
        for o in (-.8, -1.7): bx(B, lamp, o - .05, o + .05, (i + .5) * w / max(2, round(w / .8)) - .05, (i + .5) * w / max(2, round(w / .8)) + .05, ht - .03, ht, 22.)
    P = dict(souvenir=[(.70, .10, .08), (.08, .22, .55), (.85, .70, .15), (.9, .88, .8), (.10, .42, .25), (.75, .40, .12), (.2, .55, .7)], tins=[(.75, .15, .10), (.10, .25, .45), (.85, .65, .15), (.12, .45, .35), (.8, .78, .7), (.7, .35, .3)], bags=[(.30, .14, .06), (.05, .045, .04), (.45, .06, .06), (.55, .38, .20), (.10, .14, .22), (.62, .56, .45)], clothes=[(.08, .09, .12), (.65, .62, .55), (.35, .10, .10), (.20, .26, .32), (.80, .78, .74), (.42, .36, .26)], perfume=[(.80, .55, .50), (.75, .70, .60), (.45, .20, .35), (.85, .75, .35), (.35, .50, .60)], gold=[(.80, .55, .16), (.85, .65, .25), (.70, .68, .64)], optics=[(.02, .02, .02), (.18, .08, .04), (.10, .12, .20)], shoes=[(.04, .035, .03), (.30, .13, .05), (.50, .30, .15), (.45, .05, .05), (.72, .68, .60), (.09, .11, .20)], hats=[(.05, .045, .045), (.38, .30, .20), (.62, .53, .36), (.10, .12, .18), (.28, .10, .08)], home=[(.75, .73, .67), (.20, .33, .36), (.60, .30, .16), (.78, .60, .22), (.32, .38, .26), (.10, .12, .15)], books=[(.55, .10, .07), (.08, .20, .36), (.78, .72, .58), (.12, .32, .22), (.72, .45, .10), (.09, .08, .09), (.45, .42, .50)]); P['red'] = P['clothes']
    def loft(L, col, rings, o, y, z=0., k=1., fold=0., n=26):      # rings (height, half width along the front, half depth, shift along the front, shift out)
        v = [(o + k * ((q[4] if len(q) > 4 else 0) + q[2] * math.sin(w) * (1 + fold * i / len(rings) * math.sin(9 * w + i))), y + k * ((q[3] if len(q) > 3 else 0) + q[1] * math.cos(w) * (1 + fold * i / len(rings) * math.sin(9 * w + i))), z + k * q[0]) for i, q in enumerate(rings) for w in np.arange(n) * math.tau / n]
        put(L, col).add(v, [[a * n + b, a * n + (b + 1) % n, a * n + n + (b + 1) % n, a * n + n + b][::1 if rings[-1][0] > rings[0][0] else -1] for a in range(len(rings) - 1) for b in range(n)], 'x', True)
    def figure(L, o, y, z, k, wear, c1, c2, e=1):      # shop figure with head, arms and real clothes; e: which arm hangs straight
        skin = (.50, .46, .41); L_ = lambda c, q, **a: loft(L, c, q, o, y, z, k, **a); limb = lambda c, q, rr: tube(put(L, c), [(o + k * a, y + k * b, z + k * d) for a, b, d in q], [k * v for v in rr], 'x', 12)
        L_(skin, [(1.56, .045, .045), (1.60, .052, .062, 0, .01), (1.66, .068, .085, 0, .012), (1.72, .074, .095), (1.79, .062, .080), (1.83, .012, .015)]); L_(skin, [(1.40, .075, .065), (1.47, .052, .052), (1.58, .048, .048)]); bx(L, (.70, .68, .64), o - .17, o + .17, y - .17, y + .17, z, z + .015)
        for s in (-1, 1):
            q = [(0, s * .185, 1.385), (-.01, s * .225, 1.25), (-.015, s * .245, 1.10), (.03, s * .250, .98), (.07, s * .235, .86)] if s == e else [(0, s * .185, 1.385), (-.02, s * .235, 1.25), (-.03, s * .285, 1.12), (.06, s * .235, 1.03), (.13, s * .15, 1.00)]
            ball(put(L, c1), (o + k * .0, y + k * s * .176, z + k * 1.372), tuple(k * v for v in (.068, .070, .062)), 'x', 14, 8); limb(c1, q, [.066, .058, .052, .045, .046]); a, b, d = q[-1]; limb(skin, [q[-1], (a + .02, b, d - .05) if s == e else (a + .03, b - s * .05, d)], [.028, .022])
        top = [(.94, .172, .125), (1.06, .152, .112), (1.18, .162, .120), (1.28, .180, .130), (1.37, .200, .112), (1.425, .165, .085), (1.46, .075, .066)]
        if wear == 'trousers':
            for s in (-1, 1): L_(c2, [(.05, .068, .078, s * .095), (.45, .074, .085, s * .092), (.75, .092, .102, s * .088), (.98, .086, .108, s * .078)]); L_((.05, .04, .035), [(.0, .042, .10, s * .095, .03), (.05, .042, .09, s * .095, .025), (.09, .036, .04, s * .095)])
            L_(c1, [(.86, .194, .146), (.93, .184, .136)] + top)
        elif wear == 'coat': L_(c1, [(.42, .245, .185), (.70, .215, .160)] + top, fold=.03); [bx(L, tuple(.55 * v for v in c1), o + .12 * k, o + .135 * k, y + s * .015 * k - .004, y + s * .015 * k + .004, z + .45 * k, z + 1.33 * k) for s in (-1, 1)]; L_(c2, [(1.36, .10, .118), (1.45, .068, .072), (1.50, .06, .06)]); L_(tuple(.5 * v for v in c1), [(.985, .174, .129), (1.025, .168, .125)])
        else: L_(c2, [(.94, .176, .130), (.80, .205, .160), (.62, .235, .195), (.44, .262, .225)], fold=.20, n=54); L_(c1, top); L_((.10, .07, .05), [(.925, .178, .132), (.965, .175, .129)])
        if wear != 'trousers': [L_(skin, [(.02, .034, .045, s * .075), (.25, .044, .05, s * .078), (.5, .058, .062, s * .08)]) or L_((.06, .04, .035), [(0, .036, .09, s * .075, .03), (.05, .036, .07, s * .075, .02), (.075, .034, .04, s * .075)]) for s in (-1, 1)]
    def bag(L, o, y, z, k, col):      # leather bag: softly tapered body, flap, two handles, clasp and seams
        w, h, d = .17 * k, .235 * k, .065 * k; dark, pale = tuple(v * .55 for v in col), tuple(min(1, v * 1.25 + .01) for v in col)
        n = 28; sq = lambda v: math.copysign(abs(v) ** .45, v); rings = [(0, 1., .92), (.02, 1.02, 1.), (.5, .98, .92), (.85, .90, .62), (1., .86, .42)]; v = [(o + d * f * sq(math.sin(a)), y + w * e * sq(math.cos(a)), z + h * q) for q, e, f in rings for a in np.arange(n) * math.tau / n]; put(L, col).add(v, [[a * n + b, a * n + (b + 1) % n, a * n + n + (b + 1) % n, a * n + n + b] for a in range(4) for b in range(n)] + [list(range(4 * n, 5 * n))], 'x', True)
        put(L, pale).add([(o + d * (.46 if q > .9 else 1.02 if q < .6 else .74), y + w * e, z + h * q) for q, m_ in ((1.005, .84), (.80, .87), (.55, .86), (.44, .62)) for e in (-m_, -.3, .3, m_)], [[a * 4 + b, a * 4 + b + 1, a * 4 + b + 5, a * 4 + b + 4][::-1] for a in range(3) for b in range(3)], 'x', True); bx(L, (.80, .60, .25), o + d, o + d * 1.12, y - .014 * k, y + .014 * k, z + h * .42, z + h * .52)
        for s in (-1, 1): tube(put(L, dark), [(o + s * d * .4, y + w * .5 * math.cos(a), z + h * .92 + h * .52 * math.sin(a)) for a in np.linspace(0, math.pi, 11)], .0075 * k, 'x', 6)
        [bx(L, dark, o + d * .96, o + d * 1.03, y + s * w * .93 - .002, y + s * w * .93 + .002, z + h * .04, z + h * .5) for s in (-1, 1)]
    def shoe(L, o, y, z, col, heel=0., e=1):      # toe towards the street, a little to the side
        q = [(-.125, .026, .070), (-.10, .031, .078), (-.05, .030, .066), (0, .034, .050), (.05, .041, .040), (.09, .038, .032), (.115, .024, .024), (.125, .004, .012)]; n = 9; at = lambda t: heel * min(1, max(0, (.03 - t) / .12)); v = [(o + t, y + e * .10 * t + w * math.cos(a), z + .012 + at(t) + hh * math.sin(a)) for t, w, hh in q for a in np.linspace(0, math.pi, n)]
        put(L, col).add(v, [[a * n + b, a * n + n + b, a * n + n + b + 1, a * n + b + 1][::-1] for a in range(7) for b in range(n - 1)], 'x', True); put(L, (.03, .02, .015)).add([(o + t, y + e * .10 * t + w * s, z + .015 + at(t) + hh) for t, w, hh in ((-.115, .018, .074), (-.09, .023, .079), (-.05, .022, .069), (-.015, .012, .054)) for s in (-1, 1)], [[2 * a, 2 * a + 1, 2 * a + 3, 2 * a + 2][::-1] for a in range(3)], 'x', True)
        put(L, tuple(.35 * c + .02 for c in col)).add([(o + t, y + e * .10 * t + w * 1.1 * s, z + at(t) + h_) for h_ in (0, .014) for s in (-1, 1) for t, w, _ in q], [[a, a + 1, 17 + a, 16 + a] for a in range(7)][:: 1] + [[8 + a, 24 + a, 25 + a, 9 + a] for a in range(7)] + [[16 + a, 17 + a, 25 + a, 24 + a] for a in range(7)], 'x')
        if heel: bx(L, tuple(.35 * c + .02 for c in col), o - .125, o - .095, y - .012, y + .012, z, z + heel)
    def hat(L, o, y, z, col, brim=.14, tall=.115): lathe(put(L, col), [(0, .004), (brim, .010), (brim, .016), (.092, .012), (.090, .06), (.080, tall), (.045, tall + .008), (0, tall - .012)], (o, y, z), 'x', 24); lathe(put(L, tuple(.3 * v + .01 for v in col)), [(.0935, .014), (.093, .042)], (o, y, z), 'x', 24)
    def frame(L, o, y, z, w, h_, col, what):      # a printed poster in a thin frame
        bx(L, (.06, .06, .06), o - .012, o, y - .012, y + w + .012, z - .012, z + h_ + .012); bx(L, col, o, o + .002, y, y + w, z, z + h_); ink = (.05, .05, .06) if sum(col) > 1.2 else (.88, .86, .80); m_ = y + w / 2
        [bx(L, ink, o + .002, o + .003, m_ - w * a, m_ + w * a, z + h_ * b, z + h_ * (b + d)) for a, b, d in ((.36, .12, .035), (.24, .065, .02))]
        if what == 'optics': [tube(put(L, ink), [(o + .006, m_ + s * w * .20 + w * .165 * math.cos(v), z + h_ * .58 + w * .14 * math.sin(v)) for v in np.linspace(0, math.tau, 25)], w * .016, 'x', 5) for s in (-1, 1)]; bx(L, ink, o + .002, o + .006, m_ - w * .045, m_ + w * .045, z + h_ * .60, z + h_ * .62); [bx(L, ink, o + .002, o + .006, m_ + s * w * .365 - w * .03, m_ + s * w * .365 + w * .03, z + h_ * .61, z + h_ * .635) for s in (-1, 1)]
        else: g = (.80, .58, .28); bx(L, g, o + .002, o + .004, m_ - w * .2, m_ + w * .2, z + h_ * .32, z + h_ * .66); bx(L, tuple(.75 * v for v in g), o + .004, o + .005, m_ - w * .16, m_ + w * .16, z + h_ * .35, z + h_ * .55); bx(L, ink, o + .002, o + .004, m_ - w * .07, m_ + w * .07, z + h_ * .67, z + h_ * .77)
    def bottle(L, o, y, z, k, col): lathe(put(L, col), [(0, 0), (.028, .001), (.030, .07), (.012, .085), (.012, .10), (.017, .10), (.017, .125), (0, .126)], (o, y, z), 'x', 8) if r.random() < .6 else (bx(L, col, o - .02, o + .02, y - .03, y + .03, z, z + .08 * k), bx(L, (.7, .6, .3), o - .01, o + .01, y - .012, y + .012, z + .08 * k, z + .11 * k))
    def tile(L, a, z, s, ink, t):      # painted wall tile for sale: white ground, a flower or star, quarter rings in the corners
        at = lambda q: [(.146, a + s * (.5 + p), z + s * (.5 + e)) for p, e in q]; bx(L, (.74, .76, .74), .14, .1455, a, a + s, z, z + s); n = 16; big = [.40 - (.16 if t < .5 else .07) * (i % 2) for i in range(n)]
        put(L, ink).add(at([(q * math.cos(v), q * math.sin(v)) for q, v in zip(big, np.arange(n) * math.tau / n)]), [list(range(n))], 'x'); put(L, (.74, .76, .74)).add([(.1465, b, c) for _, b, c in at([(.13 * math.cos(v), .13 * math.sin(v)) for v in np.arange(8) * math.tau / 8])], [list(range(8))], 'x')
        for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = at([(e * .5, f * .5), (e * .5, f * .24), (e * .24, f * .5)]); put(L, ink).add(q, [[0, 1, 2] if e * f < 0 else [0, 2, 1]], 'x')
    def shelf(L, o, a, b, zs, fill, deep=.28):      # boards with things on them
        for z in zs:
            bx(L, wood, o, o + deep, a, b, z - .025, z); y = a + .06
            while y < b - .08: y += fill(L, o + deep * .55, y, z)
    def item(L, o, y, z):
        c = r.choice(P[kind]); c = tuple(v * r.uniform(.75, 1.15) for v in c); s = r.random()
        if kind == 'bags': bag(L, o, y + .14, z, r.uniform(.75, 1.05), c); return r.uniform(.34, .46)
        if kind == 'perfume': bottle(L, o, y, z, r.uniform(.8, 1.5), c); return r.uniform(.07, .12)
        if kind == 'optics': [tube(put(L, c), [(o, y + s_ * .035 + .028 * math.cos(v), z + .05 + .022 * math.sin(v)) for v in np.linspace(0, math.tau, 11)], .0045, 'x', 4) for s_ in (-1, 1)]; bx(L, c, o, o + .004, y - .009, y + .009, z + .052, z + .058); return .19
        if kind == 'tins': n = r.randint(1, 4); w_ = r.uniform(.09, .13); [(bx(L, r.choice(P['tins']) if s < .3 else c, o - .035, o + .035, y, y + w_, z + i * .032, z + i * .032 + .029), bx(L, (.8, .75, .6), o + .035, o + .036, y + .02, y + w_ - .02, z + i * .032 + .008, z + i * .032 + .02)) for i in range(n)]; return w_ + .02
        if kind in ('clothes', 'red'): n = r.randint(2, 5); [bx(L, tuple(v * r.uniform(.8, 1.2) for v in c), o - .11, o + .12, y, y + .26, z + i * .045, z + i * .045 + .04) for i in range(n)]; return .32
        if kind == 'shoes': hl = r.choice((0, 0, .03, .055)); [shoe(L, o, y + .06 + k_ * .10, z, c, hl, e) for k_, e in ((0, -1), (1, 1))]; return r.uniform(.25, .31)
        if kind == 'hats': hat(L, o, y + .15, z, c, r.uniform(.12, .155), r.uniform(.10, .13)); return r.uniform(.31, .36)
        if kind == 'books':
            n = r.randint(4, 9); a = y
            for i in range(n): c = tuple(v * r.uniform(.7, 1.2) for v in r.choice(P['books'])); t = r.uniform(.016, .042); h_ = r.uniform(.17, .25); bx(L, c, o - .08, o + .07, a, a + t, z, z + h_); bx(L, (.80, .70, .45) if sum(c) < .9 else (.1, .08, .07), o + .07, o + .071, a + .004, a + t - .004, z + h_ * .62, z + h_ * .82); a += t + .002
            return a - y + (.03 if s < .8 else .16)
        if kind == 'home':
            if s < .30: lathe(put(L, c), [(.035, 0), (.075, .05), (.085, .11), (.05, .19), (.028, .22), (.038, .245)], (o, y + .08, z), 'x', 18)
            elif s < .50: n = r.randint(3, 6); [lathe(put(L, tuple(v * (1 if i % 2 else .8) for v in c)), [(.04, 0), (.095, .014), (.1, .018)], (o, y + .1, z + i * .013), 'x', 20) for i in range(n)]
            elif s < .68: ball(put(L, c), (o, y + .13, z + .11), (.055, .14, .11), 'x', 16, 9)
            elif s < .84: [lathe(put(L, tuple(min(1, v * q) for v in c)), [(.03, 0), (.04, .01), (.042, .085), (.038, .088)], (o, y + .05 + .1 * i, z), 'x', 14) for i, q in enumerate((1, 1.2))]
            else: bx(L, (.30, .20, .12), o, o + .02, y, y + .18, z, z + .24); bx(L, (.80, .78, .72), o + .02, o + .021, y + .015, y + .165, z + .015, z + .225); bx(L, c, o + .021, o + .022, y + .05, y + .13, z + .06, z + .17)
            return r.uniform(.24, .32)
        if kind == 'gold': lathe(put(L, c), [(.03, 0), (.012, .02), (.012, .05), (.045, .09), (.05, .14), (.04, .15)], (o, y, z), 'x', 10) if s < .5 else bx(L, c, o, o + .01, y - .04, y + .04, z, z + .11); return r.uniform(.12, .2)
        if s < .35: lathe(put(L, c), [(.03, 0), (.045, .04), (.03, .09), (.018, .12), (.026, .15)], (o, y, z), 'x', 8)
        elif s < .7: bx(L, c, o, o + .02, y - .05, y + .05, z, z + .14); bx(L, (.9, .88, .82), o + .02, o + .021, y - .03, y + .03, z + .04, z + .10)
        else: ball(put(L, c), (o, y, z + .05), .05, 'x', 8, 6)
        return r.uniform(.11, .16)
    hi = min(ht, 2.7); rows = lambda a, b, st: list(np.arange(a, b, st)); shelf(B, -2.58, .1, w * .62, rows(.5, hi, .42 if kind not in ('optics', 'perfume') else .30), item); shelf(B, -2.58, w * .66, w - .1, rows(.5, hi, .36), item)
    [bx(B, tuple(.6 * v for v in wood), -2.58, -2.28, y - .02, y + .02, 0, hi) for y in (.08, w * .64, w - .08)]; bx(B, wood, -2.1, -1.55, w * .12, w * .55, 0, .95); bx(B, tuple(min(1, 1.5 * v + .05) for v in wood), -2.13, -1.5, w * .1, w * .57, .95, .99); y = w * .16
    while y < w * .52: y += item(B, -1.75, y, .99)
    for i in range(int(w / .55)):      # pictures high on the wall: blocks of colour only
        y = r.uniform(.1, w - .7); c = [r.uniform(.05, .8) for _ in range(3)]; bx(B, c, -2.57, -2.55, y, y + r.uniform(.35, .6), hi - .1 + r.uniform(0, .1), min(ht - .1, hi + r.uniform(.4, .7)))
    if ht > 3.2: bx(B, (.8, .8, .78), -2.6, -1.2, 0, w, 3.05, 3.12)
    for e in (0, 1):      # side walls: boards with things, a mirror or a picture
        y = lambda d: d if e == 0 else w - d
        for z in rows(.55, hi, .45):
            bx(B, wood, -2.2, -.7, *sorted((y(0), y(.22))), z - .025, z); o = -2.15
            while o < -.8: c = r.choice(P[kind]); s = r.uniform(.05, .16); q = r.uniform(.06, .26); r.random() < .8 and bx(B, tuple(v * r.uniform(.6, 1.1) for v in c), o, o + s, *sorted((y(.03), y(.17))), z, z + q); o += s + r.uniform(.01, .09)
        if ht > 3.2: c = [r.uniform(.1, .7) for _ in range(3)]; bx(B, c, -2., -.9, *sorted((y(.0), y(.02))), hi + .1, min(ht - .15, hi + 1.))
    # in the window itself
    if kind in ('clothes', 'red'):
        n = max(2, round(w / .72)); D2 = [(.45, .04, .04), (.74, .70, .62), (.05, .06, .10), (.16, .26, .24), (.55, .36, .16), (.36, .40, .46)]; k = min(1.02, (ht - .40) / 1.84)
        for i in range(n): c1, c2 = r.sample(D2, 2); figure(G, r.uniform(-.05, .05), (i + .5) * w / n + r.uniform(-.05, .05), .16, k * r.uniform(.96, 1.), ('coat', 'skirt', 'trousers')[(i + seed) % 3], c1, c2, 1 if i % 2 else -1)
        bag(G, .14, w * .5 + .02, .16, .9, (.30, .14, .06))
        bx(G, (.62, .59, .53), -.2, .2, .0, w, 0, .16)
    elif kind == 'souvenir':
        shelf(G, -.12, .05, w - .05, rows(.35, 1.75, .27), item, .2); [tile(G, a, z, .105, r.choice(((.05, .13, .42), (.05, .13, .42), (.10, .24, .52), (.60, .40, .08), (.04, .28, .24))), r.random()) for a in np.arange(.06, w * .32, .115) for z in np.arange(.3, 1.72, .118)]
    elif kind == 'gold':
        bx(G, (.045, .012, .015), -.2, .2, 0, w, 0, .55); [lathe(put(G, (.04, .035, .04)), [(.09, 0), (.10, .10), (.045, .22), (.04, .30), (0, .31)], (0, y, .55), 'x', 12) for y in np.arange(.3, w, .62)]; [tube(put(G, (.85, .58, .18)), [(.075 + .02 * math.cos(v), y + .075 * math.sin(v), .72 - .07 * math.cos(v)) for v in np.linspace(-2.4, 2.4, 12)], .006, 'x', 4) for y in np.arange(.3, w, .62)]; y = .1
        while y < w - .1: y += item(G, .12, y, .55)
    elif kind in ('optics', 'perfume'):
        bx(G, (.86, .86, .84) if kind == 'optics' else (.03, .03, .035), -.2, .2, 0, w, 0, .5); y = .12
        while y < w - .1: y += item(G, .1, y, .5) * 1.3
        n = max(1, round(w / 1.1)); [frame(G, 0, (i + .5) * w / n - .27, .92, .54, .80, ((.80, .80, .77), (.07, .16, .34), (.70, .62, .50))[(i + seed) % 3] if kind == 'optics' else ((.05, .05, .06), (.62, .40, .36), (.78, .74, .68))[(i + seed) % 3], kind) for i in range(n)]
    elif kind == 'home':
        bx(G, (.62, .58, .50), -.25, .22, 0, w, 0, .30); y = .1
        while y < w - .3: y += item(G, .08, y, .30) * 1.15
        for a in (w * .22, w * .74): tube(put(G, (.25, .20, .15)), [(-.12, a, .30), (-.12, a, 1.05)], .012, 'x', 8); lathe(put(G, (.95, .80, .55), .9), [(.17, 1.02), (.11, 1.26)], (-.12, a, 0), 'x', 24); lathe(put(G, (.35, .25, .16)), [(.09, .30), (.085, .33), (.02, .35)], (-.12, a, 0), 'x', 20)
        bx(G, wood, -.18, .12, w * .33, w * .63, .72, .75); y = w * .34; [bx(G, wood, -.16, .10, a - .012, a + .012, .30, .72) for a in (w * .345, w * .615)]
        while y < w * .52: y += item(G, -.02, y, .75)
    elif kind == 'books':
        for z in (.10, .46, .82, 1.18):      # covers standing on narrow boards
            bx(G, wood, -.12, .06, .04, w - .04, z - .02, z); y = .08
            while y < w - .24: b = r.uniform(.13, .18); q = b * r.uniform(1.35, 1.55); c = tuple(v * r.uniform(.8, 1.2) for v in r.choice(P['books'])); ink = (.85, .80, .65) if sum(c) < 1. else (.08, .07, .07); bx(G, c, -.02, .0, y, y + b, z, z + q); bx(G, ink, 0, .002, y + b * .15, y + b * .85, z + q * .74, z + q * .84); bx(G, tuple(.5 * v + .25 for v in c[::-1]), 0, .002, y + b * .2, y + b * .8, z + q * .22, z + q * .62); y += b + r.uniform(.02, .06)
    elif kind == 'hats':
        bx(G, (.16, .10, .06), -.25, .22, 0, w, 0, .22); n = max(3, round(w / .34))
        for i in range(n): z = (.55, .95, 1.30, .75, 1.12)[(i + seed) % 5]; y = (i + .5) * w / n; tube(put(G, (.35, .24, .14)), [(0, y, .22), (0, y, z)], .009, 'x', 7); lathe(put(G, (.35, .24, .14)), [(.07, .22), (.06, .235), (.01, .245)], (0, y, 0), 'x', 14); hat(G, 0, y, z, r.choice(P['hats']), r.uniform(.13, .17), r.uniform(.10, .13))
    else: shelf(G, -.15, .05, w - .05, (.12, .56, 1.0) if kind == 'bags' else (.12, .40, .68, .96), item, .3); [tube(put(G, (.4, .38, .35)), [(0, y, .0), (0, y, 1.3)], .008, 'x', 5) for y in (.06, w - .06)]
    return B, G
CELLS = 4; PX = 512
def eye_uv(p, w, ht, eye, D_=3.4, at=0.): t = D_ / (D_ - (p[..., 0] - at)); return np.stack([(w / 2 + (p[..., 1] - w / 2) * t) / w, (eye + (p[..., 2] - eye) * t) / ht], -1)
def rooms(SHOPS, quick):
    n = 256 if quick else PX; R, Gd = np.zeros((CELLS * PX, CELLS * PX, 3), 'f4'), np.zeros((CELLS * PX, CELLS * PX, 4), 'f4'); assert len(SHOPS) <= CELLS ** 2, len(SHOPS)
    for i, s in enumerate(SHOPS):
        w, ht = s['u1'] - s['u0'], s['z1'] - s['z0']; eye = min(max(s['eye'] - s['z0'], .2), ht - .3); B, G = furnish(s['kind'], w, ht, 300 + i); y0, x0 = i // CELLS * PX, i % CELLS * PX
        for what, L in (('B', {**B}), ('G', G)):
            bg = empty(); bg[0].default_value = (.8, .9, 1, 1) if what == 'B' else (1, .93, .85, 1); bg[1].default_value = .10 if what == 'B' else .36
            for (c, glow), m in L.items():
                q, nt, b = material('q', .45, col=c)
                if glow: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = glow
                simple('o', m, q, loc=(0, 0, 0) if what == 'B' else (CARD, 0, 0))
            l = bpy.data.lights.new('l', 'AREA'); l.energy = (38 if s['kind'] not in ('gold', 'souvenir', 'tins') else 24) * w / 2; l.size = .7; l.color = (1, .86, .66); o = bpy.data.objects.new('l', l); o.location = (-1.2 if what == 'B' else .3, w / 2, ht - .15); bpy.context.scene.collection.objects.link(o); o.visible_camera = False
            cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam; cam.location = (3.4, w / 2, eye); cam.rotation_euler = Vector((-1, 0, 0)).to_track_quat('-Z', 'Y').to_euler(); d = cam.data; d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36; big = max(w, ht); d.lens = 36 * 3.4 / big; d.shift_y = (ht / 2 - eye) / big
            res = max(64, round(n * w / big)), max(64, round(n * ht / big)); sc = cycles(48 if quick else 160, res, what == 'G'); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -1.48 if what == 'B' else -.35; d.sensor_fit = 'AUTO'; a = shot(C / f'{NAME}_room_{i}{what}.png'); iy = np.arange(PX) * a.shape[0] // PX; ix = np.arange(PX) * a.shape[1] // PX; a = a[iy][:, ix]
            if what == 'B': R[y0:y0 + PX, x0:x0 + PX] = a[..., :3]
            else: Gd[y0:y0 + PX, x0:x0 + PX] = a
    a = Gd[..., 3:]; c, k = Gd[..., :3] * a, a.copy()      # colour runs on under the clear parts
    for q in (1, 2, 4, 8): S = sum(np.roll(c, d, (0, 1)) for d in ((q, 0), (-q, 0), (0, q), (0, -q))); K = sum(np.roll(k, d, (0, 1)) for d in ((q, 0), (-q, 0), (0, q), (0, -q))); e = k < .5; c, k = np.where(e, c + S * .25, c), np.where(e, k + K * .25, k)
    Gd[..., :3] = np.where(a > .5, Gd[..., :3], c / np.maximum(k, 1e-3)); save(R, NAME + '_rooms', 80); save(Gd, NAME + '_goods', 78)
def boxes(SHOPS):      # lean: E5's corner is not square, its last room would come out in Rua de Santa Justa
    out = []
    for i, s in enumerate(SHOPS):
        w, ht = s['u1'] - s['u0'], s['z1'] - s['z0']; eye = min(max(s['eye'] - s['z0'], .2), ht - .3); m = Mesh(); lean = .36 if s['h'].k == 'E5' and s['u1'] > 12 else 0; q = lambda p: (np.array((i % CELLS, i // CELLS)) + .004 + .992 * np.clip(eye_uv(p, w, ht, eye), 0, 1)) / CELLS; g = np.linspace(0, 1, 5); D_ = -2.6
        for f in (lambda a, b: (D_, w * a, ht * b), lambda a, b: (D_ * a, 0, ht * b), lambda a, b: (D_ * (1 - a), w, ht * b), lambda a, b: (D_ * b, w * a, 0), lambda a, b: (D_ * (1 - b), w * a, ht)):
            p = np.array([f(a, b) for a in g for b in g]); m.add((p + (-.27, s['u0'], s['z0']) + p[:, :1] * (0, lean, 0)).tolist(), [[j * 5 + k, j * 5 + 5 + k, j * 5 + 6 + k, j * 5 + 1 + k] for j in range(4) for k in range(4)], 'rooms', True, uv=q(p).tolist())
        p = np.array([(CARD, y, z) for y, z in ((0, 0), (w, 0), (w, ht), (0, ht))]); m.add((p + (-.27, s['u0'], s['z0'])).tolist(), [[0, 1, 2, 3]], 'goods', uv=q(p).tolist()); out.append((s['h'], m))
    return out
def main(HS, SHOPS, quick):
    layout(HS); C.mkdir(exist_ok=True); tones = paint(HS, shades(HS, quick)); tiles(); 'walls' in sys.argv or rooms(SHOPS, quick); empty(); M = materials(); s = bpy.context.scene
    parts = {'wall': [], 'tiles': [], 'iron': [], 'joinery': [], 'paint': [], 'roof': []}
    for h in HS:
        for k in (h.m, h.air):
            for n, m in k.split(lambda mt, c: 'wall' if mt in ('stone', 'wall') else 'tiles' if mt in ('tile1', 'tile2') else 'roof' if mt == 'clay' else 'paint' if mt.startswith('tint') else 'iron' if mt.startswith(('iron', 'greeniron')) else 'joinery').items(): parts[n].append((h, m))
    build('east_wall', parts['wall'], M, light=True, col=False); parts['tiles'] and build('east_tiles', parts['tiles'], M, tones, True); build('east_iron', parts['iron'], M, uvs=False, col=False); build('east_joinery', parts['joinery'], M, uvs=False, col=False); build('east_paint', parts['paint'], M, uvs=False); build('east_roof', parts['roof'], M)
    for _, g in ((h, h.glass) for h in HS): g.m = ['pane'] * len(g.m)
    build('east_panes', [(h, h.glass) for h in HS], M, col=False); build('east_shopglass', [(h, h.shop) for h in HS], M, uvs=False, col=False); q = boxes(SHOPS); build('east_rooms', q, M, col=False)
    one = {}; [one.setdefault(n if n.startswith('brand_') or n == 'sign_optica' else 'sign_' + NAME, []).append((h, m)) for h in HS for n, m in h.sign.items()]; [build(n, q, M, uvs=False) for n, q in one.items()]      # our own words in one mesh: one draw call instead of eleven
    for o in s.objects:      # weld what is the same corner, sharp where it turns
        me = o.data; me.set_sharp_from_angle(angle=math.radians(40)) if o.name in ('east_iron', 'east_roof') else None
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'{NAME}.blend'), compress=True); bpy.ops.export_scene.gltf(filepath=str(HERE / f'{NAME}.glb'), export_format='GLB', export_yup=True, export_image_format='WEBP', export_image_quality=66, export_vertex_color='MATERIAL', export_tangents=False)
    slim(HERE / f'{NAME}.glb'); public(HERE / f'{NAME}.glb'); t = {}
    for o in s.objects: o.data.calc_loop_triangles(); t[o.name] = len(o.data.loop_triangles)
    print('TRIANGLES', t, 'sum', sum(t.values()), round((HERE / f'{NAME}.glb').stat().st_size / 1e6, 2), 'MB'); [print(h.k, len(h.m.f) + len(h.air.f)) for h in HS]
