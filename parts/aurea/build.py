# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua Aurea. python3 tools/slot.py blender -b --factory-startup -P parts/aurea/build.py -- [--clay] [--noexport] [--nopics]
Writes part.blend (or cache/clay.blend, never exported), two pictures in cache/, then part.glb, part_public.glb, floor.glb and walk.json. The light version far.glb comes from far.py, which reads part.blend."""
import json, sys, pathlib, subprocess, importlib.util
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from base import *; import west, ground, skin
from mathutils import Vector
spec = importlib.util.spec_from_file_location('sap_pack', HERE.parent / 'sapateiros/pack.py'); sap = importlib.util.module_from_spec(spec); spec.loader.exec_module(sap)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; CLAY = '--clay' in ARGS; KIND = 'clay' if CLAY else 'skin'; STORED, DRAWN, MB = 150_000, 250_000, 15
BLEND, NEW, GLB, FLOOR, WALK = [HERE / n for n in ('cache/clay.blend' if CLAY else 'part.blend', 'part.new.glb', 'part.glb', 'floor.glb', 'walk.json')]; SHOTS = dict(lift=((-30.07, -126.8, 1.17), 1190 / 1280 * 36), north=((-34.5, -186., .6), 26), shops=((-36.2, -157., .45), 24))
def walk():
    """walk.json for near.js: what stops you, free side on the left from a to b."""
    n, sw, se = -101.75, D['H4']['y'][1], E3['y'][1]; p = lambda f, y: (f(y), y); w = lambda a, b, z1=20: dict(ax=round(a[0], 3), ay=a[1], bx=round(b[0], 3), by=b[1], z0=-2.5, z1=z1)
    walls = [w((-41.9, n), p(wx, Y0)), w(p(wx, Y0), p(wx, sw)), w(p(wx, sw), (wx(sw) - D['H4']['depth'], sw)), w((ex(se) + E3['depth'], se), p(ex, se)), w(p(ex, se), p(ex, Y0)), w(p(ex, Y0), (-28.65, n))]; WALK.write_text(json.dumps(dict(walls=walls, posts=[dict(x=round(x, 3), y=round(y, 3), r=r, z0=round(pave(y), 2), z1=round(pave(y) + 1.4, 2)) for x, y, r in POSTS]))); assert all(q['by'] < q['ay'] for q in walls[:2]) and all(q['by'] > q['ay'] for q in walls[4:])
D = west.HOUSES; E3 = json.loads((HERE / 'data/east.json').read_text())['E3']
def export(top):
    """The ground is only in floor.glb, which always stands. Written beside part.glb, loaded once as a test and only then put in its place."""
    brands = {o.name.split('.')[0] for o in top.all_objects if o.name.startswith('brand_')}; walk(); save = lambda f, on: ([o.select_set(on(o)) for o in bpy.data.objects], bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True))
    mine = set(top.all_objects); save(FLOOR, lambda o: o.name.startswith('G_')); save(NEW, lambda o: o in mine and not o.name.startswith('G_')); sap.pack(NEW); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(NEW)); assert {o.name.split('.')[0] for o in bpy.data.objects if o.name.startswith('brand_')} == brands, brands
    mb = NEW.stat().st_size / 1e6; print('GLB', round(mb, 2), 'MB, floor', round(FLOOR.stat().st_size / 1e6, 2), 'MB, names', sorted(brands)); assert mb <= MB; print('no lightmap UV:', [o.name for o in bpy.data.objects if o.type == 'MESH' and max(o.dimensions) > 1 and len(o.data.uv_layers) < 2 and o.data.users == 1]); NEW.replace(GLB); subprocess.run(['python3', str(HERE / 'public.py')], check=True); print('PUBLIC', round((HERE / 'part_public.glb').stat().st_size / 1e6, 2), 'MB')
def pictures(top):
    sc = bpy.context.scene; s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.data.energy = 3; s.rotation_euler = (.7, .5, 0); sc.collection.objects.link(s); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .9, 1)
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    for n, (p, mm) in SHOTS.items():
        for ob in top.objects: ob.hide_render = n == 'lift' and not ob.name.startswith('G_') and (ob.matrix_world @ Vector(ob.bound_box[0])).x > -34          # the photo's camera stands 0.5 m from the east wall: that row out of the picture
        c.location = p; c.data.lens = mm; sc.render.resolution_x, sc.render.resolution_y = (1280, 1005) if n == 'lift' else (960, 720)
        if n == 'lift': a = math.atan(DRIFT); d = Vector((-math.sin(math.radians(25.77) + a), -math.cos(math.radians(25.77) + a), 0)); c.data.shift_y = (817.5 - 502.5) / 1280      # verticals stay vertical, horizon at 817.5 as in the photo
        else: d = Vector((-9, 25, 5) if n == 'north' else (-6.4, -5, 0)); c.data.shift_y = .12
        c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(HERE / f'cache/{KIND}-{n}.png'); bpy.ops.render.render(write_still=True)
    for ob in top.objects: ob.hide_render = False
def signs():
    """Two pedestrian crossing signs at the zebra, each on the right of its traffic."""
    u = Unit(); m = u['sign']
    for k, y, g in (('W', -171.9, 1), ('E', -178.7, -1)):          # g: which way it looks, 1 = north
        x, z = kerbside(k, y, .30), pave(y); kit.tube(m, [(x, y, z - .05), (x, y, z + 2.75)], .03, 'lead', 8); box(m, x - .30, x + .30, *sorted((y + g * .03, y + g * .05)), z + 2.15, z + 2.75, 'blue', .004); at = lambda P, d: [(x - g * a, y + g * d, z + b) for a, b in P]
        m.add(at([(-.24, 2.22), (.24, 2.22), (0, 2.68)], .054), [[0, 1, 2]], 'white'); m.add(at([(.30, 2.15), (-.30, 2.15), (-.30, 2.75), (.30, 2.75)], .026), [[0, 1, 2, 3]], 'lead')      # the back is bare metal
        for P in ([(-.17, 2.245), (-.13, 2.245), (-.13, 2.26), (-.17, 2.26)], [(-.03, 2.36), (.03, 2.36), (.03, 2.48), (-.03, 2.48)], [(-.09, 2.25), (-.05, 2.25), (.02, 2.37), (-.03, 2.37)], [(.05, 2.25), (.09, 2.25), (.03, 2.37), (-.01, 2.37)], [(-.022, 2.495), (.022, 2.495), (.022, 2.54), (-.022, 2.54)]): m.add(at(P, .057), [[0, 1, 2, 3]], 'black')
        POSTS.append((x, y, .06))
    return u
POSTS = []; kerbside = lambda k, y, d: ground.kx(k, y) + (d if k == 'E' else -d)          # d metres inside the pavement, from the kerb
SCOOTERS = (('W', -149.6, 'maxi', (.022, .022, .024), 2), ('W', -152.1, 'classic', (.42, .47, .40), 177), ('E', -150.3, 'maxi', (.30, .31, .32), 183))          # along the kerb; 2.2 m stay free to walk
lie = lambda y: Matrix.Rotation(math.atan((pave(y + .5) - pave(y - .5))), 4, 'X')          # flat on the sloping street
def details(top):
    """Ready pieces of parts/props on our walls and road: junction boxes, cooling units (Santa Justa side, seen in Commons 53289690538), street plates, three parked scooters, three bins. Returns triangles stored, drawn."""
    sys.path.insert(0, str(HERE.parent / 'props')); import details as d; n = [0, 0]; seen = set(); turn = R(-math.pi / 2); L = {k: pave(sum(h['y']) / 2) for k, h in D.items()}; side = FRAME['W'] @ T((0, D['H4']['y'][1], L['H4'])) @ R(-math.pi / 2); front = lambda s, z, o=0.: FRAME['W'] @ T((o, s, z)) @ turn
    import street_props; bin_ = street_props.wheelie_bin(); things = []
    for k, y, kind, col, a in SCOOTERS: x = kerbside(k, y, .55); things.append((d.scooter(kind, col, level='near'), T((x, y, pave(y))) @ lie(y) @ R(math.radians(a)))); POSTS.extend((x, y + q, .38) for q in (-.5, 0, .5))
    for f, s in (('W', -129.9), ('E', 135.98), ('E', 133.89)): m = FRAME[f] @ T((.47, s, pave(-abs(s)))) @ R(math.pi / 2); things.append((bin_, m)); POSTS.append((*m.translation[:2], .40))
    for me, m in (*things, (d.junction_box(level='mid'), front(-135.55, pave(-135.55) + 1.1)), (d.junction_box(level='mid', seed=1), front(-159.72, pave(-159.72) + 1.0)), (d.air_conditioner(level='mid'), side @ T((0, -8.85, 5.5)) @ turn), (d.air_conditioner(level='mid', seed=1), side @ T((0, -11.6, 9.9)) @ turn),
                  (d.name_plate('RUA|ÁUREA', level='mid'), front(-171.9, L['H4'] + 3.95, .06)), (d.name_plate('RUA DE|SANTA JUSTA', level='mid'), side @ T((.06, -.75, 3.95)) @ turn)):
        ob = bpy.data.objects.new('detail_' + me.name.split('.')[0], me); top.objects.link(ob); ob.matrix_world = m; me.calc_loop_triangles(); q = len(me.loop_triangles); n[1] += q; n[0] += q * (me.name not in seen); seen.add(me.name)
    return n
def main():
    ours(BLEND, NEW, GLB, FLOOR, WALK); bpy.ops.wm.read_factory_settings(use_empty=True); top = bpy.data.collections.new('aurea'); bpy.context.scene.collection.children.link(top); U = west.build(); U['G'] = (ground.ground(), 'G', 0); ground.check(U['G'][0]); U['S'] = (signs(), 'G', 0); full = True
    try: U.update(west.east.build())          # the east builder's file is never allowed to stop the west side; west.py falls back to its last good version
    except Exception as e: print('EAST NOT BUILT, no export:', repr(e)); full = False
    n = kit.tally([v[0] for v in U.values()]); print('TRIANGLES', {k: kit.tally([v[0]]) for k, v in U.items()}, 'all', n); M = skin.materials()
    CLAY or skin.dress(U)          # the east row comes dressed, with its materials in kit.clay(): what it has renamed we leave alone
    lost = {q for u, *_ in U.values() for m in [*(m for n_, m in u.m.items() if n_[:4] != 'far_'), *(m for _, m, _ in u.inst)] for q in m.m} - {*M}; assert not lost, f'no material for {lost}'
    for k, (u, frame, dz) in U.items(): put_unit(u, k, frame, dz, top, M)
    x = details(top); n = (n[0] + x[0], n[1] + x[1]); print('with details', n)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True); '--nopics' in ARGS or pictures(top)
    if full and not CLAY and '--noexport' not in ARGS: assert n[0] <= STORED and n[1] <= DRAWN, 'over the triangle budget'; export(top)
if __name__ == '__main__': main()
