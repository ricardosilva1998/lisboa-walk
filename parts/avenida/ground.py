# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The floor of the avenue as triangles, all sections at once: cache/ground.npz (for build.py) and cache/height.npz (floor height every half metre).
uv run -q --with numpy --with shapely --with scipy --with triangle --with pillow python parts/avenida/ground.py"""
import functools, importlib.util, json, math, pathlib, sys
import numpy as np, shapely, shapely.affinity, triangle
from scipy import ndimage as nd
from shapely import LineString, MultiPoint, Point, Polygon, box, unary_union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE))
from plan import CUTS, GAPS, plinths, KERB, S1, parts, plan, side, su, xy
sys.path.append(str(ROOT / 'parts/calcada_square/kit')); import kit
LABELS = 'asphalt sett field rosette ribbon kerb pit edge bed grass rim water bridge paint weir join band black marques ship'.split(); L = {n: i for i, n in enumerate(LABELS)}
HS, HU, STEP = -110., -125., .5                     # height.npz: corner and step of the grid
def graded(s, u):
    """The simple city's ground (far/ground.py, 1 m grid)."""
    global _g
    if '_g' not in globals(): m = np.load(ROOT / 'far/cache/graded.npz'); _g = m['z'], *CORNER
    a, X0, Y0 = _g; x, y = xy(s, u); fx, fy = x - X0, y - Y0; i, j = fx.astype(int), fy.astype(int); p, q = fx - i, fy - j
    return (a[j, i] * (1 - p) + a[j, i + 1] * p) * (1 - q) + (a[j + 1, i] * (1 - p) + a[j + 1, i + 1] * p) * q
def corner():
    """Where the simple city's grid begins, as in far/ground.py (its folder has another map.py, so it is loaded under its own name)."""
    import subprocess; r = subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, "far"); import ground as g; print(g.X0, g.Y0)'], cwd=ROOT, capture_output=True, text=True, check=True); return tuple(map(int, r.stdout.split()))
def heights(p):
    """Road level everywhere: the simple city's, bridged over the ponds (it digs them out) and calmed away from the outline."""
    s, u = np.meshgrid(np.arange(HS, S1 + 12, STEP), np.arange(HU, 126, STEP), indexing='ij'); z = graded(s, u); hole = shapely.contains_xy(unary_union([p['ponds'].buffer(4.5), *p['north']['sunk'], TERRACE]), s, u)
    for i in np.flatnonzero(hole.any(1)): m = hole[i]; z[i, m] = np.interp(u[i, m], u[i, ~m], z[i, ~m])
    fault = shapely.contains_xy(unary_union(FAULTS), s, u); even = z.copy(); near = np.clip(nd.distance_transform_edt(shapely.contains_xy(p['region'], s, u)) * STEP / 5, 0, 1)
    for i in np.flatnonzero(fault.any(1)): m = fault[i]; even[i, m] = np.interp(u[i, m], u[i, ~m], z[i, ~m])
    z += (even - z) * near      # at the outline the city's own level stays
    z = meet(z, s, u); calm = nd.gaussian_filter(z, (5, 3)); inside = shapely.contains_xy(p['region'], s, u); w = np.clip((nd.distance_transform_edt(inside) * STEP - 2) / 5, 0, 1); return even_out(fit(meet(z + (calm - z) * w, s, u), s, u), inside)
def fit(z, s, u):
    """In narrow gaps the simple city draws its ground up to 1.7 m off its own height grid. data/edge.json (cache/edgefit.py): s, u, step to what it draws, along our outline; our level follows it, fading out over 4 m."""
    f = HERE / 'data/edge.json'
    if not f.exists(): return z
    e = np.array(json.loads(f.read_text())); from scipy.spatial import cKDTree; d, i = cKDTree(e[:, :2]).query(np.stack([s, u], -1), distance_upper_bound=4); ok = np.isfinite(d); return z + np.where(ok, e[np.where(ok, i, 0), 2] * np.clip(1 - d / 4, 0, 1), 0)
def even_out(z, inside):
    """A break in the ground becomes a slope: points more than 8 cm off the mean of the four points 1 m away move towards it. The outline, where the simple city begins, stays."""
    free = nd.binary_erosion(inside, iterations=2); z = z.copy(); four = np.zeros((5, 5)); four[[0, 4, 2, 2], [2, 2, 0, 4]] = .25
    for _ in range(600):
        d = np.where(free, nd.convolve(z, four, mode='nearest') - z, 0); far = np.abs(d) > .08
        if not far.any(): break
        z += np.where(nd.binary_dilation(far, iterations=2), d * .5, 0)
    return z
@functools.lru_cache(None)
def border():
    """Corners of the floor of Restauradores on y 405: x and road level (parts/restauradores/cache/floor.npz, written by its floor.py)."""
    d = np.load(ROOT / 'parts/restauradores/cache/floor.npz'); lab = d['labels']; up = {'asphalt': 0, 'sett': 0, 'paint': 0, 'grass': .09, 'pit': .085}; lift = np.array([up.get(str(lab[i]), .12) for i in d['k']])[:, None]; m = np.abs(d['xy'][..., 1] - 405) < .011; x, i = np.unique(d['xy'][..., 0][m].round(2), return_index=True); return x, (d['z'] - lift)[m][i]
def meet(z, s, u):
    """Our road level runs into that of Restauradores over the last 6 m before the border, y 405."""
    X, Z = border(); x, y = xy(s, u); k = np.clip(1 - (y - 405) / 6, 0, 1) * (y > 403) * (x > -213) * (x < -113.5); k = k * k * (3 - 2 * k); line = np.linspace(-213, -113.5, 400); a, b = su(line, np.full(400, 405.)); ours = grid(z)(a, b)
    return z + (np.interp(x, X, Z) - np.interp(x, line, ours)) * k
def grid(a):
    def f(s, u): i, j = np.clip((np.asarray(s) - HS) / STEP, 0, a.shape[0] - 1.001), np.clip((np.asarray(u) - HU) / STEP, 0, a.shape[1] - 1.001); I, J = i.astype(int), j.astype(int); p, q = i - I, j - J; return a[I, J] * (1 - p) * (1 - q) + a[I + 1, J] * p * (1 - q) + a[I, J + 1] * (1 - p) * q + a[I + 1, J + 1] * p * q
    return f
def crossings(p):
    """Zebra crossings: (middle line over the roadway, half width)."""
    out = []; kerbs = p['road']
    for v in p['M']['lines'].values():
        t = v['tags']
        if t.get('footway') != 'crossing' or 'crossing' not in t: continue
        g = LineString(v['pts']).intersection(kerbs)
        for q in shapely.get_parts(g):
            if q.geom_type == 'LineString' and 4 < q.length < 40: out.append((q, 1.9))
    return out
GLYPH = dict(B=[[(0, 0), (0, 2), (.7, 2), (1, 1.75), (1, 1.3), (.7, 1.05), (0, 1.05)], [(.7, 1.05), (1, .8), (1, .28), (.7, 0), (0, 0)]], U=[[(0, 2), (0, .3), (.28, 0), (.72, 0), (1, .3), (1, 2)]], S=[[(1, 1.7), (.75, 2), (.25, 2), (0, 1.72), (0, 1.3), (.25, 1.05), (.75, .95), (1, .7), (1, .3), (.75, 0), (.25, 0), (0, .3)]])
def marks():
    """BUS, and a bicycle further on, as one flat mark: x across the lane (middle 0), y in the direction of travel, metres (photos 11, 281)."""
    out = [LineString([((i - 1) * .62 + (x - .5) * .40, y) for x, y in l]).buffer(.055, cap_style='flat', join_style='mitre') for i, c in enumerate('BUS') for l in GLYPH[c]]
    ring_ = lambda x: shapely.affinity.translate(shapely.affinity.scale(Point(0, 0).buffer(1, 5), .27, .46), x, 4.5); out += [ring_(x).difference(shapely.affinity.scale(ring_(x), .72, .80)) for x in (-.45, .45)]
    out += [LineString([(x, y) for x, y in l]).buffer(.035, cap_style='square', join_style='mitre') for l in ([(-.45, 4.5), (-.2, 5.35), (.25, 5.35), (0, 4.5), (-.45, 4.5)], [(0, 4.5), (-.25, 5.6)], [(-.36, 5.6), (-.14, 5.6)], [(.45, 4.5), (.2, 5.75), (.38, 5.8)])]; return unary_union(out).simplify(.01)
def stripes(p, C):
    """White paint: zebras, lane lines of the middle roadway, stop lines."""
    out = []; clear = unary_union([q.buffer(w + 2.6, cap_style='flat') for q, w in C])
    for q, w in C:
        n = max(3, round(q.length / 1.0)); a, b = map(np.array, (q.coords[0], q.coords[-1])); d = (b - a) / q.length; m = np.array([-d[1], d[0]])
        for i in range(n): c = a + (b - a) * (i + .5) / n; out.append(Polygon([c - d * .25 - m * w, c + d * .25 - m * w, c + d * .25 + m * w, c - d * .25 + m * w]))
    pairs = [(w, e) for w in p['islands'] if w.centroid.y < 0 for e in p['islands'] if e.centroid.y > 0 and min(w.bounds[2], e.bounds[2]) - max(w.bounds[0], e.bounds[0]) > 40]
    for w, e in pairs:
        (a, b, _), (c, d, _) = side(w, True), side(e, False); s0, s1 = max(w.bounds[0], e.bounds[0]) + 2, min(w.bounds[2], e.bounds[2]) - 2; f = lambda s, t: (s, a + b * s + (c + d * s - a - b * s) * t / 15.4); long = lambda t, x, y, h=.06: Polygon([f(x, t - h), f(y, t - h), f(y, t + h), f(x, t + h)])
        for t in (9.2, 9.42): out += [long(t, x, x + 8) for x in np.arange(s0, s1 - 8, 8)]
        for t, on, off in ((3.2, 2, 2), (6.2, 3, 5), (12.4, 2, 2)): out += [long(t, x, x + on, .07) for x in np.arange(s0, s1 - on, on + off)]
        for t, way in ((13.95, 1), (1.65, -1)):     # the two bus lanes, beside the kerbs
            for x in np.arange(s0 + (16 if way > 0 else 40), s1 - 22, 62): out.append(shapely.transform(MARK, lambda v: np.array([f(x + way * y, t + way * o) for o, y in v])))
        for q, h in C:                              # stop lines: traffic keeps right
            x = q.centroid.x
            if abs(q.coords[0][0] - q.coords[-1][0]) < 3 and s0 < x < s1 and abs(q.centroid.y - f(x, 7.7)[1]) < 3: out += [Polygon([f(x + h + 1.2, .4), f(x + h + 1.6, .4), f(x + h + 1.6, 9), f(x + h + 1.2, 9)]), Polygon([f(x - h - 1.6, 9.6), f(x - h - 1.2, 9.6), f(x - h - 1.2, 15), f(x - h - 1.6, 15)])]
    out += [LineString([g.interpolate(a), g.interpolate(a + 1.5), g.interpolate(a + 3)]).buffer(.07, cap_style='flat') for w in p['north']['lanes'] for g in shapely.get_parts(w) for a in np.arange(1, g.length - 3, 8)]
    lines = [q for q in out[sum(max(3, round(q.length)) for q, _ in C):] if not q.intersects(clear.buffer(-1.3))]; return unary_union([*out[:sum(max(3, round(q.length)) for q, _ in C)], *lines]).intersection(p['road'].buffer(-.12))
def ring(s, u, r, n=18): return Polygon([(s + r * math.cos(a), u + r * math.sin(a)) for a in (np.arange(n) + .5) * math.tau / n])
MARK = marks()
def layers(p, C):
    """[(label, area)]: later ones lie over earlier ones."""
    up, road = p['up'], p['road']; ends = unary_union(p['islands']); out = [('asphalt', road.difference(p['sett'])), ('sett', p['sett']), ('field', up)]; paths = []
    for w in p['paths']:
        if p['islands'][w['island']].bounds[0] < -60: continue
        h = 5 * w['half'] / 3.25; f = lambda s, o: (s, w['a'] + w['b'] * s + o); a, b = w['s0'], w['s1']; paths.append(Polygon([f(a, -h), f(b, -h), f(b, h), f(a, h)]).intersection(p['islands'][w['island']]))
        ends = ends.difference(box(a - .5, -60, b + .5, 0) if w['sg'] < 0 else box(a - .5, 0, b + .5, 60))
    c = p['north']['centre']; black, cells = ring_paving(p)
    out += [('black', black.intersection(c)), *[(kit.CELLS[n][0], q.intersection(c)) for n, q, _ in cells], ('ribbon', ends.buffer(-.01)), *[('rosette', q) for q in paths], ('kerb', up.intersection(road.buffer(.42, join_style='mitre')))]
    wet = p['ponds']; dry = unary_union([p['beds'], p['grass']]).difference(up.boundary.buffer(.5)); bars = unary_union([box(a - .07, -60 if w else 0, a + .07, 0 if w else 60) for a, b, w in weirs(p)]).intersection(wet); rim = unary_union([wet.buffer(.27).difference(wet)]); wet = wet.difference(bars); out += [('edge', dry.buffer(.13, join_style='mitre').intersection(up)), ('bed', p['beds'].intersection(dry)), ('grass', p['grass'].intersection(dry)), ('rim', rim), ('weir', bars), ('water', wet)]
    out.append(('bridge', unary_union(BRIDGES)))
    first, line = p['first'], unary_union([p['beds'], p['grass'], p['ponds']]).difference(up.boundary.buffer(.5)); own = [Point(s, u) for s, u, _ in p['trees'] if first.contains(Point(s, u)) and not dry.contains(Point(s, u))]; cap = lambda e: Polygon([su(*q) for q in [(-144.78 - e, 404.9), (-139.55 + e, 404.9), *[(-142.2 + (2.55 + e) * math.cos(a), 405 + (.95 + e) * math.sin(a)) for a in np.linspace(0, math.pi, 15)]]]).intersection(up)      # the lawn of Restauradores ends 1 m inside our floor
    band = unary_union([road.buffer(.95, join_style='mitre').difference(road.buffer(.42, join_style='mitre')), line.buffer(.7).difference(line), cap(.7), *[ring(q.x, q.y, 1.65).difference(ring(q.x, q.y, 1.1)) for q in own]]).intersection(first); at = next(i for i, (n, _) in enumerate(out) if n == 'kerb'); out[at:at] = [('join', first), ('band', band)]      # as layers() in parts/restauradores/floor.py
    out += [('kerb', cap(.16)), ('grass', cap(0)), ('kerb', unary_union([ring(q.x, q.y, .95) for q in own]).intersection(up))]
    out.append(('pit', unary_union([*[ring(q.x, q.y, .78) for q in own], *[ring(s, u, .90) for s, u, _ in p['trees'] if not dry.contains(Point(s, u)) and not first.contains(Point(s, u))]]).intersection(up)))      # paving runs up to the open earth, no stone ring (photos 260, 262, 11)
    out.append(('paint', stripes(p, C))); return out
FAULTS = box(725, 8, 780, 31), box(282, -25, 309, -8), box(773, 24, 795, 49), box(983, 38, 1006, 60)      # a 24 m funnel, a 1 m hump and two hollows in the simple city's ground (laser); check with cache/pits.py
TERRACE = box(1037, -15, 1075, 13)                    # the monument's own floor (marques.py) stands on ours
BRIDGES = [box(66, 21.2, 68, 29.9), box(66, -20.6, 68, -11.1)]          # paved ways across the two long ponds
def pools(p):
    """Level water: each pond in steps of about 5 m along the slope: [(s from, s to, west side, height below the rim's lowest spot)]."""
    out = []
    for q in parts(p['ponds']):
        a, _, b, _ = q.bounds; n = max(1, round((b - a) / 5.5)); c = np.linspace(a, b, n + 1); out += [(c[i], c[i + 1], q.centroid.y < 0) for i in range(n)]
    return out
def weirs(p): P = pools(p); return [q for q in P if any(o[1] == q[0] and o[2] == q[2] for o in P)]      # low sills between two pools, none at a pond's end
def areas(g): return unary_union([q for q in shapely.get_parts(shapely.get_parts(g)) if q.geom_type == 'Polygon'])          # a mix of areas and stray lines has no boundary: its edges went missing
def segments(g): c, i = shapely.get_coordinates(shapely.get_parts(g), return_index=True); m = i[1:] == i[:-1]; return np.stack([c[:-1][m], c[1:][m]], 1)
LIGHT = ('asphalt', 'sett', 'field', 'bed', 'grass', 'water')       # what the light version keeps
def ring_paving(p):
    """The pattern round the monument (parts/calcada_square/kit, read from photo 756), laid in world axes, given in ours: (black lines, [(name, outline, world points -> picture coordinates)])."""
    m = p['north']['centre'].centroid; (x, y), (a, b) = xy(m.x, m.y), xy(m.x + 1, m.y); ours = lambda g: shapely.transform(g, lambda q: np.stack(su(*q.T), -1)); black, cells = kit.marques(float(x), float(y), math.atan2(b - y, a - x)); out = []
    for q in cells: corners, uv = kit.cell(*q); out.append((q[0], ours(Polygon(corners)), uv))
    return ours(black), out
def main():
    p = plan(); H = heights(p); [build(p, H, light) for light in (True, False)]
def build(p, H, light):
    h = grid(H); C = crossings(p); step = 12. if light else 4.; Lay = [(n, areas(shapely.set_precision(g.simplify(.12) if light else g, .01))) for n, g in layers(p, C) if not g.is_empty and (not light or n in LIGHT)]; assert all(g.boundary is not None for _, g in Lay); hole = unary_union(p['stairs']).buffer(.02); area = p['region'].difference(hole); PO = pools(p)
    weir = [LineString([(a, -60), (a, 60)]) for a, _, _ in PO]; wet = p['ponds']
    lines = unary_union([area.boundary, *[g.boundary for _, g in Lay], *[w.intersection(wet) for w in weir], *[LineString([(c, -60), (c, 60)]).intersection(area) for c in CUTS[1:-1]], *[LineString([su(x, 404.9), su(x, 405.06)]).intersection(area) for x in border()[0] if -211.2 < x < -115.5]]); lines = shapely.segmentize(shapely.set_precision(lines, .01), 14 if light else 5)
    S = segments(unary_union(lines)); q = np.unique(np.round(S.reshape(-1, 2), 3), axis=0, return_inverse=True); V, I = q[0], q[1].reshape(-1, 2); I = I[I[:, 0] != I[:, 1]]
    gs, gu = np.meshgrid(np.arange(-100, S1, step), np.arange(-104, 104, step), indexing='ij'); G = np.c_[gs.ravel(), gu.ravel()]; tree = shapely.STRtree(shapely.linestrings(V[I])); near = np.zeros(len(G), bool); near[tree.query(shapely.points(G), 'dwithin', 1.2)[0]] = True; G = G[shapely.contains_xy(area, *G.T) & ~near]
    r = triangle.triangulate(dict(vertices=np.r_[V, G], segments=I), 'pQ'); v, f = r['vertices'], r['triangles']; c = v[f].mean(1); e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; area2 = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; f = np.where((area2 < 0)[:, None], f[:, ::-1], f); ok = shapely.contains_xy(area, *c.T) & (np.abs(area2) > 1e-6); f, c = f[ok], c[ok]
    k = np.full(len(f), -1)
    for n, g in Lay:
        for part in shapely.get_parts(g): shapely.prepare(part); a, b, d, e = part.bounds; m = np.flatnonzero((c[:, 0] >= a) & (c[:, 0] <= d) & (c[:, 1] >= b) & (c[:, 1] <= e)); k[m[shapely.contains_xy(part, *c[m].T)]] = L[n]
    print('no label', (k < 0).sum()); k[k < 0] = L['field']      # slivers between two outlines
    ramp = unary_union([q.buffer(w + 1.3, cap_style='square') for q, w in C]); mid = unary_union([q.buffer(w, cap_style='square') for q, w in C]); shapely.prepare(mid); drop = np.clip(1 - shapely.distance(mid, shapely.points(v)) / 1.3, 0, 1)
    base = h(*v.T); x, y = xy(*v.T); m = np.abs(y - 405) < .02; base[m] = np.interp(x[m], *border()); lift = np.zeros((len(f), 3)); up = ~np.isin(k, [L['asphalt'], L['sett'], L['paint']]); lift[up] = (KERB - .10 * drop[f[up]]); more = dict(pit=-.035, edge=.05, bed=.03, grass=.035, rim=.05, bridge=.03)
    for n, a in more.items(): lift[k == L[n]] += a
    z = base[f] + lift
    m = (k == L['grass']) & (xy(*c.T)[1] < 406.2); z[m] -= .065      # the lawn tip lies as low as theirs
    level = {}
    for a, b, west in PO:                           # water lies level, 8 cm under the lowest spot of its rim
        m = (k == L['water']) & (c[:, 0] > a) & (c[:, 0] < b) & ((c[:, 1] < 0) == west)
        if m.any(): level[a, west] = z[m] = base[f[m]].min() + KERB + .05 - .08
    for a, b, west in weirs(p): m = (k == L['weir']) & (abs(c[:, 0] - a) < .1) & ((c[:, 1] < 0) == west); z[m] = max(level[a, west], next(v for (o, w), v in level.items() if w == west and any(P_[0] == o and P_[1] == a and P_[2] == west for P_ in PO))) + .02      # the water runs over them
    sec = np.searchsorted(CUTS[1:-1], c[:, 0]); uv = tex_uv(p, v[f], k, c); e = .25; ds, du = (h(v[:, 0] + e, v[:, 1]) - h(v[:, 0] - e, v[:, 1])) / 2 / e, (h(v[:, 0], v[:, 1] + e) - h(v[:, 0], v[:, 1] - e)) / 2 / e; data = dict(su=v[f], z=z, k=k, uv=uv, slope=np.stack([ds, du], -1)[f], sec=sec, labels=LABELS)
    if light: np.savez_compressed(HERE / 'cache/ground_light.npz', **data); return print('light version', len(f), 'triangles')
    E = np.sort(np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2), 1); owner = np.repeat(np.arange(len(f)), 3); o = np.lexsort((E[:, 1], E[:, 0])); E, ow, co = E[o], owner[o], np.tile(np.arange(3), len(f))[o]; same = np.flatnonzero((E[1:] == E[:-1]).all(1)); W, WM, WC = [], [], []
    for i in same:                                  # upright faces where two neighbours differ in height
        t, q = ow[i], ow[i + 1]
        if k[t] == k[q] and k[t] != L['water']: continue
        a, b = E[i]; za, zb = (dict(zip(f[x], z[x])) for x in (t, q)); da, db = za[a] - zb[a], za[b] - zb[b]
        if max(abs(da), abs(db)) < .004: continue
        if da + db < 0: t, q, za, zb = q, t, zb, za
        j = list(f[t]).index(a); a, b = (a, b) if f[t][(j + 1) % 3] == b else (b, a)      # a to b runs round the higher face, so the wall looks outwards
        W.append([[*v[a], za[a]], [*v[a], zb[a]], [*v[b], zb[b]], [*v[b], za[b]]]); WM.append(k[t]); WC.append(k[q])
    W, WM = np.array(W), np.array(WM); WM = np.where(np.isin(WM, [L['field'], L['rosette'], L['ribbon'], L['join'], L['band'], L['black'], L['marques'], L['ship']]), L['kerb'], WM); WM = np.where(np.array(WC) == L['pit'], L['pit'], WM)
    wsec = np.searchsorted(CUTS[1:-1], W[..., 0].mean(1)); np.savez_compressed(HERE / 'cache/ground.npz', **data, walls=W, wk=WM, wsec=wsec); np.savez_compressed(HERE / 'cache/height.npz', z=H.astype('f4'), corner=[HS, HU, STEP])
    print('triangles', len(f), 'walls', len(W) * 2, 'per section', np.bincount(sec), {n: int((k == i).sum()) for n, i in L.items()}); assert np.abs(z.mean(1) - base[f].mean(1)).max() < 1.2
    out = [q for q in shapely.get_parts(p['region'].boundary)]; b = shapely.get_coordinates(shapely.segmentize(p['region'].exterior, 2)); d = np.abs(h(*b.T) - graded(*b.T)); print('at the outline, off the simple ground by at most', d.max().round(3))
    json.dump(dict(trees=p['trees'], paths=p['paths'], flights=p['flights'], gaps=GAPS, plinths=plinths(p['H']), stairs=[[list(map(float, q)) for q in s.exterior.coords[:4]] for s in p['stairs']], pools=[[float(a), float(b), bool(w)] for a, b, w in PO], crossings=[[*q.coords[0], *q.coords[-1], w] for q, w in C], outline=[list(map(float, xy(*q))) for q in p['region'].simplify(.05).exterior.coords]), open(HERE / 'cache/plan.json', 'w'))
def tex_uv(p, q, k, c):
    uv = np.stack([q[..., 1], q[..., 0]], -1).copy(); size = dict(asphalt=6, sett=4, field=3, ribbon=7, kerb=2, pit=2, edge=2, bed=2, grass=3, rim=2, weir=2, water=5, bridge=3, paint=2, black=3)
    for n, a in size.items(): uv[k == L[n]] /= a
    x, y = xy(q[..., 0], q[..., 1]); m = k == L['band']; uv[m] = np.stack([x, y], -1)[m] / 3; m = k == L['join']; x, y = x[m] + 125, y[m] - 405; uv[m] = np.stack([y * .9583 - x * .2858, x * .9583 + y * .2858], -1) / 7      # the same tile as south of the border
    for n, g, f in ring_paving(p)[1]: m = np.isin(k, [L['marques'], L['ship']]) & shapely.contains_xy(g, *c.T); uv[m] = f(np.stack(xy(q[m][..., 0], q[m][..., 1]), -1))
    for w in p['paths']:
        m = (k == L['rosette']) & (np.sign(c[:, 1] - 5) == w['sg']) & (np.abs(c[:, 1] - w['a'] - w['b'] * c[:, 0]) < 5 * w['half'] / 3.25 + .05) & (c[:, 0] > w['s0'] - .1) & (c[:, 0] < w['s1'] + .1)
        s, u = q[m][..., 0], q[m][..., 1]; uv[m] = np.stack([(u - w['a'] - w['b'] * s) / (10 * w['half'] / 3.25) + .5, (s - w['phase']) / w['step']], -1)
    m = k == L['kerb']                              # kerb stones run along the edge: across the picture = along the kerb
    if m.any():
        e = p['road'].boundary; line = [g for g in shapely.get_parts(e)]; t = shapely.STRtree(line); g = shapely.points(c[m]); near = t.query_nearest(g, all_matches=False)[1]; Q = q[m]; o = np.empty(Q.shape)
        for j in np.unique(near):
            i = np.flatnonzero(near == j); pt = shapely.points(Q[i]); a = shapely.line_locate_point(line[j], pt); mid = shapely.line_locate_point(line[j], shapely.points(c[m][i]))[:, None]; n = line[j].length; a = np.where(a - mid > n / 2, a - n, np.where(mid - a > n / 2, a + n, a)); o[i] = np.stack([a / 2, shapely.distance(line[j], pt) / 2], -1)
        uv[m] = o
    return uv
if __name__ == '__main__': CORNER = corner(); main()
