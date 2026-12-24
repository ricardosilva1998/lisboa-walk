# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After the simulation, in the pose: which skin is hidden, thickness at open edges, seam and hem distances,
cloth materials (procedural here, baked to pictures later), things in the hands."""
import heapq, math
import bmesh, bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import body as B


def freeze(ob, dg):
    """Bake what the modifiers show now into the mesh and drop the modifiers."""
    n = len(ob.data.vertices); v = np.empty(n * 3, 'f'); ob.evaluated_get(dg).data.vertices.foreach_get('co', v)
    for m in list(ob.modifiers): ob.modifiers.remove(m)
    ob.data.vertices.foreach_set('co', v); ob.data.update(); ob.parent = None; ob.matrix_world = Matrix()


def relax(ob, iters=2, k=0.5):
    """Take the facet noise out of simulated cloth (small crumples where it was squeezed); folds and open edges stay."""
    v = B.co(ob); E = np.array([tuple(e.vertices) for e in ob.data.edges])
    bm = bmesh.new(); bm.from_mesh(ob.data); free = np.array([not x.is_boundary for x in bm.verts]); bm.free()
    for _ in range(iters):
        acc = np.zeros_like(v); cnt = np.zeros(len(v))
        for a, b in ((0, 1), (1, 0)): np.add.at(acc, E[:, a], v[E[:, b]]); np.add.at(cnt, E[:, a], 1)
        v[free] = (1 - k) * v[free] + k * acc[free] / cnt[free, None]
    B.set_co(ob, v)


def bald_skin(body):
    """Scalp under the hair is not kept either."""
    me = body.data; sk = np.empty(len(me.polygons), 'i'); me.attributes['skin'].data.foreach_get('value', sk)
    if 'bald' in me.attributes:
        b = np.empty(len(me.polygons), 'i'); me.attributes['bald'].data.foreach_get('value', b); sk = sk * b
    me.attributes['skin'].data.foreach_set('value', sk)


def check_cover(body, garments):
    """Skin kept inside an opening must not lie outside its garment in this pose: counts kept faces that have cloth
    just behind them (within 3 cm) and none in front. Skin a sleeve has slid off is fine: there is no cloth behind it."""
    me = body.data; v = B.co(body); n = len(me.polygons)
    sk = np.empty(n, 'i'); me.attributes['skin'].data.foreach_get('value', sk); dp = np.empty(n, 'f'); me.attributes['depth'].data.foreach_get('value', dp)
    bv = [BVHTree.FromPolygons([Vector(p.co) for p in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for o in garments]
    bad = 0
    for fi in np.flatnonzero((sk > 0) & (dp > 0.0)):
        f = me.polygons[fi]; c = Vector(v[list(f.vertices)].mean(0)); nrm = f.normal
        behind = any(x.ray_cast(c - nrm * 0.0005, -nrm, 0.03)[0] is not None for x in bv)
        front = any(x.ray_cast(c + nrm * 0.0005, nrm, 0.12)[0] is not None for x in bv)
        bad += behind and not front
    return bad


def clean_edges(ob, passes=6):
    """Open edges of simulated cloth are a little chewed: even each one out along its own length (not across it)."""
    v = B.co(ob); bm = bmesh.new(); bm.from_mesh(ob.data); nbr = {}
    for e in bm.edges:
        if e.is_boundary:
            a, b = e.verts[0].index, e.verts[1].index; nbr.setdefault(a, []).append(b); nbr.setdefault(b, []).append(a)
    bm.free()
    for _ in range(passes):
        new = v.copy()
        for i, nb in nbr.items():
            if len(nb) == 2: new[i] = 0.5 * v[i] + 0.25 * (v[nb[0]] + v[nb[1]])
        v = new
    B.set_co(ob, v)


def front_only(ob, J, half=0.15):
    """An under-layer worn under an open jacket: keep the front that shows, drop the rest (it could only poke through)."""
    me = ob.data; r = np.empty(len(me.vertices) * 3, 'f'); me.attributes['rest'].data.foreach_get('vector', r); r = r.reshape(-1, 3)
    keep = (r[:, 1] < J['spine2'][1] - 0.02) & (abs(r[:, 0]) < half)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[x for x in bm.verts if not keep[x.index]], context='VERTS'); bm.to_mesh(me); bm.free()


def waistband(ob, lift=0.0018, loops=(18, 100, 180, 260, 342)):
    """Trousers: the waistband stands a little proud of the cloth below it, with belt loops and a button. Needs 'patch' and 'rest'."""
    me = ob.data; n = len(me.vertices); v = B.co(ob)
    r = np.empty(n * 3, 'f'); me.attributes['rest'].data.foreach_get('vector', r); r = r.reshape(-1, 3)
    no = np.array([x.normal for x in me.vertices]); top = r[:, 2].max()
    band = r[:, 2] > top - 0.038; v[band] += no[band] * lift; B.set_co(ob, v)
    bm = bmesh.new(); bm.from_mesh(me); orig = list(bm.verts); uvl = bm.loops.layers.uv[0]; made = [0]
    cy = r[band, 1].mean(); ang = np.degrees(np.arctan2(r[:, 0], -(r[:, 1] - cy))) % 360          # 0 = front, clockwise seen from above
    def face(vs):       # every added face is its own small UV island with real area (islands without area break the atlas packing)
        f = bm.faces.new(vs); k = made[0]; made[0] += 1; u0, v0 = 2.0 + (k % 40) * 0.014, (k // 40) * 0.014
        for lp, (du, dv) in zip(f.loops, ((0, 0), (0.01, 0), (0.01, 0.01), (0, 0.01), (0.005, 0.012), (0, 0.012), (0, 0.006), (0.005, 0), (0.01, 0.006), (0.006, 0.006))): lp[uvl].uv = (u0 + du, v0 + dv)
    def box(c, e1, e2, e3, like):
        q = [bm.verts.new(Vector(c + a * e1 + b * e2 + d * e3), like) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): face([q[i] for i in f])
    for a in loops:
        hi = np.flatnonzero(band & (abs((ang - a + 180) % 360 - 180) < 4) & (r[:, 2] > top - 0.008)); lo = np.flatnonzero(band & (abs((ang - a + 180) % 360 - 180) < 4) & (r[:, 2] < top - 0.030))
        if not len(hi) or not len(lo): continue
        p1, p0 = v[hi].mean(0), v[lo].mean(0); up = (p1 - p0); h = np.linalg.norm(up) / 2 + 0.004; up /= np.linalg.norm(up)
        nn = no[hi].mean(0); nn /= np.linalg.norm(nn); sd = np.cross(up, nn)
        box((p0 + p1) / 2 + nn * 0.0022, up * h, sd * 0.006, nn * 0.0016, orig[int(lo[0])])
    btn = np.flatnonzero(band & (abs(r[:, 0] - 0.012) < 0.012) & (r[:, 1] < cy) & (abs(r[:, 2] - (top - 0.019)) < 0.008))
    if len(btn):
        like = orig[int(btn[0])]
        c = v[btn].mean(0); nn = no[btn].mean(0); nn /= np.linalg.norm(nn); t1 = np.cross(nn, (0, 0, 1)); t1 /= np.linalg.norm(t1); t2 = np.cross(nn, t1)
        ring = [bm.verts.new(Vector(c + nn * 0.003 + (t1 * math.cos(q) + t2 * math.sin(q)) * 0.008), like) for q in np.linspace(0, 2 * np.pi, 10, endpoint=False)]
        base = [bm.verts.new(Vector(c + (t1 * math.cos(q) + t2 * math.sin(q)) * 0.009), like) for q in np.linspace(0, 2 * np.pi, 10, endpoint=False)]
        face(ring)
        for i in range(10): face([base[i], base[(i + 1) % 10], ring[(i + 1) % 10], ring[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()


def distances(ob):
    """Point attribute 'hem_d' on a garment: distance over the cloth to the nearest open edge."""
    me = ob.data; v = B.co(ob); E = np.array([tuple(e.vertices) for e in me.edges]); L = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1)
    if 'rest' in me.attributes:        # measure in the rest shape, where cloth is not crumpled
        r = np.empty(len(v) * 3, 'f'); me.attributes['rest'].data.foreach_get('vector', r); r = r.reshape(-1, 3); L = np.linalg.norm(r[E[:, 0]] - r[E[:, 1]], axis=1)
    nb = [[] for _ in v]
    for (a, b), l in zip(E, L): nb[a].append((b, l)); nb[b].append((a, l))
    bm = bmesh.new(); bm.from_mesh(me); border = [x.index for x in bm.verts if x.is_boundary]; bm.free()
    for name, seeds in (('hem_d', border),):       # seams: signed seam_a, seam_b from garments.finish
        d = np.full(len(v), 0.3); pq = [(0.0, i) for i in seeds]
        for _, i in pq: d[i] = 0
        heapq.heapify(pq)
        while pq:
            x, i = heapq.heappop(pq)
            if x > d[i] or x > 0.08: continue
            for j, l in nb[i]:
                if x + l < d[j]: d[j] = x + l; heapq.heappush(pq, (x + l, j))
        a = me.attributes.get(name) or me.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', d.astype('f'))


def wear(ob, J, kind):
    """Point attribute 'wear' 0..1: where cloth fades from rubbing (front of thighs, knees, seat; elbows and cuffs)."""
    me = ob.data; r = np.empty(len(me.vertices) * 3, 'f'); me.attributes['rest'].data.foreach_get('vector', r); r = r.reshape(-1, 3)
    w = np.zeros(len(r))
    if kind == 'trousers':
        for s, sg in (('L', 1), ('R', -1)):
            hip, knee = J['thigh.' + s], J['shin.' + s]; m = r[:, 0] * sg > 0
            front = 1 / (1 + np.exp((r[:, 1] - knee[1]) / 0.025))
            thigh = np.exp(-((r[:, 2] - (knee[2] + 0.62 * (hip[2] - knee[2]))) / 0.13) ** 2) * np.exp(-((r[:, 0] - hip[0]) / 0.06) ** 2)
            kn = np.exp(-((r[:, 2] - knee[2]) / 0.06) ** 2) * 0.8
            seat = np.exp(-((r[:, 2] - (hip[2] + 0.0)) / 0.08) ** 2) * (1 - front) * np.exp(-((r[:, 0] - hip[0]) / 0.07) ** 2) * 0.7
            w = np.where(m, np.maximum(w, np.maximum(front * np.maximum(thigh, kn), seat)), w)
    fold = np.zeros(len(r))
    if kind == 'trousers':
        for s, sg in (('L', 1), ('R', -1)):
            hip, knee = J['thigh.' + s], J['shin.' + s]; m = r[:, 0] * sg > 0
            back = 1 / (1 + np.exp(-(r[:, 1] - knee[1]) / 0.02))
            fk = np.exp(-((r[:, 2] - knee[2]) / 0.07) ** 2) * (0.35 + 0.65 * back)                 # round the knee, strongest behind it
            fh = np.exp(-((r[:, 2] - (hip[2] - 0.03)) / 0.05) ** 2) * (1 - back) * np.exp(-((r[:, 0] - hip[0]) / 0.09) ** 2) * 0.7     # the crease where thigh meets hip
            fold = np.where(m, np.maximum(fold, np.maximum(fk, fh)), fold)
    a = me.attributes.get('fold') or me.attributes.new('fold', 'FLOAT', 'POINT'); a.data.foreach_set('value', fold.astype('f'))
    a = me.attributes.get('wear') or me.attributes.new('wear', 'FLOAT', 'POINT'); a.data.foreach_set('value', w.astype('f'))


def rims(ob, thick=0.003, inside=0.018):
    """A folded hem at every open edge: the edge turns back by `thick` and runs `inside` metres up the inside,
    so edges have thickness and cuffs and hems show an inside surface instead of a hollow."""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.normal_update()
    edges = [e for e in bm.edges if e.is_boundary]
    no = {v: v.normal.copy() for e in edges for v in e.verts}
    inward = {}
    for e in edges:      # direction along the cloth away from the edge
        c = e.link_faces[0].calc_center_median()
        for v in e.verts: inward[v] = inward.get(v, Vector()) + (c - v.co)
    src = dict(no)
    for step in ((thick, 0.0015), (thick, inside)):
        r = bmesh.ops.extrude_edge_only(bm, edges=edges); new = [x for x in r['geom'] if isinstance(x, bmesh.types.BMVert)]
        edges = [x for x in r['geom'] if isinstance(x, bmesh.types.BMEdge)]; nxt = {}
        for nv in new:
            o = next(e.other_vert(nv) for e in nv.link_edges if e.other_vert(nv) in src); root = src[o] if isinstance(src[o], bmesh.types.BMVert) else o
            nv.co = root.co - no[root] * step[0] + inward[root].normalized() * step[1]; nxt[nv] = root
        src = nxt
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    for p in ob.data.polygons: p.use_smooth = True


def fabric(name, k):
    """Cloth material from point attributes and rest coordinates. k: colour, kind ('denim', 'plain'), stitch colour, fade, rough."""
    m = bpy.data.materials.new('src_' + name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    def node(t, **kw):
        n = N.new(t)
        for a, v in kw.items(): setattr(n, a, v)
        return n
    def attr(a): n = node('ShaderNodeAttribute', attribute_name=a); return n
    def ramp(src, lo, hi):      # 0 below lo, 1 above hi
        n = node('ShaderNodeMapRange'); n.inputs['From Min'].default_value = lo; n.inputs['From Max'].default_value = hi; nt.links.new(src, n.inputs['Value']); return n.outputs['Result']
    def mix(a, b_, f, blend='MIX'):
        n = node('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        for sock, val in ((n.inputs['A'], a), (n.inputs['B'], b_), (n.inputs['Factor'], f)):
            if hasattr(val, 'links'): nt.links.new(val, sock)
            else: sock.default_value = (*val, 1) if isinstance(val, tuple) else val
        return n.outputs['Result']
    def math_(op, a, b_=None):
        n = node('ShaderNodeMath', operation=op)
        for sock, val in ((n.inputs[0], a), (n.inputs[1], b_)):
            if val is None: continue
            if hasattr(val, 'links'): nt.links.new(val, sock)
            else: sock.default_value = val
        return n.outputs[0]
    rest = attr('rest').outputs['Vector']; col = tuple(k['colour'])
    big = node('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = 9; big.inputs['Detail'].default_value = 4; nt.links.new(rest, big.inputs['Vector'])
    c = mix(tuple(x * 0.86 for x in col), tuple(min(1, x * 1.12) for x in col), big.outputs['Fac'])
    fine = node('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = k.get('weave', 900); fine.inputs['Detail'].default_value = 2; nt.links.new(rest, fine.inputs['Vector'])
    c = mix(c, tuple(min(1, x * 1.6 + 0.02) for x in col), math_('MULTIPLY', ramp(fine.outputs['Fac'], 0.45, 0.75), k.get('fleck', 0.25)))
    hem = attr('hem_d').outputs['Fac']; seam = math_('MINIMUM', math_('ABSOLUTE', attr('seam_a').outputs['Fac']), math_('ABSOLUTE', attr('seam_b').outputs['Fac']))
    edge = math_('MINIMUM', hem, seam)
    if k.get('fade'):       # rubbed places and the ridges of seams and hems go pale
        pale = tuple(min(1, x * 2.6 + 0.06) for x in col)
        w = math_('MULTIPLY', attr('wear').outputs['Fac'], big.outputs['Fac'])
        c = mix(c, pale, math_('MULTIPLY', ramp(w, 0.1, 0.55), k['fade']))
        c = mix(c, pale, math_('MULTIPLY', ramp(edge, 0.006, 0.0), k['fade'] * 0.45))
    # a row of stitches beside hems and seams
    st = math_('MULTIPLY', ramp(math_('ABSOLUTE', math_('SUBTRACT', hem, k.get('hem_w', 0.012))), 0.0016, 0.0006), 1.0)
    st2 = math_('MULTIPLY', ramp(math_('ABSOLUTE', math_('SUBTRACT', seam, 0.005)), 0.0016, 0.0006), 1.0 if k.get('seam_stitch', True) else 0.0)     # a row of stitches each side of a seam: jeans yes, a plain jacket no
    stitch = math_('MAXIMUM', st, st2)
    pt = attr('patch').outputs['Fac']        # sewn-on pieces: a row of stitches just inside their edge, a step at the edge
    stitch = math_('MAXIMUM', stitch, ramp(math_('ABSOLUTE', math_('ADD', pt, 0.004)), 0.0016, 0.0006))
    c = mix(c, tuple(k.get('stitch', tuple(x * 0.7 for x in col))), math_('MULTIPLY', stitch, k.get('stitch_show', 0.8)))
    nt.links.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = k.get('rough', 0.85)
    if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value = 0.0
    # relief: weave grain, the step of a folded hem, the ridge of a seam
    h = math_('ADD', math_('ADD', math_('MULTIPLY', fine.outputs['Fac'], 0.25), ramp(pt, 0.0012, -0.0012)), math_('ADD', ramp(hem, k.get('hem_w', 0.012) + 0.002, k.get('hem_w', 0.012) - 0.001), ramp(seam, 0.006, 0.001)))
    if k.get('folds'):      # creases where cloth is pushed together: behind the knee, across the top of the thigh (point attribute 'fold', set by wear())
        sep = node('ShaderNodeSeparateXYZ'); nt.links.new(rest, sep.inputs[0]); wob = node('ShaderNodeTexNoise'); wob.inputs['Scale'].default_value = 14; nt.links.new(rest, wob.inputs['Vector'])
        ph = math_('ADD', math_('MULTIPLY', sep.outputs['Z'], 230.0), math_('MULTIPLY', wob.outputs['Fac'], 9.0))
        h = math_('ADD', h, math_('MULTIPLY', math_('MULTIPLY', math_('SINE', ph), attr('fold').outputs['Fac']), k['folds']))
    bump = node('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = 0.002
    nt.links.new(h, bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def phone(arm, J, s, colour=(0.02, 0.02, 0.025)):
    """A phone held in a hand posed with 'grip': its back lies on the four fingers (a plane through knuckles and fingertips),
    long side towards the thumb, screen towards the eyes. Prints how far thumb and fingertips are from its faces. No logo."""
    P = lambda n, tail=False: arm.matrix_world @ (arm.pose.bones[B.bone(f'{n}.{s}')].tail if tail else arm.pose.bones[B.bone(f'{n}.{s}')].head)
    pb = arm.pose.bones[B.bone('hand.' + s)]; M = (arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()).to_3x3()
    ax, across, back = (M @ Vector(a) for a in J['palm_frame.' + s])
    k1, k2, t1, t2 = P('index1'), P('pinky1'), P('index3', True), P('pinky3', True)
    n = (t1 - k2).cross(t2 - k1).normalized(); n = n if n.dot(-back) > 0 else -n            # out of the palm
    long = (across - n * across.dot(n)).normalized(); wide = long.cross(n); wide = wide if wide.dot(ax) > 0 else -wide
    w, h, t = 0.070, 0.146, 0.008; finger = 0.008
    c = (k1 + k2 + t1 + t2) / 4 + n * (finger + t / 2) + long * 0.022
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * h, v.co.z * t))
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).z) > 0.5 * t], offset=0.009, segments=3, affect='EDGES')
    R = Matrix((wide, long, n)).transposed()
    for v in bm.verts: v.co = c + R @ v.co
    me = bpy.data.meshes.new('phone'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('phone', me); bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new('src_phone'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*colour, 1); bs.inputs['Roughness'].default_value = 0.25
    me.materials.append(m)
    th = P('thumb3', True) - c
    print('PHONE thumb tip above screen mm', round((th.dot(n) - t / 2) * 1000), 'at', round(th.dot(wide) * 1000), round(th.dot(long) * 1000), '(half size 35 x 73); fingertips below back mm',
          [round((-(P(f + '3', True) - c).dot(n) - t / 2) * 1000) for f in ('index', 'middle', 'ring', 'pinky')], 'knuckles', [round((-(P(f + '1') - c).dot(n) - t / 2) * 1000) for f in ('index', 'middle', 'ring', 'pinky')])
    return ob


def collar(ob, stand, fall, point=0.4, open_front=True):
    """A turned-down collar sewn to the neckline of a posed garment: a stand up the neck, folded over into a leaf.
    point: how much longer the leaf is at its front ends. Must run before rims() and distances()."""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    ring = bm.verts.layers.int['ring']; rest = bm.verts.layers.float_vector['rest']; uvl = bm.loops.layers.uv[0]
    neck = {v for v in bm.verts if v.is_boundary and v[ring] == 2}
    edges = [e for e in bm.edges if e.is_boundary and e.verts[0] in neck and e.verts[1] in neck]
    nb = {}
    for e in edges:
        a, b = e.verts; nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    ends = [v for v, n in nb.items() if len(n) == 1]
    start = ends[0] if ends else min(nb, key=lambda v: v[rest].y)       # a closed neckline opens at the front
    chain = [start]; prev = None
    while True:
        nxt = [n for n in nb[chain[-1]] if n is not prev and n not in chain[1:]]
        if not nxt or (nxt[0] is start): break
        prev = chain[-1]; chain.append(nxt[0])
    n = len(chain); rows = [chain]; L = 0.0; us = [0.0]
    for a, b in zip(chain[:-1], chain[1:]): L += (a.co - b.co).length; us.append(L)
    prof = []
    for i, v in enumerate(chain):
        t = (chain[min(i + 1, n - 1)].co - chain[max(i - 1, 0)].co).normalized(); no = v.normal
        inside = sum((f.calc_center_median() for f in v.link_faces), Vector()) / len(v.link_faces) - v.co
        up = no.cross(t).normalized(); up = -up if up.dot(inside) > 0 else up
        e = min(us[i], L - us[i]) / L                    # 0 at the front ends, 0.5 at the back of the neck
        k = 1 + point * max(0.0, 1 - e / 0.18); st = stand * (0.65 + 0.35 * min(1.0, e / 0.15)); fl = fall * k
        prof.append([v.co + up * st * 0.6 - no * 0.001, v.co + up * st + no * 0.004,          # a low roll at the neckline, then the leaf lies flat on the shoulders
                     v.co + up * (st - fl * 0.45) + no * (0.008 + fl * 0.05), v.co + up * (st - fl) + no * (0.006 + fl * 0.10)])
    for _ in range(4):         # the neckline of a simulated mesh is a little ragged: even the collar's lines out along its length
        for i in range(1, n - 1):
            for r in range(4): prof[i][r] = prof[i][r] * 0.5 + (prof[i - 1][r] + prof[i + 1][r]) * 0.25
    for r in range(4):
        row = []
        for i, v in enumerate(chain):
            nv = bm.verts.new(prof[i][r]); nv[rest] = v[rest] + (prof[i][r] - v.co); nv[ring] = 0; row.append(nv)
        rows.append(row)
    wd = [0.0, stand * 0.55, stand, stand + fall * 0.5, stand + fall]
    for r in range(4):
        for i in range(n - 1):
            q = [rows[r][i], rows[r][i + 1], rows[r + 1][i + 1], rows[r + 1][i]]
            f = bm.faces.new(q); f.smooth = True
            for lp, (ii, rr) in zip(f.loops, ((i, r), (i + 1, r), (i + 1, r + 1), (i, r + 1))): lp[uvl].uv = (1.2 + us[ii], wd[rr])     # its own island beside the garment's
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()


def _sd_poly(px, pz, poly):
    """Signed distance (negative inside) from points to a closed polygon [(x, z), ...]."""
    P = np.array(poly); A = P; Bp = np.roll(P, -1, axis=0); d = np.full(len(px), 1e9); inside = np.zeros(len(px), bool)
    for (ax, az), (bx, bz) in zip(A, Bp):
        ex, ez = bx - ax, bz - az; t = np.clip(((px - ax) * ex + (pz - az) * ez) / (ex * ex + ez * ez), 0, 1)
        d = np.minimum(d, np.hypot(px - ax - t * ex, pz - az - t * ez))
        cross = ((az > pz) != (bz > pz)) & (px < ax + (pz - az) / np.where(bz == az, 1e-9, bz - az) * ex); inside ^= cross
    return np.where(inside, -d, d)


def panels(ob, J, kind):
    """Point attribute 'patch' = signed distance (m, negative inside) to sewn-on pieces drawn in the rest shape:
    jeans waistband, back pockets, front pocket mouths, fly; chest pockets of a shirt jacket."""
    me = ob.data; r = np.empty(len(me.vertices) * 3, 'f'); me.attributes['rest'].data.foreach_get('vector', r); r = r.reshape(-1, 3)
    x, y, z = r.T; d = np.full(len(r), 0.3); top = z.max()
    if kind == 'trousers':
        yc = J['thigh.L'][1]; hx = abs(J['thigh.L'][0]); back = y > yc; front = ~back
        d = (top - 0.038) - z                                                       # waistband: inside above its seam
        for sg in (1, -1):
            c = sg * hx * 0.95; t = top - 0.085
            pocket = [(c - 0.068, t), (c + 0.068, t), (c + 0.062, t - 0.11), (c, t - 0.145), (c - 0.062, t - 0.11)]
            d = np.where(back, np.minimum(d, _sd_poly(x, z, pocket)), d)
            mouth = [(sg * hx * 0.55, top - 0.038), (sg * (hx + 0.12), top - 0.038), (sg * (hx + 0.12), top - 0.115), (sg * hx * 1.35, top - 0.10), (sg * hx * 0.85, top - 0.07)]
            d = np.where(front, np.minimum(d, _sd_poly(x, z, mouth)), d)
        fly = [(-0.002, top - 0.038), (0.036, top - 0.038), (0.036, top - 0.16), (0.02, top - 0.185), (-0.002, top - 0.19)]
        d = np.where(front, np.minimum(d, _sd_poly(x, z, fly)), d)
    elif kind == 'shirt_jacket':
        yc = J['spine2'][1]; front = y < yc; cz = J['chest'][2] + 0.085
        for sg in (1, -1):
            c = sg * 0.095; pk = [(c - 0.055, cz), (c + 0.055, cz), (c + 0.055, cz - 0.12), (c, cz - 0.135), (c - 0.055, cz - 0.12)]
            d = np.where(front, np.minimum(d, _sd_poly(x, z, pk)), d)
    a = me.attributes.get('patch') or me.attributes.new('patch', 'FLOAT', 'POINT'); a.data.foreach_set('value', d.astype('f'))
