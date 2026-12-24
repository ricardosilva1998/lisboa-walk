# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cuts this place out of the finished ground plan of Cais do Sodré at x -465, where its paving changes kind: cache/ground.npz, data/places.json, data/houses.json, place.json.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio python parts/ribeira_das_naus/seam.py            (after parts/cais_do_sodre: plan.py, houses.py, places.py)
--west also writes the other half to parts/cais_do_sodre/cache/west/: only for that session. --check only looks at what is written, 20 s"""
from scipy.spatial import cKDTree
import json, pathlib, sys
import numpy as np, shapely
from shapely.geometry import Polygon, box
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; CDS = HERE.parent / 'cais_do_sodre'; sys.path[:0] = [str(CDS), str(ROOT / 'far'), str(ROOT / 'tools')]
import plan as P, tiles
from height import height
GROUND = CDS / 'cache/ground.whole.npz'      # copy of parts/cais_do_sodre/cache/ground.npz of 23 December 18:39 (kerb and beach already meet Praça do Comércio), so that work there does not move ours
X = -465.; WHOLE = CDS / 'cache/whole'; TRAM = ('tram_pole', 'arm')                                   # the wires hang from pole to pole: all of them stay with Cais do Sodré
RING = P.RING
# trees of the avenue beside the small dock, plain green balls in the simple city: x, y, z, height
AVENUE = [(-201.3, -748.0, -6.1, 7.9), (-206.5, -747.8, -6.1, 7.0), (-201.0, -733.8, -6.0, 7.3), (-206.2, -732.7, -6.1, 6.0), (-200.8, -723.7, -6.0, 7.9), (-206.0, -722.8, -6.0, 6.4), (-200.6, -713.6, -5.9, 9.8), (-205.8, -712.9, -6.0, 5.5),
    (-200.4, -703.6, -5.9, 7.2), (-205.6, -703.0, -5.9, 8.4), (-200.2, -693.5, -5.9, 8.9), (-205.4, -693.2, -5.9, 7.3), (-200.0, -683.4, -5.9, 7.2), (-205.2, -683.3, -5.9, 7.1)]
def want(p):
    """Height of the walkway round the small dock: the laser's, looked up at least 2.4 m from the water (the scan mixes wall and paving at the edge)."""
    pt = shapely.points(p); n = shapely.get_coordinates(shapely.line_interpolate_point(RING.exterior, shapely.line_locate_point(RING.exterior, pt))); d = np.hypot(*(p - n).T); u = np.where(d[:, None] > .02, (p - n) / np.maximum(d, .02)[:, None], 0)
    flat = d <= .02; e = n[flat] - np.array(RING.centroid.coords[0]); u[flat] = e / np.hypot(*e.T)[:, None]; look = lambda k: np.nanmedian([height(*(n + u * np.maximum(d, k)[:, None] + o).T)[0] for o in ((0, 0), (.6, 0), (-.6, 0), (0, .6), (0, -.6))], 0)
    z = look(2.4)
    for k in (4., 6.): z = np.where(z < -8.1, look(k), z)      # in the corners 2.4 m out is water again
    return z, d
def no_pits(v):
    """Points (n, 3) of the walkway on the north side of the small dock: never lower than its line there. In both corners the scan has the water (-8), which made pits of up to 1.4 m."""
    v = v.copy(); q = (v[:, 1] > -763) & (shapely.distance(RING, shapely.points(v[:, :2])) < 4.5); v[q, 2] = np.maximum(v[q, 2], np.interp(v[q, 0], (-180, -172, -130, -124), (-6.75, -6.6, -6.95, -7.05))); return v
def level(T, K):
    """The simple city's ground slopes down to the water there; in photo p701 and in the scan the walkway is level up to an upright wall."""
    for a in (.35, 2.4, 5., 9.): T, K = P.cut(T, K, RING.buffer(a))
    T = T.copy(); q = shapely.distance(RING, shapely.points(T[:, :, :2])).min(1) < 9; v = T[q].reshape(-1, 3); z, d = want(v[:, :2]); w = np.clip((9 - d) / 4, 0, 1) * np.isfinite(z); v[:, 2] += w * (np.where(np.isfinite(z), z, 0) - v[:, 2]); T[q] = no_pits(v).reshape(-1, 3, 3); return T, K
EDGE = -190.6; SOUTH, FOOT, NORTH, HEAD = -802.3, -798.2, -757., -753.8      # the retaining wall's line; steps down from the road; slope up at the north end (laser scan, photo p737)
def sunk(T, K):
    """The square west of the small dock is level up to an upright wall, and the walk beside the water lies 0.2 to 1.4 m lower (laser, photo p737). The simple city has one long slope there, dark because it faces away from the sun, and a hollow of 1.3 m north of it."""
    zone = box(-210, SOUTH, -178, -749.5).difference(RING); b = T[:, :, :2]; near = (b.max(1) > (-211, SOUTH - 1)).all(1) & (b.min(1) < (-178, -748)).all(1); rest = T[~near], K[~near]; T, K = P.cut(T[near], K[near], zone)      # only what lies there: a cut looks at every triangle
    for a in (-206, -202, -198, -194, EDGE, -188.6, -186, -183, -181, -179.3): T, K = P.cut(T, K, box(-210, SOUTH, a, -749.5).difference(RING))
    for b in (FOOT, *range(-796, -757, 2), NORTH, HEAD, -751.5): T, K = P.cut(T, K, box(-210, SOUTH, -178, b).difference(RING))
    c = T.mean(1); q = shapely.contains_xy(zone, c[:, 0], c[:, 1]); low = c[q, 0] > EDGE; old = T[q].reshape(-1, 3); x, y = old[:, 0], old[:, 1]; low = np.repeat(low, 3); near_x = np.minimum(x, -181.7)      # as want(): 2.4 m from the water
    O = np.array(((0, 0), (.6, 0), (-.6, 0), (0, .6), (0, -.6))); ask = np.array([(np.minimum(x, -192.2), y), (np.maximum(near_x, -188.6), np.clip(y, FOOT, NORTH)), (near_x, np.maximum(y, HEAD))]); up, down, head = np.nanmedian(height(*(ask[:, :, None] + O[None, :, :, None].transpose(0, 2, 1, 3)).transpose(1, 0, 2, 3).reshape(2, -1))[0].reshape(3, 5, -1), 1)      # one look-up for all: each one reads the whole scan
    w = np.clip((x + 210) / 4, 0, 1) * np.clip((y - SOUTH) / 4, 0, 1) * np.clip((-749.5 - y) / 2, 0, 1); top = old[:, 2] + w * (up - old[:, 2])
    foot = tiles.heights(T, np.c_[np.minimum(x, -179.4), np.full(len(x), SOUTH - .01)]); head = old[:, 2] + np.clip((-749.5 - y) / 2, 0, 1) * (head - old[:, 2]) * (y >= HEAD) + (head - old[:, 2]) * (y < HEAD)
    s, n = np.clip((FOOT - y) / (FOOT - SOUTH), 0, 1), np.clip((y - NORTH) / (HEAD - NORTH), 0, 1); deep = down * (1 - s - n) + np.where(s > 0, foot, 0) * s + head * n
    z = np.where(low, deep, top); z = old[:, 2] + (z - old[:, 2]) * (1 - np.clip((y + 764) / 4, 0, 1) * (1 - np.clip((-178 - x) / 3, 0, 1))); assert np.isfinite(z).all(), int((~np.isfinite(z)).sum()); T = T.copy(); T[q, :, 2] = z.reshape(-1, 3); T[q] = no_pits(T[q].reshape(-1, 3)).reshape(-1, 3, 3); return np.concatenate([rest[0], welded(T)]), np.concatenate([rest[1], K])
def welded(T):
    """On the lower walk corners a hand apart get one height (the laser's grain stood as ledges of 5 cm), and a corner in the middle of a neighbour's edge gets that edge's height, so no slit opens."""
    v = T.reshape(-1, 3).copy(); r = np.flatnonzero((v[:, 0] > EDGE + .1) & (v[:, 1] > SOUTH + .3) & (v[:, 1] < NORTH - .3)); near = cKDTree(v[r, :2] / .3)
    for _ in range(3): z = v[r, 2]; v[r, 2] = [z[n].mean() for n in near.query_ball_point(v[r, :2] / .3, 1)]
    for _ in range(3):
        e = v.reshape(-1, 3, 3)[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2, 3); L = shapely.linestrings(e[:, :, :2]); i, j = shapely.STRtree(L).query(shapely.points(v[:, :2]), 'dwithin', .004); d = e[j, 1, :2] - e[j, 0, :2]; l = np.hypot(*d.T); t = ((v[i, :2] - e[j, 0, :2]) * d).sum(1) / np.maximum(l, 1e-6) ** 2
        z = e[j, 0, 2] + t * (e[j, 1, 2] - e[j, 0, 2]); o = (t * l > .01) & ((1 - t) * l > .01) & (abs(z - v[i, 2]) < .12); v[i[o], 2] = z[o]      # not across a kerb or the wall
    return v.reshape(-1, 3, 3)
def brink(coast, cz, T):
    """The quay wall west of the small dock ends exactly at the finished ground: one piece from each of its corners to the next. (With the old heights a strip of paving hung free over the water, 24 December.)"""
    a, b = np.array(RING.exterior.coords)[[0, -2]]; line = shapely.LineString((a, b)); assert abs(a[1] + 805.4) < .1 and abs(b[1] + 759.2) < .1; m = (coast[:, :2] + coast[:, 2:]) / 2; r = (shapely.distance(line, shapely.points(m)) < .05) & (m[:, 1] > a[1] + .1) & (m[:, 1] < b[1] - .1)
    v = T.reshape(-1, 3); v = v[shapely.distance(line, shapely.points(v[:, :2])) < .02]; v = v[np.unique(v[:, 1].round(2), return_index=True)[1]]; assert v[0, 1] < a[1] + .05 and v[-1, 1] > b[1] - .05 and np.diff(v[:, 1]).max() < 4, (v[0], v[-1], np.diff(v[:, 1]).max())
    s = shapely.get_coordinates(shapely.LineString(v[:, 1:]).simplify(.004)); v = np.c_[np.interp(s[:, 0], v[:, 1], v[:, 0]), s]
    return np.r_[coast[~r], np.c_[v[:-1, :2], v[1:, :2]]], np.r_[cz[~r], np.c_[v[:-1, 2], v[1:, 2]]]
def wedge():
    """The simple city's ground between our outline and the walkway north of the small dock (113 m2): two wedges of it ran down to the wall, with steps of up to 37 cm beside our level paving. -> triangles, kinds (the same numbers as ours)"""
    T, K = tiles.read((-205, -812, -112, -735))[:2]; c = T.mean(1); S = shapely.make_valid(shapely.polygons(T[:, :, :2])); J = json.loads((WHOLE / 'place.json').read_text())
    q = (c[:, 1] > -757) & (c[:, 0] > -160) & (shapely.distance(RING, S) < 4.5) & ~shapely.contains_xy(Polygon(J['outline']), c[:, 0], c[:, 1]) | (abs(c[:, 1] + 749.5) < 7) & (c[:, 0] > -127) & (c[:, 0] < -123) & (shapely.area(S) < 10) & ~shapely.contains_xy(Polygon(J['outline']), c[:, 0], c[:, 1])
    a = shapely.area(S[q]).sum(); assert 100 < a < 125, a; T = T[q].astype(float); e = Polygon(J['outline']).exterior; v = T.reshape(-1, 3); p = shapely.points(v[:, :2]); n = shapely.get_coordinates(shapely.line_interpolate_point(e, shapely.line_locate_point(e, p))); r = (np.hypot(*(n - v[:, :2]).T) < .03) & (v[:, 1] < -744.5); v[r, :2] = n[r]; return v.reshape(-1, 3, 3), K[q]      # our edge runs up to 1 cm beside theirs
GAPS = (-539, -551, -528, -541), (-590, -531, -579, -518)      # no floor there, up to the house walls (found by Ground); the strip at x -740, y -783 to -757 lies in the ferry's outline
def mend(T, K, k, outline):
    """Cais do Sodré only: floor in GAPS; and the ground beside the platforms level again (x -744 to -730, y -662 to -647): the scan of 2024 has a building pit there, up to 9 m deep, and the simple city took a dip of 2 m from it. Our year is 2022."""
    for a in (-742, -738, -734, -730): T, K = pocket(T, K, a)
    T = T.copy(); v = T.reshape(-1, 3); q = (v[:, 0] > -750) & (v[:, 0] < -727) & (v[:, 1] > -665) & (v[:, 1] < -645); s, n = (tiles.heights(T, np.c_[np.clip(v[q, 0], x, -729), np.full(q.sum(), y)]) for x, y in ((-742, -666.), (-739.5, -644.))); w = np.clip((v[q, 1] + 665) / 20, 0, 1); level_ = np.maximum(s * (1 - w) + n * w, -6.65); assert np.isfinite(level_).all(); v[q, 2] = np.maximum(v[q, 2], level_); T = v.reshape(-1, 3, 3)
    P_ = shapely.polygons(T[:, :, :2]); A, B = [T], [K]
    for b in GAPS:
        b = box(*b).intersection(outline); q = shapely.intersects(P_, b.buffer(3)); g = b.difference(shapely.union_all(shapely.buffer(P_[q], .003))).buffer(.01); old = T[q & (K != k('stone'))].reshape(-1, 3); old = old[old[:, 2] > old[:, 2].max() - 1.5]      # no kerbs, whose feet lie deep, and not the street under the bridge
        for t in (t for p in getattr(g, 'geoms', [g]) if p.area > .02 for t in shapely.get_parts(shapely.constrained_delaunay_triangles(p.simplify(.01).segmentize(1.5)))):
            c = np.array(t.exterior.coords)[:3]; d = np.hypot(*(c[:, None] - old[None, :, :2]).transpose(2, 0, 1)); i = np.argsort(d, 1)[:, :3]; w = 1 / (np.take_along_axis(d, i, 1) + .02) ** 2; A.append(np.c_[c, (old[i, 2] * w).sum(1) / w.sum(1)][None]); B.append(np.array([k('pavement')], K.dtype))
    return np.concatenate(A), np.concatenate(B)
def pocket(T, K, a):
    """New edges in the pit's box only, at x a and every 4 m across."""
    c = T[:, :, :2]; near = (c.max(1) > (-750, -666)).all(1) & (c.min(1) < (-727, -644)).all(1); X, Y = P.cut(T[near], K[near], box(-752, -668, a, -642))
    for y in (-665, -660, -655, -650, -645) if a == -742 else (): X, Y = P.cut(X, Y, box(-752, -668, -725, y))
    return np.concatenate([T[~near], X]), np.concatenate([K[~near], Y])
def side(west):
    G = dict(np.load(GROUND)); far = box(X, -2000, 2000, 2000) if west else box(-2000, -2000, X, 2000); mine = (lambda x: np.asarray(x) < X) if west else (lambda x: np.asarray(x) >= X); o = {}
    for t, k in (('T', 'K'), ('T0', 'K0')):
        T, K = P.split(G[t].astype(float), G[k], far)
        if not west: W, KW = wedge(); T, K = sunk(*level(np.concatenate([T, W]), np.r_[K, KW.astype(K.dtype)])); T = P.upright(T, K, [str(q) for q in G['kinds']].index)
        if west: T, K = mend(T, K, [str(q) for q in G['kinds']].index, Polygon(json.loads((CDS / 'place.json').read_text())['outline']))
        o[t], o[k] = T, K
    runs = [r[mine(r[:, 0])] for r in np.split(G['rails'], G['cuts'][:-1])]; runs = [r for r in runs if len(r) > 1]; o['rails'], o['cuts'] = np.concatenate(runs) if runs else np.zeros((0, 3)), np.cumsum([len(r) for r in runs])
    c = G['coast']; q = mine((c[:, 0] + c[:, 2]) / 2); o['coast'], cz = c[q], G['cz'][q].copy()
    if not west:
        m = (o['coast'][:, :2] + o['coast'][:, 2:]) / 2; r = shapely.distance(RING.exterior, shapely.points(m)) < .1; assert abs(shapely.length(shapely.linestrings(o['coast'][r].reshape(-1, 2, 2))).sum() - RING.length) < 1, r.sum()
        for j in (0, 1): e = o['coast'][r][:, 2 * j:2 * j + 2]; cz[r, j] = no_pits(np.c_[e, want(e)[0]])[:, 2]
        o['coast'], cz = brink(o['coast'], cz, o['T0'])
    o.update(cz=cz, kinds=G['kinds'], **{k: G[k] for k in (('wall_w', 'wall_w2', 'wall_e', 'wall_e2') if west else ('dock', 'slope', 'shore'))})
    S = json.loads((WHOLE / 'places.json').read_text()); S = {k: v if west and k in TRAM else [] if k in TRAM else [p for p in v if mine(p[0])] for k, v in S.items()}; H = [h for h in json.loads((WHOLE / 'houses.json').read_text()) if west or min(h['a'][0], h['b'][0]) > X + 9]      # the row at the seam stays west
    J = json.loads((WHOLE / 'place.json').read_text()); at, P.HERE = P.HERE, WHOLE; whole = P.filled().difference(far); P.HERE = at; g = max(getattr(whole, 'geoms', [whole]), key=lambda a: a.area); lost = whole.area - g.area; assert lost < 1 and not g.interiors, lost
    if not west: g = shapely.union_all([g.buffer(.004, join_style='mitre'), *shapely.polygons(wedge()[0][:, :, :2])]).buffer(-.004, join_style='mitre'); g = Polygon(max(getattr(g, 'geoms', [g]), key=lambda a: a.area).exterior)
    J['outline'], kept = P.notched(g, tiles.read(g.buffer(90).bounds)[2], json.loads((CDS / 'cache/rows.json').read_text())); print('keeps', kept); J['hide'] = [h for h in J['hide'] if mine(h[0][0])]
    if not west:
        n = 'ribeira_das_naus'; J.update(name='Ribeira das Naus', add='addRibeiraDasNaus', files=[f'{n}/far', f'{n}/floor', 'cais_do_sodre/trees_far', f'{n}/part', 'cais_do_sodre/trees_near']); J['hide'] += [[[x - .15, y - .15], [x + .15, y - .15], [x + .15, y + .15], [x - .15, y + .15]] for x, y, *_ in (*AVENUE, (-108.6, -772.5))]      # the last: the simple house w96315931, whole in navy.py
        S['poplar'] += [[x, y, z, 47. * i % 360, round(h / 8.5, 2)] for i, (x, y, z, h) in enumerate(AVENUE)]
    out = CDS if west else HERE; [(out / d).mkdir(parents=True, exist_ok=True) for d in ('cache', 'data')]
    np.savez_compressed(out / 'cache/ground.npz', **o); (out / 'data/places.json').write_text(json.dumps(S, separators=(',', ':'))); (out / 'data/houses.json').write_text(json.dumps(H, separators=(',', ':'))); (out / 'place.json').write_text(json.dumps(J, ensure_ascii=False))
    print('west' if west else 'east', 'triangles', len(o['T']), 'plain', len(o['T0']), 'rails', len(runs), 'coast', len(o['coast']), 'outline', len(J['outline']), round(g.area), 'm2, houses', len(H), {k: len(v) for k, v in S.items() if v}); return o
def check(E, W):
    """Both halves meet along x -465 at the same heights, and no ground is lost."""
    G = np.load(GROUND); area = lambda T: np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]).sum() / 2; a, b, c = area(G['T0'].astype(float)), area(E['T0']) - area(wedge()[0]), area(W['T0']); print('area', round(a), round(b), round(c), 'lost', round(a - b - c, 2)); assert abs(a - b - c) < 5
    y = np.arange(-822, -640, 1.); e, w = (tiles.heights(T, np.c_[np.full(len(y), X + o), y]) for T, o in ((E['T0'], .001), (W['T0'], -.001))); a, b = (tiles.heights(G['T0'].astype(float), np.c_[np.full(len(y), X + o), y]) for o in (.001, -.001)); d = np.abs((e - w) - (a - b));      # a kerb the uncut ground has there too is no fault
    print('seam', int(np.isfinite(d).sum()), 'points, largest step', round(float(np.nanmax(d)), 3)); assert np.nanmax(d) < .02
    q = np.array(RING.buffer(.5).exterior.segmentize(3).coords); z = tiles.heights(E['T0'], q); print('dock edge', np.round(z, 1).tolist())
if __name__ == '__main__':
    if '--pits' in sys.argv:      # only no_pits(), on the ground that is there
        f = HERE / 'cache/ground.npz'; G = dict(np.load(f)); r = shapely.distance(RING.exterior, shapely.points((G['coast'][:, :2] + G['coast'][:, 2:]) / 2)) < .1
        for t in ('T', 'T0'): G[t] = no_pits(G[t].reshape(-1, 3)).reshape(-1, 3, 3)
        for j in (0, 1): G['cz'][r, j] = no_pits(np.c_[G['coast'][r][:, 2 * j:2 * j + 2], G['cz'][r, j]])[:, 2]
        np.savez_compressed(f, **G); print('pits filled'); sys.exit()
    if '--check' not in sys.argv: side(False)
    if '--west' in sys.argv: side(True)
    G = np.load(GROUND); check(np.load(HERE / 'cache/ground.npz'), dict(T0=P.split(G['T0'].astype(float), G['K0'], box(X, -2000, 2000, 2000))[0]))
