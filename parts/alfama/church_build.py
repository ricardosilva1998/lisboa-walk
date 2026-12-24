# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds the two churches: Santo António and Santa Luzia, each near and far, and church.blend with both near ones.
python3 tools/slot.py blender -b --factory-startup -P parts/alfama/church_build.py     near and far versions, church.blend, church_far.blend
Pictures in the same run: ... -P parts/alfama/church_build.py -P parts/alfama/church_preview.py -- --out parts/alfama/cache/a.png --photo 1757,1744
python3 parts/alfama/church_build.py --pack       last: packs the four .glb files and checks their size
Shapes in church.py, pictures in church_paint.py (run that first)."""
import importlib.util, math, pathlib, subprocess, sys, types
if '--pack' in sys.argv:                                        # outside Blender, after the builds: smaller number formats that three.js reads without a decoder (as parts/arch/pack.py)
    H = pathlib.Path(__file__).resolve().parent
    for n, big in (('antonio', 8), ('luzia', 6), ('antonio_far', .3), ('luzia_far', .3)):
        f = H / f'{n}.glb'
        if b'KHR_mesh_quantization' not in f.read_bytes()[:400000]:
            tool, a, b = str(H.parents[1] / 'node_modules/.bin/gltf-transform'), f.with_suffix('.a.glb'), f.with_suffix('.b.glb')
            for c in (['weld', f, a], ['quantize', a, b, '--quantize-position', '16', '--quantize-normal', '8', '--quantize-texcoord', '14']): subprocess.run([tool, *map(str, c)], check=True, capture_output=True)
            b.replace(f); a.unlink()
        print(f.name, round(f.stat().st_size / 1e6, 2), 'MB', 'OK' if f.stat().st_size <= big * 1e6 else 'OVER BUDGET')
    sys.exit()
import bpy, numpy as np
from mathutils import Matrix, noise
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'carmo')]; sys.dont_write_bytecode = True; ways = sys.path[:]
spec = importlib.util.spec_from_file_location('carmo_build', HERE.parent / 'carmo/build.py'); cb = importlib.util.module_from_spec(spec); spec.loader.exec_module(cb); sys.path[:] = ways + [p for p in sys.path if p not in ways]      # carmo/build.py puts its own folder first, which it needs for its paint.py; from here on ours come first again
import church, mesh as K, mats
from kit import FAR, Mesh
from church_cams import FRAME
cb.SIZE.update(stone=6., plaster=5., step=3., trim=2.2, clay=.9, metal=2., marble=.9)      # metres per sheet, as painted in church_paint.py
cb.noise = types.SimpleNamespace(noise=lambda p: .3 * noise.noise(p))                      # the Carmo's clouds of dirt, much weaker: these two are kept clean
CARMO, KIT = HERE.parent / 'carmo/tex', HERE.parent / 'buildings/tex'
LIMIT = {'antonio': (200000, 8.), 'luzia': (120000, 6.)}
FLAT = dict(stone=(.62, .585, .53), trim=(.62, .585, .53), step=(.40, .37, .32), plaster=(.93, .93, .92), tile=(.42, .16, .085), clay=(.42, .16, .085), metal=(.30, .34, .33), glass=(.035, .04, .045), curtain=(.30, .32, .32), dark=(.03, .03, .03), wood=(.05, .028, .02), door=(.30, .02, .015), iron=(.02, .02, .022), bronze=(.09, .1, .07), white=(.6, .6, .57), azulejo=(.24, .30, .45), plain=(1, 1, 1), marble=(.6, .57, .52))
def materials():
    M = {}; m = lambda n, tex=HERE / 'tex', **k: M.setdefault(n, mats._material('church_' + n, tex=tex, **k))
    if FAR: m('far', rough=.85, tint=True); return M
    for n, r in dict(stone=.8, plaster=.92, step=.8).items(): m(n, img='church_' + n, rough=r, tint=True)
    m('trim', tex=CARMO, img='dressed', rough=.8, tint=True); m('tile', tex=CARMO, img='canal_new', rough=.88, tint=True); m('clay', tex=KIT, img='clay', rough=.88, tint=True);
    m('metal', col=(.17, .20, .19), rough=.62); m('glass', col=(.028, .034, .038), rough=.05); m('curtain', col=(.30, .33, .33), rough=.08); m('dark', col=(.018, .018, .018), rough=.7); m('wood', col=(.024, .017, .014), rough=.45); m('door', col=(.23, .017, .013), rough=.45); m('iron', col=(.016, .017, .018), rough=.5); m('bronze', col=(.09, .10, .07), rough=.5, metal=.5); m('patina', rough=.40, metal=.55, tint=True); m('white', col=(.62, .62, .59), rough=.5); m('plain', rough=.9, tint=True); m('lampglass', col=(.62, .66, .64), rough=.06, alpha=.28); m('opal', col=(.75, .70, .58), rough=.3)
    if (HERE / 'tex/church_azulejo_c.webp').exists(): m('azulejo', img='church_azulejo', rough=.16)
    r = m('runs', tex=CARMO, img='runs', rough=.95); nt = r.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t.image.scale(*(v // 2 for v in t.image.size)); t.image.alpha_mode = 'CHANNEL_PACKED'; nt.links.new(t.outputs['Alpha'], nt.nodes['Principled BSDF'].inputs['Alpha']); r.surface_render_method = 'BLENDED'
    return M
def flat(m):
    """Far: one material, every colour in the corners of the mesh; faces under 0.1 m² are left out, from 60 m nobody sees them."""
    c = np.array(m.t, float).reshape(-1, 3); extra = Mesh()
    for f, a in zip(m.f, m.m):
        p = np.array([m.v[i] for i in f]); q = p - p[0]
        if np.linalg.norm(np.cross(q[1:-1], q[2:]).sum(0)) / 2 > .1: extra.add([m.v[i] for i in f], [list(range(len(f)))], 'far', tint=[tuple(np.array(FLAT[a]) * c[i]) for i in f])      # corners are not shared, so no colour runs into its neighbour
    return extra
def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    M = materials(); scene = bpy.context.scene; cols = []
    for name, fr, parts in (('antonio', 'A', church.A), ('luzia', 'B', church.B)):
        if not parts: continue
        col = bpy.data.collections.new(name); scene.collection.children.link(col); (x, y), a = FRAME[fr]; place = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'); tris = {}; parts = {'all': [f for q in parts.values() for f in q]} if FAR else parts
        for k, fns in parts.items():
            m = Mesh(); count = {}
            for f in fns: a = len(m.f); f(m); count[f.__name__] = sum(len(q) - 2 for q in m.f[a:])
            print(name, k, count); m = flat(m) if FAR else m; ob = K.build(m, f'{name}_{k}', col, M, cb.autouv, lightmap=not FAR); cb.weather(ob, 0 if FAR else 2.4, 1 if name == 'antonio' else .3); ob.data.transform(place); ob.data.update(); ob.data.calc_loop_triangles(); tris[k] = len(ob.data.loop_triangles)
        if church.STAINS[fr] and not FAR: ob = K.build(cb.runs(church.STAINS[fr]), f'{name}_dirt', col, M, cb.autouv, lightmap=False); ob.data.transform(place); tris['dirt'] = len(ob.data.polygons) * 2
        cols.append((name, col, sum(tris.values()))); print('TRIS', name, sum(tris.values()), tris)
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / ('church_far.blend' if FAR else 'church.blend')), compress=True)
    for name, col, n in cols:
        for ob in bpy.data.objects: ob.select_set(ob.name in col.objects)
        f = HERE / f"{name}{'_far' if FAR else ''}.glb"; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84 if name == 'luzia' else 76, export_tangents=False); mb = f.stat().st_size / 1e6; most, big = (2500, .3) if FAR else LIMIT[name]
        print('GLB', f.name, n, 'triangles', round(mb, 2), 'MB', 'OK' if n <= most and mb <= big else 'over, before --pack')
if __name__ == '__main__':
    main()
    if not FAR: subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '-P', str(HERE / 'church_build.py'), '--', '--far'], check=True)        # the kit decides near or far when it is loaded, so far needs its own Blender
