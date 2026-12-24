# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One figure from its high-detail meshes to a game mesh: blender -b --factory-startup -P parts/statues/sculpt.py -- <figure> [voxel mm] [triangles] [texture px]
The high set (figures.<name>().parts(): the field's mesh, the finer head, the fish body, leaves, shell, locks; they cross each other) is joined as it is. The low mesh is one clean
shell: a voxel remesh of that set at 3.5 mm, decimated and unwrapped. Normals, occlusion at three sizes, slope, noises and position are baked onto it from a 2 mm remesh, and
tex.patina paints the bronze from them. Writes cache/<figure>.npz (mesh, uv, marks) and tex/<figure>{,_n,_orm}.webp as parts/fountain/FIGURES.md describes."""
import math, os, pathlib, sys, time
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import figures, geo, tex

def clash(uv, c, R=1024):
    """Triangles that lie on top of another part of the figure in the UV sheet (uv: n x 3 x 2, c: their centres in metres)."""
    own = np.full((R, R), -1); bad = np.zeros(len(uv), bool); p = uv * R
    for i, (a, b, e) in enumerate(p):
        x0, y0 = np.maximum(np.minimum(np.minimum(a, b), e), 0).astype(int); x1, y1 = np.minimum(np.maximum(np.maximum(a, b), e), R - 1).astype(int); d = (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])
        if abs(d) < 1e-6: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5 - a[0], np.arange(y0, y1 + 1) + .5 - a[1]); s = (X * (e[1] - a[1]) - Y * (e[0] - a[0])) / d; t = (Y * (b[0] - a[0]) - X * (b[1] - a[1])) / d
        k = (s >= 0) & (t >= 0) & (s + t <= 1); o = own[y0:y1 + 1, x0:x1 + 1]; j = o[k]; j = j[j >= 0]
        if len(j) and (((c[j] - c[i]) ** 2).sum(1) > .03 ** 2).any(): bad[i] = True
        else: o[k] = i
    return bad

def front(T, face):
    """Which triangles T (n x 3 x 3, metres) are the front of the face, and that face laid flat as seen from the front (n x 3 x 2). face: points -> points of a life-size head from between the eyes (x to its left, y back, z up)."""
    e = face(T.reshape(-1, 3)).reshape(-1, 3, 3); c = e.mean(1); n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return (np.abs(c[:, 0]) < .078) & (c[:, 2] > -.118) & (c[:, 2] < .070) & (c[:, 1] < .075) & (n[:, 1] < -.30), e[:, :, [0, 2]]

def unwrap(lo, face=None):
    """UVs with few, large pieces: the pieces are found and laid flat on a smoothed copy (on the figure itself every small bump became a piece of its own: half of the sheet was empty or confetti)
    and packed by outline. Triangles that landed on another part (clash) shared its paint (dark patches on a forearm): they become pieces of their own. The hidden underside of the plate gets little room.
    face (see front): the face becomes one piece, flat from the front and 1.6 times larger; as the edge of a big piece it was squeezed 2.2 to 1 and got few texels."""
    E = lambda: (bpy.ops.object.mode_set(mode='EDIT'), bpy.ops.mesh.select_all(action='SELECT')); O = lambda: bpy.ops.object.mode_set(mode='OBJECT')
    E(); bpy.ops.mesh.quads_convert_to_tris(); O(); s = bpy.context.scene; cp = bpy.data.objects.new('cp', lo.data.copy()); s.collection.objects.link(cp); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = cp; cp.select_set(True)
    m = lo.data; n = len(m.loops); uv = np.empty(n * 2, 'f4'); k = cp.modifiers.new('s', 'SMOOTH'); k.factor = .5; k.iterations = 40; bpy.ops.object.modifier_apply(modifier='s')
    E(); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.002); O(); assert len(cp.data.loops) == n, 'the low mesh must be triangles'
    cp.data.uv_layers[0].uv.foreach_get('vector', uv); bpy.data.objects.remove(cp); m.uv_layers.new(name='UVMap').uv.foreach_set('vector', uv); bpy.context.view_layer.objects.active = lo; lo.select_set(True)
    v = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', v); li = np.empty(n, 'i4'); m.loops.foreach_get('vertex_index', li); mid = v.reshape(-1, 3)[li].reshape(-1, 3, 3).mean(1)
    fr = np.zeros(len(mid), bool)
    if face: fr, flat = front(v.reshape(-1, 3)[li].reshape(-1, 3, 3), face); uv.reshape(-1, 3, 2)[fr] = flat[fr] + 3; m.uv_layers['UVMap'].uv.foreach_set('vector', uv); print('face laid flat:', int(fr.sum()), 'triangles', flush=True)
    bad = clash(uv.reshape(-1, 3, 2), mid) & ~fr; print('laid over another part:', int(bad.sum()), 'triangles', flush=True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); O()
    m.polygons.foreach_set('select', bad); bpy.ops.object.mode_set(mode='EDIT'); bad.any() and bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.002); O()
    E(); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); O()
    z = v.reshape(-1, 3)[li, 2].reshape(-1, 3); under = np.repeat((z < .004).all(1), 3)
    m.uv_layers[0].uv.foreach_get('vector', uv); q = uv.reshape(-1, 2); q[under] = q[under].mean(0) + (q[under] - q[under].mean(0)) * .15; k = np.repeat(fr, 3); q[k] = q[k].mean(0) + (q[k] - q[k].mean(0)) * 1.6 if k.any() else q[k]; m.uv_layers[0].uv.foreach_set('vector', uv)
    E(); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(shape_method='CONCAVE', rotate=True, scale=True, margin_method='FRACTION', margin=.0018); O()

def run(name, h=.005, tris=34000, px=2048):
    t0 = time.time(); fig = getattr(figures.module(name), name)(h); print(name, 'sculpted', len(fig.extra) + 1, 'meshes', round(time.time() - t0, 1), 's', flush=True); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    def joined(name, P):
        """The meshes as one object, without the loose bits smaller than 3 cm."""
        v, q = figures.join(P); me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f4').ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype('i4').ravel())
        me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i4')); me.update(calc_edges=True); old = set(s.objects)
        o = bpy.data.objects.new(name, me); s.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); bpy.context.view_layer.update(); n = 0
        for x in set(s.objects) - old:
            if max(x.dimensions) < .03: bpy.data.objects.remove(x); n += 1
            else: x.select_set(True); bpy.context.view_layer.objects.active = x
        bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; print(name, len(o.data.polygons), 'quads, dropped', n, 'loose bits', round(time.time() - t0, 1), 's', flush=True); bpy.ops.object.select_all(action='DESELECT'); return o
    def shell(o, mm): m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = mm / 1000; m.adaptivity = 0; m.use_smooth_shade = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='r'); return len(o.data.polygons)
    lo = joined('lo', fig.parts(low=True)); nq = shell(lo, 3.5)      # fine enough for edges 6 mm thick; without scales (they are only in the maps: in this mesh they left pits)
    hi = joined('hi', fig.parts()); n = shell(hi, 2.)      # one clean surface: where the pieces cross no hidden faces are left, so occlusion and normals can be baked from it without specks
    lo.select_set(True); bpy.context.view_layer.objects.active = lo
    m = lo.modifiers.new('d', 'DECIMATE'); m.ratio = tris / (2 * nq); bpy.ops.object.modifier_apply(modifier='d')
    print('one shell of', n, 'quads; low mesh', nq, 'quads', round(time.time() - t0, 1), 's', flush=True); unwrap(lo, getattr(fig, 'face', None))
    print('decimated to', len(lo.data.polygons), 'triangles and unwrapped', round(time.time() - t0, 1), 's', flush=True)

    # bake targets live in the low mesh's material; the high set emits what we want to record
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 4; bk = s.render.bake; bk.cage_extrusion = .012; bk.max_ray_distance = .03; bk.margin = 8
    ml = bpy.data.materials.new('lo'); ml.use_nodes = True; lo.data.materials.append(ml); tn = ml.node_tree.nodes.new('ShaderNodeTexImage'); ml.node_tree.nodes.active = tn
    mh = bpy.data.materials.new('hi'); mh.use_nodes = True; hi.data.materials.append(mh); nt = mh.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); comb = N('ShaderNodeCombineColor'); L(comb.outputs[0], em.inputs['Color'])
    geom = N('ShaderNodeNewGeometry'); co = N('ShaderNodeTexCoord')
    def math_(op, a, b, c=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def noise(scale, detail, stretch=(1, 1, 1)):
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L(co.outputs['Object'], mp.inputs['Vector']); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail; L(mp.outputs[0], n.inputs['Vector']); return n.outputs['Fac']
    sep = N('ShaderNodeSeparateXYZ'); L(geom.outputs['Normal'], sep.inputs[0]); pos = N('ShaderNodeSeparateXYZ'); L(geom.outputs['Position'], pos.inputs[0])
    def occ(dist): n = N('ShaderNodeAmbientOcclusion'); n.samples = 16; n.inputs['Distance'].default_value = dist; return n.outputs['AO']
    passes = {'o': (occ(.3), occ(.07), occ(.018)),      # occlusion at three sizes: under things and in deep folds; in folds, locks and between leaves; in the line under each scale, strand and leaf edge
              'a': (noise(60, 2), noise(130, 2), math_('MULTIPLY_ADD', sep.outputs['Z'], .5, .5)),
              'b': (noise(2.2, 4), noise(22, 3), noise(1, 1, (18, 18, 1.2))), 'c': (noise(7, 5), noise(1, 1, (45, 45, 2.2)), math_('MULTIPLY', pos.outputs['Z'], .5)),      # the two stretched ones are smooth on purpose: with fine detail a threshold gives specks, not runs
              'd': (math_('MULTIPLY_ADD', pos.outputs['X'], .5, .5), math_('MULTIPLY_ADD', pos.outputs['Y'], .5, .5), math_('MULTIPLY_ADD', sep.outputs['Y'], .5, .5))}      # the last: how far the surface faces the figure's back
    lo.select_set(True); bpy.context.view_layer.objects.active = lo; got = {}
    def bake(key, kind):
        img = bpy.data.images.new(key, px, px, alpha=False); img.colorspace_settings.name = 'Non-Color'; tn.image = img
        bpy.ops.object.bake(type=kind) if kind != 'NORMAL' else bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
        a = np.empty(px * px * 4, 'f4'); img.pixels.foreach_get(a); got[key] = a.reshape(px, px, 4)[::-1, :, :3].copy(); bpy.data.images.remove(img); print('baked', key, round(time.time() - t0, 1), 's', flush=True)
    s.world = bpy.data.worlds.new('w'); hi.select_set(True); bk.use_selected_to_active = True; bake('n', 'NORMAL')
    for key, ch in passes.items():
        for i, c in zip(range(3), ch):
            for l in list(comb.inputs[i].links): nt.links.remove(l)
            if isinstance(c, (int, float)): comb.inputs[i].default_value = c
            else: L(c, comb.inputs[i])
        bake(key, 'EMIT')
    got['n'][got['n'][..., 2] < .5] = (.5, .5, 1)      # a ray that slipped past a thin edge hits a back face: no bent normal there
    got = {k: np.round(np.clip(v, 0, 1) * 255).astype('u1') for k, v in got.items()}; (geo.CACHE / 'masks').mkdir(parents=True, exist_ok=True); np.savez_compressed(geo.CACHE / 'masks' / f'{name}.npz', fold=fig.fold, **got)      # the masks stay (8 bit), for repaint() and for tuning tex.py without Blender
    paint(name, got, fig.fold)
    md = lo.data; md.calc_loop_triangles(); n = len(md.loop_triangles); vv = np.empty(len(md.vertices) * 3, 'f4'); md.vertices.foreach_get('co', vv)
    ti = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('vertices', ti); tl = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('loops', tl)
    uv = np.empty(len(md.loops) * 2, 'f4'); md.uv_layers[0].uv.foreach_get('vector', uv); geo.CACHE.mkdir(exist_ok=True); tmp = geo.CACHE / f'.{name}.tmp.npz'
    bad = clash(uv.reshape(-1, 2)[tl].reshape(-1, 3, 2), vv.reshape(-1, 3)[ti.reshape(-1, 3)].mean(1)); print('triangles that share their texture with another place:', int(bad.sum()), flush=True); assert bad.mean() < .01
    np.savez_compressed(tmp, v=vv.reshape(-1, 3), f=ti.reshape(-1, 3), uv=uv.reshape(-1, 2)[tl].reshape(-1, 3, 2), **{'mark_' + k: np.asarray(x, 'f4') for k, x in fig.marks.items()}); os.replace(tmp, geo.CACHE / f'{name}.npz')      # other parts read it: never half written
    print('DONE', name, n, 'triangles', round(sum((geo.TEX / f'{name}{x}.webp').stat().st_size for x in ('', '_n', '_orm')) / 1e6 + (geo.CACHE / f'{name}.npz').stat().st_size / 1e6, 2), 'MB', round(time.time() - t0, 1), 's', flush=True)

def paint(name, got, fold):
    """got: the baked sheets as 8 bit pictures (the same numbers a repaint reads back)."""
    ch = lambda k: np.moveaxis(got[k].astype('f4') / 255, -1, 0); d = ch('d'); c = ch('c'); tex.EXTRA['ny'] = d[2] * 2 - 1
    col, rough, metal = getattr(figures.module(name), 'patina', tex.patina)(name, *ch('o'), *ch('a'), *ch('b'), c[0], c[1], c[2] * 2, d[0] * 2 - 1, d[1] * 2 - 1, fold)
    geo.save_tex(name, col, True, tex.Q); geo.save_tex(name + '_n', got['n'].astype('f4') / 255, False, 84); geo.save_tex(name + '_orm', np.stack([np.ones_like(rough), rough, metal], -1), False, 82)

def repaint(name):
    """Paint again from the masks the last build left in cache/masks/, without sculpting or baking: for tuning tex.py."""
    m = np.load(geo.CACHE / 'masks' / f'{name}.npz'); paint(name, {k: m[k] for k in m.files if k != 'fold'}, m['fold'])

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; run(a[0], *(f(x) for f, x in zip((lambda x: float(x) / 1000, int, int), a[1:])))
