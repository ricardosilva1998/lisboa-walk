# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures, counts and GLB test of hills_works.py. python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/hills_works_pictures.py -- check,hills,works,levels [samples] [percent]
Writes shots/hills-works-<mode>.jpg; the GLB of the check goes to cache/ and is removed again."""
import sys, math, pathlib, traceback; D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
import hills_works as h, details as d
a = sys.argv[sys.argv.index('--') + 1:]; modes = a[0].split(','); smp = int(a[1]) if len(a) > 1 else 24; pct = int(a[2]) if len(a) > 2 else 50
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
def ends(me): v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); return v.min(0), v.max(0)
def paint(name, c): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .85; return m
for mode in modes:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    def put(me, x, y, z=0, rot=0): o = bpy.data.objects.new('o', me); s.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rot); return o
    if mode == 'check':
        total, bad = 0, []
        for i, (name, (f, where)) in enumerate(h.SET.items()):
            try:
                M = [f(level=l) for l in ('near', 'mid', 'far')]; t = [tris(m) for m in M]; E = [ends(m) for m in M]; total += sum(t); print('PIECE', f'{name:22s}', t, 'materials', [[q.name for q in m.materials] for m in M], 'size', (E[0][1] - E[0][0]).round(2).tolist())
                assert f(level='near') == M[0] and f(far=True) and t[0] >= t[1] >= t[2], t
                for lo, hi in E: assert where == 'air' or (lo[1] > -.002 if where == 'wall' else -.002 < lo[2] < .012), lo
                for lo, hi in E[1:]: assert (abs(lo - E[0][0]) < .36).all() and (abs(hi - E[0][1]) < .36).all(), 'levels differ in size'
                for m, l in zip(M, ('near', 'mid', 'far')): put(m, i * 5, 0).name = f'{name}_{l}'.replace(' ', '_')
            except Exception: traceback.print_exc(); bad.append(name)
        assert not bad, bad
        for f in (lambda: h.stone_steps(1.2, 1), lambda: h.stone_steps(5, 20, rail='both'), lambda: h.stone_steps(rail=None, wear=0), lambda: h.clothes_line(2.2, rise=.6, seed=4), lambda: h.clothes_line(8, seed=9), lambda: h.tile_sign('LARGO'), lambda: h.tile_sign('ESCADINHAS DE|SÃO CRISTÓVÃO|12'), lambda: h.cone(.75, lean=78), lambda: h.market_stand(1), lambda: h.barrier('block', seed=1)): f()      # other arguments
        out = D / 'cache/hills_works.glb'; out.parent.mkdir(exist_ok=True); bpy.ops.export_scene.gltf(filepath=str(out), export_format='GLB', export_image_format='WEBP', export_vertex_color='ACTIVE', export_all_vertex_colors=False); size = out.stat().st_size
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(out)); back = [o for o in bpy.data.objects if o.type == 'MESH']; got = sum(tris(o.data) for o in back); print('GLB', size, 'bytes, pieces', len(back), 'triangles', got, 'of', total, 'images', [(i.name, tuple(i.size)) for i in bpy.data.images]); assert len(back) == len(h.SET) * 3 and got == total; continue
    PLASTER = paint('w', (.60, .50, .36)); wall = lambda c, e: (bpy.ops.mesh.primitive_cube_add(size=1, location=c), setattr(bpy.context.object, 'scale', e), bpy.context.object.data.materials.append(PLASTER))
    if mode == 'hills':
        wall((-2.3, -1, 3), (.2, 8, 6)); wall((2.3, -1, 3), (.2, 8, 6)); wall((0, -6, 1), (4.6, .2, 9)); put(h.stone_steps(2.6, 10), 0, -.4); put(h.clothes_line(4.4, seed=2), 0, -.6, 4.0); put(h.clothes_line(4.4, seed=5, rise=.2), 0, -2.6, 4.5); put(h.water_tap(), 1.4, .9); put(h.tile_sign(), 2.2, .55, 1.95, 90); put(h.tile_sign('LARGO DO|OUTEIRO'), -2.2, 1.0, 1.9, -90); put(h.handrail(2, 0), -1.75, 2.0)
        cam, to, mm = (-.7, 4.9, 1.65), (.25, 0, 1.75), 24
    elif mode == 'sign':
        wall((0, -.1, 1), (4, .2, 3)); put(h.tile_sign(), 0, 0, 1.75); put(h.tile_sign('LARGO DO|OUTEIRO', level='mid'), .0, 0, 1.40); put(h.water_tap(), -.62, .25, .75); put(h.market_stand(), .95, .02, .35); cam, to, mm = (-.1, 2.5, 1.65), (.12, 0, 1.45), 32
    elif mode == 'works':
        put(h.barrier('boards'), 1.6, 0); put(h.barrier('fence'), -.8, -.2, 0, 4); put(h.barrier('block'), -2.8, 0); put(h.barrier('block', seed=1), -4.05, .02); [put(h.cone(seed=i), 2.7 - i * .9, 1.0 + .1 * (i % 2)) for i in range(3)]; put(h.cone(.75), -.35, 1.1); put(h.cone(lean=78), -1.0, 1.5, 0, 60)
        [put(h.work_sign(k), 3.1 - i * 1.25, -1.9) for i, k in enumerate(h.SIGNS)]; [put(h.warning_plate(), x, .9) for x in (-1.9, -2.7)]; cam, to, mm = (-.2, 5.6, 1.7), (-.35, 0, .55), 30
    else:
        K = ('stone_steps', 'water_tap', 'cone', 'barrier boards', 'barrier fence', 'barrier block', 'warning_plate', 'work_sign works', 'market_stand')
        for j, l in enumerate(('near', 'mid', 'far')): [put(h.SET[k][0](level=l), x, -j * 3.6) for k, x in zip(K, (6.8, 4.9, 4.1, 2.7, .3, -1.7, -2.8, -3.8, -5.6))]
        cam, to, mm = (0, 9.5, 5.2), (.4, -3.2, .2), 32
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.location = cam; c.rotation_euler = (Vector(to) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = mm
    bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.data.materials.append(paint('g', (.36, .33, .28)))
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.55, .68, .90, 1); bg.inputs[1].default_value = .85
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; l.angle = .0093; l.color = (1, .96, .9); o = bpy.data.objects.new('s', l); s.collection.objects.link(o); o.rotation_euler = Vector((-.30, .55, .75)).to_track_quat('Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for q in p.devices: q.use = q.type == 'METAL'
    s.cycles.device = 'GPU'; s.cycles.samples = smp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1280, 800; s.render.resolution_percentage = pct
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.render.filepath = str(D / 'shots' / f'hills-works-{mode}.jpg'); bpy.ops.render.render(write_still=True); print('WROTE', s.render.filepath)
