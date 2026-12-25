# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground and viewpoints -> part.blend, part.glb, data/solid.json.   python3 tools/slot.py blender -b --factory-startup -P parts/alfama/build.py [-- --floor]   (floors.py and paint.py first)"""
import json, math, pathlib, sys, time
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
PLACE = sys.argv[sys.argv.index('--place') + 1] if '--place' in sys.argv else 'alfama'; OWN = PLACE == 'alfama'; HERE = HERE.parent / PLACE      # --place alfama_core: ground and shells of another place with the same files, without the viewpoints
import mats2, mesh, view
t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); C = bpy.data.collections.new('alfama'); bpy.context.scene.collection.children.link(C); M = mats2.materials()
KIND = dict(sett='sett', steel='sett', groove='sett', white='sett', cubes='calcada', black='calcada', kerb='calcada', lioz='calcada', skirt='calcada', slab='calcada', square='calcada', flag='calcada', brick='calcada', blocks='calcada', hedge='calcada', yard='loose', soil='grass', step='steps')
TINT = dict(sett=(1, 1, 1), cubes=(1, 1, 1), white=(1, .98, .93), black=(.20, .20, .21), kerb=(.92, .9, .86), yard=(.62, .60, .57), soil=(.13, .10, .08), step=(.93, .91, .87), lioz=(.95, .93, .9), skirt=(.80, .77, .72), slab=(.92, .90, .86), square=(.57, .565, .56), flag=(1.02, .93, .80), brick=(1, 1, 1))
def noise(p, s, seed):
    r = np.random.default_rng(seed); k = r.normal(size=(7, 2)); k *= (2*np.pi/s*r.uniform(.6, 1.8, 7)/np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 7)).sum(1)/2.6
def floor(name, T, uv, mat):
    q = np.round(T.reshape(-1, 3), 3); V, ix = np.unique(q, axis=0, return_inverse=True); f = ix.reshape(-1, 3); ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, uv = f[ok], uv[ok]; me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], f.tolist()); me.materials.append(M[mat])
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.reshape(-1).astype('f4')); w = 1.7 if mat in ('slab', 'square') else 1; t = np.array(TINT.get(mat, (1, 1, 1)))*(1 + .10*w*noise(V[:, :2], 9, 3) + .09*w*noise(V[:, :2], 2.6, 4))[:, None]*[1, 1 - 0*V[0, 0], 1]
    if mat not in ('steel', 'groove'): c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[np.clip(t, 0, 1), np.ones(len(V))].ravel().astype('f4')); me.color_attributes.active_color = c
    lm = me.uv_layers.new(name='lightmap'); q = T.reshape(-1, 3)[np.repeat(ok, 3)][:, :2]; lm.data.foreach_set('uv', ((q - q.min(0))/np.ptp(q, 0).max()).ravel().astype('f4')); me.uv_layers.active_index = 0
    me.polygons.foreach_set('use_smooth', np.full(len(f), mat in ('sett', 'cubes', 'yard', 'soil', 'brick'))); ob = bpy.data.objects.new(name, me); C.objects.link(ob); me.update(); return ob
def worn(ob, floors):
    """Uneven stone, and dirt that climbs from the floor."""
    me = ob.data; c = me.color_attributes.get('Col') or me.color_attributes.active_color
    if c is None: return
    v = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); ix = np.arange(len(v))
    if c.domain == 'CORNER': ix = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', ix)
    q = np.empty(len(c.data)*4, 'f4'); c.data.foreach_get('color', q); q = q.reshape(-1, 4); p = v[ix]; h = np.min([np.where(p[:, 2] > z - .06, p[:, 2] - z, 9) for z in floors], 0); foot = .42*np.exp(-np.maximum(h, 0)/.22)*(1 + .35*noise(p[:, :2] + p[:, 2:], 1.7, 8)); k = np.clip(1 + .07*noise(p[:, :2] + .7*p[:, 2:], 2.3, 9) - foot, .4, 1.1)[:, None]
    q[:, :3] = np.clip(q[:, :3]*k*(1 - np.clip(foot, 0, .5)[:, None]*[.0, .10, .28]), 0, 1); c.data.foreach_set('color', q.ravel())
F = np.load(HERE / 'cache/floors.npz'); T, K, U = F['T'].astype(float), F['M'], F['uv']
# pavement, not sand, beside the street; only in the model: rows.py reads 'yard' from floors.npz to tell backs from fronts
rv_ = T[K == 'sett'][:, :, :2].reshape(-1, 2); y_ = np.flatnonzero(K == 'yard'); yv_ = T[y_][:, :, :2].reshape(-1, 2)
near_ = np.concatenate([((yv_[i:i + 200, None] - rv_[None])**2).sum(-1).min(1) for i in range(0, len(yv_), 200)]).reshape(-1, 3).min(1) < 196
K = K.astype(object); K[y_[near_]] = 'cubes'; K = K.astype(str)
if OWN: V_ = np.load(HERE / 'cache/cover.npz'); T = np.concatenate([T, V_['T'].astype(float)]); K = np.r_[K, V_['K']]; U = np.concatenate([U, V_['uv']])
print('yard paved', int(near_.sum()), 'of', len(y_)); big = []
for k in np.unique(K): m = K == k; big.append(floor('floor_' + KIND[k] + '_' + k, T[m], U[m], str(k)))
if '--floor' not in sys.argv and OWN:
    for name, m in view.make().items():
        if m.f: ob = mesh.build(m, name, C, M, mats2.uvs, lightmap=name not in ('luzia_plants', 'wires')); name in ('luzia_garden', 'luzia_pool', 'portas_edge', 'portas_lower', 'portas_things', 'azurara_portal', 'limoeiro') and worn(ob, dict(luzia_garden=[44.9], luzia_pool=[40.75, 44.93], portas_edge=[43.1, 43.5], portas_lower=[39.45], portas_things=[43.15], azurara_portal=[43.2], limoeiro=[33.62])[name]); big.append(ob); print(name, sum(len(f) - 2 for f in m.f), 'triangles')
    (HERE / 'data/solid.json').write_text(json.dumps(dict(walls=view.WALLS, posts=[[round(v, 2) for v in p] for p in view.POSTS])))
def coloured(name, T, col, mat, rough=.9, coll=None):
    """Plain mesh with a colour per triangle."""
    m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); m.use_nodes = True; n = m.node_tree.nodes
    if 'Color Attribute' not in n: v = n.new('ShaderNodeVertexColor'); v.name = 'Color Attribute'; v.layer_name = 'Col'; m.node_tree.links.new(v.outputs[0], n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Roughness'].default_value = rough
    key = np.c_[np.round(T.reshape(-1, 3), 3), np.repeat(np.round(col, 3), 3, 0)]; K_, ix = np.unique(key, axis=0, return_inverse=True); f = ix.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; me = bpy.data.meshes.new(name); me.from_pydata(K_[:, :3].tolist(), [], f.tolist()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[np.clip(K_[:, 3:], 0, 1), np.ones(len(K_))].ravel().astype('f4')); me.color_attributes.active_color = c; me.materials.append(m); ob = bpy.data.objects.new(name, me); (coll or C).objects.link(ob); return ob
S = [np.load(HERE / f'cache/{n}.npz') for n in ('shell', 'feet')]; S = {k: np.concatenate([q[k] for q in S]) for k in 'TC'}; big.append(coloured('shell', S['T'].astype(float), S['C'].astype(float), 'alfama_shell'))
L = bpy.data.collections.new('light'); bpy.context.scene.collection.children.link(L); LOOK = dict(sett=(.125, .125, .13), cubes=(.40, .385, .355), white=(.5, .48, .45), black=(.05, .05, .055), kerb=(.36, .34, .31), yard=(.26, .23, .19), soil=(.10, .085, .055), step=(.42, .40, .37), lioz=(.5, .48, .44), brick=(.26, .10, .065), blocks=(.36, .34, .31), hedge=(.07, .11, .04)); LOOK.update({k: LOOK['cubes'] for k in ('white', 'black', 'kerb', 'lioz', 'slab', 'flag')}, square=(.25, .24, .225)); light = []      # from far all light stone has one colour: bands and kerbs would cost thousands of triangles
from mathutils import Vector
for kind in sorted(set(KIND.values())):                                                 # the floor from far: no rails, colour per material, flat neighbours joined; it carries the walking all the time
    m = np.isin(K, [k for k in LOOK if KIND[k] == kind])
    if not m.any(): continue
    ob = coloured('light_' + kind, T[m], np.array([LOOK[k] for k in K[m]]), 'alfama_floor_' + kind, coll=L); bpy.context.view_layer.objects.active = ob; d = ob.modifiers.new('d', 'DECIMATE'); d.decimate_type = 'DISSOLVE'; d.angle_limit = math.radians(1.2 if OWN else 4); d.delimit = {'MATERIAL'}; light.append(ob)
blocks = [(S['T'].astype(float), S['C'].astype(float))]
for name in ('luzia_garden', 'luzia_pool', 'portas_edge', 'portas_lower', 'se_wall', 'saudade_wall', 'limoeiro', 'fradique') if OWN else ():     # only the big blocks: walls of the terraces
    m = bpy.data.objects[name].data; m.calc_loop_triangles(); V = np.array([v.co[:] for v in m.vertices]); f = np.array([t.vertices[:] for t in m.loop_triangles]); t = V[f]; a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; blocks.append((t[a > 1.4], np.tile((.55, .53, .48), (int((a > 1.4).sum()), 1))))
light.append(coloured('light_shell', *(np.concatenate(q) for q in zip(*blocks)), 'alfama_shell', coll=L))                # one mesh, one draw call
d = light[-1].modifiers.new('d', 'DECIMATE'); d.decimate_type = 'DISSOLVE'; d.angle_limit = math.radians(1); d.delimit = {'MATERIAL'}
def count(obs): dg = bpy.context.evaluated_depsgraph_get(); out = {}; [out.__setitem__(o.name, (lambda m: (m.calc_loop_triangles(), len(m.loop_triangles))[1])(o.evaluated_get(dg).to_mesh())) for o in obs]; return out
def export(path, obs):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.ops.export_scene.gltf(filepath=str(HERE / path), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); n = count(obs); print('GLB', path, round((HERE / path).stat().st_size/1e6, 2), 'MB', sum(n.values()), 'triangles', n)
if '--floor' not in sys.argv: export('near.glb', big); export('floor.glb', light)
L.hide_render = L.hide_viewport = True; print('objects', len(big), 'seconds', round(time.time() - t0))
bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True)
