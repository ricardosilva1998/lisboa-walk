# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""data/things.json 'gaps': the simple city hides ground triangles by their middle; those with the middle inside the park (data/park.json) that reach out over its line leave holes in the streets round it. Here are the pieces outside, at the city's own height, [x, y, z] * 3 and lawn or not: near.js draws and carries them with the park. After place.py: python gaps.py <tiles> <index.json>"""
import sys, json, pathlib
HERE = pathlib.Path(__file__).parent; s = (HERE / 'cache/edgecity.py').read_text(); s = s[:s.index('ring=reg.exterior')]; a = 'x0,y0=rx.min(0)-5; x1,y1=rx.max(0)+5'; assert a in s
exec(s.replace(a, "rx=np.vstack([rx,np.array(json.loads((HERE/'data/park.json').read_text()))]); " + a))
def put(f, t): n = f.with_suffix('.new'); n.write_text(t); n.replace(f)      # whole or not at all: others read these files meanwhile
pl = json.loads((HERE / 'place.json').read_text()); pk = shapely.Polygon(pl['hide'][-1]).buffer(0); ours = shapely.Polygon(pl['outline']).buffer(0); Q = mesh(HERE / 'park.glb')[..., [0, 2, 1]] * [1, -1, 1]; TQ = shapely.polygons(Q[:, :, :2]); band = pk.exterior.buffer(.6)
lawn = shapely.unary_union(shapely.buffer(TQ[(shapely.area(TQ) > 1e-6) & shapely.intersects(TQ, band)], .002)).buffer(-.03); cover = shapely.unary_union([pk.difference(band), lawn, ours.buffer(-.02)]);      # lawn: what park.glb really covers; it ends up to 19 cm short of the zone, whose line is simplified
P = shapely.polygons(X[:, :, :2]); shapely.prepare(pk); out = []
for i in np.where(shapely.contains(pk, shapely.points(X[:, :, :2].mean(1))) & shapely.intersects(P, band.union(pk.exterior).buffer(0)))[0]:
    if K[KD[i]] in ('stone', 'pool'): continue
    a, b, c = X[i]; M = np.linalg.inv(np.array([[*a[:2], 1], [*b[:2], 1], [*c[:2], 1]])) @ np.array([a[2], b[2], c[2]])
    for g in shapely.get_parts(P[i].difference(cover)):
        if g.geom_type != 'Polygon' or g.area < .004: continue
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
            q = np.array(shapely.geometry.polygon.orient(t, 1).exterior.coords)[:3]; out.append([*[round(float(v), 3) for x, y in q for v in (x, y, M @ (x, y, 1))], int(K[KD[i]] == 'green')])
import place; ways = [shapely.Polygon([np.ravel(xy(*q)) for q in place.gate(f).exterior.coords[:-1]]).buffer(.2, join_style='mitre') for f in json.loads((HERE / 'data/houses.json').read_text()) if f.get('gate')]; hid = shapely.unary_union([shapely.Polygon(r).buffer(0) for r in pl['hide'][:-1]]); shapely.prepare(hid)      # ways through our houses: the city's ground under them
late = len(sys.argv) > 4      # a city that cuts its ground along our zones (from far-2350): shapes from the older one, heights in the yard from it
yf = HERE / 'data/yard.json'; yard = shapely.unary_union([shapely.Polygon([(q[0], q[1]), (q[3], q[4]), (q[6], q[7])]).buffer(.01) for q in json.loads(yf.read_text())]) if yf.exists() and not late else shapely.Polygon(); shapely.prepare(yard)
was = len(out); rows = [shapely.Polygon([f['a'], f['b'], *[[q[0] + n[0], q[1] + n[1]] for q in (f['b'], f['a'])]]) for f in json.loads((HERE / 'data/houses.json').read_text()) for d in [np.subtract(f['b'], f['a'])] for n in [np.array([d[1], -d[0]]) / np.hypot(*d) * 11 * (1 if shapely.Polygon(pl['outline']).buffer(0).contains(shapely.Point(np.add(f['a'], f['b']) / 2 - np.array([d[1], -d[0]]) / np.hypot(*d) * 3)) else -1)]]      # rows are 11 m deep, away from the avenue
mids = shapely.points(X[:, :, :2].mean(1)); street = np.isin(np.array(K)[KD], ['pavement', 'asphalt', 'sett', 'lane', 'square', 'path']); stays = shapely.STRtree(P[street & ~shapely.contains(hid, mids) & ~shapely.contains(pk, mids)])      # only beside a street that stays: a pocket behind a house, which nobody reaches, would be opened
solid = shapely.unary_union([*rows, cover, *[shapely.Polygon(b['ring']).buffer(0) for b in json.loads((HERE / 'data/bodies.json').read_text())]])
bare = shapely.unary_union(shapely.buffer(P[street & shapely.intersects(P, hid)], .001)).difference(solid); keep = []      # the city cuts its ground along our zones (from far-2310): a zone must not take a street where nothing of ours stands
for r in pl['hide'][:-1]:
    z = shapely.Polygon(r).buffer(0); t = z.difference(bare).buffer(-.03, join_style='mitre').buffer(.03, join_style='mitre') if z.intersection(bare).area > .05 else z
    if t is z or t.equals(z): keep.append(r); continue
    parts = [shapely.Polygon(g.exterior) for g in shapely.get_parts(t) if g.area > .3]; print('zone at', [round(v) for v in z.centroid.coords[0]], 'm2', round(z.area, 1), 'to', [round(g.area, 1) for g in parts]); keep += [[[round(float(v), 3) for v in q] for q in g.simplify(.01).exterior.coords[:-1]] for g in parts]
pl['hide'][:-1] = keep; hid = shapely.unary_union([shapely.Polygon(r).buffer(0) for r in keep]); shapely.prepare(hid); stays = shapely.STRtree(P[street & ~shapely.contains(hid, mids) & ~shapely.contains(pk, mids)])
for i in np.where(shapely.contains(hid, shapely.points(X[:, :, :2].mean(1))) & ~shapely.contains(hid, P))[0]:      # a house zone takes such a triangle whole too: what reaches out of it into the street
    inner = K[KD[i]] == 'block' and P[i].intersects(yard)      # the paved yard behind the passage: its floor to walk on
    if not inner and K[KD[i]] not in ('pavement', 'asphalt', 'sett', 'lane', 'square'): continue      # not the ground of yards: 800 triangles nobody sees
    a, b, c = X[i]; M = np.linalg.inv(np.array([[*a[:2], 1], [*b[:2], 1], [*c[:2], 1]])) @ np.array([a[2], b[2], c[2]])
    for g in shapely.get_parts(P[i].difference(solid).intersection(yard) if inner else P[i].difference(solid)):
        if g.geom_type != 'Polygon' or g.area < .05 or not inner and not len(stays.query(g, 'dwithin', distance=.02)): continue
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)): q = np.array(shapely.geometry.polygon.orient(t, 1).exterior.coords)[:3]; out.append([*[round(float(v), 3) for x, y in q for v in (x, y, M @ (x, y, 1))], 2])
print('from house zones', len(out) - was, [[round(v) for v in q[:2]] for q in out[was:]][:40])
for i in np.where(shapely.contains(hid, shapely.points(X[:, :, :2].mean(1))))[0]:
    for way in ways:
        a, b, c = X[i]; M = np.linalg.inv(np.array([[*a[:2], 1], [*b[:2], 1], [*c[:2], 1]])) @ np.array([a[2], b[2], c[2]])
        for g in shapely.get_parts(P[i].intersection(way).difference(cover)):
            if g.geom_type != 'Polygon' or g.area < .004: continue
            for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)): q = np.array(shapely.geometry.polygon.orient(t, 1).exterior.coords)[:3]; out.append([*[round(float(v), 3) for x, y in q for v in (x, y, M @ (x, y, 1))], 2])
if late:
    import yard as other; other.ROOM = (-170, 500, -100, 640); w = other.city(*sys.argv[3:5]); moved = 0
    for q in out:
        for k in (0, 3, 6):
            if not (-170 < q[k] < -112 and 505 < q[k + 1] < 630): continue
            v = w['at'](w['X'], w['T'], (q[k], q[k + 1])); z = min(v, key=lambda e: abs(e - q[k + 2])) if v else q[k + 2]
            if .01 < abs(z - q[k + 2]) < .6: q[k + 2] = round(float(z), 3); moved += 1
    print('corners set to the newer city', moved)
seam = HERE / 'data/seam.json'; out += json.loads(seam.read_text()) if seam.exists() else []      # seam.py: the joint to Restauradores
n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); Q = Q[np.abs(n[:, 2]) > .6 * np.maximum(np.linalg.norm(n, axis=1), 1e-9)]; TQ = shapely.STRtree(shapely.polygons(Q[:, :, :2])); ease = []
for m in json.loads((HERE / 'cache/mouths.json').read_text()):      # where a street or path of the map comes in (cache/mouths.py) our park meets the city's height: near.js lifts or lowers it round there
    w = [Point(q) for q in m['way']]; i = next((q for q in w if pk.contains(q)), None); a = np.array(m['at']); c = Point(a)
    if i is None or m['ours']: continue
    d = np.array([i.x, i.y]) - a; d /= max(np.hypot(*d), 1e-6); z = [max(v) if v else None for v in (at(X, T, a - d * .15), at(Q, TQ, a + d * .15))]
    if None not in z and .1 < abs(z[0] - z[1]) < 1.2: ease.append([*m['at'], round(float(z[0] - z[1]), 3)])
reach = shapely.unary_union([pk.buffer(.5, join_style='mitre'), *[shapely.Polygon([(q[0], q[1]), (q[3], q[4]), (q[6], q[7])]).buffer(.3, join_style='bevel') for q in out]]); pl['floors'] = [[[round(float(v), 2) for v in q] for q in g.simplify(.05).exterior.coords[:-1]] for g in shapely.get_parts(reach)]; line = [[-211.3, 404.95], [-115.4, 404.95], [-115.4, 405.02], [-211.3, 405.02]]; pl['hide'] = [line, *[h for h in pl['hide'] if h != line]]      # the city's slivers in that joint; the park stays last
put(HERE / 'place.json', json.dumps(pl)); print('floors', [len(g) for g in pl['floors']], 'evened out', ease)
f = HERE / 'data/things.json'; TH = json.loads(f.read_text()); out = [q for q in out if abs((q[3] - q[0]) * (q[7] - q[1]) - (q[6] - q[0]) * (q[4] - q[1])) > .002]; sf = HERE / 'data/sides.json'; TH.update(gaps=out, ease=ease, sides=json.loads(sf.read_text()) if sf.exists() else []); put(f, json.dumps(TH)); print('gap triangles', len(out), 'm2', round(sum(abs((q[3] - q[0]) * (q[7] - q[1]) - (q[6] - q[0]) * (q[4] - q[1])) / 2 for q in out)), 'KB', f.stat().st_size // 1024)
