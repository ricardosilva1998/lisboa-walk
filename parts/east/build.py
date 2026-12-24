# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""East side of the square. blender -b --factory-startup -P parts/east/build.py [-- --only N22,N25] [--noglb]
Writes part.blend and, for the whole row and without --noglb, part.glb and part_public.glb (the same without brands, for the online package). Distance version: far.py, run it afterwards.
Table and sizes: east_houses.py; module: east_unit.py; repeated pieces and roof tiles: east_parts.py; shopfronts: east_shops.py; painted sheets and materials: east_paint.py; background: east_far.py.
Objects: <unit>_wall, <unit>_shop (each shopfront apart, so another shop can replace it), brand_<shop> (a chain's name and logos, nothing depends on it), <unit>_roof, copies <unit>_<piece>_<n>, terrace, and the plain back sides."""
import math, pathlib, random, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
import tex; tex.TEX, tex.PH = HERE / 'tex', HERE / 'cache/ph'
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import mesh
from mats import THIN
from east_houses import *
from east_parts import SASH, sash, railing, lantern, rail, dormer, AIRCON, TERRACE
from east_unit import facade, roof, back, lid
from east_shops import shop
from east_goods import dress
from east_paint import materials, paint, uvs
from east_far import FAR
from east_public import public
LIMIT = 400_000; OUTSIDE = {'tile', 'oldtile', 'render', 'lichen'}      # roof surfaces lie behind the wall plane too
PIECES = {**{k: (lambda a=a: sash(*a)[0]) for k, a in SASH.items()}, 'railing': railing, 'lantern': lantern, 'rail': rail, **AIRCON, **{f'dormer_{k}{w}': lambda q=q, a=a: dormer(q, *a) for k, q in (('big', BIG), ('small', SMALL)) for w, a in (('', ('render', NEW, (.90, .86, .84))), ('_old', ('lichen', NEW, (.68, .64, .63))), ('_old_brown', ('lichen', OLD, (.84, .82, .78))))}, **TERRACE}
GROUP = {**{k: 'sashes' for k in SASH}, **{k: 'terrace' for k in TERRACE}, **{k: 'aircon' for k in AIRCON}, **{k: 'dormers' for k in PIECES if k.startswith('dormer')}}
# terrace of N8-9, a stand-in until parts/street/terrace.py is ready (CONTRACT.md); clear of the trees at x 36: table (out, y), its chairs stand north and south of it
TABLES = [(1.9, 66.2), (3.4, 66.0), (1.85, 63.9), (3.45, 64.0), (1.9, 61.7), (3.4, 61.8)]; PARASOLS = [(2.7, 65.2), (2.7, 61.5)]

ROOMS = {'new': [*range(14)] * 2 + [14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 29, 30, 31], 'old': [*range(14), *range(14, 25), 28, 29, 30, 31], 'o': range(14), 'p': (25, 26, 27)}      # pictures of east_paint.rooms by kind of house and state of the window
def cells():
    """Which room picture each window shows: mostly dark rooms, as in 18 and 1274; none comes back within five bays of its floor."""
    out = {}
    for front in FRONTS:
        for row in ROWS:
            rnd = random.Random(f'{front}{row}'); last = []
            for name, u in UNITS.items():
                if u['front'] != front: continue
                for k in range(3): c = rnd.choice([c for c in ROOMS[u['windows'][row - 1][k] if u['windows'][row - 1][k] in 'po' else 'new' if u['worn'] < .5 else 'old'] if c not in last[-4:]]); last.append(c); out[name, row, k] = c
    return out

def check(cell):
    """Rules of BRIEF.md against a copied look."""
    units = list(UNITS.items())
    for front in FRONTS:
        for row in ROWS:
            w = [(cell[n, row, k], u['windows'][row - 1][k]) for n, u in units if u['front'] == front for k in range(3)]; assert not any(w[i] in w[i + 1:i + 5] for i in range(len(w))), (front, row)
    for (a, p), (b, q) in zip(units, units[1:]): assert p['front'] != q['front'] or (p['shop'] != q['shop'] and p['plaster'] != q['plaster']), (a, b)

def tight(obs):
    """Light must not leak: from inside, every ray has to meet the back of a face (undersides that reach in behind a wall are passed)."""
    v, f = [], []
    for ob in obs: n = len(v); v += [ob.matrix_world @ p.co for p in ob.data.vertices]; f += [[n + i for i in p.vertices] for p in ob.data.polygons]
    tree = BVHTree.FromPolygons(v, f); rnd = random.Random(1755); bad = []
    for x, y, z in [(55, y, z) for y in (-85, -78, -60, -40, -17, -8, 8, 25, 45, 65, 84) for z in (3, 10, 18.5)]:
        for _ in range(1500):
            p = last = Vector((x, y, z)); d = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized(); hit, n, i, _ = tree.ray_cast(p, d)
            while hit is not None and n.dot(d) < 0: last = hit; hit, n, i, _ = tree.ray_cast(hit + d * 1e-3, d)
            if hit is None and not (d.z and (z1 := ((LID if d.z > 0 else DEEP) - last.z) / d.z) > 0 and last.x + d.x * z1 > 60 and last.y + d.y * z1 < 16.2): bad.append((tuple(round(c, 1) for c in p), tuple(round(c, 2) for c in last), tuple(round(c, 2) for c in d)))
    return bad

def export(glb, triangles):
    """Write under another name, open that file again, and only a good one becomes part.glb. Empties the scene: call it last."""
    new = HERE / 'cache/new.glb'; bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL', export_apply=False); mb = new.stat().st_size / 1e6; assert mb <= 30, f'{mb:.1f} MB'
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(new)); obs = [ob for ob in bpy.data.objects if ob.type == 'MESH']; [ob.data.calc_loop_triangles() for ob in obs]
    got = sum(len(ob.data.loop_triangles) for ob in obs); assert abs(got - triangles) < .005 * triangles, (got, triangles); lost = [im.name for im in bpy.data.images if im.type == 'IMAGE' and (not im.packed_file or not im.size[0])]; assert not lost, lost
    brands = [ob.name for ob in obs if ob.name.startswith('brand_')]; assert brands; new.replace(glb); print(f'glb {mb:.1f} MB, reopened: {got} triangles, {len(obs)} objects, {len(bpy.data.images)} images, {brands}')

if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else list(UNITS); assert set(only) <= set(UNITS), only
    import east_stock
    if '--only' not in sys.argv or not (tex.TEX / 'stock_c.webp').exists(): east_stock.ensure()      # rendered goods and rooms of the open shops: only when east_stock.py has changed (several minutes); a quick --only run takes the sheets as they are
    cell = cells(); check(cell); bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('east'); bpy.context.scene.collection.children.link(coll)
    paint(); M = dress(materials()); uv = uvs(); obs = []; count = {}; made = {}; full = len(only) == len(UNITS)
    frame = lambda F: Matrix(((F.n[0], F.u[0], 0, F.a[0]), (F.n[1], F.u[1], 0, F.a[1]), (0, 0, 1, 0), (0, 0, 0, 1)))
    def tally(ob, group): ob.data.calc_loop_triangles(); count[group] = count.get(group, 0) + len(ob.data.loop_triangles)
    kind = lambda mat, c: '_metal' if mat in THIN or mat == 'shopglass_shade' else '_inside' if c[0] < -.45 and mat not in OUTSIDE else ''      # one lightmap sheet per kind of surface; none for thin metal and glass (strips under a pixel bake as dark streaks), the background or lettering
    def put(name, m, F=None):
        group = 'brand' if name.startswith('brand_') else name.split('_')[-1]
        for k, part in (m.split(kind) if F and full else {'': m}).items():
            ob = mesh.build(part, name + k, coll, M, uv, lightmap=bool(F) and full and k != '_metal' and group != 'brand'); obs.append(ob)
            if F: ob.data.transform(frame(F))
            ob.data.update(); tally(ob, group)
    def copy(name, piece, matrix):
        if piece not in made: made[piece] = mesh.build(PIECES[piece](), piece, coll, M, uv, lightmap=full and piece not in ('railing', 'lantern', 'rail')).data; bpy.data.objects.remove(bpy.data.objects[piece])
        ob = bpy.data.objects.new(name, made[piece]); coll.objects.link(ob); ob.matrix_world = matrix; tally(ob, GROUP.get(piece, piece))
        if GROUP.get(piece) in ('sashes', 'dormers'): obs.append(ob)
    for name in only:
        u = UNITS[name]; F = FRONTS[u['front']]; b, ops = facade(name, u, {(r, k): cell[name, r, k] for r in ROWS for k in range(3)}); front, brands = shop(name, u, ops)
        if u['front'] not in 'NS': [setattr(m, 'm', ['shopglass_shade' if k == 'shopglass' else k for k in m.m]) for m in (b.m, front)]
        put(name + '_wall', b.m, F); put(name + '_shop', front, F); [put(k, m, F) for k, m in brands.items()]; put(name + '_roof', roof(u), F)
        for i, (piece, o, d, z, s) in enumerate(b.things): copy(f'{name}_{piece}_{i}', piece, frame(F) @ Matrix.Translation((o, d, z)) @ Matrix.Diagonal((1, *(s if np.ndim(s) else (1, s)), 1)))
    if 'N07' in only:
        F = FRONTS['N']; rnd = random.Random(89); at = lambda o, y, turn: frame(F) @ Matrix.Translation((o, F.d(y=y), 0)) @ Matrix.Rotation(turn, 4, 'Z')
        for i, (o, y) in enumerate(TABLES):
            copy(f'N07_table_{i}', 'table', at(o, y, rnd.gauss(0, .08)))
            for s in (-1, 1): copy(f'N07_chair_{i}{s}', 'chair', at(o + rnd.gauss(0, .06), y + s * rnd.uniform(.62, .74), math.pi * (s < 0) + rnd.gauss(0, .2)))
        for i, (o, y) in enumerate(PARASOLS): copy(f'N07_parasol_{i}', 'parasol', at(o, y, rnd.gauss(0, .03)))
    if full:
        for i, F in enumerate(BACKS): put(f'{F.block}{i}_back', back(F), F)
        for k in 'NS': put(k + '_lid', lid(k))
        bad = tight(obs); print('LEAKS', len(bad), bad[:12])
    if full or 'far' in sys.argv:
        for k, f in FAR.items(): m = mesh.Mesh(); f(m); put(k, m)
        far = sum(count.get(k[4:], 0) for k in FAR); print('TRIANGLES far', far, {k: count.get(k[4:]) for k in FAR}); assert far <= 5000
    stored = sum(len(m.loop_triangles) for m in bpy.data.meshes); print('TRIANGLES', sum(count.values()), 'stored', stored, count); assert sum(count.values()) < LIMIT
    bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), relative_remap=True, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    if '--to' in sys.argv: bpy.ops.export_scene.gltf(filepath=str(HERE / sys.argv[sys.argv.index('--to') + 1]), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL', export_apply=False)      # a few units for a look in the browser: -- --only N10 --to cache/t.glb, then EAST=parts/east/cache/t.glb before web.mjs
    if full and '--noglb' not in sys.argv:
        export(HERE / 'part.glb', sum(count.values())); public()
