# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Third part of ground.py (runs inside it): floor.glb, the same walkable surface with few triangles and plain colours, for the version seen from far. Same height functions and kerb lines, so nobody jumps when ground.glb arrives."""
def thin(p, hz, tol=.012, most=3.2, loop=True):      # drop points of a line that a straight stretch replaces within tol, sideways and in height
    p = np.asarray(p, float); q = np.c_[p, hz(p)]; q = np.r_[q, q[:1]] if loop else q; keep_ = [0]; i = 0; n = len(q)
    while i < n - 1:
        j = i + 1
        while j + 1 < n and np.linalg.norm(q[j + 1] - q[i]) < most:
            e = q[j + 1] - q[i]; w = q[i + 1:j + 1] - q[i]; t = np.clip(w @ e / max(e @ e, 1e-9), 0, 1)
            if np.linalg.norm(w - t[:, None] * e, axis=1).max() > tol: break
            j += 1
        keep_.append(j); i = j
    return q[keep_[:-1] if loop else keep_, :2]
LV, LE = [], []
def lline(p, loop=True): k = sum(map(len, LV)); m = len(p); LV.append(np.asarray(p, float)); LE.extend((k + i, k + (i + 1) % m) for i in range(m if loop else m - 1))
THIN = {k: thin(v[0], zpave) for k, v in RINGS.items()}; dd = lambda q, s=2.8: np.concatenate([dense([a, b], s)[:-1] for a, b in zip(q, np.roll(q, -1, 0))])
lline(dd(DOMAIN)); [lline(q) for q in THIN.values()]; [lline(dd(q)) for q in [*WALLS.values(), *HOLES, KING]]
for q in (RW, RE): lline(dense(q[:2], 2.), False)
FIX2 = [np.r_[v, v[:1]] for v in LV]
for q in TAR:
    p = dense(np.r_[q, q[:1]], .5); g = is_road(p) & (apart(FIX2, p, 1) > .1); k = 0
    while k < len(p):
        j = k
        while j + 1 < len(p) and g[k] and g[j + 1]: j += 1
        if j > k: lline(p[k:j + 1][::4] if (j - k) % 4 == 0 else np.r_[p[k:j + 1][::4], p[j:j + 1]], False)
        k = j + 1
lline(TARUP[[0, *range(3, len(TARUP) - 1, 3), -1]], False)
for k, at_, (lo, hi) in [(k, c + s, (SQI[:, 1 - k].min(), SQI[:, 1 - k].max())) for k, C in ((0, BX), (1, BY)) for c in C for s in (-HB, HB)]:      # the pale bands of the square: their crossings make the points
    v = np.arange(lo + .02, hi, .05); q = np.c_[np.full(len(v), at_), v][:, ::1 if k == 0 else -1]; g = np.r_[False, inside_sq(q), False]; a, b = np.nonzero(g[1:] & ~g[:-1])[0], np.nonzero(~g[1:] & g[:-1])[0] - 1; [lline(q[[i, j]], False) for i, j in zip(a, b) if j > i + 4]
gx, gy = np.meshgrid(np.arange(49, XE, 2.3), np.arange(Y0 + 1, YA, 2.0)); g = np.c_[(gx + 1.15 * (np.arange(gx.shape[0]) % 2)[:, None]).ravel(), gy.ravel()]; g = g[in_dom(g)]; g = g[(apart([np.r_[v, v[:1]] for v in LV], g, 2.) > .7) & ~(sum(pip(q, g) for q in [KING, *HOLES]) > 0)]; LV.append(g)
c2, _, f2, *_ = delaunay_2d_cdt([tuple(p) for p in np.concatenate(LV)], LE, [], 0, 1e-4); c2, f2 = np.array(c2), np.array(f2); t = c2[f2]; ar = .5 * ((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0])); f2[ar < 0] = f2[ar < 0][:, ::-1]; f2 = f2[abs(ar) > 1e-7]; m2 = c2[f2].mean(1)
inside = lambda k: pip(THIN[k], m2); lane2 = inside('lane'); pv2 = sum(inside(k) for k in PAVE) > 0; sq2 = inside('square'); dm = in_dom(m2) & ~(sum(pip(q, m2) for q in [*HOLES, KING, *WALLS.values()]) > 0); L2 = np.full(len(m2), 'sett', dtype='U9'); L2[sum(pip(q, m2) for q in TAR) > 0] = 'asphalt'; L2[pv2 & ~lane2] = 'calcada'; L2[pip(TARUP, m2)] = 'tarup'; L2[sq2] = 'slab'; L2[sq2 & inside_sq(m2) & ((abs(m2[:, :1] - BX).min(1) < HB) | (abs(m2[:, 1:] - BY).min(1) < HB))] = 'band'
for q in (RW, RE): L2[pip(q, m2)] = 'ramp'
for a, b, c, d in ((v[0][i], v[0][(i + 1) % len(v[0])], v[1][(i + 1) % len(v[1])], v[1][i]) for v in RINGS.values() for i in range(len(v[0])) if v[2][i] == 'wall'): dm &= ~pip(A(a, b, c, d), m2)      # under the parapets
z0_, z1_, zr_ = zroad(c2), zpave(c2), zramp(c2); LQ = {k: ([], []) for k in ('sett', 'asphalt', 'calcada', 'calcada_slab', 'calcada_stone', 'steps')}
def lput(kind, v, f): V_, F_ = LQ[kind]; n = sum(map(len, V_)); V_.append(np.asarray(v, float)); F_.append(np.asarray(f) + n)
for k, kind, zz in (('sett', 'sett', z0_), ('asphalt', 'asphalt', z0_), ('tarup', 'asphalt', z1_), ('calcada', 'calcada', z1_), ('slab', 'calcada_slab', z1_), ('band', 'calcada_stone', z1_), ('ramp', 'sett', zr_)): f = f2[(L2 == k) & dm]; u, i = np.unique(f, return_inverse=True); lput(kind, np.c_[c2, zz][u], i.reshape(-1, 3))
for kind, a in AP.items(): lput(kind, a.reshape(-1, 3), np.arange(a.size // 3).reshape(-1, 3))      # the aprons over the ways out
def lquads(kind, q): q = np.asarray(q, float).reshape(-1, 4, 3); i = 4 * np.arange(len(q))[:, None]; lput(kind, q.reshape(-1, 3), np.concatenate([i + [0, 1, 2], i + [0, 2, 3]]))
for k, p in THIN.items(): q = np.roll(p, -1, 0); g = in_dom((p + q) / 2) & (apart([RW[[1, 2, 3, 0]], RE[[1, 2, 3, 0]]], (p + q) / 2) > .05); a, b = p[g], q[g]; lquads('calcada_stone', np.stack([np.c_[a, zroad(a) - .04], np.c_[b, zroad(b) - .04], np.c_[b, zpave(b)], np.c_[a, zpave(a)]], 1))
lquads('calcada_stone', APSTONE); lquads('calcada_stone', [[(*p, zking(p)) for p in KING]]); lquads('calcada_stone', [[(*a, float(zpave(a[None])[0]) - .08), (*b, float(zpave(b[None])[0]) - .08), (*b, zking(b)), (*a, zking(a))] for a, b in zip(KING, np.roll(KING, -1, 0))]); lquads('steps', np.array(QD['steps_light']))
def mean(tex, names, n=60000):      # colour of the finished near floor, linear light: picture times wear at n places spread evenly over the upper faces of these objects, so far and near are equally bright
    im = bpy.data.images[tex + '.webp']; w, h = im.size; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]; a = np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); T, U, C = [], [], []
    for me in (bpy.data.objects[o].data for o in names):
        v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get('co', v); i = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', i); u = np.empty(2 * len(i)); me.uv_layers['UVMap'].data.foreach_get('uv', u); c = np.empty(4 * len(i)); me.color_attributes['wear'].data.foreach_get('color', c); T.append(v.reshape(-1, 3)[i].reshape(-1, 3, 3)); U.append(u.reshape(-1, 3, 2)); C.append(c.reshape(-1, 3, 4)[..., :3])
    T, U, C = map(np.concatenate, (T, U, C)); up = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = np.where(up[:, 2] > .7 * np.linalg.norm(up, axis=1), up[:, 2], 0); r = np.random.default_rng(3); k = r.choice(len(T), n, p=up / up.sum()); b = np.sort(r.random((n, 2)), 1); b = np.stack([b[:, 0], b[:, 1] - b[:, 0], 1 - b[:, 1]], 1)[..., None]; u = ((U[k] * b).sum(1) % 1 * (w, h)).astype(int); return (a[u[:, 1].clip(0, h - 1), u[:, 0].clip(0, w - 1)] * (C[k] * b).sum(1)).mean(0)
LC = bpy.data.collections.new('figueira_floor_light'); bpy.context.scene.collection.children.link(LC); lv, lf, ln = [], [], 0
for kind, tex, names in (('sett', 'sett_b', ['floor_sett', 'floor_ramp']), ('asphalt', 'asphalt_b', ['floor_asphalt']), ('calcada', 'field_b', ['floor_calcada']), ('calcada_slab', 'slab_b', ['floor_slab']), ('calcada_stone', 'stone_b', ['floor_stone']), ('steps', 'stone_b', ['floor_stone'])):      # shortcut: white studs and rails (under 1 % of the road) are left out
    col = mean(tex, names) * (.7 if kind == 'steps' else 1); print('far colour', kind, col.round(3), 'light', round(float(col @ (.2126, .7152, .0722)), 3))
    v, f = np.concatenate(LQ[kind][0]), np.concatenate(LQ[kind][1]); m = bpy.data.materials.new('figueira_floor_' + kind + '_far'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*map(float, col), 1); b.inputs['Roughness'].default_value = .9; m.use_backface_culling = True
    me = bpy.data.meshes.new('floor_far_' + kind); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(m); me.shade_smooth(); LC.objects.link(bpy.data.objects.new('floor_far_' + kind, me)); lv.append(v); lf.append(f + ln); ln += len(v)
LTREE = BVHTree.FromPolygons(np.concatenate(lv).tolist(), np.concatenate(lf).tolist()); ltris = sum(map(len, lf))
def step_up(o):      # king's terrace is a real step of 0.35, the walk climbs 0.25: an apron half as high, 0.4 m wide, lies round it in floor.glb only. Not in the comparison
    out = A((-.4, -.4), (.4, -.4), (.4, .4), (-.4, .4)) + KING; q = []
    for i in range(4): j = (i + 1) % 4; a, b, c, d = out[i], out[j], KING[j], KING[i]; hi = lambda p, k: (*p, float((zpave(k[None])[0] + zking(k)) / 2)); q += [[hi(a, d), hi(b, c), hi(c, c), hi(d, d)], [(*a, float(zpave(a[None])[0]) - .05), (*b, float(zpave(b[None])[0]) - .05), hi(b, c), hi(a, d)]]
    me = o.data; v = [tuple(x.co) for x in me.vertices]; f = [tuple(p.vertices) for p in me.polygons]; n = len(v); m = me.materials[0]; me.clear_geometry(); me.from_pydata(v + [p for r in q for p in r], [], f + [tuple(n + 4 * i + k for k in range(4)) for i in range(len(q))]); me.shade_smooth()
def compare(TREE, tree2):      # every .5 m: is there floor in both, and how far apart
    bad_, dz = [], []
    for x in np.arange(48.1, XE, .5):
        ys = np.arange(Y0 + .1, YA, .5); q = np.c_[np.full(len(ys), x), ys]; ys = ys[in_dom(q) & (apart([closed(RW), closed(RE)], q) > .4)]      # not under the parapets
        for y in ys:
            a, b = (t.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))[0] for t in (TREE, tree2))
            if (a is None) != (b is None): bad_.append((round(x, 1), round(y, 1), 'none in ' + ('ground' if a is None else 'light')))
            elif a is not None: dz.append(abs(a.z - b.z))
    dz = np.array(dz); print(f'light floor: {ltris} triangles, {len(dz)} points compared, apart median {np.median(dz) * 1000:.1f} mm, 99% {np.percentile(dz, 99) * 1000:.0f} mm, over 3 cm {(dz > .03).mean():.2%}; floor in one only: {len(bad_)} {bad_[:12]}'); return len(bad_), (dz > .03).mean()
def pits():      # dark boxes under the stairs, light wells and car-park ramps: without them the sky shows through the floor from far. Not called figueira_floor_, so nobody walks on them
    q = []; up = lambda p, dz=0.: (*p, float(zpave(p[None])[0]) + dz)
    for r, deep in [*((h, 2.4) for h in HOLES), (RW, 3.8), (RE, 3.8)]:
        r = r if ((r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1]).sum() > 0) else r[::-1]; q.append([up(p, -deep) for p in r])
        for i, (a, b) in enumerate(zip(r, np.roll(r, -1, 0))):
            if deep < 3 or i: q.append([up(b, -deep), up(a, -deep), up(a), up(b)])      # edge 0 of a ramp is its way in
    q += [[up(p) for p in r] for r in WALLS.values()]; m = bpy.data.materials.new('figueira_pit_far'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.075, .073, .068, 1); b.inputs['Roughness'].default_value = .95; m.use_backface_culling = True
    me = bpy.data.meshes.new('pit_far'); me.from_pydata([p for r in q for p in r], [], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(q))]); me.materials.append(m); LC.objects.link(bpy.data.objects.new('pit_far', me)); return 2 * len(q)
def parapets():      # the walls round the openings, from the list the walker is stopped by: without them they are bare black holes from far
    rings = [closed(q) for q in [*HOLES, RW, RE]]; q = []
    for w in WALL:
        a, b = A((w['ax'], w['ay']), (w['bx'], w['by'])); m = (a + b) / 2
        if apart(rings, m[None])[0] > .8: continue
        lo = float(zpave(m[None])[0]); hi = min(w['z1'], lo + 1.2)
        if hi - lo < .3: continue
        f = [(*a, lo - .05), (*b, lo - .05), (*b, hi), (*a, hi)]; q += [f, f[::-1]]
    me = bpy.data.objects['floor_far_calcada_stone'].data; v = [tuple(x.co) for x in me.vertices]; f = [tuple(p.vertices) for p in me.polygons]; n = len(v); m = me.materials[0]; me.clear_geometry(); me.from_pydata(v + [p for r in q for p in r], [], f + [tuple(n + 4 * i + k for k in range(4)) for i in range(len(q))]); me.shade_flat(); print('far parapets', len(q) // 2); assert q; return 2 * len(q)
def save_light():
    global ltris; step_up(bpy.data.objects['floor_far_calcada_stone']); ltris += pits() + parapets()
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in LC.objects]; bpy.ops.export_scene.gltf(filepath=str(HERE / 'floor.glb'), export_format='GLB', use_selection=True, export_animations=False, export_texcoords=False); mb = (HERE / 'floor.glb').stat().st_size / 1e6; print('floor.glb', ltris, 'triangles', len(LC.objects), 'draw calls', round(mb, 2), 'MB'); assert ltris <= 14000 and mb <= 1.2 and len(LC.objects) <= 7; [bpy.data.objects.remove(o) for o in list(LC.objects)]
