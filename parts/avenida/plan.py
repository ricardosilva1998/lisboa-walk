# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The plan of the avenue in (s, u): one kind of surface for every spot, trees, beds, ponds, stairs. Kerbs and road edges are those of the simple city (far/cache/mesh.npz), so our edge meets it exactly.
from plan import plan; p = plan()      or: uv run -q --with numpy --with shapely --with pillow python parts/avenida/plan.py     draws shots/01-plan.jpg"""
import json, pathlib, sys
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box, unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
from map import su, xy
from north import S0 as END, S1, north
KINDS = 'asphalt sett tram rail ballast tram_up steps lane square pavement path green block quay pool stone'.split(); LOW = ('asphalt', 'sett')
Y0 = 405                                        # border with Restauradores (project y)
CUTS = [-90, 135, 402, 610, 797, END, S1]       # sections end in the cross streets; the last one is the roundabout (north.py)
KERB = .12
def far():
    """The simple city's surfaces near us, as polygons by kind."""
    m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'], m['K']; c = X.mean(1); s, u = su(c[:, 0], c[:, 1]); up = np.abs(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2]) > 1e-4
    ok = (s > -200) & (s < 1010) & (np.abs(u) < 110) & up; T = np.dstack(su(X[ok][..., 0], X[ok][..., 1])); K = K[ok]
    return {k: unary_union(shapely.buffer(shapely.polygons(T[K == i]), .004, join_style='mitre')).buffer(-.004, join_style='mitre') for i, k in enumerate(KINDS) if (K == i).any()}
def parts(g): return [p for p in shapely.get_parts(g) if p.geom_type == 'Polygon' and p.area > .02]
GAPS = [(299.5, 48.8, 303.5, 48.8)]      # (s, u, s, u): a gap between two houses with a yard 4 m lower behind it and no way on the map: a garden wall closes it
def plinths(H):
    """[s, u, s, u, top]: stone foot of the house north of the Travessa da Horta da Cera; its walls end at z 19, the stair goes down to 17."""
    out = []
    for k, top in (('w96851683', 19.12),):
        c = np.array(shapely.geometry.polygon.orient(H[k], 1).exterior.coords)
        for a, b in zip(c, c[1:]):
            g = LineString([a, b]).intersection(box(374, -54, 391, -41.8))
            if g.length > .2 and all(g.interpolate(.5, normalized=True).distance(q) > .3 for n, q in H.items() if n not in (k, 'w96851693')): out.append([*map(float, g.coords[0]), *map(float, g.coords[-1]), top])
    f = HERE / 'data/houses.json'; F = {h['id']: h for h in json.loads(f.read_text())} if f.exists() else {}      # side walls of the house rows end level with the front's own foot (rows.js), the lanes beside these go down
    for k, end in (('w96851673_0', 1), ('w96850977_0', 1), ('r1394368_0', 0), ('w96638893_0', 0), ('w96783130_1', 0), ('w98544536_0', 0)):
        if k not in F: continue
        a, b = (np.array(su(*map(float, F[k][q]))).ravel() for q in 'ab'); d = (b - a) / np.hypot(*(b - a)); q, o = (b, d) if end else (a, -d); v = np.array([-o[1], o[0]]); mid = (a + b) / 2; inside = lambda w: any(h.contains(Point(mid + w)) for h in H.values())
        g = [q - v * 11, q - v * .05] if inside(-v * 2) else [q + v * .05, q + v * 11]      # along v the free side is on its right
        out.append([*map(float, g[0]), *map(float, g[1]), round(F[k]['z'][-1 if end else 0] + .15, 2)])
    for k, t0, t1, top in (('w96638911_0', .2, 6.6, 42.56), ('w96638903_2', 3, 10.6, 43.86)):      # under the glass set back 1.4 m behind these fronts: it ends 45 cm above the ground
        if k not in F: continue
        a, b = (np.array(su(*map(float, F[k][q]))).ravel() for q in 'ab'); d = (b - a) / np.hypot(*(b - a)); n = np.array([d[1], -d[0]]); m = (a + b) / 2; inn = n if any(h.contains(Point(m + n * 2)) for h in H.values()) else -n; q0, q1 = a + d * t0 + inn * 1.55, a + d * min(t1, np.hypot(*(b - a)) - .2) + inn * 1.55
        out.append([*map(float, q0), *map(float, q1), top] if np.dot(np.array([d[1], -d[0]]), inn) < 0 else [*map(float, q1), *map(float, q0), top])
    return out
def flight(M, rects):
    """Which stairs are open to the sky, and which way they go down: rectangles, and [top s, u, bottom s, u, half width] from the map's lines of steps (those on layer -2 are inside the station)."""
    keep, out = [], []
    for r in rects:
        L = [(LineString(v['pts']).intersection(r.buffer(.2)).length, v) for v in M['lines'].values() if v['tags'].get('highway') == 'steps' and len(v['pts']) > 1]; most, v = max(L, key=lambda q: q[0])
        c = np.array(r.exterior.coords[:4])
        if most < 3.5 or v['tags'].get('layer', '0').startswith('-') or np.abs(c[:, 1]).max() > 44: continue      # beyond 44 m: a public stair between houses (Travessa da Horta da Cera), no way down to the metro
        e = [(c[i] + c[(i + 1) % 4]) / 2 for i in range(4)]; k = 0 if np.hypot(*(e[0] - e[2])) > np.hypot(*(e[1] - e[3])) else 1; a, b = e[k], e[k + 2]; p, q = np.array(v['pts'][0]), np.array(v['pts'][-1])
        if v['tags'].get('incline') != 'down': p, q = q, p                      # drawn uphill: the top is its last point
        if np.hypot(*(a - p)) + np.hypot(*(b - q)) > np.hypot(*(b - p)) + np.hypot(*(a - q)): a, b = b, a
        keep.append(r); out.append([*map(float, a), *map(float, b), float(np.hypot(*(e[1 - k] - e[3 - k])) / 2)])
    return keep, out
def plan():
    M = json.loads((HERE / 'cache/map.json').read_text()); F = far(); A = {k: Polygon(v['ring'], v['holes']).buffer(0) for k, v in M['areas'].items()}; t = {k: v['tags'] for k, v in M['areas'].items()}
    H = {k: Polygon(v['ring'], v['holes']).buffer(0) for k, v in M['houses'].items()}
    a, b = su(np.array([-400., 100]), np.array([Y0, Y0])); south = Polygon([(a[0], b[0]), (a[1], b[1]), (END, 200), (END, -200)])
    room = box(-200, -47.5, END, 53).intersection(south); blocks = [p for p in parts(F['block']) if p.bounds[1] < -60 or p.bounds[3] > 60]
    region = room.difference(unary_union(blocks)); fronts = unary_union([h for h in H.values() if h.distance(region) < 14])
    gaps = unary_union(blocks).intersection(room).intersection(region.buffer(6)).difference(fronts.buffer(.02)); region = max(parts(unary_union([region, *[g for g in parts(gaps) if g.distance(region) < .05]]).buffer(.03).buffer(-.03)), key=lambda p: p.area)
    wedge = lambda x0, x1: Polygon([su(*q) for q in ((x0 - .02, Y0 - .1), (x1, Y0 - .1), (x1, Y0), (x0 - 1.21, Y0 + 4))]).buffer(0)      # their kerbs stand 10 to 17 cm further east at the border (seam.check.mjs): ours swing over within 4 m
    road = unary_union([*[F[k] for k in LOW], *[wedge(*q) for q in ((-200.25, -200.15), (-156.57, -156.46), (-122.01, -121.84))]]).intersection(region); sett = F['sett'].intersection(region).difference(unary_union([box(-100, -60, -66, 0), box(-100, 30, -87.5, 60)])); up = region.difference(road)
    ponds = unary_union([A[k] for k in A if t[k].get('natural') == 'water']).intersection(up).difference(Polygon([su(*q) for q in ((-215, Y0 - 1), (-110, Y0 - 1), (-110, Y0 + 1.3), (-215, Y0 + 1.3))])).buffer(-.7).buffer(.7).simplify(.06); stairs = [p.minimum_rotated_rectangle for p in parts(F['steps'].intersection(up).buffer(.3).buffer(-.3)) if p.area > 4]; stairs, flights = flight(M, stairs)
    bed = lambda *w: unary_union([A[k] for k in A if t[k].get('landuse') in w and A[k].area < 2000]).intersection(up)
    beds, grass = bed('flowerbed'), bed('grass'); grass = grass.difference(beds); mem = A['w663347632']
    city = [t for t in M['trees'] if t[2]['OCUPACAO'] == 'Árvore']; C = np.array([t[:2] for t in city]); T = []
    for s, u, q in M['nodes']:                      # places from the map (its rows are even), kinds from the city's list
        if q.get('natural') == 'tree' and up.buffer(-.4).contains(Point(s, u)) and not ponds.contains(Point(s, u)) and all(p.distance(Point(s, u)) > .3 for p in stairs):
            d = np.hypot(C[:, 0] - s, C[:, 1] - u); i = d.argmin(); T.append((s, u, city[i][2]['ESPECIE_VA'] if d[i] < 6 else 'Celtis australis'))
    islands = [p for p in parts(up.buffer(-.15).buffer(.15)) if p.bounds[1] > -39 and p.bounds[3] < 42 and p.area > 900] + [q for q in parts(up.intersection(box(800, 5, 926, 34.1))) if q.area > 900]      # the last one on the east side runs into the roundabout's pavement
    first = unary_union([q for q in islands if q.bounds[0] < -60])      # the garden strips that begin in Restauradores: that square's paving goes on to the next cross street
    P = [dict(w, island=i) for i, q in enumerate(islands) for w in paths(q, T)]; keep = []
    for t in T:                                     # the city's list has some trees twice
        if all((t[0] - o[0]) ** 2 + (t[1] - o[1]) ** 2 > 2.2 for o in keep): keep.append(t)
    n = north(road); T = keep + n['trees']; region, road, up, grass = (unary_union([a, n[k]]) for a, k in ((region, 'region'), (road, 'road'), (up, 'up'), (grass, 'grass'))); M['lines'].update(n['cross'])
    for k, g in n['H'].items(): H[k] = g; M['houses'][k] = dict(tags=n['tags'][k], ring=list(g.exterior.coords), holes=[])
    return dict(M=M, F=F, H=H, region=region, road=road, sett=sett, up=up, ponds=ponds, beds=beds, grass=grass, stairs=stairs, flights=flights, memorial=mem, trees=T, paths=P, islands=islands, first=first, blocks=blocks + n['blocks'], north=n)
def paths(island, trees):
    """The two paths of an island between their tree rows, as dicts: axis u = a + b s, half (metres from axis to row), step and phase of the trees, s0, s1. Trees near a regular place move onto it.
    The row at the kerb stands 1.9 m from it (photo 11), not 1.3 as in the map: only then the dark band fits between."""
    west = island.centroid.y < 0; a, b, _ = side(island, west); sg = -1 if west else 1; I = [i for i, t in enumerate(trees) if island.buffer(.3).contains(Point(t[:2]))]; q = np.array([trees[i][:2] for i in I]); d = sg * (q[:, 1] - a - b * q[:, 0]); out = []
    for near, wide in (((.6, 3), (6.5, 9)), ((15.5, 20), (21.5, 26.5))):
        A, B = ((d > lo) & (d < hi) for lo, hi in (near, wide))
        if min(A.sum(), B.sum()) < 5: continue
        o0, o1 = 1.9 if near[0] < 1 else np.median(d[A]), np.median(d[B]); s = q[A | B, 0]; P = np.arange(5.5, 7.6, .005); w = np.abs(np.exp(2j * np.pi * s[:, None] / P).sum(0)); k = P[w.argmax()]; ph = np.angle(np.exp(2j * np.pi * s / k).sum()) / 2 / np.pi * k % k; moved = 0
        for m, o in ((A, o0), (B, o1)):
            for i in np.flatnonzero(m):
                n = ph + round((q[i, 0] - ph) / k) * k; u = a + b * n + sg * o; ok = np.hypot(n - q[i, 0], u - q[i, 1]) < 1.3; moved += ok; n = n if ok else q[i, 0]; trees[I[i]] = (float(n), float(a + b * n + sg * o), trees[I[i]][2])
        out.append(dict(a=float(a + sg * (o0 + o1) / 2), b=b, half=float(o1 - o0) / 2, step=float(k), phase=float(ph), s0=float(s.min() - k / 2), s1=float(s.max() + k / 2), sg=sg, moved=int(moved), of=int((A | B).sum())))
    return out
def side(p, west):
    """The straight kerb of an island towards the middle roadway: u = a + b s."""
    s0, _, s1, _ = p.bounds; S = np.linspace(s0 + 22, s1 - 22, 40); U = []
    for s in S: c = p.intersection(LineString([(s, -60), (s, 60)])); U.append(c.bounds[3] if west else c.bounds[1])
    b, a = np.polyfit(S, U, 1); return float(a), float(b), float(np.abs(np.array(U) - a - b * S).max())
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    p = plan(); k = 6; S0 = -100; n = 3; L = (S1 - S0) / n; im = Image.new('RGB', (int(L * k), n * 108 * k), (250, 248, 240)); d = ImageDraw.Draw(im)
    def draw(g, col):
        for q in parts(g):
            for i in range(n):
                f = lambda r: [((s - S0 - i * L) * k, (54 - 2.5 + u + i * 108) * k) for s, u in r]
                if q.bounds[2] > S0 + i * L and q.bounds[0] < S0 + (i + 1) * L:
                    lay = Image.new('L', im.size); e = ImageDraw.Draw(lay); e.polygon(f(q.exterior.coords), fill=255); [e.polygon(f(h.coords), fill=0) for h in q.interiors]; e.rectangle([0, 0, im.size[0], i * 108 * k], fill=0); e.rectangle([0, (i + 1) * 108 * k, *im.size], fill=0); im.paste(col, mask=lay)
    draw(p['region'], (225, 215, 195)); draw(p['road'], (110, 110, 116)); draw(p['sett'], (140, 135, 128)); draw(unary_union(p['islands']), (245, 240, 228)); draw(p['beds'], (150, 190, 110)); draw(p['grass'], (110, 170, 80)); draw(p['ponds'], (70, 130, 190)); draw(unary_union(p['stairs']), (230, 120, 40)); draw(p['memorial'], (170, 160, 150))
    for h, g in p['H'].items():
        if g.distance(p['region']) < 8 and g.area > 40: draw(g, (196, 150, 130)); draw(g.boundary.buffer(.15), (90, 50, 40))
    for s, u, w in p['trees']:
        i = int((s - S0) // L); x, y, r = (s - S0 - i * L) * k, (51.5 + u + i * 108) * k, 6; d.ellipse([x - r, y - r, x + r, y + r], fill=(40, 110, 40) if 'Plat' in w else (90, 60, 160) if 'Celt' in w else (220, 60, 40))
    im.save(HERE / 'shots/01-plan.jpg', quality=88); print(im.size, 'trees', len(p['trees']), 'region m2', round(p['region'].area), 'road', round(p['road'].area))
    for q in sorted(p['islands'], key=lambda q: (q.centroid.y > 0, q.bounds[0])): w = q.centroid.y < 0; print([round(v, 1) for v in q.bounds], round(q.area), 'kerb', [round(v, 4) for v in side(q, w)])
    for w in p['paths']: print({k: round(v, 3) for k, v in w.items()})
