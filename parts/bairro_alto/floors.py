# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground: lanes of dark setts between narrow pale pavements (photos 1097, 1103, 162), stairs, yards -> cache/ground.npz + walls.json (near), with `light` cache/floor.npz (carries the walking), with `view` cache/view.npz (seen from afar).
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/bairro_alto/floors.py [light|view]      Layers, height fields, stairs: functions of parts/martim_moniz/ground.py and parts/mouraria/floors.py."""
import json, math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE), str(ROOT / 'tools')]; sys.path.append(str(ROOT / 'parts/mouraria')); sys.dont_write_bytecode = True
import guard, numpy as np, shapely, shapely.ops
from scipy import ndimage as nd
from shapely import Polygon, LineString, Point, MultiPolygon, box as sbox
from shapely.ops import unary_union as union
import study
from borrow import borrow
OUT = Polygon(json.loads((HERE / 'data/outline.json').read_text())['outline']); OSM = json.loads((HERE / 'data/osm.json').read_text()); WAY = {w['id']: w for w in OSM['ways']}
VIEW = 'view' in sys.argv; LIGHT = VIEW or 'light' in sys.argv; EDGE = OUT.exterior; shapely.prepare(OUT); PITS = Polygon(); LAYER, RAILS, STEPS = [], [], []; KERB, SIDE = .10, 1.1      # metres: kerb, pavement
SCAN = study.scan('ground').astype(float); gx, gy = np.meshgrid(np.arange(study.X0, study.X1 + .1, study.STEP), np.arange(study.Y0, study.Y1 + .1, study.STEP))
m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'].astype(float), m['K']; KINDS = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; b = OUT.buffer(12).bounds; c = X[:, :, :2].mean(1); q = (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3]); X, K = X[q], K[q]
n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); q = n[:, 2] > 1e-4; X, K = X[q], K[q]; tree = shapely.STRtree(shapely.polygons(X[:, :, :2]))
borrow('martim_moniz/ground.py', globals(), 'polys', 'only', 'city', 'Field', 'flat', 'lay', 'flight', 'main'); borrow('mouraria/floors.py', globals(), 'kinds', 'houses_', 'level'); houses_ = houses_.simplify(.02)
KIOSK = Polygon(WAY[1460415265]['p']).buffer(.4); houses_ = houses_.difference(KIOSK); shapely.prepare(houses_); kinds_ = kinds      # the newsstand on Largo do Calhariz, which nobody builds: its place is roadway, not a slab
def kinds(*k): return union([kinds_(*k), KIOSK]) if 'asphalt' in k else kinds_(*k)
simple, SEAM = city, np.array(json.loads((HERE / 'data/seams.json').read_text())); d_ = SEAM[:, 2] - simple(SEAM[:, 0], SEAM[:, 1]); q = np.abs(d_) < 1; print('neighbours differ from the simple city by up to', np.round(np.abs(d_[q]).max(), 2), 'm; left out as walls or stairs:', (~q).sum()); SEAM, SEAM_D = shapely.points(SEAM[q, :2]), d_[q]; SEAM_T = shapely.STRtree(SEAM)
BARE = shapely.difference(OUT.boundary, shapely.union_all(shapely.buffer(SEAM, .6)))
def city(x, y):      # at our border: the neighbour's own floor (seams.mjs), elsewhere the simple city
    p = shapely.points(x, y); i = SEAM_T.nearest(p); d, e = shapely.distance(p, SEAM[i]), shapely.distance(p, BARE); return simple(x, y) + SEAM_D[i] * np.clip(2 - d / 4, 0, 1) * (e + 1e-6) / (d + e + 1e-6)      # nothing of it is left where our border meets the simple city
road_ = [w for w in OSM['ways'] if len(w['p']) > 1 and w['tags'].get('highway') in ('residential', 'pedestrian', 'tertiary', 'secondary', 'living_street', 'service') and w['tags'].get('layer', '0')[0] != '-']
foot = road_ + [w for w in OSM['ways'] if len(w['p']) > 1 and w['tags'].get('highway') in ('footway', 'path', 'steps') and w['tags'].get('layer', '0')[0] != '-']
arch = LineString(WAY[97006927]['p']).buffer(4.2, cap_style='flat')      # Rua da Rosa runs under a house here
busy = kinds('asphalt', 'tram', 'rail', 'ballast', 'sett'); steps = kinds('steps')
free = union([kinds('asphalt', 'tram', 'rail', 'ballast', 'sett', 'pavement', 'square', 'path', 'lane', 'stone'), arch.intersection(OUT)] + [LineString(w['p']).buffer(2).difference(houses_).intersection(OUT) for w in foot])
def raised():      # courts and gardens more than a metre above or below their lane, by the laser: they stand behind a wall. As part of the street they made a hill of cobbles across half of Rua da Vinha (24 December)
    l = shapely.segmentize(shapely.MultiLineString([w['p'] for w in road_]), .5); c = shapely.get_coordinates(l); c = c[shapely.contains_xy(OUT, *c.T) & ~shapely.contains_xy(houses_, *c.T)]; z = nd.median_filter(SCAN, 5); h = study.at(z, *c.T)
    from scipy.spatial import cKDTree; d, i = cKDTree(c).query(np.stack([gx, gy], -1).reshape(-1, 2)); up = np.abs(SCAN - h[i].reshape(gx.shape)) > 1; up &= (d.reshape(gx.shape) > 1.6) & shapely.contains_xy(OUT.difference(union([LineString(w['p']).buffer(1.7) for w in foot if w not in road_ and w['tags'].get('area') != 'yes'])), gx, gy); up = nd.binary_opening(nd.median_filter(up, 3), iterations=1); r = study.STEP / 2 + .02
    global OVER; OVER = np.abs(SCAN - h[i].reshape(gx.shape))      # metres above or below the nearest street
    return union([g.simplify(.45) for g in polys(union(shapely.box(gx[up] - r, gy[up] - r, gx[up] + r, gy[up] + r)).buffer(.3, join_style='mitre').buffer(-.3, join_style='mitre')) if g.area > 5]).buffer(0)
RAISED = raised()
def even(g): q = shapely.contains_xy(g, gx, gy); return g.distance(road_l) < 9 and q.any() and np.percentile(OVER[q], 90) < .45      # wide pavement level with its street (Largo do Calhariz): no yard, there it was a strip of lawn
road_l = union([LineString(w['p']) for w in road_]); near = union([LineString(w['p']).buffer(6.5) for w in foot]); court = union([g for g in polys(only(free.difference(near.union(busy).union(arch)).buffer(-.6).buffer(.6))) if not even(g)]); court = only(union([court, free.intersection(RAISED.difference(arch.union(steps)))])); free = only(free.difference(court).difference(steps))      # further off: a yard at its own height
wide = union([LineString(w['p']).buffer(9) for w in road_ if w['tags']['highway'] in ('tertiary', 'secondary')])      # Loreto, Calhariz, Combro, Misericórdia: the map's own kerbs
lane = union([LineString(w['p']).buffer(5) for w in road_]).difference(houses_.difference(arch).buffer(SIDE)).buffer(-.55).buffer(.55)
hard = only(union([busy.intersection(wide), lane.difference(wide)]).intersection(free).buffer(-.2, quad_segs=3).buffer(.2, quad_segs=3).simplify(.03)); walk = only(free.difference(hard))
street = only(union([free, steps])); S = Field(street, .9); YARD = Field(OUT.difference(street.buffer(.6)).difference(houses_), 1.2); COURT = [(g, Field(g, 1.2)) for g in polys(court) if g.area > 6]
FLIGHTS = [(40504183, 4, None), (242714120, 3, None), (242714121, 3, None)]      # the short steps down to Bica belong to parts/bica
def W(x, y): return S(x, y)
def pave(x, y):      # the kerb runs out at our border and at the stairs
    p = shapely.points(x, y); return S(x, y) + KERB*np.clip(np.minimum(shapely.distance(EDGE, p)/4, shapely.distance(STAIRS, p)/2), 0, 1)
def stairs():
    for i, w, part in FLIGHTS:
        l = LineString(WAY[i]['p']); a = polys(only(street.intersection(l.buffer(w, cap_style='flat'))))
        if a: area = max(a, key=lambda g: g.intersection(l).length); k = l.intersection(area.buffer(.5)); yield i, k if k.geom_type == 'LineString' else l, area
STAIRS = union([a for _, _, a in stairs()])
tar = wide.difference(union([LineString(w['p']).buffer(9, cap_style='flat') for w in road_ if w['tags']['highway'] in ('tertiary', 'secondary') and w['tags'].get('surface') == 'sett']))      # asphalt from kerb to kerb, right up to the rails (map: surface; photo 160)
def bend(l):      # the map draws a curve as a few straight lines: a kink in the rail on Rua do Loreto. Rounded over 7 m either way; not at our border, where the neighbour's rails go on
    p = np.array(l.coords)[:, :2]; out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        r = min(7, np.linalg.norm(a - b) / 2, np.linalg.norm(c - b) / 2, max(0, EDGE.distance(Point(b)) - .5)); u, v = b + (a - b) / np.linalg.norm(a - b) * r, b + (c - b) / np.linalg.norm(c - b) * r
        out += [(1 - t)**2 * u + 2 * t * (1 - t) * b + t * t * v for t in np.linspace(0, 1, 9)] if r > .3 else [b]
    return LineString(out)
def rails():      # tram 28 and 24: two grooved rails, 90 cm apart
    l = shapely.line_merge(shapely.MultiLineString([w['p'] for w in OSM['ways'] if w['tags'].get('railway') == 'tram' and len(w['p']) > 1])); l = union([bend(g) for g in getattr(l, 'geoms', [l])]).intersection(OUT); r = union([g.offset_curve(o).buffer(.055, cap_style='flat') for g in getattr(l, 'geoms', [l]) if g.length > 1 for o in (-.45, .45)]).intersection(hard)
    lay('rail', r, S, 'rail'); lay('groove', r.buffer(-.034), S, 'groove')
def layers():      # `under`: the pavement goes on 60 cm under the fronts; the yard there, on its own level, stood as a wall in every door
    under = only(houses_.intersection(street.buffer(.6)).buffer(.15).intersection(OUT)); lay('yard', OUT.difference(houses_.buffer(-.4)).difference(under) if not VIEW else OUT.difference(under), YARD, 'yard')      # nothing under the houses: nobody sees it
    for g, f in COURT:      # its wall is built by main(), as for every two floors of different height
        x, y = gx[shapely.contains_xy(g, gx, gy)], gy[shapely.contains_xy(g, gx, gy)]
        if not len(x): continue
        high = study.at(study.scan('top') - study.scan('ground'), x, y) > 1.5; slope = np.hypot(f(x + .5, y) - f(x - .5, y), f(x, y + .5) - f(x, y - .5)); green = high.mean() > .3 or np.median(slope) > .17
        lay('hill' if green else 'lane', g, f if green else level(f), 'bank' if green else 'court')
        for q in [] if LIGHT else polys(only(g.difference(g.buffer(-.32)).intersection(RAISED).intersection(street.buffer(.4)))):      # a coping on the wall towards the street, 14 cm over the ground behind it
            c = np.array(q.exterior.coords)[:, :2]; np.median(f(*c.T) - S(*c.T)) > .6 and lay('concrete', q, lambda x, y, f=f: f(x, y) + .14, 'coping')
    lay('calcada', union([walk, under]), pave, 'pavement'); lay('sett', hard.difference(tar), S, 'sett road'); lay('asphalt', hard.intersection(tar), S, 'asphalt road'); LIGHT or rails()
    LIGHT or lay('kerb', only(hard.buffer(.16, join_style='mitre').difference(hard).intersection(walk)), pave, 'kerb')      # 16 cm of pale stone (1097)
    if VIEW:      # from afar: corners less than 60 cm deep go, together for all kinds so that no gap opens between them; our border stays
        done = Polygon(); parts = []
        for q in LAYER[::-1]: parts.append(only(shapely.set_precision(only(shapely.set_precision(q[1], .01)).difference(done), .01))); done = shapely.set_precision(done.union(parts[-1]), .01)
        for q, g in zip(range(len(LAYER)), shapely.coverage_simplify(parts[::-1], .6, simplify_boundary=False)): LAYER[q] = (LAYER[q][0], only(g), *LAYER[q][2:])
    for i, l, area in stairs(): flight(l, area, f'stair {i}')
def picture():
    from PIL import Image, ImageDraw
    Q = 4; im = Image.new('RGB', (450*Q, 480*Q), '#ffffff'); d = ImageDraw.Draw(im); P = lambda c: [((x + 760)*Q, (220 - y)*Q) for x, y in c]; col = dict(yard='#b9ad9a', hill='#9db585', lane='#8d8778', calcada='#e9dfc8', sett='#4a4c52', asphalt='#6d6f78', kerb='#ffffff')
    for mat, area, _, _ in LAYER:
        for p in polys(area): d.polygon(P(p.exterior.coords), fill=col.get(mat, '#d08040')); [d.polygon(P(r.coords), fill='#b9ad9a') for r in p.interiors]
    for p in polys(only(houses_.intersection(OUT))): d.polygon(P(p.exterior.coords), fill='#d9b0a0', outline='#8a5a4a')
    im.save(HERE / 'shots/02-floor.png')
if __name__ == '__main__':
    layers(); LIGHT or picture(); main()
    g = np.hypot(*np.gradient(S.z, study.STEP)); q = shapely.contains_xy(street, gx, gy); print('slope of the streets, %:', np.percentile(g[q]*100, [50, 90, 99, 100]).round(1).tolist()); LIGHT or (HERE / 'cache/plan.json').write_text(json.dumps(dict(rails=RAILS, steps=STEPS)))
