# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roadway, kerbs, pavements, tram tracks and zebra crossings -> floor.glb. Materials and pictures are Figueira's own (their ground.glb), so nothing shows at the seam; the black key pattern of the pavements and the white paint are Rua Áurea's (their floor.glb). No Blender needed.
uv run -q --with numpy --with shapely --with mapbox-earcut python parts/fanqueiros/ground.py"""
import json, math, random, struct, sys
import numpy as np, mapbox_earcut as earcut
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import linemerge, unary_union
from lay import *
ROOT = HERE.parents[1]; GAUGE = .90                                # Lisbon's 900 mm
MAP = json.loads((HERE / 'data/tracks.json').read_text())          # tram tracks and zebras of the map (tracks.py)
CELL = 1.0      # with 3 m the road sagged up to 6 cm under the kerbs at the mouth of São Nicolau
ys = [NORTH, *np.arange(-120, SOUTH, -2.), SOUTH]; strip = lambda f, g: Polygon([(f(y), y) for y in ys] + [(g(y), y) for y in ys[::-1]])
cut = Polygon([(100, NORTH), (260, NORTH), (260, -670.7), *END[::-1], (100, -623.9)])      # north of parts/cebolas' border
def mouth(m):      # floor and roadway of a side street, corners taken from the walls
    n, s, x = m[2], m[3], m[4]; a = (west if m[1] == 'W' else east)((n + s) / 2); i = 3.0 if m[1] == 'W' else -3.0
    if m[0] == 'nicolau': area = Polygon([(a + i, n), (x, -405.4), (x, -429.4), (171.7, s), (a + i, s)])
    else: u = UNDER * (m[0] != 'justa_e'); area = Polygon([(a + i, n + u), (x, n + u), (x, s - u), (a + i, s - u)])
    c = (n + s) / 2 if m[0] != 'nicolau' else -422.; return area, (box(min(x, a + 1.5 * i), c - m[5], max(x, a + 1.5 * i), c + m[5]) if m[5] else None)
UNDER = .28      # the pavement runs in under the walls, or the ground below shows along their feet
area, way = [strip(lambda y: west(y) - UNDER, lambda y: east(y) + UNDER).difference(box(184.75, -197.1, 190, -191.3))], [strip(kw, ke)]
for m in MOUTHS:
    p, q = mouth(m); area.append(p); q is not None and way.append(q)
area += [Polygon([(164, -640.45), (172, -640.45), (172, -647), (164, -647)]), Polygon([(180.1, -646.5), (212.8, -656.2), (213, -658), (179, -650), (179, -646.5)])]      # corners at Rua da Alfândega
theirs = Polygon(json.loads((ROOT / 'parts/madalena/place.json').read_text())['outline']).buffer(0).intersection(box(186, -640, 198, -510))      # slivers along the fronts of São Julião and Comércio where parts/madalena lays the floor
area = unary_union(area).intersection(cut).buffer(0).difference(box(183, -665, 260, -645)).difference(theirs).buffer(0)      # the pavement along the south front east of x 183 is parts/cebolas', floor and outline: the walk finds a floor only inside its own outline
area = max(area.geoms, key=lambda g: g.area) if hasattr(area, 'geoms') else area
way.append(unary_union([LineString(l) for l in MAP['tram']]).buffer(1.0).intersection(box(160, -660, 178, -640.6)))      # the track leaves our corner towards Rua da Alfândega: the kerb gives way by a metre, on parts/cebolas' side too
way = unary_union(way).buffer(1.6).buffer(-1.6).intersection(area)      # closed up by 1.6 m: the kerbs run round the corners
edge = way.buffer(.30, join_style='mitre').intersection(area).difference(way)      # kerb stones lie on the pavement's side
walk = area.difference(way).difference(edge)
out = {}
def put(mat, P, N, U, C, F):
    q = out.setdefault(mat, [[], [], [], [], [], 0]); q[0].append(P); q[1].append(N); q[2].append(U); q[3].append(C); q[4].append(np.asarray(F) + q[5]); q[5] += len(P)
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if isinstance(p, Polygon) and p.area > 1e-4]
def normal(x, y, z): e = .4; a, b = (z(x + e, y) - z(x - e, y)) / (2 * e), (z(x, y + e) - z(x, y - e)) / (2 * e); n = np.array([-a, -b, 1.]); return n / np.linalg.norm(n)
def sheet(mat, shape, z, uv, shade, cell=CELL):
    """A flat shape laid over the heights: cut into cells, so that it bends with the street"""
    x0, y0, x1, y1 = shape.bounds
    for i in range(int(x0 // cell), int(x1 // cell) + 1):
        for j in range(int(y0 // cell), int(y1 // cell) + 1):
            for p in polys(shape.intersection(box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))):
                p = p.buffer(0); rings = [np.array(r.coords[:-1]) for r in (p.exterior, *p.interiors)]; V = np.concatenate(rings); T = earcut.triangulate_float64(V, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3)
                a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); T = np.where((s > 0)[:, None], T, T[:, ::-1])[abs(s) > 1e-7]
                put(mat, np.array([[*v, z(*v)] for v in V]), np.array([normal(*v, z) for v in V]), np.array([uv(*v) for v in V]), np.array([shade(*v) for v in V]), T)
rnd = random.Random(7); spots = [(rnd.uniform(165, 186), rnd.uniform(-645, -119), rnd.uniform(1, 3.5), rnd.uniform(.82, .96)) for _ in range(260)]      # patches of dirt, broad and faint
def grime(x, y): return min((1 - (1 - k) * max(0, 1 - math.hypot(x - a, (y - b) * .5) / r) for a, b, r, k in spots if abs(x - a) < r and abs(y - b) < 2 * r), default=1.)
def tarred(x, y): d = min(abs(x - kw(y)), abs(x - ke(y))); g = grime(x, y) * (.72 + .28 * min(1, d / .9)); return (.86 * g, .85 * g, .83 * g, 1)      # darker along the kerbs
def paved(x, y): d = min(abs(x - west(y)), abs(x - east(y))); g = grime(x, y) * (.80 + .20 * min(1, d / .5)); return (.90 * g, .87 * g, .81 * g, 1)      # darker at the foot of the houses
sett = way.intersection(unary_union([box(100, NORTH - 3.2, 260, NORTH + 1), box(100, -507.5, 260, -498.6), box(100, -660, 260, -640.3)]))      # asphalt with the rails lying in it (photos 14, 18, 24); setts at the seam, where line 28 crosses, and at Rua da Alfândega (04, 28)
suv = lambda x, y: (x * .1333, 1 - y * .2909)
sheet('figueira_floor_sett', sett, road, suv, lambda x, y: (*(c * grime(x, y) for c in (.70, .66, .61)), 1), 1.0); sheet('figueira_floor_asphalt', way.difference(sett), road, lambda x, y: (x * .2941, 1 - y * .2941), tarred)
rows = {side: unary_union([p for p in polys(walk.intersection(box(*b))) ]).difference(unary_union([box(100, m[3] - .2, 260, m[2] + .2) for m in MOUTHS if m[1] == side])) for side, b in (('W', (100, -640.3, 177, NORTH - 3)), ('E', (177, -646, 260, NORTH - 3)))}      # pavement along the houses: key pattern (18, 24, 28); plain in the mouths
sheet('figueira_floor_calcada', walk.difference(unary_union(list(rows.values()))), pave, lambda x, y: (x * .1388, 1 - y * .1388), paved)
KEY = (.37, .52)      # part of Rua Áurea's picture with the keys, across; it fills the pavement from kerb stone to wall
sheet('aurea_calcada', rows['W'], pave, lambda x, y: (KEY[0] + KEY[1] * (kw(y) - .3 - x) / (kw(y) - .3 - west(y)), y / 2.4), paved); sheet('aurea_calcada', rows['E'], pave, lambda x, y: (KEY[0] + KEY[1] * (x - ke(y) - .3) / (east(y) - ke(y) - .3), y / 2.4), paved)
stripes = []
for l in MAP['zebra']:      # white stripes 0.5 m wide and 3 m long, half a metre apart, across the way people walk
    l = LineString(l); q = .75
    while q < l.length - .4: a, b = l.interpolate(q - .05), l.interpolate(q + .05); d = math.hypot(b.x - a.x, b.y - a.y); u = ((b.x - a.x) / d, (b.y - a.y) / d); c = l.interpolate(q); stripes.append(Polygon([(c.x + u[0] * i * .25 - u[1] * j * 1.5, c.y + u[1] * i * .25 + u[0] * j * 1.5) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])); q += 1.0
stripes = unary_union(stripes).intersection(way.buffer(-.15))
def band(mat, pts, da, db, za, zb, uv, col, up):
    """Strip along a line of points, from offset da to db to its left"""
    P = np.array(pts); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; A, B = P + n * da, P + n * db; k = len(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    V = np.array([[*a, za(*p)] for a, p in zip(A, P)] + [[*b, zb(*p)] for b, p in zip(B, P)]); N = np.array([[*(n_ * -1), 0.] if not up else [0, 0, 1.] for n_ in n] * 2); F = [t for i in range(k - 1) for t in ((i, i + 1, k + i + 1), (i, k + i + 1, k + i))]
    put(mat, V, N, np.array([uv(q, 0) for q in s] + [uv(q, 1) for q in s]), np.array([col] * (2 * k)), F); return [Polygon([A[i], A[i + 1], B[i + 1], B[i]]) for i in range(k - 1)]
# kerb stones: every piece of the roadway's rim that is not the floor's own end
rings = lambda g: unary_union([LineString(p.exterior.coords) for p in polys(g)]); rim = rings(way).difference(rings(area).buffer(.05)); rim = [l for l in (rim.geoms if hasattr(rim, 'geoms') else [rim]) if l.length > .3]
rim = linemerge(rim) if len(rim) > 1 else rim[0]; rim = list(rim.geoms) if hasattr(rim, 'geoms') else [rim]; r = random.Random(3); stones = 0; laid = []
for l in rim:
    mid = l.interpolate(l.length / 2); q = l.interpolate(l.length / 2 + .05); left = (mid.x - (q.y - mid.y) * 3, mid.y + (q.x - mid.x) * 3)
    if way.contains(Point(left)): l = LineString(l.coords[::-1])      # pavement on the left
    s = 0.
    while s < l.length - .05:
        e = min(l.length, s + r.uniform(.8, 1.25)); e = l.length if l.length - e < .4 else e; m = max(2, int((e - s) / .45) + 1); pts = [l.interpolate(t).coords[0] for t in np.linspace(s + .003, e - .003, m)]; t = r.uniform(.68, .92); h = r.uniform(-.004, .004); u0, v0 = r.random(), r.random(); col = (t, t * .985, t * .95, 1)
        band('figueira_floor_calcada_stone', pts, 0, 0, lambda x, y: road(x, y) - .05, lambda x, y: pave(x, y) + h - .012, lambda a, b: (u0 + a * .55, v0 + b * .08), col, False)
        band('figueira_floor_calcada_stone', pts, 0, .012, lambda x, y: pave(x, y) + h - .012, lambda x, y: pave(x, y) + h, lambda a, b: (u0 + a * .55, v0 + .08 + b * .01), col, True)
        band('figueira_floor_calcada_stone', pts, .012, .30, lambda x, y: pave(x, y) + h, lambda x, y: pave(x, y) + h, lambda a, b: (u0 + a * .55, v0 + .09 + b * .16), col, True); band('figueira_floor_calcada_stone', pts[::-1], -.30, -.30, lambda x, y: pave(x, y) - .05, lambda x, y: pave(x, y) + h, lambda a, b: (u0 + a * .55, v0 + b * .03), (.45, .44, .42, 1), False); s = e; stones += 1      # the last one is its back: where a stone lies some millimetres over the paving, one looked in under it at the bright ground
    pts = [l.interpolate(t).coords[0] for t in np.linspace(0, l.length, max(2, int(l.length / .8)))]; laid += band('figueira_floor_calcada_stone', pts, .004, .31, lambda x, y: pave(x, y) - .02, lambda x, y: pave(x, y) - .02, lambda a, b: (a * .55, b * .16), (.35, .34, .32, 1), True); band('figueira_floor_calcada_stone', pts, .004, .004, lambda x, y: road(x, y) - .06, lambda x, y: pave(x, y) - .02, lambda a, b: (a * .55, b * .16), (.35, .34, .32, 1), False); band('figueira_floor_calcada_stone', pts, .301, .301, lambda x, y: pave(x, y) - .03, lambda x, y: pave(x, y) + .001, lambda a, b: (a * .55, b * .03), (.35, .34, .32, 1), False)      # bed behind the joints; the paving's own rim towards the road: over a stone some millimetres lower one looked in under the paving, a white line
bare = edge.difference(unary_union([q.buffer(0) for q in laid]).buffer(-.004)).buffer(-.012).buffer(.03, join_style='mitre').intersection(edge); print('filled', len(polys(bare)), 'spots without a kerb stone,', round(bare.area, 2), 'm2, largest', round(max([q.area for q in polys(bare)], default=0), 2))
if not bare.is_empty: sheet('figueira_floor_calcada', bare, lambda x, y: pave(x, y) - .004, lambda x, y: (x * .1388, 1 - y * .1388), paved)
# rails: shining head, dark groove beside it, on the map's lines. They lie on the triangles that are really there, not on the exact heights: over a crest the exact line runs up to some centimetres under the flat triangles
cells = {}
for name in ('figueira_floor_sett', 'figueira_floor_asphalt'):
    P, F = np.concatenate(out[name][0]), np.concatenate(out[name][4])
    for t in P[F]:
        for i in range(int(t[:, 0].min() // 1), int(t[:, 0].max() // 1) + 1):
            for j in range(int(t[:, 1].min() // 1), int(t[:, 1].max() // 1) + 1): cells.setdefault((i, j), []).append(t)
def laid_road(x, y):
    best = road(x, y) if y > NORTH else None      # north of the seam the setts are Figueira's
    for a, b, c in cells.get((int(x // 1), int(y // 1)), []):
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d; v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
        if min(u, v, 1 - u - v) > -1e-4: z = u * a[2] + v * b[2] + (1 - u - v) * c[2]; best = z if best is None else max(best, z)
    return (road(x, y) if best is None else best) + (.012 if y > NORTH - .3 else 0)
top_road = lambda x, y: max(laid_road(x + i, y + j) for i in (-.06, 0, .06) for j in (-.06, 0, .06))      # the highest paving round a point
sunk = []
sheet('aurea_wline', stripes, lambda x, y: top_road(x, y) + .006, lambda x, y: (x * .5, y * .5), lambda x, y: (*(.95 * grime(x, y),) * 3, 1), .3)      # small cells: the setts below bulge along their own folds
rails = []
def rounder(P):      # three points between every two, on a smooth curve through all of them
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.arange(4)[:, None] / 4; return np.vstack([*(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])), P[-1:]])
for l in tracks():
    l = LineString(rounder(np.array(l))).intersection(unary_union([way, box(177, NORTH - 1, 182, -118.0)]))
    for l in getattr(l, 'geoms', [l]):
        if l.geom_type != 'LineString' or l.length < 1: continue
        T = [0.]
        while T[-1] < l.length - 1e-6: y = l.interpolate(T[-1]).y; T.append(min(l.length, T[-1] + (.1 if -509 < y < -497 else .4)))      # short steps where the ground is folded: the crossing with Rua da Conceição
        P = np.array([l.interpolate(t).coords[0] for t in T]); rails.append(P); sunk += [laid_road(*q) - road(*q) for q in P]
        for side in (-1, 1):
            d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; R = P + np.c_[-d[:, 1], d[:, 0]] * side * (GAUGE / 2 + .035); o = -side * .035      # the rail's own line: the crossing also slopes across the track
            band('figueira_floor_sett_rail', R, -.035, .035, lambda x, y: top_road(x, y) + .008, lambda x, y: top_road(x, y) + .008, lambda a, b: (b, a * .2), (.95, .95, .95, 1), True)
            band('figueira_floor_asphalt', R, *sorted((o, o - side * .045)), lambda x, y: top_road(x, y) + .005, lambda x, y: top_road(x, y) + .005, lambda a, b: (b * .01, a * .29), (.06, .06, .06, 1), True)
V, F = np.concatenate(out['figueira_floor_sett_rail'][0]), np.concatenate(out['figueira_floor_sett_rail'][4]); mid = [V[t].T @ w for t in F for w in ((1/3, 1/3, 1/3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5))]; low = [(round(laid_road(x, y) - z, 4), round(x, 1), round(y, 1)) for x, y, z in mid if y < NORTH - .3 and laid_road(x, y) > z]
print('rail points under the paving:', len(low), 'of', len(mid), 'deepest', max(low, default=None)); assert len(low) < .01 * len(mid), 'the paving covers the rails'
print('rails: paving lies up to', round(max(sunk) * 100, 1), 'cm over the exact height')
# ---------- glb with Figueira's materials
def read(p): b = (ROOT / p).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
SRC = dict(figueira=read('parts/figueira/ground.glb'), aurea=read('parts/aurea/floor.glb')); data = bytearray(); G = dict(asset=dict(version='2.0', generator='parts/fanqueiros/ground.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[], accessors=[], bufferViews=[], extensionsUsed=sorted({e for s, _ in SRC.values() for e in s.get('extensionsUsed', []) if 'texture' in e}))
def view(raw, **k):
    while len(data) % 4: data.append(0)
    G['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=len(raw), **k)); data.extend(raw); return len(G['bufferViews']) - 1
def acc(a, kind, t, **k): G['accessors'].append(dict(bufferView=view(a.tobytes()), componentType=t, count=len(a), type=kind, **k)); return len(G['accessors']) - 1
tex = {}
def texture(i, of):
    src, B = SRC[of]
    if (of, i) in tex: return tex[of, i]
    t = json.loads(json.dumps(src['textures'][i])); w = t.get('extensions', {}).get('EXT_texture_webp', t); im = src['images'][w['source']]; v = src['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); G['images'].append(dict(name='fanq_' + im.get('name', ''), mimeType=im['mimeType'], bufferView=view(B[o:o + v['byteLength']]))); w['source'] = len(G['images']) - 1
    if 'sampler' in t: G['samplers'].append(src['samplers'][t['sampler']]); t['sampler'] = len(G['samplers']) - 1
    G['textures'].append(t); tex[of, i] = len(G['textures']) - 1; return tex[of, i]
def remap(o, of): return {k: ({**v, 'index': texture(v['index'], of)} if k.endswith('Texture') else remap(v, of) if isinstance(v, dict) else v) for k, v in o.items()}
for name, (P, N, U, C, F, k) in out.items():
    P, N, U, C, F = map(np.concatenate, (P, N, U, C, F)); turn = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]].astype('<f4'); of = name.split('_')[0]; m = next(m for m in SRC[of][0]['materials'] if m['name'] == name.removeprefix('aurea_')); G['materials'].append({**remap(m, of), 'name': name.replace('figueira_floor', 'fanqueiros_floor').replace('aurea', 'fanqueiros_floor_key')})
    p, short = turn(P), name.replace('figueira_floor_', '').replace('calcada_', '').replace('sett_', '').replace('aurea_', 'key_'); G['meshes'].append(dict(name='floor_' + short, primitives=[dict(attributes=dict(POSITION=acc(p, 'VEC3', 5126, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=acc(turn(N), 'VEC3', 5126), TEXCOORD_0=acc(U.astype('<f4'), 'VEC2', 5126), COLOR_0=acc((np.clip(C, 0, 1) * 255).round().astype('u1'), 'VEC4', 5121, normalized=True)), indices=acc(F.astype('<u4').ravel(), 'SCALAR', 5125), material=len(G['materials']) - 1)]))
    G['nodes'].append(dict(name='floor_' + short, mesh=len(G['meshes']) - 1)); G['scenes'][0]['nodes'].append(len(G['nodes']) - 1); print(f'{short:9} {len(F):7,} triangles')
while len(data) % 4: data.append(0)
G['buffers'] = [dict(byteLength=len(data))]; j = json.dumps(G, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
(HERE / 'floor.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(j) + 8 + len(data)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(data), b'BIN\0') + data)
print(stones, 'kerb stones;', round((HERE / 'floor.glb').stat().st_size / 1e6, 2), 'MB; roadway', round(way.area), 'm2, pavement', round(walk.area), 'm2')
assert abs(way.area + edge.area + walk.area - area.area) < 1, 'pieces do not add up'
# ---------- what near.js and the page need: outline, open ends, houses that make room, wall lanterns
O = [[round(x, 2), round(y, 2)] for x, y in polys(area.simplify(.03))[0].exterior.coords[:-1]]
AREAS = [[[160.3, -640.4], [170.2, -640.4], [170.2, -128.2], [160.3, -128.2]], [[186, -119], [200, -119], [200, -172], [203, -172], [203, -186], [200, -186], [200, -509], [193, -509], [193, -640], [186, -640]]]      # the simple city's houses that stand where ours do. Not hide areas themselves: those also take the street's ground away (holes found by the city session, 23 December)
simple = json.loads((ROOT / 'far/data/houses.json').read_text()); lanterns, simple = simple['lamps'], simple['houses']      # the simple city hides a house as a whole, when the middle of its footprint lies in one of these areas: so a small square on the middle of every other house built here
fronts = json.loads((HERE / 'data/houses.json').read_text()); own = {'w' + h['id'].split('_')[0] for h in fronts} | {'r1400852'}      # r1400852: the block of the church of São Nicolau, city/road.js and our `nicolau` fronts stand there
def under(a, b): d = math.dist(a, b); n = [(-(b[1] - a[1]) / d * k, (b[0] - a[0]) / d * k) for k in (1.2, 12)]; return Polygon([(p[0] + m[0], p[1] + m[1]) for p, m in ((a, n[0]), (b, n[0]), (b, n[1]), (a, n[1]))])      # the ground under a front's shops, whose rooms are up to 7 m deep: there the city's hill came up through the floors (review of 24 December). To 12 m, because the city drops a triangle by its middle; from 1.2 m, because its own walls, with their lanterns and the edge of its street, stand up to 1 m behind ours
STREET = [Polygon([(192.7, -365), (204, -365), (204, -300), (192.7, -300)]), Polygon([(160, -163.6), (162, -163.6), (162, -160), (160, -160)])]      # the city's own street behind and beside our houses stays; so do its lanterns on our corners
rooms = unary_union([under(h['a'], h['b']) for h in fronts]).intersection(Polygon([(160.3, -640.4), (203, -640.4), (203, -119), (160.3, -119)])).difference(Polygon(O).buffer(.4)).simplify(.02).difference(unary_union([*STREET, *[Point(q[:2]).buffer(.6, 2) for q in json.loads((ROOT / 'far/data/houses.json').read_text())['lamps']]])); assert not any(p.interiors for p in polys(rooms)), 'a hide area cannot have a hole'
HIDE = [[[round(x, 2), round(y, 2)] for x, y in p.exterior.coords[:-1]] for p in polys(rooms) if p.area > .5]
for h, c in sorted(simple.items()):
    if (h in own or any(Polygon(o).contains(Point(c[:2])) for o in AREAS)) and not any(Polygon(o).contains(Point(c[:2])) for o in [O, *HIDE]): HIDE.append([[round(c[0] + u, 2), round(c[1] + v, 2)] for u, v in ((-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3))])
HIDE += [[[round(x + u, 2), round(y + v, 2)] for u, v in ((-.1, -.1), (.1, -.1), (.1, .1), (-.1, .1))] for x, y, *_ in [*lanterns, (196, -387), (198, -334)] if any(Polygon(o).contains(Point(x, y)) for o in AREAS) and not Polygon(O).contains(Point(x, y))]      # its wall lanterns hung on those houses, and its two trees in the yards (cache/trees.mjs)
(HERE / 'place.json').write_text(json.dumps(dict(name='Rua dos Fanqueiros', add='addFanqueiros', outline=O, hide=HIDE, replaces=[], noCars=[])) + '\n')
edges = [[m[4], m[2] + .5, m[4], m[3] - .5] for m in MOUTHS] + [[*END[0], *END[1]], [*END[1], 183, -649.27], [183, -647.5, 183, -649.2]]; lamps = []; k = 0
for y in np.arange(-131, -636, -13.):
    side = 'WE'[k % 2]; k += 1
    if any(m[1] == side and m[3] - 1.5 < y < m[2] + 1.5 for m in MOUTHS): continue
    x = west(y) if side == 'W' else east(y); lamps.append([round(x, 2), float(y), round(pave(x, y) + 4.6, 2), 0 if side == 'W' else round(math.pi, 4)])
(HERE / 'data/open.json').write_text(json.dumps(dict(edges=edges, lamps=lamps)) + '\n'); print(len(O), 'corners of the outline,', len(lamps), 'lanterns')
