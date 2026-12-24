# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Low-poly pieces, one atlas per person, baked pictures, final materials.
Opaque pieces pack into u 0..0.79; the strip u 0.8..1 belongs to hair (hair.py) with brows and lashes below v 0.28."""
import fcntl, math, pathlib
import bmesh, bpy, numpy as np
import body as B, hair as Hair

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def low_copy(hi, ratio):
    """Decimated copy that keeps the UV map; folds stay in the outline where they are big."""
    lo = hi.copy(); lo.data = hi.data.copy(); lo.name = hi.name + '_low'; bpy.context.scene.collection.objects.link(lo)
    d = lo.modifiers.new('dec', 'DECIMATE'); d.ratio = ratio
    bpy.context.view_layer.objects.active = lo; bpy.ops.object.modifier_apply(modifier='dec')
    for p in lo.data.polygons: p.use_smooth = True
    return lo


def _select(obs, active):
    for o in bpy.context.view_layer.objects: o.select_set(o in obs)
    bpy.context.view_layer.objects.active = active


def atlas(pieces, strip):
    """Give every low piece a UV layer 'atlas'. pieces: [(object, weight)] opaque, strip: alpha pieces (brows, lashes)."""
    for group, box in ((pieces, (0.004, 0.004, 0.790, 0.996)), (strip, (0.805, 0.005, 0.995, 0.275))):
        obs = [o for o, _ in group]
        if not obs: continue
        for o, _ in group:
            me = o.data; me.uv_layers.active = me.uv_layers[0]
            a = me.uv_layers.get('atlas') or me.uv_layers.new(name='atlas'); me.uv_layers.active = a; a.active_render = True
        for o, wgt in group:       # same texel size on every piece (times its weight: more texels where people look).
            # Per piece, not per island: folded hems have real size but no UV area, and Blender's own averaging blew those up
            me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles)
            tl = np.empty(n * 3, 'i'); me.loop_triangles.foreach_get('loops', tl); tv = np.empty(n * 3, 'i'); me.loop_triangles.foreach_get('vertices', tv)
            uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers['atlas'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); co = B.co(o)
            a, b_, c = (uv[tl[i::3]] for i in range(3)); au = 0.5 * abs((b_[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b_[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]))
            p0, p1, p2 = (co[tv[i::3]] for i in range(3)); a3 = 0.5 * np.linalg.norm(np.cross(p1 - p0, p2 - p0), axis=1)
            ok = au > 1e-9; k = np.sqrt(a3[ok].sum() / au[ok].sum()) * wgt
            me.uv_layers['atlas'].data.foreach_set('uv', (uv * k).ravel())
        _select(obs, obs[0]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True, margin=0.0035, scale=True); bpy.ops.object.mode_set(mode='OBJECT')
        x0, y0, x1, y1 = box; used = 0.0
        for o, _ in group:       # a broken island (no area, or stretched across the sheet) shrinks everything else: fail loudly
            uv = np.empty(len(o.data.loops) * 2, 'f'); o.data.uv_layers['atlas'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
            for p in o.data.polygons:
                q = uv[p.loop_start:p.loop_start + p.loop_total]; used += 0.5 * abs(float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])))
        print('ATLAS', [o.name for o in obs][:3], 'filled', round(used * 100), '%', flush=True)
        assert used > 0.3 or group is strip, 'atlas packing left most of the sheet empty'
        for o, _ in group:
            uv = np.empty(len(o.data.loops) * 2, 'f'); o.data.uv_layers['atlas'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
            uv[:, 0] = x0 + uv[:, 0] * (x1 - x0); uv[:, 1] = y0 + uv[:, 1] * (y1 - y0); o.data.uv_layers['atlas'].data.foreach_set('uv', uv.ravel())


def _target(mat, img):
    n = mat.node_tree.nodes.get('TARGET') or mat.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'TARGET'; n.image = img
    for x in mat.node_tree.nodes: x.select = False
    n.select = True; mat.node_tree.nodes.active = n


def _pin_source_uv(ob):
    """Source pictures keep reading the object's first UV map while the atlas layer is the active one."""
    for s in ob.material_slots:
        nt = s.material.node_tree
        for n in list(nt.nodes):
            if n.type == 'TEX_IMAGE' and n.name != 'TARGET' and not n.inputs['Vector'].is_linked:
                u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = ob.data.uv_layers[0].name; nt.links.new(u.outputs['UV'], n.inputs['Vector'])


def bake_all(pieces, size, samples=6):
    """pieces: [dict(low=, hi= (None: bakes itself), alpha=bool)]. Returns arrays base (h,w,4 linear, alpha 1 where baked), normal, rough, ao."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    sc.cycles.device = 'GPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = False
    sc.render.bake.margin = max(4, size // 256); sc.render.bake.use_clear = False; sc.render.bake.margin_type = 'EXTEND'
    img = {}
    for name in ('base', 'normal', 'rough', 'ao', 'alpha'):
        im = bpy.data.images.new('bake_' + name, size, size, alpha=True, float_buffer=True, is_data=True)
        fill = {'normal': (0.5, 0.5, 1, 1), 'rough': (0.7, 0.7, 0.7, 1), 'ao': (1, 1, 1, 1)}.get(name, (0, 0, 0, 0)); im.generated_color = fill
        im.pixels.foreach_set(np.tile(np.array(fill, 'f'), size * size)); img[name] = im
    blank = bpy.data.materials.new('bake_low'); blank.use_nodes = True
    lock = open(ROOT / '.render.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX)      # the GPU is shared
    lows = [q['low'] for q in pieces]
    for q in pieces:
        lo, hi = q['low'], q.get('hi')
        if hi is not None: lo.data.materials.clear(); lo.data.materials.append(blank)
        else: _pin_source_uv(lo)
        lo.data.uv_layers.active = lo.data.uv_layers['atlas']
        for o in lows:       # other low pieces must not shade this one
            for a in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(o, a, o is lo and hi is None)
        _select([lo] + ([hi] if hi is not None else []), lo)
        kw = dict(use_selected_to_active=hi is not None, cage_extrusion=0.006, max_ray_distance=0.03)
        passes = [('base', 'DIFFUSE', {'COLOR'}), ('normal', 'NORMAL', set()), ('rough', 'ROUGHNESS', set())] + ([] if q.get('alpha') else [('ao', 'AO', set())])
        for name, typ, flt in passes:
            for s in lo.material_slots: _target(s.material, img[name])
            sc.cycles.samples = 24 if typ == 'AO' else samples
            bpy.ops.object.bake(type=typ, pass_filter=flt, **kw) if flt else bpy.ops.object.bake(type=typ, **kw)
        if q.get('alpha'):     # the cut-out of brows and lashes: their alpha as light
            for s in lo.material_slots:
                nt = s.material.node_tree; bs = nt.nodes['Principled BSDF']; al = bs.inputs['Alpha'].links[0].from_socket
                em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(al, em.inputs['Color']); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
                nt.links.new(em.outputs[0], out.inputs['Surface']); _target(s.material, img['alpha'])
            bpy.ops.object.bake(type='EMIT', **kw)
        print('BAKED', lo.name, flush=True)
    fcntl.flock(lock, fcntl.LOCK_UN)
    get = lambda n: np.array(img[n].pixels[:], 'f').reshape(size, size, 4)
    base, nrm, rough, ao, alpha = (get(n) for n in ('base', 'normal', 'rough', 'ao', 'alpha'))
    for o in lows:
        for a in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(o, a, True)
    for im in img.values(): bpy.data.images.remove(im)
    return base, nrm, rough, ao, alpha


def save(arr, path, srgb, alpha=False, quality=88):
    """Write an array (h, w, 3 or 4, row 0 at the bottom) as WebP exactly as given."""
    a = np.clip(arr, 0, 1).astype('f')
    if srgb: a[..., :3] = np.where(a[..., :3] <= 0.0031308, a[..., :3] * 12.92, 1.055 * a[..., :3] ** (1 / 2.4) - 0.055)
    h, w = a.shape[:2]; rgba = np.ones((h, w, 4), 'f'); rgba[..., :a.shape[2]] = a
    im = bpy.data.images.new('out', w, h, alpha=True, is_data=True); im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(rgba.ravel())
    sc = bpy.data.scenes.new('raw'); sc.view_settings.view_transform = 'Raw'; s = sc.render.image_settings
    s.file_format = 'WEBP'; s.color_mode = 'RGBA' if alpha else 'RGB'; s.quality = quality
    im.save_render(str(path), scene=sc); bpy.data.images.remove(im); bpy.data.scenes.remove(sc)


def compose(base, nrm, rough, ao, alpha, hair_k, rng, tex, name):
    """Put the hair strip and the brow/lash cut-outs in, write <name>.webp, _n.webp, _orm.webp into tex/."""
    size = base.shape[0]; x0 = int(round(Hair.U0 * size)); y0 = int(round(0.29 * size))
    col = base.copy(); col[..., 3] = 1
    col[:y0, x0:, 3] = np.clip(alpha[:y0, x0:, 0] * 1.4, 0, 1)                      # brows and lashes
    if hair_k:
        hb, hn, hr = Hair.texture(hair_k, size, rng); w = hb.shape[1]
        col[y0:, x0:x0 + w] = hb[y0:]; nrm = nrm.copy(); nrm[y0:, x0:x0 + w, :3] = hn[y0:]; rough = rough.copy(); rough[y0:, x0:x0 + w, :3] = hr[y0:]
    tex.mkdir(exist_ok=True)
    save(col, tex / f'{name}.webp', True, alpha=True); save(nrm[..., :3], tex / f'{name}_n.webp', False)
    save(np.dstack([ao[..., 0], rough[..., 0], np.zeros_like(ao[..., 0])]), tex / f'{name}_orm.webp', False)


def material(name, tex, cut):
    """Final material: pictures only. cut = alpha-tested (hair, brows, lashes)."""
    m = bpy.data.materials.new(name + ('_hair' if cut else '')); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def img(suffix, cs):
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(tex / f'{name}{suffix}.webp'), check_existing=True); n.image.colorspace_settings.name = cs; return n
    c, n_, orm = img('', 'sRGB'), img('_n', 'Non-Color'), img('_orm', 'Non-Color')
    nt.links.new(c.outputs['Color'], b.inputs['Base Color'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n_.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(orm.outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], b.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], b.inputs['Metallic'])
    g = bpy.data.node_groups.get('glTF Material Output')
    if not g:
        g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    gn = nt.nodes.new('ShaderNodeGroup'); gn.node_tree = g; nt.links.new(sep.outputs['Red'], gn.inputs['Occlusion'])
    if cut:
        r = nt.nodes.new('ShaderNodeMath'); r.operation = 'ROUND'; nt.links.new(c.outputs['Alpha'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Alpha'])
    m.use_backface_culling = False
    return m
