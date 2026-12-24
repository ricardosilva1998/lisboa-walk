# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""King Dom Pedro IV, the bronze on top of the column. Everything of the king from scratch:
  python3 tools/slot.py blender -b --factory-startup -P parts/monument/king.py            (all steps)
  ... -P parts/monument/king.py -- body        pose the CC0 male body, write its distance field: cache/king_body.npz
  ... -- mesh        dress it (king_form.py), mesh, light mesh, unwrap: cache/king_work.blend
  ... -- bake        normals, occlusion, facing, position, edges from the fine mesh: cache/king_low.npz, cache/king_masks.npz
One step per call while working (the queue is shared); with no step named all run in order.
  ... -- paint       bronze (king_tex.py; also without Blender): cache/king.npz, tex/king{,_n,_orm}.webp
  ... -- mesh bake paint shots        everything after the body in ONE queue entry, with the pictures shots/king-12 to 16 (king_shot.py)
State, steps and numbers: KING.md."""
import math, pathlib, sys, time
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
CACHE = HERE / 'cache'; TEX = HERE / 'tex'
import king_form as K
from sdf import Field, V, unit, F
T0 = time.time()
def log(*a): print('KING', *a, round(time.time() - T0, 1), 's', flush=True)

# ---- pose, life size, the body's own axes (x = his left, he faces -y). Angles in degrees.
POSE = dict(
    pelvis=dict(yaw=-4, tilt=-5, pitch=-2),      # tilt < 0: left hip up (weight on the left leg); yaw < 0: turned to his right
    spine=dict(yaw=-2, tilt=1, pitch=-3), chest=dict(yaw=0, tilt=2, pitch=-5), neck=dict(yaw=-8, tilt=0, pitch=10), head=dict(yaw=-16, tilt=0, pitch=12),
    root=(.030, .0),      # pelvis middle: x, y
    ankleL=(.050, .030), toeL=18, ankleR=(-.030, -.108), toeR=-26, straight=.992,      # ankles x, y; toes out; how straight the standing leg is
    wristR=(-.270, -.075, .900), poleR=(-.3, 1, .3), handR=(.05, -.45, -1), palmR=(.25, 1, -.1), curlR=(1.0, 1.25, .9), thumbR=(.9, .5),
    wristL=(.265, -.150, .915), poleL=(.35, 1, -.5), handL=(-.25, -.85, -.35), palmL=(-.1, .25, -1), curlL=(.75, .9, .7), thumbL=(.5, .4),
    fat=dict(spine=(1.0, 1.06), chest=(1.03, 1.08), neck=(1.08, 1.08)), long=dict(shinL=1.14, shinR=1.14),      # slim, as measured in 201 (KING.md); lower legs 14 % longer than the base body's: crotch at 53 %, knees at 69 % from the top,
    grow=.98, centre=(-.005, -.085),      # the feet's middle stands on the axis (212: the forward toes are only a little in front of it), so one round plinth carries both
    face=dict(nose=1., big=1.2, brow=.006, socket=.005, bone=.004, hollow=.003, long=.006, low=.004))      # an older, heavier face: straight strong nose, brow, deeper eyes      # head size; the point of the body (x, y) that stands on the column's axis

def step_body():
    import bpy
    from king_body import body, rot, ik, swing, SIDE
    B = body(0); P = POSE; g0 = B.v0[:, 2].min(); X, Y, Z = np.eye(3); R = lambda k: rot(Z, math.radians(P[k]['yaw'])) @ rot(Y, math.radians(P[k]['tilt'])) @ rot(X, math.radians(P[k]['pitch']))
    log('rest body: height', round(B.top - g0, 3), 'ground', round(g0, 3), {k: np.round(B.bones[k][0], 3).tolist() for k in ('pelvis', 'spine', 'chest', 'clavL', 'clavR', 'upper2L', 'upper2R', 'thighL', 'shinL', 'footL', 'upperL', 'foreL', 'handL', 'head')})
    for k, (sx, sy) in P['fat'].items(): B.fat(k, sx, sy)
    B.grow(P['grow']); B.face(**P['face']); B.long.update(P['long']); ln = lambda k: B.len(k) * B.long.get(k, 1.)
    for k in ('pelvis', 'spine', 'chest', 'neck', 'head'): B.set(k, R(k))
    an0 = B.bones['footL'][0][2]; S = 2.02; ball = lambda q: K.DOME['c'][2] + math.sqrt(max(K.DOME['r'] ** 2 - q[0] ** 2 - q[1] ** 2, .01))      # the ball's height under a point (final metres)
    for _ in range(2):      # the boots stand on the ball itself (no plinth: 212, 242, 288): each foot is set on it and tips with its slope; the scale depends a little on that, so twice
        feet = {}
        for d, k, toe in ((1, 'ankleL', P['toeL']), (-1, 'ankleR', P['toeR'])):
            fw = rot(Z, math.radians(toe)) @ V(0, -1, 0); a = V(*P[k], 0); fl = lambda q: (q[:2] - np.array(P['centre'])) * S; zh, zt = ball(fl(a - fw * .065)), ball(fl(a + fw * .19)); pitch = math.atan2(zh - zt, .255 * S)
            feet[d] = (V(*P[k], an0 + (zh + (zt - zh) * .065 / .255 - K.Z_SOLE) / S), fw, swing(fw, unit(fw * math.cos(pitch) - Z * math.sin(pitch))) @ rot(Z, math.radians(toe)))
        aL = feet[1][0]; B.at = V(*P['root'], 1.); hip = B.head_of('thighL'); B.at[2] += aL[2] + math.sqrt(max((P['straight'] * (ln('thighL') + ln('shinL'))) ** 2 - (hip[0] - aL[0]) ** 2 - (hip[1] - aL[1]) ** 2, 0)) - hip[2]
        for d, (an, fw, Gf) in feet.items():
            t = SIDE[d]; hip = B.head_of('thigh' + t); kn, an = ik(hip, an, ln('thigh' + t), ln('shin' + t), fw + V(0, 0, .15))
            B.aim('thigh' + t, kn - hip, V(0, -1, 0), fw, 1.); B.aim('shin' + t, an - kn, V(0, -1, 0), fw, 1.); B.set('foot' + t, Gf)
        B.arm(-1, V(*P['wristR']), V(*P['poleR']), V(*P['handR']), V(*P['palmR']), curl=P['curlR'], thumb=P['thumbR'], girdle=.3)
        B.arm(1, V(*P['wristL']), V(*P['poleL']), V(*P['handL']), V(*P['palmL']), curl=P['curlL'], thumb=P['thumbL'], girdle=.3)
        parts = B.skin(); top = parts[0][0][:, 2].max(); low = parts[0][0][:, 2].min()
        S = (K.Z_TOP - K.Z_SOLE - .03 - .035) / (top - g0)      # hair and wreath stand 3 cm above the skull (201: the eye line lies 6.5 % under the top), the boot's sole is 3.5 cm
    O = V(*P['centre'], g0); fin = lambda p: (np.asarray(p, float) - O) * S + V(0, 0, K.Z_SOLE + .035)
    log('posed: top', round(top - g0, 3), 'lowest', round(low - g0, 3), 'scale', round(S, 4))
    names = list(B.bones); head = np.array([fin(B.head_of(k)) for k in names]); tail = np.array([fin(B.to(k, B.bones[k][1])) for k in names]); G = np.array([B.rot_of(k) for k in names])
    M = B.land(); marks = dict(eyeR=B.eyec[0], eyeL=B.eyec[1], top=B.v0[np.argmax(B.v0[:, 2])], **M); hd = B.W[:, B.names.index('head')] > .6
    for d, t in ((1, 'L'), (-1, 'R')): q = B.v0[hd & (np.abs(B.v0[:, 2] - B.eye[2]) < .02)]; marks['ear' + t] = q[np.argmax(q[:, 0] * d)]
    mk = {k: fin(B.to('head', v)) for k, v in marks.items()}
    for k in ('pelvis', 'spine', 'chest', 'clavL', 'clavR', 'upper2L', 'upper2R', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'upperR', 'foreR', 'handR', 'upperL', 'foreL', 'handL', 'neck', 'head'): log(' ', k, np.round(head[names.index(k)], 3).tolist())
    log('  marks', {k: np.round(v, 3).tolist() for k, v in mk.items()})
    f = Field(K.LO, K.HI, K.H)
    for v, t in parts: f.solid(fin(v), t, k=.004, band=K.BAND)
    c = mk['eyeR'] / 2 + mk['eyeL'] / 2 + B.rot_of('head') @ V(0, .16, -.02); fh = Field(c - K.HEAD_R, c + K.HEAD_R, K.HH)      # the middle of head, hair, beard and wreath
    for v, t in parts: fh.solid(fin(v), t, k=.002, band=.08)
    log('fields', f.d.shape, fh.d.shape)
    v, t = parts[0]; CACHE.mkdir(exist_ok=True)
    np.savez_compressed(CACHE / 'king_body.npz', d=np.clip(f.d, -K.BAND, K.BAND).astype('f2'), lo=f.lo, h=f.h, dh=np.clip(fh.d, -.08, .08).astype('f2'), loh=fh.lo, hh=fh.h, S=S,
                        names=np.array(names), head=head, tail=tail, G=G, marks=np.array(list(mk)), mark=np.array(list(mk.values())), skin_v=fin(v).astype('f4'), skin_f=t.astype('i4'))
    log('wrote cache/king_body.npz')

def step_form():
    B = K.Body(CACHE / 'king_body.npz'); f, fh = K.form(B, log)
    np.savez_compressed(CACHE / 'king_form.npz', d=np.clip(f.d, -.1, .1).astype('f2'), lo=f.lo, h=f.h, dh=np.clip(fh.d, -.06, .06).astype('f2'), loh=fh.lo, hh=fh.h); log('wrote cache/king_form.npz')

def clash(uv, c, R=1024):
    """Triangles that lie on top of another part of the figure in the UV sheet (uv: n x 3 x 2, c: their centres in metres). From parts/statues/sculpt.py."""
    own = np.full((R, R), -1); bad = np.zeros(len(uv), bool); p = uv * R
    for i, (a, b, e) in enumerate(p):
        x0, y0 = np.maximum(np.minimum(np.minimum(a, b), e), 0).astype(int); x1, y1 = np.minimum(np.maximum(np.maximum(a, b), e), R - 1).astype(int); d = (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])
        if abs(d) < 1e-6: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5 - a[0], np.arange(y0, y1 + 1) + .5 - a[1]); s_ = (X * (e[1] - a[1]) - Y * (e[0] - a[0])) / d; t = (Y * (b[0] - a[0]) - X * (b[1] - a[1])) / d
        k = (s_ >= 0) & (t >= 0) & (s_ + t <= 1); o = own[y0:y1 + 1, x0:x1 + 1]; j = o[k]; j = j[j >= 0]
        if len(j) and (((c[j] - c[i]) ** 2).sum(1) > .06 ** 2).any(): bad[i] = True
        else: o[k] = i
    return bad

def unwrap(lo):
    """UVs with few, large pieces, found on a smoothed copy and packed by outline; triangles that landed on another part become pieces of their own (as parts/statues/sculpt.py)."""
    import bpy
    E = lambda: (bpy.ops.object.mode_set(mode='EDIT'), bpy.ops.mesh.select_all(action='SELECT')); O = lambda: bpy.ops.object.mode_set(mode='OBJECT')
    E(); bpy.ops.mesh.quads_convert_to_tris(); O(); s = bpy.context.scene; cp = bpy.data.objects.new('cp', lo.data.copy()); s.collection.objects.link(cp); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = cp; cp.select_set(True)
    m = lo.data; n = len(m.loops); uv = np.empty(n * 2, 'f4'); k = cp.modifiers.new('s', 'SMOOTH'); k.factor = .5; k.iterations = 30; bpy.ops.object.modifier_apply(modifier='s')
    E(); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.002); O(); assert len(cp.data.loops) == n, 'the low mesh must be triangles'
    cp.data.uv_layers[0].uv.foreach_get('vector', uv); bpy.data.objects.remove(cp); m.uv_layers.new(name='UVMap').uv.foreach_set('vector', uv); bpy.context.view_layer.objects.active = lo; lo.select_set(True)
    v = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', v); li = np.empty(n, 'i4'); m.loops.foreach_get('vertex_index', li); mid = v.reshape(-1, 3)[li].reshape(-1, 3, 3).mean(1)
    bad = clash(uv.reshape(-1, 3, 2), mid); log('laid over another part:', int(bad.sum()), 'triangles'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); O()
    m.polygons.foreach_set('select', bad); bpy.ops.object.mode_set(mode='EDIT'); bad.any() and bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.002); O()
    E(); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(shape_method='CONCAVE', rotate=True, scale=True, margin_method='FRACTION', margin=.0018); O()

def step_mesh(tris=23800, px=2048):
    """Dress at full size, mesh, thin to the light mesh, unwrap: cache/king_work.blend (objects hi and lo), cache/king_form.npz."""
    import bpy
    from sdf import smooth
    B = K.Body(CACHE / 'king_body.npz'); f, fh = K.form(B, log)
    np.savez_compressed(CACHE / 'king_form.npz', d=np.clip(f.d, -.1, .1).astype('f2'), lo=f.lo, h=f.h, dh=np.clip(fh.d, -.06, .06).astype('f2'), loh=fh.lo, hh=fh.h); log('wrote cache/king_form.npz')
    # the head box is meshed finer, as a ball; the figure leaves that ball out; over a band of 4 cm both are there and each sinks 1.2 mm towards its own edge, so no cut line shows
    c = fh.lo + fh.h * (fh.n - 1) / 2; r = K.HEAD_R - .02; dist = lambda X: np.sqrt(sum((X[i] - F(c[i])) ** 2 for i in range(3)))
    X = fh.box(fh.lo, fh.lo + fh.h * (fh.n - 1), 0)[1]; d = dist(X); t = smooth(r - .04, r, d).astype(F); fh.d = np.maximum(fh.d + F(.0012) * t, d - F(r)); parts = [fh.mesh()]
    sl, X = f.box(c - r, c + r, .02); d = dist(X); t = smooth(r - .04, r, d).astype(F); f.d[sl] = np.maximum(f.d[sl] + F(.0012) * (1 - t) * (d < r), F(r - .04) - d); parts.append(f.mesh()); del f, fh, B
    log('meshed', [len(q) for _, q in parts], 'quads'); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    def joined(name):
        obs = []
        for i, (v, q) in enumerate(parts):
            me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', np.asarray(q, 'i4').ravel())
            me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i4')); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); s.collection.objects.link(o); obs.append(o)
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; bpy.ops.object.select_all(action='DESELECT'); return o
    def shell(o, mm):
        m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = mm / 1000; m.adaptivity = 0; m.use_smooth_shade = True; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='r'); o.select_set(False); return len(o.data.polygons)
    lo = joined('lo'); nq = shell(lo, 8.); hi = joined('hi'); n = shell(hi, 4.); log('one shell of', n, 'quads; low mesh', nq, 'quads')
    lo.select_set(True); bpy.context.view_layer.objects.active = lo; m = lo.modifiers.new('d', 'DECIMATE'); m.ratio = tris / (2 * nq); bpy.ops.object.modifier_apply(modifier='d'); unwrap(lo); log('light mesh', len(lo.data.polygons), 'triangles, unwrapped')
    bpy.ops.wm.save_as_mainfile(filepath=str(CACHE / 'king_work.blend'), compress=True); log('wrote cache/king_work.blend')

def step_bake(px=2048):
    """Bake normals, occlusion at three sizes, facing, position and edges from the fine mesh onto the light one: cache/king_low.npz, cache/king_masks.npz."""
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(CACHE / 'king_work.blend')); s = bpy.context.scene; lo, hi = bpy.data.objects['lo'], bpy.data.objects['hi']; bpy.ops.object.select_all(action='DESELECT')
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 4; bk = s.render.bake; bk.cage_extrusion = .02; bk.max_ray_distance = .05; bk.margin = 8
    ml = bpy.data.materials.new('lo'); ml.use_nodes = True; lo.data.materials.append(ml); tn = ml.node_tree.nodes.new('ShaderNodeTexImage'); ml.node_tree.nodes.active = tn
    mh = bpy.data.materials.new('hi'); mh.use_nodes = True; hi.data.materials.append(mh); nt = mh.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); comb = N('ShaderNodeCombineXYZ'); L(comb.outputs[0], em.inputs['Color']); geom = N('ShaderNodeNewGeometry')
    def lin(x, mul, add): n_ = N('ShaderNodeMath'); n_.operation = 'MULTIPLY_ADD'; L(x, n_.inputs[0]); n_.inputs[1].default_value = mul; n_.inputs[2].default_value = add; return n_.outputs[0]
    def occ(dist_): n_ = N('ShaderNodeAmbientOcclusion'); n_.samples = 16; n_.inputs['Distance'].default_value = dist_; return n_.outputs['AO']
    sep = N('ShaderNodeSeparateXYZ'); L(geom.outputs['Normal'], sep.inputs[0]); pos = N('ShaderNodeSeparateXYZ'); L(geom.outputs['Position'], pos.inputs[0]); sz = K.HI - K.LO
    passes = {'o': (occ(.60), occ(.14), occ(.035)),      # occlusion at three sizes: under things and inside the cloak; in folds and between things; the line under every edge
              'g': tuple(lin(sep.outputs[i], .5, .5) for i in range(3)),      # which way the surface faces
              'd': tuple(lin(pos.outputs[i], 1 / sz[i], -K.LO[i] / sz[i]) for i in range(3)),      # where it is
              'e': (geom.outputs['Pointiness'], 0, 0)}      # edges and tips
    lo.select_set(True); hi.select_set(True); bpy.context.view_layer.objects.active = lo; bk.use_selected_to_active = True; got = {}; s.world = bpy.data.worlds.new('w')
    def bake(key, kind):
        img = bpy.data.images.new(key, px, px, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; tn.image = img
        bpy.ops.object.bake(type=kind) if kind != 'NORMAL' else bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
        a = np.empty(px * px * 4, 'f4'); img.pixels.foreach_get(a); got[key] = a.reshape(px, px, 4)[::-1, :, :3].copy(); bpy.data.images.remove(img); log('baked', key)
    bake('n', 'NORMAL')
    for key, ch in passes.items():
        for i, c_ in enumerate(ch):
            for l in list(comb.inputs[i].links): nt.links.remove(l)
            if isinstance(c_, (int, float)): comb.inputs[i].default_value = c_
            else: L(c_, comb.inputs[i])
        bake(key, 'EMIT')
    got['n'][got['n'][..., 2] < .5] = (.5, .5, 1)      # a ray that slipped past a thin edge hits a back face: no bent normal there
    assert got['o'].max() > .2 and got['d'].max() > .2, 'the bake is empty'
    md = lo.data; md.calc_loop_triangles(); n = len(md.loop_triangles); vv = np.empty(len(md.vertices) * 3, 'f4'); md.vertices.foreach_get('co', vv); vv = vv.reshape(-1, 3)
    ti = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('vertices', ti); ti = ti.reshape(-1, 3); tl = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('loops', tl)
    uv = np.empty(len(md.loops) * 2, 'f4'); md.uv_layers[0].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2)[tl].reshape(-1, 3, 2)
    bad = clash(uv, vv[ti].mean(1)); a, b, c_ = vv[ti[:, 0]], vv[ti[:, 1]], vv[ti[:, 2]]; vol = float((a * np.cross(b, c_)).sum() / 6); e = np.sort(np.sort(ti[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1).view('i4,i4').ravel()); closed = bool((np.unique(e, return_counts=True)[1] == 2).all())
    log('light mesh:', n, 'triangles, volume', round(vol, 3), 'm3, closed', closed, ', triangles that share their texture with another place:', int(bad.sum())); assert vol > 0 and n <= 24000
    np.savez_compressed(CACHE / 'king_low.npz', v=vv, f=ti, uv=uv); np.savez_compressed(CACHE / 'king_masks.npz', **{k: v.astype('f2') for k, v in got.items()}); log('wrote cache/king_low.npz, cache/king_masks.npz')

def step_paint():
    """Bronze from the baked masks (plain numpy, also runs outside Blender: king_tex.py): tex/king{,_n,_orm}.webp and cache/king.npz."""
    import king_tex; king_tex.run(log)

def step_shots(which=(12, 13, 14, 15, 16)):
    """The judging pictures in the same Blender call (king_shot.py), so that the whole run is one entry in the queue."""
    import runpy; old = sys.argv[:]; sys.argv = old[:1] + ['--'] + [str(i) for i in which]; runpy.run_path(str(HERE / 'king_shot.py'), run_name='__main__'); sys.argv = old

STEPS = dict(body=step_body, mesh=step_mesh, bake=step_bake, paint=step_paint)
ALONE = dict(form=step_form, shots=step_shots)      # only by name: the dressed field alone, for king_look.py
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for k in (a or list(STEPS)): log('step', k); {**STEPS, **ALONE}[k]()
    log('DONE')
