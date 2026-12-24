# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Border and ground of this part, taken triangle by triangle out of the simple city (its ground fits the laser within 20 cm here), so no edge can step or gape.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/alecrim/place.py      -> cache/ground.npz (T triangles, K kinds, rails), place.json"""
import json, math, pathlib, sys
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, nearest_points
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / 'parts/cais_do_sodre'), str(ROOT / 'far')]
import tiles
from osm import load
KINDS = tiles.INDEX['kinds']
# Houses with a front on our streets. The first line stands on ground of cais_do_sodre, which keeps them as simple houses; the simple ones go by "hide".
ON_CAIS = 'w96322633 w96322584 w96897248 w96897255 w708571910 w96356477 w96356482 w96356476 w96358474 w96358456 w96358444'.split()
ALECRIM = 'w96322583 w96322599 w96322642 w96322591 w96322587 w96322622 w96321720 w708582971 w96897243 w96897259 w96897269 w96897239 w96897264 w96897260 w96897268 w96897245 w96322588 w569644955 w96322621 w96322613 w96322624 r19382183 w96322610 w96322577'.split()
FLORES = 'w96322586 w96592765 w96592792 w96592819 w96592860 w96592807 w96592855 w96592805 w96592825 w96592853 w96592799 w96592774 w96322607 w96322639 w96322581 w96592876'.split()
PAULO = 'w96356480 w96356490 w96356485 w96356481 w96356491 w96356486 w96356475 w243451563 w243451484 w243451452 w243451547 w243451392 w243451543 w243451468 w243451397 w243451513 w95417232 w95417212 w96358481 r1394832 w95417328 w96358438 w96358468 w96358464 w96358454 w96358493 w96358458'.split()
MINE = ON_CAIS + ALECRIM + FLORES + PAULO
STREETS = Polygon([(-808,-341.5),(-803,-346),(-790,-349),(-768,-364),(-764,-361),(-700,-408),(-660,-440),(-618,-478),(-596,-497),(-584,-498),(-596,-484),(-584,-476),(-563,-484),(-552,-466),(-534,-432),(-546,-427),(-543,-419),(-530,-424),(-505,-350),(-520,-343),(-518,-336),(-498,-342),(-484,-298),(-470,-268),(-440,-268),
    (-428,-300),(-446,-352),(-470,-395),(-500,-470),(-526,-534),(-540,-534),(-548,-524),(-575,-502),(-594,-526),(-612,-512),(-650,-526),(-704,-507),(-720,-492),(-694,-472),(-712,-458),(-745,-438),(-752,-448),(-764,-438),(-748,-412),(-762,-398),(-792,-386),(-806,-362),(-811,-358)])
FRONT = LineString([(-808.0, -342.86), (-802.1, -346.6), (-791.7, -353.2), (-786.28, -356.62)])      # houses at the foot of the Bica lift, drawn on 7 m to the west
def low(v):
    """The simple city's footway climbs 1 to 3 m at the wall of the lift station. Laser: level, -6.16 to -6.26. Up to the corner it keeps the simple city's level, where the steps of Calçada da Bica Pequena begin; from there a straight ramp of 1.6 m."""
    d, s = FRONT.distance(Point(v[:2])), FRONT.project(Point(v[:2])); t = min(1, max(0, (s - 6.6) / 1.6)) * min(1, max(0, (4.5 - d) / 1.5)); return min(v[2], v[2] + t * (-6.15 - v[2]))
def bend(T, K, split, zone, move, step=.75):
    """New heights move([x, y, z]) inside a zone: its triangles are first cut into squares, so the slope has corners to bend at."""
    hit = shapely.intersects(shapely.polygons(T[:, :, :2]), zone); flat = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-3; side = hit & ~flat; hit &= flat
    A, B = split(T[hit], K[hit], zone); done = [(A, B)]; x0, y0, x1, y1 = zone.bounds
    for x in np.arange(x0, x1, step):
        for y in np.arange(y0, y1, step):
            c = box(x, y, x + step, y + step).intersection(zone)
            if c.area > 1e-4: a, b = split(T[hit], K[hit], box(x0 - 99, y0 - 99, x1 + 99, y1 + 99).difference(c)); done.append((np.array([[(p[0], p[1], move(p)) for p in t] for t in a]).reshape(-1, 3, 3), b))
    v = np.array([[(p[0], p[1], move(p) if zone.contains(Point(p[:2])) else p[2]) for p in t] for t in T[side]]).reshape(-1, 3, 3); rest = ~hit & ~side
    return np.concatenate([T[rest], v, *[a for a, _ in done]]), np.concatenate([K[rest], K[side], *[b for _, b in done]])
def station(T, K, split):
    zone = FRONT.buffer(4.5); k = K.copy(); k[(k == KINDS.index('block')) & shapely.contains_xy(zone, *T[:, :, :2].mean(1).T)] = KINDS.index('pavement')
    p, q = np.array(FRONT.interpolate(0).coords[0]), np.array(FRONT.interpolate(12).coords[0]); u = (q - p) / 12; n = np.array([u[1], -u[0]])
    for a, b in ((6.6, 8.2), (8.2, 40)): T, k = bend(T, k, split, zone.intersection(Polygon([p + u * a + n * 9, p + u * b + n * 9, p + u * b - n * 9, p + u * a - n * 9])), low)      # cut along the ramp's two edges
    return T, k
def square(T, K, split):
    """The simple city's ground swells 0.8 m up under the fountain. The square is an even slope (plane through its ground 11 to 17 m out)."""
    level = lambda p: -6.631 + .0060 * (p[0] + 656.1) + .0087 * (p[1] + 493.); far = lambda p: math.hypot(p[0] + 656.1, p[1] + 493.); return bend(T, K, split, Point(-656.1, -493.).buffer(14, 24), lambda p: min(p[2], level(p) + max(0, far(p) - 9.5) * .06), 1.)
def church_road(T, K, split):
    """Before the church the paving ends 10.0 m behind the star's middle; then setts, and slabs over the last 2.9 m (photo 627 flattened, see star.py; the map's footway lies 1.8 m from the front)."""
    import star; q = K == KINDS.index('square'); t, k = T[q], K[q]
    for lo, hi, kind in ((10.0, 22.7, 'sett'), (22.7, 27., 'quay')): t, k = split(t, k, star.to_map(box(-17, lo, 16, hi)), KINDS.index(kind))
    return np.concatenate([T[~q], t]), np.concatenate([K[~q], k])
def level(x, y, z):
    """Before house 35 road and pavement are two even surfaces (fitted to cache/set2200, 1 and 4 cm off at most): each point settles on the nearer one, fading over a metre at the rim."""
    road = -.01318 * x + .00715 * y - 14.18321; walk = min(-6.15, -.00834 * x + .02392 * y - 4.19777); w = min(1, max(0, min(x + 795.2, -783 - x, y + 366.2, -353 - y))); return z + w * (min(road, walk, key=lambda v: abs(v - z)) - z)
def seams(T, K, split, far=2., name='seam', power=2, settle=lambda x, y, z: z, least=.04, also=Polygon()):
    """Meet the neighbours' own levels, data/seam.json from seam.py: [x, y, their z minus the simple city's]. Our side runs up or down to them over 2 m.
    data/even.json in the same form, a point every 25 cm and a row along the wall: the city far-2200 has a pit of 40 cm between the wall and the road before house 35 at Bica's station; back to the level it had before (cache/set2200). power 6: with 2 the many far points pull a deep spot up only half."""      # shortcut: only right for far-2200, measure again for the next city
    f = HERE / f'data/{name}.json'; S = np.array(json.loads(f.read_text()) if f.exists() else []).reshape(-1, 3)
    def move(p):
        d = np.hypot(S[:, 0] - p[0], S[:, 1] - p[1]); w = 1 / (d + .05) ** power; t = max(0, 1 - max(0, d.min() - .15) / (far - .15)); return settle(p[0], p[1], p[2] + t * t * (3 - 2 * t) * float((w * S[:, 2]).sum() / w.sum()))
    bad = S[np.abs(S[:, 2]) > least]                                # move() counts every point: one left out here that lies near the rim opens a slit there, so data/even.json takes them all
    for zone in shapely.get_parts(unary_union([Point(p[:2]).buffer(far) for p in bad] + [also])) if len(bad) else []: T, K = bend(T, K, split, zone, move, .5)
    return T, K
LEFT = unary_union([box(-590, -532, -540, -500), Polygon([(-572, -486), (-560, -489), (-534, -441), (-545, -432)]), Polygon([(-803.35, -344.7), (-803.35, -346.6), (-801.5, -346.6), (-801, -343.6), (-802.9, -344.0)])])                                # Largo dos Stephens, the steps up to Rua do Alecrim and two strips on the hill; the western footway of Rua das Flores: nobody's until 23 December; the foot of Calçada da Bica Pequena, where Bica's `hide` strip along the station took the city's ground away and nobody had floor (23 December)
def main():
    A = load(); H = A[-1]; near = {k: Polygon(json.loads((ROOT / f'parts/{k}/place.json').read_text())['outline']) for k in ('cais_do_sodre', 'chiado', 'bica')}; near = {k: g.buffer(0).buffer(.2, join_style='mitre').buffer(-.2, join_style='mitre') for k, g in near.items()}; theirs = unary_union(list(near.values()))
    houses = {k: H[k][1] for k in MINE}; shapely.prepare(theirs); X, K, M, _ = tiles.read(STREETS.buffer(120).bounds); assert not [k for k in MINE if k not in M], [k for k in MINE if k not in M]
    n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2]; m = X[:, :, :2].mean(1); flat = np.abs(n) > 2e-3; inn = lambda g: shapely.contains_xy(g, *m.T)
    body = unary_union(list(houses.values())); pick = flat & ~inn(theirs) & (inn(STREETS) & (K != KINDS.index('block')) | inn(body.buffer(.3)) | inn(LEFT) | inn(FRONT.buffer(3.5).intersection(box(-802, -365, -780, -340))))
    P = shapely.polygons(X[:, :, :2]); R = unary_union(P[pick]).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre'); R = unary_union([Polygon(g.exterior) for g in getattr(R, 'geoms', [R])])
    parts = sorted(getattr(R, 'geoms', [R]), key=lambda g: -g.area); print('pieces', [(round(g.area), round(g.centroid.x), round(g.centroid.y)) for g in parts][:9]); R = unary_union([g for g in parts if g.area > 60]); R = R.difference(theirs.buffer(.01))
    while R.geom_type != 'Polygon':                                  # one line per place: a slit of 6 cm joins the pieces through the houses between them
        a, *b = sorted(R.geoms, key=lambda g: -g.area); p, q = min((nearest_points(a, g) for g in b), key=lambda v: v[0].distance(v[1])); print('joined over', round(p.distance(q), 2), 'm at', round(p.x), round(p.y)); R = unary_union([R, LineString([p, q]).buffer(.03, cap_style='square')])
    R = Polygon(R.exterior); shapely.prepare(R); hid = flat & inn(R); lift = near['bica']; over = flat & ~hid & inn(lift) & (shapely.area(shapely.intersection(P, R)) > .005); T, k = [X[hid | over]], [K[hid | over]]      # over: the border with the lift runs across triangles of the simple city
    edge = R.buffer(.03); up = ~flat & shapely.contains_xy(edge, *m.T); T.append(X[up]); k.append(K[up]); T, k = np.concatenate(T).astype(float), np.concatenate(k).astype(np.int16)
    out = unary_union(P[hid | over]).difference(lift); hole, twice = out.difference(R).area, R.difference(out).area; print('hidden outside the line', round(hole, 1), 'm2; line without hidden ground', round(twice, 1), 'm2', [(round(g.area, 1), round(g.centroid.x), round(g.centroid.y)) for g in shapely.get_parts(out.difference(R)) if g.area > .5])
    from plan import split
    way = [(A[4][w], t.get('surface')) for w, t in A[3].items() if w in A[4] and t.get('highway') in ('residential', 'service', 'tertiary', 'secondary', 'unclassified', 'pedestrian') and 'surface' in t and A[4][w].intersects(R)]; at = shapely.STRtree([g for g, _ in way])      # the map says which streets are cobbled over their whole width; the simple city leaves an asphalt strip at one side
    tar = np.flatnonzero(k == KINDS.index('asphalt')); near_ = at.nearest(shapely.points(T[tar][:, :, :2].mean(1))); sett = np.array([way[i][1] == 'sett' for i in near_]); print('asphalt laid as cobbles', round(shapely.area(shapely.polygons(T[tar[sett]][:, :, :2])).sum()), 'of', round(shapely.area(shapely.polygons(T[tar][:, :, :2])).sum()), 'm2'); k[tar[sett]] = KINDS.index('sett')
    T, k = church_road(*split(T, k, lift), split); T, k = station(T, k, split); T, k = seams(T, k, split, name='even', power=6, settle=level, least=-1, also=box(-795.2, -366.2, -783, -353)); T, k = square(T, k, split); T, k = seams(T, k, split) if '--raw' not in sys.argv else (T, k)
    T, k = split(T, k, body.buffer(-.02))                              # no ground under our houses: it would show in the shop windows
    c = T[:, :, :2].mean(1); f = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 2e-3; kept = f | ~shapely.contains_xy(body.buffer(-.05), *c.T); T, k = T[kept], k[kept]
    d = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] < -1e-6; T[d] = T[d][:, ::-1]
    q = shapely.contains_xy(theirs, *T[:, :, :2].mean(1).T); T[q, :, 2] -= .02; print('under a neighbour, 2 cm lower:', int(q.sum()), 'triangles')      # only fills while they are not loaded
    # middle line of each track with its height
    tops = np.flatnonzero(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] > 1e-3); tree = shapely.STRtree(shapely.polygons(T[tops][:, :, :2]))
    def z(p):
        r = [np.linalg.solve(np.c_[T[i][:, :2], np.ones(3)], T[i][:, 2]) @ [*p, 1] for i in tops[tree.query(Point(p), predicate='dwithin', distance=.05)]]; return max(r) if r else np.nan
    rails, live = [], []                                             # the closed line up Rua do Alecrim still lies in the street (photos geo-098, cais-do-sodre-389); no contact wire over it
    for w, g in A[4].items():
        t = A[3].get(w, {}); old = t.get('disused:railway') == 'tram'
        if t.get('railway') != 'tram' and not old: continue
        for h in shapely.get_parts(g.intersection(R)):
            if h.geom_type != 'LineString' or h.length < 2: continue
            p = np.array([h.interpolate(s).coords[0] for s in np.linspace(0, h.length, max(2, round(h.length / .75) + 1))]); q = np.c_[p, [z(a) for a in p]]; q = q[np.isfinite(q[:, 2])]; len(q) > 1 and (rails.append(q), live.append(not old))
    # simple houses with their middle in our line that we do not build stay: a notch round each middle
    line = R; stay = [k_ for k_, v in M.items() for p in v if k_ not in MINE and R.contains(Point(p))]
    for k_ in dict.fromkeys(stay):
        for p in M[k_]:
            if R.contains(Point(p)): h = Point(p).buffer(.15, cap_style='square'); line = line.difference(h); a, b = nearest_points(line.exterior, h); line = line.difference(LineString([a, b]).buffer(.002, cap_style='square'))
    line = max(getattr(line, 'geoms', [line]), key=lambda g: g.area); print('simple houses that stay', dict.fromkeys(stay).keys())
    q = [[round(x, 3), round(y, 3)] for x, y in line.exterior.simplify(.004).coords[:-1]]; L = Polygon(q); assert L.is_valid
    hide = [[[round(x + a, 2), round(y + b, 2)] for a, b in ((-.15, -.15), (.15, -.15), (.15, .15), (-.15, .15))] for k_ in MINE for x, y in M[k_] if not L.contains(Point(x, y))]
    miss = sum(bool(a) != bool(b) for a, b in zip(shapely.contains_xy(L, *m[flat].T), hid[flat])); print('triangles the written line judges otherwise', miss); assert miss < 5 and hole < 45
    (HERE / 'place.json').write_text(json.dumps(dict(name='Rua do Alecrim e São Paulo', add='addAlecrim', outline=q, hide=hide, noCars=[], files=['alecrim/far', 'eca/far', 'alecrim/floor', 'cais_do_sodre/trees_far', 'alecrim/part', 'alecrim/square', 'cais_do_sodre/trees_near', 'eca/part']), ensure_ascii=False))
    np.savez_compressed(HERE / 'cache/ground.npz', T=T, K=k, rails=np.concatenate(rails), cuts=np.cumsum([len(r) for r in rails]), live=live)
    print('ground', len(T), 'triangles', round(R.area), 'm2,', len(q), 'corners,', len(hide), 'houses by hide,', len(rails), 'tracks', {KINDS[i]: int((k == i).sum()) for i in np.unique(k)})
if __name__ == '__main__': main()
