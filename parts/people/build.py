# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""People, one step per call (each cached as cache/<person>_<step>.blend):
blender -b --factory-startup --disable-autoexec -P parts/people/build.py -- --person woman --step body
Steps in order: body, dress, sim, detail, bake, export. Fixed seed per person (cast.py)."""
import argparse, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import body, cast, garments, shoes
a = argparse.ArgumentParser(); a.add_argument('--person', required=True); a.add_argument('--step', required=True)
o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
P = cast.CAST[o.person]; CACHE = HERE / 'cache'; CACHE.mkdir(exist_ok=True)
STEPS = ['body', 'dress', 'sim', 'detail', 'bake', 'export']
REST, MID, POSED, END = 1, 18, 48, 80     # frames: rest pose, pose reached, cloth settled
blend = lambda step: str(CACHE / f'{o.person}_{step}.blend')


def step_body():
    """Needs MPFB: BLENDER_USER_RESOURCES=$PWD/assets/blender-user blender -b -P parts/people/build.py -- --person x --step body"""
    obs = body.make(P); ob, arm = obs['body'], obs['rig']
    J = body.joints(ob, arm, obs['eyes'])
    obs['shoes'] = shoes.build(ob, arm, J, P['shoes'])
    sc = bpy.context.scene; sc.frame_start = REST; sc.frame_end = END
    body.pose(arm, J, None, REST); body.pose(arm, J, P['pose'], POSED)
    # elbows and hands reach their pose early, while the arms are still away from the body, so no hand sweeps through a jacket
    fin = ('lowerarm', 'hand') + body.FINGERS
    for pb in arm.pose.bones:
        if pb.name.startswith(fin): pb.keyframe_insert('rotation_quaternion', frame=MID)
    np.savez(CACHE / f'{o.person}_joints.npz', **J)
    sc.frame_set(POSED)
    print('BODY', {k: (len(x.data.polygons) if x.type == 'MESH' else len(x.data.bones)) for k, x in obs.items()}, 'height', round(J['H'][2], 3), 'crotch', round(J['crotch'][2], 3))
    for n in ('toe.L', 'toe.R', 'foot.L', 'foot.R', 'hand.R', 'head'):
        pb = arm.pose.bones[body.bone(n)]; print('POSED', n, [round(x, 3) for x in pb.head], [round(x, 3) for x in pb.tail])


def step_dress():
    ob = bpy.data.objects['body']; arm = bpy.data.objects['rig']; J = dict(np.load(CACHE / f'{o.person}_joints.npz'))
    sc = bpy.context.scene; sc.frame_set(REST)
    bvh = garments.rest_bvh(ob); H = J['H'][2]
    garments.collision_shoes(bpy.data.objects['shoes'], arm, J, (REST, MID))
    for g in P['clothes']:
        gm = garments.cut(ob, J, g); garments.shape(gm, J, g, bvh)
        if g.get('open'): garments.open_front(gm, J, g['open'])
        if g['kind'] == 'trousers': garments.lengthen(gm, lambda c: (0, 0, -1) if c.z < 0.2 * H else None, g['longer'])
        garments.tidy_edges(gm, J, g, bvh)
        if not g.get('skinned'): garments.remesh(gm, g.get('edge', 0.009)); garments.tidy_edges(gm, J, g, bvh)      # only cloth needs the even mesh
        short, med = garments.edge_stats(gm, 2 * garments.DIST)
        print('GARMENT', g['name'], len(gm.data.polygons), 'faces; median edge', round(med * 1000, 1), 'mm; edges under', 2000 * garments.DIST, 'mm:', round(short * 100, 2), '%')
        assert g.get('skinned') or short < 0.015, f"{g['name']}: too many short edges for the collision distance; cloth would crumple"
        garments.finish(gm, ob, arm, J, g, bvh)
    garments.collision_body(ob, arm, J)
    print('SKIN faces kept by rule', garments.skin_rule(ob, J, P['clothes']), 'of', len(ob.data.polygons))


def step_sim():
    """One garment at a time, inside out. A finished garment is played back from a point cache file and is a collider
    for the later ones, so layers never fight each other (two cloths simulated together crumpled into ropes)."""
    import struct, time
    sc = bpy.context.scene; t0 = time.time()
    todo = [(bpy.data.objects[g['name']], g) for g in P['clothes'] if not g.get('skinned')]
    for ob, g in todo: ob.modifiers['cloth'].show_viewport = False
    for ob, g in todo:
        c = ob.modifiers['cloth']; c.show_viewport = True; c.point_cache.frame_start = REST; c.point_cache.frame_end = END
        grp = bpy.data.collections.new('col_' + ob.name)          # what this garment collides with
        for n in ['body_col', 'shoes_col'] + g.get('over', []): grp.objects.link(bpy.data.objects[n])
        c.collision_settings.collection = grp
        n = len(ob.data.vertices); frames = []
        for f in range(REST, END + 1):
            sc.frame_set(f)
            v = np.empty(n * 3, 'f'); ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co', v); frames.append(v)
        F = np.array(frames).reshape(len(frames), -1, 3); jump = np.linalg.norm(np.diff(F[-12:], axis=0), axis=2)
        print('SIM', ob.name, round(time.time() - t0), 's; still moving at the end, mm per frame: median', round(float(np.median(jump[-1])) * 1000, 2), 'max', round(float(jump[-1].max()) * 1000, 1), flush=True)
        pc2 = CACHE / f'{o.person}_{ob.name}.pc2'
        with open(pc2, 'wb') as fh:
            fh.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, n, float(REST), 1.0, len(frames)))
            for v in frames: fh.write(v.tobytes())
        for m in list(ob.modifiers): ob.modifiers.remove(m)
        mc = ob.modifiers.new('cache', 'MESH_CACHE'); mc.cache_format = 'PC2'; mc.filepath = str(pc2); mc.frame_start = REST; mc.deform_mode = 'OVERWRITE'
        garments.collider(ob, outer=0.003, friction=2)
    sc.frame_set(POSED)


def step_detail():
    """In the pose: freeze everything, hair, phone, hidden skin, edge thickness, cloth materials."""
    import detail, hair
    sc = bpy.context.scene; sc.frame_set(POSED); dg = bpy.context.evaluated_depsgraph_get()
    ob = bpy.data.objects['body']; arm = bpy.data.objects['rig']; J = dict(np.load(CACHE / f'{o.person}_joints.npz'))
    rng = np.random.default_rng(P['seed'])
    gs = [bpy.data.objects[g['name']] for g in P['clothes']]
    for gm, g in zip(gs, P['clothes']):
        detail.freeze(gm, dg)
        if not g.get('skinned'): detail.relax(gm, g.get('relax', 2))
    for n in ('body_col', 'shoes_col'): bpy.data.objects.remove(bpy.data.objects[n])
    eyes = bpy.data.objects['eyes']
    hair.build(ob, eyes, arm, P['hair'], gs[::-1], rng)
    for hand, kind in P.get('holds', {}).items():
        if kind == 'phone': detail.phone(arm, J, hand)
    for n in ('body', 'eyes', 'brows', 'lashes', 'shoes'): detail.freeze(bpy.data.objects[n], dg)
    detail.bald_skin(ob)
    for gm, g in zip(gs, P['clothes']):
        detail.clean_edges(gm, g.get('edge_passes', 6))
        if g.get('collar'): detail.collar(gm, *g['collar'])
        detail.distances(gm); detail.wear(gm, J, g['kind']); detail.panels(gm, J, g.get('panels', g['kind']))
        if g['kind'] == 'trousers': detail.waistband(gm)
        detail.rims(gm, g.get('thick', 0.003))
        gm.data.materials.clear(); gm.data.materials.append(detail.fabric(g['name'], g['fabric']))
    bad = detail.check_cover(ob, gs)
    print('COVER skin faces that should be under cloth but are outside it:', bad)
    assert bad == 0, 'visible skin outside a garment that should cover it'


def step_bake():
    """Low-poly pieces, atlas, baked pictures in tex/, two final objects: <person> (opaque) and <person>_hair (cut-out)."""
    import os, bmesh, bake
    size = int(os.environ.get('PEOPLE_TEX', 2048)); rng = np.random.default_rng(P['seed'])
    ob = bpy.data.objects['body']
    sk = np.empty(len(ob.data.polygons), 'i'); ob.data.attributes['skin'].data.foreach_get('value', sk)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not sk[f.index]], context='FACES'); bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons: p.use_smooth = True
    pieces = [dict(low=bake.low_copy(ob, P.get('skin_ratio', 0.5)), hi=ob, w=1.5), dict(low=bpy.data.objects['eyes'], w=1.5)]
    sh = bpy.data.objects['shoes']; pieces.append(dict(low=sh, w=1.0))
    for x in (sh, bpy.data.objects.get('phone')):       # pieces we built without a UV map
        if x is None: continue
        for y in bpy.context.view_layer.objects: y.select_set(y is x)
        bpy.context.view_layer.objects.active = x; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(island_margin=0.02); bpy.ops.object.mode_set(mode='OBJECT')
    for g in P['clothes']:
        gm = bpy.data.objects[g['name']]; pieces.append(dict(low=bake.low_copy(gm, g.get('tris', 3500) / (2 * len(gm.data.polygons))), hi=gm, w=g.get('texels', 1.0)))
    ph = bpy.data.objects.get('phone')
    if ph: pieces.append(dict(low=ph, w=0.8))
    strip = [dict(low=bpy.data.objects[n], alpha=True, w=1.0) for n in ('brows', 'lashes')]
    bake.atlas([(q['low'], q['w']) for q in pieces], [(q['low'], 1.0) for q in strip])
    arrays = bake.bake_all(pieces + strip, size)
    bake.compose(*arrays, P['hair'], rng, HERE / 'tex', o.person)
    mats = {False: bake.material(o.person, HERE / 'tex', False), True: bake.material(o.person, HERE / 'tex', True)}
    groups = {False: [q['low'] for q in pieces], True: [bpy.data.objects['hair']] + [q['low'] for q in strip]}
    keep = []
    for cut, obs in groups.items():
        for x in obs:
            for uv in [u for u in x.data.uv_layers if u.name != 'atlas']: x.data.uv_layers.remove(uv)
            x.data.materials.clear(); x.data.materials.append(mats[cut])
            for a in [a for a in x.data.attributes if a.name in ('rest', 'hem_d', 'seam_a', 'seam_b', 'wear', 'fold', 'ring', 'patch', 'card', 'part', 'shoe_u', 'depth', 'region', 'side', 'skin', 'bald')]: x.data.attributes.remove(a)
            for vg in list(x.vertex_groups): x.vertex_groups.remove(vg)
        for x in bpy.context.view_layer.objects: x.select_set(x in obs)
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join()
        obs[0].name = o.person + ('_hair' if cut else ''); obs[0].data.name = obs[0].name; obs[0]['final'] = 1; keep.append(obs[0])
        obs[0].data.uv_layers[0].name = 'UVMap'
    for x in list(bpy.data.objects):
        if x not in keep: bpy.data.objects.remove(x)
    for x in keep: print('FINAL', x.name, sum(len(p.vertices) - 2 for p in x.data.polygons), 'triangles')


def step_export():
    """<person>.glb next to this file: what a browser would load."""
    for x in bpy.context.view_layer.objects: x.select_set(True)
    out = HERE / f'{o.person}.glb'
    bpy.ops.export_scene.gltf(filepath=str(out), export_format='GLB', use_selection=True, export_image_format='WEBP', export_image_quality=85, export_apply=True)
    tex = sum(f.stat().st_size for f in (HERE / 'tex').glob(f'{o.person}*.webp'))
    print('GLB', out.name, round(out.stat().st_size / 1e6, 2), 'MB; pictures', round(tex / 1e6, 2), 'MB;', sum(len(p.vertices) - 2 for x in bpy.data.objects if x.type == 'MESH' for p in x.data.polygons), 'triangles')


if o.step != 'body': bpy.ops.wm.open_mainfile(filepath=blend(STEPS[STEPS.index(o.step) - 1]))
globals()['step_' + o.step]()
bpy.ops.file.make_paths_absolute()
bpy.ops.wm.save_as_mainfile(filepath=blend(o.step), compress=True)
print('DONE', o.person, o.step)
