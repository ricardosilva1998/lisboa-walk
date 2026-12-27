# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Draws the map for the menu: far/ (streets, squares, parks, rails, river) -> menu/map.json, menu/relief.webp.
uv run -q --with numpy --with scipy --with pillow --with pyproj --with rasterio --with "shapely>=2.1" python menu/map.py
Outlines are SVG path data in half metres (x east, y south, ours turned upside down), so the browser's own Path2D reads them. Needs far/cache (sh far/make.sh)."""
import collections, io, json, math, pathlib, sys
import numpy as np, shapely, shapely.ops
from PIL import Image
from scipy import ndimage as nd
HERE = pathlib.Path(__file__).resolve().parent; FAR = HERE.parent / 'far'; sys.path[:0] = [str(FAR)]
from ground import CORNERS, X0, X1, Y0, Y1
from osm import kind, load
KINDS = json.loads((FAR / 'data/index.json').read_text())['kinds']; HIDE = json.loads((FAR / 'data/hide.json').read_text()); K = {k: i for i, k in enumerate(KINDS)}

M = np.load(FAR / 'cache/mesh.npz'); T, k = M['X'][:, :, :2].astype(float), M['K']
def merged(names, close=0, simple=.5, least=0, hole=0):      # one outline round all triangles of these kinds
    a, b, c = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], np.isin(k, [K[n] for n in names]); flat = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) > 1e-3
    g = shapely.union_all(shapely.polygons(T[c & flat]), grid_size=1 / 16); g = g.buffer(close, join_style='mitre').buffer(-close, join_style='mitre') if close else g; out = []
    for p in shapely.get_parts(g.simplify(simple)):
        if p.geom_type == 'Polygon' and p.area >= least: out.append(shapely.Polygon(p.exterior, [r for r in p.interiors if shapely.Polygon(r).area >= hole]))
    return out
def d(shapes, shut=True):      # path data, every step counted from the last point
    s = []
    for g in shapes:
        for r in ([g.exterior, *g.interiors] if shut else [g]):
            q = np.round(np.asarray(r.coords) * [2, -2]).astype(int); q = q[np.r_[True, (np.diff(q, axis=0) != 0).any(1)]]; q = q[:-1] if shut else q
            if len(q) < (3 if shut else 2): continue
            s.append(f'M{q[0, 0]} {q[0, 1]}l' + ' '.join(f'{a} {b}' for a, b in np.diff(q, axis=0)) + ('z' if shut else ''))
    return ''.join(s).replace(' -', '-')

land = merged(KINDS, close=.3, least=400, hole=400); out = {'land': d(land), 'block': d(merged(['block'], least=20)), 'green': d(merged(['green'], close=.2, least=60, hole=60)), 'square': d(merged(['square'], close=.2, least=40, hole=20)), 'pool': d(merged(['pool'], least=8)), 'steps': d(merged(['steps'], least=6))}

# ---------- lines: rails, trams, the bridge, big roads
nodes, P, refs, tags, L, A = load(); area = shapely.Polygon(CORNERS); join = lambda ids: [g for g in shapely.get_parts(shapely.line_merge(shapely.multilinestrings([L[i] for i in ids if L[i].intersects(area)])).simplify(.6)) if g.length > 12]
above = lambda t: t.get('tunnel') in (None, 'no', 'building_passage')
out['rail'] = d(join([i for i, t in tags.items() if t.get('railway') == 'rail' and above(t) and i not in HIDE['left_out'] and not t.get('service')]), False)
out['tram'] = d(join([i for i, t in tags.items() if t.get('railway') in ('tram', 'funicular') and above(t)]), False)
out['bridge'] = d(join([i for i in HIDE['left_out'] if i in L and tags[i].get('highway')]), False)
big = lambda t: t.get('highway', '').removesuffix('_link') in ('motorway', 'trunk', 'primary', 'secondary') and above(t); out['road'] = d(join([i for i, t in tags.items() if big(t) and i not in HIDE['left_out']]), False)

# ---------- names: per street its straightest long pieces, best first. [name, rank, x, y, angle, metres of straight room]
LANES = 'Ciclovia', 'Pista'      # cycle lanes and tracks are not streets
ways = collections.defaultdict(list); RANK = {'motorway': 0, 'trunk': 0, 'primary': 0, 'secondary': 0, 'tertiary': 1, 'unclassified': 2, 'pedestrian': 1, 'residential': 2, 'living_street': 2}
for i, t in tags.items():
    if t.get('name') and not t['name'].startswith(LANES) and kind(t) and i not in HIDE['left_out'] and L[i].intersects(area) and t.get('area') != 'yes': ways[t['name']].append(i)
names = []
for name, ids in ways.items():
    rank = min(RANK.get(tags[i]['highway'].removesuffix('_link'), 3) for i in ids); runs = []
    for g in shapely.get_parts(shapely.line_merge(shapely.multilinestrings([L[i] for i in ids]))):
        s = np.arange(0, g.length + 1, max(4, g.length / 200)); q = shapely.get_coordinates(shapely.line_interpolate_point(g, np.minimum(s, g.length))); i = 0
        while i < len(q) - 1:      # as far as the street stays within 3 m of a straight line
            j = i + 1
            while j + 1 < len(q):
                a, b = q[i], q[j + 1]; u = (b - a) / max(np.hypot(*(b - a)), 1e-6); w = q[i:j + 2] - a
                if np.abs(w[:, 0] * u[1] - w[:, 1] * u[0]).max() > 3: break
                j += 1
            runs.append((float(np.hypot(*(q[j] - q[i]))), (q[i] + q[j]) / 2, q[j] - q[i])); i = j
    kept = []
    for m, c, v in sorted(runs, key=lambda r: -r[0]):
        if m >= 18 and len(kept) < 6 and all(np.hypot(*(c - o)) > 260 for o in kept): kept.append(c); names.append([name, rank, round(float(c[0]), 1), round(float(c[1]), 1), round(math.degrees(math.atan2(v[1], v[0])), 1), round(m)])
out['names'] = sorted(names, key=lambda n: (n[1], -n[5]))

# ---------- names of open places (squares, gardens, viewpoints, stations, quays) at their middle. [name, sort, x, y, m2]
def sort(t): return 'garden' if t.get('leisure') in ('park', 'garden') else 'square' if t.get('place') == 'square' or t.get('highway') == 'pedestrian' and t.get('area') == 'yes' else None
spots = {}
for t, g in A.values():
    if t.get('name') and (s := sort(t)) and g.intersects(area) and g.area > 300 and g.area > spots.get(t['name'], (0,) * 5)[4]: c = g.representative_point() if not g.contains(g.centroid) else g.centroid; spots[t['name']] = [t['name'], s, round(c.x), round(c.y), round(g.area)]
out['spots'] = sorted(spots.values(), key=lambda s: -s[4]); out['edge'] = [[round(x), round(y)] for x, y in CORNERS]

# ---------- quarters: outlines where the map has them; elsewhere the street or square everybody knows the quarter by, good for 350 m round it
KNOWN = {'Rossio': 'Praça Dom Pedro IV', 'Chiado': 'Largo do Chiado', 'Mouraria': 'Rua da Mouraria', 'Graça': 'Largo da Graça', 'Castelo': 'Rua do Chão da Feira', 'Príncipe Real': 'Praça do Príncipe Real', 'Bica': 'Rua da Bica de Duarte Belo', 'Cais do Sodré': 'Praça do Duque da Terceira', 'Santos': 'Largo de Santos', 'Estrela': 'Praça da Estrela', 'Lapa': 'Rua da Lapa', 'Alcântara': 'Rua de Alcântara', 'Avenida': 'Praça da Alegria', 'Rato': 'Largo do Rato', 'Intendente': 'Largo do Intendente Pina Manique'}
rim = [[t['name'], [[round(x), round(y)] for x, y in g.simplify(4).exterior.coords[:-1]]] for t, g in A.values() if t.get('place') in ('suburb', 'neighbourhood') and g.geom_type == 'Polygon' and g.area > 28000 and g.intersects(area)]
at = {q: shapely.line_merge(shapely.multilinestrings([L[i] for i in ways[s]])).centroid for q, s in KNOWN.items() if s in ways}; print('quarters without their street:', sorted(set(KNOWN) - set(at))); out['quarters'] = rim + [[q, [[round(c.x), round(c.y)]]] for q, c in at.items()] + [['Almada', [[-3853, -2811]]]]      # Cristo Rei, across the river

# ---------- net: the streets as pieces from crossing to crossing, for the line to your waypoint. Pieces that share an end meet there
squares = shapely.union_all([g for t, g in A.values() if t.get('place') == 'square'])      # nameless footpaths are mostly pavements beside a street, but across a square they are the way
used = [i for i, t in tags.items() if (kind(t) in ('car', 'walk', 'steps') or kind(t) and (t.get('name') or L[i].intersects(squares))) and L[i].intersects(area) and i not in HIDE['left_out']]; times = collections.Counter(n for i in used for n in refs[i] if n in P); pieces = []
for i in used:
    r = [n for n in refs[i] if n in P]; cut = [0, *(j for j in range(1, len(r) - 1) if times[r[j]] > 1), len(r) - 1]
    pieces += [shapely.LineString([P[n] for n in r[a:b + 1]]).simplify(1.5) for a, b in zip(cut, cut[1:]) if b > a]
# Some streets stop a few metres short of the next one in the map data: join a loose end to whatever lies within 10 m and does not touch the same piece already
ends = collections.Counter(c for p in pieces for c in (p.coords[0], p.coords[-1])); tree = shapely.STRtree(pieces); cuts = collections.defaultdict(set); joins = []
def split():      # breaks the pieces where something was joined to them
    for j, at in cuts.items():
        stops = sorted({0, *at, pieces[j].length}); parts = [shapely.ops.substring(pieces[j], a, b) for a, b in zip(stops, stops[1:])]; pieces[j] = parts[0]; pieces.extend(parts[1:])
    pieces.extend(j for j in joins if j.length); cuts.clear(); joins.clear()
def touch(j, e): at = pieces[j].project(e); at = 0 if at < 2 else pieces[j].length if at > pieces[j].length - 2 else at; cuts[j].add(at); return pieces[j].interpolate(at)
for i, p in enumerate(pieces):
    own = {p.coords[0], p.coords[-1]}
    for c in own:
        e = shapely.Point(c); near = [(pieces[j].distance(e), j) for j in tree.query(e.buffer(10)) if j != i and pieces[j].length > 1 and not own & {pieces[j].coords[0], pieces[j].coords[-1]}] if ends[c] == 1 else []
        if near and min(near)[0] < 10: joins.append(shapely.LineString([e, touch(min(near)[1], e)]))
print('small gaps closed:', len(joins)); split()
# Whole groups of streets still stand apart (castle, Praça do Comércio): tie each to the rest where it comes nearest, over at most 80 m for a group of 400 m or more, 30 m from 100 m, else 15 m
def groups():
    up = {}; key = lambda c: (round(2 * c[0]), round(2 * c[1]))
    def top(k):
        while up.setdefault(k, k) != k: k = up[k]
        return k
    for p in pieces: up[top(key(p.coords[0]))] = top(key(p.coords[-1]))
    g = collections.defaultdict(list)
    for i, p in enumerate(pieces): g[top(key(p.coords[0]))].append(i)
    return sorted(g.values(), key=lambda q: -sum(pieces[i].length for i in q))
while True:
    main, *rest = groups(); tree = shapely.STRtree([pieces[i] for i in main]); n = 0
    for g in rest:
        long = sum(pieces[i].length for i in g); most = 80 if long > 400 else 30 if long > 100 else 15; (a, b), far = tree.query_nearest([pieces[i] for i in g], max_distance=most, return_distance=True, all_matches=False)
        if len(far): k = far.argmin(); i, j = g[a[k]], main[b[k]]; e, _ = shapely.ops.nearest_points(pieces[i], pieces[j]); e = touch(i, e); joins.append(shapely.LineString([e, touch(j, e)])); n += 1
    print('groups tied to the rest:', n, 'of', len(rest)); split()
    if not n: break
streets = shapely.STRtree(pieces); inside = set(main)
for p in json.loads((HERE / 'places.json').read_text()): assert p['state'] == 'shut' or streets.nearest(shapely.Point(p['stand'])) in inside, f"no way along the streets to {p['name']}"
out['net'] = d(pieces, False)

# ---------- relief: light from the north-west on the smoothed ground, as see-through shadow only. height: metres on a 64 m grid, rows from south to north, so that names stand on the hills
z = np.load(FAR / 'cache/graded.npz')['z']; assert z.shape == (Y1 - Y0 + 1, X1 - X0 + 1), 'far/cache is of another area than far/ground.py'; out['height'] = {'x': X0, 'y': Y0, 'step': 64, 'n': len(range(0, z.shape[1], 64)), 'z': np.round(nd.gaussian_filter(z, 8)[::64, ::64]).astype(int).ravel().tolist()}; z = nd.gaussian_filter(z, 5)[::5, ::5]; gy, gx = np.gradient(z, 5.0); a = math.radians(315 - 341.9); lx, ly = math.sin(a), math.cos(a); dark = np.clip((gx * lx + gy * ly) * 170, 0, 90).astype(np.uint8)[::-1]
shade = io.BytesIO(); Image.fromarray(np.dstack([np.full_like(dark, 40), np.full_like(dark, 48), np.full_like(dark, 60), dark]), 'RGBA').save(shade, 'webp', quality=70, method=6); out['relief'] = [X0, Y0, X1, Y1]
# ---------- stops where the key E lets you on, all lines of the vehicles team's list: [line numbers, x, y]. Free spots beside the doors within 30 m, also across the street, are one stop. Then its name, and the free spot nearest to the middle: who goes to the stop is put there, on the pavement
groups = []
for s in json.loads((HERE.parent / 'parts/vehicles/ride_stops.json').read_text()):
    near = min((g for g in groups if math.dist(np.mean(g[1], 0), s['stand']) < 30), key=lambda g: math.dist(np.mean(g[1], 0), s['stand']), default=None)
    if not near: groups.append(near := (set(), [], []))
    near[0].add(s['line']); near[1].append(s['stand']); near[2].append(s['stop'])
out['stops'] = [['\u2002'.join(sorted(g[0], key=int)), *(round(float(v)) for v in np.mean(g[1], 0)), *min(zip(g[2], g[1]), key=lambda q: math.dist(q[1], np.mean(g[1], 0)))] for g in groups]
lanes = [n[0] for n in out['names'] + out['spots'] if n[0].startswith(LANES)]; assert not lanes, lanes
print(round(sum(g.area for g in land) / 1e6, 2), 'km2 of land,', len(out['names']), 'names'); assert 5e6 < sum(g.area for g in land) < 24e6 and len(out['names']) > 800 and any(n[0] == 'Rua Augusta' for n in out['names'])
# beside the big city: the far bank round Cristo Rei, and the small cities round the stadiums (far/south.py [luz|alvalade]). To look at only, so no net; their small streets are the only ones drawn as lines
for part in ('south', 'luz', 'alvalade'):
    for k, v in json.loads((FAR / f'data/map-{part}.json').read_text()).items(): out[k] = out.get(k, type(v)()) + v
# The stadiums lie 3 km north of the rest: the map reaches as far, with plain land between, else they are islands in blue water. Names of seven quarters more, where a card had none or a wrong one, good for 350 m round
NORTH = [[-3398, 2360], [-3401, 6326], [866, 6581], [866, 4581], [541, 1832]]; out['edge'] += NORTH; out['land'] += d([shapely.Polygon(NORTH)]); out['quarters'] += [['Marquês de Pombal', [[-484, 1499]]], ['Alcântara', [[-3392, -600]]], ['Luz', [[-2401, 5326]]], ['Lumiar', [[-130, 5583]]], ['São Sebastião', [[-673, 2148]]], ['Alcântara', [[-2264, -590]]], ['Baixa', [[195, -852]]]]
# The land one can walk and drive on past the end of the map (far/data/outside.json), 4 km of it: only the small map in the walk shows it, there it was water (27 December)
def beyond():
    o = json.loads((FAR / 'data/outside.json').read_text()); p = np.array(o['points']).reshape(-1, 3); t = p[np.array(o['triangles']).reshape(-1, 3)]; river = json.loads((FAR / 'data/index.json').read_text())['river']
    t = t[t[:, :, 2].min(1) > river + 1]; g = shapely.union_all(shapely.polygons(t[:, :, :2]), grid_size=1 / 16).intersection(shapely.box(-11500, -5500, 6500, 9000)).buffer(1).simplify(12)      # buffer: under the edge of the map itself, no blue line between
    return [shapely.Polygon(q.exterior, [r for r in q.interiors if shapely.Polygon(r).area > 1e4]) for q in shapely.get_parts(g) if q.geom_type == 'Polygon' and q.area > 1e4]
out['beyond'] = d(beyond())
for name, data in (('map.json', json.dumps(out, ensure_ascii=False, separators=(',', ':')).encode()), ('relief.webp', shade.getvalue())): new = HERE / (name + '.new'); new.write_bytes(data); new.replace(HERE / name)      # checked first, then swapped in whole: a page may be loading right now
print({n: round(len(v) / 1000) if isinstance(v, str) else len(v) for n, v in out.items()}, 'k or items;', round((HERE / 'map.json').stat().st_size / 1e6, 2), 'MB, relief', round((HERE / 'relief.webp').stat().st_size / 1e3), 'kB')
