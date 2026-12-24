# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Street details of Rua dos Sapateiros, placed by rule, few and irregular: one mesh (one draw per material) in sapateiros_details.glb.
python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/sapateiros_details.py
parts/sapateiros/street.py (read only) gives the walls, the ground heights and the openings. World metres, +Y north, true heights.
Another street: keep the rules (piers = wall between two openings, the street's numbers) and change what is read from `street`."""
import sys, math, pathlib, random; D = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(D), str(D.parent / 'sapateiros')]
import bpy, numpy as np
from mathutils import Matrix, Vector
import details as d, street as S

r = random.Random(4); OUT = D / 'sapateiros_details.glb'; NORTH = -113.0      # nothing north of this (the square's A_street area ends at -103, the arch passage at -112.5)
bpy.ops.wm.read_factory_settings(use_empty=True); col = bpy.context.scene.collection; put_ = []
def put(me, x, y, z, deg, what):
    assert y < NORTH, (what, y); o = bpy.data.objects.new(what, me); col.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(deg), 4, 'Z'); put_.append(o); return o
def wall(side, y, me, z, what, out=.04, ground=False):
    """On (or at the foot of) a wall, front to the street; z above the pavement"""
    W = side == 'W'; x = S.wx(y) + out if W else S.ex(y) - out; deg = -90 - math.degrees(math.atan(S.DW)) if W else 90 - math.degrees(math.atan(S.DE))
    return put(me, x, y, S.pave(y) + z, deg, what)

# ---- piers: the wall between two ground-floor openings, frames taken off. The cinema front (house W1) stays bare
def piers(side):
    o = sorted(((y, w) for h, shops in S.SHOPS.items() if h[0] == side and h != 'W1' for y, w, *_ in shops), reverse=True)
    return [((a - wa / 2 + b + wb / 2) / 2, (a - wa / 2) - (b + wb / 2) - .30) for (a, wa), (b, wb) in zip(o, o[1:])]      # (middle, free width)
P = {s: [p for p in piers(s) if p[1] > .45] for s in 'WE'}
free = {s: r.sample(range(len(P[s])), len(P[s])) for s in 'WE'}      # each pier takes one thing
def pier(side, width):
    i = next(i for i in free[side] if P[side][i][1] >= width); free[side].remove(i); return P[side][i][0]

# ground things at the foot of piers, never before a door or a shop: (side, mesh, width along the wall, distance of its origin from the wall)
for side, me, width, out in (('W', d.delivery(0), 1.0, .06), ('E', d.delivery(2), .95, .06), ('E', d.flower_pot(), .45, .24), ('W', d.flower_pot(flowers=None, seed=2), .45, .24),
                             ('E', d.flower_pot(seed=5), .45, .22), ('E', d.crate('plastic'), .6, .28)):
    wall(side, pier(side, width) + r.uniform(-.06, .06), me, 0, 'ground', out, ground=True)
# one bicycle along a long stretch of the east wall
y = pier('E', 1.2); put(d.bicycle(), S.ex(y) - .42, y, S.pave(y), 180 - math.degrees(math.atan(S.DE)), 'bicycle')
# boxes with pipes down to the pavement, letter boxes, on other piers
for side, z, kw in (('E', 1.35, {}), ('W', 1.55, {}), ('E', 2.05, {'width': .22, 'height': .30}), ('W', 1.25, {'width': .24, 'height': .34})):
    wall(side, pier(side, .5), d.junction_box(drop=z - .05, **kw), z, 'box')
for side in 'EW': wall(side, pier(side, .55), d.letter_boxes(), 1.35, 'letters')
# beside house doors: bells on the stone, a flap in some
for side, door, w in (('E', -114.6, 1.15), ('E', -123.6, 1.20), ('W', -151.4, 1.35), ('W', -163.0, 1.35), ('E', -171.48, 1.2)):
    wall(side, door - w / 2 - .17, d.doorbells(), 1.42, 'bells', .06)
# street name at both ends of the block, above head height
for side, y, z in (('W', -126.3, 3.02), ('E', -172.45, 3.05)): wall(side, y, d.name_plate(), z, 'plate', .06)
# cables sagging along the fronts, above the shops
for side, y, L, z in (('E', -119.5, 9.0, 3.75), ('E', -142.3, 7.5, 3.6), ('E', -163.0, 10.0, 3.7), ('W', -167.0, 8.0, 3.55)):
    wall(side, y, d.cable_bundle(L), z, 'cable', .07)
# air conditioners and washing between or under upper windows
def upper(h, i, floor):      # world y of bay i, head and foot of that floor, lifted like the house
    H = S.HOUSES[h]; z0, z1, _ = H['floors'][floor]; lift = S.lift(*H['y']); return H['bays'][i], z0 + lift, z1 + lift
for h, i, f, dy in (('E4', 1, 0, 1.43), ('E4', 6, 1, 1.43), ('E3', 0, 1, 1.5), ('W3', 1, 2, 1.44), ('E2', 2, 1, 1.55)):
    y, z0, _ = upper(h, i, f); y -= dy; wall(h[0], y, d.air_conditioner(), z0 + .25 - S.pave(y), 'aircon', .02)
for h, i, f, s in (('E4', 4, 0, 1), ('E3', 2, 1, 2)):
    y, z0, _ = upper(h, i, f); wall(h[0], y, d.laundry(1.5, seed=s), z0 - .22 - S.pave(y), 'washing', .06)
# gratings by the kerbs
kerb = lambda K, y: float(np.interp(y, *zip(*K[::-1])))
for K, g, y in ((S.KERB_E, -1, -131.3), (S.KERB_W, 1, -148.7), (S.KERB_E, -1, -157.9)): put(d.drain_cover('grate'), kerb(K, y) + g * .18, y, S.road(y) + .004, 0, 'grate')
# scooters in the empty west parking bay: fronts to the kerb, two groups, the cinema's door left open between them
x = (kerb(S.KERB_W, -118) + S.BAY[0]) / 2 - .02
for n, y0, seed in ((4, -115.75, 3), (3, -123.3, 8)):
    for me, (u, v, t) in d.bike_row(n, gap=.82, seed=seed):
        y = y0 - 1.23 * (n > 3) - .82 * (n <= 3) - u; o = put(me, x, y, S.road(y), 112 + t + r.uniform(-4, 4), 'scooter'); bpy.context.view_layer.update()      # at a slant, so that they fit between kerb and posts
        o.location.x += -.29 - r.uniform(0, .06) - max((o.matrix_world @ p.co).x for p in me.vertices); bpy.context.view_layer.update()      # tails clear of the striped posts

# ---- check: at every half metre of the street at least 1.5 m stays free to walk, between walls, posts and our things
bpy.context.view_layer.update(); V = []
for o in put_:
    v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); M = np.array(o.matrix_world); V.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
V = np.vstack(V); posts = [(x + .18, y) for x, y in S.BOLLARDS] + list(S.STRIPED); worst = 9
for y in np.arange(NORTH, -173, -.5):
    q = V[(np.abs(V[:, 1] - y) < .3) & (V[:, 2] - S.road(y) < 1.8)]; xs = np.sort(np.r_[S.wx(y), S.ex(y), q[:, 0], [px for px, py in posts if abs(py - y) < .3]]); worst = min(worst, np.diff(xs).max())
assert worst >= 1.5, worst
# ---- one object: one draw per material
for o in put_: o.data = o.data.copy(); o.data.uv_layers.remove(o.data.uv_layers['lightmap']) if 'lightmap' in o.data.uv_layers else None
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in put_]; bpy.context.view_layer.objects.active = put_[0]; n = len(put_); bpy.ops.object.join()
one = put_[0]; one.name = one.data.name = 'sapateiros_details'; one.data.calc_loop_triangles()
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format='GLB', export_image_format='WEBP', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
print('DONE', n, 'things', len(one.data.loop_triangles), 'triangles', len(one.data.materials), 'materials', [m.name for m in one.data.materials], OUT.stat().st_size, 'bytes, free width', round(float(worst), 2))
