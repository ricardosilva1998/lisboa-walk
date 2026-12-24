# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""West row of Rossio, from the table in west_houses.py. python3 tools/slot.py blender -b --factory-startup -P parts/west/build.py [-- --only P,A [--save]]
The kit of parts/buildings is imported, never changed."""
import hashlib, math, pathlib, random, sys, time, types
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]
import bpy, numpy as np, tex
tex.TEX, tex.PH = HERE / 'tex', HERE / 'cache/ph'         # before any call: the kit must not write into its own folder
import fronts, mats, mesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import west_carmo, west_shell, west_shops, west_tex
from west_houses import HOUSES, X
from west_signs import REAL, ROOMS
LIMIT = 280_000; SRC = (HERE / 'west_tex.py').read_text() + (HERE.parent / 'buildings/tex.py').read_text()
WALL = dict(yellow=(.72, .62, .34), lemon=(.70, .66, .36), pale=(.68, .65, .50), cream=(.62, .57, .45), white=(.72, .70, .65), deep=(.66, .50, .24), grey=(.55, .54, .52))
PLAIN = {'render': None, 'dull': ((.16, .15, .14), .95), 'dark': ((.03, .035, .035), .5), 'black': ((.02, .02, .022), .6), 'red': ((.55, .03, .04), .8), 'brick': ((.45, .22, .17), .9), 'orange': ((.62, .36, .07), .9), 'pine': ((.010, .024, .019), .45), 'snow': ((.80, .80, .785), .6)}

def paint(name, f, *a):
    """Paint a picture only when its orders or the painter changed since the last build."""
    stamp = HERE / 'cache' / f'{name}.key'; key = hashlib.md5((SRC + repr(a)).encode()).hexdigest()
    if not stamp.exists() or stamp.read_text() != key or not list((HERE / 'tex').glob(name + '_c.webp')): t = time.time(); f(*a); stamp.write_text(key); print(f'painted {name} in {time.time() - t:.0f} s')
def sheets(houses):
    """All painted sheets of the finished houses, and the kit's idea of where each lies on its wall (a hand's breadth wider than the wall, for mouldings that turn a corner)."""
    for k in west_tex.KINDS: paint('canal_' + k, west_tex.canal, k)
    for n in ('interiors', 'render', 'graffiti', 'cobble', 'walls', 'back', 'back2', 'panel', 'sprig', 'lace', 'damp', 'tags', 'pale'): paint(n, getattr(west_tex, n))
    paint('rooms', west_tex.rooms, ROOMS)
    if west_shops.PRINTS: paint('prints', west_tex.prints, west_shops.PRINTS)
    B = {b.key: types.SimpleNamespace(y0=b.y0 - .12, y1=b.y1 + .12, z0=b.z0, z1=b.z1) for b in houses}
    for b in houses:
        if b.done: s, p = B[b.key], b.paint; w = 2 ** round(math.log2((b.y1 - b.y0) * 105)); paint('facade_' + b.key, west_tex.sheet, b.key, s.y0, s.y1, s.z0, s.z1, w, 2048, p['base'], b.ops, p['seed'])
    for i, (k, S) in enumerate(fronts.STREET.items()): B['st_' + k] = S; paint('facade_st_' + k, west_tex.sheet, 'st_' + k, S.y0, S.y1, S.z0, S.z1, S.w, S.h, S.base, S.ops, S.seed)
    return B
def dress(B, plain):
    M = mats.materials(tex.TEX, {'facade_' + k: k.startswith('st_') for k in B if k not in plain}); M |= {'canal_' + k: mats._material('canal_' + k, img='canal_' + k, rough=.95, ior=1.2, tint=True, tex=tex.TEX) for k in west_tex.KINDS}
    M |= {k: mats._material('west_' + k, *v) for k, v in PLAIN.items() if v} | {'wall_' + k: mats._material('wall_' + k, c, .9) for k, c in WALL.items()}; M |= {k: mats._material(k, img=k, rough=.9, tint=True, tex=tex.TEX) for k in ('render', 'pale')}; M['graffiti'] = mats._material('graffiti', img='graffiti', rough=.8, tex=tex.TEX); M['street'] = mats._material('cobble', img='cobble', rough=.8, tex=tex.TEX); M['yellow'] = M['wall_yellow']
    for k, r, t in (('cards', .55, True), ('cards2', .5, True), ('cards3', .5, True), ('walls', .6, False), ('back', .92, False), ('back2', .92, False), ('tags', .9, False), ('panel', .4, False), ('damp', .92, False)) + (('prints', .3, False),) * bool(west_shops.PRINTS): M[k] = mats._material('west_' + k, img=k, rough=r, tint=t, tex=tex.TEX)
    M['glass'] = mats._material('west_glass', img='interiors', rough=.03, ior=1.5, wavy=True, tex=tex.TEX)      # the kit's panes mirror the sunlit side of the square so strongly that they turn orange; photo 12 has them dark
    M['shopglass'] = mats._material('shopglass', (.86, .93, .95), .03, 1, ior=1.7, alpha=.09, wavy=True)      # a pane has two faces and mirrors about 8 % (1.8); 12 and 15 show a little less. The streaks in the walk come from app/shaders.js, not from here
    M['room'] = mats._material('room', img='rooms', rough=.8, tex=tex.TEX)
    for k, r in (('cards', .55), ('cards2', .5), ('cards3', .5), ('walls', .6), ('room', .8)): M |= {k + q: mats._material(f'west_{k}{q}', img='rooms' if k == 'room' else k, rough=r, tint=k[0] == 'c', tex=tex.TEX) for q in ('_mid', '_lit')}
    for k, g in (('room', .05), ('walls', .07), ('cards', .06), ('cards2', .06), ('cards3', .06), ('cards_mid', .13), ('cards2_mid', .13), ('cards3_mid', .13), ('walls_mid', .14), ('room_mid', .09), ('cards_lit', .26), ('cards2_lit', .26), ('cards3_lit', .26), ('walls_lit', .24), ('room_lit', .15), ('wares', .08), ('azulejo', .08)):      # a little lamp light in every shop, in the colours of its own picture: without the bake the viewer leaves rooms black. By day an opening stays darker than the stone beside it, but for the few lit ones
        t = M[k].node_tree; pic = next(n for n in t.nodes if n.type == 'TEX_IMAGE'); I = t.nodes['Principled BSDF'].inputs; t.links.new(pic.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = g
    M['dummies'] = cut(mats._material('west_dummies', img='dummies', rough=.7, tint=True, tex=tex.TEX), 'dummies'); nt = M['dummies'].node_tree; I = nt.nodes['Principled BSDF'].inputs; nt.links.new(next(n for n in nt.nodes if n.type == 'TEX_IMAGE').outputs[0], I['Emission Color']); I['Emission Strength'].default_value = .13
    M['oldglass'] = mats._material('oldglass', (.10, .12, .105), .12, ior=1.6)
    for k, r in (('sprig', .7), ('lace', .5)): M[k] = cut(mats._material('leaf_' + k if k == 'sprig' else 'west_' + k, img=k, rough=r, tint=k == 'sprig', tex=tex.TEX), k)
    mats.SIZE |= dict(render=4.2, pale=4.2, street=3.)
    return M

def cut(m, img):
    """Let the picture's own alpha decide what is solid: a hard edge, as the viewer's leaves have."""
    nt = m.node_tree; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE'); t.image.alpha_mode = 'CHANNEL_PACKED'; g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .42; nt.links.new(t.outputs['Alpha'], g.inputs[0]); nt.links.new(g.outputs[0], nt.nodes['Principled BSDF'].inputs['Alpha']); m.use_backface_culling = False; return m
def tight(obs, spots):
    """The sun stands behind the row: from inside a house no ray towards the back, up or sideways may get out."""
    v, f = [], []
    for ob in obs: n = len(v); v += [ob.matrix_world @ p.co for p in ob.data.vertices]; f += [[n + i for i in p.vertices] for p in ob.data.polygons]
    tree = BVHTree.FromPolygons(v, f); rnd = random.Random(1755); bad = []
    for name, p in spots:
        for _ in range(1500):
            d = Vector([rnd.gauss(0, 1) for _ in range(3)]).normalized(); d.x = -abs(d.x); hit, *_ = tree.ray_cast(Vector(p), d)
            if hit is None: bad.append((name, tuple(round(c, 2) for c in d)))
    return bad

def holes(obs):
    """What tight() cannot see: a window or shop with nothing behind it, or only faces turned away, which the browser leaves out. From the street, straight on and far to both sides, every line into an opening must end on a solid face that looks back."""
    v, f, own = [], [], []; solid = lambda m: m.name.split('.')[0] not in ('shopglass', 'lampglass', 'lace', 'sprig', 'dummies', 'west_dummies')
    for ob in obs: n = len(v); v += [ob.matrix_world @ p.co for p in ob.data.vertices]; f += [[n + i for i in p.vertices] for p in ob.data.polygons]; own += [ob.data.materials[p.material_index] for p in ob.data.polygons]
    tree = BVHTree.FromPolygons(v, f); bad = {}
    for ob in obs:
        shop = ob.name.endswith('_shop')
        if not (shop or 'sash' in ob.name or 'dormer' in ob.name): continue
        q = np.array([p.co for p in ob.data.vertices]); lo, hi = q.min(0) + .06, q.max(0) - .06
        if shop: lo[2], hi[2] = .3, 3.6
        for y in np.linspace(lo[1], hi[1], max(5, round((hi[1] - lo[1]) / .25))):
            for z in np.linspace(lo[2], hi[2], 9):
                aim = ob.matrix_world @ Vector((-.15, y, z))
                for side in (-24, -8, 0, 8, 24):
                    eye = ob.matrix_world @ Vector((14, y + side, 0)); eye.z = 1.7; d = (aim - eye).normalized(); at, k = eye, None
                    while (h := tree.ray_cast(at, d))[0] is not None:
                        m = own[h[2]]
                        if solid(m) and (h[1].dot(d) < 0 or not m.use_backface_culling): k = h; break
                        at = h[0] + d * .001
                    if k is None: bad[ob.name] = bad.get(ob.name, 0) + 1
    return bad

def rooms_apart(only):
    """No shop may reach into another one round the corner: its walls would stand in the neighbour's window."""
    R = []
    for k in only:
        for g, e in [(HOUSES[k], 0), *((g, g['end']) for g in HOUSES[k]['sides'])]:
            for s in g.get('front', {}).get('shops', []):
                if 'room' in s: (a, c), (p, q) = s['y'], s.get('spread', (.22, .22)); a, c, d0, d1 = a - p, c + q, .31, .31 + s.get('depth', 4.6); (y0, y1) = HOUSES[k]['y']; R.append((k, s['kind'], *((d0, d1, a, c) if not e else (a, c, y1 - d1, y1 - d0) if e == 'N' else (-c, -a, y0 + d0, y0 + d1))))
    for i, r in enumerate(R):
        for t in R[:i]: assert min(r[3], t[3]) - max(r[2], t[2]) < .13 or min(r[5], t[5]) - max(r[4], t[4]) < .13, (r, t)
def main():
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ALL = [*HOUSES, 'Y']; only = arg[arg.index('--only') + 1].split(',') if '--only' in arg else ALL
    bpy.ops.wm.read_factory_settings(use_empty=True); top = bpy.data.collections.new('west'); bpy.context.scene.collection.children.link(top); (HERE / 'cache').mkdir(exist_ok=True); (HERE / 'tex').mkdir(exist_ok=True)
    rows = {k: west_shell.yellow() if k == 'Y' else west_shell.house(k) for k in only}; own = [k for k in only if k != 'Y']; rooms_apart(own); houses = [b for q in rows.values() for b in q]; B = sheets(houses); M = dress(B, {b.key for b in houses if not b.done}); uv = mats.autouv(B); shared, tris, front = {}, {}, Matrix.Translation((X, 0, 0))
    def put(m, name, frame=front, lightmap=True, ends=None):
        if not m.f: return
        if lightmap and {'sprig', 'lace', 'dummies'} & set(m.m):      # cut-out pictures get no lightmap: the viewer lights them from the sky
            for q, part in m.split(lambda mat, c: mat in ('sprig', 'lace', 'dummies')).items(): put(part, name + '_leaf' * q, frame, not q, ends)
            return
        if ends:                                # old walls are never plumb, but the bend dies out towards a corner, where the side front starts
            v = np.array(m.v, float); y = v[:, 1:2]; k = np.ones_like(y)
            for e in ends: k *= np.clip(np.abs(y - e) / 1.5, 0, 1)
            m.v = (v + (mesh.wobble(v.copy()) - v) * k).tolist()
        ob = mesh.build(m, name, top, M, uv, lightmap=lightmap); ob.matrix_world = frame; return ob
    def hang(m, name, own, frame):              # one mesh for all copies
        if id(m) not in shared: ob = mesh.build(m, name, top, M, uv); shared[id(m)] = ob.data
        else: ob = bpy.data.objects.new(name, shared[id(m)]); top.objects.link(ob)
        ob.name = own; ob.matrix_world = frame
    kind = lambda mat, c: '_metal' if mat in mats.THIN else '_inside' if c[0] < -.45 else ''
    for k in only:
        for b in rows[k]:
            if not b.done: M[b.fac] = M['wall_' + HOUSES[k]['wall']]
            c = 'side' not in b.key and k != 'Y' and [y for e, y in zip('SN', HOUSES[k]['y']) if e in HOUSES[k]['hip']]
            put(b.m, b.key + '_wall', b.frame, True, c); put(b.iron, b.key + '_iron', b.frame, False, c); put(b.glass, b.key + '_glass', b.frame)
            if b.street:
                for q, part in b.street.split(kind).items(): put(part, f'{b.key}_shop{q}', b.frame, q != '_metal')
            for n, m in b.brands.items(): assert 'brand_' + n not in top.objects, n; put(m, 'brand_' + n, b.frame, False)
            for i, (m, name, y, z, *o) in enumerate(b.inst): hang(m, name, f'{b.key}_{name}_{i}', b.frame @ Matrix.Translation((o[0] if o else 0, y, z)) @ Matrix.Rotation(o[1] if len(o) > 1 else 0, 4, 'Z'))
    fronts_ = [g['front'] for k in own for g in (HOUSES[k], *HOUSES[k]['sides']) if 'front' in g]; want = {'brand_' + s['brand'] for f in fronts_ for s in f['shops'] if 'brand' in s} | {'brand_' + HOUSES[k]['fan'].lower() for k in own if 'fan' in HOUSES[k]}
    want |= {'brand_' + REAL[q[0]] for f in fronts_ for s in f['shops'] for q in s.get('sign', []) if q[0] in REAL}
    assert want == {o.name for o in top.objects if o.name.startswith('brand_')}, want      # chains can be hidden before anything is published (CONTRACT.md)
    if only == ALL: [put(m, n) for n, m in west_shell.extras().items()]
    if 'Y' in only: put(west_carmo.between(), 'Y_between', Matrix())
    if 'P' in only: put(west_carmo.graffiti(), 'P_graffiti', Matrix())
    if 'A' in only: put(west_carmo.carmo(), 'carmo_street', Matrix()); [hang(west_carmo.street_lamp(), 'carmo_street_lamp', f'carmo_lamp_{i}', Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, 'Z')) for i, p in enumerate(west_carmo.LAMPS)]
    for ob in top.objects: n = sum(len(p.vertices) - 2 for p in ob.data.polygons); k = ob.name.split('_')[0]; s = 'windows' if 'sash' in ob.name or 'dormer' in ob.name else 'rails' if ob.name.endswith('iron') else 'shops' if '_shop' in ob.name else 'walls'; tris[k, s] = tris.get((k, s), 0) + n
    for k, n in tris.items(): print(f'{k[0]:8}{k[1]:9}{n:7}')
    total = sum(tris.values()); print('TRIANGLES', total, 'objects', len(top.objects)); assert total < LIMIT
    bpy.context.view_layer.update(); obs = [o for o in top.objects]; spots = [(k, (X - 3, sum(HOUSES[k]['y']) / 2, z)) for k in own for z in (7, 14)]; bad = tight(obs, spots); print('LEAKS', len(bad), bad[:12]); gone = holes(obs); print('HOLES', gone)
    if '--save' in arg or only == ALL: assert not bad and not gone or '--save' in arg; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True); print('SAVED')
if __name__ == '__main__': main()
