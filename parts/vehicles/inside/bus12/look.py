# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""First look in Blender: the inside in a plain street. blender -b --factory-startup -P parts/vehicles/inside/bus12/look.py -- <bus12|bus18> <out dir> [view,view] [samples] [bend of the joint, degrees]"""
import json, math, sys, pathlib, bpy
from mathutils import Vector
VEH = pathlib.Path(__file__).resolve().parents[2]; k, out, *r = sys.argv[sys.argv.index('--') + 1:]; out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); D = VEH / 'inside' / k; S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=str(VEH / 'cache/inside' / k / 'raw.glb'))
bend = math.radians(float(r[2])) if len(r) > 2 else 0
for n, q in (('bellows1_0', .25), ('bellows2_0', .5), ('bellows3_0', .75), ('body2_0', 1)):
    if bend: o = bpy.data.objects[n]; o.rotation_mode = 'XYZ'; o.rotation_euler = 0, 0, bend * q      # as near.js
VIEWS = json.load(open(D / 'views.json')); names = r[0].split(',') if r and r[0] else list(VIEWS)
for m in bpy.data.materials:      # the baked light belongs to the page: Cycles has its own
    if m.name.startswith('lamp_inside'): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.
def flat(name, c, rough=.8): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = *c, 1; b.inputs['Roughness'].default_value = rough; return m
def box(at, size, m): bpy.ops.mesh.primitive_cube_add(size=1, location=at); o = bpy.context.object; o.scale = size; o.data.materials.append(m)
box((0, 0, -.05), (300, 300, .08), flat('street', (.16, .15, .14))); pave = flat('pave', (.55, .53, .48)); wall = [flat(f'wall{i}', c) for i, c in enumerate(((.62, .52, .30), (.60, .58, .52), (.55, .36, .30), (.42, .52, .55)))]; dark = flat('window', (.03, .04, .05), .1)
for s in (-1, 1):
    box((s * 6.2, 0, .03), (3.4, 300, .12), pave)
    for i in range(-5, 6):
        box((s * 11, i * 12, 6), (6, 11.9, 12 + i % 3), wall[(i + (s > 0)) % 4])
        for q in range(4):
            for z in (1.6, 5, 8.4, 11.6): box((s * 7.99, i * 12 - 4.5 + 3 * q, z), (.04, 1.2, 2.2), dark)
l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.2; l.angle = .0093; l.color = 1, .93, .82; o = bpy.data.objects.new('sun', l); S.collection.objects.link(o); o.rotation_euler = Vector((-.62, .35, .70)).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('sky'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = .38, .56, .9, 1; w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
c = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); S.collection.objects.link(c); S.camera = c; c.data.clip_start = .03
S.render.engine = 'CYCLES'; S.cycles.samples = int(r[1]) if len(r) > 1 else 64; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 16; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1280, 800, 100; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = 1.3; S.render.image_settings.file_format = 'JPEG'
yup = lambda v: Vector((v[0], -v[2], v[1]))
for n in names: v = VIEWS[n]; c.location = yup(v['eye']); c.rotation_euler = (yup(v['look']) - yup(v['eye'])).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = v.get('mm', 18); S.render.filepath = str(out / f"{n}{'-bent' if bend else ''}.jpg"); bpy.ops.render.render(write_still=True); print('VIEW', n)
