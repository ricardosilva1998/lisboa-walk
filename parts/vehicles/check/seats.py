# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What a visitor sees from inside tram 28, in a plain street: blender -b --factory-startup -P parts/vehicles/check/seats.py -- <out dir> [name,name]. Eyes in the frame of tram_run.py: x right, y towards the nose, z over the rail"""
import json, math, sys, pathlib
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parents[1]; a = sys.argv[sys.argv.index('--') + 1:]; out = pathlib.Path(a[0]); out.mkdir(parents=True, exist_ok=True); only = a[1].split(',') if len(a) > 1 else None
bpy.ops.wm.open_mainfile(filepath=str(HERE / 'tram_stage/run.blend')); S = bpy.context.scene
for o in bpy.data.objects:
    if o.name == 'body': o.rotation_euler[2] = 0      # nose to +y
EYES = {'left': ((-.84, .30, 1.95), (-20, 1.2, 1.6), 20), 'left_front': ((-.84, .30, 1.95), (-.35, 9, 1.75), 20), 'right': ((.83, -1.28, 1.95), (20, 4, 1.7), 20), 'right_front': ((.83, -1.28, 1.95), (.1, 9, 1.75), 20), 'floor': ((-.84, .30, 1.95), (-.2, 1.6, .75), 20), 'back': ((-.84, .30, 1.95), (0, -9, 1.7), 20), 'stand': ((-.15, 2.05, 2.36), (0, 9, 1.9), 20), 'up': ((-.84, .30, 1.95), (.3, 3, 3.1), 20)}
def flat(name, c, rough=.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = *c, 1; b.inputs['Roughness'].default_value = rough; return m
def box(at, size, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at); o = bpy.context.object; o.scale = size; o.data.materials.append(m)
box((0, 0, -.05), (300, 300, .08), flat('street', (.16, .15, .14))); pave = flat('pave', (.55, .53, .48)); wall = [flat(f'wall{i}', c) for i, c in enumerate(((.62, .52, .30), (.60, .58, .52), (.55, .36, .30), (.42, .52, .55)))]; dark = flat('window', (.03, .04, .05), .1)
for s in (-1, 1):
    box((s * 4.2, 0, .03), (2.4, 300, .12), pave)
    for i in range(-5, 6):
        box((s * 8.4, i * 12, 7), (6, 11.9, 14), wall[(i + (s > 0)) % 4])
        for k in range(4):
            for z in (1.6, 5, 8.4, 11.6): box((s * 5.39, i * 12 - 4.5 + 3 * k, z), (.04, 1.2, 2.2), dark)
sun = json.load(open(HERE.parents[1] / 'layout.json'))['sun']['to_sun_xyz']; l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.2; l.angle = .0093; l.color = 1, .93, .82; o = bpy.data.objects.new('sun', l); S.collection.objects.link(o); o.rotation_euler = Vector(sun).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('sky'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = .38, .56, .9, 1; w.node_tree.nodes['Background'].inputs[1].default_value = .9
c = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); S.collection.objects.link(c); S.camera = c; c.data.clip_start = .1
S.render.engine = 'CYCLES'; S.cycles.samples = 96; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1280, 720, 100; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = .4; S.render.image_settings.file_format = 'JPEG'
for n, (at, to, mm) in EYES.items():
    if only and n not in only: continue
    c.location = at; c.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = mm; S.render.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('SEAT', n)
