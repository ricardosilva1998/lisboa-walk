# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shop dummies as rendered cut-out pictures (number 6: three legs in tights): headless figures in real clothes (MPFB, CC0: assets/README.md), once in Blender, then flat cards in west_shops.dummy(). Writes tex/dummies_c.webp, 8 figures side by side, each 1.0 x 2.0 m.
SLOT_HERE=1 BLENDER_USER_RESOURCES=$PWD/assets/blender-user python3 tools/slot.py blender -b -P parts/west/west_dummies.py [-- --px 256 --samples 24 --only 0,3 --out folder]      needs that profile, so no --factory-startup, and only runs on the Mac that has it"""
import math, pathlib, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
HERE = pathlib.Path(__file__).resolve().parent; A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
arg = lambda k, d: A[A.index(k) + 1] if k in A else d
PX, SMP, OUT = int(arg('--px', 512)), int(arg('--samples', 96)), pathlib.Path(arg('--out', HERE / 'tex')); D = pathlib.Path(L.get_user_data())
hexl = lambda s: tuple((int(s[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
# outfit, woman?, shoes, turn to the viewer in degrees, colour over the top half and over the bottom half (None: its own picture, a hex: that cloth), skin of the figure
F = [('female_elegantsuit01', 1, 'shoes02', 18, 'b9a58c', '2c3038', 'd9d4ca'), ('male_casualsuit05', 0, 'shoes03', -16, None, None, 'd9d4ca'), ('female_casualsuit01', 1, 'shoes04', -24, 'c9b2ad', None, 'd9d4ca'), ('male_elegantsuit01', 0, 'shoes04', 14, None, None, '2a2a2c'),
     ('female_casualsuit01', 1, 'shoes04', 26, '8c3b46', '24262b', '9a9c9e'), ('male_casualsuit02', 0, 'shoes03', 20, '6e7a70', None, '2a2a2c'), ('female_casualsuit01', 1, 'shoes02', 8, 'dcd6c8', '8f9aa6', 'd9d4ca'), ('male_casualsuit01', 0, 'shoes04', -22, None, 'a08f74', 'd9d4ca')]

def material(name, folder=None, colour=None, rough=.85, keep=None):
    """Cloth: its own picture, or one colour with the shading of its folds (ao picture) and a fine drift."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; I = N['Principled BSDF'].inputs; I['Roughness'].default_value = rough
    def pic(tail, data=False):
        f = sorted(folder.glob(f'*{tail}.png')) if folder else []
        if not f: return None
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(f[0]), check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t.outputs[0]
    src = None if colour else pic('diffuse')
    if colour:
        I['Base Color'].default_value = (*hexl(colour), 1); ao = pic('_ao', True)
        if ao: x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = .8; x.inputs[6].default_value = (*hexl(colour), 1); K.new(ao, x.inputs[7]); src = x.outputs[2]
    if src: K.new(src, I['Base Color'])
    n = pic('_normal', True)
    if n: q = N.new('ShaderNodeNormalMap'); q.inputs[0].default_value = 1.3; K.new(n, q.inputs[1]); K.new(q.outputs[0], I['Normal'])
    if colour and folder: t, q = N.new('ShaderNodeTexNoise'), N.new('ShaderNodeBump'); g, mp = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.55, .55, 1.3); mp.inputs['Rotation'].default_value = (.5, .4, 0); K.new(g.outputs['Object'], mp.inputs[0]); K.new(mp.outputs[0], t.inputs['Vector']); t.inputs['Detail'].default_value = 1; q.inputs['Distance'].default_value = .02; q.inputs['Strength'].default_value = .35; K.new(t.outputs[0], q.inputs['Height']); n and K.new(I['Normal'].links[0].from_socket, q.inputs['Normal']); K.new(q.outputs[0], I['Normal'])      # drag folds: plain cloth looked blown up
    return m

def halves(ob, top, bottom, z0=1.20):
    """Two materials: loose pieces whose middle lies above the hips belong to the top."""
    me = ob.data; up = list(range(len(me.vertices)))
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for e in me.edges: up[root(e.vertices[0])] = root(e.vertices[1])
    z = {}
    for v in me.vertices: z.setdefault(root(v.index), []).append((ob.matrix_world @ v.co).z)
    me.materials.clear(); me.materials.append(top); me.materials.append(bottom); print('pieces', ob.name, sorted((round(min(q), 2), round(max(q), 2), len(q)) for q in z.values())[:12])
    for p in me.polygons: q = z[root(p.vertices[0])]; p.material_index = 0 if max(q) > z0 else 1

def figure(i):
    suit, woman, shoes, turn, top, bottom, skin = F[i]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    macro = T.get_default_macro_info_dict(); macro.update(gender=0. if woman else 1., age=.5, weight=.42, muscle=.5)
    b = H.create_human(macro_detail_dict=macro, scale=.1, feet_on_ground=True); rig = H.add_builtin_rig(b, 'game_engine'); worn = []
    for kind in (suit, shoes):
        old = set(bpy.data.objects); H.add_mhclo_asset(str(D / 'clothes' / kind / f'{kind}.mhclo'), b, asset_type='Clothes', material_type='MAKESKIN'); worn.append((set(bpy.data.objects) - old).pop())
    bpy.context.view_layer.update(); d = D / 'clothes' / suit
    halves(worn[0], material('top', d, top), material('bottom', d, bottom)); worn[1].data.materials.clear(); worn[1].data.materials.append(material('shoe', D / 'clothes' / shoes, None, .45))
    b.data.materials.clear(); b.data.materials.append(material('skin', None, skin, .38))
    for p in b.data.polygons: p.material_index = 0; p.use_smooth = True
    sock = bmesh.new(); sock.from_mesh(worn[1].data); W = worn[1].matrix_world      # socks and high shafts show through the trousers
    bmesh.ops.delete(sock, geom=[v for v in sock.verts if (W @ v.co).z > (9 if 'elegantsuit' in suit and woman else .105 if woman else .12)], context='VERTS'); sock.to_mesh(worn[1].data); sock.free()
    if woman and 'elegantsuit' in suit: worn[1].data.materials.clear(); halves(worn[1], material('hose', None, skin, .38), material('shoe2', D / 'clothes' / shoes, '1b1a1c', .35), .13)      # bare legs under a skirt
    # arms down, one elbow bent, one knee forward: how shop figures stand
    P = rig.pose.bones
    def turnbone(n, axis, deg):
        p = P[n]; M = rig.matrix_world @ p.matrix; at = M.translation.copy(); p.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(at) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-at) @ M); bpy.context.view_layer.update()
    s = 1 if i % 2 else -1
    for side, k in (('l', 1), ('r', -1)): turnbone(f'upperarm_{side}', 'Y', k * (32 if woman else 30)); turnbone(f'lowerarm_{side}', 'Y', k * 14); turnbone(f'lowerarm_{side}', 'X', -34 if k == s else -6); turnbone(f'thigh_{side}', 'Y', k * 3)
    q = 'l' if s > 0 else 'r'; turnbone(f'thigh_{q}', 'X', -9); turnbone(f'calf_{q}', 'X', 13); turnbone('spine_02', 'Z', 5 * s)
    names = {g.index for g in b.vertex_groups if g.name.startswith(('hand', 'thumb', 'index', 'middle', 'ring', 'pinky'))}
    # no head: everything above the middle of the neck goes, a flat dark cap closes it
    dg = bpy.context.evaluated_depsgraph_get(); neck = (rig.matrix_world @ P['neck_01'].matrix).translation.lerp((rig.matrix_world @ P['head'].matrix).translation, .20).z; e = b.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); me.transform(b.matrix_world); co = np.empty(len(me.vertices) * 3, np.float32); no = co.copy(); me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', no); hand = np.array([sum(g.weight for g in v.groups if g.group in names) > .3 for v in me.vertices]); me.vertices.foreach_set('co', co - .005 * no * np.repeat(~hand, 3)); body = bpy.data.objects.new('body', me); bpy.context.scene.collection.objects.link(body); b.hide_render = True
    bm = bmesh.new(); bm.from_mesh(me); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, neck), plane_no=(0, .12, 1), clear_outer=True); edge = [g for g in r['geom_cut'] if isinstance(g, bmesh.types.BMEdge)]; edge and bmesh.ops.contextual_create(bm, geom=edge); bm.to_mesh(me); bm.free()
    root = bpy.data.objects.new('root', None); bpy.context.scene.collection.objects.link(root)
    for o in (rig, body): o.parent = root
    low = min((o.evaluated_get(dg).matrix_world @ Vector(c)).z for o in worn for c in o.evaluated_get(dg).bound_box); root.location.z = .018 - low; root.rotation_euler.z = math.radians(turn); root.scale = (1.07 if woman else 1.,) * 3
    bpy.ops.mesh.primitive_cylinder_add(radius=.17, depth=.012, vertices=64, location=(0, .02, .006)); bpy.context.object.data.materials.append(material('foot', None, '8f9194', .3))
    bpy.context.view_layer.update(); print('FIGURE', i, suit, 'neck', round(neck, 2), 'low', round(low, 2))

def legs():
    """Three display legs in coloured tights, each on its own foot, for the hosiery window."""
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    macro = T.get_default_macro_info_dict(); macro.update(gender=0., age=.5, weight=.40, muscle=.5); b = H.create_human(macro_detail_dict=macro, scale=.1, feet_on_ground=True); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(b.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(b.matrix_world); b.hide_render = True
    bm = bmesh.new(); bm.from_mesh(me); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, .70), plane_no=(0, 0, 1), clear_outer=True); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x < .005], context='VERTS'); edge = [e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts) > .69]; edge and bmesh.ops.contextual_create(bm, geom=edge); bm.to_mesh(me); bm.free()
    v = np.array([q.co for q in me.vertices]); mid = (v.min(0) + v.max(0)) / 2; print('LEG', v.min(0).round(2), v.max(0).round(2))
    for x, turn, col, up in ((-.27, 70, '5a1626', .0), (.0, 35, '1c1c22', .10), (.27, 78, '4a5a6c', .0)):
        m = me.copy(); m.transform(Matrix.Translation((-mid[0], -mid[1], -v[:, 2].min()))); o = bpy.data.objects.new('leg', m); bpy.context.scene.collection.objects.link(o); o.location = (x, 0, .014 + up); o.rotation_euler.z = math.radians(-turn); m.materials.clear(); m.materials.append(material('tights', None, col, .42))
        for p in m.polygons: p.material_index = 0; p.use_smooth = True
        bpy.ops.mesh.primitive_cylinder_add(radius=.13, depth=.012 + up, vertices=64, location=(x, 0, (.012 + up) / 2)); bpy.context.object.data.materials.append(material('foot', None, 'd8d6d0', .4))
    bpy.context.view_layer.update()
def light():
    """Shade of the street from the front, warm spots from the shop's ceiling: about what stands behind the glass."""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.80, .86, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    for at, size, power, col in (((-1.6, -3.2, 2.6), 2.4, 95, (.92, .96, 1)), ((.7, -1.0, 3.0), .35, 38, (1, .88, .72)), ((-.8, .5, 3.0), .35, 26, (1, .88, .72))):
        l = bpy.data.lights.new('l', 'AREA'); l.size, l.energy, l.color = size, power, col; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector((0, 0, 1.1)) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()

s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = SMP; s.cycles.use_denoising = True; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = PX // 2, PX; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
try: P_ = bpy.context.preferences.addons['cycles'].preferences; P_.compute_device_type = 'METAL'; P_.get_devices(); [setattr(x, 'use', True) for x in P_.devices]; s.cycles.device = 'GPU'
except Exception as x: print('no GPU:', x)
OUT.mkdir(parents=True, exist_ok=True); tmp = HERE / 'cache/dummies'; tmp.mkdir(exist_ok=True); only = [int(q) for q in arg('--only', '0,1,2,3,4,5,6,7').split(',')]
for i in only:
    legs() if i == 6 else figure(i); light(); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = (0, -5.5, 1.35); o.rotation_euler = (math.pi / 2, 0, 0); c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 24 * 5.5 / 2.; c.shift_y = (1.0 - .02 - 1.35) / 2.
    s.render.filepath = str(tmp / f'{i}.png'); bpy.ops.render.render(write_still=True)
sheet = np.zeros((PX, PX * 4, 4), np.float32)
for i in range(8):
    f = tmp / f'{i}.png'
    if not f.exists(): continue
    im = bpy.data.images.load(str(f), check_existing=False); im.colorspace_settings.name = 'Non-Color'; w, h = im.size
    if (w, h) == (PX // 2, PX): a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); sheet[:, i * w:(i + 1) * w] = a.reshape(h, w, 4)
# colour runs on past the outline, or the cut edge shows a dark rim
rgb, a = sheet[..., :3], sheet[..., 3:]; k = (a > .6).astype(np.float32); acc = rgb * k
for _ in range(24):
    n = sum(np.roll(k, d, x) for d, x in ((1, 0), (-1, 0), (1, 1), (-1, 1))); q = sum(np.roll(acc, d, x) for d, x in ((1, 0), (-1, 0), (1, 1), (-1, 1))); new = (k == 0) & (n > 0); acc = np.where(new, q / np.maximum(n, 1), acc); k = np.where(new, 1, k)
sheet[..., :3] = np.where(k > 0, acc, .3); im = bpy.data.images.new('sheet', PX * 4, PX, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = str(tmp / 'dummies_c.png'); im.file_format = 'PNG'; im.save(); im.file_format = 'WEBP'; im.save(filepath=str(OUT / 'dummies_c.webp'), quality=86); print('SHEET', im.filepath_raw)
