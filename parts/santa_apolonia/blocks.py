# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The houses of our ground that are neither row, station nor museum, and the backs of the row houses (rows.js leaves them blank): yellow blocks on the slope behind the row, river warehouses with saw-tooth roof, Edificio Norte -> blocks.glb, blocks_far.glb, data/blocks.json (walls to bump into), shots/07-blocks.jpg.
Outline, ground, roof and top from the city (data/city.json); warehouses after photos 122, 177, 680 and the laser: gables 12.6 m, valley -1.2, ridge 1.6. Windows are by rule.   Run like floors.py, after it."""
import json, math
import numpy as np, shapely
from shapely import LineString, Point, Polygon, box
from floors import GATE, ME, OUT, YARD, height
from kit import Front, Model, tri, write
CITY = json.loads((ME / 'data/city.json').read_text())['houses']; FRONTS = {}
for h in json.loads((ME / 'data/houses.json').read_text()): FRONTS.setdefault(h['id'].split('_')[0], []).append(h)
NOT = {'2901704001001', '2901704023001', '3600903001001', '3600906063001', '3600906064001'}      # station (two halves), museum, dock
SHED = {'2901705021001', '2901705010001', '2901705009001', '2901705018001', '2901705015001', '2901705006001'}; WHITE = (.70, .69, .66); TILE = (.95, .80, .72)
ROOFED = {r['id'][1:]: r for r in json.loads((ME / 'data/roofs.json').read_text())}      # houses of the row with roof and party walls from the roofs session (parts/roofs/make.py); near.js draws them, we only add the back walls with windows
def party(i, a, b):
    """Is this wall a party wall of the roof list, which draws it itself?"""
    r = ROOFED.get(i); m = Point(*((a + b) / 2)); return bool(r) and min((LineString([p, q]).distance(m), s) for p, q, s in zip(r['ring'], r['ring'][1:] + r['ring'][:1], r['sides']))[1] in 'pgw'
def big(g): return max(g.geoms, key=lambda q: q.area) if hasattr(g, 'geoms') else g
def tile(m, t, col=TILE):      # rows of tiles run down the slope
    t = np.array(t); n = np.cross(t[1] - t[0], t[2] - t[0]); t = t if n[2] > 0 else t[::-1]; n = np.cross(t[1] - t[0], t[2] - t[0]); L = np.linalg.norm(n)
    if L < 1e-6: return
    n /= L; g = n[:2] / (np.hypot(*n[:2]) + 1e-9) if np.hypot(*n[:2]) > .02 else np.array((1., 0)); u = np.array((-g[1], g[0])); m.tris('clay', [t], col, np.c_[t[:, :2] @ u, (t[:, :2] @ g) / max(n[2], .2)][None] / .9)
def hip(m, p, z0, z1):
    """Roof over an outline: rises from the eave inwards, flat where it reaches the top."""
    d = shapely.maximum_inscribed_circle(p).length * .97; d = min(d, max((z1 - z0) / .45, .5)); q = p.buffer(.35, join_style='mitre'); steps = [-.35, d / 2, d]; z = lambda v: z0 + (z1 - z0) * v / d
    rings = [q, *(p.buffer(-v, join_style='mitre') for v in steps[1:])]
    for a, b, u, v in zip(rings, rings[1:], steps, steps[1:]):
        for t in tri(a.difference(b)): tile(m, [[x, y, z(v) if b.distance(Point(x, y)) < .01 else z(u)] for x, y in t])
    for t in tri(rings[-1]): tile(m, [[x, y, z1] for x, y in t])
def windows(f, i, z0, z1, col, r, wide=1.05, shed=False):
    H = []; n = int((f.L - .8) / (3.4 if not shed else 4.2)); k = max(1, int((z1 - .5 - z0) / 3.1)); s = f.L / max(n, 1)
    for a in range(n):
        for b in range(k):
            c, z = s * (a + .5), z0 + b * (z1 - .4 - z0) / k; door = b == 0 and (a + i) % 4 == 1; w = (1.6 if shed else wide) / 2; H.append([(c - w, z + (.05 if door else .95)), (c + w, z + (.05 if door else .95)), (c + w, z + 2.45), (c - w, z + 2.45)])
    f.wall('plaster', z0 - 3, z1, H, col, .16, rcol=(.55, .53, .47))
    if f.m.light: return
    for h in H: f.surround('stone', h, .13, .035); f.bars('plain', h, 2, 3, -.1, .06, (.70, .70, .68) if r.random() < .7 else (.10, .16, .12))
def shed(m, p, walls):
    """Gables side by side along the avenue; ridges run from the avenue to the river."""
    r = np.array(shapely.geometry.polygon.orient(big(p.minimum_rotated_rectangle)).exterior.coords); u = np.array((.84, .54)); u /= np.hypot(*u); v = np.array((-u[1], u[0])); c = np.array(p.centroid.coords[0]); a, b = ((r - c) @ u).min(), ((r - c) @ u).max(); e, g = ((r - c) @ v).min(), ((r - c) @ v).max(); n = max(1, round((b - a) / 12.6)); s = (b - a) / n; W = lambda x, y, z: (*(c + u * x + v * y), z); lo, hi = -1.2, 1.6; G = min((height(*(c + u * x + v * y)) or (-6.3,))[0] for x in (a, b) for y in (e, g))
    wall = BRICK if p.centroid.x > 1470 else WHITE
    for i in range(n):
        x0, x1 = a + s * i, a + s * (i + 1); xm = (x0 + x1) / 2
        for y, q in ((e, 1), (g, -1)):      # gable ends; q 1: the river side
            f = Front(m, W(x0 if q > 0 else x1, y, 0)[:2], W(x1 if q > 0 else x0, y, 0)[:2]); door = [(s / 2 - 2.6, G + .02), (s / 2 + 2.6, G + .02), (s / 2 + 2.6, G + 3.6), (s / 2 - 2.6, G + 3.6)]; H = [door, *([(t - .9, G + 1.1), (t + .9, G + 1.1), (t + .9, G + 3.3), (t - .9, G + 3.3)] for t in (1.7, s - 1.7))]; top = [(s / 2 - .8, -.55), (s / 2 + .8, -.55), (s / 2 + .8, .55), (s / 2 - .8, .55)]
            f.wall('plaster', G - 1, hi, [*H, top], wall, .2, Polygon([(0, G - 1), (s, G - 1), (s, lo), (s / 2, hi), (0, lo)]))
            if not m.light: [f.bars('plain', h, k, l, -.14, .07, (.16, .17, .18)) for h, k, l in ((door, 4, 3), (H[1], 2, 2), (H[2], 2, 2), (top, 2, 1))]; f.box('plain', 0, s, G + 3.85, G + 4.0, 0, .12, (.45, .45, .44), ends=False)
        for q in ([W(x0 - .02, e - .5, lo), W(xm, e - .5, hi), W(xm, g + .5, hi), W(x0 - .02, g + .5, lo)], [W(xm, e - .5, hi), W(x1 + .02, e - .5, lo), W(x1 + .02, g + .5, lo), W(xm, g + .5, hi)]): tile(m, [q[0], q[1], q[2]]); tile(m, [q[0], q[2], q[3]]); d = [(x, y, z - .14) for x, y, z in q]; m.quad('plain', *d[::-1], col=(.60, .58, .54)); [m.quad('plain', *w_, col=(.62, .60, .56)) for w_ in ((d[0], d[1], q[1], q[0]), (d[2], d[3], q[3], q[2]))]
    for x, q in ((a, -1), (b, 1)): f = Front(m, W(x, g if q < 0 else e, 0)[:2], W(x, e if q < 0 else g, 0)[:2]); windows(f, 0, G, lo, wall, R, shed=True)
    ring = [W(a, e, 0)[:2], W(a, g, 0)[:2], W(b, g, 0)[:2], W(b, e, 0)[:2]]; walls += [(p_, q_, G - 1, hi) for p_, q_ in zip(ring, ring[1:] + ring[:1])]
SAND = (.70, .62, .47), (.72, .68, .58), (.64, .53, .37), (.68, .60, .50)      # houses on the slope, photo 177 (evening light taken off)
BRICK = (.34, .085, .065)      # the eastern warehouses, photo 680
R = np.random.default_rng(5)
def make(light):
    global R
    m, walls, made = Model(light), [], []; R = np.random.default_rng(5); polys = [(h['id'], Polygon(h['ring']).buffer(0), h) for h in CITY]; tree = shapely.STRtree([p for _, p, _ in polys])
    for no, (i, p, h) in enumerate(polys):
        p = shapely.geometry.polygon.orient(big(p.simplify(.35)))
        if i in NOT or i not in FRONTS and not OUT.contains(p.centroid) or p.area < 25 or h['top'] - h['ground'] < 2: continue
        made.append((i, p))
        if i in SHED: shed(m, p, walls); continue
        rise = h['top'] - h['roof']; flat = rise < .6 or i in ('3600906065001', '2901705002001'); eave = h['roof'] - (0 if flat else .35 * min(rise, 4)); top = min(h['top'], eave + 4.5); slope_ = p.centroid.y > -430 and p.centroid.x < 1420; col = np.array(SAND[no % 4] if slope_ else ((.70, .67, .60), (.66, .55, .40), (.60, .40, .33), WHITE)[no % 4]) * R.uniform(.92, 1.06); col = np.array(WHITE) if i.startswith('2901705') or i == '3600906065001' else col; q = np.array(p.exterior.coords); row = FRONTS.get(i, ())
        if row: eave = min(h_['top'] for h_ in row) - .05; col = np.array(SAND[no % 4] if slope_ and p.area > 200 else (.62, .59, .52)) * R.uniform(.92, 1.06); lines = [(np.array(h_['a']), np.array(h_['b']), h_.get('deep', 11)) for h_ in row]
        for k, (a, b) in enumerate(zip(q, q[1:])):
            if row and any(LineString([u, v]).distance(Point(*((a + b) / 2))) < .9 and abs(np.cross((*(v - u), 0), (*(b - a), 0))[2]) < .25 * math.dist(u, v) * math.dist(a, b) for u, v, _ in lines): continue      # the street side stands in the row
            L = math.dist(a, b); o = np.array((b[1] - a[1], a[0] - b[0])) / max(L, 1e-6); g = [z[0] for t in (.1, .5, .9) if (z := height(*(a + (b - a) * t + o * .4)))]; z0 = max(g) if g else h['ground']; f = Front(m, a, b); c = Point(*((a + b) / 2 + o * .8)); shut = any(polys[j][0] != i and polys[j][2]['top'] > z0 + 3 for j in tree.query(c, 'intersects')); walls.append((b, a, min(g or [z0]) - 1.5, eave)); assert L < .3 or not p.contains(Point(*((a + b) / 2 + o * .03))), 'free side of a wall is not free'
            if party(i, a, b): continue
            if L < 2.4 or shut or eave - z0 < 2.6: f.wall('plaster', min(g or [z0]) - 3, eave, (), tuple(col))
            else: windows(f, k + no, z0, eave, tuple(col), R)
            if not light and L > .5: f.box('stone', 0, L, eave - .22, eave, 0, .16, (.62, .59, .52), ends=False)
        if i in ROOFED: pass
        elif row:      # what the 11 m deep row houses leave open
            left = p
            for u, v, d in lines: w_ = np.array((u[1] - v[1], v[0] - u[0])) / math.dist(u, v) * (d - .3); left = left.difference(Polygon([u, v, v + w_, u + w_]).buffer(.01))
            for g_ in getattr(left, 'geoms', [left]): g_.geom_type == 'Polygon' and g_.area > 6 and (hip(m, g_, eave, min(top, eave + 2.5)) if shapely.maximum_inscribed_circle(g_).length > 1.2 else m.flat('plain', g_, eave, (.42, .40, .37)))
        elif flat: m.flat('plain', p, eave + .02, (.42, .40, .37))
        else: hip(m, p, eave, top)
    return m, walls, made
def museum():
    """Walls of the Museu Militar: its outline without the yard and the 3 m passage of the east gate, clockwise, so the free side is on the left. The door of the west block is closed."""
    a, b, c, d = np.array(GATE); q = 4 * (a - d) / np.linalg.norm(a - d); p = Polygon(next(h['ring'] for h in CITY if h['id'] == '3600903001001')).buffer(0).simplify(.25).difference(shapely.union_all([YARD, Polygon([a + q, b + q, c - q / 8, d - q / 8])])); p = shapely.geometry.polygon.orient(big(p), -1); assert not p.interiors, 'the gate is shut'; r = list(p.exterior.coords); return [(a, b, -8, 6) for a, b in zip(r, r[1:])]
BUST = (1163.83, -506.57)      # bust_place.py; faces the street
def bust(m):
    """Marble bust west of the museum (photo 230); model from the statues session, copied to data/."""
    d = np.load(ME / f"data/bust{'_far' if m.light else ''}.npz"); a = math.radians(262); r = np.array(((math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1))); m.tris('plain', (d['v'] @ r + (*BUST, height(*BUST)[0]))[d['f']], d['col'][d['f']], nor=(d['n'] @ r)[d['f']])
if __name__ == '__main__':
    for light, f in ((True, 'blocks_far.glb'), (False, 'blocks.glb')): m, walls, made = make(light); bust(m); write(ME / f, {'blocks': m}, pictures=not light, prefix='blocks_'); print(f, m.count(), round((ME / f).stat().st_size / 1e6, 2), 'MB', len(m.p), 'draws')
    walls += museum(); (ME / 'data/blocks.json').write_text(json.dumps(dict(walls=[[*(round(float(v), 2) for v in (*a, *b, z0, z1))] for a, b, z0, z1 in walls]), separators=(',', ':'))); print(len(made), 'houses', len(walls), 'walls')
