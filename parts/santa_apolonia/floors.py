# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground: the simple city's own triangles inside the outline (so the border fits), star paving before the station cut in -> floor.glb (light, carries the walking), ground.glb (full), cache/floors.npz (T triangles, M material), shots/06-floor.jpg.
After every new build of the simple city's ground (drawn.py CITY names it) run again.   uv run -q --with numpy --with scipy --with shapely --with pillow python parts/santa_apolonia/floors.py"""
import json, math, os, pathlib, sys
from collections import Counter
import numpy as np, shapely
from PIL import Image, ImageDraw
from shapely import LineString, Point, Polygon, box
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'terreiro_do_trigo'))      # kit.py: triangles, GLB writer
from kit import MATS, Model, tri, write
ME = pathlib.Path(__file__).resolve().parent; ROOT = ME.parents[1]; sys.path.insert(0, str(ME))
import drawn, indoor, roads, stars
OUT = Polygon(json.loads((ME / 'place.json').read_text())['outline']); TEX = ROOT / 'parts/calcada_square/kit'
for k, f in (('calcada', 'white'), ('calcada_dark', 'black')): MATS[k] = ((1, 1, 1), .75, TEX / f'{f}_c.webp', TEX / f'{f}_n.webp', 3)      # not named white: ground/lay.js leaves such names out
MATS['ballast'] = MATS['yard'] = MATS['earth'] = MATS['lawn']; MATS['hallstone'] = MATS['halldark'] = ((1, 1, 1), .38, ME / 'tex/hall_c.webp', None, 1.6); MATS['marble'] = ((1, 1, 1), .22, ME / 'tex/marble_c.webp', None, 2.4)
A, B = np.array((1312.3, -439.2)), np.array((1338.4, -482.4)); E = float(np.hypot(*(B - A))); D = (B - A) / E; U = np.array((D[1], -D[0]))      # station.py's frame: y along the front, o out of it
world = lambda g: shapely.transform(g, lambda c: A + c[:, :1] * U + c[:, 1:] * D)
# inside the station: floor F, track pits between the map's platforms 3 (north), 4 (middle, 50 m long) and 5; laser: platforms -5.7, ballast -6.36
F, W_IN, MID = -5.68, (12.95, 37.52), [25.235 + 3.55 * k for k in range(-2, 3)]; STATION = box(-156, 0, 0, E)
_pl = {p['id']: Polygon(p['p']) for p in json.loads((ME / 'data/tracks.json').read_text())['platforms']}; CLEAR = shapely.union_all([*(LineString(t['p']).buffer(1.8, cap_style='flat') for t in json.loads((ME / 'data/tracks.json').read_text())['tracks']), *(box(-29, y - 1.8, -27.8, y + 1.8) for y in (20.34, 29.72))]); _open = lambda g, r=.15: g.buffer(-r, join_style='mitre').buffer(r, join_style='mitre').simplify(.02); _pl = {k: _open(p.difference(CLEAR)) for k, p in _pl.items()}; PIT = box(-156, 17, -27.8, 33).difference(shapely.union_all([_pl[98546670].buffer(.01), _pl[98546671].buffer(.01), box(-73.7, 21.9, -20, 27.55).difference(CLEAR)])); PIT = _open(PIT); PIT = max(PIT.geoms, key=lambda g: g.area) if PIT.geom_type != 'Polygon' else PIT
BASE = dict(asphalt='asphalt', lane='sett', sett='sett', path='calcada', pavement='calcada', square='calcada', quay='slab', green='lawn', block='yard', stone='kerb', steps='kerb', pool='lawn', rail='ballast', ballast='ballast')
STAR = box(-1, -30, 110, 90)      # frame of the station; the square in it gets wheels, pavement and path only right before the front
NEAR_ = box(-1, 0, 24, 51)
KIND = dict(marble='calcada', hallstone='calcada', halldark='calcada', earth='grass', asphalt='asphalt', calcada='calcada', calcada_dark='calcada', yard='loose', sett='sett', slab='calcada', lawn='grass', kerb='calcada', ballast='loose')
TINT = dict(marble=(1, 1, 1), hallstone=(1, 1, 1), halldark=(.05, .049, .05), earth=(.36, .37, .20), asphalt=(.95, .95, .97), calcada=(1, 1, 1), calcada_dark=(1, 1, 1), yard=(.62, .58, .50), sett=(1, 1, 1), slab=(.72, .71, .68), lawn=(.30, .42, .12), kerb=(.95, .93, .9), ballast=(.43, .55, .77))
FAR = dict(marble=(.45, .42, .37), hallstone=(.48, .42, .33), halldark=(.05, .05, .05), earth=(.13, .13, .07), asphalt=(.075, .076, .08), calcada=(.40, .385, .355), calcada_dark=(.07, .07, .075), yard=(.26, .25, .23), sett=(.17, .168, .16), slab=(.27, .265, .25), lawn=(.075, .11, .035), kerb=(.42, .40, .36), ballast=(.16, .145, .13))
ROOFED = -300.; PLAT = shapely.union_all([*(_pl[k].buffer(.01) for k in (98546666, 98546668, 98546670, 98546671, 843608137, 843608139)), box(-162.2, -.35, -156, 11.1), box(-164.6, 39.2, -156, 50.)]).difference(STATION).intersection(shapely.transform(OUT, lambda c: np.c_[(c - A) @ U, (c - A) @ D])); PLAT = _open(PLAT)      # platforms outside the hall, covered as far as o = ROOFED; the strips at the hall's end join them
def flat(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return n, np.abs(n[:, 2]) > .05 * np.linalg.norm(n, axis=1)
def flower(c=(-23.2, 25.235), R=3.4):
    """The large black flower in the hall's floor, photo 635."""
    from shapely import affinity
    c = np.array(c); line = [Point(c).buffer(R + .16).difference(Point(c).buffer(R - .16)), Point(c).buffer(.75).difference(Point(c).buffer(.58))]
    for k in range(12):
        w = np.pi / 12 - .012; r = R - .22; g = Polygon([(.82 * np.cos(w), -.82 * np.sin(w)), *((r * np.cos(v), r * np.sin(v)) for v in np.linspace(-w, w, 7)), (.82 * np.cos(w), .82 * np.sin(w))]); g = g.buffer(-.62).buffer(.62).union(g.intersection(box(0, -2, r - .9, 2))); g = affinity.translate(affinity.rotate(g, k * 30, (0, 0)), *c); line.append(g.difference(g.buffer(-.10)))      # petals side by side, round at the outer end
    return shapely.union_all(line)
def inside(put, land):
    rose = flower(); vest = box(-17.5, 15, -.3, 35.4); door = box(-1, 15.4, 1.2, 35.05)
    for g, z, m in ((vest.difference(door), F, 'marble'), (door, F, 'kerb'), (rose, F, 'halldark'), (PIT, -6.36, 'ballast'), (STATION.difference(shapely.union_all([vest, door, rose, PIT])), F, 'hallstone')):
        for v in tri(world(g)): put(np.c_[v, [z] * 3], m)
    for g in (PLAT.intersection(box(ROOFED, -20, 0, 90)), PLAT.intersection(box(-999, -20, ROOFED, 90))):
        for v in tri(world(g)): put(np.c_[v, [F] * 3], 'slab')
    for g in getattr(PLAT, 'geoms', [PLAT]):
        for r in (g.exterior, *g.interiors):
            c = np.array(r.coords)
            for a, b in zip(c, c[1:]):
                if min(a[0], b[0]) > -156.1: continue
                a, b = (A + v[0] * U + v[1] * D for v in (a, b)); h = (b - a) @ np.array(((0, 1), (-1, 0))); inner = g.contains(Point(*((np.array([(a + b) / 2 + .02 * h / np.linalg.norm(h)]) - A) @ np.c_[U, D])[0])); a, b = (a, b) if inner else (b, a); put(np.array([[*a, -6.6], [*b, -6.6], [*b, F]]), 'kerb', False); put(np.array([[*a, -6.6], [*b, F], [*a, F]]), 'kerb', False)
    q = np.array(shapely.geometry.polygon.orient(PIT).exterior.coords)
    _, y0, _, y1 = PIT.bounds; at = lambda o, y: A + o * U + y * D; e = [y for y in np.linspace(y0 - .4, y1 + .4, 17)]
    for a, b in zip(e, e[1:]): (p, h), (r, k) = ((at(-156, v), land(*at(-156.15, v))) for v in (a, b)); put(np.array([[*p, -6.7], [*r, -6.7], [*r, k]]), 'ballast', False); put(np.array([[*p, -6.7], [*r, k], [*p, h]]), 'ballast', False)      # the track bed outside lies 10 cm higher
    for a, b in zip(q, q[1:]):      # platform edges look into the pit
        if min(a[0], b[0]) < -155.9 and abs(a[0] - b[0]) < .1: continue
        a, b = (A + v[0] * U + v[1] * D for v in (a, b)); put(np.array([[*b, -6.4], [*a, -6.4], [*a, F]]), 'kerb'); put(np.array([[*b, -6.4], [*a, F], [*b, F]]), 'kerb')
# Museu Militar (measures from parts/museu_militar): yard behind the east gate, floor drawn there at -6.9, ours 2 cm over it; the passage slopes down to it from the pavement
YARD = Polygon([(1237.6, -448.8), (1255.4, -481.4), (1231.6, -497.4), (1211.2, -464.6)]); PORCH = Polygon([(1248.2, -499), (1251.0, -503.4), (1221.4, -522.6), (1218.6, -518.2)])      # pavement behind the museum's columns
GATE = (1256.2, -463.4), (1254.6, -460.8), (1246.57, -465.78), (1248.17, -468.38); GATEWAY = shapely.MultiPolygon([PORCH, Polygon([GATE[k] for k in (0, 1, 2, 3)])])      # two points outside, two 15 cm inside the yard
def court(put, z):
    """Yard and passage; z: height of the pavement at a point."""
    for v in tri(YARD): put(np.c_[v, [-6.88] * 3], 'calcada')
    a, b, c, d = (np.array((*p, h)) for p, h in zip(GATE, (z(*GATE[0]), z(*GATE[1]), -6.88, -6.88))); e = (a - d) * (1, 1, 0); e *= .03 / np.linalg.norm(e); a, b, c, d = a + e, b + e, c - e, d - e      # 3 cm over both seams, no gap to fall through
    for t in ((a, b, c), (a, c, d)): t = np.array(t); put(t if np.cross(t[1] - t[0], t[2] - t[0])[2] > 0 else t[::-1], 'calcada')
def frame(p, way=False): p = np.asarray(p, float); q = p[:, :2] if way else p[:, :2] - A; return np.c_[q @ U, q @ D, p[:, 2]]      # project metres -> station's frame; way: directions
_F = None
def height(x, y):
    """Highest floor at a point and its material, None outside."""
    global _F
    if _F is None: d = np.load(ME / 'cache/floors.npz'); T, M = d['T'].astype(float), d['M']; n, ok = flat(T); _F = T[ok], M[ok], n[ok], shapely.STRtree(shapely.polygons(T[ok][:, :, :2]))
    T, M, n, tree = _F; z = [(T[i][0, 2] - (n[i][0] * (x - T[i][0, 0]) + n[i][1] * (y - T[i][0, 1])) / n[i][2], M[i]) for i in tree.query(Point(x, y), 'intersects')]; return max(z) if z else None
def even(T, K, up):
    """Takes the waves out of the square (the laser hit shelter, canopy and buses): a calm surface through the roads, kerb steps kept, faded out over 10 m towards our streets."""
    q = T.reshape(-1, 3); f = np.c_[(q[:, :2] - A) @ U, (q[:, :2] - A) @ D]; area = box(-1, -4, 66, 62); near = shapely.contains_xy(area, *f.T); w = np.clip(shapely.distance(area.exterior, shapely.points(f)) / 10, 0, 1); w[f[:, 0] < 10] = np.clip(np.minimum(f[:, 1] + 4, 62 - f[:, 1])[f[:, 0] < 10] / 6, 0, 1); w *= near
    key = lambda v: (round(v[0], 2), round(v[1], 2), round(v[2], 3)); k = np.repeat(K, 3); u = np.repeat(up, 3); road = {key(v) for v in q[near & (k == 'asphalt')]}; low = np.array([key(v) in road for v in q])
    X = lambda f: np.stack([np.ones(len(f)), *(f[:, 0] ** a * f[:, 1] ** b / 60 ** (a + b) for a in range(5) for b in range(5 - a) if a + b)], 1)
    s = near & u; Z = q[s, 2] - np.where(low[s], 0, .10); pin = [(o, y, F) for o in (1.2, 2.5) for y in range(16, 36, 2)] + [(o, y, z) for o in (.5, 2) for y, z in ((1, -6.08), (4, -6.03), (7, -6.0), (43, -5.92), (46, -5.98), (49, -6.08))]; door = np.array(pin)[:, :2]; G_ = np.r_[X(f[s]), 8 * X(door)]; H = np.r_[Z, 8 * (np.array(pin)[:, 2] - .10)]; e = np.ones(len(H))      # pinned: laser along the front
    for _ in range(25): c = np.linalg.lstsq(G_ * e[:, None], H * e, rcond=None)[0]; r = np.abs(G_ @ c - H); e = np.where(np.arange(len(H)) < s.sum(), 1 / np.maximum(1, r / .06), 1)
    new = X(f) @ c + np.where(low, 0, np.where((k == 'stone'), .11, .10)); print('square evened: moved up to', round(float(np.abs((new - q[:, 2]) * w)[u].max()), 2), 'm, median', round(float(np.median(np.abs((new - q[:, 2]) * w)[near & u])), 3), 'at the doors', np.round(X(door)[:12] @ c + .1, 2).tolist()); q[:, 2] += (new - q[:, 2]) * w * (low | u | (k == 'stone'))
def settle(T, K, up):
    """The open ground beside the museum (roads.py lays most of it again): named paving, and its inside stretched calmly between its own borders (cars and trees gave the laser humps)."""
    c = T[..., :2].mean(1) - A; o, y = c @ U, c @ D; all_ = up & (K == 'block') & (o > 55) & (o < 165) & (y > -15) & (y < 50); s = all_ & (o < 150); at_, j = np.unique(np.round(T[s].reshape(-1, 3), 2), axis=0, return_inverse=True); j = j.reshape(-1, 3); e = np.sort(np.concatenate([j[:, [0, 1]], j[:, [1, 2]], j[:, [2, 0]]]), 1); e, n = np.unique(e, axis=0, return_counts=True); N = j.max() + 1; z = np.zeros(N); z[j.ravel()] = T[s].reshape(-1, 3)[:, 2]; old = z.copy(); museum = Polygon(next(h['ring'] for h in json.loads((ME / 'data/city.json').read_text())['houses'] if h['id'] == '3600903001001')).buffer(-.5); free = ~np.isin(np.arange(N), e[n == 1]) | shapely.contains_xy(museum, *at_[:, :2].T)      # under the building nothing holds the ground
    both = np.r_[e, e[:, ::-1]]; many = np.bincount(both[:, 0], minlength=N)
    for _ in range(400): z = np.where(free, np.bincount(both[:, 0], z[both[:, 1]], N) / many, z)
    t = T[s]; t[..., 2] = z[j]; T[s] = t; K[all_] = 'pavement'; print('beside the museum:', int(s.sum()), 'triangles,', int(free.sum()), 'points moved, up to', round(float(np.abs(z - old).max()), 2), 'm')
def corner(T, K):
    """At the river Terreiro do Trigo's floor runs down to the quay's agreed height, 10 cm within 9 m of our common corner: ours with it. The quay's own edge follows us (parts/quay/edge.js).
    FLAT=1: without the dip, for a package that has neither of the two: there it left a slit to the water (r33a, 24 December)."""
    if os.environ.get('FLAT'): return T, K
    c = np.array((1122, -734.5)); s = shapely.dwithin(shapely.polygons(T[..., :2]), Point(c), 9); k = np.unique(K, return_inverse=True); t, i = indoor.split(T[s], np.repeat(k[1][s, None, None], 3, 1).astype(float), longest=1.); t[..., 2] -= .102 * np.clip(1 - np.linalg.norm(t[..., :2] - c, axis=2) / 9, 0, 1); return np.concatenate([T[~s], t]), np.concatenate([K[~s], k[0][i[:, 0, 0].round().astype(int)]])
def main():
    T, K = drawn.tiles(OUT.bounds); m = T.mean(1); s = (m[:, 1] > -515) | (m[:, 2] < -2); T, K = T[s], K[s]      # the city's own raised gallery floated under ours (Ground, 24 December)
    x0, y0, x1, y1 = OUT.bounds; q = T[..., :2]; s = (q[..., 0].max(1) > x0) & (q[..., 0].min(1) < x1) & (q[..., 1].max(1) > y0) & (q[..., 1].min(1) < y1) & (np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-6); T, K = corner(T[s], K[s]); n, up = flat(T)
    even(T, K, up); settle(T, K, up); n, up = flat(T); P = np.array([Polygon(t[:, :2]) if u else LineString(t[:, :2]) for t, u in zip(T, up)]); museum = Polygon(next(h['ring'] for h in json.loads((ME / 'data/city.json').read_text())['houses'] if h['id'] == '3600903001001')); taken, laid = roads.lay(T, K, up, museum); own = shapely.union_all([taken, world(shapely.union_all([STATION, PLAT, box(-1, 15.4, 1.2, 35.05)])), YARD, Polygon(GATE)]); rest = OUT.difference(own); inn = shapely.contains(rest, P); cut = shapely.intersects(rest, P) & ~inn; black = world(stars.wheels(STAR).intersection(box(-9, -99, 50, 199)));      # not before the museum
    tree = shapely.STRtree(list(black.geoms)); bare = taken.buffer(.06); front_ = world(NEAR_); t_out, m_out, t_far, m_far = [], [], [], []
    def put(t, m, far=True, near=True):
        if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) < 1e-3 * max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[1]), np.linalg.norm(t[0] - t[2])): return      # thinner than 1 mm
        if near: t_out.append(t); m_out.append(m)
        if far: t_far.append(t); m_far.append(m)
    def give(p, i, m, far=True, near=True):
        h = lambda c: T[i][0, 2] - (n[i][0] * (c[:, 0] - T[i][0, 0]) + n[i][1] * (c[:, 1] - T[i][0, 1])) / n[i][2]
        for v in tri(p): put(np.c_[v, h(v)], m, far, near)
    for i in np.flatnonzero(inn | cut):
        m = BASE[K[i]]; far = K[i] != 'stone'      # kerb tops lie on paving that is there anyway
        if not up[i]:
            if shapely.contains_xy(rest, *(c := T[i][:, :2].mean(0))) and taken.distance(Point(*c)) > .03: put(T[i], 'kerb')
            continue
        p = P[i] if inn[i] else P[i].intersection(rest); p = p.difference(bare) if K[i] == 'stone' and bare.intersects(p) else p; w = [black.geoms[j] for j in tree.query(p, 'intersects')] if K[i] == 'square' or K[i] in ('pavement', 'path', 'quay') and front_.contains(p.representative_point()) else []; m = 'calcada' if w else 'earth' if m == 'yard' and abs(n[i][2]) < .97 * np.linalg.norm(n[i]) else m
        if w: w = shapely.union_all(w); give(p.intersection(w), i, 'calcada_dark', False); give(p.difference(w), i, m, False); give(p, i, m, True, False)      # no wheels from far
        elif inn[i]: put(T[i] if n[i][2] > 0 else T[i][::-1], m, far)
        else: give(p, i, m, far)
    def z(x, y): i = next(i for i in np.flatnonzero(up) if shapely.intersects(P[i], Point(x, y)) and K[i] != 'stone'); return T[i][0, 2] - (n[i][0] * (x - T[i][0, 0]) + n[i][1] * (y - T[i][0, 1])) / n[i][2]
    for t, m, far in laid: put(t, m, far)
    inside(put, z); court(put, z); T2, M2 = np.array(t_out), np.array(m_out); n2, up2 = flat(T2); floor_ = shapely.polygons(T2[up2 & (M2 != 'kerb')][:, :, :2]); got = shapely.area(floor_).sum(); whole = shapely.union_all(shapely.polygons(T2[up2][:, :, :2]), grid_size=.001).area; print(len(T2), 'triangles', dict(Counter(m_out))); print('ground m2', round(whole), 'of', round(OUT.area), 'without kerbs', round(got)); assert abs(whole / OUT.area - 1) < .002, 'holes'; assert got < OUT.area * 1.002, 'double ground'      # kerb stones lie on the paving
    m = T2.mean(1); assert not ((m[:, 1] < -515) & (m[:, 2] > -2)).any(), 'scrap of the raised gallery'
    np.savez_compressed(ME / 'cache/floors.npz', T=T2.astype('f4'), M=M2)
    F2, g2 = np.array(t_far), np.array(m_far); u = flat(F2)[1]; c = shapely.union_all(shapely.polygons(F2[u][:, :, :2]), grid_size=.001).area; assert abs(c / OUT.area - 1) < .002, f'holes in the light floor {c:.0f}'
    r = np.random.default_rng(3); W = r.normal(size=(7, 2)); W *= (2 * np.pi / 11 * r.uniform(.6, 1.8, 7) / np.linalg.norm(W, axis=1))[:, None]; ph = r.uniform(0, 6.28, 7); noise = lambda q: np.sin(q @ W.T + ph).sum(-1) / 2.6
    for fine, f in ((False, 'floor.glb'), (True, 'ground.glb')):
        m = Model(not fine); Tq, Mq = (T2, M2) if fine else (F2, g2)
        for k in sorted(set(Mq)):
            t = Tq[Mq == k]; room = shapely.contains_xy(world(STATION), *t[..., :2].mean(1).T) & fine; t = np.concatenate([t[~room], *indoor.split(t[room])]) if room.any() else t; under = shapely.intersects(shapely.polygons(t[..., :2]), GATEWAY) & fine; t = np.concatenate([t[~under], *indoor.split(t[under], longest=1.6)]) if under.any() else t; c = np.array((TINT if fine else FAR)[k]) * np.ones((len(t), 3, 1)); c = c * (1 + .09 * noise(t.reshape(-1, 3)[:, :2])).reshape(-1, 3, 1) if fine else c; c = c * indoor.factor(frame(t.reshape(-1, 3)), np.repeat(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) / np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)[:, None], 3, 0)).reshape(-1, 3, 3) * (indoor.porch(t.reshape(-1, 3)[:, :2]) * indoor.passage(t.reshape(-1, 3)[:, :2])).reshape(-1, 3, 1) if fine else c; m.tris(k if fine else 'floor_' + KIND[k], t, c)
        write(ME / f, {'floor': m}, pictures=fine, prefix='apolonia_'); print(f, m.count(), round((ME / f).stat().st_size / 1e6, 2), 'MB', len(m.p), 'draws')
    S = 2.6; im = Image.new('RGB', (1768, 1404), (40, 60, 80)); d = ImageDraw.Draw(im); col = {k: tuple(int(255 * min(1, v * 1.6) ** .45) for v in c) for k, c in FAR.items()}
    for t, k in zip(T2[up2], M2[up2]): d.polygon([((x - 1040) * S, (-220 - y) * S) for x, y, _ in t], fill=col[k])
    im.save(ME / 'shots/06-floor.jpg', quality=88); im.crop((560, 480, 860, 800)).resize((1200, 1280), 3).save(ME / 'cache/floor-square.jpg', quality=88)
if __name__ == '__main__': main()
