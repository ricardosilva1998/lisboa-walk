# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""skin.glb: one patch of grass 20 cm wide (16 blades, 20 triangles) and one stone (20), for skin.js. python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/skin_build.py"""
import bpy, math, pathlib, random
D = pathlib.Path(__file__).resolve().parent; bpy.ops.wm.read_factory_settings(use_empty=True); r = random.Random(4)
def mesh(name, V, F, N, C):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); m = bpy.data.materials.new('skin_' + name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; m.use_backface_culling = name == 'stone'; me.materials.append(m)
    c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', [x for v in C for x in (v, v, v, 1)]); me.color_attributes.active_color = c; me.polygons.foreach_set('use_smooth', [True] * len(F)); me.normals_split_custom_set_from_vertices(N); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return me
V, F, N, C = [], [], [], []
for k in range(16):      # blade: broad at the foot, bent, one point at the top; its light is the lawn's (normals almost upright), dark at the foot
    a = k * 2.4 + r.uniform(-.4, .4); h = r.uniform(.022, .060); lean = r.uniform(.25, .9) * h; w = r.uniform(.0022, .0036); x, y = .10 * math.cos(a * 1.7) * r.random() ** .6, .10 * math.sin(a * 1.7) * r.random() ** .6; dx, dy = math.cos(a), math.sin(a); i = len(V)
    V += [(x - dy * w, y + dx * w, 0), (x + dy * w, y - dx * w, 0), (x + dx * lean * .35 - dy * w * .8, y + dy * lean * .35 + dx * w * .8, h * .6), (x + dx * lean * .35 + dy * w * .8, y + dy * lean * .35 - dx * w * .8, h * .6), (x + dx * lean, y + dy * lean, h)]
    F += [(i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 4)] if k % 8 == 0 else [(i, i + 1, i + 4)]; N += [(dx * .25, dy * .25, .95)] * 5; C += [.15, .15, .6, .6, 1]
mesh('blade', V, F, N, C)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.026); o = bpy.context.object; P = [(v.co.x * r.uniform(.8, 1.25) * 1.2, v.co.y * r.uniform(.8, 1.2), v.co.z * r.uniform(.5, .75) + .006) for v in o.data.vertices]; Q = [tuple(v.normal) for v in o.data.vertices]; f = [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o); mesh('stone', P, f, Q, [1] * len(P))
bpy.ops.export_scene.gltf(filepath=str(D / 'skin.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False); print('GLB', (D / 'skin.glb').stat().st_size, [len(o.data.loop_triangles) or (o.data.calc_loop_triangles(), len(o.data.loop_triangles))[1] for o in bpy.data.objects])
