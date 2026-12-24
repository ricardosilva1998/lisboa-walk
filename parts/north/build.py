# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Teatro Nacional D. Maria II, north side of the square. blender -b --factory-startup -P parts/north/build.py [-- --only front,portico,sides]
Every section is made in the kit's frame (o out of the wall, y to the right, z up) and its finished mesh is turned to its side of the building.
A section returns (name, mesh, frame) or, for a mesh that stands in several places, (name, mesh, frame, [(o, y, z)...]); the name of an earlier mesh instead of a mesh sets more copies of that one, in any frame.
--half paints the walls at half size; --noexport --trial: also cache/trial.glb for the browser, without touching part.glb. --half, --only and --noexport skip the last checks and leave part.glb alone. All positions are in sizes.py, all colours and dirt in skin.py."""
import math, os, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import mesh, mats
from sizes import *
import skin
from carve import relief
SECTIONS = ('front', 'portico', 'sides'); LIMIT, UNIQUE, MB = 228_000, 140_000, 22.0      # 250k and 25 MB less the statues, which others make
T = lambda *r: Matrix((*r, (0, 0, 0, 1)))
FRAME = {'front': T((0, 1, 0, 0), (-1, 0, 0, WALL), (0, 0, 1, 0)), 'west': T((-1, 0, 0, X0 + SIDE), (0, -1, 0, 0), (0, 0, 1, 0)),
         'east': T((1, 0, 0, X1 - SIDE), (0, 1, 0, 0), (0, 0, 1, 0)), 'back': T((0, -1, 0, 0), (1, 0, 0, Y1 - SIDE), (0, 0, 1, 0))}      # kit (o, y, z) to world
THIN = {'bronze', 'milk', 'iron', 'rail', 'rod', 'steel', 'glass', 'glass_annex', 'glass_top', 'plant'}                # too thin for a light sheet
BUDGET = {'walls, banding, cornices': (42, 'pavilion link attic crown details case'), 'garlands, frieze': (15, 'garland rosette leafspan end_'), 'figures, masks': (17, 'mask night dusk noon dawn'), 'portico': (58, 'portico_wall columns cap_columns entablature ceiling pediment steps door_black door_glass glass_portico colblock banners lamps'),
          'pilaster capitals': (17, 'cap_front cap_portico cap_side'), 'windows, railings, front doors': (28, 'win railing glass door_pavilion'), 'roof and its railing': (13, 'roof'), 'sides, back, annexes': (36, 'side annex letters back')}      # thousands of triangles, brief section 7
MID = lambda b: ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[4])
GAPS = dict(north_apex=MID(STATUE_BLOCKS[1]), north_right=MID(STATUE_BLOCKS[3]), north_left=MID(STATUE_BLOCKS[5]), north_tympanum=(AXIS, WALL - PFRIEZE + .15, 14.2),
            lamp_1=(*PEDESTALS[0], LAMP_TOP), lamp_2=(-7.2, 92.92, PED_TOP), lamp_3=(8.83, 92.92, PED_TOP), lamp_4=(*PEDESTALS[1], LAMP_TOP))

def make(name, m, F, coll, M, uv):
    big = max(np.ptp(np.array(m.v), axis=0)) > 1 and not set(m.m) <= THIN
    ob = mesh.build(m, name if name.startswith(('banners', 'standin')) else 'north_' + name, coll, M, uv, lightmap=big); me = ob.data; me.transform(F.to_3x3().to_4x4()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=1.3 if 'baluster' in name or 'standin' in name else 1. if name == 'lamps' else .71); me.update(); me.calc_loop_triangles()
    if name.startswith(('standin', 'cap_', 'night', 'dusk', 'noon', 'dawn', 'mask', 'garland')) and big:      # free forms fold over themselves in the kit's flat charts: smaller ones
        bpy.context.view_layer.objects.active = ob; ob.select_set(True); me.uv_layers.active = me.uv_layers['lightmap']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); name.startswith('cap_') and bpy.ops.mesh.quads_convert_to_tris(quad_method='FIXED', ngon_method='BEAUTY'); bpy.ops.uv.smart_project(angle_limit=.6, island_margin=.002, correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT'); ob.select_set(False); me.uv_layers.active = me.uv_layers['UVMap']
    carved = 'relief' in m.m and [p for p in me.polygons if m.m[p.index] == 'relief']
    if carved:      # the normal map holds the whole form, measured from the plane the piece lies on; the sum of the face areas points straight out of that plane
        out = sum((p.normal * p.area for p in carved), Vector()).normalized(); nn = [(0, 0, 0)] * len(me.loops)
        for p in carved:
            for l in p.loop_indices: nn[l] = out
        me.normals_split_custom_set(nn)
    return ob, me
def soot(me, d, tone):
    """The figures come clean from parts/statues: grey of the wall (303, 314), darker in the hollows and where rain and dust lie."""
    q = mesh.Mesh(); q.add(d['v'], d['f'].tolist(), 'S', True, tone); skin.hollows(q, .16, .55, 16); up = np.array([v.normal.z for v in me.vertices]).clip(0, 1); t = np.array(q.t) * (1 - .30 * up[:, None] ** 2)
    c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.c_[t, np.ones(len(t))].ravel()); me.color_attributes.active_color = c
def statues(coll):
    """Apollo and the Muses in the pediment and the three figures on the roof, made by parts/statues (cache/north_*.npz and tex/north_*.webp), at their gaps. Returns triangles per figure."""
    count = {}; src = HERE.parent / 'statues'
    for k in ('tympanum', 'apex', 'left', 'right'):
        d = np.load(src / f'cache/north_{k}.npz'); name = 'fig_' + k; me = bpy.data.meshes.new(name); me.from_pydata(d['v'].tolist(), [], d['f'].tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', d['uv'].reshape(-1)); me.shade_smooth(); me.update(); count[name] = len(me.polygons); soot(me, d, (.74, .75, .77) if k == 'tympanum' else (.80, .79, .76))
        m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; pic = {}
        for q in ('', '_n', '_orm'): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(src / f'tex/north_{k}{q}.webp')); t.image.colorspace_settings.name = 'Non-Color' if q else 'sRGB'; pic[q] = t.outputs[0]
        sep, nm = n.new('ShaderNodeSeparateColor'), n.new('ShaderNodeNormalMap'); col, mix = n.new('ShaderNodeVertexColor'), n.new('ShaderNodeMix'); col.layer_name = 'Col'; mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1; l.new(pic[''], mix.inputs[6]); l.new(col.outputs[0], mix.inputs[7]); l.new(mix.outputs[2], p.inputs['Base Color']); l.new(pic['_n'], nm.inputs['Color']); l.new(nm.outputs[0], p.inputs['Normal']); l.new(pic['_orm'], sep.inputs[0]); l.new(sep.outputs[1], p.inputs['Roughness']); l.new(sep.outputs[2], p.inputs['Metallic'])
        me.materials.append(m); o = bpy.data.objects.new(name, me); o.location = GAPS['north_' + k]; coll.objects.link(o)
    return count
def export(file, limit):
    """The walk shows this file all the time: write beside it, check, and only then put it in its place."""
    new = file.with_name(file.stem + '.tmp.glb')
    try:
        bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL', export_apply=False); b = new.read_bytes(); size = round(len(b) / 1e6, 2); print(file.name, 'MB', size, 'of', limit)
        assert b[:4] == b'glTF' and int.from_bytes(b[8:12], 'little') == len(b) and size <= limit and b'image/png' not in b; os.replace(new, file)
    finally: new.unlink(missing_ok=True)
def sheet(me, n=1024):
    """Light sheet of one mesh, drawn small: (part of the square that is used, part of that which is covered twice, inside 0..1?)."""
    me.calc_loop_triangles(); uv = np.zeros(len(me.loops) * 2); me.uv_layers['lightmap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('loops', t); k = np.zeros((n, n), np.uint8)
    for a, b, c in uv[t.reshape(-1, 3)] * n:
        x0, y0 = np.ceil(np.minimum(np.minimum(a, b), c) - .5).astype(int).clip(0); x1, y1 = np.floor(np.maximum(np.maximum(a, b), c) - .5).astype(int); d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if x1 < x0 or y1 < y0 or abs(d) < 1e-9: continue
        Y, X = np.mgrid[y0:y1 + 1, x0:x1 + 1] + .5; w = [((q[0] - p[0]) * (Y - p[1]) - (q[1] - p[1]) * (X - p[0])) / d for p, q in ((a, b), (b, c), (c, a))]; e = .35 / n ** .5; k[y0:y1 + 1, x0:x1 + 1][:n - y0, :n - x0] += ((w[0] > e) & (w[1] > e) & (w[2] > e))[:n - y0, :n - x0]
    return (k > 0).mean(), (k > 1).sum() / max(1, (k > 0).sum()), uv.min() >= 0 and uv.max() <= 1
def doubled(obs, tol=.0025, least=.004):
    """Faces that look the same way in one plane and lie over each other flicker: [(square metres, middle, objects)...], the biggest first."""
    T_, who = [], []
    for ob in obs: me = ob.data; me.calc_loop_triangles(); v = np.array([ob.matrix_world @ p.co for p in me.vertices]); t = np.array([q.vertices[:] for q in me.loop_triangles]); T_.append(v[t]); who += [ob.name] * len(t)
    T_ = np.concatenate(T_); n = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); size = np.linalg.norm(n, axis=1) / 2; ok = (size > least) & (T_.mean(1)[:, 2] > 0); n = n / np.maximum(2 * size, 1e-12)[:, None]; mid = T_.mean(1); off = (n * mid).sum(1); hit = {}
    for shift in (0, .5):
        key = np.c_[np.round(n * 100), np.floor(off / (2 * tol) + shift)].astype(np.int64); _, g = np.unique(key, axis=0, return_inverse=True); g = np.where(ok, g.reshape(-1), -1); order = np.argsort(g, kind='stable'); order = order[(g[order] >= 0)]
        for idx in np.split(order, np.flatnonzero(np.diff(g[order])) + 1):
            if len(idx) < 2: continue
            keep = [a for a in range(3) if a != np.abs(n[idx[0]]).argmax()]; c, P2 = mid[idx][:, keep], T_[idx][:, :, keep]
            for a in range(0, len(idx), 400):      # is the middle of one inside another?
                p, s = c[a:a + 400, None], []
                for i in range(3): u, w = P2[None, :, i], P2[None, :, (i + 1) % 3]; s.append((w[..., 0] - u[..., 0]) * (p[..., 1] - u[..., 1]) - (w[..., 1] - u[..., 1]) * (p[..., 0] - u[..., 0]))
                s = np.stack(s); m = (s > 1e-6).all(0) | (s < -1e-6).all(0); m[np.arange(len(m)), a + np.arange(len(m))] = False; m &= np.abs(off[idx[a:a + 400], None] - off[idx][None]) < tol
                for i, j in zip(*np.nonzero(m)): hit[idx[a + i]] = idx[j]
    return sorted(((round(float(size[i]), 3), tuple(round(float(q), 2) for q in mid[i]), who[i], who[j]) for i, j in hit.items()), reverse=True)
def tight(obs):
    """Light must not leak: from inside, every ray has to meet the back of a face (undersides that reach in behind a wall are passed)."""
    v, f = [], []
    for ob in obs: n = len(v); v += [ob.matrix_world @ p.co for p in ob.data.vertices]; f += [[n + i for i in p.vertices] for p in ob.data.polygons]
    tree = BVHTree.FromPolygons(v, f); rnd = random.Random(1846); bad = []
    for p in ((0, 114, 8), (-26, 114, 8), (28, 114, 8), (-24, 103, 3), (25, 103, 16), (.7, 108, 15), (.7, 97, 14), (-5, 96, 12.8), (-27, 126, 12)):
        for _ in range(3000):
            d = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized(); hit, n, i, _ = tree.ray_cast(Vector(p), d); last = p
            while hit is not None and n.dot(d) < 0: last = hit; hit, n, i, _ = tree.ray_cast(hit + d * 1e-3, d)
            if hit is None: bad.append((p, tuple(round(c, 2) for c in last), tuple(round(c, 2) for c in d)))
    return bad

if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; only = arg[arg.index('--only') + 1].split(',') if '--only' in arg else SECTIONS
    assert set(only) <= set(SECTIONS), only
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('north'); bpy.context.scene.collection.children.link(coll)
    S = skin.sheets(.5 if '--half' in arg else 1.); skin.paint(S); relief('mask_a'); M = skin.materials(S)
    for m in M.values():      # blue (under 1 % in the files) to metallic as well: only then the exporter takes the roughness picture as it is, else it writes a PNG
        n, l = m.node_tree.nodes, m.node_tree.links; p = n.get('Principled BSDF')
        for k in n:
            if k.type == 'SEPARATE_COLOR' and k.outputs[1].is_linked and p and not p.inputs['Metallic'].is_linked: l.new(k.outputs[2], p.inputs['Metallic'])
    uv = skin.readers(S); obs = []; count = {}; unique = 0; made = {}
    for s in only:
        for name, m, frame, *at in __import__(s).build():
            single = not at; F = FRAME[frame]; at = at[0] if at else [(0, 0, 0)]; turn = Matrix.Identity(3); parts = {name: m}
            if not isinstance(m, str): parts = {k: skin.veil(k, skin.pale(q)) for k, q in skin.dress(name, m, frame, single).items()}
            for name, m in parts.items():
                if isinstance(m, str): me, first = made[m]; turn = F.to_3x3() @ first.inverted(); n = 0
                else: ob, me = make(name, m, F, coll, M, uv[frame]); made[name] = me, F.to_3x3(); n = len(me.loop_triangles)
                unique += n; n = len(me.loop_triangles); count[name] = n * len(at); print(f'{name:18}{n:7} x{len(at):3} ={n * len(at):7}')
                for i, (*p, spin) in enumerate((*q, 0) if len(q) == 3 else q for q in at):
                    if i or isinstance(m, str): ob = bpy.data.objects.new(f'north_{name}_{i + 1}', me); coll.objects.link(ob)
                    ob.matrix_world = Matrix.Translation(F @ Vector(p)) @ (turn @ Matrix.Rotation(spin, 3, 'Z')).to_4x4(); obs.append(ob)
    figures = statues(coll); bpy.context.view_layer.update(); total = sum(count.values()); left = set(count); print('STATUES', figures); assert sum(figures.values()) <= 32_000      # their own budget, beside the building's
    for g, (k, names) in BUDGET.items():
        q = {c for c in left if c.startswith(tuple(names.split()))}; left -= q; print(f'  {g:32}{sum(count[c] for c in q):7} of {k}k')
    assert not left, left
    for k, p in GAPS.items(): e = bpy.data.objects.new('gap_' + k, None); e.location = p; coll.objects.link(e)
    print("TRIANGLES", total, 'of', LIMIT, 'unique', unique, 'of', UNIQUE); assert total <= LIMIT and unique <= UNIQUE or '--noexport' in arg
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True)
    if '--planes' in arg: print('IN ONE PLANE', *doubled(obs)[:60], sep='\n  ')
    if '--trial' in arg: export(HERE / 'cache/trial.glb', MB)
    if set(only) != set(SECTIONS) or '--noexport' in arg or '--half' in arg: sys.exit()      # a trial build never touches part.glb
    two = doubled(obs); print('IN ONE PLANE', round(sum(q[0] for q in two), 2), 'm2', *two[:40], sep='\n  ')
    bad = tight([o for o in obs if 'win_' not in o.name and o.name != 'banners'])      # the window frames touch the jambs, and a ray that meets two faces in one place skips the second
    print('LEAKS', len(bad), bad[:12]); assert not bad
    S2 = {o.data.name: sheet(o.data) for o in obs if 'lightmap' in o.data.uv_layers}; full = [k for k, v in S2.items() if v[1] > .001 or not v[2]]; print('LIGHT SHEETS', len(S2), 'thinnest', [(k, round(float(v[0]), 2)) for k, v in sorted(S2.items(), key=lambda q: q[1][0])[:6]], 'overlapping', full); assert not full
    export(HERE / 'part.glb', MB)
