# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""South fountain of Rossio, from scratch: blender -b --factory-startup -P parts/fountain/build.py [-- --q 0.5] [--fresh]
Writes part.blend, part.glb and tex/. Figures come from parts/statues/ once they are accepted; until then stand-ins (my own first sculpts for the pool figures,
made by sculpt.py and kept in cache/; --fresh sculpts them again). Steps and choices are in NOTES.md."""
import argparse, json, math, pathlib, struct, sys
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import arch, geo, sdf, tex
from geo import mesh, obj, material

a = argparse.ArgumentParser(); a.add_argument('--q', type=float, default=1., help='texture size factor'); a.add_argument('--fresh', action='store_true')
a.add_argument('--trial', default='', help='figures to try, by comma: the newest from parts/statues/, written to cache/trial_<names>/ instead of part.blend and part.glb')
a.add_argument('--folder', default='', help='write to cache/trial_<folder>/ instead of part.blend and part.glb (without it the names in --trial)')
o = a.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
L = json.loads((HERE.parent.parent / 'layout.json').read_text()); CX, CY = L['fountain_south']['centre']; Z0 = L['ground_z']['pavement_and_square']
LIVE = HERE.parent / 'statues'; TRIAL = [n for n in o.trial.split(',') if n]; NAME = o.folder or '_'.join(TRIAL); OUT = HERE / 'cache' / f'trial_{NAME}' if NAME else HERE; OUT.mkdir(exist_ok=True)
STATUES = HERE / 'cache/figures'       # our own copies of released figures (cache/<name>.npz, tex/<name>*.webp): the statues session writes over its files while it works
ACCEPTED = ('mermaid', 'triton', 'river_god', 'nymph', 'child', 'child_b')           # released figures, loaded from cache/figures/ with their own colours; anything in parts/statues/ is a trial and is ignored
JET = {'mermaid': (-.029, -.146, 1.721), 'triton': (-.029, -.146, 1.721)}      # where the water leaves, in the figure's own metres; an accepted npz's `mark_jet` overrides it
kit_mesh = sdf.Field.mesh
def outward(field):
    """The sculpting kit (frozen) winds its faces inwards. Turned round here, before anything is baked from them: shade, slope and normal map are read off these faces."""
    v, q = kit_mesh(field); return v, q if geo.volume(v, q) > 0 else q[:, ::-1]
sdf.Field.mesh = outward
import carve
for n in carve.PIECES:       # the consoles against the pier and the spouts' beast head: slow, kept in cache/
    if o.fresh or not (geo.CACHE / f'{n}.npz').exists(): carve.make(n, o.q)
if NAME: geo.NEW = OUT / 'tex'       # the pictures of the released part.blend stay as they are
bpy.ops.wm.read_factory_settings(use_empty=True); rng = np.random.default_rng(7)
coll = bpy.data.collections.new('fountain'); bpy.context.scene.collection.children.link(coll); O = (CX, CY, Z0); at = lambda r, deg, z=0.: (CX + r * math.cos(math.radians(deg)), CY + r * math.sin(math.radians(deg)), Z0 + z)

# ---------- textures and materials
wall, wall_len, stains = arch.wall()
m_wall = material('stone_wall', *tex.stone_wall(o.q, wall_len), vcol=True); m_block = material('stone_base', *tex.stone_base(o.q), vcol=True)
m_floor = material('pool_floor', tex.floor(o.q)[0], rough=.5); m_stain = material('rim_stain', tex.stain(o.q), rough=.85, blend=True)
centre, rows = arch.centre(); m_bronze = material('bronze', *tex.bronze(o.q, rows))
drops, foam = tex.streaks(o.q)
m_surf = material('water_surface', normal=tex.ripples(o.q), color=(.165, .455, .36), rough=.05, alpha=.5, nstrength=.7, vcol=True); m_surf['ripple'] = .06; m_surf['flow'] = [.012, .007]
m_bowl = material('water_bowl', normal=m_surf.node_tree.nodes['Image Texture'].image, color=(.07, .25, .22), rough=.05, alpha=.8); m_bowl['flow'] = [.05, .03]
# v of flying and falling water is seconds since it left the shell or the rim (growing downstream). The glTF export flips v and the viewer adds flow to the texture
# offset, so +1 a second carries the picture downstream at the true speed (checked in the browser: uv.y falls from rim to pool, so the offset must grow)
m_jets = material('water_jets', drops, rough=.25, blend=True, vcol=True, glow=.75); m_jets['flow'] = [0., 1.]
m_fall = material('water_curtain', drops, rough=.25, blend=True, vcol=True, glow=.75); m_fall['flow'] = [0., 1.]
m_foam = material('water_foam', foam, rough=.45, blend=True, glow=.6)

# ---------- figures: (mesh name, distance from the centre, height of its base, directions in degrees, extra turn)
def standin(name):
    """Rough clay shape until the sculpted figure is accepted."""
    from sdf import ell, tube
    f = sdf.Field((-.7, -1.2, -.05), (.7, .5, 1.6), .03)
    if name == 'child':
        f.add(tube([(0, 0, .0), (0, 0, .5), (0, -.02, .84)], [.13, .15, .14], [.1, .12, .11]), .05); f.add(ell((0, -.03, 1.05), (.12, .13, .14)), .03)
        for sx in (1, -1): f.add(tube([(sx * .14, -.02, .8), (sx * .2, -.06, .56), (sx * .17, -.1, .42)], .04), .03)
    else:      # seated with the back to the shaft (+y), legs under drapery stretched out along the arm and turned a little
        f.add(tube([(0, .12, .28), (0, .2, .58), (0, .17, .80)], [.2, .17, .2], [.14, .12, .13], (0, 1, 0)), .08); f.add(ell((0, .14, .98), (.1, .115, .13)), .04)
        f.add(tube([(.2, .15, .78), (.3, .0, .55), (.22, -.2, .40)], .055), .04); f.add(tube([(-.2, .15, .78), (-.32, .12, .55), (-.3, .0, .3)], .055), .04)
        f.add(tube([(0, .1, .2), (.08, -.35, .3), (.12, -.75, .2), (.1, -1.0, .08)], [.3, .26, .2, .14], [.2, .17, .12, .07], (0, 0, 1), info=True), .08, disp=lambda X, Y, Z, U: .012 * np.sin(U[1] * 7 + U[0] * 6))
    v, q = f.mesh(); u = np.arctan2(v[:, 1], v[:, 0] + 1e-9) / (2 * np.pi) * .35 + (.75 if name == 'child' else .25); uv = np.column_stack([u, np.clip(v[:, 2] / 1.25, .02, .98)])[q]
    me = mesh(name, [dict(v=v, f=q, uv=uv)]); me.uv_layers.remove(me.uv_layers['lightmap']); return me      # no lightmap layer: a stand-in must not take space in the bake
# pool figures face outwards and blow the water back over the shoulder to the centre; places and turns (good to about 15 degrees) are from parts/statues/ORIENTATION.md
PLACE = [('triton', arch.FIG_R, arch.BLOCK_TOP, (0, 180), 150), ('mermaid', arch.FIG_R, arch.BLOCK_TOP, (90, 270), 205),
         ('river_god', .62, arch.BASE_TOP, (135, 315), 180), ('nymph', .62, arch.BASE_TOP, (45, 225), 180), ('child', .22, 4.48, (45, 135, 225, 315), 180)]
if 'child_b' in (*ACCEPTED, *TRIAL): PLACE[-1:] = [('child', .22, 4.48, (45, 225), 180), ('child_b', .22, 4.48, (135, 315), 180)]      # two children, alternating round the column
m_rough = material('rough_figures', tex.rough_figures(), rough=.6)
for name, r, z, dirs, turn in PLACE:
    src = LIVE if name in TRIAL else STATUES if name in ACCEPTED else None
    if src:
        d = np.load(src / 'cache' / f'{name}.npz'); me = mesh(name, [dict(v=d['v'], f=d['f'], uv=d['uv'])], sharp=180)
        me.materials.append(material(name, geo.load_tex(name, folder=src / 'tex'), *(geo.load_tex(name + x, False, src / 'tex') for x in ('_n', '_orm'))))
        if 'mark_jet' in d.files: JET[name] = tuple(d['mark_jet'])
    else: me = standin(name); me.materials.append(m_rough)
    for k, d in enumerate(dirs):       # figures are modelled facing -Y; turn 0 faces the centre, 180 looks outwards
        obj(f'{name}.{k}', me, coll, loc=at(r, d, z), rot=math.radians(d - 90 + turn))

# ---------- stone, bronze
big, blk = arch.plinth(); single = []
single += [obj('basin_wall', mesh('basin_wall', wall, sharp=25), coll, m_wall), obj('pool_floor', mesh('pool_floor', arch.floor()), coll, m_floor), obj('plinth', mesh('plinth', big, sharp=25), coll, m_block), obj('rim_stains', mesh('rim_stains', stains), coll, m_stain)]
single.append(obj('bronze_centre', mesh('bronze_centre', centre), coll, m_bronze))
block = mesh('figure_block', blk, sharp=25); block.materials.append(m_block)
for k in range(4): obj(f'figure_block.{k}', block, coll, loc=at(arch.FIG_R, 90 * k), rot=k * math.pi / 2)
P = arch.refine(arch.PENDANT, .02); pend = mesh('pendant', [arch.small(arch.lathe(P, 14, arch.lobed(P, ((-.13, -.005, 7, .02, 0),))), rows)]); pend.materials.append(m_bronze)
for k in range(8): obj(f'pendant.{k}', pend, coll, loc=at(arch.PENDANT_R, 22.5 + 45 * k, arch.PENDANT_H))
def carved(n, put=((1, 0, 0, 0),)):
    """A sculpted piece as one mesh (one draw), put down once or more: size, turn, distance from the axis, height above the paving."""
    d = np.load(geo.CACHE / f'{n}.npz'); R = lambda t: np.array([[math.cos(t), math.sin(t), 0], [-math.sin(t), math.cos(t), 0], [0, 0, 1]])
    me = mesh(n, [dict(v=d['v'] * k @ R(t + (math.pi / 2 if r else 0)) + [r * math.cos(t), r * math.sin(t), z], f=d['f'], uv=d['uv']) for k, t, r, z in put], sharp=180); me.materials.append(material(n, *(geo.load_tex(n + x, not x) for x in ('', '_n', '_orm')))); return me
brk = carved('console')
for k in range(4): obj(f'bracket.{k}', brk, coll, loc=at(.42, 90 * k, arch.BASE_TOP), rot=math.radians(90 * k + 90))      # between the arms, backs against the shaft
single.append(obj('beast_heads', carved('beast', [(1, math.radians(45 + 90 * k), .175, 7.20) for k in range(4)] + [(.42, arch.SPOUT0 + 2 * math.pi * k / arch.SPOUTS, 1.0, 6.44) for k in range(arch.SPOUTS)]), coll))      # the vase's four heads, pouring into the upper bowl, and a small one at each of its spouts

# ---------- water. Jets start where the figures' shells let the water go: the mark is in the figure's own space and turns with it
def turned(p, deg):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return (p[0] * c - p[1] * s_, p[0] * s_ + p[1] * c, p[2])
starts = [(d, turned(JET[name], turn)) for name, r, z, dirs, turn in PLACE[:2] for d in dirs]
jets, lands = arch.water_jets(rng, starts); nozzles = []; b0, b1 = rows['bowl'][:2]; wet = dict(plain=(b0 + .02 * (b1 - b0), b0 + .08 * (b1 - b0)))      # paint of the dark underside of the bowl
for k, (deg, st) in enumerate(starts):      # a short pipe in the shell's mouth; the stream starts at its tip (photo 48). 14 cm: shorter ones ended in the air of the hollow
    p0, v0 = arch.jet_launch(st, k); u = v0 / np.linalg.norm(v0); q = arch.small(arch.frustum(p0 - .14 * u, p0 + .004 * u, .016, .012), wet, .7, .05)
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg)); v = q['v']; q['v'] = np.column_stack([v[:, 0] * c - v[:, 1] * s_, v[:, 0] * s_ + v[:, 1] * c, v[:, 2]]); nozzles.append(q)
single += [obj('jet_nozzles', mesh('jet_nozzles', nozzles), coll, m_bronze), obj('water_surface', mesh('water_surface', arch.water_level()), coll, m_surf), obj('water_bowls', mesh('water_bowls', arch.water_bowls()), coll, m_bowl),
           obj('water_foam', mesh('water_foam', arch.water_foam(lands, rng)), coll, m_foam), obj('water_jets', mesh('water_jets', jets), coll, m_jets), obj('water_curtain', mesh('water_curtain', arch.water_curtain(rng)), coll, m_fall)]
for ob in single: ob.data.transform(Matrix.Translation(O))      # single objects: transforms applied

# ---------- save, and check what others rely on
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'part.blend'), relative_remap=True)
bpy.ops.export_scene.gltf(filepath=str(OUT / 'part.glb'), export_format='GLB', export_extras=True, export_image_format='AUTO', export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                          export_cameras=False, export_lights=False, export_tangents=False, export_yup=True)
count = lambda keep: sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob in coll.objects if keep(ob.name.split('.')[0])); names = [x[0] for x in PLACE]
raw = (OUT / 'part.glb').read_bytes(); n = struct.unpack('<I', raw[12:16])[0]; g = json.loads(raw[20:20 + n]); tris = count(lambda nm: True)
print('BUILT', len(coll.objects), 'objects,', tris, 'triangles,', round(len(raw) / 1e6, 2), 'MB glb')
print('of which figures:', count(lambda nm: nm in names), 'triangles; water:', count(lambda nm: nm.startswith('water')), '; fountain itself:', count(lambda nm: nm not in names))
print('materials:', {m['name']: (m.get('extras'), m.get('alphaMode')) for m in g['materials']})
assert tris < 500_000 and len(raw) < 32e6, 'over budget'
ex = {m['name']: m.get('extras', {}) for m in g['materials']}      # the viewer animates water from these; a lost one shows as dead water, so fail loudly
assert all(k in ex['water_surface'] for k in ('ripple', 'flow')) and all('flow' in ex[n] for n in ('water_bowl', 'water_jets', 'water_curtain')), f'water extras missing in part.glb: {ex}'
def closed(me):                       # every edge between two faces, as tools/bake.py tests it
    t = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('edge_index', t); return (np.bincount(t, minlength=len(me.edges)) != 2).mean() < .002
for me in {ob.data for ob in coll.objects}:      # what the light bake needs (CONTRACT.md); overlaps are not tested here
    if 'lightmap' in me.uv_layers:
        uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['lightmap'].uv.foreach_get('vector', uv); assert uv.min() >= 0 and uv.max() <= 1, f'lightmap UV outside 0..1: {me.name}'
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('vertices', t); v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v)
    assert not closed(me) or geo.volume(v.reshape(-1, 3), t.reshape(-1, 3)) > 0, f'faces look inwards: {me.name} (old cache? build with --fresh)'
print('light bake checks passed: lightmap UVs inside 0..1, closed meshes face outwards')
