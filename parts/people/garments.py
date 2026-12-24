# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Garments: cut from the rest-pose body as a shell, pulled taut and widened into real garment shapes
(tubes for legs and sleeves, a straight drop below the chest), then given their own even mesh (quad remesh,
about 9 mm edges: the body's topology and the slivers of the cuts made cloth crumple), skinned from the nearest
body point and simulated while the body moves from the rest pose into its pose."""
import bmesh, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import body as B

R = {n: i for i, n in enumerate(B.REGIONS)}
LEG = [R['thigh'], R['shin']]
TORSO = [R['torso']]
RINGS = {'trousers': ['waist'], 'top': ['hem', 'neck', 'sleeveL', 'sleeveR']}
DIST = 0.003      # the cloth keeps this far from a collider's skin


def rest_bvh(body):
    """BVH of the body in the rest pose, for 'stay outside the body' tests and for copying weights."""
    return BVHTree.FromPolygons([p.co.copy() for p in body.data.vertices], [tuple(p.vertices) for p in body.data.polygons])


def _arm_axis(J, s):
    a = np.array(J['upper_arm.' + s]); b = np.array(J['hand.' + s]); L = np.linalg.norm(b - a); return a, (b - a) / L, L


def planes(J, g):
    """The cuts that bound a garment, in RINGS order: (point, normal); the side the normal points to is removed."""
    H = J['H'][2]; crotch = J['crotch'][2]
    if g['kind'] == 'trousers': return [((0, 0, g['waist'] * H), (0, -0.12, 1))]            # waistband a little lower in front
    out = [((0, 0, max(g['hem'] * H, crotch + 0.005)), (0, 0, -1))]
    nb = np.array(J['neck'])       # neckline: a tilted plane round the base of the neck; scoop 0.1 lowers the front about 1.5 cm
    drop = g.get('neck_drop', 0.0)
    if 'neck_w' in g:              # or by its width: drop the plane until the body there is that wide
        hw = J['neck_hw']; ok = hw[:, 1] >= g['neck_w'] / 2 - g.get('neck_ease', g['ease']); drop = float(hw[ok][0, 0]) if ok.any() else float(hw[-1, 0])
    out.append(((0, nb[1], nb[2] - 0.012 - drop), (0, -0.42 - g.get('neck_scoop', 0), 1)))
    for s in 'LR':
        a, ax, L = _arm_axis(J, s); out.append((a + ax * g['sleeve'] * L, ax))
    return out


def cut(body, J, g):
    """Copy the body faces a garment covers into a new object and trim it with its planes."""
    v = B.co(body); reg, side, faces = B.face_info(body); H = J['H'][2]
    cen = np.array([v[list(f)].mean(0) for f in faces]); crotch = J['crotch'][2]
    if g['kind'] == 'trousers':
        keep = np.isin(reg, LEG) | (np.isin(reg, TORSO) & (cen[:, 2] < g['waist'] * H + 0.04))
    else:
        keep = np.isin(reg, TORSO) | (np.isin(reg, LEG) & (cen[:, 2] > max(g['hem'] * H, crotch) - 0.04)) | (reg == R['head'])
        for s in 'LR':
            a, ax, L = _arm_axis(J, s)
            keep |= (reg == R['arm']) & (side == (s == 'L')) & ((cen - a) @ ax < g['sleeve'] * L + 0.04)
    bm = bmesh.new(); bm.from_mesh(body.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep[f.index]], context='FACES')
    for name, (pt, no) in zip(RINGS[g['kind']], planes(J, g)):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        if name.startswith('sleeve'):      # a sleeve's plane is slanted and would slice the body below the shoulder: it cuts its own arm only
            sg = 1 if name.endswith('L') else -1; x0 = abs(J['upper_arm.L'][0]) - 0.035
            fs = [f for f in bm.faces if f.calc_center_median().x * sg > x0]; geom = list({x for f in fs for x in (*f.verts, *f.edges, f)})
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=pt, plane_no=Vector(no).normalized(), clear_outer=True, dist=1e-5)
    _keep_biggest(bm)
    me = bpy.data.meshes.new(g['name']); bm.to_mesh(me); bm.free()
    for a in [a for a in me.attributes if a.name in ('region', 'side')]: me.attributes.remove(a)
    ob = bpy.data.objects.new(g['name'], me); bpy.context.scene.collection.objects.link(ob)
    return ob


def _keep_biggest(bm):
    seen = set(); best = []
    for f in bm.faces:
        if f in seen: continue
        comp = [f]; seen.add(f); i = 0
        while i < len(comp):
            for e in comp[i].edges:
                for n in e.link_faces:
                    if n not in seen: seen.add(n); comp.append(n)
            i += 1
        if len(comp) > len(best): best = comp
    keep = set(best)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in keep], context='FACES')


def _smooth(v, E, mask, k=0.5):
    acc = np.zeros_like(v); cnt = np.zeros(len(v))
    for a, b in ((0, 1), (1, 0)): np.add.at(acc, E[:, a], v[E[:, b]]); np.add.at(cnt, E[:, a], 1)
    out = v.copy(); m = mask & (cnt > 0); out[m] = (1 - k) * v[m] + k * acc[m] / cnt[m, None]; return out


def _outside(v, bvh, ease):
    """Push points that are closer than `ease` (one number or one per point) to the body out to that distance."""
    es = np.broadcast_to(ease, len(v))
    for i, p in enumerate(v):
        loc, no, _, d = bvh.find_nearest(Vector(p))
        if (Vector(p) - loc).dot(no) < es[i]: v[i] = np.array(loc + no * es[i])
    return v


def shape(ob, J, g, bvh):
    """Rest shape of the garment: taut wrap at `ease` from the body, then tubes and drop. Works on the coarse shell."""
    me = ob.data; v = B.co(ob); H = J['H'][2]
    E = np.array([tuple(e.vertices) for e in me.edges])
    bm = bmesh.new(); bm.from_mesh(me); border = np.array([vt.is_boundary for vt in bm.verts]); bm.free()
    ease = g['ease']
    if 'neck_ease' in g:           # the neckline rests on the shoulders: little ease there, full ease from 9 cm away
        pt, no = planes(J, g)[1]; no = np.array(no) / np.linalg.norm(no); t = np.clip(abs((v - np.array(pt)) @ no) / 0.09, 0, 1)
        ease = g['neck_ease'] + (g['ease'] - g['neck_ease']) * t * t * (3 - 2 * t)
    v = _outside(v, bvh, ease)
    for _ in range(g.get('taut', 12)):
        s = _smooth(v, E, np.ones(len(v), bool), 0.6)
        s[border] = 0.5 * (s[border] + v[border])
        v = _outside(s, bvh, ease)
    crotch = J['crotch'][2]
    if g['kind'] == 'trousers':
        for s, sg in (('L', 1), ('R', -1)):
            hip, knee, ank = (np.array(J[n + '.' + s]) for n in ('thigh', 'shin', 'foot'))
            m = (v[:, 0] * sg > 0) & (v[:, 2] < crotch + 0.06)
            z = v[m, 2]
            cx = np.interp(z, [ank[2], knee[2], hip[2]], [ank[0], knee[0], hip[0] + sg * 0.01]); cy = np.interp(z, [ank[2], knee[2], hip[2]], [ank[1], knee[1], hip[1]])
            d = v[m, :2] - np.c_[cx, cy]; r = np.linalg.norm(d, axis=1)
            rt = np.interp(z / H, *zip(*g['leg']))            # target radius by height (fraction of H)
            w = np.clip((crotch + 0.06 - z) / 0.10, 0, 1); w = w * w * (3 - 2 * w)   # fade the tube out into the seat
            rn = np.maximum(r, rt * w + r * (1 - w))
            p = np.c_[cx, cy] + d / r[:, None] * rn[:, None]
            p[:, 0] = sg * np.maximum(sg * p[:, 0], 0.004)   # the two legs never cross the middle
            v[m, :2] = p
    else:
        for s, sg in (('L', 1), ('R', -1)):       # sleeves: tubes round the arm axis
            a, ax, L = _arm_axis(J, s); el = np.array(J['forearm.' + s]); wr = np.array(J['hand.' + s])
            t = (v - a) @ ax
            m = (v[:, 0] * sg > abs(a[0]) - 0.02) & (t > 0.0)
            if not m.any(): continue
            tt = t[m]; c = np.where((tt < (el - a) @ ax)[:, None], a + np.outer(tt, (el - a) / ((el - a) @ ax)), el + np.outer(tt - (el - a) @ ax, (wr - el) / ((wr - el) @ ax)))
            d = v[m] - c; d -= np.outer(d @ ax, ax); r = np.linalg.norm(d, axis=1)
            rt = np.interp(tt / L, *zip(*g['arm']))
            w = np.clip(tt / (0.22 * L), 0, 1); w = w * w * (3 - 2 * w)
            rn = np.maximum(r, rt * w + r * (1 - w))
            v[m] = v[m] + d / r[:, None] * (rn - r)[:, None]
        drape = g.get('drape', 0)      # body: a straight drop below the widest part instead of following the waist
        if drape:
            top = g.get('drape_from', 0.74) * H; lim = abs(J['upper_arm.L'][0]) + 0.02
            tm = (v[:, 2] < top) & (abs(v[:, 0]) < lim)
            yc = J['spine2'][1]
            th = np.arctan2(v[:, 1] - yc, v[:, 0]); r = np.hypot(v[:, 0], v[:, 1] - yc)
            nb, nz = 40, int((top - v[:, 2].min()) / 0.02) + 2
            ib = ((th + np.pi) / (2 * np.pi) * nb).astype(int) % nb; iz = np.clip(((top - v[:, 2]) / 0.02).astype(int), 0, nz - 1)
            G = np.zeros((nz, nb)); band = (v[:, 2] < top + 0.03) & (abs(v[:, 0]) < lim)
            np.maximum.at(G, (iz[band], ib[band]), r[band])
            for k in range(1, nz): G[k] = np.maximum(G[k], G[k - 1] * g.get('taper', 1.0))     # running maximum downwards
            G = (np.roll(G, 1, 1) + 2 * G + np.roll(G, -1, 1)) / 4
            rn = np.maximum(r, G[iz, ib] * drape + r * (1 - drape)); k = np.where(tm, rn / np.maximum(r, 1e-6), 1)
            v[:, 0] *= k; v[:, 1] = yc + (v[:, 1] - yc) * k
    for _ in range(3): v = _smooth(v, E, ~border, 0.5)
    v = _outside(v, bvh, ease * 0.8)
    B.set_co(ob, v)
    return ease


def open_front(ob, J, gap):
    """Cut the front open: a strip from `gap[0]` (top) to `gap[1]` (bottom) metres each side of the middle is removed,
    so the jacket cannot close and hangs open. No cloth is pushed sideways."""
    bm = bmesh.new(); bm.from_mesh(ob.data); ymid = J['spine2'][1]
    z1 = max(v.co.z for v in bm.verts); z0 = min(v.co.z for v in bm.verts); slope = (gap[1] - gap[0]) / (z1 - z0)
    for sg in (1, -1):
        front = [f for f in bm.faces if f.calc_center_median().y < ymid and f.calc_center_median().x * sg > -0.001]
        geom = list({x for f in front for x in (*f.verts, *f.edges, f)})
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(sg * gap[0], 0, z1), plane_no=Vector((sg, 0, slope)).normalized(), clear_inner=True, dist=1e-5)
    _keep_biggest(bm); bm.to_mesh(ob.data); bm.free()


def lengthen(ob, loops_dir, length, steps=2):
    """Extrude open edge loops: loops_dir(centre) -> direction or None."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for loop in _border_loops(bm):
        c = sum((vt.co for vt in loop), Vector()) / len(loop); d = loops_dir(c)
        if d is None: continue
        d = Vector(d).normalized(); edges = [e for e in bm.edges if e.is_boundary and e.verts[0] in loop and e.verts[1] in loop]
        for k in range(steps):
            r = bmesh.ops.extrude_edge_only(bm, edges=edges)
            nv = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]; edges = [x for x in r['geom'] if isinstance(x, bmesh.types.BMEdge)]
            for vt in nv: vt.co += d * (length / steps)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()


def _border_loops(bm):
    seen = set(); loops = []
    for e in bm.edges:
        if not e.is_boundary or e in seen: continue
        loop = set(); stack = [e]
        while stack:
            x = stack.pop()
            if x in seen: continue
            seen.add(x); loop.update(x.verts)
            for vt in x.verts: stack += [n for n in vt.link_edges if n.is_boundary and n not in seen]
        loops.append(loop)
    return loops


def _loops_of(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); n = len(_border_loops(bm)); bm.free(); return n


def remesh(ob, edge):
    """The garment's own even quad mesh with edges of about `edge`, open edges kept (checked; a few seeds are tried)."""
    for o in bpy.context.view_layer.objects: o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob
    nb = _loops_of(ob); src = ob.data.copy(); area = sum(p.area for p in ob.data.polygons)
    for seed in range(12):
        bpy.ops.object.quadriflow_remesh(mode='FACES', target_faces=int(area / edge ** 2), seed=seed, use_preserve_boundary=True, use_mesh_symmetry=False, use_preserve_sharp=False, smooth_normals=False)
        if _loops_of(ob) == nb and len(ob.data.polygons) > 0.25 * area / edge ** 2: break
        print('remesh retry', ob.name, 'seed', seed, 'loops', _loops_of(ob), 'of', nb, 'faces', len(ob.data.polygons), 'target', int(area / edge ** 2))
        old = ob.data; ob.data = src.copy(); bpy.data.meshes.remove(old)
    else: raise RuntimeError(f'{ob.name}: remesh kept losing an open edge ({nb} loops)')
    bpy.data.meshes.remove(src)
    for p in ob.data.polygons: p.use_smooth = True


def edge_stats(ob, limit):
    """Share of edges shorter than `limit`, and the median edge."""
    v = B.co(ob); E = np.array([tuple(e.vertices) for e in ob.data.edges]); L = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1)
    return float((L < limit).mean()), float(np.median(L))


def _panel(v, J, g):
    """Per vertex: panel number and two SIGNED distances (m) to the seams between panels, from rest positions alone.
    Signed, because a distance that is zero on the seam cannot be interpolated across a 9 mm mesh (the seam came out lumpy):
    the material takes the absolute value per pixel. Trousers: a = side seams and inseams, b = centre seam.
    Tops: a = side, shoulder and sleeve seams, b = armhole seams."""
    if g['kind'] == 'trousers':
        hip, knee, ank = (np.array(J[n + '.L']) for n in ('thigh', 'shin', 'foot'))
        yc = np.interp(v[:, 2], [ank[2], knee[2], hip[2]], [ank[1], knee[1], hip[1]])
        b = np.where(v[:, 2] > J['crotch'][2] - 0.02, v[:, 0], np.sign(v[:, 0]) * 0.5)
        return (v[:, 0] > 0) * 2 + (v[:, 1] < yc), v[:, 1] - yc, b
    yc = np.full(len(v), J['spine2'][1]); lab = np.where(v[:, 1] < yc, (v[:, 0] > 0).astype(int), 2); a_ = v[:, 1] - yc; b = np.full(len(v), -0.3)
    for i, (s, sg) in enumerate((('L', 1), ('R', -1))):
        a, ax, L = _arm_axis(J, s); t = (v - a) @ ax; side = v[:, 0] * sg > 0
        d = v - a - np.outer(t, ax); rad = np.linalg.norm(d, axis=1)
        # both fields are continuous (no jumps): a jump between a negative and a positive value drew a false, zigzag seam
        w = np.clip((t / L + 0.02) / 0.12, 0, 1); w = w * w * (3 - 2 * w)              # torso -> sleeve: the seam's reference line moves from the body's side to the arm's axis
        ya = a[1] + t * ax[1]; a_ = np.where(side, v[:, 1] - (yc * (1 - w) + ya * w), a_)
        near = np.clip((0.16 - rad) / 0.06, 0, 1); near = near * near * (3 - 2 * near)  # armhole: only round the arm itself
        b = np.where(side, -0.3 * (1 - near) + (t - 0.05 * L) * near, b)
        m = side & (t > 0.05 * L) & (rad < 0.13); lab = np.where(m, 3 + 2 * i + (v[:, 1] < ya), lab)
    return lab, a_, b


def finish(ob, body, arm, J, g, bvh):
    """After remeshing: weights from the nearest body point, pinned rings from the cut planes, panel seams and UVs, cloth."""
    me = ob.data; v = B.co(ob)
    for grp in body.vertex_groups: ob.vertex_groups.new(name=grp.name)       # same order as the body's
    bf = [tuple(p.vertices) for p in body.data.polygons]; bv = B.co(body)
    for i, p in enumerate(v):
        loc, _, fi, _ = bvh.find_nearest(Vector(p)); w = {}
        ws = [1 / (np.linalg.norm(bv[j] - np.array(loc)) + 1e-4) for j in bf[fi]]
        for j, wj in zip(bf[fi], ws):
            for e in body.data.vertices[j].groups: w[e.group] = w.get(e.group, 0) + e.weight * wj
        tot = sum(w.values())
        for gi, x in w.items(): ob.vertex_groups[gi].add([i], x / tot, 'REPLACE')
    bm = bmesh.new(); bm.from_mesh(me); border = np.array([x.is_boundary for x in bm.verts]); bm.free()
    pin = ob.vertex_groups.new(name='pin'); ring = np.zeros(len(v), 'i'); best = np.full(len(v), 0.03)
    for k, (pt, no) in enumerate(planes(J, g)):      # an open-edge vertex belongs to the nearest cut within 3 cm (shaping moved it off the plane a little)
        no = np.array(no) / np.linalg.norm(no); d = abs((v - np.array(pt)) @ no)
        if RINGS[g['kind']][k].startswith('sleeve'): d = np.where(np.linalg.norm(v - np.array(pt), axis=1) < 0.15, d, 1.0)
        near = border & (d < best); ring[near] = k + 1; best[near] = d[near]
    for name, w in g.get('pin', {}).items():       # {'neck': 1.0, ...}: which open edges are held by the body
        idx = [int(i) for i in np.flatnonzero(ring == RINGS[g['kind']].index(name) + 1)]
        assert idx, f"{ob.name}: no vertices found on the '{name}' edge"
        pin.add(idx, w, 'REPLACE')
        if name == 'neck':     # a collar rests on the shoulders: it follows the chest, not the neck and head when they bend
            for grp in ob.vertex_groups:
                if grp.name != 'pin': grp.remove(idx)
            ob.vertex_groups['spine_03'].add(idx, 1.0, 'REPLACE')
    me.attributes.new('ring', 'INT', 'POINT').data.foreach_set('value', ring)
    lab, sa, sb = _panel(v, J, g)
    for n, arr in (('seam_a', sa), ('seam_b', sb)): me.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', arr.astype('f'))
    # UV panels: a seam runs between faces of different panels (edges whose two ends differ would only be rungs across the seam, cutting nothing)
    cen = np.array([v[list(p.vertices)].mean(0) for p in me.polygons]); flab = _panel(cen, J, g)[0]; ef = {}
    for p in me.polygons:
        for key in p.edge_keys: ef.setdefault(key, []).append(p.index)
    for e in me.edges:
        fs = ef.get(e.key, []); e.use_seam = len(fs) == 2 and bool(flab[fs[0]] != flab[fs[1]])
    for o in bpy.context.view_layer.objects: o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.01); bpy.ops.object.mode_set(mode='OBJECT')
    me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(v, 'f').ravel())      # the designed shape
    ob.parent = arm; md = ob.modifiers.new('rig', 'ARMATURE'); md.object = arm
    if g.get('skinned'):       # an under-layer held all round (tucked in, under a jacket): it follows the body and only carries the layer above
        collider(ob, outer=0.003, friction=2); return
    stiff = ob.vertex_groups.new(name='stiff'); hd = _edge_distance(me, v)
    for i in np.flatnonzero(hd < 0.05): stiff.add([int(i)], float(1 - hd[i] / 0.05), 'REPLACE')
    c = ob.modifiers.new('cloth', 'CLOTH'); s = c.settings; k = g['cloth']
    s.quality = 10; s.mass = k['mass']; s.tension_stiffness = s.compression_stiffness = k['stiff']; s.shear_stiffness = k['stiff'] * 0.6
    s.bending_stiffness = k['bend']; s.tension_damping = s.compression_damping = s.shear_damping = 8; s.bending_damping = 0.6
    s.air_damping = 2; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.0
    s.vertex_group_bending = 'stiff'; s.bending_stiffness_max = k['bend'] * g.get('hem_stiff', 10)       # a hem is folded and sewn: it stays an even open curve
    cs = c.collision_settings; cs.use_collision = True; cs.distance_min = DIST; cs.collision_quality = 4; cs.friction = 4
    cs.use_self_collision = bool(g.get('self')); cs.self_distance_min = 0.003; cs.self_friction = 3


def _edge_distance(me, v, far=0.06):
    """Distance over the mesh from every vertex to the nearest open edge (up to `far`)."""
    import heapq
    E = np.array([tuple(e.vertices) for e in me.edges]); L = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); nb = [[] for _ in v]
    for (a, b), l in zip(E, L): nb[a].append((b, l)); nb[b].append((a, l))
    bm = bmesh.new(); bm.from_mesh(me); seeds = [x.index for x in bm.verts if x.is_boundary]; bm.free()
    d = np.full(len(v), 1.0); pq = [(0.0, i) for i in seeds]
    for _, i in pq: d[i] = 0
    heapq.heapify(pq)
    while pq:
        x, i = heapq.heappop(pq)
        if x > d[i] or x > far: continue
        for j, l in nb[i]:
            if x + l < d[j]: d[j] = x + l; heapq.heappush(pq, (x + l, j))
    return d


def collider(ob, outer=0.003, friction=3):
    ob.modifiers.get('collision') or ob.modifiers.new('collision', 'COLLISION')
    ob.collision.thickness_outer = outer; ob.collision.thickness_inner = 0.02; ob.collision.cloth_friction = friction; ob.collision.damping = 0.5


def collision_body(body, arm, J, relief=0.014):
    """The body the cloth collides with: a smoothed copy (no small lumps to snag on) that is thinner in the armpits,
    so sleeve and side panel have room when the arm comes down. Never rendered or exported."""
    ob = body.copy(); ob.data = body.data.copy(); ob.name = 'body_col'; bpy.context.scene.collection.objects.link(ob)
    v = B.co(ob); n = np.array([x.normal for x in ob.data.vertices]); E = np.array([tuple(e.vertices) for e in ob.data.edges])
    reg, _, faces = B.face_info(body); soft = np.zeros(len(v), bool)
    for r, f in zip(reg, faces):
        if r in (R['torso'], R['arm'], R['thigh']): soft[list(f)] = True
    for _ in range(4): v = _smooth(v, E, soft, 0.5)
    for s, sg in (('L', 1), ('R', -1)):
        pit = np.array(J['upper_arm.' + s]) + (-sg * 0.035, 0.0, -0.075)
        w = np.clip(1 - ((v - pit) ** 2).sum(1) / 0.11 ** 2, 0, 1) ** 2
        v -= n * (relief * w)[:, None]
    B.set_co(ob, v); ob.hide_render = True
    collider(ob, outer=0.0025)
    return ob


def collision_shoes(shoes, arm, J, frames):
    """Trousers are longer than the leg and start round the ankle, where the shoe is. The shoe the cloth collides with
    starts thin, inside the trouser leg, and grows to its size over `frames` = (first, last), pushing the hem out and up over itself."""
    ob = shoes.copy(); ob.data = shoes.data.copy(); ob.name = 'shoes_col'; bpy.context.scene.collection.objects.link(ob); ob.hide_render = True
    B.set_co(ob, B.co(ob) + np.array([x.normal for x in ob.data.vertices]) * 0.003)      # a little bigger, so a hem rests on the laces, not in them
    v = B.co(ob); ob.shape_key_add(name='Basis'); k = ob.shape_key_add(name='thin'); small = v.copy()
    for s, sg in (('L', 1), ('R', -1)):
        m = v[:, 0] * sg > 0; a = np.array(J['foot.' + s])[:2]; small[m, :2] = a + (v[m, :2] - a) * 0.3
    k.data.foreach_set('co', small.astype('f').ravel())
    k.value = 1.0; k.keyframe_insert('value', frame=frames[0]); k.value = 0.0; k.keyframe_insert('value', frame=frames[1])
    collider(ob)
    return ob


def tidy_edges(ob, J, g, bvh, passes=12):
    """Open edges as clean curves before the simulation: each one is laid on its cutting plane (lengthened hems on their
    own level plane), evened out along its length, and kept outside the body. Front edges are only evened out."""
    me = ob.data; v = B.co(ob); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    nbr = {}
    for e in bm.edges:
        if e.is_boundary:
            a, b = e.verts[0].index, e.verts[1].index; nbr.setdefault(a, []).append(b); nbr.setdefault(b, []).append(a)
    bm.free(); idx = np.array(sorted(nbr)); pl = planes(J, g)
    plane = {}                      # vertex -> (point, unit normal) it must lie on
    for i in idx:
        best = 0.03
        for k, (pt, no) in enumerate(pl):
            no = np.array(no) / np.linalg.norm(no); d = abs((v[i] - np.array(pt)) @ no)
            if RINGS[g['kind']][k].startswith('sleeve') and np.linalg.norm(v[i] - np.array(pt)) > 0.15: continue
            if d < best: best = d; plane[i] = (np.array(pt), no)
    if g['kind'] == 'trousers':     # the lengthened hems: level
        for sg in (1, -1):
            low = [i for i in idx if v[i, 2] < 0.2 and v[i, 0] * sg > 0]
            if low:
                z = float(np.mean(v[low, 2]))
                for i in low: plane[i] = (np.array([0, 0, z]), np.array([0, 0, 1.0]))
    for _ in range(passes):
        new = v.copy()
        for i in idx:
            if len(nbr[i]) == 2: new[i] = 0.5 * v[i] + 0.25 * (v[nbr[i][0]] + v[nbr[i][1]])
            if i in plane: pt, no = plane[i]; new[i] -= no * ((new[i] - pt) @ no)
        v = new
    e = g.get('neck_ease', g['ease']) if g['kind'] != 'trousers' else g['ease']
    v[idx] = _outside(v[idx], bvh, min(e, g['ease']) * 0.9)
    B.set_co(ob, v)


def skin_rule(body, J, clothes, margin=0.03, arm_margin=0.20):
    """Which body faces stay, decided in the rest pose so it holds in every pose: head and neck, hands, and `margin` metres
    inside the lowest neckline and `arm_margin` up the longest sleeve (it rides up when the elbow bends). Everything else is deleted, never shown.
    Face attributes: 'skin' 0/1 and 'depth' = metres inside an opening (0 where the skin is in the open)."""
    v = B.co(body); reg, side, faces = B.face_info(body); cen = np.array([v[list(f)].mean(0) for f in faces])
    skin = np.isin(reg, [R['head'], R['hand']]).astype('i'); depth = np.zeros(len(faces), 'f')
    tops = [g for g in clothes if g['kind'] == 'top']
    if tops:
        low = max(tops, key=lambda g: -planes(J, g)[1][0][2])            # the lowest neckline is the one that shows skin
        pt, no = planes(J, low)[1]; no = np.array(no) / np.linalg.norm(no); d = -(cen - np.array(pt)) @ no
        near = (reg == R['torso']) & (abs(cen[:, 0]) < 0.17) & (d < margin); skin[near] = 1; depth[near] = np.clip(d[near], 0, None)
        hd = (reg == R['head']) & (d > 0); depth[hd] = d[hd]
        sl = max(g['sleeve'] for g in tops)
        for s in 'LR':
            a, ax, L = _arm_axis(J, s); t = (cen - a) @ ax; d = sl * L - t
            near = ((reg == R['arm']) | (reg == R['hand'])) & (side == (s == 'L')) & (d < arm_margin); skin[near] = 1      # a sleeve rides up a bent arm; depth[near] = np.maximum(depth[near], np.clip(d[near], 0, None))
    for n, arr, typ in (('skin', skin, 'INT'), ('depth', depth, 'FLOAT')):
        a = body.data.attributes.get(n) or body.data.attributes.new(n, typ, 'FACE'); a.data.foreach_set('value', arr)
    return int(skin.sum())
