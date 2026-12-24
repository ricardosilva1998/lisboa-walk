# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Parque Eduardo VII in simple form, seen from the Marques roundabout (photo 816): lawns, walks, hedges, pillars, lamp posts as one vertex-coloured mesh, and its trees. Terrain: far/cache/graded.npz; plan: far/cache/plan-north.json and the city's tree list.
uv run -q --with numpy --with shapely --with scipy --with triangle --with pillow python parts/avenida/park.py      writes park.glb and data/park.json (outline in project metres); place.py takes trees() from here
shortcut: a view, not a finished place: no buildings, no greenhouse, no lake; when somebody builds the park, or far/ its simple streets, take park.glb out of near.js"""
import json, pathlib, struct
import numpy as np, shapely, triangle
from shapely import LineString, Point, Polygon, box, unary_union
import ground as G, north as N
from map import su, xy
from plan import plan
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; LIFT = .10; BAND = box(1184, -54, 1748, 48)
COLOR = dict(grass=(.066, .112, .026), walk=(.30, .285, .25), path=(.24, .215, .17), hedge=(.115, .185, .060), stone=(.52, .50, .46), post=(.55, .56, .56))
PILLARS = [(1751, -36.8), (1751, -33.0), (1751, 19.8), (1751, 23.4)]      # laser; 26 m high by photo 816 against the column (+- 3 m)

def height(s, u):
    if not hasattr(G, 'CORNER'): G.CORNER = G.corner()
    return G.graded(np.asarray(s, float), np.asarray(u, float)) + LIFT
def data(p, cut=True):
    d = json.loads((ROOT / 'far/cache/plan-north.json').read_text()); pts = lambda c: [tuple(map(float, su(*q[:2]))) for q in c]; room = box(1130, -215, 1775, 215)
    park = unary_union([BAND.buffer(6), *[g for g in N.rings('green') if g.area > 15000 and g.intersects(BAND.buffer(150)) and 1150 < g.centroid.x < 1780]]).intersection(room).buffer(6).buffer(-6).difference(p['region'].buffer(.02)); park = max(shapely.get_parts(park), key=lambda g: g.area)
    f = HERE / 'data/park_streets.json'      # streets.py: the city's roads along the edge stay the city's; what lies outside them too
    if cut and f.exists(): park = max(shapely.get_parts(park.difference(unary_union([Polygon(r).buffer(0) for r in json.loads(f.read_text())]))), key=lambda g: g.area)
    way = [(e['tags'], LineString(pts(e['line']))) for e in d['streets'] if len(e['line']) > 1]; way = [(t, g) for t, g in way if g.intersects(park)]
    hedges = [g for t, g in way if t.get('barrier') == 'hedge']; paths = unary_union([g.buffer(1.3, cap_style='flat') for t, g in way if t.get('highway') in ('footway', 'path', 'steps', 'service', 'pedestrian', 'living_street')]).intersection(park)
    walks = unary_union([BAND.difference(box(1206, -31, 1740, 25)), *[box(s - 2.4, -31, s + 2.4, 25) for s in (1315, 1418, 1522, 1626)]]).intersection(park); return park, hedges, paths, walks
def trees(p, park):
    """[(s, u, z, kind)]"""
    out = []; shapely.prepare(park)
    for q in N.city('trees'):
        a = q['attributes']; s, u = map(float, su(*N.xy_(q['geometry']['x'], q['geometry']['y']))); n = (a['ESPECIE_VA'] or '?').split()[0]
        if a['OCUPACAO'] == 'Árvore' and shapely.contains_xy(park, s, u): out.append((s, u, float(height(s, u)), 'pine' if n == 'Pinus' else 'plane' if n == 'Platanus' else 'washingtonia' if n in ('Washingtonia', 'Syagrus') else 'date_palm' if n == 'Phoenix' else 'nettle'))
    return out
def main():
    p = plan(); park, hedges, paths, walks = data(p); park = shapely.set_precision(park, .01); lay = [('path', G.areas(shapely.set_precision(paths, .05))), ('walk', G.areas(shapely.set_precision(walks, .05)))]
    lines = shapely.segmentize(unary_union([park.boundary, *[g.boundary for _, g in lay]]), 10); S = G.segments(shapely.set_precision(unary_union(lines), .01)); V, I = np.unique(np.round(S.reshape(-1, 2), 3), axis=0, return_inverse=True); I = I.reshape(-1, 2); I = I[I[:, 0] != I[:, 1]]
    g = np.stack(np.meshgrid(np.arange(1150, 1776, 9.), np.arange(-215, 216, 9.), indexing='ij'), -1).reshape(-1, 2); g = g[shapely.contains_xy(park.buffer(-1), *g.T)]
    r = triangle.triangulate(dict(vertices=np.r_[V, g], segments=I), 'pQ'); v, f = r['vertices'], r['triangles']; c = v[f].mean(1); f, c = (q[shapely.contains_xy(park, *c.T)] for q in (f, c)); kind = np.full(len(f), 'grass', object)
    for n, a in lay: kind[shapely.contains_xy(a, *c.T)] = n
    P, C, M = [], [], []                             # corners in (s, u, z), colours, normals in (s, u, z)
    z = height(*v.T); e = 1.; n = np.stack([-(height(v[:, 0] + e, v[:, 1]) - height(v[:, 0] - e, v[:, 1])) / 2, -(height(v[:, 0], v[:, 1] + e) - height(v[:, 0], v[:, 1] - e)) / 2, np.ones(len(v))], 1); n[:, :2] = np.clip(n[:, :2], -1.2, 1.2); n /= np.linalg.norm(n, axis=1)[:, None]
    # shortcut: far/'s upright retaining walls show as steep banks, model them when the park is more than a view
    tone = 1 + .16 * np.sin(v[:, 0] * .09 + 2 * np.sin(v[:, 1] * .05)) * np.sin(v[:, 1] * .13); P.append(np.c_[v, z][f]); M.append(n[f]); C.append(np.array([COLOR[k] for k in kind])[:, None] * np.where((kind == 'grass')[:, None], tone[f], 1)[..., None])
    def quad(a, b, c_, d, col): q = np.array([[a, b, c_], [a, c_, d]], float); w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); w /= np.linalg.norm(w, axis=1)[:, None] + 1e-9; P.append(q); M.append(np.repeat(w[:, None], 3, 1)); C.append(np.broadcast_to(col, (2, 3, 3)))
    def wall(a, b, w, h, col, top=1.5):            # a bar on the ground from a to b: two sides, top, ends
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.hypot(*d); d /= l; m = np.array([-d[1], d[0]]) * w / 2; za, zb = (float(height(*q)) - .3 for q in (a, b)); K = [np.r_[q, k] for q, k in ((a - m, za), (b - m, zb), (b + m, zb), (a + m, za))]; T = [k + [0, 0, h + .3] for k in K]
        for i in range(4): j = (i + 1) % 4; quad(K[i], K[j], T[j], T[i], col)
        quad(*T, np.array(col) * top)
    for g in hedges:
        q = np.array(g.simplify(.05).coords)
        for a, b in zip(q, q[1:]):
            if np.hypot(*(b - a)) > .3 and park.contains(Point(*(a + b) / 2)): wall(a, b, .75, .45, COLOR['hedge'], .55)      # we see the side in the shade: leaves let light through, so it is painted lighter than the sunny top
    for s, u in PILLARS: wall((s - .8, u), (s + .8, u), 1.6, 26., COLOR['stone'])
    for s in np.arange(1200, 1740, 27.):
        for u in (-36.5, 30.5): wall((s - .11, u), (s + .11, u), .22, 11., COLOR['post']); wall((s - .55, u), (s + .55, u), .35, 11.35, COLOR['post'])
    P, C, M = (np.concatenate(q).reshape(-1, 3).astype('f4') for q in (P, C, M)); x, y = xy(P[:, 0], P[:, 1]); X = np.stack([x, P[:, 2], -y], 1).astype('f4'); o = np.array(xy(0, 0)); es, eu = np.array(xy(1, 0)) - o, np.array(xy(0, 1)) - o
    n = M[:, :1] * es + M[:, 1:2] * eu; W = np.stack([n[:, 0], M[:, 2], -n[:, 1]], 1).astype('f4'); t = X.reshape(-1, 3, 3); flip = (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * W.reshape(-1, 3, 3)[:, 0]).sum(1) < 0      # (s, u) is mirrored: turn the corners so that they agree with the normal
    X, W, C = (np.where(flip[:, None, None], q.reshape(-1, 3, 3)[:, ::-1], q.reshape(-1, 3, 3)).reshape(-1, 3) for q in (X, W, C)); assert np.isfinite(X).all() and (W.reshape(-1, 3, 3)[kind.size and np.arange(len(f))][:, 0, 1] > .5).all()
    A = np.unique(np.c_[X, W, C].round(4).astype('f4'), axis=0, return_inverse=True); K = A[0]; idx = A[1].ravel().astype('<u4'); parts = [K[:, :3], K[:, 3:6], K[:, 6:]]; blob = b''.join(q.astype('<f4').tobytes() for q in parts) + idx.tobytes(); m = len(K) * 12
    j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='park', mesh=0)], meshes=[dict(name='park', primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=2), indices=3, material=0)])], materials=[dict(name='av_park', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.95))],
             buffers=[dict(byteLength=len(blob))], bufferViews=[*[dict(buffer=0, byteOffset=i * m, byteLength=m) for i in range(3)], dict(buffer=0, byteOffset=3 * m, byteLength=len(idx) * 4)],
             accessors=[*[dict(bufferView=i, componentType=5126, count=len(K), type='VEC3', **(dict(min=K[:, :3].min(0).tolist(), max=K[:, :3].max(0).tolist()) if not i else {})) for i in range(3)], dict(bufferView=3, componentType=5125, count=len(idx), type='SCALAR')])
    h = json.dumps(j).encode(); h += b' ' * (-len(h) % 4); (HERE / 'park.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(h) + len(blob)) + struct.pack('<I4s', len(h), b'JSON') + h + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
    (HERE / 'data/park.json').write_text(json.dumps([[round(float(q), 2) for q in xy(*c)] for c in shapely.get_coordinates(park.simplify(.3).exterior)]))
    print('park m2', round(park.area), 'triangles', len(X) // 3, 'terrain', len(f), 'hedges m', round(sum(g.length for g in hedges)), 'trees', len(trees(p, park)), 'KB', (HERE / 'park.glb').stat().st_size // 1024, 'bounds', [round(v) for v in park.bounds])
if __name__ == '__main__': main()
