# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the place: preview.py of Terreiro do Trigo with our files, the north side mirrored as in near.js.
context.py ; node parts/chiado/rows.mjs parts/santa_apolonia/data/houses.json parts/santa_apolonia/cache/rows.glb      first, then
python3 tools/slot.py blender -b --factory-startup -P parts/santa_apolonia/preview.py -- square hall [--page] [--samples 40] [--width 1280]   -> shots/v-<camera>.jpg (cameras: views.json)"""
import pathlib, math
ME = pathlib.Path(__file__).resolve().parent; s_ = (ME.parent / 'terreiro_do_trigo/preview.py').read_text()
def r(a, b):
    global s_; assert s_.count(a) == 1, a; s_ = s_.replace(a, b)
r("HERE = pathlib.Path(__file__).resolve().parent;", "HERE = ME;"); r("'cams.json'", "'views.json'"); r("(['floor', 'marks_far'] if LIGHT else ['near']) + ['cache/rows']", "(['floor', 'station_far', 'sides_far', 'blocks_far', '../museu_militar/museum_far'] if LIGHT else ['ground', 'station', 'sides', 'hall', 'blocks', 'things', '../museu_militar/museum']) + ['cache/rows']")
r("for m in bpy.data.materials:      # colours", """import math
from mathutils import Matrix
A_, B_ = Vector((1312.3, -439.2, 0)), Vector((1338.4, -482.4, 0)); d_ = (B_ - A_).normalized(); M_ = (A_ + B_) / 2; bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('sides')]:
    c = o.copy(); s.collection.objects.link(c); k_ = 2 * M_.dot(d_); c.parent = None; c.matrix_world = Matrix([[(i == j) - 2 * d_[i] * d_[j] for j in range(3)] + [k_ * d_[i]] for i in range(3)] + [[0, 0, 0, 1]]) @ o.matrix_world
if not LIGHT:      # trees: middle models of parts/cebolas, as near.js places them
    was = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(HERE.parent / 'cebolas/trees_mid.glb')); new = [o for o in bpy.data.objects if o not in was]; bpy.context.view_layer.update(); kinds = {}
    for o in new:
        if o.type == 'MESH': kinds.setdefault(o.name.split('_')[0], []).append((o.data, o.matrix_world.copy()))
    [setattr(o, 'hide_render', True) for o in new]
    for t in json.loads((HERE / 'data/trees_placed.json').read_text()):
        for me, w in kinds.get(t['kind'], ()): c = bpy.data.objects.new('tree', me); s.collection.objects.link(c); c.matrix_world = Matrix.Translation((t['x'], t['y'], t['z'])) @ Matrix.Rotation(t['turn'], 4, 'Z') @ Matrix.Diagonal((t['wide'], t['wide'], t['high'], 1)) @ w
if not LIGHT:      # furniture of the hall, as furnish() in near.js
    was = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(HERE.parent / 'props/station_hall.glb')); new = {o.name.split('.')[0]: o for o in bpy.data.objects if o not in was}
    for n_, x_, y_, z_, t_ in json.loads((HERE / 'data/hall_things.json').read_text()): c = new[n_].copy(); s.collection.objects.link(c); c.matrix_world = Matrix.Translation((x_, y_, z_)) @ Matrix.Rotation(t_, 4, 'Z')
    [setattr(o, 'hide_render', True) for o in new.values()]
if not LIGHT:      # the trains, as parked() in near.js
    u_ = Vector((d_.y, -d_.x, 0)); way_ = lambda l, o: next((a[1] + (b[1] - a[1]) * (o - a[0]) / (b[0] - a[0]) for a, b in zip(l, l[1:]) if o >= b[0]), l[-1][1]); at_ = lambda l, o: A_ + u_ * o + d_ * way_(l, o)
    for file, line in (('train2', ((-28.59, 29.72), (-35.83, 29.64), (-156.56, 29.03), (-164.11, 28.99), (-292.4, 28.56))), ('alfa', ((-27.51, 20.34), (-34.74, 20.26), (-156.53, 21.39), (-164.45, 21.45), (-300.64, 19.96)))):
        was = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(HERE.parent / f'vehicles/out/{file}.glb')); new = [o for o in bpy.data.objects if o not in was]
        for o in new:
            if o.name.startswith(('train_LOD1', 'train_LOD2')): [setattr(c, 'hide_render', True) for c in o.children_recursive]
            elif o.name.startswith('train_LOD0'):
                for c in o.children:
                    d = -c.location.y; a, b = (at_(line, -30.75 - d + e) for e in (8.5, -8.5)); r_ = c.rotation_quaternion.to_matrix().to_4x4() if c.rotation_mode == 'QUATERNION' else c.rotation_euler.to_matrix().to_4x4(); c.matrix_world = Matrix.Translation((*((a + b) / 2).xy, -6.14)) @ Matrix.Rotation(math.atan2((a - b).y, (a - b).x) - math.pi / 2, 4, 'Z') @ r_
for m in bpy.data.materials:      # colours""")
r("names = a or list(CAMS)", "PAGE = '--page' in a; a = [q for q in a if q not in ('--page', '--train')]; names = a or list(CAMS)"); r("'far' if LIGHT else 'v'", "'far' if LIGHT else 'page' if PAGE else 'v'")
r("r = s.render;", """for o in bpy.data.objects:
    if o.name.startswith('brand_'): o.hide_render = True      # as online
if PAGE:      # rooms as the page lights them: every face gets the open sky by its slope, nothing shades anything; for the painted light of indoor.py
    for m in bpy.data.materials:
        t = m.node_tree; p = t and t.nodes.get('Principled BSDF'); q = t and t.nodes.get('Material Output')
        if not p or not q: continue
        n = t.nodes; g = n.new('ShaderNodeNewGeometry'); x = n.new('ShaderNodeSeparateXYZ'); u = n.new('ShaderNodeMapRange'); u.inputs[1].default_value = -1; u.inputs[3].default_value = .55; u.inputs[4].default_value = 1.; e = n.new('ShaderNodeEmission'); add = n.new('ShaderNodeAddShader'); own = n.new('ShaderNodeEmission'); b = p.inputs
        t.links.new(g.outputs['Normal'], x.inputs[0]); t.links.new(x.outputs[2], u.inputs[0]); t.links.new(u.outputs[0], e.inputs['Strength']); e.inputs['Color'].default_value = b['Base Color'].default_value; own.inputs['Color'].default_value = b['Emission Color'].default_value; own.inputs['Strength'].default_value = b['Emission Strength'].default_value
        if b['Base Color'].links: t.links.new(b['Base Color'].links[0].from_socket, e.inputs['Color'])
        if not b['Roughness'].links and b['Roughness'].default_value < .4 and 'glass' not in m.name:      # polished: the sky's shine by angle, as the page adds it
            rough = b['Roughness'].default_value; dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; t.links.new(g.outputs['Normal'], dot.inputs[0]); t.links.new(g.outputs['Incoming'], dot.inputs[1]); f_ = dot; at_ = 'Value'
            for op, v in (('MULTIPLY', -9.28), ('POWER', 2.), ('MINIMUM', (1 - rough) ** 2), ('MULTIPLY', 1 - rough), ('ADD', .0425 - .0275 * rough)):      # the usual formula for the reflected share of plain stone (Karis)
                q_ = n.new('ShaderNodeMath'); q_.operation = op; k_ = op == 'POWER'; q_.inputs[1 - k_].default_value = v; t.links.new(f_.outputs[at_], q_.inputs[int(k_)]); f_ = q_
            w_ = n.new('ShaderNodeEmission'); w_.inputs['Color'].default_value = (.9, .95, 1, 1); a2 = n.new('ShaderNodeAddShader'); t.links.new(f_.outputs[0], w_.inputs['Strength']); t.links.new(e.outputs[0], a2.inputs[0]); t.links.new(w_.outputs[0], a2.inputs[1]); e = a2
        t.links.new(e.outputs[0], add.inputs[0]); t.links.new(own.outputs[0], add.inputs[1]); t.links.new(add.outputs[0], q.inputs['Surface'])
        if b['Alpha'].links: hole = n.new('ShaderNodeBsdfTransparent'); mix = n.new('ShaderNodeMixShader'); t.links.new(b['Alpha'].links[0].from_socket, mix.inputs[0]); t.links.new(hole.outputs[0], mix.inputs[1]); t.links.new(add.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], q.inputs['Surface'])      # cut-out pictures
r = s.render;""")
exec(compile(s_, 'preview', 'exec'))
