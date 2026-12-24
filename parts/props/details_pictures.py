# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures, counts and GLB test of details.py. python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/details_pictures.py -- check,bikes,levels,wall,ground [samples] [percent]
check: counts, sizes, wall side, one mesh per call, export of every piece at every level to cache/details.glb and back. The others write shots/details-<mode>.jpg."""
import sys, math, pathlib, traceback; D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
import details as d
a = sys.argv[sys.argv.index('--') + 1:]; modes = a[0].split(','); smp = int(a[1]) if len(a) > 1 else 24; pct = int(a[2]) if len(a) > 2 else 60
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
def ends(me): v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); return v.min(0), v.max(0)
for mode in modes:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    def put(me, x, y, z=0, rot=0): o = bpy.data.objects.new('o', me); s.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rot); return o
    if mode == 'check':
        total, bad = 0, []
        for i, (name, (f, where)) in enumerate(d.SET.items()):
            try:
                M = [f(level=l) for l in ('near', 'mid', 'far')]; T = [tris(m) for m in M]; E = [ends(m) for m in M]; total += sum(T); print('PIECE', f'{name:20s}', T, 'materials', [len(m.materials) for m in M], 'size', (E[0][1] - E[0][0]).round(2).tolist(), 'mid', (E[1][1] - E[1][0]).round(2).tolist(), 'far', (E[2][1] - E[2][0]).round(2).tolist())
                assert f(level='near') is M[0] or f(level='near') == M[0], name; assert T[0] >= T[1] >= T[2], name
                for lo, hi in E: assert (lo[1] > -.02 if where == 'wall' else -.002 < lo[2] < .012), (name, lo)
                for lo, hi in E[1:]: assert (lo > E[0][0] - .10).all() and (hi < E[0][1] + .10).all() and (hi - lo > (E[0][1] - E[0][0]) * .30 - .03).all(), (name, 'levels differ in size')
                for m, l in zip(M, ('near', 'mid', 'far')): o = put(m, i * 2.5, 0); o.name = f'{name}_{l}'.replace(' ', '_')
            except Exception: traceback.print_exc(); bad.append(name)      # all failures in one run, the queue is long
        assert not bad, bad
        assert max(tris(d.scooter(k, far=True)) for k in d.BIKES) < 300 and d.scooter(far=True) == d.scooter(level='far')
        out = D / 'cache/details.glb'; out.parent.mkdir(exist_ok=True); bpy.ops.export_scene.gltf(filepath=str(out), export_format='GLB', export_image_format='WEBP', export_vertex_color='ACTIVE', export_all_vertex_colors=False); n = len(d.SET) * 3
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(out)); back = [o for o in bpy.data.objects if o.type == 'MESH']; got = sum(tris(o.data) for o in back); print('GLB', out.stat().st_size, 'bytes, pieces', len(back), 'of', n, 'triangles', got, 'of', total, 'colour layers', {len(o.data.color_attributes) for o in back}, 'images', [(i.name, tuple(i.size)) for i in bpy.data.images], 'materials', sorted(m.name for m in bpy.data.materials)); assert len(back) == n and got == total; continue
    wall = lambda x0, x1, y, h=5.: (bpy.ops.mesh.primitive_cube_add(size=1), setattr(bpy.context.object, 'location', ((x0 + x1) / 2, y - .1, h / 2)), setattr(bpy.context.object, 'scale', (x1 - x0, .2, h)), bpy.context.object.data.materials.append(PLASTER))
    PLASTER = bpy.data.materials.new('w'); PLASTER.use_nodes = True; PLASTER.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.56, .47, .32, 1)
    if mode == 'bikes':
        for me, (x, y, t) in d.bike_row(5, gap=.85, turn=0, seed=3): put(me, x + 1.2, y, 0, t)
        put(d.bicycle(), -1.9, .2, 0, -30); cam, to, mm = (-2.6, 5.2, 1.6), (.2, 0, .55), 34
    elif mode == 'levels':
        for j, l in enumerate(('near', 'mid', 'far')):
            for i, k in enumerate(('scooter maxi', 'scooter classic', 'scooter moto', 'bicycle', 'delivery 0')): put(d.SET[k][0](level=l), 3.6 - i * 1.6, -j * 2.3, 0, 60 if i < 4 else 0)
        cam, to, mm = (.6, 6.5, 3.4), (.4, -2.0, .4), 32
    elif mode == 'wall':
        wall(-4, 4, 0); P = lambda n, x, z, **k: put(d.SET[n][0](**k), x, 0, z); P('awning', 2.0, 2.9); P('name_plate', -.45, 2.75); P('name_plate dark', -.45, 2.3); P('air_conditioner', -2.0, 3.0); P('laundry', -2.4, 2.75); P('cable_bundle', -1.7, 3.95); P('cable_bundle', 2.3, 3.95); P('junction_box', .25, 3.6, drop=-.16); P('junction_box', .9, 2.1); P('junction_box', -3.3, 1.5, drop=1.5); P('doorbells', -.1, 1.45); P('letter_boxes', -.9, 1.35); P('letter_slot', -.1, 1.0); put(d.name_plate('126', letter=.09), -.1, 0, 1.9)
        put(d.flower_pot('box'), -2.9, .15, 1.0); put(d.flower_pot(), -2.0, .3); put(d.delivery(0), 2.1, 0); cam, to, mm = (.3, 6.2, 1.6), (-.1, 0, 2.0), 30
    else:
        wall(-4, 4, 0); [put(d.delivery(i), 2.55 - 1.75 * i, .02) for i in (1, 2, 3)]; put(d.flower_pot(), 1.75, .3); put(d.flower_pot(flowers=None, seed=2), 2.8 + .9, .3); put(d.flower_pot('box', seed=3), -.05 + .0, 1.5); [put(d.drain_cover(k), x, 1.6) for k, x in (('round', 1.6), ('square', .8), ('grate', -1.0))]; put(d.bicycle(stand=False), -3.2, .5, 0, 80); cam, to, mm = (.1, 4.6, 1.6), (-.2, .5, .3), 28
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.location = cam; c.rotation_euler = (Vector(to) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = mm
    bpy.ops.mesh.primitive_plane_add(size=200); m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.36, .33, .28, 1); b.inputs['Roughness'].default_value = .85; bpy.context.object.data.materials.append(m)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.55, .68, .90, 1); bg.inputs[1].default_value = .85
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; l.angle = .0093; l.color = (1, .96, .9); o = bpy.data.objects.new('s', l); s.collection.objects.link(o); o.rotation_euler = Vector((-.45, .60, .65)).to_track_quat('Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for q in p.devices: q.use = q.type == 'METAL'
    s.cycles.device = 'GPU'; s.cycles.samples = smp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1280, 800; s.render.resolution_percentage = pct
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.render.filepath = str(D / 'shots' / f'details-{mode}.jpg'); bpy.ops.render.render(write_still=True); print('WROTE', s.render.filepath)
