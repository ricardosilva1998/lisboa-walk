# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Body from MPFB (MakeHuman, CC0 assets): shape from age/weight/face targets, its 53-bone game rig and weights,
photo skin, eyes, brows, lashes (shoes are ours, shoes.py). Only make() needs the MPFB Blender profile; everything else runs anywhere.
Axes: character faces -Y, its left side is +X, Z up, bare feet at z 0 in the rest pose (arms about 45 degrees down)."""
import math, pathlib
import bpy, numpy as np
from mathutils import Matrix, Vector

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE / 'cache'
REGIONS = ['arm', 'foot', 'hand', 'head', 'shin', 'thigh', 'torso']
FINGERS = ('thumb', 'index', 'middle', 'ring', 'pinky')
_BONE = {'hips': 'pelvis', 'spine1': 'spine_01', 'spine2': 'spine_02', 'chest': 'spine_03', 'neck': 'neck_01', 'head': 'head',
         'clavicle': 'clavicle', 'upper_arm': 'upperarm', 'forearm': 'lowerarm', 'hand': 'hand', 'thigh': 'thigh', 'shin': 'calf', 'foot': 'foot', 'toe': 'ball'}


def bone(n):
    """Our bone names ('upper_arm.L', 'index2.R', 'spine1') -> the rig's ('upperarm_l', 'index_02_r', 'spine_01')."""
    base, _, s = n.partition('.')
    if base[:-1] in FINGERS: base = f'{base[:-1]}_0{base[-1]}'
    else: base = _BONE[base]
    return base + ('_' + s.lower() if s else '')


def _region(b):
    if b in ('head', 'neck_01'): return 'head'
    for k, r in (('upperarm', 'arm'), ('lowerarm', 'arm'), ('hand', 'hand'), ('thigh', 'thigh'), ('calf', 'shin'), ('foot', 'foot'), ('ball', 'foot')):
        if b.startswith(k): return r
    return 'hand' if b.split('_')[0] in FINGERS else 'torso'


def co(ob):
    a = np.empty(len(ob.data.vertices) * 3, 'f'); ob.data.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype('d')


def set_co(ob, v):
    ob.data.vertices.foreach_set('co', np.asarray(v, 'f').ravel()); ob.data.update()


def simple_material(name, diffuse, normal=None, alpha=False, tint=(1, 1, 1), rough=0.6, mix=None, mottle=0.0):
    """Principled with picture textures only. mix = (second diffuse path, factor) blends two skins of the same layout."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(diffuse), check_existing=True); out = t.outputs['Color']
    if mix:
        t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = bpy.data.images.load(str(mix[0]), check_existing=True)
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = mix[1]
        nt.links.new(out, mx.inputs['A']); nt.links.new(t2.outputs['Color'], mx.inputs['B']); out = mx.outputs['Result']
    if tuple(tint) != (1, 1, 1):
        mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1
        nt.links.new(out, mu.inputs['A']); mu.inputs['B'].default_value = (*tint, 1); out = mu.outputs['Result']
    if mottle:      # skin is never even: soft blotches and small darker flecks on top of the photo skin
        for scale, amount, detail in ((35.0, mottle, 2.0), (420.0, mottle * 0.8, 0.0)):
            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
            geo = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
            mr.inputs['To Min'].default_value = 1 - amount; mr.inputs['To Max'].default_value = 1 + amount * 0.6; nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
            mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1
            nt.links.new(out, mu.inputs['A']); nt.links.new(mr.outputs['Result'], mu.inputs['B']); out = mu.outputs['Result']
    nt.links.new(out, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if alpha: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if normal:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(str(normal), check_existing=True); tn.image.colorspace_settings.name = 'Non-Color'
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    m['alpha'] = int(alpha)
    return m


def make(P):
    """The person in the rest pose: objects body, rig, eyes, brows, lashes. Needs the MPFB profile (see NOTES.md)."""
    from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
    from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
    D = pathlib.Path(L.get_user_data()); sc = bpy.context.scene
    macro = T.get_default_macro_info_dict()
    for k, v in P['macro'].items(): macro[k] = v
    def human(scale):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        b = H.create_human(macro_detail_dict=macro, scale=scale, feet_on_ground=False)
        for name, w in P['targets'].items():      # face and body details, left/right differences, relaxed eyelids
            path = T.target_full_path(name); assert path, f'no MPFB target {name}'
            T.load_target(b, path, weight=w, name=name)
        return b
    b = human(0.1)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    z = [(b.matrix_world @ v.co).z for v in b.evaluated_get(dg).data.vertices]      # helpers are masked off here
    b = human(0.1 * P['height'] / (max(z) - min(z)))
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    b.location.z = -min((b.matrix_world @ v.co).z for v in b.evaluated_get(dg).data.vertices)
    for o in sc.objects: o.select_set(o is b)
    bpy.context.view_layer.objects.active = b; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    rig = H.add_builtin_rig(b, 'game_engine')
    skin = D / 'skins' / P['skin'][0]; pics = sorted(skin.glob('*diffuse*.png'))
    mix = (sorted((D / 'skins' / P['skin'][1]).glob('*diffuse*.png'))[0], P['skin'][2]) if len(P['skin']) > 1 else None
    out = {'body': b, 'rig': rig}
    for key, kind, name, typ in (('eyes', 'eyes', 'low-poly', 'Eyes'), ('brows', 'eyebrows', P['brows'], 'Eyebrows'), ('lashes', 'eyelashes', P['lashes'], 'Eyelashes')):
        before = set(bpy.data.objects)
        H.add_mhclo_asset(str(D / kind / name / f'{name}.mhclo'), b, asset_type=typ, material_type='MAKESKIN')
        ob = (set(bpy.data.objects) - before).pop(); out[key] = ob
        folder = D / kind / name
        if key == 'eyes': mat = simple_material('src_eyes', D / 'eyes/materials' / f"{P['eyes']}_eye.png", rough=0.25)
        else:
            d = sorted(folder.glob('*diffuse*.png')) or sorted(folder.glob('*.png')); n = sorted(folder.glob('*normal*.png'))
            mat = simple_material('src_' + key, d[0], n[0] if n else None, alpha=key in ('brows', 'lashes'), tint=P.get(key + '_tint', (1, 1, 1)))
        ob.data.materials.clear(); ob.data.materials.append(mat)
    b.data.materials.clear(); b.data.materials.append(simple_material('src_skin', pics[0], tint=P.get('skin_tint', (1, 1, 1)), rough=0.55, mix=mix, mottle=P.get('mottle', 0.07)))
    for p in b.data.polygons: p.material_index = 0
    T.bake_targets(b)
    for key, ob in out.items():
        ob.name = key
        if ob.type != 'MESH': continue
        for m in list(ob.modifiers):
            if m.type != 'ARMATURE': ob.modifiers.remove(m)
        if ob.data.shape_keys: ob.shape_key_clear()
    # helper geometry (joint cubes, clothing helpers) is not part of the person
    import bmesh
    gi = b.vertex_groups['body'].index; bm = bmesh.new(); bm.from_mesh(b.data); dl = bm.verts.layers.deform.verify()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if gi not in v[dl]], context='VERTS'); bm.to_mesh(b.data); bm.free()
    names = {x.name for x in rig.data.bones}
    for g in list(b.vertex_groups):
        if g.name not in names: b.vertex_groups.remove(g)
    regions(b, rig)
    gz = P.get('gaze', (0, 0))       # turn each eyeball about its own centre: degrees down, degrees to the character's left
    ev = co(out['eyes']); R = np.array(Matrix.Rotation(math.radians(gz[1]), 3, 'Z') @ Matrix.Rotation(math.radians(gz[0]), 3, 'X'))
    for sg in (1, -1):
        m = ev[:, 0] * sg > 0; c = (ev[m].min(0) + ev[m].max(0)) / 2; ev[m] = (ev[m] - c) @ R.T + c
    set_co(out['eyes'], ev)
    return out


def regions(body, rig):
    """Face attributes 'region' (index into REGIONS, from the strongest bone) and 'side' (0 right, 1 left);
    edge seams where the body's UV map is cut: they become the garments' panel seams."""
    m = body.data; gname = {g.index: g.name for g in body.vertex_groups}
    v = co(body); W = np.zeros((len(v), len(REGIONS)))
    for vt in m.vertices:
        for e in vt.groups: W[vt.index, REGIONS.index(_region(gname[e.group]))] += e.weight
    uv = np.empty(len(m.loops) * 2, 'f'); m.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    reg = [int(W[list(p.vertices)].sum(0).argmax()) for p in m.polygons]
    side = [int(v[list(p.vertices), 0].mean() > 0) for p in m.polygons]
    for n, d in (('region', reg), ('side', side)):
        a = m.attributes.get(n) or m.attributes.new(n, 'INT', 'FACE'); a.data.foreach_set('value', d)
    vuv = {}; ef = {}
    for p in m.polygons:
        for li in p.loop_indices: vuv[(p.index, m.loops[li].vertex_index)] = uv[li]
        for k in p.edge_keys: ef.setdefault(k, []).append(p.index)
    for e in m.edges:
        fs = ef.get(e.key, [])
        e.use_seam = len(fs) == 2 and any(np.abs(vuv[(fs[0], i)] - vuv[(fs[1], i)]).max() > 1e-4 for i in e.vertices)


def face_info(ob):
    m = ob.data
    reg = np.empty(len(m.polygons), 'i'); m.attributes['region'].data.foreach_get('value', reg)
    side = np.empty(len(m.polygons), 'i'); m.attributes['side'].data.foreach_get('value', side)
    return reg, side, [tuple(p.vertices) for p in m.polygons]


def joints(body, rig, eyes):
    """Joint positions in the rest pose under our names, plus heel, toe end, crotch and each palm's own axes."""
    J = {}; v = co(body); reg, side, faces = face_info(body)
    for n in list(_BONE):
        for s in (('',) if n in ('hips', 'spine1', 'spine2', 'chest', 'neck', 'head') else ('.L', '.R')):
            J[n + s] = np.array(rig.data.bones[bone(n + s)].head_local)
    vr = np.full(len(v), -1)
    for r, f in zip(reg, faces): vr[list(f)] = r
    mid = v[(abs(v[:, 0]) < 0.006) & np.isin(vr, [REGIONS.index('torso'), REGIONS.index('thigh')]) & (v[:, 2] < J['hips'][2])]
    J['crotch'] = np.array([0, 0, mid[:, 2].min()]); J['H'] = np.array([0, 0, v[:, 2].max()])
    for s, sg in (('L', 1), ('R', -1)):
        ft = v[(vr == REGIONS.index('foot')) & (v[:, 0] * sg > 0)]
        J['heel.' + s] = np.array([J['foot.' + s][0], ft[:, 1].max(), 0.0])
        tip = ft[ft[:, 1].argmin()]; J['toe_end.' + s] = np.array([tip[0], tip[1], 0.01])
        h = Vector(J['hand.' + s]); b = lambda n: Vector(rig.data.bones[bone(f'{n}.{s}')].head_local)
        ax = (b('middle1') - h).normalized(); across = (b('index1') - b('pinky1')); across = (across - ax * across.dot(ax)).normalized()
        back = across.cross(ax).normalized(); back = back if back.z > 0 else -back      # rest palms face the ground: the back of the hand is up
        J['palm_frame.' + s] = np.array([ax, across, back])                            # along the fingers, towards the thumb, out of the back
        t = (b('thumb2') - b('thumb1')).normalized()
        # signs that make positive angles close the hand: fingers about `across`, thumb curl about `back`, thumb opposition about `ax`
        J['palm_sign.' + s] = np.array([1.0 if across.cross(ax).dot(-back) > 0 else -1.0, 1.0 if back.cross(t).dot(-across) > 0 else -1.0, 1.0 if ax.cross(t).dot(-back) > 0 else -1.0])
        J['palm.' + s] = np.array((h + b('middle1')) / 2)
    ev = co(eyes); J['eyes'] = (ev.min(0) + ev.max(0)) / 2
    # how wide the body is where a neckline plane cuts it, by how far the plane is dropped (see garments.planes)
    nb = J['neck']; no = np.array([0, -0.42, 1.0]); no /= np.linalg.norm(no); mid = v[(vr != REGIONS.index('arm')) & (abs(v[:, 0]) < 0.25)]
    drops = np.linspace(-0.09, 0.06, 31)
    J['neck_hw'] = np.array([[d, abs(mid[abs((mid - (0, nb[1], nb[2] - 0.012 - d)) @ no) < 0.008][:, 0]).max()] for d in drops])
    return J


def _rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, {'x': Vector((1, 0, 0)), 'y': Vector((0, 1, 0)), 'z': Vector((0, 0, 1))}[axis] if isinstance(axis, str) else Vector(axis))


def pose(arm, J, spec, frame):
    """spec: {bone: [(axis, degrees), ...]} turns about the character's own axes, relative to the parent bone, in order.
    x: + nods forward what points up and swings back what hangs down (knee bend +, elbow bend -);
    y: + tips up-pointing bones to the character's left, hanging ones to its right; z: + turns to the left.
    Arms are specified as if the rest pose had them hanging straight down (axis z = along the arm).
    Hands: [('across', deg), ('back', deg), ('along', deg)] about the palm's own axes; 'oppose.L': degrees for the thumb;
    'grip.R': {'fingers': direction} points the fingers that way and the palm at the eyes.
    'world': {bone: turns} sets a bone's absolute turn from its rest direction (feet flat whatever the leg does).
    'curl.L': {finger: (base, mid, tip)}, 'spread.L': {finger: deg} about the palm's own axes.
    Keys every bone at `frame`."""
    R = {}; I = Matrix.Identity(3)
    if spec is None:        # the true rest pose, arms out: garments are built round it
        bpy.context.scene.frame_set(frame)
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.keyframe_insert('rotation_quaternion', frame=frame)
        return
    for b, turns in spec.items():
        if b.startswith(('curl', 'spread', 'world', 'hand.', 'oppose', 'grip', 'ground')): continue
        M = Matrix.Identity(3)
        for ax, deg in turns: M = _rot(ax, deg) @ M
        R[b] = M
    for s in 'LR':
        d = Vector(J['hand.' + s] - J['upper_arm.' + s]).normalized()
        A = d.rotation_difference(Vector((0, 0, -1))).to_matrix()
        R['upper_arm.' + s] = R.get('upper_arm.' + s, I) @ A
        R['forearm.' + s] = A.inverted() @ R.get('forearm.' + s, I) @ A
        ax, across, back = (Vector(a) for a in J['palm_frame.' + s]); sf, st, so = J['palm_sign.' + s]
        M = I    # the hand turns about the palm's own axes: 'across' + closes the wrist, 'along' + turns the palm
        for axn, deg in spec.get('hand.' + s, []): M = Matrix.Rotation(math.radians(deg) * (sf if axn == 'across' else 1), 3, {'across': across, 'back': back, 'along': ax}[axn]) @ M
        R['hand.' + s] = M
        for f, degs in spec.get('curl.' + s, {}).items():
            for i, dg in enumerate(degs, 1):
                if f == 'thumb': R[f'{f}{i}.{s}'] = Matrix.Rotation(math.radians(dg) * st, 3, back)       # the thumb closes across the palm
                else: R[f'{f}{i}.{s}'] = Matrix.Rotation(math.radians(dg) * sf, 3, across)
        if 'oppose.' + s in spec:      # the thumb swings round in front of the palm
            n = f'thumb1.{s}'; R[n] = R.get(n, I) @ Matrix.Rotation(math.radians(spec['oppose.' + s]) * so, 3, ax)
        for f, dg in spec.get('spread.' + s, {}).items():
            n = f'{f}1.{s}'; R[n] = Matrix.Rotation(math.radians(dg), 3, back) @ R.get(n, I)
    R = {bone(k): M for k, M in R.items()}
    bpy.context.scene.frame_set(frame)
    for pb in arm.pose.bones:
        B = pb.bone.matrix_local.to_3x3(); M = R.get(pb.name, I)
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (B.inverted() @ M @ B).to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=frame)      # key at once: an update re-reads animated values and would undo unkeyed ones
    def world(only=None):
        for b, turns in spec.get('world', {}).items():     # parents come first in the dict
            if only and not b.endswith(only): continue
            bpy.context.view_layer.update(); pb = arm.pose.bones[bone(b)]
            M = Matrix.Identity(3)
            for ax, deg in turns: M = _rot(ax, deg) @ M
            pb.matrix = Matrix.Translation(pb.matrix.translation) @ (M @ pb.bone.matrix_local.to_3x3()).to_4x4()
            pb.keyframe_insert('rotation_quaternion', frame=frame)
    world()
    if 'ground' in spec:      # both feet on the ground: bend or stretch the free leg's knee until its sole is as low as the other's
        free, sole = spec['ground']; other = 'L' if free == 'R' else 'R'
        def lowest(s):
            bpy.context.view_layer.update(); z = []
            for bn, pt in (('foot', J['heel.' + s] - (0, 0, sole[0])), ('foot', J['toe.' + s] * (1, 1, 0) - (0, 0, sole[1])), ('toe', J['toe.' + s] * (1, 1, 0) - (0, 0, sole[1])), ('toe', J['toe_end.' + s] * (1, 1, 0) - (0, 0, sole[1] - 0.009))):
                pb = arm.pose.bones[bone(f'{bn}.{s}')]; z.append((pb.matrix @ pb.bone.matrix_local.inverted() @ Vector(pt)).z)
            return min(z)
        bones = [(arm.pose.bones[bone(n + '.' + free)], R.get(bone(n + '.' + free), I), k) for n, k in (('shin', 1.0), ('thigh', -0.5))]
        def gap(a):
            for pb, base, k in bones:      # knee bends by a while the thigh swings half as far the other way: the leg gets shorter or longer, the foot stays below it
                Bm = pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion = (Bm.inverted() @ (_rot('x', a * k) @ base) @ Bm).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=frame)
            world(free)
            return lowest(free) - lowest(other)
        lo, hi = -24.0, 24.0; a = 0.0
        if gap(lo) * gap(hi) < 0:
            for _ in range(14):
                mid = (lo + hi) / 2
                if gap(lo) * gap(mid) <= 0: hi = mid
                else: lo = mid
            a = (lo + hi) / 2
        else: a = lo if abs(gap(lo)) < abs(gap(hi)) else hi
        print('GROUND free foot above the other by mm:', round(gap(a) * 1000, 1), '; knee changed by', round(a, 1), 'degrees')
    for s in 'LR':      # 'grip.R': {'fingers': direction in the character's axes}: the palm looks at the eyes (to hold a phone)
        gsp = spec.get('grip.' + s)
        if not gsp: continue
        bpy.context.view_layer.update(); pb = arm.pose.bones[bone('hand.' + s)]; hd = arm.pose.bones['head']
        eye = hd.matrix @ hd.bone.matrix_local.inverted() @ Vector(J['eyes'])
        ax, across, back = (Vector(a) for a in J['palm_frame.' + s])
        f = Vector(gsp['fingers']).normalized(); p = (eye - pb.matrix.translation); p = (p - f * p.dot(f)).normalized()
        f = (f + p * gsp.get('lean', 0.0)).normalized(); p = (p - f * p.dot(f)).normalized()
        h = 1.0 if across.dot((-back).cross(ax)) > 0 else -1.0
        T = Matrix((f, p.cross(f) * h, p)).transposed(); S = Matrix((ax, across, -back)).transposed()
        pb.matrix = Matrix.Translation(pb.matrix.translation) @ (T @ S.inverted() @ pb.bone.matrix_local.to_3x3()).to_4x4()
        pb.keyframe_insert('rotation_quaternion', frame=frame)
    bpy.context.view_layer.update()
