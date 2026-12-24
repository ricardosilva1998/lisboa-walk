# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds the avenue: floor by sections, later its furniture. Sections go out without pictures (near.js hands them the shared materials of stuff.glb).
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/build.py [-- --sections 0,1] [--floor | --stuff] [--scene -90,190]
writes ground_<i>.glb, light.glb, stuff.glb and part.blend (part.blend only for pictures)"""
import json, math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
from map import xy
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; SEC = [int(v) for v in ARG[ARG.index('--sections') + 1].split(',')] if '--sections' in ARG else range(6)
OWN, RE, SQ, TL, CA, RO, KIT = (ROOT / 'parts' / p for p in ('avenida/tex', 'restauradores/tex', 'calcada_square/tex', 'trees_lamps/tex', 'carmo/tex', 'road/tex', 'calcada_square/kit'))
# material: colour, normal, roughness picture (or a number), tint, kind of floor
LOOK = dict(asphalt=(OWN / 'asphalt_c.webp', OWN / 'asphalt_n.webp', OWN / 'asphalt_r.webp', 1), paint=(OWN / 'paint_c.webp', OWN / 'asphalt_n.webp', .62, 1), sett=(RO / 'sett_base.webp', RO / 'sett_normal.webp', .9, 1),
            field=(OWN / 'field_c.webp', OWN / 'field_n.webp', OWN / 'field_r.webp', 1), rosette=(OWN / 'rosette_c.webp', OWN / 'rosette_n.webp', OWN / 'rosette_r.webp', 1), ribbon=(OWN / 'ribbon_c.webp', OWN / 'ribbon_n.webp', OWN / 'ribbon_r.webp', 1),
            join=(RE / 'ribbon_c.webp', RE / 'ribbon_n.webp', RE / 'ribbon_r.webp', 1), band=((.045, .047, .050), OWN / 'field_n.webp', .6, 1),      # as in Restauradores
            kerb=(SQ / 'kerb_color.webp', SQ / 'kerb_normal.webp', SQ / 'kerb_rough.webp', 1), stone=(SQ / 'lioz_color.webp', SQ / 'lioz_normal.webp', SQ / 'lioz_rough.webp', 1), soil=(TL / 'soil.webp', TL / 'soil_n.webp', .95, 1),
            grass=(CA / 'grass_c.webp', CA / 'grass_n.webp', .95, 1), rim=(OWN / 'rim_c.webp', SQ / 'lioz_normal.webp', .7, 1), water=(OWN / 'water_c.webp', OWN / 'water_n.webp', .07, 1),
            **{n: tuple(KIT / f'{n}_{e}.webp' for e in 'cnr') + (1,) for n in ('black', 'marques', 'ship')})      # the ring of the Marques
USE = dict(weir='rim', pit='soil', edge='stone', bed='soil', bridge='field'); BIG = 2048
def material(name):
    m = bpy.data.materials.get('av_' + name)
    if m: return m
    c, n, r, _ = LOOK[name]; m = bpy.data.materials.new('av_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; m.use_backface_culling = True
    def img(f, data):
        i = bpy.data.images.load(str(f), check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        if max(i.size) > BIG: k = BIG / max(i.size); i.scale(round(i.size[0] * k), round(i.size[1] * k)); i.pack()
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; return t
    if isinstance(c, tuple): b.inputs['Base Color'].default_value = (*c, 1)
    else: nt.links.new(img(c, False).outputs[0], b.inputs['Base Color'])
    if n: q = nt.nodes.new('ShaderNodeNormalMap'); q.uv_map = 'UVMap'; nt.links.new(img(n, True).outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal'])
    if isinstance(r, (int, float)): b.inputs['Roughness'].default_value = r
    else: s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(img(r, True).outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness'])
    return m
def mesh(name, P, uv, mats, which, normal=None, light=None):
    """Loose faces (n, corners, 3) to a mesh with shared points; uv and normal per corner."""
    n, c = P.shape[:2]; me = bpy.data.meshes.new(name); q, i = np.unique(np.round(P.reshape(-1, 3), 4), axis=0, return_inverse=True); me.vertices.add(len(q)); me.vertices.foreach_set('co', q.ravel()); me.loops.add(n * c); me.loops.foreach_set('vertex_index', i.ravel().astype('i4')); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n, dtype='i4') * c)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', np.asarray(which, 'i4')); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.reshape(-1, 2).astype('f4').ravel())
    if light is not None: me.uv_layers.new(name='lightmap').data.foreach_set('uv', light.reshape(-1, 2).astype('f4').ravel())
    me.update()
    if normal is not None: me.polygons.foreach_set("use_smooth", np.ones(n, bool))      # no custom normals: setting them crashes Blender 5.3 on this floor; the page computes its own
    if me.validate(): print(name, 'had broken faces')
    return me
def group(name):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
def add(name, me, col, at=(0, 0, 0), turn=0, scale=1): o = bpy.data.objects.new(name, me); o.location = at; o.rotation_euler[2] = turn; o.scale = (scale,) * 3; group(col).objects.link(o); return o
def world(su, z): x, y = xy(su[..., 0], su[..., 1]); return np.stack([x, y, z], -1)
def floor():
    d = np.load(HERE / 'cache/ground.npz'); lab = list(d['labels']); kind = lambda k: np.array([USE.get(lab[i], lab[i]) for i in k]); a, b = xy(1, 0), xy(0, 0); along = np.array([a[0] - b[0], a[1] - b[1]]); a = xy(0, 1); right = np.array([a[0] - b[0], a[1] - b[1]])
    for i in SEC:
        m = d['sec'] == i; su, z, uv = d['su'][m][:, ::-1], d['z'][m][:, ::-1], d['uv'][m][:, ::-1].copy(); g = d['slope'][m][:, ::-1]; n = np.dstack([-(g[..., :1] * along + g[..., 1:] * right), np.ones(g.shape[:2])]); n /= np.linalg.norm(n, axis=-1, keepdims=True); kd = kind(d['k'][m]); lo = np.array([su[..., 0].min(), -55]); size = np.array([np.ptp(su[..., 0]), 112.])
        flat = np.isin(kd, ['water']); n[flat] = (0, 0, 1); names = sorted(set(kd)); add(f'floor_{i}', mesh(f'floor_{i}', world(su, z), uv, [material(q) for q in names], [names.index(q) for q in kd], n, (su - lo) / size), f'ground_{i}')
        w = d['wsec'] == i; W, k = d['walls'][w][:, ::-1], kind(d['wk'][w]); names = sorted(set(k)); L = np.linalg.norm(W[:, 0, :2] - W[:, 3, :2], axis=1); s0 = W[:, 0, 0] + W[:, 0, 1]; uv = np.stack([np.stack([s0, s0, s0 + L, s0 + L], 1), W[..., 2]], -1) / 2
        o = add(f'walls_{i}', mesh(f'walls_{i}', world(W[..., :2], W[..., 2]), uv, [material(q) for q in names], [names.index(q) for q in k], None, (W[..., :2] - lo) / size), f'ground_{i}'); print(i, 'floor', len(su), 'walls', len(W))
LIGHT = dict(asphalt=(.066, .066, .064), sett=(.075, .073, .068), field=(.30, .285, .25), bed=(.05, .065, .025), grass=(.06, .11, .025), water=(.02, .035, .025))
def light_floor():
    """The whole avenue's floor from afar: no pictures, one colour a kind, one mesh a section."""
    d = np.load(HERE / 'cache/ground_light.npz'); lab = list(d['labels']); m = bpy.data.materials.new('av_light'); m.use_nodes = True; nt = m.node_tree; v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'tint'; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .9; nt.links.new(v.outputs[0], b.inputs['Base Color'])
    for i in range(6):
        k = d['sec'] == i; me = mesh(f'light_{i}', world(d['su'][k][:, ::-1], d['z'][k][:, ::-1]), d['uv'][k][:, ::-1], [m], np.zeros(k.sum())); c = np.array([LIGHT[lab[j]] for j in d['k'][k]]); at = me.color_attributes.new('tint', 'BYTE_COLOR', 'CORNER'); at.data.foreach_set('color', np.c_[np.repeat(c, 3, 0), np.ones(3 * len(c))].astype('f4').ravel()); me.uv_layers.remove(me.uv_layers[0]); me.color_attributes.active_color_index = me.color_attributes.render_color_index = 0; add(f'light_{i}', me, 'light')
def stairs():
    """Flights down to the metro and the car parks: steps, landing, stone parapets, a shutter at the foot."""
    import bmesh; CUTS = json.loads((HERE / 'data/things.json').read_text())['cuts']; h = dict(np.load(HERE / 'cache/height.npz')); f = lambda q: float(h['z'][int((q[0] + 110) * 2), int((q[1] + 125) * 2)]) + .12
    for n, (s0, u0, s1, u1, w) in enumerate(json.loads((HERE / 'cache/plan.json').read_text())['flights']):
        a, b = np.array([s0, u0]), np.array([s1, u1]); L = np.hypot(*(b - a)); d = (b - a) / L; e = np.array([-d[1], d[0]]); za, zb = f(a - d * .4), f(b + d * .4); k = int((L - .9) / .31); rise = min(.165, 3.2 / k); deep = za - k * rise; b_ = bmesh.new()
        def solid(t0, t1, o0, o1, lo, hi, mat):      # lo, hi: heights at t0 and t1
            v = [b_.verts.new((*xy(*(a + d * t + e * o)), z)) for o in (o0, o1) for t, z in ((t0, lo[0]), (t1, lo[1]), (t1, hi[1]), (t0, hi[0]))]; F = [b_.faces.new([v[i] for i in q]) for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
            for q in F: q.material_index = mat
        for i in range(k + 1): z = za - i * rise; solid(i * .31 - (.02 if i else 0), (i + 1) * .31 if i < k else L, -w, w, (z - rise - .1,) * 2, (z,) * 2, 0)
        for o in (-1, 1): solid(0, L + .2, *sorted((o * w, o * (w + .22))), (deep - .2,) * 2, (za + .95, zb + .95), 1); solid(-.04, L + .24, *sorted((o * (w - .03), o * (w + .25))), (za + .95, zb + .95), (za + 1.03, zb + 1.03), 0)
        solid(L, L + .2, -w, w, (deep - .2,) * 2, (zb + .95,) * 2, 1); solid(L - .03, L + .23, -w, w, (zb + .95,) * 2, (zb + 1.03,) * 2, 0); solid(L - .05, L + .01, -w + .15, w - .15, (deep,) * 2, (deep + 2.3,) * 2, 2)
        bmesh.ops.recalc_face_normals(b_, faces=b_.faces); uv = b_.loops.layers.uv.new('UVMap')
        for q in b_.faces:
            j = int(np.argmax([abs(c) for c in q.normal]))
            for l in q.loops: l[uv].uv = [l.vert.co[c] for c in range(3) if c != j]
        me = bpy.data.meshes.new(f'stairs_{n}'); b_.to_mesh(me); b_.free(); [me.materials.append(material(q)) for q in ('kerb', 'stone', 'asphalt')]; i = int(np.clip(np.searchsorted(CUTS[1:-1], s0), 0, 4))
        if i in SEC: add(f'stairs_{n}', me, f'ground_{i}')
def garden_walls():
    CUTS = json.loads((HERE / 'data/things.json').read_text())['cuts']; h = np.load(HERE / 'cache/height.npz')['z']
    for n, (s0, u0, s1, u1) in enumerate(json.loads((HERE / 'cache/plan.json').read_text())['gaps']):
        z = float(h[int(((s0 + s1) / 2 + 110) * 2), int((u0 + 125) * 2)]); V, F, UV = [], [], []
        for lo, hi, t, m in ((z - 1, z + 2.3, .14, 1), (z + 2.3, z + 2.4, .2, 0)):
            c = [(s0, u0 - t), (s1, u1 - t), (s1, u1 + t), (s0, u0 + t)]; i = len(V); V += [(*xy(*q), k) for k in (lo, hi) for q in c]; F += [([i + j, i + (j + 1) % 4, i + 4 + (j + 1) % 4, i + 4 + j], m) for j in range(4)] + [([i + 4, i + 5, i + 6, i + 7], m)]
        me = bpy.data.meshes.new(f'gap_{n}'); me.from_pydata(V, [], [f for f, _ in F]); [me.materials.append(material(q)) for q in ('kerb', 'stone')]; uv = me.uv_layers.new(name='UVMap').data
        for q, (f, m) in zip(me.polygons, F):
            q.material_index = m
            for l, k in zip(q.loop_indices, (0, 1, 2, 3)): x, y, w = V[f[k]]; uv[l].uv = (s1 - s0 if k in (1, 2) else 0, w - z)
        import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); i = int(np.clip(np.searchsorted(CUTS[1:-1], s0), 0, 4))
        if i in SEC: add(f'gap_{n}', me, f'ground_{i}')
    for n, (s0, u0, s1, u1, top) in enumerate(json.loads((HERE / 'cache/plan.json').read_text())['plinths']):
        d = np.array([s1 - s0, u1 - u0]); L = np.hypot(*d); d /= L; e = np.array([d[1], -d[0]]) * .05; a, b = np.array([s0, u0]) - d * .05, np.array([s1, u1]) + d * .05; V = [(*xy(*q), z) for z in (top - 3.4, top) for q in (a + e, b + e, b - e, a - e)]
        me = bpy.data.meshes.new(f'foot_{n}'); me.from_pydata(V, [], [(4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3), (7, 6, 5, 4)]); me.materials.append(material('stone')); uv = me.uv_layers.new(name='UVMap').data
        for q in me.polygons:
            for l, v in zip(q.loop_indices, q.vertices): uv[l].uv = (L if v in (1, 2, 5, 6) else 0, V[v][2])
        i = int(np.clip(np.searchsorted(CUTS[1:-1], s0), 0, 4))
        if i in SEC: add(f'foot_{n}', me, f'ground_{i}')
PALMS = ('date_palm', 'washingtonia'); KEEP, SPREAD = .70, .85                             # share of the leaf cards and of the crown's width: rows only 6 to 7 m apart let light through (photos 260, 262)
def tree_mesh(trees, name, level):
    """[bark, leaves] or [one mesh] of a shared tree, with narrower and thinner crowns than a tree standing alone."""
    import bmesh; kind, shape = name.rsplit('_', 1); own = {} if kind not in ('plane', 'nettle', 'pine') else dict(spread=trees.SHAPES[kind][int(shape)]['spread'] * SPREAD); out = []
    for me in getattr(trees, kind)(shape=int(shape), level=level, **own):
        n = f'{name}_{level}_{"leaf" if "leaf" in me.materials[0].name and level == "near" else "all" if level != "near" else "wood"}'; old = bpy.data.meshes.get(n)
        if old: out.append(old); continue
        me = me.copy(); me.name = n
        if n.endswith('leaf') and kind in ('plane', 'nettle'):
            b = bmesh.new(); b.from_mesh(me); r = np.random.default_rng(3); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[q for q, x in zip(b.faces, r.random(len(b.faces))) if x > KEEP], context='FACES'); b.to_mesh(me); b.free()
        out.append(me)
    return out
def shared():
    """Every piece once, side by side: things and trees, near and further away, and one small square of each floor material to carry its pictures."""
    import things; sys.path.insert(0, str(ROOT / 'parts/props')); import trees; n = 0
    for name in LOOK: q = np.array([[[0, 0, 0], [.1, 0, 0], [.1, .1, 0]]], float); add('mat_' + name, mesh('mat_' + name, q, q[..., :2], [material(name)], [0]), 'stuff')
    T = json.loads((HERE / 'data/things.json').read_text()); T, W = T['things'], T['park']
    for name in W.keys() - T.keys(): [add(me.name, me, 'afar') for me in tree_mesh(trees, name, 'far')]
    for name in T:
        print(name)
        if name.rsplit('_', 1)[0] in trees.SHAPES:
            for level in ('near', 'mid', 'far'): [add(me.name, me, 'afar' if level == 'far' else 'stuff') for me in tree_mesh(trees, name, level)]
        else: f, k = part(name); [add(f'{name}_{level}', getattr(things, f)(**k, **far), 'stuff') for level, far in (('near', {}), ('far', dict(far=True)))]
    print('pieces', len(bpy.data.collections['stuff'].objects), 'triangles', sum(things.tris(o.data) for o in bpy.data.collections['stuff'].objects)); return trees
def part(name):
    q = name.split('_'); return ('clump', dict(kind=int(q[1]), seed=int(q[2]))) if q[0] == 'clump' else (name, {})
def scene_for_pictures(trees, s0, s1):
    """Everything at its place between s0 and s1, only in part.blend."""
    import things
    for name, L in json.loads((HERE / 'data/things.json').read_text())['things'].items():
        for x, y, z, turn, k, s in L:
            if s0 < s < s1:
                for j, me in enumerate(tree_mesh(trees, name, 'near') if name.rsplit('_', 1)[0] in trees.SHAPES else [getattr(things, part(name)[0])(**part(name)[1])]): add(f'{name}_{s}_{j}', me, 'placed', (x, y, z), turn, k)
def one(col):
    """Floor, upright faces and stairs of a section as one object: one draw call a material."""
    L = list(bpy.data.collections[col].all_objects); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = next(o for o in L if o.name.startswith('floor')); bpy.ops.object.join(); return bpy.context.view_layer.objects.active
def export(col, name, pictures, normals=True, **more):
    for o in bpy.data.objects: o.select_set(o.name in bpy.data.collections[col].all_objects)
    bpy.ops.export_scene.gltf(filepath=str(HERE / name), export_format='GLB', use_selection=True, export_image_format='WEBP' if pictures else 'NONE', export_image_quality=82, export_normals=normals, export_tangents=False, export_yup=True, export_animations=False, export_skins=False, export_morph=False, export_extras=True, **more); print(name, (HERE / name).stat().st_size // 1024, 'KB')
if __name__ == '__main__':
    import faulthandler; faulthandler.enable(); sys.stdout.reconfigure(line_buffering=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if '--stuff' not in ARG: floor(); stairs(); garden_walls(); [print(len(one(f'ground_{i}').data.materials), 'materials') for i in SEC]; [export(f'ground_{i}', f'ground_{i}.glb', False, False) for i in SEC]; light_floor(); export('light', 'light.glb', False, False, export_vertex_color='ACTIVE'); bpy.data.collections['light'].hide_render = True
    if '--floor' not in ARG:
        trees = shared(); export('stuff', 'stuff.glb', True); export('afar', 'afar.glb', True); bpy.data.collections['afar'].hide_render = True; bpy.data.collections['stuff'].hide_render = True
        if '--scene' in ARG: scene_for_pictures(trees, *[float(q) for q in ARG[ARG.index('--scene') + 1].split(',')]); trees.let_light_through()
    '--stuff' in ARG or '--floor' in ARG or bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True)
