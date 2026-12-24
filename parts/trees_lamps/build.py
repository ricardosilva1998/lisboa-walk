# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees, tree pits, lamp posts and benches of the Rossio corner. blender -b --factory-startup -P parts/trees_lamps/build.py
Writes part.glb first (Principled + image textures only), then gives the leaves real translucency and writes part.blend."""
import bpy, bmesh, json, math, pathlib, sys
from mathutils.kdtree import KDTree
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import textures, trees, furniture as fu
L = json.loads((HERE.parent.parent / 'layout.json').read_text()); G = L['ground_z']['pavement_and_square']
bpy.ops.wm.read_factory_settings(use_empty=True); textures.make(); top = bpy.data.collections.new('trees_lamps'); bpy.context.scene.collection.children.link(top)

def image(name, data=False):
    im = bpy.data.images.get(name) or bpy.data.images.load(str(HERE / 'tex' / name)); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; im.alpha_mode = 'CHANNEL_PACKED'; return im
def material(name, base=None, nor=None, rough=None, flat=None, metal=0., nk=1., alpha=None, two=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal
    def img(n, d=False): t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(n, d); return t
    if base: t = img(base); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if flat: b.inputs['Base Color'].default_value = (*flat, 1)
    if isinstance(rough, str): r = img(rough, True); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(r.outputs[0], s.inputs[0]); nt.links.new(s.outputs['Green'], b.inputs['Roughness']); nt.links.new(s.outputs['Blue'], b.inputs['Metallic'])
    else: b.inputs['Roughness'].default_value = rough
    if nor: n = img(nor, True); q = nt.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = nk; nt.links.new(n.outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal'])
    if alpha == 'mask': g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .42; nt.links.new(t.outputs['Alpha'], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Alpha'])
    if alpha == 'blend': nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    m.use_backface_culling = not two; return m
MAT = dict(bark=material('bark', 'bark.webp', 'bark_n.webp', 'bark_r.webp', nk=1.5),
    jac=material('leaf_jacaranda', 'jacaranda_leaf.webp', 'jacaranda_leaf_n.webp', 1., alpha='mask', two=True), privet=material('leaf_privet', 'privet_leaf.webp', 'privet_leaf_n.webp', .44, alpha='mask', two=True),
    iron=material('iron_paint', 'iron.webp', 'iron_n.webp', 'iron_r.webp', two=True), foot=material('iron_foot', 'iron_foot.webp', 'iron_n.webp', 'iron_r.webp', two=True), steel=material('steel_paint', 'steel.webp', None, 'steel_r.webp'), glass=material('lamp_glass', 'glass.webp', None, .45, alpha='blend', two=True), white=material('lamp_inside', flat=(.55, .54, .48), rough=.5, two=True),
    stone=material('bench_stone', 'bench.webp', 'bench_n.webp', 'bench_r.webp'), slab=material('pit_slab', 'slab.webp', 'slab_n.webp', .62), grit=material('pit_grit', 'grit.webp', 'grit_n.webp', .9), soil=material('pit_soil', 'soil.webp', 'soil_n.webp', .95))

def mesh(name, M, mats, smooth=None, leaves=False):
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(M.v).tolist(), [], M.f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(M.uv, np.float32).ravel()); me.polygons.foreach_set('material_index', M.m)
    for m in mats: me.materials.append(MAT[m])
    ob = bpy.data.objects.new(name, me); top.objects.link(ob); bpy.context.view_layer.objects.active = ob; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
    if leaves: me.shade_smooth()                               # no lightmap UV: the viewer lights leaves from the sky (LESSONS.md)
    else:
        me.uv_layers.active = lm = me.uv_layers.new(name='lightmap'); own = name.endswith('_wood')
        if own: lm.data.foreach_set('uv', M.lightmap().astype(np.float32).ravel())      # thousands of twigs: rolled out by trees.py, smart_project left the trunk almost no pixels
        # weld for the unwrap only by position: UVs live on corners, so seams survive
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); own or bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0015, area_weight=0.); bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth or 40))
    me.validate(); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True; return ob
used = set()
def place(ob, x, y, rz=0., s=1., sz=None):
    """The first copy moves the original, later ones share its mesh."""
    o = ob if ob.name not in used else ob.copy()
    if ob.name not in used: used.add(ob.name)
    else: top.objects.link(o); o.name = ob.name + '.i'
    o.location = (x, y, G); o.rotation_euler = (0, 0, rz); o.scale = (s, s, sz or s); return o

T, T2, info, species = L['trees'], L['trees_second_row']['at'], {}, {}
rng = np.random.default_rng(5)
P = {k: mesh(k, f(rng), m) for k, f, m in (('pit_square', fu.pit_square, ['slab', 'grit', 'soil', 'iron']), ('pit_kerb', fu.pit_kerb, ['slab', 'grit', 'soil']), ('lamp_ornate', fu.ornate, ['iron', 'glass', 'white', 'foot']), ('lamp_modern', fu.modern, ['steel', 'glass', 'white']), ('bench', fu.bench, ['stone']))}
ORNATE, MODERN = [(-20.5, -47.3, .03), (-20.5, -25.9, math.pi - .02)], [(-34.4, -49.8, .02), (-34.4, -64.6, -.03), (-34.4, -27.0, .01)]
keep = np.array([(x + d, y, 6.7) for x, y, _ in ORNATE for d in (-.56, .56, 1.7)] + [(x + 1.3, y, 8.95) for x, y, _ in MODERN])
# what branches and leaves keep 0.3 m away from, as the city prunes them (world, metres): post, both lanterns, floodlight; post, arm and head
CLEAR = [q for x, y, r in ORNATE for q in (((x, y, 0), (x, y, 7.7), .5), *(((x + d * math.cos(r), y + d * math.sin(r), 6.0), (x + d * math.cos(r), y + d * math.sin(r), 7.5), .72) for d in (-.56, .56)), ((x - .4 * math.sin(r), y + .4 * math.cos(r), 5.5), (x - .4 * math.sin(r), y + .4 * math.cos(r), 5.55), .55))] + [q for x, y, r in MODERN for q in (((x, y, 0), (x, y, 9), .42), ((x, y, 9), (x + 1.5 * math.cos(r), y + 1.5 * math.sin(r), 9.02), .62))]
def crown_tree(obs):
    """Points all over the evergreen leaf cards, about 0.1 m apart, to measure distances to."""
    a = np.linspace(0, 1, 6); s, t = (q.ravel()[None, :, None] for q in np.meshgrid(a, a)); P = []
    for o in obs: q = np.array([[o.matrix_world @ o.data.vertices[i].co for i in f.vertices] for f in o.data.polygons]); P.append((q[:, None, 0] * (1 - s) * (1 - t) + q[:, None, 1] * s * (1 - t) + q[:, None, 2] * s * t + q[:, None, 3] * (1 - s) * t).reshape(-1, 3))
    P = np.concatenate(P); kd = KDTree(len(P)); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance(); return kd
ROAD = [L['west_road']['x'][0], L['west_road']['x'][1] - .5]    # the square's trees may hang half a metre over their kerb
def blocked(w, m):
    """World points nearer than m + 0.3 m to a lamp or an evergreen crown, or over the road lower than 4.5 m + m."""
    bad = (w[:, 0] > ROAD[0] - m) & (w[:, 0] < ROAD[1] + m) & (w[:, 2] < 4.55 + m)      # 5 cm spare: one frond in a few hundred sagged to 4.46 between its tested corners
    for a, b, rad in CLEAR: bad |= trees.capsule(w, a, b) < rad + m
    near = np.flatnonzero((w[:, 0] < -36) & ~bad); bad[near] = [crowns.find(w[i])[2] < .33 + m for i in near]; return bad
def turn(v, x, y, s, start, reach=math.pi):
    """Rotation that keeps foliage off the lanterns, as the pruned trees in photos 23 and 298. v: leaf points of the unplaced tree."""
    v = v * s; best = None
    for a in start + reach * np.linspace(0, 1, 31).repeat(2)[1:] * np.tile([1, -1], 31)[:-1]:
        c, q = math.cos(a), math.sin(a); w = np.c_[v[:, 0] * c - v[:, 1] * q + x, v[:, 0] * q + v[:, 1] * c + y, v[:, 2]]; n = sum((np.linalg.norm((w - k) * [1, 1, .8], axis=1) < 1.3).sum() for k in keep)
        if best is None or n < best[0]: best = (n, a)
    return best[1]
def tree(name, seed, spec, leafmat, at=None):
    """at = (x, y, start angle, reach, scale, z scale): the tree is built twice, first to find its turn, then again knowing what it must keep clear of."""
    if at is None: W, F, info[name] = trees.build(seed, spec); rz = 0
    else:
        x, y, rz, reach, s, sz = at; rz = turn(np.concatenate(trees.build(seed, spec)[1].v), x, y, s, rz, reach); c, q = math.cos(rz), math.sin(rz)
        W, F, info[name] = trees.build(seed, spec, lambda P, m: blocked(P * [s, s, sz] @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]) + [x, y, G], m)); print('TURN', name, round(rz, 2))
    species[name] = (mesh(name + '_wood', W, ['bark'], 55), mesh(name + '_leaves', F, [leafmat], leaves=True)); return rz
tree('evergreen_tall', 31, trees.ROUND, 'privet'); tree('evergreen_low', 32, trees.LOW, 'privet'); crowns = []
for (x, y), kind, rz, s, sz in zip(T2, ('tall', 'low', 'low', 'tall', 'low'), (.3, 1.2, 3.4, 2.5, 5.3), (.98, 1.20, .96, 1.03, 1.24), (1., 1.32, 1.03, 1.03, 1.30)):
    for ob in species['evergreen_' + kind]: o = place(ob, x, y, rz, s, sz)
    place(P['pit_kerb'], x, y, math.pi / 2 * round(rz)); crowns.append(o)    # o: the leaves
bpy.context.view_layer.update(); crowns = crown_tree(crowns)
# species per tree: see NOTES.md for the photo evidence. Kerb crowns lean to +X, over the road, so they may turn only a little. One seed per tree, no two alike
for i, ((x, y), rz, s, sz) in enumerate(zip(T, (.4, 2.7, 4.6, .3, -.35, .1), (1., .94, 1.02, 1., .96, 1.03), (.97, .96, 1.02, .92, .94, .90))):
    kind = 'square' if i < 3 else 'kerb'; name = f'jacaranda_{kind}{i % 3}'; rz = tree(name, (11 if i < 3 else 21) + i % 3, trees.SQUARE if i < 3 else trees.KERB, 'jac', (x, y, rz, math.pi if i < 3 else .45, s, sz))
    for ob in species[name]: place(ob, x, y, rz, s, sz)
    place(P['pit_square' if i < 3 else 'pit_kerb'], x, y, 0 if i < 3 else math.pi * (i % 2))
for x, y, r in ORNATE: place(P['lamp_ornate'], x, y, r)
for x, y, r in MODERN: place(P['lamp_modern'], x, y, r)
for (x, y), dx, r in zip(T[:3], (0, .06, -.04), (.006, -.01, .004)): place(P['bench'], x + 2.75 + dx, y - .45, r)

# The viewer cannot see the .blend's translucent leaves: it reads this instead (app/main.js). [share reflected, then what comes through in red, green, blue = share x strength x tint]. Jacaranda only
THROUGH, VALUE = .40, 1.3; MAT['jac']['leaf_light'] = [1 - THROUGH, *(round(THROUGH * VALUE * t, 4) for t in (1.1, 1., .75))]
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(HERE / 'part.glb'), export_format='GLB', use_selection=True, export_apply=False, export_yup=True, export_image_format='AUTO', export_tangents=False, export_animations=False, export_skins=False, export_morph=False, export_extras=True)
glb = (HERE / 'part.glb').read_bytes(); js = json.loads(glb[20:20 + int.from_bytes(glb[12:16], 'little')]); assert [m['extras']['leaf_light'] for m in js['materials'] if m['name'] == 'leaf_jacaranda'] == [list(MAT['jac']['leaf_light'])], 'leaf_light is not in the GLB'; assert not any('leaf_light' in m.get('extras', {}) for m in js['materials'] if m['name'] != 'leaf_jacaranda')
# .blend only: half of the light that leaves catch goes through them (glTF core has no such setting)
for k, through, value in (('jac', THROUGH, VALUE), ('privet', .40, 1.5)):                 # the evergreens' colour was accepted: they stay as they were
    nt = MAT[k].node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.outputs['Alpha'].is_linked); al = b.inputs['Alpha'].links[0].from_socket; nt.links.remove(b.inputs['Alpha'].links[0]); N = nt.nodes.new
    # Cycles stops after 8 see-through hits and returns black: the 7th leaf card in a row counts as solid, so deep crowns stay green
    lp = N('ShaderNodeLightPath'); deep = N('ShaderNodeMath'); deep.operation = 'GREATER_THAN'; deep.inputs[1].default_value = 5.5; nt.links.new(lp.outputs['Transparent Depth'], deep.inputs[0]); mx0 = N('ShaderNodeMath'); mx0.operation = 'MAXIMUM'; nt.links.new(al, mx0.inputs[0]); nt.links.new(deep.outputs[0], mx0.inputs[1]); al = mx0.outputs[0]
    tr = N('ShaderNodeBsdfTranslucent'); hs = N('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value = .495; hs.inputs['Saturation'].default_value = .95; hs.inputs['Value'].default_value = value
    nt.links.new(t.outputs['Color'], hs.inputs['Color']); nt.links.new(hs.outputs[0], tr.inputs['Color']); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = through; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); hole = N('ShaderNodeBsdfTransparent'); m2 = N('ShaderNodeMixShader'); nt.links.new(al, m2.inputs[0]); nt.links.new(hole.outputs[0], m2.inputs[1]); nt.links.new(mx.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], out.inputs['Surface'])
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True, relative_remap=False); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
for k, v in info.items(): print('TREE', k, v)
dg = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in top.objects}; print('TRIS', sum(dg.values()), dg); print('GLB MB', round((HERE / 'part.glb').stat().st_size / 1e6, 2))
import sys; sys.path.insert(0, str(HERE)); __import__('noshine').main()
