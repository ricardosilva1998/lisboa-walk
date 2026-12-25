# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What stands before the real thing is loaded: light.glb (ground on a 12.5 m net, houses as boxes with painted windows, castle, sea, far land; under 30,000 triangles) and floor.glb (the floors of part.glb without pictures: one walks on them in both forms, nobody sees them).      ./run.sh light.py   after build.py and sea.py"""
import ast, json, re, struct, sys
import numpy as np, shapely
from PIL import Image
import land
from land import ASL, HERE, LAND, ZONES, top
sys.path.append(str(land.ROOT / 'parts/alcantara')); import glb, kit
from kit import lin
glb.TEX = HERE / 'tex'
def read(path):      # name -> (triangles in our metres, colours, uv) of a file of glb.py
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = int(a['type'][3:]) if a['type'] != 'SCALAR' else 1; t = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5120: 'i1', 5121: 'u1'}[a['componentType']]; w = np.dtype(t).itemsize * k; s = v.get('byteStride', w); q = np.lib.stride_tricks.as_strided(np.frombuffer(B, 'u1', offset=v.get('byteOffset', 0) + a.get('byteOffset', 0)), (a['count'], w), (s, 1)); return np.ascontiguousarray(q).view(t).reshape(-1, k)
    out = {}
    for m in g['meshes']: p = m['primitives'][0]; i = acc(p['indices']).ravel(); a = p['attributes']; P = acc(a['POSITION'])[i].astype(float); out[m['name']] = np.stack([P[:, 0], -P[:, 2], P[:, 1]], -1).reshape(-1, 3, 3), (acc(a['COLOR_0'])[i, :3] / (255 if g['accessors'][a['COLOR_0']]['componentType'] == 5121 else 1)).reshape(-1, 3, 3), acc(a['TEXCOORD_0'])[i].reshape(-1, 3, 2) if 'TEXCOORD_0' in a else None
    return out
part, sea = read(HERE / 'part.glb'), read(HERE / 'sea.glb'); T, C, WT, WC, WU = [], [], [], [], []
def add(t, c): t = np.asarray(t, float).reshape(-1, 3, 3); T.append(t); C.append(np.broadcast_to(np.asarray(c, float).reshape(-1, *((1, 3) if np.asarray(c).ndim < 3 else (3, 3))), t.shape))
grid = lambda q: np.concatenate([np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:]], 2).reshape(-1, 3, q.shape[-1]), np.stack([q[:-1, :-1], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 3, q.shape[-1])])
# ground: colour of the zone at every corner, height as the real floor
TINT = dict(road='#5d5b58', rail='#6d665c', grass='#56622f', front='#56602f', sand='#c4ad86', yard='#8f7f5f', path='#b5a88c', riprap='#6f6656', platform='#a8a196', basin='#25414a', well='#a9a294', mole='#8f8a80'); x, y = np.meshgrid(np.arange(land.X0, land.X1 + 1, 12.5), np.arange(land.Y0, land.Y1 + 1, 12.5)); p = np.c_[x.ravel(), y.ravel()]; col = np.tile(lin('#b0a898'), (len(p), 1)); done = np.zeros(len(p), bool)
for k, g in ZONES.items():
    m = ~done & shapely.contains_xy(g, *p.T); col[m] = lin(TINT.get(k, '#b0a898')); done |= m
z = top(*p.T); out = ~shapely.contains_xy(LAND, *p.T); z[out] = -10.6; V = np.c_[p, z].reshape(*x.shape, 3); t, c = grid(V), grid(col.reshape(*x.shape, 3)); ok = ~grid(out.reshape(*x.shape, 1).astype(float))[..., 0].astype(bool).all(1); add(t[ok], c[ok])
# houses: walls with one painted window for every 3.3 by 3.15 m
W = ast.literal_eval(re.search(r"^WALLS = (\[.*?\]);", (HERE / 'build.py').read_text(), re.M)[1]); PALE = ast.literal_eval(re.search(r"PALE = (\[.*?\])", (HERE / 'build.py').read_text())[1]); high = {}
for a, b, _, _, z0, z1 in json.loads((HERE / 'data/walk.json').read_text()): high.setdefault((round(a, 1), round(b, 1)), (z0, z1))
def house(ring, z0, z1, wall, roof):
    q = shapely.geometry.polygon.orient(shapely.Polygon(ring)); R = np.array(q.exterior.coords)[:, :2]
    for a, b in zip(R, R[1:]):
        n = max(1, round(np.hypot(*(b - a)) / 3.3)); v = (z1 - z0) / 3.15; P = [[*a, z0], [*b, z0], [*b, z1], [*a, z1]]; U = [[0, 0], [n, 0], [n, v], [0, v]]; WT.extend([[P[0], P[1], P[2]], [P[0], P[2], P[3]]]); WU.extend([[U[0], U[1], U[2]], [U[0], U[2], U[3]]]); WC.extend([np.tile(lin(wall), (3, 1))] * 2)
    for t in shapely.constrained_delaunay_triangles(q).geoms: add([np.c_[np.array(shapely.geometry.polygon.orient(t).exterior.coords)[:3, :2], [z1] * 3]], lin(roof))
rowed = {r['id']: r for r in json.loads((HERE / 'data/roofs.json').read_text())}; paint = {}
for f in json.loads((HERE / 'data/houses.json').read_text()): paint.setdefault(f['id'].rsplit('_', 1)[0], f['plaster'])
for k, (t_, g) in land.houses.items():
    if k == 'w544203194': continue      # the castle comes as it is
    if k in rowed: r = rowed[k]; house(shapely.Polygon(r['ring']).simplify(1.5).exterior.coords, r['foot'], r['z'], '#' + paint.get(k, 'f0eadc'), '#c8c2b4' if r['pitch'] < .1 else '#a8573a'); continue
    R = np.array(shapely.geometry.polygon.orient(g.simplify(.3), -1).exterior.coords)[:, :2]; z0, z1 = next((high[q] for q in ((round(float(a), 1), round(float(b), 1)) for a, b in R) if q in high), (float(top(*R.T).min()), float(top(*R.T).min()) + 6)); house(g.simplify(1.8).exterior.coords, z0, z1, W[np.random.default_rng(int(k[1:]) % 2 ** 31).integers(len(W))], '#a8573a' if g.area < 420 else '#b9b4a8')
for k, g in land.hinter.items():      # as in build.py
    r = np.random.default_rng(int(k[1:]) % 2 ** 31 if k[0] == 'w' else 1); a = g.area; g0 = float(np.median(land.back(*np.array(g.exterior.coords).T))); n = 2 if a < 260 else 3 if a < 700 else int(r.integers(4, 9)); house(np.array(shapely.minimum_rotated_rectangle(g).exterior.coords)[:4, :2], g0 - 1, g0 + n * 3.15 + (1.2 if a < 420 else 0), PALE[r.integers(6)], '#a8573a' if a < 420 else '#b9b4a8')
for k in ('castle', 'castle_wall', 'floor_back'): t, c = part[k][:2]; big = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > .7; add(t[big], c[big])      # without the smallest stones
add(*sea['ocean'][:2])
q = np.concatenate([sea['land'][0], sea['land'][1]], -1); add(q[..., :3], q[..., 3:])
# the near sea on a 30 m net, colours out of its picture
im = np.asarray(Image.open(HERE / 'cache/sea_b.webp').convert('RGB').resize((42, 24))) / 255.; x, y = np.meshgrid(np.linspace(-22500, -21250, 42), np.linspace(6150, 5450, 24)); V = np.stack([x, y, np.full(x.shape, -10.)], -1); t, c = grid(V)[:, ::-1], grid(im ** 2.2)[:, ::-1]; ok = ~shapely.contains_xy(land.SHORE.difference(land.beach).buffer(-20), *t.mean(1)[:, :2].T); add(t[ok], c[ok])
s = np.full((128, 128, 3), 236, 'u1'); s[34:98, 36:92] = 250; s[40:98, 42:86] = (66, 74, 80); s[40:98, 62:66] = 240; s[58:61, 42:86] = 240; Image.fromarray(s).save(HERE / 'tex/front_b.webp', quality=80)
print([len(t) for t in T if len(t) > 200], len(WT), sum(len(t) for t in T if len(t) <= 200)); G = glb.Glb(); n = G.mesh('light', np.concatenate(T), np.concatenate(C), G.material('coast_light', .95)) + G.mesh('light_walls', np.array(WT), np.array(WC), G.material('coast_light_walls', .9, 'front'), np.array(WU)); G.save(HERE / 'light.glb')
F = glb.Glb(); names = [k for k in part if k.startswith('floor_') and k not in ('floor_water', 'floor_back')]
for k in names: F.mesh(k, part[k][0], np.ones(3), F.material('coast_' + k, 1.))
F.save(HERE / 'floor.glb'); size = {f: (HERE / f).stat().st_size / 1e6 for f in ('light.glb', 'floor.glb')}; print(n, 'triangles', size); assert n < 30500, 'over the budget of a light version'      # its 3 MB count after packing (gltf-transform meshopt, publish/build.py)
