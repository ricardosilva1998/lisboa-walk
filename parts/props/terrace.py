# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where everything stands before Café Nicola and the hotel next door (photos 290, 294, 295, 296). World metres.
Tables, umbrellas and menu stands are set by hand; each chair tries places round its table until it touches nothing. plan() fails if anything still touches."""
import json, math, pathlib
import bpy, numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
import cafe
ROOT = pathlib.Path(__file__).resolve().parents[2]; L = json.loads((ROOT / 'layout.json').read_text()); G = L['ground_z']['pavement_and_square']; WALL = L['west_facade']['x']
OLD = ('table', 'chair', 'parasol', 'menu')        # names of the terrace still inside parts/buildings
RED = (.42, .022, .016)
BARE = ('nicola', 12)      # the one table without a cloth: second row, so no name is lost
CLEAR, CUPS, MENU = ('napkins',), ('napkins', 'cups', 'glass'), ('napkins', 'menu')
# (metres from the wall, y, turn, cloth seed, on it, chairs: side seen from the table (n, s, e street, w wall) + how it was left: i pushed in, o in use, a turned away, b pulled back)
# front row in line along the drain, its street side empty so the names show (photo 295)
NICOLA = [(4.55, -62.30, 1, 0, CUPS, 'wi ni'), (4.56, -60.66, 92, 1, CLEAR, 'wi ni'), (4.54, -59.02, 181, 2, MENU, 'wb ni'), (4.55, -57.38, -2, 3, CUPS, 'wi no'),
          (2.95, -62.28, 88, 4, MENU, 'wi ni'), (2.96, -60.52, 183, 0, CLEAR, 'wi ni'), (2.95, -57.36, 272, 1, MENU, 'wi ni'),
          (1.36, -62.25, 2, 2, CLEAR, 'ni'), (1.35, -60.10, 268, 3, CLEAR, 'ni si'), (1.37, -57.50, 91, 4, CUPS, 'ni si'),
          (4.55, -54.08, 90, 1, CLEAR, 'wi ni'), (4.56, -52.58, -1, 2, MENU, 'wo'),
          (2.96, -52.72, 182, 3, CUPS, 'wi si'), (1.36, -54.30, 88, 0, MENU, 'ei'), (1.35, -52.62, 3, 4, CLEAR, 'si')]
HOTEL = [(4.50, -50.22, 1, 1, CLEAR, 'wi ni'), (4.50, -48.46, 92, 4, CUPS, 'wi'), (1.45, -49.40, 92, 0, CLEAR, 'si ni'), (4.50, -45.90, 183, 3, CLEAR, 'no wi'), (1.32, -46.42, 268, 2, MENU, 'ni')]
UMBRELLAS = [(2.60, -58.60, -1.5, 4.0, 1, .13), (2.90, -54.40, 1, 4.0, 2, 0), (3.00, -46.50, -2, 3.6, 3, 0)]       # last: how much higher; the neighbour's edge lies under the first one's
STANDS = [(5.40, -54.80, 78, dict(kind='open', design='nicola')), (5.32, -48.12, 101, {})]
CLOSED = (2.60, -41.60, 20)
AISLES = {'way to the bookshop door': (0, 1.9, -63.45, -62.85), 'way to the café door': (0, 5.7, -56.15, -55.12), 'way to door 26': (0, 5.7, -52.02, -50.90), 'way to the restaurant': (0, 5.7, -47.80, -47.08), 'way to its second door': (0, 2.2, -45.15, -44.2)}      # nothing may stand in these

def solid(name, v, f): t = BVHTree.FromPolygons(v.tolist(), f); return name, v.min(0), v.max(0), t, None, t
def block(name, x0, x1, y0, y1, z1=2.0): v = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (.0, z1)]); return solid(name, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
def surroundings():
    """Walls (the real ones of parts/buildings when built), trunks and aisles, heights from the pavement"""
    out = [block(f'trunk {i}', x - .22, x + .22, y - .22, y + .22) for i, (x, y) in enumerate(L['trees'] + L['trees_second_row']['at'])] + [block(n, WALL + a, WALL + b, c, d) for n, (a, b, c, d) in AISLES.items()] + [block('wall', WALL - 1, WALL + .02, -70, -36)]
    f = ROOT / 'parts/buildings/part.blend'
    if f.exists():
        with bpy.data.libraries.load(str(f)) as (src, dst): dst.objects = [o for o in src.objects if not any(k in o for k in OLD)]
        for o in dst.objects:
            if o.type != 'MESH': continue
            n = len(o.data.vertices); co = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', co); M = np.array(o.matrix_world); v = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3] - [0, 0, G]; near = (v[:, 0] > WALL - .5) & (v[:, 0] < WALL + 7) & (v[:, 1] > -64) & (v[:, 1] < -40) & (v[:, 2] > .035) & (v[:, 2] < 2.1)
            F = [list(p.vertices) for p in o.data.polygons if near[p.vertices[0]] or near[p.vertices[-1]]]
            if F: used = np.unique(np.concatenate(F)); new = np.full(n, -1); new[used] = np.arange(len(used)); out.append(solid('building ' + o.name, v[used], [[int(new[i]) for i in p] for p in F]))
        for o in list(dst.objects): bpy.data.objects.remove(o)
        bpy.data.orphans_purge(do_recursive=True)
    else: print('terrace: parts/buildings is not built, chairs are checked against a flat wall only')
    return out

def plan():
    """[(name, mesh, (x, y, turn in degrees))...] and the list of seats a guest can use"""
    r = np.random.default_rng(1755); fixed = surroundings(); placed = []; seats = []; todo = []
    def put(name, me, o, y, a): placed.append((name, me, (WALL + o, y, a)))
    for i, (o, y, a, size, seed, up) in enumerate(UMBRELLAS): put(f'umbrella_{i}', cafe.umbrella(size=size, seed=seed, edge=2.16 + up, top=2.80 + up), o, y, a)
    put('umbrella_closed', cafe.umbrella_closed(height=2.9), *CLOSED)
    for i, (o, y, a, kind) in enumerate(STANDS): put(f'menu_{i}', cafe.menu_stand(**kind), o, y, a)
    for who, rows in (('nicola', NICOLA), ('hotel', HOTEL)):
        for i, (o, y, a, seed, on, chairs) in enumerate(rows):
            put(f'{who}_table_{i}', cafe.table(seed=seed, on=on, top=RED if who == 'hotel' else (.82, .815, .80), **({'cloth': None, 'bare': (.42, .41, .39)} if (who, i) == BARE else {})), o, y, a); todo += [(f'{who}_chair_{i}{c[0]}', o, y, a, c) for c in chairs.split()]
    trees = fixed + [cafe.tree(*p) for p in placed]; hit = cafe.touching(trees, skip=len(fixed)); assert not hit, 'pieces touch: ' + ', '.join(hit)
    for name, o, y, a, (first, how) in sorted(todo, key=lambda t: 'bioa'.index(t[4][1])):
        me = cafe.chair(seed=int(r.integers(0, 6)))
        for t in range(320):        # 80 tries at the wanted side, then at the others
            k = t % 80 / 80; side = (first + 'nsew'.replace(first, ''))[t // 80]; d = {'b': r.uniform(1.02, 1.12) - .06 * k, 'i': .68 + .09 * k, 'o': r.uniform(.77, .90) - .06 * k, 'a': r.uniform(.92, 1.05)}[how]; slide = r.normal(0, .045 if how == 'i' else .06 + .08 * k); twist = r.normal(0, 8) if how == 'i' else r.choice((-1, 1)) * (r.uniform(3, 15) if how == 'o' else r.uniform(10, 22) if how == 'b' else r.uniform(30, 65))
            w = math.radians((a + 45) % 90 - 45 + {'e': 0, 'n': 90, 'w': 180, 's': 270}[side]); x_, y_ = WALL + o + d * math.cos(w) - slide * math.sin(w), y + d * math.sin(w) + slide * math.cos(w); turn = (math.degrees(w) + 90 + twist) % 360; one = cafe.tree(name, me, (x_, y_, turn))
            if not cafe.touching(trees, one): break
        else: raise AssertionError(f'{name}: no free place, touches ' + ', '.join(cafe.touching(trees, one)))
        if how == 'b': print('pulled back', name, 'side', side, 'at', round(d, 2))
        trees.append(one); placed.append((name, me, (x_, y_, turn)))
        if d >= .66: seats.append([round(x_, 2), round(y_, 2), round(G + .44, 2), round((turn + 90) % 360)])
    hit = cafe.touching(trees, skip=len(fixed)); assert not hit, 'pieces touch: ' + ', '.join(hit); return placed, seats

def check(objects):
    """Touch test on finished objects, as they stand in the file: every pair of pieces, and every piece with walls, trunks and aisles"""
    fixed = surroundings(); trees = fixed + [cafe.tree(o.name, o.data, (o.location.x, o.location.y, math.degrees(o.rotation_euler.z))) for o in objects]; n, m = len(objects), len(fixed); hit = cafe.touching(trees, skip=m); kinds = {}
    for o in objects: k = next(k for k in ('chair', 'table', 'umbrella', 'menu') if k in o.name); kinds[k] = kinds.get(k, 0) + 1
    print(f'OVERLAP CHECK {n} pieces {kinds}, {m} obstacles ({m - len(AISLES)} walls and trunks, {len(AISLES)} aisles kept free): {n * (n - 1) // 2} pairs of pieces and {n * m} pairs with obstacles checked, {len(hit)} overlaps', *hit); assert not hit, hit
    return hit
