# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Counts and pictures of avenida_river. python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/avenida_river_pictures.py -- check,avenida,river,levels [samples] [percent]
check: triangles, sizes, one mesh per call, export to cache/avenida_river.glb and back. The others write shots/ar-<mode>.jpg."""
import sys, math, pathlib; D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
import avenida_river as ar
a = sys.argv[sys.argv.index('--') + 1:]; modes = a[0].split(','); smp = int(a[1]) if len(a) > 1 else 24; pct = int(a[2]) if len(a) > 2 else 60; LV = ('near', 'mid', 'far')
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
def ends(me): v = np.array([p.co for p in me.vertices]); return v.min(0), v.max(0)
for mode in modes:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    def put(me, x, y, z=0, rot=0): o = bpy.data.objects.new('o', me); s.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rot); return o
    def cafe_at(x, y, **k): [put(me, x + p, y + q, 0, t) for me, (p, q, t) in ar.cafe_set(**k)]
    if mode == 'check':
        total = 0
        for name, f in ar.SET.items():
            M = [f(level=l) for l in LV]; N = [tris(m) for m in M]; E = [ends(m) for m in M]; total += sum(N); print('PIECE', f'{name:14s}', N, 'materials', [len(m.materials) for m in M], 'size', *[(hi - lo).round(2).tolist() for lo, hi in E])
            assert f(level='near') == M[0] and f(far=True) == M[2] and N[0] > N[1] >= N[2], name
            for lo, hi in E: assert (abs(lo[2]) < .012 or name == 'chain') and (abs(lo - E[0][0]) < .16).all() and (abs(hi - E[0][1]) < .16).all(), (name, 'levels differ in size', lo, hi)
            for i, m in enumerate(M): put(m, total % 17, i)
        for l in LV: c = ar.cafe_set(level=l); assert len(c) == 4 and len({m.name for m, _ in c}) == 2; print('PIECE cafe_set', l, 'table', tris(c[0][0]), 'chair', tris(c[1][0]))
        out = D / 'cache/avenida_river.glb'; out.parent.mkdir(exist_ok=True); bpy.ops.export_scene.gltf(filepath=str(out), export_format='GLB', export_image_format='WEBP', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(out)); back = [o.data for o in bpy.data.objects if o.type == 'MESH']; got = sum(map(tris, back)); print('GLB', out.stat().st_size, 'bytes', len(back), 'meshes', got, 'of', total, sorted(m.name for m in bpy.data.materials)); assert got == total and len(back) == 3 * len(ar.SET); continue
    if mode == 'avenida':
        put(ar.iron_bench(), 2.6, 0, 0, 10); put(ar.stone_bench(), .1, -.7); put(ar.flower_tub(), 1.35, .7); cafe_at(-1.0, 1.0, seed=2); put(ar.taxi_sign(), -1.6, -.9, 0, -8); put(ar.bike_dock(), -3.4, -.3, 0, -15); put(ar.litter_bin(), 3.95, .4); cam, to, mm = (.2, 6.4, 1.65), (-.1, 0, .95), 27
    elif mode == 'river':
        for x in (-1.2, 1.2, 3.6): put(ar.bollard(seed=int(x)), x, 0)
        put(ar.chain(), 0, 0); put(ar.chain(), 2.4, 0); put(ar.fishing_rods(), -2.9, -.5); put(ar.lifebuoy_post(), .1, .7, 0, 8); put(ar.river_lamp(), 2.3, -.9); put(ar.bollard('drum'), 1.55, 1.0); put(ar.bollard('slim'), -1.35, 1.1); put(ar.litter_bin(), 3.2, .8); cam, to, mm = (.2, 6.4, 1.65), (.1, 0, 1.35), 27
    else:
        for j, l in enumerate(LV):
            for i, k in enumerate(ar.SET): put(ar.SET[k](level=l), 9.5 - i * 1.6 - (i > 3) * .5, -j * 3.2, 0, 60 if k in ('bike_dock', 'chain', 'fishing_rods') else 0)
        cam, to, mm = (0, 11, 4.2), (-.2, -2.5, .7), 26
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.location = cam; c.rotation_euler = (Vector(to) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = mm
    bpy.ops.mesh.primitive_plane_add(size=200); m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.36, .33, .28, 1); b.inputs['Roughness'].default_value = .85; bpy.context.object.data.materials.append(m)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.55, .68, .90, 1); bg.inputs[1].default_value = .85
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; l.angle = .0093; l.color = (1, .96, .9); o = bpy.data.objects.new('s', l); s.collection.objects.link(o); o.rotation_euler = Vector((-.45, .60, .65)).to_track_quat('Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for q in p.devices: q.use = q.type == 'METAL'
    s.cycles.device = 'GPU'; s.cycles.samples = smp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1280, 800; s.render.resolution_percentage = pct
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.render.filepath = str(D / 'shots' / f'ar-{mode}.jpg'); bpy.ops.render.render(write_still=True); print('WROTE', s.render.filepath)
