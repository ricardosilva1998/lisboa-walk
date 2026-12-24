# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Mosteiro dos Jerónimos, the whole outside.
python3 tools/slot.py blender -b --factory-startup -P parts/jeronimos/build.py                       near version: part.blend, church.glb, wing.glb
python3 tools/slot.py blender -b --factory-startup -P parts/jeronimos/build.py -- --far              far version: far.blend, far.glb (same shapes, coarser, one small picture)
--only nave,bay...  just these pieces, into test.blend, no glb (for looking at shapes)"""
import math, pathlib, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from kit import FAR, L, Mesh, south, west, stand
import kit, wing, church, portal, ground, stains, mesh as K, mats, paint
ONLY = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else []
NAME = 'test' if ONLY else 'far' if FAR else 'part'; TEX = HERE / 'tex'
PLACE = Matrix.Translation((-6156.4, 87.3, 0)) @ Matrix.Rotation(math.radians(-.28), 4, 'Z')          # the frame of cams.py

def materials():
    M = {}; m = lambda n, **k: M.setdefault(n, mats._material('jeronimos_' + n, tex=TEX, **k))
    if FAR: m('stone', img='far', rough=.92, tint=True); m('plain', rough=.85, tint=True); return M
    for n, r in dict(ashlar=.90, dressed=.85, worn=.88, carved=.88, relief=.86, plaster=.9, paving=.80, grass=.95, door=.5).items(): m(n, img=n, rough=r, tint=True)
    m('figure', rough=.85, tint=True); m('asphalt', img='asphalt', rough=.9, tint=True); m('hedge', img='hedge', rough=.9, tint=True); m('kerb', img='dressed', rough=.85, tint=True); m('cube', rough=.6, tint=True); m('steel', col=(.55, .56, .57), rough=.35, metal=1)
    m('tile', img='canal_new', rough=.85, tint=True); m('leaded', img='leaded', rough=.22, tint=True); m('glass', col=(.022, .025, .028), rough=.07); m('white', col=(.62, .61, .57), rough=.5); m('iron', col=(.025, .027, .03), rough=.55); m('red', col=(.15, .022, .018), rough=.5); m('bronze', col=(.09, .13, .10), rough=.55, metal=.5)
    for n in ('soak', 'crust', 'rust'): r = m(n, img=n, rough=.95); nt = r.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t.image.alpha_mode = 'CHANNEL_PACKED'; nt.links.new(t.outputs['Alpha'], nt.nodes['Principled BSDF'].inputs['Alpha']); r.surface_render_method = 'BLENDED'
    return M
def autouv(mat):
    s = paint.SIZE.get(dict(kerb='dressed', cube='worn').get(mat, mat), 2.)
    def f(c, n):
        """Upright faces: along the wall and up, whatever way the wall looks; flat ones from above."""
        h = np.hypot(n[:, 0], n[:, 1]); t = np.c_[-n[:, 1], n[:, 0]] / np.maximum(h, 1e-6)[:, None]; flat = np.abs(n[:, 2]) > .75; u = (c[:, :2] * t).sum(1); return np.where(flat[:, None], c[:, :2], np.c_[u, c[:, 2]]) / s
    return f
PLAIN = dict(glass=(.035, .038, .042), leaded=(.05, .052, .055), red=None, white=(.6, .6, .56), iron=(.04, .04, .045), bronze=(.1, .13, .1), door=None, tile=None, plaster=None, grass=None, paving=None)
CORNERS = dict(portal=1., lobby=1., buttress=.9, nave=.8, tower=.8, west=.8, bay=.7, end=.7, pavilion=.6)      # big pieces that get shade in their corners, and how much
def small(m):
    """Ornament: faces under 2 dm2 on softly shaded or tiny shapes. They go into a mesh of their own, without room in the light map, and share their points."""
    v = np.array(m.v, float); out = []
    for f, s in zip(m.f, m.s): p = v[f[:4]]; a = np.linalg.norm(np.cross(p[2] - p[0], p[-1] - p[1])) / 2 if len(f) > 3 else np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2; out.append(a < (.05 if s else .012))
    return out
def oblique(name):
    """One slanted projection for ornament: never flat on any common direction, so neighbouring faces keep one point between them. The portals' lie closer to the way they face, or the stone would be drawn out into streaks on the figures."""
    a, b = dict(portal=(.94, .34), lobby=(.34, .94)).get(name, (.62, .78))
    def f(mat): s = paint.SIZE.get(mat, 2.); return lambda c, n: np.c_[c[:, 0] * a + c[:, 1] * b, c[:, 2] + .35 * (c[:, 0] * b - c[:, 1] * a)] / s
    return f
def simple(m):
    """Far: two materials, colours in the vertices."""
    c = np.array(m.t, float)
    for f, a in zip(m.f, m.m):
        if PLAIN.get(a) and m.t[f[0]] == (1, 1, 1):
            for i in f: c[i] = PLAIN[a]
    m.t = [tuple(x) for x in c]; m.m = ['plain' if a in PLAIN else 'stone' for a in m.m]; return m
def weather(ob, cell, mottle=.0):
    """Cut big faces small enough to carry slow changes of tone, then tint: clouds, damp foot."""
    me = ob.data
    if cell:
        bm = bmesh.new(); bm.from_mesh(me); co = np.array([v.co[:] for v in bm.verts])
        for ax in range(3):
            for k in np.arange(math.floor(co[:, ax].min() / cell) + .5, co[:, ax].max() / cell) * cell:
                n = [0, 0, 0]; n[ax] = 1; p = [0, 0, 0]; p[ax] = k + .137; big = [f for f in bm.faces if f.calc_perimeter() > 4 * cell and min(v.co[ax] for v in f.verts) < p[ax] < max(v.co[ax] for v in f.verts)]
                if big: bmesh.ops.bisect_plane(bm, geom=[*{v for f in big for v in f.verts}, *{e for f in big for e in f.edges}, *big], dist=1e-4, plane_co=p, plane_no=n)
        bm.to_mesh(me); bm.free()
    a = me.color_attributes.get('Col')
    if not a: return
    c = np.empty(len(me.vertices) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4)
    for i, v in enumerate(me.vertices):
        p = v.co; b = noise.noise(p * .16) + .5 * noise.noise(p * .41 + Vector((9, 3, 1))); d = noise.noise(p * .9 + Vector((2, 7, 5))); k = 1 + .055 * b + .035 * d - .12 * max(0, b * .7 + d * .5 - .30) + mottle * noise.noise(p * .55 + Vector((4, 8, 2))); w = max(0., -v.normal.z) + .35 * max(0., 1 - (p.z + 5.95) / 4)      # w: light thrown up by the warm ground
        c[i, :3] *= (k, k * (1 - .02 * min(w, 1)), k * (1 - .05 * b - .03 * d - .07 * min(w, 1)))
        if mottle: q = noise.noise(p * .11 + Vector((1, 8, 3))) + .7 * noise.noise(p * .33); g = min(1., max(0., q * 1.6)); c[i, :3] *= (1 - .30 * g, 1 - .14 * g, 1 - .24 * g); c[i, :3] *= 1 + .28 * max(0., noise.noise(p * .9 + Vector((6, 2, 9))))      # roofs: brown-grey weathered fields, single newer tiles
    me.color_attributes.remove(a); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', np.clip(c, 0, 1).ravel()); me.color_attributes.active_color = a
def hollows(ob, tree, n, dirt=1., reach=.55, narrow=False, r=np.random.default_rng(7)):
    """Ornament gets darker and warmer where little sky reaches it: n rays up to `reach` metres from every point; dirt: how strongly; narrow: only points of mouldings and reveals (all their faces under 60 cm wide), as a dark point on a plain wall would smear over metres."""
    me = ob.data; k = len(me.vertices); co, no, c = [np.empty(k * j, np.float32) for j in (3, 3, 4)]; me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', no); a = me.color_attributes['Col']; a.data.foreach_get('color', c); co, no, c = co.reshape(-1, 3), no.reshape(-1, 3), c.reshape(-1, 4); D = r.normal(size=(64, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; free = np.ones(k); go = np.ones(k, bool)
    if narrow:
        for f in me.polygons:
            p = co[list(f.vertices)]; w = f.area * (2 if len(p) == 3 else 1) / max(np.linalg.norm(p - np.roll(p, 1, 0), axis=1).max(), 1e-6)
            if w > .6: go[list(f.vertices)] = False
    for i in np.where(go)[0]:
        N = no[i]; P = Vector(co[i] + N * .006); s = 0.
        for d in D[(i * 7 + np.arange(n) * 5) % 64]:
            d = d * .92 + N; h = tree.ray_cast(P, Vector(d), reach)[3]; s += 1. if h is None else h / reach * .5
        free[i] = s / n
    f = np.round((.50 + .50 * np.clip(free * 1.15, .1, 1)) * 24) / 24; c[:, :3] = np.round(c[:, :3] * np.c_[f ** .93, f, f ** 1.08] ** dirt * 32) / 32; a.data.foreach_set('color', c.ravel())      # in steps: equal colours pack better
def main():
    if not (FAR and (TEX / 'far_c.webp').exists()): paint.paint()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    top = bpy.data.collections.new('jeronimos'); bpy.context.scene.collection.children.link(top); M = materials(); made, tris, group = [], {}, {}
    def finish(m, name, cell):
        if FAR: simple(m)
        for b in [b for b in dict.fromkeys(m.m) if b not in M]: raise KeyError(b)
        tree = None if FAR else BVHTree.FromPolygons([tuple(q) for q in m.v], [tuple(q) for q in m.f]); n = 0; obs = []; it = iter([] if FAR else small(m)); parts = {'': m} if FAR else m.split(lambda a, c: '_carving' if next(it) else '')
        for k, q in parts.items():
            ob = K.build(q, 'jeronimos_' + name + k, top, M, oblique(name) if k else autouv, lightmap=False); weather(ob, 0 if FAR or k else cell, .45 if 'roofs' in name else 0.); tree and (k or name in CORNERS) and name not in ('looks', 'things') and hollows(ob, tree, 14, .8 if k else CORNERS[name], .55 if k else .9, not k and name != 'buttress'); made.append(ob); ob.data.calc_loop_triangles(); n += len(ob.data.loop_triangles); obs.append(ob)
        tris[name] = n; return obs
    def piece(name, *fns, cell=1.8, file='church'):
        if ONLY and name not in ONLY: return
        m = Mesh(); [f(m) for f in fns]; 
        for ob in finish(m, name, cell): ob.matrix_world = PLACE; group[ob] = file
    def place(name, fn, at, plan=False, cell=1.8, file='wing'):
        if ONLY and name not in ONLY: return
        s = Mesh(); fn(s); m = s if plan else south(Mesh(), s)
        if FAR:                                                       # one mesh: the page joins everything anyway, and the tones differ from copy to copy
            t = Mesh()
            for u, v, z, k in at: c = Mesh(); c.join(m); c.v = [(a * k + u, b + v, h + z) for a, b, h in m.v]; c.f = [f[::-1] for f in c.f] if k < 0 else c.f; t.join(c)
            ob, = finish(t, name, 0); ob.matrix_world = PLACE; group[ob] = file; return
        obs = finish(m, name, cell); tris[name] = f'{tris[name]} x {len(at)}'
        for ob, (i, (u, v, z, k)) in ((a, b) for a in obs for b in enumerate(at)):
            o = ob if not i else bpy.data.objects.new(f'{ob.name}_{i}', ob.data); i and top.objects.link(o); o.matrix_world = PLACE @ Matrix.Translation((u, v, z)) @ Matrix.Diagonal((k, 1, 1, 1)); group[o] = file
    wing.wing(place); piece('west_end', lambda m: (lambda t: (wing.west_end(t), west(m, t, -94.2, 5.9)))(Mesh()), file='wing'); piece('roofs', wing.roofs, cell=1.7, file='wing')
    church.church(piece)
    if FAR: piece('portal', portal.far)
    else: piece('portal', portal.near, file='portal'); piece('portal_plain', portal.far); piece('floor', ground.floor, cell=0, file='floor'); piece('things', ground.things, file='wing'); piece('stains_wing', stains.wing, cell=0, file='wing'); piece('stains_church', stains.church, cell=0); piece('looks', lambda m: [m.add([(150, 5, -9), (150.01, 5, -9), (150, 5.01, -9)], [[0, 1, 2]], a) for a in M if a != 'asphalt'], cell=0)      # one speck of every material inside the church: church.glb carries all pictures, near.js lends them to wing and portals by name
    n = sum(t if isinstance(t, int) else eval(t.replace('x', '*')) for t in tris.values()); print('TRIS', n, tris); assert not FAR or ONLY or n <= 30000, 'far version too heavy'
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'{NAME}.blend'), compress=True)
    if ONLY: return
    for file in ['far'] if FAR else sorted(set(group.values())):
        for o in top.objects: o.select_set(FAR or group[o] == file)
        if FAR:
            for o in top.objects: o.data.transform(o.matrix_world); o.matrix_world = Matrix(); o.data.update()
            bpy.context.view_layer.objects.active = top.objects[0]; bpy.ops.object.join(); top.objects[0].name = 'jeronimos_far'      # one mesh, two draw calls
        bpy.ops.export_scene.gltf(filepath=str(HERE / f'{file}.glb'), use_selection=True, export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP' if file in ('far', 'church', 'floor') else 'NONE', export_image_quality=84, export_tangents=False, export_vertex_color='ACTIVE'); print('GLB', file, round((HERE / f'{file}.glb').stat().st_size / 1e6, 2), 'MB')
if __name__ == '__main__': main()
