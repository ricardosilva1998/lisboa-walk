# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Floor of the square and its streets, walls and posts for walking, outline. Writes data/floor.json, data/walk.json, place.json, cache/floor.png.
uv run -q --offline --with numpy --with pillow --with shapely --with mapbox-earcut python parts/municipio/floor.py
Everything is one net of triangles that share their corners: the pattern (parts/calcada_square/kit), kerbs and rails are cut out of it, nothing lies on top of anything. Roads lie KERB below the pavements."""
import json, math, pathlib, sys
import numpy as np, mapbox_earcut as cut
from shapely import LineString, Point, Polygon, STRtree, box, constrained_delaunay_triangles, polygonize, set_precision, unary_union
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'calcada_square/kit')]; sys.dont_write_bytecode = True
import kit
KERB, PILLORY = .10, (-185., -613.1)
OUT = [(-94.6, -592.6), (-94.6, -580.4), (-104.9, -579.9), (-104.6, -544.8), (-161.2, -544.4), (-161.5, -554.4), (-204, -554), (-225.9, -574.6), (-229.5, -574.3), (-240.6, -584), (-240.6, -593.4), (-242.6, -593.4), (-242.6, -618.4), (-260.2, -622), (-296.4, -621.5), (-296.4, -646.5),
       (-253.6, -646.8), (-253.6, -676.4), (-99, -676.4), (-99, -641.8), (-94.6, -641.6)]
def notched(line, x, y, w=.3):      # keeps the middle of the ministry's simple house outside: its river side stands until parts/ribeira_das_naus has built it
    k = max(i for i, (a, b) in enumerate(zip(line, line[1:])) if a[1] == b[1] == -676.4); return [*line[:k + 1], (x - w, -676.4), (x - w, y + w), (x + w, y + w), (x + w, -676.4), *line[k + 1:]]
NOTCHED = notched(OUT, -203.3, -662.2)
HALL = [(-146.0, -592.2), (-146.4, -635.7), (-101.2, -636.4), (-100.5, -592.9)]
PORCH = box(-150.2, -625.6, -145, -602.6)
HOUSES = [HALL, [(-145.6, -551.1), (-145.6, -544.0), (-104, -544), (-104, -579.3), (-145, -578.7), (-145.3, -572.2)],
          [(-161.5, -554.3), (-161.58, -577.72), (-207.27, -576.01), (-222.53, -575.55), (-230.5, -575), (-230.5, -570), (-204, -553.8)], [(-222.5, -575.6), (-222.7, -634.1), (-242.5, -634.1), (-260.2, -633.8), (-277.8, -633.5), (-296.4, -633.3), (-296.6, -621), (-260, -621.5), (-242.8, -618), (-242.8, -593), (-240.8, -583.5), (-229, -574)],
          [(-99, -649.2), (-173.2, -647.48), (-173.2, -644.3), (-206.0, -643.55), (-206.0, -642.95), (-219.6, -642.65), (-219.6, -643.25), (-253.8, -642.47), (-254.4, -646.9), (-296.4, -646.3), (-296.4, -647), (-254.4, -647), (-254.4, -676.6), (-98.8, -676.6)]]
PILLARS = [[(-145.4, -550.9), (-146.12, -550.9), (-146.12, -572.4), (-145.2, -572.4)], [(-99, -648.48), (-101.15, -648.45), (-101.15, -649.2)], [(-171.55, -647.5), (-171.55, -646.85), (-173.1, -646.8), (-173.1, -643.6), (-175.25, -643.56), (-175.25, -644.3)],
           [(-251.65, -642.6), (-251.65, -641.82), (-254.5, -641.8), (-254.55, -644.6), (-254.3, -644.6)]]      # walking walls round stone pillars that stand more than an eye's distance (.45) before their wall; measured in part.glb
ISLAND = [(-159.2, -589.8), (-186.33, -589.6), (-191, -594.6), (-204.68, -613.96), (-205.19, -633.06), (-205.33, -636.4), (-203, -637.4), (-159.2, -637.8)]
from floor_shapes import RAMP, RAMP2, WELLS, BOLLARDS
WELL = [box(*q) for q in WELLS]; KIOSK = (-202.9, -593.6)      # kiosk and parasols: from the laser
THING_R = dict(parasol=.12, table=.38, chair=.25, planter=.62)
THINGS = [t for i, (x, y) in enumerate(((-195.4, -595.1), (-192.2, -592.8), (-192.2, -599.6), (-189.1, -597.1), (-201.0, -602.0), (-202.4, -605.9))) for t in (('parasol', x, y, .3 * i), ('table', x + .65, y + .1, i), ('chair', x + .75, y + .9, 3.0 + .3 * i), ('chair', x + 1.45, y - .1, 1.4 - .2 * i))] + [('planter', -150.6, y, 0) for y in (-592.6, -594.6, -633.4, -635.4)]
N = [(-297, -639.0), (-281, -639.0), (-262, -636.9), (-245, -635.9), (-227.7, -636.2), (-215, -637.0), (-205, -637.4), (-164, -637.8), (-150, -638.2), (-101, -639.0), (-94, -641.6)]
S = [(-297, -645.2), (-281, -645.2), (-262, -643.2), (-255, -641.9), (-227.7, -641.88), (-212, -642.4), (-180, -643.2), (-172, -645.2), (-164, -645.7), (-150, -645.9), (-98, -648), (-94, -648)]
MEET = [((-94.6, -592.6), (-94.6, -580.4), .155, 5.4), ((-296.4, -646.5), (-296.4, -631.8), .12, 6.4), ((-161.2, -544.4), (-154.95, -544.45), 0, 5.5), ((-154.95, -544.45), (-149, -544.48), .10, 5.5), ((-149, -544.48), (-145.4, -544.5), .15, 5.5)]      # open borders, how much higher the ground outside is than ours (Rua do Comércio, Rua do Arsenal west, north lane): cache/prof.mjs
SEAM = [(-225.5, -574.75, 10.6, -225.5, -576), (-225.9, -574.6, 10.7, -226, -576), (-227.1, -574.5, 11.15, -227.1, -576), (-228.3, -574.4, 11.51, -228.3, -576), (-229.5, -574.3, 11.8, -229, -576), (-231.52, -576.06, 12.28, -230.5, -577.3), (-233.54, -577.83, 12.76, -232.5, -579),
        (-235.55, -579.59, 13.23, -234.4, -580.8), (-237.57, -581.35, 13.65, -236.2, -582.6), (-239.59, -583.12, 13.98, -236.8, -584.5), (-240.6, -584, 14.15, -236.7, -585), (-240.6, -584.75, 14.25, -236.8, -585.2), (-240.6, -586.2, 14.48, -237, -586.2), (-240.6, -587.7, 14.55, -237.3, -587.7), (-240.6, -590.7, 14.57, -237.9, -590.7), (-240.6, -593.4, 14.5, -238.4, -593.4)]      # strip behind the corner house, up at São Carlos' footway (their heights: cache/lane.mjs): at the line, and under the house. Nobody walks there, the house's wall line stands on the seam
def lift(x, y):      # our floor comes up to the neighbours' over the last metres, to the next line of the 10 m grid: a bend between two lines tilts thin triangles
    d, h, over = min((LineString([a, b]).distance(Point(x, y)), h, over) for a, b, h, over in MEET); return h * max(0, 1 - d / over)
def cross(a, b): return a[0] * b[1] - a[1] * b[0]
def flat(g): return unary_union([p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon'], grid_size=.001)      # without the odd line or point a cut leaves
def areas():
    A = Polygon(OUT); assert A.is_valid; free = A.difference(unary_union([Polygon(h).buffer(-.12) for h in HOUSES] + [PORCH.buffer(-.12)])); holes = unary_union([Polygon(RAMP), Polygon(RAMP2), *WELL]); free = max(free.difference(holes).buffer(-.05).buffer(.05, join_style='mitre').geoms, key=lambda g: g.area) if hasattr(free.difference(holes), 'geoms') else free.difference(holes)      # slivers between houses go
    asphalt = unary_union([Polygon(N + S[::-1]), box(-150, -589.4, -90, -581.2), Polygon([(-154.9, -540), (-155.3, -574), (-157, -578), (-161.4, -582.3), (-161.4, -589.5), (-149, -589.5), (-149, -540)])])
    square = Polygon([(-161.4, -582.3), (-205.7, -582.3), (-212.4, -586), (-216.8, -591), (-219.9, -597), (-220.3, -621.5), (-215, -622.5), (-215, -634.5), (-217, -637.2), (-203, -637.8), (-161.4, -638.2), (-161.4, -589.5)]).difference(Polygon(ISLAND))
    sett = unary_union([square, box(-99.1, -639.2, -90, -589.4)]).difference(asphalt); road = unary_union([asphalt, sett]).buffer(.01).buffer(-.01)
    slab = box(-159.2, -638.4, -152, -589.4).difference(asphalt); road = unary_union([road, slab]).buffer(.01).buffer(-.01)      # drive of pale slabs before the hall, 10 cm lower: laser, 787, 791
    rails = []
    for i, _, L in json.loads((HERE / 'cache/plan.json').read_text()):
        if i in ('w440216931', 'w689203547'):
            c = LineString(L[0]); rails += [c.offset_curve(s * .45).buffer(.035, cap_style='flat') for s in (1, -1)]
    rails = unary_union(rails).intersection(asphalt); island = Polygon(ISLAND); grey = kit.municipio(*PILLORY, .0107, island).difference(Point(PILLORY).buffer(4.0)); kerb = road.boundary.buffer(.26).difference(road); d = {}
    for name, g in (('rail', rails), ('road', asphalt), ('sett', sett), ('kerb', kerb), ('grey', grey), ('slab', slab), ('white', A)): g = flat(g.intersection(free, grid_size=.001)); d[name] = flat(g.difference(unary_union(list(d.values()), grid_size=.001), grid_size=.001)) if d else g
    return A, free, road, d
def heights():
    z = np.load(HERE / 'cache/laser.npz'); x, y, g, s = (z[k] for k in 'xygs'); X, Y = np.meshgrid(x, y); bad = np.zeros(g.shape, bool); from shapely import contains_xy
    for h in [Polygon(q) for q in (*HOUSES, RAMP, RAMP2)] + [*WELL, Point(PILLORY).buffer(4.6), box(-98.9, -790, -60, -642)]: bad |= contains_xy(h.buffer(1.2), X, Y)
    ok = (~bad & (np.abs(s - g) < .2) & np.isfinite(g)).astype(float); k = np.exp(-.5 * (np.arange(-14, 15) / 5) ** 2); f = lambda a: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, a, k, 'same'), k, 'same'); w = f(ok); H = np.where(w > .5, f(np.where(ok > 0, g, 0)) / np.maximum(w, 1e-6), np.nan)
    if np.isnan(H).any():      # far from any measured spot: the nearest measured one
        gy, gx = np.nonzero(~np.isnan(H)); sel = np.arange(0, len(gy), 23); by, bx = np.nonzero(np.isnan(H)); t = STRtree([Point(a, b) for a, b in zip(gx[sel], gy[sel])]); n = t.nearest([Point(a, b) for a, b in zip(bx, by)]); H[by, bx] = H[gy[sel][n], gx[sel][n]]
    def at(px, py):
        u = np.clip((px - x[0]) / .5, 0, len(x) - 1.001); v = np.clip((y[0] - py) / .5, 0, len(y) - 1.001); i, j = int(u), int(v); u -= i; v -= j; return lift(px, py) + float((H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - v) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * v)
    return at
def dense(P, rim, step=1.4):
    """A corner every 1.4 m along our outline: near.js puts each on the height of the ground beyond (meet), a longer edge would stand off between two of them."""
    o = []
    for a, b in zip(P, np.roll(P, -1, 0)): n = math.ceil(math.dist(a, b) / step) if rim.distance(Point(*(a + b) / 2)) < .01 else 1; o += [a + (b - a) * i / n for i in range(n)]
    return np.array(o)
def main():
    A, free, road, d = areas(); at = heights(); x0, y0, x1, y1 = A.bounds
    lines = [g.boundary for g in d.values()] + [LineString([(x, y0), (x, y1)]) for x in np.arange(math.floor(x0 / 10) * 10, x1, 10)] + [LineString([(x0, y), (x1, y)]) for y in np.arange(math.floor(y0 / 10) * 10, y1, 10)]
    faces = [f for f in polygonize([unary_union(lines, grid_size=.001)]).geoms]; names = list(d); tree = STRtree([d[n] for n in names]); V, F, index = [], {n: [] for n in names}, {}; lost = 0
    def v(p, low):
        k = (round(p[0], 3), round(p[1], 3), low)
        if k not in index: index[k] = len(V); V.append([k[0], k[1], round(at(k[0], k[1]) - KERB * low, 3)])
        return index[k]
    for f in faces:
        p = f.representative_point(); hit = [names[i] for i in tree.query(p, 'intersects')]
        if not hit or f.area < 1e-5:
            if free.contains(p): lost += f.area; f.area > .05 and print('no kind', f.area, p.coords[0])
            continue
        n = hit[0]; low = n in ('road', 'sett', 'rail'); r = [dense(np.array(q.coords)[:-1], A.boundary) for q in (f.exterior, *f.interiors)]; P = np.vstack(r); t = cut.triangulate_float64(P, np.cumsum([len(q) for q in r]).astype(np.uint32)).reshape(-1, 3)
        if abs(sum(abs(cross(P[b] - P[a], P[c] - P[a])) for a, b, c in t) / 2 - f.area) > 1e-4: P = np.array([p for g in constrained_delaunay_triangles(f).geoms for p in g.exterior.coords[:3]]); t = np.arange(len(P)).reshape(-1, 3)      # holes that touch
        for a, b, c in t:
            s = cross(P[b] - P[a], P[c] - P[a]); q = [v(P[i], low) for i in ((a, b, c) if s > 0 else (a, c, b))]; F[n].append(q)
    face = []      # upright side of the kerbs
    up = {}; [up.setdefault((a, b), n) for n, T in F.items() for t in T for a, b in zip(t, t[1:] + t[:1])]; twin = {k: i for k, i in index.items()}; key = {i: k for k, i in index.items()}
    for (a, b), n in up.items():
        ka, kb = key[a], key[b]
        if n in ('road', 'sett', 'rail') or (b, a) in up: continue
        la, lb = twin.get((*ka[:2], True)), twin.get((*kb[:2], True))
        if la is not None and lb is not None and (lb, la) in up: face.append([a, la, lb]); face.append([a, lb, b])
    F['kerbside'] = face; tri = {n: len(t) for n, t in F.items()}; z = np.array(V)[:, 2]; area = {n: float(sum(abs(cross(np.subtract(V[b][:2], V[a][:2]), np.subtract(V[c][:2], V[a][:2]))) / 2 for a, b, c in t)) for n, t in F.items()}
    print('triangles', sum(tri.values()), tri); print('area', {n: round(a) for n, a in area.items()}, 'free', round(free.area, 1)); print('lost', lost, 'heights', z.min(), z.max()); assert abs(sum(area.values()) - free.area) < .1, 'floor has holes'
    for g in (PORCH.buffer(-.12, join_style='mitre').difference(PORCH.buffer(-.8, join_style='mitre')), box(-145.48, -551.2, -144.3, -544.52)):      # under the hall's porch and the church's north strip, whose stone begins further in than the walking wall
        for t in constrained_delaunay_triangles(g).geoms: c = list(t.exterior.coords)[:3]; c = c if t.exterior.is_ccw else c[::-1]; k = len(V); V += [[round(x, 3), round(y, 3), round(at(x, y), 3)] for x, y, *_ in c]; F['white'].append([k, k + 1, k + 2])
    k = len(V); V += [[x, y, z] for x, y, z, *_ in SEAM] + [[x, y, z] for _, _, z, x, y in SEAM]; n = len(SEAM); F['white'] += [t for i in range(k, k + n - 1) for t in ([i, i + n + 1, i + n], [i, i + 1, i + n + 1])]
    T = np.array([t for n in F if n != 'kerbside' for t in F[n]]); P = np.array(V)[T]; m = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); big = np.abs(m[:, 2]) > .02; slope = np.hypot(m[big, 0], m[big, 1]) / m[big, 2]; print('steepest', slope.max().round(3)); assert m[big, 2].min() > 0
    (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/floor.json').write_text(json.dumps(dict(v=V, f=F, spots=dict(pillory=at(*PILLORY), ramp=[at(-217, -596.5)], ramp2=[at(-153, -545)])), separators=(',', ':'))); walk(A, free, at)
    from PIL import Image, ImageDraw
    k = 8; im = Image.new('RGB', (int((x1 - x0) * k), int((y1 - y0) * k)), (70, 60, 60)); dr = ImageDraw.Draw(im); C = dict(rail=(240, 240, 255), road=(95, 95, 100), sett=(125, 115, 100), kerb=(235, 215, 170), grey=(60, 60, 64), slab=(215, 190, 160), white=(205, 198, 182))
    for n, c in C.items(): [dr.polygon([((V[i][0] - x0) * k, (y1 - V[i][1]) * k) for i in t], fill=c) for t in F[n]]
    w = json.loads((HERE / 'data/walk.json').read_text()); [dr.line([(a - x0) * k, (y1 - b) * k, (c - x0) * k, (y1 - e) * k], fill=(255, 60, 40), width=2) for a, b, c, e, *_ in w['walls']]; [dr.ellipse([(a - r - x0) * k, (y1 - b - r) * k, (a + r - x0) * k, (y1 - b + r) * k], outline=(40, 90, 255), width=2) for a, b, r, *_ in w['posts']]; im.save(HERE / 'cache/floor.png')
LAMPS = [(-151.1, -598.7), (-151.1, -629.5), (-164.5, -592.8), (-164.5, -634.8), (-186.4, -628.9), (-184.5, -593.6), (-200.6, -612.5), (-201.6, -632.0), (-151.1, -590.6), (-222 + .9, -590.5)]      # square_lamp: 856 (north and south of the pillory), 822, 790, 787
FRONTS = [[(-145.88, -592.08), (-100.3, -592.78), (-101.0, -636.56), (-146.28, -635.86)], [(-145.08, -544.39), (-104.03, -544.39), (-104.03, -579.15), (-104.9, -579.2)]]      # hall and ministry: the drawn stones stand up to 39 and 48 cm (shutters in the east 70) before the walls below at eye height, and one saw into the house (Ground, 24 December); these lines keep the eye 12 cm off the furthest stone. Free side on the left
def walk(A, free, at):
    """Walls: every edge of the free floor that is not the outline; the free side on the left from a to b."""
    W = []; o = A.boundary; g = unary_union([free, *[Polygon(q) for q in ()]])
    for poly in getattr(g, 'geoms', [g]):
        for r in (poly.exterior, *poly.interiors):
            c = list(r.simplify(.05).coords); c = c if r.is_ccw == (r is poly.exterior) else c[::-1]
            for a, b in zip(c, c[1:]):
                m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if o.distance(m) > .02: h = at(*m.coords[0]); W.append([*(round(q, 3) for q in (*a, *b)), round(h - 1, 2), round(h + 4, 2)])
    for line in PILLARS + FRONTS:
        for a, b in zip(line, line[1:]): h = at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); W.append([*a, *b, round(h - 1, 2), round(h + 4, 2)])
    from shapely.geometry.polygon import orient
    shut = orient(Polygon(NOTCHED), -1).exterior.difference(free.buffer(.4))      # the outer sides of the houses: who comes from the streets around must not walk into them (free side outside)
    for l in getattr(shut, 'geoms', [shut]):
        c = list(l.coords); W += [[*(round(q, 3) for q in (*a, *b)), -14, 14] for a, b in zip(c, c[1:])]
    things = [[n, round(x, 2), round(y, 2), round(at(x, y), 3), round(t, 2)] for n, x, y, t in THINGS]
    for n, x, y, *_ in things: assert A.contains(Point(x, y).buffer(THING_R[n])), (n, x, y, 'not on the pavement')
    posts = [[x, y, .16, round(at(x, y) - .5, 2), round(at(x, y) + 4, 2)] for x, y in LAMPS] + [[*PILLORY, 1.35, -6, 4], [*KIOSK, 1.95, -7, 4]] + [[round(x, 2), round(y, 2), .06, -7, -5] for x, y in BOLLARDS] + [[t[1], t[2], THING_R[t[0]], round(t[3] - .3, 2), round(t[3] + 2, 2)] for t in things]; opened = []; c = [*OUT, OUT[0]]
    for a, b in zip(c, c[1:]):      # where the outline crosses open ground
        s = LineString([a, b]).intersection(free.buffer(.02)); opened += [[round(q, 2) for p in l.coords for q in p] for l in getattr(s, 'geoms', [s]) if l.length > .8]
    opened += [[-229.54, -574.25, -240.66, -583.97], [-240.66, -583.97, -240.66, -593.3], [-225.97, -574.52, -229.54, -574.22]]      # 6 cm outside our line, where São Carlos' ground answers and not the city's below it; nobody walks here, but the strip has to follow the Calçada's height with São Carlos and without them (58 cm off, 24 December)
    (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=W, posts=posts, open=opened, things=things, lamps=[[x, y, round(at(x, y), 3)] for x, y in LAMPS]))); print('walls', len(W), 'open borders', opened)
    (HERE / 'place.json').write_text(json.dumps(dict(name='Praça do Município', add='addMunicipio', outline=NOTCHED, hide=[], noCars=[])))
if __name__ == '__main__': main()
