# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground (cut out of the simple city by place.py), tram rails and wires, dark stone of the square, drains; lamps and kiosk: lantern.py."""
import json
import base
from base import *
from mathutils import Matrix
import tiles
from lantern import kiosk, lamp_post, lamp_wall
G = np.load(HERE / 'cache/ground.npz'); T, K, KINDS = G['T'].astype(float), G['K'], tiles.INDEX['kinds']; LINES = np.split(G['rails'], G['cuts'][:-1]); WIRED = [l for l, on in zip(LINES, G['live']) if on]
S = json.loads((HERE / 'data/places.json').read_text()); ALLP = lambda k: [tuple(q) for q in S.get(k, [])]; WALLS, POSTS = [], []
MAT = dict(quay=('slabs', (1, 1, 1)),      # here: the slabs before the church
    asphalt=('asphalt', (1, 1, 1)), sett=('sett', (1, 1, 1)), tram=('sett', (.92, .92, .95)), rail=('sett', (.9, .9, .9)), ballast=('sett', (.9, .9, .9)), steps=('cobble', (1, 1, 1)), square=('paving', (1, 1, 1)), pavement=('paving', (1, 1, 1)), path=('paving', (.95, .93, .9)), green=('grass', (1, 1, 1)), block=('paving', (.95, .95, .95)), stone=('stone', (.86, .85, .82)))
FOUNTAIN, KIOSK = (-656.1, -493.0), (-636.3, -498.0); GREEN = (.012, .045, .030)
ground = lambda pts: tiles.heights(T, np.asarray(pts, float)[:, :2])
AREA = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) / 2; DRAIN = (K == KINDS.index('stone')) & (np.abs(AREA - .105) < .012)      # the simple city's gully covers at the kerb, two triangles of 0.35 by 0.6 m
def drains(m):
    """Cast-iron grates with six slots in place of the pale plates."""
    for t in T[DRAIN]: m.add(t.tolist(), [[0, 1, 2]], 'black', tint=(.9, .9, .9))      # not 'iron': low sun turns that white in the page
    if FAR: return
    q = T[DRAIN]; left = list(range(len(q)))
    while left:
        i = left.pop(0); mate = [j for j in left if (np.linalg.norm(q[i][:, None] - q[j][None], axis=2) < .01).any(1).sum() == 2]
        if not mate: continue
        j = mate[0]; left.remove(j); common = (np.linalg.norm(q[i][:, None] - q[j][None], axis=2) < .01); a = q[i][~common.any(1)][0]; c = q[j][~common.any(0)][0]; b, d = q[i][common.any(1)]
        if math.dist(a, b) < math.dist(a, d): b, d = d, b      # a to b: the long side
        for k in range(6):
            u = (.10 + .145 * k, .165 + .145 * k); at = lambda s, w: (a + (b - a) * s + (d - a) * w + [0, 0, .004]).tolist(); v = [at(u[0], .14), at(u[1], .14), at(u[1], .86), at(u[0], .86)]; up = np.cross(np.subtract(v[1], v[0]), np.subtract(v[3], v[0]))[2] > 0
            m.add(v, [[0, 1, 2, 3] if up else [3, 2, 1, 0]], 'dark', tint=(1, 1, 1))
def floor(m):
    q = np.load(HERE / 'cache/slivers.npz'); T_, K_ = np.concatenate([T[~DRAIN], q['T']]), np.concatenate([K[~DRAIN], q['K']])      # with the slivers along the border that nobody draws (slivers.py)
    for i in np.unique(K_):
        t = T_[K_ == i]; mat, tint = MAT[KINDS[i]]; v, ix = np.unique(t.reshape(-1, 3).round(3), axis=0, return_inverse=True); f = ix.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; w = math.radians(41)
        m.add(v.tolist(), f.tolist(), mat, tint=tint, uv=(np.c_[v[:, 0] * math.cos(w) + v[:, 1] * math.sin(w), v[:, 1] * math.cos(w) - v[:, 0] * math.sin(w)] / 3).tolist() if mat == 'paving' else None)
def apron(m):
    """80 cm of road from our edge under Cais do Sodré's (apron.py)."""
    q = np.load(HERE / 'cache/apron.npz')
    for v, k in zip(q['Q'], q['K']): mat, tint = MAT[KINDS[k]]; m.add(v.tolist(), [[0, 1, 2, 3]], mat, tint=tint)
def over(v, least):
    """Heights for a line along the points v that no crest of the road between two of them stands above."""
    z = np.fmax(ground(v), least); lift = np.max([np.nan_to_num(ground(v[:-1] + (v[1:] - v[:-1]) * u) - z[:-1] - (z[1:] - z[:-1]) * u) for u in (.2, .35, .5, .65, .8)] + [np.zeros(len(v) - 1)], 0); return z + np.maximum(np.r_[lift, 0], np.r_[0, lift])
def rails(m):
    """Two grooved rails, 0.9 m apart, level with the street."""
    if FAR: return
    for p in LINES:
        for _ in range(3): p = np.r_[p[:1], np.stack([.75 * p[:-1] + .25 * p[1:], .25 * p[:-1] + .75 * p[1:]], 1).reshape(-1, 3)[1:-1], p[-1:]]      # round bends instead of corners
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; q = np.linspace(0, s[-1], int(s[-1] / .4) + 2); p = np.c_[[np.interp(q, s, c) for c in p.T]].T
        t = np.gradient(p[:, :2], axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
        for e in (-1, 1):
            for o, w, mat, h in ((.45, .055, 'paint', .006), (.40, .042, 'dark', .004)): a, b = [np.c_[v, over(v, p[:, 2] - .05) + h] for v in (p[:, :2] + n * (e * o + s * w / 2) for s in (1, -1))]; strip(m, a.tolist(), b.tolist(), mat, tint=(.17, .17, .175))
def rays(m):
    """The dark stone of the square's paving (star.py) a little over the light floor."""
    if FAR: return
    q = np.load(HERE / 'cache/star.npz')['T'] + [0, 0, .018]; v, ix = np.unique(q.reshape(-1, 3).round(3), axis=0, return_inverse=True); f = ix.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; m.add(v.tolist(), f.tolist(), 'black', tint=(1.5, 1.5, 1.55))
def carpet(m): floor(m); drains(m); rays(m)      # both, for preview.py
def wires(m):
    """Contact wire 5.6 m over each track, cross wires from the poles."""
    for p in WIRED: tube(m, np.r_[p[:-1:3], p[-1:]] + [0, 0, 5.6], .007, 'dark', 3)
    ends = np.concatenate(WIRED)
    for x, y, z, w, k in ALLP('tram_pole'):
        d = np.hypot(ends[:, 0] - x, ends[:, 1] - y); q = ends[d.argmin()]; tube(m, [(x, y, z + 6.5), (q[0], q[1], q[2] + 5.62)], .02, 'paint', 5, tint=GREEN)
def pieces(b):
    import things as C                                             # lamps, poles and bollards of cais do sodre
    kw = dict(lightmap=False, far='ground'); fl = b.piece('ground_floor', floor, apron, drains, rails, rays, cell=5., **kw); kz = float(ground([KIOSK])[0])
    if FAR:
        import bmesh; w = bpy.data.objects.new('cds_ground_walk', fl.data.copy()); b.top.objects.link(w); bm = bmesh.new(); bm.from_mesh(fl.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) < .05 and max(v.co.z for v in f.verts) - min(v.co.z for v in f.verts) < .3], context='FACES'); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.1); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.2), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'}); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(fl.data); bm.free()
        fl.data.calc_loop_triangles(); b.tris['ground_floor'] = [len(fl.data.loop_triangles), 1]
        for o in bpy.data.objects: o.select_set(o is w)
        for l in (w.data.color_attributes, w.data.uv_layers): [l.remove(q) for q in [*l]]
        f = HERE / 'floor.glb'; bpy.ops.export_scene.gltf(filepath=str(f), use_selection=True, export_format='GLB', export_yup=True, export_normals=False, export_tangents=False); print('GLB', f.name, round(f.stat().st_size / 1e6, 2), 'MB', len(w.data.polygons), 'faces'); bpy.data.objects.remove(w)
    else:
        me = fl.data; u = me.uv_layers.new(name='lightmap'); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', ix); u.data.foreach_set('uv', ((co.reshape(-1, 3)[ix, :2] - (-790, -560)) / 360).ravel()); me.uv_layers.active = me.uv_layers['UVMap']
        for n, f in dict(tram_pole=C.tram_pole, bollard=C.bollard, lamp_post=lamp_post, lamp_wall=lamp_wall).items(): b.copies(n, f, ALLP(n), weather=False)
        b.piece('tram_wires', wires, cell=0, weather=False, lightmap=False)
    b.copies('kiosk', kiosk, [(*KIOSK, kz, 41.)], weather=False); POSTS.append((*KIOSK, 1.15, kz - .3, kz + 3))
