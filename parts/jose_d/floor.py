# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ground of jose_d -> floor.glb (carries the walking, always there), data/kerbs.json (kerb lines for cars and posts), cache/floor.png.
uv run -q --with numpy --with "shapely>=2.1" --with scipy --with triangle --with pillow python parts/jose_d/floor.py
Heights: the simple city's own street (its tiles), checked against the laser table of the brief: within 10 cm along the whole middle line. So our border has no step.
Kerbs: ours, not the map's: pavement west .75 m, east 1.25 m (photo 01, brief), at all four street ends they run into the map's kerbs over 6 m."""
import json, re, sys
import numpy as np, shapely, triangle
from scipy import ndimage as nd
from shapely import Polygon, LineString, Point
from shapely.ops import unary_union, linemerge
from plan import H, R, OUT, P, HOUSES, ground
sys.dont_write_bytecode = True; sys.path.append(str(R / 'parts/bairro_alto')); import glb; from glb import Glb, noise
KERB, STONE = .125, .17      # metres: kerb over the road (brief: 10 to 15 cm; the simple city's is 12.5), width of the kerb stone
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 1e-4]
lines = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and q.length > .02]
snap = lambda p: min(OUT, key=lambda q: np.hypot(q[0] - p[0], q[1] - p[1])) if min(np.hypot(q[0] - p[0], q[1] - p[1]) for q in OUT) < .16 else p
HOUSE = {k: Polygon([snap(q) for q in h['p']]).buffer(0) for k, h in HOUSES.items()}
built = unary_union([g.buffer(.03, join_style='mitre') for g in HOUSE.values()]).buffer(-.03, join_style='mitre')
# ---------- the middle line of the street (table of the brief), metres along it and beside it (west positive)
rows = [[c.strip() for c in l.strip('|').split('|')] for l in (R / 'docs/study/test/jose_one.md').read_text().splitlines() if re.match(r'\| \d+ \| -', l)]
MID = np.array([list(map(float, r[1].split(','))) for r in rows]); d0, d1 = MID[0] - MID[1], MID[-1] - MID[-2]
MID = np.concatenate([[MID[0] + d0 * 2, MID[0] + d0], MID, [MID[-1] + d1, MID[-1] + 2 * d1]]); L = LineString(MID); S0 = L.project(Point(*MID[2]))
def frame(p):      # points (n, 2) -> along, beside (west +)
    q = shapely.points(p); s = shapely.line_locate_point(L, q); a, b = (shapely.get_coordinates(shapely.line_interpolate_point(L, np.clip(s + d, 0, L.length))) for d in (-.6, .6)); t = b - a; t /= np.hypot(*t.T)[:, None]; m = (a + b) / 2; v = np.asarray(p) - shapely.get_coordinates(shapely.line_interpolate_point(L, s)); return s - S0, v[:, 1] * t[:, 0] - v[:, 0] * t[:, 1]
def spot(s, o): a, b, m = (np.array(L.interpolate(s + S0 + d).coords[0]) for d in (-.6, .6, 0)); t = (b - a) / np.hypot(*(b - a)); return m + np.array([-t[1], t[0]]) * o
# ---------- the simple city's ground
T, K = ground(); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = n[:, 2] > .2 * np.linalg.norm(n, axis=1) + 1e-6; T, K, n = T[up], K[up], n[up]; TP = shapely.polygons(T[:, :, :2]); tree = shapely.STRtree(TP)
def city(p, kinds=None):
    p = np.atleast_2d(p); i, j = tree.query(shapely.points(p), predicate='intersects'); z = np.full(len(p), np.nan)
    if kinds is not None: m = np.isin(K[j], kinds); i, j = i[m], j[m]
    np.fmax.at(z, i, T[j, 0, 2] - (n[j, 0] * (p[i, 0] - T[j, 0, 0]) + n[j, 1] * (p[i, 1] - T[j, 0, 1])) / n[j, 2]); return z
cityroad = unary_union([q.buffer(.004) for q in TP[np.isin(K, ['sett', 'asphalt'])]]).buffer(-.004).simplify(.01)
# ---------- kerb lines
def reach(s, side, area, inside):      # metres from the middle to the edge of an area
    ray = LineString([spot(s, 0), spot(s, 14 * side)]); g = ray.intersection(area); d = [Point(spot(s, 0)).distance(Point(c)) for q in getattr(g, 'geoms', [g]) for c in q.coords] if not g.is_empty else []
    return (max(d) if inside else min(d)) if d else np.nan
END = 94.2; ss = np.arange(0, END + .1, .5); smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); KERBS = {}
for side, name, wide, narrow in ((1, 'W', .75, .75), (-1, 'E', 1.25, 1.1)):
    wall = np.array([reach(s, side, built, False) for s in ss]); wall[(ss > 43.2) & (ss < 55)] = np.nan; wall[wall > 8] = np.nan; ok = np.isfinite(wall); wall = np.interp(ss, ss[ok], wall[ok])
    k = nd.gaussian_filter1d(wall - np.where(ss < 44, narrow, wide), 2, mode='nearest')
    first, last = (reach(s, side, cityroad, True) for s in (.3, END - .8)); a, b = smooth(ss / 7), smooth((END - ss) / 8); k = first * (1 - a) + k * a; KERBS[name] = last * (1 - b) + k * b
    print(name, 'kerb from the middle every 10 m', KERBS[name][::20].round(2), 'pavement', (wall - KERBS[name])[::20].round(2))
main = Polygon([spot(s, o) for s, o in zip(np.r_[-3, ss, END + 4], np.r_[KERBS['W'][0], KERBS['W'], KERBS['W'][-1]])] + [spot(s, -o) for s, o in list(zip(np.r_[-3, ss, END + 4], np.r_[KERBS['E'][0], KERBS['E'], KERBS['E'][-1]]))[::-1]]).buffer(0)
wedge = lambda side: Polygon([spot(40, 2 * side), spot(40, 25 * side), spot(60, 25 * side), spot(60, 2 * side)])
arms = cityroad.intersection(unary_union([wedge(1), wedge(-1)])).buffer(-.3).buffer(.3)
road = unary_union([main, arms]).buffer(1.7).buffer(-1.7).buffer(-.3).buffer(.3).difference(built.buffer(.45)).simplify(.012).intersection(P); road = max(polys(road), key=lambda g: g.area)
# the last 30 cm at our border are exactly the city's: no kerb corner beside its kerb corner
rim = P.exterior.buffer(.3); road = max(polys(unary_union([road.difference(rim), cityroad.intersection(rim).intersection(P)]).buffer(.02).buffer(-.02).intersection(P)), key=lambda g: g.area)
# ---------- height of the road, also under pavements and houses
STEP = .5; gx, gy = np.meshgrid(np.arange(-152, -74, STEP), np.arange(597, 705, STEP)); q = np.c_[gx.ravel(), gy.ravel()]
z = np.fmax(city(q, ['sett', 'asphalt']), city(q, ['pavement', 'stone', 'square']) - KERB); z = np.where(np.isfinite(city(q, ['sett', 'asphalt'])), city(q, ['sett', 'asphalt']), z).reshape(gx.shape); w = np.isfinite(z).astype(float); z = np.nan_to_num(z)
fill, have = z * w, w
for sg in (1, 2, 4, 8, 16): a, b = nd.gaussian_filter(z * w, sg), nd.gaussian_filter(w, sg); g = (have == 0) & (b > .02); fill[g] = (a / np.maximum(b, 1e-9))[g]; have = np.where(g, 1, have)
soft = nd.gaussian_filter(fill, 1.6)
def field(p, G): return nd.map_coordinates(G, [(p[:, 1] - 597) / STEP, (p[:, 0] + 152) / STEP], order=1, mode='nearest')
def S(p):      # at the border exactly the city's own height, 3 m inside our smooth one
    p = np.atleast_2d(p); e = shapely.distance(P.exterior, shapely.points(p)); raw = city(p, ['sett', 'asphalt']); raw = np.where(np.isfinite(raw), raw, city(p, ['pavement', 'stone', 'square']) - KERB); raw = np.where(np.isfinite(raw), raw, field(p, fill)); t = np.clip(e / 3, 0, 1); return raw * (1 - t) + field(p, soft) * t
def pave(p): e = shapely.distance(P.exterior, shapely.points(np.atleast_2d(p))); raw = city(p, ['pavement', 'stone', 'square']); t = np.clip(e / 1.5, 0, 1); own = S(p) + KERB; return np.where(np.isfinite(raw), raw * (1 - t) + own * t, own)
def yard(p): z = city(p, ['block', 'pavement', 'square', 'path', 'green', 'stone']); return np.where(np.isfinite(z), z, S(p) + KERB)
if __name__ == '__main__':
    open_ = max(polys(P.difference(built)), key=lambda g: g.area); walk = open_.buffer(.35).intersection(P).difference(road); strip = road.buffer(STONE - .02).intersection(P)
    edges = unary_union([P.exterior, road.boundary.intersection(P), strip.boundary.intersection(P.buffer(-1e-4)), walk.boundary])
    pts, seg, ix = [], [], {}
    def at(c): k = (round(c[0], 3), round(c[1], 3)); return ix.setdefault(k, len(ix)) if k in ix or not pts.append(k) else 0
    edges = shapely.set_precision(edges, .001)
    for l in getattr(edges, 'geoms', [edges]):
        c = [at(q) for q in l.coords]; seg += [(a, b) for a, b in zip(c, c[1:]) if a != b]
    m = triangle.triangulate(dict(vertices=np.array(pts), segments=np.array(seg)), 'pq15a1.2'); V, F = m['vertices'], m['triangles']; A = V[F]; c = A.mean(1); flat = shapely.contains_xy(P.buffer(.001), *c.T); F, A, c = F[flat], A[flat], c[flat]
    kind = np.where(shapely.contains_xy(road, *c.T), 'sett', np.where(shapely.contains_xy(strip, *c.T), 'under', np.where(shapely.contains_xy(walk, *c.T), 'calcada', 'yard')))
    e1, e2 = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]; turn = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0; A[turn] = A[turn][:, ::-1]
    flatz = lambda f, a: np.dstack([a, f(a.reshape(-1, 2)).reshape(-1, 3)])
    sett, stonebed, cal, yd = flatz(S, A[kind == 'sett']), None, flatz(pave, A[kind == 'calcada']), flatz(yard, A[kind == 'yard'])
    # kerb stones, about 1 m long, one by one: top, front with a small round, dark joints
    ST, SC, JT = [], [], []; rng = np.random.default_rng(5); kerbs = [g for l in [linemerge(unary_union(road.boundary.intersection(P.buffer(-.004))))] for g in lines(l)]; total = 0
    for g in kerbs:
        if g.length < .4: continue
        N = max(1, round(g.length)); t = np.linspace(0, g.length, 2 * N + 1); p = np.array([g.interpolate(v).coords[0] for v in t]); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]; nrm = np.c_[-d[:, 1], d[:, 0]]
        if road.contains(Point(p[N] + nrm[N] * .05)): p, nrm, d = p[::-1], -nrm[::-1], -d[::-1]      # now the pavement lies on the left
        inn = p + nrm * STONE; e = p + nrm * .02; lo, hi, hin = S(p) - .06, pave(p) + .004, pave(inn) + .004; total += g.length
        for i in range(2 * N):
            j = i + 1; tone = .86 + .22 * np.random.default_rng(int(i // 2 * 7 + g.length * 100)).random(); q = lambda a, za, k: (*a[k], za[k])
            for a, b, c_, d_ in ((q(p, lo, i), q(p, lo, j), q(p, hi - .02, j), q(p, hi - .02, i)), (q(p, hi - .02, i), q(p, hi - .02, j), q(e, hi, j), q(e, hi, i)), (q(e, hi, i), q(e, hi, j), q(inn, hin, j), q(inn, hin, i))): ST += [(d_, c_, b), (d_, b, a)] if False else [(a, d_, c_), (a, c_, b)]; SC += [tone, tone]
            if i % 2 == 0:
                f = d[i] * .005; J = lambda a, z, s, dz=0., o=0.: (*(a[i] + f * s - nrm[i] * o), z[i] + dz)
                for a, b, c_, d_ in ((J(p, lo, -1, 0, .003), J(p, lo, 1, 0, .003), J(p, hi, 1, -.01, .003), J(p, hi, -1, -.01, .003)), (J(p, hi, -1, .003), J(p, hi, 1, .003), J(inn, hin, 1, .003), J(inn, hin, -1, .003))): JT += [(a, d_, c_), (a, c_, b)]
    for g in kerbs:      # close the two ends of every line, where the city's kerb goes on lower or higher
        for v in (0, g.length):
            a = np.array(g.interpolate(v).coords[0]); c = np.array(g.interpolate(abs(v - .1)).coords[0]); d = (c - a) / np.hypot(*(c - a)); w = np.array([-d[1], d[0]]); w = -w if road.contains(Point(a + d * .1 + w * .05)) else w; b = a + w * STONE; z = [S(a)[0] - .1, S(b)[0] - .1, pave(b)[0], pave(a)[0]]; q = [(*a, z[0]), (*b, z[1]), (*b, z[2]), (*a, z[3])]; ST += [(q[0], q[1], q[2]), (q[0], q[2], q[3]), (q[2], q[1], q[0]), (q[3], q[2], q[0])]; SC += [.9] * 4
    CAPS = 8 * sum(g.length >= 0 for g in kerbs); ST, SC, JT = np.array(ST, float), np.array(SC), np.array(JT, float)
    def face(T_, want):      # faces look up or towards the road
        nn = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); mid = T_.mean(1); lie = np.abs(nn[:, 2]) > .3 * np.linalg.norm(nn, axis=1); out = shapely.contains_xy(road, *(mid[:, :2] + nn[:, :2] / (np.linalg.norm(nn[:, :2], axis=1)[:, None] + 1e-9) * .05).T); bad = np.where(lie, nn[:, 2] < 0, ~out); T_[bad] = T_[bad][:, ::-1]; return T_
    ST[:-CAPS], JT = face(ST[:-CAPS], 0), face(JT, 0)
    TEX, A_, C_ = R / 'parts/ground/tex', R / 'parts/alfama/tex', R / 'parts/calcada_square/tex'; glb.TEX.update(sett_b=TEX / 'basalt_b.webp', sett_n=TEX / 'basalt_n.webp', cubes_b=A_ / 'cubes_c.webp', cubes_n=A_ / 'cubes_n.webp', kerb_b=C_ / 'kerb_color.webp', kerb_n=C_ / 'kerb_normal.webp')
    ARM = {}      # direction of the two side streets: the rows of setts lie across them
    for name, (a, b) in dict(W=((-118, 650.5), (-130.3, 647)), E=((-114, 650.5), (-103.4, 657.4))).items(): u = np.subtract(b, a); ARM[name] = u / np.hypot(*u)
    def uv(T_, size):
        p = T_[:, :, :2].reshape(-1, 2); s, o = frame(p); mid = T_.mean(1)[:, :2]; ms, mo = frame(mid); kw, ke = np.interp(ms, ss, KERBS['W']), np.interp(ms, ss, KERBS['E']); r = np.stack([-o, -s], -1).reshape(-1, 3, 2)
        for name, m_ in (('W', (mo > kw + .9) & (ms > 40) & (ms < 60)), ('E', (mo < -ke - 1.3) & (ms > 40) & (ms < 60))): u = ARM[name]; q_ = T_[m_][:, :, :2]; r[m_] = np.stack([q_ @ np.array([-u[1], u[0]]), -(q_ @ u)], -1)
        return r / size
    tone = lambda T_, col, k=1.: np.array(col) * (1 + k * (.07 * noise(T_[:, :, :2].reshape(-1, 2), 9, 3) + .05 * noise(T_[:, :, :2].reshape(-1, 2), 2.6, 4))).reshape(-1, 3, 1)
    # the city leaves bare plot ground between its pavement and our house front in Rua do Telhal, and a crumb in Rua das Pretas: paved over, 2 cm higher, only to look at (outside the outline)
    PAVED = ['sett', 'asphalt', 'pavement', 'stone', 'square', 'steps']; tops = lambda m: unary_union([q.buffer(.003) for q in TP[m]]); gap = []
    for a, b, lone in (((-114., 656.4), (-97.7, 666.2), .1), ((-131.8, 650.9), (-121.2, 654.6), .7)):
        a, b = np.array(a), np.array(b); u = (b - a) / np.hypot(*(b - a)); f = LineString([a - u * lone, b + u * .1]).buffer(3.2, cap_style='flat').difference(unary_union([P, built])); gap += [g for g in polys(f.intersection(tops(~np.isin(K, PAVED))).difference(tops(np.isin(K, PAVED))).buffer(.02)) if g.area > .05]
    AP = []
    for g in gap: AP += [np.array(t.exterior.coords)[:3] for c in polys(shapely.segmentize(g, .8)) for t in shapely.delaunay_triangles(c).geoms if g.contains(t.representative_point())]
    AP = np.array(AP); e1, e2 = AP[:, 1] - AP[:, 0], AP[:, 2] - AP[:, 0]; turn = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0; AP[turn] = AP[turn][:, ::-1]; apron = flatz(lambda q: np.where(np.isfinite(city(q)), city(q), pave(q)) + .02, AP); print('apron', round(sum(g.area for g in gap), 1), 'm2')
    def meet(T_, to):      # towards the plain city the stones take its colour, so the border is no ruler line
        q = shapely.points(T_[:, :, :2].reshape(-1, 2)); far = shapely.distance(q, WAYS); t = np.clip(1 - far / 4.5, 0, 1)[:, None] ** 1.3; return (1 + t * (np.array(to) - 1)).reshape(-1, 3, 3)
    WAYS = unary_union([g for g in lines(P.exterior.intersection(cityroad.buffer(3.2)).difference(built.buffer(.3)))])
    G = Glb(); G.mesh('apron', apron, tone(apron, (.96, .94, .90)), 'jose_apron', .75, uv(apron, 2.1), 'cubes', True); G.mesh('sett', sett, tone(sett, (1., .985, .96)) * meet(sett, (.98, .82, .62)), 'jose_floor_sett', .72, uv(sett, 3), 'sett', True); G.mesh('calcada', cal, tone(cal, (.96, .94, .90)), 'jose_floor_calcada', .75, uv(cal, 2.1), 'cubes', True)
    ks = np.stack([ST[:, :, 0] * .45 + ST[:, :, 1] * .9, ST[:, :, 2] + ST[:, :, 0] * .9 - ST[:, :, 1] * .45], -1) / 2.4; G.mesh('kerb', ST, SC[:, None, None] * np.array([.90, .87, .82]) * meet(ST, (.86, .72, .54)), 'jose_floor_kerb_calcada', .78, ks, 'kerb')
    G.mesh('joints', JT, np.array([.09, .08, .07]), 'jose_joint', 1.); G.mesh('yard', yd, np.array([.26, .24, .20]), 'jose_floor_yard', 1.); G.save(H / 'floor.glb')
    (H / 'data/kerbs.json').write_text(json.dumps(dict(W=[[round(float(v), 3) for v in spot(s, o)] for s, o in zip(ss, KERBS['W'])], E=[[round(float(v), 3) for v in spot(s, -o)] for s, o in zip(ss, KERBS['E'])], road=[[round(x, 3), round(y, 3)] for x, y in road.exterior.coords])))
    print('triangles', {k: len(v) for k, v in dict(sett=sett, calcada=cal, kerb=ST, joints=JT, yard=yd).items()}, 'kerb', round(total), 'm', round((H / 'floor.glb').stat().st_size / 1e6, 2), 'MB; covered', round(sum(Polygon(t).area for t in A), 1), 'of', round(P.area, 1))
    b = np.array([P.exterior.interpolate(v).coords[0] for v in np.arange(0, P.exterior.length, .25)]); own = np.where(shapely.intersects_xy(road.buffer(.001), *b.T), S(b), np.where(shapely.intersects_xy(walk.buffer(.001), *b.T), pave(b), yard(b))); d = own - city(b); big = np.flatnonzero(np.abs(d) > .03); print('border: step to the simple city over 3 cm at', len(big), 'of', len(b), [(*b[i].round(1).tolist(), round(d[i] * 100)) for i in big[:30]])
    from PIL import Image, ImageDraw
    s = 11; im = Image.new('RGB', (80 * s, 105 * s), 'white'); dr = ImageDraw.Draw(im); Q = lambda c: [((x + 152) * s, (703 - y) * s) for x, y in c]; col = dict(sett='#5a5e70', calcada='#e8dcb8', under='#b06060', yard='#c8c8c8')
    for t, k in zip(A, kind): dr.polygon(Q(t), fill=col[k], outline='#999999')
    for g in polys(cityroad): dr.line(Q(g.exterior.coords), fill='#00a000')
    for g in HOUSE.values(): dr.line(Q(g.exterior.coords), fill='#0000ff')
    im.save(H / 'cache/floor.png')
