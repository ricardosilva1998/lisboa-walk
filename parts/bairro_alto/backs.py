# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Houses inside the blocks: our border hides the simple ones, but they have no front on a street, so parts/chiado/rows.js does not build them. Plain walls and a hipped tile roof -> cache/backs.npz for build.py. After ground.py outline.
uv run -q --with numpy --with "shapely>=2.1" --with pillow python parts/bairro_alto/backs.py"""
import json, math, pathlib
import numpy as np, shapely
from shapely.geometry import Point, Polygon
from houses import LOST
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; load = lambda p: json.loads((ROOT / p).read_text())
def body(P, z0, eave, T, K):
    """Triangles of walls and roof over a footprint."""
    P = shapely.set_precision(P.simplify(.15), .01); P = max(getattr(P, 'geoms', [P]), key=lambda g: g.area); P = shapely.geometry.polygon.orient(Polygon(P.exterior)); ring = list(P.exterior.coords)
    for (ax, ay), (bx, by) in zip(ring, ring[1:]): a, b, c, d = (ax, ay, z0), (bx, by, z0), (bx, by, eave), (ax, ay, eave); T += [(a, b, c), (a, c, d)]; K += ['back'] * 2
    wide = max((w for w in (3, 2, 1.2, .6) if P.buffer(-w).area > 1), default=0); top = P.buffer(-wide, join_style='mitre') if wide else Polygon(); rise = wide * .42
    for g in ([P.difference(top)] if wide else [P]) + ([top] if wide else []):
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            t = shapely.geometry.polygon.orient(t); T.append(tuple((x, y, eave + (rise if wide and top.distance(Point(x, y)) < .005 else 0)) for x, y in t.exterior.coords[:3])); K.append('roof')
def sides(P, walls, others, z0, eave, T, K):
    """The sides of a house on a street that look into a yard and have no front: without them one looks into the house from there. 15 cm inside the outline, behind the side walls that rows.js builds. Returns metres."""
    total = 0
    for part in getattr(P, 'geoms', [P]):
        part = shapely.geometry.polygon.orient(part)
        for ring in (part.exterior, *part.interiors):
            for (ax, ay), (bx, by) in zip(ring.coords, ring.coords[1:]):
                L = math.hypot(bx - ax, by - ay); n = max(1, math.ceil(L / .5))
                if L < .05: continue
                dx, dy = (bx - ax) / L, (by - ay) / L; t = (np.arange(n) + .5) * L / n; x, y = ax + dx * t, ay + dy * t
                bare = ~shapely.contains_xy(others, x + dy * .3, y - dx * .3) & ~shapely.contains_xy(walls, x, y); i = 0
                while i < n:
                    if not bare[i]: i += 1; continue
                    j = i
                    while j < n and bare[j]: j += 1
                    u, v = i * L / n, j * L / n; i = j
                    if v - u < .3: continue
                    a, b, c, d = ((ax + dx * q - dy * .15, ay + dy * q + dx * .15, z) for q, z in ((u, z0), (v, z0), (v, eave), (u, eave))); T += [(a, b, c), (a, c, d)]; K += ['back'] * 2; total += v - u
    return total
def passage(F, T, K):
    """Rua da Rosa under the house (1103): side walls, flat ceiling, a round arch at both ends."""
    if not F: return
    def face(p, look):      # a flat polygon that looks towards `look`
        p = [np.array(q, float) for q in p]; n = np.cross(p[1] - p[0], p[2] - p[0]); p = p if n @ np.array(look, float) > 0 else p[::-1]
        for i in range(2, len(p)): T.append((p[0], p[i - 1], p[i])); K.append('arch')
    ends = []
    for f in F.values():
        u = np.subtract(f['b'], f['a']); u = u / np.linalg.norm(u); out = np.array([u[1], -u[0]]); y0, y1, top = f['open']; r = (y1 - y0) / 2; at = lambda y, x, z: (*(np.array(f['a']) + u * y + out * x), z); ends.append((at(y0, 0, 0)[:2], at(y1, 0, 0)[:2], min(f['z']) - .3, top))
        ring = [((y0 + y1) / 2 - r * math.cos(t), top - .3 - r + r * math.sin(t)) for t in np.linspace(0, math.pi, 17)]
        for x, look in ((.05, out), (-.6, -out)):
            for (a, z), (b, w) in zip(ring, ring[1:]): face([at(a, x, z), at(b, x, w), at(b, x, top), at(a, x, top)], (*look, 0))
        for (a, z), (b, w) in zip(ring, ring[1:]): face([at(a, .05, z), at(b, .05, w), at(b, -.6, w), at(a, -.6, z)], (*(u * ((y0 + y1) / 2 - (a + b) / 2)), top - .3 - r - (z + w) / 2))
    (a, b, z0, top), (c, d, z1, _) = ends; mid = (np.array(a) + b + c + d) / 4      # b meets c: both fronts are read from their own street
    for p, q in ((a, d), (b, c)): m = (np.array(p) + q) / 2; face([(*p, z0), (*q, z1), (*q, top), (*p, top)], (*(mid - m), 0))
    face([(*a, top), (*b, top), (*c, top), (*d, top)], (0, 0, -1))
def main():
    H = load('far/data/houses.json')['houses']; O = load('parts/bairro_alto/data/osm.json'); F = {f"w{w['id']}": Polygon(w['p']).buffer(0) for w in O['ways'] if 'building' in w['tags'] and len(w['p']) > 3} | {str(a['id']): Polygon(a['p'][0]).buffer(0) for a in O['areas'] if 'building' in a['tags']} | {'w' + k: Polygon(p) for k, p in LOST.items()}
    place = load('parts/bairro_alto/place.json'); area = shapely.union_all([Polygon(place['outline']), *map(Polygon, place['hide'])]); mine = {f['id'].split('_')[0] for f in load('parts/bairro_alto/data/houses.json')}
    others = [Point((f['a'][0] + f['b'][0]) / 2, (f['a'][1] + f['b'][1]) / 2) for p in ROOT.glob('parts/*/data/houses.json') if p.parents[1] != HERE for L in [json.loads(p.read_text())] if isinstance(L, list) for f in L if isinstance(f, dict) and 'a' in f and 'b' in f]
    T, K, done, none, own = [], [], [], [], []      # own: a number a house, for its colour (build.py)
    for k, (x, y, lo, hi, *_) in H.items():
        if k.lstrip('w') in mine or hi - lo < 2.5 or not area.contains(Point(x, y)): continue
        P = F.get(k)
        if P is None: none.append(k); continue
        if any(P.distance(q) < 1.5 for q in others): continue      # a neighbour builds it
        body(P, lo - 1.5, hi - .8, T, K); done.append(k); own += [len(done)] * (len(T) - len(own))
    by, metres, C = {}, 0, []
    for f in load('parts/bairro_alto/data/houses.json'): by.setdefault(f['id'].split('_')[0], []).append(f)
    names = list(F); tree = shapely.STRtree([F[k] for k in names]); high = {k: min(f['top'] for f in by[k.lstrip('w')]) if k.lstrip('w') in by else H[k][3] if k in H else 0 for k in names}
    for k, fs in by.items():
        P = F.get(k if k[0] == 'r' else 'w' + k)
        if P is None or any(f.get('open') for f in fs): none.append(k); continue      # the arch house has its passage
        if any(P.distance(q) < 1 for q in others): continue      # a neighbour's house of which we only have the recess on our street: it closes the rest
        walls = shapely.union_all([shapely.LineString([f['a'], f['b']]) for f in fs]).buffer(.3); shapely.prepare(walls); top = min(f['top'] for f in fs) - .3; solid = shapely.union_all([F[names[i]].buffer(-.02) for i in tree.query(P.buffer(1)) if high[names[i]] > top - .8 or F[names[i]] is P]); shapely.prepare(solid)      # a lower neighbour hides nothing above its roof
        metres += sides(P, walls, solid, min(min(f['z']) for f in fs) - 1.5, top, T, K); own += [round(P.centroid.x) % 97] * (len(T) - len(own))
        q = P.buffer(-.8, join_style='mitre').simplify(.3)      # a dark core, never drawn: it only throws the shadow (near.js). Without it the low sun shone in at the back windows and out at the front, bright crosses on Calçada do Combro
        for g in getattr(q, 'geoms', [q]):
            if g.is_empty or g.area < 4: continue
            z0 = min(min(f['z']) for f in fs) - 1; r = list(Polygon(g.exterior).exterior.coords)
            for (ax, ay), (bx, by_) in zip(r, r[1:]): a, b, c, d = (ax, ay, z0), (bx, by_, z0), (bx, by_, top - .2), (ax, ay, top - .2); C += [(a, b, c), (a, c, d)]
            C += [tuple((x, y, top - .2) for x, y in t.exterior.coords[:3]) for t in shapely.constrained_delaunay_triangles(Polygon(g.exterior)).geoms]
    np.savez_compressed(HERE / 'cache/core.npz', T=np.array(C, float)); print('cores:', len(C), 'triangles')
    print('sides without a front closed:', round(metres), 'm')
    passage({f['id']: f for f in load('parts/bairro_alto/data/houses.json') if f.get('open')}, T, K); own = np.array(own + [0] * (len(T) - len(own)))
    T, K = np.array(T, float), np.array(K); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); T, K, n, own = T[a > 1e-6], K[a > 1e-6], n[a > 1e-6], own[a > 1e-6]
    assert (n[K == 'roof'][:, 2] > 0).all(), 'a roof looks down'; assert (abs(n[K == 'back'][:, 2]) < 1e-6).all(), 'a wall leans'
    names = np.array(['back', 'roof', 'arch']); np.savez_compressed(HERE / 'cache/backs.npz', V=T.reshape(-1, 3), F=np.arange(len(T) * 3).reshape(-1, 3), M=np.array([names.tolist().index(k) for k in K]), H=own, mats=names); print(len(done), 'houses,', len(T), 'triangles; no outline known:', none, '\n', done)
if __name__ == '__main__': main()
