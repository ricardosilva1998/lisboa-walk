# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Every shared piece with picture, call, triangles -> CATALOGUE.md, shots/cat/*.jpg.
  1. python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/catalogue.py -- [words: pieces whose key holds one, again; none: only what is missing]
  2. uv run -q --with pillow python parts/props/catalogue.py [folder for contact sheets]      (writes the page; numbers from cache/catalogue/*.json)
A new piece = one line in LIST: key, name, near, far, photo, note. near/far: 'file.glb#node+node' (from parts/) or a Python call on cafe, sp, details, hw, ar, trees, terrace_kit, beds."""
import ast, importlib, json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; DATA = HERE / 'cache/catalogue'; SHOTS = HERE / 'shots/cat'
T, K, S, G = 'trees_lamps/', 'cais_do_sodre/', 'street/part.glb#', 'signs/part.glb#'
def tree(k, h, src='props'): return (k, h, f"trees.{k}(0,'near')", f"trees.{k}(0,'far')", '', "middle: level 'mid'; shape 0 to 2")
def zone(k, name, z, note=''): return ('zone_' + k, name, f'{T}trees_{z}.glb#{k}', f'{T}trees_{z}.glb#{k}_far', '', note)
LIST = {
 'Street trees by call (heaviest and best; `parts/props/trees.py`)': [tree(*r) for r in (('plane', 'Plane, 16 to 21 m'), ('nettle', 'Nettle tree, 11 to 15 m'), ('olive', 'Olive, 3 to 5.5 m'), ('pine', 'Umbrella pine, 11 to 15 m'), ('coral', 'Coral tree, 5.5 to 9 m'), ('oak', 'Holm oak, 6.5 to 11 m'), ('date_palm', 'Canary date palm, 8 to 13 m'), ('washingtonia', 'Washingtonia, 11 to 19 m'))]
  + [('olive_pot', 'Olive in a pot, 1.7 m', "trees.olive_pot(0,'near')", "trees.olive_pot(0,'mid')", '1139', '')],
 'Street trees as files (light, one draw a kind; `trees_lamps/zone_trees.py` writes one file per zone from its own list)': [
  zone('plane', 'Plane', 'estrela'), zone('lime', 'Lime', 'estrela'), zone('celtis', 'Nettle tree', 'estrela'), zone('jacaranda', 'Jacaranda', 'estrela'), zone('dark', 'Dark dense tree', 'estrela'), zone('olive', 'Olive', 'restelo'),
  zone('pine', 'Umbrella pine', 'belem_palace'), zone('cypress', 'Cypress', 'estrela'), zone('poplar', 'Poplar', 'sao_bento'), zone('silver_lime', 'Silver lime', 'sao_bento'), zone('judas', 'Judas tree', 'parque'), zone('casuarina', 'Casuarina', 'parque'), zone('palm', 'Date palm', 'necessidades'),
  ('young', 'Young street tree', T + 'trigo_green.glb#young_0', T + 'trigo_green.glb#young_far_0', '', 'young_0 to 3'), ('fern_tree', 'Fern-leaved tree', T + 'santa_catarina_tree.glb#fern_tree', T + 'santa_catarina_tree.glb#fern_tree_mid', '', ''),
  ('river_plane', 'Riverside plane', T + 'river_trees.glb#plane_0', T + 'river_trees.glb#plane_mid_0', '', 'plane_0 to 2'), ('river_palm', 'Riverside date palm', T + 'river_trees.glb#palm_0', '', '', 'palm_0, palm_1'),
  ('citrus', 'Orange tree with fruit', T + 'duque_things.glb#citrus+citrus_wood', '', '', ''), ('fig', 'Big fig', T + 'fig_estrela.glb#fig', '', '', 'one tree, for Estrela'),
  ('jacaranda_big', 'Jacaranda, Rossio size', T + 'part.glb#jacaranda_kerb0_leaves+jacaranda_kerb0_wood', '', '230, 231', 'main squares only'), ('evergreen', 'Round evergreen, Rossio', T + 'part.glb#evergreen_low_leaves+evergreen_low_wood', '', '187', 'main squares only')],
 'Hedges, climbers, garden': [
  ('hedge', 'Clipped hedge, one metre', T + 'kit_garden.glb#hedge_1m+hedge_1m_fringe', '', '', 'any line: `garden.py hedge(line, height, width)`'), ('box_ball', 'Box ball', T + 'kit_garden.glb#box_ball', '', '', ''), ('bank', 'Shrub bank', T + 'santa_catarina_bank.glb#bank_0', '', '', 'bank_0 to 3'),
  ('bougain', 'Bougainvillea', T + 'duque_things.glb#bougain', '', '', ''), ('pot_palm', 'Potted palm', T + 'palms_santo_antao.glb#pot_palm+pot_palm_leaves', '', '', ''), ('pergola', 'Pergola with vine', T + 'pergola_arte_antiga.glb#pergola_iron+pergola_trunk+pergola_vine', '', '', ''),
  ('flower_pot', 'Flower pot', "details.flower_pot()", "details.flower_pot(level='far')", '', "also 'box'"), ('flower_tub', 'Flower tub', 'ar.flower_tub()', "ar.flower_tub(level='far')", '', ''), ('planter', 'Planter fence with hedge', 'sp.planter(hedge=True)', 'sp.planter(hedge=True, far=True)', '99', '')],
 'Lamps': [
  ('lamp_ornate', 'Old iron lamp, Rossio', T + 'part.glb#lamp_ornate', '', '', 'close standpoints only'), ('lamp_modern', 'Modern road lamp, 9 m', T + 'part.glb#lamp_modern', '', '187', ''), ('square_lamp', 'Two crowned lanterns, Comércio, 8.6 m', 'sp.square_lamp()', 'sp.square_lamp(far=True)', '1203', ''),
  ('lisbon_lamp', 'Lisbon lamp post, 4.2 m', 'sp.lisbon_lamp()', 'sp.lisbon_lamp(far=True)', '112', ''), ('arcade_lantern', 'Hanging arcade lantern', 'sp.arcade_lantern()', 'sp.arcade_lantern(far=True)', '122', 'origin at the top'), ('river_lamp', 'Lamp by the water, 3.9 m', 'ar.river_lamp()', "ar.river_lamp(level='far')", '021', ''),
  ('cluster_lamp', 'Cluster lamp, São Bento', T + 'lamps_sao_bento.glb#cluster_lamp', T + 'lamps_sao_bento.glb#cluster_lamp_far', '', 'also _115, _133 high'), ('garden_lamp', 'Garden lamp', T + 'kit_garden.glb#garden_lamp', '', '', ''), ('park_lamp', 'Park lamp', T + 'kit_garden.glb#park_lamp', T + 'kit_garden.glb#park_lamp_far', '', ''),
  ('wall_lantern', 'Wall lantern on an iron arm', T + 'lanterns_bairro.glb#lantern', '', '', ''), ('two_arm', 'Two-armed road lamp', 'props/promenade.glb#lamp_two_arm', '', '', 'same as quay and station'), ('flood_mast', 'Floodlight mast', 'props/promenade.glb#flood_mast', '', '', '')],
 'Benches, bins, bollards, railings': [
  ('bench', 'Long stone bench, Rossio', T + 'part.glb#bench', '', '176', ''), ('stone_bench', 'Garden stone bench', T + 'kit_garden.glb#stone_bench', '', '', ''), ('iron_bench', 'Iron bench, Avenida', 'ar.iron_bench()', "ar.iron_bench(level='far')", '262, 264', ''), ('stone_slab', 'Plain stone bench', 'ar.stone_bench()', "ar.stone_bench(level='far')", '', ''), ('prom_bench', 'Promenade bench', 'props/promenade.glb#bench', '', '', ''),
  ('litter_bin', 'Litter bin, Avenida', 'ar.litter_bin()', "ar.litter_bin(level='far')", '264', ''), ('street_bin', 'Street bin, Rossio', S + 'street_bin2', '', '', ''), ('signs_bin', 'Bin on a lamp post', G + 'signs_bin_lamp', '', '', ''), ('prom_bin', 'Promenade bin', 'props/promenade.glb#bin', '', '', ''), ('wheelie', 'Two-wheel bin, 240 l', 'sp.wheelie_bin()', 'sp.wheelie_bin(far=True)', '1016', ''),
  ('bollard_iron', 'Iron bollard', "ar.bollard('iron')", "ar.bollard('iron', level='far')", 'padrao 19', ''), ('bollard_drum', 'Mooring drum', "ar.bollard('drum')", "ar.bollard('drum', level='far')", '021', ''), ('bollard_slim', 'Slim bollard', "ar.bollard('slim')", "ar.bollard('slim', level='far')", '', ''), ('chain', 'Chain between bollards', 'ar.chain()', "ar.chain(level='far')", 'padrao 19', ''), ('post_grey', 'Bollard, grey or green', 'props/douradores.glb#post_grey', '', '503', 'post_grey, post_green'),
  ('handrail', 'Handrail for stairs', 'hw.handrail()', "hw.handrail(level='far')", '', ''), ('steps', 'Stone steps with rail', 'hw.stone_steps()', "hw.stone_steps(level='far')", '', ''), ('fence', 'Mesh fence, 2 m', T + 'kit_garden.glb#fence_2m', '', '', 'gate_2m fits it'), ('tap', 'Public water tap', 'hw.water_tap()', "hw.water_tap(level='far')", '', ''), ('hydrant', 'Hydrant', S + 'street_hydrant', '', '', '')],
 'Kiosks and café terraces': [
  ('kiosk_east', 'Flower kiosk, Rossio east', S + 'street_kiosk_east', '', '1193', ''), ('kiosk_middle', 'Flower kiosk, middle', S + 'street_kiosk_middle', '', '1193', ''), ('av_kiosk', 'Green kiosk, Avenida', 'avenida/stuff.glb#kiosk_near', 'avenida/stuff.glb#kiosk_far', 'avenida-12', 'belongs to avenida'), ('info_box', 'Info box', S + 'street_info_box', '', '', ''),
  ('rattan', 'Rattan armchair', 'cafe.chair()', 'cafe.chair(far=True)', '294', ''), ('metal_chair', 'Metal armchair', 'cafe.metal_chair()', 'cafe.metal_chair(far=True)', '014', 'tub=True: tub back'), ('folding', 'Folding chair', 'sp.folding_chair()', 'sp.folding_chair(far=True)', '1004', ''), ('red_chair', 'Red metal chair', 'props/douradores.glb#cafe_chair', '', '503', ''), ('baixa_chair', 'Baixa chair, red or black', 'props/cafe_baixa.glb#chair_dark_red', '', '', ''),
  ('table_cloth', 'Table with cloths', 'cafe.table()', 'cafe.table(far=True)', '294', ''), ('table_round', 'Round bare table', "cafe.table(round_=True, foot='pedestal', cloth=None, bare=(.35,.34,.33))", '', '', ''), ('table_checked', 'Table, checked cloth', 'props/cafe_baixa.glb#table_checked', '', '', ''), ('table_white', 'Terrace table laid, Comércio', 'props/cafe_comercio.glb#terrace_table_laid', '', '', ''),
  ('umbrella', 'Café umbrella, 4 m', 'cafe.umbrella()', 'cafe.umbrella(far=True)', '295', ''), ('umbrella_shut', 'Closed umbrella', 'cafe.umbrella_closed()', 'cafe.umbrella_closed(far=True)', '1000', ''), ('parasol', 'Light parasol', 'props/cafe_baixa.glb#parasol_white', '', '', 'also parasol_blue'), ('menu', 'Menu stand', 'cafe.menu_stand()', 'cafe.menu_stand(far=True)', '294', "kind 'ring', 'open', 'board'")],
 'Signs, stops, wires': [
  ('shelter', 'Bus shelter', G + 'signs_shelter+signs_shelter_glass', '', '', ''), ('mupi', 'Advertising panel', G + 'signs_mupi', '', '', ''), ('pole', 'Traffic light, big', G + 'signs_pole_south', '', '', ''), ('light', 'Traffic light, light', T + 'lights_aurea.glb#traffic_light', '', '', ''), ('walk_light', 'Walk light', T + 'cross_mouth.glb#walk_light', '', '', ''), ('taxi', 'Taxi rank sign', 'ar.taxi_sign()', "ar.taxi_sign(level='far')", '', ''),
  ('crossing', 'Crossing sign', T + 'cais_things.glb#crossing_sign', '', '', ''), ('poster', 'Poster stand', T + 'cais_things.glb#poster_stand+poster_stand_print', '', '', ''), ('plate', 'Street name plate', 'details.name_plate()', "details.name_plate(level='far')", '', ''), ('tiles', 'Street name in tiles', 'hw.tile_sign()', "hw.tile_sign(level='far')", '', ''),
  ('st_sign', 'Station sign', 'props/station_hall.glb#st_sign', '', '', ''), ('st_screen', 'Station screen', 'props/station_hall.glb#st_screen_post', '', '', ''), ('st_drinks', 'Drinks machine', 'props/station_hall.glb#st_drinks', '', '', ''), ('st_tickets', 'Ticket machine', 'props/station_hall.glb#st_tickets', '', '', ''), ('st_bench', 'Station bench', 'props/station_hall.glb#st_bench', '', '', ''), ('st_clock', 'Station clock', 'props/station_hall.glb#st_clock', '', '', '')],
 'Bikes, scooters, street works, house fronts': [
  ('gira', 'City bike', 'props/gira_public.glb#gira_near', 'props/gira_public.glb#gira_far', '1193', ''), ('bicycle', 'Chained bicycle', 'details.bicycle()', "details.bicycle(level='far')", '', ''), ('scooter', 'Scooter', 'details.scooter()', "details.scooter(level='far')", '1025', "'maxi' or 'classic'"), ('dock', 'Bike docks, empty', 'ar.bike_dock()', "ar.bike_dock(level='far')", '017', ''), ('hoop', 'Bike hoop', T + 'cais_things.glb#bike_hoop', '', '', ''), ('cycle_stand', 'Cycle stand', 'props/promenade.glb#cycle_stand', '', '', ''),
  ('lifebuoy', 'Lifebuoy post', 'ar.lifebuoy_post()', "ar.lifebuoy_post(level='far')", '', ''), ('rods', 'Fishing rods', 'ar.fishing_rods()', "ar.fishing_rods(level='far')", '', ''), ('market', 'Market stand', 'hw.market_stand()', "hw.market_stand(level='far')", '', ''), ('barrier', 'Barrier', 'hw.barrier()', "hw.barrier(level='far')", '', "'boards', 'fence', 'block'"), ('cone', 'Cone', 'hw.cone()', "hw.cone(level='far')", '', ''), ('work_sign', 'Road works sign', 'hw.work_sign()', "hw.work_sign(level='far')", '', ''),
  ('awning', 'Awning', 'details.awning()', "details.awning(level='far')", '1025', ''), ('aircon', 'Air conditioner', 'details.air_conditioner()', "details.air_conditioner(level='far')", '1025', ''), ('laundry', 'Washing under a window', 'details.laundry()', "details.laundry(level='far')", '', ''), ('clothes_line', 'Washing across a lane', 'hw.clothes_line()', "hw.clothes_line(level='far')", '', ''), ('cables', 'Cable bundle', 'details.cable_bundle()', "details.cable_bundle(level='far')", '', ''), ('box', 'Junction box', 'details.junction_box()', "details.junction_box(level='far')", '', ''),
  ('crate', 'Crate with fruit', "details.crate('wood', fill='orange')", "details.crate('wood', fill='orange', level='far')", '', ''), ('delivery', 'Pile at a door', 'details.delivery(1)', "details.delivery(1, level='far')", '', 'variant 0 to 3'), ('bells', 'Bell plate', 'details.doorbells()', "details.doorbells(level='far')", '', ''), ('drain', 'Drain cover', 'details.drain_cover()', "details.drain_cover(level='far')", '', "'round', 'square', 'grate'")],
}
NEW = HERE / 'catalogue_new.json'   # pieces made after 25 December: {section: [[key, name, near, far, photo, note], ...]}
if NEW.exists(): LIST = {**json.loads(NEW.read_text()), **LIST}

MODULES = {'sp': 'street_props', 'hw': 'hills_works', 'ar': 'avenida_river', **{n: n for n in ('cafe', 'details', 'trees', 'terrace_kit', 'beds')}}
def call(ref):
    """'sp.planter(hedge=True)' -> (module, function, args, kwargs). Only a listed module, a public function, literal arguments; else ValueError."""
    e = ast.parse(ref, mode='eval').body
    if not (isinstance(e, ast.Call) and isinstance(e.func, ast.Attribute) and isinstance(e.func.value, ast.Name) and e.func.value.id in MODULES and not e.func.attr.startswith('_') and all(k.arg for k in e.keywords)): raise ValueError(f'not allowed: {ref}')
    return MODULES[e.func.value.id], e.func.attr, [ast.literal_eval(a) for a in e.args], {k.arg: ast.literal_eval(k.value) for k in e.keywords}

def draw(words):
    import bpy, numpy as np
    from mathutils import Matrix, Vector
    sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; files = {}
    def got(ref):
        if '.glb#' not in ref:
            m, f, a, k = call(ref); f = getattr(importlib.import_module(m), f)
            if getattr(f, '__module__', '') != m: raise ValueError(f'not from {m}: {ref}')
            r = f(*a, **k); return r if isinstance(r, (list, tuple)) else [r]
        f, names = ref.split('#')
        if f not in files:
            old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(PARTS / f)); files[f] = {}
            for o in [o for o in bpy.data.objects if o not in old]:
                if o.type == 'MESH':
                    if not o.matrix_world.to_scale().xyz == Vector((1, 1, 1)) and o.data.users == 1: o.data.transform(Matrix.Diagonal((*o.matrix_world.to_scale(), 1)))
                    [files[f].setdefault(n.split('.')[0], o.data) for n in (o.name, o.data.name)]
                o.name = 'gone'; bpy.data.objects.remove(o)
        return [files[f][n] for n in names.split('+')]
    def count(M):
        for m in M: m.calc_loop_triangles()
        V = np.concatenate([np.array([v.co for v in m.vertices]) for m in M]); used = sum(len({p.material_index for p in m.polygons}) for m in M)
        return sum(len(m.loop_triangles) for m in M), used, V.min(0), V.max(0)
    g = bpy.data.meshes.new('g'); g.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)]); ground = bpy.data.objects.new('g', g); s.collection.objects.link(ground)
    m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.30, .28, .25, 1); g.materials.append(m)
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.6; l.color = (1, .94, .84); l.angle = .01; so = bpy.data.objects.new('s', l); s.collection.objects.link(so)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .56, .80, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_end = 2000
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 16; s.render.resolution_x = s.render.resolution_y = 400; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 82; DATA.mkdir(parents=True, exist_ok=True); SHOTS.mkdir(parents=True, exist_ok=True); bad = []
    for section, rows in LIST.items():
        for key, name, near, far, *_ in rows:
            if not any(w in key for w in words) if words else (DATA / f'{key}.json').exists() and (SHOTS / f'{key}.jpg').exists(): continue   # no words: only what is missing
            try: M = got(near); F = got(far) if far else []; n, d, lo, hi = count(M); fn, fd = count(F)[:2] if F else (0, 0)
            except Exception as e: bad.append((key, repr(e)[:160])); print('BAD', key, repr(e)[:160]); continue
            objs = []
            for me in M: o = bpy.data.objects.new('p', me); s.collection.objects.link(o); objs.append(o)
            mid = Vector((lo + hi) / 2); r = max(float(np.linalg.norm(hi - lo)) / 2, .08); front = 1 if near.startswith(('details.', 'hw.', 'ar.', 'props/terrace_kit', 'props/road_kit')) else -1   # these modules face +Y
            ground.location.z = min(lo[2], 0 if lo[2] > -.4 else lo[2]) - .001; wall = near.startswith('details.') and abs(lo[1]) < .02 and hi[2] > .0 > lo[2]
            if wall or lo[2] > .3 or hi[2] <= .05 and lo[2] < -.3: ground.location.z = lo[2] - .5
            if near.startswith('props/beds'): ground.location.z = 0      # leaf tips go into the earth
            v = Vector((.52, front, .16 if r > 1.2 else .38 if hi[2] - lo[2] > .06 else 1.1)).normalized(); cam.location = mid + v * r * 3.55; cam.location.z = max(cam.location.z, ground.location.z + .12); cam.rotation_euler = (mid - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = r * .05
            so.rotation_euler = Vector((-.55, front * .8, .75)).to_track_quat('Z', 'Y').to_euler()
            s.render.filepath = str(SHOTS / f'{key}.jpg'); bpy.ops.render.render(write_still=True)
            (DATA / f'{key}.json').write_text(json.dumps(dict(tris=n, draws=d, far=fn, far_draws=fd, size=[round(float(x), 2) for x in hi - lo], low=round(float(lo[2]), 2)))); print('DONE', key, n, d, fn)
            for o in objs: bpy.data.objects.remove(o)
    print('MISSING', len(bad), bad)

def page(sheets):
    out = ['# Shared pieces: look here before you make or ask for one', '',
        'Written by `parts/props/catalogue.py` (do not edit by hand; a new piece is one line there). Pictures from Blender, neutral afternoon light; colours in the walk differ a little.', '',
        '- **A file** (`x.glb#node`): load it from `parts/`, take the node by name, draw copies as `InstancedMesh`. **A call**: Python in Blender, `sys.path` on `parts/props`; `import cafe, street_props as sp, details, hills_works as hw, avenida_river as ar, trees`. Same arguments, same mesh.',
        '- Metres, origin at the foot. Near form to about 40 m (trees 35 m), then far. Draws = materials of the near form; copies of one mesh share them.',
        '- Lines, not pieces: tram wires `trees_lamps/wires.py overhead(tracks, spans)` or `props/tram_lines.py`; hedges `trees_lamps/garden.py hedge()`; lawns `trees_lamps/grass.js` (not released yet).',
        '- Missing something? One line to main for the session "objects", with photo number and place. Names of real shops (`brand_`) never go online.', '']
    pics = []
    for section, rows in LIST.items():
        body = []
        for key, name, near, far, photo, note in rows:
            f = DATA / f'{key}.json'
            if not f.exists(): print('no numbers for', key); continue
            d = json.loads(f.read_text()); w, dp, h = d['size']; pics.append((key, d['tris']))
            body.append(f"| <img src=\"shots/cat/{key}.jpg\" width=\"150\"> | **{name}**<br>{w} x {dp} x {h} m{'<br>photo ' + photo if photo else ''} | `{near}`{'<br>far: `' + far + '`' if far else ''}{'<br>' + note if note else ''} | {d['tris']:,} / {d['far'] or '-'} | {d['draws']} |".replace('.glb#', '.glb#'))
        if body: out += [f'## {section}', '', '| Picture | Piece (wide x deep x high) | Take it from | Triangles near / far | Draws |', '|---|---|---|---|---|', *body, '']
    (HERE / 'CATALOGUE.md').write_text('\n'.join(out)); print(len(pics), 'pieces')
    if sheets:
        from PIL import Image, ImageDraw
        for n in range(0, len(pics), 24):
            im = Image.new('RGB', (6 * 300, 4 * 300)); dr = ImageDraw.Draw(im)
            for i, (k, t) in enumerate(pics[n:n + 24]): im.paste(Image.open(SHOTS / f'{k}.jpg').resize((300, 300)), (i % 6 * 300, i // 6 * 300)); dr.text((i % 6 * 300 + 6, i // 6 * 300 + 4), f'{k} {t}', fill=(255, 255, 0))
            im.save(pathlib.Path(sheets) / f'cat-{n // 24}.jpg', quality=85)

if __name__ == '__main__':
    if '--' in sys.argv or 'bpy' in sys.modules: draw(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    else: page(sys.argv[1] if len(sys.argv) > 1 else '')
