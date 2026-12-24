# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures and counts of street_props. python3 tools/slot.py blender -b --factory-startup -P parts/props/street_pictures.py -- tall,low,under [samples] [percent]
Writes shots/street-<mode>.jpg: tall = lamps, lantern, parasol (far versions behind); low = the small pieces from eye height, 3 m (far behind); under = the lantern from below. Asserts sizes and triangle limits."""
import sys, math, pathlib; D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); sys.dont_write_bytecode = True
import bpy
from mathutils import Vector
import street_props as sp
a = sys.argv[sys.argv.index('--') + 1:]; modes = a[0].split(','); smp = int(a[1]) if len(a) > 1 else 24; pct = int(a[2]) if len(a) > 2 else 100
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
def size(me): v = [p.co for p in me.vertices]; return [round(max(q[i] for q in v) - min(q[i] for q in v), 2) for i in range(3)]
for mode in modes:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    def put(me, x, y, z=0, rot=0): o = bpy.data.objects.new('o', me); s.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rot); return o
    ALL = {'tall': ('arcade_lantern', 'square_lamp', 'lisbon_lamp', 'parasol'), 'low': ('planter', 'planter_hedge', 'wheelie_bin', 'folding_chair'), 'under': ('arcade_lantern',), 'lamp': ('square_lamp',), 'lamptop': ('square_lamp',)}[mode]
    M = {n: [(lambda far, h=n.endswith('hedge'): sp.planter(hedge=h, far=far)) if n.startswith('planter') else (lambda far, f=getattr(sp, n): f(far=far))][0] for n in ALL}
    M = {n: (f(False), f(True)) for n, f in M.items()}
    for n, (me, far) in M.items(): print('PIECE', n, 'tris', tris(me), tris(far), 'size', size(me), size(far))
    if mode == 'tall':
        assert max(p.co.z for p in M['arcade_lantern'][0].vertices) < .001, 'the lantern hangs from its origin'
        assert tris(M['parasol'][1]) < 150 and tris(M['arcade_lantern'][0]) <= 5500 and tris(M['arcade_lantern'][1]) <= 260 and abs(size(M['arcade_lantern'][0])[2] - 2.75) < .05
        for k, far in ((0, 0), (1, 1)):
            y = 7 * k; dx = 1.2 * k
            put(M['arcade_lantern'][far], -4.6 + dx, y, 6.0); put(M['square_lamp'][far], -1.9 + dx, y); put(M['lisbon_lamp'][far], .6 + dx, y, 0, 25); put(M['parasol'][far], 4.4 + dx, y)
        for name, x in (('lamp_ornate', 8.5), ('lamp_modern', 11.0)): put(sp.rossio(name), x, 7)
        put(sp.rossio('bench'), 6.5, 3); cam, to, mm = (.3, -17.5, 3.0), (.8, 1, 4.1), 35
    elif mode == 'low':
        for far, y in ((0, 0), (1, 3.4)):
            put(M['planter'][far], -1.95, y); put(M['planter_hedge'][far], -.45, y); put(M['wheelie_bin'][far], .75, y, 0, 25); put(M['folding_chair'][far], 1.75, y, 0, 145)
        put(M['folding_chair'][0], 1.55, 1.3, 0, -55)
        cam, to, mm = (.0, -3.0, 1.6), (.0, .6, .50), 30
    elif mode in ('lamp', 'lamptop'):      # from a walker's eye, like photo 1203
        assert tris(M['square_lamp'][0]) <= 9000 and tris(M['square_lamp'][1]) <= 320 and abs(size(M['square_lamp'][0])[2] - 8.6) < .05
        put(M['square_lamp'][0], 0, 0)
        if mode == 'lamp': put(M['square_lamp'][1], 2.6, 3); cam, to, mm = (.4, -17, 1.65), (.7, 0, 4.4), 45
        else: cam, to, mm = (0, -14, 1.65), (0, 0, 7.55), 165
    else:
        put(M['arcade_lantern'][0], 0, 0, 7.0)
        cam, to, mm = (.6, -3.6, 1.6), (0, 0, 5.6), 55
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.location = cam; c.rotation_euler = (Vector(to) - Vector(cam)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = mm
    bpy.ops.mesh.primitive_plane_add(size=200); m = bpy.data.materials.new('g'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.36, .33, .28, 1); b.inputs['Roughness'].default_value = .85; bpy.context.object.data.materials.append(m)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.55, .68, .90, 1); bg.inputs[1].default_value = .85
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 4; l.angle = .0093; l.color = (1, .96, .9); o = bpy.data.objects.new('s', l); s.collection.objects.link(o); o.rotation_euler = Vector((-.45, -.55, .70)).to_track_quat('Z', 'Y').to_euler()
    s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    s.cycles.device = 'GPU'; s.cycles.samples = smp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = (700, 1100) if mode in ('under', 'lamp') else (900, 1070) if mode == 'lamptop' else (1100, 700); s.render.resolution_percentage = pct
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 88; s.render.filepath = str(D / 'shots' / f'street-{mode}.jpg'); bpy.ops.render.render(write_still=True); print('WROTE', s.render.filepath)
