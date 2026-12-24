# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the shared walk needs to know (near.js): floor, walls and posts, found by walking through the finished part.glb on a 10 cm grid. Writes place.json and data/walk.json. Run again after every build.
uv run -q --with numpy --with shapely python parts/carmo/place.py [--map picture.png]"""
if __name__ != '__main__': raise ImportError('parts/carmo/place.py is a script that writes files, not a module')          # other parts have a place.py too and borrow kit.py from this folder
import json, math, pathlib, struct, sys
from collections import deque
import numpy as np
from shapely import LineString, STRtree, Point, Polygon, constrained_delaunay_triangles, contains_xy, union_all
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import cams
from cams import world as W
G, Z0, Z1, UP, LOW, HIGH = .1, 19., 36., .25, .3, 1.7          # grid; heights looked at; highest step; what stands between LOW and HIGH above the floor is in the way
LARGO = [W(-9.7, -33.6), W(.25, -33.6), W(.25, 14), W(-9.7, 14)]          # the square before the front, one slope from the doors up to the city's ground (square() below), reaching under the wall and past the city's paving
SEEDS = {'square': (*W(-4, -10), 30.12), 'upper terrace': (-101., -122., 24.95)}          # the nave is reached through the front door; the upper terrace has no way up yet, but one can be set down there
ENDS = {'Largo do Carmo, south': (*W(-5, -32), 30.1), 'Largo do Carmo, north': (*W(-5, 12), 30.1), 'walkway of the lift': (-86.5, -176.7, 31.28), 'ramp of the west side': (-80.3, -127.8, 20.3), 'nave, east end': (*W(42, -3), 27.9), 'upper terrace': (-100., -118., 24.95)}
b = (HERE / 'part.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); D = b[28 + n:]
def acc(i, w):
    a = J['accessors'][i]; return np.frombuffer(D, {5126: np.float32, 5123: np.uint16, 5125: np.uint32}[a['componentType']], a['count'] * w, J['bufferViews'][a['bufferView']]['byteOffset'] + a.get('byteOffset', 0)).reshape(-1, w)
def matrix(o):
    if 'matrix' in o: return np.array(o['matrix']).reshape(4, 4).T
    x, y, z, w = o.get('rotation', (0, 0, 0, 1)); m = np.eye(4); m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * o.get('scale', (1, 1, 1)); m[:3, 3] = o.get('translation', (0, 0, 0)); return m
T, kind, strip = [], [], []
def take(i, m):
    o = J['nodes'][i]; m = m @ matrix(o)
    if 'mesh' in o and 'runs' not in J['meshes'][o['mesh']]['name']:
        for p in J['meshes'][o['mesh']]['primitives']:
            v = acc(p['attributes']['POSITION'], 3) @ m[:3, :3].T + m[:3, 3]; t = np.c_[v[:, 0], -v[:, 2], v[:, 1]][acc(p['indices'], 1)[:, 0].astype(int)].reshape(-1, 3, 3); T.append(t); kind.append(np.full(len(t), p['material'])); strip.append(np.full(len(t), 'largo' in J['meshes'][o['mesh']]['name']))
    for c in o.get('children', []): take(c, m)
for i in J['scenes'][0]['nodes']: take(i, np.eye(4))
T, kind = np.concatenate(T).astype(float), np.concatenate(kind); k = (T[..., 2].max(1) > Z0) & (T[..., 2].min(1) < Z1); T, kind, strip = T[k], kind[k], np.concatenate(strip)[k]
low = np.floor(T[..., :2].min((0, 1)) / G).astype(int) - 2; nx, ny = np.ceil(T[..., :2].max((0, 1)) / G).astype(int) - low + 3; nz = round((Z1 - Z0) / G); full = np.zeros((nx, ny, nz), bool)
size = np.ceil(np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1) / .07).astype(int)
for q in np.unique(size):          # every surface as a cloud of points 7 cm apart
    i, j = np.mgrid[0:q + 1, 0:q + 1]; k = i + j <= q; w = np.stack([i[k], j[k], q - i[k] - j[k]], 1) / q
    for t in np.array_split(T[size == q], max(1, (size == q).sum() * len(w) // 4_000_000)):
        p = np.einsum('kc,tcd->tkd', w, t).reshape(-1, 3); p = p[(p[:, 2] >= Z0) & (p[:, 2] < Z1)]; full[tuple((np.floor(p / G).astype(int) - (*low, round(Z0 / G))).T)] = True
nor = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); flat = np.abs(nor[:, 2]) > .8 * np.linalg.norm(nor, axis=1) + 1e-12; F, FK, FS = T[flat], kind[flat], strip[flat]
lo, hi = F[..., :2].min(1), F[..., :2].max(1); a, e, f = F[:, 0], F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]; det = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; tiles = {}
for i in range(len(F)):
    for x in range(int(lo[i, 0] // 2), int(hi[i, 0] // 2) + 1):
        for y in range(int(lo[i, 1] // 2), int(hi[i, 1] // 2) + 1): tiles.setdefault((x, y), []).append(i)
tiles = {k: np.array(v) for k, v in tiles.items()}; memo = {}
def floors(i, j):
    if (i, j) not in memo:
        x, y = (i + low[0] + .5) * G, (j + low[1] + .5) * G; t = tiles.get((int(x // 2), int(y // 2)), np.zeros(0, int)); u = ((x - a[t, 0]) * f[t, 1] - (y - a[t, 1]) * f[t, 0]) / det[t]; w = (e[t, 0] * (y - a[t, 1]) - e[t, 1] * (x - a[t, 0])) / det[t]; k = (u >= -1e-4) & (w >= -1e-4) & (u + w <= 1.0001)
        memo[i, j] = [(float(z), int(q)) for z, q in zip((a[t, 2] + u * e[t, 2] + w * f[t, 2])[k], t[k])]
    return memo[i, j]
def step(i, j, z):          # floor of the cell within a step of z, with room to stand
    best = max((q for q in floors(i, j) if q[0] < z + UP), default=None)
    if not best or best[0] < z - UP: return None
    s = int((best[0] + LOW - Z0) / G); return None if full[i, j, s:int((best[0] + HIGH - Z0) / G)].any() else best
area = json.loads((HERE / 'area.json').read_text())
import gzip
FAR = HERE.parents[1] / 'far'; tris, sort = [], []          # the simple city's own ground round here, and what each triangle is (KINDS in far/build.py)
for tid, tx, ty, *_ in json.loads((FAR / 'data/index.json').read_text())['tiles']:
    if abs(tx + 145) > 270 or abs(ty + 155) > 230: continue
    raw = gzip.decompress((FAR / f'tiles/{tid}.tile').read_bytes()); h = struct.unpack('<I', raw[:4])[0]; q = json.loads(raw[4:4 + h]); at = 4 + h
    v = np.frombuffer(raw, np.uint16, 4 * q['n'], at).reshape(-1, 4).astype(float); ix = np.frombuffer(raw, np.uint32 if q['n'] > 65535 else np.uint16, q['m'], at + 12 * q['n'])
    tris.append((v[:, :3] * (.01, .01, .004) + (tx - 128, ty - 128, -20))[ix].reshape(-1, 3, 3)); sort.append(np.frombuffer(raw, np.uint8, q['n'], at + 10 * q['n'])[ix[::3]])
tris, sort = np.concatenate(tris), np.concatenate(sort); ROAD, PAVED, STONE = (0, 1, 2), (8, 14), 15          # asphalt, sett, tram; square, pool; kerbstones
# south-west corner of the square: the city's straight kerb runs 2.5 m past the curve into the road and a second piece leads back. It ends where the curve begins, the sliver between them becomes road
A, B, C = (-193.97, -174.28), (-192.5, -183.19), (-192.81, -180.75); near = lambda p, q: math.dist(p[:2], q) < .02; gone = []
for i in np.nonzero((sort == STONE) & (np.linalg.norm(tris.mean(1)[:, :2] - B, axis=1) < 6))[0]:
    t = tris[i]; b = [near(p, B) or near(p, (-192.53, -182.97)) for p in t]
    if any(b) and any(near(p, C) or near(p, (-192.86, -180.54)) for p in t): gone.append(i); continue          # the piece leading back
    for p, end in zip(t, b):
        if near(p, (-192.53, -182.97)) or near(p, (-192.86, -180.54)): p[:] = -192.6, -180.66, 32.41
        elif end: p[:] = *C, 32.27 if p[2] < 32.27 else 32.41
assert len(gone) == 4, f'the city changed its kerb at the south-west corner: {len(gone)} triangles lead back instead of 4'
tris, sort = np.concatenate([np.delete(tris, gone, 0), [[[*A, 32.26], [*B, 32.2], [*C, 32.27]]]]), np.append(np.delete(sort, gone), ROAD[0])
# the Largo round the Chafariz: ours up to its kerb, so the city's flat pool and sawn-off trees go (near.js plants its own)
SQUARE = union_all([Polygon(t[:, :2]).buffer(.01) for t, k in zip(tris, sort) if k in PAVED and -215 < t[:, 0].min() and t[:, 0].max() < -165 and -190 < t[:, 1].min() and t[:, 1].max() < -120])
SQUARE = max(getattr(SQUARE, 'geoms', [SQUARE]), key=lambda g: g.distance(Point(-185.6, -158.1)) < 1).intersection(Polygon([(-215, -190), (-177, -190), (-176, -120), (-215, -120)])).buffer(-.02)
own = union_all([Polygon(area['outline']).buffer(.02), Polygon(LARGO).buffer(.02), SQUARE]).buffer(.3, join_style=2).buffer(-.3, join_style=2); assert own.geom_type == 'Polygon'
gx, gy = np.meshgrid((np.arange(nx) + low[0] + .5) * G, (np.arange(ny) + low[1] + .5) * G, indexing='ij'); open_ = Polygon([W(-9.2, -33.8), W(-.2, -33.8), W(-.2, -33.1), W(-8.7, -33.1), W(-8.7, 13.7), W(-.5, 13.7), W(-.5, 9.6), W(.3, 9.6), W(.3, 14.2), W(-9.2, 14.2)]); inside = contains_xy(own, gx, gy) & ~contains_xy(open_, gx, gy)          # the edge of the strip is a way out, not a wall
seen, edges, used, SIDE = {}, [], set(), ((1, 0), (0, 1), (-1, 0), (0, -1))
for name, (x, y, z) in SEEDS.items():
    i, j = int(x / G // 1) - low[0], int(y / G // 1) - low[1]; s = step(i, j, z); assert s, f'no floor at {name}: {floors(i, j)}'; q = deque([(i, j, s[0])]); seen[i, j, round(s[0] * 2)] = s[0]; used.add(s[1])
    while q:
        i, j, z = q.popleft()
        for d, (p, r) in enumerate(SIDE):
            u, v = i + p, j + r
            if not inside[u, v]: continue          # way out: the page itself stops you where the ground beyond is too low or too high
            s = step(u, v, z)
            if not s: edges.append((d, i, j, z)); continue
            used.add(s[1])
            if any(abs(seen.get((u, v, k), -99) - s[0]) < .6 for k in range(round(s[0] * 2) - 1, round(s[0] * 2) + 2)): continue
            seen[u, v, round(s[0] * 2)] = s[0]; q.append((u, v, s[0]))
for name, (x, y, z) in ENDS.items(): print(f'{name:24}', 'open' if any((int(x / G // 1) - low[0] + i, int(y / G // 1) - low[1] + j, k) in seen for i in range(-4, 5) for j in range(-4, 5) for k in range(round(z * 2) - 1, round(z * 2) + 2)) else 'SHUT')
# edges of the reached floor to lines, the free side on the left from a to b
CORNER = (((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0)), ((0, 0), (1, 0))); start = {}
for d, i, j, z in edges:
    (p, q), (r, s) = CORNER[d]; start.setdefault((i + p, j + q), []).append(((i + r, j + s), z))
lines = []
while start:
    at, first = next(iter(start)), None; run = [(at, None)]
    while at in start:
        z = run[-1][1]; c = start[at]; k = min(range(len(c)), key=lambda k: abs(c[k][1] - (z if z is not None else c[k][1])))
        if z is not None and abs(c[k][1] - z) > .5: break
        nxt, h = c.pop(k); c or start.pop(at); run.append((nxt, h)); at = nxt
    lines.append(run)
walls, posts, P = [], [], lambda c: ((c[0] + low[0]) * G, (c[1] + low[1]) * G)
for run in lines:
    pts = np.array([P(c) for c, _ in run]); zs = [h for _, h in run[1:]]; wide = np.ptp(pts, axis=0).max(); closed = run[0][0] == run[-1][0]
    if closed and wide < 1.3: c = (pts.min(0) + pts.max(0)) / 2; posts.append([round(float(v), 2) for v in (*c, wide / 2, min(zs) - .2, max(zs) + 2)]); continue
    i = 0
    while i < len(zs):          # pieces whose floor changes less than 60 cm
        j = i + 1
        while j < len(zs) and max(zs[i:j + 1]) - min(zs[i:j + 1]) < .6: j += 1
        s = np.array(LineString(pts[i:j + 1]).simplify(.13).coords); walls += [[round(float(v), 2) for v in (*p, *q, min(zs[i:j]) - .2, max(zs[i:j]) + 2)] for p, q in zip(s, s[1:])]; i = j
MATS = [m['name'] for m in J['materials']]; KIND = dict(carmo_grass='grass', carmo_gravel='loose', carmo_dressed='steps', carmo_worn='steps'); floor = {}
# strips of floor thinner than the grid are never stepped on by the walk above, and would leave cracks: take those lying in reached cells too
for i, (c, z) in enumerate((t[:, :2].mean(0), t[:, 2].mean()) for t in F):
    u, v = int(c[0] // G) - low[0], int(c[1] // G) - low[1]
    if 0 <= u < nx and 0 <= v < ny and any(abs(seen.get((u, v, k), -99) - z) < .1 for k in range(round(z * 2) - 1, round(z * 2) + 2)): used.add(i)
for i in sorted(i for i in used if not FS[i]): floor.setdefault(KIND.get(MATS[FK[i]], 'calcada'), []).append([[round(float(v), 3) for v in p] for p in F[i]])
# one clean piece under the front passage: its modelled floor is cut into strips with hairline gaps between them
q = [[*W(u, v), 30.045] for u, v in ((.0, -4.4), (2.2, -4.4), (2.2, -1.4), (.0, -1.4))]; floor['steps'] += [[[round(float(c), 3) for c in p] for p in (q[0], q[i], q[i + 1])] for i in (1, 2)]
# The walk drops a whole ground triangle of the simple city when its middle is inside our outline. What stuck out past the outline is laid again, at the city's own heights
mid = tris.mean(1)[:, :2]; flats = [Polygon(t[:, :2]) for t in tris]
# the outline grows until every triangle it drops lies wholly inside it: only there does the page ask this place for the floor
OUT = own
for _ in range(9):
    drop = np.nonzero(contains_xy(OUT, mid[:, 0], mid[:, 1]))[0]
    big = union_all([OUT, *[flats[i] for i in drop if flats[i].area > .02 and not OUT.covers(flats[i])]]).buffer(.06, join_style=2).buffer(-.03, join_style=2)
    big = max(getattr(big, 'geoms', [big]), key=lambda g: g.area); big = Polygon(big.exterior)
    if big.area - OUT.area < 1: break
    OUT = big
outline = [[round(x, 2), round(y, 2)] for x, y in OUT.simplify(.02).exterior.coords[:-1]]; patch, road, kerb = [], [], []
boxes = STRtree(flats)
def city(x, y):          # the simple city's own ground, the highest below the roofs of the convent
    z = [float(np.linalg.solve(np.c_[t[:, :2] - t[0, :2], np.ones(3)], t[:, 2]) @ (x - t[0, 0], y - t[0, 1], 1)) for t in tris[boxes.query(Point(x, y), predicate='intersects')] if Polygon(t[:, :2]).area > .02]
    return max([q for q in z if q < 34], default=30.15)
def square():          # photo 210: nearly level paving; the city lies up to 1.6 m higher 9 m out, so it is one even slope down to the doors, met at both ends by the city's own heights
    nv, nu = 64, 14; P = []
    for i in range(nv + 1):
        v = -33.6 + 47.6 * i / nv; far = city(*W(-9.7, v)); end = max(0., min(1., (v + 33.6) / 3, (10. - v) / 3))          # north of the church's corner (v 9.3) the city's ground stays high: the slope has to meet it there, or an open step is left
        for j in range(nu + 1):
            u = -9.7 + 9.95 * j / nu; x, y = W(u, v); ramp = 30.15 + (far - 30.15) * min(1., -min(u, 0) / 9.7)
            P.append((x, y, ramp * end + city(x, y) * (1 - end)))
    for i in range(nv):
        for j in range(nu):
            a = i * (nu + 1) + j; b = a + nu + 1
            for t in ((a, a + 1, b + 1), (a, b + 1, b)):
                q = [P[k] for k in t]
                if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) < 0: q = q[::-1]
                yield [[round(float(c), 3) for c in p] for p in q]
paved = list(square()); floor['calcada'] += paved
# the city's ground comes back wherever nothing of ours is seen from above
STRIP = Polygon([W(.25, .5), W(1.15, .5), W(1.15, 14), W(.25, 14)])
cover = union_all([*[q for q in (Polygon(t[:, :2]) for t in T if abs(np.cross(t[1] - t[0], t[2] - t[0])[2]) > 1e-3) if q.area > 1e-4], Polygon(LARGO)]).buffer(.02).buffer(-.02)
# between that slope and the foot of the wall a strip up to 80 cm wide is left at the north end: it goes on at the height of the slope's edge, not at the city's (43 cm higher, it hung in the air)
rows = [-33.6 + 47.6 * i / 64 for i in range(65)]          # the rows of square()
def rim(v): z = city(*W(.25, v)); end = max(0., min(1., (v + 33.6) / 3, (10. - v) / 3)); return 30.15 * end + z * (1 - end), z, end
left = STRIP.difference(cover).buffer(.02, join_style=2).buffer(-.02, join_style=2).simplify(.01)
for a, b in zip(rows, rows[1:]):
    if b < .5: continue
    (za, ca, ea), (zb, cb, eb) = rim(a), rim(b); cell = left.intersection(Polygon([W(.2, a), W(1.2, a), W(1.2, b), W(.2, b)]))
    for g in getattr(cell, 'geoms', [cell]):
        if g.geom_type != 'Polygon' or g.area < 1e-3: continue
        for c in constrained_delaunay_triangles(g).geoms:
            pts = np.array(c.exterior.coords[:3]); d = pts[1:] - pts[0]; q = []
            if d[0, 0] * d[1, 1] - d[0, 1] * d[1, 0] < 0: pts = pts[::-1]
            for x, y in pts: k = (cams.local(x, y)[1] - a) / (b - a); low_, end = ca + (cb - ca) * k, ea + (eb - ea) * k; q.append([round(float(x), 3), round(float(y), 3), round(float(za + (zb - za) * k + (city(x, y) - low_) * (1 - end)), 3)])
            patch.append(q); floor['calcada'].append(q)
cover = union_all([cover, STRIP]).buffer(.001)
for i in np.nonzero(contains_xy(Polygon(outline), mid[:, 0], mid[:, 1]))[0]:
    t = tris[i]; flat = flats[i]
    if sort[i] == STONE or flat.area < .02 and np.ptp(t[:, 2]) > .02: kerb.append([[round(float(c), 3) for c in p] for p in t]); continue          # the kerb goes with the rest: laid again as it was
    if flat.area < .02 or cover.covers(flat): continue
    plane = np.linalg.solve(np.c_[t[:, :2] - t[0, :2], np.ones(3)], t[:, 2]); rest = flat.difference(cover)
    for g in getattr(rest, 'geoms', [rest]):
        if g.geom_type != 'Polygon' or g.area < .02: continue
        for c in constrained_delaunay_triangles(g).geoms:
            pts = np.array(c.exterior.coords[:3]); d = pts[1:] - pts[0]
            if d[0, 0] * d[1, 1] - d[0, 1] * d[1, 0] < 0: pts = pts[::-1]
            (road if sort[i] in ROAD else patch).append([[round(float(x), 2), round(float(y), 2), round(float(plane @ (x - t[0, 0], y - t[0, 1], 1)), 3)] for x, y in pts])
# the walk asks this place for the floor everywhere inside its outline, also where the city's ground is not dropped: give it the whole of it
for i in boxes.query(Polygon(outline), predicate='intersects'):
    rest = flats[i].intersection(Polygon(outline).buffer(.3)).difference(cover) if flats[i].area > .02 else flats[i]
    for g in getattr(rest, 'geoms', [rest]):
        if g.geom_type != 'Polygon' or g.area < .02: continue
        t = tris[i]; plane = np.linalg.solve(np.c_[t[:, :2] - t[0, :2], np.ones(3)], t[:, 2])
        if t[:, 2].min() > 34: continue
        for c in constrained_delaunay_triangles(g).geoms:
            pts = np.array(c.exterior.coords[:3]); d = pts[1:] - pts[0]
            if d[0, 0] * d[1, 1] - d[0, 1] * d[1, 0] < 0: pts = pts[::-1]
            floor['calcada'].append([[round(float(x), 2), round(float(y), 2), round(float(plane @ (x - t[0, 0], y - t[0, 1], 1)), 3)] for x, y in pts])
F = json.loads((HERE / 'data/fountain.json').read_text())          # fountain.py
# the door in the house wall (house frame of terrace.py, opening q 5.45..7.05): the traced walls have notches that catch a visitor, so clean chamfered jambs replace them
HO = lambda p, q: (-96.2 + .949 * p - .316 * q, -167.3 - .316 * p - .949 * q)
def local(x, y): dx, dy = x + 96.2, y + 167.3; return .949 * dx - .316 * dy, -.316 * dx - .949 * dy
walls = [w for w in walls if not (w[4] < 28.3 < w[5] and all(-.8 < p < .6 and 3.4 < q < 7.8 for p, q in (local(*w[:2]), local(*w[2:4]))))]
for line in (((-.05, 3.45), (-.05, 5.15), (.08, 5.45), (.3, 5.45), (.4, 5.15), (.4, 3.45)), ((-.6, 7.69), (-.05, 7.4), (.08, 7.05), (.3, 7.05), (.35, 7.4))):
    walls += [[round(c, 2) for c in (*HO(*a), *HO(*b))] + [26.9, 29.5] for a, b in zip(line, line[1:])]
for w in F['walls']: walls.append(w)
floor['steps'] += F.get('floor', [])
wide = lambda t: abs((t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])) > 2e-5; patch, floor['calcada'] = [t for t in patch if wide(t)], [t for t in floor['calcada'] if wide(t)]          # thousands without any area
(HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/walk.json').write_text(json.dumps(dict(floor=floor, walls=walls, posts=posts, largo=[[round(v, 2) for v in p] for p in LARGO], patch=patch, road=road, kerb=kerb, square=paved), separators=(',', ':')) + '\n')
(HERE / 'place.json').write_text(json.dumps(dict(name='Convento do Carmo', add='addCarmo', outline=outline, hide=[], noCars=[], files=['carmo/far', 'carmo/part', 'carmo/fountain', 'carmo/fountain_far', 'carmo/trees'])) + '\n')
print(len(patch), 'patch triangles,', len(road), 'of road,', len(kerb), 'of kerb,', round(len(seen) * G * G), 'm2 reached,', {k: len(v) for k, v in floor.items()}, 'floor triangles,', len(walls), 'walls,', len(posts), 'posts,', (HERE / 'data/walk.json').stat().st_size // 1000, 'kB')
if '--map' in sys.argv:
    from PIL import Image, ImageDraw
    m = np.full((nx, ny, 3), 255, np.uint8); m[~inside] = 225
    for (i, j, _), z in seen.items(): c = (z - 20) / 12; m[i, j] = (90 + 150 * c, 200 - 60 * c, 230 - 180 * c)
    im = Image.fromarray(m[:, ::-1].transpose(1, 0, 2)); d = ImageDraw.Draw(im); X = lambda x, y: (x / G - low[0], ny - (y / G - low[1]))
    for w in walls: d.line([X(w[0], w[1]), X(w[2], w[3])], fill=(200, 0, 0), width=1)
    for x, y, r, *_ in posts: p = X(x, y); d.ellipse([p[0] - r / G, p[1] - r / G, p[0] + r / G, p[1] + r / G], outline=(0, 0, 200))
    im.save(sys.argv[sys.argv.index('--map') + 1])
