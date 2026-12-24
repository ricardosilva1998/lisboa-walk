# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""From the cached meshes to what the browser gets: the light meshes with their UVs (step uv), pictures baked from the fine meshes and the shaders in stone.py (steps bake_*), WebP files (tex).
Marble of the base: two repeating tiles (marble.py) on uv 0, tone and dirt in vertex colours, occlusion (sheet `marble`) on uv 1. Sheets: apron (dark slabs), low (lower pedestal, piers, octagon and their carving), high (column, victories, capital, drum), dark (bronze, letters)."""
import pathlib, sys, time, fcntl
import bpy
import numpy as np
import geo, model
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; CACHE = HERE / 'cache'; TEX = HERE / 'tex'; FOOT = .23
SHEETS = dict(marble=2048, apron=2048, low=4096, high=4096, dark=1024)
OBJ = dict(marble='marble', apron='apron', pedestal='low', carving='low', column='high', figures='high', capital='high', dome='dark', wreath='dark', letters='dark')      # object -> sheet
LOW = CACHE / 'low.blend'      # a trial may point elsewhere
FINE = dict(carving=('arms', 'guilloche', 'pilcap', 'frieze', 'gable'), figures=('garlands', 'leafband', 'leafstring'))      # fine relief that belongs to a light object
WALL = dict(carving='pedestal', figures='column', capital='column')      # what shows between the carving
AMAX = 6.      # how far a hidden-face ray looks

WHOLE = 1.21      # texture density that also says: never drop a face of this body (the rays of `seen` are too few for the foot of the deep hollow above the big roll)
CAPD = 1.21001      # density of the capital: twice as much picture as before, for its castles and leaves; buried faces are already gone (capital.py)
def bodies():
    """object -> [(verts, faces, uv mode, density)]; uv mode: 'smart', 'cyl' (turned body: angle and way along the profile), 'ring' (relief on a drum), ('flat', k) (relief on side k)."""
    from build import load
    out = {k: [] for k in OBJ}; quarter = {c: i for i, c in enumerate('SENW')}
    for n, mat, v, f in load('arch'):
        v = v.astype(float)
        if mat == 'marble': out['marble'].append((*(marble_cut(n, v, f) if n != 'marble_core' else (v, f)), 'smart', .06 if n == 'marble_core' else 1., n))
        elif n == 'globe': out['dome'].append((v, f, 'cyl', 1.))
        elif n.startswith('plate'): out['dome'].append((v, f, 'smart', 1.))
        elif n.rstrip('0123456789') in ('col_plinth', 'col_foot', 'col_fillet', 'col_flutes', 'col_drums', 'shaft', 'neck', 'drum'): out['column'].append((v, f, 'cyl', dict(shaft=.9, col_foot=1.2, col_flutes=WHOLE, col_drums=1.2).get(n, 1.)))
        else: out['pedestal'].append((v, f, 'smart', 1. if v[:, 2].mean() < 4.6 else .72))
    for n, mat, v, f in load('apron'): out['apron'].append((v.astype(float), f, 'smart', .55 if n.startswith('kerb') else .42 if n.startswith('slab') else .05))
    z = np.load(CACHE / 'low_relief.npz')
    for k in sorted(z.files):
        if not k.endswith('|v'): continue
        n = k.split('|')[1]; kind = n.split('_')[0]; v = z[k].astype(float); f = z[k[:-1] + 'f'].tolist()
        if kind in FINE['figures']: out['figures'].append((v, f, ('own', z[k[:-1] + 't']) if k[:-1] + 't' in z.files else 'ring', 1.2))
        else: out['carving'].append((v, f, ('own', z[k[:-1] + 't']) if k[:-1] + 't' in z.files else ('flat', quarter[n.split('_')[1][0]]), dict(arms=1.7).get(kind, 1.)))
    z = np.load(CACHE / 'strips.npz')
    for k in z.files:
        for v in z[k]: out['carving'].append((v.astype(float), [(0, 1, 3, 2)], 'smart', 3.))      # at 1.5 the palmettes blurred in the trial of step C4 O
    for o, src in (('capital', 'low_cap'), ('wreath', 'low_wreath')): z = np.load(CACHE / f'{src}.npz'); out[o].append((z['v'].astype(float), z['f'].tolist(), 'smart', CAPD if o == 'capital' else 1.4))
    z = np.load(CACHE / 'text.npz'); out['letters'].append((z['v'].astype(float), [tuple(int(i) for i in q if i >= 0) for q in z['f']], 'text', 1.3)); return out

def corner(): m = model.MB; return (m['wall'] + m['cap']) * np.sqrt(2) - m['pier_half'] - m['cap']      # how far out on the diagonal the front of the wall's slab meets the pier's

def marble_cut(name, v, f):
    """The joints of a pier that are only drawn (S-course in two, narrow front stone and slab behind it on the flanks; 259, 203) as strips 4 mm wide, a row under the slab for the dirt, and a few chips out of slab edges."""
    import bmesh
    from mathutils import Vector
    m = model.MB; bm = bmesh.new(); vs = [bm.verts.new(p) for p in v]; [bm.faces.new([vs[i] for i in q]) for q in f]; k = int(name[-1]); rng = np.random.RandomState(40 + k + 10 * ('wall' in name))
    def split(co, no, pick): g = [x for x in bm.faces if pick(x.calc_center_median(), x.normal)]; bmesh.ops.bisect_plane(bm, geom=g + list({e for x in g for e in x.edges}) + list({w for x in g for w in x.verts}), plane_co=co, plane_no=no, dist=1e-6)
    bm.normal_update()
    if 'pier' in name:
        e = model.diag(k); d = Vector((*e, 0)); a = Vector((-e[1], e[0], 0))
        for s in (-JOINT, JOINT):
            split(a * s, a, lambda c, n: m['z_pl1'] < c.z < m['z_fil'] and n.dot(d) > .3)
            split(d * (m['pier_front'] - .34 + s), d, lambda c, n: abs(n.dot(a)) > .9 and (c.z < m['z_pl1'] or m['z_fil'] < c.z < m['z_cap']))
        for q in (0, .005): split(d * (corner() + q), d, lambda c, n: abs(n.dot(a)) > .9 and m['z_cap'] < c.z < m['z_top'])      # dirt line where the wall's slab runs into the pier's
        split((0, 0, 1.40), (0, 0, 1), lambda c, n: m['z_fil'] < c.z < m['z_cap'] and abs(n.z) < .1)
    for z in (m['z_top'], m['z_cap']):      # chips: an edge gets three points, the middle one is pushed in
        for e in sorted((e for e in bm.edges if e.calc_length() > .5 and all(abs(w.co.z - z) < .012 for w in e.verts) and any(abs(x.normal.z) < .1 and x.normal.xy.dot(x.calc_center_median().xy) > 2. for x in e.link_faces)), key=lambda e: tuple(e.verts[0].co))[:2]:
            if rng.rand() < .62: continue
            a, b = (w.co.copy() for w in e.verts); al = (b - a).normalized(); w = rng.uniform(.03, .06); at = a.lerp(b, rng.uniform(.15, .85)); dz = Vector((0, 0, .022 if z == m['z_cap'] else -.022)); n = next(x.normal for x in e.link_faces if abs(x.normal.z) < .1).copy(); on = lambda c, k: abs((c - at).dot(n)) < .01 and k.dot(n) > .9
            for s in (-w, w): split(at + al * s, al, lambda c, k: on(c, k) and abs(c.z - z) < .2 and (c - at).length < 2.5)
            split(at + dz, (0, 0, 1), lambda c, k: on(c, k) and abs((c - at).dot(al)) < w)      # the chip stays a small face of its own, so the light on the slab does not change
            e2 = next(x for x in bm.edges if all(abs(abs((q.co - at).dot(al)) - w) < 1e-4 and abs(q.co.z - at.z) < 1e-4 and abs((q.co - at).dot(n)) < 1e-4 for q in x.verts)); _, new = bmesh.utils.edge_split(e2, e2.verts[0], rng.uniform(.3, .7)); new.co -= n * rng.uniform(.020, .028)
    bm.verts.index_update(); out = np.array([w.co for w in bm.verts], float), [tuple(w.index for w in x.verts) for x in bm.faces]; bm.free(); return out
JOINT = .002; TILE = dict(a=2.0, b=1.9)      # half a drawn joint; metres of a tile, as SIZE in marble.py

def marble_uv(name, v, t):
    """Per triangle: tile coordinates (n, 3, 2), which tile (0 a, 1 b) and vertex colour (n, 3, 3). u runs along the wall or round the pier, v up along its profile, so a pattern goes on round every edge of a block;
    each block turns and moves the tile its own way."""
    m = model.MB; T = len(t); uv, kind, col = np.zeros((T, 3, 2)), np.zeros(T, int), np.ones((T, 3, 3))
    if name == 'marble_core': return uv, kind, col * .10
    k = int(name[-1]); pier = 'pier' in name; w = v[t]; mid = w.mean(1); nr = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-12)
    d = np.append(model.diag(k), 0) if pier else np.array([np.cos(np.radians(90 * k - 90)), np.sin(np.radians(90 * k - 90)), 0]); a = np.array([-d[1], d[0], 0]); A, D, Z = w @ a, w @ d, w[:, :, 2]
    prof = np.array(([(m['ppl1'], 0), (m['ppl1'], m['z_pl1'])] + m['scourse'] + [(0, m['z_fil']), (0, m['z_cap']), (m['cap'], m['z_cap']), (m['cap'], m['z_top']), (0, m['z_top2'])]) if pier else model.wall_profile() + [(-.4, m['z_top2'])], float); seg = np.diff(prof, axis=0); ln = np.linalg.norm(seg, axis=1); run = np.concatenate([[0], np.cumsum(ln)])
    side = np.abs(nr @ a) > np.maximum(np.abs(nr @ d), 1e-3) if pier else np.zeros(T, bool); sg = np.sign(mid @ a)
    if pier: O = np.where(side[:, None], np.abs(A) - m['pier_half'], np.maximum(np.where(Z < m['z_fil'] + .005, (D - m['pier_front']) / m['pfront'], D - m['pier_front']), -.05)); U = np.where(side[:, None], sg[:, None] * (np.abs(A) + O + m['pier_front'] - D), A)
    else: O = D - m['wall']; U = A
    q = np.stack([O, Z], -1); h = np.clip(((q[:, :, None] - prof[:-1]) * seg).sum(-1) / ln ** 2, 0, 1); near = np.linalg.norm(q[:, :, None] - prof[:-1] - h[..., None] * seg, axis=-1); j = near.argmin(-1); S = run[j] + np.take_along_axis(h, j[..., None], -1)[..., 0] * ln[j]
    z = mid[:, 2]; course = np.searchsorted([m['z_pl1'], m['z_fil'] + .001, m['z_cap'] - .001], z + (nr[:, 2] < -.9) * .003)      # 0 plinth, 1 S, 2 shaft or hollow, 3 slab
    if pier: flank = side & (mid @ d < m['pier_front'] - .34) & np.isin(course, (0, 2)); block = course * 10 + np.where(flank, 2 + (sg > 0), 0) + ((course == 1) & (mid @ a > 0)) * 1
    else: block = course * 100 + islands(t, len(v))[t[:, 0]] + 1000
    for b in np.unique(block):
        i = block == b; c = int(course[i][0]); rng = np.random.RandomState(1000 * (k + 4 * pier) + int(b)); r = rng.rand(6)
        if pier: kd, turn = {0: (0, .06), 1: (0, .12), 2: (1, .15), 3: (0, .16)}[c]; turn *= 2 * r[0] - 1
        else: kd = int(r[1] < (.35, .15, .50, .0)[c]); turn = (r[0] * 2 - 1) * .15 + (r[2] < (.55, .3, .6, .25)[c]) * (.45 + .45 * r[3]) * (1 if r[4] < .7 else -1)
        if pier and c == 1 and b % 10 == 1: turn = (.30, .62, -.55, -.22)[k]
        half = 0.
        if pier and c in (0, 2) and b % 10 > 1: kd, turn = (1, turn) if c == 2 else (0, .6 * (r[5] - .2)); half = .5      # the slab behind: broken marble
        P = np.stack([U[i], S[i]], -1); lo, hi = P.reshape(-1, 2).min(0), P.reshape(-1, 2).max(0); P = (P - (lo + hi) / 2) * [1 if r[4] < .5 or c == 1 else -1, 1]; cs, sn = np.cos(turn), np.sin(turn); P = np.stack([P[..., 0] * cs - P[..., 1] * sn, P[..., 0] * sn + P[..., 1] * cs], -1) / TILE['ab'[kd]]
        off = rng.rand(2); off[1] = (.25 + half + (r[5] - .5) * .04) if kd and pier else .75 if kd else off[1]; uv[i] = P + off; kind[i] = kd; tone = (.80 + .40 * r[3]) * (.92 if pier and c == 2 and not half else 1.); warm = (r[2] - .5) * .07; col[i] *= tone * np.array([1 + warm, 1., 1 - warm])
    Zv = Z[..., None]; up = nr[:, 2] > .9; col *= np.where((course == 2)[:, None, None], .62 + .38 * np.clip((1.535 - Zv) / .13, 0, 1), 1.)      # soot under the slab
    col[up & (course == 3)] *= [1.22, 1.18, 1.10]
    film = np.clip((nr @ np.array([.9, .43, 0]) - .1) / .25, 0, 1)[:, None, None]; col *= 1 + film * ((np.array([1.075, 1.007, .934]) + np.clip(nr[:, 1], 0, 1)[:, None, None] * [.075, .005, -.065]) * .97 - 1)      # north and east sides carry a thin brown film (206, 203): the marble's own share of the blue there, measured in the test page; the rest, 9 to 13 above red, is the sky's, a grey plate shows it too
    thin = np.zeros(T, bool)
    if pier: thin = (course == 1) & ~side & (np.abs(mid @ a) < JOINT * .9) | side & np.isin(course, (0, 2)) & (np.abs(mid @ d - m['pier_front'] + .34) < JOINT * .9) | side & (course == 3) & (np.abs(mid @ d - corner() - .0025) < .0025) & (np.abs(nr[:, 2]) < .2) | (np.abs(z - m['z_pl1'] + .003) < .0025) | (np.abs(z - m['z_fil'] - .001) < .0015) & (nr[:, 2] > .5)
    col[thin] = [.16, .17, .18]; return uv, kind, col

def tris(v, f):
    """Any faces -> triangles: quads by the shorter diagonal, bigger ones by Blender's tessellator."""
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    out = []
    for q in f:
        if len(q) == 3: out.append(q)
        elif len(q) == 4: a, b, c, d = q; out += [(a, b, c), (a, c, d)] if np.sum((v[a] - v[c]) ** 2) <= np.sum((v[b] - v[d]) ** 2) + 1e-9 else [(a, b, d), (b, c, d)]
        else:
            n = np.sum([np.cross(v[q[i]], v[q[(i + 1) % len(q)]]) for i in range(len(q))], 0)
            for t in tessellate_polygon([[Vector(v[i]) for i in q]]): a, b, c = (q[i] for i in t); out.append((a, b, c) if np.cross(v[b] - v[a], v[c] - v[a]) @ n >= 0 else (a, c, b))
    return np.array(out, np.int32)

def uv_of(v, f, mode):
    """Corner UVs in metres for the modes that need no unwrapping: (len(f), 3, 2)."""
    if mode == 'text': k = np.argmax([v[:, 1] * -1, v[:, 0], v[:, 1], -v[:, 0]], 0); s = np.where(k == 0, v[:, 0], np.where(k == 1, v[:, 1], np.where(k == 2, -v[:, 0], -v[:, 1]))); return np.column_stack([s, v[:, 2] + 2. * k])[f]
    if mode[0] == 'own': return mode[1][f].astype(float)      # built pieces bring their own (solids.py)
    if mode[0] == 'flat': w = geo.turn(v, -90 * mode[1]); return w[:, [0, 2]][f]
    th = np.arctan2(v[:, 1], v[:, 0])[f]; th = np.where((th.max(1) - th.min(1) > np.pi)[:, None] & (th < 0), th + 2 * np.pi, th); r = np.hypot(v[:, 0], v[:, 1])
    if mode == 'ring': return np.stack([th * np.median(r), v[:, 2][f]], -1)
    n = int(np.argmax(np.abs(v[:, 2] - v[0, 2]) > 1e-6)); ring = np.arange(len(v)) // n; R = r.reshape(-1, n).mean(1); Z = v[::n, 2]; s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R), np.diff(Z)))])
    uv = np.stack([th * R.max(), s[ring][f]], -1); lid = np.ptp(v[:, 2][f], axis=1) < 1e-6; lid &= (np.ptp(ring[f], axis=1) == 0); uv[lid] = v[:, :2][f][lid] + [20, 0]; return uv

def seen(parts, solid):
    """Per body and triangle: 0 = nobody can ever see it, up to 1 = open. Rays from points spread over the triangle; one that gets AMAX away without a hit got out.
    The best point of the triangle counts: a stone that runs into a pier is nearly all buried and still shows a strip beside it.
    Only the closed bodies (`solid`) hide things: the carving has holes and open edges. Joint sides and buried ends come out near 0 and get few pixels."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    V = np.vstack([p[0] for p in parts] + [np.array([(-30, -30, -.115), (30, -30, -.115), (30, 30, -.115), (-30, 30, -.115)], float)]); off = np.cumsum([0] + [len(p[0]) for p in parts]); F = [tuple(int(i) + off[k] for i in t) for k, p in enumerate(parts) if solid[k] for t in p[1]] + [tuple(off[-1] + i for i in range(4))]
    bvh = BVHTree.FromPolygons([Vector(p) for p in V], F); rng = np.random.RandomState(1); D = rng.normal(size=(96, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); D[:, 2] = np.where(rng.rand(96) < .3, np.abs(D[:, 2]), D[:, 2]); out = []
    for (v, t, d_), sol in zip(parts, solid):
        vis = np.ones(len(t))
        if d_ < .1 or d_ == WHOLE or d_ == CAPD: out.append(vis); continue      # the cores behind the joints stay whole, they keep the shell shut; so does the capital
        for i, (a, b, c) in enumerate(v[t]):
            nr = np.cross(b - a, c - a); L = np.linalg.norm(nr)
            if L < 1e-10: vis[i] = 0; continue
            share = sol and L > .002; nr /= L; m = int(np.clip(np.sqrt(L) / (.05 if share else .10), 3 if share else 1, 14)); w = [((j + 1 / 3) / m, (k + 1 / 3) / m) for j in range(m) for k in range(m - j)] + ([(.02, .02), (.96, .02), (.02, .96)] if L > .002 else []); best = 0; pts = [a + (b - a) * s + (c - a) * u for s, u in w]
            if share: pts += [e + (g - e) * k + np.cross(nr, g - e) / max(np.linalg.norm(g - e), 1e-9) * .003 for e, g in ((a, b), (b, c), (c, a)) for k in (.03, .25, .5, .75, .97)]      # just inside the edges: a lip of a centimetre may be all that shows of a face
            for p in pts:
                p = Vector(p + nr * .0008); got = n = 0
                for d in D[:32] if share else D:
                    if d @ nr < 0: d = -d
                    if d @ nr < .05: continue
                    n += 1; got += bvh.ray_cast(p, Vector(d), AMAX)[0] is None
                    if got and not share: break
                best = max(best, got / max(n, 1) if share else float(got > 0))
                if best > .12: break
            vis[i] = best
        out.append(vis)
    return out

def islands(t, n):
    """Number of the connected piece each vertex belongs to."""
    lab = np.arange(n)
    while True:
        m = lab[t].min(1); new = lab.copy(); [np.minimum.at(new, t[:, i], m) for i in range(3)]; new = new[new]
        if (new == lab).all(): return np.unique(lab, return_inverse=True)[1]
        lab = new

def obj(name, v, f, mats=()):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); f = np.asarray(f, 'i4'); w = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, w, dtype='i4')); me.polygons.foreach_set('loop_total', np.full(len(f), w, 'i4')); me.update(calc_edges=True); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def edit(obs, fn):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); fn(); bpy.ops.object.mode_set(mode='OBJECT')
def soft(v, t, limit=np.cos(np.radians(35))):
    """Smooth normals of a body per triangle corner, before its faces are cut apart for packing: the mean over the faces round the vertex that lie within 35 degrees."""
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); u = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); out = np.zeros((len(t), 3, 3)); flat = t.ravel(); order = np.argsort(flat, kind='stable'); cut = np.flatnonzero(np.diff(flat[order])) + 1
    for g in np.split(order, cut): k, c = g // 3, g % 3; out[k, c] = (u[k] @ u[k].T > limit) @ n[k]
    return out / np.maximum(np.linalg.norm(out, axis=2, keepdims=True), 1e-12)
area = lambda p: np.abs((p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 2, 0] - p[:, 0, 0]) * (p[:, 1, 1] - p[:, 0, 1])) / 2

def step_uv(only=None):
    """The light meshes (cache/low.blend): one object per group, hidden triangles dropped, each sheet packed so that every bit of surface has its own place."""
    bpy.ops.wm.read_factory_settings(use_empty=True); B = bodies(); t0 = time.time(); flat = []
    for o, bs in B.items():
        for v, f, m, d, *name in bs:
            t = tris(v, f); ex = marble_uv(name[0], v, t) if name else None
            if m == 'smart' and o in ('marble', 'pedestal') and d > .1:      # flat tops above eye height get few pixels; as a body of their own, so that no island is torn
                n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); top = (n[:, 2] > .97 * np.linalg.norm(n, axis=1)) & (v[t].mean(1)[:, 2] > 1.75)
                if top.any(): flat.append((o, v, t[top], np.zeros((top.sum(), 3, 2)), True, .22, ex and [x[top] for x in ex])); t = t[~top]; ex = ex and [x[~top] for x in ex]
                if not len(t): continue
            flat.append((o, v, t, np.zeros((len(t), 3, 2)) if m == 'smart' else uv_of(v, t, m), m == 'smart', d, ex))
    hid = seen([(x[1], x[2], x[5]) for x in flat], [x[0] in ('marble', 'apron', 'pedestal', 'column', 'dome') for x in flat]); print('hidden', sum((h == 0).sum() for h in hid), 'nearly', sum(((h > 0) & (h < .12)).sum() for h in hid), 'of', sum(len(h) for h in hid), 'triangles', round(time.time() - t0), 's', flush=True); rng = np.random.RandomState(5); obs, nrm = {}, {}
    for o in only or OBJ:
        V, F, UV, S, D, R, NR, EX = [], [], [], [], [], [], [], []; n0 = 0
        for (oo, v, tt, uv, sm, d0, ex), h in zip(flat, hid):
            if oo != o: continue
            if o == 'letters': h = np.ones(len(tt))
            sn = soft(v, tt) if sm else np.zeros((len(tt), 3, 3)); level = np.abs(np.cross(v[tt[:, 1]] - v[tt[:, 0]], v[tt[:, 2]] - v[tt[:, 0]]) @ [0, 0, 1.]) > .60 * np.linalg.norm(np.cross(v[tt[:, 1]] - v[tt[:, 0]], v[tt[:, 2]] - v[tt[:, 0]]), axis=1); low = sm & (h < .12)
            isl = islands(tt, len(v)) if o in ('marble', 'apron') else np.zeros(len(v), int); r = (rng.randint(0, 5001, (isl.max() + 1, 3)) / 5000)[isl]; r[:, 1] = .8 + .2 * r[:, 1] if o == 'apron' and d0 > .5 else r[:, 1]      # every stone its own three numbers, in steps of 1/5000 because the marble rounds them to that
            for keep, d in (((h > 0) & ~low & ~(sm & level), d0), ((h > 0) & low, d0 * .18), ((h > 0) & sm & level & ~low, d0)):      # nearly buried faces get few pixels; level faces lie apart, a flat ring round an octagon in strips
                if not keep.any(): continue
                t = tt[keep]
                key = np.repeat(np.arange(len(t)) // 2, 3) * len(v) + t.ravel() if sm and level[keep].all() else t.ravel(); _, first, inv = np.unique(key, return_index=True, return_inverse=True); used = t.ravel()[first]; f = inv.reshape(-1, 3); vk = v[used]
                V.append(vk); F.append(f + n0); UV.append(uv[keep]); S.append(np.full(len(f), sm)); D.append(np.full(len(f), d)); R.append(r[used]); NR.append(sn[keep]); EX.append(ex and [x[keep] for x in ex]); n0 += len(vk)
        V = np.vstack(V) + [0, 0, FOOT]; F = np.vstack(F); UV = np.vstack(UV); S = np.concatenate(S); D = np.concatenate(D); ob = obj('monument_' + o, V, F); me = ob.data; me.attributes.new('rnd', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.vstack(R).astype('f4').ravel())
        me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.set_sharp_from_angle(angle=np.radians(50 if o in ('carving', 'figures', 'capital', 'wreath') else 35)); lay = me.uv_layers.new(name='UVMap')
        if o == 'marble':
            tu, kd, cl = (np.concatenate(x) for x in zip(*EX)); me.uv_layers.new(name='tile').uv.foreach_set('vector', tu.astype('f4').ravel()); me.attributes.new('kind', 'INT', 'FACE').data.foreach_set('value', kd.astype('i4')); me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.concatenate([cl, np.ones_like(cl[..., :1])], -1).astype('f4').ravel()); me.uv_layers.active = lay = me.uv_layers['UVMap']
        if S.any():
            me.polygons.foreach_set('select', S); me.update(); edit([ob], lambda: bpy.ops.uv.smart_project(angle_limit=np.radians(78 if o in ('capital', 'wreath') else 66), island_margin=.0005, area_weight=.3)); lay = me.uv_layers['UVMap']
            p = np.empty(len(F) * 6, 'f4'); lay.uv.foreach_get('vector', p); p = p.reshape(-1, 3, 2); a3 = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2; UV[S] = p[S] * np.sqrt(a3[S].sum() / area(p[S]).sum())
        lay.uv.foreach_set('vector', (UV * D[:, None, None]).astype('f4').ravel()); me['smart'] = int(S.sum()); obs[o] = ob; nrm[o] = np.vstack(NR).reshape(-1, 3); print(' ', o, len(F), 'triangles', round(time.time() - t0), 's', flush=True)
    for sh, px in SHEETS.items():
        group = [obs[o] for o in obs if OBJ[o] == sh]
        if not group: continue
        def pack(): bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=5. / px, shape_method='CONCAVE')
        edit(group, pack); fill = 0.
        for ob in group:
            me = ob.data; uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['UVMap'].uv.foreach_get('vector', uv); p = uv.reshape(-1, 3, 2); assert p.min() > -.001 and p.max() < 1.001, ob.name; v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); f = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', f)
            w = v.reshape(-1, 3)[f].reshape(-1, 3, 3); a3 = (np.linalg.norm(np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]), axis=1) / 2).sum(); a2 = area(p).sum(); fill += a2; print(f'   {ob.name}: {1000 / (np.sqrt(a2 / a3) * px):.1f} mm per pixel, {a3:.0f} m2')
        print(sh, 'sheet filled', round(fill, 2), round(time.time() - t0), 's', flush=True)
    for o in {'marble', 'pedestal', 'column', 'apron'} & set(obs): obs[o].data.normals_split_custom_set(nrm[o].tolist())      # (0, 0, 0) keeps Blender's own; without this every cove is lit in flat bands
    bpy.ops.wm.save_as_mainfile(filepath=str(LOW)); print('light meshes', sum(len(o.data.polygons) for o in obs.values()), 'triangles', flush=True)

def step_check():
    """Is the shell shut? Rays from outside (all round, from eye height to above, and a dense bundle into the four corners where a pier meets the marble wall): the first thing each one meets
    must be the front of a face, and the same face that the full bodies show there, before hidden ones were dropped ('lost': point and how much deeper the ray went; a few in 20,000 fall into the 3 mm joints). A back means an open or inside-out mesh, and light would leak in when the lightmap is baked."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(LOW)) as (src, dst): dst.objects = src.objects
    V, F, who = [], [], []; n0 = 0
    for o in dst.objects:
        v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); f = np.empty(len(o.data.loops), 'i4'); o.data.loops.foreach_get('vertex_index', f); V.append(v.reshape(-1, 3)); F.append(f.reshape(-1, 3) + n0); who += [o.name[9:]] * (len(f) // 3); n0 += len(v) // 3
    bvh = BVHTree.FromPolygons([Vector(p) for p in np.vstack(V)], np.vstack(F).tolist()); full = [(v + [0, 0, FOOT], tris(v, f)) for bs in bodies().values() for v, f, *_ in bs]; k0 = np.cumsum([0] + [len(v) for v, _ in full]); whole = BVHTree.FromPolygons([Vector(p) for p in np.vstack([v for v, _ in full])], np.vstack([t + k for (_, t), k in zip(full, k0)]).tolist()); rng = np.random.RandomState(2)
    def shoot(eyes, aims, wall=None):      # wall: a miss counts only if the ray goes through the marble wall below its top, not over it
        back = {}; hits = 0; miss = 0
        for e, a in zip(eyes, aims):
            p, n, i, _ = bvh.ray_cast(Vector(e), Vector(a - e))
            if p is None: w = None if wall is None else geo.turn([e, a], -90 * wall); miss += wall is None or w[0, 2] + (w[1, 2] - w[0, 2]) * (w[0, 1] + 3.2) / (w[0, 1] - w[1, 1]) < 2.; continue
            hits += 1; q = whole.ray_cast(Vector(e), Vector(a - e))[0]
            if q is not None and (p - q).length > .006 and (q - Vector(e)).length < (p - Vector(e)).length: back.setdefault('lost ' + who[i], []).append([round(x, 2) for x in q] + [round((p - q).length, 3)])
            if n.dot(Vector(a - e)) > 0: back.setdefault(who[i], []).append([round(x, 2) for x in p])
        return hits, miss, back
    m = 150000; a = rng.uniform(0, 2 * np.pi, m); r = rng.uniform(6.5, 16, m); h = rng.uniform(.25, 26, m); az = rng.uniform(.2, 24, m); ar = np.where(az < 2, 5., np.where(az < 5, 3., 1.3)) * np.sqrt(rng.rand(m)); b = rng.uniform(0, 2 * np.pi, m)
    al = shoot(np.column_stack([r * np.cos(a), r * np.sin(a), h]), np.column_stack([ar * np.cos(b), ar * np.sin(b), az])); deep = [(k, *x) for k, v in al[2].items() if 'lost' in k for x in v if x[3] > .10]
    print('all round: hits', al[0], 'misses', al[1], 'deeper than 10 cm', len(deep), deep[:12], {k: (len(v), v[:3]) for k, v in al[2].items()}, flush=True); bad = len(deep) > 8      # single rays slip between two triangles
    for k in range(4):
        for s in (-1, 1):      # inner corner of wall k at its s end; eyes about 2 m away, in the open quarter
            m = 20000; t = rng.rand(m); aim = np.column_stack([s * rng.uniform(1.9, 3.1, m), -rng.uniform(3.0, 3.85, m), rng.uniform(.23, 1.95, m)]); eye = np.column_stack([s * rng.uniform(-.5, 1.9, m), -rng.uniform(4.6, 6.5, m), rng.uniform(.3, 4., m)]); h_, mi, bk = shoot(geo.turn(eye, 90 * k), geo.turn(aim, 90 * k), k); bad += mi + sum(len(v) for n, v in bk.items() if 'lost' not in n) + (sum(len(v) for n, v in bk.items() if 'lost' in n) > 40); print(f'corner {k} {s:+d}: hits {h_}, through {mi}, backs', {n: (len(v), v[:3]) for n, v in bk.items()}, flush=True)
    assert not bad, 'open corner'

def fine_objects():
    """Fine relief as render objects, keyed by the light object it belongs to."""
    out = {}; z = np.load(CACHE / 'relief.npz')
    def add(o, name, v, q, mat=None): ob = obj('fine_' + name, v + np.array([0, 0, FOOT], 'f4'), q); ob.data.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); out.setdefault(o, []).append(ob)
    for o, kinds in FINE.items():
        V = []; Q = []; n0 = 0
        for k in z.files:
            if k.endswith('|v') and k.split('|')[1].split('_')[0] in kinds: V.append(z[k]); Q.append(z[k[:-1] + 'q'] + n0); n0 += len(z[k])
        add(o, o, np.vstack(V), np.vstack(Q))
    left = {k.split('|')[1].split('_')[0] for k in z.files} - {k for ks in FINE.values() for k in ks}; assert not left, ('relief nobody bakes', left)
    for o, src in (('capital', 'fine_cap'), ('wreath', 'fine_wreath')): y = np.load(CACHE / f'{src}.npz'); add(o, o, y['v'], y['q'])
    return out

def bake(sheet, what, scale=1., samples=32):
    """One picture of one sheet -> cache/bake_<sheet>_<what>.npy (rows from the top; nothing baked = -1)."""
    import stone
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; lock = open(ROOT / '.render.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX); t0 = time.time()
    with bpy.data.libraries.load(str(LOW)) as (src, dst): dst.objects = src.objects
    low = {o.name[9:]: o for o in dst.objects}; [s.collection.objects.link(o) for o in low.values()]; fine = fine_objects(); fn = dict(marble=stone.marble(), apron=stone.apron(), pedestal=stone.LOWER, carving=stone.LOWER, column=stone.COLUMN, figures=stone.COLUMN, capital=stone.COLUMN, dome=stone.bronze(), wreath=stone.bronze(), letters=stone.paint())
    # normals at half size, but the palms and devices of the arms need the full one
    px = int(SHEETS[sheet] * scale) // (1 if what == 'colour' or (sheet, what) == ('low', 'normal') or (sheet, what) == ('high', 'normal') else 2); img = bpy.data.images.new('bake', px, px, float_buffer=True, is_data=True); img.pixels.foreach_set(np.full(px * px * 4, -1, 'f4')); made = {}
    def mat(o):
        if fn[o] not in made: m = stone.tree(o, fn[o], what); n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n; made[fn[o]] = m
        return made[fn[o]]
    for o in low:
        if OBJ[o] == sheet:
            for ob in [low[o]] + fine.get(o, []): ob.data.materials.clear(); ob.data.materials.append(mat(o))
    for o in {'carving', 'figures', 'capital', 'wreath'} & set(low): low[o].hide_render = True      # their fine meshes stand there instead
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = samples; s.cycles.use_denoising = False; b = r.bake; b.margin = 0; b.use_clear = False; b.normal_space = 'TANGENT'; b.cage_extrusion = .02; b.max_ray_distance = .06; kind = 'NORMAL' if what == 'normal' else 'EMIT'
    for o in [o for o in OBJ if OBJ[o] == sheet]:
        b.cage_extrusion = .012 if o == 'capital' else .02; t = low[o]; t.hide_render = False; src = fine.get(o, []) + ([low[WALL[o]]] if o in WALL else []) if o in fine else []; bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in src]; t.select_set(True); bpy.context.view_layer.objects.active = t; b.use_selected_to_active = bool(src); t.data.uv_layers.active = t.data.uv_layers['UVMap']
        bpy.ops.object.bake(type=kind); t.hide_render = o in fine; print('  baked', o, round(time.time() - t0), 's', flush=True)
    a = np.empty(px * px * 4, 'f4'); img.pixels.foreach_get(a); a = a.reshape(px, px, 4)[::-1, :, :3]
    lost = float((np.abs(a - (.5 if what == 'normal' else 0)) < 1e-5).all(-1).mean()); assert lost < .02, f'{sheet} {what}: {lost:.0%} of the picture is empty, the GPU ran out of memory; bake it again'      # Cycles only logs that and goes on
    if what == 'normal' and sheet in ('low', 'high'): a[(a[..., 2] > -.5) & (a[..., 2] < .56)] = -1; a[..., 2] = np.where(a[..., 2] > -.5, np.maximum(a[..., 2], .64), a[..., 2])      # deep grooves: a normal that points back into the stone shows as a black speck; `tex` fills it from its neighbours
    np.save(CACHE / f'bake_{sheet}_{what}.npy', a.astype('f2')); w = a.min(-1) >= -.5; print(sheet, what, px, 'px, covered', round(float(w.mean()), 2), 'mean', a[w].mean(0).round(3), round(time.time() - t0), 's', flush=True)

def fill(c, w):
    """Spread the picture into the empty pixels between islands (weight 0)."""
    here = c / np.maximum(w, 1e-6)
    if len(c) <= 4: return here
    half = lambda x: x.reshape(len(x) // 2, 2, -1, 2, x.shape[-1]).sum((1, 3)); up = fill(half(c), half(w)).repeat(2, 0).repeat(2, 1); return np.where(w > 0, here, up)
srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)

def save_tex(name, a, q, color):
    import OpenImageIO as oiio
    a = srgb(a) if color else a; b = np.ascontiguousarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); TEX.mkdir(exist_ok=True); p = TEX / f'{name}.webp'; spec = oiio.ImageSpec(b.shape[1], b.shape[0], 3, 'uint8'); spec.attribute('Compression', f'webp:{q}'); o = oiio.ImageOutput.create(str(p))
    assert o and o.open(str(p), spec), oiio.geterror(); o.write_image(b); o.close(); print(' ', p.name, b.shape[:2], round(p.stat().st_size / 1e6, 2), 'MB', flush=True)

TILE_Q = 66, 60
QUALITY = dict(apron=(66, 74), low=(64, 60), high=(64, 52), dark=(88, 85))      # colour, normal
def step_tex():
    a = np.load(CACHE / 'bake_marble_colour.npy').astype('f4'); w = (a.min(-1, keepdims=True) >= -.5).astype('f4'); save_tex('marble_shade', fill(np.where(w > 0, a, 0), w), 72, False)
    for k in 'ab': z = np.load(CACHE / f'marble_{k}.npz'); save_tex(f'marble_{k}_colour', z['c'][::-1].astype('f4'), TILE_Q[0], True); n = z['n'][::-1].astype('f4'); n = n.reshape(len(n) // 2, 2, -1, 2, 3).mean((1, 3)); save_tex(f'marble_{k}_normal', n * .5 + .5, TILE_Q[1], False)
    for sh in SHEETS:
        if sh == 'marble': continue
        for what in ('colour', 'normal', 'rough'):
            a = np.load(CACHE / f'bake_{sh}_{what}.npy').astype('f4'); w = (a.min(-1, keepdims=True) >= -.5).astype('f4'); a = fill(np.where(w > 0, a, 0), w)
            if what == 'rough': a = a.reshape(len(a) // 2, 2, -1, 2, 3).mean((1, 3)) if len(a) > 1024 else a; a = np.stack([np.ones_like(a[..., 0]), a[..., 1], np.zeros_like(a[..., 0])], -1)
            if what == 'colour': c = a[w[..., 0] > 0]; print(sh, 'mean', c.mean(0).round(3), 'blue / red', round(float(c[:, 2].mean() / c[:, 0].mean()), 2))
            save_tex(f'{sh}_{what}', a, 70 if what == 'rough' else QUALITY[sh][what == 'normal'], what == 'colour')
