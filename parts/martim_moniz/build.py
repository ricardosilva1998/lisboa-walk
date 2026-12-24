# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Martim Moniz -> part.blend, part.glb. First ground.py and paint.py (uv, seconds), then
python3 tools/slot.py blender -b --factory-startup -P parts/martim_moniz/build.py [-- --only mundial,chapel] [--noglb]; -- --light makes light.glb instead"""
import json, math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]; sys.dont_write_bytecode = True
import kitw, blocks, place, mats
from kitw import SIZE, World, hexc
from mesh import unwrap
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ONLY = ARG[ARG.index('--only') + 1].split(',') if '--only' in ARG else None; TEX = HERE / 'tex'
def materials():
    m = lambda n, *a, **k: mats._material('mm_' + n, *a, tex=TEX, **k); M = {}
    for n, r in dict(slab=.62, asphalt=.86, sett=.8, calcada=.85, concrete=.86, grass=.95, lioz=.7, split=.8, tile=.85, grating=.7).items(): M[n] = m(n, img=n, rough=r, tint=True)
    M['basalt'] = m('basalt', img='calcada', rough=.85, tint=True); M['render'] = m('render', img='render', rough=.9, tint=True); M['panel'] = m('panel', img='render', rough=.6, tint=True); M['stone'] = m('stone', img='stone', rough=.85, tint=True); M['oldwall'] = m('oldwall', img='oldwall', rough=.93, tint=True); M['rubble'] = m('rubble', img='masonry', rough=.92, tint=True)
    M['glass'] = m('glass', img='interiors', rough=.03, ior=1.8)
    for n, a in dict(earth=((.075, .052, .032), .95), rail=((.42, .41, .40), .28, 1), groove=((.02, .019, .018), .8), white=((.62, .62, .59), .6), basin=((.16, .20, .19), .5), frame=((.045, .048, .052), .4), blind=((.12, .125, .13), .6), iron=((.02, .022, .024), .45), greeniron=((.012, .05, .036), .4), lead=((.14, .15, .16), .5), steel=((.36, .37, .38), .38, .8),
        bronze=((.085, .095, .075), .5, .5), slit=((.012, .011, .01), .8), slate=((.05, .052, .055), .4), nozzle=((.10, .062, .032), .5, .5), rust=((.17, .085, .04), .65, .4), postgrey=((.27, .30, .26), .6), signred=((.40, .022, .025), .45), darkglass=((.012, .017, .018), .06), hotelglass=((.10, .155, .205), .05, .8), paleglass=((.46, .48, .40), .10, .75), duskglass=((.045, .052, .06), .04, .8), mirror=((.035, .042, .045), .05), skyglass=((.13, .19, .225), .05, .8), tileblue=((.06, .20, .42), .25), bluemirror=((.29, .43, .48), .05, .85), shutter=((.115, .042, .030), .6), metrored=((.55, .02, .02), .4), reddoor=((.19, .018, .016), .4), wood=((.10, .05, .025), .5),
        wire=((.03, .03, .03), .5), polegreen=((.045, .115, .062), .45), opal=((.75, .73, .66), .4), vault=((.33, .34, .33), .55)).items(): M[n] = m(n, *a)
    M['bedplant'] = m('bedplant', rough=.7, tint=True); M['turf'] = m('turf', img='grass', rough=.95, tint=True); M['basinpale'] = m('basinpale', (.27, .31, .24), .6); M['leaf'] = m('leaf', (.040, .075, .022), .7); M['leaf'].use_backface_culling = False; M['bedplant']; M['bedplant'].use_backface_culling = False
    for n, a in dict(bronzegold=.8, bronzesheet=.6, sheetgrey=.6, sheetochre=.65).items(): M[n] = m(n, img='patina', rough=.5, metal=a, tint=True)
    M['plate'] = m('plate', img='concrete', rough=.18, tint=True); M['smooth'] = m('smooth', rough=.88, tint=True); M['spray'] = m('spray', rough=.6, tint=True)      # the exporter writes a mesh's colours only for a material that uses them
    M['water_surface'] = m('water_surface', (.10, .17, .13), .04, alpha=.8); M['water_surface']['flow'] = [0., 0.]      # near.js draws it
    for n, f, r in (('water_jets', 'water_drops', .25), ('water_foam', 'water_foam', .45)):      # pictures of parts/fountain
        x = M[n] = m(n, rough=r, alpha=.9); nt = x.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(HERE.parent / f'fountain/tex/{f}.webp'), check_existing=True); t.image.scale(t.image.size[0]//2, t.image.size[1]//2); t.image.pack(); I = nt.nodes['Principled BSDF'].inputs; nt.links.new(t.outputs[0], I['Base Color']); nt.links.new(t.outputs[1], I['Alpha']); I['Emission Color'].default_value = (.45, .48, .5, 1); I['Emission Strength'].default_value = .5
    M['water_jets']['flow'] = [0., 1.]; return M
ALIAS = dict(bank='rubble', hill='grass', calcada='calcada', calcadac='calcada', dirt='concrete', kerb='lioz', tread='lioz', riser='lioz', yard='concrete', wallstone='split', slabf='slab', band='concrete')
TONE = dict(lioz=(.96, .88, .77), slab=(.80, .795, .775), slabf=(.77, .76, .73), band=(.20, .215, .23), kerb=(.80, .78, .74), tread=(.98, .96, .92), riser=(.92, .89, .83), yard=(.70, .64, .58), wallstone=(1.0, .98, .95), basalt=(.105, .105, .115), rubble=(.8, .78, .72), calcada=(.94, .93, .91), calcadac=(1., .965, .85), bank=(.84, .81, .74), hill=(.98, .86, .74), dirt=(.80, .62, .40), grass=(1.05, 1.02, .95))
def soft(x, y, cell, seed):
    """Slow drift of tone over the ground, about -1..1."""
    r = np.random.default_rng(seed); g = r.normal(size=(64, 64)); u, v = np.asarray(x)/cell % 63, np.asarray(y)/cell % 63; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; a, b = a*a*(3 - 2*a), b*b*(3 - 2*b); return np.clip((g[i, j]*(1-a) + g[(i+1) % 64, j]*a)*(1-b) + (g[i, (j+1) % 64]*(1-a) + g[(i+1) % 64, (j+1) % 64]*a)*b, -1.6, 1.6)
def lean(c, n, cell=.5):
    """How level the ground is round each triangle (1 = level), averaged over about 2 m: steep places come out whole, not as single triangles."""
    i, j = np.floor((c[:, :2] - c[:, :2].min(0))/cell).astype(int).T + 3; g = np.zeros((i.max() + 4, j.max() + 4, 3)); up = n[:, 2] > 0
    np.add.at(g, (i[up], j[up]), n[up])
    for ax in (0, 1): g = sum(np.roll(g, k, ax) for k in (-2, -1, 0, 1, 2))
    q = g[i, j]; return q[:, 2]/(np.linalg.norm(q, axis=1) + 1e-9)
def ground(coll, M):
    """One object per kind of ground, so walk code can pick the floors by name."""
    d = np.load(HERE / 'cache/ground.npz'); V, F, K = d['V'], d['F'], [str(d['mats'][i]) for i in d['M']]; K = np.array(K); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); up = n[:, 2] > .3*np.linalg.norm(n, axis=1)
    cen = V[F].mean(1); steep = up & (lean(cen, n) < .80) & np.isin(K, ('calcada', 'calcadac', 'yard', 'grass', 'kerb'))
    K = np.where(steep, 'bank', K); up = up & ~steep      # what climbs the hill that steeply is a retaining wall, not paving (15)
    K = np.where((K == 'yard') & (cen[:, 0] > 362) & (cen[:, 0] < 405) & (cen[:, 1] > 35) & (cen[:, 1] < 72), 'grass', K)
    for k in sorted(set(K)):
        for flat in (True, False):
            q = (K == k) & (up == flat)
            if not q.any(): continue
            f = F[q]; u, inv = np.unique(f, return_inverse=True); v = V[u]; f = inv.reshape(-1, 3); mat = ALIAS.get(k, k); s = SIZE.get(k, SIZE.get(mat, 1.)); x, y, z = v.T; sv = place.local(v[:, :2])
            if flat: uv = (sv if k in ('slab', 'slabf', 'band', 'lioz', 'grating', 'tread') else np.c_[x, y]) / s
            c = v[f]; nn = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12; lm = uv[f.ravel()] if flat else np.c_[(c.reshape(-1, 3)[:, 0]*np.repeat(-nn[:, 1], 3) + c.reshape(-1, 3)[:, 1]*np.repeat(nn[:, 0], 3)) / s, c.reshape(-1, 3)[:, 2] / s]
            name = f'mm_floor_{k}' if flat else f'mm_side_{k}'; me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(M[mat]); me.uv_layers.new(name='UVMap').data.foreach_set('uv', lm.ravel())
            if M[mat].get('tint'): t = np.array(TONE.get(k, (1, 1, 1)))[None]*(1 + .055*soft(x, y, 7, 1) + .04*soft(x, y, 2.3, 2))[:, None]; a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(t, 0, 1), np.ones(len(v))].ravel()); me.color_attributes.active_color = a
            if flat: me.shade_smooth() if k not in ('tread',) else None
            ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
def colours(w):
    c = np.array(w.t, np.float32)
    for k, b in kitw.BASE.items(): c[sorted({i for f, m in zip(w.f, w.m) if m == k for i in f})] *= np.array(b, np.float32)
    return c
WEST, SQUARE = ('west', 'wall_tower', 'mall_martim'), ('fountain_wall', 'fountain_bridge', 'star_rim', 'star_steel', 'lamps', 'tram_wire', 'stop', 'rails', 'kiosks', 'seats', 'metro', 'step_joints', 'dragon', 'turf', 'channel_edge')
def grouped(ob):
    """Three large objects instead of 25: one draw for each material and side of the square, 70 draws fewer. Water and brand names stay apart."""
    out = {}
    for name, w in ob.items(): kitw.uvs(w); out.setdefault(name if name.startswith(('brand', 'water')) else 'houses_west' if name in WEST else 'square' if name in SQUARE else 'houses_east', kitw.Mesh()).join(w, (0, 0, 0))
    return out
def solid(W, coll, M):
    for name, w in grouped(W.ob).items():
        used = list(dict.fromkeys(w.m)); me = bpy.data.meshes.new('mm_' + name); me.from_pydata(w.v, [], w.f); [me.materials.append(M[k]) for k in used]; me.polygons.foreach_set('material_index', [used.index(k) for k in w.m]); me.polygons.foreach_set('use_smooth', w.s)
        kitw.uvs(w); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([c for i in range(len(w.f)) for c in w.uv[i]], np.float32).ravel()); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(colours(w), 0, 1), np.ones(len(w.v), np.float32)].ravel()); me.color_attributes.active_color = a
        ob = bpy.data.objects.new(('' if name.startswith('brand') else 'mm_') + name, me); coll.objects.link(ob); print(f'{ob.name:24} {sum(len(p) - 2 for p in w.f):7} triangles', flush=True)
def put(k, lv, i, x, size, lib, coll, P):
    o = bpy.data.objects.new(f'plant_{k[0]}_{k[1]}_{lv}_{i}', x); lib.objects.link(o); x.calc_loop_triangles(); print(o.name, len(x.loop_triangles)); size[k] = 1. if k[0] == 'bed' else max(size.get(k, 0), max(v.co.z for v in x.vertices))
    if lv == 'mid':
        for p in P:
            if (p[0], p[1]) == k: c = bpy.data.objects.new(o.name + '_at', x); coll.objects.link(c); c.location = p[2:5]; c.rotation_euler[2] = math.radians(p[6]); s = p[5]/size[k]; w = s*(p[7] if len(p) > 7 else 1); c.scale = (w, w, s)
SHAPE = dict(park=((6.5, 6.6, .11, 1.2), (7.6, 5.6, .12, 1.6), (5.2, 5.9, .10, .9)), pale=((6.2, 5.4, .10, .9),))      # height, spread, trunk, first branches
LOOK = dict(nettle=(dict(card=.52, most=1500, dens=18., gaps=.40), (.082, .112, .036)), park=(dict(card=.42, most=1900, dens=24., gaps=.44, lobe=.23, big=1.15), (.066, .090, .032)), pale=(dict(card=.46, most=1500, dens=20., gaps=.46, lobe=.22, big=1.15, droop=1.5), (.150, .172, .078)))
def tree(trees, kind, shape, level):
    """Olive for the shrubs; everything else is the avenue's nettle tree with finer leaves, duller, and for the square's lawns low and wide."""
    if kind == 'shrub': return trees.olive(shape=shape, level=level, height=1.15, spread=1.35, trunk=.03, leaf=(.060, .086, .032) if level != 'far' else (.15, .19, .09))
    if kind not in LOOK: return trees.date_palm(shape=shape, level=level)
    k, leaf = LOOK[kind]; leaf = tuple(min(1, 1.55*c + .012) for c in leaf) if level == 'far' else leaf      # the far picture has its shade painted in: tinted like the near leaves it goes black
    own = trees.AVENUE['nettle']; trees.AVENUE['nettle'] = {**own, **k}
    try: return trees.nettle(shape=shape, level=level, leaf=leaf, **(dict(zip(('height', 'spread', 'trunk', 'clear'), SHAPE[kind][shape])) if kind in SHAPE else {}))
    finally: trees.AVENUE['nettle'] = own
def plants(coll, M):
    """plants.glb: one tree of each kind, shape and level at the origin; near.js puts copies where data/plants.json says. In part.blend the copies stand in place, middle level."""
    sys.path.insert(0, str(HERE.parent / 'props')); import trees
    lib = bpy.data.collections.new('plants'); bpy.context.scene.collection.children.link(lib); P = json.loads((HERE / 'data/plants.json').read_text()); size = {}
    import beds
    for i in range(3):
        for lv in ('near', 'mid'):
            v, f, c = beds.bed(i, lv == 'mid'); me = bpy.data.meshes.new(f'bed_{i}_{lv}'); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(M['bedplant']); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); me.color_attributes.active_color = a; put(('bed', i), lv, 0, me, size, lib, coll, P); size[('bed', i)] = 1.
    for k in sorted({(p[0], p[1]) for p in P if p[0] != 'bed'}):
        for lv in ('near', 'mid'):
            me = tree(trees, *k, lv)
            for i, x in enumerate(me if isinstance(me, (list, tuple)) else [me]):
                put(k, lv, i, x, size, lib, coll, P)
    if '--noglb' not in ARG: export('plants.glb', lib)
    (HERE / 'data/plant_size.json').write_text(json.dumps({f'{a}_{b}': round(v, 3) for (a, b), v in size.items()})); lib.hide_render = True; bpy.context.view_layer.layer_collection.children['plants'].exclude = True; trees.let_light_through()
def export(name, coll):
    bpy.context.view_layer.update(); want = set(coll.objects.keys())
    for o in list(bpy.context.view_layer.objects):
        if o: o.select_set(o.name in want)
    bpy.ops.export_scene.gltf(filepath=str(HERE / name), use_selection=True, export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_extras=True); print('GLB', name, round((HERE / name).stat().st_size/1e6, 1), 'MB', flush=True)
def light(coll, M):
    """light.glb: floor.npz (carries the walking) by kind of ground, and every special building in one mesh of plain colours, one draw."""
    mean = {}
    def tone(k):      # what a surface looks like from far away
        if k not in mean:
            nt = M[k].node_tree; im = [x.image for x in nt.nodes if x.type == 'TEX_IMAGE' and x.image and '_c' in x.image.name]; c = np.array(nt.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3])
            if im: im = im[0].copy(); im.scale(16, 16); a = np.array(im.pixels[:]).reshape(-1, 4)[:, :3]; c = (((a + .055)/1.055)**2.4).mean(0)
            mean[k] = c
        return mean[k]
    def mesh(name, v, f, col, rough=.85):
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
        if col is None: me.shade_smooth(); me.materials.append(bpy.data.materials.new(name)); coll.objects.link(bpy.data.objects.new(name, me)); print(name, len(f), 'triangles'); return      # only walked on: corners shared, no colours
        a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.clip(col, 0, 1), np.ones(len(v))].astype(np.float32).ravel()); me.color_attributes.active_color = a
        ma = bpy.data.materials.new(name); ma.use_nodes = True; nt = ma.node_tree; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; p = nt.nodes['Principled BSDF']; nt.links.new(vc.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; ma.use_backface_culling = True; me.materials.append(ma); o = bpy.data.objects.new(name, me); coll.objects.link(o); print(name, sum(len(q) - 2 for q in f), 'triangles')
    d = np.load(HERE / 'cache/floor.npz'); K = np.array([str(d['mats'][i]) for i in d['M']]); V, F = d['V'], d['F']; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); up = n[:, 2] > .3*np.linalg.norm(n, axis=1); kind = {'asphalt': 'asphalt', 'sett': 'sett', 'grass': 'grass', 'hill': 'grass', 'tread': 'steps'}
    for g in ('asphalt', 'sett', 'grass', 'steps', 'calcada'):
        q = np.array([u and kind.get(k, 'calcada') == g for k, u in zip(K, up)]); u, inv = np.unique(V[F[q]].reshape(-1, 3).round(3), axis=0, return_inverse=True); mesh('martim_floor_' + g, u.tolist(), inv.reshape(-1, 3).tolist(), None)      # walked on, never drawn
    d = np.load(HERE / 'cache/view.npz'); K = [str(k) for k in d['mats']]; c = np.array([tone(ALIAS.get(k, k))*np.array(TONE.get(k, (1, 1, 1))) for k in K]); f = d['F']; u, inv = np.unique(np.c_[f.ravel(), np.repeat(d['M'], 3)], axis=0, return_inverse=True); mesh('martim_view', d['V'][u[:, 0]].tolist(), inv.reshape(-1, 3).tolist(), c[u[:, 1]])      # what you see of it from afar
    W = World(); blocks.fill(W); import water; water.fill(W); v, f, c = [], [], []
    for name, w in W.ob.items():
        if name.startswith(('brand', 'rails', 'tram_wire', 'stop', 'lamps', 'water_jets')): continue
        t = colours(w); print('far', name, sum(len(p) - 2 for p in w.f))
        for p, m in zip(w.f, w.m): k = len(v); v += [w.v[i] for i in p]; f.append(list(range(k, k + len(p)))); c += [t[i]*tone(m) for i in p]
    plants_ = json.loads((HERE / 'data/plants.json').read_text())
    for p in [p for p in plants_ if p[0] == 'shrub'][::2]:      # every second shrub, wide: together a low dark strip
        k = len(v); r = .95*p[5]*(p[7] if len(p) > 7 else 1); v += [(p[2] + r*math.cos(a), p[3] + r*math.sin(a), p[4] + .1*p[5]) for a in np.arange(4)*math.tau/4 + p[6]] + [(p[2], p[3], p[4] + .92*p[5])]; f += [[k + i, k + (i + 1) % 4, k + 4] for i in range(4)]; c += [np.array((.020, .030, .010))]*4 + [np.array((.062, .085, .034))]
    WIDE = dict(nettle=.40, park=.52, pale=.44)      # crown radius to height
    for p in plants_:      # every tree of the near version where it stands, as a plain crown
        if p[0] not in WIDE or tuple(p[2:4]) == place.STREET_TREE[:2]: continue
        k = len(v); h, r = p[5], p[5]*WIDE[p[0]]*(p[7] if len(p) > 7 else 1); v += [(p[2] + r*q*math.cos(a), p[3] + r*q*math.sin(a), p[4] + z_*h) for q, z_ in ((.5, .24), (1., .62)) for a in np.arange(5)*math.tau/5 + p[6]] + [(p[2], p[3], p[4] + h)]; f += [[k + i, k + (i + 1) % 5, k + 5 + (i + 1) % 5, k + 5 + i] for i in range(5)] + [[k + 5 + i, k + 5 + (i + 1) % 5, k + 10] for i in range(5)]; t = 1.5 if p[0] == 'pale' else 1.; c += [np.array((.020, .028, .011))*t]*5 + [np.array((.052, .070, .026))*t]*5 + [np.array((.088, .112, .042))*t]
    mesh('martim_far', v, f, np.array(c)); v, f, c = [], [], []; r_ = np.random.default_rng(5)
    for x, y, z, h, r in place.PINES:      # stone pines: bare stem, flat dark crown of a few cushions, light on top (183)
        k = len(v); v += [(x + .28*math.cos(a), y + .28*math.sin(a), z_) for z_ in (z, z + .8*h) for a in np.arange(4)*math.tau/4]; f += [[k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i] for i in range(4)]; c += [np.array((.07, .05, .035))]*8
        for q in range(4):      # flat ragged cushions side by side, nearly black underneath
            a, e = (q + r_.uniform(0, .6))*math.tau/3, .62*r*(q > 0); X, Y, R, t = x + e*math.cos(a), y + e*math.sin(a), r*r_.uniform(.55, .80), r_.uniform(.8, 1.15); k = len(v); zc = z + h*r_.uniform(.80, .90)
            for s_, z_, k_ in ((.55, -.09, .45), (1., .03, .8), (.0, .17, 1.)): v += [(X + R*s_*w_*math.cos(b), Y + R*s_*w_*math.sin(b), zc + h*(z_ + (s_ > 0)*u_)) for b, w_, u_ in zip(np.arange(7)*math.tau/7, r_.uniform(.70, 1.30, 7), r_.uniform(-.025, .025, 7))]; c += [np.array((.075, .095, .032))*k_*t]*7
            f += [[k + j, k + (j + 1) % 7, k + 7 + (j + 1) % 7, k + 7 + j] for j in range(7)] + [[k + 7 + j, k + 7 + (j + 1) % 7, k + 14] for j in range(7)] + [[k + j for j in range(7)][::-1]]
    mesh('martim_pines', v, f, np.array(c)); sys.path.insert(0, str(HERE.parent / 'props')); import trees
    for kind, shape in sorted({(p[0], p[1]) for p in json.loads((HERE / 'data/plants.json').read_text()) if p[0] != 'bed'}):
        x = tree(trees, kind, shape, 'far')
        for i, q in enumerate(x if isinstance(x, (list, tuple)) else [x]): coll.objects.link(bpy.data.objects.new(f'plant_{kind}_{shape}_far_{i}', q))
def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    top = bpy.data.collections.new('martim_moniz'); bpy.context.scene.collection.children.link(top); M = materials(); W = World()
    if not ONLY or 'ground' in ONLY: ground(top, M)
    blocks.fill(W, ONLY)
    if not ONLY or 'water' in ONLY: import water; water.fill(W); (HERE / 'cache/solid.json').write_text(json.dumps(dict(posts=[[round(float(a), 3) for a in p] for p in water.POSTS], walls=[[round(float(a), 3) for a in p] for p in water.WALLS])))
    solid(W, top, M)
    if '--noglb' not in ARG: export('part.glb', top)
    if not ONLY or 'plants' in ONLY: plants(top, M)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True)
def far_main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    c = bpy.data.collections.new('light'); bpy.context.scene.collection.children.link(c); light(c, materials()); export('light.glb', c)
far_main() if kitw.FAR else main()
if kitw.FAILED: print('BROKEN:', *kitw.FAILED); sys.exit(1)
