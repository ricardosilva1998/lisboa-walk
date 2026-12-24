# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One picture of a .blend file with Cycles on the graphics card, to compare two computers. Same script on Mac and Windows:
blender -b FILE.blend --factory-startup --disable-autoexec --python-exit-code 1 --python render.py -- OUT.png [SAMPLES]
Frames everything in the file from the south-west, with sun and plain sky; prints the card and the seconds. Writes only OUT.png."""
import sys, time
import bpy
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, samples = a[0], int(a[1]) if len(a) > 1 else 512
s = bpy.context.scene; prefs = bpy.context.preferences.addons['cycles'].preferences
kind = 'METAL' if sys.platform == 'darwin' else 'OPTIX'
prefs.compute_device_type = kind; prefs.get_devices(); cards = [d for d in prefs.devices if d.type == kind]
assert cards, f'no {kind} card'
for d in prefs.devices: d.use = d.type == kind
m = [o for o in s.objects if o.type == 'MESH' and o.visible_get()]
pts = [o.matrix_world @ Vector(c) for o in m for c in o.bound_box]
lo, hi = (Vector(f(p[i] for p in pts) for i in range(3)) for f in (min, max)); mid, size = (lo + hi) / 2, (hi - lo).length
for o in list(s.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
def add(data, rot, loc=(0, 0, 0)): o = bpy.data.objects.new('x', data); s.collection.objects.link(o); o.rotation_euler, o.location = rot, loc; return o
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy, sun.angle = 4, .009; add(sun, (.9, 0, .6))
cam = bpy.data.cameras.new('cam'); cam.lens, cam.clip_end = 50, 5000; way = Vector((-.7, -1, .35)).normalized()
s.camera = add(cam, (-way).to_track_quat('-Z', 'Y').to_euler(), mid + way * size * 1.15)
w = bpy.data.worlds.new('sky'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .6, .85, 1); s.world = w
r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; r.filepath = out; r.image_settings.file_format = 'PNG'
r.use_compositing = r.use_sequencer = False   # nothing stored in the file may write files of its own or change the picture
c = s.cycles; c.device, c.samples, c.use_adaptive_sampling, c.use_denoising, c.seed = 'GPU', samples, False, False, 1
for n in (1, 2):   # the first run also prepares the card; the second is the fair number
    t = time.time(); bpy.ops.render.render(write_still=True); print(f'RESULT {bpy.app.version_string} | {cards[0].name} | {len(m)} objects | {samples} samples | run {n}: {time.time() - t:.1f} s', flush=True)
