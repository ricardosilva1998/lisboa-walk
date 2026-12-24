# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the shared walk needs of the castle as a place (parts/sky/NOTES.md): place.json, floor.glb (all floors), light.glb (the bare hill, for the far view) and walls.json.
uv run -q --with numpy --with scipy python parts/castle/place.py      after near.py"""
import collections, functools, json, math, struct
import numpy as np
from matplotlib.path import Path
import shapely, shapely.ops
from scipy import ndimage
import plan

C = .3; X0, Y0, X1, Y1 = 375, -370, 645, -45; NX, NY = int((X1 - X0)/C) + 1, int((Y1 - Y0)/C) + 1
D = np.load(plan.HERE/'cache/part.npz')
T = np.concatenate([D[k[:-1] + 'P'][D[k]] for k in D.files if k.endswith('/I') and not k.startswith('rail') and not k.split('/')[0].endswith(('_stain', '_soil', '_flag', '_leaf'))])
n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = n[:, 2]/(np.linalg.norm(n, axis=1) + 1e-12); dd = n[:, 2]
over = collections.defaultdict(list)
for t, u, d in zip(T, up, dd):
    if abs(u) < .1: continue
    a, b, c = t; i0, i1 = max(math.ceil((t[:, 0].min() - X0)/C), 0), min(math.floor((t[:, 0].max() - X0)/C), NX - 1); j0, j1 = max(math.ceil((t[:, 1].min() - Y0)/C), 0), min(math.floor((t[:, 1].max() - Y0)/C), NY - 1)
    if i1 < i0 or j1 < j0: continue
    i, j = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing='ij'); x, y = X0 + i*C, Y0 + j*C
    v = ((x - a[0])*(c[1] - a[1]) - (y - a[1])*(c[0] - a[0]))/d; w = ((b[0] - a[0])*(y - a[1]) - (b[1] - a[1])*(x - a[0]))/d; ok = (v > -1e-3) & (w > -1e-3) & (v + w < 1.001); z = a[2] + v*(b[2] - a[2]) + w*(c[2] - a[2])
    for p, q, h in zip(i[ok], j[ok], z[ok]): over[int(p), int(q)].append((float(h), float(u)))
gx, gy = np.meshgrid(X0 + C*np.arange(NX), Y0 + C*np.arange(NY), indexing='ij'); GR = np.asarray(plan.city_ground()(gx.ravel(), gy.ravel())).reshape(gx.shape)
ours = Path(plan.OUTLINE).contains_points(np.c_[gx.ravel(), gy.ravel()]).reshape(gx.shape)

@functools.cache
def floor(i, j, top): return max([h for h, u in over.get((i, j), ()) if u > .555 and h <= top] or [h for h in (float(GR[i, j]),) if h <= top], default=None)
def solid(i, j, feet): f = [q for q in over.get((i, j), ()) if q[0] > feet + .6]; return bool(f) and min(f)[1] > 0

# the floor of the walk: only the cells a person can reach on foot from the gate, the square and the yard. Masonry and parapets
# get no floor, so the page's own step rule stops there and no wall lines are needed (its 45 cm ring round the body pinched the wall-walks).
stair = shapely.LineString([plan.STAIR['a'], plan.STAIR['b']]); tower = shapely.Polygon(plan.TOWERS['lourenco'][0]); long = shapely.union(stair.buffer(plan.STAIR['half'], cap_style='flat'), tower)      # they stand outside the outline
walkable = shapely.union(shapely.Polygon(plan.OUTLINE).buffer(.4), long)      # a little past the outline, to meet the simple city's ground
ours = shapely.contains_xy(walkable, gx, gy)
seen, cells, todo = set(), [], []
for x, y, z in ((483, -194, 83.4), (430, -320, None), (500, -130, None)):
    i, j = round((x - X0)/C), round((y - Y0)/C); h = floor(i, j, z + .5 if z else float(GR[i, j]) + 2); todo.append((i, j, h)); seen.add((i, j, round(h)))
while todo:
    i, j, z = todo.pop(); cells.append((i, j, z))
    for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        p, q = i + di, j + dj
        if not (0 <= p < NX and 0 <= q < NY) or not ours[p, q]: continue
        h = floor(p, q, z + .6)
        if h is None or h < z - 1.2 or solid(p, q, h): continue
        if (p, q, round(h)) not in seen: seen.add((p, q, round(h))); todo.append((p, q, h))
posts = [[x, y, .25] for x, y in plan.LAMPS] + [[x, y, .2] for x, y in plan.BOLLARDS] + [[*plan.STATUE, 1.2]]
# Outside our outline the simple city's floor runs on under our masonry: there the page needs wall lines, or one steps into the wall from the street and sees the world from below.
lines = []
for name, (line, over_, thick) in plan.TERRACES.items():
    L = shapely.LineString(line)
    for side in ((-1, 1) if name == 'moura' else (-1,)):
        for k in range(5): q = shapely.get_coordinates(L.offset_curve(side*(thick/2 + .25 - k*.1), join_style='mitre')); lines += [(*a, *b) for a, b in zip(q, q[1:])]      # the page lets one come within 5 cm of a line: the first stands 25 cm before the stone, or the eye is inside it; four more behind it, or a long step jumps over (cache/test/push.mjs)
    for e, f in ((line[0], line[1]), (line[-1], line[-2])): e, f = np.array(e, float), np.array(f, float); t = (f - e)/np.linalg.norm(f - e); m = np.array([-t[1], t[0]]); lines += [(*(e - t*d + m*thick/2), *(e - t*d - m*thick/2)) for d in (.25, .15, .05)]
spur = shapely.union(shapely.ops.substring(stair, 17, 99).buffer(plan.STAIR['half'], cap_style='flat'), tower); way = stair.buffer(plan.STAIR['half'] - plan.MERLON['thick'], cap_style='square')      # above 17 m the city's ground is gone and the masonry has no floor; across the steps there must be no line
for k in range(5):
    for g in shapely.get_parts(spur.buffer(.25 - k*.1, join_style='mitre')):
        for part in shapely.get_parts(g.exterior.simplify(.05).difference(way)): q = shapely.get_coordinates(part); lines += [(*a, *b) for a, b in zip(q, q[1:])]
lines = [[*(round(float(v), 2) for v in l), -20, 200] for l in lines]
(plan.HERE/'walls.json').write_text(json.dumps(dict(walls=lines, posts=posts), separators=(',', ':')))
# the picture starts .1 m before the eye (.13 m in its corners): closer to a face one looks through the stone. Cells near stone are cut into nine, and only the ninths whose eye is EYE away from everything stay
EYE = .18; EYES = .1*np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
boxes = shapely.STRtree(shapely.box(*np.c_[T[:, :, :2].min(1), T[:, :, :2].max(1)].T))
def crowded(E, r=EYE):      # which of these eyes stand closer than r to a face
    from trimesh.triangles import closest_point
    i, k = boxes.query(shapely.box(*(E[:, :2] - r).T, *(E[:, :2] + r).T)); ok = (T[k, :, 2].min(1) < E[i, 2] + r) & (T[k, :, 2].max(1) > E[i, 2] - r); i, k = i[ok], k[ok]; bad = np.zeros(len(E), bool)
    if len(i): bad[i[np.linalg.norm(closest_point(T[k], E[i]) - E[i], axis=1) < r]] = True
    return bad
# the cells as few rectangles: grown as long as all heights stay within TOL of one sloping plane
TOL = .045; at = collections.defaultdict(list); used = set(); rects = []
# the long stairs are one slope through the middle of all steps: cut into cells, single ones came out tilted and the floor fell 53 cm in the middle (review-stairs.md, 59)
A, B, L, t, m = plan.unit(plan.STAIR['a'], plan.STAIR['b']); (z0, z1), d = plan.STAIR['z'], (L - .1 - plan.STAIR['landing'])/(plan.STAIR['steps'] - 1); u0 = plan.STAIR['landing'] - d/2; u1 = u0 + d*plan.STAIR['steps']; o = plan.STAIR['half'] - plan.MERLON['thick'] - EYE
def on_steps(i, j, z): u, v = (np.array([X0 + C*i, Y0 + C*j]) - A) @ t, (np.array([X0 + C*i, Y0 + C*j]) - A) @ m; return u0 + .25 < u < u1 - .25 and abs(v) < plan.STAIR['half'] and abs(z - z0 - (z1 - z0)*(u - u0)/(u1 - u0)) < .6
cells = [c for c in cells if not on_steps(*c)]; a, b, c, d = ((*(A + t*u + m*v), z) for u, v, z in ((u0, -o, z0), (u1, -o, z1), (u1, o, z1), (u0, o, z0))); rects += [a, b, c, a, c, d]
for i, j, z in cells: at[i, j].append(z)
q = np.array(cells, float); near = np.concatenate([crowded(e, EYE + .15) for e in np.array_split(np.c_[X0 + C*q[:, 0], Y0 + C*q[:, 1], q[:, 2] + 1.62], 40)]); rim = [c for c, n_ in zip(cells, near) if n_]; ij = np.array(rim); tight = np.concatenate([crowded(q) for q in np.array_split(np.c_[np.repeat(np.c_[X0 + C*ij[:, 0], Y0 + C*ij[:, 1]], 9, 0) + np.tile(EYES, (len(ij), 1)), np.repeat(ij[:, 2], 9) + 1.62], 40)]).reshape(-1, 3, 3)
for n, (i, j, z) in enumerate(rim):      # the only way into the ruins' west yard is a gap this narrow: it stays open (cache/test/gap.py)
    if math.hypot(X0 + C*i - 470.2, Y0 + C*j + 158.2) < 1.8: tight[n] = crowded(np.c_[np.array([X0 + C*i, Y0 + C*j]) + EYES, np.full(9, z + 1.62)], .1).reshape(3, 3)
cut = {c: m for c, m in zip(rim, tight) if m.any()}
for (i, j, z), m in cut.items():      # what stays of a cut cell, in strips
    tilt = [min((h - z for h in at.get((i + a, j + b), ()) if abs(h - z) < .3), key=abs, default=None) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; bi, bj = (p if p is not None else -q if q is not None else 0. for p, q in (tilt[:2], tilt[2:]))
    for a in range(3):
        e = np.flatnonzero(np.diff(np.r_[False, ~m[a], False].astype(int)))
        for v0, v1 in e.reshape(-1, 2): a_, b_, c_, d_ = ((X0 + C*(i - .5 + u/3), Y0 + C*(j - .5 + v/3), z + bi*(u/3 - .5) + bj*(v/3 - .5)) for u, v in ((a, v0), (a + 1, v0), (a + 1, v1), (a, v1))); rects += [a_, b_, c_, a_, c_, d_]
cells = [c for c in cells if c not in cut]; print(len(rim), 'cells near stone,', len(cut), 'cut,', int(sum(m.sum() for m in cut.values()))/100, 'm2 of floor too close to stone'); at.clear()
for i, j, z in cells: at[i, j].append(z)
def take(i, j, z):      # the unused cell at (i, j) whose height is z, or None
    for h in at.get((i, j), ()):
        if abs(h - z) <= TOL and (i, j, h) not in used: return (i, j, h)
for i, j, z in sorted(cells):
    if (i, j, z) in used: continue
    step = lambda di, dj: min((h - z for h in at.get((i + di, j + dj), ()) if abs(h - z) < .3 and (i + di, j + dj, h) not in used), key=abs, default=0.)
    bj, bi = step(0, 1), step(1, 0); got = [(i, j, z)]; nj = 1
    while (c := take(i, j + nj, z + bj*nj)): got.append(c); nj += 1
    ni = 1
    while True:
        col = [take(i + ni, j + k, z + bi*ni + bj*k) for k in range(nj)]
        if not all(col): break
        got += col; ni += 1
    used.update(got)
    P = lambda u, v: (X0 + C*(i - .5 + u), Y0 + C*(j - .5 + v), z + bi*(u - .5) + bj*(v - .5))
    a, b, c, d = P(0, 0), P(ni, 0), P(ni, nj), P(0, nj); rects += [a, b, c, a, c, d]
rects = np.array(rects)
assert len(used) == len(cells)

def glb(file, name, P, I, colour=None):      # one mesh, one material
    P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1).astype('<f4'); arrays = [(P, 5126, 'VEC3'), (I.astype('<u4').ravel(), 5125, 'SCALAR')] + ([(np.tile(np.array(colour, '<f4'), (len(P), 1)), 5126, 'VEC3')] if colour else [])
    blob = b''.join(a.tobytes() for a, _, _ in arrays); at = np.cumsum([0] + [a.nbytes for a, _, _ in arrays])
    g = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], materials=[dict(name=name, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.95))], meshes=[dict(primitives=[dict(attributes=dict(POSITION=0, **(dict(COLOR_0=2) if colour else {})), indices=1, material=0)])],
             accessors=[dict(bufferView=i, componentType=t, count=len(a), type=k, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if i == 0 else {})) for i, (a, t, k) in enumerate(arrays)],
             bufferViews=[dict(buffer=0, byteOffset=int(at[i]), byteLength=a.nbytes) for i, (a, _, _) in enumerate(arrays)], buffers=[dict(byteLength=len(blob))])
    js = json.dumps(g, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4)
    (plan.HERE/file).write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(blob), b'BIN\0') + blob)

# floors as one glb: what faces up, positions only
side = T[(up > .02) & (up <= .555) & (np.ptp(T[:, :, 2], axis=1) < .35)].copy(); side[:, :, 2] = side[:, :, 2].mean(1)[:, None]      # the sides of the paving stones are too steep for the page: flat, or they are thin holes in the floor
F = np.concatenate([T[up > .555], side])
# strips inside the outline where nothing of ours lies (the simple city's ground is gone there): earth, seen and walked on
# gaps are looked for every .1 m (on a .5 m grid slots of up to 30 cm stayed open: review-4.md), the strips are laid in squares of .5 m
hill = shapely.Polygon(plan.OUTLINE).buffer(0); S = .1; bx, by = X0 + S*(np.arange(int((X1 - X0)/S)) + .5), Y0 + S*(np.arange(int((Y1 - Y0)/S)) + .5); got = np.zeros((len(bx), len(by)), bool)
for t in np.concatenate([F, T[(up > .05) & (up <= .555)]]):      # steep banks are ground too: earth laid under them came out through the stone
    a, b, c = t; d = (b[1] - c[1])*(a[0] - c[0]) + (c[0] - b[0])*(a[1] - c[1])
    i0, i1 = np.searchsorted(bx, t[:, 0].min()), np.searchsorted(bx, t[:, 0].max(), 'right'); j0, j1 = np.searchsorted(by, t[:, 1].min()), np.searchsorted(by, t[:, 1].max(), 'right')
    if abs(d) < 1e-7 or i1 <= i0 or j1 <= j0: continue
    x, y = bx[i0:i1, None], by[None, j0:j1]; u = ((b[1] - c[1])*(x - c[0]) + (c[0] - b[0])*(y - c[1]))/d; w = ((c[1] - a[1])*(x - c[0]) + (a[0] - c[0])*(y - c[1]))/d; got[i0:i1, j0:j1] |= (u >= -1e-4) & (w >= -1e-4) & (u + w <= 1.0001)
px, py = np.meshgrid(bx, by, indexing='ij'); bare = shapely.contains_xy(hill, px, py) & ~got; K = 5; wide = ndimage.binary_dilation(bare, np.ones((3, 3))); lot = wide[:len(bx)//K*K, :len(by)//K*K].reshape(len(bx)//K, K, len(by)//K, K).any((1, 3)); quads = []
for i in range(len(lot)):      # runs of squares along y, each one strip that overlaps its neighbours a little
    edge = np.flatnonzero(np.diff(np.r_[False, lot[i], False].astype(int)))
    for a, b in edge.reshape(-1, 2):
        for k in range(a, b, 4):      # short pieces, to follow the slope
            x0, x1, y0, y1 = X0 + i*.5 - .02, X0 + i*.5 + .52, Y0 + k*.5 - .02, Y0 + min(k + 4, b)*.5 + .02
            quads += [(x0, y0), (x1, y0), (x1, y1), (x0, y0), (x1, y1), (x0, y1)]
# the city's ground is higher than ours in places, so the strips and the hill stay under the lowest surface of ours nearby (else they stick through parapets and walls)
low = np.full(GR.shape, np.inf)
for (i, j), q in over.items():
    hs = [h for h, u in q if u > .1]
    if hs: low[i, j] = min(hs)
def under(P, reach, drop):
    m = ndimage.minimum_filter(low, size=2*int(reach/C) + 1); i = np.clip(np.rint((P[:, 0] - X0)/C).astype(int), 0, NX - 1); j = np.clip(np.rint((P[:, 1] - Y0)/C).astype(int), 0, NY - 1)
    return np.minimum(plan.city_ground()(P[:, 0], P[:, 1]) - drop, m[i, j] - drop)
quads = np.array(quads); patch = np.c_[quads, under(quads, .9, .04)].reshape(-1, 3, 3)
# the strips lie as low as the lowest ground nearby: at a gap every loose edge of the paving gets a side of earth down to them, or one looks under the paving
G3 = np.concatenate([D[k[:-1] + 'P'][D[k]] for k in D.files if k.endswith('/I') and k.startswith('ground_')])
key = np.unique(G3.reshape(-1, 3).round(2), axis=0, return_inverse=True)[1].reshape(-1, 3); e = np.concatenate([key[:, [0, 1]], key[:, [1, 2]], key[:, [2, 0]]]); E = np.concatenate([G3[:, [0, 1]], G3[:, [1, 2]], G3[:, [2, 0]]]); _, first, count = np.unique(np.sort(e, 1), axis=0, return_index=True, return_counts=True); E = E[first[count == 1]]
close = ndimage.binary_dilation(bare, np.ones((7, 7))); m = np.linspace(.05, .95, 9)[:, None, None]; along = E[None, :, 0]*(1 - m) + E[None, :, 1]*m; ij = np.clip(((along[..., :2] - (X0, Y0))/S).astype(int), 0, np.array(bare.shape) - 1); E = E[close[ij[..., 0], ij[..., 1]].any(0)]
foot = np.c_[E[:, :, :2].reshape(-1, 2), np.minimum(under(E[:, :, :2].reshape(-1, 2), .9, .08), E[:, :, 2].reshape(-1) - .1)].reshape(-1, 2, 3); a, b, c, d = E[:, 0], E[:, 1], foot[:, 1], foot[:, 0]; side = np.stack([a, b, c, a, c, d, a, c, b, a, d, c], 1).reshape(-1, 3, 3); print(len(side), 'triangles of earth sides'); patch = np.concatenate([patch, side])
glb_later = patch.reshape(-1, 3).round(3); P, I = np.unique(rects.round(3), axis=0, return_inverse=True); glb('floor.glb', 'castle_floor', P, I)
P0, I0 = np.unique(glb_later, axis=0, return_inverse=True); glb('patch.glb', 'castle_earth', P0, I0, colour=(.66, .60, .50))      # near.js lays the gravel on it: this only darkens
print(len(patch), 'earth triangles')
# the hill itself for the far view: inside the outline the page takes the simple city's ground away
flat = []
for x in range(X0, X1, 4):
    for y in range(Y0, Y1, 4):
        for part in shapely.get_parts(hill.intersection(shapely.box(x, y, x + 4, y + 4))):
            if part.geom_type == 'Polygon':
                for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(part)):
                    c = np.array(shapely.orient_polygons(tri).exterior.coords)[:3]; flat.append(c)
flat = np.array(flat).reshape(-1, 2); P, I = np.unique(np.c_[flat, under(flat, 4.5, .5)].round(3), axis=0, return_inverse=True)
I = I.reshape(-1, 3); n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); I[n[:, 2] < 0] = I[n[:, 2] < 0][:, ::-1]
assert abs(np.abs(n[:, 2]).sum()/2 - hill.area) < 1; glb('light.glb', 'castle_hill', P, I, colour=(.13, .13, .065)); print(len(I), 'hill triangles')
(plan.HERE/'place.json').write_text(json.dumps(dict(name='Castelo de São Jorge', add='addCastle', files=['castle/part', 'castle/trees_near', 'castle/trees_mid'], outline=plan.OUTLINE, floors=[[[round(v, 2) for v in p] for p in long.exterior.coords[:-1]]], noCars=[plan.OUTLINE])) + '\n')
print(len(seen), 'places,', len(rects)//6, 'rectangles,', round((plan.HERE/'floor.glb').stat().st_size/1e6, 2), 'MB floor')
