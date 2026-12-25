# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground: streets and squares cut out of the simple city's surface (plan.py), the planked slope into the Tagus, the dry dock, the small dock's walls, quay walls, tram rails, the round bench."""
import base, tiles
from base import *
G = np.load(HERE / 'cache/ground.npz'); KINDS = [str(k) for k in G['kinds']]; EAST = 'slope' in G.files      # slope into the Tagus, both docks, beach, round bench: only in the half east of x -465 (parts/ribeira_das_naus, which uses this script with its own ground)
MAT = dict(asphalt=('asphalt', (1, 1, 1)), road=('asphalt', (1, 1, 1)), sett=('sett', (1, 1, 1)), tram=('sett', (.92, .92, .95)), tram_up=('sett', (.92, .92, .95)), rail=('gravel', (.7, .66, .62)), ballast=('gravel', (.75, .72, .7)), steps=('cobble', (1, 1, 1)), lane=('sett', (1.1, 1.08, 1.05)), square=('paving', (1, 1, 1)), pavement=('paving', (1, 1, 1)),
    path=('asphalt', (1.25, 1.2, 1.12)), green=('grass', (1, 1, 1)), block=('paving', (.95, .95, .95)), quay=('cobble', (.95, .95, .95)), stone=('stone', (.86, .85, .82)), black=('black', (.55, .55, .57)), pit=('gravel', (.30, .26, .22)), slabs=('cobble', (1, 1, 1)), pink=('pink', (1, 1, 1)), knots=('knots', (1, 1, 1)))
def floor(m):
    T, K = (G['T0'], G['K0']) if FAR else (G['T'], G['K'])
    for i in np.unique(K):
        if KINDS[i] == 'sand': continue
        t = T[K == i].astype(float); mat, tint = MAT[KINDS[i]]; v, ix = np.unique(t.reshape(-1, 3).round(3), axis=0, return_inverse=True); f = ix.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; w, size = math.radians(-18 if mat == 'knots' else 27), 2.7 if mat == 'knots' else 3.; uv = None if mat not in ('knots', 'paving', 'black') else (np.c_[v[:, 0] * math.cos(w) + v[:, 1] * math.sin(w), v[:, 1] * math.cos(w) - v[:, 0] * math.sin(w)] / size).tolist(); m.add(v.tolist(), f.tolist(), mat, tint=tint, uv=uv)      # the knots stand square to the pedestal, the rows of stones run slanting through the pattern (photo c15)
def beach(m):
    """Sand below the quay. Tones like the neighbour's beach (parts/comercio/build.py, wet and patchy): darker and green towards the water at -10."""
    t = (G['T0'][G['K0'] == KINDS.index('sand')]).astype(float); v, ix = np.unique(t.reshape(-1, 3).round(3), axis=0, return_inverse=True); f = ix.reshape(-1, 3); w = np.clip((-9.0 - v[:, 2]) / .8, 0, 1); w = (w * w * (3 - 2 * w))[:, None]
    q = sum(np.sin(v[:, 0] * a + v[:, 1] * b_ + c) for a, b_, c in ((.11, .05, 0), (-.07, .16, 2), (.23, -.19, 4), (.31, .37, 1), (-.52, .29, 5))); c = np.clip(1 + .028 * q, .85, 1.1)[:, None] * (1 + w * (np.array([.44, .46, .33]) - 1))
    m.add(v.tolist(), [r for r in f.tolist() if len(set(r)) == 3], 'beach', tint=c, uv=(v[:, :2] / 6).tolist())
def rails(m):
    """Grooved rails, level with the street: a bright head and the dark groove inside it."""
    if FAR: return
    a = 0
    for b in G['cuts']:
        p = G['rails'][a:b]; a = b
        if len(p) < 2: continue
        t = np.gradient(p[:, :2], axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
        for o, w, mat, h in ((0, .055, 'paint', .005), (.05, .042, 'dark', .003)):
            q = [np.c_[p[:, :2] + n * (o + s * w / 2), p[:, 2] + h] for s in (-1, 1)]; strip(m, q[1].tolist(), q[0].tolist(), mat, tint=(.17, .17, .175))
TOP = -823.2          # the drop behind the promenade
PROFILE = [(-822.55, None), (-823.2, None), (-823.2, -.46), (-825.9, -.60), (-825.9, -.97), (-831.2, -1.66), (-834.2, -2.10), (-837.0, -2.52), (-846.5, -4.6)]      # y, height below the promenade: two seats, then the planks run into the water (photos p731, p732, laser)
def slope(m):
    S = G['slope']; x, z = S[:, 0], S[:, 2]; z = np.where(np.isfinite(z), z, np.nanmedian(z)); zz = np.interp(x, x[::12], z[::12]); i = np.unique(np.r_[0:len(x):L(2, 21), len(x) - 1]); x, z, zz = x[i], z[i], zz[i]      # the last one always: without it the steps ended at x -220 in the light version and for the feet
    at = lambda y, d: [(a, y, (b if y > TOP + .1 else c) if d is None else c + d) for a, b, c in zip(x, z, zz)]
    mats_ = ['slabs', 'stone', 'planed', 'stone', 'planed', 'planed', 'wet', 'wet']; tint = [(1, 1, 1), (.95, .95, .92), (1.02, 1, .97), (.95, .95, .92), (1, 1, 1), (.46, .49, .40), (.26, .30, .20), (.18, .22, .15)]
    for i in range(len(PROFILE) - 1): strip(m, at(*PROFILE[i + 1]), at(*PROFILE[i]), mats_[i], tint=tint[i])
    if FAR: return
    for y, d, w in ((-823.2, 0, .42), (-825.9, -.60, .42)):                       # coping stones of the two seats
        for a, b, c in zip(x[::1], x[1::1], zz): box_(m, a + .004, b - .004, y - .03, y + w, c + d - .10, c + d + .02, 'stone', (.98, .97, .94))
    for y in (-828.9, -832.6):                                                      # pale guide strips along the slope
        d = np.interp(-y, [825.9, 831.2, 837.0], [-.97 * -1, 1.66, 2.52]); [box_(m, a + .003, b - .003, y - .13, y + .13, c - d - .1, c - d + .035, 'stone', (1.02, 1, .96)) for a, b, c in zip(x, x[1:], zz)]
def box_(m, x0, x1, y0, y1, z0, z1, mat, tint=(1, 1, 1)):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; m.add(v, [[4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], mat, tint=tint)
def sides(m):
    """End walls of the slope and quay walls: big limestone blocks down to below the river, darker at the tide."""
    S = G['slope'] if EAST else None
    for x, s in ((-430., 1), (-180., -1)) if EAST else ():
        z = float(np.nanmedian(S[:20, 2] if s > 0 else S[-20:, 2])); P = [(y, z + (d or 0)) for y, d in PROFILE]; top = [(x, y, z + .02) for y, _ in P]; bot = [(x, y, a - .05) for y, a in P]; strip(m, *((top, bot) if s > 0 else (bot, top)), 'slabs', tint=(.8, .79, .75))
    for (ax, ay, bx, by), (za, zb) in zip(G['coast'], G['cz']):
        za, zb = (za if np.isfinite(za) else zb), (zb if np.isfinite(zb) else za)
        if not np.isfinite(za): za = zb = -7.
        low = -10.6 if ay > -806 and ax > -200 else -12.; h = [max(za, zb), -8.7, -9.5, low]
        for i, t in enumerate(((.92, .9, .86), (.55, .54, .47), (.40, .41, .33))): z0 = (za, zb) if not i else (h[i], h[i]); m.add([(ax, ay, h[i + 1]), (bx, by, h[i + 1]), (bx, by, z0[1]), (ax, ay, z0[0])], [[0, 3, 2, 1]], 'slabs' if i < 2 else 'lichen', tint=t)
def dock_rings():
    """The dry dock's rim p with its heights z, the inward direction, the floor height at any point and the six rings of the three ledges (quay.py lays the stone courses on them)."""
    D = G['dock']; p = D[:, :2]; z = np.where(np.isfinite(D[:, 2]), D[:, 2], np.nanmedian(D[:, 2])); axis = np.array([-342.2, -752.]) - np.array([-316., -692.]); axis /= np.hypot(*axis); o = np.array([-316., -692.])
    t = np.gradient(p, axis=0); t[0] = p[1] - p[0]; t[-1] = p[-1] - p[-2]; t /= np.hypot(*t.T)[:, None]; inward = np.c_[-t[:, 1], t[:, 0]]; floor_ = lambda q: np.interp((q - o) @ axis, [-20, 68, 88], [-8.7, -8.6, -6.75])
    h = tiles.heights(G['T0'].astype(float), p - inward * .15); z = np.where(np.isfinite(h), h, z)      # the ground's own height at the rim: plan.py's misses most points, which left a slot open
    ring = lambda d, h: [(*(a + b * d), max(min(h, zz), f - .03)) for a, b, zz, f in zip(p, inward, z, floor_(p))]
    return p, z, inward, floor_, [ring(0, 9), ring(.02, -7.25), ring(1.1, -7.25), ring(1.12, -8.0), ring(2.1, -8.0), ring(2.12, -9)]
def dock(m):
    """Dry dock: three ledges of old limestone down to the floor, open to the south where a ramp climbs back. The walls here are the dark joints behind the blocks of quay.py."""
    p, z, inward, floor_, R = dock_rings()
    for i, tint in enumerate(((.80, .78, .72), (.92, .9, .85), (.7, .69, .62), (.86, .84, .78), (.62, .61, .54))): strip(m, R[i + 1], R[i], 'slabs', tint=tint if FAR or i % 2 else (.34, .32, .28))
    w = [*map(tuple, p), (-368.8, -777.4)]; import mathutils.geometry as mg      # the rim's points stop 40 cm before its last corner (plan.DOCK), which left a slit of up to 16 cm along the ramp
    a, b = np.array(w[-1]), np.array(w[0]); l = np.hypot(*(b - a)); out = np.array(((b - a)[1], -(b - a)[0])) / l; out = out if out @ (p.mean(0) - a) < 0 else -out; k = np.linspace(0, 1, 13); mouth = tiles.heights(G['T0'].astype(float), a + np.outer(k, b - a) + out * .2); assert np.isfinite(mouth).all(); w += [tuple(q) for q in (a + np.outer(k[1:-1], b - a))]      # the ramp's head meets the street: its floor was up to 31 cm lower there
    g = [(x, y) for x in np.arange(-370, -306, 4.) for y in np.arange(-790, -684, 4.)]; e = [(i, (i + 1) % len(w)) for i in range(len(w))]; V, _, Fc, *_ = mg.delaunay_2d_cdt([Vector(q) for q in w + g], e, [list(range(len(w)))], 1, 1e-3)
    V = np.array([v[:] for v in V]); near, along = (V - a) @ -out, (V - a) @ (b - a) / l / l; h = floor_(V); h = h + np.clip(1 - near / 5, 0, 1) * (np.interp(along, k, mouth) - .01 - h); m.add(np.c_[V, h].tolist(), [list(f) for f in Fc], 'slabs', tint=(.56, .54, .48), uv=((V @ np.array([[.40, -.917], [.917, .40]])) / 3).tolist())
def bench(m):
    """Round stone bench on the platform (OSM w678715650)."""
    if FAR: return
    n = L(56, 20); w = np.linspace(0, math.tau, n + 1); z = -7.25; r = [(6.45, 0), (6.45, .44), (7.1, .44), (7.1, 0)]; q = [[(-451.8 + a * math.cos(t), -824.3 + a * math.sin(t), z + h) for t in w] for a, h in r]; [strip(m, q[i + 1], q[i], 'stone', tint=(1, .98, .94)) for i in range(3)]
def stairs(m):
    """The five station steps for the feet; the picture has them in station.py (steps, middle, block)."""
    import station as S; flights = ((-8.12, 8.12, .30, 0), *((s * S.BLOCK - 2.25, s * S.BLOCK + 2.25, .55, .34) for s in (-1, 1)))
    S.place(lambda q: [S.plate2(q, -1.6, o + i * .34, y0 - i * side, y1 + i * side, S.SILL - i * .16, 'stone', (1, 1, 1)) for y0, y1, o, side in flights for i in range(5)])(m)
from mathutils import Vector
def water(m):
    """Still water of the small dock, 1.2 m above the river: parts/river has one level only and asks for a mesh named caldeirinha."""
    m.add([(x, y, -8.82) for x, y in ((-179.3, -805.4), (-123.8, -805.4), (-123.8, -759.9), (-130.3, -759.9), (-130.3, -756.), (-172.3, -756.), (-172.3, -759.2), (-178., -759.2))], [list(range(8))], 'dockwater')
def pieces(b):
    kw = dict(lightmap=False, far='ground'); feet = []
    if EAST: b.piece('caldeirinha', water, cell=0, weather=False, lightmap=False)
    for ob in filter(None, (b.piece('ground_floor', floor, rails, cell=5., merged=True, **kw), b.piece('ground_slope', *([slope] if EAST else []), sides, cell=5., **kw), *([b.piece('ground_dock', dock, cell=3., **kw), b.piece('ground_beach', beach, cell=0, weather=False, **kw), b.piece('ground_bench', bench, cell=0, weather=False, **kw)] if EAST else []))):
        if FAR:                                                    # exact copy for the feet (floor.glb, never drawn); the one that is drawn is coarse: no kerb faces, kinds welded, small bumps gone
            import bmesh; w = bpy.data.objects.new(ob.name + '_walk', ob.data.copy()); b.top.objects.link(w); feet.append(w); bm = bmesh.new(); bm.from_mesh(ob.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) < .05 and max(v.co.z for v in f.verts) - min(v.co.z for v in f.verts) < .3], context='FACES'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.13); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.5), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'}); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free(); n = len(ob.data.polygons)
            if n > 5000: bpy.context.view_layer.objects.active = ob; ob.modifiers.new('coarse', 'DECIMATE').ratio = 5000 / n; bpy.ops.object.modifier_apply(modifier='coarse')
            ob.data.calc_loop_triangles(); b.tris[ob.name.removeprefix('cds_')] = [len(ob.data.loop_triangles), 1]; continue
        me = ob.data; u = me.uv_layers.new(name='lightmap'); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', ix); u.data.foreach_set('uv', ((co.reshape(-1, 3)[ix, :2] - (-845, -865)) / 760).ravel())        # seen from above: one sheet for the whole ground
        me.uv_layers.active = me.uv_layers['UVMap']
    if feet:
        w = b.piece('ground_stairs', stairs, cell=0, weather=False, **kw); feet.append(w); b.tris.pop('ground_stairs')
        for o in bpy.data.objects: o.select_set(o in feet)
        for o in feet:
            for q in [*o.data.color_attributes]: o.data.color_attributes.remove(q)
            for q in [*o.data.uv_layers]: o.data.uv_layers.remove(q)
        f = HERE / 'floor.glb'; bpy.ops.export_scene.gltf(filepath=str(f), use_selection=True, export_format='GLB', export_yup=True, export_normals=False, export_tangents=False); print('GLB', f.name, round(f.stat().st_size / 1e6, 2), 'MB', sum(len(o.data.polygons) for o in feet), 'faces'); [bpy.data.objects.remove(o) for o in feet]
