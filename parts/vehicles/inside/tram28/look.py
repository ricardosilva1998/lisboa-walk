# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures from the seats in Blender, in a plain street: python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/inside/tram28/look.py -- <out dir> [view,view] [samples] [baked]. baked: the finished inside.glb (the one beside it in the cache, if there is one) as the walk's sky light shows it (picture times baked light, no shine, no lamps' glow), at the walk's exposure. Needs cache/inside/tram28/shell.glb (shell.py) and raw.glb (build.py): Cycles makes its own light, so the file without the baked one. Views: views.json, three.js frame"""
import json, pathlib, sys, bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; C = HERE.parents[1] / 'cache/inside' / HERE.name; out, *r = sys.argv[sys.argv.index('--') + 1:]; out = pathlib.Path(out).resolve(); out.mkdir(parents=True, exist_ok=True); V = json.loads((HERE / 'views.json').read_text()); S = bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; BAKED = 'baked' in r
for f in (C / 'shell.glb', (C if (C / 'inside.glb').exists() else HERE) / 'inside.glb' if BAKED else C / 'raw.glb'): bpy.ops.import_scene.gltf(filepath=str(f))
for m in bpy.data.materials:
    if not m.use_nodes or not (b := m.node_tree.nodes.get('Principled BSDF')): continue
    N, L = m.node_tree.nodes, m.node_tree.links
    if m.name == 'lamp_inside':
        b.inputs['Emission Strength'].default_value = 1.25
        if not b.inputs['Emission Color'].is_linked: b.inputs['Emission Color'].default_value = 1, .84, .6, 1
    if 'glass' in m.name:      # thin pane: clear with a weak reflection; the browser draws it from the same alpha
        N.clear(); o, t, g, x, f = (N.new('ShaderNode' + k) for k in ('OutputMaterial', 'BsdfTransparent', 'BsdfGlossy', 'MixShader', 'Fresnel')); t.inputs[0].default_value = .86, .89, .88, 1; g.inputs['Roughness'].default_value = .02; f.inputs[0].default_value = 1.35; geo, ml = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeVectorMath'); L.new(f.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
        k = N.new('ShaderNodeLayerWeight'); k.inputs[0].default_value = .12; L.new(k.outputs['Fresnel'], x.inputs[0]); continue
    if m.name.split('.')[0] in ('wood', 'vinyl', 'floor', 'gloss', 'matt', 'metal', 'note'):      # corner colour times picture, as in three.js; the raw file holds half of it
        l = b.inputs['Base Color'].links; src = l[0].from_socket
        a, x = N.new('ShaderNodeVertexColor'), N.new('ShaderNodeVectorMath'); a.layer_name = next(d.data.color_attributes[0].name for d in bpy.data.objects if d.type == 'MESH' and m.name in d.data.materials and d.data.color_attributes); y = N.new('ShaderNodeVectorMath'); y.operation = x.operation = 'MULTIPLY'; L.new(src, x.inputs[0]); L.new(a.outputs[0], x.inputs[1]); L.new(x.outputs[0], y.inputs[0]); y.inputs[1].default_value = (.34,) * 3 if BAKED else (2, 2, 2); L.new(y.outputs[0], b.inputs['Emission Color' if BAKED else 'Base Color'])
        if BAKED: [L.remove(k) for k in list(b.inputs['Base Color'].links) + list(b.inputs['Metallic'].links)]; b.inputs['Base Color'].default_value = 0, 0, 0, 1; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Strength'].default_value = 1      # .34: brightness of this sky times AO
def flat(name, c, rough=.8): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = *c, 1; b.inputs['Roughness'].default_value = rough; return m
cube = bpy.data.meshes.new('cube'); cube.from_pydata([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def box(at, size, m): d = cube.copy(); d.materials.append(m); o = bpy.data.objects.new('box', d); o.location = at; o.scale = size; S.collection.objects.link(o)
walls = [flat(f'wall{i}', c) for i, c in enumerate(((.62, .47, .24), (.60, .57, .50), (.52, .33, .27), (.40, .48, .50), (.66, .60, .44)))]; dark, white, pave = flat('window', (.03, .035, .04), .15), flat('frame', (.68, .66, .60)), flat('pave', (.50, .48, .43)); box((0, 0, -.05), (300, 300, .1), flat('street', (.17, .16, .15)))
for s in (-1, 1):
    box((s * 6.0, 0, .05), (3.2, 300, .14), pave)
    for i in range(-4, 5):
        box((s * 10.6, i * 11, 6.5), (6, 10.95, 13 + i % 3), walls[(i * 2 + (s > 0)) % 5])
        for q in range(4):
            for z in (1.7, 5, 8.2, 11.2): Y = i * 11 - 4.1 + 2.75 * q; box((s * 7.59, Y, z), (.06, 1.36, 2.3), white); box((s * 7.57, Y, z), (.06, 1.10, 2.04), dark); [box((s * 7.55, Y + a, z + b), (.05, c, d), white) for a, b, c, d in ((0, 0, .07, 2.1), (0, .4, 1.1, .06))]
l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.2; l.angle = .0093; l.color = 1, .93, .82; o = bpy.data.objects.new('sun', l); S.collection.objects.link(o); o.rotation_euler = Vector((-.55, .30, .78)).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('sky'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = .45, .62, .92, 1; w.node_tree.nodes['Background'].inputs[1].default_value = 1.1
c = bpy.data.objects.new('eye', bpy.data.cameras.new('eye')); S.collection.objects.link(c); S.camera = c; c.data.clip_start = .03
S.render.engine = 'CYCLES'; S.cycles.samples = int(r[1]) if len(r) > 1 else 64; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 24; S.cycles.max_bounces = 8; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1280, 800, 100; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = .07 if BAKED else 2.3; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92
yup = lambda v: Vector((v[0], -v[2], v[1]))
for n in (r[0].split(',') if r and r[0] else V): v = V[n]; c.location = yup(v['eye']); c.rotation_euler = (yup(v['look']) - yup(v['eye'])).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = v.get('mm', 20); S.render.filepath = str(out / f'{n}.jpg'); bpy.ops.render.render(write_still=True); print('VIEW', n)
