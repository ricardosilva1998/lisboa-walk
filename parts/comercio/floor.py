# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Floor of the square, river steps, quay wall and beach as plain meshes in project metres, and what a walker bumps into; no Blender. Lines from OpenStreetMap, heights from the laser scan (cache/, made by plan.py).
uv run -q --with shapely --with scipy --with numpy python parts/comercio/floor.py  -> cache/floor.npz (mesh), walk.json (outline, open edges, walls, posts), cache/floor.png (plan to look at)"""
import json, math, pathlib, sys
import numpy as np, shapely
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from weld import weld
from shapely.geometry import LineString, MultiLineString, Polygon, box as rect, Point
from shapely.ops import polygonize, unary_union
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from geo_ import Mesh, tris
D = {k: (t, L) for k, t, L in json.loads((HERE / 'cache/plan.json').read_text())}; L_ = np.load(HERE / 'cache/laser.npz')
OUT = Polygon([(-94.6, -592.6), (-52.4, -592.6), (-52.4, -607), (-38.4, -607), (17, -606.3), (17, -626.4), (36.4, -626.6), (36.4, -607.6), (106.6, -608), (106.6, -618.2), (130, -618.2), (130, -651.6), (161, -652.5), (161, -783.6), (138, -783.6), (138, -821.9), (106.2, -821.9), (106.2, -825.6), (46.6, -824.9), (46.6, -833), (44.5, -840), (37, -849.2), (31.5, -858), (28.7, -875), (13.2, -875), (11, -862), (4.6, -848.2), (-1.2, -840.3), (-2.6, -846.95), (-66, -846.95), (-66, -818.8), (-91.5, -818.8), (-91.5, -782.4), (-99, -782.4), (-99, -641.8), (-94.6, -641.6)])
def outer(k): return Polygon(max(polygonize(unary_union([LineString(l) for l in D[k][1] if len(l) > 1])), key=lambda p: p.envelope.area).exterior)          # the outer ring of an area, without its holes
# ---------------------------------------------------------------- level
def level():
    """Ground without houses, monument and quay edge, smoothed over 4 m; holes are filled from their rim."""
    g = L_['g'].astype(float); X, Y = np.meshgrid(L_['x'], L_['y']); bad = shapely.contains_xy(SOLID.buffer(1.2), X, Y) | shapely.contains_xy(Point(23.9, -740.8).buffer(11), X, Y) | (Y < -823) | ~np.isfinite(g); w = (~bad).astype(float); g = np.where(bad, 0, g); a = gaussian_filter(g * w, 8) / np.maximum(gaussian_filter(w, 8), 1e-9); b = gaussian_filter(g * w, 40) / np.maximum(gaussian_filter(w, 40), 1e-9); k = np.clip(gaussian_filter(w, 8) / .15, 0, 1); z = a * k + b * (1 - k)
    c, s = math.cos(math.radians(1)), math.sin(math.radians(1)); u, v = (X - 26.37) * c - (Y + 633.75) * s, (X - 26.37) * s + (Y + 633.75) * c; far = np.hypot(np.maximum(abs(u) - 16.5, 0), np.maximum(np.maximum(-4.3 - v, v - 8), 0)); k = np.clip(1 - far / 3, 0, 1); return z + (-6.36 - z) * k * k * (3 - 2 * k)          # level under the arch, a finger below its own floor (-6.335)
def sand():
    """The beach of the laser scan, smoothed over 1.5 m; the scan ends at the water (-10.3), from there it runs on down, 9 cm a metre. The terrace and its stairs do not count as sand."""
    g = L_['g'].astype(float); X, Y = np.meshgrid(L_['x'], L_['y']); stone_ = shapely.contains_xy(outer('w189781497').buffer(1.2), X, Y); wet = (Y < -826) & ~(g > -10.15) | stone_ & (Y < -842); ok = (Y < -825) & (X < 8) & np.isfinite(g) & ~wet & ~stone_ & (g < -7.6)
    i = distance_transform_edt(~ok, return_indices=True)[1]; z = np.where(ok, g, g[tuple(i)]); z = np.where(wet, np.minimum(z, -10.15) - .045 * distance_transform_edt(wet), z); return gaussian_filter(z, 3)
def S(x, y): return map_coordinates(SAND, [np.atleast_1d((L_['y'][0] - np.asarray(y, float)) * 2), np.atleast_1d((np.asarray(x, float) - L_['x'][0]) * 2)], order=1, mode='nearest')
def H(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); return map_coordinates(LEVEL, [np.atleast_1d((L_['y'][0] - y) * 2), np.atleast_1d((x - L_['x'][0]) * 2)], order=1, mode='nearest').reshape(x.shape)[()]
PILLAR = [k for k, (t, _) in D.items() if t.get('building') == 'pillar' or t.get('building:part') == 'pillar' or t.get('man_made') == 'pillar']
def covered(): return unary_union([outer(k) for k in ('r13979700', 'r13984064', 'r13984065', 'r13984807', 'r13984808')]).buffer(.05).difference(rect(123.12, -650, 140, -625)).difference(rect(-90, -650, -70.42, -625))          # behind the niches (wings.py) the arcade is built up
HOUSE = ['w96313048', 'r3282309', 'r1388351', 'w96315937', 'w96315896', 'w96315907', 'w96313047', 'r1388355', 'r275363', 'w41683195', 'w96315908', 'w96315948']
SOLID = unary_union([outer(k).buffer(.02) for k in HOUSE if k in D] + [rect(-99, -782.2, -76.4, -650), rect(129.5, -783.2, 161, -653.5)])
ARC = covered(); SOLID_ = SOLID.difference(ARC); LEVEL = level(); SAND = sand()
# ---------------------------------------------------------------- regions
KERB = .10
def regions():
    diamond = unary_union([outer(k).buffer(-.27, join_style=2) for k, (t, _) in D.items() if t.get('surface') == 'fine_gravel']); plat = outer('r9423812'); open_ = built()[2].buffer(.4).intersection(SOLID_); free = OUT.difference(SOLID_.difference(open_))          # open_: walkable in our arcades, though the map has a house there; without it one saw the river through the floor
    paved = unary_union([outer(k) for k in ('r12254055', 'r9599143', 'r12256097', 'r13373534', 'r9400381')]); tram = outer('w674709337')
    quay = LineString([(-200, -816.7), *D['w676939962'][1][0][1:], *D['w678710653'][1][0][::-1][1:], (200, -821.4)]); south = Polygon([*quay.coords, (200, -900), (-200, -900)]); cais = outer('w189781497').buffer(.4); deck = cais.intersection(rect(-20, -842, 60, -820)); wing = rect(-100, -900, 200, -824.4)
    R = {}; R['arcade'] = ARC.union(open_).intersection(free).difference(rect(16.0, -643.6, 36.5, -626.3)); left = free.difference(R['arcade'])
    def take(name, g): nonlocal left; R[name] = left.intersection(g); left = left.difference(g)
    take('pale', diamond.intersection(plat)); take('border', plat); take('slab', paved.union(tram)); lanes = rect(-60, -812.6, -43, -669).union(rect(92, -814, 110, -669)); take('beach', south.intersection(rect(-70, -900, -2.9, -824.2).union(rect(-2.9, -900, 12, -831.3))).difference(cais)); take('steps', cais.difference(rect(-20, -842, 60, -820)).union(rect(-2.9, -831.2, 6.2, -824.3)).union(rect(38.7, -831.7, 46.5, -824.4))); take('quay', south.intersection(rect(-200, -824.4, 200, -800)).union(deck)); take('river', rect(-200, -900, 200, -824.6)); take('strip', lanes.intersection(unary_union([rect(-61, y - .27, 111, y + .27) for y in np.arange(-808.5, -669, 13.55)]))); take('lane', lanes); take('road', rect(-200, -900, 200, -700)); take('sett', left); return R
LOW = dict(sett=KERB, road=KERB, lane=.03, strip=.03)
def pieces(g, cell):
    if g.is_empty: return
    a, b, c, d = g.bounds
    for i in range(math.floor(a / cell), math.ceil(c / cell)):
        for j in range(math.floor(b / cell), math.ceil(d / cell)):
            q = g.intersection(rect(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))
            for p in getattr(q, 'geoms', [q]):
                if p.geom_type == 'Polygon' and p.area > .02: yield p
def lay(m, g, mat, z, cell):
    g = g.simplify(.04).buffer(0)
    for p in pieces(g, cell):
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            c = np.array(t.exterior.coords)[:3]; p, q = c[1] - c[0], c[2] - c[0]; s = p[0] * q[1] - p[1] * q[0]; c = c if s > 0 else c[::-1]
            if abs(s) > .004: m.add([(x, y, zz) for (x, y), zz in zip(c, z(c[:, 0], c[:, 1]))], [[0, 1, 2]], mat)
def curb(m, high, low, drop, cell=4):
    """Upright faces and a stone edge where a higher floor meets a lower one."""
    line = high.buffer(-.05).boundary.intersection(low.buffer(.09))          # 5 cm under the higher floor: on its very edge a hairline of river showed between them
    line = shapely.ops.linemerge(line) if line.geom_type == 'MultiLineString' else line
    for l in getattr(line, 'geoms', [line]):
        if l.geom_type != 'LineString' or l.length < .3: continue
        c = np.array(l.simplify(.03).segmentize(cell).coords)
        for a, b in zip(c, c[1:]):
            q = (a + b) / 2 + np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a)) * .1; a, b = (a, b) if high.contains(Point(q)) else (b, a); za, zb = H(*a), H(*b); m.add([(*a, za - drop - .02), (*b, zb - drop - .02), (*b, zb), (*a, za)], [[0, 1, 2, 3]], 'slab')
# ---------------------------------------------------------------- river steps
YD, STEPS, COLS = -842.0, [], [(15.9, -872.2), (26.77, -872.4)]
_y, _z = YD, -7.42
while _y > -860: _y -= 1.02; _z -= .15; STEPS.append((_y, _z))           # long treads by the laser down to y -855, then on under the river at -10 (agreed with parts/river; the laser saw the water of its own day at -9.4)
while _y > -876: _y -= 1.75; _z -= .07; STEPS.append((_y, _z))
def stairs(m, g):
    """River steps, and the two short flights down to the beach at the sides of the deck."""
    main = g.intersection(rect(-10, -900, 60, -842)); y0, z0 = YD, -7.42
    for y1, z1 in STEPS:
        lay(m, main.intersection(rect(-10, y1, 60, y0)), 'steps', lambda x, y, z=z1: np.full(len(x), z), 60); s = main.intersection(LineString([(-10, y0 - .001), (60, y0 - .001)]))
        for l in getattr(s, 'geoms', [s]):
            if l.geom_type == 'LineString' and not l.is_empty: (a, _), (b, _) = l.coords[0], l.coords[-1]; a, b = min(a, b), max(a, b); m.add([(a, y0, z1), (b, y0, z1), (b, y0, z0), (a, y0, z0)], [[0, 1, 2, 3]], 'steps')
        y0, z0 = y1, z1
    for x0, d, ya, yb in ((6.2, -1, -831.2, -824.3), (38.7, 1, -831.7, -824.4)):
        z = float(H(x0, -822.5)); a = x0
        for i in range(12): b = a + d * .62; n = z - .155; xs = sorted((a, b)); m.add([(xs[0], ya, n), (xs[1], ya, n), (xs[1], yb, n), (xs[0], yb, n)], [[0, 1, 2, 3]], 'steps'); e = [(a, ya, n), (a, yb, n), (a, yb, z), (a, ya, z)]; m.add(e, [[0, 1, 2, 3] if d > 0 else [3, 2, 1, 0]], 'steps'); a, z = b, n
        m.add([(a, ya, -11.4), (a, yb, -11.4), (a, yb, z), (a, ya, z)], [[0, 1, 2, 3] if d > 0 else [3, 2, 1, 0]], 'steps')          # the last tread stands on something: east there is no sand under it
def skirt(m, line, top, foot, mat):
    """Upright wall under a line; its free side lies to the right of the walk from a to b."""
    c = np.array(line)
    for a, b in zip(c, c[1:]):
        L = [[foot, -9.8, -9.0, top(*q)] for q in (a, b)]; m.add([(*q, z) for q, l in zip((a, b), L) for z in l], [[i + 4, i + 5, i + 1, i] for i in range(3)], mat)          # heights where the wet foot begins and ends (build.wet)
def parapet(m, line, w, h, base, mat='quay'):
    """Low stone wall with a round-edged coping along a line; base(x, y) = floor beside it."""
    c = np.array(LineString(line).segmentize(6).coords); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; z = np.array([base(*p) for p in c]); prof = [(-w / 2, -.5), (-w / 2, h - .20), (-w / 2 - .06, h - .18), (-w / 2 - .06, h - .04), (-w / 2, h), (w / 2, h), (w / 2 + .06, h - .04), (w / 2 + .06, h - .18), (w / 2, h - .20), (w / 2, -.5)]
    G = [[(*(p + k * d), q + e) for p, k, q in zip(c, n, z)] for d, e in prof]
    for a, b in zip(G, G[1:]): m.add([*a, *b], [[i, i + 1, i + 1 + len(a), i + len(a)][::-1] for i in range(len(a) - 1)], mat)
    for i, s in ((0, 1), (-1, -1)): m.add([g[i] for g in G], [list(range(len(G)))[::s]], mat)
WALLW = [(-.52, -831.28), (-.28, -833.18), (.24, -835.66), (1.17, -838.55), (2.68, -841.62), (5.25, -845.19), (7.3, -847.25)]; WALLE = [(44.67, -832.08), (44.06, -835.14), (42.98, -838.3), (41.28, -841.72), (39.27, -844.48), (36.11, -848.01)]
def cais(m, cg):
    dk = lambda x, y: -7.25; parapet(m, WALLW, .62, .78, dk); parapet(m, WALLE, .62, .78, dk); parapet(m, [(7.3, -847.25), (11.65, -841.97)], .5, .62, lambda x, y: -7.42 - .15 * max(0, -842 - y)); parapet(m, [(36.11, -848.01), (31.45, -842.08)], .5, .62, lambda x, y: -7.42 - .15 * max(0, -842 - y)); parapet(m, [(6.2, -831.2), (-.52, -831.28)], .5, .78, dk); parapet(m, [(44.67, -832.08), (38.7, -831.7)], .5, .78, dk); parapet(m, [(6.7, -824.0), (-.8, -823.9)], .5, .78, H); parapet(m, [(45.37, -824.34), (37.2, -824.41)], .5, .78, H)
    parapet(m, [(105.9, -825.0), (45.5, -824.5)], .55, .48, H); parapet(m, [(-.8, -823.95), (-66, -824.0)], .5, .48, H); q = [*WALLE, (36.11, -848.01)]; bottom = -11.4
    s = [(p[0] - .3, p[1]) for p in WALLW]; e = [(p[0] + .3, p[1]) for p in WALLE]; skirt(m, s, lambda x, y: -7.2, bottom, 'quay'); skirt(m, [*e[::-1], (45., -831.9)], lambda x, y: -7.2, bottom, 'quay'); skirt(m, [(46.2, -824.7), (106.2, -825.3)], lambda x, y: float(H(x, -823)) + .1, bottom, 'quay'); skirt(m, [(-66, -824.25), (-.6, -824.2)], lambda x, y: float(H(x, -823)) + .1, bottom, 'quay')
    for l in ([(-.6, -824.2), (6.3, -824.2)], [(6.3, -831.2), (-.82, -831.28)], [(38.6, -824.35), (46.2, -824.4)], [(45., -831.9), (38.6, -831.75)]): skirt(m, l, lambda x, y: -7.3, bottom, 'quay')          # both sides of the two short flights: the river showed through
    ring = np.array(Polygon(cg.exterior).exterior.coords) if cg.geom_type == 'Polygon' else np.array(max(cg.geoms, key=lambda p: p.area).exterior.coords)
    zs = lambda y: -7.42 if y > YD else next((z for yy, z in STEPS if y >= yy), STEPS[-1][1]); lp = [(a, b) for a, b in zip(ring, ring[1:]) if min(a[1], b[1]) < -842.5]
    for a, b in lp:
        d = b[1] - a[1]; p = [a + t * (b - a) for t in sorted({0., 1., *((y - a[1]) / d for y, _ in STEPS if abs(d) > 1e-6 and 0 < (y - a[1]) / d < 1)})]          # cut at the edges of the treads, or a piece stands a step too high
        for u, v in zip(p, p[1:]): zz = zs((u[1] + v[1]) / 2) + .0; m.add([(*u, bottom), (*u, zz), (*v, zz), (*v, bottom)], [[0, 1, 2, 3]] if Polygon(cg.exterior if cg.geom_type == 'Polygon' else max(cg.geoms, key=lambda p: p.area).exterior).exterior.is_ccw is False else [[3, 2, 1, 0]], 'steps')
    for x, y in COLS:                                                                  # the two columns: block, shaft with a ring, neck and ball
        k = 22; prof = [(.62, -11.4), (.62, -10.6), (.52, -10.5), (.50, -9.6), (.485, -8.62), (.48, -8.33), (.42, -4.95), (.42, -4.86), (.50, -4.82), (.50, -4.66), (.44, -4.60), (.40, -4.38), (.20, -4.28), (.17, -4.14), (.24, -4.06), (.31, -4.0), (.375, -3.88), (.41, -3.68), (.395, -3.55), (.35, -3.43), (.28, -3.33), (.16, -3.265), (0, -3.25)]; a = np.linspace(0, math.tau, k + 1)[:-1]; V = [(x + r * math.cos(t), y + r * math.sin(t), z) for r, z in prof for t in a]; m.add(V, [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(len(prof) - 1) for j in range(k)], 'quay', True)
def beach(m, g):
    lay(m, rect(-66, -861, 9, -823.9), 'beach', S, 4)          # runs on under the terrace walls, the stairs and the water: no edge shows anywhere
def mesh(cell=12.):
    m = Mesh(); R = regions()
    near = shapely.affinity.rotate(rect(26.37 - 20, -633.75 - 5.5, 26.37 + 20, -633.75 + 8), -1, origin=(26.37, -633.75))          # level under the arch: small triangles, or they reach over it
    for k, g in R.items():
        if k in ('steps', 'beach', 'river') or g.is_empty: continue
        mat = dict(border='band', quay='slab', lane='sett', strip='slab', road='sett').get(k, k); z = (lambda x, y, d=LOW.get(k, 0): H(x, y) - d)
        if k == 'quay': z = lambda x, y: np.where(np.asarray(y) < -824.45, -7.25 - np.clip((-830 - np.asarray(y)) / 12, 0, 1) * .17, np.where((np.asarray(x) > -1) & (np.asarray(x) < 46), np.interp(-np.asarray(y), [821, 824.4], [0, 1]) * (-7.25 - H(x, y)) + H(x, y), H(x, y)))
        lay(m, g.difference(near), mat, z, cell); lay(m, g.intersection(near), mat, z, 2.5)
    high = unary_union([R[k] for k in ('slab', 'border', 'quay')]).buffer(.01)
    for k in ('sett', 'road', 'lane', 'strip'): curb(m, high, R[k], LOW[k])
    lay(m, rect(-92.1, -819.4, -91.4, -800).union(rect(-92.1, -819.4, -66, -818.7)), 'sett', lambda x, y: H(x, y) - KERB - .04, cell)          # runs on under the neighbour's edge at the river road: the river showed through where his ground lies higher
    stairs(m, R['steps']); cg = R['steps'].intersection(rect(-10, -900, 60, -842)); cais(m, cg); beach(m, R['beach'])
    # no slits where the fine patch under the arch meets the big cells (only there: elsewhere steps of 3 cm are meant)
    v = np.array(m.v, float); F = [f for f, k in zip(m.f, m.m) if k in ('arcade', 'slab') and (abs(v[list(f), 0] - 26.37) < 36).all() and (abs(v[list(f), 1] + 633) < 21).all()]
    while weld(v, F): pass
    m.v = [tuple(p) for p in v.tolist()]; return m, R
# ---------------------------------------------------------------- what stops a walker
def rim(g, z0, z1, out):
    """Edges of a solid as walls; the free side lies on the left from a to b."""
    for p in getattr(g, 'geoms', [g]):
        q = shapely.geometry.polygon.orient(p, -1)
        for r in [q.exterior, *q.interiors]:
            c = np.array(r.coords)
            for a, b in zip(c, c[1:]):
                if np.hypot(*(b - a)) > .05: out.append([*map(lambda v: round(float(v), 2), (*a, *b)), z0, z1])
def built():
    """(solid, area): the houses' ground plan as wings.py builds it, piers, back walls and mouths of the arcades included, and the area in which it replaces the map (which is up to 1.2 m off). The arch's stretch: its session's measurements, parts/arch/NOTES.md "Openings for walking"."""
    import wings as B
    solid, area, free = [], [], []; T, A, H_ = B.T, B.A, B.H; _, _, runs = B.layout()
    def on(f, o0, o1, y0, y1):
        a = math.radians(f.at(0)[3]); c, s = math.cos(a), math.sin(a); return Polygon([(f.p[0] + c * o - s * y, f.p[1] + s * o + c * y) for o, y in ((o0, y0), (o1, y0), (o1, y1), (o0, y1))])
    for f, y0, y1, p, kind in runs:
        if kind == 'front': solid.append(on(f, -9, 0, y0, y1)); area.append(on(f, -9, 2, y0, y1)); free.append(on(f, B.BACK, -T, y0 - .02, y1 + .02)); free += [on(f, -T - .1, 3, y0 + (i + .5) * p - A * p / B.P, y0 + (i + .5) * p + A * p / B.P) for i in range(round((y1 - y0) / p))]
        if kind == 'side': solid.append(on(f, -6, 0, y0, y1)); area.append(on(f, -6, 1.5, y0, y1))
        if kind == 'mouth':                                                                                                   # the corner: its square, the arcade running on through it and out into the side street
            f_, e, sg = min(((g, y, k) for g, u0, u1, _, q in runs if q == 'front' for y, k in ((u0, -1), (u1, 1))), key=lambda t: math.dist(t[0].at(t[1])[:2], f.at(0)[:2])); a = math.radians(f_.at(0)[3]); w = abs(-(f.p[0] - f_.p[0]) * math.sin(a) + (f.p[1] - f_.p[1]) * math.cos(a) - e) + .2; q = lambda o0, o1, u0, u1: on(f_, o0, o1, *sorted((e + sg * u0, e + sg * u1)))
            solid += [q(-9, 0, 0, w - .2), q(-1.19, .2, 0, w)]; area.append(q(-9, 2, 0, w + 1.5)); free += [q(B.BACK, -T, -.1, w - .2 - T), q(-1.19 - H_ - A, -1.19 - H_ + A, 0, w + 1)]
    for sg in (1, -1):
        r = lambda u0, u1, v0, v1: Polygon([(26.37 + sg * u * math.cos(C1) + v * math.sin(C1), -633.75 - sg * u * math.sin(C1) + v * math.cos(C1)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]); C1 = math.radians(1)
        solid.append(r(4.3, 16.5, -4.2, 2.5)); area.append(r(10.3, 16.5, -6, 2.5)); free += [r(-.1, 4.24, -9, 9), r(4.2, 10.1, -1.65, 1.45), r(10, 16.52, -2.95, 1.46), r(11.28, 14.42, -7, -2.9)]
    return unary_union(solid).difference(unary_union(free)), unary_union(area), unary_union(free)
def walk(R):
    import things
    W, P = [], []; top = 11.7; solid, area, free = built(); rim(SOLID_.difference(area).union(solid).difference(free).buffer(.03, join_style=2).buffer(-.03, join_style=2).intersection(OUT.buffer(2)).simplify(.02), -7.5, top, W)
    for k in PILLAR:
        q = outer(k); x, y = q.centroid.coords[0]
        if y > -830 and OUT.contains(Point(x, y)) and not area.contains(Point(x, y)): rim(q.convex_hull.simplify(.15).buffer(.06, join_style=2), -7.5, top, W)
    for l, z in ((WALLW, -6.4), (WALLE, -6.4), ([(6.2, -831.2), (-.52, -831.28)], -6.4), ([(44.67, -832.08), (38.7, -831.7)], -6.4), ([(6.7, -824), (-66, -824)], -6.2), ([(105.9, -825), (37.2, -824.4)], -6.0), ([(7.3, -847.25), (11.65, -841.97)], -6.7), ([(36.11, -848.01), (31.45, -842.08)], -6.7)): rim(LineString(l).buffer(.35, cap_style=2, join_style=2).simplify(.05), -12, z, W)
    ell = Polygon(D['w678975156'][1][0]) if len(D['w678975156'][1][0]) > 8 else Point(23.9, -740.8).buffer(9); rim(shapely.affinity.scale(Point(23.87, -740.78).buffer(1, 12), (ell.bounds[2] - ell.bounds[0]) / 2, (ell.bounds[3] - ell.bounds[1]) / 2), -7, -5.9, W)
    foot = R['steps'].intersection(rect(-10, -861.5, 60, -842)); foot = max(foot.geoms, key=lambda p: p.area) if foot.geom_type != 'Polygon' else foot; c = np.array(shapely.geometry.polygon.orient(foot, 1).exterior.coords)     # nobody walks off the steps into the river
    for a, b in zip(c, c[1:]):
        if (a[1] + b[1]) / 2 < -842.4: W.append([*map(lambda v: round(float(v), 2), (*a, *b)), -12, -7])
    rim(R['river'].union(R['beach'].intersection(rect(-2.9, -900, 12, -831))).buffer(-.03), -12, -5, W)          # nor sideways off the terrace
    gx, gy = np.meshgrid(np.arange(-66.5, -2, .5), np.arange(-847, -825, .5)); deep = (S(gx.ravel(), gy.ravel()) < -10.1).reshape(gx.shape); rim(unary_union([rect(x, y, x + .5, y + .5) for x, y in zip(gx[deep], gy[deep])]).buffer(.3).buffer(-.3).simplify(.3), -12, -8, W)          # nor from the beach into the river
    P += [[x, y, .6, -11, -3.3] for x, y in COLS]; P += things.posts(); b = OUT.boundary; edge = b.difference(SOLID.buffer(.3).difference(free)).intersection(rect(-120, -822, 170, -590).union(rect(-67, -835, -65, -824.4))); openings = [[round(v, 2) for p in l.coords for v in p] for l in (edge.geoms if edge.geom_type != 'LineString' else [edge])]
    seg = [[*o[i:i + 4]] for o in openings for i in range(0, len(o) - 2, 2)]; return dict(outline=[[round(v, 2) for v in p] for p in OUT.exterior.coords[:-1]], open=seg, walls=W, posts=P)
if __name__ == '__main__':
    sys.modules['floor'] = sys.modules['__main__']; import things          # one copy of this file, not two
    m, R = mesh(); print({k: round(g.area) for k, g in R.items()}, 'triangles', tris(m)); v = np.array(m.v); assert np.isfinite(v).all() and v[:, 2].max() < -3
    assert abs(sum(g.area for g in R.values()) - OUT.difference(SOLID_).area) < 400, 'part of the floor is missing'
    w = walk(R); p = [q for q in w['walls'] if abs(q[0] + 71.2) < 2 and abs(q[1] + 700) < 6][:4]; solid = built()[0]; assert all((c := Point((a + x) / 2 - (y - b) * .1, (b + y) / 2 + (x - a) * .1)) and OUT.contains(c) and not solid.contains(c) for a, b, x, y, *_ in p) and p, 'the free side is not on the left'; print(len(w['walls']), 'walls', len(w['open']), 'open edges', w['open']); (HERE / 'walk.json').write_text(json.dumps(w, separators=(',', ':')))
    t = things.things(m); print('things', tris(t))
    for f, m in (('floor', m), ('things', t), ('plain', things.plain(m))): np.savez_compressed(HERE / f'cache/{f}.npz', v=np.array(m.v), f=np.array([len(q) for q in m.f]), i=np.concatenate([np.array(q) for q in m.f]), m=np.array(m.m), s=np.array(m.s))
