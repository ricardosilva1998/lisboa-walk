# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures from inside in Blender, true light (sun of layout.json, sky, the lamps), with the present train round it and a plain coast outside: river on the left, street on the right.
python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/inside/cascais/look.py -- <out dir> [view,view|-] [samples]      needs cache/inside/cascais/placed.glb and outer.glb (quick.py ... split); views: shots.json, three.js frame"""
import json, math, pathlib, sys, bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; W = HERE.parents[1] / 'cache/inside/cascais'; out, *r = sys.argv[sys.argv.index('--') + 1:]; out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; [bpy.ops.import_scene.gltf(filepath=str(W / f)) for f in ('placed.glb', 'outer.glb')]
for m in bpy.data.materials:
    if not (m.node_tree and (b := m.node_tree.nodes.get('Principled BSDF'))): continue
    N, L = m.node_tree.nodes, m.node_tree.links; n = m.name.split('.')[0]
    if n == 'lamp_inside': b.inputs['Emission Strength'].default_value = 3.2; b.inputs['Emission Color'].default_value = 1, .88, .70, 1
    if n == 'train_glass': N.clear(); o, t, g, x, k = (N.new('ShaderNode' + q) for q in ('OutputMaterial', 'BsdfTransparent', 'BsdfGlossy', 'MixShader', 'LayerWeight')); t.inputs[0].default_value = .84, .87, .86, 1; g.inputs['Roughness'].default_value = .02; k.inputs[0].default_value = .10; L.new(k.outputs['Fresnel'], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    if n not in ('inside_glass', 'train_glass'): m.use_backface_culling = False
def flat(name, c, rough=.8): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = *c, 1; b.inputs['Roughness'].default_value = rough; return m
cube = bpy.data.meshes.new('cube'); cube.from_pydata([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def box(at, size, m): d = cube.copy(); d.materials.append(m); o = bpy.data.objects.new('box', d); o.location = at; o.scale = size; S.collection.objects.link(o)
walls = [flat(f'wall{i}', c) for i, c in enumerate(((.62, .47, .24), (.60, .57, .50), (.52, .33, .27), (.40, .48, .50), (.66, .60, .44)))]; dark, white = flat('window', (.03, .035, .04), .15), flat('frame', (.68, .66, .60))
box((6, 0, -.5), (30, 600, .6), flat('ballast', (.17, .15, .13))); box((14, 0, -.12), (9, 600, .1), flat('street', (.10, .10, .10))); box((-9.5, 0, -.1), (.6, 600, 1.0), flat('quay', (.42, .39, .33))); sea = flat('river', (.05, .11, .13), .06); box((-1010, 0, -3.05), (2000, 4000, .1), sea); t = sea.node_tree; n, b_ = t.nodes.new('ShaderNodeTexNoise'), t.nodes.new('ShaderNodeBump'); g = t.nodes.new('ShaderNodeNewGeometry'); n.inputs['Scale'].default_value = .9; n.inputs['Detail'].default_value = 6; b_.inputs['Distance'].default_value = .25; t.links.new(g.outputs['Position'], n.inputs['Vector']); t.links.new(n.outputs[0], b_.inputs['Height']); t.links.new(b_.outputs[0], t.nodes['Principled BSDF'].inputs['Normal'])
hill = flat('hills', (.20, .25, .27)); [box((-1900 + 40 * math.sin(i), i * 160 - 1900, 0), (200, 170, 90 + 50 * math.sin(i * 1.7) + 30 * math.sin(i * .6)), hill) for i in range(25)]
for i in range(-9, 10):
    box((24, i * 13, 6.5), (8, 12.9, 13 + 2 * (i % 3)), walls[i * 2 % 5])
    for q in range(4):
        for z in (1.7, 5, 8.2, 11.2): Y = i * 13 - 4.8 + 3.2 * q; box((19.97, Y, z), (.08, 1.4, 2.3), white); box((19.95, Y, z), (.08, 1.12, 2.04), dark)
sun = json.loads((HERE.parents[3] / 'layout.json').read_text())['sun']['to_sun_xyz']; l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.0; l.angle = .0093; l.color = 1, .93, .82; o = bpy.data.objects.new('sun', l); S.collection.objects.link(o); o.rotation_euler = Vector((sun[0], sun[1] - .35, sun[2])).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('sky'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = .47, .63, .90, 1; w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
c = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); S.collection.objects.link(c); S.camera = c; c.data.clip_start = .03; c.data.clip_end = 4000; c.data.sensor_fit = 'VERTICAL'
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; S.cycles.device = 'GPU'
S.cycles.samples = int(r[1]) if len(r) > 1 else 64; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 24; S.cycles.max_bounces = 8; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1280, 800, 100; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = 1.75; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92
yup = lambda v: Vector((v[0], -v[2], v[1])); I = json.loads((HERE / 'inside.json').read_text()); V = json.loads((HERE / 'shots.json').read_text())
for n, (eye, to, *more) in V.items():
    if r and r[0] != '-' and not any(n.startswith(k) for k in r[0].split(',')): continue
    q = I['seats'][eye] if isinstance(eye, int) else None; e = q['eye'] if q else eye; to = to or [q['turn'], 4]; a, b = math.radians(to[0]), math.radians(to[1]); d = Vector(to) - Vector(e) if len(to) == 3 else Vector((-math.sin(a) * math.cos(b), -math.sin(b), -math.cos(a) * math.cos(b))); c.location = yup(e); c.rotation_euler = yup(d).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(more[0] if more else 60); S.render.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('VIEW', n, flush=True)
