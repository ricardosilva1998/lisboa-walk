# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures and checks of trees.py. python3 tools/slot.py blender -b --factory-startup -P parts/props/trees_preview.py -- <view> --out parts/props/cache/x.png [options of tools/render.py]
Several pictures in one job: put ` + ` between them.
Views: `all` (every kind, near), `mid`, `far`, each also with `:<kinds, comma>` (two shapes of each), a kind (its three shapes, near), `levels:<kind>` (near, middle, far side by side), `street:<kind>` (an avenue of it, near to far, planted by trees.stand). `check` or `check:<kinds, comma>` prints triangles and tests every kind.
Light and camera model are those of tools/render.py; the square's boxes are taken away. The view looks along +x, the row stands along y."""
import pathlib, random, sys, traceback
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); f = D.parents[1] / 'tools/render.py'; head = sys.argv[:sys.argv.index('--') + 1]; import trees
ROW = [('plane', 0, 7.2), ('nettle', 0, 5.2), ('pine', 1, 5.), ('date_palm', 2, 4.4), ('washingtonia', 2, 2.3), ('olive', 0, 3.2), ('olive', 2, 1.6), ('olive_pot', 0, .8)]
done = trees.TEX / 'trees_far.json'; BAKED = done.read_text() if done.exists() else ''       # a kind without far pictures shows and checks near and middle only
def levels(kind): return ('near', 'mid', 'far') if kind == 'olive_pot' or f'{kind}-2' in BAKED else ('near', 'mid')
def put(ms, x, y, turn=0., k=1.):
    out = []
    for me in ms: o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, -.02); o.rotation_euler[2] = turn; o.scale = (k, k, k); out.append(o)
    return out
def person(x, y):
    """1.8 m high"""
    m = bpy.data.materials.new('person'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .06, .04, 1)
    for r, h, z in ((.19, 1.5, .75), (.11, .26, 1.67)): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(x, y, z - .02)); bpy.context.object.data.materials.append(m)
def stage():
    for o in [o for o in bpy.data.objects if o.name.startswith(('ctx', 'square', 'pavement'))]: bpy.data.objects.remove(o)
    how, _, kind = view.partition(':'); R = random.Random(3)
    if how in ('all', 'mid', 'far'):
        row = [(n, k, trees.SHAPES[n][k].get('spread', 9.) / 2 + .6 if n in trees.SHAPES else .6) for n in kind.split(',') for k in (0, 2)] if kind else ROW; y = sum(w for *_, w in row); edge = y - 2 * row[0][2]
        for n, k, w in row: y -= w; put(getattr(trees, n)(shape=k, level='near' if how == 'all' else how), 0, y, .5); y -= w; print('PLACE', n, round(y + w, 1))
        person(-2.5, edge) if edge > 3 else person(0, y - .8)
    elif how == 'levels': kind, _, k = kind.partition(':'); k = int(k or 0); w = trees.SHAPES[kind][k].get('spread', 9.) + 1.5 if kind in trees.SHAPES else 1.2; [put(getattr(trees, kind)(shape=k, level=l), 0, w * (1 - i), .5) for i, l in enumerate(levels(kind))]; person(-3 if kind in trees.SHAPES else 3, w / 2)
    elif how == 'alfama': [put(trees.plane(0, height=13., spread=9., clear=3.8, trunk=.22), 0, 4.5), put(trees.nettle(0, height=6.2, spread=5.6, clear=2.1, trunk=.10), 0, -4.5)]; person(-2, 0)      # the small sizes parts/alfama asks for
    elif how == 'street':
        for args, at, _ in trees.stand(kind, [(i * 8.5, y) for i in range(24) for y in (-6.5, 6.5, 19.)]): x = at.translation.x; ms = getattr(trees, kind)(**args, level='near' if x < 40 else 'mid' if x < 95 or len(levels(kind)) < 3 else 'far'); [setattr(o, 'matrix_world', at) for o in put(ms, 0, 0)]
        person(12, -2)
    else: [put(getattr(trees, how)(shape=i), 0, 13. * (1 - i), .5) for i in range(3)]; person(-3, 6.5)
    [setattr(o, 'visible_shadow', False) for o in bpy.data.objects if '_far' in o.name]      # the pictures must not shade each other; the browser: castShadow off
    trees.let_light_through()
def one(kind, fn, shape, LIMIT):
    size, line = {}, []
    for level in levels(kind):
        ms = fn(shape=shape, level=level); t = [trees.tris(m) for m in ms]; v = np.concatenate([[p.co for p in m.vertices] for m in ms]); size[level] = np.r_[np.ptp(v[:, :2], 0), v[:, 2].max()]; line.append(f'{level} {sum(t)} {t if len(t) > 1 else ""}'); lim = {'near': 1500, 'mid': 260, 'far': 260}[level] if kind == 'olive_pot' else LIMIT[level]
        assert sum(t) <= lim and v[:, 2].min() > -.35 and all('wear' in m.color_attributes for m in ms), (kind, shape, level, t); assert all(a is b for a, b in zip(ms, fn(shape=shape, level=level)))
        if level == 'near': w = ms[0]; nl = w.corner_normals; bad = sum(sum(q.normal.dot(nl[l].vector) for l in q.loops) < 0 for q in w.loop_triangles if q.area > 1e-7); assert bad < .02 * t[0], (kind, 'turned round', bad); assert 'lightmap' in w.uv_layers; w = ms[-1]; nl = w.corner_normals; bad = sum(sum(q.normal.dot(nl[l].vector) for l in q.loops) < 0 for q in w.loop_triangles); assert bad < .1 * t[-1], (kind, 'leaves lit from behind', bad)
    if kind in ('plane', 'nettle', 'olive', 'pine'): line.append('sun on the ground ' + ' '.join(str(lit(fn(shape=shape, level=l), trees.SHAPES[kind][shape]['spread'] / 2, trees.SHAPES[kind][shape]['height'] * .65)) for l in ('near', 'mid')))
    print(f'{kind:13}{shape} ', ' | '.join(line), '| size', *(size[l].round(1).tolist() for l in size), flush=True); assert 'far' not in size or np.abs(size['near'][2] - size['far'][2]) < .06 * size['near'][2] + .1, size; assert np.abs(size['near'] - size['mid']).max() < .16 * size['near'].max() + .1, size
def lit(ms, R, z):
    """Share of the ground under the crown (radius R, middle at height z) that the sun reaches through the holes of the leaves"""
    sun = Vector((-.766, -.025, .643)).normalized(); rng = np.random.default_rng(0); im = next(n.image for m in ms for q in m.materials if 'leaf' in q.name for n in q.node_tree.nodes if n.type == 'TEX_IMAGE'); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)[..., 3]; B = []; hits = 0
    for m in ms: B.append((BVHTree.FromPolygons([q.co for q in m.vertices], [q.vertices for q in m.polygons]), m, 'leaf' in m.materials[0].name))
    for _ in range(500):
        a, r = rng.uniform(0, 6.283), .75 * R * rng.random() ** .5; start = Vector((r * np.cos(a), r * np.sin(a), z)) - sun * 40
        for tree, m, leaves in B:
            o = start
            while o is not None:
                p, _, i, _ = tree.ray_cast(o, sun)
                if p is None: o = None; continue
                f = m.polygons[i]; v = [m.vertices[q].co for q in f.vertices]; uv = m.uv_layers['UVMap'].uv
                if leaves: e = v[1] - v[0]; g = v[3] - v[0]; s, t = (np.clip((p - v[0]).dot(k) / k.dot(k), 0, 1) for k in (e, g)); u = [uv[q].vector for q in f.loop_indices]; q = u[0] + (u[1] - u[0]) * float(s) + (u[3] - u[0]) * float(t); solid = px[min(h - 1, int(q.y * h)), min(w - 1, int(q.x * w))] > .42
                else: solid = True
                if solid: break
                o = p + sun * .002
            if o is not None: hits += 1; break
    return round(1 - hits / 500, 2)
def check(kinds):
    LIMIT = dict(near=8000, mid=1300, far=60); wrong = []
    for kind in kinds:
        fn = getattr(trees, kind)
        for shape in range(3):
            try: one(kind, fn, shape, LIMIT)
            except AssertionError as e: print('FAILED', kind, shape, e, flush=True); wrong.append((kind, shape))
    assert not wrong, wrong
src = f.read_text(); cut = 'bpy.ops.render.render('; assert src.count(cut) == 1; code = compile(src.replace(cut, 'stage(); ' + cut), str(f), 'exec'); rest = sys.argv[len(head):]; failed = 0
while rest:
    n = rest.index('+') if '+' in rest else len(rest); view, *own = rest[:n]; rest = rest[n + 1:]; sys.argv = head + own
    try:
        if view.startswith('check'): bpy.ops.wm.read_factory_settings(use_empty=True); check(view[6:].split(',') if view[6:] else (*trees.KINDS, 'olive_pot'))
        else:
            g = {**globals(), '__file__': str(f), '__name__': 'render'}
            try: exec(code, g)
            finally: g['lock'].close()                                               # or the next picture waits for this one for ever
    except Exception: traceback.print_exc(); failed = 1                              # the other pictures are still made
sys.exit(failed)
