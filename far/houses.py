# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Simple houses and trees of far/: map outlines + laser heights -> far/tiles/*.house. Run after build.py (needs cache/graded.npz and cache/mesh.npz).
python3 tools/slot.py uv run -q --with numpy --with scipy --with rasterio --with pyproj --with "shapely>=2.1" python far/houses.py
1. outlines from OpenStreetMap, gaps filled from the city's survey, only where the laser sees something standing, 2. eave, slope or flat from the laser points inside, 3. convex parts with one roof plane per free side (party walls end in gables), 4. walls that show, 5. trees = tops of the leaf canopy."""

import collections, gzip, json, re, struct, time, zlib
import numpy as np, shapely
from rasterio.features import rasterize, shapes
from rasterio.transform import Affine
from scipy import ndimage as nd
from shapely import LineString, Point, Polygon, unary_union
from shapely.ops import split, substring
from ground import CORNERS, HERE, NX, NY, X0, Y0, sample
import osm
from osm import CAR, landmarks, load, number, places, xy

TILE, KIND = 256, {"wall": 0, "tiles": 1, "flat": 2, "plain": 3, "balconies": 4, "windows": 5, "rail": 6, "dormer": 7}
WALLS, ROOFS, FLATS = 14, 24, 8  # how many colours of each tiles.js has
t0 = time.time()
say = lambda *a: print(f"{time.time() - t0:5.0f} s", *a, flush=True)
AREA = Polygon(CORNERS)
SMALL = (HERE / "data/area.json").exists()  # a small city (small.py): one walks everywhere in it, and it is the newer north of Lisbon
PIECE = SMALL and "polygon" in json.loads((HERE / "data/area.json").read_text())  # a piece of the rest of Lisbon: plain fronts, so that it stays small
HALL = lambda g: g.area > 1200 and g.area > 9 * g.length  # there: a shopping centre, a sports hall, no block of flats: flat grey roof, walls without windows and old doors
shapely.prepare(AREA)
HIDE = json.loads((HERE / "data/hide.json").read_text())
ground = np.load(HERE / "cache/graded.npz")["z"]
top = np.load(HERE / "cache/top.npy")
M = np.load(HERE / "cache/mesh.npz")
KINDS = json.loads((HERE / "data/index.json").read_text())["kinds"]
PX = Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5)
raster = lambda pairs, dtype=np.int32: rasterize(pairs, (NY, NX), transform=PX, dtype=dtype) if len(pairs) else np.zeros((NY, NX), dtype)
if SMALL:  # the ground as it is drawn: in yards its triangles are large and lie up to 1.6 m below the grid, and a wall has to reach down to them
    drawn_t = M["X"][~np.isin(M["K"], [KINDS.index("stone")])]
    drawn_n = np.cross(drawn_t[:, 1] - drawn_t[:, 0], drawn_t[:, 2] - drawn_t[:, 0])
    drawn_t, drawn_n = drawn_t[np.abs(drawn_n[:, 2]) > 1e-4], drawn_n[np.abs(drawn_n[:, 2]) > 1e-4]
    drawn_tree = shapely.STRtree(shapely.polygons(drawn_t[:, :, :2]))


def drawn(p):
    z = sample(ground, *p.T)
    i, k = drawn_tree.query(shapely.points(p), "intersects")
    np.minimum.at(z, i, drawn_t[k, 0, 2] - ((p[i] - drawn_t[k, 0, :2]) * drawn_n[k, :2]).sum(1) / drawn_n[k, 2])
    return z


road_t = shapely.polygons(
    M["X"][np.isin(M["K"], [0, 1, 2, 3, 4, 5, 6]) & (np.abs(M["X"][:, :, 2] - sample(ground, M["X"][:, :, 0], M["X"][:, :, 1])).max(1) < 0.5)][
        :, :, :2
    ]
)
road = raster([(g, 1) for g in road_t if g.area > 0.05], np.uint8) > 0
road_near = nd.binary_dilation(road, iterations=5)
public = nd.binary_dilation(raster([(g, 1) for g in shapely.polygons(M["X"][M["K"] <= 9][:, :, :2]) if g.area > 0.05], np.uint8) > 0, iterations=2)  # streets, alleys, squares, pavements: a front there has a door
say("road cells", int(road.sum()))

# ---------- outlines
_, P, _, T, L, A = load()
slots = lambda g: (
    Polygon(g.exterior, [r for r in g.interiors if Polygon(r).area > 12]) if g.geom_type == "Polygon" and g.interiors else g
)  # light shafts are closed, courtyards stay open
poly = lambda g: slots(max((q for q in shapely.get_parts(g) if q.geom_type == "Polygon"), key=lambda q: q.area, default=Polygon()))
real = lambda t: (
    t.get("building") not in (None, "no", "roof", "canopy", "carport", "pillar")
    and t.get("bridge:support") is None
    and t.get("location") != "underground"
    and not str(t.get("layer", "0")).startswith("-")
)
rows = [(k, t, g) for k, (t, g) in A.items() if real(t) and g.area > 6 and AREA.contains(g.centroid)]
if PIECE:  # one entry of the map with several outlines is several houses
    rows = [(k if not n else f"{k}.{n}", t, q) for k, t, g in rows for n, q in enumerate(sorted((q for q in shapely.get_parts(g) if q.geom_type == "Polygon" and q.area > 6), key=lambda q: -q.area))]
city = [
    ("c" + f["attributes"]["COD_SIG"], {}, shapely.make_valid(Polygon(np.column_stack(xy(np.array(r)[:, 1], np.array(r)[:, 0])))))
    for f in osm.city("houses")
    for r in f["geometry"]["rings"][:1]
    if len(r) > 3 and f["attributes"]["IDTIPO"] == "2"  # 10005: metro stations, tanks, toilets below ground; 3: sports pitches
]
city = [r for r in city if r[2].area > 25 and AREA.contains(r[2].centroid)]
tree = shapely.STRtree([g for *_, g in rows])
cg = np.array([g for *_, g in city])
a, b = tree.query(cg, "intersects")
over = np.zeros(len(city))
np.add.at(over, a, shapely.area(shapely.intersection(cg[a], tree.geometries[b])))
open_ways = shapely.STRtree(
    [
        L[i]
        for i, t in T.items()
        if t.get("highway") and t.get("tunnel") in (None, "no") and t.get("covered") != "yes" and t.get("bridge") in (None, "no")
    ]
)
all_ways = shapely.STRtree([L[i] for i, t in T.items() if t.get("highway") and t.get("tunnel") in (None, "no") and t.get("bridge") in (None, "no")])
extra, taken = [], collections.Counter()
for (k, t, g), o in zip(city, over):
    if o < 0.1 * g.area and shapely.length(shapely.intersection(g, open_ways.geometries[open_ways.query(g, "intersects")])).sum() < 6:
        taken[k] += 1
        alleys = all_ways.geometries[all_ways.query(g, "dwithin", distance=1.35)]
        g = poly(shapely.difference(g, unary_union(shapely.buffer(alleys, 1.35)))) if len(alleys) else g
        extra.append((k if taken[k] == 1 else f"{k}-{taken[k]}", t, g))
bridge_road = unary_union([L[i].buffer(16) for i in HIDE["left_out"] if i in L and T.get(i, {}).get("bridge")])
for k, (t, g) in A.items():  # station halls and big open sheds: a roof on posts
    if t.get("building") in ("roof", "canopy", "carport") and g.area > 60 and AREA.contains(g.centroid) and not g.intersects(bridge_road):
        if not str(t.get("layer", "0")).startswith("-"):
            extra.append((k, {"shed": "yes", "roof:shape": t.get("roof:shape", "")}, g))
for i, t in T.items():  # old city and castle walls: thin blocks, a new height every 9 m
    if (t.get("barrier") == "city_wall" or t.get("historic") in ("citywalls", "castle_wall")) and AREA.contains(L[i]) and L[i].length > 3:
        cut = np.linspace(0, L[i].length, max(1, round(L[i].length / 9)) + 1)
        for a, b in zip(cut, cut[1:]):
            g = substring(L[i], a, b).buffer(1.1, cap_style="flat")
            if g.area > 6.5 and g.geom_type == "Polygon":
                extra.append((f"w{i}", {"barrier": "wall"}, g))
NOT_HERE = unary_union([Polygon(q) for q in HIDE.get("trees_left_out", [])])  # another part makes these: the castle with its walls and trees
extra = [r for r in extra if not (r[1].get("barrier") and NOT_HERE.intersects(r[2]))]
busy = shapely.STRtree(
    [L[i] for i, t in T.items() if t.get("highway") in ("primary", "secondary", "tertiary") or t.get("highway") == "pedestrian" and t.get("name")]
)
say(len(rows), "houses in the map,", len(extra), "more in the city survey")
_houses = shapely.STRtree([g for *_, g in rows])


def longer(g):  # a way that ends just inside the front runs on to the open air, any other 40 cm past its end: the front may stand a little outside it
    c = shapely.get_coordinates(g)
    for at, to in ((0, 1), (-1, -2)):
        p, d = Point(c[at]), c[at] - c[to]
        inside_ = any(0.3 < shapely.boundary(_houses.geometries[j]).distance(p) < 2.5 for j in _houses.query(p, "within"))
        c[at] = c[at] + d / max(np.hypot(*d), 0.01) * (2.5 if inside_ else 0.4)
    return LineString(c)


archways = [g for i, g in L.items() if T.get(i, {}).get("highway") and (T[i].get("tunnel") == "building_passage" or T[i].get("covered") == "yes" and T[i]["highway"] in CAR)]
passages = shapely.STRtree([longer(g).buffer(2.5, cap_style="flat") for g in archways])
# where an archway begins, the round end of the alley outside is not cut out of the front: it would stand there as a round wall across the way (Largo do Carmo)
ends = [shapely.intersection(p, shapely.boundary(g).buffer(3)) for p, g in zip(passages.geometries, archways)]
alleys = shapely.from_wkb(str(np.load(HERE / "cache/open.npz")["wkb"][0]))
free = unary_union([Polygon(p) for p in HIDE.get("keep_free", [])] + [shapely.difference(alleys, unary_union(ends))])
rows = sorted(rows, key=lambda r: r[2].area) + extra
tree = shapely.STRtree([g for *_, g in rows])
geo = list(tree.geometries)
a, b = tree.query(tree.geometries, "intersects")
m = a > b
a, b = a[m], b[m]
clash = shapely.area(shapely.intersection(tree.geometries[a], tree.geometries[b])) > 0.3
cutters = collections.defaultdict(list)
[cutters[i].append(j) for i, j in zip(a[clash], b[clash])]  # where two outlines overlap the smaller one keeps the place
for i, js in cutters.items():
    geo[i] = poly(shapely.difference(geo[i], unary_union([geo[j] for j in js])))
geo = [poly(shapely.difference(g, free)) if g.intersects(free) else poly(g) for g in geo]
geo = [g if g.area > 0.4 * r[2].area or not r[2].intersects(free) else Polygon() for g, r in zip(geo, rows)]
keep = [i for i, g in enumerate(geo) if g.area > 6 and (rows[i][1].get("barrier") or not g.buffer(-0.9).is_empty)]  # no slivers standing like masts
rows = [rows[i] for i in keep]
geo = np.array([geo[i] for i in keep])
slim = shapely.coverage_simplify(geo, 0.7)
geo = [poly(s) if s.area > 0.7 * g.area else g for s, g in zip(slim, geo)]
geo = [poly(q) if g.intersects(free) and (q := shapely.difference(g, free)).area > 6 else g for g in geo]  # alleys stay as wide as they were cut
# a slot between two houses too narrow for anybody shows ground and sky through the row: one of the two fills it
now, shut = shapely.STRtree(geo), 0
outer = unary_union([o.boundary for o in places().values()])
i_, j_ = now.query(geo, "dwithin", distance=0.7)
for i, j in zip(i_[i_ < j_], j_[i_ < j_]):
    if any(rows[k][1].get("barrier") or rows[k][1].get("shed") for k in (i, j)) or outer.dwithin(geo[i], 1):
        continue
    slot = shapely.union(geo[i], geo[j]).buffer(0.35, join_style="mitre").buffer(-0.35, join_style="mitre").difference(unary_union([geo[k] for k in now.query(geo[i], "dwithin", distance=2)]))
    slot = unary_union([q for q in shapely.get_parts(slot) if q.area > 0.15 and q.length > 3 and shapely.dwithin(q, geo[i], 0.01) and shapely.dwithin(q, geo[j], 0.01)])
    if slot.is_empty or slot.intersects(free) or len(all_ways.query(slot, "intersects")):
        continue
    tries = []  # whichever house stays the simpler shape: a notch in the outline would cost it its roof
    for k, o in ((i, j), (j, i)):
        wide = poly(shapely.union(geo[k], slot.buffer(0.05, join_style="mitre")).difference(geo[o]))
        wide = poly(wide.buffer(-0.12, join_style="mitre").buffer(0.12, join_style="mitre").simplify(0.12).difference(geo[o]))
        full = lambda g: g.area / g.convex_hull.area
        if geo[k].area < wide.area < 1.2 * geo[k].area + 3 and full(wide) > full(geo[k]) - 0.03 and len(wide.exterior.coords) <= len(geo[k].exterior.coords) + 2:
            tries.append((full(geo[k]) - full(wide), k, wide))
    if tries:
        _, k, geo[k] = min(tries, key=lambda q: q[0])
        shut += 1
say(shut, "slots between houses closed")
for name, o in places().items():  # these are cut at the border of a place that is built in detail: the inner half (id with an i) goes with the place
    for i in shapely.STRtree(geo).query(o.boundary, "intersects"):
        if rows[i][0] not in HIDE["houses_cut"]:
            continue
        in_, out_ = poly(shapely.intersection(geo[i], o)), poly(shapely.difference(geo[i], o))
        if min(in_.area, out_.area) > max(20, 0.05 * geo[i].area):
            geo[i] = out_
            geo.append(in_)
            rows.append((rows[i][0] + "i", *rows[i][1:]))
            say("cut at the border of", name, rows[i][0], round(in_.area), "+", round(out_.area), "m2")
        elif 0.3 < in_.area < 20 and out_.area > 20:  # only a strip reaches in: it goes
            geo[i] = out_
            say("strip cut off at the border of", name, rows[i][0], round(in_.area, 1), "m2")


def stepped(g, deep=0):  # a tall block of several heights, cut where the laser shows a step of 5 m or more, along its own directions
    if g.area < 350 or deep > 2 or g.interiors and Polygon(g.exterior).area > 1.6 * g.area:
        return [g]
    c = shapely.get_coordinates(g.minimum_rotated_rectangle)[:4]
    u = (c[1] - c[0]) / np.hypot(*(c[1] - c[0]))
    R = np.array([u, [-u[1], u[0]]])
    lo, hi = (c @ R.T).min(0), (c @ R.T).max(0)
    nx, ny = np.maximum(np.round((hi - lo) / 2).astype(int), 1)
    yy, xx = np.mgrid[0:ny, 0:nx]
    size = (hi - lo) / (nx, ny)
    at = np.column_stack([lo[0] + (xx.ravel() + 0.5) * size[0], lo[1] + (yy.ravel() + 0.5) * size[1]]) @ R
    j, i = np.round(at[:, 1] - Y0).astype(int), np.round(at[:, 0] - X0).astype(int)
    h = (top[j, i] - ground[j, i]).reshape(ny, nx)
    in_ = shapely.contains_xy(g.buffer(-1), *at.T).reshape(ny, nx) & np.isfinite(h)
    v = np.sort(h[in_])
    if len(v) < 60 or np.percentile(v, 90) < 15:
        return [g]
    s = np.r_[0, np.cumsum(v)]
    k = np.arange(20, len(v) - 20)
    low_, high_ = s[k] / k, (s[-1] - s[k]) / (len(v) - k)
    n = k[int(np.argmax(k * (len(v) - k) * (high_ - low_) ** 2))]  # the cut that parts the heights best
    if v[n:].mean() - v[:n].mean() < 6:
        return [g]
    up = np.where(in_, h, np.nan) > (v[:n].mean() + v[n:].mean()) / 2
    up = nd.binary_closing(nd.binary_opening(up, np.ones((4, 4), bool)), np.ones((3, 3), bool))  # nothing narrower than 8 m: lift houses and aerials stay out
    if not up.any():
        return [g]
    grow = nd.binary_dilation(up, np.ones((3, 3), bool)) & ~in_ | up  # out to the front where it stands at the front
    tower = unary_union([shapely.geometry.shape(q) for q, one in shapes(grow.astype(np.uint8), mask=grow) if one]).simplify(2.1)
    tower = shapely.transform(tower, lambda p: (lo + p * size) @ R)
    a, b = (poly(q) if q.geom_type != "Polygon" else q for q in (shapely.intersection(g, tower, grid_size=1 / 64), shapely.difference(g, tower, grid_size=1 / 64)))
    if min(a.area, b.area) < 90 or a.buffer(-3).is_empty or b.buffer(-1.5).is_empty or a.area + b.area < 0.97 * g.area:
        return [g]
    return [*stepped(a, deep + 1), *stepped(b, deep + 1)]


def ring(g):
    c = shapely.get_coordinates(shapely.orient_polygons(g).exterior)[:-1]
    return c[np.hypot(*(c - np.roll(c, 1, 0)).T) > 0.05]


def corners(c):
    e = np.roll(c, -1, 0) - c
    p = np.roll(e, 1, 0)
    return np.arctan2(p[:, 0] * e[:, 1] - p[:, 1] * e[:, 0], (p * e).sum(1))  # turn at each corner, negative = inward corner


def lots(g):  # one outline of the map round a whole row of old houses: a house every 15 m of front, party walls square to it
    c = ring(g)
    e = np.roll(c, -1, 0) - c
    l = np.hypot(*e.T)
    bend = np.abs(corners(c)) > 0.6
    at, along = [], np.r_[0, np.cumsum(l)]
    stops = [along[k] for k in np.flatnonzero(bend)] if bend.any() else [0.0]
    for a, b in zip(stops, [*stops[1:], stops[0] + along[-1]]):
        n = max(1, round((b - a) / 15))
        at += [a + (b - a) * k / n for k in range(n)]
    line = LineString([*c, c[0]])
    at = shapely.get_coordinates(shapely.line_interpolate_point(line, np.array(at) % along[-1]))
    far_ = [at[0]]
    for q in at[1:]:
        if min(np.hypot(*(np.array(far_) - q).T)) > 7:
            far_.append(q)
    if len(far_) < 3:
        return [g]
    cells_ = shapely.get_parts(shapely.voronoi_polygons(shapely.multipoints(np.array(far_)), extend_to=g))
    out = [q for cell in cells_ for q in shapely.get_parts(shapely.intersection(cell, g, grid_size=1 / 64)) if q.geom_type == "Polygon" and q.area > 0.5]
    while len(out) > 1 and (small_ := min(out, key=lambda q: q.area)).area < 70:  # what is too small for a house joins the neighbour it touches most
        rest = [q for q in out if q is not small_]
        k = int(np.argmax([shapely.length(shapely.intersection(q, small_)) for q in rest]))
        both = shapely.union(rest[k], small_, grid_size=1 / 64)
        if both.geom_type != "Polygon":
            return [g]
        rest[k] = both
        out = rest
    out = [poly(q) for q in out]
    return out if sum(q.area for q in out) > 0.97 * g.area else [g]


if PIECE:
    many = 0
    for i in range(len(geo)):
        g, t = geo[i], rows[i][1]
        if t.get("building") not in ("yes", "residential", "apartments", "house", "terrace") or t.get("historic") or any(k in t for k in ("amenity", "office", "name", "tourism")) or g.area < 700:
            continue
        c = shapely.get_coordinates(shapely.segmentize(g.buffer(-3), 4)).round().astype(int)
        h = top[c[:, 1] - Y0, c[:, 0] - X0] - ground[c[:, 1] - Y0, c[:, 0] - X0] if len(c) else [99]
        if not np.nanpercentile(h, 75) < 16:
            continue
        first_, *more_ = lots(g)
        geo[i] = first_
        for n, g in enumerate(more_, 1):
            geo.append(g)
            rows.append((f"{rows[i][0]}/{n}", *rows[i][1:]))
        many += bool(more_)
    say(many, "outlines of whole rows cut into houses,", sum("/" in r[0] for r in rows), "houses more")
    many = 0
    for i in range(len(geo)):
        if rows[i][1].get("barrier") or rows[i][1].get("shed"):
            continue
        first_, *more_ = stepped(geo[i])
        geo[i] = first_
        for n, g in enumerate(more_, 1):
            geo.append(g)
            rows.append((f"{rows[i][0]}+{n}", *rows[i][1:]))
        many += bool(more_)
    say(many, "blocks of several heights cut into steps")
    i = 0
    while i < len(geo):  # a hall or canopy longer than a tile can hold (tile + 143 m): in halves
        x0_, y0_, x1_, y1_ = geo[i].bounds
        if max(x1_ - x0_, y1_ - y0_) > 250:
            half = shapely.box(x0_, y0_, (x0_ + x1_) / 2, y1_) if x1_ - x0_ > y1_ - y0_ else shapely.box(x0_, y0_, x1_, (y0_ + y1_) / 2)
            first_, *more_ = [q for g in (shapely.intersection(geo[i], half), shapely.difference(geo[i], half)) for q in shapely.get_parts(g) if q.geom_type == "Polygon" and q.area > 6]
            geo[i] = first_
            for n, g in enumerate(more_, 1):
                geo.append(g)
                rows.append((f"{rows[i][0]}+h{n}", *rows[i][1:]))
        else:
            i += 1
geo = np.array(geo)

# ---------- what the laser sees inside each outline
label = raster([(g, i + 1) for i, g in enumerate(geo)])
jj, ii = np.nonzero(label)
who = label[jj, ii] - 1
o = np.argsort(who, kind="stable")
jj, ii, who = jj[o], ii[o], who[o]
first = np.searchsorted(who, np.arange(len(geo) + 1))
high = top[jj, ii] - ground[jj, ii]
say(len(geo), "outlines, laser cells", len(who))


def cells(i):
    s = slice(first[i], first[i + 1])
    return np.column_stack([ii[s] + X0, jj[s] + Y0]).astype(float), top[jj[s], ii[s]], ground[jj[s], ii[s]], high[s]


drop = collections.Counter()
ok = np.zeros(len(geo), bool)
for i, (k, t, g) in enumerate(rows):
    _, _, _, h = cells(i)
    h = h[np.isfinite(h)]
    tall = np.median(h) if len(h) else np.nan
    if k[0] == "c" and (not len(h) or tall < 2.5 or road[jj[first[i] : first[i + 1]], ii[first[i] : first[i + 1]]].mean() > 0.05):
        drop["survey only, not standing or on a road"] += 1
    elif k in HIDE.get("houses_left_out", []):
        drop["made by another part"] += 1
    elif tall < 1.8 and not number(t, "building:levels"):
        drop["nothing standing there"] += 1
    else:
        ok[i] = True
rows = [r for r, y in zip(rows, ok) if y]
where = np.flatnonzero(ok)
tree = shapely.STRtree(geo[ok])
say(len(rows), "houses stand;", dict(drop))
# who goes away together: a place or a landmark can hide a house, and then the wall it covered next door must still be there
group = np.zeros(len(rows), int)
for n, o in enumerate([*places().values(), *(Polygon(q) for v in landmarks().values() for q in v["houses"])], 1):
    group[shapely.contains(o, shapely.centroid(tree.geometries))] = n
ids = [*HIDE["houses"], *HIDE.get("houses_low", []), *(i for v in HIDE["stands"].values() for i in v.get("ids", []))]
for n, (k, _, _) in enumerate(rows):
    if k in ids:
        group[n] = -1 - n

# ---------- round the detailed places the houses get more: colours of the photographed houses nearby, real balconies, eaves, chimneys, dormers, awnings
CORE = ("Rossio", "Praça da Figueira", "Praça dos Restauradores", "Rua Augusta", "Rua Áurea", "Praça do Comércio", "Convento do Carmo", "Rua do Carmo", "Elevador de Santa Justa", "Castelo")
ALSO = ("Avenida", "Alfama", "Chiado", "Martim", "Largo de São Domingos")
middle = shapely.get_coordinates(shapely.centroid(tree.geometries))
seen_much = unary_union([o.buffer(400) for n, o in places().items() if n.startswith(CORE)] + [o.buffer(150) for n, o in places().items() if n.startswith(ALSO)])
fine = ((SMALL and not PIECE) | shapely.contains_xy(seen_much, *middle.T)) & (group == 0)
AVENUE = LineString([(-150, 330), (-520, 1420)])
# share of houses with balconies on every floor, on the first floor only; dormers, tiled fronts; stone cornice or tiled eave and how far it stands out
DISTRICT = {
    "baixa": (0.25, 0.75, 0.6, 0.08, "stone", 0.30),
    "avenida": (0.45, 0.40, 0.45, 0.10, "stone", 0.38),
    "chiado": (0.40, 0.45, 0.45, 0.15, "stone", 0.32),
    "bairro alto": (0.40, 0.35, 0.30, 0.22, "tiles", 0.34),
    "alfama": (0.15, 0.40, 0.15, 0.22, "tiles", 0.34),
    "new": (0.70, 0.05, 0.0, 0.03, "stone", 0.18),
}


def district(x, y):
    if SMALL:
        return "new"
    if -75 < x < 250 and -660 < y < -100:
        return "baixa"
    if y > 330 and AVENUE.distance(Point(x, y)) < 190:
        return "avenida"
    if x > 300 or x > 150 and y > 0:
        return "alfama"
    return "bairro alto" if x < -400 else "chiado"


PALETTE = [h for n in ("WALLS", "MORE") for h in re.findall("[0-9a-f]{6}", re.search(rf"\b{n} = \[(.*?)\]", (HERE / "tiles.js").read_text(), re.S)[1])]
rgb = lambda h: np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], float)
ROOF_COLOURS = re.search(r"ROOFS =\s*'([^']+)'", (HERE / "tiles.js").read_text())[1].split()
AWNING = (29, 30, 31)  # the last three of the palette are cloth
plaster = np.array([rgb(h) for h in PALETTE])[: AWNING[0]]
photo_at, photo_colour, photo_tiled, photo_rails, photo_own, photo_seen = [], [], [], [], {}, set()
for f in [*sorted((HERE.parent / "parts").glob("*/data/houses.json")), *sorted((HERE.parent / "city/data").glob("rua*.json"))]:
    d = json.loads(f.read_text())
    todo = [d]
    while todo:
        q = todo.pop()
        todo += q if isinstance(q, list) else [v for v in q.values() if isinstance(v, (dict, list))] if isinstance(q, dict) else []
        if not isinstance(q, dict) or not isinstance(q.get("plaster"), str) or not ({"a", "b"} <= q.keys() or {"x", "y"} <= q.keys()):
            continue
        at_ = np.array([q["a"], q["b"]])[:, :2].mean(0) if "a" in q else np.array([np.mean(q["x"]), np.mean(q["y"])])
        c = rgb(q["plaster"]) * (0.93 if f.parts[-3] == "chiado" else 1)  # that part writes them lighter than the photos
        house = re.sub(r"_\w+$", "", str(q.get("id", "")))
        if (f, house, q["plaster"]) in photo_seen:
            continue  # another front of the same house
        photo_seen.add((f, house, q["plaster"]))
        photo_at.append(at_)
        photo_colour.append(int(np.argmin(((plaster - c) ** 2).sum(1))))
        photo_tiled.append(bool(q.get("tiles")))
        photo_rails.append(sum(isinstance(v, list) and v[:1] == ["fr"] for v in (w[1:] if isinstance(w, list) else 0 for w in q.get("floors") or [])))  # floors with balconies
        if m := re.match(r"[wr]?(\d{6,})", str(q.get("id", ""))):
            photo_own.setdefault(m[1], len(photo_at) - 1)
photo_at = np.array(photo_at)
say(int(fine.sum()), "houses near the detailed places,", len(photo_at), "photographed fronts lend their colours")


# ---------- roofs
def outlines(g):  # every wall line of a house, courtyards included: from, to, with the house on the left
    r = [ring(Polygon(q)) for q in [g.exterior, *g.interiors]]
    r = [q if n == 0 else q[::-1] for n, q in enumerate(r)]
    return np.concatenate(r), np.concatenate([np.roll(q, -1, 0) for q in r])


def pieces(g, depth=0):  # cuts through courtyards and at inward corners until every part is nearly convex
    if g.interiors and depth < 14:
        h = max((Polygon(q) for q in g.interiors), key=lambda q: q.area)
        c = ring(h.minimum_rotated_rectangle)
        m = c.mean(0)
        v = c[1] - c[0]
        w = c[2] - c[1]
        v = (v if np.hypot(*v) > np.hypot(*w) else w) / max(np.hypot(*v), np.hypot(*w))
        n = np.array([-v[1], v[0]])
        half_ = abs((c - m) @ n).max()
        cuts = [LineString([m + n * o - v * 500, m + n * o + v * 500]) for o in (-half_ - 0.02, half_ + 0.02)]
        q = [g]  # along both long sides of the courtyard: two long wings and two short ones between them
        for k in cuts:
            q = [x for y in q for x in split(y, k).geoms if x.area > 0.5]
        return [x for y in q for x in pieces(y, depth + 1)] if len(q) > 1 else [Polygon(g.exterior)]
    if depth > 5 or g.area > 0.93 * g.convex_hull.area or g.area < 25:
        return [g]
    c = ring(g)
    turn = corners(c)
    best = None
    for n in np.flatnonzero(turn < -0.35):
        for v in (c[n] - c[n - 1], c[n] - c[(n + 1) % len(c)]):
            v = v / max(np.hypot(*v), 1e-6)
            hit = shapely.intersection(LineString([c[n] + v * 0.02, c[n] + v * 80]), g)
            hit = min(shapely.get_parts(hit), key=lambda q: q.distance(Point(c[n])), default=None)
            if hit is None or hit.length < 0.5:
                continue
            q = [x for x in split(g, LineString([c[n] - v * 0.02, c[n] + v * (hit.length + 0.06)])).geoms if x.area > 0.5]
            if len(q) > 1 and (best is None or hit.length < best[0]):
                best = (hit.length, q)
    return [x for q in best[1] for x in pieces(q, depth + 1)] if best else [g]


def clip(p, n, d):  # part of polygon p (corners) where p . n <= d
    s = p @ n - d
    out = []
    for k in range(len(p)):
        a, b, sa, sb = p[k - 1], p[k], s[k - 1], s[k]
        if (sa <= 0) != (sb <= 0):
            out.append(a + (b - a) * sa / (sa - sb))
        if sb <= 0:
            out.append(b)
    return np.array(out).reshape(-1, 2)


def sides(g, party):  # roof planes: inward normal and offset of every free side; a deep part gets a second one opposite its only front
    c = ring(g.convex_hull.simplify(0.3))
    d = np.roll(c, -1, 0) - c
    l = np.hypot(*d.T)
    n = np.column_stack([-d[:, 1], d[:, 0]]) / l[:, None]
    mid = c + d / 2
    free_ = np.array([not party(m, -v, k) for m, v, k in zip(mid, n, l)]) & (l > 0.8)
    if not free_.any():
        free_ = l > 0.6 * l.max()
    for k in np.flatnonzero(free_ & (l > 0.35 * l.max())):
        if not (free_ & (n @ n[k] < -0.7)).any() and len(j := np.flatnonzero(n @ n[k] < -0.7)):
            free_[j[np.argmax(l[j])]] = True
    o = (n * mid).sum(1)
    if ((c @ n[free_].T - o[free_]).min(1)).max() > 11:
        free_ = l > 0.8  # too deep for one or two planes: slopes on every side
    return n[free_], o[free_]


above = unary_union(
    [L[i].buffer(13) for i in HIDE["left_out"] if i in L and T.get(i, {}).get("bridge")]
)  # under the approach road of the Ponte 25 de Abril the scan shows the road, not the roofs
out = []
stats = collections.Counter()
fits = []
eaves = np.full(len(rows), np.nan)
plans = []
for i, (key, t, g0) in enumerate(rows):
    g = tree.geometries[i]
    p, z, gz, h = cells(where[i])
    good = np.isfinite(z) & (h > 1.5) & ~((h > 20) & shapely.intersects(above, g))
    outline = outlines(g)[0]
    foot = sample(ground, *outline.T)
    low = float(np.median(foot))
    near = [j for j in tree.query(g.buffer(1.2)) if j != i]
    near_g = tree.geometries[near]
    shapely.prepare(near_g)
    round_ = [shapely.area(near_g)] if near else []

    def party(m, v, l, near_g=near_g):
        return len(near_g) > 0 and shapely.contains_xy(near_g, *(m + v * 0.6)).any()

    parts = pieces(g)
    simple = len(parts) <= 40 and all(q.area > 0.55 * q.convex_hull.area for q in parts)
    lv = number(t, "building:levels")
    guess = low + 3.2 * (lv or 2) + 0.4
    planes = []
    if simple:
        for q in parts:
            own = shapely.boundary(g)
            mine = q

            def edge(m, v, l, q=q):
                return own.distance(Point(m)) > 0.25 or party(m, v, l)

            planes.append([q, *sides(q, edge)])
    if good.sum() >= 4:
        x, zz = p[good], z[good]
        flat = float(np.median(zz))
        rf = np.abs(zz - flat).mean()
        best = (rf, 0.0, flat)
        if simple:
            d = np.max([np.where(shapely.dwithin(q, shapely.points(x), 0.8), (x @ n.T - o).min(1), 0) for q, n, o in planes], 0).clip(0, 9)
            inner = d > 0.8
            inner = inner if inner.sum() >= 4 else d >= 0
            for s in (0.3, 0.42, 0.55):
                e = float(np.median((zz - s * d)[inner]))
                r = np.abs(zz - s * d - e)[inner].mean() * (0.8 if g.area < 700 else 0.95)
                best = (r, s, e) if r < best[0] else best
            if t.get("roof:shape") in ("hipped", "gabled") and not best[1]:
                best = (rf, 0.42, float(np.median((zz - 0.42 * d)[inner])))
            if (t.get("roof:shape") == "flat" or t.get("barrier") or SMALL and (HALL(g) or flat - low > 17)) and best[1]:
                best = (rf, 0.0, flat)
            if best[1] == 0 and g.area < 260 and rf > 0.5:
                e = float(np.median((zz - 0.42 * d)[inner]))
                best = (rf, 0.42, e)  # small old houses with a rough scan: tiles
        r, slope, eave = best
        fits.append(np.abs(zz - eave - (slope * d if slope else 0)).mean())
    else:
        slope, eave = (0.42 if g.area < 400 else 0.0), guess
        stats["height from floors or guessed"] += 1
    eave = max(eave, max(foot.min() + 2.4, low + 1.8))
    if t.get("shed"):
        eave = max(eave, foot.max() + (5 if g.area > 1500 else 3))  # a station hall is no carport
    eaves[i] = eave
    plans.append((g, outline, foot, low, planes if slope else None, slope, eave, near))
    stats["sloped" if slope else "flat"] += 1
say("roofs", dict(stats), "off the laser: median", round(float(np.median(fits)), 2), "90%", round(float(np.percentile(fits, 90)), 2))

# ---------- triangles: corners x y z, u in windows, v in floors below the eave
V, F, O_, X_, tri = [], [], [], [], 0
n_v = 0
extra_ = False  # balconies, eaves, chimneys...: written after all houses, so that the page can leave them out from afar and nobody bumps into them


def add(points, faces, kind, colour, floors, u=None, v=None):
    global n_v
    if not len(faces):
        return
    k = len(points)
    V.append(
        np.column_stack(
            [
                points,
                u if u is not None else np.zeros(k),
                v if v is not None else np.zeros(k),
                np.full(k, KIND[kind] * 32 + colour),
                np.full(k, floors),
            ]
        )
    )
    F.append(np.asarray(faces) + n_v)
    O_.append(np.full(len(faces), cur))
    X_.append(np.full(len(faces), extra_))
    n_v += k


def fan(n):
    return [(0, k, k + 1) for k in range(1, n - 1)]


def quad(a, b, z0, z1, kind, colour, u=None, v=None):  # upright, seen from the right hand of a -> b
    z0, z1 = np.broadcast_to(z0, 2), np.broadcast_to(z1, 2)
    add(np.array([[*a, z0[0]], [*b, z0[1]], [*b, z1[1]], [*a, z1[0]]]), [(0, 1, 2), (0, 2, 3)], kind, colour, 0, u, v)


def slope_(a, b, c, d, za, zc, kind, colour, v=None):  # a, b low edge, c, d high edge; seen from above
    add(np.array([[*a, za], [*b, za], [*c, zc], [*d, zc]]), [(0, 1, 2), (0, 2, 3)], kind, colour, 0, None, v)


STONE = 10
balconies = []


def balcony(p, d, wide, deep, z):  # middle on the wall, along the wall, top of the slab; tiles.js builds slab and railing from this
    balconies.append((cur, *p, z, np.arctan2(d[1], d[0]) % (2 * np.pi), wide, deep))


def eaves_(c, e, l, s, turn, near_g, eave, slope, look, deep, colour, roof):  # the strip that stands out under the roof, mitred with the next wall
    d = e[s] / l[s]
    o = np.array([d[1], -d[0]])
    ends = []
    for p, t, way in ((c[s], turn[0], -1), (c[s] + e[s], turn[1], 1)):
        joined = len(near_g) and shapely.contains_xy(near_g, *(p + d * way * 0.3 - o * 0.3)).any()
        ends.append(p + o * deep + d * way * (0 if joined or abs(t) > 1.9 else deep * np.tan(t / 2)))
    a, b, (A, B) = c[s], c[s] + e[s], ends
    lip = eave - slope * deep
    under = plain = 1 if look == "tiles" else STONE
    slope_(a, b, B, A, eave - 0.36, lip - 0.12, "plain", under)
    quad(A, B, lip - 0.12, lip, "plain", plain)
    slope_(A, B, b, a, lip, eave, "tiles" if slope else "plain", roof if slope else STONE, np.array([0.5, 0.5, 0, 0]) if slope else None)


def flat_tris(g):
    q = [x for x in shapely.get_parts(shapely.constrained_delaunay_triangles(g))]
    c = shapely.get_coordinates(shapely.orient_polygons(np.array(q))).reshape(-1, 4, 2)[:, :3] if q else np.zeros((0, 3, 2))
    return c.reshape(-1, 2)


OFFICE = ("office", "commercial", "hotel", "hospital", "university", "retail", "government", "public")
info, lamps = {}, []
for cur, ((key, t, _), (g, c, foot, low, planes, slope, eave, near)) in enumerate(zip(rows, plans)):
    seed = zlib.crc32(key.encode())
    hall = eave - low
    floors = int(np.clip(round(hall / 3.25), 1, 30))
    step = hall / floors
    colour = [0, 0, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13][seed % 16]
    info[key] = [round(float(v), 1) for v in (*shapely.get_coordinates(g.representative_point())[0], low, eave)] + [floors]
    if t.get("building") in ("church", "cathedral", "chapel", "monastery", "convent", "government", "public") or t.get("historic"):
        colour = seed % 2
    if t.get("barrier"):
        colour = 10
    look_ = HIDE.get("looks", {}).get(key.rstrip("i"))  # a house whose photo says otherwise: its own colours; no awnings, balconies or shops
    tint = seed // 16 % ROOFS
    style = 32 * (seed // 64 % 9 < 4) + 64 * (seed // 1024 % 8 == 0)  # balconies, tiles on the front
    rich, wall_kind = bool(fine[cur]) and not t.get("barrier") and not t.get("shed"), "wall"
    if rich:
        dice = np.random.default_rng(seed)
        all_floors, first_floor, with_dormers, with_tiles, look, deep = DISTRICT[where_ := district(*middle[cur])]
        lot = dice.random(6)
        level = 2 if lot[0] < all_floors else 1 if lot[0] < all_floors + first_floor else 0  # balconies: every floor, first floor, none
        k = photo_own.get(key[1:])
        k = int(dice.choice(np.argsort(((photo_at - middle[cur]) ** 2).sum(1))[:12])) if k is None else k
        if not (t.get("building") in ("church", "cathedral", "chapel", "monastery", "convent") or t.get("historic")):
            colour = photo_colour[k]
        level = min(photo_rails[k], 2) if key[1:] in photo_own else level
        style = 32 * (level == 2) + 64 * bool(photo_tiled[k] if key[1:] in photo_own else lot[1] < with_tiles)
        wall_kind = "balconies" if level else "windows"
        stats["fine: " + where_] += 1
    tone_ = 0
    modern = SMALL and not (t.get("barrier") or t.get("shed") or t.get("historic") or t.get("building") in ("church", "cathedral", "chapel", "monastery", "convent")) and (hall > 15 or slope == 0 and (hall > 17 or g.area > 700 or t.get("building") in OFFICE))
    if modern:  # tower blocks and offices: tiles.js draws one of three modern fronts for colours 29 to 31, in one of four tones
        office = t.get("building") in OFFICE or "office" in t or hall > 45
        colour = (29, 31, 31)[seed % 3] if office else (30, 30, 29)[seed % 3]
        style, level, rich, wall_kind = 32 * (seed // 64 % 4), 0, False, "wall"
        tone_ = seed // 256 % 4  # with style one of 16 paints (tiles.js); u starts at 1 + 64 * tone_. An odd one: flats with balconies that stand out, 1 with a wall, 3 with a railing
        stats["modern"] += 1
    if look_ is not None:
        style, level, wall_kind = 0, 0, "windows" if rich else "wall"
        colour = int(np.argmin(((plaster - rgb(look_["wall"])) ** 2).sum(1))) if "wall" in look_ else colour
        tint = int(np.argmin([((rgb(h) - rgb(look_["roof"])) ** 2).sum() for h in ROOF_COLOURS])) if "roof" in look_ else tint
    blank, u0 = (style, 1 + 64 * tone_) if modern else (0, 0)  # a wall without windows in the house's own paint
    c, c_to = outlines(g)
    turns = np.zeros((len(c), 2))
    if rich:  # how the outline bends at both ends of every wall
        ahead = [int(np.argmin(np.abs(c - q).sum(1))) for q in c_to]
        for s, j in enumerate(ahead):
            v, w = c_to[s] - c[s], c_to[j] - c[j]
            turns[s, 1] = turns[j, 0] = np.arctan2(v[0] * w[1] - v[1] * w[0], v @ w)
    tops = [[] for _ in c]
    e = c_to - c
    l = np.hypot(*e.T)
    lines = shapely.linestrings(np.stack([c, c + e], 1))
    roofed = 0.0
    roofs = [g]
    shed = bool(t.get("shed"))
    if planes:
        for q, n, o in planes:
            body = ring(q)
            grow = min(((body @ n.T - o).min(1)).max() + 3, 9)
            if len(planes) > 1:  # a wing runs on into the main roof, so that the two meet in a valley
                d = np.roll(body, -1, 0) - body
                m = body + d / 2
                inner = shapely.distance(shapely.boundary(g), shapely.points(m)) > 0.25
                for a, dd in zip(body[inner], d[inner]):
                    nn = np.array([dd[1], -dd[0]]) / max(np.hypot(*dd), 1e-6) * grow
                    q = unary_union([q, shapely.intersection(Polygon([a, a + dd, a + dd + nn, a + nn]), g)], grid_size=1 / 64)
                body = ring(poly(q)) if poly(q).area else body
            for k in range(len(n)):
                f = body
                for j in range(len(n)):
                    if j != k and len(f) > 2:
                        f = clip(f, n[k] - n[j], o[k] - o[j])
                if len(f) < 3 or (a2 := shapely.area(Polygon(f))) < 0.1:
                    continue
                z = eave + slope * np.clip(f @ n[k] - o[k], 0, 13)
                face = shapely.make_valid(Polygon(f))
                cut_ = len(planes) > 1 or len(g.interiors) or len(body) > len(ring(q))
                if cut_ and not g.buffer(0.01).covers(face):
                    face = shapely.intersection(face, g)  # courtyards stay open to the sky
                roofed += face.area
                roofs.append(face)
                if face.geom_type == "Polygon" and not face.interiors and face.area > 0.97 * face.convex_hull.area:
                    roofs.append(face.convex_hull)  # a fan also covers small notches in the outline
                    f = ring(face)
                    z = eave + slope * np.clip(f @ n[k] - o[k], 0, 13)
                    add(np.column_stack([f, z]), fan(len(f)), "tiles", tint, floors, v=eave - z)
                    shed and add(np.column_stack([f, z - 0.25])[::-1], fan(len(f)), "plain", 10, 0)  # the same roof from below
                else:
                    f3 = flat_tris(face)
                    f = f3 if len(f3) else f
                    z = eave + slope * np.clip(f @ n[k] - o[k], 0, 13)
                    len(f3) and add(np.column_stack([f3, z]), np.arange(len(f3)).reshape(-1, 3), "tiles", tint, floors, v=eave - z)
                    shed and add(np.column_stack([f3, z - 0.25])[::-1], np.arange(len(f3)).reshape(-1, 3), "plain", 10, 0)
                near_e = shapely.distance(lines[:, None], shapely.points(f)[None]) < 0.06
                for s, w in zip(*np.nonzero(near_e)):
                    tops[s].append((float(np.clip((f[w] - c[s]) @ e[s] / l[s] ** 2, 0, 1)), z[w]))
    else:
        f3 = flat_tris(g)
        add(np.column_stack([f3, np.full(len(f3), eave)]), np.arange(len(f3)).reshape(-1, 3), "flat", seed // 16 % FLATS, floors)
        boxed = False
        if (
            g.area > 60 and not shed and not t.get("barrier")
        ):  # what stands on the roof, from the laser: lift houses, chimney blocks, machines, as plain boxes along the walls
            p, z, _, _ = cells(where[cur])
            up_ = z > eave + 0.9
            if up_.sum() > 3:
                ij = (p[up_] - p.min(0)).astype(int)
                grid = np.zeros(ij.max(0) + 3, bool)
                grid[ij[:, 0] + 1, ij[:, 1] + 1] = True
                lab = nd.label(nd.binary_opening(grid, np.ones((2, 2))))[0][ij[:, 0] + 1, ij[:, 1] + 1]
                k = np.argmax(l)
                u = e[k] / l[k]
                turn_ = np.array([u, [-u[1], u[0]]])
                sizes = np.bincount(lab)[1:]
                for q in np.argsort(-sizes)[:14] + 1:
                    a = p[up_][lab == q]
                    if len(a) < 4:
                        continue
                    r = a @ turn_.T
                    (x0, y0), (x1, y1) = r.min(0) - 0.4, r.max(0) + 0.4
                    box_ = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) @ turn_
                    if len(a) < 0.45 * (x1 - x0) * (y1 - y0) or not g.buffer(0.3).contains(Polygon(box_)):
                        if not PIECE or len(a) < 30:
                            continue
                        # a big one that is no box: its own outline from the laser, a little inside the walls
                        own_ = poly(shapely.intersection(unary_union(shapely.box(*(a - 0.6).T, *(a + 0.6).T)).buffer(1).buffer(-1).simplify(1.6), g.buffer(-0.3)))
                        if own_.area < 25 or own_.interiors and not (own_ := Polygon(own_.exterior)).within(g):
                            continue
                        box_ = shapely.get_coordinates(shapely.geometry.polygon.orient(own_).exterior)[:-1]
                    lid = min(float(np.median(z[up_][lab == q])), eave + (30 if PIECE and len(a) > 60 else 9))
                    f3 = box_ if len(box_) == 4 else flat_tris(Polygon(box_))
                    add(np.column_stack([f3, np.full(len(f3), lid)]), fan(4) if len(box_) == 4 else np.arange(len(f3)).reshape(-1, 3), "flat", (seed // 16 + q) % FLATS, 0)
                    for a, b in zip(box_, np.roll(box_, -1, 0)):
                        add(np.array([[*a, eave], [*b, eave], [*b, lid], [*a, lid]]), [(0, 1, 2), (0, 2, 3)], "wall", colour, blank, np.full(4, u0))
                    stats["boxes on flat roofs"] += 1
                    boxed = True
        if PIECE and modern and not boxed and g.area > 90:  # the laser's grid missed it: every block of flats has a lift house and vents
            m_ = np.array(shapely.maximum_inscribed_circle(g).coords[0])
            k = np.argmax(l)
            u = e[k] / l[k]
            turn_ = np.array([u, [-u[1], u[0]]])
            for x, y, sx, sy, high_ in ((0, 0, 1.7, 1.4, 2.5), (3.6, 0.6, 0.35, 0.35, 1.3), (-3.4, -0.8, 0.6, 0.45, 1.1)):
                box_ = m_ + (np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * (sx, sy) + (x, y)) @ turn_
                if g.buffer(-0.4).contains(Polygon(box_)):
                    add(np.column_stack([box_, np.full(4, eave + high_)]), fan(4), "flat", (seed // 16 + 1) % FLATS, 0)
                    for a, b in zip(box_, np.roll(box_, -1, 0)):
                        add(np.array([[*a, eave], [*b, eave], [*b, eave + high_], [*a, eave + high_]]), [(0, 1, 2), (0, 2, 3)], "wall", colour, blank, np.full(4, u0))
            stats["flat roofs with a lift house of ours"] += 1
    if planes and roofed < 0.95 * g.area:
        stats["roof smaller than the outline"] += 1
    if shed:  # the underside of a flat one, and posts at the edge where no road is
        f3 = flat_tris(g)
        planes or add(np.column_stack([f3, np.full(len(f3), eave - 0.25)])[::-1], np.arange(len(f3)).reshape(-1, 3), "plain", 10, 0)
        rim = poly(g.buffer(-0.5)).exterior
        for at_ in np.arange(1, rim.length, 12):
            x, y = rim.interpolate(at_).coords[0]
            if not road[int(y - Y0), int(x - X0)]:
                sq = np.array([[x - 0.2, y - 0.2], [x + 0.2, y - 0.2], [x + 0.2, y + 0.2], [x - 0.2, y + 0.2]])
                gz = float(sample(ground, x, y)) - 0.3
                for a, b in zip(sq, np.roll(sq, -1, 0)):
                    add(np.array([[*a, gz], [*b, gz], [*b, eave], [*a, eave]]), [(0, 1, 2), (0, 2, 3)], "wall", 8, 0)
    way_ = unary_union([passages.geometries[j] for j in passages.query(g, "intersects")])
    hole = shapely.intersection(g, way_)
    hole = None if hole.area < 2 else hole
    if hole is not None:  # an arched way through the house: open below, side walls and a ceiling
        gz = float(sample(ground, *shapely.get_coordinates(shapely.segmentize(hole, 2)).T).max())
        lid = max(min(max(gz + 2.6, min(gz + 4.2, eave - 0.4)), eave - 0.05), gz + 2.0)  # high enough at its highest step, even where the roof is lower
        # the end of an alley outside is cut round out of the front, and the roof runs on over it: without a ceiling there nobody gets in (Largo do Carmo, way 1225126329)
        over = shapely.intersection(unary_union(roofs), way_)
        f3 = flat_tris(shapely.make_valid(unary_union([q for q in shapely.get_parts(over) if q.geom_type == "Polygon"])))
        add(np.column_stack([f3, np.full(len(f3), lid)])[::-1], np.arange(len(f3)).reshape(-1, 3), "plain", colour, 0)
        stats["with a passage"] += 1
        for q in shapely.get_parts(hole):
            if q.geom_type != "Polygon":
                continue
            w = ring(q)
            for a, b in zip(w, np.roll(w, -1, 0)):
                if shapely.distance(shapely.boundary(g), Point((a + b) / 2)) > 0.1:
                    ga, gb = sample(ground, *np.array([a, b]).T) - 0.3
                    add(np.array([[*b, gb], [*a, ga], [*a, lid], [*b, lid]]), [(0, 1, 2), (0, 2, 3)], "plain", colour, 0)
    for s in range(len(c)):
        if l[s] < 0.01:
            continue
        stats["narrow walls that used to be a slot"] += bool(l[s] < 0.1)
        a, b = c[s], c_to[s]
        out_ = np.array([e[s][1], -e[s][0]]) / l[s]
        up = {0.0: eave, 1.0: eave}
        for f, z in tops[s]:
            f = round(f, 2)
            up[f] = max(up.get(f, eave), z)
        f = np.array(sorted(up))
        hi = np.array([up[x] for x in f])
        cap = (hi[None] + 1.05 * (slope if planes else 0) * l[s] * np.abs(f[:, None] - f[None])).min(1)  # a wall top never climbs steeper than its roof
        stats["spikes cut off wall tops"] += bool((hi - cap).max() > 0.5)
        hi = cap
        q = a + e[s] * np.linspace(0.08, 0.92, 5)[:, None] + out_ * 0.5
        beside = np.full(5, -99.0)
        for j in near:
            if group[j] != group[i]:
                continue
            beside = np.maximum(beside, np.where(shapely.contains_xy(tree.geometries[j], *q.T), eaves[j] - 0.1, -99.0))
        blind = (beside > -99).mean() > 0.5
        if not planes and not blind and not shed and not t.get("barrier") and l[s] > 1.5 and g.area > 60:  # a low wall round a flat roof
            hi = hi + 0.8
            b_, a_ = c[s], c[s] + e[s]
            add(np.array([[*a_, eave], [*b_, eave], [*b_, eave + 0.8], [*a_, eave + 0.8]]), [(0, 1, 2), (0, 2, 3)], "wall", colour, blank, np.full(4, u0))
        under = beside.min() if (beside > -99).all() else -99
        if under >= hi.max() - 0.1:
            stats["walls hidden by the neighbour"] += 1
            continue
        pts = a + e[s] * f[:, None]
        mid = sample(ground, *(a + e[s] * np.linspace(0, 1, 5)[:, None]).T)
        line = mid[0] + (mid[-1] - mid[0]) * np.linspace(0, 1, 5)
        sag = max((line - mid).max(), 0)
        if SMALL:  # five points miss a hollow under a long wall: one every 2 m, and half a metre before it
            v = np.linspace(0, 1, max(5, int(l[s] / 2)))[:, None]
            sag = max(sag, *((mid[0] + (mid[-1] - mid[0]) * v[:, 0] - drawn(a + e[s] * v + out_ * o)).max() for o in (0, 0.2)))
        bottom = np.maximum(mid[[0, -1]] - HIDE.get("feet", {}).get(key, 0.3) - sag, under)
        spans = [(0.0, 1.0, None)]
        if hole is not None and (x := shapely.intersection(lines[s], way_)).length > min(0.5, 0.6 * l[s]):  # not with hole: its edge lies on this wall only up to rounding
            r = [float((np.array(v) - a) @ e[s] / l[s] ** 2) for y in shapely.get_parts(x) for v in y.coords]
            r0, r1 = max(min(r), 0), min(max(r), 1)
            if (r1 - r0) * l[s] > 8:  # an arcade along the street: whole windows beside it, a pillar every 5 m
                n_ = max(1, round(l[s] / 2.75))
                r0, r1 = np.ceil(r0 * n_ - 0.05) / n_, np.floor(r1 * n_ + 0.05) / n_
                for v in np.linspace(r0, r1, max(2, round((r1 - r0) * l[s] / 5)) + 1)[1:-1]:
                    w_ = c[s] + e[s] * v - out_ * 0.3
                    sq = w_ + np.array([[-0.25, -0.25], [0.25, -0.25], [0.25, 0.25], [-0.25, 0.25]]) @ np.array([e[s] / l[s], out_])
                    gz = float(sample(ground, *w_)) - 0.3
                    for p_, q_ in zip(sq, np.roll(sq, -1, 0)):
                        add(np.array([[*p_, gz], [*q_, gz], [*q_, lid], [*p_, lid]]), [(0, 1, 2), (0, 2, 3)], "plain", colour, 0)
                stats["with an arcade"] += 1
            spans = [(0.0, r0, None), (r0, r1, lid), (r1, 1.0, None)]
        mid_ = Point(c[s] + e[s] / 2 + out_)
        shop = 128 * bool(len(busy.query(mid_, "dwithin", 11)) or (seed // 4096 % 5 == 0 and road_near[int(mid_.y - Y0), int(mid_.x - X0)]))
        if PIECE and not shop and not blind and len(k := busy.query(mid_, "dwithin", 34)):  # a wide avenue: its middle line lies far from the front, but the front looks at it
            k = busy.geometries[k]
            to_ = shapely.get_coordinates(shapely.shortest_line(mid_, k[np.argmin(shapely.distance(mid_, k))]))
            to_ = to_[1] - to_[0]
            shop = 128 * bool(to_ @ out_ > 0.75 * np.hypot(*to_))
        shop *= bool(np.ptp(mid) < max(0.7, 0.07 * l[s]))  # no shop window high above a steep street
        if l[s] > 5 and hall > 5 and not modern and not blind and not t.get("barrier") and not shed and road_near[int(mid_.y - Y0), int(mid_.x - X0)]:
            lamps.append((*(mid_.coords[0] - 0.95 * out_), mid[2] + 4.3, np.arctan2(out_[1], out_[0])))
        bays = 0 if t.get("barrier") or shed or SMALL and HALL(g) and not modern or l[s] < 1.7 or hall < 2.6 else max(1, round(l[s] / 2.75))
        bays = min(bays, 62) if modern else bays
        own = rich and not blind and bays > 0
        street_ = own and public[int(mid_.y - Y0), int(mid_.x - X0)]
        shop = 128 if street_ and where_ == "baixa" else shop  # shops and warehouses all along
        shop = 0 if look_ is not None else shop
        door = int(dice.integers(bays) if bays < 4 else dice.integers(1, bays - 1)) if own else 0
        turn_u = u0 if modern else (3 - door) % 8 if street_ else 4 if own else 0  # tiles.js draws a door in every window row 3, 11, 19... of the ground floor
        if own and hi.max() - eave < 0.95 and l[s] > 1:
            extra_ = True
            eaves_(c, e, l, s, turns[s], near_g=tree.geometries[near], eave=eave, slope=slope if planes else 0, look=look, deep=deep, colour=colour, roof=tint)
            extra_ = False
        if shed:
            spans = [(0.0, 1.0, eave - 1.3)]
        five = np.linspace(0, 1, 5)
        base5 = np.maximum(mid, beside)  # where the wall starts to be seen: the street, or the neighbour's roof
        for r0, r1, base_ in spans:
            if r1 - r0 < 0.01:
                continue
            some = np.interp([r0, r1], five, mid)
            n_ = max(1, min(int(np.ceil(abs(some[1] - some[0]) / 1.2)), round((r1 - r0) * bays)))
            steps_ = np.unique(np.r_[r0, np.round(np.linspace(r0, r1, n_ + 1)[1:-1] * max(bays, 1)) / max(bays, 1), r1])
            for r0, r1 in zip(steps_, steps_[1:]):  # on a steep street the rows of windows follow the ground in steps
                m_ = (r0 + r1) / 2
                room = eave - float(np.interp(m_, five, base5))
                covered = np.interp(m_, five, beside) > -50
                rows_ = (
                    0
                    if not bays or r1 - r0 < 0.02
                    else (int(room / step) + 1 if room > 6.5 else 0)
                    if covered
                    else int(np.clip(round(room / step), 1, 30))
                )
                ff = np.unique(np.r_[r0, f[(f > r0) & (f < r1)], r1])
                hz = np.interp(ff, f, hi)
                b0, b1 = np.interp([r0, r1], [0, 1], bottom) if base_ is None else (base_, base_)
                split_ = None
                if street_ and not covered and base_ is None:  # the ground floor takes up what is left between the rows above and the street, measured at the door
                    at_door = (door % 8 + 0.5) / bays
                    room = eave - float(np.interp(at_door if r0 < at_door < r1 else m_, five, base5))
                    rows_ = int(np.clip(int((room - 2.6) / step) + 1, 1, 30))
                    split_ = eave - (rows_ - 1) * step
                    room = rows_ * step if abs(room - rows_ * step) < 0.25 else room  # it fits as it is: one piece
                top_p = np.column_stack([a + e[s] * ff[:, None], np.maximum(hz, [*(max(b0, b1) + 0.02,) * len(ff)])])
                low_p = np.array([[*(a + e[s] * r0), b0], [*(a + e[s] * r1), b1]])
                pts3 = np.concatenate([low_p, top_p])
                uu = np.r_[r0, r1, ff] * bays + turn_u
                vv = (eave - pts3[:, 2]) / step
                n = len(ff)
                code_ = min(rows_, 31) + style + (0 if covered else shop) if rows_ else style if modern else 0
                if split_ is not None:
                    foot_ = lambda z: rows_ - 1 + (split_ - z) / (room - (rows_ - 1) * step)
                    if rows_ == 1:
                        vv = foot_(pts3[:, 2])
                    elif room != rows_ * step and split_ - 0.05 > max(b0, b1):
                        w0, w1 = low_p[0, :2], low_p[1, :2]
                        add(np.array([[*w0, b0], [*w1, b1], [*w1, split_], [*w0, split_]]), [(0, 1, 2), (0, 2, 3)], wall_kind, colour, code_, uu[[0, 1, 1, 0]], np.clip([foot_(b0), foot_(b1), rows_ - 1, rows_ - 1], -8, 40))
                        pts3[:2, 2] = split_
                        vv[:2] = rows_ - 1
                    d_, floor_ = e[s] / l[s], eave - room
                    wide = l[s] / bays
                    extra_ = True
                    whole = range(int(np.ceil(r0 * bays - 0.01)), int(r1 * bays + 0.01))
                    for row in range(rows_ - 1) if level == 2 else [rows_ - 2] if level and rows_ > 1 else []:
                        z_ = eave - (row + 1) * step + 0.10
                        if z_ < floor_ + 2.5:
                            continue
                        if len(whole) > 1 and lot[2] < 0.25 and row == rows_ - 2:  # one long balcony
                            balcony(a + d_ * wide * (whole[0] + len(whole) / 2), d_, wide * len(whole) - 0.5, 0.45, z_)
                            continue
                        for w in whole:
                            balcony(a + d_ * wide * (w + 0.5), d_, 2 * min(0.54, wide * 0.42) + 0.5, 0.42 if look == "stone" else 0.36, z_)
                            stats["balconies"] += 1
                    if shop and room - (rows_ - 1) * step > 3.05:
                        for w in range(int(np.floor((r0 * bays + turn_u) / 3)), int(np.ceil((r1 * bays + turn_u) / 3))):  # the windows of one shop: three beside each other
                            q = [x for x in whole if (x + turn_u) // 3 == w and (x + turn_u) % 8 != 3]
                            if dice.random() < 0.3 and q and q[-1] - q[0] == len(q) - 1:
                                p0, p1, cloth = a + d_ * (wide * q[0] + 0.25), a + d_ * (wide * (q[-1] + 1) - 0.25), int(dice.choice(AWNING))
                                P0, P1 = p0 + out_ * 0.95, p1 + out_ * 0.95
                                slope_(P0, P1, p1, p0, floor_ + 2.42, floor_ + 2.9, "plain", cloth)
                                slope_(p0, p1, P1, P0, floor_ + 2.88, floor_ + 2.40, "plain", cloth)
                                quad(P0, P1, floor_ + 2.20, floor_ + 2.42, "plain", cloth)
                                stats["awnings"] += 1
                    extra_ = False
                if PIECE and modern and rows_ > 1 and not covered and base_ is None:
                    d_, wide, floor_ = e[s] / l[s], l[s] / bays, eave - rows_ * step
                    whole = range(int(np.ceil(r0 * bays - 0.01)), int(r1 * bays + 0.01))
                    if colour == 30 and tone_ % 2 and l[s] > 6:  # over two windows each, where tiles.js draws the doors to them
                        for w in whole:
                            if (w + 1 + style // 32) % 4 == 2 and w + 1 in whole:
                                for row in range(rows_ - 1):
                                    balconies.append((cur, *(a + d_ * wide * (w + 1)), eave - (row + 1) * step, np.arctan2(d_[1], d_[0]) % (2 * np.pi), 2 * wide - 0.25, (20000 + 4 * tone_ + style // 32) / 1000))
                                    stats["balconies on flats"] += 1
                    if shop:
                        for w in whole:
                            if w % 3 == 0 and w + 2 in whole and zlib.crc32(f"{key} {s} {w}".encode()) % 10 < 4:
                                extra_, cloth = True, AWNING[seed // 1024 % 3]
                                p0, p1 = a + d_ * (wide * w + 0.35), a + d_ * (wide * (w + 3) - 0.35)
                                P0, P1 = p0 + out_ * 1.2, p1 + out_ * 1.2
                                slope_(P0, P1, p1, p0, floor_ + 2.42, floor_ + 2.95, "plain", cloth)
                                slope_(p0, p1, P1, P0, floor_ + 2.93, floor_ + 2.40, "plain", cloth)
                                quad(P0, P1, floor_ + 2.20, floor_ + 2.42, "plain", cloth)
                                quad(p0, P0, np.array([floor_ + 2.42, floor_ + 2.20]), np.array([floor_ + 2.95, floor_ + 2.42]), "plain", cloth)  # the two ends closed
                                quad(P1, p1, np.array([floor_ + 2.20, floor_ + 2.42]), np.array([floor_ + 2.42, floor_ + 2.95]), "plain", cloth)
                                extra_ = False
                                stats["awnings on flats"] += 1
                add(
                    pts3,
                    [(0, 1, 1 + n)] + [(0, 2 + k + 1, 2 + k) for k in range(n - 1)],
                    wall_kind if own else "wall",
                    colour,
                    code_,
                    uu,
                    np.clip(vv, -8, 40),
                )
    if rich and planes:  # dormers above the street fronts, chimneys on the party walls
        extra_ = True

        def rise(p):  # how far a point of the roof lies behind its nearest eave; -1 off the roof
            q = [min((p @ n.T - o).min(), 13) for body, n, o in planes if shapely.contains_xy(body, *p)]
            return max(q, default=-1)

        roof_, party_ = tint, []
        for s in np.flatnonzero(l > 2.4):
            d_ = e[s] / l[s]
            o_ = np.array([d_[1], -d_[0]])
            m_ = c[s] + e[s] / 2
            if shapely.contains_xy(tree.geometries[near], *(m_ + o_ * 0.5)).any():
                party_.append(s)
                continue
            if lot[3] > with_dormers or l[s] < 4 or not public[int(m_[1] + o_[1] - Y0), int(m_[0] + o_[0] - X0)]:
                continue
            bays = max(1, round(l[s] / 2.75))
            for w in range(bays % 2 if bays > 2 else 0, bays, 2):
                p = c[s] + e[s] * (w + 0.5) / bays - o_ * 0.9
                for tall in (1.45, 1.2, 1.0):
                    back = tall / (slope - 0.06)
                    if all(abs(rise(p + d_ * x - o_ * y) - 0.9 - y) < 0.06 for x in (-0.65, 0.65) for y in (0, back)):
                        break
                else:
                    continue
                z = eave + slope * 0.9
                a, b = p - d_ * 0.62, p + d_ * 0.62
                A, B = a - o_ * back, b - o_ * back
                quad(a, b, z - 0.05, z + tall, "dormer", 0, np.array([0, 1.0, 1, 0]), np.array([1.0, 1, 0, 0]))
                top_ = z + tall + 0.06 * back
                add(np.array([[*a, z], [*a, z + tall], [*A, top_]]), [(0, 1, 2)], "plain", colour, 0)
                add(np.array([[*b, z], [*B, top_], [*b, z + tall]]), [(0, 1, 2)], "plain", colour, 0)
                h_ = o_ * 0.14
                slope_(a + h_ - d_ * 0.1, b + h_ + d_ * 0.1, B + d_ * 0.1, A - d_ * 0.1, z + tall - 0.01, top_, "tiles", roof_, np.array([-0.5, -0.5, -2.5, -2.5]))
                stats["dormers"] += 1
        for s in sorted(party_, key=lambda s: -l[s])[: 1 + (g.area > 130)]:
            d_ = e[s] / l[s]
            o_ = np.array([d_[1], -d_[0]])
            long_ = min(0.6 + 1.1 * dice.random(), l[s] / 3)
            p = c[s] + e[s] * dice.uniform(0.3, 0.7) - o_ * 0.42
            q = np.array([p + d_ * x * long_ / 2 + o_ * y * 0.24 for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
            high_ = [rise(x) for x in q]
            if min(high_) < 0:
                continue
            z, tall = eave + slope * min(high_) - 0.1, eave + slope * max(high_) + 0.9 + 0.7 * dice.random()
            for a, b in zip(q, np.roll(q, -1, 0)):
                quad(a, b, z, tall, "plain", colour)
            add(np.column_stack([q, np.full(4, tall)]), fan(4), "plain", 12, 0)
            stats["chimneys"] += 1
        extra_ = False
lamps = np.array(sorted(lamps))
kept, grid = [], collections.defaultdict(list)  # a lantern on the wall every 22 m or so, as in the old streets
for q in lamps:
    cx, cy = int(q[0] // 22), int(q[1] // 22)
    if all(np.hypot(*(q[:2] - o)) > 22 for i in (-1, 0, 1) for j in (-1, 0, 1) for o in grid[cx + i, cy + j]):
        grid[cx, cy].append(q[:2])
        kept.append([round(float(v), 2) for v in q])
say(len(kept), "lanterns on walls")
V, F, O_, X_ = np.concatenate(V), np.concatenate(F), np.concatenate(O_), np.concatenate(X_)
say(int(X_.sum()), "triangles of balconies, eaves, chimneys, dormers, awnings")
say(f"{len(F)} triangles, {len(V)} corners", dict(stats))

# ---------- trees: every top of the leaf canopy the laser sees outside houses, streets and water; a wood gets fewer, bigger crowns
tall = np.nan_to_num(top - ground)
shut = nd.binary_dilation(label > 0, iterations=2) | raster([(AREA.buffer(-3), 1)], np.uint8).astype(bool).__invert__() | (ground < -8.5)
leaf = raster([(shapely.polygons(q[:, :2]), 1) for q in M["X"][np.isin(M["K"], [11])]], np.uint8) > 0
towers = nd.binary_dilation((tall > 34) & (label == 0), iterations=7)  # the foot of a crane or of a high bridge is no tree
tall = np.where(shut | (tall > 32) | (tall < 2.6), 0, tall)
soft = nd.gaussian_filter(tall, 1.2)
wood = nd.uniform_filter((tall > 2.6).astype(np.float32), 41) > 0.5
spots = []
deck = np.zeros((NY, NX), bool)
for size, m in ((7, ~wood), (13, wood)):
    peak = (soft == nd.maximum_filter(soft, size)) & (soft > 1.6) & m
    j, i = np.nonzero(peak)
    h = nd.maximum_filter(tall, 3)[j, i]
    spots.append(np.column_stack([i + X0, j + Y0, h, np.full(len(j), 0.42 * size * (1.25 if size > 7 else 1))]))
spots = np.concatenate(spots)
known = np.array(
    [xy(f["geometry"]["y"], f["geometry"]["x"]) for f in osm.city("trees") if f["geometry"].get("x")]
    + [
        P[k]
        for n in ("osm", "west", "north", "east")
        for f in (HERE / "cache").glob(f"{n}-*.json")
        for e in json.loads(f.read_text())["elements"]
        if e["type"] == "node" and e.get("tags", {}).get("natural") == "tree"
        for k in [e["id"]]
    ]
)
from scipy.spatial import cKDTree

known = known[shapely.contains_xy(AREA, *known.T)]
twice = np.array(sorted(cKDTree(known).query_pairs(2.5)))
known = np.delete(known, np.unique(twice[:, 1]), 0)  # in both lists
free_top = np.where((label > 0) | ~np.isfinite(top), 0, np.nan_to_num(top - ground))  # a crown may lean over a street, a house is no crown
near_top = nd.maximum_filter(free_top, 5)[(known[:, 1] - Y0).astype(int), (known[:, 0] - X0).astype(int)]
near_top[near_top > 34] = 8  # it stands under a bridge
tall_ = np.where(near_top > 2.2, near_top, 3.6)  # nothing in the laser: planted since, or small
far_ = cKDTree(known).query(spots[:, :2])[0]
si, sj = (spots[:, 0] - X0).astype(int), (spots[:, 1] - Y0).astype(int)
cover = np.column_stack(np.nonzero(tall > 2.6))
rough = np.abs(tall - nd.uniform_filter(tall, 3))[sj, si]
group = cKDTree(spots[:, :2]).query(spots[:, :2], 4)[0][:, 3] < 16
yard = ~road[sj, si] & (ground[sj, si] > -4) & (spots[:, 2] > 3.5) & (rough > 0.35)
ok = (far_ > 0.45 * spots[:, 3] + 2) & (
    leaf[sj, si] | group & ~road[sj, si] & (spots[:, 2] > 4) & (ground[sj, si] > -4) | yard
) & ~towers[sj, si] & ~shapely.contains_xy(bridge_road, *spots[:, :2].T)  # otherwise it may be a lorry, a crane or a lamp
spots = np.concatenate([np.column_stack([known, tall_.clip(0, 32), np.zeros(len(known))]), spots[ok]])
listed = np.arange(len(spots)) < len(known)
near_, who_ = cKDTree(spots[:, :2]).query(cover[:, ::-1] + (X0, Y0), distance_upper_bound=9)
size = np.bincount(who_[np.isfinite(near_)], minlength=len(spots))
spots[:, 3] = np.sqrt(size / np.pi) * 1.12  # each crown as wide as the canopy that is nearest to it
spots[:, 3] = np.clip(spots[:, 3], np.maximum(1.3, 0.17 * spots[:, 2]), np.minimum(8, np.maximum(1.4, 0.62 * spots[:, 2])))
grows = (shapely.area(shapely.polygons(M["X"][:, :, :2])) > 0.01) & ~np.isin(
    M["K"], [KINDS.index(k) for k in ("asphalt", "sett", "tram", "rail", "ballast", "tram_up", "steps", "lane", "pool")]
)
soil = shapely.STRtree(shapely.polygons(M["X"][grows][:, :, :2]))
stands = np.zeros(len(spots), bool)
stands[soil.query(shapely.points(spots[:, :2]), "intersects")[0]] = True
stands[label[(spots[:, 1] - Y0).astype(int), (spots[:, 0] - X0).astype(int)] > 0] = False
walls = shapely.STRtree(geo)
room = shapely.distance(shapely.points(spots[:, :2]), walls.geometries[walls.nearest(shapely.points(spots[:, :2]))])
stands[room < 0.5] = False
stands[shapely.STRtree(shapely.polygons(M["X"][~grows][:, :, :2])).query(shapely.points(spots[:, :2]), "dwithin", distance=0.5)[0]] = False  # no trunk across a kerb
spots[:, 3] = np.minimum(spots[:, 3], np.maximum(1.2, room * 1.2 + 0.3))  # a crown beside a house is as wide as there is room
mid3 = M["X"].mean(1)
decks = shapely.STRtree(shapely.polygons(M["X"][mid3[:, 2] > sample(ground, *mid3[:, :2].T) + 1.4][:, :, :2]))
stands[decks.query(shapely.points(spots[:, :2]), "dwithin", distance=1.5)[0]] = False  # no crown through a bridge
stands &= ~shapely.dwithin(unary_union([Polygon(q) for q in HIDE.get("keep_free", [])]), shapely.points(spots[:, :2]), 2)
stands &= ~shapely.contains(NOT_HERE, shapely.points(spots[:, :2]))
say("trees left out: on a road, rails, water or a house", int((~stands).sum()))
spots, listed = spots[stands], listed[stands]
drawn = M["X"][grows]  # a trunk starts on the triangle that is drawn under it, not on the finer height grid
a, b = soil.query(shapely.points(spots[:, :2]), "intersects")
n = np.cross(drawn[b, 1] - drawn[b, 0], drawn[b, 2] - drawn[b, 0])
foot = drawn[b, 0, 2] - ((spots[a, :2] - drawn[b, 0, :2]) * n[:, :2]).sum(1) / np.where(np.abs(n[:, 2]) < 1e-6, 1, n[:, 2])
base_z = sample(ground, spots[:, 0], spots[:, 1]).astype(float)
foot = foot.clip(base_z[a] - 4, base_z[a] + 4)
spots = np.column_stack([spots, base_z])
spots[a, 4] = foot
say(len(spots), "trees,", int(listed.sum()), "of them where the lists say")

# ---------- write: whole houses in the tile of their middle
c = np.array([shapely.get_coordinates(p[0].centroid)[0] for p in plans])
balconies = np.array(balconies, float).reshape(-1, 7)
tid = (((c[:, 0] - X0) // TILE) * 1000 + (c[:, 1] - Y0) // TILE).astype(int)
tt = (((spots[:, 0] - X0) // TILE) * 1000 + (spots[:, 1] - Y0) // TILE).astype(int)
start = np.searchsorted(O_, np.arange(len(plans) + 1))
index, total, done = [], collections.Counter(), HERE / "tiles"
for f in [*done.glob("*.house"), *done.glob("*.more")]:
    f.unlink()
for t in np.union1d(np.unique(tid), np.unique(tt)):
    ix, iy = X0 + t // 1000 * TILE, Y0 + t % 1000 * TILE
    hs = np.flatnonzero(tid == t)
    sizes = []
    for file in ("house", "more"):  # houses and trees; what is only drawn close by, in the same form
        runs, n, fs, which = [], 0, [], file == "more"
        for h in hs:
            q = F[start[h] : start[h + 1]][X_[start[h] : start[h + 1]] == which]
            if len(q) or not which:
                runs.append([rows[h][0], info[rows[h][0]][:2], int(n), len(q)])  # where it is, for hiding it as a whole
            n += len(q)
            fs.append(q)
        f = np.concatenate(fs) if fs else np.zeros((0, 3), int)
        used, idx = np.unique(f, return_inverse=True)
        v = V[used]
        vert = np.zeros(len(v), np.dtype([("p", "<u2", 4), ("v", "<u2"), ("c", "u1"), ("f", "u1")]))
        if len(v):
            lo, hi_ = v[:, :2].min(0) - (ix, iy), v[:, :2].max(0) - (ix, iy)
            assert lo.min() > -128 and hi_.max() < TILE + 143, (t, lo, hi_)
        vert["p"] = np.round(np.column_stack([(v[:, 0] - ix + 128) * 125, (v[:, 1] - iy + 128) * 125, (v[:, 2] + 20) * 250, v[:, 3] * 256])).clip(
            0, 65535
        )
        vert["v"] = np.round((v[:, 4] + 8) * 1024).clip(0, 65535)
        vert["c"], vert["f"] = v[:, 5], v[:, 6]
        vert, back_ = np.unique(vert, return_inverse=True)
        idx = back_.reshape(-1)[idx.reshape(-1)]
        v_top = v[:, 2].max() if len(v) else 0
        seen, at_ = np.unique(idx, return_index=True)
        rank = np.argsort(at_)
        new = np.empty(len(seen), int)
        new[rank] = np.arange(len(seen))
        vert, idx, v = vert[rank], new[idx], vert  # equal corners once, in the order they are used
        s = spots[(tt == t) & (not which)]
        s = s[np.lexsort((s[:, 0], s[:, 1]))]
        tr = (
            np.round(
                np.column_stack(
                    [
                        (s[:, 0] - ix + 128) * 125,
                        (s[:, 1] - iy + 128) * 125,
                        (s[:, 4] + 20) * 250,
                        s[:, 2] * 1000,
                        s[:, 3] * 1000,
                    ]
                )
            )
            .clip(0, 65535)
            .astype("<u2")
        )
        q = balconies[np.isin(balconies[:, 0], hs) & which]  # in the order of the houses
        many = np.bincount(q[:, 0].astype(int), minlength=len(rows))
        slabs = np.round(np.column_stack([(q[:, 1] - ix + 128) * 125, (q[:, 2] - iy + 128) * 125, (q[:, 3] + 20) * 250, q[:, 4] * 10000, q[:, 5:] * 1000])).astype("<u2")
        railed = [[rows[h][0], info[rows[h][0]][:2], int(many[h])] for h in hs if many[h]]
        head = json.dumps({"n": len(v), "m": int(idx.size), "trees": len(s), "runs": [] if which else runs, "extra": runs if which else [], "balconies": railed}, separators=(",", ":")).encode()
        head += b" " * (-len(head) % 4)
        wide = len(v) > 65535
        raw = (
            struct.pack("<I", len(head))
            + head
            + vert["p"].tobytes()
            + vert["v"].tobytes()
            + tr.tobytes()
            + (b"" if (len(v) + 5 * len(s)) % 2 == 0 else b"\0\0")
            + vert["c"].tobytes()
            + vert["f"].tobytes()
            + (b"" if len(v) % 2 == 0 else b"\0\0")
            + idx.astype("<u4" if wide else "<u2").tobytes()
            + slabs.tobytes()
        )
        zipped = gzip.compress(raw, 9, mtime=0)
        if which and not (len(idx) or len(q)):
            sizes.append(0)
            continue
        (done / f"{t}.{file}").write_bytes(zipped)
        total[file] += len(zipped)
        sizes.append((round(float(v_top), 1), len(idx) // 3, len(s)) if not which else len(idx) // 3 + 14 * len(q))
    index.append([int(t), *sizes[0], sizes[1]])  # top, triangles, trees, triangles of the second file
(HERE / "data/houses.json").write_text(json.dumps({"tiles": index, "houses": info, "lamps": kept}, separators=(",", ":")))
say(len(index), "tiles,", {k: round(v / 1e6, 2) for k, v in total.items()}, "MB")
