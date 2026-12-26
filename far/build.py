# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Streets, squares, rails, parks and quays of far/: map outlines + ground height -> far/tiles/*.tile and far/data/*.json.
python3 tools/slot.py uv run -q --with numpy --with scipy --with rasterio --with pyproj --with "shapely>=2.1" --with triangle python far/build.py
1. every outline is drawn into one plan, 2. each piece of the plan gets one kind of surface (no overlaps, no gaps), 3. the plan is cut into triangles that follow the ground, tile by tile."""

import collections, gzip, json, shutil, struct, sys, time
import numpy as np, shapely, triangle
from rasterio.features import rasterize, shapes
from rasterio.transform import Affine
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from shapely import LineString, Polygon, box, unary_union
from shapely.ops import substring
from ground import CORNERS, HERE, NX, NY, RIVER, X0, X1, Y0, Y1, fill, sample
import osm
from even import even, key
from osm import SETT, kind, load, number, places, width
from stands import stands

KINDS = [
    "asphalt",
    "sett",
    "tram",
    "rail",
    "ballast",
    "tram_up",
    "steps",
    "lane",
    "square",
    "pavement",
    "path",
    "green",
    "block",
    "quay",
    "pool",
    "stone",
]  # numbers used in main.js too
K = {k: i for i, k in enumerate(KINDS)}
LOW = [K[k] for k in ("asphalt", "sett", "tram", "rail", "ballast")]
KERB = 0.12
TILE = 256
FINE = 128
STREETY = [K[k] for k in ("asphalt", "sett", "tram", "rail", "ballast", "tram_up", "steps", "lane", "square", "pavement", "path")]
t0 = time.time()
say = lambda *a: print(f"{time.time() - t0:5.0f} s", *a, flush=True)
HIDE = json.loads((HERE / "data/hide.json").read_text())
AREA = Polygon(CORNERS)
LAWN = ("w933324134",)  # building sites of the map that are lawn by now: before the steps of the Alvalade stadium (Main, 25 December)
SMALL = (HERE / "data/area.json").exists()  # a small city of its own (small.py): no live one before it, whose heights would have to stay
PLACES = places(fresh=True)
shapely.prepare(AREA)
JOIN = lambda g: unary_union([x for x in g if x is not None and not x.is_empty], grid_size=1 / 16) if len(g) else Polygon()

# ---------- what is in the map
NODES, P, REFS, T, L, A = load()
inside = lambda g: g.intersects(AREA)
A = {k: v for k, v in A.items() if inside(v[1])}
L = {i: g for i, g in L.items() if inside(g)}
T = {i: t for i, t in T.items() if i in L}
base = np.load(HERE / "cache/ground.npz")["z"]
top = np.load(HERE / "cache/top.npy", mmap_mode="r")
for q in HIDE.get("level", []):  # where the laser could not see the ground: under the station's roof, under a monument's steps
    if "fill" in q:  # a building site, dug up when the laser flew: the ground runs on across it from all sides
        g = Polygon(q["fill"])
        x0, y0, x1, y1 = (np.array(g.bounds) - (X0 + 20, Y0 + 20, X0 - 20, Y0 - 20)).astype(int)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        z, in_ = base[y0:y1, x0:x1], shapely.contains_xy(g, xx + X0, yy + Y0)
        known = ~in_ & (z > np.median(z[~in_]) - 1.5)  # a trench beside it says nothing about the street
        z[in_] = fill(np.where(known, z, 0).astype(np.float32), known.astype(np.float32))[in_]
        continue
    g = shapely.union_all([A[k][1] for k in q["areas"]]).buffer(1) if "areas" in q else shapely.Point(q["circle"][:2]).buffer(q["circle"][2])
    x0, y0, x1, y1 = (np.array(g.bounds) - (X0, Y0, X0, Y0)).astype(int)
    yy, xx = np.mgrid[y0 : y1 + 2, x0 : x1 + 2]
    base[y0 : y1 + 2, x0 : x1 + 2][shapely.contains_xy(g, xx + X0, yy + Y0)] = q["z"]
say(len(T), "lines", len(A), "areas")
BRIDGE = lambda t: t.get("bridge") not in (None, "no") and t.get("tunnel") is None
LEFT_OUT = set(HIDE["left_out"])  # way numbers built elsewhere (the Ponte 25 de Abril)
if SMALL:  # lanes of a car park below ground: three storeys lay on top of each other in the street at Vasco da Gama
    LEFT_OUT |= {i for i, t in T.items() if t.get("highway") == "service" and str(t.get("level", "")).startswith("-")}
street = {i: kind(t) for i, t in T.items() if kind(t) and i not in LEFT_OUT and not (t.get("area") == "yes")}
rail = {
    i: ("tram" if t["railway"] == "tram" else "rail")
    for i, t in T.items()
    if t.get("railway") in ("rail", "tram", "light_rail", "funicular")
    and t.get("tunnel") in (None, "no", "building_passage")
    and i not in LEFT_OUT
    and t.get("service") != "proposed"
}
BIG = ("motorway", "trunk", "primary", "secondary", "tertiary", "residential", "unclassified")
roads = HERE.parent / "parts/edge/roads.json"  # the road team's plan for a piece (parts/roads_plan/FORMAT.md)
ROADS = json.loads(roads.read_text()) if roads.exists() else {"ways": {}, "islands": []}
PLAN = {int(k): v for k, v in ROADS["ways"].items() if int(k) in T}
for i, v in PLAN.items():
    if v.get("flat"):  # the map calls it a tunnel, but only a bridge crosses above
        T[i] = {k: q for k, q in T[i].items() if k not in ("tunnel", "layer")}
        if i not in street and kind(T[i]):
            street[i] = kind(T[i])
UNDER, OVER = [], set()  # a short tunnel of a street stays an open street; what crosses above it becomes a bridge
ends = collections.Counter(n for i, k in street.items() if k == "car" for n in (REFS[i][0], REFS[i][-1]))
for i, t in list(T.items()):
    if (
        t.get("tunnel") != "yes"
        or t.get("highway", "").removesuffix("_link") not in BIG
        or L[i].length > 60
        or i in LEFT_OUT
        or "z" in PLAN.get(i, {})  # the road team builds it (tubes.py)
        or not (ends[REFS[i][0]] and ends[REFS[i][-1]])
    ):
        continue
    above = [
        j
        for j, k in street.items()
        if k in ("car", "walk") and not BRIDGE(T[j]) and L[j].intersects(L[i]) and not {REFS[j][0], REFS[j][-1]} & {REFS[i][0], REFS[i][-1]}
    ]
    T[i] = {k: v for k, v in t.items() if k != "tunnel"}
    street[i] = "car"
    UNDER.append(i)
    reach_ = L[i].length / 2 + 2
    for j in above:
        g = L[j]
        s = g.project(shapely.point_on_surface(g.intersection(L[i])))
        s0, s1 = max(s - reach_, 0), min(s + reach_, g.length)
        a, b = -10 * j, -10 * j - 1  # three pieces: before, bridge (keeps the number), after
        for key, u, v, refs in ((a, 0, s0, (REFS[j][0], a)), (b, s1, g.length, (b, REFS[j][-1]))):
            if v - u > 1:
                L[key], T[key], street[key], REFS[key] = substring(g, u, v), T[j], street[j], refs
        L[j], T[j], REFS[j] = substring(g, s0, s1), {**T[j], "bridge": "yes"}, (a, b)
        OVER.add(j)
say("short tunnels left open:", [(T[i].get("name", "-"), round(L[i].length)) for i in UNDER], "streets above them:", len(OVER))
T.update(
    {
        i: {**T[i], "bridge": "yes"}
        for i, k in street.items()
        if k == "car" and not BRIDGE(T[i]) and (number(T[i], "layer") or 0) >= 1 and T[i].get("tunnel") is None
    }
)  # a road on a raised structure is measured like a bridge
areas = lambda f: [g for t, g in A.values() if f(t)]
house = lambda t: (
    t.get("building") not in (None, "no", "roof", "canopy", "carport")
    and t.get("bridge:support") is None
    and t.get("location") != "underground"
    and not str(t.get("layer", "0")).startswith("-")
)
HOUSES = shapely.STRtree(areas(house))
houses = HOUSES.geometries
city = lambda n: [
    (
        f["attributes"],
        shapely.make_valid(
            shapely.build_area(shapely.multilinestrings([LineString(np.column_stack(to_xy(r))) for r in f["geometry"]["rings"] if len(r) > 3]))
        ),
    )
    for f in osm.city(n)
    if f["geometry"].get("rings")
]
from osm import xy


def to_xy(r):
    a = np.asarray(r)
    return xy(a[:, 1], a[:, 0])


blocks, greens = city("blocks"), city("green")

# ---------- river: the pieces that shore lines cut from the area and that lie at water level in the scan
shore = [L[i] for i, t in T.items() if t.get("natural") == "coastline"] + [
    g.boundary for t, g in A.values() if t.get("natural") == "water" and g.area > 3000
]
piers = areas(lambda t: t.get("man_made") == "pier" and t.get("floating") != "yes") + [
    L[i].buffer((number(t, "width") or 3) / 2, cap_style="flat")
    for i, t in T.items()
    if t.get("man_made") == "pier" and t.get("floating") != "yes" and f"w{i}" not in A
]
faces = shapely.get_parts(shapely.polygonize([unary_union([*shore, AREA.boundary], grid_size=1 / 16)])) if shore else []


def level(g):
    x0, y0, x1, y1 = g.bounds
    x, y = np.meshgrid(np.linspace(x0, x1, 40), np.linspace(y0, y1, 40))
    m = shapely.contains_xy(g, x, y)
    return np.median(sample(base, x[m], y[m])) if m.any() else 0


river = JOIN([g for g in faces if g.area > 500 and level(g) < -9.0] + areas(lambda t: t.get("waterway") == "dock")).difference(
    JOIN(piers), grid_size=1 / 16
)
say("river", round(river.area / 1e6, 2), "km2; pieces", [(round(g.area / 1e4), round(float(level(g)), 1)) for g in faces if g.area > 5e3])

# ---------- rooms between the fronts: how far it is from a street's line to the first house, block or park on each side
HALF = Affine(0.5, 0, X0, 0, 0.5, Y0)
shut = rasterize(
    [(g, 1) for g in [*houses, *(g for _, g in blocks), *(g for _, g in greens)] if not g.is_empty], (2 * NY, 2 * NX), transform=HALF, dtype=np.uint8
)
STEP = np.arange(0.5, 25, 0.5)


def points(g, step):
    s = np.arange(step / 2, max(g.length, step * 0.75), step)
    s = np.minimum(s, g.length)
    p = shapely.get_coordinates(shapely.line_interpolate_point(g, s))
    a, b = (shapely.get_coordinates(shapely.line_interpolate_point(g, np.clip(s + d, 0, g.length))) for d in (-0.5, 0.5))
    d = b - a
    return p, d / np.maximum(np.hypot(*d.T), 1e-6)[:, None], s


def room(g):  # metres to the left and right
    p, d, _ = points(g, 4)
    n = np.column_stack([-d[:, 1], d[:, 0]])
    out = []
    for e in (1, -1):
        q = p[:, None] + e * n[:, None] * STEP[:, None]
        i, j = ((q[..., 0] - X0) * 2).astype(int).clip(0, 2 * NX - 1), ((q[..., 1] - Y0) * 2).astype(int).clip(0, 2 * NY - 1)
        hit = shut[j, i] > 0
        out.append(np.where(hit.any(1), STEP[hit.argmax(1)] - 0.25, 25))
    good = shut[((p[:, 1] - Y0) * 2).astype(int).clip(0, 2 * NY - 1), ((p[:, 0] - X0) * 2).astype(int).clip(0, 2 * NX - 1)] == 0
    return tuple(np.percentile(o[good], 40) for o in out) if good.mean() > 0.5 else (25, 25)  # in a park or yard: no fronts


kerbs = [L[i] for i, t in T.items() if t.get("barrier") == "kerb"]
KERBS = shapely.STRtree(kerbs)


def mapped(g, limit):  # half widths from mapped kerb lines, where they run along most of the street
    if not kerbs or not len(KERBS.query(g.buffer(limit))):
        return None
    p, d, _ = points(g, 4)
    n = np.column_stack([-d[:, 1], d[:, 0]])
    got = []
    for e in (1, -1):
        r = shapely.linestrings(np.stack([p + e * n * 0.8, p + e * n * limit], 1))
        a, b = KERBS.query(r, "intersects")
        w = np.full(len(p), np.inf)
        np.minimum.at(w, a, shapely.distance(shapely.points(p[a]), shapely.intersection(r[a], KERBS.geometries[b])))
        w = w[np.isfinite(w)]
        if len(w) < 0.6 * len(p):
            return None
        got.append(np.median(w))
    return got


strip = lambda g, l, r, cap="round": (g if abs(l - r) < 0.1 else shapely.offset_curve(g, (l - r) / 2, join_style="mitre")).buffer(
    (l + r) / 2, cap_style=cap, quad_segs=5
)
low_rails = collections.defaultdict(list)
half, plan, passages, reach, n_kerb, n_plan, cars = {}, collections.defaultdict(list), [], [], 0, 0, {}  # half: way -> (left, right) as built
for i, k in street.items():
    t, g = T[i], L[i]
    if BRIDGE(t):
        half[i] = (max(number(t, "width") or 0, sum(width(t)) / 2 if k == "car" else 2.5) / 2,) * 2
        continue
    l, r = room(g)
    F = l + r
    small = k == "car" and t["highway"].split("_")[0] in ("residential", "unclassified", "tertiary", "living_street", "service", "track", "busway")
    if t.get("tunnel") == "building_passage" or t.get("covered") == "yes" and k == "car":
        passages.append(g.buffer(2.5, cap_style="flat"))
    if k == "car":
        lo, hi = width(t)
        big = t["highway"].split("_")[0] in ("motorway", "trunk", "primary", "secondary")
        if small and F < 5 or t["highway"] == "living_street":
            half[i] = (min(l, 6) + 0.3, min(r, 6) + 0.3)
            plan["lane"].append(strip(g, *half[i]))
            continue
        w = min(max(lo, min(hi, F - 3.2)), F - 1.8) if small else min(lo, max(F - 2, 3))
        w = max(w, 2.8)
        m = mapped(g, 14 if big else 9)
        if "width" in (v := PLAN.get(i, {})):
            half[i] = tuple(max(v["width"] / 2 + e * v.get("off", 0), 0.4) for e in (1, -1))
            n_plan += 1
        elif m and sum(m) > 2.5:
            half[i] = tuple(m)
            n_kerb += 1
        else:
            a = min(max(w / 2, w - (r - 0.9)), max(l - 0.9, 1)) if F < 40 else w / 2
            half[i] = (a, w - a)
        cars[i] = "sett" if str(t.get("surface", "")).startswith(SETT) or not t.get("surface") and small and F < 9 else "asphalt"
    elif k == "walk":
        half[i] = (min(l, 9) + 0.3, min(r, 9) + 0.3) if F < 49 else (3.5, 3.5)
        plan["walk"].append(strip(g, *half[i]))
        reach.append(g.buffer(9))
    elif k == "steps":
        w = number(t, "width")
        half[i] = (w / 2, w / 2) if w else (min(l, 2.5) + 0.3, min(r, 2.5) + 0.3) if F < 9 else (1.4, 1.4)
        plan["steps"].append(strip(g, *half[i], "flat"))
    elif t.get("footway") not in ("sidewalk", "crossing", "traffic_island") and t.get("covered") != "yes":
        half[i] = (1.2, 1.2)
        plan["path"].append(g.buffer((number(t, "width") or 2.4) / 2, quad_segs=3))
ids = np.array(list(cars))
CARS = shapely.STRtree([L[i] for i in ids])
pt, dr, wy = (np.concatenate(v) for v in zip(*((p, d, np.full(len(p), n)) for n, i in enumerate(ids) for p, d, _ in [points(L[i], 4)])))
gap = {}  # streets side by side keep a strip between them: often one lies higher, with a wall
for side in (0, 1):
    nr = np.column_stack([-dr[:, 1], dr[:, 0]]) * (1, -1)[side]
    ray = shapely.linestrings(np.stack([pt + nr * 0.5, pt + nr * 16], 1))
    a, b = CARS.query(ray, "intersects")
    m = wy[a] != b
    a, b = a[m], b[m]
    d = shapely.distance(shapely.points(pt[a]), shapely.intersection(ray[a], CARS.geometries[b]))
    q = shapely.line_locate_point(CARS.geometries[b], shapely.points(pt[a] + nr[a] * d[:, None]))
    e = shapely.get_coordinates(shapely.line_interpolate_point(CARS.geometries[b], q + 0.5)) - shapely.get_coordinates(
        shapely.line_interpolate_point(CARS.geometries[b], np.maximum(q - 0.5, 0))
    )
    same = np.abs(e[:, 0] * dr[a][:, 1] - e[:, 1] * dr[a][:, 0]) < 0.35 * np.hypot(*e.T)
    a, b, d = a[same], b[same], d[same]
    o = np.argsort(d, kind="stable")
    a, b, d = a[o], b[o], d[o]
    _, f = np.unique(a, return_index=True)
    for n in np.unique(wy[a[f]]):
        m = f[wy[a[f]] == n]
        total = (wy == n).sum()
        gap[ids[n], side] = (np.median(d[m]), ids[collections.Counter(b[m].tolist()).most_common(1)[0][0]]) if len(m) > 0.4 * total else None
first_half = dict(half)
for (i, side), v in gap.items():
    if not v or "width" in PLAN.get(i, {}):  # measured between kerbs: no need to make room
        continue
    d, j = v
    mine, other = first_half[i][side], sum(first_half[j]) / 2
    room_ = d * mine / (mine + other) - 0.35
    if mine > room_:
        h = list(half[i])
        h[side] = max(room_, 1.2)
        half[i] = tuple(h)
for i, k in cars.items():
    g = L[i]
    plan[k].append(strip(g, *half[i]))
    h = T[i]["highway"]
    if h not in ("service", "track"):
        reach.append(g.buffer(max(half[i]) + (1.5 if h.split("_")[0] in ("motorway", "trunk") else 7)))
TRACK = {"tram": 0.82, "rail": 1.52}
track = lambda k: (
    [L[i].buffer(TRACK[k], cap_style="flat", quad_segs=4) for i, q in rail.items() if q == k and not BRIDGE(T[i])]
    + [g.buffer(TRACK[k], cap_style="flat") for g in low_rails[k]]
)
say(len(street), "streets,", n_kerb, "with mapped kerbs,", n_plan, "with the road plan's width")


# ---------- decks: bridges whose road lies well above the ground. Their height is the scan's top, cleaned of cars and lamps
def smooth(z, s):
    return nd.gaussian_filter1d(z, s, mode="nearest")


uncut = base.copy()  # what lies beside or above a sunken road takes its height from here
for i in UNDER:  # the scan's ground already sinks towards the road below; the street above is in the scan's top
    for j in OVER:
        if not L[j].intersects(L[i]):
            continue
        q = [L[j].interpolate(k) for k in np.arange(0, L[j].length, 1)]
        level = float(np.nanmedian(sample(top, np.array([k.x for k in q]), np.array([k.y for k in q]))))
        x0, y0, x1, y1 = (np.array(L[j].buffer(16).bounds) - (X0, Y0, X0, Y0)).astype(int)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        near = shapely.dwithin(L[j], shapely.points(xx + X0, yy + Y0), 14)
        seen = sample(top, xx + X0, yy + Y0)
        cell = uncut[y0:y1, x0:x1]
        near &= (np.abs(seen - level) < 0.9) & (cell < level - 0.4)
        cell[near] = np.minimum(seen, level + 0.2)[near]
        room_ = min(L[i].distance(shapely.Point(c)) for c in (L[j].coords[0], L[j].coords[-1])) - 2
        half[i] = tuple(min(k, max(room_, 3)) for k in half[i])  # the road below ends before the street above does
    p, d, s = points(L[i], 0.5)
    za, zb = sample(base, *p[[0, -1]].T)
    n = np.column_stack([-d[:, 1], d[:, 0]])
    for o in np.arange(-sum(half[i]) / 2 - 1.5, sum(half[i]) / 2 + 2, 0.5):
        q = p + n * o
        base[np.round(q[:, 1] - Y0).astype(int), np.round(q[:, 0] - X0).astype(int)] = za + (zb - za) * s / L[i].length
deck, joined = [], collections.defaultdict(list)  # deck pieces: way, line, points, heights, ground below, half width
for i in [*street, *rail]:
    if not BRIDGE(T[i]):
        [joined[n].append(i) for n in REFS[i]]
over = [i for i in [*street, *rail] if BRIDGE(T[i])]
same = lambda i: (T[i].get("highway"), T[i].get("railway"), T[i].get("name"))
at_node = collections.defaultdict(list)
[at_node[n, same(i)].append(i) for i in over for n in (REFS[i][0], REFS[i][-1])]
chain, todo = [], set(over)  # ways of one bridge one after the other are measured as one line
for i in over:
    if i not in todo:
        continue
    todo.discard(i)
    mine, g, tail = [i], L[i], [REFS[i][0], REFS[i][-1]]
    for e in (1, 0):
        while len(next_ := [j for j in at_node[tail[e], same(i)] if j in todo]) == 1 and len(at_node[tail[e], same(i)]) == 2:
            j = next_[0]
            m = shapely.line_merge(shapely.union_all([g, L[j]]))
            if m.geom_type != "LineString":
                break
            todo.discard(j)
            mine.append(j)
            tail[e] = REFS[j][-1] if REFS[j][0] == tail[e] else REFS[j][0]
            g = m
    if len(mine) > 1 and shapely.Point(g.coords[0]).distance(shapely.Point(P.get(tail[0], g.coords[0]))) > 0.1:
        tail.reverse()
    chain.append((mine, g, tail))
for mine, g, tail in chain:
    g = max(shapely.get_parts(shapely.intersection(g, AREA)), key=lambda q: q.length, default=LineString())  # nothing sticks out of the map
    if g.length < 2:
        continue
    if mine[0] in OVER:  # it reaches a little into the streets at both ends, so that no gap or step is left there
        c = np.array(g.coords)
        ends_ = [c[0] + (c[0] - c[1]) / np.hypot(*(c[0] - c[1])) * 3, c[-1] + (c[-1] - c[-2]) / np.hypot(*(c[-1] - c[-2])) * 3]
        g = LineString([ends_[0], *c, ends_[1]])
    i = max(mine, key=lambda j: L[j].length)
    t = T[i]
    foot = i in street and street[i] != "car"
    h = max(sum(half[j]) / 2 if j in half else 2.2 for j in mine)
    p, d, s = points(g, 1)
    n = np.column_stack([-d[:, 1], d[:, 0]])
    below = sample(base, *p.T)
    q = p[:, None] + n[:, None] * np.linspace(-0.6 * h, 0.6 * h, 5)[:, None]
    seen = np.nanmedian(np.where(np.isfinite(z := sample(top, q[..., 0], q[..., 1])), z, below[:, None]), 1)
    line = below[0] + (below[-1] - below[0]) * s / g.length
    grade = 0.04 if i in rail else 0.12 if foot else 0.07
    z = nd.grey_opening(nd.median_filter(seen, min(25, len(seen) | 1), mode="nearest"), min(15, len(seen)), mode="nearest")
    z = np.max(
        z[:, None] - grade * np.abs(s[:, None] - s), 0
    )  # nothing narrower than 15 m sticks out, and no dip is steeper than such a road can be: the scan has holes in thin decks
    z = np.maximum(z, below)
    high = float(np.median(z - line))
    land = max(below[0], below[-1])
    if i in OVER:
        ends_ = sample(uncut, *p[[0, -1]].T)
        z = np.maximum(ends_[0] + (ends_[1] - ends_[0]) * s / g.length, below)  # from street to street
        below = np.minimum(below, z - 1)
    elif t.get("building") or high > 25 and g.length < 60:
        z = np.maximum(line, below)  # a higher bridge or a roof above it
    elif foot and abs(np.median(z) - land) < 3 and high > 5:
        z = np.maximum(land, below)  # a level walkway from a hillside, as at the Santa Justa lift
    elif foot and g.length < 60 and high > (6 if g.length > 25 else 2):
        z = np.maximum(line, below)  # leaves above a small footbridge
    for e, node in ((0, tail[0]), (-1, tail[1])):
        if joined[node] and i not in OVER:
            w = np.clip(1 - np.abs(s - s[e]) / 12, 0, 1)
            z = z + (below[e] - z[e]) * w if abs(z[e] - below[e]) < 2.5 else z
    deck.append([i, g, p, smooth(z, 4), below, h])
    ok = np.flatnonzero(z - below > 0.8)
    lows = (
        [(0, g.length)] if not len(ok) else [(0, s[ok[0]]), (s[ok[-1]], g.length)]
    )  # where a bridge is no higher than its surroundings it is an ordinary street
    for u, v in lows:
        if v - u > 1.5 and i in street and not foot:
            plan["sett" if str(t.get("surface", "")).startswith(SETT) else "asphalt"].append(substring(g, u, v).buffer(h, cap_style="flat"))
        elif v - u > 1.5 and i in rail:
            low_rails[rail[i]].append(substring(g, u, v))
say(len(deck), "bridges, highest", sorted((round(float((d[3] - d[4]).max())), T[d[0]].get("name", T[d[0]].get("railway", "-"))) for d in deck)[-6:])


# ---------- ground: as in the scan, but level across every street and smooth along it
def put(pts, val, margin, lead):  # where two streets reach the same cell at different levels, the one whose middle is nearer keeps it
    i, j = np.round(pts[:, 0] - X0).astype(int).clip(0, NX - 1), np.round(pts[:, 1] - Y0).astype(int).clip(0, NY - 1)
    ok = ~(np.abs(zs[j, i] - val) > 1.2) | (lead < whose[j, i])
    zs[j[ok], i[ok]], rs[j[ok], i[ok]], whose[j[ok], i[ok]] = val[ok], margin, lead


wet = (
    rasterize([(river.buffer(3), 1)], (NY, NX), transform=Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5), dtype=np.uint8) > 0
    if not river.is_empty
    else np.zeros((NY, NX), bool)
)
known = (~wet).astype(np.float32)
base = np.where(wet, fill(np.where(wet, 0, base).astype(np.float32), known), base).clip(-8.6)
uncut = np.where(wet, base, uncut)
kept = 0
zs, rs = np.full((NY, NX), np.nan, np.float32), np.zeros((NY, NX), np.float32)
whose = np.full((NY, NX), np.inf, np.float32)


def bed(p, d, z, l, r, margin, lead=99):  # the same height from kerb to kerb; lead: metres on each side that no other street takes away. Points every 0.5 m: 0.7 missed single cells, which kept another street's height, metres higher beside a wall
    n = np.column_stack([-d[:, 1], d[:, 0]])
    for o in np.arange(-max(r - 0.4, 0), max(l - 0.4, 0) + 0.5, 0.5):
        o = min(o, max(l - 0.4, 0))
        put(p + n * o, z, margin, abs(o) - lead)


RANK = {
    h: n
    for n, h in enumerate(
        [
            "steps",
            "pedestrian",
            "track",
            "service",
            "living_street",
            "residential",
            "unclassified",
            "tertiary",
            "secondary",
            "primary",
            "trunk",
            "motorway",
        ]
    )
}
m = rasterize(
    [(L[i], 1) for i, k in rail.items() if k == "rail" and not BRIDGE(T[i])],
    (NY, NX),
    transform=Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5),
    dtype=np.float32,
)
calm = nd.gaussian_filter(base * m, 12) / np.maximum(nd.gaussian_filter(m, 12), 1e-6)
del m  # tracks climb gently and neighbours lie level: height is shared between them
for i in sorted(
    [*rail, *street], key=lambda i: (RANK.get(T[i].get("highway", "").removesuffix("_link"), -1), -sum(half.get(i, (2, 2))))
):  # the bigger street last: at a crossing it wins. Among equals the narrow one: stairs beside a wide terrace keep their own height
    if BRIDGE(T[i]) or street.get(i) == "foot":
        continue
    p, d, _ = points(L[i], 0.5)
    l, r = half[i] if i in half else (2, 2)
    bed(
        p,
        d,
        smooth(sample(calm, *p.T), 42) if rail.get(i) == "rail" else smooth(sample(base if i in UNDER else uncut, *p.T), 8.4),
        l,
        r,
        1 if street.get(i) == "steps" else 3 if i in rail else 4,
        max(l, r) if street.get(i) == "car" else 0,
    )
for i, k in street.items():  # beside a sunken road a street keeps its own height, though the wide road reaches under it
    if k == "foot" or BRIDGE(T[i]):
        continue
    p, d, _ = points(L[i], 0.5)
    beside = sample(base if i in UNDER else uncut, *p.T)
    own = smooth(beside, 8.4)
    now = zs[np.round(p[:, 1] - Y0).astype(int).clip(0, NY - 1), np.round(p[:, 0] - X0).astype(int).clip(0, NX - 1)]
    ok = (np.abs(now - own) > 1.2) & (np.abs(beside - own) < 0.8)
    if ok.any():
        kept += int(ok.sum())
        bed(p[ok], d[ok], own[ok], 1.8, 1.8, 1)
say("points of streets kept at their own height beside a deeper road:", kept)
for i, g, p, z, below, h in deck:
    ok = z - below < 0.8
    d = points(g, 1)[1]
    bed(p[ok], d[ok], z[ok], h, h, 1.5)
dist, (jj, ii) = nd.distance_transform_edt(np.isnan(zs), return_indices=True)
w = np.clip(1 - (dist - rs[jj, ii]) / 5, 0, 1).astype(np.float32)
m = (dist < 22).astype(np.float32)
z = np.nan_to_num(zs[jj, ii]) * m
side = (dist < 25) & (dist > rs[jj, ii] + 0.5)  # beside a street, not on it
del zs, rs, whose, jj, ii, dist
soft = nd.gaussian_filter(z, 1.1) / np.maximum(nd.gaussian_filter(m, 1.1), 1e-3)
z += (soft - z) * np.clip(1.3 - np.abs(soft - z) * 3, 0, 1)  # soft, but a wall between two streets stays sharp
ground = (base * (1 - w) + z * w).astype(np.float32).clip(-8.6)
del z, m, w
for _ in range(2):  # single cells metres above or below all their neighbours: left over where the beds of two streets meet
    m = nd.median_filter(ground, 3)
    ground = np.where(np.abs(ground - m) > 0.9, m, ground)
for flat_ in (nd.grey_opening(ground, 9), nd.grey_closing(ground, 9)):  # lumps and pits of a parked car, a hedge, a kiosk in the scan: narrower than 9 m and lower than 2.5 m
    d = np.abs(ground - flat_)
    level = nd.maximum_filter(flat_, 9) - nd.minimum_filter(flat_, 9) < 0.7  # on a slope it would cut away the hill
    lump = nd.binary_dilation((d > 0.35) & (d < 2.5) & side & level, iterations=2) & side & level
    ground = np.where(lump, flat_, ground)
    say(f"lumps beside streets smoothed: {int(lump.sum())} m2")
del m, d, lump, level, flat_, side
rim = np.full(ground.shape, np.inf, np.float32)  # a cellar, a building site, a gap in the laser: more than 4 m below the ground 25 m away on all eight sides
for dy, dx in ((0, 25), (25, 0), (18, 18), (18, -18)):
    for s_ in (1, -1):
        rim = np.minimum(rim, np.roll(ground, (s_ * dy, s_ * dx), (0, 1)))
real = rasterize([(g.buffer(5), 1) for g in areas(lambda t: t.get("natural") == "water" or t.get("landuse") == "military") + [L[i] for i in L if T.get(i, {}).get("tunnel")]], (NY, NX), transform=Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5), dtype=np.uint8) > 0
lab, n = nd.label((rim - ground > 4) & ~real)
for i, s_ in enumerate(nd.find_objects(lab), 1):
    if (lab[s_] == i).sum() < 12:
        continue
    s_ = tuple(slice(max(q.start - 40, 0), q.stop + 40) for q in s_)
    z = ground[s_]
    pit = lab[s_] == i
    pit = nd.binary_propagation(pit, mask=(rim[s_] - z > 0.7) | pit) & ~real[s_]
    pit = nd.binary_dilation(pit, iterations=2)
    deep = float((rim[s_] - z)[lab[s_] == i].max())
    z[pit] = fill(np.where(pit, 0, z), (~pit).astype(np.float32))[pit]
    say(f"pit filled at ({s_[1].start + 40 + X0}, {s_[0].start + 40 + Y0}): {deep:.1f} m deep, {int(pit.sum())} m2")
del rim, real, lab
for i, g, p, z, below, h in deck:  # the ground stays well below a deck, or its coarse triangles would come through the road
    on_ = np.flatnonzero(z - below > 0.8)
    d = points(g, 1)[1]
    n = np.column_stack([-d[:, 1], d[:, 0]])
    deep = np.full(len(on_), 1.6)
    deep[:2] = deep[-2:] = KERB + 0.02 if i in OVER else 0.25  # a raised pavement below must not poke through
    for o in np.arange(-h - 1, h + 1.3, 0.7):
        q = p[on_] + n[on_] * o
        a, b = np.round(q[:, 1] - Y0).astype(int).clip(0, NY - 1), np.round(q[:, 0] - X0).astype(int).clip(0, NX - 1)
        ground[a, b] = np.minimum(ground[a, b], z[on_] - deep)
pools, DOCKS = [], areas(lambda t: t.get("disused:waterway") == "dock")
for g in areas(
    lambda t: (
        (t.get("natural") == "water" or t.get("amenity") == "fountain" or t.get("leisure") == "swimming_pool")
        and t.get("water") != "river"
        and t.get("location") != "underground"
        and t.get("level") is None
    )
):
    edge = sample(ground, *shapely.get_coordinates(shapely.segmentize(g.exterior if g.geom_type == "Polygon" else g.boundary, 1)).T)
    if np.ptp(edge) > 5:
        continue  # a basin does not hang on a slope: map and scan disagree
    pools.append(g)
    x0, y0, x1, y1 = (g.bounds + np.array([-2 - X0, -2 - Y0, 3 - X0, 3 - Y0])).astype(int)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    at_ = shapely.points(xx + X0, yy + Y0)
    dock = any(g.equals(q) for q in DOCKS)  # an old dock of the river: its water lies as low as the scan saw it, between its quays
    ground[y0:y1, x0:x1][shapely.dwithin(g, at_, 0.4 if dock else 1.3)] = np.median(sample(base, *shapely.get_coordinates(at_[shapely.contains(g, at_)]).T)) if dock else np.percentile(edge, 25)  # water lies level


def even_roads(after):  # a piece only: every road for cars once more from end to end
    if not SMALL or "circle" in json.loads((HERE / "data/area.json").read_text()):  # the stadiums' small cities are handed over
        return
    deep = {i for i, v in PLAN.items() if "z" in v}
    pins = {}
    for i, g, p, z, below, h in deck:
        if street.get(i) == "car" and i not in OVER:
            c = shapely.get_coordinates(g)
            pins |= dict(zip(map(key, c), np.interp(shapely.line_locate_point(g, shapely.points(c)), shapely.line_locate_point(g, shapely.points(p)), z)))
    for i in deep:
        q = np.array(PLAN[i]["z"])
        for e in (0, -1):
            pins[key(q[e])] = float(q[e, 2])
    if after:  # the neighbour's edge is held by the seam: what lies at it stays
        for i, k in street.items():
            if k == "car" and L[i].intersects(AREA.exterior):
                for p in shapely.get_coordinates(shapely.segmentize(L[i], 1)):
                    if shapely.dwithin(AREA.exterior, shapely.Point(p), 1.5) and i not in deep and not BRIDGE(T[i]):
                        pins[key(p)] = float(sample(ground, *p))
    big = ("motorway", "trunk", "primary", "secondary", "tertiary")
    here = AREA.buffer(12)
    ground[:] = even(
        ground,
        X0,
        Y0,
        sample,
        [
            (g, sum(half[i]) / 2, 0.1 if T[i].get("tunnel") or T[i].get("covered") else 3 if T[i].get("highway", "").removesuffix("_link") in big else 1)
            for i, k in street.items()
            if k == "car" and i in half and not BRIDGE(T[i]) and i not in deep
            for g in shapely.get_parts(shapely.intersection(L[i], here))
            if g.geom_type == "LineString" and g.length > 0.5
        ],
        [L[i] for i in rail if not BRIDGE(T[i])] + [LineString(np.array(PLAN[i]["z"])[:, :2]) for i in deep],
        pins,
        [substring(g, max(s[0] - 1, 0), s[-1] + 1).buffer(h, cap_style="flat") for _, g, _, z, below, h in deck if len(s := np.flatnonzero(z - below > 0.8))],
        say,
    )


def calm(last=False):  # a "late" one only at the last call: it closes a hole that the detailed places' borders, carried outwards, leave. A corner set by hand (corner.py): inside an outline the ground runs through the given points, outside it comes back to its own within 4 m
    mine = [q for q in HIDE.get("calm", []) if last or not q.get("late")]
    if not mine:
        return
    from scipy.interpolate import LinearNDInterpolator

    gs = [Polygon(q["outline"]) for q in mine]
    x0, y0, x1, y1 = (np.array(shapely.total_bounds(gs)) + (-6, -6, 7, 7) - (X0, Y0, X0, Y0)).astype(int)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    p = shapely.points(xx + X0, yy + Y0)
    off = np.array([shapely.distance(g, p) for g in gs])
    n = off.argmin(0)
    z = np.zeros(xx.shape)
    for i, q in enumerate(mine):
        a = np.array(q["points"], float)
        h = LinearNDInterpolator(a[:, :2], a[:, 2])(xx + X0, yy + Y0)
        z = np.where(n == i, np.where(np.isfinite(h), h, a[cKDTree(a[:, :2]).query(np.column_stack([xx.ravel() + X0, yy.ravel() + Y0]))[1], 2].reshape(xx.shape)), z)
    ground[y0:y1, x0:x1] += (z - ground[y0:y1, x0:x1]) * np.clip(1 - off.min(0) / 4, 0, 1)


by_hand = unary_union([Polygon(q["outline"]) for q in HIDE.get("calm", [])]).buffer(3)
fine_ = unary_union([Polygon(q["outline"]) for q in HIDE.get("calm", []) if q.get("fine")]).buffer(2)  # grass is cut 80 cm loose from its ground: a small ditch or bank became a row of folds
shapely.prepare(fine_)
even_roads(False)
calm()
# a retaining wall: the scan smears it over two or three metres. The ground stays level up to it, and it stands within one cell
ways_here = [L[i].buffer(2.6 if k == "car" else 1.2) for i, k in street.items() if not BRIDGE(T[i])] + [L[i].buffer(3) for i in rail if not BRIDGE(T[i])] + [d[1].buffer(d[5] + 3.5) for d in deck] + [g for g in shapely.buffer(houses, -1.5) if not g.is_empty]
way = rasterize([(g, 1) for g in ways_here], (NY, NX), transform=Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5), dtype=np.uint8) > 0
steep = (np.hypot(*np.gradient(ground)) > 0.8) & ~way & (nd.maximum_filter(ground, 7) - nd.minimum_filter(ground, 7) > 2)
dist, (jj, ii) = nd.distance_transform_edt(steep, return_indices=True)
steep &= ~nd.binary_dilation(dist > 3.2, iterations=4)  # a wide slope is a hillside, no wall
ground = np.where(steep, ground[jj, ii], ground)
del dist, jj, ii, steep
face = np.zeros((NY, NX), bool)
for a in (0, 1):
    d = np.abs(np.diff(ground, axis=a)) > 1.2
    face |= np.pad(d, [(0, 1), (0, 0)] if a == 0 else [(0, 0), (0, 1)]) | np.pad(d, [(1, 0), (0, 0)] if a == 0 else [(0, 0), (1, 0)])
faces_ = [shapely.simplify(shapely.geometry.shape(g), 0.9).buffer(0.3, join_style="mitre") for g, v in shapes((face & ~way).astype(np.uint8), mask=face & ~way, transform=Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5))]
faces_ = [g for g in faces_ if g.area > 12]
EDGE = []  # retaining walls with measured ground above and below: [strip beside the wall, its high side, line, metres along it, above, below]. G reads them exactly, the 1 m squares would crumple the edge
walls_ = [q for f in HIDE.get("edges", []) for q in json.loads((HERE.parent / "parts" / f).read_text())]
if SMALL:  # the retaining walls of the map, where the scan shows a drop of 1 m or more: its ground 2 to 4 m to each side
    for i, g in L.items():
        if T.get(i, {}).get("barrier") != "retaining_wall" or g.is_ring or g.length < 6 or not AREA.buffer(-8).contains(g):
            continue
        g = max(shapely.get_parts(g.difference(by_hand)), key=lambda q: q.length, default=LineString())
        if g.length < 6:
            continue
        g = shapely.segmentize(g.simplify(0.3), 2)
        p = shapely.get_coordinates(g)
        d = np.gradient(p, axis=0)
        d = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        l_, r_ = (nd.median_filter(np.median([sample(ground, *(p + d * s * o).T) for o in (2, 3, 4)], 0), 5, mode="nearest") for s in (1, -1))
        if abs(np.median(l_ - r_)) > 1:
            left = np.median(l_ - r_) > 0
            hi_, lo_ = (l_, r_) if left else (r_, l_)
            walls_.append({"line": p.tolist(), "top": np.maximum(hi_, lo_).tolist(), "foot": np.minimum(hi_, lo_).tolist(), "high": "l" if left else "r"})
if walls_:
    for q in walls_:
        p, top_, foot_ = (np.array(q[k], float) for k in ("line", "top", "foot"))
        line = LineString(p)
        high, s_ = shapely.make_valid(line.buffer(8 if q["high"] == "l" else -8, single_sided=True)), shapely.line_locate_point(line, shapely.points(p))
        x0, y0, x1, y1 = (np.array(line.bounds) - (X0 + 9, Y0 + 9, X0 - 10, Y0 - 10)).astype(int)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        at_ = shapely.points(xx + X0, yy + Y0)
        off, along = shapely.distance(line, at_), shapely.line_locate_point(line, at_)
        w = np.clip((7 - off) / 3.5, 0, 1) * shapely.contains(line.buffer(7.2, cap_style="flat"), at_)  # 3.5 m whole, then back to the scan
        z = np.where(shapely.contains(high, at_), np.interp(along, s_, top_), np.interp(along, s_, foot_))
        off = (z - ground[y0:y1, x0:x1])[w == 1]
        ground[y0:y1, x0:x1] += (w * (z - ground[y0:y1, x0:x1])).astype(np.float32)
        faces_ = [g for g in faces_ if not g.dwithin(line, 3)] + [line.buffer(0.2, cap_style="flat", join_style="mitre")]
        EDGE.append((line.buffer(1.2, cap_style="flat"), high, line, s_, top_, foot_))
        say(f"measured wall at {p[len(p) // 2].round().tolist()}: {line.length:.0f} m, up to {(top_ - foot_).max():.1f} m high, ground beside it moved by up to {np.abs(off).max():.1f} m")
drops = [shapely.simplify(shapely.geometry.shape(g), 0.7).buffer(0.2, join_style="mitre") for g, v in shapes((face & way).astype(np.uint8), mask=face & way, transform=Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5))]
near_ = shapely.STRtree(drops).query(np.array([L[i] for i in street], object), "dwithin", 3)[1]
drops = [drops[i] for i in np.unique(near_)]  # beside the middle of a street a drop is no wall of its own, but the triangles stop at its foot and at its top, or they lean metres into the street
del way
soft = nd.gaussian_filter(ground, 1.5)
GX, GY = np.gradient(soft, axis=1).astype(np.float32), np.gradient(soft, axis=0).astype(np.float32)
for f in (HERE.parent / f"parts/{k}/seam.json" for k in HIDE["seams"]):  # a place that tells its heights along its border: the ground runs to them over 12 m
    q = np.array(json.loads(f.read_text()), float)
    q = q[shapely.contains_xy(AREA.buffer(0.5 if SMALL else -2), q[:, 0], q[:, 1])]  # a piece of its own meets its neighbour at its very edge
    d = q[:, 2] - sample(ground, q[:, 0], q[:, 1])
    d = np.where(np.abs(d - KERB) < 0.07, d - KERB, d)  # measured on a pavement: ours is lifted later
    x0, y0, x1, y1 = (int(v) for v in (q[:, 0].min() - 14 - X0, q[:, 1].min() - 14 - Y0, q[:, 0].max() + 14 - X0, q[:, 1].max() + 14 - Y0))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    far_, n = cKDTree(q[:, :2]).query(np.column_stack([xx.ravel() + X0, yy.ravel() + Y0]), k=2)
    w = 1 / np.maximum(far_, 0.1) ** 2
    off = shapely.distance(shapely.LineString(q[:, :2]), shapely.points(xx.ravel() + X0, yy.ravel() + Y0))
    ground[y0:y1, x0:x1] += ((w * d[n]).sum(1) / w.sum(1) * np.clip(1.15 - off / 12, 0, 1)).reshape(xx.shape)
    say("heights of", f.parent.name, "taken over: up to", round(float(np.abs(d).max()), 2), "m, now off by", round(float(np.median(np.abs(q[:, 2] - sample(ground, q[:, 0], q[:, 1])))), 3))
for f in HIDE["floors"]:  # a detailed place that is built level, though the real ground is not: ours is level there too and comes down to the real one within 12 m
    g = shapely.union_all([Polygon(o) for o in f["outlines"]])
    q = shapely.get_coordinates(shapely.segmentize(g.boundary, 1))
    d = f["z"] - sample(ground, *q.T)
    x0, y0, x1, y1 = (int(v) for v in (g.bounds[0] - 14 - X0, g.bounds[1] - 14 - Y0, g.bounds[2] + 14 - X0, g.bounds[3] + 14 - Y0))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    far_, n = cKDTree(q).query(np.column_stack([xx.ravel() + X0, yy.ravel() + Y0]), k=8)
    w = 1 / np.maximum(far_, 0.5) ** 2
    ground[y0:y1, x0:x1] += ((w * d[n]).sum(1) / w.sum(1) * np.clip(1.1 - far_[:, 0] / 12, 0, 1)).reshape(xx.shape)
    ground[y0:y1, x0:x1][shapely.dwithin(g, shapely.points(xx + X0, yy + Y0), 0.8)] = f["z"]
    say("level floor of", f["name"], "taken over: ground moved by", round(float(d.min()), 2), "to", round(float(d.max()), 2))
def det(q):
    a, b = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
    return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]  # twice the area, positive when turning left


# finished places are fitted to the city that is online: along their outlines the ground stays as it is there, and runs back to the new one between 3 and 15 m away
LIVE = HERE.parent / HIDE["hold_to"] if (HERE.parent / HIDE.get("hold_to", "?")).exists() else (HERE / "cache").resolve().parent  # "hold_to": a finished city that is not online yet; else far/ itself, also when a copy is built whose cache is a link
FREE = unary_union([Polygon(o) for q in HIDE.get("level", []) if "fill" in q for o in [q["fill"]]] + [q[2].buffer(7) for q in EDGE])


def live(p):  # points -> which of them, height of the live ground there without the pavement's lift; both sides of a wall
    d = json.loads((LIVE / "data/index.json").read_text())
    lifted = np.array([0 if k in ("asphalt", "sett", "tram", "rail", "ballast") else 0.02 if k == "pool" else KERB for k in d["kinds"]])
    out = []
    for t in d["tiles"]:
        i_ = np.flatnonzero((np.abs(p - (t[1] + TILE / 2, t[2] + TILE / 2)) < TILE / 2 + 1).all(1))
        if not len(i_):
            continue
        b = gzip.decompress((LIVE / f"tiles/{t[0]}.tile").read_bytes())
        h = struct.unpack_from("<I", b)[0]
        j = json.loads(b[4 : 4 + h])
        n, m, o = j["n"], j["m"], 4 + h
        v = np.frombuffer(b, "<u2", 4 * n, o).reshape(-1, 4)[:, :3] * (0.01, 0.01, 0.004) + (t[1] - TILE / 2, t[2] - TILE / 2, -20)
        k = np.frombuffer(b, np.uint8, n, o + 10 * n)
        f = np.frombuffer(b, "<u4" if n > 65535 else "<u2", m, o + 12 * n).reshape(-1, 3)
        q, k = v[f], k[f[:, 0]]
        ok = (np.abs(det(q[:, :, :2])) > 2e-3) & (np.array(d["kinds"])[k] != "stone")
        q, k = q[ok], k[ok]
        tree = shapely.STRtree(shapely.polygons(q[:, :, :2]))
        a, c = tree.query(shapely.points(p[i_]), "dwithin", 0.02)
        u, w, r = q[c, 1] - q[c, 0], q[c, 2] - q[c, 0], p[i_[a]] - q[c, 0, :2]
        e = u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]
        s, y = (r[:, 0] * w[:, 1] - r[:, 1] * w[:, 0]) / e, (u[:, 0] * r[:, 1] - u[:, 1] * r[:, 0]) / e
        out.append(np.column_stack([i_[a], q[c, 0, 2] + s * u[:, 2] + y * w[:, 2] - lifted[k[c]]]))
    out = np.concatenate(out)
    return out[:, 0].astype(int), out[:, 1]


def held(p, z):  # what the live ground says at p, the side of a wall that is nearer to z; nan: nothing there, or far too different (a bridge)
    i_, h = live(p)
    o = np.lexsort((np.abs(h - z[i_]), i_))
    i_, h = i_[o], h[o]
    i_, first_ = np.unique(i_, return_index=True)
    out = np.full(len(p), np.nan)
    out[i_] = h[first_]
    out[np.abs(out - z) > 5] = np.nan
    return out


EDGES = unary_union([g.boundary for g in PLACES.values() if g.intersects(AREA)], grid_size=1 / 64)
if not SMALL:
    HOLD = unary_union([g.boundary for k, g in PLACES.items() if g.intersects(AREA) and not k.startswith(tuple(HIDE.get("fitted_to_next", [])))], grid_size=1 / 64)  # some were made on the build to come, not on the live city
    q = shapely.get_coordinates(shapely.segmentize(shapely.line_merge(HOLD), 1))
    q = np.unique(q[shapely.contains_xy(AREA.buffer(-1), *q.T) & ~shapely.contains_xy(FREE, *q.T)], axis=0)
    d = held(q, sample(ground, *q.T)) - sample(ground, *q.T)
    q, d = q[~np.isnan(d)], d[~np.isnan(d)]
    SEAMS = unary_union([shapely.LineString([p[:2] for p in json.loads((HERE.parent / f"parts/{k}/seam.json").read_text())]).buffer(0.8) for k in HIDE["seams"]])
    d[shapely.contains_xy(SEAMS, *q.T)] = 0  # heights a place gave itself count, not those of the live city
    near_ = np.zeros((NY, NX), bool)
    near_[np.round(q[:, 1] - Y0).astype(int), np.round(q[:, 0] - X0).astype(int)] = True
    b, a = np.nonzero(nd.binary_dilation(near_, np.ones((3, 3), bool), iterations=16) & (ground > -8.55))
    off, n = cKDTree(q).query(np.column_stack([a + X0, b + Y0]), k=6, workers=2)
    w = 1 / np.maximum(off, 0.3) ** 2
    ground[b, a] += ((w * d[n]).sum(1) / w.sum(1) * np.clip((15 - off[:, 0]) / 12, 0, 1)).astype(np.float32)
    r = np.abs(held(q, sample(ground, *q.T)) - sample(ground, *q.T))
    say(f"ground of the live city kept along {len(q)} m of outlines: moved by up to {np.abs(d).max():.2f} m, {(np.abs(d) > 0.15).sum()} points over 15 cm; now {(r > 0.15).sum()}")
    del near_, a, b, off, n, w
for f in HIDE["lower"]:  # a detailed place has its own steps or water there: ours lies under them
    g = Polygon(f["outline"])
    x0, y0, x1, y1 = (np.array(g.bounds) - (X0, Y0, X0 - 2, Y0 - 2)).astype(int)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    most = f["most"]
    if "from" in f:
        a, way_ = np.array(f["from"]), np.subtract(f["to"], f["from"])
        most = np.interp(((xx + X0 - a[0]) * way_[0] + (yy + Y0 - a[1]) * way_[1]) / np.hypot(*way_), *zip(*most))
    in_ = shapely.contains_xy(g, xx + X0, yy + Y0)
    before = ground[y0:y1, x0:x1].copy()
    ground[y0:y1, x0:x1] = np.where(in_, np.minimum(before, most), before)
    say(f["name"], "pressed down by up to", round(float((before - ground[y0:y1, x0:x1]).max()), 2), "m")
even_roads(True)
calm(True)
np.savez(HERE / "cache/graded.npz", z=ground)
say("ground ready")

# ---------- one plan: all outlines cut each other, every piece gets the first kind that covers it
walk_area = areas(
    lambda t: t.get("highway") in ("pedestrian", "footway") and (t.get("area") == "yes" or "highway" in t and t["highway"] == "pedestrian")
)
passages = JOIN(passages)
road = {k: JOIN(plan[k]) for k in ("asphalt", "sett")}
both = JOIN(list(road.values()))
corner = [
    g for g in shapely.get_parts(both.buffer(2.5, quad_segs=4).buffer(-2.5, quad_segs=4).difference(both, grid_size=1 / 16)) if 0.2 < g.area < 14
]  # rounded kerbs at corners
near = shapely.dwithin(corner, road["sett"], 0.1) if corner else []
plan["sett"] += [g for g, s in zip(corner, near) if s]
plan["asphalt"] += [g for g, s in zip(corner, near) if not s]
through = []  # a street that the map draws right through a house, without calling it a passage: the street stays open
for i, k in street.items():
    if (
        k not in ("car", "walk", "steps")
        or BRIDGE(T[i])
        or T[i].get("tunnel")
        or T[i].get("covered") == "yes"
        or not len(q := HOUSES.query(L[i], "intersects"))
    ):
        continue
    for g in shapely.get_parts(shapely.intersection(L[i], unary_union(houses[q]))):
        if g.length > 4:
            through.append(g.buffer(max(min(*half[i], 6), 1.5), cap_style="flat"))
through = [g for g in through if not g.is_empty]
for i, k in street.items():  # an alley between houses is at least 2.7 m wide, so that one can walk through
    if BRIDGE(T[i]) or T[i].get("tunnel") or T[i].get("covered") == "yes" or not len(q := HOUSES.query(L[i].buffer(1.35), "intersects")):
        continue
    near = unary_union(houses[q])
    if k == "foot" and shapely.length(shapely.intersection(L[i], near)) > 1:
        continue  # a way inside a building
    through += [g for g in shapely.get_parts(shapely.intersection(L[i].buffer(1.35), near)) if g.geom_type == "Polygon" and g.area > 0.05]
np.savez(HERE / "cache/open.npz", wkb=np.array([shapely.to_wkb(JOIN(through), hex=True)]))
GX, GY = (nd.sobel(ground, axis=a) / 8 for a in (1, 0))
cliff = rasterize(
    [(g, 1) for g in plan["asphalt"] + plan["sett"] + plan["lane"] + areas(lambda t: t.get("amenity") == "parking") if not g.is_empty],
    (NY, NX),
    transform=Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5),
    dtype=np.uint8,
) & (np.hypot(GX, GY) > 0.4)
too_steep = nd.binary_closing(nd.gaussian_filter(np.hypot(GX, GY), 1) > 0.9, iterations=2) & (cliff > 0)  # too steep for any road, the middle included
cliff = nd.binary_closing(cliff, iterations=2).astype(
    np.uint8
)  # two levels side by side: earth between them, no road up the wall; the middle of every street stays free
cliffs = [
    shapely.simplify(shapely.geometry.shape(g), 0.8) for g, v in shapes(cliff, mask=cliff > 0, transform=Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5))
]
cliffs = [shapely.simplify(g.buffer(1.2).buffer(-2.4).buffer(1.2).union(g.buffer(-0.5)), 0.4) for g in cliffs if g.area > 6]  # from square cells to a smooth line
cliffs = [q for g in cliffs for q in shapely.get_parts(g) if q.geom_type == "Polygon" and q.area > 6]
STAIRS = shapely.STRtree([L[i] for i, t in T.items() if t.get("highway") == "steps"])
beside = np.array([g.area < 80 and len(STAIRS.query(g, "dwithin", 5)) > 0 for g in cliffs])
stairs = [g for g, b in zip(cliffs, beside) if b]  # a short steep piece beside mapped stairs belongs to them
cliffs = [g for g, b in zip(cliffs, beside) if not b]
cliffs = [q for g in cliffs for q in shapely.get_parts(g.difference(by_hand)) if q.geom_type == "Polygon" and q.area > 1] + faces_
walls_ = [shapely.simplify(shapely.geometry.shape(g), 0.8) for g, v in shapes(too_steep.astype(np.uint8), mask=too_steep, transform=Affine(1, 0, X0 - 0.5, 0, 1, Y0 - 0.5))]
walls_ = [g for g in walls_ if g.area > 6 and not g.intersects(by_hand)]
middle = JOIN(
    [L[i].buffer(1.6 if k == "car" else 1) for i, k in street.items() if k != "foot" and not BRIDGE(T[i])] + [d[1].buffer(d[5] + 2.5) for d in deck if d[0] in street]
)
for i, g, p, z, below, h in deck:  # the road goes on a little under both ends of a deck, or a kerb would cross it there
    on_ = np.flatnonzero(z - below > 0.8)
    if street.get(i) == "car" and len(on_):
        k = "sett" if str(T[i].get("surface", "")).startswith(SETT) else "asphalt"
        for q in (substring(g, 0, min(on_[0] + 5, g.length)), substring(g, max(on_[-1] - 4, 0), g.length)):
            plan[k].append(q.buffer(h + 0.8, cap_style="flat"))
say(len(through), "streets through houses,", len(cliffs), "cliffs beside roads,", round(sum(g.area for g in cliffs)), "m2, walls", round(sum(g.area for g in walls_)))
rails = track("rail")
cover = lambda *g: [x for x in g if not x.is_empty]
paved = JOIN(reach).difference(JOIN([g for _, g in blocks] + [g for _, g in greens]))
gaps = unary_union([paved, JOIN(list(houses))]).buffer(1.5, join_style="mitre").buffer(-1.5, join_style="mitre").difference(paved.buffer(0.05))  # a strip of earth between pavement and house
LAYERS = [
    ("river", cover(river)),
    ("rail", rails),
    ("ballast", cover(JOIN(rails).buffer(4).buffer(-3.2))),
    ("passage", cover(passages)),
    ("house", list(houses)),
    ("foot", [g.difference(g.buffer(-2.5)) for k in [*HIDE["houses"], *HIDE.get("houses_low", [])] if k in A for g in (A[k][1],)]),  # a detailed house rarely stands exactly on the map's outline
    ("open", through),
    ("cliff", cliffs),
    ("stairs", stairs),
    ("platform", areas(lambda t: t.get("railway") == "platform" and not str(t.get("layer", "0")).startswith("-") and not t.get("tunnel"))),
    ("forecourt", [Polygon(q["paved"]) for q in HIDE.get("calm", []) if "paved" in q]),
    ("wall", walls_),
    ("pillar", [Polygon(q).buffer(0.8, join_style="mitre") for q in HIDE.get("keep_free", [])]),
    ("island", [Polygon(q).buffer(0) for q in ROADS["islands"]]),
    ("middle", cover(middle)),
    ("tram", track("tram")),
    ("asphalt", plan["asphalt"] + areas(lambda t: t.get("amenity") == "parking" and t.get("parking") in (None, "surface", "street_side", "lane"))),
    ("sett", plan["sett"]),
    ("steps", plan["steps"] + areas(lambda t: t.get("highway") == "steps")),
    ("pool", pools),
    (
        "green1",
        areas(
            lambda t: (
                t.get("leisure") in ("garden",)
                or t.get("landuse") in ("grass", "flowerbed")
                or t.get("natural") in ("scrub", "shrubbery", "grassland")
            )
        )
        + [A[k][1] for k in LAWN if k in A],
    ),
    ("street", plan["walk"]),
    ("gravel", areas(lambda t: t.get("highway") == "pedestrian" and t.get("surface") in ("fine_gravel", "gravel", "compacted"))),
    ("walk", walk_area),
    ("lane", plan["lane"]),
    ("path", plan["path"]),
    (
        "green",
        [g for _, g in greens]
        + areas(
            lambda t: (
                t.get("leisure") in ("park", "pitch")
                or t.get("landuse") in ("cemetery", "forest", "meadow", "village_green")
                or t.get("natural") in ("wood", "heath")
            )
        ),
    ),
    ("quay", cover(*piers) + [g for a, g in blocks if a["FUNCAO"] in ("Frente Ribeirinha", "Transportes")]),
    ("block", [g for a, g in blocks if a["FUNCAO"] not in ("Frente Ribeirinha", "Transportes")]),
    ("square", areas(lambda t: t.get("place") == "square" and t.get("highway") is None)),
    ("near", cover(JOIN(reach))),
    ("gap", cover(gaps)),
    ("beside", cover(JOIN(plan["steps"]).buffer(5))),
]
LAYERS = [(n, [q for g in gs for q in shapely.get_parts(shapely.make_valid(g)) if q.geom_type == "Polygon" and q.area > 0.3]) for n, gs in LAYERS]
CUTS = [g for g in PLACES.values() if g.intersects(AREA)]
rings = [shapely.simplify(g, 0.06).boundary for _, gs in LAYERS for g in gs]
plan_lines = unary_union([*rings, AREA.boundary, *(c.boundary for c in CUTS)], grid_size=1 / 16)
say("plan of", len(rings), "outlines")
faces = shapely.get_parts(shapely.polygonize(shapely.get_parts(plan_lines)))
at = shapely.point_on_surface(faces)
keep = shapely.contains(AREA, at)
faces, at = faces[keep], at[keep]
on = {}
for n, gs in LAYERS:
    m = np.zeros(len(faces), bool)
    m[np.unique(shapely.STRtree(at).query(np.array(gs, object), "contains")[1])] = True
    on[n] = m
del rings, plan_lines
kinds = np.full(len(faces), -1)
passage = on["passage"]
free = ~(on["house"] | on["block"] | on["green"] | on["quay"])


K["cliff"] = len(KINDS)  # walls are cut out and triangulated by themselves, without points inside, and are ground like the yards afterwards


def give(k, m):
    kinds[(kinds < 0) & m] = K[k]


kinds[on["river"]] = 99
give("rail", on["rail"])
give("pavement", on["platform"])
give("square", on["forecourt"])
house_here = on["house"] & ~passage & ~on["open"]
road_here = on["asphalt"] | on["sett"]
give("pavement", on["foot"] & house_here)
give("block", house_here)
give("cliff", (on["cliff"] & ~on["middle"] | on["wall"]) & ~on["tram"] & ~on["steps"])
give("steps", on["stairs"] & ~on["tram"] & ~on["asphalt"])
give("ballast", on["ballast"] & ~road_here)
give("pavement", on["pillar"] & road_here & ~on["tram"])  # a bridge pillar stands on an island, not on the lanes
give("pavement", on["island"] & road_here & ~on["tram"])
give("tram", on["tram"] & road_here)
give("tram_up", on["tram"])
give("asphalt", on["asphalt"] & ~(on["sett"] & passage))
give("sett", on["sett"])
give("pool", on["pool"])
give("steps", on["steps"])
give("path", on["gravel"])  # Praça do Comércio: sandy fields between bands of stone
give("square", on["street"])
give("lane", on["lane"])
give("green", on["green1"])
give("square", on["walk"])
give("path", on["path"] & ~free)
give("green", on["green"])
give("pavement", on["gap"] & on["block"])
give("quay", on["quay"])
give("block", on["block"])
give("square", on["square"])
give("pavement", on["near"] | passage)
rest = np.flatnonzero(kinds < 0)
lumps = (
    shapely.get_parts(shapely.coverage_union_all(faces[rest])) if len(rest) else []
)  # what no layer covers: small leftovers are pavement, big ones yards
for g in lumps:
    shapely.prepare(g)
if len(rest):
    a, b = shapely.STRtree(lumps).query(at[rest], "within")
    kinds[rest[a]] = np.where(shapely.area(np.array(lumps))[b] < 600, K["pavement"], K["block"])
kinds[kinds < 0] = K["block"]
yard = np.flatnonzero((kinds == K["block"]) & ~house_here & ~on["cliff"] & ~on["wall"])
lumps = np.array(shapely.get_parts(shapely.coverage_union_all(faces[yard])))
thin = shapely.is_empty(shapely.buffer(lumps, -1.3))
a, b = shapely.STRtree(lumps[thin]).query(at[yard], "within")
kinds[yard[a]] = K["pavement"]  # no strip of earth between a house and the paving
a, b = shapely.STRtree(lumps[shapely.area(lumps) < 1500]).query(at[yard], "within")
a = yard[a]
kinds[a[on["beside"][a]]] = K["pavement"]  # nor beside stairs between houses
say(len(faces), "pieces;", int(thin.sum()), "thin strips of earth paved")
land = kinds != 99
whole = {k: shapely.coverage_union_all(faces[kinds == k]) for k in np.unique(kinds)}
order = list(whole)
flat = shapely.coverage_simplify(np.array([whole[k] for k in order]), 0.4)
whole = dict(zip(order, flat))
say("surfaces in ha", {("river" if k == 99 else [*KINDS, "wall"][k]): round(g.area / 1e4, 1) for k, g in whole.items()})


# ---------- triangles
def halve(seg, height, tol, longest):  # cuts lines until the straight piece is never more than tol away from the ground
    done = [seg[:0]]
    seg = np.where(
        (seg[:, :1] > seg[:, 2:3]) | (seg[:, :1] == seg[:, 2:3]) & (seg[:, 1:2] > seg[:, 3:4]), seg[:, [2, 3, 0, 1]], seg
    )  # same cut from both sides
    while len(seg):
        a, b = seg[:, :2], seg[:, 2:]
        f = np.arange(1, 32) / 32  # every 2 m of a 64 m edge: at three points alone a dip between them went unseen, and the edge stood as a ridge
        q = a[:, None] + (b - a)[:, None] * f[:, None]
        za, zb = height(*a.T), height(*b.T)
        err = np.abs(height(q[..., 0], q[..., 1]) - (za[:, None] + (zb - za)[:, None] * f)).max(1)
        long = np.hypot(*(b - a).T)
        cut = (err > tol) & (long > 1.5) | (long > longest)
        done.append(seg[~cut])
        mid = np.round((a + b)[cut] / 2 * FINE) / FINE
        seg = np.concatenate([np.column_stack([a[cut], mid]), np.column_stack([mid, b[cut]])])
    return np.concatenate(done)


def segments(g):
    c, i = shapely.get_coordinates(shapely.get_parts(g), return_index=True)
    m = i[1:] == i[:-1]
    s = np.column_stack([c[:-1][m], c[1:][m]])
    return s[(s[:, :2] != s[:, 2:]).any(1)]


LOOK = np.array([[2, 2, 2], [4, 1, 1], [1, 4, 1], [1, 1, 4]]) / 6


def mesh(seg, label, height, tols, extra=None):  # seg: noded lines; label(x, y) -> kind or -1. Returns points and triangles with their kinds
    pts, idx = np.unique(np.round(seg.reshape(-1, 2) * FINE).astype(np.int64), axis=0, return_inverse=True)
    idx = idx.reshape(-1, 2)
    idx = idx[idx[:, 0] != idx[:, 1]]
    more = np.empty((0, 2), np.int64)
    for turn in range(5):
        r = triangle.triangulate({"vertices": np.concatenate([pts, more]) / FINE, "segments": idx}, "pQ")
        v, f = r["vertices"], r.get("triangles", np.empty((0, 3), int))
        c = v[f].mean(1)
        k = label(c[:, 0], c[:, 1])
        f, c, k = f[k >= 0], c[k >= 0], k[k >= 0]
        if turn == 4 or not len(f):
            return v, f, k, len(pts) + len(more)
        q = v[f]
        p = LOOK @ q  # the middle, and in streets three points nearer to the corners: a dip beside the middle went unseen
        e = np.abs(height(p[..., 0], p[..., 1]) - height(q[..., 0], q[..., 1]) @ LOOK.T) / (1, 1.5, 1.5, 1.5)
        tol = np.where(shapely.contains_xy(fine_, *c.T), np.minimum(tols[k], 0.25), tols[k])
        e[tol > 0.5, 1:] = 0
        c = p[np.arange(len(p)), e.argmax(1)]
        e = e.max(1)
        area = np.abs(det(q)) / 2
        add = (e > tol) & (area > np.where(tol < tols[k], 1, 3))
        more = np.unique(np.concatenate([more, np.round(c[add] * FINE).astype(np.int64)]), axis=0)
        if not add.any():
            return v, f, k, len(pts) + len(more)


jump = nd.maximum_filter(ground, 2, origin=-1) - nd.minimum_filter(ground, 2, origin=-1) > 0.9


def G(x, y):  # at a wall either the ground above or the ground below, nothing between
    i, j = np.asarray(x) - X0, np.asarray(y) - Y0
    a, b = (np.floor(q).astype(int).clip(0, n - 1) for q, n in ((j, NY), (i, NX)))
    c, d = (np.round(q).astype(int).clip(0, n - 1) for q, n in ((j, NY), (i, NX)))
    z = np.where(jump[a, b], ground[c, d], sample(ground, x, y))
    for near_, high, line, s_, top_, foot_ in EDGE:
        m = shapely.contains_xy(near_, x, y)
        if m.any():
            p = shapely.points(np.asarray(x)[m], np.asarray(y)[m])
            along = shapely.line_locate_point(line, p)
            z[m] = np.where(shapely.contains(high, p), np.interp(along, s_, top_), np.interp(along, s_, foot_))
    return z


TUBE, MOUTH = None, Polygon()
if any("z" in v for v in PLAN.values()):  # road tunnels: the road team's floor, walls and roof; the ground is open at their mouths
    sys.path.append(str(HERE.parent / "parts/edge"))
    from tubes import layout, level, tubes

    LAY = layout(ROADS, G)
    ground[:] = level(LAY, ground, X0, Y0)  # the scan smears long ramps over the streets beside them
    even_roads(True)
    jump = nd.maximum_filter(ground, 2, origin=-1) - nd.minimum_filter(ground, 2, origin=-1) > 0.9
    np.savez(HERE / "cache/graded.npz", z=ground)  # houses, trees and light stand on it
    TUBE = tubes(ROADS, G, LAY)
    MOUTH = unary_union(TUBE["open"])
    EDGES = unary_union([EDGES, MOUTH.boundary], grid_size=1 / 64)  # kept exactly, like the outline of a detailed place
    for k in whole:
        if k != 99 and whole[k].intersects(MOUTH):
            whole[k] = unary_union([q for q in shapely.get_parts(shapely.difference(whole[k], MOUTH)) if q.geom_type == "Polygon" and q.area > 0.01])
    say(len(TUBE["X"]), "triangles of tunnels;", len(TUBE["open"]), "openings,", round(MOUTH.area), "m2;", *TUBE["notes"])
TOL = np.append(np.where(np.isin(np.arange(len(KINDS)), STREETY), 0.1, 0.8), np.inf)
drive = unary_union([whole[K[k]] for k in ("asphalt", "sett") if K[k] in whole])
shapely.prepare(drive)
cross_at = collections.defaultdict(list)
[cross_at[n].append(i) for i, k in street.items() if k == "car" and i in half and not BRIDGE(T[i]) for n in REFS[i]]
ZEBRA = []  # crossings of the map: outline, middle, direction across the road
for n, e in NODES.items():
    t = e.get("tags", {})
    if t.get("highway") != "crossing" or t.get("crossing:markings") == "no" or t.get("crossing") in ("unmarked", "informal", "no") or n not in cross_at:
        continue
    i = max(cross_at[n], key=lambda i: sum(half[i]))
    p, s = np.array(P[n]), L[i].project(shapely.Point(P[n]))
    d = np.subtract(*(L[i].interpolate(q).coords[0] for q in (min(s + 1.5, L[i].length), max(s - 1.5, 0))))
    d = d / np.hypot(*d)
    u = np.array([-d[1], d[0]])
    l, r = half[i]
    g = shapely.intersection(Polygon([p + u * l + d * 1.75, p + u * l - d * 1.75, p - u * r - d * 1.75, p - u * r + d * 1.75]), drive)
    ZEBRA += [(q, p, u) for q in shapely.get_parts(g) if q.geom_type == "Polygon" and q.area > 3 and max(l, r) < 15 and AREA.contains(q)]
say(len(ZEBRA), "pieces of zebra crossings")
free_ = []  # for the same reader: the lanes with their half widths and the footways of these car parks, to be kept free
BAYS = []  # rows of parking bays on both sides of the lanes in a car park, 2.5 x 4.8 m each: outline, its first corner, direction of the row
for i, (t, lot) in A.items() if SMALL else ():
    if t.get("amenity") != "parking" or t.get("parking") not in (None, "surface") or lot.area < 300 or not AREA.contains(lot):
        continue
    lanes = sorted((j for j, k in street.items() if k == "car" and j in half and not BRIDGE(T[j]) and L[j].intersects(lot)), key=lambda j: (-L[j].length, j))
    open_ = lot.intersection(drive).buffer(-0.1).difference(
        unary_union([strip(L[j], *half[j], "flat") for j in lanes] + [L[j].buffer(0.6) for j, k in street.items() if k != "car" and L[j].intersects(lot)] + [q for q, _, _ in ZEBRA])
    )
    sides = [(q[k], q[k + 1], s, w) for j in lanes if T[j].get("junction") != "roundabout" for q in [np.array(L[j].simplify(0.7).coords)] for k in range(len(q) - 1) for s, w in zip((1, -1), half[j])]
    free_ += [{"lane" if k == "car" else "walk": np.round(L[j].coords, 2).tolist(), "half": [round(float(w), 2) for w in half[j]] if k == "car" else [0.6, 0.6]} for j, k in street.items() if L[j].intersects(lot) and (k != "car" or j in lanes)]
    for a, b, side, w in sorted(sides, key=lambda q: -np.hypot(*(q[1] - q[0]))):  # the long rows first
        long = np.hypot(*(b - a))
        u = (b - a) / long
        v = side * np.array([-u[1], u[0]])
        row = lambda m, n: Polygon([a + u * 2.5 * m + v * (w + 0.1), a + u * 2.5 * n + v * (w + 0.1), a + u * 2.5 * n + v * (w + 4.9), a + u * 2.5 * m + v * (w + 4.9)])
        fits = [open_.buffer(0.02).contains(row(n, n + 1)) for n in range(int(long / 2.5))]
        n = 0
        while n < len(fits):  # neighbours form one row, of 5 to 24 bays: shorter ones lay across corners and islands, the mark holds no more
            end = next((k for k in range(n, min(n + 24, len(fits))) if not fits[k]), min(n + 24, len(fits)))
            if end - n > 4:
                BAYS += [(row(n, end), a + u * 2.5 * n, u)]
                open_ = open_.difference(BAYS[-1][0])
            n = max(end, n + 1)
say(sum(round(q.area / 12) for q, _, _ in BAYS), "parking bays in", len(BAYS), "rows")
# for whoever parks cars there (parts/kerb/kerb.js, cars: 'across'): the closed end of each row, the bays on its left
left = lambda a, b, p: (b[0] - a[0]) * (p.y - a[1]) - (b[1] - a[1]) * (p.x - a[0]) > 0
ends_ = [(g, *np.array(g.exterior.coords)[2:4].round(2).tolist()) for g, _, _ in BAYS]
(HERE / "cache/bays.json").write_text(json.dumps([{"line": [a, b] if left(a, b, g.centroid) else [b, a], "bays": round(g.area / 12)} for g, a, b in ends_] + free_))
grid = (
    [LineString([(x, Y0), (x, Y1)]) for x in range(X0, X1 + 1, TILE)]
    + [LineString([(X0, y), (X1, y)]) for y in range(Y0, Y1 + 1, TILE)]
    + [c.exterior for c in CUTS]
    + [q.exterior for q, _, _ in ZEBRA + BAYS]
    + [g.boundary for g in drops]
    + [MOUTH.boundary]
)  # tile lines, the outlines of the hide list, zebra crossings and drops: no triangle crosses them
if "edge" in HIDE["seams"]:  # a corner of ours wherever the neighbour's edge bends up or down: 0.4 m of line that starts there
    q = np.array(json.loads((HERE.parent / "parts/edge/seam.json").read_text()))
    along = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]
    bend = np.abs(q[1:-1, 2] - (q[:-2, 2] + (q[2:, 2] - q[:-2, 2]) * (along[1:-1] - along[:-2]) / np.maximum(along[2:] - along[:-2], 1e-6)))
    q = q[1:-1][bend > 0.03, :2]
    q = q[shapely.dwithin(AREA.boundary, shapely.points(q), 0.15)]
    q = shapely.get_coordinates(shapely.line_interpolate_point(AREA.exterior, shapely.line_locate_point(AREA.exterior, shapely.points(q))))
    n = [shapely.get_coordinates(shapely.line_interpolate_point(AREA.exterior, shapely.line_locate_point(AREA.exterior, shapely.points(q)) + d)) for d in (-0.2, 0.2)]
    n = (n[1] - n[0]) / np.maximum(np.hypot(*(n[1] - n[0]).T), 1e-6)[:, None]
    n = np.column_stack([-n[:, 1], n[:, 0]]) * (1 if AREA.exterior.is_ccw else -1)
    grid += [LineString([a, b]) for a, b in zip(q, q + 0.4 * n)]
lines = shapely.intersection(unary_union([g.boundary for g in whole.values()] + grid, grid_size=1 / 64), AREA.buffer(0.3))
TR = [(i, L[i]) for i in rail if not BRIDGE(T[i])]
near_t = shapely.STRtree([g for _, g in TR])
halfway = []  # between two tracks that share their bed: every triangle belongs to one of them
for a, b in zip(*near_t.query(np.array([g for _, g in TR], object), "dwithin", 1.9)):
    if a < b:
        s = np.arange(0, TR[a][1].length, 1.0)
        p = shapely.line_interpolate_point(TR[a][1], s)
        q = shapely.line_interpolate_point(TR[b][1], shapely.line_locate_point(TR[b][1], p))
        d = shapely.distance(p, q)
        m = (shapely.get_coordinates(p) + shapely.get_coordinates(q)) / 2
        ok = (d > 0.2) & (d < 1.9)
        for r in np.split(np.arange(len(s)), np.flatnonzero(np.diff(ok.astype(int))) + 1):
            if len(r) > 2 and ok[r[0]]:
                halfway.append(LineString(m[r]).simplify(0.04))
if halfway:
    bed_ = shapely.buffer(unary_union([whole[K[k]] for k in ("tram", "tram_up", "rail") if K[k] in whole]), -0.15)
    lines = unary_union([lines, shapely.intersection(unary_union(halfway), bed_)], grid_size=1 / 64)
seg = segments(lines)
streety = unary_union([whole[k].boundary for k in STREETY if k in whole])
shapely.prepare(streety)
mid = shapely.points((seg[:, :2] + seg[:, 2:]) / 2)
close = shapely.dwithin(streety, mid, 0.05)
carriage = unary_union([whole[k] for k in STREETY if k in whole])
shapely.prepare(carriage)
close |= shapely.contains(carriage, mid)  # a tile line across a street too: 0.5 m off the ground there is a ledge for a car
shapely.prepare(EDGES)
close |= shapely.dwithin(EDGES, mid, 0.05)
tracks = unary_union([whole[k].boundary for k in whole if k in (K["rail"], K["tram"], K["tram_up"])])
shapely.prepare(tracks)
on_track = shapely.dwithin(tracks, mid, 0.05)
border = close & ~on_track & ((seg[:, 0] == seg[:, 2]) & ((seg[:, 0] - X0) % TILE == 0) | (seg[:, 1] == seg[:, 3]) & ((seg[:, 1] - Y0) % TILE == 0))  # tile lines run through a street where nothing else marks a fold: closer to the ground (borders.py)
seg = np.concatenate([halve(seg[on_track], G, 0.1, 7), halve(seg[border], G, 0.05, 32), halve(seg[close & ~on_track & ~border], G, 0.1, 32), halve(seg[~close & ~on_track], G, 0.5, 64)])
seg = segments(unary_union(shapely.linestrings(seg.reshape(-1, 2, 2)), grid_size=1 / FINE))  # rounded middles can make two lines cross by a hair
say(len(seg), "edges")
V, F, KI, off, bad = [], [], [], 0, 0
mids = (seg[:, :2] + seg[:, 2:]) / 2
land_kinds = [k for k in whole if k != 99]
PARTS = {k: shapely.STRtree(shapely.get_parts(whole[k])) for k in land_kinds}
for tx in range(X0, X1, TILE):
    for ty in range(Y0, Y1, TILE):
        b = box(tx, ty, tx + TILE, ty + TILE)
        if not b.intersects(AREA):
            continue
        s = seg[(mids[:, 0] >= tx) & (mids[:, 0] <= tx + TILE) & (mids[:, 1] >= ty) & (mids[:, 1] <= ty + TILE)]
        here = []
        for k, tree in PARTS.items():
            for g in tree.geometries[tree.query(b, "intersects")]:
                q = g if g.area < 4e4 else shapely.intersection(g, box(tx - 1, ty - 1, tx + TILE + 1, ty + TILE + 1))
                shapely.prepare(q)
                here.append((k, q))
        if not here or len(s) < 3:
            continue

        def label(x, y):
            k = np.full(len(x), -1)
            for kk, g in here:
                k[shapely.contains_xy(g, x, y)] = kk
            for i in np.flatnonzero((k < 0) & ~shapely.dwithin(river, shapely.points(x, y), 0.3) & shapely.contains_xy(AREA, x, y) & ~shapely.contains_xy(MOUTH, x, y)):
                d, kk = min((shapely.distance(g, shapely.Point(x[i], y[i])), kk) for kk, g in here)  # a crack between two surfaces, a hand wide
                k[i] = kk if d < 0.2 else -1
            return k

        v, f, k, n = mesh(s, label, G, TOL)
        bad += len(v) - n
        V.append(v)
        F.append(f + off)
        KI.append(k)
        off += len(v)
V, F, KI = np.concatenate(V), np.concatenate(F), np.concatenate(KI)
KI[KI == K["cliff"]] = K["block"]
say(len(F), "triangles;", bad, "points made where lines crossed (should be 0)")

# ---------- same points of neighbouring tiles become one; then every edge must have two triangles, except at the river and at the end of the area
key = np.round(V * FINE).astype(np.int64)
V, inv = np.unique(key, axis=0, return_inverse=True)
V = V / FINE
F = inv.reshape(-1)[F]
q = V[F]
turn = det(q) < 0
F[turn] = F[turn][:, ::-1]
ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
F, KI = F[ok], KI[ok]
E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
owner = np.tile(np.arange(len(F)), 3)
lo = np.minimum(E[:, 0], E[:, 1]) * len(V) + np.maximum(E[:, 0], E[:, 1])
o = np.argsort(lo, kind="stable")
lo, E, owner = lo[o], E[o], owner[o]
first = np.r_[True, lo[1:] != lo[:-1]]
count = np.diff(np.r_[np.flatnonzero(first), len(lo)])
start = np.flatnonzero(first)
single = start[count == 1]
pair = start[count == 2]
m = shapely.points((V[E[single, 0]] + V[E[single, 1]]) / 2)
edge = shapely.dwithin(m, AREA.boundary, 0.3) | shapely.dwithin(m, river.boundary, 0.6) if len(m) else []
if TUBE:
    at_mouth = shapely.dwithin(m, MOUTH.boundary, 0.05)
    single, m, edge = single[~at_mouth], m[~at_mouth], edge[~at_mouth]
covered = np.abs(det(V[F])).sum() / 2
want = sum(whole[k].area for k in land_kinds)
(~edge).any() and say("open at", np.round(shapely.get_coordinates(m[~edge]), 2).tolist()[:12])
say(f"holes: {(~edge).sum()} open edges, {(count > 2).sum()} double ones; covered {covered / 1e6:.4f} of {want / 1e6:.4f} km2")
walls = [(E[s], owner[s], None) for s in single]
# a needle of pavement, a hand wide, left where a rounded corner meets the road stood there as a loose beam of kerb: it becomes road
low = np.isin(KI, LOW)
a, b = owner[pair], owner[pair + 1]
long_ = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
most = np.maximum.reduce([np.linalg.norm(V[F[:, i]] - V[F[:, i - 1]], axis=1) for i in range(3)])
tall_ = np.abs(det(V[F])) / np.maximum(most, 1e-6)  # det: twice the area, so this is the height of the triangle
thin = tall_ < 0.25
gone = 0
for _ in range(12):
    ends = np.zeros(len(F))  # how much of a raised triangle's border lies on road, and which road
    road = np.full(len(F), -1)
    for up, down in ((a, b), (b, a)):
        m = ~low[up] & low[down]
        np.add.at(ends, up[m], long_[pair[m]])
        road[up[m]] = KI[down[m]]
    m = ~low & ((thin & (ends > 0.9 * most) & (most < 1.2)) | ((tall_ < 0.6) & (ends > 1.4 * most)))
    if not m.any():
        break
    KI[m], gone = road[m], gone + m.sum()
    low = np.isin(KI, LOW)
say(gone, "needles of pavement became road")
a, b = owner[pair], owner[pair + 1]
ks = low[a] != low[b]
kerb_e = np.where(low[a[ks], None], E[pair[ks]], E[pair[ks] + 1])
kerb_o = np.where(low[a[ks]], a[ks], b[ks])
kerb_up = np.where(low[a[ks]], b[ks], a[ks])

# ---------- who owns a triangle: the nearest street (or named square), so that a street can be hidden
own_ids = [i for i in [*street, *rail] if not BRIDGE(T[i]) and T[i].get("highway") != "cycleway"]  # a cycle lane is part of its street
pp, dd, ww = [], [], []
for n, i in enumerate(own_ids):
    p, d, _ = points(L[i], 2)
    pp.append(p)
    dd.append(d)
    ww.append(np.full(len(p), n))
pp, dd, ww = map(np.concatenate, (pp, dd, ww))
israil = np.array([i in rail for i in own_ids])
S = ~israil[ww]
TREE = cKDTree(pp[S])
RAILS = cKDTree(pp[~S]) if (~S).any() else None
names = [own_ids[n] for n in range(len(own_ids))]
c = V[F].mean(1)
OWN = np.full(len(F), -1)
d, n = TREE.query(c, distance_upper_bound=26)
ok = np.isfinite(d) & np.isin(KI, [K[k] for k in ("asphalt", "sett", "steps", "lane", "square", "pavement", "path")])
OWN[ok] = ww[S][n[ok]]
if RAILS:
    tr = np.isin(KI, [K["rail"], K["tram"], K["tram_up"]])
    OWN[tr] = ww[~S][RAILS.query(c[tr])[1]]
    car = np.array([street.get(i) not in (None, "foot") and bool(T[i].get("name")) for i in own_ids])[ww]
    tr = np.isin(KI, [K["tram"], K["tram_up"]])
    d, n = cKDTree(pp[car]).query(c[tr], distance_upper_bound=8)
    OWN[np.flatnonzero(tr)[np.isfinite(d)]] = ww[car][n[np.isfinite(d)]]  # tram rails belong to the street they lie in, piece by piece
NAMED = {
    int(k[1:]): (t, g)
    for k, (t, g) in A.items()
    if t.get("name") and (t.get("place") == "square" or t.get("highway") in ("pedestrian", "footway")) and k[0] == "w"
}  # squares with a name own their paving, the smallest one first
sq = sorted(NAMED, key=lambda i: -NAMED[i][1].area)
m = np.flatnonzero(np.isin(KI, [K[k] for k in ("square", "pavement", "lane")]))
tree_ = shapely.STRtree(shapely.points(c[m]))
for i in sq:
    OWN[m[tree_.query(NAMED[i][1], "contains")]] = len(names)
    names.append(i)


def across(p, k):  # corners (n, 3, 2) -> how far each lies from its triangle's track: 0 on the middle, 1 on the edge
    u = np.zeros(p.shape[:2])
    m = np.isin(k, [K["rail"], K["tram"], K["tram_up"]])
    if m.any() and RAILS:
        w = ww[~S][RAILS.query(p[m].mean(1))[1]]
        g = np.array([L[own_ids[n]] for n in w])[:, None]
        s = shapely.line_locate_point(g, shapely.points(p[m]))
        far_ = shapely.length(g)
        a, b = (shapely.get_coordinates(shapely.line_interpolate_point(g, np.clip(s + o, 0, far_)).ravel()).reshape(-1, 3, 2) for o in (-0.5, 0.5))
        d = (b - a) / np.maximum(np.linalg.norm(b - a, axis=2, keepdims=True), 1e-6)
        v = p[m] - a
        half_w = np.where(israil_type[w] == 0, TRACK["tram"], TRACK["rail"])
        u[m] = np.clip((v[..., 1] * d[..., 0] - v[..., 0] * d[..., 1]) / half_w[:, None], -4, 4)
    return u


israil_type = np.array([0 if rail.get(i) == "tram" else 1 for i in own_ids])
names = [i if i > 0 else -i // 10 for i in names]  # the pieces of a cut street carry its number

# ---------- the sheets of triangles: ground, kerbs, quay walls, decks; each as corners (n, 3 points, x y z), kind, owner, slope
X, KK, OO, NN = [], [], [], []
lift = np.where(np.isin(np.arange(len(KINDS)), LOW), 0, KERB)
lift[K["pool"]] = 0.02


def sheet(p, k, o, n):
    X.append(np.asarray(p, np.float32))
    KK.append(np.broadcast_to(k, len(p)).astype(np.int32))
    OO.append(np.broadcast_to(o, len(p)).astype(np.int32))
    NN.append(np.asarray(n, np.float32))


zv = G(*V.T)
inward = np.zeros_like(V)
d = V[kerb_e[:, 1]] - V[kerb_e[:, 0]]
d = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
[np.add.at(inward, kerb_e[:, n], d) for n in (0, 1)]
inner, next_ = (G(*(V + inward / np.maximum(np.hypot(*inward.T), 1e-6)[:, None] * q).T) for q in (0.9, 1.8))
zv = np.where((np.abs(inner - zv) > 0.3) & (np.abs(next_ - inner) < 0.5 * np.abs(inner - zv)) & ~shapely.dwithin(EDGES, shapely.points(V), 0.03), inner, zv)  # beside a wall the kerb takes the height of its own street; on a steep street, which goes on climbing, it does not
if SMALL:  # exactly the heights the place gives along its outline, pavement and all, so that both edges meet; where a road comes up to it the road counts, and the pavement beside it keeps its kerb
    for k in HIDE["seams"]:
        q = np.array(json.loads((HERE.parent / f"parts/{k}/seam.json").read_text()))
        line, own_ = LineString(q[:, :2]), Polygon(q[:, :2])
        on_ = np.flatnonzero(shapely.dwithin(line, shapely.points(V), 0.12 if k == "edge" else 0.03))
        if k == "edge":  # the big city's corners stand up to 5 cm beside the straight line
            V[on_] = shapely.get_coordinates(shapely.line_interpolate_point(line, shapely.line_locate_point(line, shapely.points(V[on_]))))
        if k == "edge":  # where the neighbour's edge bends up or down (a wall that crosses it) stands a corner of ours too: the nearest one moves there along the line
            along, high = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))], q[:, 2]
            bend = np.abs(high[1:-1] - (high[:-2] + (high[2:] - high[:-2]) * (along[1:-1] - along[:-2]) / np.maximum(along[2:] - along[:-2], 1e-6)))
            row = np.intersect1d(on_, F)
            row = row[np.argsort(shapely.line_locate_point(line, shapely.points(V[row])))]
            at_ = shapely.line_locate_point(line, shapely.points(V[row]))
            of_ = {}
            for f_ in np.flatnonzero(np.isin(F, on_).any(1)):
                for v_ in F[f_]:
                    of_.setdefault(int(v_), []).append(f_)
            turn_ = lambda f_: (V[F[f_, 1], 0] - V[F[f_, 0], 0]) * (V[F[f_, 2], 1] - V[F[f_, 0], 1]) - (V[F[f_, 1], 1] - V[F[f_, 0], 1]) * (V[F[f_, 2], 0] - V[F[f_, 0], 0])
            fixed_, missed_ = np.zeros(len(row), bool), 0
            for c_ in np.argsort(-bend):
                if bend[c_] < 0.03:
                    break
                for r_ in np.argsort(np.abs(at_ - along[c_ + 1]))[:4]:
                    if fixed_[r_] or abs(at_[r_] - along[c_ + 1]) > 1.2 or (r_ and at_[r_ - 1] > along[c_ + 1] - 0.02) or (r_ + 1 < len(row) and at_[r_ + 1] < along[c_ + 1] + 0.02):
                        continue
                    f_, was = np.array(of_[int(row[r_])]), V[row[r_]].copy()
                    before_ = turn_(f_)
                    V[row[r_]] = q[c_ + 1, :2]
                    if (turn_(f_) * np.sign(before_) > 0.002).all():
                        at_[r_], fixed_[r_] = along[c_ + 1], True
                        break
                    V[row[r_]] = was
                else:
                    missed_ += 1
            say(f"bends of the edge that have a corner of ours: {fixed_.sum()}, without: {missed_}")
        out_ = ~shapely.contains_xy(own_, *V[F].mean(1).T)
        low_ = np.full(len(V), KERB)
        np.minimum.at(low_, F[out_].ravel(), np.repeat(lift[KI[out_]], 3))
        if k == "edge":  # the big city's edge (small.py): heights of the ground under its pavements
            low_[:] = 0
        h_ = np.interp(shapely.line_locate_point(line, shapely.points(V[on_])), np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))], q[:, 2]) - low_[on_]
        say(f"corners on the outline of {k}: {len(on_)}, moved by at most {np.abs(h_ - zv[on_]).max():.2f} m")
        zv[on_] = h_
        if k != "edge":  # and from the outline an even bank to the ground of the scan, 1 to 6 m wide, three times as wide as it is high: no drop beside it
            near_ = np.setdiff1d(np.flatnonzero(shapely.dwithin(line, shapely.points(V), 6)), on_)
            if EDGE:  # not beyond a retaining wall
                near_ = near_[~shapely.intersects(unary_union([q[2] for q in EDGE]), shapely.shortest_line(shapely.points(V[near_]), line))]
            h_ = np.interp(shapely.line_locate_point(line, shapely.points(V[near_])), np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))], q[:, 2]) - low_[near_]
            e_ = zv[near_] - h_
            t_ = np.clip(shapely.distance(line, shapely.points(V[near_])) / np.clip(3 * np.abs(e_), 1, 6), 0, 1)
            e_ = h_ + e_ * t_ * t_ * (3 - 2 * t_) - zv[near_]
            road_ = np.isin(near_, F[np.isin(KI, [K["asphalt"], K["sett"], K["tram"], K["lane"]])])
            say(f"bank along {k}: {len(near_)} corners, {(np.abs(e_) > 0.05).sum()} moved, by at most {np.abs(e_).max():.2f} m; corners of roads by at most {np.abs(e_[road_]).max(initial=0):.2f} m, {(np.abs(e_[road_]) > 0.3).sum()} over 30 cm")
            zv[near_] += e_
else:
    on_ = np.flatnonzero(shapely.dwithin(HOLD, shapely.points(V), 0.03) & ~shapely.contains_xy(unary_union([FREE, SEAMS, *(Polygon(f["outline"]).buffer(1) for f in HIDE["lower"])]), *V.T))
    h_ = held(V[on_], zv[on_])
    say(f"corners on the outlines: {len(on_)}, off by over 5 cm before: {(np.abs(h_ - zv[on_]) > 0.05).sum()}, over 15: {(np.abs(h_ - zv[on_]) > 0.15).sum()}")
    zv[on_] = np.where(np.isnan(h_), zv[on_], h_)
for x, y, dz in HIDE.get("corners", []):  # single corners the scan has wrong
    zv[np.hypot(*(V - (x, y)).T) < 0.12] += dz
slope = np.column_stack([-sample(GX, *V.T), -sample(GY, *V.T)])
sheet(np.dstack([V[F], zv[F] + lift[KI][:, None]]), KI, OWN, slope[F])


def wall(a, b, za0, zb0, za1, zb1, o, k=K["stone"]):  # upright faces; the surface lies left of a -> b, seen from the right
    d = b - a
    n = np.column_stack([d[:, 1], -d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None] * 9
    A0, B0, A1, B1 = (np.column_stack([p, z]) for p, z in ((a, za0), (b, zb0), (a, za1), (b, zb1)))
    nn = np.repeat(n[:, None], 3, 1)
    sheet(np.stack([A0, B0, B1], 1), k, o, nn)
    sheet(np.stack([A0, B1, A1], 1), k, o, nn)


# near the detailed places and in the old quarters: the kerb's stone seen from above, 22 cm wide and 1.5 cm proud, and gullies in the gutter. Drawn only: kind "stone" carries nobody
OLD = [box(-560, -560, -220, 130), box(560, -720, 1000, -150)]  # Bairro Alto, Alfama
e = kerb_e
m = shapely.points(V[e].mean(1))
m = np.any([shapely.dwithin(g, m, 400) for g in CUTS] + [shapely.contains(g, m) for g in OLD], 0)
proud = KERB + np.where(m, 0.015, 0)
wall(V[e[:, 1]], V[e[:, 0]], zv[e[:, 1]], zv[e[:, 0]], zv[e[:, 1]] + proud, zv[e[:, 0]] + proud, OWN[kerb_o])
e, lower, upper = e[m], kerb_o[m], kerb_up[m]


def plane(tri, p):  # height of triangle tri's plane at p
    A, z = V[F[tri]], zv[F[tri]]
    u, v, w = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0], p - A[:, 0]
    d = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    w[np.abs(d) < 1e-6] = 0  # a triangle that is a line: the height of its first corner
    d[np.abs(d) < 1e-6] = 1
    s, t = (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / d, (u[:, 0] * w[:, 1] - u[:, 1] * w[:, 0]) / d
    return z[:, 0] + s * (z[:, 1] - z[:, 0]) + t * (z[:, 2] - z[:, 0])


back = np.zeros_like(V)
d = V[e[:, 1]] - V[e[:, 0]]
long_ = np.hypot(*d.T)
d /= np.maximum(long_, 1e-6)[:, None]
left = np.column_stack([-d[:, 1], d[:, 0]])  # towards the road
[np.add.at(back, e[:, n], -left) for n in (0, 1)]
back = V + back / np.maximum(np.hypot(*back.T), 1e-6)[:, None] * 0.22
zb, nb = np.zeros(len(V)), np.zeros(len(V))
for n in (0, 1):
    np.add.at(zb, e[:, n], np.clip(plane(upper, back[e[:, n]]) - zv[e[:, n]], -0.1, 0.1))
    np.add.at(nb, e[:, n], 1)
zb = zv + zb / np.maximum(nb, 1) + KERB + 0.015
i, j = e.T
A_, B_, C_, D_ = (np.column_stack(q) for q in ((V[i], zv[i] + KERB + 0.015), (V[j], zv[j] + KERB + 0.015), (back[j], zb[j]), (back[i], zb[i])))
for q, k in (((A_, C_, B_), (i, j, j)), ((A_, D_, C_), (i, i, j))):
    sheet(np.stack(q, 1), K["stone"], OWN[lower], slope[np.stack(k, 1)])
m = V[e].mean(1)
cell = (m // 18).astype(int)
ok = (long_ > 0.8) & np.isin(KI[lower], [K["asphalt"], K["sett"]])
if ZEBRA:
    ok[shapely.STRtree(shapely.points(m)).query(np.array([q for q, _, _ in ZEBRA], object), "dwithin", 0.7)[1]] = False
c = np.flatnonzero(ok)
c = c[np.lexsort((zv[e[c]].mean(1), cell[c, 1], cell[c, 0]))]  # the lowest kerb of every 18 m square
c = c[np.unique(cell[c], axis=0, return_index=True)[1]]
q = [m[c] + left[c] * w + d[c] * s for s, w in ((-0.3, 0.04), (0.3, 0.04), (0.3, 0.36), (-0.3, 0.36))]
q = [np.column_stack([p, plane(lower[c], p) + 0.012]) for p in q]
GULLY, GULLIES = sum(map(len, X)), len(c)
sheet(np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]), K["stone"], np.tile(OWN[lower[c]], 2), np.tile(np.repeat(slope[e[c, 0]][:, None], 3, 1), (2, 1, 1)))
say(len(e), "kerb stones from above,", len(c), "gullies")
KERBS = range(len(X[0]), sum(map(len, X)))
e, o = E[single], owner[single]
bottom = np.full(len(e), RIVER - 1.5)
wall(V[e[:, 0]], V[e[:, 1]], bottom, bottom, zv[e[:, 0]] + lift[KI[o]], zv[e[:, 1]] + lift[KI[o]], -1)
# a parapet where a street or square ends at a drop: 0.25 m thick, 0.9 m high, on the outer side of the edge
FOOT = np.isin(KI, [K[k] for k in ("asphalt", "sett", "tram", "tram_up", "lane", "square", "pavement", "path")])
SOFT = np.isin(KI, [K[k] for k in ("block", "green")])
a, b = owner[pair], owner[pair + 1]
e = np.concatenate([E[pair[FOOT[a] & SOFT[b]]], E[pair[FOOT[b] & SOFT[a]] + 1]])
d = V[e[:, 1]] - V[e[:, 0]]
long_ = np.hypot(*d.T)
out_ = np.column_stack([d[:, 1], -d[:, 0]]) / np.maximum(long_, 1e-6)[:, None]
m = V[e].mean(1)
drop = G(*(m - out_ * 0.5).T) - np.minimum(G(*(m + out_ * 1.5).T), G(*(m + out_ * 2.5).T))
at_ = shapely.points(m + out_ * 0.6)
ways_ = shapely.STRtree([L[i] for i in street])
along_ = d / np.maximum(long_, 1e-6)[:, None]
free_ = np.ones(len(e), bool)
free_[HOUSES.query(shapely.linestrings(np.stack([m, m + out_ * 3], 1)), "intersects")[0]] = False  # the wall of a house closes it
free_[ways_.query(shapely.linestrings(np.stack([V[e[:, 0]] - along_, V[e[:, 1]] + along_], 1)), "intersects")[0]] = False  # a way goes on here
for near_, *_ in EDGE:  # a retaining wall of its own ends in stone, not in a panel
    free_[shapely.intersects(near_, at_)] = False
if deck:
    free_[shapely.STRtree([q[1].buffer(q[5] + 1.5) for q in deck]).query(at_, "intersects")[0]] = False  # and here a bridge begins
real = sample(base, *(m - out_ * 0.5).T) - np.min([sample(base, *(m + out_ * q).T) for q in (1.5, 2.5, 4)], 0)  # also in the scan, not only where streets were levelled
ok = (drop > 1.2) & (real > 0.8) & free_
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

part = connected_components(coo_matrix((np.ones(ok.sum()), (e[ok, 0], e[ok, 1])), (len(V), len(V))), directed=False)[1][e[:, 0]]
ok &= np.bincount(part[ok], long_[ok], part.max() + 1)[part] > 4  # no lonely stubs
e, out_ = e[ok], out_[ok]
side = np.zeros_like(V)
[np.add.at(side, e[:, n], out_) for n in (0, 1)]
side = V + side / np.maximum(np.hypot(*side.T), 1e-6)[:, None] * 0.25
i, j, h_ = e[:, 0], e[:, 1], zv + KERB
wall(V[j], V[i], h_[j] - 0.3, h_[i] - 0.3, h_[j] + 0.9, h_[i] + 0.9, -1)
wall(side[i], side[j], h_[i] - 1.2, h_[j] - 1.2, h_[i] + 0.9, h_[j] + 0.9, -1)
ends = np.bincount(e.ravel(), minlength=len(V)) == 1  # closed at both ends, or one looks into the hollow wall
for n, a_, b_ in ((i[ends[i]], V, side), (j[ends[j]], side, V)):
    wall(a_[n], b_[n], h_[n] - 1.2, h_[n] - 1.2, h_[n] + 0.9, h_[n] + 0.9, -1)
A_, B_, C_, D_ = (np.column_stack([p, h_[n] + 0.9]) for p, n in ((V[i], i), (side[i], i), (side[j], j), (V[j], j)))
for q in ((A_, B_, C_), (A_, C_, D_)):
    sheet(np.stack(q, 1), K["stone"], -1, np.zeros((len(e), 3, 2)))
say(f"parapets {long_[ok].sum() / 1000:.1f} km in {len(e)} pieces")
say("triangles by kind", {KINDS[k]: int((KI == k).sum()) for k in land_kinds if k < len(KINDS)})
say(f"kerbs {ks.sum()}, quay walls {len(single)}, decks next")

up = collections.defaultdict(list)
link = {}  # bridges that share a point form one deck


def root(n):
    while link.setdefault(n, n) != n:
        n = link[n]
    return n


high = [d for d in deck if ((d[3] - d[4]) > 0.8).any()]
for d in high:
    [link.__setitem__(root(n), root(REFS[d[0]][0])) for n in REFS[d[0]]]
for d in high:
    up[root(REFS[d[0]][0])].append(d)
deck_own = []
for ds in up.values():
    parts, foot = collections.defaultdict(list), []
    dp, dz, dn, du = [], [], [], []
    for i, g, p, z, below, h in ds:
        on_ = np.flatnonzero(z - below > 0.8)
        s0, s1 = max(on_[0] - 0.5, 0), min(on_[-1] + 1.5, g.length)
        q = substring(g, s0, s1)
        if q.length < 1:
            continue
        t = T[i]
        k = "rail" if i in rail else "pavement" if street[i] != "car" else "sett" if str(t.get("surface", "")).startswith(SETT) else "asphalt"
        parts["ballast" if k == "rail" else "pavement"].append(q.buffer(h + (1 if k == "asphalt" or k == "sett" else 0), cap_style="flat"))
        if k == "rail":
            parts["rail"].append(q.buffer(TRACK["rail"], cap_style="flat"))
        elif k != "pavement":
            parts[k].append(q.buffer(h, cap_style="flat"))
        dp.append(p)
        dz.append(z)
        dn.append(np.full(len(p), len(names)))
        names.append(i)
    if not dp:
        continue
    dp, dz, dn = map(np.concatenate, (dp, dz, dn))
    tree = cKDTree(dp)
    sheets = [(K[k], JOIN(parts[k])) for k in ("ballast", "pavement", "sett", "asphalt", "rail") if parts[k]]
    [shapely.prepare(g) for _, g in sheets]

    def D(x, y):
        d, n = tree.query(np.stack([x, y], -1), k=min(6, len(dp)))
        w = 1 / (d + 0.3) ** 2
        return (dz[n] * w).sum(-1) / w.sum(-1) + 0.03

    def label(x, y):
        k = np.full(len(x), -1)
        for kk, g in sheets:
            k[shapely.contains_xy(g, x, y)] = kk
        return k

    s = halve(segments(unary_union([g.boundary for _, g in sheets], grid_size=1 / 32)), D, 0.05, 12)
    v, f, k, _ = mesh(s, label, D, np.full(len(KINDS), 0.1))
    if not len(f):
        continue
    q = v[f]
    turn = det(q) < 0
    f[turn] = f[turn][:, ::-1]
    zz = D(*v.T)
    o = dn[tree.query(v[f].mean(1))[1]]
    g3 = np.dstack([v[f], zz[f]])
    n = np.cross(g3[:, 1] - g3[:, 0], g3[:, 2] - g3[:, 0])
    n = n[:, :2] / np.maximum(n[:, 2:], 1e-6)
    sheet(g3, k, o, np.repeat(n[:, None], 3, 1))
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    eo = np.tile(o, 3)
    c2 = collections.Counter(map(tuple, np.sort(e, 1).tolist()))
    m = np.array([c2[tuple(sorted(x))] == 1 for x in e.tolist()])
    e, eo = e[m], eo[m]
    T_ = 1.1
    low_ = (zz[e] - G(*v[e].reshape(-1, 2).T).reshape(-1, 2)).max(1) < 0.3  # where the deck meets the road: no kerb of stone
    wall(v[e[:, 0]], v[e[:, 1]], zz[e[:, 0]] - T_, zz[e[:, 1]] - T_, zz[e[:, 0]], zz[e[:, 1]], eo, np.where(low_, np.tile(k, 3)[m], K["stone"]))
    sheet((g3 - [0, 0, T_])[:, ::-1], K["stone"], o, np.zeros((len(f), 3, 2)) - 99)
GROUND = sum(map(len, X))  # what lies below goes into the tiles only: houses, trees, light and the far view read the ground above it
if TUBE:
    down_ = np.cross(TUBE["X"][:, 1] - TUBE["X"][:, 0], TUBE["X"][:, 2] - TUBE["X"][:, 0])[:, 2] < -1e-3
    sheet(TUBE["X"], np.array([K[k] for k in TUBE["kind"]]), -1, np.where(down_, -99.0, 0.0)[:, None, None] * np.ones((1, 3, 2)))
X, KK, OO, NN = map(np.concatenate, (X, KK, OO, NN))
MARK = np.zeros((len(X), 3))  # what the page draws on a surface without tracks: 1 to 4 zebra, metres across the road / 32 * 3 + 2.5; -3.6 to -0.6 parking bays, -0.6 - number of bays / 8; -2.3 to -1.7 a gully, metres along it - 2; 1 on a pool: river water
MARK[GULLY : GULLY + 2 * GULLIES] = np.repeat([[-2.3, -1.7, -1.7], [-2.3, -1.7, -2.3]], GULLIES, 0)
m = np.flatnonzero(KK[: len(F)] == K["pool"])
MARK[m[shapely.intersects(shapely.union_all(DOCKS), shapely.points(X[m][:, :, :2].mean(1)))]] = 1
if ZEBRA:
    m = np.flatnonzero(np.isin(KK[: len(F)], [K["asphalt"], K["sett"]]))
    z_, t = shapely.STRtree(shapely.points(X[m][:, :, :2].mean(1))).query(np.array([q for q, _, _ in ZEBRA], object), "contains")
    p, u = (np.array([q[n] for q in ZEBRA])[z_][:, None] for n in (1, 2))
    MARK[m[t]] = ((X[m[t]][:, :, :2] - p) * u).sum(2) * 3 / 32 + 2.5
if TUBE:  # 0.25: inside a tunnel, no sun; -0.25: the walls of its ramps. The page paints both as concrete
    t, z_ = X[GROUND:], np.cross(X[GROUND:, 1] - X[GROUND:, 0], X[GROUND:, 2] - X[GROUND:, 0])[:, 2]
    roof, c = t[z_ < -1e-3], t.mean(1)
    q, r = shapely.STRtree(shapely.polygons(roof[:, :, :2])).query(shapely.points(c[:, :2]), "dwithin", 0.3)
    inside = np.zeros(len(t), bool)
    inside[q[roof[r][:, :, 2].mean(1) > c[q, 2] - 0.05]] = True
    MARK[GROUND:] = np.where(inside, 0.25, -0.25)[:, None]
if BAYS:
    m = np.flatnonzero(KK[: len(F)] == K["asphalt"])
    z_, t = shapely.STRtree(shapely.points(X[m][:, :, :2].mean(1))).query(np.array([q for q, _, _ in BAYS], object), "contains")
    p, u = (np.array([q[n] for q in BAYS])[z_][:, None] for n in (1, 2))
    MARK[m[t]] = -0.6 - ((X[m[t]][:, :, :2] - p) * u).sum(2) / 20
say(len(X), "triangles in all")

# ---------- write the tiles: per corner x, y, z, across (2 bytes each), slope x, slope y, kind, spare (1 byte each); triangles in runs of one owner and kind
done, out = HERE / "tiles", HERE / "cache/tiles"
shutil.rmtree(out, ignore_errors=True)
out.mkdir()
c = X[:, :, :2].mean(1)
tx, ty = ((c[:, i] - (X0, Y0)[i]) // TILE for i in (0, 1))
tid = (tx * 1000 + ty).astype(int)
last = np.zeros(len(X), bool)
last[KERBS.start : KERBS.stop] = True
order = np.lexsort((KK, OO, last, tid))  # kerbs at the end: tiles far away leave them out
index, where, total = [], collections.defaultdict(set), 0
for t in np.unique(tid):
    o = order[np.searchsorted(tid[order], t) : np.searchsorted(tid[order], t, "right")]
    ix, iy = X0 + t // 1000 * TILE, Y0 + t % 1000 * TILE
    p = X[o].reshape(-1, 3)
    k = np.repeat(KK[o], 3)
    n = NN[o].reshape(-1, 2)
    down = n[:, 0] < -90
    n = np.where(down[:, None], 0, n)
    l = np.sqrt(1 + (n**2).sum(1))
    u = (across(X[o][:, :, :2], KK[o]) + MARK[o]).reshape(-1)
    vert = np.zeros(len(p), np.dtype([("p", "<u2", 4), ("n", "i1", 2), ("k", "u1"), ("d", "u1")]))
    vert["p"] = np.round(np.column_stack([(p[:, 0] - ix + 128) * 100, (p[:, 1] - iy + 128) * 100, (p[:, 2] + 20) * 250, (u + 4) * 8191])).clip(
        0, 65535
    )
    vert["n"] = np.round(n / l[:, None] * 127)
    vert["k"] = k
    vert["d"] = down
    uv, idx = np.unique(vert, return_inverse=True)
    idx = idx.reshape(-1)
    f = idx.reshape(-1, 3)
    seen = np.full(len(uv), -1)
    u_, first_ = np.unique(idx, return_index=True)
    rank = np.argsort(first_)
    new = np.empty(len(uv), int)
    new[rank] = np.arange(len(uv))
    uv = uv[rank]
    idx = new[idx]
    oo, kk = OO[o], KK[o]
    cut = np.flatnonzero(np.r_[True, (oo[1:] != oo[:-1]) | (kk[1:] != kk[:-1]) | (last[o][1:] != last[o][:-1])])
    runs = [[names[oo[s]] if oo[s] >= 0 else 0, int(kk[s]), int(s), int(e - s)] for s, e in zip(cut, np.r_[cut[1:], len(oo)])]
    [where[r[0]].add(int(t)) for r in runs if r[0]]
    head = json.dumps({"n": len(uv), "m": len(idx), "far": int((~last[o]).sum()), "runs": runs}, separators=(",", ":")).encode()
    head += b" " * (-len(head) % 4)
    wide = len(uv) > 65535
    raw = (
        struct.pack("<I", len(head)) + head + b"".join(uv[f].tobytes() for f in ("p", "n", "k", "d")) + idx.astype("<u4" if wide else "<u2").tobytes()
    )
    z = gzip.compress(raw, 9, mtime=0)
    (out / f"{t}.tile").write_bytes(z)
    total += len(z)
    index.append([int(t), int(ix), int(iy), round(float(p[:, 2].min()), 1), round(float(p[:, 2].max()), 1), len(uv), len(idx) // 3])
old = HERE / "cache/old"
shutil.rmtree(old, ignore_errors=True)
[shutil.copy2(f, out) for f in done.glob("*.house")]
done.exists() and done.rename(old)
out.rename(done)
shutil.rmtree(old, ignore_errors=True)  # an open page never sees half a city
T.update({i: t for i, (t, _) in NAMED.items() if i not in T or i not in street})
road_names = [(L[i], T[i]["name"]) for i, k in street.items() if k != "foot" and T[i].get("name") and not T[i]["name"].startswith(("Ciclovia", "Pista"))]
ROADS = shapely.STRtree([g for g, _ in road_names])


def on_street(i):  # a tram or funicular line answers with the street it runs in
    m = L[i].interpolate(0.5, normalized=True)
    n = ROADS.query_nearest(m, max_distance=7)
    return road_names[n[0]][1] if len(n) else None




def label_of(i):  # never a cycle lane or a running track: the street beside it, or nothing
    name = T[i].get("name", "")
    if T[i].get("highway") == "cycleway" or name.startswith(("Ciclovia", "Pista")):
        return on_street(i) or ""
    return rail.get(i) == "tram" and on_street(i) or name or T[i].get("bridge:name") or T[i].get("ref") or ""


S_ = {i: [label_of(i), T[i].get("highway") or T[i].get("railway"), sorted(where[i])] for i in sorted(where)}
(HERE / "data/streets.json").write_text(json.dumps(S_, ensure_ascii=False, separators=(",", ":")))
(HERE / "data/index.json").write_text(
    json.dumps(
        {
            "tile": TILE,
            "kinds": KINDS,
            "river": RIVER,
            "area": [[round(v, 1) for v in c] for c in CORNERS],
            "hull": [[round(v, 1) for v in c] for c in shapely.geometry.polygon.orient(AREA.convex_hull).exterior.coords[:-1]],
            "tiles": index,
        },
        separators=(",", ":"),
    )
)
stands(T, L, A)
assert np.isfinite(X).all(), "corners without a height"
np.savez_compressed(HERE / "cache/mesh.npz", X=X[:GROUND], K=KK[:GROUND], O=OO[:GROUND], names=np.array(names), tube=X[GROUND:], tube_kind=KK[GROUND:])
say(len(index), "tiles,", round(total / 1e6, 2), "MB,", len({s[0] for s in S_.values()}), "street names")
assert (~edge).sum() == 0 and abs(covered - want) < 50, "the ground has holes"
