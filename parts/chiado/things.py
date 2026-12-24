# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lamps, trees, benches (from parts/trees_lamps), bollards, railing, tram masts and wires (made here) -> glb/things.glb, data/things.json (what you bump into), collection 'things' in things.blend.
python3 tools/slot.py blender -b --factory-startup -P parts/chiado/things.py"""
import json, math, pathlib, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from ground import H; O = json.loads((HERE / 'data/outline.json').read_text()); W = json.loads((HERE / 'data/map.json').read_text())['ways']
LAMPS = [(-390.5, -241.9, 25), (-371.5, -250.7, 25), (-383.0, -264.6, 25), (-345.2, -276.0, 40), (-441.5, -237.0, 80), (-459.5, -238.0, 80), (-441.5, -221.0, 80), (-461.0, -221.0, 80), (-401.2, -254.0, 25)]
LIMES = [(-441.1, -218.3), (-435.2, -219.2), (-428.0, -219.6), (-422.4, -223.1), (-430.0, -241.5), (-437.5, -242.3), (-446.0, -241.8), (-454.0, -241.0), (-463.5, -240.0), (-470.5, -236.0), (-471.0, -219.5), (-463.5, -214.5), (-424.5, -237.0)]
CHESTNUTS = [(-350.0, -283.5), (-353.8, -280.2), (-357.6, -278.6), (-349.6, -238.5), (-353.2, -246.5)]
BENCHES = [(-433.5, -224.5, 100), (-433.0, -234.5, 85), (-450.5, -217.8, 172), (-466.5, -228.8, 90), (-451.0, -240.3, 174)]
MASTS = [(-423.8, -217.0), (-426.5, -243.2), (-468.8, -242.0), (-473.6, -217.0), (-376.5, -248.6), (-398.6, -206.4)]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; col = bpy.data.collections.new('things'); s.collection.children.link(col)
with bpy.data.libraries.load(str(HERE.parent / 'trees_lamps/part.blend')) as (src, dst): dst.objects = [n for n in ('lamp_ornate', 'bench') if n in src.objects]
with bpy.data.libraries.load(str(HERE.parent / 'south/part.blend')) as (src, dst2): dst2.objects = ['wall_lantern_long']
got = {o.name: o for o in dst.objects}; print({n: ([round(v, 2) for v in o.bound_box[0]], [round(v, 2) for v in o.bound_box[6]], [m.name for m in o.data.materials]) for n, o in got.items()}); posts, walls = [], []
# trees: the three nettle trees of the small objects session (parts/props/trees.py), near in full and the middle version as `_far`. Not joined: the exporter then writes white instead of the leaves' colour
sys.path.insert(1, str(HERE.parent / 'props')); import trees
for k in range(3):
    wood, leaves = (bpy.data.objects.new(f'nettle{k}{e}', me) for e, me in zip(('', '-leaves'), trees.nettle(shape=k, level='near', seed=4))); leaves.parent = wood; got[f'nettle{k}'], got[f'nettle{k}_far'] = wood, bpy.data.objects.new(f'nettle{k}_far', trees.nettle(shape=k, level='mid', seed=4)[0])
for o in list(s.collection.all_objects): [c.objects.unlink(o) for c in list(o.users_collection)]
# far copies: a quarter of the triangles, near.js swaps them in beyond 30 m
for n, o in list(got.items()):
    if n != 'lamp_ornate': continue
    me = o.data.copy(); got[n + '_far'] = f = bpy.data.objects.new(n + '_far', me)
    s.collection.objects.link(f); d = f.modifiers.new('d', 'DECIMATE'); d.ratio = .22; bpy.context.view_layer.update(); new = bpy.data.meshes.new_from_object(f.evaluated_get(bpy.context.evaluated_depsgraph_get())); f.modifiers.clear(); s.collection.objects.unlink(f); f.data = new; new.name = n + '_far'; new.validate()
got['wall_lantern'] = dst2.objects[0]
places = {}      # kind -> [x, y, z, turn, size]: each kind goes once into glb/kinds.glb, near.js sets the copies. In things.glb the walk's loader would join near and far copies into one mesh
def put(names, x, y, turn, k=1., r=.2, top=3., up=0., tall=1.):
    z = H(x, y) + up
    for n in names: places.setdefault(n, []).append([x, y, round(z, 3), turn, round(k, 3)] + [round(tall, 3)] * (tall != 1))
    posts.append(dict(x=x, y=y, r=round(r * k, 2), z0=round(z - .3, 2), z1=round(z + top * k, 2)))
for i, (x, y, t) in enumerate(LAMPS): put(['lamp_ornate'], x, y, t, 1, .22, 5)
HIGH = [t['height'] for t in trees.SHAPES['nettle']]      # photos 808, 811, 812: up to the third floor, 8.5 to 12 m, no two neighbours alike
for i, (x, y) in enumerate(LIMES + CHESTNUTS): kind = (0, 2, 1, 0, 1, 2)[i % 6]; high = 8.6 + 3.2 * (i * 7 % 11) / 10; wide = high / HIGH[kind] * (.86 + .3 * (i * 5 % 7) / 6); put([f'nettle{kind}'], x, y, i * 77 % 360, wide, .2, tall=high / HIGH[kind] / wide)
# wrought-iron wall lanterns of Rua Garrett (245, 250, 333), the long one of Rossio's south side: on the pier between two windows, arm 2.4 m above the first floor
HANG = [(-333, 1), (-297, 1), (-262, 1), (-236, 1), (-206, 1), (-176, 1), (-303, 0), (-279, 0), (-249, 0), (-221, 0), (-190, 0), (-160, 0)]      # x, north side
from shapely.geometry import Point, Polygon
ROWS = json.loads((HERE / 'data/houses.json').read_text()); STREET = Polygon(O['floor']); taken = []
for x, north in HANG:
    best = None
    for f in ROWS:
        (ax, ay), (bx, by) = f['a'], f['b']; L = math.dist(f['a'], f['b']); d = ((bx - ax) / L, (by - ay) / L)
        if abs(d[0]) < .9 or L < 6 or not (-300 < ay < -250): continue
        n = next((n for n in ((d[1], -d[0]), (-d[1], d[0])) if STREET.contains(Point((ax + bx) / 2 + 2 * n[0], (ay + by) / 2 + 2 * n[1]))), None)
        if n is None or (n[1] < 0) != bool(north): continue
        m = max(1, round(L / f.get('pitch', 3.1)))
        for i in range(1, m): q = (ax + d[0] * L * i / m, ay + d[1] * L * i / m); c = abs(q[0] - x); best = min(best or (99,), (c, q, n, f.get('base', sum(f['z']) / len(f['z']))))
    if best and best[0] < 9 and all(math.dist(best[1], t) > 12 for t in taken): _, q, n, base = best; taken.append(q); places.setdefault('wall_lantern', []).append([round(q[0], 2), round(q[1], 2), round(base + 4.12 + 2.4, 2), round(math.degrees(math.atan2(n[1], n[0])), 1), 1])
print('wall lanterns', places['wall_lantern']); assert len(taken) >= 8
for x, y, t in BENCHES:      # its origin is one end, 3 m long
    put(['bench'], x, y, t, 1, .4, .5); z = H(x, y); posts.extend(dict(x=round(x + math.cos(math.radians(t)) * d, 2), y=round(y + math.sin(math.radians(t)) * d, 2), r=.4, z0=round(z - .3, 2), z1=round(z + .5, 2)) for d in (.8, 1.6, 2.4))
# ---- green iron, all one mesh
bm = bmesh.new()
def turned(x, y, z, prof, n=10):
    rings = [[bm.verts.new((x + r * math.cos(k * 2 * math.pi / n), y + r * math.sin(k * 2 * math.pi / n), z + h)) for k in range(n)] for r, h in prof]
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])).smooth = True
    bm.faces.new(rings[-1])
def rod(a, b, r, n=5):
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat('Z', 'Y').to_matrix(); R = [[bm.verts.new(p + q @ Vector((r * math.cos(k * 2 * math.pi / n), r * math.sin(k * 2 * math.pi / n), 0))) for k in range(n)] for p in (a, b)]
    for k in range(n): bm.faces.new((R[0][k], R[0][(k + 1) % n], R[1][(k + 1) % n], R[1][k])).smooth = True
BOLLARD = [(.075, -.05), (.075, .10), (.052, .13), (.050, .80), (.066, .82), (.066, .86), (.045, .88), (.050, .93), (.030, .97), (.004, .98)]
def bollards(line, gap, inset, skip=lambda x, y: False):
    L = 0; line = [Vector(p) for p in line]; need = gap / 2
    for a, b in zip(line, line[1:]):
        d = (b - a).length; n = Vector((-(b - a).y, (b - a).x)) / max(d, 1e-6)
        while need <= d:
            p = a + (b - a) * need / d + n * inset; need += gap
            if not skip(p.x, p.y): z = H(p.x, p.y); turned(p.x, p.y, z, BOLLARD); posts.append(dict(x=round(p.x, 2), y=round(p.y, 2), r=.08, z0=round(z - .1, 2), z1=round(z + .98, 2)))
        need -= d
isle = W['97306179']['p']; ccw = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(isle, isle[1:])) > 0; bollards(isle if ccw else isle[::-1], 2.2, .55, lambda x, y: x < -429 or (-429.5 < y < -205 and -218 < y))      # round the east end of Camões (812)
bollards([(-298.75, -270.5), (-296.9, -261.9)], 1.7, .35)      # both ends of the part without cars
RAMP = [(-433.0, -213.55), (-452.6, -209.95), (-453.25, -213.45), (-433.2, -217.15)]
def railing(a, b, za, zb, low):      # green bars with a rail (811); low: how deep the wall below it goes
    L = math.dist(a, b); n = max(1, round(L / .13)); P = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, za + (zb - za) * t); rod(tuple(np.add(P(0), (0, 0, 1))), tuple(np.add(P(1), (0, 0, 1))), .022); rod(tuple(np.add(P(0), (0, 0, .12))), tuple(np.add(P(1), (0, 0, .12))), .014)
    for i in range(n): x, y, z = P(i / n); big = i == 0; rod((x, y, z - .05), (x, y, z + (1.04 if big else 1.0)), .024 if big else .008, 5 if big else 3)
    walls.extend(dict(ax=round(p[0], 2), ay=round(p[1], 2), bx=round(q[0], 2), by=round(q[1], 2), z0=round(min(za, zb) - low, 2), z1=round(max(za, zb) + 1, 2)) for p, q in ((a, b), (b, a)))
for a, b in zip(RAMP, RAMP[1:]):      # round three sides of the ramp
    m = max(2, round(math.dist(a, b) / 2)); P = [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m + 1)]
    for p, q in zip(P, P[1:]): railing(p, q, H(*p), H(*q), 3.4)
w = [q for q in O['wall'][::2] if q[3] - q[2] > .45]      # on the coping of the terrace, wherever one could fall
for a, b in zip(w, w[1:]):
    if math.dist(a[:2], b[:2]) < 4: railing(a[:2], b[:2], a[3] + .12, b[3] + .12, b[3] - b[2] + .3)
MAST = [(.15, -.05), (.15, 1.5), (.12, 1.55), (.10, 5.0), (.12, 5.02), (.12, 5.12), (.085, 5.15), (.075, 8.2), (.10, 8.25), (.02, 8.4)]
for x, y in MASTS: turned(x, y, H(x, y), MAST, 12); posts.append(dict(x=x, y=y, r=.16, z0=H(x, y) - .1, z1=H(x, y) + 8.4))
def mesh(name, mat): global bm; me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); bm = bmesh.new(); me.materials.append(mat); u = me.uv_layers.new(name='UVMap'); o = bpy.data.objects.new(name, me); col.objects.link(o); return o
def plain(name, c, rough, metal=0.): m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
mesh('green_iron', plain('chiado_iron', (.012, .045, .032), .42))
# ---- tram wires: over every track 5.6 m up, held by cross wires every 22 m that run to the houses or masts (339, 812)
inside = lambda q: -490 < q[0] < -338 and -292 < q[1] < -192
for w in W.values():
    if w['tags'].get('railway') != 'tram' or 'tunnel' in w['tags']: continue
    p = [q for q in w['p'] if inside(q)]; run = 0
    for a, b in zip(p, p[1:]):
        rod((*a, H(*a) + 5.6), (*b, H(*b) + 5.6), .006, 3); d = math.dist(a, b); run += d
        if run > 18 and d > .5: run = 0; u = ((b[1] - a[1]) / d, -(b[0] - a[0]) / d); e = [min(((x, y) for x, y in MASTS), key=lambda m: abs((m[0] - a[0]) * u[1] - (m[1] - a[1]) * u[0]) + (0 if ((m[0] - a[0]) * u[0] + (m[1] - a[1]) * u[1]) * k > 0 else 99)) for k in (1, -1)]; [rod((*a, H(*a) + 5.65), (*m, H(*m) + 7.6), .005, 3) for m in e if math.dist(a, m) < 26]
mesh('wires', plain('chiado_wire', (.02, .02, .02), .6))
(HERE / 'data/things.json').write_text(json.dumps(dict(posts=posts, walls=walls, places=places), separators=(',', ':'))); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'things.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=str(HERE / 'glb/things.glb'), export_format='GLB', export_yup=True, export_image_format='WEBP', export_image_quality=82, export_extras=True)
for o in list(col.objects): col.objects.unlink(o)
for n, whole in got.items():
    if n.removesuffix('_far') not in places: continue
    for o in (whole, *whole.children):
        if o.name not in col.objects: col.objects.link(o)
        o.name = n if o is whole else n + '-leaves'; o.matrix_world = Matrix(); o.data = o.data.copy(); o.data.name = o.name
        for q in o.material_slots: q.material = q.material.copy(); 'leaf' in q.material.name and setattr(q.material.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'], 'default_value', .075)      # a material of its own: the loader joins meshes that share one. Leaves hardly mirror: at flat angles the sun made them white, the sky grey
bpy.ops.export_scene.gltf(filepath=str(HERE / 'glb/kinds.glb'), export_format='GLB', export_yup=True, export_image_format='WEBP', export_image_quality=82, export_extras=True)
import struct; d = (HERE / 'glb/kinds.glb').read_bytes(); g = json.loads(d[20:20 + struct.unpack('<I', d[12:16])[0]]); at = d[28 + struct.unpack('<I', d[12:16])[0]:]
for m in g['meshes']:      # the leaves' green is in their corners, the picture is grey
    for q in m['primitives']:
        if 'leaf' in g['materials'][q['material']]['name']: c = g['accessors'][q['attributes']['COLOR_0']]; v = g['bufferViews'][c['bufferView']]; e = {5126: 'f', 5123: 'H', 5121: 'B'}[c['componentType']]; k = int(c['type'][-1]); z = struct.unpack_from('<%d%s' % (c['count'] * k, e), at, v.get('byteOffset', 0) + c.get('byteOffset', 0)); r, gr = sum(z[::k]), sum(z[1::k]); assert gr > 1.2 * r, (m['name'], r, gr)
print(len(posts), 'posts', [o.name for o in col.objects], [round((HERE / f'glb/{n}.glb').stat().st_size / 1e6, 1) for n in ('things', 'kinds')], 'MB')
