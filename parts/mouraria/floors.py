# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground: streets, lanes, stairs, yards -> cache/ground.npz + cache/walls.json (near), with `light` cache/floor.npz (carries the walking), with `view` cache/view.npz (seen from afar). Layers and stairs work as in parts/martim_moniz/ground.py, whose code is borrowed.
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/mouraria/floors.py [light|view]"""
import sys; sys.path.insert(0, 'tools'); import guard
import json, math, pathlib
import numpy as np, shapely, shapely.ops
from scipy import ndimage as nd
from shapely import Polygon, LineString, Point, MultiPolygon, box as sbox
from shapely.ops import unary_union as union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
import study
from borrow import borrow
P = json.loads((HERE / 'data/outline.json').read_text()); OUT = Polygon(P['outline']); OSM = json.loads((HERE / 'data/osm.json').read_text()); WAY = {w['id']: w for w in OSM['ways']}
VIEW = 'view' in sys.argv; LIGHT = VIEW or 'light' in sys.argv; EDGE = OUT.exterior; shapely.prepare(OUT); PITS = Polygon(); LAYER, RAILS, STEPS = [], [], []
SCAN = study.scan('ground').astype(float); gx, gy = np.meshgrid(np.arange(study.X0, study.X1 + .1, study.STEP), np.arange(study.Y0, study.Y1 + .1, study.STEP))
m = np.load(ROOT / 'far/cache/mesh.npz'); X, K = m['X'].astype(float), m['K']; KINDS = json.loads((ROOT / 'far/data/index.json').read_text())['kinds']; b = OUT.buffer(12).bounds; c = X[:, :, :2].mean(1); q = (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3]); X, K = X[q], K[q]
n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); q = n[:, 2] > 1e-4; X, K = X[q], K[q]; tree = shapely.STRtree(shapely.polygons(X[:, :, :2]))
borrow('martim_moniz/ground.py', globals(), 'polys', 'only', 'city', 'Field', 'flat', 'lay', 'flight', 'main')
def kinds(*names): return only(union([p.buffer(.004, join_style='mitre') for i, k in enumerate(KINDS) if k in names for p in shapely.polygons(X[K == i][:, :, :2])]).buffer(-.004, join_style='mitre').intersection(OUT))
houses_ = union([Polygon(w['p']).buffer(0) for w in OSM['ways'] if 'building' in w['tags'] and w['closed'] and len(w['p']) > 3] + [Polygon(a['p'][0], a['p'][1:]).buffer(0) for a in OSM['areas'] if 'building' in a['tags']]); shapely.prepare(houses_)
hard, steps = kinds('asphalt', 'sett', 'tram'), kinds('steps')
foot = [w for w in OSM['ways'] if len(w['p']) > 1 and w['tags'].get('highway') in ('footway', 'path', 'pedestrian', 'steps', 'living_street', 'residential') and w['tags'].get('layer', '0')[0] != '-' and 'tunnel' not in w['tags'] and w['tags'].get('conveying') is None]
thin = union([LineString(w['p']).buffer(1.5) for w in foot]).difference(houses_).difference(kinds(*[k for k in KINDS if k != 'block']).buffer(.01))      # lanes the map draws as a line only
walk = only(union([kinds('pavement', 'square', 'path', 'lane'), thin]).difference(hard).difference(steps).intersection(OUT))
lanes = union([LineString(w['p']).buffer(4) for w in foot] + [hard.buffer(1.8)]); court = only(walk.difference(lanes).buffer(-.6).buffer(.6)); small = union([g for g in polys(court) if g.area < 25]); court = only(court.difference(small)); walk = only(walk.difference(court))      # what lies further off is a yard or a planted bank: own height, a wall between; pieces under 25 m2 belong to the lane
walk = only(walk.union(union([hard, walk, steps]).buffer(1.5).buffer(-1.5).difference(houses_).intersection(OUT)).difference(union([hard, steps, court])))      # strips narrower than 3 m between streets and houses are paving too (a leftover yard swelled before the pink house, its pavement broke in two)
street = only(union([hard, walk, steps])); S = Field(street, .9); S.z[np.hypot(gx - 471.6, gy - 107) < 1.3] = np.minimum(S.z[np.hypot(gx - 471.6, gy - 107) < 1.3], 13.2); COURT = [(g, Field(g, 1.2)) for g in polys(court) if g.area > 6]; YARD = Field(OUT.difference(street.buffer(.6)).difference(houses_), 1.2)
MARQUES = LineString(WAY[90934669]['p']).buffer(9)      # the only street with a kerb: the lanes were laid level from wall to wall (photos 403, 404, 449)
# a retaining wall between two streets, read off the raw scan (17 m above, 13.8 m below, half a metre apart): S smeared it into a heap of earth 3 m high before a front, so each side has heights of its own there. High side on the right
SCARP = LineString([(558.92, 61.32), (570.2, 54.1)]); BESIDE = only(SCARP.buffer(4.5, cap_style='flat').intersection(street)); ABOVE = LineString([(556.4, 62.93), (570.2, 54.1)]).buffer(-30, single_sided=True)
SIDE = [Field(street.intersection(SCARP.buffer(12)).intersection(ABOVE), .9), Field(street.intersection(SCARP.buffer(12)).difference(ABOVE), .9)]; BASE = S
def side(k):
    def h(x, y): p = shapely.points(x, y); z = BASE(x, y); return z + (SIDE[k](x, y) - z)*np.clip((4.5 - shapely.distance(SCARP, p))/1.5, 0, 1)*np.clip(shapely.distance(Point(SCARP.coords[-1]), p)/2, 0, 1)
    return h
UP, DOWN = side(0), side(1)
def S(x, y): p = shapely.points(x, y); return np.where(shapely.dwithin(SCARP, p, 4.5), np.where(shapely.contains(ABOVE, p), UP(x, y), DOWN(x, y)), BASE(x, y))
def W(x, y): return S(x, y)
def pave(x, y):
    p = shapely.points(x, y); t = np.clip(shapely.distance(EDGE, p)/4, 0, 1)*np.clip(1 - shapely.distance(MARQUES, p)/2, 0, 1); return S(x, y) + .08*t
# stairs: way, half width, from and to in metres along it (None: all of it). The three long ones are on the map; the others climb over 25 % in the laser, a lane there has steps
FLIGHTS = [(84256586, 5, None), (97498845, 5, None), (501710801, 4, None), (1418647477, 2, None), (242490003, 3, None), (98118284, 3, (26, 60)), (98118324, 3, None)]
def steep():
    """Where the laser climbs over 38 % off the stairs: a planted bank, not paving."""
    y, x = np.gradient(BASE.z, study.STEP); q = np.hypot(x, y) > .38; q &= shapely.contains_xy(street, gx, gy); r = study.STEP*.55
    a = union([sbox(i - r, j - r, i + r, j + r) for i, j in zip(gx[q], gy[q])]).buffer(.5).buffer(-.3).intersection(street).difference(union([g.buffer(.3) for _, _, g in stairs()] + [SCARP.buffer(4.5)])); return union([g for g in polys(a.buffer(-.15).buffer(.15)) if g.area > 1.5])
def stairs():
    for i, w, part in FLIGHTS:
        l = LineString(WAY[i]['p']); l = shapely.ops.substring(l, *part) if part else l; area = max(polys(only(street.intersection(l.buffer(w, cap_style='flat')))), key=lambda g: g.intersection(l).length)
        yield i, l.intersection(area.buffer(.5)) if l.intersection(area.buffer(.5)).geom_type == 'LineString' else l, area
def level(f):
    """A yard runs into the lane beside it without a step, unless it lies over 80 cm higher or lower: there a wall stays."""
    def h(x, y): z, s = f(x, y), S(x, y); t = np.clip(shapely.distance(shapely.points(x, y), street)/1.6, 0, 1); return z + (s - z)*(1 - t*t*(3 - 2*t))*np.clip((1.1 - abs(z - s))/.3, 0, 1)
    return h
def layers():
    lay('yard', OUT, level(YARD), 'yard')
    for g, f in COURT:
        c = shapely.get_coordinates(g.buffer(-.5)) if not g.buffer(-.5).is_empty else shapely.get_coordinates(g); x, y = gx[shapely.contains_xy(g, gx, gy)], gy[shapely.contains_xy(g, gx, gy)]
        if not len(x): continue
        high = study.at(study.scan('top') - study.scan('ground'), x, y) > 1.5; slope = np.hypot(f(x + .5, y) - f(x - .5, y), f(x, y + .5) - f(x, y - .5)); green = high.mean() > .3 or np.median(slope) > .17
        lay('hill' if green else 'lane', g, f if green else level(f), 'bank' if green else 'court')
    lay('calcada', walk.intersection(MARQUES), pave, 'pavement'); lay('lane', walk.difference(MARQUES), pave, 'lane'); lay('sett', hard.intersection(MARQUES), S, 'sett road'); lay('lane', hard.difference(MARQUES), S, 'lane')
    kerb = hard.buffer(.24, join_style='mitre').difference(hard).intersection(walk.buffer(-.4).buffer(.45)).intersection(MARQUES); LIGHT or lay('kerb', only(kerb), pave, 'kerb')
    lay('hill', steep(), S, 'bank')
    for g, h in ((BESIDE.intersection(ABOVE).difference(kerb), UP), (BESIDE.difference(ABOVE).difference(kerb), DOWN)):      # cut along the scarp, or triangles lean across it
        lay('lane', g.difference(MARQUES), h, 'lane'); lay('sett', g.intersection(hard).intersection(MARQUES), h, 'sett road'); lay('calcada', g.intersection(walk).intersection(MARQUES), lambda x, y, h=h: h(x, y) + pave(x, y) - S(x, y), 'pavement')
    for i, l, area in stairs(): flight(l, area, f'stair {i}')
    seen = OUT.difference(union([g for _, g, _, _ in LAYER[1:]])); gaps = [q for q in polys(seen.difference(seen.buffer(-.15).buffer(.16))) if q.difference(street.buffer(.2)).area < .01]      # where two street surfaces miss each other by a centimetre, the yard under them stood up as a wall of 2 m (terrace at (483, -8))
    if gaps: lay('lane', only(union(gaps).buffer(.004, join_style='mitre')), S, 'lane'); print(len(gaps), 'gaps between street surfaces closed')
if __name__ == '__main__':
    layers(); main()
    if not LIGHT:      # rail on the scarp, posts every 1.9 m, as far as it is higher than .6 m; nobody walks through it
        t = np.arange(.3, SCARP.length, 1.9); p = np.array([SCARP.offset_curve(-.12).interpolate(v).coords[0] for v in t]); z = UP(*p.T); q = np.cumprod(z - DOWN(*p.T) > .6) > 0; R = np.c_[p, z][q].round(2).tolist(); RAILS.append(R)
        w = json.loads((HERE / 'cache/walls.json').read_text()); (HERE / 'cache/walls.json').write_text(json.dumps(w + [[*a[:2], *b[:2], min(a[2], b[2]) - .5, max(a[2], b[2]) + .95, 'rail'] for a, b in [*zip(R, R[1:]), *zip(R[1:], R)]]))
    if not LIGHT: (HERE / 'cache/plan.json').write_text(json.dumps(dict(rails=RAILS, steps=STEPS, scarp=list(SCARP.coords)))); print(len(RAILS), 'rails', len(STEPS), 'steps')
    elif not VIEW:      # the same floor for the helpers of parts/alfama/rows.py, with the simple city's ground round it: the outer fronts stand on that
        d = np.load(HERE / 'cache/floor.npz'); far = ~shapely.contains_xy(OUT, *X[:, :, :2].mean(1).T); n = np.array([str(a) for a in d['mats']])[d['M']]; n[np.isin(n, ('yard', 'hill'))] = 'yard'
        np.savez_compressed(HERE / 'cache/floors.npz', T=np.concatenate([d['V'][d['F']], X[far]]), M=np.concatenate([n, np.where(np.isin(np.array(KINDS)[K[far]], ('block', 'green')), 'yard', 'street')]))
