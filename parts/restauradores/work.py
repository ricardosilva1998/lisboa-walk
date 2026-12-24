# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Puts a front of this folder together: shapes -> objects -> place in the city -> <name>/part.blend, <name>.glb or, with --far, <name>_far.glb, and test pictures in the same run.
A building file draws in front coordinates (o out of the wall, y to the right seen from the street, z = city height) and ends with
    HOUSE = work.House('eden', PIECES, a=(x, y), b=(x, y), end=width in the drawing, back=metres the wall stands behind the line a-b, ground=lambda y: z, ledges=[z of every cornice], mats=extra)
    if __name__ == '__main__': HOUSE.main('front,door')
PIECES = {name: (function(m, iron, glass), cell size for the weathering, 0 = none)}. Look at the shapes without Blender first: dry.py <file name>."""
import math, os, pathlib, sys, time
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
HERE = pathlib.Path(__file__).resolve().parent
import paint
from shapes import FAR, Mesh
import mesh as K, mats

FARCOL = dict(dressed=(.60, .575, .53), ashlar=(.58, .55, .50), carved=(.52, .49, .45), wine=(.105, .016, .02), room=(.05, .05, .05), lamp=(.8, .75, .66), pole=(.45, .45, .43), roof=(.42, .38, .34), clock=(.7, .7, .68))      # light version: one painted-corner material for everything but glass; a building adds its own colours here (linear)
FARPIC = {}      # stone -> picture a light version keeps (station: its wall's courses)
STONE = {}       # stone -> another picture for this building (station: a paler stone than the shared one)
def materials(extra=None):
    """The shared ones; extra(m) adds a building's own with m(name, img=.. or col=.., rough=..). m(...) is not called for the light version, FARCOL counts there."""
    M = {}; m = lambda n, **k: M.setdefault(n, mats._material('rest_' + n, tex=HERE / 'tex', **k)); m('glass', col=(.020, .024, .026), rough=.05)
    if FAR: m('far', rough=.86, tint=True); [m('far_' + k, img=p, rough=.86, tint=True) for k, p in FARPIC.items()]
    else:
        [m(n, img=STONE.get(n, n), rough=.86, tint=True) for n in ('ashlar', 'dressed', 'carved')]
        m('wine', col=(.105, .016, .020), rough=.42); m('room', rough=.8, tint=True); m('lamp', col=(.8, .8, .8), emit=(1, .93, .82, 3.)); m('pole', col=(.45, .45, .43), rough=.5); m('roof', col=(.42, .38, .34), rough=.9)
        if extra: extra(m)
    for q in M.values(): q.use_backface_culling = True
    return M
def autouv(mat):
    s = paint.SIZE.get(mat, 1.)
    def f(c, n): a = np.abs(n).argmax(1)[:, None]; return np.where(a == 0, c[:, [1, 2]], np.where(a == 1, c[:, [0, 2]], c[:, [1, 0]])) / s
    return f
def weather(ob, cell, ground, ledges):
    """Cut big faces, then darken by place: damp foot, water under ledges, clouds; pale where rain washes."""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me)
    if cell:
        co = np.array([v.co[:] for v in bm.verts])
        for ax in (1, 2):
            for k in np.arange(co[:, ax].min() + cell * .6, co[:, ax].max(), cell):
                no = [0, 0, 0]; no[ax] = 1; p = [0, 0, 0]; p[ax] = k; big = [f for f in bm.faces if f.calc_perimeter() > 4 * cell and min(v.co[ax] for v in f.verts) < k < max(v.co[ax] for v in f.verts)]
                if big: bmesh.ops.bisect_plane(bm, geom=[*{v for f in big for v in f.verts}, *{e for f in big for e in f.edges}, *big], dist=1e-4, plane_co=p, plane_no=no)
        bm.to_mesh(me)
    bm.free(); a = me.color_attributes.get('Col')
    if not a: return
    c = np.empty(len(me.vertices) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); no = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
    for i, v in enumerate(me.vertices):
        o, y, z = v.co; b = noise.noise((y * .23, z * .31, o * .5)) + .5 * noise.noise((y * .7, z * .5, 3 + o)); s = noise.noise((y * 1.7, z * .12, 7.)); k = 1 + .10 * b
        for h in ledges: k -= .13 * max(0, 1 - (h - z) / 1.6) * max(0, s + .35) if z < h else 0
        k -= .16 * max(0, 1 - (z - ground(y)) / 1.3) + .10 * max(0, -no[i, 2]); c[i, :3] *= (k, k * (1 - .012 * max(0, 1 - k)), k * (1 - .10 * max(0, 1 - k)))
    a.data.foreach_set('color', np.clip(c, 0, 1.15).ravel())
def hollows(obs, reach=.30, rays=14, least=.42, brown=(.03, .10), clean=()):
    """Darken the hollows of fine carving (dirt and lost sky light): short rays from every vertex against the whole house. Points of big faces are left alone, their colour would smear over metres. brown: how much green and blue a dark hollow loses; clean: objects that cast this shade but get none."""
    V, F, k, done = [], [], 0, set(); bpy.context.view_layer.update()      # linked copies: where they stand counts, their one mesh is darkened once
    for ob in obs:
        me = ob.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); f = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', f); V.append(v.reshape(-1, 3)); F.append(f.reshape(-1, 3) + k); k += len(me.vertices)
        M = np.array(ob.matrix_world); V[-1] = (V[-1] @ M[:3, :3].T + M[:3, 3]).astype('f4')
    tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), all_triangles=True); r = np.random.default_rng(4); d = r.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    for ob, v in zip(obs, V):
        me = ob.data; a = me.color_attributes.get('Col')
        if not a or me.name in done or ob.name in clean: continue
        done.add(me.name)
        e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); l = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); far = np.zeros(len(v)); np.maximum.at(far, e[:, 0], l); np.maximum.at(far, e[:, 1], l)
        no = np.empty(len(v) * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3) @ np.linalg.inv(np.array(ob.matrix_world)[:3, :3]); no /= np.maximum(np.linalg.norm(no, axis=1), 1e-9)[:, None]; c = np.empty(len(v) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4)
        most = np.clip((.22 - far) / .14, 0, 1)                             # a darkened point stains its whole faces: all of it up to 8 cm, nothing from 22 cm
        for i in np.nonzero(most)[0]:
            n = no[i]; o = Vector(v[i] + n * .004); s = 0.
            for q in d + n * 1.02:                                            # cosine spread round the normal
                h = tree.ray_cast(o, Vector(q), reach)[3]
                if h is not None: s += 1 - h / reach
            c[i, :3] *= (g := 1 - most[i] * (1 - max(least, 1 - 1.25 * s / rays)), g * (1 - brown[0] * (1 - g)), g * (1 - brown[1] * (1 - g)))
        a.data.foreach_set('color', c.ravel())
def shapes_of(f):
    m, iron, glass = Mesh(), Mesh(), Mesh(); f(m, iron, glass); r = [(k, q) for k, q in (('', m), ('_iron', iron), ('_glass', glass)) if q.f]
    if FAR:
        for _, q in r:
            mat = {i: k for face, k in zip(q.f, q.m) for i in face}; q.t = [c if mat.get(i, 'glass') == 'glass' else tuple(a * b / (.868 if mat[i] in FARPIC else 1) for a, b in zip(c, FARCOL[mat[i]])) for i, c in enumerate(q.t)]
            q.m = [k if k == 'glass' else 'far_' + k if k in FARPIC else 'far' for k in q.m]
    return r
def look(name, views):
    """Test pictures cache/<name>-<view>.jpg. A fresh Blender takes over this process: the build's memory is free again, the place in the queue stays. Nothing after this call runs."""
    sys.stdout.flush(); B = bpy.app.binary_path; os.execv(B, [B, '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(HERE / 'preview.py'), '--', '--out', str(HERE / f'cache/{name}-'), '--scene', name, '--views', views])
class House:
    def __init__(s, name, pieces, a, b, end, ground, ledges=(), back=0., mats=None, hollow={}): s.hollow = hollow; s.name, s.pieces, s.a, s.b, s.end, s.ground, s.ledges, s.back, s.mats = name, pieces, a, b, end, ground, ledges, back, mats
    def dry(s): [K.build(q, n + k) for n, (f, _) in s.pieces.items() for k, q in shapes_of(f)]      # shapes only, for a check without Blender
    def world(s, ob):
        (ax, ay), (bx, by) = s.a, s.b; l = math.hypot(bx - ax, by - ay); d = ((bx - ax) / l, (by - ay) / l); k = l / s.end
        ob.data.transform(Matrix(((d[1], d[0] * k, 0, ax - d[1] * s.back), (-d[0], d[1] * k, 0, ay + d[0] * s.back), (0, 0, 1, 0), (0, 0, 0, 1)))); ob.data.update()
    def main(s, views):
        t0 = time.time(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; top = bpy.data.collections.new(s.name); bpy.context.scene.collection.children.link(top); M = materials(s.mats); n = 0
        for name, (f, cell) in s.pieces.items():
            for k, q in shapes_of(f):
                ob = K.build(q, f'{name}{k}' if name.startswith('brand_') else f'{s.name}_{name}{k}', top, M, autouv, lightmap=s.name == 'station' and not FAR and k == '')      # a place of the shared walk has no baked light
                if not k: weather(ob, 0 if FAR else cell, s.ground, s.ledges)
                s.world(ob); ob.data.calc_loop_triangles(); t = len(ob.data.loop_triangles); n += t; print(f'{ob.name:24s}{t:8d}')
        if not FAR: t1 = time.time(); hollows([o for o in top.objects if 'glass' not in o.name], **s.hollow); print('hollows', round(time.time() - t1), 's')
        out = HERE / f"{s.name}{'_far' if FAR else ''}.glb"; print('TRIANGLES', n, 'seconds', round(time.time() - t0)); (HERE / s.name).mkdir(exist_ok=True)
        if not FAR: bpy.ops.wm.save_as_mainfile(filepath=str(HERE / s.name / 'part.blend'), compress=True)
        bpy.ops.export_scene.gltf(filepath=str(out), export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); print('GLB', round(out.stat().st_size / 1e6, 2), 'MB')
        if not FAR and '--nolook' not in sys.argv: look(s.name, views)
