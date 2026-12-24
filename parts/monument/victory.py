# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The four winged victories on the column drum. Everything of them from scratch (about five minutes):
  python3 tools/slot.py blender -b --factory-startup -P parts/monument/victory.py
  ... -P parts/monument/victory.py -- body      one step: body, mesh, low, bake, colour, pics (each about a minute; one step per call while the Macs are full)
Writes cache/victory_body.npz, victory_fine.npz, victory_lowq.npz, victory_low.npz, victory_bake_*.npy and tex/victory.webp, victory_n.webp, victory_orm.webp. State and numbers: VICTORIES.md."""
import math, pathlib, sys, time
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
CACHE = HERE / 'cache'; TEX = HERE / 'tex'; SRC = CACHE      # `out=victory_new` after -- sends everything this script writes into cache/victory_new/ (pictures too); the body field and the column are always read from cache/
import victory_form as K
from sdf import Field, V, unit, F
T0 = time.time()
def log(*a): print('VICTORY', *a, round(time.time() - T0, 1), 's', flush=True)

# ---- pose, life size, the body's own axes (x = her left, she faces -y). Angles in degrees.
POSE = dict(
    pelvis=dict(yaw=0, tilt=4, pitch=0),      # tilt > 0: right hip up (she stands on the right leg)
    spine=dict(yaw=0, tilt=-2, pitch=0), chest=dict(yaw=0, tilt=-2, pitch=-2), neck=dict(yaw=-2, tilt=0, pitch=4), head=dict(yaw=-4, tilt=1, pitch=15),      # pitch > 0 bends forward: the face looks down to the people below (246); 8 still read as looking up from the ground
    root=(-.012, .0), ankleR=(-.055, .0), toeR=-6, ankleL=(.065, .015), toeL=9, straight=.996,
    wrist=(.36, -.064, .845), pole=(1., .5, 0.), hand=(.10, -.05, -1.), palm=(-.25, 1., 0.), curl=(.75, 1.0, .7), thumb=(.55, .45),      # the left arm; the right is its mirror image
    fat=dict(upper=(1.10, 1.10), fore=(1.07, 1.07), neck=(1.08, 1.08), thigh=(1.05, 1.05), chest=(1.02, 1.0)),
    face=dict(nose=.85, bridge=.12, brow=.0015, chin=.002, cheek=.0015, jaww=.97), grow=.93,
    top=2.235,       # top of the skull above the ledge (the hair adds 3 cm: 237 has the hair top at 2.26)
    y_mid=.0,        # the body's plane (through the hip joints) lies this far in front of the drum surface...
    deep=((0., .45), (.12, .45), (.32, .80), (1.78, .80), (1.93, .92)))      # ...and depths are multiplied by this, by height: half relief; feet shortest (the ledge is 10 cm deep), head in the round

def step_body():
    """Pose the CC0 woman, bring her to the drum (scaled, pressed flat, wrapped) and write her distance field with joints and face marks."""
    import bpy
    from king_body import body, rot, ik, SIDE      # the king builder's unchanged copy of parts/statues/body.py
    B = body(1); P = POSE; g0 = B.v0[:, 2].min(); X, Y, Z = np.eye(3); R = lambda k: rot(Z, math.radians(P[k]['yaw'])) @ rot(Y, math.radians(P[k]['tilt'])) @ rot(X, math.radians(P[k]['pitch']))
    log('rest body: height', round(B.top - g0, 3), 'ground', round(g0, 3), {k: np.round(B.bones[k][0], 3).tolist() for k in ('pelvis', 'spine', 'chest', 'neck', 'head', 'upperL', 'foreL', 'handL', 'thighL', 'shinL', 'footL')}, 'eye', np.round(B.eye, 3).tolist())
    for k, (sx, sy) in P['fat'].items(): B.fat(k, sx, sy)
    B.face(**P['face']); B.grow(P['grow'])
    for k in ('pelvis', 'spine', 'chest', 'neck', 'head'): B.set(k, R(k))
    an0 = B.bones['footL'][0][2]; aL = V(*P['ankleL'], an0 + .012); aR = V(*P['ankleR'], an0); B.at = V(*P['root'], 1.)
    hip = B.head_of('thighR'); B.at[2] += aR[2] + math.sqrt(max((P['straight'] * (B.len('thighR') + B.len('shinR'))) ** 2 - (hip[0] - aR[0]) ** 2 - (hip[1] - aR[1]) ** 2, 0)) - hip[2]
    for d, an, toe in ((1, aL, P['toeL']), (-1, aR, P['toeR'])):
        t = SIDE[d]; hip = B.head_of('thigh' + t); fw = rot(Z, math.radians(toe)) @ V(0, -1, 0); kn, an = ik(hip, an, B.len('thigh' + t), B.len('shin' + t), fw + V(0, 0, .15))
        B.aim('thigh' + t, kn - hip, V(0, -1, 0), fw, 1.); B.aim('shin' + t, an - kn, V(0, -1, 0), fw, 1.); B.set('foot' + t, rot(Z, math.radians(toe)))
    m = lambda v, d: V(v[0] * d, v[1], v[2])
    hx = V(B.head_of('head')[0], 0, 0)      # both hands the same distance from her middle line
    for d in (1, -1): B.arm(d, m(P['wrist'], d) + hx, m(P['pole'], d), m(P['hand'], d), m(P['palm'], d), curl=P['curl'], thumb=P['thumb'], girdle=.25)
    parts = B.skin(); sk = parts[0][0]; top = sk[:, 2].max(); low = sk[:, 2].min(); S = P['top'] / (top - low); yc = B.head_of('thighL')[1]; xc = B.head_of('head')[0]      # her head stands on the middle line
    dz, dk = np.array(P['deep']).T
    def fin(p):
        """Life size, body axes -> metres on the drum, in the field's frame (x along the surface, y depth, z above the ledge)."""
        q = (np.atleast_2d(np.asarray(p, float)) - V(xc, yc, low)) * S; q[:, 1] = q[:, 1] * np.interp(q[:, 2], dz, dk) - P['y_mid']; q[:, 0] *= K.R0 / (K.RZ(q[:, 2]) - q[:, 1]); return q.reshape(np.shape(p))
    log('posed: height', round(top - low, 3), 'scale', round(S, 4))
    names = list(B.bones); head = np.array([fin(B.head_of(k)) for k in names]); tail = np.array([fin(B.to(k, B.bones[k][1])) for k in names]); G = np.array([B.rot_of(k) for k in names])
    M = B.land(); marks = dict(eyeR=B.eyec[0], eyeL=B.eyec[1], top=B.v0[np.argmax(B.v0[:, 2])], **M); hd = B.W[:, B.names.index('head')] > .6
    for d, t in ((1, 'L'), (-1, 'R')): q = B.v0[hd & (np.abs(B.v0[:, 2] - B.eye[2]) < .02)]; marks['ear' + t] = q[np.argmax(q[:, 0] * d)]
    mk = {k: fin(B.to('head', v)) for k, v in marks.items()}
    for k in ('pelvis', 'spine', 'chest', 'neck', 'head', 'upperL', 'upperR', 'foreL', 'foreR', 'handL', 'handR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'middle1L', 'middle3L'): log(' ', k, np.round(head[names.index(k)], 3).tolist())
    log('  marks', {k: np.round(v, 3).tolist() for k, v in mk.items()})
    f = K.grid(1)
    for v, t in parts: f.solid(fin(v), t, k=.003, band=K.BAND)
    v = fin(sk); log('field', f.d.shape, 'skin x', np.round([v[:, 0].min(), v[:, 0].max()], 3), 'y', np.round([v[:, 1].min(), v[:, 1].max()], 3), 'z', np.round([v[:, 2].min(), v[:, 2].max()], 3))
    for nm, m_ in (('head', v[:, 2] > mk['men'][2]), ('chest', (v[:, 2] > 1.5) & (v[:, 2] < 1.8) & (np.abs(v[:, 0]) < .2)), ('feet', v[:, 2] < .1), ('hands', (np.abs(v[:, 0]) > .38) & (v[:, 2] < 1.25))): log('  front of', nm, round(float(v[m_][:, 1].min()), 3), 'back', round(float(v[m_][:, 1].max()), 3))
    CACHE.mkdir(exist_ok=True)
    np.savez_compressed(CACHE / 'victory_body.npz', d=np.clip(f.d, -K.BAND, K.BAND).astype('f2'), S=S, names=np.array(names), head=head, tail=tail, G=G, marks=np.array(list(mk)), mark=np.array(list(mk.values())), skin_v=v.astype('f4'), skin_f=parts[0][1].astype('i4'))
    log('wrote cache/victory_body.npz')

def quads(f):
    """Surface of a field as quads, vertices in field metres (counter-clockwise seen from outside)."""
    import openvdb
    b = .03; g = openvdb.FloatGrid(background=b); g.copyFromArray(np.clip(f.d, -b, b)); p, q = g.convertToQuads(0.); return p * f.h + f.lo, np.asarray(q, np.int64)
def used(v, q): u = np.unique(q); m = np.full(len(v), -1, np.int64); m[u] = np.arange(len(u)); return v[u], m[q]
def volume(v, f): a, b, c = (v[f[:, i]].astype(float) for i in range(3)); return float((a * np.cross(b, c)).sum() / 6)
def shut(f):
    """True if every edge of the triangles has exactly one partner running the other way."""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); a = set(map(tuple, e.tolist())); return len(a) == len(e) and all((j, i) in a for i, j in a)
def main(v, f, what=''):
    """Drop loose chips and shut-in hollows (between eyeball and lid, under a fold): every connected piece under 0.2 % of the faces. A neighbour's wing tip that reaches into the quarter is a piece of its own and stays. Says how much went."""
    lab = np.arange(len(v))
    for _ in range(400):
        m = lab[f].min(1); new = lab.copy(); np.minimum.at(new, f.ravel(), np.repeat(m, f.shape[1])); new = new[new]
        if (new == lab).all(): break
        lab = new
    fl = lab[f[:, 0]]; u, c = np.unique(fl, return_counts=True); big = c >= .002 * len(f); keep = np.isin(fl, u[big]); log(what, 'pieces kept', np.sort(c[big])[::-1].tolist(), '- dropped', int((~big).sum()), 'small ones with', int(c[~big].sum()), 'faces, biggest', int(c[~big].max()) if (~big).any() else 0)
    assert c[~big].sum() < .004 * len(f), 'too much is loose'; return used(v, f[keep])

def first(k):
    """The first figure whose quarter is the same as figure k's (same wings, same neighbours' wings): north is south turned half round, west is east."""
    key = lambda j: (K.DRESS[j], K.KIND[j], K.KIND[(j + 1) % 4][1], K.KIND[(j - 1) % 4][0]); return next(j for j in range(k + 1) if key(j) == key(k))
def turn(v, k):
    """Monument axes turned k quarter turns round the column."""
    a = k * np.pi / 2; return np.asarray(v) @ np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]).T

def step_mesh():
    """All shapes on the full grid, figure by figure (0 south, 1 east, 2 north, 3 west: their wings differ), and the fine mesh of each: the visible front of her quarter and a little past both ends.
    cache/victory_fine.npz: v, q for all four in monument axes, n = vertices and quads of each."""
    vs, qs, n = [], [], []
    for k in range(4):
        if first(k) != k: j = first(k); qs.append(qs[j] - sum(len(x) for x in vs[:j]) + sum(len(x) for x in vs)); vs.append(turn(vs[j], k - j).astype('f4')); n.append(n[j]); continue
        B = K.Body(SRC / 'victory_body.npz', 1); f, rays = K.form(B, log=lambda *a: None, k=k); v, q = quads(f); del B, f; v, q = main(v, q, f'fine {k}'); c = v[q].mean(1); x0 = K.W / 2 + 6 * K.H
        q = q[(np.abs(c[:, 0]) < x0) & (c[:, 1] < .004) & (c[:, 2] > -.004)]; v, q = used(v, q); log('fine', k, len(v), 'vertices', len(q), 'quads'); qs.append(q + sum(len(x) for x in vs)); vs.append(K.world(v, k).astype('f4')); n.append((len(v), len(q)))
    np.savez_compressed(CACHE / 'victory_fine.npz', v=np.vstack(vs), q=np.vstack(qs).astype('i4'), n=np.array(n)); log('wrote cache/victory_fine.npz', sum(b for a, b in n) * 2, 'triangles')

LOW = 6950      # triangles of one figure in the light mesh, with the seven rays of her crown (6 each)
KEEP = 10200      # triangles of the 19,800 that the four faces and eight hands get (thinned evenly they had 1,974 and 1,120: a pyramid for a nose)
def ray_mesh(rays):
    """The crown's rays as shut four-sided points, in field metres."""
    vs, fs = [], []
    for r in rays:
        a, b, w, t = r[:3], r[3:6], r[6], r[7]; d = unit(b - a); n = unit(V(0, 1, 0) - d * d[1]); s_ = np.cross(d, n); i = len(vs) * 5
        vs.append(np.array([a + s_ * w, a + n * t, a - s_ * w, a - n * t, b])); fs.append(np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 2, 1), (0, 3, 2)]) + i)
    v = np.vstack(vs); f = np.vstack(fs)
    for k in range(len(vs)):      # turn each point so that it faces outwards
        g = f[k * 6:(k + 1) * 6]
        if volume(v, g) < 0: f[k * 6:(k + 1) * 6] = g[:, ::-1]
    return v, f

def step_low():
    """Light mesh of all four as ONE shut ring (thinned together, so nothing shows where two quarters meet): the 5 mm fields in their plain form set side by side round the drum,
    shut 1 cm inside it, thinned by Blender with more left on faces, hands and feet, the crowns' rays as built triangles. uv per quarter: what faces outwards flat as on the unrolled drum, Blender's pieces on the steep sides.
    cache/victory_lowq.npz: v (monument axes), f, uv (per corner, each quarter fills the whole square), seen, quarter (per triangle)."""
    import bpy, bmesh, types
    bpy.ops.wm.read_factory_settings(use_empty=True); n = K.N // 2; P = K.PAD // 2; h = 2 * K.H; W = K.W; made = {}; rays = []
    for k in range(4):
        if first(k) == k: f, r = K.form(K.Body(SRC / 'victory_body.npz', 2), plain=True, log=lambda *a: None, k=k); made[k] = (f.d[P:P + n].copy(), r); lo = f.lo
        rays += [np.r_[a + V(k * W, 0, 0), b + V(k * W, 0, 0), w, t] for a, b, w, t in made[first(k)][1]]
    d = np.concatenate([made[first(k)][0] for k in range(4)]); d = np.concatenate([d[-P:], d, d[:P]]); x0 = -W / 2; glo = V(x0 - P * h, lo[1], lo[2]); v, q = quads(types.SimpleNamespace(d=d, h=h, lo=glo)); del made
    c = v[q].mean(1)[:, 0]; v, q = used(v, q[(c >= x0) & (c < x0 + 4 * W)])      # each quad once; then the two ends of the strip are sewn: points past the end are the first points again
    a = np.flatnonzero(v[:, 0] > x0 + 4 * W - 1.5 * h); b = np.flatnonzero(v[:, 0] < x0 + 1.5 * h); dd = np.linalg.norm((v[a] - [4 * W, 0, 0]).astype('f4')[:, None] - v[b].astype('f4')[None], axis=-1); m = dd.min(1) < 1e-4; idx = np.arange(len(v)); idx[a[m]] = b[dd.argmin(1)[m]]; v, q = used(v, idx[q]); log('ring sewn:', int(m.sum()), 'points joined')
    v, q = main(v, q, '5 mm ring'); xr = (v[:, 0] - x0) % W + x0      # way from her own middle line
    me = bpy.data.meshes.new('v'); me.from_pydata(v.tolist(), [], q.tolist()); ob = bpy.data.objects.new('v', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    # faces and hands get their own share of the triangles: first everything else is thinned while they stand still, then they alone (a vertex group at weight 1, inverted, keeps points as they are; weights between did nothing)
    zone = lambda ax, p: ((p[:, 2] > 1.93) & (ax < .2) & (p[:, 1] < -.02)) | ((ax > .40) & (ax < .60) & (p[:, 2] > .98) & (p[:, 2] < 1.27) & (p[:, 1] < -.03)) | ((ax < .56) & (p[:, 2] < .50) & (p[:, 1] < -.012))      # faces, hands, and the hem with the feet
    ax = np.abs(xr); fine_ = zone(ax, v); nf = int(fine_[q].all(1).sum()) * 2; total = 4 * LOW - 6 * len(rays)
    def co(): a = np.empty(len(ob.data.vertices) * 3, 'f4'); ob.data.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
    def thin(still, ratio):
        g = ob.vertex_groups.new(name='w'); g.add(np.flatnonzero(still).tolist(), 1., 'REPLACE'); md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio; md.use_collapse_triangulate = True; md.vertex_group = 'w'; md.invert_vertex_group = True; bpy.ops.object.modifier_apply(modifier='d'); ob.vertex_groups.clear()
    thin(fine_, (total - KEEP + nf) / (2. * len(q))); c_ = co(); xr = (c_[:, 0] - x0) % W + x0; ax = np.abs(xr); now = len(ob.data.polygons)
    fine_ = zone(ax, c_); thin(~fine_, total / now); log('thinned in two goes:', 2 * len(q), '->', now, '->', len(ob.data.polygons), '(faces and hands had', nf, ')')
    me = ob.data; v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); assert all(len(p.vertices) == 3 for p in me.polygons); t = np.empty(len(me.polygons) * 3, 'i4'); me.polygons.foreach_get('vertices', t); t = t.reshape(-1, 3); bpy.data.objects.remove(ob)
    i = np.clip(np.round((v - glo) / h).astype(int), 1, np.array(d.shape) - 2); g = np.stack([d[i[:, 0] + (a == 0), i[:, 1] + (a == 1), i[:, 2] + (a == 2)] - d[i[:, 0] - (a == 0), i[:, 1] - (a == 1), i[:, 2] - (a == 2)] for a in range(3)], 1).astype(float); del d
    ang = v[:, 0] / K.R0; g = np.column_stack([g[:, 0] * np.cos(ang) - g[:, 1] * np.sin(ang), g[:, 0] * np.sin(ang) + g[:, 1] * np.cos(ang), g[:, 2]]); vn = g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)      # normals of the field itself, in monument axes (K.world: x runs round the drum, y inwards)
    rv, rf = ray_mesh(rays); nb = len(v); t = np.vstack([t, rf + len(v)]); v = np.vstack([v, rv]); T = v[t]; T[:, :, 0] += 4 * W * np.round((T[:, :1, 0] - T[:, :, 0]) / (4 * W))      # each triangle's own points, unbroken where the ring closes
    c = T.mean(1); quarter = np.floor((c[:, 0] - x0) / W).astype(int) % 4; T[:, :, 0] -= (np.floor((c[:, 0] - x0) / W) * W)[:, None]; c = T.mean(1); ac = np.abs(c[:, 0])      # ... and in her own frame
    log('light ring', len(t), 'triangles, shut', shut(t), 'volume', round(volume(v, t), 4), 'heads', int(((c[:, 2] > 1.93) & (ac < .2) & (c[:, 1] < -.03)).sum()), 'hands', int(((ac > .40) & (ac < .6) & (c[:, 2] > .98) & (c[:, 2] < 1.25) & (c[:, 1] < -.03)).sum()), 'per quarter', np.bincount(quarter, minlength=4).tolist()); assert shut(t) and volume(v, t) > 0
    seen = (c[:, 1] < .006) & (c[:, 2] > -.004); w = K.world(v); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); uv = np.full((len(t), 3, 2), .0015, 'f4')      # back and underside share one corner of the sheet
    for k in range(4):
        fk = np.flatnonzero(quarter == k); tk = t[fk]; sk = seen[fk]      # her triangles
        me = bpy.data.meshes.new('low'); me.from_pydata(w.tolist(), [], tk.tolist()); ob = bpy.data.objects.new('low', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True); me.uv_layers.new(name='UVMap')
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bm = bmesh.from_edit_mesh(me); bm.faces.ensure_lookup_table()
        for i in np.flatnonzero(sk): bm.faces[i].select_set(True)
        bmesh.update_edit_mesh(me); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0., area_weight=0., correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        # what faces outwards is laid out flat as it is on the unrolled drum (x, z): large calm pieces, one per sheet of surface; Blender's pieces stay only on the steep sides
        front = sk & (-fn[fk][:, 1] > .47 * np.linalg.norm(fn[fk], axis=1)); lab = np.arange(len(v)); tf = tk[front]
        for _ in range(400):
            m_ = lab[tf].min(1); new = lab.copy(); np.minimum.at(new, tf.ravel(), np.repeat(m_, 3)); new = new[new]
            if (new == lab).all(): break
            lab = new
        u = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 3, 2); _, comp = np.unique(lab[tf[:, 0]], return_inverse=True)
        u[front] = T[fk][front][:, :, [0, 2]] + np.stack([3. * comp + 5., 0 * comp], 1)[:, None, :]; me.uv_layers['UVMap'].data.foreach_set('uv', u.ravel())
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
        me.uv_layers['UVMap'].data.foreach_get('uv', u.reshape(-1)); u[~sk] = .0015; uv[fk] = u; bpy.data.objects.remove(ob)
        a3 = np.linalg.norm(np.cross(w[tk[:, 1]] - w[tk[:, 0]], w[tk[:, 2]] - w[tk[:, 0]]), axis=1) / 2; e1, e2 = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; a2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
        mm = np.sqrt(a3[sk] / np.maximum(a2[sk], 1e-12)) / PX * 1000; log('  uv', k, ': flat pieces', int(comp.max()) + 1, 'with', int(front.sum()), 'faces, steep', int((sk & ~front).sum()), '; sheet filled', round(float(a2[sk].sum()), 2), 'mm per pixel: median', round(float(np.median(mm)), 2), '5 % worst', round(float(np.percentile(mm, 95)), 2))
        assert u.min() >= 0 and u.max() <= 1 and a2[sk].sum() > .35
    wn = np.cross(w[t[:, 1]] - w[t[:, 0]], w[t[:, 2]] - w[t[:, 0]]); wn /= np.linalg.norm(wn, axis=1, keepdims=True) + 1e-12; cn = np.repeat(wn[:, None], 3, 1); own = t < nb; cn[own] = vn[t[own]]
    cn = np.where(((cn * wn[:, None]).sum(-1) > .26)[..., None], cn, wn[:, None]); log('corner normals from the field; flat ones (over 75 degrees off, and the rays)', round(float(((cn * wn[:, None]).sum(-1) > .9999).mean()), 3))      # a field normal that leans away from its triangle would shade it black
    np.savez_compressed(CACHE / 'victory_lowq.npz', n=cn.astype('f4'), v=w.astype('f4'), f=t.astype('i4'), uv=uv, seen=seen, quarter=quarter.astype('i1')); log('wrote cache/victory_lowq.npz')

def fill(c, w):
    """Spread the picture into the empty pixels between islands (weight 0)."""
    here = c / np.maximum(w, 1e-6)
    if len(c) <= 4: return here
    half = lambda x: x.reshape(len(x) // 2, 2, -1, 2, x.shape[-1]).sum((1, 3)); up = fill(half(c), half(w)).repeat(2, 0).repeat(2, 1); return np.where(w > 0, here, up)
def save_tex(name, a, q):
    import OpenImageIO as oiio, shutil
    b = np.ascontiguousarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); TEX.mkdir(exist_ok=True); p = TEX / f'{name}.webp'; spec = oiio.ImageSpec(b.shape[1], b.shape[0], 3, 'uint8'); spec.attribute('Compression', f'webp:{q}'); o = oiio.ImageOutput.create(str(p))
    assert o and o.open(str(p), spec), oiio.geterror(); o.write_image(b); o.close(); TEX == CACHE or shutil.copy(p, CACHE / p.name); log(' ', p.name, b.shape[:2], round(p.stat().st_size / 1e6, 2), 'MB (copy in cache/: sheets.step_tex empties tex/)'); return p.stat().st_size

PX = 1024      # one figure's part of the sheet; the sheet is 2 x 2 of them
QUALITY = dict(c=50, n=58, orm=55)      # WebP quality of colour, normals and occlusion with roughness
PASSES = dict(n=('NORMAL', 16), ao=('AO', 48), cav=('AO', 48), c=('EMIT', 32), r=('EMIT', 8)); REACH = dict(ao=.30, cav=.035)      # what is baked and with how many samples
def step_bake(which=('n', 'ao', 'cav')):
    """Pictures from each fine quarter onto her part of the light ring (with the ring's own smooth normals, so nothing shows at the joins), the four set on one sheet, raw into cache/victory_bake_*.npy; and cache/victory_low.npz
    (v, f, uv and n per corner, sharp). n = normals with the stone's own grain, ao = occlusion, cav = occlusion within 3.5 cm (edges of feathers, scales and folds, where the soot sits), c = colour and r = roughness of the column's limestone (stone.COLUMN, read only), with the real column round her for dirt and shade."""
    import bpy, stone
    FOOT = stone.FOOT
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; L = np.load(CACHE / 'victory_lowq.npz'); Z = np.load(CACHE / 'victory_fine.npz'); N = Z['n']; v0 = np.r_[0, np.cumsum(N[:, 0])]; q0 = np.r_[0, np.cumsum(N[:, 1])]
    def obj(name, v, f): me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); w = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index', np.asarray(f, 'i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, w, dtype='i4')); me.polygons.foreach_set('loop_total', np.full(len(f), w, 'i4')); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); o.location.z = FOOT; s.collection.objects.link(o); return o
    cn = L['n']      # corner normals from the fine field (step_low)
    img = bpy.data.images.new('bake', PX, PX, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    target = bpy.data.materials.new('low'); target.use_nodes = True; t = target.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; target.node_tree.nodes.active = t; plain = bpy.data.materials.new('src')
    cells, noise = stone.cells, stone.noise; stone.cells = lambda v, s, *a, **k: (1., cells(v, s, *a, **k)[1]) if s == 21. else cells(v, s, *a, **k); stone.noise = lambda v, s, *a, **k: 0. if k.get('off') in (51., 57., 61., 175.) else noise(v, s, *a, **k)      # no weather pits 1 to 4 cm wide: on arms and faces they read as holes (246 has none), and only a breath of the brown veins
    dict(zip(stone.COLUMN.__code__.co_freevars, (c.cell_contents for c in stone.COLUMN.__closure__)))['courses']['s'] = 0.      # and no block joint across the figures
    src = {w: plain if w in REACH else stone.tree('victory', stone.COLUMN, dict(n='normal', c='colour', r='rough')[w]) for w in which}
    A = np.load(SRC / 'arch.npz')      # the real mouldings round her (col_drums, the drum itself with ledge and fillet, is baked along with her: what lies between two of her edges must come out as drum)
    drum = None
    for k in A.files:
        if k.endswith('|v') and k.split('|')[1].startswith('col_'): q = A[k[:-1] + 'f']; me = bpy.data.meshes.new(k); me.from_pydata(A[k].astype(float).tolist(), [], [tuple(int(i) for i in x if i >= 0) for x in q]); o = bpy.data.objects.new(k, me); o.location.z = FOOT; s.collection.objects.link(o); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(35)); drum = o if k.split('|')[1] == 'col_drums' else drum; log('column', k, np.round([A[k][:, 2].min(), A[k][:, 2].max()], 2).tolist())
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.use_denoising = False; b = r.bake; b.margin = 0; b.use_clear = False; b.normal_space = 'TANGENT'; b.cage_extrusion = .025; b.max_ray_distance = .07; b.use_selected_to_active = True
    w_ = bpy.data.worlds.new('w'); s.world = w_; w_.light_settings.distance = .30
    sheet = {w: np.zeros((2 * PX, 2 * PX, 3), 'f4') for w in which}; uv = L['uv'].copy()
    for k in range(4):
        fk = np.flatnonzero(L['quarter'] == k); y0, x0 = (1 - k // 2) * PX, (k % 2) * PX
        fine = obj('fine', Z['v'][v0[k]:v0[k + 1]], Z['q'][q0[k]:q0[k + 1]] - v0[k]); low = obj('low', L['v'], L['f'][fk]); low.data.uv_layers.new(name='UVMap').data.foreach_set('uv', L['uv'][fk].ravel()); low.data.normals_split_custom_set(cn[fk].reshape(-1, 3).tolist())
        low.data.materials.append(target); bpy.ops.object.select_all(action='DESELECT')
        for o in (fine, drum, low): o.select_set(True)
        bpy.context.view_layer.objects.active = low
        for what in which:
            kind, samples = PASSES[what]; w_.light_settings.distance = REACH.get(what, .30)
            for o in (fine, drum): o.data.materials.clear(); o.data.materials.append(src[what])
            img.pixels.foreach_set(np.full(PX * PX * 4, -1., 'f4')); s.cycles.samples = samples; bpy.ops.object.bake(type=kind); a = np.empty(PX * PX * 4, 'f4'); img.pixels.foreach_get(a); a = a.reshape(PX, PX, 4)[::-1, :, :3]; w = (a.min(-1) >= -.5)[..., None].astype('f4')
            sheet[what][y0:y0 + PX, x0:x0 + PX] = fill(a * w, w); log('baked', k, what, 'covered', round(float(w.mean()), 2), 'mean', a[w[..., 0] > 0].mean(0).round(3))
        for o in (fine, low): me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        uv[fk] = L['uv'][fk] * .5 + [(k % 2) * .5, (k // 2) * .5]      # each figure has her own quarter of the sheet
    for w in sheet: np.save(CACHE / f'victory_bake_{w}.npy', sheet[w].astype('f2'))      # raw, so the pictures' quality can be tried without baking again
    assert all(sheet[w].std() > .003 for w in sheet), 'an empty bake'
    np.savez_compressed(CACHE / 'victory_low.npz', v=L['v'], f=L['f'], uv=uv.astype('f4'), n=cn, sharp=SHARP); log('wrote cache/victory_low.npz:', len(L['f']), 'triangles')

def step_pics():
    """The raw bakes as three pictures: tex/victory.webp (colour), victory_n.webp, victory_orm.webp (occlusion, roughness, nothing; half size). No bake needed to try another QUALITY."""
    n, ao, cav, c, r = (np.load(CACHE / f'victory_bake_{w}.npy').astype('f4') for w in PASSES); half = lambda a: a.reshape(len(a) // 2, 2, -1, 2, 3).mean((1, 3)); g = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
    bad = (n[..., 2] < .56) | (np.linalg.norm(n * 2 - 1, axis=-1) < .5)      # a normal that points into the stone: the ray met the back of a neighbouring fold. Left in, it shows as a black speck
    for _ in range(2): q = np.pad(bad, 1); bad = q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
    w = (~bad)[..., None].astype('f4'); n, ao, cav, c, r = (fill(x * w, w) for x in (n, ao, cav, c, r)); m = n * 2 - 1; n = m / np.maximum(np.linalg.norm(m, axis=-1, keepdims=True), 1e-6) / 2 + .5; log('specks filled from their neighbours', round(float(bad.mean()), 3), 'occlusion below .05 left', round(float((ao[..., 0] < .05).mean()), 3))
    rng = np.random.default_rng(4); N = len(c); cloud = sum(np.kron(rng.random((N // s, N // s)), np.ones((s, s))) * k for s, k in ((4, .3), (16, .4), (64, .3))).astype('f4')      # patchy
    dirt = np.clip((.74 - cav[..., :1]) / .45, 0, 1) * np.clip(.35 + 1.1 * cloud[..., None], 0, 1); c = c * (1 - dirt * np.array([.17, .18, .20], 'f4'))      # soot that stays in the folds and under the edges (246)
    a, o = half(r)[..., 1], half(ao)[..., 0]; size = save_tex('victory', g(c), QUALITY['c']) + save_tex('victory_n', n, QUALITY['n']) + save_tex('victory_orm', np.stack([o, a, 0 * a], -1), QUALITY['orm']); log('mean colour', c.mean((0, 1)).round(3).tolist(), 'pictures', round(size / 1e6, 2), 'MB')

SHARP = 50      # smooth angle of the light mesh, as sheets.step_uv has it
STEPS = dict(body=step_body, form=lambda: log('(the shapes are made inside mesh and low)'), mesh=step_mesh, low=step_low, bake=step_bake, colour=lambda: step_bake(('c', 'r')), pics=step_pics)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for x in a:
        if x.startswith('out='): CACHE = TEX = SRC / x[4:]; CACHE.mkdir(exist_ok=True)
    for s in [x for x in a if '=' not in x] or list(STEPS): log('step', s); STEPS[s]()
    log('done')
