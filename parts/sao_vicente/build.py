# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds church and monastery of São Vicente de Fora from shape.py.
python3 tools/slot.py blender -b --factory-startup -P parts/sao_vicente/build.py -P parts/sao_vicente/view.py -- --far --shots a,b      light version far.glb with pictures; without --far: part.glb
Stone pictures are the Panteão's (parts/panteao/paint.py), trim Carmo's, tiles, plaster and paving Alfama's: run their paint scripts if tex/ is missing."""
import importlib.util, math, pathlib, sys, types
import bmesh, bpy, numpy as np
from mathutils import Matrix, Vector, noise
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE.parent / 'carmo')]; ways = sys.path[:]
spec = importlib.util.spec_from_file_location('carmo_build', HERE.parent / 'carmo/build.py'); cb = importlib.util.module_from_spec(spec); spec.loader.exec_module(cb); sys.path[:] = [str(HERE)] + ways + [p for p in sys.path if p not in ways]
import shape, mesh as K, mats
from kit import FAR, Mesh
STONE, TRIM, ALF = HERE.parent / 'panteao/tex', HERE.parent / 'carmo/tex', HERE.parent / 'alfama/tex'
cb.SIZE.update(stone=6., trim=2.2, niche=2.2, paving=3., dome=6., plaster=4., tile=3., terrace=3., roof=3., roofdark=3., wall=6., white=4., rubble=3., step=3., curb=2.2, cubes=cb.SIZE.get('cubes', 2.), yard=3., road=6., far=6.); cb.noise = types.SimpleNamespace(noise=lambda p: .45 * noise.noise(p))
FLAT = dict(red=(.12, .02, .02), figure=(.62, .59, .52), stone=(.68, .635, .555), trim=(.70, .66, .585), niche=(.40, .37, .32), dome=(.66, .61, .53), paving=(.44, .42, .38), glass=(.035, .037, .04), dark=(.03, .03, .03), wood=(.045, .025, .02), iron=(.03, .03, .033), railing=(.30, .30, .29), bronze=(.06, .05, .045), plaster=(.80, .775, .715), white=(.8, .8, .78), tile=(.235, .098, .058), roof=(.40, .36, .30), roofdark=(.16, .07, .045), terrace=(.46, .425, .36))
def materials():
    M = {}; m = lambda n, tex=STONE, **k: M.setdefault(n, mats._material('sao_vicente_' + n, tex=tex, **k))
    if FAR: m('far', img='far', rough=.85, tint=True); return M
    m('stone', img='stone', rough=.8, tint=True); m('dome', img='dome', rough=.8, tint=True); m('niche', tex=TRIM, img='dressed', rough=.85, tint=True); m('trim', tex=TRIM, img='dressed', rough=.8, tint=True); m('paving', tex=ALF, img='church_step', rough=.7, tint=True); m('terrace', tex=ALF, img='church_step', rough=.8, tint=True)
    m('red', col=(.10, .012, .014), rough=.45); m('figure', col=(.60, .57, .50), rough=.85, tint=True)
    m('plaster', tex=ALF, img='church_plaster', rough=.85, tint=True); [m(n, tex=ALF, img='se_tile', rough=.8, tint=True) for n in ('tile', 'roof', 'roofdark')]
    m('glass', col=(.028, .032, .036), rough=.08); m('dark', col=(.018, .018, .018), rough=.7); m('wood', col=(.035, .018, .014), rough=.5); m('iron', col=(.018, .019, .021), rough=.5); m('railing', col=(.03, .03, .033), rough=.5); m('white', col=(.72, .72, .70), rough=.5); m('bronze', col=(.05, .035, .028), rough=.55)
    return M
def materials_floor():
    M = {}; m = lambda n, tex=STONE, **k: M.setdefault(n, mats._material('sao_vicente_' + n, tex=tex, **k))
    m('terrace', tex=ALF, img='church_step', rough=.75, tint=True); m('wall', img='stone', rough=.9, tint=True); m('step', tex=ALF, img='church_step', rough=.7, tint=True); m('white', tex=ALF, img='church_plaster', rough=.85, tint=True); m('rubble', tex=TRIM, img='rubble', rough=.95, tint=True); m('curb', tex=TRIM, img='dressed', rough=.85, tint=True); m('cubes', tex=ALF, img='cubes', rough=.75, tint=True); m('yard', tex=TRIM, img='gravel', rough=.95, tint=True); m('road', tex=HERE.parent / 'jeronimos/tex', img='asphalt', rough=.92, tint=True)
    return M
def flat(m):
    """Light version: one material, the colours in the corners; what no one sees from 150 m (under 150 cm²) is left out."""
    c = np.array(m.t, float).reshape(-1, 3); out = Mesh()
    for f, a, s in zip(m.f, m.m, m.s):
        p = np.array([m.v[i] for i in f]); q = p - p[0]; n = np.cross(q[1:-1], q[2:]).sum(0); g = np.linalg.norm(n) / 2
        if g > .015: up = n[2] / g / 2; k = .62 if up < -.8 else 1.; out.add([m.v[i] for i in f], [list(range(len(f)))], 'far', s, [tuple(np.minimum(np.array(FLAT[a]) * c[i] * k / .7, 1)) for i in f])
    return out
def cut(ob, cell):
    """Large faces cut along a grid so that the corner colours can change slowly over a wall. Only faces over 1.5 cells are ever looked at (cb.weather looks at all: minutes)."""
    bm = bmesh.new(); bm.from_mesh(ob.data); big = [f for f in bm.faces if f.calc_area() > 1.5 * cell * cell]
    for ax in (0, 1, 2):
        n = Vector((0, 0, 0)); n[ax] = 1
        if not big: break
        lo, hi = min(v.co[ax] for f in big for v in f.verts), max(v.co[ax] for f in big for v in f.verts)
        for k in np.arange(math.floor(lo / cell) + .5, hi / cell) * cell + .137:
            hit = [f for f in big if min(v.co[ax] for v in f.verts) < k - .01 and max(v.co[ax] for v in f.verts) > k + .01]
            if not hit: continue
            s = set(hit); r = bmesh.ops.bisect_plane(bm, geom=[*{v for f in hit for v in f.verts}, *{e for f in hit for e in f.edges}, *hit], dist=1e-4, plane_co=n * k, plane_no=n)['geom']; new = {f for f in r if isinstance(f, bmesh.types.BMFace) and f.is_valid}
            big = [f for f in {*(f for f in big if f not in s), *new} if f.is_valid and f.calc_area() > 1.5 * cell * cell]
    bm.to_mesh(ob.data); bm.free()
def old(ob):
    """Grey-black crust where the rain stands: on and under the cornices of the church, on parapets and pinnacles; pale walls of the monastery only get streaks under belts and eaves (photo alfama-castle-1179). In the building's own frame."""
    me = ob.data; a = me.color_attributes['Col']; n = len(me.vertices); c = np.empty(n * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); p = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3); church = ob.name.endswith('church')
    for i, (u, v, z) in enumerate(p):
        west = 1. if u < -44 else .75; q = west * np.interp(z, [69.4, 70.2, 77.5, 80.9, 81.7, 82.6, 83.5, 84.7, 88.1, 89.4, 90.5, 91.7, 93.8, 95.9, 99.6, 101.], [.25, .08, .05, .30, .55, .35, .5, .35, .15, .35, .5, .45, .2, .12, .35, .4]) if church else np.interp(z, [66., 67.4, 67.8, 72.4, 73.6, 74.1, 74.3], [.0, .22, .05, .05, .22, .3, 0])
        if q > .03: g = .5 + 1.2 * noise.noise(Vector((u * .9, v * .9, z * .18))) + .6 * noise.noise(Vector((u, v, z)) * 1.1); c[i, :3] *= 1 - np.clip(q * np.clip(g, 0, 1.2), 0, .75) * np.array([.90, .95, 1.])
    a.data.foreach_set('color', c.ravel())
def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    M = materials(); col = bpy.data.collections.new('sao_vicente'); bpy.context.scene.collection.children.link(col); x, y, a = shape.PLACE; place = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'); tris = {}
    parts = {'all': [f for q in shape.PARTS.values() for f in q]} if FAR else shape.PARTS
    for name, fns in parts.items():
        m = Mesh(); [f(m) for f in fns]
        ob = K.build(flat(m) if FAR else m, f'sao_vicente_{name}', col, M, cb.autouv, lightmap=not FAR); FAR or cut(ob, 2.4); cb.weather(ob, 0, .7); FAR or old(ob); ob.data.transform(place); ob.data.update(); ob.data.calc_loop_triangles(); tris[name] = len(ob.data.loop_triangles)
    n = sum(tris.values()); print('TRIS', n, tris); name = 'far' if FAR else 'part'; save = [(name, col, n)]
    if FAR:                                                          # the ground goes with the light version: it stands before the near one
        fl = bpy.data.collections.new('sao_vicente_floor'); bpy.context.scene.collection.children.link(fl); m = Mesh(); G = materials_floor()
        for k, t in np.load(HERE / 'cache/floor.npz').items():
            c = dict(road=(.9, .9, .9), cubes=(.93, .92, .9), yard=(.85, .82, .74), wall=(.93, .9, .85), curb=(.92, .90, .86), white=(.95, .94, .91), rubble=(.78, .60, .42)).get(k, (.95, .93, .9)); u, i = np.unique(t.reshape(-1, 3).round(4), axis=0, return_inverse=True); m.add(u.tolist(), i.reshape(-1, 3).tolist(), k, k in ('road', 'cubes', 'yard'), c)
        ob = K.build(m, 'sao_vicente_ground', fl, G, cb.autouv); cb.weather(ob, 0, .5); save.append(('floor', fl, len(ob.data.polygons)))
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'{name}.blend'), compress=True)
    for name, c, n in save:
        for ob in bpy.data.objects: ob.select_set(ob.name in c.objects)
        f = HERE / f'{name}.glb'; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=82, export_tangents=False); cb.pack(f); mb = f.stat().st_size / 1e6
        most, big = dict(far=(25500, 1.5), floor=(6000, 5), part=(900000, 25))[name]; print('GLB', f.name, n, 'triangles', round(mb, 2), 'MB', 'OK' if n <= most and mb <= big else 'OVER BUDGET')
if __name__ == '__main__': main()
