# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where trees, lamps, tram poles, bollards and seats stand -> data/places.json {thing: [[x, y, z, degrees, scale]...]}. After plan.py and houses.py.
Trees: OpenStreetMap points, species from the city's tree list (cache/points.json). Lamps, poles and bollards: rules along the kerbs, since no map has them; kinds and spacing from photos c322, c224, c336, p732, p763.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/cais_do_sodre/places.py"""
import json, math, pathlib, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'far')]
import plan
G = np.load(HERE / 'cache/ground.npz'); T, K, N = G['T0'], G['K0'], [str(k) for k in G['kinds']]; flat = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-3; T, K = T[flat], K[flat]; P = shapely.polygons(T[:, :, :2]); TREE = shapely.STRtree(P)
area = lambda *k: unary_union([p for p in P[np.isin(K, [N.index(q) for q in k])]]).buffer(.02).buffer(-.02)
def at(x, y):
    """height and kind of the ground, the highest where two lie over each other"""
    r = [(float(np.linalg.solve(np.c_[T[i][:, :2], np.ones(3)], T[i][:, 2]) @ [x, y, 1]), N[K[i]]) for i in TREE.query(Point(x, y), predicate='intersects')]; return max(r) if r else (None, None)
SPECIES = [('Jacaranda', 'jacaranda'), ('Tipuana', 'tipuana'), ('Populus', 'poplar'), ('Pinus', 'pine'), ('Olea', 'olive'), ('Tamarix', 'olive'), ('Metrosideros', 'olive'), ('Washingtonia', 'washingtonia'), ('Platanus', 'plane')]
def main():
    c = json.loads((HERE / 'cache/points.json').read_text()); R = np.random.default_rng(1877); out = Polygon(plan.OUT); B = plan.buildings(); houses = unary_union([g for k, g in B.items() if k not in ('w708571908', 'w678721536', 'r9426930', 'w222143564', 'w636444743', 'w1111928723')] + [Polygon(plan.TRIANGLE)]); shapely.prepare(houses)
    road, rail = area('asphalt', 'sett', 'tram', 'tram_up', 'pink'), LineString; lines = np.split(G['rails'], G['cuts'][:-1]); tracks = shapely.STRtree([LineString(l[:, :2]) for l in lines if len(l) > 1]); shapely.prepare(road); shapely.prepare(out)
    S = {}; taken = []; ramp = Polygon(plan.RAMP_W + plan.RAMP_E[::-1]).buffer(.4)
    def put(what, x, y, w=0., k=1., room=1.2, on=None, wall=.6, bridge=False):
        p = Point(x, y); z, kind = at(x, y)
        if z is None or not out.buffer(-.8).contains(p) or houses.distance(p) < wall or road.distance(p) < .30 or (on and kind not in on) or kind in ('steps',) or (not bridge and ramp.contains(p)): return False
        if any(math.hypot(x - a, y - b) < room + r for a, b, r in taken) or len(tracks.query(p, predicate='dwithin', distance=1.45)): return False
        S.setdefault(what, []).append([round(x, 2), round(y, 2), round(z, 2), round(w % 360, 1), round(k, 2)]); taken.append((x, y, .3)); return True
    city = c['city_trees']; xy = np.array([q[:2] for q in city]); lost = 0; pts = [q[:2] for q in c['natural=tree']]; pts += [q[:2] for q in city if min(math.dist(q[:2], p) for p in pts) > 4]
    for x, y in ((-212, -757.6), (-207, -758), (-202, -758), (-197, -758.4)): put('washingtonia', x, y, R.uniform(0, 360), R.uniform(.92, 1.05), wall=1.)       # four palms by the small dock (photo p737)
    for x in np.arange(-440, -186, 27.): put('column', x, next((y for y in np.arange(-814.9, -822, -.2) if road.distance(Point(x, y)) > .8), -900), R.uniform(0, 360), room=.8)                                                                    # slim steel light columns on the promenade (photos p732, p763)
    for x, y in pts:
        d = np.hypot(*(xy - [x, y]).T); i = int(d.argmin()); name = city[i][2] if d[i] < 6 else ''; kind = next((k for s, k in SPECIES if s in name), 'nettle' if name else 'poplar' if y < -780 and x > -540 else 'nettle')
        if y < -812 and -432 < x < -180: kind = 'poplar'                # the promenade's young poplars (photos p732, p735, p763)
        if -470 < x < -440 and -796 < y < -724: kind = 'nettle'
        if kind == 'poplar' and any(math.dist((x, y), q[:2]) < 9 for q in S.get('poplar', [])): continue      # well apart, sky between them (photos p731, p763)
        if B['w39729235'].distance(Point(x, y)) < 14: kind = 'young'      # thin young trees round the market (photos c224, c490)
        lost += not put(kind, x, y, R.uniform(0, 360), R.uniform(.86, 1.12), room=1.3, wall=1.6)
    trees = {k: len(v) for k, v in S.items()}
    kerb = road.buffer(.75); rings = [g for p in getattr(kerb, 'geoms', [kerb]) for g in (p.exterior, *p.interiors) if g.length > 40]
    def along(what, step, where, turn=0., **kw):
        for g in rings:
            for s in np.arange(step / 2, g.length, step):
                p, q = g.interpolate(s), g.interpolate(min(s + .5, g.length))
                if where.contains(p): put(what, p.x, p.y, math.degrees(math.atan2(q.y - p.y, q.x - p.x)) + turn, **kw)
    square = Polygon([(-660, -625), (-560, -625), (-550, -690), (-640, -700)]); avenue = Polygon([(-840, -560), (-650, -622), (-650, -690), (-840, -650)]); east = box(-560, -700, -100, -630)
    along('lamp_ornate', 24, square, room=2.5); along('lamp_modern', 32, avenue.union(east).union(box(-700, -800, -430, -690)), room=2.5)
    for i, l in enumerate(lines):                                    # green tram poles beside the outer track
        if i % 2 or len(l) < 12: continue
        g = LineString(l[:, :2])
        for s in np.arange(8, g.length, 26):
            p, q = g.interpolate(s), g.interpolate(min(s + .5, g.length)); a = math.atan2(q.y - p.y, q.x - p.x)
            for o in (2.4, 3.2, 4.2, -2.4, -3.3, -4.4, 5.4, 6.5):
                if put('tram_pole', p.x - math.sin(a) * o, p.y + math.cos(a) * o, math.degrees(a) + (180 if o < 0 else 0), room=5.): S.setdefault('arm', []).append([abs(o)]); break
    isle = plan.DUKE.buffer(-.55).exterior
    for s in np.arange(1.2, isle.length, 2.6): p = isle.interpolate(s); put('dome', p.x, p.y, 0, room=.3)                                                         # stone half balls round the island (photo c244)
    along('bollard', 1.9, Polygon([(-812, -585), (-690, -623), (-690, -560), (-812, -560)]).union(box(-640, -650, -560, -590)), room=.35)
    for x, y, w in ((-652, -688.5, 60), (-646, -701, 75), (-657, -676, 20)): put('red_seat', x, y, w, room=2.6, wall=3)                                           # long winding benches of red steel tube (photo c15)
    for x in np.arange(-444, -400, 7.): put('parasol', x, -806 + 2.5 * math.sin(x), 0, room=1.8)
    near = [q for q in S['bollard'] if plan.DUKE.distance(Point(q[0], q[1])) < 6]; S['bollard'] = [q for q in S['bollard'] if q not in near]; S['dome'] += near      # no tall posts round the statue's island
    S['nettle'] += [[x, y, z, 40. * i, s] for i, (x, y, z, s) in enumerate(plan.ROW)]      # outside our ground, instead of the simple city's
    (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/places.json').write_text(json.dumps(S, separators=(',', ':'))); print({k: len(v) for k, v in S.items()}, 'trees not placed', lost)
if __name__ == '__main__': main()
